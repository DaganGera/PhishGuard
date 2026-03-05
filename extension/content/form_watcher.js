/**
 * PhishGuard AI OmniGuard — Form Watcher Content Script
 * Warns if form action domain differs from page domain.
 */

(function () {
    function checkForms() {
        const forms = document.querySelectorAll("form[action]");
        const pageDomain = window.location.hostname;

        forms.forEach((form) => {
            if (form.dataset.phishguardChecked) return;
            form.dataset.phishguardChecked = "true";

            try {
                const actionUrl = new URL(form.action, window.location.href);
                const actionDomain = actionUrl.hostname;

                if (actionDomain !== pageDomain && actionDomain !== "localhost") {
                    const hasPasswordField = form.querySelector('input[type="password"]');
                    if (hasPasswordField) {
                        // High risk: password field submitting to external domain
                        const warning = document.createElement("div");
                        warning.style.cssText = `
              background: #ef444420;
              border: 2px solid #ef4444;
              border-radius: 8px;
              padding: 10px 14px;
              margin: 8px 0;
              font-family: -apple-system, sans-serif;
              font-size: 13px;
              color: #fca5a5;
            `;
                        warning.innerHTML = `
              ⚠️ <strong>PhishGuard Warning:</strong> This form sends your password to
              <strong>${actionDomain}</strong> which is different from this page (${pageDomain}).
              This may be a credential harvesting attempt.
            `;
                        form.insertBefore(warning, form.firstChild);
                    }
                }
            } catch { }
        });
    }

    if (document.readyState === "complete") {
        checkForms();
    } else {
        window.addEventListener("load", checkForms);
    }

    // Watch for dynamically added forms
    const observer = new MutationObserver(() => checkForms());
    observer.observe(document.body, { childList: true, subtree: true });
})();
