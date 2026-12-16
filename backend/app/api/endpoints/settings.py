from importlib.metadata import PackageNotFoundError, version
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from backend.app.db.session import engine, get_db
from backend.app.db.models import SystemSettingsModel
from backend.app.schemas.settings import SystemSettings, ObjectiveWeightsConfig
from backend.app.core.config import settings
from backend.app.services.routing_adapter import routing_service

router = APIRouter()

# In-memory settings cache backed by SQLite SystemSettingsModel
CURRENT_SETTINGS = SystemSettings(
    routing_provider="deterministic_local_osm",
    optimization_method="OR-Tools Guided Local Search",
    objective_weights=ObjectiveWeightsConfig(
        weight_distance=settings.WEIGHT_DISTANCE,
        weight_time=settings.WEIGHT_TIME,
        weight_cost=settings.WEIGHT_COST,
        weight_lateness=settings.WEIGHT_LATENESS,
        weight_unserved=settings.WEIGHT_UNSERVED,
        weight_disruption=settings.WEIGHT_DISRUPTION
    ),
    solver_time_limit_sec=settings.OR_TOOLS_TIME_LIMIT_SECONDS,
    quantum_backend="qiskit_aer_statevector",
    qaoa_reps=settings.DEFAULT_QAOA_REPS,
    qaoa_shots=settings.DEFAULT_SHOTS,
    max_qubo_stops=settings.MAX_QUBO_STOPS,
    commercial_speed_kmh=settings.DEFAULT_SPEED_KMH
)


def _apply_runtime_settings(active: SystemSettings) -> None:
    """Syncs active SystemSettings into runtime config and routing adapter."""
    global CURRENT_SETTINGS
    CURRENT_SETTINGS = active
    settings.WEIGHT_DISTANCE = active.objective_weights.weight_distance
    settings.WEIGHT_TIME = active.objective_weights.weight_time
    settings.WEIGHT_COST = active.objective_weights.weight_cost
    settings.WEIGHT_LATENESS = active.objective_weights.weight_lateness
    settings.WEIGHT_UNSERVED = active.objective_weights.weight_unserved
    settings.WEIGHT_DISRUPTION = active.objective_weights.weight_disruption
    settings.OR_TOOLS_TIME_LIMIT_SECONDS = active.solver_time_limit_sec
    settings.DEFAULT_QAOA_REPS = active.qaoa_reps
    settings.DEFAULT_SHOTS = active.qaoa_shots
    settings.MAX_QUBO_STOPS = active.max_qubo_stops
    settings.DEFAULT_SPEED_KMH = active.commercial_speed_kmh
    routing_service.avg_speed_kmh = active.commercial_speed_kmh
    routing_service.set_provider(active.routing_provider)


def _load_persisted_settings(db: Session) -> SystemSettings:
    record = db.query(SystemSettingsModel).filter(SystemSettingsModel.id == "default").first()
    if record and record.config_json:
        loaded = SystemSettings.model_validate(record.config_json)
        _apply_runtime_settings(loaded)
        return loaded
    return CURRENT_SETTINGS


@router.get("", response_model=SystemSettings)
def get_system_settings(db: Session = Depends(get_db)):
    return _load_persisted_settings(db)


@router.post("", response_model=SystemSettings)
def update_system_settings(new_settings: SystemSettings, db: Session = Depends(get_db)):
    _apply_runtime_settings(new_settings)
    payload = new_settings.model_dump()
    record = db.query(SystemSettingsModel).filter(SystemSettingsModel.id == "default").first()
    if record:
        record.config_json = payload
    else:
        db.add(SystemSettingsModel(id="default", config_json=payload))
    db.commit()
    return CURRENT_SETTINGS

@router.get("/maps-config")
def get_maps_config(db: Session = Depends(get_db)):
    active = _load_persisted_settings(db)
    server_key = settings.GOOGLE_MAPS_API_KEY.strip()
    browser_key = settings.GOOGLE_MAPS_BROWSER_KEY.strip() or server_key
    google_active = active.routing_provider == "google_maps_routes" and bool(browser_key)
    return {
        "routing_provider": active.routing_provider,
        "map_provider": "google_maps" if google_active else "leaflet_osm",
        "google_maps_configured": bool(server_key),
        "google_maps_js_api_key": browser_key if google_active else "",
        "last_error": routing_service.latched_error,
    }


@router.get("/health")
def get_integration_health(db: Session = Depends(get_db)):
    active = _load_persisted_settings(db)
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database_status = "CONNECTED"
    except SQLAlchemyError:
        database_status = "UNAVAILABLE"

    try:
        ortools_version = version("ortools")
        classical_status = "OPERATIONAL"
    except PackageNotFoundError:
        ortools_version = "not installed"
        classical_status = "UNAVAILABLE"

    try:
        qiskit_version = version("qiskit")
        aer_version = version("qiskit-aer")
        quantum_status = "OPERATIONAL"
    except PackageNotFoundError:
        qiskit_version = "not installed"
        aer_version = "not installed"
        quantum_status = "UNAVAILABLE"

    google_configured = bool(settings.GOOGLE_MAPS_API_KEY.strip())
    routing_service_status = "OPERATIONAL"
    if active.routing_provider == "google_maps_routes" and not google_configured:
        routing_service_status = "MISSING_API_KEY"
        routing_desc = "Google Maps Routes API selected, but GOOGLE_MAPS_API_KEY is not set; using local fallback."
    elif active.routing_provider == "google_maps_routes" and routing_service.latched_error:
        routing_service_status = "DEGRADED"
        routing_desc = f"Google Maps Routes API error (fallback active): {routing_service.latched_error}"
    elif active.routing_provider == "google_maps_routes":
        routing_desc = "Google Maps Platform Routes API (TRAFFIC_AWARE computeRouteMatrix & computeRoutes)."
    else:
        routing_desc = "Deterministic local distance and duration estimate; no external road-routing service."

    try:
        distance, duration = routing_service.get_distance_and_duration(
            37.7749, -122.4194, 37.775, -122.418
        )
        if distance <= 0 or duration <= 0:
            routing_service_status = "UNAVAILABLE"
    except (ArithmeticError, TypeError, ValueError):
        routing_service_status = "UNAVAILABLE"

    core_status = (
        "healthy"
        if database_status == "CONNECTED"
        and classical_status == "OPERATIONAL"
        and routing_service_status in ("OPERATIONAL", "MISSING_API_KEY")
        else "degraded"
    )

    return {
        "status": core_status,
        "routing_engine": {
            "status": routing_service_status,
            "provider": active.routing_provider,
            "google_maps_configured": google_configured,
            "last_error": routing_service.latched_error,
            "description": routing_desc,
        },
        "classical_solver": {
            "status": classical_status,
            "engine": f"Google OR-Tools {ortools_version}",
            "metaheuristic": "Guided Local Search"
        },
        "quantum_subsystem": {
            "status": quantum_status,
            "framework": f"Qiskit {qiskit_version} + Qiskit Aer {aer_version}",
            "backend": active.quantum_backend,
            "max_simulated_qubits": 25,
            "hardware_connected": False
        },
        "database": {
            "status": database_status,
            "engine": engine.dialect.name
        }
    }
