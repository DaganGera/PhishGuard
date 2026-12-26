"""
PhishGuard AI OmniGuard — Crawler Agent
Playwright-based deep web crawler with JS, form, network, and redirect analysis.
"""

import asyncio
import time
from dataclasses import dataclass, field
from typing import Optional

from app.core.logger import get_logger
from app.core.security import is_public_url

logger = get_logger("crawler")


@dataclass
class JSThreats:
    eval_obfuscation: bool = False
    crypto_miner: bool = False
    keylogger_detected: bool = False
    suspicious_scripts: list = field(default_factory=list)


@dataclass
class FormThreats:
    credential_harvesting: bool = False
    suspicious_forms: list = field(default_factory=list)


@dataclass
class NetworkThreats:
    external_domains: list = field(default_factory=list)
    suspicious_xhr: list = field(default_factory=list)
    data_exfil_signals: list = field(default_factory=list)


@dataclass
class RedirectChain:
    hops: list = field(default_factory=list)
    is_suspicious: bool = False
    reason: str = ""


@dataclass
class CrawlResult:
    url: str
    threat_score: float = 0.0
    js_threats: Optional[JSThreats] = None
    form_threats: Optional[FormThreats] = None
    network_threats: Optional[NetworkThreats] = None
    redirect_chain: Optional[RedirectChain] = None
    screenshot_path: Optional[str] = None
    threats_found: list = field(default_factory=list)
    crawl_duration_ms: int = 0


class CrawlerAgent:
    """Playwright-based deep web crawler with multi-layer threat analysis."""

    async def crawl(self, url: str, timeout_s: int = 10) -> CrawlResult:
        """Crawl a URL and analyze for threats."""
        start_time = time.time()
        result = CrawlResult(url=url)

        try:
            result = await asyncio.wait_for(
                self._do_crawl(url, result),
                timeout=timeout_s,
            )
        except asyncio.TimeoutError:
            result.threats_found.append("Crawl timed out — site may be hanging")
            result.threat_score = max(result.threat_score, 30)
        except ImportError:
            logger.warning("Playwright not installed — using static analysis only")
            result = await self._static_analysis(url, result)
        except Exception as e:
            logger.error(f"Crawl failed: {e}")
            result.threats_found.append(f"Crawl error: {str(e)[:100]}")

        elapsed = int((time.time() - start_time) * 1000)
        result.crawl_duration_ms = elapsed
        return result

    async def _do_crawl(self, url: str, result: CrawlResult) -> CrawlResult:
        """Perform full Playwright crawl."""
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"],
            )
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                viewport={"width": 1280, "height": 720},
            )
            page = await context.new_page()

            # Redirects and page scripts must not reach internal services either
            async def block_private(route):
                if await asyncio.to_thread(is_public_url, route.request.url):
                    await route.continue_()
                else:
                    await route.abort()

            await page.route("**/*", block_private)

            # Track network requests
            network_domains = set()
            suspicious_xhr = []

            async def on_request(request):
                try:
                    req_url = request.url
                    from urllib.parse import urlparse
                    domain = urlparse(req_url).hostname or ""
                    network_domains.add(domain)
                    if request.resource_type in ("xhr", "fetch") and domain != urlparse(url).hostname:
                        suspicious_xhr.append(req_url)
                except Exception:
                    pass

            page.on("request", on_request)

            # Track redirects
            redirect_hops = []

            async def on_response(response):
                if response.status in (301, 302, 303, 307, 308):
                    redirect_hops.append({
                        "url": response.url,
                        "status": response.status,
                        "location": response.headers.get("location", ""),
                    })

            page.on("response", on_response)

            # Navigate
            try:
                response = await page.goto(url, wait_until="domcontentloaded", timeout=8000)
            except Exception as e:
                result.threats_found.append(f"Navigation failed: {str(e)[:80]}")
                await browser.close()
                return result

            await page.wait_for_timeout(2000)  # Let JS execute

            # --- JS Analysis ---
            js_threats = await self._analyze_js(page)
            result.js_threats = js_threats

            # --- Form Analysis ---
            form_threats = await self._analyze_forms(page, url)
            result.form_threats = form_threats

            # --- Network Threats ---
            from urllib.parse import urlparse
            page_domain = urlparse(url).hostname or ""
            external = [d for d in network_domains if d and d != page_domain]
            result.network_threats = NetworkThreats(
                external_domains=external[:20],
                suspicious_xhr=suspicious_xhr[:10],
                data_exfil_signals=[],
            )

            # --- Redirect Chain ---
            is_suspicious = len(redirect_hops) > 3
            reason = ""
            for hop in redirect_hops:
                if "https" in (hop.get("url", "")) and "http://" in (hop.get("location", "")):
                    is_suspicious = True
                    reason = "SSL stripping detected"
            if len(redirect_hops) > 3:
                reason = f"Excessive redirects ({len(redirect_hops)} hops)"
            result.redirect_chain = RedirectChain(
                hops=redirect_hops,
                is_suspicious=is_suspicious,
                reason=reason,
            )

            # --- Calculate threat score ---
            score = 0
            if js_threats.eval_obfuscation:
                score += 25
                result.threats_found.append("JavaScript obfuscation detected")
            if js_threats.crypto_miner:
                score += 40
                result.threats_found.append("Crypto miner detected")
            if js_threats.keylogger_detected:
                score += 35
                result.threats_found.append("Keylogger pattern detected")
            if form_threats.credential_harvesting:
                score += 30
                result.threats_found.append("Credential harvesting form detected")
            if len(external) > 10:
                score += 15
                result.threats_found.append(f"Contacts {len(external)} external domains")
            if is_suspicious:
                score += 20
                result.threats_found.append(reason or "Suspicious redirect chain")
            if suspicious_xhr:
                score += 15
                result.threats_found.append(f"{len(suspicious_xhr)} suspicious XHR to external domains")

            result.threat_score = min(score, 100)

            await browser.close()

        return result

    async def _analyze_js(self, page) -> JSThreats:
        """Analyze JavaScript on the page."""
        threats = JSThreats()
        try:
            js_analysis = await page.evaluate("""() => {
                const scripts = document.querySelectorAll('script');
                let hasEval = false, hasCryptoMiner = false, hasKeylogger = false;
                const suspiciousScripts = [];

                for (const script of scripts) {
                    const content = script.textContent || '';
                    if (/eval\s*\(/.test(content) && /atob|unescape|fromCharCode/.test(content)) {
                        hasEval = true;
                        suspiciousScripts.push('Obfuscated eval() detected');
                    }
                    if (/coinhive|cryptonight|CoinImp|wasm.*crypto/i.test(content)) {
                        hasCryptoMiner = true;
                    }
                    if (/addEventListener.*key(down|press|up).*(XMLHttpRequest|fetch)/is.test(content)) {
                        hasKeylogger = true;
                    }
                    if (/document\.write.*<script.*src=/i.test(content)) {
                        suspiciousScripts.push('document.write with external script');
                    }
                }

                return {hasEval, hasCryptoMiner, hasKeylogger, suspiciousScripts};
            }""")
            threats.eval_obfuscation = js_analysis.get("hasEval", False)
            threats.crypto_miner = js_analysis.get("hasCryptoMiner", False)
            threats.keylogger_detected = js_analysis.get("hasKeylogger", False)
            threats.suspicious_scripts = js_analysis.get("suspiciousScripts", [])
        except Exception:
            pass
        return threats

    async def _analyze_forms(self, page, url: str) -> FormThreats:
        """Analyze forms on the page."""
        threats = FormThreats()
        try:
            from urllib.parse import urlparse
            page_domain = urlparse(url).hostname or ""

            form_analysis = await page.evaluate("""(pageDomain) => {
                const forms = document.querySelectorAll('form');
                const results = [];
                for (const form of forms) {
                    const action = form.action || '';
                    let actionDomain = '';
                    try { actionDomain = new URL(action).hostname; } catch {}
                    const hasPassword = !!form.querySelector('input[type="password"]');
                    const hiddenInputs = form.querySelectorAll('input[type="hidden"]').length;
                    results.push({action, actionDomain, hasPassword, hiddenInputs});
                }
                return results;
            }""", page_domain)

            for form in form_analysis:
                if form.get("hasPassword") and form.get("actionDomain") and form["actionDomain"] != page_domain:
                    threats.credential_harvesting = True
                    threats.suspicious_forms.append({
                        "action": form["action"],
                        "action_domain": form["actionDomain"],
                        "has_password": True,
                    })
        except Exception:
            pass
        return threats

    async def _static_analysis(self, url: str, result: CrawlResult) -> CrawlResult:
        """Fallback static analysis when Playwright is unavailable."""
        from urllib.parse import urlparse
        import httpx

        result.js_threats = JSThreats()
        result.form_threats = FormThreats()
        result.network_threats = NetworkThreats()
        result.redirect_chain = RedirectChain()

        try:
            async def refuse_private(request):
                if not await asyncio.to_thread(is_public_url, str(request.url)):
                    raise httpx.RequestError("private address refused", request=request)

            async with httpx.AsyncClient(
                follow_redirects=True, timeout=5,
                event_hooks={"request": [refuse_private]},  # runs for every redirect too
            ) as client:
                resp = await client.get(url)
                html = resp.text.lower()

                # Basic checks
                if "eval(" in html and ("atob" in html or "unescape" in html):
                    result.js_threats.eval_obfuscation = True
                    result.threats_found.append("JavaScript obfuscation detected")

                if any(kw in html for kw in ["coinhive", "cryptonight", "minero"]):
                    result.js_threats.crypto_miner = True
                    result.threats_found.append("Crypto miner signature found")

                if 'type="password"' in html:
                    parsed = urlparse(url)
                    if "action=" in html:
                        result.form_threats.credential_harvesting = True
                        result.threats_found.append("Password form detected")

                # Count redirects
                if len(resp.history) > 3:
                    result.redirect_chain.is_suspicious = True
                    result.redirect_chain.reason = f"{len(resp.history)} redirects"
                    result.threats_found.append(f"Excessive redirects: {len(resp.history)}")

                score = len(result.threats_found) * 20
                result.threat_score = min(score, 100)
        except Exception as e:
            result.threats_found.append(f"Static analysis limited: {str(e)[:80]}")

        return result
