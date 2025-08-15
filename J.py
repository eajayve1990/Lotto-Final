
import time
from selenium.webdriver.common.by import By
def click_explore_more(driver, pause=2, max_clicks=30):
    clicks = 0
    while clicks < max_clicks:
        try:
            # Locate the 'Explore More' button (update selector if needed)
            button = driver.find_element(By.XPATH, "//button[contains(., 'Explore More')]")

import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By

import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def click_explore_more(driver, pause=2, max_clicks=30):
    clicks = 0
    while clicks < max_clicks:
        try:
            button = driver.find_element(By.XPATH, "//button[contains(., 'Explore More')]")
            if button.is_displayed() and button.is_enabled():
                button.click()
                clicks += 1
                print(f"Clicked 'Explore More' {clicks} times.")
                time.sleep(pause)
            else:
                break
        except Exception as e:
            print(f"No more 'Explore More' button found or error: {e}")
            break
    print(f"Finished clicking 'Explore More' {clicks} times.")

def scroll_to_bottom(driver, pause=1.5, max_scrolls=20):
    last_height = driver.execute_script("return document.body.scrollHeight")
    scrolls = 0
    while scrolls < max_scrolls:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height
        scrolls += 1
    print(f"Scrolled {scrolls} times to load all content.")

if __name__ == "__main__":
    # Setup Chrome options
    chrome_options = Options()
    # chrome_options.add_argument("--headless")  # Uncomment if you want headless
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    url = "https://www.lotteryleaf.com/australia-powerball/2024"
    driver.get(url)
    print("✅ Page loaded.")

    # Wait for table to load
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.TAG_NAME, "tbody"))
    )

    # Click 'Explore More' to load all rows
    click_explore_more(driver, pause=2, max_clicks=30)

    rows = driver.find_elements(By.CSS_SELECTOR, "tbody tr")
    print(f"🎯 Total rows found after clicking: {len(rows)}")

    # Open CSV file for writing
    with open("powerball_results.csv", mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        # Write header
        writer.writerow(["Date", "Numbers", "Powerball", "Jackpot"])

        for idx, row in enumerate(rows, 1):
            try:
                date_cell = row.find_element(By.CSS_SELECTOR, "td:nth-child(1)")
                date = date_cell.text.strip()

                try:
                    jackpot = row.find_element(By.CSS_SELECTOR, "td:nth-child(3) strong").text.strip()
                except:
                    jackpot = ""

                numbers_td = row.find_element(By.CSS_SELECTOR, "td:nth-child(2)")
                number_divs = numbers_td.find_elements(By.CSS_SELECTOR, "div.number")
                numbers = [num.text for num in number_divs if num.text.strip() != ""]

                powerball = ""
                for num_div in number_divs:
                    if "highlighted" in num_div.get_attribute("class"):
                        powerball = num_div.text.strip()
                        break

                # Skip empty rows
                if not date or not numbers:
                    continue

                # Print on console (optional)
                print(f"{idx}. Date: {date}")
                print(f"   Numbers: {' '.join(numbers)}")
                print(f"   Powerball: {powerball}")
                print(f"   Jackpot: {jackpot}")
                print("-" * 50)

                # Write row to CSV
                writer.writerow([date, " ".join(numbers), powerball, jackpot])

            except Exception as e:
                print(f"⚠️ Error parsing row {idx}:", e)

    driver.quit()
    print("✅ Data saved to powerball_results.csv")
chrome_options.add_argument("--disable-gpu")
