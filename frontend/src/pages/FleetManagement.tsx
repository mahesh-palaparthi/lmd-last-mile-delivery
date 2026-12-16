import React, { useState } from 'react';
import { Truck, RotateCcw, User } from 'lucide-react';
import { Vehicle } from '../types';
import { updateVehicle, resetDefaultVehicles } from '../api';

interface FleetManagementProps {
  vehicles: Vehicle[];
  onRefresh: () => Promise<void>;
}

export const FleetManagement: React.FC<FleetManagementProps> = ({ vehicles, onRefresh }) => {
  const [updatingId, setUpdatingId] = useState<string | null>(null);

  const handleStatusChange = async (vehicleId: string, newStatus: any) => {
    setUpdatingId(vehicleId);
    try {
      await updateVehicle(vehicleId, { status: newStatus });
      await onRefresh();
    } catch (err) {
      console.error(err);
    } finally {
      setUpdatingId(null);
    }
  };

  const handleResetFleet = async () => {
    try {
      await resetDefaultVehicles();
      await onRefresh();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Fleet Management</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Monitor vehicle availability, payload capacities, driver shifts, and per-kilometer operating costs.
          </p>
        </div>

        <button
          onClick={handleResetFleet}
          className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition-colors"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Reset Fleet Defaults</span>
        </button>
      </div>

      {/* Vehicle Fleet Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {vehicles.map((veh) => {
          const isBreakdown = veh.status === 'breakdown';
          const isMaintenance = veh.status === 'maintenance';
          const isAvailable = veh.status === 'available';

          return (
            <div
              key={veh.id}
              className={`p-5 rounded-2xl bg-slate-900 border transition-all shadow-xl space-y-4 ${
                isBreakdown
                  ? 'border-rose-800/80 bg-rose-950/20'
                  : isMaintenance
                  ? 'border-amber-800/80 bg-amber-950/20'
                  : 'border-slate-800 hover:border-slate-700'
              }`}
            >
              {/* Header */}
              <div className="flex items-start justify-between">
                <div>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-cyan-400 font-bold border border-slate-700">
                    {veh.id}
                  </span>
                  <h3 className="text-base font-bold text-slate-100 mt-1.5">{veh.name}</h3>
                  <div className="text-xs text-slate-400 flex items-center gap-1.5 mt-0.5">
                    <Truck className="w-3.5 h-3.5 text-slate-500" />
                    <span>{veh.vehicle_type}</span>
                  </div>
                </div>

                {/* Status Badge */}
                <span
                  className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded uppercase ${
                    isBreakdown
                      ? 'bg-rose-950 text-rose-400 border border-rose-800 animate-pulse'
                      : isMaintenance
                      ? 'bg-amber-950 text-amber-400 border border-amber-800'
                      : 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                  }`}
                >
                  {veh.status}
                </span>
              </div>

              {/* Stats Grid */}
              <div className="grid grid-cols-2 gap-2.5 p-3 rounded-xl bg-slate-950 border border-slate-800/80 text-xs font-mono">
                <div>
                  <span className="text-[10px] text-slate-400 block font-sans">Max Capacity</span>
                  <span className="text-slate-100 font-bold">{veh.capacity} kg</span>
                </div>
                <div>
                  <span className="text-[10px] text-slate-400 block font-sans">Operating Cost</span>
                  <span className="text-slate-100 font-bold">${veh.operating_cost_per_km}/km</span>
                </div>
                <div>
                  <span className="text-[10px] text-slate-400 block font-sans">Shift Window</span>
                  <span className="text-cyan-300 font-bold">
                    {Math.floor(veh.shift_start_minute / 60)}:00 – {Math.floor(veh.shift_end_minute / 60)}:00
                  </span>
                </div>
                <div>
                  <span className="text-[10px] text-slate-400 block font-sans">Fixed Dispatch</span>
                  <span className="text-slate-100 font-bold">${veh.fixed_start_cost}</span>
                </div>
              </div>

              {/* Driver & Depot info */}
              <div className="space-y-1.5 text-xs text-slate-400">
                <div className="flex items-center gap-2">
                  <User className="w-3.5 h-3.5 text-slate-500" />
                  <span>Driver: <strong className="text-slate-200">{veh.driver_name}</strong></span>
                </div>
                <div className="text-[11px] text-slate-500 font-mono">
                  Depot: {veh.depot_latitude.toFixed(4)}, {veh.depot_longitude.toFixed(4)}
                </div>
              </div>

              {/* Status Action Buttons */}
              <div className="pt-2 border-t border-slate-800 flex items-center justify-between text-xs">
                <span className="text-slate-400">Set Availability:</span>
                <div className="flex items-center gap-1.5">
                  <button
                    onClick={() => handleStatusChange(veh.id, 'available')}
                    disabled={updatingId === veh.id || isAvailable}
                    className={`px-2 py-1 rounded text-[11px] font-medium transition-colors ${
                      isAvailable
                        ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                        : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    Active
                  </button>

                  <button
                    onClick={() => handleStatusChange(veh.id, 'maintenance')}
                    disabled={updatingId === veh.id || isMaintenance}
                    className={`px-2 py-1 rounded text-[11px] font-medium transition-colors ${
                      isMaintenance
                        ? 'bg-amber-950 text-amber-400 border border-amber-800'
                        : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    Service
                  </button>

                  <button
                    onClick={() => handleStatusChange(veh.id, 'breakdown')}
                    disabled={updatingId === veh.id || isBreakdown}
                    className={`px-2 py-1 rounded text-[11px] font-medium transition-colors ${
                      isBreakdown
                        ? 'bg-rose-950 text-rose-400 border border-rose-800'
                        : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    Breakdown
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
