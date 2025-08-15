import asyncio
import pandas as pd
from playwright.async_api import async_playwright
import re
from datetime import datetime

async def scrape_powerball():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("https://australia.national-lottery.com/powerball/results", timeout=60000)
        print("✅ Page loaded.")
        await asyncio.sleep(5)

        # Keep loading until no more "Load More Results" button appears
        load_count = 0
        while True:
            try:
                load_more_button = await page.query_selector("a.btn:has-text('Load More Results')")
                if load_more_button:
                    await load_more_button.scroll_into_view_if_needed()
                    await load_more_button.click()
                    print(f"🔄 Clicked 'Load More Results' ({load_count + 1})")
                    load_count += 1
                    await asyncio.sleep(3)
                else:
                    print("🚫 No more results to load.")
                    break
            except Exception as e:
                print(f"⚠️ Error during loading more results: {e}")
                break

        results = []

        # ✅ Latest draw
        try:
            date_el = await page.query_selector("div.date")
            raw_date = await date_el.inner_text() if date_el else "Unknown"
            raw_date = " ".join(raw_date.strip().split())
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
                    parts = raw_date.split(" ", 2)
                    draw_date = f"{parts[0]} {parts[1]} - {parts[2]}" if len(parts) == 3 else raw_date

                    # Parse year to filter later
                    match = re.search(r"(\d{4})", draw_date)
                    year = int(match.group(1)) if match else 0
                    if year < 2015:
                        continue  # Skip anything before 2015

                    balls = await draw.query_selector_all("li.ball.medium.pb.ball, li.ball.medium.pb.powerball")
                    numbers = [await b.inner_text() for b in balls]

                    if len(numbers) == 8:
                        results.append([draw_date, *numbers[:7], numbers[7], "N/A"])
                        print(f"➕ Previous Draw: {draw_date} → {numbers[:7]} + {numbers[7]}")
                    else:
                        print(f"⚠️ Skipped {draw_date}: Expected 8 balls, got {len(numbers)}")
                except Exception as e:
                    print(f"⚠️ Error parsing previous draw: {e}")
        except Exception as e:
            print(f"⚠️ Could not extract previous draws: {e}")

        # ✅ Save to CSV
        headers = ['Draw Date', 'Main1', 'Main2', 'Main3', 'Main4', 'Main5', 'Main6', 'Main7', 'Powerball', 'Jackpot']
        df = pd.DataFrame(results, columns=headers)

        # Optional: sort by draw date descending if date is parsed
        def extract_year(row):
            match = re.search(r"(\d{4})", row['Draw Date'])
            return int(match.group(1)) if match else 0
        df['Year'] = df.apply(extract_year, axis=1)
        df = df[df['Year'] >= 2015].drop(columns='Year')

        df.to_csv("aus_powerball_results.csv", index=False)
        print(f"✅ Saved {len(df)} draws (2015–2025) to aus_powerball_results.csv")

        await browser.close()

# Run it
asyncio.run(scrape_powerball())
