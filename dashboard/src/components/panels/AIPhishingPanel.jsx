import React, { useState } from 'react';
import { Mail, Loader, AlertTriangle, Shield, Link2, Bot } from 'lucide-react';
import { analyzeEmail } from '../../services/analyzeService';
import { SEVERITY_COLORS } from '../../constants/threats';

export default function AIPhishingPanel() {
    const [subject, setSubject] = useState('');
    const [body, setBody] = useState('');
    const [sender, setSender] = useState('');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);

    async function handleAnalyze(e) {
        e.preventDefault();
        if (!subject.trim() && !body.trim()) return;
        setLoading(true);
        try {
            const data = await analyzeEmail({ subject, body, sender_email: sender || undefined });
            setResult(data);
        } catch { setResult({ error: 'Analysis failed' }); }
        setLoading(false);
    }

    return (
        <div className="space-y-6 animate-slide-in">
            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                <Mail className="text-blue-400" /> AI Phishing Detector
            </h2>

            <div className="grid grid-cols-2 gap-6">
                {/* Input Form */}
                <div className="glass rounded-xl p-6">
                    <form onSubmit={handleAnalyze} className="space-y-4">
                        <div>
                            <label className="text-xs text-surface-400 uppercase tracking-wider">Sender Email</label>
                            <input type="text" value={sender} onChange={(e) => setSender(e.target.value)} placeholder="sender@example.com" className="w-full mt-1 bg-surface-200 border border-surface-300 rounded-lg px-4 py-2.5 text-white placeholder-surface-400 focus:outline-none focus:border-brand-primary text-sm" />
                        </div>
                        <div>
                            <label className="text-xs text-surface-400 uppercase tracking-wider">Subject Line</label>
                            <input type="text" value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="Enter email subject..." className="w-full mt-1 bg-surface-200 border border-surface-300 rounded-lg px-4 py-2.5 text-white placeholder-surface-400 focus:outline-none focus:border-brand-primary text-sm" />
                        </div>
                        <div>
                            <label className="text-xs text-surface-400 uppercase tracking-wider">Email Body</label>
                            <textarea value={body} onChange={(e) => setBody(e.target.value)} placeholder="Paste the email body text here..." rows={10} className="w-full mt-1 bg-surface-200 border border-surface-300 rounded-lg px-4 py-3 text-white placeholder-surface-400 focus:outline-none focus:border-brand-primary text-sm resize-none" />
                        </div>
                        <button type="submit" disabled={loading} className="w-full px-6 py-3 bg-gradient-to-r from-blue-500 to-brand-primary rounded-lg text-white font-semibold hover:opacity-90 transition disabled:opacity-50 flex items-center justify-center gap-2">
                            {loading ? <><Loader className="w-4 h-4 animate-spin" /> Analyzing...</> : '📧 Analyze Email'}
                        </button>
                    </form>
                </div>

                {/* Results */}
                <div className="glass rounded-xl p-6">
                    <h3 className="text-sm font-semibold text-surface-400 uppercase tracking-wider mb-4">Analysis Results</h3>
                    {result && !result.error ? (
                        <div className="space-y-4">
                            <div className="p-4 rounded-lg bg-surface-200 border-l-4" style={{ borderColor: SEVERITY_COLORS[result.verdict] }}>
                                <div className="flex justify-between items-center">
                                    <div className="text-lg font-bold" style={{ color: SEVERITY_COLORS[result.verdict] }}>{result.verdict} — {Math.round(result.score)}%</div>
                                    <span className="text-xs text-surface-400">{result.analysis_ms}ms</span>
                                </div>
                                <p className="text-xs text-surface-400 mt-1">{result.threat_type}</p>
                            </div>

                            {result.ai_generated_probability != null && result.ai_generated_probability > 0.1 && (
                                <div className="p-3 bg-purple-500/10 border border-purple-500/20 rounded-lg flex items-center gap-2">
                                    <Bot className="w-4 h-4 text-purple-400" />
                                    <span className="text-sm text-purple-300">AI-Generated: {Math.round(result.ai_generated_probability * 100)}%</span>
                                </div>
                            )}

                            {result.top_signals?.length > 0 && (
                                <div>
                                    <h4 className="text-xs text-surface-400 uppercase tracking-wider mb-2">Risk Signals</h4>
                                    <div className="space-y-1">
                                        {result.top_signals.map((s, i) => (
                                            <div key={i} className="flex items-center gap-2 text-sm">
                                                <AlertTriangle className="w-3 h-3 text-threat-suspicious flex-shrink-0" />
                                                <span className="text-white">{s}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {result.extracted_urls?.length > 0 && (
                                <div>
                                    <h4 className="text-xs text-surface-400 uppercase tracking-wider mb-2">Extracted URLs ({result.extracted_urls.length})</h4>
                                    <div className="space-y-2">
                                        {result.url_scores?.map((u, i) => (
                                            <div key={i} className="flex items-center gap-2 p-2 bg-surface-200 rounded text-xs">
                                                <div className="w-2 h-2 rounded-full" style={{ background: SEVERITY_COLORS[u.verdict] }} />
                                                <Link2 className="w-3 h-3 text-surface-400" />
                                                <span className="text-white truncate flex-1">{u.url}</span>
                                                <span className="font-medium" style={{ color: SEVERITY_COLORS[u.verdict] }}>{u.verdict}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {result.recommendation && (
                                <div className="p-3 bg-brand-primary/10 rounded-lg border border-brand-primary/20">
                                    <p className="text-sm text-white">{result.recommendation}</p>
                                </div>
                            )}
                        </div>
                    ) : result?.error ? (
                        <p className="text-threat-phishing">{result.error}</p>
                    ) : (
                        <div className="text-center py-12">
                            <Mail className="w-12 h-12 text-surface-400 mx-auto mb-3" />
                            <p className="text-surface-400 text-sm">Enter email content to analyze for phishing</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
