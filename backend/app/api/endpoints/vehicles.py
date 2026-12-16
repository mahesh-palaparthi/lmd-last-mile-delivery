from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import VehicleModel
from backend.app.schemas.vehicle import VehicleCreate, VehicleUpdate, VehicleResponse
from backend.app.services.seed_data import DEFAULT_VEHICLES

router = APIRouter()

@router.get("", response_model=List[VehicleResponse])
def list_vehicles(
    status: Optional[str] = None,
    vehicle_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(VehicleModel)
    if status:
        query = query.filter(VehicleModel.status == status)
    if vehicle_type:
        query = query.filter(VehicleModel.vehicle_type == vehicle_type)
    return query.all()

@router.post("", response_model=VehicleResponse, status_code=201)
def create_vehicle(veh_in: VehicleCreate, db: Session = Depends(get_db)):
    existing = db.query(VehicleModel).filter(VehicleModel.id == veh_in.id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Vehicle ID '{veh_in.id}' already exists.")

    db_veh = VehicleModel(**veh_in.model_dump())
    db.add(db_veh)
    db.commit()
    db.refresh(db_veh)
    return db_veh

@router.get("/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(vehicle_id: str, db: Session = Depends(get_db)):
    veh = db.query(VehicleModel).filter(VehicleModel.id == vehicle_id).first()
    if not veh:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return veh

@router.put("/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(vehicle_id: str, veh_in: VehicleUpdate, db: Session = Depends(get_db)):
    veh = db.query(VehicleModel).filter(VehicleModel.id == vehicle_id).first()
    if not veh:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    update_data = veh_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(veh, field, value)

    db.commit()
    db.refresh(veh)
    return veh

@router.delete("/{vehicle_id}", status_code=204)
def delete_vehicle(vehicle_id: str, db: Session = Depends(get_db)):
    veh = db.query(VehicleModel).filter(VehicleModel.id == vehicle_id).first()
    if not veh:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    db.delete(veh)
    db.commit()
    return None

@router.post("/reset-defaults", response_model=List[VehicleResponse])
def reset_default_vehicles(db: Session = Depends(get_db)):
    db.query(VehicleModel).delete()
    for v in DEFAULT_VEHICLES:
        db.add(VehicleModel(**v))
    db.commit()
    return db.query(VehicleModel).all()

