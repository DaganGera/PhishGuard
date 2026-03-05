/**
 * PhishGuard AI OmniGuard — Gmail Content Script
 * Extracts email data from Gmail DOM and sends for analysis.
 */

(function () {
    let lastAnalyzedHash = "";

    function extractEmailData() {
        try {
            // Gmail selectors
            const subjectEl = document.querySelector(".hP");
            const bodyEl = document.querySelector(".a3s.aiL") || document.querySelector(".a3s");
            const senderEl = document.querySelector(".gD");

            if (!subjectEl || !bodyEl) return null;

            const subject = subjectEl?.textContent?.trim() || "";
            const body = bodyEl?.textContent?.trim() || "";
            const sender = senderEl?.getAttribute("email") || senderEl?.textContent?.trim() || "";

            if (!subject && !body) return null;

            // Simple hash to avoid re-analyzing same email
            const hash = btoa(subject + body.slice(0, 200)).slice(0, 32);
            if (hash === lastAnalyzedHash) return null;
            lastAnalyzedHash = hash;

            return { subject, body: body.slice(0, 10000), sender_email: sender };
        } catch {
            return null;
        }
    }

    async function analyzeCurrentEmail() {
        const emailData = extractEmailData();
        if (!emailData) return;

        try {
            const result = await chrome.runtime.sendMessage({
                type: "ANALYZE_EMAIL",
                data: emailData,
            });

            if (result && result.verdict && result.verdict !== "SAFE") {
                PhishGuardOverlay.showThreatBadge(result);
            }
        } catch (e) {
            console.log("PhishGuard: Gmail analysis skipped:", e.message);
        }
    }

    // Watch for email open events
    const observer = new MutationObserver((mutations) => {
        for (const mutation of mutations) {
            if (mutation.addedNodes.length > 0) {
                // Check if an email view was opened
                const emailBody = document.querySelector(".a3s");
                if (emailBody && !emailBody.dataset.phishguardScanned) {
                    emailBody.dataset.phishguardScanned = "true";
                    setTimeout(analyzeCurrentEmail, 500);
                }
            }
        }
    });

    // Start observing after Gmail loads
    function startObserving() {
        const target = document.querySelector("[role='main']") || document.body;
        observer.observe(target, { childList: true, subtree: true });
    }

    if (document.readyState === "complete") {
        startObserving();
    } else {
        window.addEventListener("load", startObserving);
    }
})();
