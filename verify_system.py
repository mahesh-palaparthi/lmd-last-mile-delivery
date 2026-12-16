import os
import sys

# Ensure Python path includes root
sys.path.insert(0, os.path.abspath("."))

from backend.app.services.seed_data import DEFAULT_VEHICLES, DEFAULT_ORDERS
from backend.app.services.classical_optimizer import classical_optimizer
from backend.app.services.quantum_optimizer import quantum_optimizer
from backend.app.services.hybrid_orchestrator import hybrid_orchestrator
from backend.app.services.event_handler import event_handler
from backend.app.services.routing_adapter import routing_service

print("=== 1. Testing Classical OR-Tools Guided Local Search ===")
or_res = classical_optimizer.solve_ortools_vrp(DEFAULT_VEHICLES, DEFAULT_ORDERS[:10], time_limit_seconds=1)
print(f"Status: {or_res['status']}")
print(f"Routes: {len(or_res['routes'])}, Total Dist: {or_res['total_distance_km']} km, Cost: ${or_res['total_cost']}")
print(f"Unassigned: {or_res['unassigned_count']}, Execution: {or_res['execution_time_ms']} ms")

print("\n=== 2. Testing Pure QAOA on Qiskit Aer (4-node TSP, 16 Qubits) ===")
sample_locs = [{"id": f"L{i}", "latitude": DEFAULT_ORDERS[i]["latitude"], "longitude": DEFAULT_ORDERS[i]["longitude"]} for i in range(4)]
dist_m, _ = routing_service.compute_distance_duration_matrices(sample_locs)
qaoa_res = quantum_optimizer.run_qaoa_experiment(dist_m, reps=1, shots=512, maxiter=15)
print(f"Qubits: {qaoa_res['num_qubits']}, Gates: {qaoa_res['total_circuit_gates']}")
print(f"Optimal Classical Cost: {qaoa_res['optimal_classical_cost']} km")
print(f"Quantum Best Cost: {qaoa_res['best_quantum_cost']} km, Feasible: {qaoa_res['is_quantum_best_feasible']}")
print(f"Feasibility Rate: {qaoa_res['feasibility_rate']}%, Overhead: {qaoa_res['quantum_overhead_ms']} ms")

print("\n=== 3. Testing Hybrid Orchestrator (OR-Tools + QAOA Sub-tour) ===")
hybrid_res = hybrid_orchestrator.solve_hybrid(DEFAULT_VEHICLES[:2], DEFAULT_ORDERS[:6])
print(f"Hybrid Status: {hybrid_res['status']}")
print(f"Decision: {hybrid_res['hybrid_audit']['decision']}")
print(f"Explanation: {hybrid_res['explanation']}")

print("\n=== 4. Testing Adaptive Disruption (Vehicle Breakdown) ===")
active_veh_id = or_res["routes"][0]["vehicle_id"]
bk_res = event_handler.process_breakdown_event(active_veh_id, or_res["routes"], DEFAULT_VEHICLES, DEFAULT_ORDERS[:10])
print(f"Breakdown Vehicle: {active_veh_id}")
print(f"Breakdown Status: {bk_res['status']}")
print(f"Reassigned Stops: {bk_res['proposed_diff']['reassigned_orders_count']}")
print(f"Delta Distance: {bk_res['proposed_diff']['delta_distance_km']} km")
print(f"Delta Cost: ${bk_res['proposed_diff']['delta_cost']}")

required_checks_passed = (
    or_res["status"] == "SUCCESS"
    and or_res["unassigned_count"] == 0
    and hybrid_res["status"] == "SUCCESS"
    and bk_res["status"] == "PROPOSED"
)

if required_checks_passed:
    print("\nAll required classical, hybrid-fallback, and disruption checks passed.")
else:
    print("\nOne or more required classical, hybrid, or disruption checks failed.")
    sys.exit(1)

if qaoa_res["is_quantum_best_feasible"]:
    print("QAOA produced a feasible sampled candidate.")
else:
    print("QAOA produced no feasible candidate in this run; the hybrid solver retains the classical plan.")
