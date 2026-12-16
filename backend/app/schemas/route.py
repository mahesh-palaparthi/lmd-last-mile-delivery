from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class RouteStop(BaseModel):
    sequence_index: int
    order_id: Optional[str] = None # None if start or end depot
    stop_type: str = "delivery" # "depot_start", "delivery", "depot_end"
    customer_name: Optional[str] = None
    address: Optional[str] = None
    latitude: float
    longitude: float
    demand: float = 0.0
    accumulated_load: float = 0.0
    time_window_start: Optional[int] = None
    time_window_end: Optional[int] = None
    arrival_time_minute: int
    departure_time_minute: int
    service_duration_minute: int = 0
    distance_from_prev_km: float = 0.0
    lateness_minute: int = 0
    status: str = "pending" # pending, completed, delayed, failed

class RouteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    vehicle_id: str
    vehicle_name: Optional[str] = None
    vehicle_type: Optional[str] = None
    stops: List[RouteStop]
    total_distance_km: float
    total_duration_minutes: float
    total_cost: float
    total_demand: float
    status: str
    algorithm_used: str
    version: int
    created_at: Optional[datetime] = None
