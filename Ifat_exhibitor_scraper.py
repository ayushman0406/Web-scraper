"""
IFAT Saudi Arabia 2026 Exhibitor Scraper - FIXED VERSION
Works with the actual page structure
"""

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.chrome.options import Options
import re

def setup_driver():
    """Setup Chrome driver with appropriate options"""
    chrome_options = Options()
    # Remove headless for debugging - you can add it back later
    # chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Suppress error messages
    chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def extract_exhibitor_from_html(driver):
    """Extract all exhibitors from current page using page_source"""
    exhibitors_data = []
    
    try:
        # Get page source after JavaScript has loaded
        page_source = driver.page_source
        
        # Use BeautifulSoup to parse
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # Find all exhibitor cards - they contain h5 with company name
        exhibitor_cards = soup.find_all('div', class_=['col-md-3', 'col-sm-4', 'col-xs-6'])
        
        print(f"  Found {len(exhibitor_cards)} potential exhibitor cards")
        
        for card in exhibitor_cards:
            try:
                # Find company name (h5 > a)
                name_elem = card.find('h5')
                if not name_elem:
                    continue
                    
                name_link = name_elem.find('a')
                if not name_link:
                    continue
                    
                company_name = name_link.text.strip()
                
                # Find stand number (h6)
                stand_elem = card.find('h6')
                stand_number = stand_elem.text.strip() if stand_elem else "Not specified"
                
                # Get all text from the card
                card_text = card.get_text('\n', strip=True)
                lines = [line for line in card_text.split('\n') if line.strip()]
                
                # Country is typically the last line
                country = "Not specified"
                if len(lines) > 0:
                    # Look for country (after stand number)
                    for line in reversed(lines):
                        if line and line != company_name and not line.startswith('Stand'):
                            country = line.strip()
                            break
                
                exhibitor_data = {
                    'Company Name': company_name,
                    'Country': country,
                    'Stand Number': stand_number,
                    'Industry': 'To be determined'
                }
                
                exhibitors_data.append(exhibitor_data)
                
            except Exception as e:
                continue
        
        return exhibitors_data
        
    except Exception as e:
        print(f"    Error extracting from HTML: {e}")
        return []

def scrape_exhibitors(url, max_pages=None):
    """Scrape all exhibitors from the website"""
    print("Initializing Chrome driver...")
    driver = setup_driver()
    all_exhibitors = []
    
    try:
        print(f"Loading website: {url}")
        driver.get(url)
        
        # Wait for page to load - wait for any exhibitor card
        print("Waiting for page to load...")
        wait = WebDriverWait(driver, 30)
        
        # Wait for the main content area
        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, 'h5')))
            print("Page loaded successfully!")
        except TimeoutException:
            print("Timeout waiting for page to load")
            return []
        
        # Give extra time for JavaScript
        time.sleep(5)
        
        page_num = 1
        
        while True:
            print(f"\n{'='*60}")
            print(f"Processing Page {page_num}")
            print(f"{'='*60}")
            
            # Extract exhibitors from current page
            exhibitors = extract_exhibitor_from_html(driver)
            
            if exhibitors:
                for idx, exhibitor in enumerate(exhibitors, 1):
                    all_exhibitors.append(exhibitor)
                    print(f"  [{len(all_exhibitors)}] {exhibitor['Company Name']} - {exhibitor['Country']}")
            else:
                print("  No exhibitors found on this page")
            
            # Check if we should continue
            if max_pages and page_num >= max_pages:
                print(f"\nReached maximum pages limit ({max_pages})")
                break
            
            # Try to find and click next page
            try:
                # Look for pagination - the » button
                next_buttons = driver.find_elements(By.LINK_TEXT, '»')
                
                if not next_buttons:
                    print("\nNo next button found - reached last page")
                    break
                
                next_button = next_buttons[0]
                
                # Check if button is disabled
                button_class = next_button.get_attribute('class') or ''
                if 'disabled' in button_class:
                    print("\nNext button is disabled - reached last page")
                    break
                
                # Scroll into view and click
                driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                time.sleep(1)
                driver.execute_script("arguments[0].click();", next_button)
                
                print("  → Navigating to next page...")
                time.sleep(5)  # Wait for new page to load
                page_num += 1
                
            except (NoSuchElementException, StaleElementReferenceException) as e:
                print(f"\nNo more pages to navigate: {e}")
                break
            except Exception as e:
                print(f"\nError navigating to next page: {e}")
                break
        
        print(f"\n{'='*60}")
        print(f"Total exhibitors scraped: {len(all_exhibitors)}")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"Error during scraping: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()
    
    return all_exhibitors

def export_to_excel(data, filename='ifat_saudi_arabia_2026_exhibitors.xlsx'):
    """Export scraped data to Excel with comprehensive formatting"""
    if not data:
        print("No data to export!")
        return
    
    print(f"\nPreparing Excel export...")
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Clean up data
    df['Country'] = df['Country'].str.strip()
    df['Company Name'] = df['Company Name'].str.strip()
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['Company Name', 'Country'], keep='first')
    
    print(f"After removing duplicates: {len(df)} unique exhibitors")
    
    with pd.ExcelWriter(filename, engine='xlsxwriter') as writer:
        # Main sheet with all data
        df.to_excel(writer, sheet_name='All Exhibitors', index=False)
        
        # Country analysis
        country_summary = df['Country'].value_counts().reset_index()
        country_summary.columns = ['Country', 'Number of Exhibitors']
        country_summary.to_excel(writer, sheet_name='By Country', index=False)
        
        # Create sheets for top countries
        print("Creating country-specific sheets...")
        top_countries = df['Country'].value_counts().head(15).index
        
        for country in top_countries:
            try:
                country_df = df[df['Country'] == country].copy()
                # Excel sheet names max 31 characters
                sheet_name = country[:30] if len(country) > 30 else country
                country_df.to_excel(writer, sheet_name=sheet_name, index=False)
            except Exception as e:
                print(f"  Could not create sheet for {country}: {e}")
        
        # Formatting
        workbook = writer.book
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })
        
        # Apply formatting to all sheets
        for sheet_name in writer.sheets:
            worksheet = writer.sheets[sheet_name]
            
            # Set column widths
            worksheet.set_column('A:A', 50)  # Company Name
            worksheet.set_column('B:B', 25)  # Country
            worksheet.set_column('C:C', 20)  # Stand Number
            worksheet.set_column('D:D', 35)  # Industry
            
            # Add autofilter
            if sheet_name == 'All Exhibitors':
                worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)
    
    print(f"\n{'='*60}")
    print(f"✓ Excel file created: {filename}")
    print(f"{'='*60}")
    print(f"\nData Summary:")
    print(f"  • Total Companies: {len(df)}")
    print(f"  • Countries Represented: {df['Country'].nunique()}")
    print(f"\nTop 10 Countries by Exhibitor Count:")
    print(df['Country'].value_counts().head(10).to_string())
    print(f"\n{'='*60}")

def main():
    """Main execution"""
    url = "https://exhibitors.ifat-saudiarabia.com/ifat-saudi-arabia-2026/Exhibitor"
    
    print("="*60)
    print("IFAT Saudi Arabia 2026 - Exhibitor Scraper")
    print("="*60)
    print("\nThis scraper will:")
    print("  1. Load the exhibitor listing page")
    print("  2. Extract company name, country, and stand number")
    print("  3. Navigate through all pages")
    print("  4. Export to Excel with country breakdowns")
    print("="*60)
    
    # Configuration
    MAX_PAGES = None  # Set to a number for testing (e.g., 2), None for all pages
    
    print(f"\nConfiguration: {'Test Mode (2 pages)' if MAX_PAGES == 2 else 'Full Scrape (All pages)'}")
    print("="*60)
    
    # Install beautifulsoup4 if not available
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        print("\nInstalling required package: beautifulsoup4...")
        import subprocess
        subprocess.check_call(['pip', 'install', 'beautifulsoup4', 'lxml'])
        from bs4 import BeautifulSoup
    
    # Scrape the data
    exhibitors = scrape_exhibitors(url, max_pages=MAX_PAGES)
    
    if exhibitors:
        # Export to Excel
        export_to_excel(exhibitors)
        print("\n✓ Scraping completed successfully!")
        print("\nYour Excel file is ready for the event.")
        print("Tips:")
        print("  • Sort by Stand Number to plan your route")
        print("  • Filter by Country to focus on specific regions")
        print("  • Use the country-specific sheets for detailed planning")
    else:
        print("\n✗ No data was scraped.")
        print("Troubleshooting:")
        print("  1. Check if the website is accessible in your browser")
        print("  2. Make sure Chrome browser is up to date")
        print("  3. Try running the script again (sometimes helps)")
        print("  4. Check your internet connection")

if __name__ == "__main__":
    main()