import pytest
from backend.app.services.classical_optimizer import classical_optimizer
from backend.app.services.seed_data import DEFAULT_VEHICLES, DEFAULT_ORDERS

def test_nearest_neighbor_solver():
    vehicles = DEFAULT_VEHICLES[:2]
    orders = DEFAULT_ORDERS[:6]

    res = classical_optimizer.solve_nearest_neighbor(vehicles, orders)
    assert res["status"] == "SUCCESS"
    assert res["assigned_orders"] > 0
    assert len(res["routes"]) > 0
    assert res["total_distance_km"] > 0.0
    assert res["total_cost"] > 0.0

def test_ortools_guided_local_search():
    vehicles = DEFAULT_VEHICLES
    orders = DEFAULT_ORDERS[:15]

    res = classical_optimizer.solve_ortools_vrp(vehicles, orders, time_limit_seconds=3)
    assert res["status"] == "SUCCESS"
    assert res["assigned_orders"] == 15
    assert res["unassigned_count"] == 0
    assert len(res["routes"]) >= 1

    # Check that route stops start and end at depot and respect capacities
    veh_map = {v["id"]: v["capacity"] for v in vehicles}
    for r in res["routes"]:
        assert r["stops"][0]["stop_type"] == "depot_start"
        assert r["stops"][-1]["stop_type"] == "depot_end"
        max_cap = veh_map.get(r["vehicle_id"], 60.0)
        assert r["total_demand"] <= max_cap + 0.1

def test_independent_objective_evaluator():
    routes = [{
        "total_distance_km": 100.0,
        "total_duration_minutes": 120.0,
        "total_cost": 150.0,
        "stops": [{"lateness_minute": 10}, {"lateness_minute": 0}]
    }]
    unassigned = [{"id": "U1"}]
    metrics = classical_optimizer.evaluate_solution_objective(routes, unassigned)
    
    # J = wd*D (1*100) + wt*T (0.5*120=60) + wc*C (1*150) + wl*L (5*10=50) + wu*U (500*1=500) = 860
    assert metrics["objective_value"] == 860.0
    assert metrics["total_distance_km"] == 100.0
    assert metrics["total_cost"] == 150.0
    assert metrics["unassigned_count"] == 1
