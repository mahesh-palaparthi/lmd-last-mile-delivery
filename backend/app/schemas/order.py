from typing import Literal, Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class OrderBase(BaseModel):
    id: str = Field(..., description="Unique Order ID, e.g. ORD-001")
    customer_name: str
    address: str
    latitude: float
    longitude: float
    demand: float = Field(default=1.0, gt=0)
    priority: Literal["normal", "high", "urgent"] = "normal"
    time_window_start: int = Field(default=0, ge=0)
    time_window_end: int = Field(default=480, ge=0)
    service_duration: int = Field(default=10, ge=0)
    delivery_note: Optional[str] = None

class OrderCreate(OrderBase):
    pass

class OrderUpdate(BaseModel):
    customer_name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    demand: Optional[float] = Field(default=None, gt=0)
    priority: Optional[Literal["normal", "high", "urgent"]] = None
    time_window_start: Optional[int] = Field(default=None, ge=0)
    time_window_end: Optional[int] = Field(default=None, ge=0)
    service_duration: Optional[int] = Field(default=None, ge=0)
    status: Optional[Literal["pending", "assigned", "in_transit", "delivered", "failed", "cancelled"]] = None
    assigned_vehicle_id: Optional[str] = None
    delivery_note: Optional[str] = None

class OrderResponse(OrderBase):
    model_config = ConfigDict(from_attributes=True)

    status: str
    assigned_vehicle_id: Optional[str] = None
    assigned_route_id: Optional[str] = None
    sequence_index: Optional[int] = None
    planned_eta: Optional[int] = None
    actual_arrival: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class OrderImportResponse(BaseModel):
    orders: list[OrderResponse]
    imported_count: int
    skipped_count: int
    warnings: list[str]
