import React from 'react';
import { Cpu, Activity, Zap, RefreshCw } from 'lucide-react';

interface NavbarProps {
  onRefreshAll?: () => void;
  pendingDisruptionsCount?: number;
  onOpenDisruptions?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  onRefreshAll,
  pendingDisruptionsCount = 0,
  onOpenDisruptions
}) => {
  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-50">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-600 to-indigo-600 flex items-center justify-center shadow-lg shadow-cyan-950/50">
          <Zap className="w-5 h-5 text-white" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="font-bold text-lg text-slate-100 tracking-tight">RouteQ</h1>
            <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800/60 font-semibold">
              Hybrid QAOA &middot; OR-Tools
            </span>
          </div>
          <p className="text-xs text-slate-400">Intelligent Logistics Control &amp; Quantum Dispatch Engine</p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {onRefreshAll && (
          <button
            type="button"
            onClick={onRefreshAll}
            className="rounded-lg border border-slate-700 bg-slate-950 p-2 text-slate-300 transition-colors hover:bg-slate-800 hover:text-slate-100"
            title="Refresh dashboard data"
            aria-label="Refresh dashboard data"
          >
            <RefreshCw className="h-4 w-4" />
          </button>
        )}

        {/* Disruption Alert Pill */}
        {pendingDisruptionsCount > 0 && (
          <button
            onClick={onOpenDisruptions}
            className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-rose-950/80 border border-rose-700 text-rose-300 text-xs font-medium animate-pulse hover:bg-rose-900 transition-colors"
          >
            <Activity className="w-4 h-4 text-rose-400" />
            <span>{pendingDisruptionsCount} Pending Disruption{pendingDisruptionsCount > 1 ? 's' : ''}</span>
          </button>
        )}

        {/* Engine Status Indicators */}
        <div className="hidden md:flex items-center gap-2.5 text-xs text-slate-300 bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-800">
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            <span>OR-Tools GLS</span>
          </div>
          <span className="text-slate-700">|</span>
          <div className="flex items-center gap-1.5">
            <Cpu className="w-3.5 h-3.5 text-cyan-400" />
            <span>Qiskit Aer (Local)</span>
          </div>
        </div>

        {/* User / Dispatcher badge */}
        <div className="flex items-center gap-2 pl-2 border-l border-slate-800">
          <div className="w-8 h-8 rounded-full bg-slate-800 flex items-center justify-center text-xs font-bold text-slate-300 border border-slate-700">
            DS
          </div>
          <div className="hidden sm:block text-left">
            <div className="text-xs font-medium text-slate-200">Dispatcher</div>
            <div className="text-[10px] text-slate-400">Operations Control</div>
          </div>
        </div>
      </div>
    </header>
  );
};
