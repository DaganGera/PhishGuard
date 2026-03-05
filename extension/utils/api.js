/**
 * PhishGuard AI OmniGuard — API Client
 * All backend API calls with timeout handling.
 */

async function getApiBaseUrl() {
    try {
        const result = await chrome.storage.sync.get(["apiBaseUrl"]);
        return result.apiBaseUrl || DEFAULT_API_URL;
    } catch {
        return DEFAULT_API_URL;
    }
}

async function apiCall(endpoint, options = {}) {
    const baseUrl = await getApiBaseUrl();
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 8000);

    try {
        const response = await fetch(`${baseUrl}${endpoint}`, {
            ...options,
            signal: controller.signal,
            headers: {
                "Content-Type": "application/json",
                ...options.headers,
            },
        });

        clearTimeout(timeout);

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        clearTimeout(timeout);
        if (error.name === "AbortError") {
            console.warn("PhishGuard: API request timed out");
            return { verdict: "UNKNOWN", score: 0, error: "timeout" };
        }
        console.warn("PhishGuard: API call failed:", error.message);
        return { verdict: "UNKNOWN", score: 0, error: error.message };
    }
}

async function analyzeURL(url) {
    return apiCall(API_ENDPOINTS.ANALYZE_URL, {
        method: "POST",
        body: JSON.stringify({ url }),
    });
}

async function analyzeEmail(data) {
    return apiCall(API_ENDPOINTS.ANALYZE_EMAIL, {
        method: "POST",
        body: JSON.stringify(data),
    });
}

async function analyzeText(text, channel = "extension") {
    return apiCall(API_ENDPOINTS.ANALYZE_TEXT, {
        method: "POST",
        body: JSON.stringify({ text, channel }),
    });
}

async function decodeQR(imageData) {
    const baseUrl = await getApiBaseUrl();
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 8000);

    try {
        const response = await fetch(`${baseUrl}${API_ENDPOINTS.DECODE_QR}`, {
            method: "POST",
            body: imageData,
            signal: controller.signal,
        });

        clearTimeout(timeout);
        return await response.json();
    } catch (error) {
        clearTimeout(timeout);
        return { verdict: "UNKNOWN", error: error.message };
    }
}

async function submitFeedback(detectionId, userVerdict) {
    return apiCall(API_ENDPOINTS.FEEDBACK, {
        method: "POST",
        body: JSON.stringify({
            detection_id: detectionId,
            user_verdict: userVerdict,
        }),
    });
}
