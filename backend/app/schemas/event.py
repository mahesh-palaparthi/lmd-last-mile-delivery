from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class OperationalEventCreate(BaseModel):
    event_type: str # vehicle_breakdown, urgent_delivery, traffic_congestion, road_closure, failed_delivery
    title: str
    description: Optional[str] = None
    affected_vehicle_id: Optional[str] = None
    affected_order_id: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None # e.g. delay factor, new order details, breakdown location

class PlanDiffSummary(BaseModel):
    delta_distance_km: float
    delta_cost: float
    delta_lateness_minutes: float
    affected_vehicles_count: int
    reassigned_orders_count: int
    unserved_orders_count: int
    before_routes_summary: List[Dict[str, Any]]
    proposed_routes_summary: List[Dict[str, Any]]
    explanation: str

class OperationalEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    event_type: str
    title: str
    description: Optional[str] = None
    status: str # pending_review, approved, rejected, applied
    affected_vehicle_id: Optional[str] = None
    affected_order_id: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None
    proposed_diff: Optional[PlanDiffSummary] = None
    created_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

class EventResolutionRequest(BaseModel):
    action: str # "approve" or "reject"
    comment: Optional[str] = None
