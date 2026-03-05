import { useState, useEffect, useRef } from 'react';
import { Shield, MessageSquare, AlertTriangle, CheckCircle, Radio } from 'lucide-react';

export default function SMSSimulatorPanel() {
    const [messages, setMessages] = useState([]);
    const [connected, setConnected] = useState(false);
    const [paused, setPaused] = useState(false);
    const wsRef = useRef(null);
    const feedRef = useRef(null);

    useEffect(() => {
        const wsUrl = `ws://${window.location.hostname}:8000/api/v1/ws/sms-simulator`;
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => setConnected(true);
        ws.onclose = () => setConnected(false);
        ws.onerror = () => setConnected(false);

        ws.onmessage = (event) => {
            if (paused) return;
            try {
                const data = JSON.parse(event.data);
                setMessages(prev => [data, ...prev].slice(0, 50));
            } catch { }
        };

        return () => ws.close();
    }, [paused]);

    useEffect(() => {
        if (feedRef.current) {
            feedRef.current.scrollTop = 0;
        }
    }, [messages]);

    const getVerdictStyle = (verdict) => {
        switch (verdict) {
            case 'PHISHING': return 'border-red-500 bg-red-500/10';
            case 'SUSPICIOUS': return 'border-orange-500 bg-orange-500/10';
            case 'SAFE': return 'border-green-500 bg-green-500/10';
            default: return 'border-slate-500 bg-slate-500/10';
        }
    };

    const getVerdictIcon = (verdict) => {
        switch (verdict) {
            case 'PHISHING': return <AlertTriangle className="w-5 h-5 text-red-400" />;
            case 'SUSPICIOUS': return <AlertTriangle className="w-5 h-5 text-orange-400" />;
            case 'SAFE': return <CheckCircle className="w-5 h-5 text-green-400" />;
            default: return <Shield className="w-5 h-5 text-slate-400" />;
        }
    };

    const stats = {
        total: messages.length,
        phishing: messages.filter(m => m.analysis?.verdict === 'PHISHING').length,
        suspicious: messages.filter(m => m.analysis?.verdict === 'SUSPICIOUS').length,
        safe: messages.filter(m => m.analysis?.verdict === 'SAFE').length,
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                        <MessageSquare className="w-7 h-7 text-cyan-400" />
                        SMS Threat Simulator
                    </h2>
                    <p className="text-slate-400 mt-1">Live SMS analysis feed with real ML detection</p>
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={() => setPaused(!paused)}
                        className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${paused
                                ? 'bg-green-600 hover:bg-green-500 text-white'
                                : 'bg-slate-700 hover:bg-slate-600 text-slate-300'
                            }`}
                    >
                        {paused ? '▶ Resume' : '⏸ Pause'}
                    </button>
                    <div className={`flex items-center gap-2 px-3 py-2 rounded-lg ${connected ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                        }`}>
                        <Radio className="w-4 h-4 animate-pulse" />
                        <span className="text-sm font-medium">{connected ? 'LIVE' : 'OFFLINE'}</span>
                    </div>
                </div>
            </div>

            {/* Demo Mode Banner */}
            <div className="bg-amber-500/10 border border-amber-500/30 rounded-xl px-4 py-3 flex items-center gap-3">
                <span className="text-amber-400 text-lg">⚡</span>
                <span className="text-amber-300 text-sm font-medium">
                    DEMO MODE — Simulated SMS feed. Messages are pre-scripted but analyzed by real ML models.
                </span>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-4 gap-4">
                {[
                    { label: 'Total Analyzed', value: stats.total, color: 'text-cyan-400', bg: 'bg-cyan-500/10' },
                    { label: 'Phishing', value: stats.phishing, color: 'text-red-400', bg: 'bg-red-500/10' },
                    { label: 'Suspicious', value: stats.suspicious, color: 'text-orange-400', bg: 'bg-orange-500/10' },
                    { label: 'Safe', value: stats.safe, color: 'text-green-400', bg: 'bg-green-500/10' },
                ].map((stat, i) => (
                    <div key={i} className={`${stat.bg} border border-slate-700 rounded-xl p-4`}>
                        <p className="text-slate-400 text-sm">{stat.label}</p>
                        <p className={`text-3xl font-bold ${stat.color} mt-1`}>{stat.value}</p>
                    </div>
                ))}
            </div>

            {/* SMS Feed */}
            <div ref={feedRef} className="space-y-3 max-h-[600px] overflow-y-auto pr-2 custom-scrollbar">
                {messages.length === 0 && (
                    <div className="text-center py-16 text-slate-500">
                        <MessageSquare className="w-12 h-12 mx-auto mb-3 opacity-50" />
                        <p className="text-lg">Waiting for SMS messages...</p>
                        <p className="text-sm mt-1">Messages will appear every 8-15 seconds</p>
                    </div>
                )}

                {messages.map((msg, idx) => (
                    <div
                        key={`${msg.id}-${idx}`}
                        className={`border-l-4 rounded-xl p-4 bg-surface-200 transition-all duration-300 animate-slide-in ${getVerdictStyle(msg.analysis?.verdict)
                            }`}
                    >
                        <div className="flex items-start justify-between gap-4">
                            <div className="flex-1 min-w-0">
                                <div className="flex items-center gap-2 mb-2">
                                    {getVerdictIcon(msg.analysis?.verdict)}
                                    <span className="text-slate-300 text-sm font-mono">{msg.sender}</span>
                                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${msg.analysis?.verdict === 'PHISHING' ? 'bg-red-500/20 text-red-400' :
                                            msg.analysis?.verdict === 'SUSPICIOUS' ? 'bg-orange-500/20 text-orange-400' :
                                                'bg-green-500/20 text-green-400'
                                        }`}>
                                        {msg.analysis?.verdict}
                                    </span>
                                </div>
                                <p className="text-slate-200 text-sm leading-relaxed">{msg.text}</p>
                                {msg.analysis?.signals && msg.analysis.signals.length > 0 && (
                                    <div className="flex flex-wrap gap-2 mt-3">
                                        {msg.analysis.signals.map((signal, i) => (
                                            <span key={i} className="text-xs bg-slate-700 text-slate-300 px-2 py-1 rounded-md">
                                                {signal}
                                            </span>
                                        ))}
                                    </div>
                                )}
                            </div>
                            <div className="text-right shrink-0">
                                <div className={`text-2xl font-bold ${msg.analysis?.score >= 70 ? 'text-red-400' :
                                        msg.analysis?.score >= 40 ? 'text-orange-400' :
                                            'text-green-400'
                                    }`}>
                                    {msg.analysis?.score}%
                                </div>
                                <p className="text-slate-500 text-xs mt-1">threat score</p>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
