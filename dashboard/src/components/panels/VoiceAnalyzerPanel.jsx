import React, { useState, useRef } from 'react';
import { Phone, Upload, Loader, FileAudio } from 'lucide-react';
import { analyzeVoice } from '../../services/analyzeService';
import { SEVERITY_COLORS } from '../../constants/threats';

export default function VoiceAnalyzerPanel() {
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [file, setFile] = useState(null);
    const fileRef = useRef(null);

    async function handleUpload() {
        if (!file) return;
        setLoading(true);
        try {
            const data = await analyzeVoice(file);
            setResult(data);
        } catch { setResult({ error: 'Analysis failed' }); }
        setLoading(false);
    }

    return (
        <div className="space-y-6 animate-slide-in">
            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                <Phone className="text-purple-400" /> Vishing Analyzer
            </h2>

            <div className="glass rounded-xl p-6">
                <div className="border-2 border-dashed border-surface-300 rounded-xl p-8 text-center hover:border-brand-primary transition cursor-pointer" onClick={() => fileRef.current?.click()}>
                    <input ref={fileRef} type="file" accept="audio/*" className="hidden" onChange={(e) => setFile(e.target.files[0])} />
                    {file ? (
                        <div className="space-y-2">
                            <FileAudio className="w-10 h-10 text-brand-primary mx-auto" />
                            <p className="text-white font-medium">{file.name}</p>
                            <p className="text-xs text-surface-400">{(file.size / 1024 / 1024).toFixed(1)} MB</p>
                        </div>
                    ) : (
                        <div className="space-y-2">
                            <Upload className="w-10 h-10 text-surface-400 mx-auto" />
                            <p className="text-surface-400">Drop audio file or click to upload</p>
                            <p className="text-xs text-surface-400">MP3, WAV, M4A (max 25MB)</p>
                        </div>
                    )}
                </div>
                <button onClick={handleUpload} disabled={!file || loading} className="w-full mt-4 px-6 py-3 bg-gradient-to-r from-purple-500 to-brand-primary rounded-lg text-white font-semibold hover:opacity-90 transition disabled:opacity-50 flex items-center justify-center gap-2">
                    {loading ? <><Loader className="w-4 h-4 animate-spin" /> Analyzing...</> : '🎙️ Analyze Call Recording'}
                </button>
            </div>

            {result && !result.error && (
                <div className="space-y-4">
                    <div className="glass rounded-xl p-6 border-l-4" style={{ borderColor: SEVERITY_COLORS[result.verdict] || SEVERITY_COLORS.UNKNOWN }}>
                        <div className="text-lg font-bold" style={{ color: SEVERITY_COLORS[result.verdict] }}>
                            {result.verdict} — {Math.round(result.score)}%
                        </div>
                        {result.impersonated_entity && <p className="text-sm text-threat-phishing mt-1">Impersonating: {result.impersonated_entity}</p>}
                        {result.tactics_detected?.length > 0 && (
                            <div className="mt-3 flex flex-wrap gap-2">
                                {result.tactics_detected.map((t, i) => (
                                    <span key={i} className="text-xs px-3 py-1 bg-threat-phishing/10 border border-threat-phishing/20 rounded-full text-threat-phishing">{t}</span>
                                ))}
                            </div>
                        )}
                    </div>
                    {result.transcript && (
                        <div className="glass rounded-xl p-5">
                            <h3 className="text-sm font-semibold text-surface-400 uppercase tracking-wider mb-3">Transcript</h3>
                            <p className="text-sm text-white leading-relaxed whitespace-pre-wrap">{result.transcript}</p>
                        </div>
                    )}
                    {result.recommendation && (
                        <div className="glass rounded-xl p-4 border-l-4 border-brand-primary">
                            <p className="text-sm text-white">{result.recommendation}</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}
