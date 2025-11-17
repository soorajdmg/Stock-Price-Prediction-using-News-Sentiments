from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
import csv


def is_within_90_days(date_str):
    """Check if the given date is within the last 90 days"""
    try:
        # Try to parse different date formats that Business Standard might use
        article_date = None

        # Try format like "15 Dec 2024"
        try:
            article_date = datetime.strptime(date_str, "%d %b %Y")
        except:
            # Try format like "Dec 15, 2024"
            try:
                article_date = datetime.strptime(date_str, "%b %d, %Y")
            except:
                # Try format like "15-12-2024"
                try:
                    article_date = datetime.strptime(date_str, "%d-%m-%Y")
                except:
                    pass

        if article_date:
            ninety_days_ago = datetime.now() - timedelta(days=90)
            return article_date >= ninety_days_ago
        else:
            return False
    except Exception as e:
        print(f"Date parsing error in filter: {e} for date: {date_str}")
        # If date parsing fails, exclude the article to be safe
        return False


def scrape_bs_news():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument(
        "--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    service = Service(executable_path="chromedriver-win64/chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=chrome_options)

    all_news_data = []

    try:
        # Loop through pages 1 to 2
        for page_num in range(1, 3):  # 1, 2
            url = f"https://www.business-standard.com/markets/adani-enterprises-ltd-share-price-4244/news/page-{page_num}"
            print(f"\nNavigating to page {page_num}: {url}")
            driver.get(url)
            time.sleep(3)  # Give time for page to load

            soup = BeautifulSoup(driver.page_source, 'html.parser')
            print(f"Processing page {page_num}...")

            cards = soup.find_all(
                'div', class_='listingstyle_cardlistlist__dfq57 cardlist')
            print(f"Found {len(cards)} news cards on page {page_num}")

            page_news_data = []
            for i, card in enumerate(cards):
                a_tag = card.find('a')
                date_div = card.find(
                    'div', class_='listingstyle_timestmp__VSJNW updt-on')
                summary_p = card.find('p', class_='bookreview-title')

                if a_tag:
                    title = a_tag.text.strip()
                    href = a_tag.get('href')
                    full_link = "https://www.business-standard.com" + \
                        href if href.startswith('/') else href
                    print(f"Page {page_num} - Headline {i+1}: {title[:50]}...")

                    # Process date
                    formatted_date = "No date found"
                    raw_date = ""
                    if date_div:
                        raw_date = date_div.get_text(strip=True).replace(
                            "Updated On :", "").strip()
                        date_part = raw_date.split('|')[0].strip()
                        print(f"Raw date: {date_part}")

                        # Check if the article is within 90 days
                        if not is_within_90_days(date_part):
                            print(
                                f"Skipping article older than 90 days: {date_part}")
                            continue

                        try:
                            # Format to DD-MM-YYYY
                            parsed_date = datetime.strptime(
                                date_part, "%d %b %Y")
                            formatted_date = parsed_date.strftime("%d-%m-%Y")
                            print(f"Formatted date: {formatted_date}")
                        except ValueError as e:
                            print(f"Date parsing error: {e}")
                            formatted_date = date_part
                    else:
                        print("No date found for this article")
                        continue  # Skip articles without dates

                    # Process summary
                    summary = summary_p.text.strip() if summary_p else "No summary available"
                    print(f"Summary: {summary[:50]}...")

                    page_news_data.append([formatted_date, title, summary])

            # Add this page's data to all news data
            all_news_data.extend(page_news_data)
            print(
                f"Extracted {len(page_news_data)} articles from page {page_num}")

            # Add a small delay between pages to be respectful
            time.sleep(2)

        # Write all data to CSV
        if all_news_data:
            filename = "bsMarketNews.csv"
            with open(filename, mode="w", newline='', encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Published Date", "Headline", "Summary"])
                writer.writerows(all_news_data)

            print(
                f"\nSuccessfully extracted {len(all_news_data)} total news articles from the last 90 days across all pages to {filename}")
        else:
            print(
                "\nNo news articles from the last 90 days were extracted from any pages.")

    except Exception as e:
        print(f"Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_bs_news()
