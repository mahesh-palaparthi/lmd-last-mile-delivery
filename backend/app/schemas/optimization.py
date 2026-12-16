from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from backend.app.schemas.route import RouteResponse

class OptimizationRequest(BaseModel):
    algorithm: str = "OR-Tools" # "NearestNeighbor", "OR-Tools", "Hybrid-QAOA"
    vehicle_ids: Optional[List[str]] = None
    order_ids: Optional[List[str]] = None
    time_limit_seconds: int = 10
    objective_weights: Optional[Dict[str, float]] = None # wd, wt, wc, wl, wu, wr
    enforce_time_windows: bool = True
    enforce_capacity: bool = True

class OptimizationResponse(BaseModel):
    run_id: str
    algorithm: str
    status: str
    total_orders: int
    assigned_orders: int
    unassigned_orders: int
    unassigned_order_ids: List[str] = []
    active_vehicles: int
    total_distance_km: float
    total_duration_minutes: float
    total_cost: float
    total_lateness_minutes: float
    objective_value: float
    execution_time_ms: float
    routes: List[RouteResponse]
    explanation: str

class BaselineComparisonItem(BaseModel):
    algorithm: str
    distance_km: float
    duration_minutes: float
    cost: float
    lateness_minutes: float
    unserved_count: int
    execution_time_ms: float
    objective_value: float

class BaselineComparisonResponse(BaseModel):
    baseline_nearest_neighbor: BaselineComparisonItem
    primary_ortools: BaselineComparisonItem
    hybrid_qaoa: Optional[BaselineComparisonItem] = None
    distance_improvement_pct: float
    cost_improvement_pct: float

