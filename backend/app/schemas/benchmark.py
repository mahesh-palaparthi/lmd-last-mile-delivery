from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class BenchmarkRunRequest(BaseModel):
    problem_sizes: List[int] = [4, 6, 10, 30] # Number of orders
    algorithms: List[str] = ["NearestNeighbor", "OR-Tools", "Hybrid-QAOA"]
    iterations: int = 1
    random_seed: int = 42

class BenchmarkRow(BaseModel):
    problem_size: int
    algorithm: str
    feasibility_rate_pct: float
    avg_distance_km: float
    avg_cost: float
    avg_lateness_min: float
    unserved_orders: int
    avg_latency_ms: float
    qubit_count: Optional[int] = None
    quantum_overhead_ms: Optional[float] = None
    notes: str

class BenchmarkReportResponse(BaseModel):
    summary: str
    results: List[BenchmarkRow]
    comparison_analysis: Dict[str, Any]

