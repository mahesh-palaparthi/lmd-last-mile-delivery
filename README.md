# RouteQ: Hybrid Quantum-Classical Logistics Platform

**Project Use Case:** UC-038 — Last-Mile Delivery and Vehicle Routing  
**Primary Architecture:** Hybrid Quantum–Classical Optimization  
**Development Environment:** Google Antigravity  
**Quantum Framework:** Qiskit v2.6.1 &amp; Qiskit Aer v0.18.0  
**Classical Engine:** Google OR-Tools v9.15 (Guided Local Search Metaheuristic)  
**Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Leaflet (OpenStreetMap tiles)  
**Backend:** FastAPI, Python 3.12, Pydantic v2, SQLAlchemy  

Map routes and travel distances are estimates from a deterministic local distance model; OpenStreetMap is used for map tiles, not road routing. Live Operations uses simulated schedule progression, not live GPS telemetry. QAOA runs on a local simulator and may return no feasible candidate; the hybrid solver retains the classical plan in that case.

---

## 1. Executive Overview

**RouteQ** is an enterprise-grade vehicle routing and dispatching platform designed to solve multi-vehicle delivery sequencing with capacity constraints (CVRP) and time windows (VRPTW).

The system integrates:
1. **Classical Operational Solver:** Google OR-Tools Routing Model with Guided Local Search metaheuristic to generate guaranteed operationally feasible delivery plans for commercial fleets.
2. **Genuine Quantum Optimization Subsystem:** Encodes routing subproblems as Quadratic Unconstrained Binary Optimization (QUBO) and Ising Hamiltonians, executing the Quantum Approximate Optimization Algorithm (QAOA) on Qiskit Aer local simulators.
3. **Hybrid Orchestration Layer:** Automatically decomposes large logistics problems, isolates high-density delivery clusters (3–4 stops), applies QAOA sub-tour optimization, validates operational feasibility, and enforces a strict classical acceptance/rejection rule.
4. **Adaptive Re-routing Engine:** Responds dynamically to real-world disruptions (vehicle breakdowns, urgent emergency deliveries, traffic congestion, road closures) by preserving completed deliveries, computing proposed plan diffs, and presenting an interactive review interface to the dispatcher.

---

## 2. Product Architecture &amp; System Modules

```
                           +--------------------------------------------+
                           |       React + TypeScript Frontend UI       |
                           |  (Tailwind CSS, Leaflet Dark Matter, Recharts) |
                           +--------------------------------------------+
                                                 | REST API
                                                 v
                           +--------------------------------------------+
                           |           FastAPI REST Backend             |
                           |        (Pydantic, SQLAlchemy, Alembic)      |
                           +--------------------------------------------+
                                   |                           |
                 +-----------------+                           +-------------------+
                 |                                                                 |
                 v                                                                 v
+------------------------------------+                           +------------------------------------+
|       Classical Optimization       |                           |         Quantum Subsystem          |
|  - Google OR-Tools (VRPTW + CVRP)  |                           |  - QUBO formulation (n² variables) |
|  - Guided Local Search             |                           |  - Ising Hamiltonian mapping       |
|  - Nearest Neighbor Baseline       |                           |  - Parameterized QAOA (Depth p)    |
|  - Independent Objective J Eval    |                           |  - Qiskit Aer Simulator            |
+------------------------------------+                           |  - Classical Optimizer (COBYLA)    |
                 \                                               +------------------------------------+
                  \                                                                /
                   \                                                              /
                    +------------------------------------------------------------+
                    |               Hybrid Orchestrator & Acceptance              |
                    |   1. Classical decomposition & cluster selection           |
                    |   2. QAOA candidate generation & bitstring decoding        |
                    |   3. Feasibility validation & objective comparison         |
                    |   4. Accept if feasible & beneficial, else fallback        |
                    +------------------------------------------------------------+
```

### The 9 Product Modules
1. **Operations Overview:** Real-time logistics KPI command centre (Total orders, pending, delivered, on-time rate, fleet utilization, total distance, operating cost).
2. **Route Planner:** Interactive Leaflet map with OpenStreetMap tiles, vehicle route filtering, and stop sequencing details. Route lines and distances are straight-line estimates, not road directions or travel distances.
3. **Orders Management:** Order creation, editing, deletion, CSV bulk import/export, and coordinate/time-window validation.
4. **Fleet Management:** Vehicle capacities, driver assignments, shift limits, operating costs ($/km, fixed dispatch), and status toggling (available, in-transit, maintenance, breakdown).
5. **Live Operations:** Real-time telemetry simulation with an interactive operational clock (+15m, +30m, +60m stepper) and live delivery progression feed.
6. **Quantum Lab:** Research module with documented QUBO equations, QAOA circuit parameters (reps $p$, shots, COBYLA iterations), Qiskit Aer execution, bitstring histogram, energy metrics, and constraint violation inspections.
7. **Scenario Simulator:** 1-Click loading and running of predefined demonstration scenarios (A through F) with automatic plan diff generation.
8. **Analytics &amp; Benchmarks:** Side-by-side empirical comparison matrix across Nearest Neighbor, OR-Tools, Pure QAOA, and Hybrid Orchestration.
9. **Settings:** Dynamic multi-objective weights sliders ($w_d, w_t, w_c, w_l, w_u, w_r$), solver parameters, and subsystem health check.

---

## 3. Mathematical &amp; Quantum Optimization Methodology

### 3.1 Multi-Objective Evaluation Function
The application independently validates all plans against a documented multi-term objective:
$$J = w_d D + w_t T + w_c C + w_l L + w_u U + w_r R$$

Where:
- $D$: Total route distance (km)
- $T$: Total transit and operational duration (minutes)
- $C$: Estimated financial operating cost (\$)
- $L$: Total lateness beyond customer delivery time windows (minutes)
- $U$: Heavy penalty per unserved/dropped order (\$)
- $w_r R$: Operational disruption penalty for re-assigning active routes

### 3.2 QUBO Formulation (Position-Based Routing Subproblem)
For $n$ locations (depot + customers), binary decision variables are defined as:
$$x[i, t] \in \{0, 1\} \quad \text{where } x[i, t] = 1 \text{ if location } i \text{ is visited at step } t$$

This requires $N = n^2$ binary variables (and $n^2$ qubits).

The QUBO cost function is:
$$\min_{x} \sum_{t=0}^{n-1} \sum_{i \ne j} d_{ij} x[i, t] x[j, (t+1)\bmod n] + A \sum_{t=0}^{n-1} \left(\sum_{i=0}^{n-1} x[i, t] - 1\right)^2 + A \sum_{i=0}^{n-1} \left(\sum_{t=0}^{n-1} x[i, t] - 1\right)^2$$

Where $A > \max(d) \cdot n \cdot 1.5$ enforces the strict permutation constraints.

### 3.3 Ising Mapping &amp; QAOA Circuit
Substituting $x_k = \frac{1 - Z_k}{2}$ converts the QUBO into an Ising Hamiltonian:
$$H_C = \sum_{k=0}^{N-1} h_k Z_k + \sum_{j < k} J_{jk} Z_j Z_k + \text{offset}$$

The QAOA circuit of depth $p$ applies alternating unitaries:
$$|\psi(\gamma, \beta)\rangle = \prod_{l=1}^{p} e^{-i \beta_l H_M} e^{-i \gamma_l H_C} |+\rangle^{\otimes N}$$
Where $H_M = \sum_{k=0}^{N-1} X_k$ is the transverse-field mixer. Parameters $\gamma$ and $\beta$ are optimized using SciPy's classical COBYLA optimizer before final measurement on Qiskit Aer.

### 3.4 Scientific Evaluation of Quantum Advantage
As required by the PRD, **quantum advantage is treated as a research question to be evaluated, not an assumed outcome**:
- **Qubit Scaling:** Position-based encoding scales as $O(n^2)$. A 4-node sub-tour requires 16 qubits; a 5-node subproblem requires 25 qubits; 6 nodes require 36 qubits (beyond the memory limits of typical statevector simulation).
- **Hilbert Space Size:** For $N = 16$ qubits, the state space contains $2^{16} = 65,536$ basis states, of which only $4! = 24$ states represent valid permutations (a validity ratio of $< 0.037\%$).
- **Conclusion:** Standard QAOA at depth $p=1$ acts as a stochastic candidate generator. Classical feasibility validation and hybridization are strictly necessary to guarantee operational viability in commercial logistics.

---

## 4. Demonstration Scenarios (Scenarios A through F)

- **Scenario A (Basic Delivery Optimization):** 1 depot, 2 vehicles, 6 customer orders. Demonstrates capacity-aware routing, Leaflet map sequencing, and baseline comparison.
- **Scenario B (Operational Scale):** 1 depot, 3 vehicles, 30 customer orders with tight delivery windows, high-priority medical packages, and commercial payload demands.
- **Scenario C (Quantum QAOA Subproblem):** Extracts a 4-location cluster, formulates a 16-qubit QUBO, simulates QAOA on Qiskit Aer, decodes bitstrings, and benchmarks against classical brute force.
- **Scenario D (Vehicle Breakdown):** Simulates vehicle breakdown during transit, preserves completed deliveries, redistributes pending stops, and prompts dispatcher review.
- **Scenario E (Urgent Order Dynamic Insertion):** Injects a critical emergency medical package into active delivery routes, evaluating detour and SLA impacts.
- **Scenario F (Traffic Congestion Disruption):** Simulates a 2.5x traffic slowdown on key arteries, re-sequencing schedules to prevent delivery window breaches.

---

## 5. Getting Started &amp; Running Locally

### Prerequisites
- Python 3.11 or 3.12
- Node.js 18+ and npm

### Backend Setup
```bash
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\activate  # On Windows
# source .venv/bin/activate  # On Linux/macOS

# 2. Install dependencies
pip install fastapi "uvicorn[standard]" pydantic sqlalchemy ortools qiskit qiskit-aer numpy scipy httpx python-multipart pytest

# 3. Run automated backend test suite
$env:PYTHONPATH="."
pytest backend/tests

# 4. Run the standalone optimization verification
python verify_system.py

# 5. Start the FastAPI backend server
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```
API Documentation will be live at: `http://127.0.0.1:8000/docs`

### Frontend Setup
```bash
# 1. In a separate terminal, navigate to frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Check frontend lint and production build
npm run lint
npm run build

# 4. Start development server
npm run dev
```
The Frontend UI will be live at: `http://localhost:5173`

---

## 6. Docker Deployment

To build and run the entire application in a production-ready container:
```bash
# Build and run with Docker Compose v2
docker compose up --build
```
Access the frontend at `http://localhost:8000` and the API documentation at `http://localhost:8000/docs`. Docker Compose stores the SQLite database in the `lmd_data` named volume.

---

## 7. Automated Test Suite Results

The automated backend suite covers:
- `backend/tests/test_classical_optimizer.py`: Nearest Neighbor heuristic, OR-Tools Guided Local Search, and independent objective validator $J$.
- `backend/tests/test_quantum_qubo_qaoa.py`: QUBO matrix formulation, Ising Hamiltonian mapping, QAOA circuit synthesis, bitstring decoding, and feasibility checking.
- `backend/tests/test_hybrid_and_events.py`: Hybrid sub-tour orchestration, breakdown stop preservation, and urgent order dynamic insertion.
- `backend/tests/test_orders_vehicles.py`: Order and vehicle CRUD, validation of geographic coordinates, and time windows.

---

## 8. Known Limitations &amp; Future Research

1. **QUBO Encoding Density:** Direct position-based TSP encoding ($n^2$ variables) restricts standalone quantum optimization to $n \le 5$ on classical simulators. Future iterations should explore domain-wall encodings or cyclic permutation encodings ($O(n \log n)$).
2. **GPS Hardware Feed:** Telemetry simulation uses a deterministic local road-network model with urban detour factors. Physical hardware OBD-II/telematics integration is planned for future phases.
3. **Noisy Intermediate-Scale Quantum (NISQ) Hardware:** The current system uses Qiskit Aer statevector simulation; connecting to physical IBM Quantum or AWS Braket hardware via API tokens will introduce quantum decoherence and gate noise that will require error mitigation techniques.
