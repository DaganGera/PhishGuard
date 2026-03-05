/**
 * PhishGuard AI OmniGuard — Storage Wrapper
 * chrome.storage wrapper for detection history and preferences.
 */

const StorageManager = {
    async get(key) {
        try {
            const result = await chrome.storage.local.get([key]);
            return result[key] || null;
        } catch {
            return null;
        }
    },

    async set(key, value) {
        try {
            await chrome.storage.local.set({ [key]: value });
        } catch (e) {
            console.warn("PhishGuard: Storage set failed:", e);
        }
    },

    async getDetectionHistory() {
        const history = await this.get("detectionHistory");
        return history || [];
    },

    async addDetection(detection) {
        const history = await this.getDetectionHistory();
        history.unshift({
            ...detection,
            timestamp: Date.now(),
        });
        // Keep last 100
        await this.set("detectionHistory", history.slice(0, 100));
    },

    async getCachedResult(url) {
        const cache = await this.get("urlCache") || {};
        const entry = cache[url];
        if (entry && Date.now() - entry.timestamp < CACHE_TTL_MS) {
            return entry.result;
        }
        return null;
    },

    async setCachedResult(url, result) {
        const cache = await this.get("urlCache") || {};
        cache[url] = { result, timestamp: Date.now() };

        // Keep cache at max 200 entries
        const keys = Object.keys(cache);
        if (keys.length > 200) {
            const sorted = keys.sort((a, b) => cache[a].timestamp - cache[b].timestamp);
            sorted.slice(0, keys.length - 200).forEach((k) => delete cache[k]);
        }

        await this.set("urlCache", cache);
    },
};
