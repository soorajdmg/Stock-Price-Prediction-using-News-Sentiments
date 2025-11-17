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
import re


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
    """Check if the given date is within the past 90 days"""
    try:
        # Parse the date in dd-mm-yyyy format
        article_date = datetime.strptime(date_str, "%d-%m-%Y")
        current_date = datetime.now()
        ninety_days_ago = current_date - timedelta(days=90)

        return article_date >= ninety_days_ago
    except:
        return False


def parse_date(date_text):
    """Parse date from format 'Updated - June 02, 2025 at 08:45 PM.' to 'dd-mm-yyyy'"""
    try:
        # Extract date part using regex
        date_match = re.search(r'(\w+)\s+(\d{1,2}),\s+(\d{4})', date_text)
        if date_match:
            month_name, day, year = date_match.groups()

            # Convert month name to number
            month_map = {
                'January': '01', 'February': '02', 'March': '03', 'April': '04',
                'May': '05', 'June': '06', 'July': '07', 'August': '08',
                'September': '09', 'October': '10', 'November': '11', 'December': '12'
            }

            month_num = month_map.get(month_name, '01')
            formatted_date = f"{day.zfill(2)}-{month_num}-{year}"
            return formatted_date
    except Exception as e:
        print(f"Date parsing error: {e}")

    return "Invalid date"


def scrape_article_date(driver, article_url):
    """Navigate to individual article to get the publish date using Selenium"""
    try:
        print(f"Fetching date from: {article_url}")
        driver.get(article_url)
        time.sleep(5)  # Wait for JS to load

        # Wait for page to load completely
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        # Try multiple date selectors with Selenium
        date_selectors = [
            (By.CLASS_NAME, "publish-time-date"),
            (By.CLASS_NAME, "published-date"),
            (By.CLASS_NAME, "article-date"),
            (By.CLASS_NAME, "date-published"),
            (By.CLASS_NAME, "publish-date"),
            (By.CLASS_NAME, "story-date"),
            (By.CLASS_NAME, "article-time"),
            (By.CLASS_NAME, "updated-time"),
            (By.CLASS_NAME, "publish-time"),
            (By.CSS_SELECTOR, ".publish-time-date"),
            (By.CSS_SELECTOR, "[class*='publish']"),
            (By.CSS_SELECTOR, "[class*='date']"),
            (By.CSS_SELECTOR, "[class*='time']"),
            (By.TAG_NAME, "time")
        ]

        date_element = None
        found_selector = None

        for selector_type, selector_value in date_selectors:
            try:
                date_element = driver.find_element(
                    selector_type, selector_value)
                if date_element and date_element.text.strip():
                    found_selector = f"{selector_type}: {selector_value}"
                    break
            except:
                continue

        if date_element:
            date_text = date_element.text.strip()
            # Also try getting datetime attribute if it's a time element
            datetime_attr = date_element.get_attribute('datetime')
            if datetime_attr:
                date_text = datetime_attr

            formatted_date = parse_date(date_text)
            print(
                f"Found date with selector '{found_selector}': {date_text} -> {formatted_date}")
            return formatted_date

        # If Selenium selectors fail, try BeautifulSoup as fallback
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')

        # Look for date patterns in all text
        all_text = soup.get_text()
        date_patterns = [
            r'Updated\s*-\s*(\w+\s+\d{1,2},\s+\d{4})',
            r'Published\s*:\s*(\w+\s+\d{1,2},\s+\d{4})',
            r'(\w+\s+\d{1,2},\s+\d{4})\s*at\s*\d{1,2}:\d{2}',
            r'(\d{1,2}\s+\w+\s+\d{4})',
        ]

        import re
        for pattern in date_patterns:
            match = re.search(pattern, all_text)
            if match:
                date_text = match.group(1)
                formatted_date = parse_date(date_text)
                if formatted_date != "Invalid date":
                    print(
                        f"Found date in text with pattern: {date_text} -> {formatted_date}")
                    return formatted_date

        print("Date not found with any method")
        return "Date not found"

    except Exception as e:
        print(f"Error fetching article date: {e}")
        return "Error fetching date"


def scrape_news():
    driver = setup_driver()
    all_news_data = []

    try:
        # Iterate through pages 1 to 4
        for page_num in range(1, 5):
            print(f"\n--- Scraping page {page_num} ---")
            url = f"https://www.thehindubusinessline.com/stocks/adani-enterprises-ltd/news?page={page_num}"
            print(f"Navigating to: {url}")

            driver.get(url)
            time.sleep(3)

            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located(
                        (By.CLASS_NAME, "section-result-list"))
                )
            except:
                print(f"Page {page_num} didn't load properly")
                continue

            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')

            # Debug: Let's explore the page structure more thoroughly
            print("Exploring page structure...")

            # Based on the debug output, we know these classes exist: 'element', 'section-result-list'
            # Let's try different combinations
            possible_containers = [
                # Without 'topborder'
                soup.find('div', class_='section-result-list'),
                soup.find(
                    'div', class_=lambda x: x and 'section-result-list' in x if x else False),
                soup.find(
                    'div', class_=lambda x: x and 'result-list' in x if x else False),
            ]

            main_container = None
            for container in possible_containers:
                if container:
                    main_container = container
                    print(
                        f"Found container with class: {container.get('class')}")
                    break

            # Find news cards - try both within container and directly
            news_cards = []
            if main_container:
                news_cards = main_container.find_all('li', class_='element')
                if not news_cards:
                    news_cards = main_container.find_all(
                        'div', class_='element')
                if not news_cards:
                    news_cards = main_container.find_all(class_='element')
                print(f"Found {len(news_cards)} cards in container")

            # If no cards found in container, search directly on page
            if not news_cards:
                news_cards = soup.find_all('li', class_='element')
                if not news_cards:
                    news_cards = soup.find_all('div', class_='element')
                if not news_cards:
                    news_cards = soup.find_all(class_='element')
                print(f"Found {len(news_cards)} cards directly on page")

            if not news_cards:
                print(f"No news cards found on page {page_num}")
                # Let's see what 'element' class contains
                elements = soup.find_all(class_='element')
                print(f"Total elements with 'element' class: {len(elements)}")
                for i, elem in enumerate(elements[:3] if elements else []):
                    print(
                        f"Element {i+1}: {elem.name} - {elem.get('class')} - {elem.get_text()[:100]}...")
                continue

            print(f"Found {len(news_cards)} news cards on page {page_num}")

            for i, card in enumerate(news_cards):
                try:
                    # Extract headline
                    headline = "No headline"
                    right_content = card.find('div', class_='right-content')
                    if right_content:
                        title_element = right_content.find(
                            'h3', class_='title')
                        if title_element:
                            headline = title_element.get_text().strip()
                            print(f"\n\nHeadline: {headline[:50]}...")

                    article_link = None
                    print(
                        f"Card.name: {card.name}, class: {card.get('class')}")
                    if card.name == 'a' and card.get('href'):
                        article_link = card.get('href')
                        # Make sure it's a full URL
                        if article_link.startswith('/'):
                            article_link = "https://www.thehindubusinessline.com" + article_link

                            # Fetch the date from the individual article page
                        formatted_date = "Date not available"
                        if article_link:
                            formatted_date = scrape_article_date(
                                driver, article_link)
                        print(f"Article link: {article_link}")
                        print(f"Formatted date: {formatted_date}]\n\n")

                        # Check if the article is within 90 days
                        if formatted_date != "Date not available" and formatted_date != "Invalid date" and formatted_date != "Date not found":
                            if not is_within_90_days(formatted_date):
                                print(
                                    f"Article from {formatted_date} is older than 90 days, skipping...")
                                continue

                    # Add to news data if we have valid information
                    if headline != "No headline" and formatted_date != "Date not available":
                        all_news_data.append([formatted_date, headline])
                        print(
                            f"Added article: {headline[:30]}... | Date: {formatted_date}")

                    # Go back to the main page for the next article
                    driver.get(url)
                    print()
                    time.sleep(5)

                except Exception as e:
                    print(
                        f"Error processing card {i+1} on page {page_num}: {e}")
                    continue

        # Save data to CSV
        if all_news_data:
            with open("hnMarketNews.csv", mode="w", newline='', encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Published Date", "Headline"])
                writer.writerows(all_news_data)

            print(
                f"\nSuccessfully extracted {len(all_news_data)} news articles (within 90 days) to hnMarketNews.csv")
        else:
            print("\nNo news articles were extracted within the 90-day period.")

    except Exception as e:
        print(f"Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_news()
