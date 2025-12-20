import asyncio, json, csv, os
from pyppeteer import launch

QUERY = "garage door repair austin tx"
LIMIT  = 50
OUT_CSV = "output/austin_garage_door_raw.csv"

async def main():
    browser = await launch(headless=True, args=['--no-sandbox'])
    page = await browser.newPage()
    await page.goto("https://www.google.com/maps/search/" + QUERY.replace(" ","+"))
    await page.waitForSelector('div[aria-label*="Results"]', timeout=15000)

    places = []
    while len(places) < LIMIT:
        await page.evaluate('document.querySelector("div[aria-label*=Results]").scrollBy(0,500)')
        await asyncio.sleep(2)
        cards = await page.querySelectorAll('div[role="article"]')
        for c in cards:
            try:
                name = await c.evaluate('(el)=>el.querySelector("div.qBF1Pd")?.textContent')
                if not name: continue
                place_id = await c.evaluate('(el)=>el.getAttribute("data-pid")')
                rating = await c.evaluate('(el)=>el.querySelector("span.MW4etd")?.textContent')
                review_count = await c.evaluate('(el)=>el.querySelector("span.UY7F9")?.textContent')
                website = await c.evaluate('(el)=>el.querySelector("a[href^=http]")?.href')
                phone = await c.evaluate('(el)=>el.querySelector("span.UsdlK")?.textContent')
                claimed = bool(await c.querySelector('span.RgAZAc'))
                places.append({"place_id":place_id,"name":name,"rating":rating,"review_count":review_count,"website":website,"phone":phone,"claimed":claimed})
            except Exception as e: pass
        places = list({p["place_id"]:p for p in places}.values())
        print(f"scraped {len(places)} so far...")
    await browser.close()

    with open(OUT_CSV,"w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=places[0].keys())
        writer.writeheader(); writer.writerows(places)
    print("saved ->",OUT_CSV)

if __name__ == "__main__":
    asyncio.run(main())
