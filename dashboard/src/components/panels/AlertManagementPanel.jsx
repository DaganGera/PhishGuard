import React, { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle, Clock, Filter } from 'lucide-react';
import { getAlerts, submitFeedback } from '../../services/dashboardService';
import { SEVERITY_COLORS, CHANNEL_ICONS } from '../../constants/threats';

export default function AlertManagementPanel() {
    const [alerts, setAlerts] = useState([]);
    const [filter, setFilter] = useState('all');

    useEffect(() => {
        loadAlerts();
        const interval = setInterval(loadAlerts, 15000);
        return () => clearInterval(interval);
    }, []);

    async function loadAlerts() {
        try {
            const data = await getAlerts();
            setAlerts(data.detections || []);
        } catch { }
    }

    async function handleFeedback(detectionId, verdict) {
        try {
            await submitFeedback(detectionId, verdict);
            setAlerts(prev => prev.map(a => a.id === detectionId ? { ...a, feedback_sent: true } : a));
        } catch { }
    }

    const filteredAlerts = filter === 'all' ? alerts : alerts.filter(a => a.channel === filter);

    return (
        <div className="space-y-6 animate-slide-in">
            <div className="flex justify-between items-center">
                <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                    <AlertTriangle className="text-threat-phishing" /> Alert Management
                </h2>
                <div className="flex gap-2">
                    {['all', 'url', 'email', 'whatsapp', 'voice', 'qr'].map(f => (
                        <button key={f} onClick={() => setFilter(f)} className={`px-3 py-1.5 rounded-full text-xs font-medium transition ${filter === f ? 'bg-brand-primary text-white' : 'bg-surface-200 text-surface-400 hover:text-white'}`}>
                            {f === 'all' ? 'All' : (CHANNEL_ICONS[f] || '') + ' ' + f.charAt(0).toUpperCase() + f.slice(1)}
                        </button>
                    ))}
                </div>
            </div>

            <div className="space-y-3">
                {filteredAlerts.length === 0 ? (
                    <div className="glass rounded-xl p-12 text-center">
                        <CheckCircle className="w-12 h-12 text-threat-safe mx-auto mb-3" />
                        <p className="text-surface-400">No active alerts — all clear!</p>
                    </div>
                ) : filteredAlerts.map((alert) => (
                    <div key={alert.id} className="glass rounded-xl p-4 border-l-4 hover:bg-surface-200/50 transition" style={{ borderColor: SEVERITY_COLORS[alert.verdict] }}>
                        <div className="flex justify-between items-start">
                            <div className="flex items-center gap-3">
                                <span className="text-lg">{CHANNEL_ICONS[alert.channel] || '🔍'}</span>
                                <div>
                                    <div className="flex items-center gap-2">
                                        <span className="text-sm font-bold" style={{ color: SEVERITY_COLORS[alert.verdict] }}>{alert.verdict}</span>
                                        <span className="text-xs text-surface-400">— {Math.round(alert.confidence)}%</span>
                                    </div>
                                    <p className="text-sm text-white mt-0.5">{alert.threat_type}</p>
                                    <p className="text-xs text-surface-400 mt-1">{alert.metadata?.url_preview || alert.metadata?.subject_preview || alert.input_hash?.slice(0, 16)}</p>
                                </div>
                            </div>
                            <div className="text-right flex flex-col items-end gap-2">
                                <span className="text-xs text-surface-400 flex items-center gap-1">
                                    <Clock className="w-3 h-3" />
                                    {alert.created_at ? new Date(alert.created_at).toLocaleString() : 'Unknown'}
                                </span>
                                {!alert.feedback_sent && (
                                    <div className="flex gap-1">
                                        <button onClick={() => handleFeedback(alert.id, 'correct')} className="text-xs px-2 py-1 bg-threat-safe/10 border border-threat-safe/20 rounded text-threat-safe hover:bg-threat-safe/20 transition">✓ Correct</button>
                                        <button onClick={() => handleFeedback(alert.id, 'incorrect')} className="text-xs px-2 py-1 bg-threat-phishing/10 border border-threat-phishing/20 rounded text-threat-phishing hover:bg-threat-phishing/20 transition">✗ Wrong</button>
                                    </div>
                                )}
                                {alert.feedback_sent && <span className="text-xs text-surface-400">Feedback sent ✓</span>}
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
