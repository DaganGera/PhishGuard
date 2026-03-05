export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
export const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';

export const ENDPOINTS = {
    HEALTH: '/api/v1/health',
    ANALYZE_URL: '/api/v1/analyze/url',
    ANALYZE_EMAIL: '/api/v1/analyze/email',
    ANALYZE_TEXT: '/api/v1/analyze/text',
    DECODE_QR: '/api/v1/qr/decode',
    CRAWL_SITE: '/api/v1/crawl/site',
    VOICE_ANALYZE: '/api/v1/voice/analyze',
    FEEDBACK: '/api/v1/feedback',
    DASHBOARD_STATS: '/api/v1/dashboard/stats',
    DASHBOARD_DETECTIONS: '/api/v1/dashboard/detections',
    WS_FEED: '/api/v1/ws/feed',
};
