from app.adapters.collectors.base import CollectResult
from app.adapters.collectors.generic import GenericUrlCollector
from app.core.config import get_settings


class BossCollector(GenericUrlCollector):
    """Boss 直聘采集适配器。选择器需按实际页面校准；失败则降级。"""

    source_type = "boss"

    async def collect(self, url: str) -> CollectResult:
        settings = get_settings()
        try:
            from playwright.async_api import async_playwright

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=settings.playwright_headless)
                page = await browser.new_page()
                await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                # 常见候选人详情区域；站点改版后需更新
                selectors = [".resume-detail", ".geek-detail", "main", "body"]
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
                    return CollectResult(success=True, text=text.strip(), title=title or "Boss")
                return CollectResult(
                    success=False,
                    degraded=True,
                    error="boss_empty_content",
                    title=title,
                )
        except Exception as exc:
            # 降级到通用采集
            fallback = await super().collect(url)
            if fallback.success:
                fallback.error = f"boss_fallback:{exc}"
                return fallback
            return CollectResult(success=False, degraded=True, error=str(exc))
