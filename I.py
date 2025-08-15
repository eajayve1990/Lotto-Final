import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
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

    print(f"Scrolled {scrolls} times to load all content.")

# Setup Chrome options
chrome_options = Options()
# chrome_options.add_argument("--headless")  # Uncomment if you want headless mode
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--window-size=1920,1080")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

url = "https://www.lotteryleaf.com/australia-powerball/2024"
driver.get(url)
print("✅ Page loaded.")

# Wait for the table body to be present
WebDriverWait(driver, 15).until(
    EC.presence_of_element_located((By.TAG_NAME, "tbody"))
)

# Click "Explore More" button until no more results load
try:
    while True:
        explore_more_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "show"))
        )
        explore_more_button.click()
        print("✅ 'Explore More' button clicked.")
        time.sleep(3)  # Wait for data to load
except TimeoutException:
    print("⚠️ No more 'Explore More' button found or clickable.")

# Scroll to bottom to ensure all content is loaded
scroll_to_bottom(driver, pause=2, max_scrolls=30)

rows = driver.find_elements(By.CSS_SELECTOR, "tbody tr")
print(f"🎯 Total rows found after scrolling: {len(rows)}")

# Open CSV file for writing
with open("powerball_results.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    # Write header row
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

            # Skip rows without date or numbers
            if not date or not numbers:
                continue

            print(f"{idx}. Date: {date}")
            print(f"   Numbers: {' '.join(numbers)}")
            print(f"   Powerball: {powerball}")
            print(f"   Jackpot: {jackpot}")
            print("-" * 50)

            writer.writerow([date, " ".join(numbers), powerball, jackpot])

        except Exception as e:
            print(f"⚠️ Error parsing row {idx}:", e)

driver.quit()
print("✅ Data saved to powerball_results.csv")
