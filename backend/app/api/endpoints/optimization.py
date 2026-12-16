import time
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import OrderModel, VehicleModel, RouteModel, OptimizationRunModel
from backend.app.schemas.optimization import (
    OptimizationRequest,
    OptimizationResponse,
    BaselineComparisonResponse,
    BaselineComparisonItem
)
from backend.app.services.classical_optimizer import classical_optimizer
from backend.app.services.hybrid_orchestrator import hybrid_orchestrator

router = APIRouter()

@router.post("/run", response_model=OptimizationResponse)
def run_optimization(req: OptimizationRequest, db: Session = Depends(get_db)):
    # 1. Fetch vehicles
    veh_query = db.query(VehicleModel).filter(VehicleModel.status != "breakdown")
    if req.vehicle_ids:
        veh_query = veh_query.filter(VehicleModel.id.in_(req.vehicle_ids))
    vehicles = [v.__dict__ for v in veh_query.all()]

    if not vehicles:
        raise HTTPException(status_code=400, detail="No available vehicles found for optimization.")

    # 2. Fetch orders
    ord_query = db.query(OrderModel).filter(OrderModel.status.in_(["pending", "assigned", "in_transit"]))
    if req.order_ids:
        ord_query = ord_query.filter(OrderModel.id.in_(req.order_ids))
    orders = [o.__dict__ for o in ord_query.all()]

    if not orders:
        raise HTTPException(status_code=400, detail="No pending orders found to optimize.")

    # 3. Execute Solver
    start_t = time.time()
    if req.algorithm == "NearestNeighbor":
        result = classical_optimizer.solve_nearest_neighbor(
            vehicles=vehicles, orders=orders, weights=req.objective_weights
        )
    elif req.algorithm == "Hybrid-QAOA":
        result = hybrid_orchestrator.solve_hybrid(
            vehicles=vehicles, orders=orders,
            time_limit_seconds=req.time_limit_seconds,
            weights=req.objective_weights
        )
    else: # Default OR-Tools
        result = classical_optimizer.solve_ortools_vrp(
            vehicles=vehicles, orders=orders,
            time_limit_seconds=req.time_limit_seconds,
            weights=req.objective_weights
        )

    run_id = f"RUN-{int(time.time()*1000)}"

    # 4. Save/Update Routes in DB
    # Clear previous active routes
    db.query(RouteModel).delete()
    for r in result["routes"]:
        new_route_db = RouteModel(
            id=r["id"],
            vehicle_id=r["vehicle_id"],
            stops_data=r["stops"],
            total_distance_km=r["total_distance_km"],
            total_duration_minutes=r["total_duration_minutes"],
            total_cost=r["total_cost"],
            total_demand=r["total_demand"],
            status="active",
            algorithm_used=r["algorithm_used"],
            version=r.get("version", 1)
        )
        db.add(new_route_db)

        # Update order assignments and ETAs
        for s in r["stops"]:
            if s["stop_type"] == "delivery" and s["order_id"]:
                db_ord = db.query(OrderModel).filter(OrderModel.id == s["order_id"]).first()
                if db_ord:
                    db_ord.status = "assigned"
                    db_ord.assigned_vehicle_id = r["vehicle_id"]
                    db_ord.assigned_route_id = r["id"]
                    db_ord.sequence_index = s["sequence_index"]
                    db_ord.planned_eta = s["arrival_time_minute"]

    # Mark unassigned orders
    for u_id in result["unassigned_order_ids"]:
        db_ord = db.query(OrderModel).filter(OrderModel.id == u_id).first()
        if db_ord:
            db_ord.status = "pending"
            db_ord.assigned_vehicle_id = None
            db_ord.assigned_route_id = None

    # 5. Persist Optimization Run Record
    opt_run = OptimizationRunModel(
        id=run_id,
        algorithm=result["algorithm"],
        total_orders=result["total_orders"],
        assigned_orders=result["assigned_orders"],
        unassigned_orders=result["unassigned_count"],
        active_vehicles=result["active_vehicles"],
        total_distance_km=result["total_distance_km"],
        total_duration_minutes=result["total_duration_minutes"],
        total_cost=result["total_cost"],
        total_lateness_minutes=result["total_lateness_minutes"],
        objective_value=result["objective_value"],
        execution_time_ms=result["execution_time_ms"],
        status=result["status"],
        config_snapshot={
            "algorithm": req.algorithm,
            "weights": req.objective_weights
        }
    )
    db.add(opt_run)
    db.commit()

    return {
        "run_id": run_id,
        "algorithm": result["algorithm"],
        "status": result["status"],
        "total_orders": result["total_orders"],
        "assigned_orders": result["assigned_orders"],
        "unassigned_orders": result["unassigned_count"],
        "unassigned_order_ids": result["unassigned_order_ids"],
        "active_vehicles": result["active_vehicles"],
        "total_distance_km": result["total_distance_km"],
        "total_duration_minutes": result["total_duration_minutes"],
        "total_cost": result["total_cost"],
        "total_lateness_minutes": result["total_lateness_minutes"],
        "objective_value": result["objective_value"],
        "execution_time_ms": result["execution_time_ms"],
        "routes": result["routes"],
        "explanation": result.get("explanation", f"Optimization finished with {len(result['routes'])} routes.")
    }

@router.get("/baseline-comparison", response_model=BaselineComparisonResponse)
def compare_solvers(db: Session = Depends(get_db)):
    """
    Runs Nearest Neighbor baseline vs OR-Tools Guided Local Search
    on the current database state to provide a fair, rigorous comparison.
    """
    vehicles = [v.__dict__ for v in db.query(VehicleModel).filter(VehicleModel.status != "breakdown").all()]
    orders = [o.__dict__ for o in db.query(OrderModel).all()]

    if not vehicles or not orders:
        raise HTTPException(status_code=400, detail="Insufficient data for solver comparison.")

    # 1. Nearest Neighbor
    nn_res = classical_optimizer.solve_nearest_neighbor(vehicles, orders)
    nn_item = BaselineComparisonItem(
        algorithm="Nearest Neighbor Baseline",
        distance_km=nn_res["total_distance_km"],
        duration_minutes=nn_res["total_duration_minutes"],
        cost=nn_res["total_cost"],
        lateness_minutes=nn_res["total_lateness_minutes"],
        unserved_count=nn_res["unassigned_count"],
        execution_time_ms=nn_res["execution_time_ms"],
        objective_value=nn_res["objective_value"]
    )

    # 2. OR-Tools
    ortools_res = classical_optimizer.solve_ortools_vrp(vehicles, orders, time_limit_seconds=5)
    ortools_item = BaselineComparisonItem(
        algorithm="OR-Tools Guided Local Search",
        distance_km=ortools_res["total_distance_km"],
        duration_minutes=ortools_res["total_duration_minutes"],
        cost=ortools_res["total_cost"],
        lateness_minutes=ortools_res["total_lateness_minutes"],
        unserved_count=ortools_res["unassigned_count"],
        execution_time_ms=ortools_res["execution_time_ms"],
        objective_value=ortools_res["objective_value"]
    )

    dist_imp = 0.0
    cost_imp = 0.0
    if nn_item.distance_km > 0:
        dist_imp = round(((nn_item.distance_km - ortools_item.distance_km) / nn_item.distance_km) * 100.0, 1)
    if nn_item.cost > 0:
        cost_imp = round(((nn_item.cost - ortools_item.cost) / nn_item.cost) * 100.0, 1)

    return BaselineComparisonResponse(
        baseline_nearest_neighbor=nn_item,
        primary_ortools=ortools_item,
        distance_improvement_pct=dist_imp,
        cost_improvement_pct=cost_imp
    )

@router.get("/runs")
def list_optimization_runs(limit: int = 10, db: Session = Depends(get_db)):
    return db.query(OptimizationRunModel).order_by(OptimizationRunModel.timestamp.desc()).limit(limit).all()

