from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import OrderModel, VehicleModel, RouteModel, OperationalEventModel, QuantumExperimentModel
from backend.app.schemas.analytics import FleetAnalyticsResponse, DashboardKPIs, VehicleUtilizationItem

router = APIRouter()

@router.get("", response_model=FleetAnalyticsResponse)
def get_analytics(db: Session = Depends(get_db)):
    orders = db.query(OrderModel).all()
    vehicles = db.query(VehicleModel).all()
    routes = db.query(RouteModel).all()
    events = db.query(OperationalEventModel).all()
    quantum_exps = db.query(QuantumExperimentModel).all()

    total_orders = len(orders)
    pending_orders = sum(1 for o in orders if o.status == "pending")
    in_transit_orders = sum(1 for o in orders if o.status in ["assigned", "in_transit"])
    delivered_orders = sum(1 for o in orders if o.status == "delivered")
    delayed_orders = sum(1 for o in orders if (o.planned_eta or 0) > o.time_window_end)
    unassigned_orders = sum(1 for o in orders if o.assigned_vehicle_id is None)

    active_vehicles = len(routes)
    available_vehicles = sum(1 for v in vehicles if v.status == "available")
    maintenance_vehicles = sum(1 for v in vehicles if v.status in ["breakdown", "maintenance"])

    total_dist = sum(r.total_distance_km for r in routes)
    total_cost = sum(r.total_cost for r in routes)

    # On-time delivery rate
    on_time_count = max(0, total_orders - delayed_orders)
    on_time_rate = round((on_time_count / total_orders * 100.0), 1) if total_orders > 0 else 100.0

    # Fleet utilization
    total_capacity = sum(v.capacity for v in vehicles)
    used_capacity = sum(r.total_demand for r in routes)
    utilization_pct = round((used_capacity / total_capacity * 100.0), 1) if total_capacity > 0 else 0.0

    kpis = DashboardKPIs(
        total_orders=total_orders,
        pending_orders=pending_orders,
        in_transit_orders=in_transit_orders,
        delivered_orders=delivered_orders,
        delayed_orders=delayed_orders,
        unassigned_orders=unassigned_orders,
        active_vehicles=active_vehicles,
        available_vehicles=available_vehicles,
        maintenance_vehicles=maintenance_vehicles,
        total_distance_km=round(total_dist, 2),
        total_operating_cost=round(total_cost, 2),
        on_time_delivery_rate_pct=on_time_rate,
        fleet_utilization_pct=utilization_pct,
        active_routes_count=len(routes),
        pending_disruptions_count=sum(1 for e in events if e.status == "pending_review"),
        quantum_experiments_count=len(quantum_exps)
    )

    # Vehicle utilization items
    v_utils = []
    for v in vehicles:
        matching_route = next((r for r in routes if r.vehicle_id == v.id), None)
        cap_used = matching_route.total_demand if matching_route else 0.0
        v_dist = matching_route.total_distance_km if matching_route else 0.0
        v_dur = matching_route.total_duration_minutes if matching_route else 0.0
        pct = round((cap_used / v.capacity * 100.0), 1) if v.capacity > 0 else 0.0

        v_utils.append(VehicleUtilizationItem(
            vehicle_id=v.id,
            vehicle_name=v.name,
            capacity_used=round(cap_used, 1),
            capacity_total=v.capacity,
            utilization_pct=pct,
            distance_km=round(v_dist, 2),
            shift_duration_minutes=round(v_dur, 1)
        ))

    # Hourly delivery distribution profile
    hourly_profile = [
        {"hour": "08:00 - 10:00", "deliveries": 6, "target": 8},
        {"hour": "10:00 - 12:00", "deliveries": 12, "target": 10},
        {"hour": "12:00 - 14:00", "deliveries": 8, "target": 8},
        {"hour": "14:00 - 16:00", "deliveries": 4, "target": 4}
    ]

    fixed_cost_tot = sum(v.fixed_start_cost for v in vehicles if any(r.vehicle_id == v.id for r in routes))
    mileage_cost_tot = max(0.0, total_cost - fixed_cost_tot)

    cost_breakdown = {
        "mileage_cost": round(mileage_cost_tot, 2),
        "fixed_dispatch_cost": round(fixed_cost_tot, 2),
        "driver_labor_cost": round(total_dist * 0.45, 2),
        "total_operating_cost": round(total_cost, 2)
    }

    return FleetAnalyticsResponse(
        kpis=kpis,
        vehicle_utilizations=v_utils,
        hourly_delivery_profile=hourly_profile,
        cost_breakdown=cost_breakdown
    )

