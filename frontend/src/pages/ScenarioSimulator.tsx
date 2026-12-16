import React, { useState, useEffect } from 'react';
import {
  Play,
  CheckCircle2,
} from 'lucide-react';
import { loadScenario, fetchScenarios } from '../api';

interface ScenarioSimulatorProps {
  onRefreshAll: () => Promise<void>;
  onOpenDisruptions: () => void;
}

export const ScenarioSimulator: React.FC<ScenarioSimulatorProps> = ({
  onRefreshAll,
  onOpenDisruptions
}) => {
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [loadingScenarioId, setLoadingScenarioId] = useState<string | null>(null);
  const [lastLoadedResult, setLastLoadedResult] = useState<any | null>(null);

  useEffect(() => {
    fetchScenarios().then(setScenarios).catch(console.error);
  }, []);

  const handleRunScenario = async (scenarioId: string) => {
    setLoadingScenarioId(scenarioId);
    try {
      const res = await loadScenario(scenarioId);
      setLastLoadedResult(res);
      await onRefreshAll();
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingScenarioId(null);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold text-cyan-400 uppercase tracking-wider">
              Simulation Sandbox
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-100 mt-1">Operational Scenario Simulator</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            1-Click reproducible test scenarios for classical routing, quantum subproblems, and adaptive disruptions.
          </p>
        </div>
      </div>

      {/* Scenario Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {scenarios.map((sc) => {
          const isLoading = loadingScenarioId === sc.id;

          return (
            <div
              key={sc.id}
              className="p-5 rounded-2xl bg-slate-900 border border-slate-800 hover:border-slate-700 transition-all shadow-xl flex flex-col justify-between space-y-4"
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-cyan-400 font-bold border border-slate-700">
                    {sc.id}
                  </span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800">
                    {sc.badge}
                  </span>
                </div>
                <h3 className="text-base font-bold text-slate-100">{sc.name}</h3>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">{sc.description}</p>
              </div>

              <button
                onClick={() => handleRunScenario(sc.id)}
                disabled={isLoading}
                className="w-full flex items-center justify-center gap-2 py-2.5 px-4 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold shadow-lg shadow-cyan-950/50 transition-colors disabled:opacity-50"
              >
                <Play className="w-3.5 h-3.5 fill-white" />
                <span>{isLoading ? 'Executing Scenario...' : 'Load & Run Scenario'}</span>
              </button>
            </div>
          );
        })}
      </div>

      {/* Last Executed Scenario Diff Box */}
      {lastLoadedResult && (
        <div className="p-5 rounded-2xl bg-slate-900 border border-cyan-800/60 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              Scenario Loaded &amp; Computed: {lastLoadedResult.name}
            </h3>
            <span className="text-[11px] font-mono text-slate-400">
              {lastLoadedResult.initial_optimization.routes_count} active vehicle routes generated
            </span>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs font-mono">
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] text-slate-400 block font-sans">Total Orders</span>
              <span className="text-slate-100 font-bold">{lastLoadedResult.initial_optimization.total_orders} stops</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] text-slate-400 block font-sans">Assigned Orders</span>
              <span className="text-emerald-400 font-bold">{lastLoadedResult.initial_optimization.assigned_orders} stops</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] text-slate-400 block font-sans">Total Distance</span>
              <span className="text-cyan-300 font-bold">{lastLoadedResult.initial_optimization.total_distance_km} km</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] text-slate-400 block font-sans">Operating Cost</span>
              <span className="text-slate-100 font-bold">${lastLoadedResult.initial_optimization.total_cost}</span>
            </div>
          </div>

          {/* If there was a disruption generated */}
          {lastLoadedResult.disruption_result?.proposed_diff && (
            <div className="p-4 rounded-xl bg-rose-950/40 border border-rose-800/80 flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold text-rose-400 uppercase tracking-wider">
                  Disruption Re-optimization Generated
                </span>
                <p className="text-xs text-rose-200 mt-1">
                  {lastLoadedResult.disruption_result.proposed_diff.explanation}
                </p>
              </div>
              <button
                onClick={onOpenDisruptions}
                className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold shadow-md transition-colors shrink-0"
              >
                Review &amp; Approve Plan
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
