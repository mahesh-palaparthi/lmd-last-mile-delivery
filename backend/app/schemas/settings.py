from typing import Optional, Dict
from pydantic import BaseModel

class ObjectiveWeightsConfig(BaseModel):
    weight_distance: float = 1.0     # wd ($ / km)
    weight_time: float = 0.5         # wt ($ / min)
    weight_cost: float = 1.0         # wc
    weight_lateness: float = 5.0     # wl ($ / min late)
    weight_unserved: float = 500.0   # wu ($ penalty per dropped stop)
    weight_disruption: float = 20.0  # wr ($ penalty for reassignment)

class SystemSettings(BaseModel):
    routing_provider: str = "deterministic_local_osm" # "deterministic_local_osm", "osrm_remote", "graphhopper"
    optimization_method: str = "OR-Tools Guided Local Search"
    objective_weights: ObjectiveWeightsConfig = ObjectiveWeightsConfig()
    solver_time_limit_sec: int = 10
    quantum_backend: str = "qiskit_aer_statevector"
    qaoa_reps: int = 1
    qaoa_shots: int = 1024
    max_qubo_stops: int = 6
    commercial_speed_kmh: float = 35.0

