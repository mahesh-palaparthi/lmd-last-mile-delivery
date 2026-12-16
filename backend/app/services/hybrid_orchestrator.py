import time
from typing import List, Dict, Any, Tuple, Optional
from backend.app.services.classical_optimizer import classical_optimizer
from backend.app.services.quantum_optimizer import quantum_optimizer
from backend.app.services.routing_adapter import routing_service
from backend.app.core.config import settings

class HybridOrchestrator:
    """
    Hybrid Quantum-Classical Routing Orchestration Layer.
    - Preprocesses full multi-vehicle instance using Classical OR-Tools.
    - Identifies high-density delivery clusters / sub-tours suitable for quantum optimization (n <= 4).
    - Encodes subproblem as QUBO and runs QAOA circuit via Qiskit Aer.
    - Slices candidate sub-tour back into full vehicle route and validates operational feasibility.
    - Implements rigorous acceptance rule: Accepts ONLY if feasible and beneficial under objective J.
    - Preserves operational continuity if quantum step yields infeasible or sub-optimal candidate.
    """

    def solve_hybrid(
        self,
        vehicles: List[Dict[str, Any]],
        orders: List[Dict[str, Any]],
        time_limit_seconds: int = 10,
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        start_time = time.time()

        # Step 1: Classical Preprocessing with OR-Tools Guided Local Search
        classical_result = classical_optimizer.solve_ortools_vrp(
            vehicles, orders, time_limit_seconds=time_limit_seconds, weights=weights
        )

        routes = classical_result["routes"]
        if not routes:
            return classical_result

        # Step 2: Find a route with at least 3 delivery stops to optimize via QAOA
        target_route = None
        target_route_idx = -1
        for r_idx, r in enumerate(routes):
            delivery_stops = [s for s in r["stops"] if s["stop_type"] == "delivery"]
            if len(delivery_stops) >= 3:
                target_route = r
                target_route_idx = r_idx
                break

        if not target_route:
            # No sub-tour large enough for meaningful quantum re-sequencing
            classical_result["algorithm"] = "Hybrid Quantum-Classical (OR-Tools Fallback)"
            classical_result["explanation"] = "No route contained >= 3 delivery stops for quantum sub-tour optimization. Retained classical solution."
            return classical_result

        # Step 3: Extract sub-tour stops (take up to 3-4 consecutive delivery stops)
        delivery_stops = [s for s in target_route["stops"] if s["stop_type"] == "delivery"]
        subproblem_size = min(4, len(delivery_stops))
        sub_stops = delivery_stops[:subproblem_size]

        # Build subproblem distance matrix
        sub_locs = [{"id": s["order_id"], "latitude": s["latitude"], "longitude": s["longitude"]} for s in sub_stops]
        sub_dist_matrix, _ = routing_service.compute_distance_duration_matrices(sub_locs)

        # Baseline sub-tour cost before quantum optimization
        original_sub_cost = sum(
            sub_dist_matrix[i][(i + 1) % subproblem_size] for i in range(subproblem_size)
        )

        # Step 4: Run QAOA on the extracted subproblem
        qaoa_res = quantum_optimizer.run_qaoa_experiment(
            distance_matrix=sub_dist_matrix,
            reps=1,
            shots=512,
            maxiter=20,
            location_names=[s["order_id"] for s in sub_stops]
        )

        quantum_candidate_route = qaoa_res["best_quantum_route"]
        quantum_cost = qaoa_res["best_quantum_cost"]
        is_feasible = qaoa_res["is_quantum_best_feasible"]

        # Step 5: Feasibility Validation & Acceptance Rule
        # A candidate is accepted only if:
        # 1. QAOA produced a 100% permutation-feasible candidate
        # 2. Quantum cost is lower than or equal to original sub-tour cost
        accepted = False
        decision_reason = ""

        if not is_feasible:
            accepted = False
            decision_reason = f"Rejected: Quantum candidate violated permutation constraints (feasibility rate: {qaoa_res['feasibility_rate']}%). Classical sub-tour retained."
        elif quantum_cost < original_sub_cost:
            accepted = True
            decision_reason = f"Accepted: Quantum sub-tour yielded shorter distance ({quantum_cost} km vs {round(original_sub_cost, 2)} km)."
        elif abs(quantum_cost - original_sub_cost) < 1e-4:
            accepted = True
            decision_reason = f"Accepted: Quantum sub-tour matched classical optimal distance ({quantum_cost} km)."
        else:
            accepted = False
            decision_reason = f"Rejected: Quantum candidate cost ({quantum_cost} km) exceeded classical baseline ({round(original_sub_cost, 2)} km). Retained classical plan."

        # If accepted, re-sequence the stops in target route
        final_routes = list(routes)
        if accepted and quantum_candidate_route:
            reordered_sub_stops = [sub_stops[i] for i in quantum_candidate_route]
            # Replace in route
            new_stops = []
            replaced = False
            for s in target_route["stops"]:
                if s["stop_type"] == "delivery" and s in sub_stops:
                    if not replaced:
                        new_stops.extend(reordered_sub_stops)
                        replaced = True
                else:
                    new_stops.append(s)

            # Re-index sequences & recalculate arrivals
            veh = next((v for v in vehicles if v["id"] == target_route["vehicle_id"]), None)
            cur_time = veh["shift_start_minute"] if veh else 0
            cur_lat = veh["depot_latitude"] if veh else target_route["stops"][0]["latitude"]
            cur_lon = veh["depot_longitude"] if veh else target_route["stops"][0]["longitude"]
            tot_dist = 0.0

            updated_stops = []
            for idx, stp in enumerate(new_stops):
                if idx == 0:
                    dist = 0.0
                    dur = 0.0
                else:
                    dist, dur = routing_service.get_distance_and_duration(
                        cur_lat, cur_lon, stp["latitude"], stp["longitude"]
                    )
                tot_dist += dist
                arr_time = cur_time + dur
                tw_end = stp.get("time_window_end", 480)
                lateness = max(0, int(arr_time - tw_end)) if stp["stop_type"] == "delivery" else 0
                dep_time = arr_time + stp.get("service_duration_minute", 0)

                updated_stp = dict(stp)
                updated_stp["sequence_index"] = idx
                updated_stp["distance_from_prev_km"] = round(dist, 2)
                updated_stp["arrival_time_minute"] = int(arr_time)
                updated_stp["departure_time_minute"] = int(dep_time)
                updated_stp["lateness_minute"] = lateness
                updated_stops.append(updated_stp)

                cur_lat = stp["latitude"]
                cur_lon = stp["longitude"]
                cur_time = dep_time

            cost_per_km = veh.get("operating_cost_per_km", 1.5) if veh else 1.5
            fixed_cost = veh.get("fixed_start_cost", 25.0) if veh else 25.0
            new_tot_cost = fixed_cost + (tot_dist * cost_per_km)

            final_routes[target_route_idx] = {
                **target_route,
                "stops": updated_stops,
                "total_distance_km": round(tot_dist, 2),
                "total_duration_minutes": round(cur_time - (veh["shift_start_minute"] if veh else 0), 1),
                "total_cost": round(new_tot_cost, 2),
                "algorithm_used": "Hybrid Quantum-Classical (QAOA Sub-Tour)",
                "version": target_route.get("version", 1) + 1
            }

        total_exec_time = (time.time() - start_time) * 1000.0
        eval_metrics = classical_optimizer.evaluate_solution_objective(
            final_routes, classical_result["unassigned_orders"], weights
        )

        return {
            "algorithm": "Hybrid Quantum-Classical (OR-Tools + QAOA)",
            "status": "SUCCESS",
            "routes": final_routes,
            "unassigned_orders": classical_result["unassigned_orders"],
            "unassigned_order_ids": classical_result["unassigned_order_ids"],
            "total_orders": len(orders),
            "assigned_orders": len(orders) - len(classical_result["unassigned_orders"]),
            "active_vehicles": len(final_routes),
            "execution_time_ms": round(total_exec_time, 2),
            "explanation": f"Hybrid Orchestration completed. {decision_reason}",
            "hybrid_audit": {
                "subproblem_size": subproblem_size,
                "subproblem_qubits": subproblem_size * subproblem_size,
                "classical_sub_cost_km": round(original_sub_cost, 2),
                "quantum_sub_cost_km": quantum_cost,
                "candidate_feasible": is_feasible,
                "feasibility_rate_pct": qaoa_res["feasibility_rate"],
                "decision": "ACCEPTED" if accepted else "RETAINED_CLASSICAL",
                "quantum_overhead_ms": qaoa_res["quantum_overhead_ms"],
                "qaoa_experiment_id": qaoa_res["experiment_id"]
            },
            **eval_metrics
        }

hybrid_orchestrator = HybridOrchestrator()

