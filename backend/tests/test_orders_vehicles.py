import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_list_orders():
    # Reset defaults first to ensure test database is loaded
    client.post("/api/orders/reset-defaults")
    res = client.get("/api/orders")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) >= 6

def test_create_order_validation():
    valid_order = {
        "id": "ORD-TEST-999",
        "customer_name": "Test Customer",
        "address": "123 Market St",
        "latitude": 37.78,
        "longitude": -122.41,
        "demand": 2.5,
        "priority": "normal",
        "time_window_start": 60,
        "time_window_end": 180,
        "service_duration": 10
    }
    res = client.post("/api/orders", json=valid_order)
    assert res.status_code == 201

    # Duplicate order ID must fail
    res_dup = client.post("/api/orders", json=valid_order)
    assert res_dup.status_code == 400

    # Clean up
    client.delete(f"/api/orders/{valid_order['id']}")

def test_invalid_coordinates():
    invalid_coord = {
        "id": "ORD-TEST-INVALID-COORD",
        "customer_name": "Bad Coord",
        "address": "Nowhere",
        "latitude": 195.0, # Exceeds 90
        "longitude": -122.41,
        "demand": 1.0,
        "time_window_start": 0,
        "time_window_end": 100
    }
    res = client.post("/api/orders", json=invalid_coord)
    assert res.status_code == 400

def test_invalid_time_windows():
    invalid_tw = {
        "id": "ORD-TEST-INVALID-TW",
        "customer_name": "Bad TW",
        "address": "Nowhere",
        "latitude": 37.78,
        "longitude": -122.41,
        "demand": 1.0,
        "time_window_start": 200,
        "time_window_end": 50 # End before start
    }
    res = client.post("/api/orders", json=invalid_tw)
    assert res.status_code == 400

def test_update_order_rejects_invalid_time_window():
    client.post("/api/orders/reset-defaults")
    order_id = client.get("/api/orders").json()[0]["id"]

    res = client.put(f"/api/orders/{order_id}", json={"time_window_start": 400})

    assert res.status_code == 400
    assert "time_window_start" in res.json()["detail"]

def test_update_order_saves_valid_changes():
    client.post("/api/orders/reset-defaults")
    order_id = client.get("/api/orders").json()[0]["id"]

    response = client.put(
        f"/api/orders/{order_id}",
        json={"customer_name": "Updated Customer", "time_window_start": 10},
    )

    assert response.status_code == 200
    assert response.json()["customer_name"] == "Updated Customer"
    assert response.json()["time_window_start"] == 10

def test_csv_import_reports_invalid_and_duplicate_rows():
    client.post("/api/orders/reset-defaults")
    csv_content = (
        "id,customer_name,address,latitude,longitude,demand,time_window_start,time_window_end\n"
        "ORD-CSV-NEW,Valid Customer,1 Main St,37.78,-122.41,2,0,100\n"
        "ORD-CSV-BAD,Invalid Customer,2 Main St,190,-122.41,2,0,100\n"
        "ORD-001,Duplicate Customer,3 Main St,37.78,-122.41,2,0,100\n"
        ",Missing ID,4 Main St,37.78,-122.41,2,0,100\n"
    )
    response = client.post(
        "/api/orders/import-csv",
        files={"file": ("orders.csv", csv_content, "text/csv")},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["imported_count"] == 1
    assert result["skipped_count"] == 3
    assert len(result["warnings"]) == 3
    assert client.get("/api/orders/ORD-CSV-NEW").status_code == 200

def test_list_vehicles():
    client.post("/api/vehicles/reset-defaults")
    res = client.get("/api/vehicles")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 2
    assert "id" in data[0]
    assert "capacity" in data[0]

def test_health_reports_live_database_and_subsystems():
    response = client.get("/api/settings/health")

    assert response.status_code == 200
    result = response.json()
    assert result["database"]["status"] == "CONNECTED"
    assert result["database"]["engine"]
    assert result["routing_engine"]["description"]
    assert result["quantum_subsystem"]["hardware_connected"] is False

def test_root_serves_frontend_when_built():
    frontend_index = Path(__file__).resolve().parents[2] / "frontend" / "dist" / "index.html"
    response = client.get("/")

    if frontend_index.is_file():
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "RouteQ" in response.text
    else:
        assert response.json()["status"] == "online"

def test_settings_persist_in_database():
    current = client.get("/api/settings").json()
    updated_payload = {
        **current,
        "solver_time_limit_sec": 15,
        "commercial_speed_kmh": 42.0,
    }
    save_res = client.post("/api/settings", json=updated_payload)
    assert save_res.status_code == 200
    assert save_res.json()["solver_time_limit_sec"] == 15

    # Reset in-memory cache and confirm reload from DB
    from backend.app.api.endpoints import settings as settings_ep
    settings_ep.CURRENT_SETTINGS = settings_ep.SystemSettings(**{**current, "solver_time_limit_sec": 10})
    reload_res = client.get("/api/settings")
    assert reload_res.status_code == 200
    assert reload_res.json()["solver_time_limit_sec"] == 15
    assert reload_res.json()["commercial_speed_kmh"] == 42.0

    # Restore original settings
    client.post("/api/settings", json=current)
