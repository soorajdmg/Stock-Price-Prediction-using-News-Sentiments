from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from datetime import datetime
import time
import csv


def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument(
        "--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    chrome_options.add_experimental_option(
        "excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    service = Service(executable_path="chromedriver-win64/chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=chrome_options)

    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    return driver


def scrape_news():
    driver = setup_driver()
    print()
    try:
        url = "https://www.moneycontrol.com/stocks/company_info/stock_news.php?sc_id=AE01&durationType=M&duration=1"
        print(f"Navigating to: {url}")
        driver.get(url)
        time.sleep(2)

        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
        except:
            print("Page didn't load properly")

        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        title = soup.find('title')

        cards = []
        cards = soup.select("div.MT15.PT10.PB10")

        news_data = []
        for i, card in enumerate(cards):
            headline = "No headline"
            element = card.select_one("a strong")
            if element and element.get_text().strip():
                headline = element.get_text().strip()
                print(
                    f"Headline: {headline[:50]}...")

            element = card.select_one(".PT3.a_10dgry")
            if element:
                date_text = element.get_text().strip()

            formatted_date = "Invalid date"
            if date_text:
                try:
                    if "|" in date_text:
                        date_part = date_text.split("|")[1].strip()
                    else:
                        date_part = date_text

                    formatted_date = datetime.strptime(
                        date_part, "%d %b %Y").strftime("%d-%m-%Y")
                    print(f"Formatted date: {formatted_date}")

                except Exception as e:
                    print(f"Date parsing error: {e}")
                    formatted_date = date_text

            summary = "No summary available"
            elements = card.select(".PT3")
            for element in elements:
                text = element.get_text().strip()
                if text and text != date_text and len(text) > 20:
                    summary = text
                    print(f"Summary: {summary[:50]}...")
                    break
                if summary != "No summary available":
                    break

            news_data.append([formatted_date, headline, summary])

        if news_data:
            with open("../news/mcMarketNews.csv", mode="w", newline='', encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Published Date", "Headline", "Summary"])
                writer.writerows(news_data)

            print(
                f"\nSuccessfully extracted {len(news_data)} news articles to mcMarketNews.csv")
        else:
            print("\nNo news articles were extracted. Check the debug_page.html file to see what was actually loaded.")

    except Exception as e:
        print(f"Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_news()
