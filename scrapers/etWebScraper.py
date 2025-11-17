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
        url = "https://economictimes.indiatimes.com/adani-enterprises-ltd/stocksupdate/companyid-9074.cms"
        print(f"Navigating to: {url}")
        driver.get(url)
        time.sleep(3)

        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            print("Page body loaded successfully")
        except:
            print("Page didn't load properly")

        time.sleep(1)

        page_source = driver.page_source

        with open("debug_et_page.html", "w", encoding="utf-8") as f:
            f.write(page_source)
        print("Page source saved to debug_et_page.html for inspection")

        soup = BeautifulSoup(page_source, 'html.parser')

        page_content = soup.find('div', class_='pageContent')
        if not page_content:
            page_content = soup.find('div', {'class': lambda x: x and 'pageContent' in x}) if soup.find(
                'div', {'class': lambda x: x and 'pageContent' in x}) else None
            if not page_content:
                page_content = soup.find(id='pageContent')
                if not page_content:
                    print("pageContent div not found with any method")
                    print("Available div classes on page:")
                    divs = soup.find_all('div', class_=True)[
                        :10]
                    for div in divs:
                        print(f"  - {div.get('class')}")
                    return
                else:
                    print("Found pageContent by ID")
            else:
                print("Found pageContent with partial class match")
        else:
            print("Found pageContent with exact class match")

        cards = page_content.find_all('div', class_='eachStory')
        print(f"Found {len(cards)} news cards with class 'eachStory'")

        news_data = []
        for i, card in enumerate(cards):
            headline = "No headline"
            headline_element = card.find('h3')
            if headline_element:
                headline = headline_element.get_text().strip()
                if headline.startswith("Stock market update: "):
                    headline = headline.replace("Stock market update: ", "", 1)
                print(f"Headline {i+1}: {headline[:50]}...")

            date_text = ""
            formatted_date = "Invalid date"
            date_element = card.find(class_='storyDate')
            if date_element:
                date_text = date_element.get_text().strip()
                try:
                    clean_date = date_text.replace(",", " ").strip()
                    clean_date = " ".join(clean_date.split())
                    date_parts = clean_date.split()

                    if len(date_parts) >= 3:
                        day_month_year = f"{date_parts[0]} {date_parts[1]} {date_parts[2]}"
                        formatted_date = datetime.strptime(
                            day_month_year, "%d %b %Y").strftime("%d-%m-%Y")
                        print(f"Formatted date {i+1}: {formatted_date}")
                    else:
                        print(f"Unexpected date format: {date_text}")
                        formatted_date = date_text

                except Exception as e:
                    print(f"Date parsing error for '{date_text}': {e}")
                    formatted_date = date_text

            summary = "No summary available"
            summary_element = card.find('p')
            if summary_element:
                summary = summary_element.get_text().strip()
                print(f"Summary {i+1}: {summary[:50]}...")

            news_data.append([formatted_date, headline, summary])

        if news_data:
            with open("etMarketNews.csv", mode="w", newline='', encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Published Date", "Headline", "Summary"])
                writer.writerows(news_data)

            print(
                f"\nSuccessfully extracted {len(news_data)} news articles to etMarketNews.csv")
        else:
            print(
                "\nNo news articles were extracted. Check if the page structure has changed.")

    except Exception as e:
        print(f"Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_news()
