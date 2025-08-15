import asyncio
import pandas as pd
from playwright.async_api import async_playwright

async def scrape_powerball():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("https://australia.national-lottery.com/powerball/results", timeout=60000)
        print("✅ Page loaded.")

        await asyncio.sleep(5)  # let JavaScript render content

        html = await page.content()
        with open("page_source.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("📝 Saved page HTML to page_source.html")

        results = []

        # Scrape latest draw
        try:
            draw_date_el = await page.query_selector("div.date")
            draw_date = await draw_date_el.inner_text() if draw_date_el else "Unknown"

            balls = await page.query_selector_all("li.result.ball.pb.ball.fluid")
            numbers = [await ball.inner_text() for ball in balls]

            jackpot_el = await page.query_selector("div.h2")
            jackpot = await jackpot_el.inner_text() if jackpot_el else "N/A"

            if len(numbers) == 8:
                results.append([draw_date, *numbers[:7], numbers[7], jackpot])
                print(f"✅ Latest Draw: {draw_date} → {numbers[:7]} + {numbers[7]} | {jackpot}")
            else:
                print(f"⚠️ Unexpected ball count: {numbers}")
        except Exception as e:
            print(f"⚠️ Error parsing latest draw: {e}")

        # Scrape previous draws (if available)
        try:
            previous_draws = await page.query_selector_all("li.ball.medium.pb.ball")
            if previous_draws:
                print(f"🔍 Found {len(previous_draws)} previous draw balls (no full draw grouping detected).")
                # Optional: Implement if you find grouping structure for previous draws
            else:
                print("⚠️ No previous draw balls found.")
        except Exception as e:
            print(f"⚠️ Error parsing previous draws: {e}")

        # Save results
        headers = ['Draw Date', 'Main1','Main2','Main3','Main4','Main5','Main6','Main7','Powerball','Jackpot']
        df = pd.DataFrame(results, columns=headers)
        df.to_csv("aus_powerball_results.csv", index=False)
        print(f"✅ Saved {len(results)} draws to aus_powerball_results.csv")

        await browser.close()

asyncio.run(scrape_powerball())
