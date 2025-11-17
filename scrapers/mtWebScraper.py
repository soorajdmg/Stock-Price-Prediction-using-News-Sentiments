from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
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


def is_within_90_days(date_str):
    """Check if the given date is within the last 90 days"""
    try:
        # Try to parse different date formats that Mint might use
        article_date = None
        if "," in date_str:
            # Format like "Dec 15, 2024"
            article_date = datetime.strptime(date_str, "%b %d, %Y")
        else:
            try:
                # Format like "15 Dec 2024"
                article_date = datetime.strptime(date_str, "%d %b %Y")
            except:
                # Format like "Dec 15, 2024" without comma
                article_date = datetime.strptime(date_str, "%b %d %Y")
        
        if article_date:
            ninety_days_ago = datetime.now() - timedelta(days=90)
            return article_date >= ninety_days_ago
        else:
            return False
    except Exception as e:
        print(f"Date parsing error in filter: {e} for date: {date_str}")
        # If date parsing fails, exclude the article to be safe
        return False


def scrape_mint_news():
    driver = setup_driver()
    print()
    all_news_data = []
    
    try:
        # Loop through pages 0 to 4 (0 has most recent news)
        for page_num in range(5):  # 0, 1, 2, 3, 4
            url = f"https://www.livemint.com/topic/adani-group/page-{page_num}"
            print(f"\nNavigating to page {page_num}: {url}")
            driver.get(url)
            time.sleep(3)  # Give time for dynamic content to load

            try:
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "topicListing"))
                )
            except:
                print(f"Page {page_num} didn't load properly or topicListing not found")
                continue

            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            title = soup.find('title')
            print(f"Page {page_num} title: {title.get_text() if title else 'No title found'}")

            # Find the main container
            topic_container = soup.select_one("div.topicListing.topicsPage_topicListing__NFW04")
            if not topic_container:
                print(f"Main topic container not found on page {page_num}")
                continue

            # Find all news cards
            cards = topic_container.select("div.topicsPage_listing__vjv8F, div.premiumNews.topicsPage_listing__vjv8F")
            print(f"Found {len(cards)} news cards on page {page_num}")

            page_news_data = []
            for i, card in enumerate(cards):
                headline = "No headline"
                # Find headline
                headline_element = card.select_one("h2.listingH2.topicsPage_hd2__wkbGD")
                if headline_element:
                    headline = headline_element.get_text().strip()
                    print(f"Page {page_num} - Headline {i+1}: {headline[:50]}...")

                # Find published date
                date_text = "No date"
                date_element = card.select_one("span.dateNew span")
                if date_element:
                    date_text = date_element.get_text().strip()
                    print(f"Date: {date_text}")

                # Check if the article is within 90 days
                if not is_within_90_days(date_text):
                    print(f"Skipping article older than 90 days: {date_text}")
                    continue

                # Format date to DD-MM-YYYY format
                formatted_date = "Invalid date"
                if date_text and date_text != "No date":
                    try:
                        # Try to parse different date formats that Mint might use
                        if "," in date_text:
                            # Format like "Dec 15, 2024" -> "15-12-2024"
                            parsed_date = datetime.strptime(date_text, "%b %d, %Y")
                            formatted_date = parsed_date.strftime("%d-%m-%Y")
                        else:
                            # Try other common formats
                            try:
                                # Try format like "15 Dec 2024"
                                parsed_date = datetime.strptime(date_text, "%d %b %Y")
                                formatted_date = parsed_date.strftime("%d-%m-%Y")
                            except:
                                # Keep original if all parsing fails
                                formatted_date = date_text
                        print(f"Formatted date: {formatted_date}")
                    except Exception as e:
                        print(f"Date parsing error: {e}")
                        formatted_date = date_text

                # Find summary
                summary = "No summary available"
                summary_element = card.select_one(".storyDescription")
                if summary_element:
                    summary = summary_element.get_text().strip()
                    print(f"Summary: {summary[:50]}...")

                page_news_data.append([formatted_date, headline, summary])
            
            # Add this page's data to all news data
            all_news_data.extend(page_news_data)
            print(f"Extracted {len(page_news_data)} articles from page {page_num}")
            
            # Add a small delay between pages to be respectful
            time.sleep(2)

        if all_news_data:
            filename = "mtMarketNews.csv"
            with open(filename, mode="w", newline='', encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Published Date", "Headline", "Summary"])
                writer.writerows(all_news_data)

            print(f"\nSuccessfully extracted {len(all_news_data)} total news articles from the last 90 days across all pages to {filename}")
        else:
            print("\nNo news articles from the last 90 days were extracted from any pages.")

    except Exception as e:
        print(f"Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_mint_news()