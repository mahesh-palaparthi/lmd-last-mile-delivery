import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  APIProvider,
  Map as GoogleMap,
  AdvancedMarker,
  Pin,
  InfoWindow,
  useMap,
  useMapsLibrary,
} from '@vis.gl/react-google-maps';
import { Route, Order, RouteStop } from '../types';

const ROUTE_COLORS = [
  '#a7c79b',
  '#79b7a4',
  '#b49acf',
  '#e1b65e',
  '#e6aa72',
  '#d68d8d',
];

const DEPOT_CENTER = { lat: 16.5080, lng: 80.6188 };

interface GoogleRouteMapProps {
  apiKey: string;
  routes: Route[];
  unassignedOrders?: Order[];
  selectedVehicleId?: string | null;
  height?: string;
}

type SelectedItem =
  | { kind: 'depot' }
  | { kind: 'stop'; stop: RouteStop; color: string }
  | { kind: 'unassigned'; order: Order };

interface GoogleRoutesLayerProps {
  routes: Route[];
  onError: (msg: string) => void;
}

const GoogleRoutesLayer: React.FC<GoogleRoutesLayerProps> = ({ routes, onError }) => {
  const map = useMap();
  const routesLib = useMapsLibrary('routes');
  const polylinesRef = useRef<google.maps.Polyline[]>([]);
  const lastFetchedKeyRef = useRef<string | null>(null);
  const inFlightRef = useRef<{
    key: string;
    promise: Promise<void>;
  } | null>(null);
  const onErrorRef = useRef(onError);
  onErrorRef.current = onError;

  const routesKey = useMemo(
    () =>
      routes
        .map((r) => {
          const pts = r.stops
            .map((s) => `${s.latitude.toFixed(5)},${s.longitude.toFixed(5)}`)
            .join(';');
          return `${r.id}:${r.status}:${pts}`;
        })
        .join('|'),
    [routes]
  );

  useEffect(() => {
    if (!map || !routesLib) {
      polylinesRef.current.forEach((p) => p.setMap(null));
      return;
    }

    if (!routesKey) {
      polylinesRef.current.forEach((p) => p.setMap(null));
      polylinesRef.current = [];
      lastFetchedKeyRef.current = '';
      return;
    }

    if (lastFetchedKeyRef.current === routesKey) {
      polylinesRef.current.forEach((p) => {
        if (p.getMap() !== map) p.setMap(map);
      });
      return;
    }

    let cancelled = false;
    let activePromise: Promise<void>;

    if (inFlightRef.current?.key === routesKey) {
      activePromise = inFlightRef.current.promise;
    } else {
      polylinesRef.current.forEach((p) => p.setMap(null));
      polylinesRef.current = [];
      lastFetchedKeyRef.current = null;

      const computeAll = async () => {
        const created: google.maps.Polyline[] = [];
        for (let idx = 0; idx < routes.length; idx++) {
          const route = routes[idx];
          if (route.stops.length < 2) continue;
          const color = ROUTE_COLORS[idx % ROUTE_COLORS.length];

          // Routes API allows up to 25 intermediate waypoints per request
          const intermediatesSlice = route.stops.slice(1, -1).slice(0, 25);
          const request: google.maps.routes.ComputeRoutesRequest = {
            origin: { lat: route.stops[0].latitude, lng: route.stops[0].longitude },
            destination: {
              lat: route.stops[route.stops.length - 1].latitude,
              lng: route.stops[route.stops.length - 1].longitude,
            },
            intermediates: intermediatesSlice.map((s) => ({
              location: { lat: s.latitude, lng: s.longitude },
            })),
            travelMode: 'DRIVING',
            routingPreference: 'TRAFFIC_AWARE',
            fields: ['path', 'distanceMeters', 'durationMillis'],
            internalUsageAttributionIds: ['gmp_git_agentskills_v1'],
          };

          const result = await routesLib.Route.computeRoutes(request);
          if (cancelled) return;
          const gRoute = result.routes?.[0];
          if (gRoute) {
            const lines = gRoute.createPolylines();
            lines.forEach((line) => {
              line.setOptions({
                strokeColor: color,
                strokeOpacity: route.status === 'disrupted' ? 0.55 : 0.9,
                strokeWeight: 4,
              });
              line.setMap(map);
              created.push(line);
            });
          }
        }
        polylinesRef.current = created;
      };

      activePromise = computeAll();
      inFlightRef.current = { key: routesKey, promise: activePromise };
    }

    activePromise
      .then(() => {
        if (cancelled) return;
        if (inFlightRef.current?.key === routesKey) {
          inFlightRef.current = null;
        }
        lastFetchedKeyRef.current = routesKey;
      })
      .catch((err: unknown) => {
        if (cancelled) return;
        if (inFlightRef.current?.key === routesKey) {
          inFlightRef.current = null;
        }
        lastFetchedKeyRef.current = routesKey;
        const msg = err instanceof Error ? err.message : 'Google Routes rendering failed.';
        onErrorRef.current(msg);
      });

    return () => {
      cancelled = true;
    };
  }, [map, routesLib, routesKey, routes]);

  useEffect(() => {
    return () => {
      polylinesRef.current.forEach((p) => p.setMap(null));
      polylinesRef.current = [];
    };
  }, []);

  return null;
};

export const GoogleRouteMap: React.FC<GoogleRouteMapProps> = ({
  apiKey,
  routes,
  unassignedOrders = [],
  selectedVehicleId = null,
  height = '500px',
}) => {
  const [selected, setSelected] = useState<SelectedItem | null>(null);
  const [routeError, setRouteError] = useState<string | null>(null);

  const activeRoutes = selectedVehicleId
    ? routes.filter((r) => r.vehicle_id === selectedVehicleId)
    : routes;

  return (
    <div
      className="relative w-full rounded-xl overflow-hidden border border-slate-800 shadow-2xl"
      style={{ height }}
    >
      <APIProvider apiKey={apiKey} libraries={['marker', 'routes']}>
        <GoogleMap
          mapId="DEMO_MAP_ID"
          internalUsageAttributionIds={['gmp_git_agentskills_v1']}
          defaultCenter={DEPOT_CENTER}
          defaultZoom={12}
          gestureHandling="greedy"
          fullscreenControl={false}
          style={{ width: '100%', height: '100%' }}
        >
          <GoogleRoutesLayer routes={activeRoutes} onError={setRouteError} />

          {/* Central Distribution Depot */}
          <AdvancedMarker
            position={DEPOT_CENTER}
            title="Central Distribution Hub"
            onClick={() => setSelected({ kind: 'depot' })}
          >
            <Pin background="#e11d48" borderColor="#ffffff" glyphColor="#ffffff" glyphText="★" />
          </AdvancedMarker>

          {/* Delivery Stop Markers */}
          {activeRoutes.map((route, routeIdx) => {
            const color = ROUTE_COLORS[routeIdx % ROUTE_COLORS.length];
            return route.stops.map((stop, sIdx) => {
              if (stop.stop_type === 'depot_start' || stop.stop_type === 'depot_end') {
                return null;
              }
              return (
                <AdvancedMarker
                  key={`${route.id}-${stop.order_id}-${sIdx}`}
                  position={{ lat: stop.latitude, lng: stop.longitude }}
                  title={`Stop #${stop.sequence_index}: ${stop.customer_name || stop.order_id || ''}`}
                  onClick={() => setSelected({ kind: 'stop', stop, color })}
                >
                  <Pin
                    background={color}
                    borderColor="#ffffff"
                    glyphColor="#0f172a"
                    glyphText={String(stop.sequence_index)}
                  />
                </AdvancedMarker>
              );
            });
          })}

          {/* Unassigned Orders Markers */}
          {unassignedOrders.map((ord) => (
            <AdvancedMarker
              key={`unassigned-${ord.id}`}
              position={{ lat: ord.latitude, lng: ord.longitude }}
              title={`Unassigned: ${ord.customer_name}`}
              onClick={() => setSelected({ kind: 'unassigned', order: ord })}
            >
              <Pin background="#f43f5e" borderColor="#ffffff" glyphColor="#ffffff" glyphText="!" />
            </AdvancedMarker>
          ))}

          {selected?.kind === 'depot' && (
            <InfoWindow position={DEPOT_CENTER} onCloseClick={() => setSelected(null)}>
              <div className="p-1 text-slate-900">
                <div className="text-xs font-bold text-rose-600 uppercase">Central Depot</div>
                <div className="text-sm font-bold">Distribution Hub</div>
                <div className="text-xs text-slate-600">Benz Circle, Vijayawada, Andhra Pradesh</div>
                <div className="text-xs mt-1">Active Fleet: {routes.length} Vehicles</div>
              </div>
            </InfoWindow>
          )}

          {selected?.kind === 'stop' && (
            <InfoWindow
              position={{ lat: selected.stop.latitude, lng: selected.stop.longitude }}
              onCloseClick={() => setSelected(null)}
            >
              <div className="p-1 text-slate-900 min-w-[180px]">
                <div className="text-[10px] font-bold uppercase text-slate-600">
                  Stop #{selected.stop.sequence_index} · {selected.stop.order_id}
                </div>
                <div className="text-sm font-bold">{selected.stop.customer_name}</div>
                <div className="text-xs text-slate-600">{selected.stop.address}</div>
                <div className="text-xs mt-1">
                  Demand: <strong>{selected.stop.demand} units</strong> · ETA: <strong>+{selected.stop.arrival_time_minute}m</strong>
                </div>
                <div className="text-xs text-slate-600">
                  Window: {selected.stop.time_window_start}m – {selected.stop.time_window_end}m
                </div>
              </div>
            </InfoWindow>
          )}

          {selected?.kind === 'unassigned' && (
            <InfoWindow
              position={{ lat: selected.order.latitude, lng: selected.order.longitude }}
              onCloseClick={() => setSelected(null)}
            >
              <div className="p-1 text-slate-900">
                <div className="text-[10px] font-bold uppercase text-rose-600">Unassigned / Infeasible</div>
                <div className="text-sm font-bold">{selected.order.customer_name}</div>
                <div className="text-xs text-slate-600">{selected.order.address}</div>
              </div>
            </InfoWindow>
          )}
        </GoogleMap>
      </APIProvider>

      {routeError && (
        <div
          role="status"
          className="absolute bottom-3 left-3 z-10 max-w-sm rounded-lg border border-amber-700 bg-slate-950/95 px-3 py-2 text-[11px] text-amber-200 shadow-lg"
        >
          Google Routes overlay warning: {routeError}
        </div>
      )}

      {/* Map Legend Overlay */}
      <div className="absolute top-3 right-3 z-10 bg-slate-900/90 backdrop-blur-md border border-slate-700/70 p-3 rounded-lg shadow-xl text-xs max-w-xs pointer-events-auto">
        <div className="font-semibold text-slate-200 mb-2 flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
          Google Routes Active ({activeRoutes.length})
        </div>
        <div className="space-y-1.5">
          {activeRoutes.map((r, i) => (
            <div key={r.id || i} className="flex items-center justify-between gap-3 text-[11px]">
              <span className="flex items-center gap-1.5 min-w-0">
                <span
                  className="w-3 h-3 rounded-sm inline-block shrink-0 shadow-sm"
                  style={{ backgroundColor: ROUTE_COLORS[i % ROUTE_COLORS.length] }}
                />
                <span className="text-slate-300 truncate max-w-[120px]">{r.vehicle_name || r.vehicle_id}</span>
              </span>
              <span className="font-mono text-slate-400 shrink-0">{r.total_distance_km} km</span>
            </div>
          ))}
          {unassignedOrders.length > 0 && (
            <div className="flex items-center gap-1.5 text-rose-400 pt-1 border-t border-slate-800">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
              <span>{unassignedOrders.length} unassigned stops</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
