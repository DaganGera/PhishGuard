import { useState, useEffect, useRef } from 'react';
import { Globe, AlertTriangle, CheckCircle, Shield, ZoomIn, ZoomOut } from 'lucide-react';

/**
 * GeoThreatMap Panel
 * Displays threat detections on an interactive world map using Leaflet.
 * Uses simulated geo data for demo when real IP geolocation isn't available.
 */

const DEMO_LOCATIONS = [
    { lat: 28.6139, lng: 77.2090, city: "New Delhi", country: "India" },
    { lat: 19.0760, lng: 72.8777, city: "Mumbai", country: "India" },
    { lat: 40.7128, lng: -74.0060, city: "New York", country: "USA" },
    { lat: 51.5074, lng: -0.1278, city: "London", country: "UK" },
    { lat: 35.6762, lng: 139.6503, city: "Tokyo", country: "Japan" },
    { lat: -23.5505, lng: -46.6333, city: "São Paulo", country: "Brazil" },
    { lat: 1.3521, lng: 103.8198, city: "Singapore", country: "Singapore" },
    { lat: 55.7558, lng: 37.6173, city: "Moscow", country: "Russia" },
    { lat: 39.9042, lng: 116.4074, city: "Beijing", country: "China" },
    { lat: -33.8688, lng: 151.2093, city: "Sydney", country: "Australia" },
    { lat: 48.8566, lng: 2.3522, city: "Paris", country: "France" },
    { lat: 52.5200, lng: 13.4050, city: "Berlin", country: "Germany" },
    { lat: 37.5665, lng: 126.9780, city: "Seoul", country: "South Korea" },
    { lat: 25.2048, lng: 55.2708, city: "Dubai", country: "UAE" },
    { lat: -1.2921, lng: 36.8219, city: "Nairobi", country: "Kenya" },
];

const VERDICTS = ['PHISHING', 'SUSPICIOUS', 'SAFE'];
const CHANNELS = ['email', 'url', 'sms', 'whatsapp', 'qr', 'voice'];

function generateDemoThreats(count = 20) {
    const threats = [];
    for (let i = 0; i < count; i++) {
        const loc = DEMO_LOCATIONS[Math.floor(Math.random() * DEMO_LOCATIONS.length)];
        const verdict = VERDICTS[Math.floor(Math.random() * 3)];
        threats.push({
            id: i + 1,
            lat: loc.lat + (Math.random() - 0.5) * 2,
            lng: loc.lng + (Math.random() - 0.5) * 2,
            city: loc.city,
            country: loc.country,
            verdict,
            channel: CHANNELS[Math.floor(Math.random() * CHANNELS.length)],
            score: verdict === 'PHISHING' ? 70 + Math.floor(Math.random() * 30) :
                verdict === 'SUSPICIOUS' ? 40 + Math.floor(Math.random() * 30) :
                    Math.floor(Math.random() * 30),
            timestamp: new Date(Date.now() - Math.random() * 86400000).toISOString(),
        });
    }
    return threats;
}

export default function GeoThreatMapPanel() {
    const [threats, setThreats] = useState([]);
    const [selectedThreat, setSelectedThreat] = useState(null);
    const [mapReady, setMapReady] = useState(false);
    const [MapComponents, setMapComponents] = useState(null);
    const mapRef = useRef(null);

    // Load Leaflet dynamically
    useEffect(() => {
        const loadLeaflet = async () => {
            try {
                const L = await import('leaflet');
                const RL = await import('react-leaflet');
                setMapComponents({ L, ...RL });
                setMapReady(true);
            } catch (e) {
                console.error('Failed to load Leaflet:', e);
            }
        };
        loadLeaflet();
        setThreats(generateDemoThreats(25));
    }, []);

    // Add new threats periodically
    useEffect(() => {
        const interval = setInterval(() => {
            const newThreat = generateDemoThreats(1)[0];
            newThreat.id = Date.now();
            setThreats(prev => [newThreat, ...prev].slice(0, 50));
        }, 12000);
        return () => clearInterval(interval);
    }, []);

    const getColor = (verdict) => {
        switch (verdict) {
            case 'PHISHING': return '#ef4444';
            case 'SUSPICIOUS': return '#f97316';
            default: return '#22c55e';
        }
    };

    const stats = {
        total: threats.length,
        countries: [...new Set(threats.map(t => t.country))].length,
        phishing: threats.filter(t => t.verdict === 'PHISHING').length,
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                    <Globe className="w-7 h-7 text-cyan-400" />
                    Geographic Threat Map
                </h2>
                <p className="text-slate-400 mt-1">Real-time threat origins across the globe</p>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-4">
                <div className="bg-surface-200 border border-slate-700 rounded-xl p-4">
                    <p className="text-slate-400 text-sm">Total Detections</p>
                    <p className="text-3xl font-bold text-cyan-400">{stats.total}</p>
                </div>
                <div className="bg-surface-200 border border-slate-700 rounded-xl p-4">
                    <p className="text-slate-400 text-sm">Countries</p>
                    <p className="text-3xl font-bold text-purple-400">{stats.countries}</p>
                </div>
                <div className="bg-surface-200 border border-slate-700 rounded-xl p-4">
                    <p className="text-slate-400 text-sm">Active Threats</p>
                    <p className="text-3xl font-bold text-red-400">{stats.phishing}</p>
                </div>
            </div>

            {/* Map */}
            <div className="bg-surface-200 border border-slate-700 rounded-xl overflow-hidden" style={{ height: '500px' }}>
                {mapReady && MapComponents ? (
                    <MapComponents.MapContainer
                        center={[20, 0]}
                        zoom={2}
                        style={{ height: '100%', width: '100%' }}
                        ref={mapRef}
                        zoomControl={false}
                    >
                        <MapComponents.TileLayer
                            attribution='&copy; <a href="https://carto.com">CARTO</a>'
                            url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                        />
                        <MapComponents.ZoomControl position="bottomright" />
                        {threats.map((threat) => (
                            <MapComponents.CircleMarker
                                key={threat.id}
                                center={[threat.lat, threat.lng]}
                                radius={threat.verdict === 'PHISHING' ? 8 : 5}
                                pathOptions={{
                                    color: getColor(threat.verdict),
                                    fillColor: getColor(threat.verdict),
                                    fillOpacity: 0.6,
                                    weight: 2,
                                }}
                                eventHandlers={{
                                    click: () => setSelectedThreat(threat),
                                }}
                            >
                                <MapComponents.Popup>
                                    <div className="text-sm">
                                        <strong>{threat.city}, {threat.country}</strong><br />
                                        Verdict: {threat.verdict} ({threat.score}%)<br />
                                        Channel: {threat.channel}<br />
                                        {new Date(threat.timestamp).toLocaleTimeString()}
                                    </div>
                                </MapComponents.Popup>
                            </MapComponents.CircleMarker>
                        ))}
                    </MapComponents.MapContainer>
                ) : (
                    <div className="flex items-center justify-center h-full text-slate-500">
                        <div className="text-center">
                            <Globe className="w-12 h-12 mx-auto mb-3 animate-spin opacity-30" />
                            <p>Loading map...</p>
                        </div>
                    </div>
                )}
            </div>

            {/* Recent Threats Table */}
            <div className="bg-surface-200 border border-slate-700 rounded-xl overflow-hidden">
                <div className="p-4 border-b border-slate-700">
                    <h3 className="text-white font-semibold">Recent Detections</h3>
                </div>
                <div className="divide-y divide-slate-700 max-h-[300px] overflow-y-auto custom-scrollbar">
                    {threats.slice(0, 10).map((threat) => (
                        <div key={threat.id} className="px-4 py-3 flex items-center justify-between hover:bg-surface-300 transition-colors">
                            <div className="flex items-center gap-3">
                                {threat.verdict === 'PHISHING' ? (
                                    <AlertTriangle className="w-4 h-4 text-red-400" />
                                ) : threat.verdict === 'SUSPICIOUS' ? (
                                    <AlertTriangle className="w-4 h-4 text-orange-400" />
                                ) : (
                                    <CheckCircle className="w-4 h-4 text-green-400" />
                                )}
                                <span className="text-slate-300 text-sm">{threat.city}, {threat.country}</span>
                                <span className="text-xs bg-slate-700 text-slate-400 px-2 py-0.5 rounded">{threat.channel}</span>
                            </div>
                            <div className="flex items-center gap-3">
                                <span className={`text-sm font-medium ${threat.verdict === 'PHISHING' ? 'text-red-400' :
                                        threat.verdict === 'SUSPICIOUS' ? 'text-orange-400' :
                                            'text-green-400'
                                    }`}>
                                    {threat.score}%
                                </span>
                                <span className="text-slate-500 text-xs">
                                    {new Date(threat.timestamp).toLocaleTimeString()}
                                </span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
