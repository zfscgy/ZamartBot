import json
import os
from typing import Any, Dict, List


from playwright.async_api import Page

from scrapers.playwright import get_gmgn_page

async def get_holder_distribution(
    page_gmgn: Page,
    chain: str,
    token_address: str
) -> List[Dict[str, Any]]:
    if "gmgn.ai" not in page_gmgn.url:
        raise RuntimeError("Not on GMGN page")

    api_url = (
        "https://gmgn.ai/vas/api/v1/token_holders/"
        f"{chain}/{token_address}?from_app=gmgn&limit=100&cost=20"
        "&orderby=amount_percentage&direction=desc"
    )

    try:
        result = await page_gmgn.evaluate(
            """
            async (url) => {
                try {
                    const response = await fetch(url, { credentials: 'include' });
                    const text = await response.text();
                    return {
                        ok: true,
                        status: response.status,
                        redirected: response.redirected,
                        url: response.url,
                        text,
                    };
                } catch (error) {
                    return { ok: false, error: { message: error.message, name: error.name } };
                }
            }
            """,
            api_url,
        )
    except Exception as exc:
        raise RuntimeError(f"Playwright evaluate failed: {exc}") from exc

    if not isinstance(result, dict):
        raise RuntimeError(f"Unexpected fetch result: {result}")

    if not result.get("ok", False):
        error_info = result.get("error", {})
        message = error_info.get("message", "Unknown error")
        name = error_info.get("name", "Error")
        raise RuntimeError(f"Browser fetch failed ({name}): {message}")

    status = result.get("status")
    body = result.get("text", "")
    if status is None:
        raise RuntimeError(f"Unexpected fetch result (missing status): {result}")
    if status >= 400:
        raise RuntimeError(f"GMGN request failed with status {status}: {body[:200]!r}")

    payload = json.loads(body)

    data = payload.get("data", {})
    holders = data.get("list", [])

    parsed_data: List[Dict[str, Any]] = []
    for item in holders:
        address = item.get("address")
        percentage = item.get("amount_percentage")
        name = item.get("name")
        created_at = item.get("created_at")
        if not address or percentage is None:
            continue
        try:
            percentage_value = float(percentage)
        except (TypeError, ValueError):
            continue
        parsed_data.append(
            {
                "address": address.lower(),
                "percentage": percentage_value,
                "name": name,
                "wallet_creation_timestamp": created_at
            }
        )
    return parsed_data


if __name__ == "__main__":
    import asyncio
    from playwright.async_api import async_playwright

    async def _main():
        async with async_playwright() as playwright:
            page = await get_gmgn_page()
            print(await get_holder_distribution("bsc", "0x82ec31d69b3c289e541b50e30681fd1acad24444"))

    asyncio.run(_main())
