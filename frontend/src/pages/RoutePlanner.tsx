import React, { useState } from 'react';
import {
  Play,
  Zap,
  Truck,
  CheckCircle,
  AlertCircle,
  TrendingDown,
  Layers
} from 'lucide-react';
import { Route, Order } from '../types';
import { RouteMap } from '../components/RouteMap';
import { fetchBaselineComparison } from '../api';

interface RoutePlannerProps {
  routes: Route[];
  orders: Order[];
  onTriggerOptimization: (algorithm: 'OR-Tools' | 'Hybrid-QAOA' | 'NearestNeighbor') => Promise<any>;
  isOptimizing: boolean;
}

export const RoutePlanner: React.FC<RoutePlannerProps> = ({
  routes,
  orders,
  onTriggerOptimization,
  isOptimizing
}) => {
  const [selectedVehicleId, setSelectedVehicleId] = useState<string | null>(null);
  const [comparisonData, setComparisonData] = useState<any | null>(null);
  const [activeTab, setActiveTab] = useState<'stops' | 'comparison'>('stops');

  const unassigned = orders.filter(o => !o.assigned_vehicle_id);

  const activeRoute = selectedVehicleId
    ? routes.find(r => r.vehicle_id === selectedVehicleId)
    : routes[0];

  const handleRunComparison = async () => {
    try {
      const data = await fetchBaselineComparison();
      setComparisonData(data);
      setActiveTab('comparison');
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Header & Solver Control Toolbar */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-semibold text-cyan-400 uppercase tracking-wider">
              Optimization Workbench
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-100 mt-1">Multi-Vehicle Route Planner</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Construct time-window and capacity constrained delivery sequences with classical OR-Tools &amp; QAOA sub-tours.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => onTriggerOptimization('NearestNeighbor')}
            disabled={isOptimizing}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition-colors disabled:opacity-50"
          >
            <span>Nearest Neighbor Baseline</span>
          </button>

          <button
            onClick={() => onTriggerOptimization('OR-Tools')}
            disabled={isOptimizing}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-emerald-400 text-xs font-semibold border border-slate-700 transition-colors disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5" />
            <span>OR-Tools GLS</span>
          </button>

          <button
            onClick={() => onTriggerOptimization('Hybrid-QAOA')}
            disabled={isOptimizing}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold shadow-lg shadow-cyan-950/60 transition-colors disabled:opacity-50"
          >
            <Zap className="w-3.5 h-3.5" />
            <span>{isOptimizing ? 'Computing...' : 'Solve with Hybrid QAOA'}</span>
          </button>

          <button
            onClick={handleRunComparison}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-indigo-950/70 hover:bg-indigo-900 text-indigo-300 text-xs font-semibold border border-indigo-800 transition-colors"
          >
            <Layers className="w-3.5 h-3.5" />
            <span>Compare Baseline</span>
          </button>
        </div>
      </div>

      {/* Main Map View */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          {/* Vehicle Filter Tabs */}
          <div className="flex items-center gap-2 overflow-x-auto pb-1">
            <button
              onClick={() => setSelectedVehicleId(null)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                selectedVehicleId === null
                  ? 'bg-cyan-950 text-cyan-300 border border-cyan-800 font-semibold'
                  : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'
              }`}
            >
              All Vehicles ({routes.length})
            </button>
            {routes.map((r) => (
              <button
                key={r.vehicle_id}
                onClick={() => setSelectedVehicleId(r.vehicle_id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors flex items-center gap-1.5 ${
                  selectedVehicleId === r.vehicle_id
                    ? 'bg-cyan-950 text-cyan-300 border border-cyan-800 font-semibold'
                    : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'
                }`}
              >
                <Truck className="w-3.5 h-3.5" />
                <span>{r.vehicle_name || r.vehicle_id}</span>
              </button>
            ))}
          </div>

          <div className="text-xs text-slate-400 font-mono hidden sm:block shrink-0 whitespace-nowrap">
            {routes.reduce((acc, r) => acc + (r.stops.length - 2), 0)} stops sequenced
          </div>
        </div>

        <RouteMap
          routes={routes}
          unassignedOrders={unassigned}
          selectedVehicleId={selectedVehicleId}
          height="520px"
        />
      </div>

      {/* Stop Sequencer & Baseline Comparison Tabs */}
      <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setActiveTab('stops')}
              className={`text-xs font-bold uppercase tracking-wider pb-1 border-b-2 transition-colors ${
                activeTab === 'stops'
                  ? 'border-cyan-400 text-cyan-300'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              Delivery Stop Sequence &middot; {activeRoute?.vehicle_name || activeRoute?.vehicle_id || 'All'}
            </button>

            {comparisonData && (
              <button
                onClick={() => setActiveTab('comparison')}
                className={`text-xs font-bold uppercase tracking-wider pb-1 border-b-2 transition-colors flex items-center gap-1 ${
                  activeTab === 'comparison'
                    ? 'border-indigo-400 text-indigo-300'
                    : 'border-transparent text-slate-400 hover:text-slate-200'
                }`}
              >
                <span>Solver Baseline Comparison</span>
                <span className="text-[10px] px-1.5 rounded bg-indigo-950 text-indigo-400 border border-indigo-800">
                  Fair Test
                </span>
              </button>
            )}
          </div>

          {activeRoute && (
            <div className="flex items-center gap-4 text-xs font-mono text-slate-400">
              <span>Dist: <strong className="text-slate-200">{activeRoute.total_distance_km} km</strong></span>
              <span>Time: <strong className="text-slate-200">{activeRoute.total_duration_minutes} min</strong></span>
              <span>Cost: <strong className="text-slate-200">${activeRoute.total_cost}</strong></span>
              <span>Load: <strong className="text-slate-200">{activeRoute.total_demand} units</strong></span>
            </div>
          )}
        </div>

        {activeTab === 'stops' ? (
          /* Sequenced Stops Table */
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 uppercase tracking-wider font-semibold">
                  <th className="py-2.5 px-3">#</th>
                  <th className="py-2.5 px-3">Stop Type</th>
                  <th className="py-2.5 px-3">Order ID</th>
                  <th className="py-2.5 px-3">Customer / Location</th>
                  <th className="py-2.5 px-3">Demand</th>
                  <th className="py-2.5 px-3">Planned ETA</th>
                  <th className="py-2.5 px-3">Permitted Window</th>
                  <th className="py-2.5 px-3">Leg Distance</th>
                  <th className="py-2.5 px-3">Window Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-sans">
                {activeRoute?.stops.map((s, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-2.5 px-3 font-mono font-bold text-slate-300">
                      {s.sequence_index}
                    </td>
                    <td className="py-2.5 px-3">
                      {s.stop_type === 'depot_start' ? (
                        <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-400 border border-rose-800 text-[10px] font-semibold">
                          DEPOT START
                        </span>
                      ) : s.stop_type === 'depot_end' ? (
                        <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-400 border border-rose-800 text-[10px] font-semibold">
                          DEPOT END
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 text-[10px] font-semibold">
                          DELIVERY
                        </span>
                      )}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-slate-300">{s.order_id || '—'}</td>
                    <td className="py-2.5 px-3">
                      <div className="font-semibold text-slate-200">{s.customer_name}</div>
                      <div className="text-[11px] text-slate-400">{s.address}</div>
                    </td>
                    <td className="py-2.5 px-3 font-mono text-slate-300">
                      {s.demand > 0 ? `${s.demand} kg` : '—'}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-cyan-300 font-semibold">
                      +{s.arrival_time_minute} min
                    </td>
                    <td className="py-2.5 px-3 font-mono text-slate-400">
                      {s.time_window_start !== null && s.time_window_end !== null
                        ? `${s.time_window_start}m – ${s.time_window_end}m`
                        : '—'}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-slate-300">{s.distance_from_prev_km} km</td>
                    <td className="py-2.5 px-3">
                      {s.lateness_minute > 0 ? (
                        <span className="flex items-center gap-1 text-rose-400 font-semibold text-[11px]">
                          <AlertCircle className="w-3.5 h-3.5" />
                          <span>+{s.lateness_minute}m late</span>
                        </span>
                      ) : (
                        <span className="flex items-center gap-1 text-emerald-400 font-medium text-[11px]">
                          <CheckCircle className="w-3.5 h-3.5" />
                          <span>On-Time</span>
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          /* Solver Baseline Comparison Tab */
          comparisonData && (
            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Nearest Neighbor Card */}
                <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-400 uppercase">Baseline Solver</span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                      Greedy
                    </span>
                  </div>
                  <h4 className="text-sm font-bold text-slate-200">
                    {comparisonData.baseline_nearest_neighbor.algorithm}
                  </h4>
                  <div className="grid grid-cols-2 gap-2 text-xs font-mono">
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Total Distance</span>
                      <span className="text-slate-100 font-bold">{comparisonData.baseline_nearest_neighbor.distance_km} km</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Operating Cost</span>
                      <span className="text-slate-100 font-bold">${comparisonData.baseline_nearest_neighbor.cost}</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Total Lateness</span>
                      <span className="text-amber-400 font-bold">{comparisonData.baseline_nearest_neighbor.lateness_minutes} min</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Solve Latency</span>
                      <span className="text-cyan-400 font-bold">{comparisonData.baseline_nearest_neighbor.execution_time_ms} ms</span>
                    </div>
                  </div>
                </div>

                {/* OR-Tools Card */}
                <div className="p-4 rounded-xl bg-slate-950 border border-cyan-800/50 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-cyan-400 uppercase">Production Engine</span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800">
                      Guided Local Search
                    </span>
                  </div>
                  <h4 className="text-sm font-bold text-slate-100">
                    {comparisonData.primary_ortools.algorithm}
                  </h4>
                  <div className="grid grid-cols-2 gap-2 text-xs font-mono">
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Total Distance</span>
                      <span className="text-emerald-400 font-bold">{comparisonData.primary_ortools.distance_km} km</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Operating Cost</span>
                      <span className="text-emerald-400 font-bold">${comparisonData.primary_ortools.cost}</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Total Lateness</span>
                      <span className="text-emerald-400 font-bold">{comparisonData.primary_ortools.lateness_minutes} min</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800/80">
                      <span className="text-[10px] text-slate-400 block font-sans">Solve Latency</span>
                      <span className="text-cyan-400 font-bold">{comparisonData.primary_ortools.execution_time_ms} ms</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Improvement Summary Banner */}
              <div className="p-4 rounded-xl bg-emerald-950/40 border border-emerald-800/60 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-emerald-900/60 text-emerald-400">
                    <TrendingDown className="w-5 h-5" />
                  </div>
                  <div>
                    <h5 className="text-xs font-bold text-emerald-300">
                      Optimization Improvement Verified
                    </h5>
                    <p className="text-[11px] text-emerald-400/80">
                      OR-Tools Guided Local Search reduced delivery distance by{' '}
                      <strong>{comparisonData.distance_improvement_pct}%</strong> and operating cost by{' '}
                      <strong>{comparisonData.cost_improvement_pct}%</strong> compared to Nearest Neighbor.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )
        )}
      </div>
    </div>
  );
};
