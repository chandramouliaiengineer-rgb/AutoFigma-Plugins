import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup


async def scrape_figma_plugins(category: str, limit: int = 5) -> list:
    url = f"https://www.figma.com/community/plugins?tab=plugins&search={category.replace(' ', '+')}"
    plugins = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

        try:
            await page.goto(url, timeout=30000, wait_until="networkidle")
            await page.wait_for_timeout(3000)
            html = await page.content()
            soup = BeautifulSoup(html, "html.parser")

            items = soup.find_all("a", {"data-testid": "community-item-link"}, limit=limit)

            if not items:
                items = soup.find_all("a", href=lambda h: h and "/community/plugin/" in h, limit=limit)

            for item in items:
                name = item.get_text(strip=True)[:60]
                href = item.get("href", "")
                if name:
                    plugins.append({
                        "name": name,
                        "url": f"https://www.figma.com{href}" if href.startswith("/") else href,
                    })

        except Exception as e:
            print(f"Scrape error: {e}")

        await browser.close()

    return plugins


def scrape_competitors(category: str, limit: int = 5) -> list:
    return asyncio.run(scrape_figma_plugins(category, limit))
