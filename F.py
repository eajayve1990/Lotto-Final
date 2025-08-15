from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time

# Setup Chrome options
chrome_options = Options()
chrome_options.add_argument("--headless")  # comment out to debug visually
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--window-size=1920,1080")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
driver.get("https://www.lotteryleaf.com/australia-powerball/2024")
print("✅ Page loaded.")

# Scroll to bottom to load all content
last_height = driver.execute_script("return document.body.scrollHeight")
while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        break
    last_height = new_height
print("✅ Finished scrolling.")

# Wait for the table rows containing draws
try:
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "table tbody tr"))
    )
    rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
except Exception as e:
    print("❌ Failed to load draw rows:", e)
    driver.quit()
    exit()

print(f"🎯 Total draws found: {len(rows)}")

for row in rows:
    try:
        # Date is first <td>
        date = row.find_element(By.CSS_SELECTOR, "td:nth-child(1)").text.strip()

        # Numbers and powerball inside second <td>
        numbers_div = row.find_element(By.CSS_SELECTOR, "td:nth-child(2) .c-lottery-numbers")
        numbers = numbers_div.find_elements(By.CSS_SELECTOR, "div.number:not(.highlighted)")
        powerball = numbers_div.find_element(By.CSS_SELECTOR, "div.number.highlighted")

        numbers_list = [num.text.strip() for num in numbers]
        powerball_num = powerball.text.strip()

        # Jackpot is inside third <td>
        jackpot = row.find_element(By.CSS_SELECTOR, "td:nth-child(3) strong").text.strip()

        print(f"📅 Date: {date} | 🎲 Numbers: {', '.join(numbers_list)} | 🎯 Powerball: {powerball_num} | 💰 Jackpot: {jackpot}")
    except Exception as ex:
        print("⚠️ Error parsing a row:", ex)

driver.quit()
