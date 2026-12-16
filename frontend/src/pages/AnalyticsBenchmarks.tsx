import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  Play,
  DollarSign
} from 'lucide-react';
import { BenchmarkReportResponse, FleetAnalyticsResponse } from '../types';
import { fetchBenchmarks, runBenchmarkSuite } from '../api';

interface AnalyticsBenchmarksProps {
  analytics: FleetAnalyticsResponse | null;
}

export const AnalyticsBenchmarks: React.FC<AnalyticsBenchmarksProps> = ({ analytics }) => {
  const [benchmarkReport, setBenchmarkReport] = useState<BenchmarkReportResponse | null>(null);
  const [isRunningSuite, setIsRunningSuite] = useState<boolean>(false);

  useEffect(() => {
    fetchBenchmarks().then(setBenchmarkReport).catch(console.error);
  }, []);

  const handleRunSuite = async () => {
    setIsRunningSuite(true);
    try {
      const res = await runBenchmarkSuite();
      setBenchmarkReport(res);
    } catch (err) {
      console.error(err);
    } finally {
      setIsRunningSuite(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold text-cyan-400 uppercase tracking-wider">
              Comparative Benchmark Intelligence
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-100 mt-1">Analytics &amp; Benchmark Reports</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Empirical comparisons across Nearest Neighbor baseline, OR-Tools GLS, Pure QAOA, and Hybrid Orchestration.
          </p>
        </div>

        <button
          onClick={handleRunSuite}
          disabled={isRunningSuite}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold shadow-lg shadow-cyan-950/60 transition-colors disabled:opacity-50"
        >
          <Play className="w-4 h-4 fill-white" />
          <span>{isRunningSuite ? 'Executing Benchmark Suite...' : 'Run Automated Benchmark Suite'}</span>
        </button>
      </div>

      {/* Fleet Operating Cost Breakdown */}
      {analytics && (
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
          <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
            <DollarSign className="w-4 h-4 text-amber-400" />
            Operational Cost Breakdown
          </h3>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase font-bold block">Vehicle Mileage Cost</span>
              <div className="text-lg font-bold font-mono text-cyan-300 mt-1">
                ${analytics.cost_breakdown.mileage_cost}
              </div>
              <div className="text-[10px] text-slate-500 mt-1">Fuel / energy per km</div>
            </div>

            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase font-bold block">Fixed Dispatch Cost</span>
              <div className="text-lg font-bold font-mono text-slate-200 mt-1">
                ${analytics.cost_breakdown.fixed_dispatch_cost}
              </div>
              <div className="text-[10px] text-slate-500 mt-1">Vehicle rollout charges</div>
            </div>

            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase font-bold block">Driver Operations</span>
              <div className="text-lg font-bold font-mono text-slate-200 mt-1">
                ${analytics.cost_breakdown.driver_labor_cost}
              </div>
              <div className="text-[10px] text-slate-500 mt-1">Est. labor overhead (excl. route total)</div>
            </div>

            <div className="p-4 rounded-xl bg-slate-950 border border-emerald-800/60">
              <span className="text-[10px] text-emerald-400 uppercase font-bold block">Total Operating Cost</span>
              <div className="text-xl font-bold font-mono text-emerald-400 mt-1">
                ${analytics.cost_breakdown.total_operating_cost}
              </div>
              <div className="text-[10px] text-emerald-400/80 mt-1">Mileage + fixed dispatch</div>
            </div>
          </div>
        </div>
      )}

      {/* Benchmark Results Table */}
      {benchmarkReport && (
        <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-cyan-400" />
              Algorithm Performance Matrix ({benchmarkReport.results.length} Runs)
            </h3>
            <span className="text-xs font-mono text-slate-400">Identical distance &amp; cost matrices</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="py-2.5 px-3">Problem Size</th>
                  <th className="py-2.5 px-3">Algorithm</th>
                  <th className="py-2.5 px-3">Feasibility Rate</th>
                  <th className="py-2.5 px-3">Total Distance</th>
                  <th className="py-2.5 px-3">Operating Cost</th>
                  <th className="py-2.5 px-3">Lateness</th>
                  <th className="py-2.5 px-3">Latency (ms)</th>
                  <th className="py-2.5 px-3">Qubits</th>
                  <th className="py-2.5 px-3">Notes</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-sans">
                {benchmarkReport.results.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-2.5 px-3 font-mono font-bold text-slate-300">
                      {row.problem_size} stops
                    </td>
                    <td className="py-2.5 px-3">
                      <span className="font-semibold text-slate-200">{row.algorithm}</span>
                    </td>
                    <td className="py-2.5 px-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        row.feasibility_rate_pct === 100
                          ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                          : row.feasibility_rate_pct > 0
                          ? 'bg-purple-950 text-purple-400 border border-purple-800'
                          : 'bg-rose-950 text-rose-400 border border-rose-800'
                      }`}>
                        {row.feasibility_rate_pct}%
                      </span>
                    </td>
                    <td className="py-2.5 px-3 font-mono font-bold text-cyan-300">{row.avg_distance_km} km</td>
                    <td className="py-2.5 px-3 font-mono text-slate-200">${row.avg_cost}</td>
                    <td className="py-2.5 px-3 font-mono text-slate-300">{row.avg_lateness_min} min</td>
                    <td className="py-2.5 px-3 font-mono text-slate-400">{row.avg_latency_ms} ms</td>
                    <td className="py-2.5 px-3 font-mono text-purple-400">
                      {row.qubit_count ? `${row.qubit_count} q` : '—'}
                    </td>
                    <td className="py-2.5 px-3 text-slate-400 text-[11px] max-w-xs truncate" title={row.notes}>
                      {row.notes}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Scientific Assessment Callout */}
          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-300 space-y-1.5">
            <div className="font-bold text-cyan-300">Scientific Benchmark Evaluation:</div>
            <p className="leading-relaxed text-slate-400">
              {benchmarkReport.comparison_analysis?.scientific_assessment ||
                'QAOA at current depth acts as a stochastic candidate generator. Classical feasibility validation preserves delivery integrity.'}
            </p>
          </div>
        </div>
      )}
    </div>
  );
};
