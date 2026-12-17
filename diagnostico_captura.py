import asyncio, json
from datetime import datetime, timezone
from pathlib import Path
from playwright.async_api import async_playwright

SITES = {
    "GoldReal": "https://goldreal.net.br/esportes",
    "Betou": "https://betou.fun/sports#/overview",
    "One": "https://one-vv9092.com/pt/betting/match/sport/hull-city-vs-tottenham-hotspur-44039395",
    "Bingo em Casa": "https://www.bingoemcasa19.com/pt-BR/sports",
}

async def main():
    results = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for name, url in SITES.items():
            page = await browser.new_page()
            item = {"site": name, "url": url, "checked_at": datetime.now(timezone.utc).isoformat()}
            try:
                response = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(5000)
                item.update({
                    "status": "loaded",
                    "http_status": response.status if response else None,
                    "final_url": page.url,
                    "title": await page.title(),
                    "text_sample": (await page.locator("body").inner_text(timeout=10000))[:5000],
                })
            except Exception as exc:
                item.update({"status": "error", "error": str(exc)[:1500]})
            results.append(item)
            await page.close()
        await browser.close()
    out = {"generated_at": datetime.now(timezone.utc).isoformat(), "results": results}
    Path("diagnostico_fontes.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
