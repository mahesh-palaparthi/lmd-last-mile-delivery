import time
import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import (
    OperationalEventModel,
    RouteModel,
    VehicleModel,
    OrderModel,
    AuditLogModel
)
from backend.app.schemas.event import (
    OperationalEventCreate,
    OperationalEventResponse,
    EventResolutionRequest
)
from backend.app.services.event_handler import event_handler
from backend.app.services.seed_data import DEFAULT_ORDERS

router = APIRouter()

@router.get("", response_model=List[OperationalEventResponse])
def list_events(status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(OperationalEventModel)
    if status:
        query = query.filter(OperationalEventModel.status == status)
    return query.order_by(OperationalEventModel.created_at.desc()).all()

@router.post("", response_model=OperationalEventResponse, status_code=201)
def trigger_operational_event(evt_in: OperationalEventCreate, db: Session = Depends(get_db)):
    """
    Ingests an operational disruption:
    1. Validates event parameters.
    2. Gathers current routes, vehicles, orders.
    3. Calculates proposed plan and diff.
    4. Saves event in 'pending_review' status for dispatcher action.
    """
    current_routes = []
    for r in db.query(RouteModel).all():
        current_routes.append({
            "id": r.id,
            "vehicle_id": r.vehicle_id,
            "stops": r.stops_data,
            "total_distance_km": r.total_distance_km,
            "total_duration_minutes": r.total_duration_minutes,
            "total_cost": r.total_cost,
            "total_demand": r.total_demand,
            "version": r.version
        })

    vehicles = [v.__dict__ for v in db.query(VehicleModel).all()]
    orders = [o.__dict__ for o in db.query(OrderModel).all()]

    diff_data = None
    proposed_routes_cache = None

    if evt_in.event_type == "vehicle_breakdown":
        veh_id = evt_in.affected_vehicle_id or (vehicles[0]["id"] if vehicles else "VEH-01")
        res = event_handler.process_breakdown_event(veh_id, current_routes, vehicles, orders)
        if "error" in res:
            raise HTTPException(status_code=400, detail=res["error"])
        diff_data = res["proposed_diff"]
        proposed_routes_cache = res["proposed_routes"]

    elif evt_in.event_type == "urgent_delivery":
        new_order_data = (evt_in.payload or {}).get("order") or {
            "id": f"ORD-URGENT-{int(time.time()%1000)}",
            "customer_name": "Emergency Medical Center",
            "address": "900 Potrero Ave",
            "latitude": 37.7550,
            "longitude": -122.4050,
            "demand": 3.0,
            "priority": "urgent",
            "time_window_start": 30,
            "time_window_end": 120,
            "service_duration": 10
        }
        res = event_handler.process_urgent_order_event(new_order_data, current_routes, vehicles, orders)
        diff_data = res["proposed_diff"]
        proposed_routes_cache = res["proposed_routes"]

    elif evt_in.event_type == "traffic_congestion":
        factor = float((evt_in.payload or {}).get("delay_factor", 2.0))
        res = event_handler.process_traffic_congestion_event(factor, current_routes, vehicles, orders)
        diff_data = res["proposed_diff"]
        proposed_routes_cache = res["proposed_routes"]

    else:
        # Default placeholder diff for simulation
        diff_data = {
            "delta_distance_km": 0.0,
            "delta_cost": 0.0,
            "delta_lateness_minutes": 0.0,
            "affected_vehicles_count": 1,
            "reassigned_orders_count": 0,
            "unserved_orders_count": 0,
            "before_routes_summary": [],
            "proposed_routes_summary": [],
            "explanation": f"Event '{evt_in.title}' registered."
        }

    event_id = f"EVT-{int(time.time()*1000)}"
    db_event = OperationalEventModel(
        id=event_id,
        event_type=evt_in.event_type,
        title=evt_in.title,
        description=evt_in.description,
        status="pending_review",
        affected_vehicle_id=evt_in.affected_vehicle_id,
        affected_order_id=evt_in.affected_order_id,
        payload={
            **(evt_in.payload or {}),
            "proposed_routes": proposed_routes_cache
        },
        proposed_diff=diff_data
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

@router.post("/{event_id}/resolve", response_model=OperationalEventResponse)
def resolve_operational_event(event_id: str, res_in: EventResolutionRequest, db: Session = Depends(get_db)):
    """
    Approve or reject a proposed re-optimization plan.
    On approval:
    - Persists proposed routes into the active RouteModel.
    - Updates order assignment tables.
    - Records audit history.
    """
    db_event = db.query(OperationalEventModel).filter(OperationalEventModel.id == event_id).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Operational event not found.")

    if db_event.status != "pending_review":
        raise HTTPException(status_code=400, detail=f"Event is already {db_event.status}.")

    if res_in.action == "approve":
        db_event.status = "approved"
        db_event.resolved_at = datetime.datetime.utcnow()

        # If breakdown event, update vehicle status to breakdown
        if db_event.event_type == "vehicle_breakdown" and db_event.affected_vehicle_id:
            broken_v = db.query(VehicleModel).filter(VehicleModel.id == db_event.affected_vehicle_id).first()
            if broken_v:
                broken_v.status = "breakdown"

        # Apply proposed routes if stored
        proposed_routes = (db_event.payload or {}).get("proposed_routes")
        if proposed_routes:
            db.query(RouteModel).delete()
            for r in proposed_routes:
                new_r = RouteModel(
                    id=r["id"],
                    vehicle_id=r["vehicle_id"],
                    stops_data=r["stops"],
                    total_distance_km=r["total_distance_km"],
                    total_duration_minutes=r["total_duration_minutes"],
                    total_cost=r["total_cost"],
                    total_demand=r["total_demand"],
                    status="active",
                    algorithm_used=r["algorithm_used"],
                    version=r.get("version", 1) + 1
                )
                db.add(new_r)

                for s in r["stops"]:
                    if s["stop_type"] == "delivery" and s["order_id"]:
                        db_o = db.query(OrderModel).filter(OrderModel.id == s["order_id"]).first()
                        if db_o:
                            db_o.assigned_vehicle_id = r["vehicle_id"]
                            db_o.assigned_route_id = r["id"]
                            db_o.sequence_index = s["sequence_index"]
                            db_o.planned_eta = s["arrival_time_minute"]

        # Audit log
        db.add(AuditLogModel(
            actor="Dispatcher",
            action="APPROVE_RE_OPTIMIZATION",
            entity_type="OperationalEvent",
            entity_id=event_id,
            details={"comment": res_in.comment, "event_type": db_event.event_type}
        ))

    elif res_in.action == "reject":
        db_event.status = "rejected"
        db_event.resolved_at = datetime.datetime.utcnow()
        db.add(AuditLogModel(
            actor="Dispatcher",
            action="REJECT_RE_OPTIMIZATION",
            entity_type="OperationalEvent",
            entity_id=event_id,
            details={"comment": res_in.comment}
        ))
    else:
        raise HTTPException(status_code=400, detail="Invalid action. Use 'approve' or 'reject'.")

    db.commit()
    db.refresh(db_event)
    return db_event

