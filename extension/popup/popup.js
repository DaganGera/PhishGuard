/**
 * PhishGuard AI OmniGuard — Popup Script
 * Shows current page risk, scan history, and controls.
 */

document.addEventListener("DOMContentLoaded", async () => {
    const statusDot = document.getElementById("statusDot");
    const scoreCircle = document.getElementById("scoreCircle");
    const scoreText = document.getElementById("scoreText");
    const verdictText = document.getElementById("verdictText");
    const pageUrl = document.getElementById("pageUrl");
    const historyList = document.getElementById("historyList");
    const deepScanBtn = document.getElementById("deepScanBtn");
    const openDashboard = document.getElementById("openDashboard");

    // Check backend status
    try {
        const health = await apiCall(API_ENDPOINTS.HEALTH);
        if (health && health.status) {
            statusDot.classList.add("online");
            statusDot.title = "Backend connected";
        } else {
            statusDot.classList.add("offline");
            statusDot.title = "Backend offline";
        }
    } catch {
        statusDot.classList.add("offline");
    }

    // Analyze current tab
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        if (tab && tab.url) {
            pageUrl.textContent = new URL(tab.url).hostname;

            const result = await chrome.runtime.sendMessage({
                type: "ANALYZE_URL",
                url: tab.url,
            });

            if (result) {
                updateScoreRing(result);
            }
        }
    } catch {
        scoreText.textContent = "—";
        verdictText.textContent = "Unable to analyze";
    }

    // Load scan history
    try {
        const history = await StorageManager.getDetectionHistory();
        renderHistory(history.slice(0, 10));
    } catch { }

    // Deep scan button
    deepScanBtn.addEventListener("click", async () => {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        if (tab && tab.url) {
            deepScanBtn.textContent = "🔄 Scanning...";
            deepScanBtn.disabled = true;

            try {
                const result = await chrome.runtime.sendMessage({
                    type: "CRAWL_SITE",
                    url: tab.url,
                });
                deepScanBtn.textContent = "✅ Scan Complete";
                setTimeout(() => {
                    deepScanBtn.textContent = "🔍 Deep Scan This Site";
                    deepScanBtn.disabled = false;
                }, 3000);
            } catch {
                deepScanBtn.textContent = "❌ Scan Failed";
                deepScanBtn.disabled = false;
            }
        }
    });

    // Open dashboard
    openDashboard.addEventListener("click", (e) => {
        e.preventDefault();
        chrome.tabs.create({ url: "http://localhost:5173" });
    });

    // Settings (placeholder)
    document.getElementById("openSettings").addEventListener("click", (e) => {
        e.preventDefault();
        // Future: open settings page
    });

    function updateScoreRing(result) {
        const score = Math.round(result.score || 0);
        const color = THREAT_COLORS[result.verdict] || THREAT_COLORS.UNKNOWN;
        const circumference = 2 * Math.PI * 36;
        const offset = circumference - (score / 100) * circumference;

        scoreCircle.style.stroke = color;
        scoreCircle.style.strokeDashoffset = offset;
        scoreText.textContent = `${score}%`;
        scoreText.style.color = color;
        verdictText.textContent = result.verdict || "UNKNOWN";
        verdictText.style.color = color;
    }

    function renderHistory(items) {
        if (!items.length) return;

        historyList.innerHTML = items.map((item) => {
            const color = THREAT_COLORS[item.verdict] || THREAT_COLORS.UNKNOWN;
            const timeAgo = getTimeAgo(item.timestamp);
            const urlPreview = item.url
                ? new URL(item.url).hostname
                : item.input_preview || "—";

            return `
        <div class="history-item">
          <div class="history-dot" style="background:${color}"></div>
          <div class="history-url" title="${item.url || ''}">${urlPreview}</div>
          <div class="history-time">${timeAgo}</div>
        </div>
      `;
        }).join("");
    }

    function getTimeAgo(timestamp) {
        const seconds = Math.floor((Date.now() - timestamp) / 1000);
        if (seconds < 60) return `${seconds}s`;
        if (seconds < 3600) return `${Math.floor(seconds / 60)}m`;
        if (seconds < 86400) return `${Math.floor(seconds / 3600)}h`;
        return `${Math.floor(seconds / 86400)}d`;
    }
});
