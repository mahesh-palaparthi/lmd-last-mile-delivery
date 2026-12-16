from typing import List, Dict, Any

# Central Distribution Depot in San Francisco (SOMA / Mission border)
DEFAULT_DEPOT = {
    "latitude": 37.7749,
    "longitude": -122.4194,
    "name": "Central San Francisco Distribution Hub",
    "address": "1000 16th St, San Francisco, CA"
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

# 30 Realistic customer orders spread across SF neighborhoods
DEFAULT_ORDERS: List[Dict[str, Any]] = [
    {"id": "ORD-001", "customer_name": "Embarcadero Tech Labs", "address": "1 Market St, Financial Dist", "latitude": 37.7942, "longitude": -122.3951, "demand": 4.0, "priority": "high", "time_window_start": 30, "time_window_end": 180, "service_duration": 12},
    {"id": "ORD-002", "customer_name": "Chinatown Medical Supply", "address": "750 Grant Ave, Chinatown", "latitude": 37.7925, "longitude": -122.4065, "demand": 3.0, "priority": "urgent", "time_window_start": 45, "time_window_end": 150, "service_duration": 10},
    {"id": "ORD-003", "customer_name": "North Beach Roasters", "address": "1420 Stockton St, North Beach", "latitude": 37.7997, "longitude": -122.4087, "demand": 5.0, "priority": "normal", "time_window_start": 60, "time_window_end": 240, "service_duration": 15},
    {"id": "ORD-004", "customer_name": "Fisherman's Wharf Marine", "address": "2801 Leavenworth St", "latitude": 37.8080, "longitude": -122.4175, "demand": 6.0, "priority": "normal", "time_window_start": 90, "time_window_end": 280, "service_duration": 10},
    {"id": "ORD-005", "customer_name": "Marina Green Organics", "address": "2050 Chestnut St, Marina", "latitude": 37.8005, "longitude": -122.4370, "demand": 4.5, "priority": "normal", "time_window_start": 60, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-006", "customer_name": "Presidio Research Inst", "address": "103 Montgomery St, Presidio", "latitude": 37.7989, "longitude": -122.4560, "demand": 2.0, "priority": "high", "time_window_start": 120, "time_window_end": 300, "service_duration": 15},
    {"id": "ORD-007", "customer_name": "Pacific Heights Books", "address": "2400 Fillmore St, Pacific Hts", "latitude": 37.7895, "longitude": -122.4342, "demand": 3.5, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-008", "customer_name": "Japantown Craft Supplies", "address": "1737 Post St, Japantown", "latitude": 37.7853, "longitude": -122.4300, "demand": 4.0, "priority": "normal", "time_window_start": 60, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-009", "customer_name": "Civic Center Law Archive", "address": "400 McAllister St, Civic Ctr", "latitude": 37.7808, "longitude": -122.4190, "demand": 5.5, "priority": "high", "time_window_start": 30, "time_window_end": 210, "service_duration": 15},
    {"id": "ORD-010", "customer_name": "Hayes Valley Design Co", "address": "450 Hayes St, Hayes Valley", "latitude": 37.7766, "longitude": -122.4248, "demand": 3.0, "priority": "normal", "time_window_start": 60, "time_window_end": 320, "service_duration": 10},
    {"id": "ORD-011", "customer_name": "Mission Dolores Bakery", "address": "500 Valencia St, Mission", "latitude": 37.7645, "longitude": -122.4220, "demand": 6.0, "priority": "urgent", "time_window_start": 15, "time_window_end": 120, "service_duration": 10},
    {"id": "ORD-012", "customer_name": "Castro Community Center", "address": "440 Castro St, Castro", "latitude": 37.7610, "longitude": -122.4350, "demand": 2.5, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-013", "customer_name": "Noe Valley Apothecary", "address": "3900 24th St, Noe Valley", "latitude": 37.7515, "longitude": -122.4320, "demand": 3.0, "priority": "normal", "time_window_start": 120, "time_window_end": 380, "service_duration": 10},
    {"id": "ORD-014", "customer_name": "Twin Peaks Observatory", "address": "Christmas Tree Point Rd", "latitude": 37.7544, "longitude": -122.4465, "demand": 1.5, "priority": "normal", "time_window_start": 150, "time_window_end": 420, "service_duration": 12},
    {"id": "ORD-015", "customer_name": "Inner Sunset Hardware", "address": "1230 9th Ave, Sunset", "latitude": 37.7650, "longitude": -122.4660, "demand": 7.0, "priority": "normal", "time_window_start": 120, "time_window_end": 400, "service_duration": 15},
    {"id": "ORD-016", "customer_name": "Golden Gate Park Pavilion", "address": "Music Concourse Dr", "latitude": 37.7715, "longitude": -122.4680, "demand": 4.0, "priority": "normal", "time_window_start": 90, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-017", "customer_name": "Richmond District Clinic", "address": "4100 Geary Blvd, Richmond", "latitude": 37.7810, "longitude": -122.4635, "demand": 3.5, "priority": "urgent", "time_window_start": 45, "time_window_end": 180, "service_duration": 12},
    {"id": "ORD-018", "customer_name": "Ocean Beach Surf Shack", "address": "700 Great Hwy, Ocean Beach", "latitude": 37.7735, "longitude": -122.5100, "demand": 5.0, "priority": "normal", "time_window_start": 180, "time_window_end": 450, "service_duration": 10},
    {"id": "ORD-019", "customer_name": "Stonestown Tech Center", "address": "3251 20th Ave, Stonestown", "latitude": 37.7275, "longitude": -122.4770, "demand": 6.5, "priority": "normal", "time_window_start": 150, "time_window_end": 420, "service_duration": 15},
    {"id": "ORD-020", "customer_name": "Glen Park Artisan Goods", "address": "2833 Diamond St, Glen Park", "latitude": 37.7335, "longitude": -122.4340, "demand": 2.0, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-021", "customer_name": "Bernal Heights Studio", "address": "450 Cortland Ave, Bernal Hts", "latitude": 37.7390, "longitude": -122.4170, "demand": 3.5, "priority": "normal", "time_window_start": 60, "time_window_end": 300, "service_duration": 10},
    {"id": "ORD-022", "customer_name": "Potrero Hill BioTech", "address": "1700 17th St, Potrero Hill", "latitude": 37.7635, "longitude": -122.3995, "demand": 5.0, "priority": "high", "time_window_start": 30, "time_window_end": 200, "service_duration": 15},
    {"id": "ORD-023", "customer_name": "Dogpatch Industrial Supply", "address": "900 Illinois St, Dogpatch", "latitude": 37.7590, "longitude": -122.3885, "demand": 8.0, "priority": "normal", "time_window_start": 60, "time_window_end": 320, "service_duration": 20},
    {"id": "ORD-024", "customer_name": "Mission Bay Medical Hub", "address": "1500 Owens St, Mission Bay", "latitude": 37.7680, "longitude": -122.3930, "demand": 4.0, "priority": "urgent", "time_window_start": 30, "time_window_end": 160, "service_duration": 10},
    {"id": "ORD-025", "customer_name": "SOMA Digital Media", "address": "550 Howard St, SOMA", "latitude": 37.7885, "longitude": -122.3975, "demand": 3.0, "priority": "normal", "time_window_start": 90, "time_window_end": 360, "service_duration": 10},
    {"id": "ORD-026", "customer_name": "Union Square Luxury Goods", "address": "333 Post St, Union Sq", "latitude": 37.7882, "longitude": -122.4075, "demand": 2.5, "priority": "high", "time_window_start": 60, "time_window_end": 240, "service_duration": 12},
    {"id": "ORD-027", "customer_name": "Nob Hill Hotel Catering", "address": "999 California St, Nob Hill", "latitude": 37.7920, "longitude": -122.4110, "demand": 7.0, "priority": "urgent", "time_window_start": 30, "time_window_end": 140, "service_duration": 15},
    {"id": "ORD-028", "customer_name": "Russian Hill Wine Co", "address": "2100 Polk St, Russian Hill", "latitude": 37.7975, "longitude": -122.4215, "demand": 4.0, "priority": "normal", "time_window_start": 120, "time_window_end": 390, "service_duration": 10},
    {"id": "ORD-029", "customer_name": "Telegraph Hill Arts", "address": "270 Greenwich St", "latitude": 37.8015, "longitude": -122.4045, "demand": 2.0, "priority": "normal", "time_window_start": 90, "time_window_end": 330, "service_duration": 10},
    {"id": "ORD-030", "customer_name": "Bayview Green Energy", "address": "3800 3rd St, Bayview", "latitude": 37.7420, "longitude": -122.3880, "demand": 6.0, "priority": "normal", "time_window_start": 120, "time_window_end": 420, "service_duration": 15}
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
            "customer_name": "San Francisco General Emergency Lab",
            "address": "1001 Potrero Ave",
            "latitude": 37.7558,
            "longitude": -122.4060,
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

