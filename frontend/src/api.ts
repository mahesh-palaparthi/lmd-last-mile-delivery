import {
  Order,
  Vehicle,
  Route,
  OptimizationResponse,
  QAOARunResponse,
  OperationalEvent,
  FleetAnalyticsResponse,
  BenchmarkReportResponse,
  SystemSettings,
  SystemHealth,
  MapsConfig
} from './types';

const BASE_URL = '/api';

export interface CsvImportResult {
  orders: Order[];
  imported_count: number;
  skipped_count: number;
  warnings: string[];
}

export async function fetchOrders(search?: string, status?: string): Promise<Order[]> {
  const params = new URLSearchParams();
  if (search) params.append('search', search);
  if (status) params.append('status', status);
  const res = await fetch(`${BASE_URL}/orders?${params.toString()}`);
  if (!res.ok) throw new Error('Failed to fetch orders');
  return res.json();
}

export async function createOrder(order: Partial<Order>): Promise<Order> {
  const res = await fetch(`${BASE_URL}/orders`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(order)
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to create order');
  }
  return res.json();
}

export async function updateOrder(id: string, updates: Partial<Order>): Promise<Order> {
  const res = await fetch(`${BASE_URL}/orders/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(updates)
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to update order');
  }
  return res.json();
}

export async function deleteOrder(id: string): Promise<void> {
  const res = await fetch(`${BASE_URL}/orders/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error('Failed to delete order');
}

export async function resetDefaultOrders(): Promise<Order[]> {
  const res = await fetch(`${BASE_URL}/orders/reset-defaults`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset orders');
  return res.json();
}

export async function uploadOrdersCsv(file: File): Promise<CsvImportResult> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${BASE_URL}/orders/import-csv`, {
    method: 'POST',
    body: formData
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to import CSV');
  }
  return res.json();
}

export async function fetchVehicles(): Promise<Vehicle[]> {
  const res = await fetch(`${BASE_URL}/vehicles`);
  if (!res.ok) throw new Error('Failed to fetch vehicles');
  return res.json();
}

export async function updateVehicle(id: string, updates: Partial<Vehicle>): Promise<Vehicle> {
  const res = await fetch(`${BASE_URL}/vehicles/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(updates)
  });
  if (!res.ok) throw new Error('Failed to update vehicle');
  return res.json();
}

export async function resetDefaultVehicles(): Promise<Vehicle[]> {
  const res = await fetch(`${BASE_URL}/vehicles/reset-defaults`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset vehicles');
  return res.json();
}

export async function fetchRoutes(): Promise<Route[]> {
  const res = await fetch(`${BASE_URL}/routes`);
  if (!res.ok) throw new Error('Failed to fetch routes');
  return res.json();
}

export async function runOptimization(
  algorithm: 'OR-Tools' | 'NearestNeighbor' | 'Hybrid-QAOA',
  timeLimit: number = 5,
  weights?: Record<string, number>
): Promise<OptimizationResponse> {
  const res = await fetch(`${BASE_URL}/optimize/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      algorithm,
      time_limit_seconds: timeLimit,
      objective_weights: weights
    })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Optimization failed');
  }
  return res.json();
}

export async function fetchBaselineComparison(): Promise<any> {
  const res = await fetch(`${BASE_URL}/optimize/baseline-comparison`);
  if (!res.ok) throw new Error('Failed to fetch baseline comparison');
  return res.json();
}

export async function runQAOA(
  numNodes: number = 4,
  reps: number = 1,
  shots: number = 1024,
  maxiter: number = 25
): Promise<QAOARunResponse> {
  const res = await fetch(`${BASE_URL}/quantum/run-qaoa`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      num_nodes: numNodes,
      reps,
      shots,
      optimizer_maxiter: maxiter
    })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'QAOA experiment failed');
  }
  return res.json();
}

export async function fetchQuantumExperiments(): Promise<any[]> {
  const res = await fetch(`${BASE_URL}/quantum/experiments`);
  if (!res.ok) throw new Error('Failed to fetch quantum experiments');
  return res.json();
}

export async function fetchEvents(): Promise<OperationalEvent[]> {
  const res = await fetch(`${BASE_URL}/events`);
  if (!res.ok) throw new Error('Failed to fetch events');
  return res.json();
}

export async function triggerDisruptionEvent(
  eventType: string,
  title: string,
  description?: string,
  affectedVehicleId?: string,
  payload?: any
): Promise<OperationalEvent> {
  const res = await fetch(`${BASE_URL}/events`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      event_type: eventType,
      title,
      description,
      affected_vehicle_id: affectedVehicleId,
      payload
    })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to trigger event');
  }
  return res.json();
}

export async function resolveEvent(
  eventId: string,
  action: 'approve' | 'reject',
  comment?: string
): Promise<OperationalEvent> {
  const res = await fetch(`${BASE_URL}/events/${eventId}/resolve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action, comment })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to resolve event');
  }
  return res.json();
}

export async function fetchScenarios(): Promise<any[]> {
  const res = await fetch(`${BASE_URL}/scenarios`);
  if (!res.ok) throw new Error('Failed to fetch scenarios');
  return res.json();
}

export async function loadScenario(scenarioId: string): Promise<any> {
  const res = await fetch(`${BASE_URL}/scenarios/${scenarioId}/load`, {
    method: 'POST'
  });
  if (!res.ok) throw new Error('Failed to load scenario');
  return res.json();
}

export async function fetchAnalytics(): Promise<FleetAnalyticsResponse> {
  const res = await fetch(`${BASE_URL}/analytics`);
  if (!res.ok) throw new Error('Failed to fetch analytics');
  return res.json();
}

export async function fetchBenchmarks(): Promise<BenchmarkReportResponse> {
  const res = await fetch(`${BASE_URL}/benchmarks/latest`);
  if (!res.ok) throw new Error('Failed to fetch benchmarks');
  return res.json();
}

export async function runBenchmarkSuite(): Promise<BenchmarkReportResponse> {
  const res = await fetch(`${BASE_URL}/benchmarks/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      problem_sizes: [4, 6, 12, 30]
    })
  });
  if (!res.ok) throw new Error('Failed to execute benchmark suite');
  return res.json();
}

export async function fetchSettings(): Promise<SystemSettings> {
  const res = await fetch(`${BASE_URL}/settings`);
  if (!res.ok) throw new Error('Failed to fetch settings');
  return res.json();
}

export async function updateSettings(newSettings: SystemSettings): Promise<SystemSettings> {
  const res = await fetch(`${BASE_URL}/settings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(newSettings)
  });
  if (!res.ok) throw new Error('Failed to update settings');
  return res.json();
}

export async function fetchHealth(): Promise<SystemHealth> {
  const res = await fetch(`${BASE_URL}/settings/health`);
  if (!res.ok) throw new Error('Failed to fetch health');
  return res.json();
}

export async function fetchMapsConfig(): Promise<MapsConfig> {
  const res = await fetch(`${BASE_URL}/settings/maps-config`);
  if (!res.ok) throw new Error('Failed to fetch maps configuration');
  return res.json();
}
