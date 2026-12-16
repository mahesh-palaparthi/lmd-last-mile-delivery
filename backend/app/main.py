import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.core.config import settings
from backend.app.db.session import engine, Base, SessionLocal
from backend.app.db.models import OrderModel, VehicleModel, RouteModel
from backend.app.services.seed_data import DEFAULT_VEHICLES, DEFAULT_ORDERS
from backend.app.services.classical_optimizer import classical_optimizer

# Endpoints
from backend.app.api.endpoints import (
    orders,
    vehicles,
    routes,
    optimization,
    quantum,
    events,
    scenarios,
    benchmarks,
    analytics,
    settings as settings_endpoint
)

# Create database tables
Base.metadata.create_all(bind=engine)

def init_db_data():
    """Seeds default vehicles and orders if empty."""
    db = SessionLocal()
    try:
        veh_count = db.query(VehicleModel).count()
        if veh_count == 0:
            for v in DEFAULT_VEHICLES:
                db.add(VehicleModel(**v))

        ord_count = db.query(OrderModel).count()
        if ord_count == 0:
            for o in DEFAULT_ORDERS:
                db.add(OrderModel(**o, status="pending"))

        db.commit()

        # Generate initial routes if none exist
        route_count = db.query(RouteModel).count()
        if route_count == 0:
            v_all = [v.__dict__ for v in db.query(VehicleModel).all()]
            o_all = [o.__dict__ for o in db.query(OrderModel).all()]
            sol = classical_optimizer.solve_ortools_vrp(v_all, o_all)
            for r in sol["routes"]:
                db.add(RouteModel(
                    id=r["id"],
                    vehicle_id=r["vehicle_id"],
                    stops_data=r["stops"],
                    total_distance_km=r["total_distance_km"],
                    total_duration_minutes=r["total_duration_minutes"],
                    total_cost=r["total_cost"],
                    total_demand=r["total_demand"],
                    status="active",
                    algorithm_used=r["algorithm_used"],
                    version=1
                ))
                for s in r["stops"]:
                    if s["stop_type"] == "delivery" and s["order_id"]:
                        db_ord = db.query(OrderModel).filter(OrderModel.id == s["order_id"]).first()
                        if db_ord:
                            db_ord.status = "assigned"
                            db_ord.assigned_vehicle_id = r["vehicle_id"]
                            db_ord.assigned_route_id = r["id"]
                            db_ord.sequence_index = s["sequence_index"]
                            db_ord.planned_eta = s["arrival_time_minute"]
            db.commit()

        settings_endpoint._load_persisted_settings(db)
    finally:
        db.close()

# Call once at module load so data is populated immediately
init_db_data()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db_data()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Last-Mile Logistics Optimization Platform combining Google OR-Tools and Quantum QAOA",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for configured frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# Register API Routers
app.include_router(orders.router, prefix="/api/orders", tags=["Orders"])
app.include_router(vehicles.router, prefix="/api/vehicles", tags=["Vehicles"])
app.include_router(routes.router, prefix="/api/routes", tags=["Routes"])
app.include_router(optimization.router, prefix="/api/optimize", tags=["Optimization"])
app.include_router(quantum.router, prefix="/api/quantum", tags=["Quantum Lab"])
app.include_router(events.router, prefix="/api/events", tags=["Adaptive Events"])
app.include_router(scenarios.router, prefix="/api/scenarios", tags=["Demonstration Scenarios"])
app.include_router(benchmarks.router, prefix="/api/benchmarks", tags=["Benchmarks"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(settings_endpoint.router, prefix="/api/settings", tags=["Settings"])

@app.get("/")
def root():
    frontend_index = Path(__file__).resolve().parents[2] / "frontend" / "dist" / "index.html"
    if frontend_index.is_file():
        return FileResponse(frontend_index)
    return {
        "name": settings.PROJECT_NAME,
        "status": "online",
        "docs_url": "/docs",
        "api_prefix": settings.API_V1_STR
    }

frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
