import React, { useState } from 'react';
import { MessageSquare, Send, Loader } from 'lucide-react';
import { analyzeText } from '../../services/analyzeService';
import { SEVERITY_COLORS } from '../../constants/threats';

export default function WhatsAppPanel() {
    const [text, setText] = useState('');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [messages, setMessages] = useState([]);

    async function handleSend(e) {
        e.preventDefault();
        if (!text.trim()) return;
        setLoading(true);
        const userMsg = { role: 'user', text, timestamp: new Date().toISOString() };
        setMessages(prev => [...prev, userMsg]);

        try {
            const data = await analyzeText(text, 'whatsapp');
            const botMsg = { role: 'bot', ...data, rawText: text, timestamp: new Date().toISOString() };
            setMessages(prev => [...prev, botMsg]);
            setResult(data);
        } catch {
            setMessages(prev => [...prev, { role: 'bot', error: 'Analysis failed', timestamp: new Date().toISOString() }]);
        }
        setText('');
        setLoading(false);
    }

    return (
        <div className="space-y-6 animate-slide-in">
            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                <MessageSquare className="text-green-400" /> WhatsApp Simulator
            </h2>

            <div className="glass rounded-xl overflow-hidden flex flex-col" style={{ height: '600px' }}>
                {/* Chat Header */}
                <div className="bg-[#075e54] px-4 py-3 flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-green-600 flex items-center justify-center text-white font-bold">P</div>
                    <div><p className="text-white font-medium text-sm">PhishGuard Bot</p><p className="text-green-200 text-xs">Online</p></div>
                </div>

                {/* Messages */}
                <div className="flex-1 overflow-y-auto p-4 space-y-3" style={{ background: '#0b141a' }}>
                    {messages.length === 0 && (
                        <div className="text-center py-12">
                            <MessageSquare className="w-12 h-12 text-surface-400 mx-auto mb-3" />
                            <p className="text-surface-400 text-sm">Paste any WhatsApp message to analyze for threats</p>
                        </div>
                    )}
                    {messages.map((msg, i) => (
                        <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                            <div className={`max-w-[80%] rounded-lg p-3 ${msg.role === 'user' ? 'bg-[#005c4b]' : 'bg-surface-200'}`}>
                                {msg.role === 'user' ? (
                                    <p className="text-sm text-white">{msg.text}</p>
                                ) : msg.error ? (
                                    <p className="text-sm text-threat-phishing">{msg.error}</p>
                                ) : (
                                    <div className="space-y-2">
                                        <div className="flex items-center gap-2">
                                            <div className="w-2 h-2 rounded-full" style={{ background: SEVERITY_COLORS[msg.verdict] }} />
                                            <span className="text-sm font-bold" style={{ color: SEVERITY_COLORS[msg.verdict] }}>{msg.verdict} — {Math.round(msg.score)}%</span>
                                        </div>
                                        <p className="text-xs text-surface-400">{msg.threat_type}</p>
                                        {msg.top_signals?.length > 0 && (
                                            <div className="space-y-1 mt-2">
                                                {msg.top_signals.map((s, j) => (
                                                    <p key={j} className="text-xs text-surface-400">• {s}</p>
                                                ))}
                                            </div>
                                        )}
                                        {msg.recommendation && <p className="text-xs mt-2 text-brand-primary">{msg.recommendation}</p>}
                                    </div>
                                )}
                                <p className="text-[10px] text-surface-400 mt-1 text-right">{new Date(msg.timestamp).toLocaleTimeString()}</p>
                            </div>
                        </div>
                    ))}
                </div>

                {/* Input */}
                <form onSubmit={handleSend} className="p-3 bg-surface-100 flex gap-2">
                    <input type="text" value={text} onChange={(e) => setText(e.target.value)} placeholder="Paste suspicious WhatsApp message..." className="flex-1 bg-surface-200 rounded-full px-4 py-2.5 text-white text-sm placeholder-surface-400 focus:outline-none" />
                    <button type="submit" disabled={loading} className="w-10 h-10 bg-green-600 rounded-full flex items-center justify-center text-white hover:bg-green-500 transition disabled:opacity-50">
                        {loading ? <Loader className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                    </button>
                </form>
            </div>
        </div>
    );
}
