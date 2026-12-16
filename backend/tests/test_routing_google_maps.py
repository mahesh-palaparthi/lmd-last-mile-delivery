from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.config import settings
from backend.app.services.routing_adapter import RoutingAdapter, GMP_SOLUTION_ID

client = TestClient(app)


def test_google_routes_matrix_parses_and_caches():
    adapter = RoutingAdapter()
    adapter.set_provider("google_maps_routes")

    mock_response = MagicMock()
    mock_response.status_code = 200
    # Return elements intentionally out of order to verify originIndex/destinationIndex mapping
    mock_response.json.return_value = [
        {"originIndex": 1, "destinationIndex": 0, "distanceMeters": 3200, "duration": "300s", "condition": "ROUTE_EXISTS"},
        {"originIndex": 0, "destinationIndex": 1, "distanceMeters": 2500, "duration": "240s", "condition": "ROUTE_EXISTS"},
    ]

    mock_client = MagicMock()
    mock_client.__enter__.return_value.post.return_value = mock_response

    locs = [
        {"id": "DEPOT", "latitude": 37.7749, "longitude": -122.4194},
        {"id": "ORD-1", "latitude": 37.7849, "longitude": -122.4094},
    ]

    with patch.object(settings, "GOOGLE_MAPS_API_KEY", "test-demo-key"), \
         patch("backend.app.services.routing_adapter.httpx.Client", return_value=mock_client):
        dist_m, dur_m = adapter.compute_distance_duration_matrices(locs)
        # Second call with same coordinates should hit cache without extra HTTP POST
        dist_m2, dur_m2 = adapter.compute_distance_duration_matrices(locs)

    assert dist_m[0][1] == 2.5
    assert dur_m[0][1] == 4.0
    assert dist_m[1][0] == 3.2
    assert dur_m[1][0] == 5.0
    assert dist_m2 == dist_m
    assert dur_m2 == dur_m

    post_call = mock_client.__enter__.return_value.post
    assert post_call.call_count == 1
    sent_headers = post_call.call_args.kwargs["headers"]
    assert sent_headers["X-Goog-Api-Key"] == "test-demo-key"
    assert sent_headers["X-Goog-Maps-Solution-ID"] == GMP_SOLUTION_ID


def test_google_routes_halts_on_429_without_retry_and_falls_back():
    adapter = RoutingAdapter()
    adapter.set_provider("google_maps_routes")

    mock_response = MagicMock()
    mock_response.status_code = 429
    mock_response.text = "RESOURCE_EXHAUSTED"

    mock_client = MagicMock()
    mock_client.__enter__.return_value.post.return_value = mock_response

    with patch.object(settings, "GOOGLE_MAPS_API_KEY", "rate-limited-key"), \
         patch("backend.app.services.routing_adapter.httpx.Client", return_value=mock_client):
        d1, t1 = adapter.get_distance_and_duration(37.7749, -122.4194, 37.7849, -122.4094)
        # Subsequent call with same key must stay latched (no retry)
        d2, t2 = adapter.get_distance_and_duration(37.7749, -122.4194, 37.7849, -122.4094)

    assert mock_client.__enter__.return_value.post.call_count == 1
    assert adapter.latched_error and "429" in adapter.latched_error
    assert d1 > 0 and t1 > 0
    assert (d2, t2) == (d1, t1)


def test_maps_config_endpoint_respects_provider_and_key():
    current = client.get("/api/settings").json()

    # In deterministic mode, JS API key must not be exposed and map_provider is leaflet_osm
    with patch.object(settings, "GOOGLE_MAPS_API_KEY", "test-server-key"), \
         patch.object(settings, "GOOGLE_MAPS_BROWSER_KEY", "test-browser-key"):
        cfg_osm = client.get("/api/settings/maps-config").json()
        assert cfg_osm["map_provider"] == "leaflet_osm"
        assert cfg_osm["google_maps_js_api_key"] == ""

        client.post("/api/settings", json={**current, "routing_provider": "google_maps_routes"})
        cfg_gmp = client.get("/api/settings/maps-config").json()
        assert cfg_gmp["map_provider"] == "google_maps"
        assert cfg_gmp["google_maps_configured"] is True
        assert cfg_gmp["google_maps_js_api_key"] == "test-browser-key"

    # Restore default settings
    client.post("/api/settings", json=current)
