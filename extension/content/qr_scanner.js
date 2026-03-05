/**
 * PhishGuard AI OmniGuard — QR Scanner Content Script
 * Context menu handler for right-click QR code scanning.
 */

(function () {
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
        if (message.type === "EXTRACT_QR_IMAGE") {
            extractQRImage(message.srcUrl).then(sendResponse);
            return true;
        }
    });

    async function extractQRImage(srcUrl) {
        try {
            const img = document.querySelector(`img[src="${srcUrl}"]`);
            if (!img) return null;

            const canvas = document.createElement("canvas");
            canvas.width = img.naturalWidth || img.width;
            canvas.height = img.naturalHeight || img.height;
            const ctx = canvas.getContext("2d");
            ctx.drawImage(img, 0, 0);

            return new Promise((resolve) => {
                canvas.toBlob((blob) => {
                    if (blob) {
                        const formData = new FormData();
                        formData.append("file", blob, "qr_scan.png");
                        resolve(formData);
                    } else {
                        resolve(null);
                    }
                }, "image/png");
            });
        } catch (e) {
            console.warn("PhishGuard: QR image extraction failed:", e);
            return null;
        }
    }
})();
