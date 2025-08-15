import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time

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

    print(f"📜 Scrolled {scrolls} times to load all content.")

def click_explore_more(driver):
    try:
        while True:
            button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.ID, "show"))
            )
            button.click()
            print("🔘 Clicked 'EXPLORE MORE'")
            time.sleep(2)
    except:
        print("⛔ No more 'Explore More' button to click.")

# Setup Chrome options
chrome_options = Options()
# chrome_options.add_argument("--headless")  # Uncomment to run in background
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--window-size=1920,1080")

# Start driver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

# Prepare years
years = list(range(2005, 2025))  # From 2005 to 2024
base_url = "https://www.lotteryleaf.com/australia-powerball/"

# Open CSV once
with open("powerball_results.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Date", "Numbers", "Powerball", "Jackpot"])

    for year in years:
        url = f"{base_url}{year}"
        print(f"\n🌐 Loading: {url}")
        driver.get(url)

        # Wait for table
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "tbody"))
            )
        except:
            print(f"⚠️ Table not found for {year}")
            continue

        # Click "Explore More"
        click_explore_more(driver)

        # Scroll to bottom
        scroll_to_bottom(driver, pause=2, max_scrolls=30)

        # Extract rows
        rows = driver.find_elements(By.CSS_SELECTOR, "tbody tr")
        print(f"🎯 Total rows found for {year}: {len(rows)}")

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

                if not date or not numbers:
                    continue

                print(f"{idx}. {date} | Numbers: {' '.join(numbers)} | Powerball: {powerball} | Jackpot: {jackpot}")
                writer.writerow([date, " ".join(numbers), powerball, jackpot])

            except Exception as e:
                print(f"⚠️ Error parsing row {idx}: {e}")

driver.quit()
print("✅ All data saved to powerball_results.csv")
