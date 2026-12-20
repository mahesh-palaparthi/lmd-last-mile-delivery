from typing import List, Dict, Any

# Central Distribution Depot in Vijayawada
DEFAULT_DEPOT = {
    "latitude": 16.5080,
    "longitude": 80.6188,
    "name": "Vijayawada Central Distribution Hub",
    "address": "Benz Circle, Vijayawada, Andhra Pradesh"
}

# Vehicles
DEFAULT_VEHICLES: List[Dict[str, Any]] = [
    {
        "id": "VEH-01",
        "name": "EcoVan Alpha (Electric)",
        "vehicle_type": "Electric Cargo Van",
        "capacity": 45.0,
        "depot_latitude": DEFAULT_DEPOT["latitude"],
        "depot_longitude": DEFAULT_DEPOT["longitude"],
        "end_depot_latitude": DEFAULT_DEPOT["latitude"],
        "end_depot_longitude": DEFAULT_DEPOT["longitude"],
        "shift_start_minute": 0,    # 08:00
        "shift_end_minute": 480,    # 16:00
        "driver_name": "Elena Rostova",
        "status": "available",
        "operating_cost_per_km": 1.25,
        "fixed_start_cost": 20.0
    },
    {
        "id": "VEH-02",
        "name": "Transit Sprinter Beta",
        "vehicle_type": "Light Delivery Van",
        "capacity": 55.0,
        "depot_latitude": DEFAULT_DEPOT["latitude"],
        "depot_longitude": DEFAULT_DEPOT["longitude"],
        "end_depot_latitude": DEFAULT_DEPOT["latitude"],
        "end_depot_longitude": DEFAULT_DEPOT["longitude"],
        "shift_start_minute": 0,
        "shift_end_minute": 480,
        "driver_name": "Marcus Vance",
        "status": "available",
        "operating_cost_per_km": 1.65,
        "fixed_start_cost": 25.0
    },
    {
        "id": "VEH-03",
        "name": "Metro Cruiser Gamma",
        "vehicle_type": "Urban Step-Van",
        "capacity": 60.0,
        "depot_latitude": DEFAULT_DEPOT["latitude"],
        "depot_longitude": DEFAULT_DEPOT["longitude"],
        "end_depot_latitude": DEFAULT_DEPOT["latitude"],
        "end_depot_longitude": DEFAULT_DEPOT["longitude"],
        "shift_start_minute": 30,   # 08:30
        "shift_end_minute": 510,   # 16:30
        "driver_name": "Sarah Chen",
        "status": "available",
        "operating_cost_per_km": 1.75,
        "fixed_start_cost": 30.0
    }
]

# 30 realistic customer orders across Vijayawada
DEFAULT_ORDERS: List[Dict[str, Any]] = [
    {"id": "ORD-001", "customer_name": "PVP Square Retail", "address": "PVP Square, Mogalrajpuram", "latitude": 16.5121, "longitude": 80.6463, "demand": 4.0, "priority": "high", "time_window_start": 30, "time_window_end": 180, "service_duration": 12},
    {"id": "ORD-002", "customer_name": "Andhra Hospitals", "address": "Bharathi Nagar, Vijayawada", "latitude": 16.5066, "longitude": 80.6399, "demand": 3.0, "priority": "urgent", "time_window_start": 45, "time_window_end": 150, "service_duration": 10},
    {"id": "ORD-003", "customer_name": "Leela Mahal Pharmacy", "address": "Suryaraopet, Vijayawada", "latitude": 16.5095, "longitude": 80.6312, "demand": 5.0, "priority": "normal", "time_window_start": 60, "time_window_end": 240, "service_duration": 15},
    {"id": "ORD-004", "customer_name": "Besant Road Book Store", "address": "Besant Road, Vijayawada", "latitude": 16.5177, "longitude": 80.6268, "demand": 6.0, "priority": "normal", "time_window_start": 90, "time_window_end": 280, "service_duration": 10},
    {"id": "ORD-005", "customer_name": "MG Road Organics", "address": "MG Road, Labbipet", "latitude": 16.5069, "longitude": 80.6484, "demand": 4.5, "priority": "normal", "time_window_start": 60, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-006", "customer_name": "Kanaka Durga Institute", "address": "Governorpet, Vijayawada", "latitude": 16.5148, "longitude": 80.6135, "demand": 2.0, "priority": "high", "time_window_start": 120, "time_window_end": 300, "service_duration": 15},
    {"id": "ORD-007", "customer_name": "Patamata Grocers", "address": "Patamata, Vijayawada", "latitude": 16.5001, "longitude": 80.6594, "demand": 3.5, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-008", "customer_name": "Benz Circle Supplies", "address": "Benz Circle, Vijayawada", "latitude": 16.4997, "longitude": 80.6570, "demand": 4.0, "priority": "normal", "time_window_start": 60, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-009", "customer_name": "Railway Station Archive", "address": "Railway Station Road, Vijayawada", "latitude": 16.5198, "longitude": 80.6198, "demand": 5.5, "priority": "high", "time_window_start": 30, "time_window_end": 210, "service_duration": 15},
    {"id": "ORD-010", "customer_name": "Gandhi Nagar Market", "address": "Gandhi Nagar, Vijayawada", "latitude": 16.4878, "longitude": 80.6387, "demand": 3.0, "priority": "normal", "time_window_start": 60, "time_window_end": 320, "service_duration": 10},
    {"id": "ORD-011", "customer_name": "Poranki Fresh Foods", "address": "Poranki, Vijayawada", "latitude": 16.4731, "longitude": 80.6910, "demand": 6.0, "priority": "urgent", "time_window_start": 15, "time_window_end": 120, "service_duration": 10},
    {"id": "ORD-012", "customer_name": "Tadigadapa Community Center", "address": "Tadigadapa, Vijayawada", "latitude": 16.4688, "longitude": 80.6996, "demand": 2.5, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-013", "customer_name": "Kankipadu Medicals", "address": "Kankipadu, Vijayawada", "latitude": 16.4475, "longitude": 80.7328, "demand": 3.0, "priority": "normal", "time_window_start": 120, "time_window_end": 380, "service_duration": 10},
    {"id": "ORD-014", "customer_name": "Gunadala Matha Clinic", "address": "Gunadala, Vijayawada", "latitude": 16.5284, "longitude": 80.6798, "demand": 1.5, "priority": "normal", "time_window_start": 150, "time_window_end": 420, "service_duration": 12},
    {"id": "ORD-015", "customer_name": "Krishna Lanka Hardware", "address": "Krishna Lanka, Vijayawada", "latitude": 16.5316, "longitude": 80.6027, "demand": 7.0, "priority": "normal", "time_window_start": 120, "time_window_end": 400, "service_duration": 15},
    {"id": "ORD-016", "customer_name": "Prakash Nagar Foods", "address": "Prakash Nagar, Vijayawada", "latitude": 16.5214, "longitude": 80.6495, "demand": 4.0, "priority": "normal", "time_window_start": 90, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-017", "customer_name": "Kedareswarapet Clinic", "address": "Kedareswarapet, Vijayawada", "latitude": 16.5360, "longitude": 80.6218, "demand": 3.5, "priority": "urgent", "time_window_start": 45, "time_window_end": 180, "service_duration": 12},
    {"id": "ORD-018", "customer_name": "Rajiv Nagar Services", "address": "Rajiv Nagar, Vijayawada", "latitude": 16.4992, "longitude": 80.6827, "demand": 5.0, "priority": "normal", "time_window_start": 180, "time_window_end": 450, "service_duration": 10},
    {"id": "ORD-019", "customer_name": "Enikepadu Tech Park", "address": "Enikepadu, Vijayawada", "latitude": 16.5538, "longitude": 80.6634, "demand": 6.5, "priority": "normal", "time_window_start": 150, "time_window_end": 420, "service_duration": 15},
    {"id": "ORD-020", "customer_name": "Nuzividu Road Traders", "address": "Nuzividu Road, Vijayawada", "latitude": 16.5591, "longitude": 80.6082, "demand": 2.0, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-021", "customer_name": "Ajit Singh Nagar Store", "address": "Ajit Singh Nagar, Vijayawada", "latitude": 16.5447, "longitude": 80.6944, "demand": 3.5, "priority": "normal", "time_window_start": 60, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-022", "customer_name": "Auto Nagar BioTech", "address": "Auto Nagar, Vijayawada", "latitude": 16.4885, "longitude": 80.7141, "demand": 5.0, "priority": "high", "time_window_start": 30, "time_window_end": 200, "service_duration": 15},
    {"id": "ORD-023", "customer_name": "Ibrahimpatnam Industrial Supply", "address": "Ibrahimpatnam, Vijayawada", "latitude": 16.5809, "longitude": 80.5218, "demand": 8.0, "priority": "normal", "time_window_start": 60, "time_window_end": 320, "service_duration": 20},
    {"id": "ORD-024", "customer_name": "Gannavaram Medical Hub", "address": "Gannavaram, Vijayawada", "latitude": 16.5400, "longitude": 80.8028, "demand": 4.0, "priority": "urgent", "time_window_start": 30, "time_window_end": 160, "service_duration": 10},
    {"id": "ORD-025", "customer_name": "Vambay Colony Digital Services", "address": "Vambay Colony, Vijayawada", "latitude": 16.4935, "longitude": 80.6197, "demand": 3.0, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-026", "customer_name": "One Town Luxury Goods", "address": "One Town, Vijayawada", "latitude": 16.5228, "longitude": 80.6111, "demand": 2.5, "priority": "high", "time_window_start": 60, "time_window_end": 240, "service_duration": 12},
    {"id": "ORD-027", "customer_name": "Siddhartha Nagar Catering", "address": "Siddhartha Nagar, Vijayawada", "latitude": 16.4812, "longitude": 80.6486, "demand": 7.0, "priority": "urgent", "time_window_start": 30, "time_window_end": 140, "service_duration": 15},
    {"id": "ORD-028", "customer_name": "Guru Nanak Colony Foods", "address": "Guru Nanak Colony, Vijayawada", "latitude": 16.5311, "longitude": 80.6623, "demand": 4.0, "priority": "normal", "time_window_start": 120, "time_window_end": 390, "service_duration": 10},
    {"id": "ORD-029", "customer_name": "Mangalagiri Arts", "address": "Mangalagiri, Vijayawada", "latitude": 16.4343, "longitude": 80.5688, "demand": 2.0, "priority": "normal", "time_window_start": 90, "time_window_end": 330, "service_duration": 10},
    {"id": "ORD-030", "customer_name": "Chandralapadu Energy Services", "address": "Chandralapadu, Vijayawada", "latitude": 16.6549, "longitude": 80.5809, "demand": 6.0, "priority": "normal", "time_window_start": 120, "time_window_end": 420, "service_duration": 15}
]

def get_scenario_data(scenario_code: str) -> Dict[str, Any]:
    """
    Returns configured datasets for Scenarios A through F.
    """
    if scenario_code == "SCENARIO_A":
        # 1 depot, 2 vehicles, 6 customers
        return {
            "name": "Scenario A: Basic Delivery Optimization",
            "description": "1 depot, 2 vehicles, 6 customers. Baseline vs OR-Tools routing.",
            "vehicles": DEFAULT_VEHICLES[:2],
            "orders": DEFAULT_ORDERS[:6]
        }
    elif scenario_code == "SCENARIO_B":
        # 1 depot, 3 vehicles, 30 customers
        return {
            "name": "Scenario B: Full Delivery Day (30 Customers)",
            "description": "1 depot, 3 vehicles, 30 customers with varying demands and tight time windows.",
            "vehicles": DEFAULT_VEHICLES,
            "orders": DEFAULT_ORDERS
        }
    elif scenario_code == "SCENARIO_C":
        # Quantum Optimization: Small 4-stop TSP subproblem
        return {
            "name": "Scenario C: Quantum QAOA Route Subproblem",
            "description": "4-location high-density cluster encoded into 16-qubit QUBO on Qiskit Aer.",
            "vehicles": [DEFAULT_VEHICLES[0]],
            "orders": DEFAULT_ORDERS[:4]
        }
    elif scenario_code == "SCENARIO_D":
        # Vehicle Breakdown
        return {
            "name": "Scenario D: Vehicle Breakdown Operational Disruption",
            "description": "VEH-01 breaks down mid-shift. Reassigns pending deliveries to VEH-02 and VEH-03.",
            "vehicles": DEFAULT_VEHICLES,
            "orders": DEFAULT_ORDERS[:14],
            "broken_vehicle_id": "VEH-01"
        }
    elif scenario_code == "SCENARIO_E":
        # Urgent New Order
        urgent_order = {
            "id": "ORD-URGENT-99",
            "customer_name": "Vijayawada Emergency Medical Lab",
            "address": "Benz Circle, Vijayawada",
            "latitude": 16.4997,
            "longitude": 80.6570,
            "demand": 4.0,
            "priority": "urgent",
            "time_window_start": 30,
            "time_window_end": 90,
            "service_duration": 10
        }
        return {
            "name": "Scenario E: Dynamic Urgent Order Insertion",
            "description": "New critical emergency medical delivery inserted into active routing schedule.",
            "vehicles": DEFAULT_VEHICLES[:2],
            "orders": DEFAULT_ORDERS[:10],
            "urgent_order": urgent_order
        }
    elif scenario_code == "SCENARIO_F":
        # Traffic Congestion
        return {
            "name": "Scenario F: Traffic Congestion Disruption",
            "description": "Severe highway delay (2.5x duration). Optimizer re-sequences routes to prevent window violations.",
            "vehicles": DEFAULT_VEHICLES[:2],
            "orders": DEFAULT_ORDERS[:12],
            "traffic_delay_factor": 2.5
        }
    else:
        return {
            "name": "Default Scenario",
            "description": "Standard fleet and delivery orders.",
            "vehicles": DEFAULT_VEHICLES,
            "orders": DEFAULT_ORDERS
        }

