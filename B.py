import asyncio
import pandas as pd
from playwright.async_api import async_playwright

async def scrape_powerball():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://www.lotteryleaf.com/australia-powerball/2024", timeout=60000)
        print("✅ Page loaded.")

        # Scroll to bottom to load dynamic content
        previous_height = None
        for _ in range(10):  # max 10 scroll attempts
            current_height = await page.evaluate("document.body.scrollHeight")
            if previous_height == current_height:
                break
            previous_height = current_height
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(2)  # let content load

        # Wait for draw cards to be present
        try:
            await page.wait_for_selector("div.c-lottery-card.power-ball", timeout=15000)
        except Exception as e:
            print("⚠️ Timeout waiting for draw cards.")

        # Save full HTML for verification
        html = await page.content()
        with open("page_source.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("📝 Saved page HTML to page_source.html")

        results = []

        draw_cards = await page.query_selector_all("div.c-lottery-card.power-ball")
        print(f"🔍 Found {len(draw_cards)} draw entries.")

        for card in draw_cards:
            try:
                date_el = await card.query_selector("p")
                draw_date = await date_el.inner_text() if date_el else "Unknown"

                number_tags = await card.query_selector_all("div.c-lottery-numbers div.number")
                numbers = [await tag.inner_text() for tag in number_tags if await tag.inner_text()]

                if len(numbers) >= 8:
                    main_numbers = numbers[:-1]
                    powerball = numbers[-1]
                    results.append([draw_date, *main_numbers, powerball, "N/A"])
                    print(f"✅ {draw_date} → {main_numbers} + {powerball}")
                else:
                    print(f"⚠️ Skipped {draw_date}: Found {len(numbers)} numbers → {numbers}")
            except Exception as e:
                print(f"⚠️ Error parsing draw: {e}")

        headers = ['Draw Date', 'Main1', 'Main2', 'Main3', 'Main4', 'Main5', 'Main6', 'Main7', 'Powerball', 'Jackpot']
        df = pd.DataFrame(results, columns=headers)
        df.to_csv("aus_powerball_results.csv", index=False)
        print(f"✅ Saved {len(results)} draws to aus_powerball_results.csv")

        await browser.close()

asyncio.run(scrape_powerball())
