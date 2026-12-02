import httpx

from app.adapters.collectors.base import BaseCollector, CollectResult
from app.core.config import get_settings


class GenericUrlCollector(BaseCollector):
    source_type = "generic"

    async def collect(self, url: str) -> CollectResult:
        settings = get_settings()
        try:
            # Prefer Playwright for JS pages; fall back to httpx
            try:
                from playwright.async_api import async_playwright

                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=settings.playwright_headless)
                    page = await browser.new_page()
                    await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    text = await page.inner_text("body")
                    title = await page.title()
                    await browser.close()
                    if text.strip():
                        return CollectResult(success=True, text=text.strip(), title=title)
            except Exception as pw_exc:
                async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
                    resp = await client.get(url)
                    resp.raise_for_status()
                    text = resp.text
                    if text.strip():
                        return CollectResult(
                            success=True,
                            text=text[:50000],
                            title=url,
                            error=f"playwright_fallback:{pw_exc}",
                        )
                raise pw_exc
        except Exception as exc:
            return CollectResult(
                success=False,
                degraded=True,
                error=str(exc),
                text="",
                title=url,
            )
