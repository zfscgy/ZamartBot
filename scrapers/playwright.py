import asyncio
import atexit
from contextlib import suppress
from typing import Optional

from playwright.async_api import async_playwright, Browser, Playwright, Page

_playwright: Optional[Playwright] = None
_browser: Optional[Browser] = None
_cleanup_registered: bool = False


async def _cleanup_async() -> None:
    global _browser, _playwright
    with suppress(Exception):
        if _browser is not None and _browser.is_connected():
            await _browser.close()
    _browser = None
    with suppress(Exception):
        if _playwright is not None:
            await _playwright.stop()
    _playwright = None


def _register_cleanup() -> None:
    global _cleanup_registered
    if _cleanup_registered:
        return

    def _cleanup_wrapper() -> None:
        try:
            asyncio.run(_cleanup_async())
        except RuntimeError:
            loop = asyncio.new_event_loop()
            try:
                loop.run_until_complete(_cleanup_async())
            finally:
                loop.close()

    atexit.register(_cleanup_wrapper)
    _cleanup_registered = True


async def get_browser() -> Browser:
    global _browser, _playwright
    if _browser is not None and _browser.is_connected():
        return _browser

    if _playwright is None:
        _playwright = await async_playwright().start()
        _register_cleanup()

    _browser = await _playwright.chromium.connect_over_cdp("http://localhost:9222")
    if not _browser.contexts:
        raise ValueError("No context found in the current playwright browser")

    current_context = _browser.contexts[0]
    pages = current_context.pages
    if len(pages) < 1:
        raise ValueError("No page found in the current playwright context")
    if not pages[0].url.startswith("https://gmgn.ai/"):
        raise ValueError("First page must be gmgn.ai page")

    return _browser


async def get_gmgn_page() -> Page:
    browser = await get_browser()
    return browser.contexts[0].pages[0]
