import React, { useEffect, useState } from 'react';
import { Activity, AlertTriangle, Shield, TrendingUp, Clock, Search } from 'lucide-react';
import { useWebSocket } from '../../context/WebSocketContext';
import { getStats, getDetectionHistory } from '../../services/dashboardService';
import { analyzeURL } from '../../services/analyzeService';
import { SEVERITY_COLORS, CHANNEL_ICONS } from '../../constants/threats';

export default function ThreatFeedPanel() {
    const { detections: liveDetections } = useWebSocket();
    const [stats, setStats] = useState(null);
    const [history, setHistory] = useState([]);
    const [searchUrl, setSearchUrl] = useState('');
    const [searchResult, setSearchResult] = useState(null);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 30000);
        return () => clearInterval(interval);
    }, []);

    async function loadData() {
        try {
            const [statsData, historyData] = await Promise.all([getStats(), getDetectionHistory(20)]);
            setStats(statsData);
            setHistory(historyData.detections || []);
        } catch { }
    }

    async function handleSearch(e) {
        e.preventDefault();
        if (!searchUrl.trim()) return;
        setLoading(true);
        try {
            const result = await analyzeURL(searchUrl);
            setSearchResult(result);
        } catch { setSearchResult({ error: 'Analysis failed' }); }
        setLoading(false);
    }

    const allDetections = [...liveDetections, ...history].slice(0, 30);

    return (
        <div className="space-y-6 animate-slide-in">
            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                <Activity className="text-brand-primary" /> Real-Time Threat Feed
            </h2>

            {/* Quick URL Scanner */}
            <div className="glass rounded-xl p-5">
                <h3 className="text-sm font-semibold text-surface-400 uppercase tracking-wider mb-3">Quick URL Scanner</h3>
                <form onSubmit={handleSearch} className="flex gap-3">
                    <input
                        type="text"
                        value={searchUrl}
                        onChange={(e) => setSearchUrl(e.target.value)}
                        placeholder="Enter URL to analyze..."
                        className="flex-1 bg-surface-200 border border-surface-300 rounded-lg px-4 py-2.5 text-white placeholder-surface-400 focus:outline-none focus:border-brand-primary"
                    />
                    <button
                        type="submit"
                        disabled={loading}
                        className="px-6 py-2.5 bg-gradient-to-r from-brand-primary to-brand-secondary rounded-lg text-white font-semibold hover:opacity-90 transition disabled:opacity-50"
                    >
                        {loading ? '⏳' : <Search className="w-4 h-4" />}
                    </button>
                </form>

                {searchResult && !searchResult.error && (
                    <div className="mt-4 p-4 rounded-lg bg-surface-200 border-l-4" style={{ borderColor: SEVERITY_COLORS[searchResult.verdict] }}>
                        <div className="flex justify-between items-center">
                            <div>
                                <span className="text-lg font-bold" style={{ color: SEVERITY_COLORS[searchResult.verdict] }}>
                                    {searchResult.verdict} — {Math.round(searchResult.score)}%
                                </span>
                                <p className="text-xs text-surface-400 mt-1">{searchResult.threat_type}</p>
                            </div>
                            <span className="text-xs text-surface-400">{searchResult.analysis_ms}ms</span>
                        </div>
                        {searchResult.top_signals?.length > 0 && (
                            <div className="mt-2 flex flex-wrap gap-1">
                                {searchResult.top_signals.map((s, i) => (
                                    <span key={i} className="text-xs px-2 py-0.5 bg-surface-100 rounded-full text-surface-400">{s}</span>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </div>

            {/* Stats Grid */}
            {stats && (
                <div className="grid grid-cols-4 gap-4">
                    <StatCard icon={<AlertTriangle className="w-5 h-5 text-threat-phishing" />} label="Threats (24h)" value={stats.detections_by_verdict?.PHISHING || 0} trend="+12%" color="text-threat-phishing" />
                    <StatCard icon={<Shield className="w-5 h-5 text-threat-safe" />} label="Safe Scans" value={stats.detections_by_verdict?.SAFE || 0} color="text-threat-safe" />
                    <StatCard icon={<TrendingUp className="w-5 h-5 text-brand-primary" />} label="Total Scans (24h)" value={stats.total_detections_24h || 0} color="text-brand-primary" />
                    <StatCard icon={<Clock className="w-5 h-5 text-brand-accent" />} label="Active Clients" value={stats.active_connections || 0} color="text-brand-accent" />
                </div>
            )}

            {/* Live Detection Feed */}
            <div className="glass rounded-xl p-5">
                <h3 className="text-sm font-semibold text-surface-400 uppercase tracking-wider mb-4">Recent Detections</h3>
                <div className="space-y-2 max-h-[400px] overflow-y-auto">
                    {allDetections.length === 0 ? (
                        <p className="text-center text-surface-400 py-8">No detections yet. Scan a URL above to get started.</p>
                    ) : allDetections.map((d, i) => (
                        <DetectionRow key={i} detection={d} />
                    ))}
                </div>
            </div>
        </div>
    );
}

function StatCard({ icon, label, value, trend, color }) {
    return (
        <div className="glass rounded-xl p-4">
            <div className="flex justify-between items-start">
                {icon}
                {trend && <span className="text-xs text-surface-400">{trend}</span>}
            </div>
            <div className={`text-2xl font-bold mt-2 ${color}`}>{value}</div>
            <div className="text-xs text-surface-400 mt-1">{label}</div>
        </div>
    );
}

function DetectionRow({ detection }) {
    const color = SEVERITY_COLORS[detection.verdict] || SEVERITY_COLORS.UNKNOWN;
    const icon = CHANNEL_ICONS[detection.channel] || '🔍';
    const time = detection.created_at
        ? new Date(detection.created_at).toLocaleTimeString()
        : 'Just now';

    return (
        <div className="flex items-center gap-3 p-3 rounded-lg bg-surface-200/50 hover:bg-surface-200 transition threat-card-enter">
            <span className="text-lg" title={detection.channel}>{icon}</span>
            <div className="w-2 h-2 rounded-full" style={{ background: color }} />
            <div className="flex-1 min-w-0">
                <div className="flex justify-between items-center">
                    <span className="text-sm font-medium text-white truncate">
                        {detection.threat_type || detection.input_preview || 'Detection'}
                    </span>
                    <span className="text-xs text-surface-400 flex-shrink-0">{time}</span>
                </div>
                <div className="flex gap-2 mt-1">
                    <span className="text-xs font-semibold" style={{ color }}>{detection.verdict}</span>
                    <span className="text-xs text-surface-400">{Math.round(detection.confidence || 0)}%</span>
                </div>
            </div>
        </div>
    );
}
