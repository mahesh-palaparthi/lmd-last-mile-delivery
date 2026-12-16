import pytest
import numpy as np
from backend.app.services.quantum_optimizer import quantum_optimizer

def test_qubo_and_ising_construction():
    # 3-node TSP distance matrix
    dist_matrix = [
        [0.0, 10.0, 15.0],
        [10.0, 0.0, 12.0],
        [15.0, 12.0, 0.0]
    ]
    Q, offset, penalty = quantum_optimizer.build_qubo_matrix(dist_matrix, penalty_A=50.0)
    assert Q.shape == (9, 9) # 3 nodes -> 3*3 = 9 variables
    assert offset > 0

    h, J, ising_offset = quantum_optimizer.qubo_to_ising(Q, offset)
    assert len(h) == 9
    assert J.shape == (9, 9)

def test_bitstring_decoding_and_feasibility():
    # Permutation: node 0 at t=0, node 1 at t=1, node 2 at t=2
    # Bits for x[i, t]:
    # x[0,0]=1, x[0,1]=0, x[0,2]=0
    # x[1,0]=0, x[1,1]=1, x[1,2]=0
    # x[2,0]=0, x[2,1]=0, x[2,2]=1
    # Bits array (qubit 0..8): [1,0,0, 0,1,0, 0,0,1]
    # In Qiskit reversed bitstring format:
    bits = [1,0,0, 0,1,0, 0,0,1]
    bitstring = "".join(str(b) for b in bits[::-1])

    route, is_feasible, violations = quantum_optimizer.decode_bitstring_to_route(bitstring, n=3)
    assert is_feasible is True
    assert route == [0, 1, 2]
    assert len(violations) == 0

    # Infeasible bitstring (all zeros)
    bad_bitstring = "0" * 9
    bad_route, bad_feas, bad_violations = quantum_optimizer.decode_bitstring_to_route(bad_bitstring, n=3)
    assert bad_feas is False
    assert len(bad_violations) > 0

def test_qaoa_circuit_simulation():
    # Fast 3-node QAOA test
    dist_matrix = [
        [0.0, 5.0, 8.0],
        [5.0, 0.0, 6.0],
        [8.0, 6.0, 0.0]
    ]
    res = quantum_optimizer.run_qaoa_experiment(
        distance_matrix=dist_matrix,
        reps=1,
        shots=128,
        maxiter=10
    )
    assert res["num_locations"] == 3
    assert res["num_qubits"] == 9
    assert res["total_circuit_gates"] > 0
    assert "best_quantum_route" in res
    assert "optimal_classical_cost" in res
    assert len(res["top_candidates"]) > 0

