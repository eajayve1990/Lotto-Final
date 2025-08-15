import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def click_explore_more(driver):
    try:
        while True:
            explore_more = WebDriverWait(driver, 3).until(
                EC.presence_of_element_located((By.ID, "show"))
            )
            if explore_more.is_displayed():
                driver.execute_script("arguments[0].click();", explore_more)
                print("🔘 Clicked 'Explore More'")
                time.sleep(2)
            else:
                break
    except:
        print("✅ All 'Explore More' buttons clicked or no more found.")

def get_draw_rows(driver):
    return driver.find_elements(By.CSS_SELECTOR, "tbody tr")

def extract_data_from_row(row, idx):
    try:
        tds = row.find_elements(By.TAG_NAME, "td")
        if len(tds) < 3:
            print(f"⚠️ Skipping row {idx}: Less than 3 <td> elements.")
            return None

        date = tds[0].text.strip()
        numbers_td = tds[1]
        number_divs = numbers_td.find_elements(By.CSS_SELECTOR, "div.number")
        numbers = [num.text.strip() for num in number_divs if num.text.strip()]

        powerball = ""
        for num_div in number_divs:
            if "highlighted" in num_div.get_attribute("class"):
                powerball = num_div.text.strip()
                break

        try:
            jackpot = tds[2].find_element(By.TAG_NAME, "strong").text.strip()
        except:
            jackpot = tds[2].text.strip()

        if not date or not numbers:
            return None

        return [date, " ".join(numbers), powerball, jackpot]

    except Exception as e:
        print(f"⚠️ Error in row {idx}:", e)
        return None

# Setup headless Chrome options
chrome_options = Options()
# chrome_options.add_argument("--headless")  # Uncomment to run without opening browser
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--window-size=1920,1080")

# Initialize WebDriver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

# Output CSV
output_file = "aus_powerball_20_years.csv"
with open(output_file, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Date", "Numbers", "Powerball", "Jackpot"])

    # Loop through 2004 to 2024
    for year in range(2004, 2025):
        url = f"https://www.lotteryleaf.com/australia-powerball/{year}"
        print(f"\n🌐 Processing year: {year}")
        driver.get(url)

        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "tbody"))
            )
            click_explore_more(driver)
            time.sleep(2)  # Let data render

            rows = get_draw_rows(driver)
            print(f"🔍 Found {len(rows)} rows for {year}")

            for idx, row in enumerate(rows, 1):
                data = extract_data_from_row(row, idx)
                if data:
                    writer.writerow(data)
        except Exception as e:
            print(f"❌ Failed to load data for year {year}: {e}")

driver.quit()
print(f"\n✅ Finished. Data saved to {output_file}")
