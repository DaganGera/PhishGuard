import React, { useState } from 'react';
import { Shield, Activity, Globe, MessageSquare, Phone, QrCode, Mail, AlertTriangle, Map, Settings, Radio } from 'lucide-react';
import { WebSocketProvider, useWebSocket } from './context/WebSocketContext';
import ThreatFeedPanel from './components/panels/ThreatFeedPanel';
import DeepCrawlPanel from './components/panels/DeepCrawlPanel';
import VoiceAnalyzerPanel from './components/panels/VoiceAnalyzerPanel';
import WhatsAppPanel from './components/panels/WhatsAppPanel';
import QRScannerPanel from './components/panels/QRScannerPanel';
import AIPhishingPanel from './components/panels/AIPhishingPanel';
import AlertManagementPanel from './components/panels/AlertManagementPanel';
import SMSSimulatorPanel from './components/panels/SMSSimulatorPanel';
import GeoThreatMapPanel from './components/panels/GeoThreatMapPanel';

const NAV_ITEMS = [
    { id: 'feed', label: 'Threat Feed', icon: Activity },
    { id: 'crawl', label: 'Deep Crawl', icon: Globe },
    { id: 'voice', label: 'Voice Analyzer', icon: Phone },
    { id: 'whatsapp', label: 'WhatsApp', icon: MessageSquare },
    { id: 'qr', label: 'QR Scanner', icon: QrCode },
    { id: 'ai', label: 'AI Phishing', icon: Mail },
    { id: 'sms', label: 'SMS Simulator', icon: Radio },
    { id: 'geomap', label: 'Threat Map', icon: Map },
    { id: 'alerts', label: 'Alerts', icon: AlertTriangle },
];

function DashboardContent() {
    const [activePanel, setActivePanel] = useState('feed');
    const [isSidebarOpen, setIsSidebarOpen] = useState(false);
    const { connectionStatus } = useWebSocket();

    const renderPanel = () => {
        switch (activePanel) {
            case 'feed': return <ThreatFeedPanel />;
            case 'crawl': return <DeepCrawlPanel />;
            case 'voice': return <VoiceAnalyzerPanel />;
            case 'whatsapp': return <WhatsAppPanel />;
            case 'qr': return <QRScannerPanel />;
            case 'ai': return <AIPhishingPanel />;
            case 'sms': return <SMSSimulatorPanel />;
            case 'geomap': return <GeoThreatMapPanel />;
            case 'alerts': return <AlertManagementPanel />;
            default: return <ThreatFeedPanel />;
        }
    };

    return (
        <div className="flex flex-col md:flex-row h-screen bg-[#0b1120] overflow-hidden">
            {/* Mobile Header & Hamburger */}
            <div className="md:hidden flex items-center justify-between p-4 border-b border-surface-300 bg-surface-100 z-20 relative shadow-md">
                <div className="flex items-center gap-2">
                    <Shield className="w-6 h-6 text-brand-primary" />
                    <h1 className="text-lg font-bold text-white">PhishGuard</h1>
                </div>
                <button
                    onClick={() => setIsSidebarOpen(!isSidebarOpen)}
                    className="p-2 bg-surface-200 rounded-lg text-slate-300 hover:text-white transition-colors"
                >
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        {isSidebarOpen ? (
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        ) : (
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                        )}
                    </svg>
                </button>
            </div>

            {/* Backdrop for mobile */}
            {isSidebarOpen && (
                <div
                    className="fixed inset-0 bg-black/60 z-30 md:hidden backdrop-blur-sm"
                    onClick={() => setIsSidebarOpen(false)}
                />
            )}

            {/* Sidebar */}
            <aside className={`fixed md:relative top-0 left-0 z-40 w-64 h-full bg-surface-100 border-r border-surface-300 flex flex-col transition-transform duration-300 ease-in-out ${isSidebarOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
                }`}>
                {/* Brand */}
                <div className="hidden md:block p-5 border-b border-surface-300">
                    <div className="flex items-center gap-3">
                        <Shield className="w-8 h-8 text-brand-primary" />
                        <div>
                            <h1 className="text-lg font-bold text-white">PhishGuard</h1>
                            <span className="text-xs text-surface-400 uppercase tracking-wider">OmniGuard</span>
                        </div>
                    </div>
                </div>

                {/* Connection Status */}
                <div className="px-5 py-3 border-b border-surface-300 flex-shrink-0">
                    <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${connectionStatus === 'connected' ? 'bg-threat-safe pulse-dot' : 'bg-threat-phishing'}`} />
                        <span className="text-xs text-surface-400 uppercase tracking-wider">
                            {connectionStatus === 'connected' ? 'LIVE' : 'RECONNECTING'}
                        </span>
                    </div>
                </div>

                {/* Navigation */}
                <nav className="flex-1 py-4 overflow-y-auto custom-scrollbar">
                    {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
                        <button
                            key={id}
                            onClick={() => {
                                setActivePanel(id);
                                setIsSidebarOpen(false);
                            }}
                            className={`w-full flex items-center gap-3 px-5 py-3 text-sm transition-all ${activePanel === id
                                ? 'bg-brand-primary/10 text-brand-primary border-r-2 border-brand-primary font-semibold'
                                : 'text-surface-400 hover:bg-surface-200 hover:text-white'
                                }`}
                        >
                            <Icon className="w-4 h-4" />
                            {label}
                        </button>
                    ))}
                </nav>

                {/* Footer */}
                <div className="p-4 border-t border-surface-300 text-xs text-surface-400 flex-shrink-0">
                    PhishGuard AI v2.0 — Smartathon 2025
                </div>
            </aside>

            {/* Main Content */}
            <main className="flex-1 overflow-y-auto p-4 md:p-6 bg-[#0b1120] relative z-10 custom-scrollbar">
                {renderPanel()}
            </main>
        </div>
    );
}

export default function App() {
    return (
        <WebSocketProvider>
            <DashboardContent />
        </WebSocketProvider>
    );
}
