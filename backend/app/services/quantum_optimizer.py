import time
import math
import itertools
from typing import List, Dict, Any, Tuple, Optional
import numpy as np

# Qiskit imports
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit_aer import AerSimulator
from scipy.optimize import minimize

class QuantumOptimizer:
    """
    Quantum Optimization Subsystem implementing:
    1. QUBO formulation of TSP subproblems (x[i, t] position encoding -> n² qubits)
    2. Ising Hamiltonian mapping (x_k = (1 - Z_k) / 2)
    3. QAOA Circuit construction (Cost & Mixer Hamiltonians with depth p)
    4. Classical parameter optimization (COBYLA / Nelder-Mead)
    5. Bitstring sampling, decoding, and independent constraint validation
    6. Quantum-vs-Classical benchmarking
    """

    def __init__(self):
        self.simulator = AerSimulator()

    @staticmethod
    def build_qubo_matrix(
        distance_matrix: List[List[float]],
        penalty_A: Optional[float] = None
    ) -> Tuple[np.ndarray, float, float]:
        """
        Constructs upper-triangular QUBO matrix Q such that:
        Objective: Minimize x^T Q x + offset
        Variables: x[i*n + t] = 1 if location i visited at step t.
        Total variables N = n * n.
        """
        n = len(distance_matrix)
        N = n * n

        max_dist = max(max(row) for row in distance_matrix)
        if penalty_A is None:
            # Penalty should exceed maximum possible tour delta
            penalty_A = max_dist * n * 1.5

        Q = np.zeros((N, N))

        def var_idx(i, t):
            return i * n + t

        # 1. Constraint: Each time step t has exactly 1 location: (sum_i x[i, t] - 1)^2
        # = sum_i x[i, t]^2 + 2 sum_{i < j} x[i, t] x[j, t] - 2 sum_i x[i, t] + 1
        # Since x^2 = x for binary: (1 - 2) x[i,t] = -x[i,t] on diagonal
        for t in range(n):
            for i in range(n):
                u = var_idx(i, t)
                Q[u, u] -= penalty_A
                for j in range(i + 1, n):
                    v = var_idx(j, t)
                    Q[u, v] += 2.0 * penalty_A

        # 2. Constraint: Each location i visited exactly once: (sum_t x[i, t] - 1)^2
        for i in range(n):
            for t in range(n):
                u = var_idx(i, t)
                Q[u, u] -= penalty_A
                for s in range(t + 1, n):
                    v = var_idx(i, s)
                    Q[u, v] += 2.0 * penalty_A

        # 3. Objective: Travel distance sum_t sum_{i, j} d_ij x[i, t] x[j, (t+1)%n]
        for t in range(n):
            next_t = (t + 1) % n
            for i in range(n):
                for j in range(n):
                    if i == j:
                        continue
                    u = var_idx(i, t)
                    v = var_idx(j, next_t)
                    dist = distance_matrix[i][j]
                    if u < v:
                        Q[u, v] += dist
                    else:
                        Q[v, u] += dist

        constant_offset = 2.0 * n * penalty_A
        return Q, constant_offset, penalty_A

    @staticmethod
    def qubo_to_ising(Q: np.ndarray, offset: float) -> Tuple[np.ndarray, np.ndarray, float]:
        """
        Converts QUBO: x^T Q x + offset
        to Ising Hamiltonian: H = sum_i h_i Z_i + sum_{i < j} J_ij Z_i Z_j + ising_offset
        Substitution: x_i = (1 - Z_i) / 2
        """
        N = Q.shape[0]
        h = np.zeros(N)
        J = np.zeros((N, N))
        ising_offset = offset

        for i in range(N):
            # Diagonal terms: Q_ii * x_i = Q_ii * (1 - Z_i)/2
            ising_offset += Q[i, i] / 2.0
            h[i] -= Q[i, i] / 2.0

            for j in range(i + 1, N):
                val = Q[i, j]
                if val != 0:
                    # Q_ij * x_i x_j = Q_ij * (1 - Z_i - Z_j + Z_i Z_j) / 4
                    ising_offset += val / 4.0
                    h[i] -= val / 4.0
                    h[j] -= val / 4.0
                    J[i, j] += val / 4.0

        return h, J, ising_offset

    def construct_qaoa_circuit(
        self,
        h: np.ndarray,
        J: np.ndarray,
        gamma: List[float],
        beta: List[float]
    ) -> QuantumCircuit:
        """
        Constructs parameterized QAOA quantum circuit of depth p:
        1. Initialize |+> state on all qubits.
        2. For each step 1..p:
           a. Apply Problem Hamiltonian unitary exp(-i * gamma_p * H_C)
           b. Apply Mixer Hamiltonian unitary exp(-i * beta_p * H_M)
        3. Measure all qubits.
        """
        N = len(h)
        p = len(gamma)
        qc = QuantumCircuit(N, N)

        # 1. Equal superposition
        qc.h(range(N))

        # 2. Alternating layers
        for layer in range(p):
            g = gamma[layer]
            b = beta[layer]

            # Cost Hamiltonian unitary:
            # Single Z rotations: Rz(2 * g * h_i)
            for i in range(N):
                if abs(h[i]) > 1e-6:
                    qc.rz(2.0 * g * h[i], i)

            # Two-qubit ZZ interactions: CX -> Rz(2 * g * J_ij) -> CX
            for i in range(N):
                for j in range(i + 1, N):
                    if abs(J[i, j]) > 1e-6:
                        qc.cx(i, j)
                        qc.rz(2.0 * g * J[i, j], j)
                        qc.cx(i, j)

            # Mixer Hamiltonian unitary:
            # Rx(2 * b) on each qubit
            for i in range(N):
                qc.rx(2.0 * b, i)

        qc.measure(range(N), range(N))
        return qc

    @staticmethod
    def decode_bitstring_to_route(
        bitstring: str,
        n: int
    ) -> Tuple[List[int], bool, List[str]]:
        """
        Decodes a binary measurement bitstring of length n*n into a tour.
        Qiskit bitstrings are ordered from qubit N-1 down to 0, so we reverse it.
        Returns:
            (route, is_feasible, violations)
        """
        bits = [int(b) for b in bitstring[::-1]] # index 0 is qubit 0
        violations = []
        assignment = {} # time_step -> location
        visited_nodes = set()

        for t in range(n):
            assigned_at_t = []
            for i in range(n):
                idx = i * n + t
                if idx < len(bits) and bits[idx] == 1:
                    assigned_at_t.append(i)

            if len(assigned_at_t) == 0:
                violations.append(f"Time step {t} has no location assigned.")
            elif len(assigned_at_t) > 1:
                violations.append(f"Time step {t} has multiple locations assigned: {assigned_at_t}.")
                assignment[t] = assigned_at_t[0] # take first as heuristic fallback
            else:
                assignment[t] = assigned_at_t[0]
                visited_nodes.add(assigned_at_t[0])

        missing_nodes = set(range(n)) - visited_nodes
        if missing_nodes:
            violations.append(f"Locations not visited: {sorted(list(missing_nodes))}.")

        # Construct decoded route sequence
        route = []
        for t in range(n):
            if t in assignment:
                route.append(assignment[t])

        is_feasible = (len(violations) == 0) and (len(route) == n) and (len(set(route)) == n)
        
        # If infeasible but has subset of nodes, pad route to full permutation deterministically
        if not is_feasible:
            seen = set()
            clean_route = []
            for node in route:
                if node not in seen and node < n:
                    clean_route.append(node)
                    seen.add(node)
            for missing in range(n):
                if missing not in seen:
                    clean_route.append(missing)
            route = clean_route

        return route, is_feasible, violations

    @staticmethod
    def calculate_actual_tour_cost(route: List[int], distance_matrix: List[List[float]]) -> float:
        """Computes true round-trip distance of a decoded tour."""
        if not route:
            return 9999.0
        n = len(distance_matrix)
        cost = 0.0
        for i in range(len(route)):
            u = route[i]
            v = route[(i + 1) % len(route)]
            cost += distance_matrix[u][v]
        return round(cost, 2)

    @staticmethod
    def evaluate_qubo_energy(bitstring: str, Q: np.ndarray, offset: float) -> float:
        """Evaluates x^T Q x + offset."""
        bits = np.array([int(b) for b in bitstring[::-1]])
        energy = float(bits.T @ Q @ bits + offset)
        return round(energy, 2)

    @staticmethod
    def classical_brute_force_tsp(distance_matrix: List[List[float]]) -> Tuple[List[int], float]:
        """Solves small TSP exactly by evaluating all (n-1)! permutations."""
        n = len(distance_matrix)
        nodes = list(range(n))
        best_cost = float("inf")
        best_route = nodes

        # Fix start at 0 to break rotational symmetry
        for p in itertools.permutations(nodes[1:]):
            route = [0] + list(p)
            cost = sum(distance_matrix[route[i]][route[(i + 1) % n]] for i in range(n))
            if cost < best_cost:
                best_cost = cost
                best_route = route

        return best_route, round(best_cost, 2)

    def run_qaoa_experiment(
        self,
        distance_matrix: List[List[float]],
        reps: int = 1,
        shots: int = 1024,
        maxiter: int = 25,
        penalty_multiplier: Optional[float] = None,
        location_names: Optional[List[str]] = None,
        random_seed: int = 42
    ) -> Dict[str, Any]:
        """
        Executes end-to-end QAOA optimization workflow on Qiskit Aer:
        1. Formulates QUBO and maps to Ising.
        2. Optimizes gamma and beta parameters using classical optimizer.
        3. Measures bitstrings on local quantum simulator.
        4. Decodes routes, validates feasibility, evaluates true objective.
        5. Compares with classical optimal baseline.
        """
        start_time = time.time()
        n = len(distance_matrix)
        N = n * n

        if n > 5:
            raise ValueError(f"Direct n² TSP encoding for n={n} requires {N} qubits. Limit n <= 5 for local simulator stability.")

        # Classical optimal benchmark
        classical_route, classical_cost = self.classical_brute_force_tsp(distance_matrix)

        # 1. Build QUBO & Ising
        Q, offset, penalty_val = self.build_qubo_matrix(distance_matrix, penalty_multiplier)
        h, J, ising_offset = self.qubo_to_ising(Q, offset)

        # 2. Classical Parameter Optimization (COBYLA)
        # Initial guesses: gamma ~ 0.5, beta ~ 0.5
        init_params = np.array([0.5] * reps + [0.5] * reps)

        def loss_function(params):
            gamma = params[:reps]
            beta = params[reps:]
            qc = self.construct_qaoa_circuit(h, J, gamma, beta)
            # Fast shot simulation for optimizer step
            job = self.simulator.run(qc, shots=min(shots, 256), seed_simulator=random_seed)
            counts = job.result().get_counts()
            
            # Compute expectation value <H_C>
            total_shots = sum(counts.values())
            exp_val = 0.0
            for bstring, cnt in counts.items():
                energy = self.evaluate_qubo_energy(bstring, Q, offset)
                exp_val += energy * (cnt / total_shots)
            return exp_val

        opt_start = time.time()
        res = minimize(loss_function, init_params, method="COBYLA", options={"maxiter": maxiter})
        opt_time = (time.time() - opt_start) * 1000.0

        optimal_gamma = res.x[:reps].tolist()
        optimal_beta = res.x[reps:].tolist()

        # 3. Final Circuit Execution with Full Shots
        final_qc = self.construct_qaoa_circuit(h, J, optimal_gamma, optimal_beta)
        sim_start = time.time()
        job = self.simulator.run(final_qc, shots=shots, seed_simulator=random_seed)
        result = job.result()
        sim_time = (time.time() - sim_start) * 1000.0
        counts = result.get_counts()

        # 4. Decode & Analyze Bitstrings
        candidates = []
        feasible_count = 0
        best_feasible_candidate = None
        best_feasible_cost = float("inf")
        best_overall_candidate = None
        min_energy = float("inf")

        # Sort bitstrings by frequency
        sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)

        for bstring, count in sorted_counts:
            prob = round(count / shots, 4)
            route, is_feasible, violations = self.decode_bitstring_to_route(bstring, n)
            cost = self.calculate_actual_tour_cost(route, distance_matrix)
            energy = self.evaluate_qubo_energy(bstring, Q, offset)

            cand_item = {
                "bitstring": bstring,
                "counts": count,
                "probability": prob,
                "decoded_route": route,
                "is_feasible": is_feasible,
                "route_cost": cost,
                "qubo_energy": energy,
                "violations": violations
            }
            candidates.append(cand_item)

            if energy < min_energy:
                min_energy = energy
                best_overall_candidate = cand_item

            if is_feasible:
                feasible_count += count
                if cost < best_feasible_cost:
                    best_feasible_cost = cost
                    best_feasible_candidate = cand_item

        feasibility_rate = round((feasible_count / shots) * 100.0, 2)
        total_exec_time = (time.time() - start_time) * 1000.0

        best_quantum_route = best_feasible_candidate["decoded_route"] if best_feasible_candidate else best_overall_candidate["decoded_route"]
        best_quantum_cost = best_feasible_candidate["route_cost"] if best_feasible_candidate else best_overall_candidate["route_cost"]
        is_best_feasible = best_feasible_candidate is not None

        # Scientific Evaluation
        if is_best_feasible:
            gap = round(((best_quantum_cost - classical_cost) / classical_cost) * 100.0, 2)
            if gap <= 0.0:
                conclusion = f"QAOA with depth p={reps} successfully found an optimal feasible tour (cost: {best_quantum_cost} km), matching classical brute force."
            else:
                conclusion = f"QAOA found a feasible tour (cost: {best_quantum_cost} km) with a {gap}% gap from classical optimal ({classical_cost} km). Feasibility rate was {feasibility_rate}%."
        else:
            conclusion = f"QAOA sampled candidate bitstrings but none satisfied 100% of the binary permutation constraints under penalty A={round(penalty_val, 1)}. Classical fallback preserved operational feasibility."

        return {
            "experiment_id": f"QEXP-{int(time.time()*1000)}",
            "problem_type": f"Position-Based TSP (n={n}, N={N} qubits)",
            "num_locations": n,
            "num_qubits": N,
            "circuit_depth_reps": reps,
            "total_circuit_gates": sum(final_qc.count_ops().values()),
            "shots": shots,
            "backend_used": "Qiskit Aer Simulator (Statevector / Shot-based)",
            "optimal_classical_route": classical_route,
            "optimal_classical_cost": classical_cost,
            "best_quantum_route": best_quantum_route,
            "best_quantum_cost": best_quantum_cost,
            "best_quantum_bitstring": best_overall_candidate["bitstring"],
            "is_quantum_best_feasible": is_best_feasible,
            "feasibility_rate": feasibility_rate,
            "optimal_energy": min_energy,
            "execution_time_ms": round(total_exec_time, 2),
            "quantum_overhead_ms": round(opt_time + sim_time, 2),
            "top_candidates": candidates[:15], # top 15 candidates
            "circuit_summary": dict(final_qc.count_ops()),
            "qubo_matrix_summary": {
                "size": f"{N}x{N}",
                "penalty_factor_A": round(penalty_val, 2),
                "non_zero_qubo_entries": int(np.count_nonzero(Q)),
                "constant_offset": round(offset, 2)
            },
            "scientific_conclusion": conclusion
        }

quantum_optimizer = QuantumOptimizer()

