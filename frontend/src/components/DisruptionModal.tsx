import React, { useState } from 'react';
import { AlertTriangle, CheckCircle, XCircle, Clock } from 'lucide-react';
import { OperationalEvent } from '../types';
import { ModalDialog } from './ModalDialog';

interface DisruptionModalProps {
  events: OperationalEvent[];
  isOpen: boolean;
  onClose: () => void;
  onResolve: (eventId: string, action: 'approve' | 'reject', comment?: string) => Promise<void>;
}

export const DisruptionModal: React.FC<DisruptionModalProps> = ({
  events,
  isOpen,
  onClose,
  onResolve
}) => {
  const [comment, setComment] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const pendingEvents = events.filter(e => e.status === 'pending_review');
  const [selectedEventId, setSelectedEventId] = useState<string>(pendingEvents[0]?.id || '');

  const currentEvent = pendingEvents.find(e => e.id === selectedEventId) || pendingEvents[0];

  const handleAction = async (action: 'approve' | 'reject') => {
    if (!currentEvent) return;
    setIsSubmitting(true);
    try {
      await onResolve(currentEvent.id, action, comment);
      setComment('');
      if (pendingEvents.length <= 1) {
        onClose();
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <ModalDialog isOpen={isOpen} onClose={onClose} titleId="disruption-modal-title" maxWidthClass="max-w-2xl">
      <div className="bg-slate-900 border border-slate-700 rounded-2xl w-full shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between bg-slate-950/60">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-rose-950/80 border border-rose-800 text-rose-400">
              <AlertTriangle className="w-5 h-5" />
            </div>
            <div>
              <h1 id="disruption-modal-title" className="font-bold text-slate-100 text-base">Operational Disruption Review</h1>
              <p className="text-xs text-slate-400">Review and approve proposed automated re-optimization plans</p>
            </div>
          </div>
          <button
            type="button"
            aria-label="Close dialog"
            onClick={onClose}
            className="text-slate-400 hover:text-slate-200 text-sm p-1 rounded-lg hover:bg-slate-800"
          >
            ✕
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto space-y-5">
          {pendingEvents.length === 0 ? (
            <div className="text-center py-8">
              <CheckCircle className="w-12 h-12 text-emerald-400 mx-auto mb-2" />
              <h4 className="text-base font-semibold text-slate-200">All Operations Normal</h4>
              <p className="text-xs text-slate-400 mt-1">No pending disruptions or proposed re-routes requiring review.</p>
            </div>
          ) : (
            <>
              {/* Event Tabs if multiple */}
              {pendingEvents.length > 1 && (
                <div className="flex gap-2 pb-2 overflow-x-auto border-b border-slate-800">
                  {pendingEvents.map(evt => (
                    <button
                      key={evt.id}
                      onClick={() => setSelectedEventId(evt.id)}
                      className={`px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap transition-colors ${
                        (currentEvent?.id === evt.id)
                          ? 'bg-rose-950 text-rose-300 border border-rose-700'
                          : 'bg-slate-800/80 text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      {evt.title}
                    </button>
                  ))}
                </div>
              )}

              {currentEvent && (
                <div className="space-y-4">
                  {/* Event summary banner */}
                  <div className="p-4 rounded-xl bg-slate-950 border border-slate-800">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-xs font-mono px-2 py-0.5 rounded bg-rose-950 text-rose-400 border border-rose-800 uppercase font-semibold">
                        {currentEvent.event_type.replace('_', ' ')}
                      </span>
                      <span className="text-xs text-slate-400 flex items-center gap-1">
                        <Clock className="w-3.5 h-3.5" />
                        {new Date(currentEvent.created_at || '').toLocaleTimeString()}
                      </span>
                    </div>
                    <h4 className="text-sm font-bold text-slate-100">{currentEvent.title}</h4>
                    <p className="text-xs text-slate-400 mt-1">{currentEvent.description}</p>
                  </div>

                  {/* Proposed Plan Diff Metrics */}
                  {currentEvent.proposed_diff && (
                    <div className="space-y-3">
                      <h5 className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
                        Proposed Plan Impact Analysis
                      </h5>

                      <div className="grid grid-cols-3 gap-3">
                        <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
                          <span className="text-[11px] text-slate-400">Distance Impact</span>
                          <div className={`text-base font-bold font-mono mt-1 ${currentEvent.proposed_diff.delta_distance_km > 0 ? 'text-amber-400' : 'text-emerald-400'}`}>
                            {currentEvent.proposed_diff.delta_distance_km > 0 ? '+' : ''}
                            {currentEvent.proposed_diff.delta_distance_km} km
                          </div>
                        </div>

                        <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
                          <span className="text-[11px] text-slate-400">Cost Impact</span>
                          <div className={`text-base font-bold font-mono mt-1 ${currentEvent.proposed_diff.delta_cost > 0 ? 'text-rose-400' : 'text-emerald-400'}`}>
                            {currentEvent.proposed_diff.delta_cost > 0 ? '+' : ''}${currentEvent.proposed_diff.delta_cost}
                          </div>
                        </div>

                        <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
                          <span className="text-[11px] text-slate-400">Reassigned Orders</span>
                          <div className="text-base font-bold font-mono text-cyan-400 mt-1">
                            {currentEvent.proposed_diff.reassigned_orders_count} stops
                          </div>
                        </div>
                      </div>

                      {/* Explanation box */}
                      <div className="p-3.5 rounded-xl bg-cyan-950/30 border border-cyan-800/40 text-xs text-cyan-200 leading-relaxed">
                        <div className="font-semibold text-cyan-300 mb-1">Optimizer Recommendation:</div>
                        {currentEvent.proposed_diff.explanation}
                      </div>
                    </div>
                  )}

                  {/* Dispatcher comment input */}
                  <div>
                    <label htmlFor="disruption-comment" className="block text-xs font-medium text-slate-300 mb-1.5">
                      Dispatcher Approval / Audit Note (Optional):
                    </label>
                    <input
                      id="disruption-comment"
                      name="disruption_comment"
                      type="text"
                      value={comment}
                      onChange={(e) => setComment(e.target.value)}
                      placeholder="e.g., Approved dynamic re-routing via SOMA corridor"
                      className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
                    />
                  </div>
                </div>
              )}
            </>
          )}
        </div>

        {/* Footer Actions */}
        {pendingEvents.length > 0 && currentEvent && (
          <div className="px-6 py-4 border-t border-slate-800 bg-slate-950/80 flex items-center justify-end gap-3">
            <button
              onClick={() => handleAction('reject')}
              disabled={isSubmitting}
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
            >
              <XCircle className="w-4 h-4 text-rose-400" />
              <span>Reject Plan</span>
            </button>
            <button
              onClick={() => handleAction('approve')}
              disabled={isSubmitting}
              className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold flex items-center gap-1.5 shadow-lg shadow-cyan-950/50 transition-colors disabled:opacity-50"
            >
              <CheckCircle className="w-4 h-4" />
              <span>Approve &amp; Dispatch Proposed Plan</span>
            </button>
          </div>
        )}
      </div>
    </ModalDialog>
  );
};
