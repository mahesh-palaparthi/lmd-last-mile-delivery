from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class DashboardKPIs(BaseModel):
    total_orders: int
    pending_orders: int
    in_transit_orders: int
    delivered_orders: int
    delayed_orders: int
    unassigned_orders: int
    active_vehicles: int
    available_vehicles: int
    maintenance_vehicles: int
    total_distance_km: float
    total_operating_cost: float
    on_time_delivery_rate_pct: float
    fleet_utilization_pct: float
    active_routes_count: int
    pending_disruptions_count: int
    quantum_experiments_count: int

class VehicleUtilizationItem(BaseModel):
    vehicle_id: str
    vehicle_name: str
    capacity_used: float
    capacity_total: float
    utilization_pct: float
    distance_km: float
    shift_duration_minutes: float

class FleetAnalyticsResponse(BaseModel):
    kpis: DashboardKPIs
    vehicle_utilizations: List[VehicleUtilizationItem]
    hourly_delivery_profile: List[Dict[str, Any]]
    cost_breakdown: Dict[str, float]

