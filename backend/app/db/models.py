import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from backend.app.db.session import Base

def utcnow():
    return datetime.datetime.now(datetime.timezone.utc)

class OrderModel(Base):
    __tablename__ = "orders"

    id = Column(String(50), primary_key=True, index=True)
    customer_name = Column(String(100), nullable=False)
    address = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    demand = Column(Float, default=1.0) # Weight in kg or packages
    priority = Column(String(20), default="normal") # normal, high, urgent
    time_window_start = Column(Integer, default=0) # Minutes from shift start (e.g. 0 = 08:00)
    time_window_end = Column(Integer, default=480) # Minutes from shift start (e.g. 480 = 16:00)
    service_duration = Column(Integer, default=10) # Minutes on-site
    status = Column(String(20), default="pending") # pending, assigned, in_transit, delivered, failed, cancelled
    assigned_vehicle_id = Column(String(50), nullable=True)
    assigned_route_id = Column(String(50), nullable=True)
    sequence_index = Column(Integer, nullable=True)
    planned_eta = Column(Integer, nullable=True) # In minutes from start
    actual_arrival = Column(Integer, nullable=True)
    delivery_note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

class VehicleModel(Base):
    __tablename__ = "vehicles"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    vehicle_type = Column(String(50), default="Van") # Electric Van, Diesel Van, Cargo Bike, Light Truck
    capacity = Column(Float, default=50.0) # Max capacity units
    depot_latitude = Column(Float, default=37.7749) # Starting depot
    depot_longitude = Column(Float, default=-122.4194)
    end_depot_latitude = Column(Float, default=37.7749)
    end_depot_longitude = Column(Float, default=-122.4194)
    shift_start_minute = Column(Integer, default=0) # 08:00
    shift_end_minute = Column(Integer, default=480) # 16:00
    driver_name = Column(String(100), default="Assigned Driver")
    status = Column(String(30), default="available") # available, in_transit, maintenance, breakdown
    operating_cost_per_km = Column(Float, default=1.50) # $ / km
    fixed_start_cost = Column(Float, default=25.0) # $ fixed vehicle dispatch cost
    current_latitude = Column(Float, nullable=True)
    current_longitude = Column(Float, nullable=True)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

class RouteModel(Base):
    __tablename__ = "routes"

    id = Column(String(50), primary_key=True, index=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id"), nullable=False)
    stops_data = Column(JSON, nullable=False) # Ordered list of stops dicts
    total_distance_km = Column(Float, default=0.0)
    total_duration_minutes = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    total_demand = Column(Float, default=0.0)
    status = Column(String(30), default="active") # draft, active, completed, disrupted
    algorithm_used = Column(String(50), default="OR-Tools") # NearestNeighbor, OR-Tools, QAOA, Hybrid
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

class OptimizationRunModel(Base):
    __tablename__ = "optimization_runs"

    id = Column(String(50), primary_key=True, index=True)
    timestamp = Column(DateTime, default=utcnow)
    algorithm = Column(String(50), nullable=False)
    total_orders = Column(Integer, default=0)
    assigned_orders = Column(Integer, default=0)
    unassigned_orders = Column(Integer, default=0)
    active_vehicles = Column(Integer, default=0)
    total_distance_km = Column(Float, default=0.0)
    total_duration_minutes = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    total_lateness_minutes = Column(Float, default=0.0)
    objective_value = Column(Float, default=0.0)
    execution_time_ms = Column(Float, default=0.0)
    status = Column(String(30), default="SUCCESS") # SUCCESS, INFEASIBLE, TIMEOUT, FAILED
    config_snapshot = Column(JSON, nullable=True)
    metrics_summary = Column(JSON, nullable=True)

class QuantumExperimentModel(Base):
    __tablename__ = "quantum_experiments"

    id = Column(String(50), primary_key=True, index=True)
    timestamp = Column(DateTime, default=utcnow)
    subproblem_name = Column(String(100), default="Sub-route TSP Optimization")
    num_locations = Column(Integer, default=4)
    qubit_count = Column(Integer, default=16)
    circuit_depth = Column(Integer, default=1)
    shots = Column(Integer, default=1024)
    backend = Column(String(50), default="Aer Statevector Simulator")
    optimal_cost_classical = Column(Float, default=0.0)
    quantum_best_cost = Column(Float, default=0.0)
    quantum_best_bitstring = Column(String(100), default="")
    feasible_candidates_ratio = Column(Float, default=0.0)
    energy = Column(Float, default=0.0)
    execution_time_ms = Column(Float, default=0.0)
    top_candidates = Column(JSON, nullable=True) # list of sampled bitstrings, counts, routes, validities
    formulation_details = Column(JSON, nullable=True) # QUBO matrix details and penalty parameters

class OperationalEventModel(Base):
    __tablename__ = "operational_events"

    id = Column(String(50), primary_key=True, index=True)
    event_type = Column(String(50), nullable=False) # vehicle_breakdown, urgent_delivery, traffic_congestion, road_closure, failed_delivery
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(30), default="pending_review") # pending_review, approved, rejected, applied
    affected_vehicle_id = Column(String(50), nullable=True)
    affected_order_id = Column(String(50), nullable=True)
    payload = Column(JSON, nullable=True)
    proposed_diff = Column(JSON, nullable=True) # Detailed before/after comparisons
    created_at = Column(DateTime, default=utcnow)
    resolved_at = Column(DateTime, nullable=True)

class AuditLogModel(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=utcnow)
    actor = Column(String(100), default="Dispatcher")
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(50), nullable=True)
    details = Column(JSON, nullable=True)

class SystemSettingsModel(Base):
    __tablename__ = "system_settings"

    id = Column(String(50), primary_key=True, default="default")
    config_json = Column(JSON, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
