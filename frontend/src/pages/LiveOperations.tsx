import React, { useEffect, useState } from 'react';
import {
  Radio,
  Play,
  Pause,
  FastForward,
  RotateCcw,
  CheckCircle,
  Clock,
  Truck,
  Activity
} from 'lucide-react';
import { Route, Vehicle, Order } from '../types';
import { RouteMap } from '../components/RouteMap';

interface LiveOperationsProps {
  routes: Route[];
  vehicles: Vehicle[];
  orders: Order[];
  onTriggerOptimization: (algorithm: 'OR-Tools' | 'Hybrid-QAOA' | 'NearestNeighbor') => void;
}

export const LiveOperations: React.FC<LiveOperationsProps> = ({
  routes,
  vehicles,
  orders,
  onTriggerOptimization
}) => {
  // Simulated operational clock in minutes from shift start (0 = 08:00 AM)
  const [simulatedMinute, setSimulatedMinute] = useState<number>(90); // 09:30 AM default
  const [isPlaying, setIsPlaying] = useState<boolean>(false);

  // Advance time
  const advanceTime = (mins: number) => {
    setSimulatedMinute((prev) => Math.min(480, prev + mins));
  };

  const resetTime = () => {
    setSimulatedMinute(0);
    setIsPlaying(false);
  };

  useEffect(() => {
    if (!isPlaying) return;
    const timer = window.setInterval(() => {
      setSimulatedMinute((current) => Math.min(480, current + 15));
    }, 1000);
    return () => window.clearInterval(timer);
  }, [isPlaying]);

  useEffect(() => {
    if (simulatedMinute >= 480) setIsPlaying(false);
  }, [simulatedMinute]);

  const formatClock = (minute: number) => {
    const hours = Math.floor(minute / 60) + 8;
    const mins = minute % 60;
    const ampm = hours >= 12 ? 'PM' : 'AM';
    const displayHours = hours > 12 ? hours - 12 : hours;
    return `${String(displayHours).padStart(2, '0')}:${String(mins).padStart(2, '0')} ${ampm}`;
  };

  // Compute completed stops up to simulatedMinute
  let completedCount = 0;
  let inTransitCount = 0;
  let remainingCount = 0;

  routes.forEach((r) => {
    r.stops.forEach((s) => {
      if (s.stop_type === 'delivery') {
        if (s.departure_time_minute <= simulatedMinute) {
          completedCount++;
        } else if (s.arrival_time_minute <= simulatedMinute) {
          inTransitCount++;
        } else {
          remainingCount++;
        }
      }
    });
  });

  return (
    <div className="space-y-6">
      {/* Simulation Control Bar */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-gradient-to-r from-slate-900 via-slate-900 to-emerald-950/40 border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <Radio className="w-4 h-4 text-emerald-400 animate-pulse" />
            <span className="text-xs font-mono font-bold text-emerald-400 uppercase tracking-wider">
              Telemetry Simulation Control
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-100 mt-1">Live Dispatch Telemetry</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Simulated vehicle progression along planned routes; this is not live GPS tracking.
          </p>
          <div className="mt-3 flex flex-wrap items-center gap-3">
            <span className="text-[11px] text-slate-400">
              {orders.filter((order) => !order.assigned_vehicle_id).length} unassigned orders
            </span>
            <button
              type="button"
              onClick={() => onTriggerOptimization('OR-Tools')}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-[11px] font-semibold text-slate-200 transition-colors hover:bg-slate-700"
            >
              Recalculate routes
            </button>
          </div>
        </div>

        {/* Clock & Stepper Controls */}
        <div className="flex items-center gap-4 bg-slate-950 px-4 py-2.5 rounded-xl border border-slate-800">
          <div className="text-center pr-4 border-r border-slate-800">
            <span className="text-[10px] text-slate-400 uppercase font-bold tracking-wider block">
              Simulated Time
            </span>
            <span className="text-lg font-mono font-bold text-cyan-300">
              {formatClock(simulatedMinute)}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setIsPlaying((playing) => !playing)}
              disabled={!isPlaying && simulatedMinute >= 480}
              className="px-2.5 py-1.5 rounded-lg bg-emerald-800 hover:bg-emerald-700 text-white text-xs font-semibold flex items-center gap-1 transition-colors disabled:opacity-50"
              aria-label={isPlaying ? 'Pause simulation' : 'Play simulation'}
            >
              {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
              <span>{isPlaying ? 'Pause' : 'Play'}</span>
            </button>
            <button
              onClick={() => advanceTime(15)}
              className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center gap-1 transition-colors"
            >
              <span>+15m</span>
            </button>
            <button
              onClick={() => advanceTime(30)}
              className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center gap-1 transition-colors"
            >
              <FastForward className="w-3.5 h-3.5" />
              <span>+30m</span>
            </button>
            <button
              onClick={() => advanceTime(60)}
              className="px-2.5 py-1.5 rounded-lg bg-cyan-700 hover:bg-cyan-600 text-white text-xs font-semibold flex items-center gap-1 transition-colors"
            >
              <FastForward className="w-3.5 h-3.5" />
              <span>+1 Hour</span>
            </button>
            <button
              onClick={resetTime}
              className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-200 transition-colors"
              title="Reset Simulation Clock"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Progress KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
            <span>Completed Deliveries</span>
            <CheckCircle className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-xl font-bold font-mono text-emerald-400">{completedCount} packages</div>
          <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
            <div
              className="bg-emerald-500 h-full rounded-full transition-all duration-500"
              style={{
                width: `${(completedCount / Math.max(1, completedCount + inTransitCount + remainingCount)) * 100}%`
              }}
            ></div>
          </div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
            <span>Currently In-Service</span>
            <Activity className="w-4 h-4 text-cyan-400 animate-pulse" />
          </div>
          <div className="text-xl font-bold font-mono text-cyan-300">{inTransitCount} vehicles active</div>
          <div className="text-[11px] text-slate-400 mt-1">Driver on-site at customer</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
            <span>Remaining Deliveries</span>
            <Clock className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-xl font-bold font-mono text-slate-200">{remainingCount} packages</div>
          <div className="text-[11px] text-slate-400 mt-1">Scheduled for afternoon</div>
        </div>

        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-1">
            <span>Fleet Health</span>
            <Truck className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-xl font-bold font-mono text-slate-200">
            {vehicles.filter(v => v.status === 'available').length} / {vehicles.length} Active
          </div>
          <div className="text-[11px] text-slate-400 mt-1">No critical telemetry errors</div>
        </div>
      </div>

      {/* Live Map & Active Vehicle Telemetry Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <RouteMap routes={routes} height="520px" />
        </div>

        {/* Live Telemetry Feed */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">
            Vehicle Progression Feed
          </h3>

          <div className="space-y-3 max-h-[520px] overflow-y-auto pr-1">
            {routes.map((route, i) => {
              const completedOnThisRoute = route.stops.filter(
                s => s.stop_type === 'delivery' && s.departure_time_minute <= simulatedMinute
              ).length;
              const currentStop = route.stops.find(
                s => s.stop_type === 'delivery' && s.arrival_time_minute <= simulatedMinute && s.departure_time_minute > simulatedMinute
              );
              const totalDeliveries = route.stops.length - 2;

              return (
                <div key={route.id || i} className="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-200">
                      {route.vehicle_name || route.vehicle_id}
                    </span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800">
                      On-Schedule
                    </span>
                  </div>

                  {currentStop ? (
                    <div className="p-2.5 rounded-lg bg-cyan-950/40 border border-cyan-800/50 text-xs">
                      <div className="text-[10px] text-cyan-400 font-bold uppercase">Current Delivery Stop:</div>
                      <div className="font-semibold text-slate-100">{currentStop.customer_name}</div>
                      <div className="text-slate-400 text-[11px]">{currentStop.address}</div>
                    </div>
                  ) : (
                    <div className="text-xs text-slate-400">
                      {completedOnThisRoute >= totalDeliveries
                        ? 'Completed all stops. Returning to Depot.'
                        : 'En route to next scheduled delivery.'}
                    </div>
                  )}

                  <div className="space-y-1">
                    <div className="flex items-center justify-between text-[11px] text-slate-400">
                      <span>Progress</span>
                      <span>{completedOnThisRoute} / {totalDeliveries} Delivered</span>
                    </div>
                    <div className="w-full bg-slate-800 h-1 rounded-full overflow-hidden">
                      <div
                        className="bg-cyan-500 h-full rounded-full transition-all"
                        style={{ width: `${(completedOnThisRoute / Math.max(1, totalDeliveries)) * 100}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
