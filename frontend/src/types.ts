export interface Order {
  id: string;
  customer_name: string;
  address: string;
  latitude: number;
  longitude: number;
  demand: number;
  priority: 'normal' | 'high' | 'urgent';
  time_window_start: number; // minutes from shift start
  time_window_end: number;
  service_duration: number;
  status: 'pending' | 'assigned' | 'in_transit' | 'delivered' | 'failed' | 'cancelled';
  assigned_vehicle_id?: string | null;
  assigned_route_id?: string | null;
  sequence_index?: number | null;
  planned_eta?: number | null;
  delivery_note?: string | null;
}

export interface Vehicle {
  id: string;
  name: string;
  vehicle_type: string;
  capacity: number;
  depot_latitude: number;
  depot_longitude: number;
  end_depot_latitude: number;
  end_depot_longitude: number;
  shift_start_minute: number;
  shift_end_minute: number;
  driver_name: string;
  status: 'available' | 'in_transit' | 'maintenance' | 'breakdown';
  operating_cost_per_km: number;
  fixed_start_cost: number;
  current_latitude?: number | null;
  current_longitude?: number | null;
}

export interface RouteStop {
  sequence_index: number;
  order_id?: string | null;
  stop_type: 'depot_start' | 'delivery' | 'depot_end';
  customer_name?: string | null;
  address?: string | null;
  latitude: number;
  longitude: number;
  demand: number;
  accumulated_load: number;
  time_window_start?: number | null;
  time_window_end?: number | null;
  arrival_time_minute: number;
  departure_time_minute: number;
  service_duration_minute: number;
  distance_from_prev_km: number;
  lateness_minute: number;
  status: 'pending' | 'completed' | 'delayed' | 'failed';
}

export interface Route {
  id: string;
  vehicle_id: string;
  vehicle_name?: string | null;
  vehicle_type?: string | null;
  stops: RouteStop[];
  total_distance_km: number;
  total_duration_minutes: number;
  total_cost: number;
  total_demand: number;
  status: string;
  algorithm_used: string;
  version: number;
}

export interface OptimizationResponse {
  run_id: string;
  algorithm: string;
  status: string;
  total_orders: number;
  assigned_orders: number;
  unassigned_orders: number;
  unassigned_order_ids: string[];
  active_vehicles: number;
  total_distance_km: number;
  total_duration_minutes: number;
  total_cost: number;
  total_lateness_minutes: number;
  objective_value: number;
  execution_time_ms: number;
  routes: Route[];
  explanation: string;
}

export interface CandidateBitstring {
  bitstring: string;
  probability: number;
  counts: number;
  decoded_route: number[];
  is_feasible: boolean;
  route_cost: number;
  qubo_energy: number;
  violations: string[];
}

export interface QAOARunResponse {
  experiment_id: string;
  problem_type: string;
  num_locations: number;
  num_qubits: number;
  circuit_depth_reps: number;
  total_circuit_gates: number;
  shots: number;
  backend_used: string;
  optimal_classical_route: number[];
  optimal_classical_cost: number;
  best_quantum_route?: number[] | null;
  best_quantum_cost?: number | null;
  best_quantum_bitstring: string;
  is_quantum_best_feasible: boolean;
  feasibility_rate: number;
  optimal_energy: number;
  execution_time_ms: number;
  quantum_overhead_ms: number;
  top_candidates: CandidateBitstring[];
  circuit_summary: Record<string, number>;
  qubo_matrix_summary: Record<string, any>;
  scientific_conclusion: string;
}

export interface PlanDiffSummary {
  delta_distance_km: number;
  delta_cost: number;
  delta_lateness_minutes: number;
  affected_vehicles_count: number;
  reassigned_orders_count: number;
  unserved_orders_count: number;
  before_routes_summary: any[];
  proposed_routes_summary: any[];
  explanation: string;
}

export interface OperationalEvent {
  id: string;
  event_type: string;
  title: string;
  description?: string | null;
  status: 'pending_review' | 'approved' | 'rejected' | 'applied';
  affected_vehicle_id?: string | null;
  affected_order_id?: string | null;
  payload?: any;
  proposed_diff?: PlanDiffSummary | null;
  created_at?: string;
  resolved_at?: string;
}

export interface DashboardKPIs {
  total_orders: number;
  pending_orders: number;
  in_transit_orders: number;
  delivered_orders: number;
  delayed_orders: number;
  unassigned_orders: number;
  active_vehicles: number;
  available_vehicles: number;
  maintenance_vehicles: number;
  total_distance_km: number;
  total_operating_cost: number;
  on_time_delivery_rate_pct: number;
  fleet_utilization_pct: number;
  active_routes_count: number;
  pending_disruptions_count: number;
  quantum_experiments_count: number;
}

export interface FleetAnalyticsResponse {
  kpis: DashboardKPIs;
  vehicle_utilizations: {
    vehicle_id: string;
    vehicle_name: string;
    capacity_used: number;
    capacity_total: number;
    utilization_pct: number;
    distance_km: number;
    shift_duration_minutes: number;
  }[];
  hourly_delivery_profile: { hour: string; deliveries: number; target: number }[];
  cost_breakdown: Record<string, number>;
}

export interface BenchmarkRow {
  problem_size: number;
  algorithm: string;
  feasibility_rate_pct: number;
  avg_distance_km: number;
  avg_cost: number;
  avg_lateness_min: number;
  unserved_orders: number;
  avg_latency_ms: number;
  qubit_count?: number | null;
  quantum_overhead_ms?: number | null;
  notes: string;
}

export interface BenchmarkReportResponse {
  summary: string;
  results: BenchmarkRow[];
  comparison_analysis: Record<string, any>;
}

export interface SystemSettings {
  routing_provider: string;
  optimization_method: string;
  objective_weights: {
    weight_distance: number;
    weight_time: number;
    weight_cost: number;
    weight_lateness: number;
    weight_unserved: number;
    weight_disruption: number;
  };
  solver_time_limit_sec: number;
  quantum_backend: string;
  qaoa_reps: number;
  qaoa_shots: number;
  max_qubo_stops: number;
  commercial_speed_kmh: number;
}

export interface MapsConfig {
  routing_provider: string;
  map_provider: 'google_maps' | 'leaflet_osm';
  google_maps_configured: boolean;
  google_maps_js_api_key: string;
  last_error?: string | null;
}

export interface SystemHealth {
  status: 'healthy' | 'degraded';
  routing_engine: {
    status: string;
    provider: string;
    google_maps_configured?: boolean;
    last_error?: string | null;
    description: string;
  };
  classical_solver: {
    status: string;
    engine: string;
    metaheuristic: string;
  };
  quantum_subsystem: {
    status: string;
    framework: string;
    backend: string;
    max_simulated_qubits: number;
    hardware_connected: boolean;
  };
  database: {
    status: string;
    engine: string;
  };
}
