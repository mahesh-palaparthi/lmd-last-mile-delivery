from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import RouteModel, VehicleModel
from backend.app.schemas.route import RouteResponse

router = APIRouter()

@router.get("", response_model=List[RouteResponse])
def list_routes(db: Session = Depends(get_db)):
    db_routes = db.query(RouteModel).all()
    results = []
    for r in db_routes:
        veh = db.query(VehicleModel).filter(VehicleModel.id == r.vehicle_id).first()
        results.append({
            "id": r.id,
            "vehicle_id": r.vehicle_id,
            "vehicle_name": veh.name if veh else None,
            "vehicle_type": veh.vehicle_type if veh else None,
            "stops": r.stops_data,
            "total_distance_km": r.total_distance_km,
            "total_duration_minutes": r.total_duration_minutes,
            "total_cost": r.total_cost,
            "total_demand": r.total_demand,
            "status": r.status,
            "algorithm_used": r.algorithm_used,
            "version": r.version,
            "created_at": r.created_at
        })
    return results

@router.get("/{route_id}", response_model=RouteResponse)
def get_route(route_id: str, db: Session = Depends(get_db)):
    r = db.query(RouteModel).filter(RouteModel.id == route_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Route not found")
    veh = db.query(VehicleModel).filter(VehicleModel.id == r.vehicle_id).first()
    return {
        "id": r.id,
        "vehicle_id": r.vehicle_id,
        "vehicle_name": veh.name if veh else None,
        "vehicle_type": veh.vehicle_type if veh else None,
        "stops": r.stops_data,
        "total_distance_km": r.total_distance_km,
        "total_duration_minutes": r.total_duration_minutes,
        "total_cost": r.total_cost,
        "total_demand": r.total_demand,
        "status": r.status,
        "algorithm_used": r.algorithm_used,
        "version": r.version,
        "created_at": r.created_at
    }

@router.post("/clear", status_code=204)
def clear_routes(db: Session = Depends(get_db)):
    db.query(RouteModel).delete()
    db.commit()
    return None

