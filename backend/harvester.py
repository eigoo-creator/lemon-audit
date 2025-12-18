import asyncio, csv, os
from playwright.async_api import async_playwright

QUERY = "garage door repair austin tx"
LIMIT = 10          # drop to 10 for fastest test
OUT_CSV = "output/austin_garage_door_raw.csv"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://www.google.com/maps/search/" + QUERY.replace(" ", "+"))
        await page.wait_for_selector('div[aria-label*="Results"]', timeout=15000)

        places = []
        prior_count = 0
        stall = 0
        while len(places) < LIMIT and stall < 5:
            await page.evaluate('document.querySelector("div[aria-label*=Results]").scrollBy(0,500)')
            await asyncio.sleep(2)
            cards = await page.query_selector_all('div[role="article"]')
            for c in cards:
                try:
                    name = await c.query_selector('div.qBF1Pd')
                    name = await name.inner_text() if name else None
                    if not name: continue
                    place_id = await c.get_attribute("data-pid")
                    rating = await c.query_selector('span.MW4etd')
                    rating = await rating.inner_text() if rating else None
                    review_count = await c.query_selector('span.UY7F9')
                    review_count = await review_count.inner_text() if review_count else None
                    website = await c.query_selector('a[href^="http"]')
                    website = await website.get_attribute("href") if website else None
                    phone = await c.query_selector('span.UsdlK')
                    phone = await phone.inner_text() if phone else None
                    claimed = bool(await c.query_selector('span.RgAZAc'))
                    places.append({"place_id":place_id,"name":name,"rating":rating,"review_count":review_count,"website":website,"phone":phone,"claimed":claimed})
                except Exception: pass
            places = list({p["place_id"]:p for p in places}.values())
            print(f"scraped {len(places)} so far...")
            if len(places) == prior_count:
                stall += 1
            else:
                stall = 0
                prior_count = len(places)
            if len(places) >= LIMIT: break
        await browser.close()

    with open(OUT_CSV,"w",newline="",encoding="utf-8") as f:
        if places:
            writer = csv.DictWriter(f,fieldnames=places[0].keys())
            writer.writeheader(); writer.writerows(places)
            print("saved ->",OUT_CSV)
        else:
            print("no data saved")

if __name__ == "__main__":
    asyncio.run(main())
