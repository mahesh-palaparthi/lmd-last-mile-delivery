from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class VehicleBase(BaseModel):
    id: str = Field(..., description="Unique Vehicle ID, e.g. VEH-01")
    name: str
    vehicle_type: str = "Electric Van"
    capacity: float = 50.0
    depot_latitude: float = 37.7749
    depot_longitude: float = -122.4194
    end_depot_latitude: float = 37.7749
    end_depot_longitude: float = -122.4194
    shift_start_minute: int = 0
    shift_end_minute: int = 480
    driver_name: str = "John Doe"
    status: str = "available" # available, in_transit, maintenance, breakdown
    operating_cost_per_km: float = 1.50
    fixed_start_cost: float = 25.0
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None

class VehicleCreate(VehicleBase):
    pass

class VehicleUpdate(BaseModel):
    name: Optional[str] = None
    vehicle_type: Optional[str] = None
    capacity: Optional[float] = None
    depot_latitude: Optional[float] = None
    depot_longitude: Optional[float] = None
    end_depot_latitude: Optional[float] = None
    end_depot_longitude: Optional[float] = None
    shift_start_minute: Optional[int] = None
    shift_end_minute: Optional[int] = None
    driver_name: Optional[str] = None
    status: Optional[str] = None
    operating_cost_per_km: Optional[float] = None
    fixed_start_cost: Optional[float] = None
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None

class VehicleResponse(VehicleBase):
    model_config = ConfigDict(from_attributes=True)

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
