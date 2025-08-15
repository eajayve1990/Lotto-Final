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
# chrome_options.add_argument("--headless")  # Uncomment to run headless
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--window-size=1920,1080")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

url = "https://www.lotteryleaf.com/australia-powerball/2024"  # Replace with actual URL containing this table
driver.get(url)

print("✅ Page loaded.")

# Wait for the table body <tbody> to load
try:
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.TAG_NAME, "tbody"))
    )
except Exception as e:
    print("❌ Table body not found:", e)
    driver.quit()
    exit()

# Find all rows in tbody
rows = driver.find_elements(By.CSS_SELECTOR, "tbody tr")

print(f"🎯 Total rows found: {len(rows)}")

for row in rows:
    try:
        # Date is in first <td>
        date = row.find_element(By.CSS_SELECTOR, "td:nth-child(1)").text.strip()

        # Jackpot is in third <td>
        jackpot = row.find_element(By.CSS_SELECTOR, "td:nth-child(3) strong").text.strip()

        # Numbers are inside second <td>, nested divs with class 'number'
        numbers_td = row.find_element(By.CSS_SELECTOR, "td:nth-child(2)")
        number_divs = numbers_td.find_elements(By.CSS_SELECTOR, "div.number")

        # Extract text of each number
        numbers = [num.text for num in number_divs]

        # The last number with class 'highlighted' is the Powerball
        powerball = None
        for num_div in number_divs:
            classes = num_div.get_attribute("class")
            if "highlighted" in classes:
                powerball = num_div.text
                break

        # Print nicely
        print(f"Date: {date}")
        print(f"Numbers: {' '.join(numbers)}")
        print(f"Powerball: {powerball}")
        print(f"Jackpot: {jackpot}")
        print("-" * 40)

    except Exception as e:
        print("⚠️ Error parsing row:", e)

driver.quit()
