from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import QuantumExperimentModel
from backend.app.schemas.quantum import QAOARunRequest, QAOARunResponse
from backend.app.services.quantum_optimizer import quantum_optimizer
from backend.app.services.routing_adapter import routing_service
from backend.app.services.seed_data import DEFAULT_DEPOT, DEFAULT_ORDERS

router = APIRouter()

@router.post("/run-qaoa", response_model=QAOARunResponse)
def execute_qaoa_experiment(req: QAOARunRequest, db: Session = Depends(get_db)):
    """
    Executes a documented QUBO/QAOA optimization experiment using Qiskit Aer.
    Encodes position-based TSP into n² qubits, solves using parameterized QAOA,
    decodes measurement outcomes, validates feasibility, and benchmarks against classical optimal.
    """
    n = max(3, min(req.num_nodes, 5)) # Cap at 5 nodes for 25-qubit local simulation stability

    # If no custom distance matrix passed, build from seed locations
    if req.distance_matrix and len(req.distance_matrix) == n:
        dist_matrix = req.distance_matrix
        loc_names = req.location_names or [f"Loc-{i}" for i in range(n)]
    else:
        sample_locs = [{"id": "DEPOT", "latitude": DEFAULT_DEPOT["latitude"], "longitude": DEFAULT_DEPOT["longitude"]}]
        for idx in range(n - 1):
            sample_locs.append({
                "id": DEFAULT_ORDERS[idx]["id"],
                "latitude": DEFAULT_ORDERS[idx]["latitude"],
                "longitude": DEFAULT_ORDERS[idx]["longitude"]
            })
        dist_matrix, _ = routing_service.compute_distance_duration_matrices(sample_locs)
        loc_names = [l["id"] for l in sample_locs]

    res = quantum_optimizer.run_qaoa_experiment(
        distance_matrix=dist_matrix,
        reps=req.reps,
        shots=req.shots,
        maxiter=req.optimizer_maxiter,
        penalty_multiplier=req.penalty_multiplier,
        location_names=loc_names,
        random_seed=req.random_seed
    )

    # Persist experiment record
    exp_db = QuantumExperimentModel(
        id=res["experiment_id"],
        subproblem_name=req.problem_name,
        num_locations=res["num_locations"],
        qubit_count=res["num_qubits"],
        circuit_depth=res["circuit_depth_reps"],
        shots=res["shots"],
        backend=res["backend_used"],
        optimal_cost_classical=res["optimal_classical_cost"],
        quantum_best_cost=res["best_quantum_cost"] or 0.0,
        quantum_best_bitstring=res["best_quantum_bitstring"],
        feasible_candidates_ratio=res["feasibility_rate"],
        energy=res["optimal_energy"],
        execution_time_ms=res["execution_time_ms"],
        top_candidates=res["top_candidates"],
        formulation_details=res["qubo_matrix_summary"]
    )
    db.add(exp_db)
    db.commit()

    return res

@router.get("/experiments")
def list_quantum_experiments(limit: int = 15, db: Session = Depends(get_db)):
    return db.query(QuantumExperimentModel).order_by(QuantumExperimentModel.timestamp.desc()).limit(limit).all()

@router.get("/experiments/{experiment_id}")
def get_quantum_experiment(experiment_id: str, db: Session = Depends(get_db)):
    exp = db.query(QuantumExperimentModel).filter(QuantumExperimentModel.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Quantum experiment not found.")
    return exp

