import React, { useState, useRef } from 'react';
import { QrCode, Upload, Loader, ExternalLink } from 'lucide-react';
import { decodeQR } from '../../services/analyzeService';
import { SEVERITY_COLORS } from '../../constants/threats';

export default function QRScannerPanel() {
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [preview, setPreview] = useState(null);
    const fileRef = useRef(null);

    async function handleUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        setPreview(URL.createObjectURL(file));
        setLoading(true);
        try {
            const data = await decodeQR(file);
            setResult(data);
        } catch { setResult({ error: 'QR decode failed' }); }
        setLoading(false);
    }

    return (
        <div className="space-y-6 animate-slide-in">
            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                <QrCode className="text-cyan-400" /> QR Code Scanner
            </h2>

            <div className="grid grid-cols-2 gap-6">
                <div className="glass rounded-xl p-6">
                    <div className="border-2 border-dashed border-surface-300 rounded-xl p-8 text-center hover:border-brand-accent transition cursor-pointer" onClick={() => fileRef.current?.click()}>
                        <input ref={fileRef} type="file" accept="image/*" className="hidden" onChange={handleUpload} />
                        {preview ? (
                            <img src={preview} alt="QR Preview" className="max-w-full max-h-48 mx-auto rounded-lg" />
                        ) : (
                            <div className="space-y-2">
                                <QrCode className="w-16 h-16 text-surface-400 mx-auto" />
                                <p className="text-surface-400">Upload QR code image</p>
                                <p className="text-xs text-surface-400">PNG, JPG, WEBP</p>
                            </div>
                        )}
                    </div>
                    {loading && <div className="flex items-center justify-center gap-2 mt-4 text-brand-accent"><Loader className="w-4 h-4 animate-spin" /> Decoding...</div>}
                </div>

                <div className="glass rounded-xl p-6">
                    <h3 className="text-sm font-semibold text-surface-400 uppercase tracking-wider mb-4">Analysis Result</h3>
                    {result && !result.error ? (
                        <div className="space-y-4">
                            <div className="p-4 rounded-lg bg-surface-200 border-l-4" style={{ borderColor: SEVERITY_COLORS[result.verdict] || SEVERITY_COLORS.UNKNOWN }}>
                                <div className="text-lg font-bold" style={{ color: SEVERITY_COLORS[result.verdict] }}>{result.verdict}</div>
                                <p className="text-xs text-surface-400 mt-1">Score: {Math.round(result.threat_score)}%</p>
                            </div>
                            <div><p className="text-xs text-surface-400 mb-1">Decoded Content</p><p className="text-sm text-white break-all bg-surface-200 rounded p-3">{result.decoded_content}</p></div>
                            <div><p className="text-xs text-surface-400 mb-1">Content Type</p><p className="text-sm text-brand-accent">{result.content_type}</p></div>
                            {result.url_analysis && (
                                <div className="mt-3 p-3 bg-surface-200 rounded-lg">
                                    <p className="text-xs text-surface-400 mb-1">URL Analysis</p>
                                    <div className="flex items-center gap-2">
                                        <div className="w-2 h-2 rounded-full" style={{ background: SEVERITY_COLORS[result.url_analysis.verdict] }} />
                                        <span className="text-sm font-medium" style={{ color: SEVERITY_COLORS[result.url_analysis.verdict] }}>{result.url_analysis.verdict} — {Math.round(result.url_analysis.score)}%</span>
                                    </div>
                                </div>
                            )}
                            {result.recommendation && <div className="p-3 bg-brand-primary/10 rounded-lg border border-brand-primary/20"><p className="text-sm text-white">{result.recommendation}</p></div>}
                        </div>
                    ) : result?.error ? (
                        <p className="text-threat-phishing">{result.error}</p>
                    ) : (
                        <p className="text-surface-400 text-center py-8">Upload a QR code image to analyze</p>
                    )}
                </div>
            </div>
        </div>
    );
}
