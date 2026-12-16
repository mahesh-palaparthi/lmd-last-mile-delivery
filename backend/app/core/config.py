import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv
from pydantic import BaseModel

_ENV_PATH = Path(__file__).resolve().parents[3] / ".env"
if _ENV_PATH.is_file():
    load_dotenv(_ENV_PATH, override=False)

def _parse_cors_origins() -> List[str]:
    raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000",
    )
    return [origin.strip() for origin in raw.split(",") if origin.strip()]

class Settings(BaseModel):
    PROJECT_NAME: str = "RouteQ"
    API_V1_STR: str = "/api"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./lmd.db")
    CORS_ORIGINS: List[str] = _parse_cors_origins()
    GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    GOOGLE_MAPS_BROWSER_KEY: str = os.getenv("GOOGLE_MAPS_BROWSER_KEY", "")
    
    # Default Objective Weights (J = wd*D + wt*T + wc*C + wl*L + wu*U + wr*R)
    WEIGHT_DISTANCE: float = 1.0       # $/km or unit weight for distance
    WEIGHT_TIME: float = 0.5           # $/minute or unit weight for travel duration
    WEIGHT_COST: float = 1.0           # Vehicle operating cost weight
    WEIGHT_LATENESS: float = 5.0       # Penalty per minute late past delivery window
    WEIGHT_UNSERVED: float = 500.0     # Heavy penalty per unserved/dropped order
    WEIGHT_DISRUPTION: float = 20.0    # Penalty for rerouting existing assigned stops
    
    # Classical Solver defaults
    OR_TOOLS_TIME_LIMIT_SECONDS: int = 10
    DEFAULT_SPEED_KMH: float = 35.0    # Urban commercial vehicle average speed
    
    # Quantum Solver defaults
    DEFAULT_QAOA_REPS: int = 1
    DEFAULT_SHOTS: int = 1024
    MAX_QUBO_STOPS: int = 6           # Max stops for direct n² QUBO formulation (n=5 -> 25 qubits)
    DEFAULT_QUANTUM_BACKEND: str = "qiskit_aer_statevector"

settings = Settings()
