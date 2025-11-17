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
        url = "https://www.indiatoday.in/search/adani?site=bt&ctype=all,story,video,photo_gallery,audio,visualstory&lang=en&date=past_30_days"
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

        with open("debug_it_page.html", "w", encoding="utf-8") as f:
            f.write(page_source)
        print("Page source saved to debug_it_page.html for inspection")

        soup = BeautifulSoup(page_source, 'html.parser')

        # First try to find the specific container
        content_container = soup.find('div', class_='more_content_container')
        if not content_container:
            content_container = soup.find('div', {'class': lambda x: x and 'more_content_container' in x}) if soup.find(
                'div', {'class': lambda x: x and 'more_content_container' in x}) else None
        
        # If specific container not found, search entire page for cards
        if not content_container:
            print("more_content_container div not found, searching entire page for cards")
            cards = soup.find_all('div', class_='grid_card_container')
            if not cards:
                # Try alternative approaches - look for article tags or links
                cards = soup.find_all('article')
                if not cards:
                    # Look for any divs containing headlines or links
                    cards = soup.find_all('a', href=True)
                    cards = [card for card in cards if 'adani' in card.get_text().lower()][:20]  # Limit to relevant results
                    print(f"Found {len(cards)} potential news links containing 'adani'")
                else:
                    print(f"Found {len(cards)} article elements")
            else:
                print(f"Found {len(cards)} cards with class 'grid_card_container' in entire page")
        else:
            print("Found more_content_container")
            cards = content_container.find_all('div', class_='grid_card_container')
            print(f"Found {len(cards)} news cards with class 'grid_card_container'")

        news_data = []
        for i, card in enumerate(cards):
            headline = "No headline"
            
            # Try multiple approaches to find headline
            headline_element = card.find(class_='grid_card_title')
            if not headline_element:
                # Try h1, h2, h3, h4 tags
                headline_element = card.find(['h1', 'h2', 'h3', 'h4'])
            if not headline_element:
                # Try finding by common headline classes
                headline_element = card.find('a', class_=lambda x: x and any(cls in str(x).lower() for cls in ['title', 'headline', 'story']))
            if not headline_element and hasattr(card, 'get_text'):
                # If it's a link, use its text
                headline = card.get_text().strip()
                
            if headline_element and headline == "No headline":
                headline = headline_element.get_text().strip()
                
            if headline and headline != "No headline":
                print(f"Headline {i+1}: {headline[:50]}...")

            date_text = ""
            formatted_date = "Invalid date"
            
            # Try to find date in multiple ways
            date_container = card.find(class_='grid_card_description')
            if date_container:
                date_spans = date_container.find_all('span')
                for span in date_spans:
                    span_text = span.get_text().strip()
                    if span_text.startswith("UPDATED:"):
                        date_text = span_text
                        break
            
            # If no date found in expected location, search the entire card
            if not date_text:
                all_text = card.get_text() if hasattr(card, 'get_text') else ""
                import re
                date_pattern = r'UPDATED:\s*[A-Za-z]+\s+\d+,\s+\d{4}'
                match = re.search(date_pattern, all_text)
                if match:
                    date_text = match.group(0)
                
            if date_text:
                try:
                    # Extract date from "UPDATED: Jun 10, 2025 9:13 IST"
                    date_part = date_text.replace("UPDATED:", "").strip()
                    # Remove time and timezone part, keep only date
                    date_only = " ".join(date_part.split()[:3])  # "Jun 10, 2025"
                    formatted_date = datetime.strptime(
                        date_only, "%b %d, %Y").strftime("%d-%m-%Y")
                    print(f"Formatted date {i+1}: {formatted_date}")
                except Exception as e:
                    print(f"Date parsing error for '{date_text}': {e}")
                    formatted_date = date_text

            summary = "No summary available"
            # Since India Today doesn't provide summary, we keep default

            # Only add if we found a meaningful headline
            if headline and headline != "No headline" and len(headline.strip()) > 5:
                news_data.append([formatted_date, headline, summary])

        if news_data:
            with open("itMarketNews.csv", mode="w", newline='', encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Published Date", "Headline", "Summary"])
                writer.writerows(news_data)

            print(
                f"\nSuccessfully extracted {len(news_data)} news articles to itMarketNews.csv")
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