import React, { useState } from 'react';
import {
  Play,
  Sliders,
  Activity,
  Info,
  Terminal
} from 'lucide-react';
import { QAOARunResponse } from '../types';
import { runQAOA } from '../api';

export const QuantumLab: React.FC = () => {
  const [numNodes, setNumNodes] = useState<number>(4);
  const [reps, setReps] = useState<number>(1);
  const [shots, setShots] = useState<number>(1024);
  const [maxiter, setMaxiter] = useState<number>(25);
  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [experimentResult, setExperimentResult] = useState<QAOARunResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string>('');

  const numQubits = numNodes * numNodes;

  const handleExecuteQAOA = async () => {
    setIsRunning(true);
    setErrorMsg('');
    try {
      const res = await runQAOA(numNodes, reps, shots, maxiter);
      setExperimentResult(res);
    } catch (err: any) {
      setErrorMsg(err.message || 'QAOA experiment execution failed');
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-gradient-to-r from-slate-900 via-slate-900 to-cyan-950/50 border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-cyan-400 animate-pulse"></span>
            <span className="text-xs font-mono font-bold text-cyan-400 uppercase tracking-wider">
              Quantum Optimization Lab &middot; Qiskit Aer
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-100 mt-1">QAOA &amp; QUBO Research Workbench</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Formulate position-based QUBO/Ising models, parameterize QAOA circuits, and benchmark on local statevector simulators.
          </p>
        </div>

        <button
          onClick={handleExecuteQAOA}
          disabled={isRunning}
          className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold shadow-lg shadow-cyan-950/60 transition-colors disabled:opacity-50"
        >
          <Play className="w-4 h-4 fill-white" />
          <span>{isRunning ? 'Simulating on Aer...' : 'Execute QAOA Circuit'}</span>
        </button>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl bg-rose-950/80 border border-rose-800 text-rose-300 text-xs">
          {errorMsg}
        </div>
      )}

      {/* Grid: Formulation Math & Circuit Parameter Config */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Math & QUBO Specification */}
        <div className="lg:col-span-2 p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
              <Terminal className="w-4 h-4 text-cyan-400" />
              Documented QUBO Formulation (TSP Subproblem)
            </h3>
            <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
              Binary Quadratic Model
            </span>
          </div>

          <div className="space-y-3 text-xs text-slate-300 leading-relaxed font-sans">
            <p>
              In our position-based TSP encoding, binary variable <code className="text-cyan-300 font-mono">x[i, t] = 1</code> indicates that customer location <code className="text-cyan-300 font-mono">i</code> is visited at tour sequence step <code className="text-cyan-300 font-mono">t</code> (<code className="text-slate-200 font-mono">0 ≤ i, t &lt; n</code>).
            </p>

            {/* Math Formula Card */}
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 font-mono text-[11px] space-y-2 text-cyan-200">
              <div className="text-slate-400 uppercase text-[10px] font-sans font-bold">Cost Hamiltonian Objective:</div>
              <div>H_C(x) = ∑_t ∑_(i ≠ j) d_ij · x[i, t] · x[j, (t + 1) mod n] + A · (C_1 + C_2)</div>
              <div className="text-slate-400 text-[10px] pt-1">
                Where penalty term A &gt; max(d) and encoded binary constraints:
              </div>
              <div className="text-slate-400 text-[10px]">
                C_1 = ∑_t (∑_i x[i, t] − 1)²  [Exactly one location per step]
              </div>
              <div className="text-slate-400 text-[10px]">
                C_2 = ∑_i (∑_t x[i, t] − 1)²  [Each location visited once]
              </div>
            </div>

            <div className="p-3 rounded-xl bg-slate-950/70 border border-slate-800 text-[11px] text-slate-400">
              <strong>Ising Hamiltonian Mapping:</strong> Using the transformation <code className="text-cyan-300 font-mono">x_k = (1 − Z_k)/2</code>, the QUBO is mapped to single-qubit <code className="text-cyan-300 font-mono">Z_k</code> and two-qubit <code className="text-cyan-300 font-mono">Z_j Z_k</code> interactions on <code className="text-cyan-300 font-mono">N = n²</code> qubits.
            </div>
          </div>
        </div>

        {/* Experiment Configuration Slider Panel */}
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
              <Sliders className="w-4 h-4 text-cyan-400" />
              Circuit Configuration
            </h3>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 font-bold">
              {numQubits} Qubits
            </span>
          </div>

          <div className="space-y-4 text-xs">
            {/* Number of locations */}
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <label htmlFor="quantum-num-nodes">Subproblem Locations (n):</label>
                <span className="font-mono font-bold text-cyan-400">{numNodes} nodes ({numQubits} qubits)</span>
              </div>
              <input
                id="quantum-num-nodes"
                name="num_nodes"
                type="range"
                min="3"
                max="5"
                value={numNodes}
                onChange={(e) => setNumNodes(parseInt(e.target.value))}
                className="w-full accent-cyan-500 bg-slate-800"
              />
              <span className="text-[10px] text-slate-500">n=3 (9q), n=4 (16q), n=5 (25q)</span>
            </div>

            {/* QAOA Circuit Depth (p) */}
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <label htmlFor="quantum-qaoa-reps">QAOA Depth (p layers):</label>
                <span className="font-mono font-bold text-cyan-400">{reps} layer{reps > 1 ? 's' : ''}</span>
              </div>
              <input
                id="quantum-qaoa-reps"
                name="qaoa_reps"
                type="range"
                min="1"
                max="3"
                value={reps}
                onChange={(e) => setReps(parseInt(e.target.value))}
                className="w-full accent-cyan-500 bg-slate-800"
              />
            </div>

            {/* Simulator Measurement Shots */}
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <label htmlFor="quantum-shots">Measurement Shots:</label>
                <span className="font-mono font-bold text-cyan-400">{shots} shots</span>
              </div>
              <select
                id="quantum-shots"
                name="shots"
                value={shots}
                onChange={(e) => setShots(parseInt(e.target.value))}
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-200"
              >
                <option value="256">256 shots (Fast)</option>
                <option value="512">512 shots</option>
                <option value="1024">1024 shots (Standard)</option>
                <option value="2048">2048 shots (High Resolution)</option>
              </select>
            </div>

            {/* Classical COBYLA iterations */}
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <label htmlFor="quantum-maxiter">Classical Optimizer Maxiter:</label>
                <span className="font-mono font-bold text-cyan-400">{maxiter} iterations</span>
              </div>
              <input
                id="quantum-maxiter"
                name="maxiter"
                type="range"
                min="10"
                max="50"
                step="5"
                value={maxiter}
                onChange={(e) => setMaxiter(parseInt(e.target.value))}
                className="w-full accent-cyan-500 bg-slate-800"
              />
              <span className="text-[10px] text-slate-500">SciPy COBYLA optimizer for parameters γ, β</span>
            </div>

            <div className="pt-2 border-t border-slate-800 text-[11px] text-slate-400">
              <span className="text-slate-300 font-semibold">Backend:</span> Qiskit Aer (AerSimulator)
            </div>
          </div>
        </div>
      </div>

      {/* Results Section */}
      {experimentResult && (
        <div className="space-y-6">
          {/* Summary Metric Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-[10px] uppercase font-bold text-slate-400 block">Classical Optimal</span>
              <div className="text-xl font-bold font-mono text-emerald-400 mt-1">
                {experimentResult.optimal_classical_cost} km
              </div>
              <div className="text-[10px] font-mono text-slate-400 mt-1">
                Route: [{experimentResult.optimal_classical_route.join(' → ')}]
              </div>
            </div>

            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-[10px] uppercase font-bold text-slate-400 block">Quantum Best Candidate</span>
              <div className="text-xl font-bold font-mono text-cyan-300 mt-1">
                {experimentResult.best_quantum_cost !== null ? `${experimentResult.best_quantum_cost} km` : 'Infeasible'}
              </div>
              <div className="text-[10px] font-mono text-slate-400 mt-1">
                {experimentResult.is_quantum_best_feasible ? (
                  <span className="text-emerald-400">Permutation Feasible</span>
                ) : (
                  <span className="text-rose-400">Violated Constraints</span>
                )}
              </div>
            </div>

            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-[10px] uppercase font-bold text-slate-400 block">Feasibility Rate</span>
              <div className="text-xl font-bold font-mono text-purple-400 mt-1">
                {experimentResult.feasibility_rate}%
              </div>
              <div className="text-[10px] text-slate-400 mt-1">
                Valid permutations sampled
              </div>
            </div>

            <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
              <span className="text-[10px] uppercase font-bold text-slate-400 block">Execution &amp; Gate Count</span>
              <div className="text-xl font-bold font-mono text-slate-100 mt-1">
                {experimentResult.execution_time_ms} ms
              </div>
              <div className="text-[10px] text-slate-400 mt-1">
                Total Gates: {experimentResult.total_circuit_gates}
              </div>
            </div>
          </div>

          {/* Scientific Conclusion Callout */}
          <div className="p-4 rounded-xl bg-cyan-950/40 border border-cyan-800/60 flex items-start gap-3">
            <Info className="w-5 h-5 text-cyan-400 shrink-0 mt-0.5" />
            <div className="text-xs text-cyan-200 leading-relaxed">
              <div className="font-bold text-cyan-300 mb-0.5">Scientific Evaluation &amp; Quantum Assessment:</div>
              {experimentResult.scientific_conclusion}
            </div>
          </div>

          {/* Sampled Candidates & Bitstring Histogram Table */}
          <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
                <Activity className="w-4 h-4 text-cyan-400" />
                Sampled Measurement Outcomes &amp; Decoded Candidates ({experimentResult.top_candidates.length})
              </h3>
              <span className="text-[10px] font-mono text-slate-400">
                Sorted by measurement frequency
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 uppercase tracking-wider font-semibold">
                    <th className="py-2.5 px-3">Bitstring (x_0..x_N-1)</th>
                    <th className="py-2.5 px-3">Frequency</th>
                    <th className="py-2.5 px-3">Probability</th>
                    <th className="py-2.5 px-3">Decoded Tour</th>
                    <th className="py-2.5 px-3">True Distance</th>
                    <th className="py-2.5 px-3">QUBO Energy</th>
                    <th className="py-2.5 px-3">Constraint Validity</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-sans">
                  {experimentResult.top_candidates.map((cand, idx) => (
                    <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-2.5 px-3 font-mono text-cyan-300 font-bold">{cand.bitstring}</td>
                      <td className="py-2.5 px-3 font-mono text-slate-200">{cand.counts}</td>
                      <td className="py-2.5 px-3 font-mono text-slate-300">{(cand.probability * 100).toFixed(2)}%</td>
                      <td className="py-2.5 px-3 font-mono text-slate-200">
                        [{cand.decoded_route.join(' → ')}]
                      </td>
                      <td className="py-2.5 px-3 font-mono text-emerald-400 font-bold">{cand.route_cost} km</td>
                      <td className="py-2.5 px-3 font-mono text-slate-400">{cand.qubo_energy}</td>
                      <td className="py-2.5 px-3">
                        {cand.is_feasible ? (
                          <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 font-semibold text-[10px]">
                            FEASIBLE
                          </span>
                        ) : (
                          <span
                            className="px-2 py-0.5 rounded bg-rose-950 text-rose-400 border border-rose-800 text-[10px]"
                            title={cand.violations.join('; ')}
                          >
                            INVALID
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
