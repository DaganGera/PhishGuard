/**
 * PhishGuard AI OmniGuard — Background Service Worker
 * Handles API calls, caching, and message routing from content scripts.
 */

// Import shared utilities into service worker context
importScripts('utils/constants.js', 'utils/api.js', 'utils/storage.js');

// Top 20 phishing heuristic patterns for offline mode
const PHISHING_PATTERNS = [
    /paypa[l1]/i, /amaz[o0]n/i, /micr[o0]s[o0]ft/i, /app[l1]e/i,
    /goog[l1]e/i, /faceb[o0][o0]k/i, /netf[l1]ix/i, /chasebank/i,
    /verify.*account/i, /suspended.*account/i, /login.*secure/i,
    /\.tk\//i, /\.ml\//i, /\.ga\//i, /\.cf\//i,
    /\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}/i,
    /click.*here.*verify/i, /urgent.*action/i,
    /confirm.*identity/i, /update.*billing/i,
];

function offlineHeuristicCheck(url) {
    let score = 0;
    for (const pattern of PHISHING_PATTERNS) {
        if (pattern.test(url)) score += 15;
    }
    score = Math.min(score, 100);
    return {
        score,
        verdict: score >= 70 ? "PHISHING" : score >= 40 ? "SUSPICIOUS" : "SAFE",
        threat_type: "Offline Heuristic",
        top_signals: ["Analyzed in offline mode — backend unavailable"],
        offline_mode: true,
    };
}

// Message handler
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    handleMessage(message, sender).then(sendResponse);
    return true; // Keep channel open for async response
});

async function handleMessage(message, sender) {
    const { type } = message;

    switch (type) {
        case "ANALYZE_URL":
            return handleAnalyzeURL(message.url);
        case "ANALYZE_EMAIL":
            return handleAnalyzeEmail(message.data);
        case "ANALYZE_QR":
            return handleAnalyzeQR(message.imageData);
        case "CRAWL_SITE":
            return handleCrawlSite(message.url);
        case "GET_HISTORY":
            return StorageManager.getDetectionHistory();
        default:
            return { error: "Unknown message type" };
    }
}

async function handleAnalyzeURL(url) {
    // Check cache first
    const cached = await StorageManager.getCachedResult(url);
    if (cached) return cached;

    try {
        const result = await analyzeURL(url);

        if (result.error) {
            // Fallback to offline heuristic
            const fallback = offlineHeuristicCheck(url);
            await StorageManager.setCachedResult(url, fallback);
            await StorageManager.addDetection({ url, ...fallback });
            return fallback;
        }

        await StorageManager.setCachedResult(url, result);
        await StorageManager.addDetection({ url, ...result });
        return result;
    } catch (e) {
        const fallback = offlineHeuristicCheck(url);
        await StorageManager.setCachedResult(url, fallback);
        return fallback;
    }
}

async function handleAnalyzeEmail(data) {
    try {
        const result = await analyzeEmail(data);
        await StorageManager.addDetection({ type: "email", ...result });
        return result;
    } catch (e) {
        return { verdict: "UNKNOWN", score: 0, error: e.message };
    }
}

async function handleAnalyzeQR(imageData) {
    try {
        return await decodeQR(imageData);
    } catch (e) {
        return { verdict: "UNKNOWN", error: e.message };
    }
}

async function handleCrawlSite(url) {
    try {
        const baseUrl = await getApiBaseUrl();
        const response = await fetch(`${baseUrl}${API_ENDPOINTS.CRAWL_SITE}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url }),
        });
        return await response.json();
    } catch (e) {
        return { error: e.message };
    }
}

// Context menu for QR scanning
chrome.runtime.onInstalled.addListener(() => {
    chrome.contextMenus.create({
        id: "phishguard-scan-qr",
        title: "Scan QR with PhishGuard",
        contexts: ["image"],
    });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
    if (info.menuItemId === "phishguard-scan-qr" && info.srcUrl) {
        try {
            // Send message to content script to extract image
            const result = await chrome.tabs.sendMessage(tab.id, {
                type: "EXTRACT_QR_IMAGE",
                srcUrl: info.srcUrl,
            });

            if (result) {
                const qrResult = await handleAnalyzeQR(result);
                // Show result to user
                chrome.tabs.sendMessage(tab.id, {
                    type: "SHOW_QR_RESULT",
                    result: qrResult,
                });
            }
        } catch (e) {
            console.error("PhishGuard: QR scan failed:", e);
        }
    }
});
