import pytest
from backend.app.services.hybrid_orchestrator import hybrid_orchestrator
from backend.app.services.event_handler import event_handler
from backend.app.services.seed_data import DEFAULT_VEHICLES, DEFAULT_ORDERS
from backend.app.services.classical_optimizer import classical_optimizer

def test_hybrid_orchestrator_execution():
    vehicles = DEFAULT_VEHICLES[:2]
    orders = DEFAULT_ORDERS[:6]

    res = hybrid_orchestrator.solve_hybrid(vehicles, orders, time_limit_seconds=2)
    assert res["status"] == "SUCCESS"
    assert "hybrid_audit" in res
    assert res["hybrid_audit"]["decision"] in ["ACCEPTED", "RETAINED_CLASSICAL"]
    assert res["assigned_orders"] > 0

def test_vehicle_breakdown_event():
    vehicles = DEFAULT_VEHICLES
    orders = DEFAULT_ORDERS[:10]

    # First get initial plan
    init_plan = classical_optimizer.solve_ortools_vrp(vehicles, orders)
    current_routes = init_plan["routes"]

    # Trigger breakdown on first vehicle
    broken_id = current_routes[0]["vehicle_id"]
    res = event_handler.process_breakdown_event(broken_id, current_routes, vehicles, orders)

    assert res["status"] == "PROPOSED"
    assert "proposed_diff" in res
    diff = res["proposed_diff"]
    assert diff["reassigned_orders_count"] > 0
    assert diff["affected_vehicles_count"] >= 2

def test_urgent_order_insertion():
    vehicles = DEFAULT_VEHICLES[:2]
    orders = DEFAULT_ORDERS[:6]
    init_plan = classical_optimizer.solve_ortools_vrp(vehicles, orders)

    urgent_order = {
        "id": "ORD-URGENT-TEST",
        "customer_name": "Emergency Donor",
        "address": "400 16th St",
        "latitude": 37.766,
        "longitude": -122.408,
        "demand": 2.0,
        "priority": "urgent",
        "time_window_start": 30,
        "time_window_end": 120,
        "service_duration": 10
    }

    res = event_handler.process_urgent_order_event(urgent_order, init_plan["routes"], vehicles, orders)
    assert res["status"] == "PROPOSED"
    assert res["proposed_diff"]["reassigned_orders_count"] == 1

