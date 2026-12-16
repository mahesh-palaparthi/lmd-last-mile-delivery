import time
import math
from typing import List, Dict, Any, Tuple, Optional
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

from backend.app.services.routing_adapter import routing_service
from backend.app.core.config import settings

class ClassicalOptimizer:
    """
    Classical vehicle routing optimization engine implementing:
    1. Nearest Neighbor heuristic baseline
    2. Google OR-Tools VRPTW + CVRP with Guided Local Search
    3. Independent constraint and objective validator
    """

    @staticmethod
    def evaluate_solution_objective(
        routes: List[Dict[str, Any]],
        unassigned_orders: List[Dict[str, Any]],
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        """
        Calculates J = wd*D + wt*T + wc*C + wl*L + wu*U + wr*R
        """
        w = weights or {
            "wd": settings.WEIGHT_DISTANCE,
            "wt": settings.WEIGHT_TIME,
            "wc": settings.WEIGHT_COST,
            "wl": settings.WEIGHT_LATENESS,
            "wu": settings.WEIGHT_UNSERVED,
            "wr": settings.WEIGHT_DISRUPTION
        }

        total_d = sum(r.get("total_distance_km", 0.0) for r in routes)
        total_t = sum(r.get("total_duration_minutes", 0.0) for r in routes)
        total_c = sum(r.get("total_cost", 0.0) for r in routes)
        
        total_l = 0.0
        for r in routes:
            for s in r.get("stops", []):
                total_l += s.get("lateness_minute", 0.0)

        total_u = len(unassigned_orders)
        total_r = 0.0 # Rerouting disruption term

        j_value = (
            w.get("wd", 1.0) * total_d +
            w.get("wt", 0.5) * total_t +
            w.get("wc", 1.0) * total_c +
            w.get("wl", 5.0) * total_l +
            w.get("wu", 500.0) * total_u +
            w.get("wr", 20.0) * total_r
        )

        return {
            "objective_value": round(j_value, 2),
            "total_distance_km": round(total_d, 2),
            "total_duration_minutes": round(total_t, 1),
            "total_cost": round(total_c, 2),
            "total_lateness_minutes": round(total_l, 1),
            "unassigned_count": total_u,
        }

    def solve_nearest_neighbor(
        self,
        vehicles: List[Dict[str, Any]],
        orders: List[Dict[str, Any]],
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Simple deterministic greedy Nearest Neighbor baseline for multi-vehicle VRPTW.
        """
        start_time = time.time()
        unassigned = list(orders)
        routes = []

        for veh in vehicles:
            if not unassigned:
                break
            
            # Start at depot
            cur_lat = veh["depot_latitude"]
            cur_lon = veh["depot_longitude"]
            cur_time = veh.get("shift_start_minute", 0)
            cur_load = 0.0
            veh_capacity = veh.get("capacity", 50.0)
            veh_shift_end = veh.get("shift_end_minute", 480)
            cost_per_km = veh.get("operating_cost_per_km", 1.5)
            fixed_cost = veh.get("fixed_start_cost", 25.0)

            route_stops = []
            # Add depot start stop
            route_stops.append({
                "sequence_index": 0,
                "order_id": None,
                "stop_type": "depot_start",
                "customer_name": f"Depot ({veh['name']})",
                "address": "Distribution Depot",
                "latitude": cur_lat,
                "longitude": cur_lon,
                "demand": 0.0,
                "accumulated_load": 0.0,
                "arrival_time_minute": cur_time,
                "departure_time_minute": cur_time,
                "service_duration_minute": 0,
                "distance_from_prev_km": 0.0,
                "lateness_minute": 0,
                "status": "completed"
            })

            seq = 1
            tot_dist = 0.0

            while unassigned:
                best_idx = -1
                best_dist = float("inf")
                best_dur = 0.0

                for idx, ord_item in enumerate(unassigned):
                    # Check capacity
                    if cur_load + ord_item["demand"] > veh_capacity:
                        continue
                    
                    dist, dur = routing_service.get_distance_and_duration(
                        cur_lat, cur_lon, ord_item["latitude"], ord_item["longitude"],
                        "cur", ord_item["id"]
                    )
                    
                    # Estimated arrival time
                    arr_time = cur_time + dur
                    # Check shift limit including return to depot
                    ret_dist, ret_dur = routing_service.get_distance_and_duration(
                        ord_item["latitude"], ord_item["longitude"],
                        veh["end_depot_latitude"], veh["end_depot_longitude"]
                    )
                    if arr_time + ord_item["service_duration"] + ret_dur > veh_shift_end:
                        continue

                    if dist < best_dist:
                        best_dist = dist
                        best_dur = dur
                        best_idx = idx

                if best_idx == -1:
                    # No more orders fit this vehicle
                    break

                # Assign order
                ord_chosen = unassigned.pop(best_idx)
                arr_time = cur_time + best_dur
                
                # Check lateness against time window
                tw_start = ord_chosen.get("time_window_start", 0)
                tw_end = ord_chosen.get("time_window_end", 480)
                service_start = max(arr_time, tw_start)
                lateness = max(0, int(service_start - tw_end))
                departure = service_start + ord_chosen.get("service_duration", 10)

                cur_load += ord_chosen["demand"]
                tot_dist += best_dist
                cur_lat = ord_chosen["latitude"]
                cur_lon = ord_chosen["longitude"]
                cur_time = departure

                route_stops.append({
                    "sequence_index": seq,
                    "order_id": ord_chosen["id"],
                    "stop_type": "delivery",
                    "customer_name": ord_chosen["customer_name"],
                    "address": ord_chosen["address"],
                    "latitude": cur_lat,
                    "longitude": cur_lon,
                    "demand": ord_chosen["demand"],
                    "accumulated_load": cur_load,
                    "time_window_start": tw_start,
                    "time_window_end": tw_end,
                    "arrival_time_minute": int(arr_time),
                    "departure_time_minute": int(departure),
                    "service_duration_minute": ord_chosen.get("service_duration", 10),
                    "distance_from_prev_km": round(best_dist, 2),
                    "lateness_minute": lateness,
                    "status": "pending"
                })
                seq += 1

            # Return to end depot
            if len(route_stops) > 1:
                ret_dist, ret_dur = routing_service.get_distance_and_duration(
                    cur_lat, cur_lon, veh["end_depot_latitude"], veh["end_depot_longitude"]
                )
                tot_dist += ret_dist
                cur_time += ret_dur

                route_stops.append({
                    "sequence_index": seq,
                    "order_id": None,
                    "stop_type": "depot_end",
                    "customer_name": f"End Depot ({veh['name']})",
                    "address": "Distribution Depot Return",
                    "latitude": veh["end_depot_latitude"],
                    "longitude": veh["end_depot_longitude"],
                    "demand": 0.0,
                    "accumulated_load": cur_load,
                    "arrival_time_minute": int(cur_time),
                    "departure_time_minute": int(cur_time),
                    "service_duration_minute": 0,
                    "distance_from_prev_km": round(ret_dist, 2),
                    "lateness_minute": 0,
                    "status": "pending"
                })

                total_cost = fixed_cost + (tot_dist * cost_per_km)
                routes.append({
                    "id": f"RT-{veh['id']}-NN",
                    "vehicle_id": veh["id"],
                    "vehicle_name": veh["name"],
                    "vehicle_type": veh.get("vehicle_type", "Van"),
                    "stops": route_stops,
                    "total_distance_km": round(tot_dist, 2),
                    "total_duration_minutes": round(cur_time - veh.get("shift_start_minute", 0), 1),
                    "total_cost": round(total_cost, 2),
                    "total_demand": cur_load,
                    "status": "active",
                    "algorithm_used": "NearestNeighbor",
                    "version": 1
                })

        exec_time = (time.time() - start_time) * 1000.0
        eval_metrics = self.evaluate_solution_objective(routes, unassigned, weights)

        return {
            "algorithm": "NearestNeighbor",
            "status": "SUCCESS",
            "routes": routes,
            "unassigned_orders": unassigned,
            "unassigned_order_ids": [o["id"] for o in unassigned],
            "total_orders": len(orders),
            "assigned_orders": len(orders) - len(unassigned),
            "active_vehicles": len(routes),
            "execution_time_ms": round(exec_time, 2),
            **eval_metrics
        }

    def solve_ortools_vrp(
        self,
        vehicles: List[Dict[str, Any]],
        orders: List[Dict[str, Any]],
        time_limit_seconds: int = 10,
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Solves multi-vehicle routing with Google OR-Tools:
        - Guided Local Search metaheuristic
        - Capacity constraints (CVRP)
        - Time Window constraints with waiting times and service durations (VRPTW)
        - Disjunction penalties to gracefully report infeasible/dropped stops
        """
        start_time = time.time()
        if not orders or not vehicles:
            return {
                "algorithm": "OR-Tools Guided Local Search",
                "status": "NO_INPUT",
                "routes": [],
                "unassigned_orders": orders,
                "unassigned_order_ids": [o["id"] for o in orders],
                "total_orders": len(orders),
                "assigned_orders": 0,
                "active_vehicles": 0,
                "total_distance_km": 0.0,
                "total_duration_minutes": 0.0,
                "total_cost": 0.0,
                "total_lateness_minutes": 0.0,
                "objective_value": 0.0,
                "execution_time_ms": 0.0,
                "explanation": "No orders or vehicles provided."
            }

        # Build location list: index 0 is depot (assuming shared depot for all vehicles)
        # Note: If vehicles have different depots, depot start/end can be modeled per vehicle.
        depot_lat = vehicles[0]["depot_latitude"]
        depot_lon = vehicles[0]["depot_longitude"]
        
        all_locations = [{"id": "DEPOT", "latitude": depot_lat, "longitude": depot_lon, "customer_name": "Depot"}]
        for o in orders:
            all_locations.append({
                "id": o["id"],
                "latitude": o["latitude"],
                "longitude": o["longitude"],
                "customer_name": o["customer_name"]
            })

        num_locations = len(all_locations)
        num_vehicles = len(vehicles)

        dist_matrix_km, dur_matrix_min = routing_service.compute_distance_duration_matrices(all_locations)
        
        # Scale matrices to integers for OR-Tools (meters and seconds/minutes)
        SCALE_DIST = 1000 # km -> meters
        SCALE_TIME = 10   # minutes * 10
        SCALE_DEMAND = 10 # 1 decimal place demand (e.g. 4.5 -> 45)
        int_dist_matrix = [[int(d * SCALE_DIST) for d in row] for row in dist_matrix_km]
        int_dur_matrix = [[int(t * SCALE_TIME) for t in row] for row in dur_matrix_min]

        # Demands: 0 for depot, o["demand"] * SCALE_DEMAND for orders
        demands = [0] + [int(round(o["demand"] * SCALE_DEMAND)) for o in orders]
        vehicle_capacities = [int(round(v["capacity"] * SCALE_DEMAND)) for v in vehicles]

        # Time windows: scale minutes * SCALE_TIME
        time_windows = [(0, int(vehicles[0]["shift_end_minute"] * SCALE_TIME))] # depot
        service_times = [0]
        for o in orders:
            tw_start = int(o.get("time_window_start", 0) * SCALE_TIME)
            tw_end = int(o.get("time_window_end", 480) * SCALE_TIME)
            time_windows.append((tw_start, tw_end))
            service_times.append(int(o.get("service_duration", 10) * SCALE_TIME))

        # Create Routing Index Manager (depot index is 0 for starts and ends)
        manager = pywrapcp.RoutingIndexManager(num_locations, num_vehicles, 0)
        routing = pywrapcp.RoutingModel(manager)

        # Distance callback & Cost
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int_dist_matrix[from_node][to_node]

        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

        # Add Capacity Dimension
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return demands[from_node]

        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0, # null capacity slack
            vehicle_capacities, # vehicle maximum capacities
            True, # start cumul to zero
            "Capacity"
        )

        # Add Time Dimension (VRPTW)
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            # Travel time + service duration at from_node
            return int_dur_matrix[from_node][to_node] + service_times[from_node]

        time_callback_index = routing.RegisterTransitCallback(time_callback)
        max_shift_limit = int(max(v.get("shift_end_minute", 480) for v in vehicles) * SCALE_TIME)

        routing.AddDimension(
            time_callback_index,
            max_shift_limit, # waiting time slack
            max_shift_limit, # maximum route duration
            False, # do not force start cumul to zero
            "Time"
        )
        time_dimension = routing.GetDimensionOrDie("Time")

        # Set time window constraints
        for loc_idx in range(1, num_locations):
            index = manager.NodeToIndex(loc_idx)
            tw_start, tw_end = time_windows[loc_idx]
            time_dimension.CumulVar(index).SetRange(tw_start, tw_end)

        # Set shift limits for each vehicle start & end
        for veh_idx in range(num_vehicles):
            start_idx = routing.Start(veh_idx)
            end_idx = routing.End(veh_idx)
            veh_shift_start = int(vehicles[veh_idx].get("shift_start_minute", 0) * SCALE_TIME)
            veh_shift_end = int(vehicles[veh_idx].get("shift_end_minute", 480) * SCALE_TIME)
            time_dimension.CumulVar(start_idx).SetRange(veh_shift_start, veh_shift_end)
            time_dimension.CumulVar(end_idx).SetRange(veh_shift_start, veh_shift_end)

        # Add Disjunction penalties for orders so solver can drop orders if infeasible
        penalty = 1000000 # High penalty for unserved order
        for loc_idx in range(1, num_locations):
            routing.AddDisjunction([manager.NodeToIndex(loc_idx)], penalty)

        # Search Parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = max(1, min(time_limit_seconds, 30))

        # Solve
        solution = routing.SolveWithParameters(search_parameters)

        if not solution:
            # Fall back to Nearest Neighbor if OR-Tools cannot find initial feasible point
            fallback = self.solve_nearest_neighbor(vehicles, orders, weights)
            fallback["algorithm"] = "OR-Tools (Fallback to Nearest Neighbor)"
            fallback["explanation"] = "OR-Tools found no feasible solution within time limits; Nearest Neighbor baseline used."
            return fallback

        # Extract routes
        routes = []
        assigned_node_indices = set()

        for veh_idx, veh in enumerate(vehicles):
            index = routing.Start(veh_idx)
            if routing.IsEnd(solution.Value(routing.NextVar(index))):
                # Vehicle not used
                continue

            route_stops = []
            seq = 0
            tot_dist = 0.0
            tot_load = 0.0
            cost_per_km = veh.get("operating_cost_per_km", 1.5)
            fixed_cost = veh.get("fixed_start_cost", 25.0)

            # Start Depot Stop
            start_time_val = solution.Min(time_dimension.CumulVar(index)) / SCALE_TIME
            route_stops.append({
                "sequence_index": seq,
                "order_id": None,
                "stop_type": "depot_start",
                "customer_name": f"Depot ({veh['name']})",
                "address": "Distribution Depot",
                "latitude": veh["depot_latitude"],
                "longitude": veh["depot_longitude"],
                "demand": 0.0,
                "accumulated_load": 0.0,
                "arrival_time_minute": int(start_time_val),
                "departure_time_minute": int(start_time_val),
                "service_duration_minute": 0,
                "distance_from_prev_km": 0.0,
                "lateness_minute": 0,
                "status": "completed"
            })
            seq += 1

            prev_node = 0
            while not routing.IsEnd(index):
                index = solution.Value(routing.NextVar(index))
                node = manager.IndexToNode(index)

                if node != 0:
                    assigned_node_indices.add(node)
                    ord_item = orders[node - 1]
                    dist_km = dist_matrix_km[prev_node][node]
                    tot_dist += dist_km
                    tot_load += ord_item["demand"]

                    arr_time_val = solution.Min(time_dimension.CumulVar(index)) / SCALE_TIME
                    tw_end = ord_item.get("time_window_end", 480)
                    lateness = max(0, int(arr_time_val - tw_end))
                    dep_time_val = arr_time_val + ord_item.get("service_duration", 10)

                    route_stops.append({
                        "sequence_index": seq,
                        "order_id": ord_item["id"],
                        "stop_type": "delivery",
                        "customer_name": ord_item["customer_name"],
                        "address": ord_item["address"],
                        "latitude": ord_item["latitude"],
                        "longitude": ord_item["longitude"],
                        "demand": ord_item["demand"],
                        "accumulated_load": round(tot_load, 1),
                        "time_window_start": ord_item.get("time_window_start", 0),
                        "time_window_end": tw_end,
                        "arrival_time_minute": int(arr_time_val),
                        "departure_time_minute": int(dep_time_val),
                        "service_duration_minute": ord_item.get("service_duration", 10),
                        "distance_from_prev_km": round(dist_km, 2),
                        "lateness_minute": lateness,
                        "status": "pending"
                    })
                    seq += 1
                    prev_node = node
                else:
                    # Returned to depot
                    dist_km = dist_matrix_km[prev_node][0]
                    tot_dist += dist_km
                    end_time_val = solution.Min(time_dimension.CumulVar(index)) / SCALE_TIME
                    
                    route_stops.append({
                        "sequence_index": seq,
                        "order_id": None,
                        "stop_type": "depot_end",
                        "customer_name": f"End Depot ({veh['name']})",
                        "address": "Distribution Depot Return",
                        "latitude": veh["end_depot_latitude"],
                        "longitude": veh["end_depot_longitude"],
                        "demand": 0.0,
                        "accumulated_load": round(tot_load, 1),
                        "arrival_time_minute": int(end_time_val),
                        "departure_time_minute": int(end_time_val),
                        "service_duration_minute": 0,
                        "distance_from_prev_km": round(dist_km, 2),
                        "lateness_minute": 0,
                        "status": "pending"
                    })

            total_cost = fixed_cost + (tot_dist * cost_per_km)
            start_m = route_stops[0]["departure_time_minute"]
            end_m = route_stops[-1]["arrival_time_minute"]
            
            routes.append({
                "id": f"RT-{veh['id']}-OPT",
                "vehicle_id": veh["id"],
                "vehicle_name": veh["name"],
                "vehicle_type": veh.get("vehicle_type", "Van"),
                "stops": route_stops,
                "total_distance_km": round(tot_dist, 2),
                "total_duration_minutes": round(end_m - start_m, 1),
                "total_cost": round(total_cost, 2),
                "total_demand": round(tot_load, 1),
                "status": "active",
                "algorithm_used": "OR-Tools Guided Local Search",
                "version": 1
            })

        # Identify unassigned orders
        unassigned_orders = []
        for loc_idx in range(1, num_locations):
            if loc_idx not in assigned_node_indices:
                unassigned_orders.append(orders[loc_idx - 1])

        exec_time = (time.time() - start_time) * 1000.0
        eval_metrics = self.evaluate_solution_objective(routes, unassigned_orders, weights)

        return {
            "algorithm": "OR-Tools Guided Local Search",
            "status": "SUCCESS",
            "routes": routes,
            "unassigned_orders": unassigned_orders,
            "unassigned_order_ids": [o["id"] for o in unassigned_orders],
            "total_orders": len(orders),
            "assigned_orders": len(orders) - len(unassigned_orders),
            "active_vehicles": len(routes),
            "execution_time_ms": round(exec_time, 2),
            "explanation": f"Optimized {len(orders)} stops across {len(routes)} active vehicles using Guided Local Search.",
            **eval_metrics
        }

classical_optimizer = ClassicalOptimizer()
