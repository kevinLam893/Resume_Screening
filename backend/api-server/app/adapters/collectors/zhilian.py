from app.adapters.collectors.base import CollectResult
from app.adapters.collectors.generic import GenericUrlCollector
from app.core.config import get_settings


class ZhilianCollector(GenericUrlCollector):
    """智联招聘采集适配器。选择器需按实际页面校准；失败则降级。"""

    source_type = "zhilian"

    async def collect(self, url: str) -> CollectResult:
        settings = get_settings()
        try:
            from playwright.async_api import async_playwright

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=settings.playwright_headless)
                page = await browser.new_page()
                await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                selectors = [".resume-content", ".resume-detail", "main", "body"]
                text = ""
                for sel in selectors:
                    loc = page.locator(sel)
                    if await loc.count() > 0:
                        text = await loc.first.inner_text()
                        if len(text.strip()) > 80:
                            break
                title = await page.title()
                await browser.close()
                if text.strip():
                    return CollectResult(success=True, text=text.strip(), title=title or "Zhilian")
                return CollectResult(
                    success=False,
                    degraded=True,
                    error="zhilian_empty_content",
                    title=title,
                )
        except Exception as exc:
            fallback = await super().collect(url)
            if fallback.success:
                fallback.error = f"zhilian_fallback:{exc}"
                return fallback
            return CollectResult(success=False, degraded=True, error=str(exc))
