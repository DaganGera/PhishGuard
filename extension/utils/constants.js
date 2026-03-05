/**
 * PhishGuard AI OmniGuard — Constants
 * Shared constants for the Chrome extension.
 */

const THREAT_COLORS = {
    PHISHING: "#ef4444",
    SUSPICIOUS: "#f97316",
    SAFE: "#22c55e",
    UNKNOWN: "#94a3b8",
};

const RISK_THRESHOLDS = {
    HIGH: 70,
    MEDIUM: 40,
    LOW: 20,
};

const CHANNEL_ICONS = {
    url: "🔗",
    email: "📧",
    web: "🌐",
    whatsapp: "💬",
    voice: "📞",
    qr: "📱",
    sms: "📱",
};

const API_ENDPOINTS = {
    ANALYZE_URL: "/api/v1/analyze/url",
    ANALYZE_EMAIL: "/api/v1/analyze/email",
    ANALYZE_TEXT: "/api/v1/analyze/text",
    DECODE_QR: "/api/v1/qr/decode",
    CRAWL_SITE: "/api/v1/crawl/site",
    FEEDBACK: "/api/v1/feedback",
    HEALTH: "/api/v1/health",
    DASHBOARD_STATS: "/api/v1/dashboard/stats",
};

const DEFAULT_API_URL = "http://localhost:8000";
const CACHE_TTL_MS = 30 * 60 * 1000; // 30 minutes
