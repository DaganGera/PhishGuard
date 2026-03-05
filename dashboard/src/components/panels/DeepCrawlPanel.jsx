import React, { useState } from 'react';
import { Globe, Search, AlertTriangle, Shield, Loader } from 'lucide-react';
import { crawlSite } from '../../services/analyzeService';
import { SEVERITY_COLORS } from '../../constants/threats';

export default function DeepCrawlPanel() {
    const [url, setUrl] = useState('');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    async function handleCrawl(e) {
        e.preventDefault();
        if (!url.trim()) return;
        setLoading(true); setError(''); setResult(null);
        try {
            const data = await crawlSite(url);
            setResult(data);
        } catch (err) {
            setError(err.response?.data?.detail || 'Crawl failed');
        }
        setLoading(false);
    }

    const verdictColor = result ? (
        result.threat_score >= 70 ? SEVERITY_COLORS.PHISHING :
            result.threat_score >= 40 ? SEVERITY_COLORS.SUSPICIOUS : SEVERITY_COLORS.SAFE
    ) : null;

    return (
        <div className="space-y-6 animate-slide-in">
            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                <Globe className="text-brand-accent" /> Deep Web Crawler
            </h2>

            <div className="glass rounded-xl p-6">
                <form onSubmit={handleCrawl} className="flex gap-3">
                    <input type="text" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="Enter URL for deep analysis..." className="flex-1 bg-surface-200 border border-surface-300 rounded-lg px-4 py-3 text-white placeholder-surface-400 focus:outline-none focus:border-brand-accent" />
                    <button type="submit" disabled={loading} className="px-8 py-3 bg-gradient-to-r from-brand-accent to-brand-primary rounded-lg text-white font-semibold hover:opacity-90 transition disabled:opacity-50 flex items-center gap-2">
                        {loading ? <><Loader className="w-4 h-4 animate-spin" /> Crawling...</> : <><Search className="w-4 h-4" /> Crawl</>}
                    </button>
                </form>
                {error && <p className="mt-3 text-threat-phishing text-sm">{error}</p>}
            </div>

            {result && (
                <div className="space-y-4">
                    {/* Threat Score */}
                    <div className="glass rounded-xl p-6 border-l-4" style={{ borderColor: verdictColor }}>
                        <div className="flex justify-between items-center">
                            <div>
                                <h3 className="text-lg font-bold" style={{ color: verdictColor }}>
                                    Threat Score: {Math.round(result.threat_score)}%
                                </h3>
                                <p className="text-sm text-surface-400 mt-1 break-all">{result.url}</p>
                            </div>
                            <span className="text-xs text-surface-400">{result.crawl_duration_ms}ms</span>
                        </div>
                    </div>

                    {/* Analysis Cards */}
                    <div className="grid grid-cols-2 gap-4">
                        <ThreatCard title="JavaScript Threats" data={result.js_threats} icon="⚡" />
                        <ThreatCard title="Form Threats" data={result.form_threats} icon="📝" />
                        <ThreatCard title="Network Threats" data={result.network_threats} icon="🌐" />
                        <ThreatCard title="Redirect Chain" data={result.redirect_chain} icon="🔄" />
                    </div>

                    {result.threats_found?.length > 0 && (
                        <div className="glass rounded-xl p-5">
                            <h3 className="text-sm font-semibold text-surface-400 uppercase tracking-wider mb-3">Threats Found</h3>
                            <ul className="space-y-2">
                                {result.threats_found.map((t, i) => (
                                    <li key={i} className="flex items-center gap-2 text-sm">
                                        <AlertTriangle className="w-4 h-4 text-threat-suspicious flex-shrink-0" />
                                        <span className="text-white">{t}</span>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

function ThreatCard({ title, data, icon }) {
    if (!data) return null;
    const entries = Object.entries(data).filter(([k, v]) => v !== false && v !== null && !(Array.isArray(v) && v.length === 0));
    const hasThreats = entries.some(([k, v]) => v === true || (Array.isArray(v) && v.length > 0));

    return (
        <div className={`glass rounded-xl p-4 ${hasThreats ? 'border border-threat-suspicious/30' : ''}`}>
            <h4 className="text-sm font-semibold text-white flex items-center gap-2 mb-3">
                <span>{icon}</span> {title}
                {hasThreats ? <AlertTriangle className="w-3 h-3 text-threat-suspicious ml-auto" /> : <Shield className="w-3 h-3 text-threat-safe ml-auto" />}
            </h4>
            <div className="space-y-1">
                {entries.length === 0 ? (
                    <p className="text-xs text-surface-400">No issues detected</p>
                ) : entries.map(([key, value]) => (
                    <div key={key} className="flex justify-between text-xs">
                        <span className="text-surface-400">{key.replace(/_/g, ' ')}</span>
                        <span className={typeof value === 'boolean' ? (value ? 'text-threat-phishing' : 'text-threat-safe') : 'text-white'}>
                            {typeof value === 'boolean' ? (value ? '⚠️' : '✓') : Array.isArray(value) ? `${value.length} found` : String(value)}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    );
}
