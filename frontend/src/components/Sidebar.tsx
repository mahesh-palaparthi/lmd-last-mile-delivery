import React from 'react';
import {
  LayoutDashboard,
  MapPin,
  Package,
  Truck,
  Radio,
  Cpu,
  Layers,
  BarChart3,
  Settings
} from 'lucide-react';

export type PageId =
  | 'overview'
  | 'planner'
  | 'orders'
  | 'fleet'
  | 'live'
  | 'quantum'
  | 'scenarios'
  | 'analytics'
  | 'settings';

interface SidebarProps {
  currentPage: PageId;
  onSelectPage: (page: PageId) => void;
  pendingDisruptionsCount?: number;
}

export const Sidebar: React.FC<SidebarProps> = ({
  currentPage,
  onSelectPage,
  pendingDisruptionsCount = 0
}) => {
  const menuItems: { id: PageId; label: string; icon: React.FC<any>; badge?: string | number; badgeColor?: string }[] = [
    { id: 'overview', label: 'Operations Overview', icon: LayoutDashboard },
    { id: 'planner', label: 'Route Planner', icon: MapPin },
    { id: 'orders', label: 'Orders Management', icon: Package },
    { id: 'fleet', label: 'Fleet Management', icon: Truck },
    { id: 'live', label: 'Live Operations', icon: Radio, badge: 'Live', badgeColor: 'bg-emerald-950 text-emerald-400 border border-emerald-800' },
    { id: 'quantum', label: 'Quantum Lab', icon: Cpu, badge: 'QAOA', badgeColor: 'bg-cyan-950 text-cyan-400 border border-cyan-800' },
    {
      id: 'scenarios',
      label: 'Scenario Simulator',
      icon: Layers,
      badge: pendingDisruptionsCount > 0 ? pendingDisruptionsCount : undefined,
      badgeColor: 'bg-rose-950 text-rose-400 border border-rose-800'
    },
    { id: 'analytics', label: 'Analytics & Benchmarks', icon: BarChart3 },
    { id: 'settings', label: 'System Settings', icon: Settings },
  ];

  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-900/60 flex flex-col justify-between py-4 shrink-0">
      <div className="px-3 space-y-1">
        <div className="px-3 py-2 text-[11px] font-semibold tracking-wider text-slate-400 uppercase">
          Navigation Modules
        </div>
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentPage === item.id;

          return (
            <button
              key={item.id}
              onClick={() => onSelectPage(item.id)}
              className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-medium transition-all ${
                isActive
                  ? 'bg-cyan-950/80 text-cyan-300 border border-cyan-800/80 shadow-sm'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <Icon className={`w-4 h-4 ${isActive ? 'text-cyan-400' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </div>
              {item.badge && (
                <span className={`text-[10px] px-1.5 py-0.5 rounded font-mono font-semibold ${item.badgeColor || 'bg-slate-800 text-slate-300'}`}>
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>

      <div className="px-4 py-3 mx-3 rounded-xl bg-slate-950/80 border border-slate-800 text-xs">
        <div className="flex items-center justify-between font-medium text-slate-300 mb-1">
          <span>Optimization Stack</span>
          <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
        </div>
        <p className="text-[11px] text-slate-400 leading-relaxed">
          Google OR-Tools GLS + Qiskit Aer Statevector simulation for QUBO routing sub-tours.
        </p>
      </div>
    </aside>
  );
};

