import math
import time
from typing import List, Tuple, Dict, Any, Set, Optional
import httpx

from backend.app.core.config import settings

ROUTES_MATRIX_URL = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"
ROUTES_DIRECTIONS_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"
GMP_SOLUTION_ID = "gmp_git_agentskills_v1"
MAX_MATRIX_BATCH_DIM = 25  # 25 x 25 = 625 elements max per computeRouteMatrix call
CACHE_TTL_SECONDS = 300.0
MAX_CACHE_ENTRIES = 2000


def _parse_duration_seconds(duration_str: Optional[str]) -> float:
    """Parses Google Routes API duration strings like '160s' or '12.5s' into minutes."""
    if not duration_str:
        return 0.0
    cleaned = duration_str.rstrip("s").strip()
    try:
        return float(cleaned) / 60.0
    except ValueError:
        return 0.0


class RoutingAdapter:
    """
    Modular Routing Adapter supporting:
    1. 'deterministic_local_osm': Deterministic local distance/duration model.
    2. 'google_maps_routes': Google Maps Platform Routes API (computeRouteMatrix & computeRoutes)
       with traffic-aware durations, batching, caching, and strict non-retry guardrails.
    """

    def __init__(self, avg_speed_kmh: float = 35.0, urban_detour_factor: float = 1.28):
        self.avg_speed_kmh = avg_speed_kmh
        self.urban_detour_factor = urban_detour_factor
        self.provider: str = "deterministic_local_osm"
        # Dynamic road congestion map: (origin_id, dest_id) -> multiplier
        self.traffic_multipliers: Dict[Tuple[str, str], float] = {}
        # Blocked road links: set of (origin_id, dest_id)
        self.blocked_segments: Set[Tuple[str, str]] = set()
        # Short-lived matrix element cache: (lat1, lon1, lat2, lon2) -> (timestamp, dist_km, dur_min)
        self._matrix_cache: Dict[Tuple[float, float, float, float], Tuple[float, float, float]] = {}
        # Latched fatal Google API error (400/403/429) to prevent automatic retry loops
        self.latched_error: Optional[str] = None
        self._latched_key_signature: Optional[str] = None

    def set_provider(self, provider: str) -> None:
        if provider != self.provider:
            self.provider = provider
            self.latched_error = None
            self._latched_key_signature = None

    def clear_latched_error(self) -> None:
        self.latched_error = None
        self._latched_key_signature = None

    @staticmethod
    def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Great circle distance in kilometers."""
        r = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(math.radians(lat1))
            * math.cos(math.radians(lat2))
            * math.sin(dlon / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return r * c

    def _deterministic_pair(
        self,
        lat1: float, lon1: float,
        lat2: float, lon2: float,
        origin_id: str = "", dest_id: str = ""
    ) -> Tuple[float, float]:
        if (origin_id, dest_id) in self.blocked_segments or (dest_id, origin_id) in self.blocked_segments:
            return 9999.0, 9999.0

        straight_line = self.haversine_distance_km(lat1, lon1, lat2, lon2)
        dist_km = max(0.05, straight_line * self.urban_detour_factor)
        multiplier = self.traffic_multipliers.get((origin_id, dest_id), 1.0)
        speed_kmpm = self.avg_speed_kmh / 60.0
        duration_minutes = (dist_km / speed_kmpm) * multiplier
        return round(dist_km, 2), round(duration_minutes, 1)

    def _apply_disruptions(
        self,
        dist_km: float,
        dur_min: float,
        origin_id: str,
        dest_id: str,
    ) -> Tuple[float, float]:
        if (origin_id, dest_id) in self.blocked_segments or (dest_id, origin_id) in self.blocked_segments:
            return 9999.0, 9999.0
        multiplier = self.traffic_multipliers.get((origin_id, dest_id), 1.0)
        return round(max(0.05, dist_km), 2), round(max(0.1, dur_min * multiplier), 1)

    def _get_active_api_key(self) -> str:
        return settings.GOOGLE_MAPS_API_KEY.strip()

    def _can_use_google_routes(self) -> bool:
        if self.provider != "google_maps_routes":
            return False
        api_key = self._get_active_api_key()
        if not api_key:
            return False
        if self.latched_error and self._latched_key_signature == api_key:
            return False
        if self._latched_key_signature != api_key:
            self.latched_error = None
        return True

    def _fetch_google_route_matrix_block(
        self,
        origins: List[Dict[str, Any]],
        destinations: List[Dict[str, Any]],
        api_key: str,
    ) -> Optional[Dict[Tuple[int, int], Tuple[float, float]]]:
        """
        Calls Google Maps Platform Routes API computeRouteMatrix for <= 625 elements.
        Halts and latches on 400/403/429 without retrying.
        """
        payload = {
            "origins": [
                {
                    "waypoint": {
                        "location": {
                            "latLng": {
                                "latitude": float(o["latitude"]),
                                "longitude": float(o["longitude"]),
                            }
                        }
                    }
                }
                for o in origins
            ],
            "destinations": [
                {
                    "waypoint": {
                        "location": {
                            "latLng": {
                                "latitude": float(d["latitude"]),
                                "longitude": float(d["longitude"]),
                            }
                        }
                    }
                }
                for d in destinations
            ],
            "travelMode": "DRIVE",
            "routingPreference": "TRAFFIC_AWARE",
        }
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": "originIndex,destinationIndex,duration,distanceMeters,status,condition",
            "X-Goog-Maps-Solution-ID": GMP_SOLUTION_ID,
        }

        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.post(ROUTES_MATRIX_URL, json=payload, headers=headers)
        except httpx.HTTPError as exc:
            self.latched_error = f"Routes API network error: {exc}"
            self._latched_key_signature = api_key
            return None

        if resp.status_code in (400, 403, 429):
            self.latched_error = f"Routes API HTTP {resp.status_code}: {resp.text[:240]}"
            self._latched_key_signature = api_key
            return None

        if resp.status_code != 200:
            self.latched_error = f"Routes API HTTP {resp.status_code}: {resp.text[:240]}"
            self._latched_key_signature = api_key
            return None

        elements = resp.json()
        if not isinstance(elements, list):
            return None

        results: Dict[Tuple[int, int], Tuple[float, float]] = {}
        for elem in elements:
            oi = elem.get("originIndex")
            di = elem.get("destinationIndex")
            if oi is None or di is None:
                continue
            if elem.get("condition") != "ROUTE_EXISTS":
                continue
            dist_km = float(elem.get("distanceMeters", 0)) / 1000.0
            dur_min = _parse_duration_seconds(elem.get("duration"))
            results[(int(oi), int(di))] = (dist_km, dur_min)
        return results

    def get_distance_and_duration(
        self,
        lat1: float, lon1: float,
        lat2: float, lon2: float,
        origin_id: str = "", dest_id: str = ""
    ) -> Tuple[float, float]:
        """Returns (distance_km, duration_minutes) for a single origin-destination pair."""
        if (origin_id, dest_id) in self.blocked_segments or (dest_id, origin_id) in self.blocked_segments:
            return 9999.0, 9999.0

        if self._can_use_google_routes():
            key = (round(lat1, 5), round(lon1, 5), round(lat2, 5), round(lon2, 5))
            cached = self._matrix_cache.get(key)
            now = time.time()
            if cached and (now - cached[0]) < CACHE_TTL_SECONDS:
                return self._apply_disruptions(cached[1], cached[2], origin_id, dest_id)

            api_key = self._get_active_api_key()
            block = self._fetch_google_route_matrix_block(
                [{"latitude": lat1, "longitude": lon1}],
                [{"latitude": lat2, "longitude": lon2}],
                api_key,
            )
            if block and (0, 0) in block:
                dist_km, dur_min = block[(0, 0)]
                self._cache_pair(key, dist_km, dur_min, now)
                return self._apply_disruptions(dist_km, dur_min, origin_id, dest_id)

        return self._deterministic_pair(lat1, lon1, lat2, lon2, origin_id, dest_id)

    def _cache_pair(
        self,
        key: Tuple[float, float, float, float],
        dist_km: float,
        dur_min: float,
        now: float,
    ) -> None:
        if len(self._matrix_cache) >= MAX_CACHE_ENTRIES:
            self._matrix_cache.clear()
        self._matrix_cache[key] = (now, dist_km, dur_min)

    def compute_distance_duration_matrices(
        self,
        locations: List[Dict[str, Any]]
    ) -> Tuple[List[List[float]], List[List[float]]]:
        """
        Builds square distance (km) and duration (minutes) matrices for a list of locations.
        Uses Google Maps Routes API computeRouteMatrix when enabled & configured; falls back cleanly.
        """
        n = len(locations)
        dist_matrix = [[0.0] * n for _ in range(n)]
        duration_matrix = [[0.0] * n for _ in range(n)]

        if n <= 1:
            return dist_matrix, duration_matrix

        if self._can_use_google_routes():
            now = time.time()
            api_key = self._get_active_api_key()
            # Check if all off-diagonal pairs are already cached
            all_cached = True
            for i in range(n):
                for j in range(n):
                    if i == j:
                        continue
                    ck = (
                        round(locations[i]["latitude"], 5),
                        round(locations[i]["longitude"], 5),
                        round(locations[j]["latitude"], 5),
                        round(locations[j]["longitude"], 5),
                    )
                    entry = self._matrix_cache.get(ck)
                    if not entry or (now - entry[0]) >= CACHE_TTL_SECONDS:
                        all_cached = False
                        break
                if not all_cached:
                    break

            if not all_cached:
                for i_start in range(0, n, MAX_MATRIX_BATCH_DIM):
                    orig_batch = locations[i_start:i_start + MAX_MATRIX_BATCH_DIM]
                    for j_start in range(0, n, MAX_MATRIX_BATCH_DIM):
                        dest_batch = locations[j_start:j_start + MAX_MATRIX_BATCH_DIM]
                        block = self._fetch_google_route_matrix_block(orig_batch, dest_batch, api_key)
                        if block is None:
                            break
                        for (oi, di), (d_km, t_min) in block.items():
                            gi = i_start + oi
                            gj = j_start + di
                            if gi == gj:
                                continue
                            ck = (
                                round(locations[gi]["latitude"], 5),
                                round(locations[gi]["longitude"], 5),
                                round(locations[gj]["latitude"], 5),
                                round(locations[gj]["longitude"], 5),
                            )
                            self._cache_pair(ck, d_km, t_min, now)
                    if self.latched_error:
                        break

        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                orig_id = locations[i].get("id", str(i))
                dest_id = locations[j].get("id", str(j))
                if (orig_id, dest_id) in self.blocked_segments or (dest_id, orig_id) in self.blocked_segments:
                    dist_matrix[i][j] = 9999.0
                    duration_matrix[i][j] = 9999.0
                    continue

                ck = (
                    round(locations[i]["latitude"], 5),
                    round(locations[i]["longitude"], 5),
                    round(locations[j]["latitude"], 5),
                    round(locations[j]["longitude"], 5),
                )
                cached = self._matrix_cache.get(ck) if self._can_use_google_routes() else None
                if cached and (time.time() - cached[0]) < CACHE_TTL_SECONDS:
                    d, t = self._apply_disruptions(cached[1], cached[2], orig_id, dest_id)
                else:
                    d, t = self._deterministic_pair(
                        locations[i]["latitude"], locations[i]["longitude"],
                        locations[j]["latitude"], locations[j]["longitude"],
                        orig_id, dest_id,
                    )
                dist_matrix[i][j] = d
                duration_matrix[i][j] = t

        return dist_matrix, duration_matrix

    def compute_route_polyline(self, stops: List[Dict[str, Any]]) -> Optional[str]:
        """
        Fetches an encoded road polyline for an ordered sequence of stops using computeRoutes.
        Returns None when deterministic mode is active, key is missing, or >27 stops.
        """
        if not self._can_use_google_routes() or len(stops) < 2 or len(stops) > 27:
            return None

        api_key = self._get_active_api_key()
        origin = stops[0]
        destination = stops[-1]
        intermediates = stops[1:-1]

        payload: Dict[str, Any] = {
            "origin": {"location": {"latLng": {"latitude": float(origin["latitude"]), "longitude": float(origin["longitude"])}}},
            "destination": {"location": {"latLng": {"latitude": float(destination["latitude"]), "longitude": float(destination["longitude"])}}},
            "travelMode": "DRIVE",
            "routingPreference": "TRAFFIC_AWARE",
        }
        if intermediates:
            payload["intermediates"] = [
                {"location": {"latLng": {"latitude": float(s["latitude"]), "longitude": float(s["longitude"])}}}
                for s in intermediates
            ]

        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": "routes.duration,routes.distanceMeters,routes.polyline.encodedPolyline",
            "X-Goog-Maps-Solution-ID": GMP_SOLUTION_ID,
        }

        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.post(ROUTES_DIRECTIONS_URL, json=payload, headers=headers)
        except httpx.HTTPError as exc:
            self.latched_error = f"Routes API network error: {exc}"
            self._latched_key_signature = api_key
            return None

        if resp.status_code != 200:
            self.latched_error = f"Routes API HTTP {resp.status_code}: {resp.text[:240]}"
            self._latched_key_signature = api_key
            return None

        routes = resp.json().get("routes", [])
        if not routes:
            return None
        return routes[0].get("polyline", {}).get("encodedPolyline")

    def set_congestion(self, origin_id: str, dest_id: str, multiplier: float):
        self.traffic_multipliers[(origin_id, dest_id)] = multiplier
        self.traffic_multipliers[(dest_id, origin_id)] = multiplier

    def block_road(self, origin_id: str, dest_id: str):
        self.blocked_segments.add((origin_id, dest_id))
        self.blocked_segments.add((dest_id, origin_id))

    def clear_disruptions(self):
        self.traffic_multipliers.clear()
        self.blocked_segments.clear()


routing_service = RoutingAdapter()
