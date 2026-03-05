/**
 * PhishGuard AI OmniGuard — Link Scanner Content Script
 * Scans all <a href> tags, adds risk indicators on hover.
 */

(function () {
    const scannedUrls = new Set();
    const MAX_URLS_PER_PAGE = 20;

    function getUniqueExternalDomains() {
        const links = document.querySelectorAll("a[href]");
        const domains = new Map();

        for (const link of links) {
            try {
                const url = new URL(link.href);
                if (url.protocol === "http:" || url.protocol === "https:") {
                    if (url.hostname !== window.location.hostname) {
                        if (!domains.has(url.hostname)) {
                            domains.set(url.hostname, link.href);
                        }
                    }
                }
            } catch { }
        }

        return domains;
    }

    async function scanLinks() {
        const domains = getUniqueExternalDomains();
        let count = 0;

        for (const [hostname, url] of domains) {
            if (count >= MAX_URLS_PER_PAGE) break;
            if (scannedUrls.has(url)) continue;
            scannedUrls.add(url);

            try {
                const result = await chrome.runtime.sendMessage({
                    type: "ANALYZE_URL",
                    url,
                });

                if (result && result.verdict) {
                    markLinks(url, hostname, result);
                    count++;
                }
            } catch { }
        }
    }

    function markLinks(url, hostname, result) {
        const links = document.querySelectorAll(`a[href*="${hostname}"]`);
        const color = THREAT_COLORS[result.verdict] || THREAT_COLORS.UNKNOWN;

        for (const link of links) {
            if (link.dataset.phishguardScanned) continue;
            link.dataset.phishguardScanned = "true";

            // Add colored dot indicator
            const dot = document.createElement("span");
            dot.style.cssText = `
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: ${color};
        margin-left: 4px;
        vertical-align: middle;
        cursor: help;
      `;
            dot.title = `PhishGuard: ${result.verdict} (${Math.round(result.score || 0)}%)`;
            link.appendChild(dot);

            // Tooltip on hover
            link.addEventListener("mouseenter", () => {
                showTooltip(link, result);
            });
            link.addEventListener("mouseleave", hideTooltip);
        }
    }

    let tooltipEl = null;

    function showTooltip(anchor, result) {
        hideTooltip();
        const color = THREAT_COLORS[result.verdict] || THREAT_COLORS.UNKNOWN;

        tooltipEl = document.createElement("div");
        tooltipEl.id = "phishguard-tooltip";
        tooltipEl.style.cssText = `
      position: fixed;
      z-index: 999999;
      background: #1e293b;
      color: white;
      padding: 10px 14px;
      border-radius: 8px;
      font-size: 13px;
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
      box-shadow: 0 8px 25px rgba(0,0,0,0.4);
      border-left: 4px solid ${color};
      max-width: 300px;
      pointer-events: none;
    `;

        tooltipEl.innerHTML = `
      <div style="font-weight:700;color:${color};margin-bottom:4px;">
        ${result.verdict} — ${Math.round(result.score || 0)}%
      </div>
      <div style="color:#94a3b8;font-size:12px;">
        ${result.threat_type || "URL Analysis"}
      </div>
      ${result.top_signals && result.top_signals.length > 0
                ? `<div style="margin-top:6px;font-size:11px;color:#cbd5e1;">
              ${result.top_signals.slice(0, 2).join(" · ")}
            </div>`
                : ""
            }
    `;

        document.body.appendChild(tooltipEl);

        const rect = anchor.getBoundingClientRect();
        tooltipEl.style.left = `${rect.left}px`;
        tooltipEl.style.top = `${rect.bottom + 8}px`;
    }

    function hideTooltip() {
        if (tooltipEl) {
            tooltipEl.remove();
            tooltipEl = null;
        }
    }

    // Scan on load
    if (document.readyState === "complete") {
        scanLinks();
    } else {
        window.addEventListener("load", scanLinks);
    }

    // MutationObserver for dynamic content
    const observer = new MutationObserver((mutations) => {
        let hasNewLinks = false;
        for (const mutation of mutations) {
            if (mutation.addedNodes.length > 0) {
                for (const node of mutation.addedNodes) {
                    if (node.nodeType === 1 && (node.tagName === "A" || node.querySelector?.("a"))) {
                        hasNewLinks = true;
                        break;
                    }
                }
            }
            if (hasNewLinks) break;
        }
        if (hasNewLinks) {
            setTimeout(scanLinks, 1000);
        }
    });

    observer.observe(document.body, { childList: true, subtree: true });
})();
