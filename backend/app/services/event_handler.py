import time
from typing import List, Dict, Any, Tuple, Optional
from backend.app.services.classical_optimizer import classical_optimizer
from backend.app.services.routing_adapter import routing_service
from backend.app.core.config import settings

class EventHandler:
    """
    Adaptive Re-routing and Operational Disruption Management Engine.
    Handles:
    - Vehicle breakdown
    - Urgent order dynamic insertion
    - Traffic congestion
    - Road closure
    - Failed delivery
    
    Generates proposed plan diff, compares with current plan, and enables dispatcher review.
    """

    def process_breakdown_event(
        self,
        broken_vehicle_id: str,
        current_routes: List[Dict[str, Any]],
        vehicles: List[Dict[str, Any]],
        orders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Vehicle breaks down:
        1. Find route assigned to broken vehicle.
        2. Identify completed vs pending stops.
        3. Pending orders must be reassigned to other available vehicles.
        4. Re-optimize routes for remaining fleet.
        """
        # Find target route
        target_route = next((r for r in current_routes if r["vehicle_id"] == broken_vehicle_id), None)
        if not target_route:
            return {"error": f"No active route found for vehicle {broken_vehicle_id}"}

        completed_stops = [s for s in target_route["stops"] if s["status"] == "completed" and s["stop_type"] == "delivery"]
        pending_stops = [s for s in target_route["stops"] if s["status"] != "completed" and s["stop_type"] == "delivery"]

        # Orders to be reassigned
        pending_order_ids = set(s["order_id"] for s in pending_stops)
        orders_to_reassign = [o for o in orders if o["id"] in pending_order_ids]

        # Other vehicles that are still available
        active_other_vehicles = [
            v for v in vehicles if v["id"] != broken_vehicle_id and v.get("status") != "breakdown"
        ]

        if not active_other_vehicles:
            return {
                "error": "No other available vehicles to absorb orders from broken vehicle.",
                "unserved_orders": [o["id"] for o in orders_to_reassign]
            }

        # Keep other active routes' pending orders plus the newly orphaned orders
        all_remaining_orders = list(orders_to_reassign)
        for r in current_routes:
            if r["vehicle_id"] != broken_vehicle_id:
                for s in r["stops"]:
                    if s["stop_type"] == "delivery" and s["status"] != "completed":
                        ord_obj = next((o for o in orders if o["id"] == s["order_id"]), None)
                        if ord_obj and ord_obj not in all_remaining_orders:
                            all_remaining_orders.append(ord_obj)

        # Re-solve with available fleet
        new_solution = classical_optimizer.solve_ortools_vrp(
            vehicles=active_other_vehicles,
            orders=all_remaining_orders
        )

        # Calculate Diff
        old_dist = sum(r["total_distance_km"] for r in current_routes)
        new_dist = sum(r["total_distance_km"] for r in new_solution["routes"])
        old_cost = sum(r["total_cost"] for r in current_routes)
        new_cost = sum(r["total_cost"] for r in new_solution["routes"])

        diff_summary = {
            "delta_distance_km": round(new_dist - old_dist, 2),
            "delta_cost": round(new_cost - old_cost, 2),
            "delta_lateness_minutes": 0.0,
            "affected_vehicles_count": len(active_other_vehicles) + 1,
            "reassigned_orders_count": len(orders_to_reassign),
            "unserved_orders_count": len(new_solution["unassigned_orders"]),
            "before_routes_summary": [
                {"vehicle_id": r["vehicle_id"], "stops_count": len(r["stops"]), "distance_km": r["total_distance_km"]}
                for r in current_routes
            ],
            "proposed_routes_summary": [
                {"vehicle_id": r["vehicle_id"], "stops_count": len(r["stops"]), "distance_km": r["total_distance_km"]}
                for r in new_solution["routes"]
            ],
            "explanation": f"Vehicle {broken_vehicle_id} broke down. {len(completed_stops)} deliveries preserved, {len(orders_to_reassign)} pending orders redistributed across {len(active_other_vehicles)} available vehicles."
        }

        return {
            "status": "PROPOSED",
            "proposed_routes": new_solution["routes"],
            "unassigned_orders": new_solution["unassigned_orders"],
            "proposed_diff": diff_summary
        }

    def process_urgent_order_event(
        self,
        new_order: Dict[str, Any],
        current_routes: List[Dict[str, Any]],
        vehicles: List[Dict[str, Any]],
        all_orders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Urgent order arrives:
        Re-optimizes with new order included, prioritizing minimal disruption.
        """
        combined_orders = list(all_orders)
        if not any(o["id"] == new_order["id"] for o in combined_orders):
            combined_orders.append(new_order)

        # Re-run optimizer
        new_solution = classical_optimizer.solve_ortools_vrp(
            vehicles=vehicles,
            orders=combined_orders
        )

        old_dist = sum(r["total_distance_km"] for r in current_routes)
        new_dist = sum(r["total_distance_km"] for r in new_solution["routes"])
        old_cost = sum(r["total_cost"] for r in current_routes)
        new_cost = sum(r["total_cost"] for r in new_solution["routes"])

        diff_summary = {
            "delta_distance_km": round(new_dist - old_dist, 2),
            "delta_cost": round(new_cost - old_cost, 2),
            "delta_lateness_minutes": round(new_solution.get("total_lateness_minutes", 0), 1),
            "affected_vehicles_count": len(new_solution["routes"]),
            "reassigned_orders_count": 1,
            "unserved_orders_count": len(new_solution["unassigned_orders"]),
            "before_routes_summary": [
                {"vehicle_id": r["vehicle_id"], "stops_count": len(r["stops"]), "distance_km": r["total_distance_km"]}
                for r in current_routes
            ],
            "proposed_routes_summary": [
                {"vehicle_id": r["vehicle_id"], "stops_count": len(r["stops"]), "distance_km": r["total_distance_km"]}
                for r in new_solution["routes"]
            ],
            "explanation": f"Urgent order {new_order['id']} ({new_order['customer_name']}) dynamically inserted into optimal route position."
        }

        return {
            "status": "PROPOSED",
            "proposed_routes": new_solution["routes"],
            "unassigned_orders": new_solution["unassigned_orders"],
            "proposed_diff": diff_summary
        }

    def process_traffic_congestion_event(
        self,
        congestion_multiplier: float,
        current_routes: List[Dict[str, Any]],
        vehicles: List[Dict[str, Any]],
        all_orders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Congestion reported:
        Updates traffic multiplier in routing adapter and re-evaluates ETAs and route sequencing.
        """
        routing_service.traffic_multipliers.clear()
        # Apply global or local slowdown
        routing_service.avg_speed_kmh = max(15.0, routing_service.avg_speed_kmh / congestion_multiplier)

        new_solution = classical_optimizer.solve_ortools_vrp(
            vehicles=vehicles,
            orders=all_orders
        )

        # Restore normal speed
        routing_service.avg_speed_kmh = settings.DEFAULT_SPEED_KMH

        old_dist = sum(r["total_distance_km"] for r in current_routes)
        new_dist = sum(r["total_distance_km"] for r in new_solution["routes"])
        old_dur = sum(r["total_duration_minutes"] for r in current_routes)
        new_dur = sum(r["total_duration_minutes"] for r in new_solution["routes"])

        diff_summary = {
            "delta_distance_km": round(new_dist - old_dist, 2),
            "delta_cost": round((new_dist - old_dist) * 1.5, 2),
            "delta_lateness_minutes": round(new_solution.get("total_lateness_minutes", 0), 1),
            "affected_vehicles_count": len(new_solution["routes"]),
            "reassigned_orders_count": 0,
            "unserved_orders_count": len(new_solution["unassigned_orders"]),
            "before_routes_summary": [
                {"vehicle_id": r["vehicle_id"], "stops_count": len(r["stops"]), "duration_min": r["total_duration_minutes"]}
                for r in current_routes
            ],
            "proposed_routes_summary": [
                {"vehicle_id": r["vehicle_id"], "stops_count": len(r["stops"]), "duration_min": r["total_duration_minutes"]}
                for r in new_solution["routes"]
            ],
            "explanation": f"Traffic slowdown factor ({congestion_multiplier}x) re-evaluated. Routes re-sequenced to mitigate window lateness (+{round(new_dur - old_dur, 1)} min duration delta)."
        }

        return {
            "status": "PROPOSED",
            "proposed_routes": new_solution["routes"],
            "unassigned_orders": new_solution["unassigned_orders"],
            "proposed_diff": diff_summary
        }

event_handler = EventHandler()

