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


def scrape_news():
    driver = setup_driver()
    print()
    try:
        url = "https://www.ndtvprofit.com/topic/adani-enterprises-ltd"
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

        time.sleep(2)
        
        # Start with fewer scrolls since we'll stop when we hit old articles
        print("Scrolling to load more articles...")
        last_height = driver.execute_script("return document.body.scrollHeight")
        scroll_attempts = 0
        max_scrolls = 5  # Start with fewer scrolls initially
        consecutive_old_articles = 0
        found_recent_articles = False
        
        # First, let's check what we have without scrolling much
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # Check if we have recent articles in the first batch
        content_container = soup.find('div', class_='tag-m__infinite-container__KZhLu')
        if content_container:
            initial_cards = content_container.find_all('div', attrs={'data-infinite-scroll': True})[:10]  # Check first 10
            target_date = datetime.now() - timedelta(days=30)
            
            print(f"Checking first {len(initial_cards)} articles for recent content...")
            for card in initial_cards:
                date_container = card.find(class_='list-story-m__published-at__6hy3t')
                if date_container:
                    date_span = date_container.find('span')
                    if date_span:
                        date_text = date_span.get_text().strip()
                        if date_text != "Published on":
                            try:
                                date_part = date_text.split(',')[0].strip()
                                article_date = datetime.strptime(date_part, "%d %B %Y")
                                if article_date >= target_date:
                                    found_recent_articles = True
                                    print(f"Found recent article from: {article_date.strftime('%d-%m-%Y')}")
                                    break
                                else:
                                    print(f"Found old article from: {article_date.strftime('%d-%m-%Y')}")
                            except:
                                continue
        
        # If no recent articles found in first batch, scroll more aggressively
        if not found_recent_articles:
            print("No recent articles found in first batch, scrolling more to find recent content...")
            max_scrolls = 15  # Increase scrolls to find recent content
            
        while scroll_attempts < max_scrolls:
            # Scroll down to bottom
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            # Wait for new content to load
            time.sleep(3)
            
            # Calculate new scroll height and compare with last scroll height
            new_height = driver.execute_script("return document.body.scrollHeight")
            
            print(f"Scroll attempt {scroll_attempts + 1}: Height changed from {last_height} to {new_height}")
            
            if new_height == last_height:
                # If height hasn't changed, try a few more times
                time.sleep(2)
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                new_height = driver.execute_script("return document.body.scrollHeight")
                
                if new_height == last_height:
                    print("No more content loading, stopping scroll")
                    break
            
            last_height = new_height
            scroll_attempts += 1
            
        print(f"Completed {scroll_attempts} scroll attempts")

        page_source = driver.page_source

        with open("debug_ndtv_page.html", "w", encoding="utf-8") as f:
            f.write(page_source)
        print("Page source saved to debug_ndtv_page.html for inspection")

        soup = BeautifulSoup(page_source, 'html.parser')

        # Find the specific container
        content_container = soup.find('div', class_='tag-m__infinite-container__KZhLu')
        if not content_container:
            content_container = soup.find('div', {'class': lambda x: x and 'tag-m__infinite-container__KZhLu' in x}) if soup.find(
                'div', {'class': lambda x: x and 'tag-m__infinite-container__KZhLu' in x}) else None
        
        if not content_container:
            print("tag-m__infinite-container__KZhLu div not found, searching entire page for cards")
            cards = soup.find_all('div', attrs={'data-infinite-scroll': True})
            if not cards:
                cards = soup.find_all('article')
                if not cards:
                    cards = soup.find_all('a', href=True)
                    cards = [card for card in cards if 'adani' in card.get_text().lower()][:50]
                    print(f"Found {len(cards)} potential news links containing 'adani'")
                else:
                    print(f"Found {len(cards)} article elements")
            else:
                print(f"Found {len(cards)} cards with data-infinite-scroll attribute in entire page")
        else:
            print("Found tag-m__infinite-container__KZhLu")
            cards = content_container.find_all('div', attrs={'data-infinite-scroll': True})
            print(f"Found {len(cards)} news cards with data-infinite-scroll attribute")

        news_data = []
        articles_found = 0
        target_date = datetime.now() - timedelta(days=30)
        older_articles_count = 0
        recent_articles_count = 0
        consecutive_old_count = 0
        
        print(f"\nTarget date: {target_date.strftime('%d-%m-%Y')} (30 days ago)")
        print("Processing articles from newest to oldest...")
        
        # Process articles from newest to oldest (they should already be in chronological order)
        for i, card in enumerate(cards):
            headline = "No headline"
            
            # Try multiple approaches to find headline
            headline_element = card.find('h3', class_='list-story-m__item__headline__8AZFz')
            if not headline_element:
                headline_element = card.find(['h1', 'h2', 'h3', 'h4'])
            if not headline_element:
                headline_element = card.find('a', class_=lambda x: x and any(cls in str(x).lower() for cls in ['title', 'headline', 'story']))
            if not headline_element and hasattr(card, 'get_text'):
                headline = card.get_text().strip()
                
            if headline_element and headline == "No headline":
                headline = headline_element.get_text().strip()

            date_text = ""
            formatted_date = "Invalid date"
            article_date = None
            
            # Try to find date in multiple ways
            date_container = card.find(class_='list-story-m__published-at__6hy3t')
            if date_container:
                date_span = date_container.find('span')
                if date_span:
                    date_text = date_span.get_text().strip()
                    # Check if it's just "Published on" without actual date
                    if date_text == "Published on":
                        next_span = date_span.find_next_sibling('span')
                        if next_span:
                            date_text = next_span.get_text().strip()
                        else:
                            all_spans = date_container.find_all('span')
                            for span in all_spans:
                                span_text = span.get_text().strip()
                                if span_text != "Published on" and len(span_text) > 5:
                                    date_text = span_text
                                    break
            
            # If no date found in expected location, search the entire card
            if not date_text or date_text == "Published on":
                all_text = card.get_text() if hasattr(card, 'get_text') else ""
                import re
                date_pattern = r'\d{1,2}\s+[A-Za-z]+\s+\d{4},\s+\d{1,2}:\d{2}\s+[AP]M'
                match = re.search(date_pattern, all_text)
                if match:
                    date_text = match.group(0)
                
            if date_text and date_text != "Published on":
                try:
                    date_part = date_text.split(',')[0].strip()
                    article_date = datetime.strptime(date_part, "%d %B %Y")
                    formatted_date = article_date.strftime("%d-%m-%Y")
                except Exception as e:
                    try:
                        article_date = datetime.strptime(date_part, "%d %B %Y")
                        formatted_date = article_date.strftime("%d-%m-%Y")
                    except Exception as e2:
                        print(f"Date parsing error for '{date_text}': {e2}")
                        formatted_date = date_text

            summary = "No summary available"

            # Only process if we found a meaningful headline
            if headline and headline != "No headline" and len(headline.strip()) > 5:
                articles_found += 1
                
                # Check date range
                if article_date is None:
                    print(f"Article {i+1}: {headline[:50]}... (Date: {formatted_date} - couldn't parse date, including anyway)")
                    news_data.append([formatted_date, headline, summary])
                    consecutive_old_count = 0  # Reset counter for unparseable dates
                elif article_date >= target_date:
                    recent_articles_count += 1
                    consecutive_old_count = 0  # Reset counter
                    print(f"Article {i+1}: {headline[:50]}... (Date: {formatted_date} - RECENT)")
                    news_data.append([formatted_date, headline, summary])
                else:
                    older_articles_count += 1
                    consecutive_old_count += 1
                    print(f"Article {i+1}: {headline[:50]}... (Date: {formatted_date} - OLD)")
                    
                    # If we've found some recent articles and now hit 10 consecutive old ones, stop
                    if recent_articles_count > 0 and consecutive_old_count >= 10:
                        print(f"\nFound {consecutive_old_count} consecutive old articles after finding recent ones.")
                        print("Stopping processing as we've likely moved past the recent articles.")
                        break
                    
                    # If we haven't found any recent articles yet and hit 20 consecutive old ones, stop
                    if recent_articles_count == 0 and consecutive_old_count >= 20:
                        print(f"\nFound {consecutive_old_count} consecutive old articles with no recent articles found.")
                        print("Stopping processing - the feed may not have recent articles.")
                        break

        print(f"\nProcessing complete!")
        print(f"Total articles processed: {articles_found}")
        print(f"Recent articles (within 30 days): {recent_articles_count}")
        print(f"Older articles: {older_articles_count}")

        if news_data:
            with open("ndtvMarketNews.csv", mode="w", newline='', encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Published Date", "Headline", "Summary"])
                writer.writerows(news_data)

            print(f"\nSuccessfully extracted {len(news_data)} news articles to ndtvMarketNews.csv")
        else:
            print("\nNo recent news articles were found within the last 30 days.")
            print("This could mean:")
            print("1. The website structure has changed")
            print("2. There are no Adani Enterprise articles in the last 30 days")
            print("3. The date parsing is not working correctly")
            print("\nCheck the debug_ndtv_page.html file to inspect the page structure.")

    except Exception as e:
        print(f"Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_news()