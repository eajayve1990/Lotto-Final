from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import csv

def load_all_results(driver):
    while True:
        try:
            # Wait for the "Explore More" button to be clickable
            explore_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "show"))
            )
            # Scroll the button into view (centered)
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", explore_button)
            time.sleep(1)  # slight pause after scroll
            
            explore_button.click()
            print("🔘 Clicked 'Explore More'")
            
            # Wait longer for content and button to reload
            time.sleep(4)
        except Exception as e:
            print("✅ No more 'Explore More' button or not clickable:", str(e))
            break

    # After clicking all, scroll slowly to load lazy content
    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(20):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height
    print("✅ Finished all scrolling.")

def extract_data(driver):
    rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
    results = []
    for row in rows:
        try:
            tds = row.find_elements(By.TAG_NAME, "td")
            if len(tds) < 3:
                continue

            date = tds[0].text.strip()

            numbers_div = tds[1].find_element(By.CSS_SELECTOR, "div.c-lottery-numbers")
            number_elements = numbers_div.find_elements(By.CSS_SELECTOR, "div.item div.number:not(.highlighted)")
            numbers = " ".join([num.text.strip() for num in number_elements])

            powerball_element = numbers_div.find_element(By.CSS_SELECTOR, "div.item div.number.highlighted")
            powerball = powerball_element.text.strip()

            jackpot = tds[2].text.strip()

            results.append([date, numbers, powerball, jackpot])
        except:
            continue
    return results

def main():
    all_results = []

    for year in [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]:
        print(f"\n🌐 Processing year: {year}")
        url = f"https://www.lotteryleaf.com/australia-powerball/{year}"

        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")

        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        driver.get(url)

        time.sleep(3)  # Initial page load

        load_all_results(driver)

        # Save HTML snapshot for debugging
        with open(f"page_source_{year}.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print(f"📝 Saved page_source_{year}.html for inspection")

        yearly_data = extract_data(driver)
        print(f"🔍 Found {len(yearly_data)} results for {year}")
        all_results.extend(yearly_data)

        driver.quit()

    # Save all data to CSV
    with open("data_2.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Numbers", "Powerball", "Jackpot"])
        writer.writerows(all_results)

    print(f"\n✅ Saved {len(all_results)} rows to data_2.csv")

if __name__ == "__main__":
    main()
