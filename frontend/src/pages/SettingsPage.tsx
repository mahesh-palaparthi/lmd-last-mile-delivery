import React, { useState, useEffect } from 'react';
import {
  Sliders,
  ShieldCheck,
  Save,
  CheckCircle2,
  AlertTriangle
} from 'lucide-react';
import { SystemHealth, SystemSettings } from '../types';
import { fetchSettings, updateSettings, fetchHealth } from '../api';

export const SettingsPage: React.FC = () => {
  const [settingsData, setSettingsData] = useState<SystemSettings | null>(null);
  const [healthData, setHealthData] = useState<SystemHealth | null>(null);
  const [loadError, setLoadError] = useState('');
  const [saveError, setSaveError] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [savedSuccess, setSavedSuccess] = useState(false);

  useEffect(() => {
    fetchSettings()
      .then(setSettingsData)
      .catch(() => setLoadError('Could not load system settings from the backend.'));
    fetchHealth()
      .then(setHealthData)
      .catch(() => setLoadError('Could not load system health from the backend.'));
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settingsData) return;
    setIsSaving(true);
    setSavedSuccess(false);
    setSaveError('');
    try {
      await updateSettings(settingsData);
      const refreshedHealth = await fetchHealth();
      setHealthData(refreshedHealth);
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : 'Could not save system settings.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleWeightChange = (key: keyof SystemSettings['objective_weights'], val: number) => {
    if (!settingsData) return;
    setSettingsData({
      ...settingsData,
      objective_weights: {
        ...settingsData.objective_weights,
        [key]: val
      }
    });
  };

  return (
    <div className="space-y-6">
      {loadError && (
        <div role="alert" className="rounded-xl border border-amber-800/70 bg-amber-950/40 p-4 text-sm text-amber-100">
          {loadError}
        </div>
      )}
      {saveError && (
        <div role="alert" className="rounded-xl border border-rose-800/70 bg-rose-950/40 p-4 text-sm text-rose-100">
          {saveError}
        </div>
      )}
      {/* Top Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-bold text-cyan-400 uppercase tracking-wider">
              System Configuration
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-100 mt-1">Application &amp; Solver Settings</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Configure multi-objective weights, solver search limits, and quantum backend parameters.
          </p>
        </div>

        {savedSuccess && (
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-950 border border-emerald-800 text-emerald-400 text-xs font-bold">
            <CheckCircle2 className="w-4 h-4" />
            <span>Settings Saved Successfully</span>
          </div>
        )}
      </div>

      {settingsData && (
        <form onSubmit={handleSave} className="space-y-6">
          {/* Objective Function Weights Card */}
          <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
                <Sliders className="w-4 h-4 text-cyan-400" />
                Multi-Objective Optimization Weights
              </h3>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                J = wd*D + wt*T + wc*C + wl*L + wu*U + wr*R
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5 text-xs">
              {/* wd: Distance Weight */}
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex justify-between">
                  <label htmlFor="weight-distance" className="text-slate-300 font-semibold">Distance Weight (wd):</label>
                  <span className="font-mono text-cyan-400 font-bold">{settingsData.objective_weights.weight_distance}</span>
                </div>
                <input
                  id="weight-distance"
                  name="weight_distance"
                  type="range"
                  min="0.1"
                  max="5.0"
                  step="0.1"
                  value={settingsData.objective_weights.weight_distance}
                  onChange={(e) => handleWeightChange('weight_distance', parseFloat(e.target.value))}
                  className="w-full accent-cyan-500 bg-slate-800"
                />
                <span className="text-[10px] text-slate-500 block">Relative penalty per kilometer driven</span>
              </div>

              {/* wt: Travel Time Weight */}
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex justify-between">
                  <label htmlFor="weight-time" className="text-slate-300 font-semibold">Time Weight (wt):</label>
                  <span className="font-mono text-cyan-400 font-bold">{settingsData.objective_weights.weight_time}</span>
                </div>
                <input
                  id="weight-time"
                  name="weight_time"
                  type="range"
                  min="0.1"
                  max="3.0"
                  step="0.1"
                  value={settingsData.objective_weights.weight_time}
                  onChange={(e) => handleWeightChange('weight_time', parseFloat(e.target.value))}
                  className="w-full accent-cyan-500 bg-slate-800"
                />
                <span className="text-[10px] text-slate-500 block">Penalty per minute of travel time</span>
              </div>

              {/* wc: Vehicle Cost Weight */}
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex justify-between">
                  <label htmlFor="weight-cost" className="text-slate-300 font-semibold">Operating Cost (wc):</label>
                  <span className="font-mono text-cyan-400 font-bold">{settingsData.objective_weights.weight_cost}</span>
                </div>
                <input
                  id="weight-cost"
                  name="weight_cost"
                  type="range"
                  min="0.1"
                  max="3.0"
                  step="0.1"
                  value={settingsData.objective_weights.weight_cost}
                  onChange={(e) => handleWeightChange('weight_cost', parseFloat(e.target.value))}
                  className="w-full accent-cyan-500 bg-slate-800"
                />
                <span className="text-[10px] text-slate-500 block">Direct dollar expenditure multiplier</span>
              </div>

              {/* wl: Lateness Penalty */}
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex justify-between">
                  <label htmlFor="weight-lateness" className="text-slate-300 font-semibold">Window Lateness (wl):</label>
                  <span className="font-mono text-rose-400 font-bold">{settingsData.objective_weights.weight_lateness}</span>
                </div>
                <input
                  id="weight-lateness"
                  name="weight_lateness"
                  type="range"
                  min="1.0"
                  max="20.0"
                  step="0.5"
                  value={settingsData.objective_weights.weight_lateness}
                  onChange={(e) => handleWeightChange('weight_lateness', parseFloat(e.target.value))}
                  className="w-full accent-rose-500 bg-slate-800"
                />
                <span className="text-[10px] text-slate-500 block">Penalty per minute late past delivery window</span>
              </div>

              {/* wu: Unserved Order Penalty */}
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex justify-between">
                  <label htmlFor="weight-unserved" className="text-slate-300 font-semibold">Unserved Order (wu):</label>
                  <span className="font-mono text-rose-400 font-bold">{settingsData.objective_weights.weight_unserved}</span>
                </div>
                <input
                  id="weight-unserved"
                  name="weight_unserved"
                  type="range"
                  min="100"
                  max="2000"
                  step="50"
                  value={settingsData.objective_weights.weight_unserved}
                  onChange={(e) => handleWeightChange('weight_unserved', parseFloat(e.target.value))}
                  className="w-full accent-rose-500 bg-slate-800"
                />
                <span className="text-[10px] text-slate-500 block">Heavy penalty per dropped/unassigned stop</span>
              </div>

              {/* wr: Disruption Re-route Penalty */}
              <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex justify-between">
                  <label htmlFor="weight-disruption" className="text-slate-300 font-semibold">Route Disruption (wr):</label>
                  <span className="font-mono text-purple-400 font-bold">{settingsData.objective_weights.weight_disruption}</span>
                </div>
                <input
                  id="weight-disruption"
                  name="weight_disruption"
                  type="range"
                  min="5"
                  max="100"
                  step="5"
                  value={settingsData.objective_weights.weight_disruption}
                  onChange={(e) => handleWeightChange('weight_disruption', parseFloat(e.target.value))}
                  className="w-full accent-purple-500 bg-slate-800"
                />
                <span className="text-[10px] text-slate-500 block">Penalty for changing existing assigned stops</span>
              </div>
            </div>
          </div>

          {/* Solver & Quantum Backend Parameters */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
              <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider">
                Routing &amp; Classical Solver Parameters
              </h3>

              <div className="space-y-3 text-xs">
                <div>
                  <label htmlFor="routing-provider" className="block text-slate-400 mb-1">Routing Adapter Provider</label>
                  <select
                    id="routing-provider"
                    name="routing_provider"
                    value={settingsData.routing_provider}
                    onChange={(e) => setSettingsData({ ...settingsData, routing_provider: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  >
                    <option value="deterministic_local_osm">Deterministic Local Matrix (OpenStreetMap + Leaflet)</option>
                    <option value="google_maps_routes">Google Maps Platform Routes API (Real Road + Traffic)</option>
                  </select>
                  {settingsData.routing_provider === 'google_maps_routes' && (
                    <div className="mt-2 rounded-lg border border-slate-800 bg-slate-950 p-2.5 text-[11px] text-slate-300 space-y-1">
                      {healthData?.routing_engine.google_maps_configured ? (
                        <div className="text-emerald-400 font-semibold">
                          GOOGLE_MAPS_API_KEY detected on backend. Save settings to activate Google Maps routing.
                        </div>
                      ) : (
                        <>
                          <div className="text-amber-300 font-semibold">
                            GOOGLE_MAPS_API_KEY is not set in LMD/.env (local fallback active).
                          </div>
                          <p className="text-slate-400">
                            For zero-cost prototyping, mint a free{' '}
                            <a
                              href="https://mapsplatform.google.com/maps-demo-key?utm_campaign=gmp_git_agentskills_v1"
                              target="_blank"
                              rel="noreferrer"
                              className="text-cyan-400 underline hover:text-cyan-300"
                            >
                              Maps Demo Key
                            </a>
                            {' '}and add <code className="text-cyan-300">GOOGLE_MAPS_API_KEY=...</code> to <code className="text-cyan-300">LMD/.env</code>.
                          </p>
                        </>
                      )}
                    </div>
                  )}
                </div>

                <div>
                  <label htmlFor="solver-time-limit" className="block text-slate-400 mb-1">OR-Tools Time Limit (Seconds)</label>
                  <input
                    id="solver-time-limit"
                    name="solver_time_limit_sec"
                    type="number"
                    min="1"
                    max="60"
                    value={settingsData.solver_time_limit_sec}
                    onChange={(e) => setSettingsData({ ...settingsData, solver_time_limit_sec: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 font-mono"
                  />
                </div>

                <div>
                  <label htmlFor="commercial-speed" className="block text-slate-400 mb-1">Commercial Vehicle Avg Speed (km/h)</label>
                  <input
                    id="commercial-speed"
                    name="commercial_speed_kmh"
                    type="number"
                    min="15"
                    max="60"
                    value={settingsData.commercial_speed_kmh}
                    onChange={(e) => setSettingsData({ ...settingsData, commercial_speed_kmh: parseFloat(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 font-mono"
                  />
                </div>
              </div>
            </div>

            <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-4">
              <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider">
                Quantum Subsystem Parameters
              </h3>

              <div className="space-y-3 text-xs">
                <div>
                  <label htmlFor="quantum-backend" className="block text-slate-400 mb-1">Quantum Simulation Backend</label>
                  <select
                    id="quantum-backend"
                    name="quantum_backend"
                    value={settingsData.quantum_backend}
                    onChange={(e) => setSettingsData({ ...settingsData, quantum_backend: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100"
                  >
                    <option value="qiskit_aer_statevector">Qiskit Aer Simulator (Local Statevector)</option>
                    <option value="qiskit_aer_qasm">Qiskit Aer Simulator (Shot-based QASM)</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="qaoa-reps" className="block text-slate-400 mb-1">Default QAOA Depth (p layers)</label>
                  <input
                    id="qaoa-reps"
                    name="qaoa_reps"
                    type="number"
                    min="1"
                    max="3"
                    value={settingsData.qaoa_reps}
                    onChange={(e) => setSettingsData({ ...settingsData, qaoa_reps: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 font-mono"
                  />
                </div>

                <div>
                  <label htmlFor="max-qubo-stops" className="block text-slate-400 mb-1">Max Stops for Direct n² QUBO</label>
                  <input
                    id="max-qubo-stops"
                    name="max_qubo_stops"
                    type="number"
                    min="3"
                    max="6"
                    value={settingsData.max_qubo_stops}
                    onChange={(e) => setSettingsData({ ...settingsData, max_qubo_stops: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 font-mono"
                  />
                  <span className="text-[10px] text-slate-500">n=5 uses 25 qubits. Limit protects local simulation.</span>
                </div>
              </div>
            </div>
          </div>

          {/* Integration Health Card */}
          {healthData && (
            <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 shadow-xl space-y-3">
              <h3 className="text-sm font-bold text-slate-100 uppercase tracking-wider flex items-center gap-2">
                {healthData.status === 'healthy'
                  ? <ShieldCheck className="w-4 h-4 text-emerald-400" />
                  : <AlertTriangle className="w-4 h-4 text-amber-400" />}
                Integration Health: {healthData.status}
              </h3>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs font-mono">
                <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Routing Engine</span>
                  <span className={`font-bold ${healthData.routing_engine.status === 'OPERATIONAL' ? 'text-emerald-400' : 'text-rose-400'}`}>{healthData.routing_engine.status}</span>
                  <div className="text-[10px] text-slate-500 font-sans mt-0.5">{healthData.routing_engine.provider}</div>
                </div>

                <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Classical Solver</span>
                  <span className={`font-bold ${healthData.classical_solver.status === 'OPERATIONAL' ? 'text-emerald-400' : 'text-rose-400'}`}>{healthData.classical_solver.status}</span>
                  <div className="text-[10px] text-slate-500 font-sans mt-0.5">{healthData.classical_solver.engine}</div>
                </div>

                <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Quantum Subsystem</span>
                  <span className={`font-bold ${healthData.quantum_subsystem.status === 'OPERATIONAL' ? 'text-emerald-400' : 'text-amber-400'}`}>{healthData.quantum_subsystem.status}</span>
                  <div className="text-[10px] text-slate-500 font-sans mt-0.5">{healthData.quantum_subsystem.framework}</div>
                </div>

                <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Database Persistence</span>
                  <span className={`font-bold ${healthData.database.status === 'CONNECTED' ? 'text-emerald-400' : 'text-rose-400'}`}>{healthData.database.status}</span>
                  <div className="text-[10px] text-slate-500 font-sans mt-0.5">{healthData.database.engine}</div>
                </div>
              </div>
            </div>
          )}

          <div className="flex justify-end">
            <button
              type="submit"
              disabled={isSaving}
              className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold shadow-lg shadow-cyan-950/60 transition-colors disabled:opacity-50"
            >
              <Save className="w-4 h-4" />
              <span>{isSaving ? 'Updating...' : 'Save Configuration'}</span>
            </button>
          </div>
        </form>
      )}
    </div>
  );
};
