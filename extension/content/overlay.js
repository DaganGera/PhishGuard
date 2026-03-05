/**
 * PhishGuard AI OmniGuard — Overlay Content Script
 * Renders threat badge overlay on email views.
 */

const PhishGuardOverlay = {
    badgeEl: null,

    showThreatBadge(result) {
        this.removeBadge();

        const color = THREAT_COLORS[result.verdict] || THREAT_COLORS.UNKNOWN;
        const badge = document.createElement("div");
        badge.id = "phishguard-threat-badge";
        badge.style.cssText = `
      position: fixed;
      top: 16px;
      right: 16px;
      z-index: 999999;
      background: linear-gradient(135deg, #0f172a, #1e293b);
      color: white;
      padding: 16px 20px;
      border-radius: 12px;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      box-shadow: 0 12px 40px rgba(0,0,0,0.5);
      border-left: 5px solid ${color};
      max-width: 360px;
      animation: phishguard-slideIn 0.3s ease-out;
    `;

        const signals = result.top_signals
            ? result.top_signals.slice(0, 3).map(s =>
                `<div style="font-size:12px;color:#94a3b8;margin-top:2px;">• ${s}</div>`
            ).join('')
            : '';

        badge.innerHTML = `
      <style>
        @keyframes phishguard-slideIn {
          from { transform: translateX(100%); opacity: 0; }
          to { transform: translateX(0); opacity: 1; }
        }
      </style>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">
            🛡️ PhishGuard OmniGuard
          </div>
          <div style="font-size:18px;font-weight:700;color:${color};">
            ${result.verdict} — ${Math.round(result.score || result.confidence || 0)}%
          </div>
          <div style="font-size:13px;color:#cbd5e1;margin-top:4px;">
            ${result.threat_type || 'Analysis Complete'}
          </div>
        </div>
        <button id="phishguard-dismiss" style="
          background: none; border: none; color: #64748b; font-size: 20px;
          cursor: pointer; padding: 4px 8px; margin-left: 12px;
        ">✕</button>
      </div>
      ${signals ? `<div style="margin-top:8px;border-top:1px solid #334155;padding-top:8px;">${signals}</div>` : ''}
      ${result.ai_generated_probability && result.ai_generated_probability > 0.5 ?
                `<div style="margin-top:8px;padding:6px 10px;background:#7c3aed20;border-radius:6px;font-size:12px;color:#a78bfa;">
          🤖 AI-Generated Content: ${Math.round(result.ai_generated_probability * 100)}%
        </div>` : ''
            }
      <div style="margin-top:10px;display:flex;gap:8px;">
        <button class="phishguard-feedback" data-verdict="correct" style="
          background: #22c55e20; border: 1px solid #22c55e40; color: #22c55e;
          padding: 4px 12px; border-radius: 6px; font-size: 12px; cursor: pointer;
        ">✓ Correct</button>
        <button class="phishguard-feedback" data-verdict="incorrect" style="
          background: #ef444420; border: 1px solid #ef444440; color: #ef4444;
          padding: 4px 12px; border-radius: 6px; font-size: 12px; cursor: pointer;
        ">✗ Wrong</button>
      </div>
    `;

        document.body.appendChild(badge);
        this.badgeEl = badge;

        // Dismiss button
        badge.querySelector("#phishguard-dismiss").addEventListener("click", () => {
            this.removeBadge();
        });

        // Feedback buttons
        badge.querySelectorAll(".phishguard-feedback").forEach(btn => {
            btn.addEventListener("click", async () => {
                const verdict = btn.dataset.verdict;
                try {
                    if (result.detection_id) {
                        await submitFeedback(result.detection_id, verdict);
                    }
                    btn.textContent = "✓ Recorded";
                    btn.style.opacity = "0.5";
                } catch { }
            });
        });

        // Auto-dismiss after 15 seconds
        setTimeout(() => this.removeBadge(), 15000);
    },

    removeBadge() {
        if (this.badgeEl) {
            this.badgeEl.remove();
            this.badgeEl = null;
        }
        const existing = document.getElementById("phishguard-threat-badge");
        if (existing) existing.remove();
    },
};

// Listen for messages from background script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.type === "SHOW_RESULT") {
        PhishGuardOverlay.showThreatBadge(message.result);
    }
    if (message.type === "SHOW_QR_RESULT") {
        PhishGuardOverlay.showThreatBadge({
            ...message.result,
            threat_type: `QR Code: ${message.result.content_type || 'decoded'}`,
        });
    }
    if (message.type === "EXTRACT_QR_IMAGE") {
        // Extract image as blob for QR analysis
        try {
            const img = document.querySelector(`img[src="${message.srcUrl}"]`);
            if (img) {
                const canvas = document.createElement("canvas");
                canvas.width = img.naturalWidth;
                canvas.height = img.naturalHeight;
                canvas.getContext("2d").drawImage(img, 0, 0);
                canvas.toBlob((blob) => {
                    const formData = new FormData();
                    formData.append("file", blob, "qr.png");
                    sendResponse(formData);
                });
                return true;
            }
        } catch { }
        sendResponse(null);
    }
});
