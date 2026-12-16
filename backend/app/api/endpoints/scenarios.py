from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import OrderModel, VehicleModel, RouteModel, OperationalEventModel
from backend.app.services.seed_data import get_scenario_data
from backend.app.services.classical_optimizer import classical_optimizer
from backend.app.services.event_handler import event_handler

router = APIRouter()

SCENARIOS = [
    {
        "id": "SCENARIO_A",
        "name": "Scenario A: Basic Delivery Optimization",
        "description": "1 depot, 2 vehicles, 6 customers. Demonstrates multi-vehicle capacity-aware routing.",
        "badge": "Classical Baseline"
    },
    {
        "id": "SCENARIO_B",
        "name": "Scenario B: Full Delivery Day (30 Customers)",
        "description": "1 depot, 3 vehicles, 30 customers with tight time windows and priority weighting.",
        "badge": "Operational Scale"
    },
    {
        "id": "SCENARIO_C",
        "name": "Scenario C: Quantum Optimization Subproblem",
        "description": "Extracts 4-location sub-tour, formulates 16-qubit QUBO, executes QAOA on Qiskit Aer.",
        "badge": "Quantum Lab"
    },
    {
        "id": "SCENARIO_D",
        "name": "Scenario D: Vehicle Breakdown & Redistribution",
        "description": "Simulates mid-shift failure of VEH-01, redistributing remaining deliveries across available fleet.",
        "badge": "Adaptive Re-routing"
    },
    {
        "id": "SCENARIO_E",
        "name": "Scenario E: Dynamic Urgent Order Insertion",
        "description": "Injects critical medical package into active routes, minimizing total detour and latency.",
        "badge": "Dynamic Events"
    },
    {
        "id": "SCENARIO_F",
        "name": "Scenario F: Urban Traffic Congestion Disruption",
        "description": "Simulates 2.5x traffic slowdown on key arteries and re-evaluates schedules to prevent SLA breach.",
        "badge": "Traffic Simulation"
    }
]

@router.get("")
def list_scenarios():
    return SCENARIOS

@router.post("/{scenario_id}/load")
def load_and_execute_scenario(scenario_id: str, db: Session = Depends(get_db)):
    """
    1-Click demonstration runner that loads specified scenario data,
    resets the database state cleanly, runs the appropriate optimization or disruption workflow,
    and returns immediate visual results.
    """
    data = get_scenario_data(scenario_id)

    # 1. Reset orders and vehicles
    db.query(RouteModel).delete()
    db.query(OrderModel).delete()
    db.query(VehicleModel).delete()

    for v in data["vehicles"]:
        db.add(VehicleModel(**v))

    for o in data["orders"]:
        db.add(OrderModel(**o, status="pending"))

    db.commit()

    vehicles = [v.__dict__ for v in db.query(VehicleModel).all()]
    orders = [o.__dict__ for o in db.query(OrderModel).all()]

    # 2. Run initial optimization
    opt_res = classical_optimizer.solve_ortools_vrp(vehicles, orders)

    # Save initial routes
    for r in opt_res["routes"]:
        db_r = RouteModel(
            id=r["id"],
            vehicle_id=r["vehicle_id"],
            stops_data=r["stops"],
            total_distance_km=r["total_distance_km"],
            total_duration_minutes=r["total_duration_minutes"],
            total_cost=r["total_cost"],
            total_demand=r["total_demand"],
            status="active",
            algorithm_used=r["algorithm_used"],
            version=1
        )
        db.add(db_r)
        for s in r["stops"]:
            if s["stop_type"] == "delivery" and s["order_id"]:
                db_o = db.query(OrderModel).filter(OrderModel.id == s["order_id"]).first()
                if db_o:
                    db_o.status = "assigned"
                    db_o.assigned_vehicle_id = r["vehicle_id"]
                    db_o.assigned_route_id = r["id"]
                    db_o.sequence_index = s["sequence_index"]
                    db_o.planned_eta = s["arrival_time_minute"]
    db.commit()

    # 3. Handle Disruption Scenarios (D, E, F)
    event_result = None
    if scenario_id == "SCENARIO_D":
        # Vehicle Breakdown
        broken_id = data.get("broken_vehicle_id", "VEH-01")
        routes_list = [r.__dict__ for r in db.query(RouteModel).all()]
        for r in routes_list:
            r["stops"] = r["stops_data"]
        event_result = event_handler.process_breakdown_event(broken_id, routes_list, vehicles, orders)

    elif scenario_id == "SCENARIO_E":
        # Urgent order
        urgent_ord = data.get("urgent_order")
        routes_list = [r.__dict__ for r in db.query(RouteModel).all()]
        for r in routes_list:
            r["stops"] = r["stops_data"]
        event_result = event_handler.process_urgent_order_event(urgent_ord, routes_list, vehicles, orders)

    elif scenario_id == "SCENARIO_F":
        # Traffic delay
        factor = data.get("traffic_delay_factor", 2.5)
        routes_list = [r.__dict__ for r in db.query(RouteModel).all()]
        for r in routes_list:
            r["stops"] = r["stops_data"]
        event_result = event_handler.process_traffic_congestion_event(factor, routes_list, vehicles, orders)

    return {
        "scenario_id": scenario_id,
        "name": data["name"],
        "description": data["description"],
        "initial_optimization": {
            "total_orders": opt_res["total_orders"],
            "assigned_orders": opt_res["assigned_orders"],
            "total_distance_km": opt_res["total_distance_km"],
            "total_cost": opt_res["total_cost"],
            "routes_count": len(opt_res["routes"])
        },
        "disruption_result": event_result
    }

