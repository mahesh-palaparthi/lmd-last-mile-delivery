from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class CandidateBitstring(BaseModel):
    bitstring: str
    probability: float
    counts: int
    decoded_route: List[int]
    is_feasible: bool
    route_cost: float
    qubo_energy: float
    violations: List[str] = []

class QAOARunRequest(BaseModel):
    problem_name: str = "Small Sub-Tour Optimization"
    location_names: Optional[List[str]] = None
    distance_matrix: Optional[List[List[float]]] = None
    num_nodes: int = 4 # Default 4 locations (depot + 3 customers -> 16 qubits)
    reps: int = 1      # QAOA circuit depth p
    shots: int = 1024
    optimizer_maxiter: int = 30
    backend: str = "Aer Statevector Simulator"
    penalty_multiplier: float = 120.0
    random_seed: int = 42

class QAOARunResponse(BaseModel):
    experiment_id: str
    problem_type: str
    num_locations: int
    num_qubits: int
    circuit_depth_reps: int
    total_circuit_gates: int
    shots: int
    backend_used: str
    optimal_classical_route: List[int]
    optimal_classical_cost: float
    best_quantum_route: Optional[List[int]] = None
    best_quantum_cost: Optional[float] = None
    best_quantum_bitstring: str
    is_quantum_best_feasible: bool
    feasibility_rate: float
    optimal_energy: float
    execution_time_ms: float
    quantum_overhead_ms: float
    top_candidates: List[CandidateBitstring]
    circuit_summary: Dict[str, Any]
    qubo_matrix_summary: Dict[str, Any]
    scientific_conclusion: str

