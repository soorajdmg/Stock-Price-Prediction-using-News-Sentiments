from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import csv
import time
from datetime import datetime, timedelta
import re

def setup_driver():
    """
    Setup Chrome driver with proper options
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in background
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        service = Service(executable_path="chromedriver-win64/chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return driver
    except Exception as e:
        print(f"Error setting up Chrome driver: {e}")
        print("Please make sure ChromeDriver is installed and the path is correct")
        print("Current path: chromedriver-win64/chromedriver.exe")
        return None

def find_headline_in_card(card, card_index):
    """
    Enhanced function to find headlines with multiple strategies and detailed debugging
    """
    print(f"\n--- Finding headline for card {card_index + 1} ---")
    
    # First, let's see what's actually in this card
    print("=== CARD STRUCTURE DEBUG ===")
    print(f"Card tag: {card.name}")
    print(f"Card classes: {card.get('class', [])}")
    
    # Get all child elements and their classes
    all_children = card.find_all(['div', 'span', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a'])
    print(f"Total child elements found: {len(all_children)}")
    
    # Show first 10 child elements with their details
    print("First 10 child elements:")
    for i, child in enumerate(all_children[:10]):
        classes = child.get('class', [])
        text = child.get_text(strip=True)
        tag = child.name
        
        print(f"  {i+1}. Tag: {tag}")
        print(f"     Classes: {classes}")
        print(f"     Text: '{text[:80]}{'...' if len(text) > 80 else ''}' (length: {len(text)})")
        print()
    
    if len(all_children) > 10:
        print(f"... and {len(all_children) - 10} more elements")
    
    print("=== END CARD STRUCTURE DEBUG ===\n")
    
    # Strategy 1: Exact class match
    headline_elem = card.find(['div', 'span', 'h1', 'h2', 'h3', 'h4', 'p'], 
                             class_='mnc671BoxItemTitle bodyLarge')
    if headline_elem:
        headline = headline_elem.get_text(strip=True)
        if headline:
            print(f"✓ Found headline with exact class 'mnc671BoxItemTitle bodyLarge': {headline[:60]}...")
            return headline
    
    # Strategy 2: Partial class match - contains 'mnc671BoxItemTitle'
    headline_elem = card.find(['div', 'span', 'h1', 'h2', 'h3', 'h4', 'p'], 
                             class_=re.compile(r'.*mnc671BoxItemTitle.*'))
    if headline_elem:
        headline = headline_elem.get_text(strip=True)
        if headline:
            print(f"✓ Found headline with partial class match 'mnc671BoxItemTitle': {headline[:60]}...")
            return headline
    
    # Strategy 3: Look for elements with 'bodyLarge' class
    headline_elem = card.find(['div', 'span', 'h1', 'h2', 'h3', 'h4', 'p'], 
                             class_=re.compile(r'.*bodyLarge.*'))
    if headline_elem:
        headline = headline_elem.get_text(strip=True)
        if headline and len(headline) > 20:  # Assume headlines are substantial
            print(f"✓ Found headline with 'bodyLarge' class: {headline[:60]}...")
            return headline
    
    # Strategy 4: Look for common headline patterns in class names
    common_headline_patterns = [
        re.compile(r'.*title.*', re.I),
        re.compile(r'.*headline.*', re.I),
        re.compile(r'.*header.*', re.I),
        re.compile(r'.*heading.*', re.I),
        re.compile(r'.*news.*title.*', re.I),
        re.compile(r'.*item.*title.*', re.I)
    ]
    
    for pattern in common_headline_patterns:
        headline_elem = card.find(['div', 'span', 'h1', 'h2', 'h3', 'h4', 'p', 'a'], class_=pattern)
        if headline_elem:
            headline = headline_elem.get_text(strip=True)
            if headline and len(headline) > 20:
                print(f"✓ Found headline with pattern {pattern.pattern}: {headline[:60]}...")
                return headline
    
    # Strategy 5: Look for elements with substantial text (likely headlines)
    substantial_text_elements = []
    for elem in all_children:
        text = elem.get_text(strip=True)
        # Consider elements with substantial text that could be headlines
        if (len(text) > 30 and len(text) < 200 and 
            not text.lower().startswith(('read more', 'view', 'click', 'ago', 'mins', 'hours', 'days', 'by ', 'source:', 'published'))):
            substantial_text_elements.append((elem, text))
    
    if substantial_text_elements:
        print(f"Found {len(substantial_text_elements)} elements with substantial text:")
        for i, (elem, text) in enumerate(substantial_text_elements):
            classes = elem.get('class', [])
            print(f"  {i+1}. Classes: {classes}")
            print(f"     Text: '{text[:100]}{'...' if len(text) > 100 else ''}'")
        
        # Use the first substantial text element as headline
        headline = substantial_text_elements[0][1]
        print(f"✓ Using first substantial text as headline: {headline[:60]}...")
        return headline
    
    # Strategy 6: Debug - print all elements with relevant classes
    print("Debug: Elements with 'mnc671BoxItemTitle' class:")
    title_elements = card.find_all(class_=re.compile(r'.*mnc671BoxItemTitle.*'))
    for i, elem in enumerate(title_elements):
        classes = elem.get('class', [])
        text = elem.get_text(strip=True)
        print(f"  {i+1}. Classes: {classes}")
        print(f"     Text: '{text[:100]}...' (length: {len(text)})")
        if text and len(text) > 20:
            print(f"✓ Using element {i+1} as headline")
            return text
    
    print("Debug: Elements with 'bodyLarge' class:")
    large_elements = card.find_all(class_=re.compile(r'.*bodyLarge.*'))
    for i, elem in enumerate(large_elements):
        classes = elem.get('class', [])
        text = elem.get_text(strip=True)
        print(f"  {i+1}. Classes: {classes}")
        print(f"     Text: '{text[:100]}...' (length: {len(text)})")
        if text and len(text) > 20:
            print(f"✓ Using element {i+1} as headline")
            return text
    
    # Strategy 7: Last resort - any text that looks like a headline
    all_text_by_length = []
    for elem in all_children:
        text = elem.get_text(strip=True)
        if text and len(text) > 20:
            all_text_by_length.append((len(text), text, elem))
    
    # Sort by text length, prefer medium-length text (likely headlines)
    all_text_by_length.sort(key=lambda x: abs(x[0] - 80))  # Prefer text around 80 characters
    
    if all_text_by_length:
        print("All meaningful text elements (sorted by likely headline length):")
        for i, (length, text, elem) in enumerate(all_text_by_length[:5]):
            classes = elem.get('class', [])
            print(f"  {i+1}. Length: {length}, Classes: {classes}")
            print(f"     Text: '{text[:100]}{'...' if len(text) > 100 else ''}'")
        
        # Use the most likely headline
        best_text = all_text_by_length[0][1]
        print(f"✓ Using most likely headline: {best_text[:60]}...")
        return best_text
    
    print("✗ No headline found for this card")
    return None

def scrape_groww_news():
    """
    Scrapes news from Groww for Adani Enterprises using Selenium and saves to CSV
    """
    
    # URL to scrape
    url = "https://groww.in/stocks/adani-enterprises-ltd/market-news"
    
    print("Setting up Chrome driver...")
    driver = setup_driver()
    
    if not driver:
        return
    
    try:
        print("Loading Groww page...")
        driver.get(url)
        
        # Wait for the page to load
        print("Waiting for page to load...")
        time.sleep(8)  # Increased wait time
        
        # Try to wait for specific elements to load
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[class*='mnc671Box']"))
            )
            print("Page elements detected, proceeding with scraping...")
        except TimeoutException:
            print("Timeout waiting for elements, but continuing anyway...")
        
        # Get page source and parse with BeautifulSoup
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Save page source for debugging
        with open('groww_page_debug.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())
        print("Page source saved to 'groww_page_debug.html' for debugging")
        
        # Find news cards with the specific pattern
        print("Looking for news cards...")
        news_cards = soup.find_all('div', class_=re.compile(r'.*mnc671Box.*'))
        
        if not news_cards:
            print("No news cards found with 'mnc671Box' pattern. Trying alternative patterns...")
            
            # Try alternative patterns
            alt_patterns = [
                re.compile(r'.*news.*card.*', re.I),
                re.compile(r'.*card.*', re.I),
                re.compile(r'.*item.*', re.I),
                re.compile(r'.*box.*', re.I)
            ]
            
            for pattern in alt_patterns:
                cards = soup.find_all('div', class_=pattern)
                if cards:
                    news_cards = cards
                    print(f"Found {len(cards)} cards using pattern: {pattern.pattern}")
                    break
        
        if not news_cards:
            print("No news cards found. Checking page structure...")
            
            # Print some sample div elements for debugging
            all_divs = soup.find_all('div')[:20]  # First 20 divs
            print("Sample div elements found:")
            for i, div in enumerate(all_divs):
                classes = div.get('class', [])
                if classes:
                    print(f"  {i+1}. Classes: {classes}")
            
            return
        
        print(f"Found {len(news_cards)} potential news cards")
        
        # Calculate the date 90 days ago
        ninety_days_ago = datetime.now() - timedelta(days=90)
        
        # List to store news data
        news_data = []
        filtered_count = 0
        processed_count = 0
        
        for i, card in enumerate(news_cards):
            try:
                print(f"\n=== Processing card {i+1}/{len(news_cards)} ===")
                
                # Find headline using enhanced function
                headline = find_headline_in_card(card, i)
                
                if not headline:
                    print(f"Skipping card {i+1} - no headline found")
                    continue
                
                # Find date with enhanced patterns
                date_str = None
                
                # Strategy 1: Look for time elements with title attribute
                time_elements = card.find_all('time')
                for time_elem in time_elements:
                    if time_elem.get('title'):
                        date_str = time_elem.get('title')
                        print(f"Found date from time element: {date_str}")
                        break
                
                # Strategy 2: Look for date in various container classes
                if not date_str:
                    date_patterns = [
                        'col l12 mnc671BoxHeaderText bodyBase',
                        'mnc671BoxHeaderText',
                        re.compile(r'.*HeaderText.*', re.I),
                        re.compile(r'.*date.*', re.I),
                        re.compile(r'.*time.*', re.I)
                    ]
                    
                    for pattern in date_patterns:
                        date_container = card.find('div', class_=pattern)
                        if date_container:
                            # Check for time element inside
                            time_elem = date_container.find('time')
                            if time_elem and time_elem.get('title'):
                                date_str = time_elem.get('title')
                                print(f"Found date from container: {date_str}")
                                break
                            
                            # Check text content for date patterns
                            text = date_container.get_text(strip=True)
                            date_match = re.search(r'\d{4}-\d{2}-\d{2}', text)
                            if date_match:
                                date_str = date_match.group(0) + "T00:00:00"
                                print(f"Found date from text: {date_str}")
                                break
                        
                        if date_str:
                            break
                
                if not date_str:
                    print(f"Could not find date for card {i+1}, skipping...")
                    continue
                
                try:
                    # Parse the date
                    if 'T' in date_str:
                        try:
                            news_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                        except:
                            # Extract just the date part
                            date_part = date_str.split('T')[0]
                            news_date = datetime.strptime(date_part, '%Y-%m-%d')
                    else:
                        news_date = datetime.strptime(date_str, '%Y-%m-%d')
                    
                    # Check if the news is within the last 90 days
                    if news_date.date() < ninety_days_ago.date():
                        filtered_count += 1
                        print(f"Filtered out (too old): {news_date.strftime('%d-%m-%Y')}")
                        continue
                    
                    # Format date as DD-MM-YYYY
                    formatted_date = news_date.strftime('%d-%m-%Y')
                    
                except ValueError as e:
                    print(f"Error parsing date '{date_str}': {e}")
                    continue
                
                # Store the news data
                news_data.append({
                    'headline': headline,
                    'date': formatted_date,
                    'original_date': date_str
                })
                
                processed_count += 1
                print(f"✓ Successfully processed: {formatted_date} - {headline[:60]}...")
                
            except Exception as e:
                print(f"Error processing card {i+1}: {e}")
                continue
        
        print(f"\n=== SCRAPING SUMMARY ===")
        print(f"Total cards found: {len(news_cards)}")
        print(f"Successfully processed: {processed_count}")
        print(f"Filtered out (older than 90 days): {filtered_count}")
        print(f"Final news items: {len(news_data)}")
        
        if not news_data:
            print("No news data found within the last 90 days")
            return
        
        # Sort news by date (newest first)
        news_data.sort(key=lambda x: datetime.strptime(x['date'], '%d-%m-%Y'), reverse=True)
        
        # Save to CSV
        csv_filename = 'grWebScraper.csv'
        
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['headline', 'date']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write header
            writer.writeheader()
            
            # Write news data
            for item in news_data:
                writer.writerow({
                    'headline': item['headline'],
                    'date': item['date']
                })
        
        print(f"\n✓ Successfully saved {len(news_data)} news items to '{csv_filename}'")
        
        # Display first 5 news items as preview
        print("\nPreview of scraped data:")
        print("=" * 80)
        for i, item in enumerate(news_data[:5]):
            print(f"{i+1}. Date: {item['date']}")
            print(f"   Headline: {item['headline']}")
            print("-" * 80)
        
        if len(news_data) > 5:
            print(f"... and {len(news_data) - 5} more items")
            
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        
        # Save page source for debugging
        try:
            with open('groww_debug_error.html', 'w', encoding='utf-8') as f:
                f.write(driver.page_source)
            print("Error debug page source saved to 'groww_debug_error.html'")
        except:
            pass
    
    finally:
        driver.quit()

def main():
    print("Enhanced Groww News Scraper")
    print("==========================")
    print("Scraping news from Adani Enterprises on Groww...")
    print("Only collecting news from the past 90 days")
    print("Enhanced headline detection for 'mnc671BoxItemTitle bodyLarge' class")
    print()
    
    scrape_groww_news()

if __name__ == "__main__":
    main()