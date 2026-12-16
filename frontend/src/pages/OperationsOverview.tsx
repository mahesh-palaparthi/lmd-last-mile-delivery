import React from 'react';
import {
  Package,
  Truck,
  TrendingUp,
  DollarSign,
  Clock,
  AlertTriangle,
  Play,
  RotateCcw,
  Zap,
  CheckCircle2
} from 'lucide-react';
import { FleetAnalyticsResponse, Route, Order } from '../types';
import { RouteMap } from '../components/RouteMap';

interface OperationsOverviewProps {
  analytics: FleetAnalyticsResponse | null;
  routes: Route[];
  orders: Order[];
  onTriggerOptimization: (algorithm: 'OR-Tools' | 'Hybrid-QAOA' | 'NearestNeighbor') => void;
  onResetDefaults: () => void;
  onOpenDisruptions: () => void;
  isOptimizing: boolean;
}

export const OperationsOverview: React.FC<OperationsOverviewProps> = ({
  analytics,
  routes,
  orders,
  onTriggerOptimization,
  onResetDefaults,
  onOpenDisruptions,
  isOptimizing
}) => {
  const kpis = analytics?.kpis;
  const unassigned = orders.filter(o => !o.assigned_vehicle_id);

  return (
    <div className="space-y-6">
      {/* Top Banner & Quick Controls */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 p-5 rounded-2xl bg-gradient-to-r from-slate-900 via-slate-900 to-cyan-950/40 border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span>
            <span className="text-xs font-mono font-semibold text-emerald-400 uppercase tracking-wider">
              Fleet Operations Live
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-100 mt-1">Dispatch &amp; Optimization Command</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Real-time monitoring of multi-vehicle routing, time window compliance, and quantum sub-tours.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => onTriggerOptimization('OR-Tools')}
            disabled={isOptimizing}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition-colors disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5 text-emerald-400" />
            <span>OR-Tools Optimize</span>
          </button>

          <button
            onClick={() => onTriggerOptimization('Hybrid-QAOA')}
            disabled={isOptimizing}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold shadow-lg shadow-cyan-950/60 transition-colors disabled:opacity-50"
          >
            <Zap className="w-3.5 h-3.5 text-white" />
            <span>{isOptimizing ? 'Optimizing...' : 'Run Hybrid QAOA'}</span>
          </button>

          <button
            onClick={onResetDefaults}
            disabled={isOptimizing}
            className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-200 border border-slate-700 transition-colors"
            title="Reset Default Orders & Fleet"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3.5">
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center justify-between text-slate-400 mb-1.5">
            <span className="text-[11px] font-medium">Total Orders</span>
            <Package className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-xl font-bold font-mono text-slate-100">{kpis?.total_orders || orders.length}</div>
          <div className="text-[10px] text-slate-400 mt-1 flex items-center gap-1">
            <span className="text-emerald-400">{kpis?.in_transit_orders || 0} assigned</span>
          </div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center justify-between text-slate-400 mb-1.5">
            <span className="text-[11px] font-medium">Active Fleet</span>
            <Truck className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-xl font-bold font-mono text-slate-100">
            {kpis?.active_vehicles || routes.length} / {analytics?.vehicle_utilizations.length || 3}
          </div>
          <div className="text-[10px] text-slate-400 mt-1">Vehicles dispatched</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center justify-between text-slate-400 mb-1.5">
            <span className="text-[11px] font-medium">Total Distance</span>
            <TrendingUp className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-xl font-bold font-mono text-slate-100">{kpis?.total_distance_km || 0} km</div>
          <div className="text-[10px] text-slate-400 mt-1">Combined route travel</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center justify-between text-slate-400 mb-1.5">
            <span className="text-[11px] font-medium">Est. Operating Cost</span>
            <DollarSign className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-xl font-bold font-mono text-slate-100">${kpis?.total_operating_cost || 0}</div>
          <div className="text-[10px] text-slate-400 mt-1">Fixed dispatch + mileage</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center justify-between text-slate-400 mb-1.5">
            <span className="text-[11px] font-medium">On-Time SLA</span>
            <Clock className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-xl font-bold font-mono text-emerald-400">
            {kpis?.on_time_delivery_rate_pct || 100}%
          </div>
          <div className="text-[10px] text-slate-400 mt-1">{kpis?.delayed_orders || 0} window breaches</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center justify-between text-slate-400 mb-1.5">
            <span className="text-[11px] font-medium">Fleet Utilization</span>
            <CheckCircle2 className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-xl font-bold font-mono text-cyan-400">
            {kpis?.fleet_utilization_pct || 0}%
          </div>
          <div className="text-[10px] text-slate-400 mt-1">Cargo capacity filled</div>
        </div>
      </div>

      {/* Main Map & Route Overview Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Map Column */}
        <div className="lg:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
              Interactive Delivery Network Map
            </h3>
            <span className="text-xs text-slate-400 font-mono">Fleet &amp; delivery route visualization</span>
          </div>

          <RouteMap routes={routes} unassignedOrders={unassigned} height="480px" />
        </div>

        {/* Fleet Route Summary Column */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">
              Dispatched Routes ({routes.length})
            </h3>
          </div>

          <div className="space-y-3 max-h-[480px] overflow-y-auto pr-1">
            {routes.length === 0 ? (
              <div className="p-6 rounded-xl bg-slate-900 border border-slate-800 text-center text-xs text-slate-400">
                No active routes generated. Click 'Run Hybrid QAOA' or 'OR-Tools Optimize' to generate route plans.
              </div>
            ) : (
              routes.map((route, idx) => (
                <div
                  key={route.id || idx}
                  className="p-4 rounded-xl bg-slate-900/90 border border-slate-800 hover:border-slate-700 transition-all shadow-md space-y-2.5"
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="text-[10px] font-mono font-bold text-cyan-400 px-1.5 py-0.5 rounded bg-cyan-950 border border-cyan-800">
                        {route.vehicle_id}
                      </span>
                      <h4 className="text-xs font-bold text-slate-100 mt-1">
                        {route.vehicle_name || route.vehicle_id}
                      </h4>
                    </div>
                    <span className="text-xs font-mono font-bold text-slate-200">${route.total_cost}</span>
                  </div>

                  <div className="grid grid-cols-3 gap-2 py-1.5 px-2.5 rounded-lg bg-slate-950/70 border border-slate-800/80 text-[11px]">
                    <div>
                      <span className="text-slate-400 block text-[10px]">Stops</span>
                      <span className="font-semibold text-slate-200">{route.stops.length - 2} deliveries</span>
                    </div>
                    <div>
                      <span className="text-slate-400 block text-[10px]">Distance</span>
                      <span className="font-semibold text-cyan-300">{route.total_distance_km} km</span>
                    </div>
                    <div>
                      <span className="text-slate-400 block text-[10px]">Duration</span>
                      <span className="font-semibold text-slate-200">{route.total_duration_minutes}m</span>
                    </div>
                  </div>

                  <div className="text-[10px] text-slate-400 flex items-center justify-between">
                    <span>Algorithm: {route.algorithm_used}</span>
                    <span className="font-semibold text-emerald-400">Load: {route.total_demand} units</span>
                  </div>
                </div>
              ))
            )}

            {/* Disruption Alert Card */}
            {(kpis?.pending_disruptions_count || 0) > 0 && (
              <div className="p-4 rounded-xl bg-rose-950/40 border border-rose-800/60 flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <AlertTriangle className="w-5 h-5 text-rose-400 animate-pulse" />
                  <div>
                    <div className="text-xs font-bold text-rose-300">Pending Operational Disruption</div>
                    <div className="text-[11px] text-rose-400/80">Vehicle breakdown or dynamic order awaits review</div>
                  </div>
                </div>
                <button
                  onClick={onOpenDisruptions}
                  className="px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold shadow-md transition-colors"
                >
                  Review
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
