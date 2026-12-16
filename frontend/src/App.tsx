import React, { useState, useEffect } from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';
import { Navbar } from './components/Navbar';
import { Sidebar, PageId } from './components/Sidebar';
import { DisruptionModal } from './components/DisruptionModal';

// Pages
import { OperationsOverview } from './pages/OperationsOverview';
import { RoutePlanner } from './pages/RoutePlanner';
import { OrdersManagement } from './pages/OrdersManagement';
import { FleetManagement } from './pages/FleetManagement';
import { LiveOperations } from './pages/LiveOperations';
import { QuantumLab } from './pages/QuantumLab';
import { ScenarioSimulator } from './pages/ScenarioSimulator';
import { AnalyticsBenchmarks } from './pages/AnalyticsBenchmarks';
import { SettingsPage } from './pages/SettingsPage';

// API
import {
  fetchAnalytics,
  fetchRoutes,
  fetchOrders,
  fetchVehicles,
  fetchEvents,
  runOptimization,
  resetDefaultOrders,
  resetDefaultVehicles,
  resolveEvent
} from './api';
import {
  Route,
  Order,
  Vehicle,
  FleetAnalyticsResponse,
  OperationalEvent
} from './types';

export function App() {
  const [currentPage, setCurrentPage] = useState<PageId>('overview');
  const [analytics, setAnalytics] = useState<FleetAnalyticsResponse | null>(null);
  const [routes, setRoutes] = useState<Route[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [events, setEvents] = useState<OperationalEvent[]>([]);
  const [dataLoadErrors, setDataLoadErrors] = useState<string[]>([]);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);

  const [isOptimizing, setIsOptimizing] = useState<boolean>(false);
  const [isDisruptionModalOpen, setIsDisruptionModalOpen] = useState<boolean>(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 4000);
  };

  const loadAllData = async () => {
    setIsRefreshing(true);
    const results = await Promise.allSettled([
      fetchAnalytics(),
      fetchRoutes(),
      fetchOrders(),
      fetchVehicles(),
      fetchEvents()
    ]);
    const errors: string[] = [];

    const [analyticsResult, routesResult, ordersResult, vehiclesResult, eventsResult] = results;
    if (analyticsResult.status === 'fulfilled') setAnalytics(analyticsResult.value);
    else errors.push('analytics');
    if (routesResult.status === 'fulfilled') setRoutes(routesResult.value);
    else errors.push('routes');
    if (ordersResult.status === 'fulfilled') setOrders(ordersResult.value);
    else errors.push('orders');
    if (vehiclesResult.status === 'fulfilled') setVehicles(vehiclesResult.value);
    else errors.push('vehicles');
    if (eventsResult.status === 'fulfilled') setEvents(eventsResult.value);
    else errors.push('events');

    setDataLoadErrors(errors);
    setIsRefreshing(false);
  };

  useEffect(() => {
    loadAllData();
  }, []);

  const handleTriggerOptimization = async (algorithm: 'OR-Tools' | 'Hybrid-QAOA' | 'NearestNeighbor') => {
    setIsOptimizing(true);
    try {
      const res = await runOptimization(algorithm);
      await loadAllData();
      showToast(`Optimization complete (${res.algorithm}): ${res.routes.length} vehicle routes sequenced.`);
    } catch (err: any) {
      showToast(`Optimization error: ${err.message || 'Solver failed'}`);
    } finally {
      setIsOptimizing(false);
    }
  };

  const handleResetDefaults = async () => {
    try {
      await Promise.all([resetDefaultOrders(), resetDefaultVehicles()]);
      await loadAllData();
      showToast('Reset system to default 30 customer orders and fleet.');
    } catch (err: any) {
      showToast(`Reset error: ${err.message}`);
    }
  };

  const handleResolveEvent = async (eventId: string, action: 'approve' | 'reject', comment?: string) => {
    try {
      await resolveEvent(eventId, action, comment);
      await loadAllData();
      showToast(`Operational event ${action === 'approve' ? 'approved & dispatched' : 'rejected'}.`);
    } catch (err: any) {
      showToast(`Resolution error: ${err.message}`);
    }
  };

  const pendingDisruptions = events.filter(e => e.status === 'pending_review');

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 font-sans">
      {/* Toast Notification */}
      {toastMessage && (
        <div className="fixed bottom-5 right-5 z-[2000] px-4 py-2.5 rounded-xl bg-slate-900 border border-cyan-800 text-cyan-200 text-xs font-semibold shadow-2xl animate-fade-in flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Disruption Review Modal */}
      <DisruptionModal
        events={events}
        isOpen={isDisruptionModalOpen}
        onClose={() => setIsDisruptionModalOpen(false)}
        onResolve={handleResolveEvent}
      />

      {/* Top Navbar */}
      <Navbar
        onRefreshAll={loadAllData}
        pendingDisruptionsCount={pendingDisruptions.length}
        onOpenDisruptions={() => setIsDisruptionModalOpen(true)}
      />

      {/* Main Body */}
      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar */}
        <Sidebar
          currentPage={currentPage}
          onSelectPage={setCurrentPage}
          pendingDisruptionsCount={pendingDisruptions.length}
        />

        {/* Dynamic Page Container */}
        <main className="flex-1 overflow-y-auto p-6 md:p-8">
          {dataLoadErrors.length > 0 && (
            <div
              role="alert"
              className="mb-5 flex flex-col gap-3 rounded-xl border border-amber-800/70 bg-amber-950/40 p-4 text-sm text-amber-100 sm:flex-row sm:items-center sm:justify-between"
            >
              <div className="flex items-start gap-2.5">
                <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
                <p>
                  Could not load {dataLoadErrors.join(', ')}. Check that the backend is running.
                  Previously loaded values are preserved.
                </p>
              </div>
              <button
                type="button"
                onClick={loadAllData}
                disabled={isRefreshing}
                className="inline-flex shrink-0 items-center justify-center gap-2 self-start rounded-lg border border-amber-700/70 px-3 py-2 text-xs font-semibold text-amber-100 transition-colors hover:bg-amber-900/50 disabled:cursor-wait disabled:opacity-60 sm:self-auto"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${isRefreshing ? 'animate-spin' : ''}`} />
                {isRefreshing ? 'Retrying…' : 'Retry'}
              </button>
            </div>
          )}

          {currentPage === 'overview' && (
            <OperationsOverview
              analytics={analytics}
              routes={routes}
              orders={orders}
              onTriggerOptimization={handleTriggerOptimization}
              onResetDefaults={handleResetDefaults}
              onOpenDisruptions={() => setIsDisruptionModalOpen(true)}
              isOptimizing={isOptimizing}
            />
          )}

          {currentPage === 'planner' && (
            <RoutePlanner
              routes={routes}
              orders={orders}
              onTriggerOptimization={handleTriggerOptimization}
              isOptimizing={isOptimizing}
            />
          )}

          {currentPage === 'orders' && (
            <OrdersManagement
              orders={orders}
              onRefresh={loadAllData}
            />
          )}

          {currentPage === 'fleet' && (
            <FleetManagement
              vehicles={vehicles}
              onRefresh={loadAllData}
            />
          )}

          {currentPage === 'live' && (
            <LiveOperations
              routes={routes}
              vehicles={vehicles}
              orders={orders}
              onTriggerOptimization={handleTriggerOptimization}
            />
          )}

          {currentPage === 'quantum' && (
            <QuantumLab />
          )}

          {currentPage === 'scenarios' && (
            <ScenarioSimulator
              onRefreshAll={loadAllData}
              onOpenDisruptions={() => setIsDisruptionModalOpen(true)}
            />
          )}

          {currentPage === 'analytics' && (
            <AnalyticsBenchmarks
              analytics={analytics}
            />
          )}

          {currentPage === 'settings' && (
            <SettingsPage />
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
