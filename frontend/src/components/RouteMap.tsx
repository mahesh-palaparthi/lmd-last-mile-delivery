import React, { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, Tooltip, useMap } from 'react-leaflet';
import L from 'leaflet';
import { Route, Order, MapsConfig } from '../types';
import { fetchMapsConfig } from '../api';
import { GoogleRouteMap } from './GoogleRouteMap';

// Fix Leaflet default marker icons issue in React/Vite
const createCustomIcon = (color: string, label: string | number, isDepot: boolean = false) => {
  return L.divIcon({
    className: 'custom-leaflet-marker',
    html: `
      <div style="
        background: ${isDepot ? '#e11d48' : color};
        color: #ffffff;
        width: ${isDepot ? '32px' : '26px'};
        height: ${isDepot ? '32px' : '26px'};
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: ${isDepot ? '14px' : '11px'};
        border: 2px solid #ffffff;
        box-shadow: 0 0 10px ${isDepot ? '#f43f5e' : color};
      ">
        ${label}
      </div>
    `,
    iconSize: isDepot ? [32, 32] : [26, 26],
    iconAnchor: isDepot ? [16, 16] : [13, 13],
    popupAnchor: [0, -14]
  });
};

const ROUTE_COLORS = [
  '#a7c79b',
  '#79b7a4',
  '#b49acf',
  '#e1b65e',
  '#e6aa72',
  '#d68d8d',
];

// Helper to re-center map if routes change
function MapCenterController({ center }: { center: [number, number] }) {
  const map = useMap();
  useEffect(() => {
    map.setView(center, map.getZoom());
  }, [center, map]);
  return null;
}

interface RouteMapProps {
  routes: Route[];
  unassignedOrders?: Order[];
  selectedVehicleId?: string | null;
  height?: string;
}

export const RouteMap: React.FC<RouteMapProps> = ({
  routes,
  unassignedOrders = [],
  selectedVehicleId = null,
  height = '500px'
}) => {
  const [tilesUnavailable, setTilesUnavailable] = useState(false);
  const [mapsConfig, setMapsConfig] = useState<MapsConfig | null>(null);
  const [configLoaded, setConfigLoaded] = useState(false);

  useEffect(() => {
    let mounted = true;
    fetchMapsConfig()
      .then((cfg) => {
        if (mounted) {
          setMapsConfig(cfg);
          setConfigLoaded(true);
        }
      })
      .catch(() => {
        if (mounted) setConfigLoaded(true);
      });
    return () => {
      mounted = false;
    };
  }, []);

  if (!configLoaded) {
    return (
      <div
        className="w-full rounded-xl border border-slate-800 bg-slate-900/70 flex items-center justify-center text-xs text-slate-400"
        style={{ height }}
      >
        Loading map provider...
      </div>
    );
  }

  if (mapsConfig?.map_provider === 'google_maps' && mapsConfig.google_maps_js_api_key) {
    return (
      <GoogleRouteMap
        apiKey={mapsConfig.google_maps_js_api_key}
        routes={routes}
        unassignedOrders={unassignedOrders}
        selectedVehicleId={selectedVehicleId}
        height={height}
      />
    );
  }

  // Depot coordinate default: San Francisco
  const depotCenter: [number, number] = [37.7749, -122.4194];

  // Filter routes if a vehicle is selected
  const activeRoutes = selectedVehicleId
    ? routes.filter(r => r.vehicle_id === selectedVehicleId)
    : routes;

  return (
    <div className="relative w-full rounded-xl overflow-hidden border border-slate-800 shadow-2xl" style={{ height }}>
      <MapContainer
        center={depotCenter}
        zoom={12}
        scrollWheelZoom={true}
        style={{ width: '100%', height: '100%' }}
      >
        <MapCenterController center={depotCenter} />

        {/* OpenStreetMap tiles; polylines below show straight-line segments, not road directions. */}
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          eventHandlers={{
            tileerror: () => setTilesUnavailable(true)
          }}
        />

        {/* Central Distribution Depot */}
        <Marker position={depotCenter} icon={createCustomIcon('#e11d48', '★', true)}>
          <Popup>
            <div className="p-1">
              <span className="text-xs font-semibold text-rose-400 uppercase tracking-wider">Central Depot</span>
              <h4 className="text-sm font-bold text-slate-100">Distribution Hub</h4>
              <p className="text-xs text-slate-400 mt-1">1000 16th St, San Francisco, CA</p>
              <div className="text-xs text-slate-300 mt-2">Active Fleet: {routes.length} Vehicles</div>
            </div>
          </Popup>
        </Marker>

        {/* Render Each Vehicle's Route & Stops */}
        {activeRoutes.map((route, routeIdx) => {
          const color = ROUTE_COLORS[routeIdx % ROUTE_COLORS.length];
          const positions: [number, number][] = route.stops.map(s => [s.latitude, s.longitude]);

          return (
            <React.Fragment key={route.id || routeIdx}>
              {/* Route Polyline */}
              <Polyline
                positions={positions}
                pathOptions={{
                  color,
                  weight: 4,
                  opacity: 0.85,
                  dashArray: route.status === 'disrupted' ? '6, 8' : undefined
                }}
              >
                <Tooltip sticky>
                  <div className="text-xs font-mono font-medium">
                    {route.vehicle_name || route.vehicle_id}: {route.total_distance_km} km ({route.total_duration_minutes} min)
                  </div>
                </Tooltip>
              </Polyline>

              {/* Delivery Stop Markers */}
              {route.stops.map((stop, sIdx) => {
                if (stop.stop_type === 'depot_start' || stop.stop_type === 'depot_end') {
                  return null; // Handled by Central Depot marker
                }

                return (
                  <Marker
                    key={`${route.id}-${stop.order_id}-${sIdx}`}
                    position={[stop.latitude, stop.longitude]}
                    icon={createCustomIcon(color, stop.sequence_index)}
                  >
                    <Popup>
                      <div className="p-1 min-w-[200px]">
                        <div className="flex items-center justify-between">
                          <span className="text-[10px] font-bold px-1.5 py-0.5 rounded uppercase" style={{ backgroundColor: color, color: '#fff' }}>
                            Stop #{stop.sequence_index}
                          </span>
                          <span className="text-xs font-mono text-slate-400">{stop.order_id}</span>
                        </div>
                        <h4 className="text-sm font-bold text-slate-100 mt-1.5">{stop.customer_name}</h4>
                        <p className="text-xs text-slate-400">{stop.address}</p>

                        <div className="mt-2.5 pt-2 border-t border-slate-700/60 grid grid-cols-2 gap-1 text-[11px]">
                          <div>
                            <span className="text-slate-400">Demand:</span>{' '}
                            <span className="font-semibold text-slate-200">{stop.demand} units</span>
                          </div>
                          <div>
                            <span className="text-slate-400">ETA:</span>{' '}
                            <span className="font-semibold text-cyan-300">+{stop.arrival_time_minute}m</span>
                          </div>
                          <div className="col-span-2">
                            <span className="text-slate-400">Window:</span>{' '}
                            <span className="font-mono text-slate-300">
                              {stop.time_window_start}m - {stop.time_window_end}m
                            </span>
                          </div>
                          {stop.lateness_minute > 0 && (
                            <div className="col-span-2 text-rose-400 font-semibold">
                              Late by {stop.lateness_minute} minutes!
                            </div>
                          )}
                        </div>
                      </div>
                    </Popup>
                  </Marker>
                );
              })}
            </React.Fragment>
          );
        })}

        {/* Unassigned / Dropped Orders Markers in Amber/Red */}
        {unassignedOrders.map((ord) => (
          <Marker
            key={`unassigned-${ord.id}`}
            position={[ord.latitude, ord.longitude]}
            icon={createCustomIcon('#f43f5e', '!')}
          >
            <Popup>
              <div className="p-1">
                <span className="text-[10px] bg-rose-950 text-rose-400 border border-rose-800 px-1.5 py-0.5 rounded font-bold uppercase">
                  Unassigned / Infeasible
                </span>
                <h4 className="text-sm font-bold text-slate-100 mt-1">{ord.customer_name}</h4>
                <p className="text-xs text-slate-400">{ord.address}</p>
                <div className="text-xs text-slate-300 mt-1.5">Demand: {ord.demand} | Priority: {ord.priority}</div>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
      {tilesUnavailable && (
        <div
          role="status"
          className="absolute bottom-3 left-3 z-[1000] max-w-xs rounded-lg border border-amber-800/70 bg-slate-950/95 px-3 py-2 text-[11px] text-amber-100 shadow-lg"
        >
          Map tiles could not be loaded. Route details are still available.
        </div>
      )}

      {/* Map Legend Overlay */}
      <div className="absolute top-3 right-3 z-[1000] bg-slate-900/90 backdrop-blur-md border border-slate-700/70 p-3 rounded-lg shadow-xl text-xs max-w-xs pointer-events-auto">
        <div className="font-semibold text-slate-200 mb-2 flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
          Active Fleet Routes ({activeRoutes.length})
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
