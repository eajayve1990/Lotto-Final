import asyncio
import pandas as pd
from playwright.async_api import async_playwright

async def scrape_powerball():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("https://australia.national-lottery.com/powerball/results-archive-2015", timeout=60000)
        print("✅ Page loaded.")

        # Let the page fully load JS content
        await asyncio.sleep(5)

        # Optional: save page HTML for manual inspection
        html = await page.content()
        with open("page_source.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("📝 Saved page HTML to page_source.html")

        results = []

        # ✅ Latest draw
        try:
            date_el = await page.query_selector("div.date")
            raw_date = await date_el.inner_text() if date_el else "Unknown"
            raw_date = " ".join(raw_date.strip().split())  # remove excessive whitespace

            # Format as "Draw XXXX - Thursday 17 July"
            parts = raw_date.split(" ", 2)
            draw_date = f"{parts[0]} {parts[1]} - {parts[2]}" if len(parts) == 3 else raw_date

            balls = await page.query_selector_all("li.result.ball.pb.ball.fluid")
            numbers = [await ball.inner_text() for ball in balls]

            jackpot_el = await page.query_selector("div.h2")
            jackpot = await jackpot_el.inner_text() if jackpot_el else "N/A"
            jackpot = jackpot.replace("Jackpot:", "").strip()

            if len(numbers) == 8:
                results.append([draw_date, *numbers[:7], numbers[7], jackpot])
                print(f"✅ Latest Draw: {draw_date} → {numbers[:7]} + {numbers[7]} | Jackpot: {jackpot}")
            else:
                print(f"⚠️ Unexpected number count in latest draw: {numbers}")
        except Exception as e:
            print(f"⚠️ Error parsing latest draw: {e}")

        # ✅ Previous draws
        try:
            previous_draws = await page.query_selector_all("div.box.previousResults.resultStyle.powerball")
            print(f"🔍 Found {len(previous_draws)} previous draws.")

            for draw in previous_draws:
                try:
                    date_el = await draw.query_selector("div.date")
                    raw_date = await date_el.inner_text() if date_el else "Unknown"
                    raw_date = " ".join(raw_date.strip().split())

                    # Format as "Draw XXXX - Thursday 10 July"
                    parts = raw_date.split(" ", 2)
                    draw_date = f"{parts[0]} {parts[1]} - {parts[2]}" if len(parts) == 3 else raw_date

                    balls = await draw.query_selector_all("li.ball.medium.pb.ball, li.ball.medium.pb.powerball")
                    numbers = [await b.inner_text() for b in balls]

                    if len(numbers) == 8:
                        results.append([draw_date, *numbers[:7], numbers[7], "N/A"])
                        print(f"➕ Previous Draw: {draw_date} → {numbers[:7]} + {numbers[7]}")
                    else:
                        print(f"⚠️ Skipped {draw_date}: Expected 8 balls total, got {len(numbers)}")
                except Exception as e:
                    print(f"⚠️ Error parsing previous draw block: {e}")
        except Exception as e:
            print(f"⚠️ Could not extract previous draws: {e}")

        # ✅ Save to CSV
        headers = ['Draw Date', 'Main1', 'Main2', 'Main3', 'Main4', 'Main5', 'Main6', 'Main7', 'Powerball', 'Jackpot']
        df = pd.DataFrame(results, columns=headers)
        df.to_csv("aus_powerball_results.csv", index=False)
        print(f"✅ Saved {len(results)} draws to aus_powerball_results.csv")

        await browser.close()

# Run the scraping coroutine
asyncio.run(scrape_powerball())
