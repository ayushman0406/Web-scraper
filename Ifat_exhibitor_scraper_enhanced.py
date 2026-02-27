"""
IFAT Saudi Arabia 2026 Exhibitor Scraper - ENHANCED WORKING VERSION
Extracts industry/category from company names and descriptions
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

def detect_industry_from_name(company_name):
    """
    Detect industry/category from company name using keyword matching
    Returns list of detected industries
    """
    company_name_lower = company_name.lower()
    detected_industries = []
    
    # Define industry keywords
    industry_keywords = {
        'Water & Sewage Treatment': [
            'water', 'aqua', 'hydraulic', 'sewage', 'wastewater', 
            'desalination', 'filtration', 'pipeline', 'pump', 'valve'
        ],
        'Environmental Services': [
            'environmental', 'environment', 'eco', 'green', 'sustainable',
            'sustainability', 'estedama', 'ecwm'
        ],
        'Waste Management & Recycling': [
            'waste', 'recycling', 'recycle', 'disposal', 'sanitation',
            'collection', 'cleantech', 'refuse'
        ],
        'Engineering & Contracting': [
            'engineering', 'contracting', 'contractor', 'construction',
            'projects', 'technical', 'technology', 'tech', 'industrial'
        ],
        'Equipment & Machinery': [
            'equipment', 'machinery', 'machine', 'tools', 'factory',
            'manufacturing', 'factory', 'systems', 'solutions'
        ],
        'Trading & Supply': [
            'trading', 'trade', 'supply', 'supplier', 'distribution',
            'distributor', 'import', 'export', 'company', 'co.', 'corp'
        ],
        'Measurement & Testing': [
            'laboratory', 'testing', 'measurement', 'monitoring',
            'instruments', 'sensors', 'analytics', 'control'
        ],
        'Energy & Power': [
            'energy', 'power', 'solar', 'renewable', 'electric',
            'generation', 'efficiency'
        ],
        'Chemical & Treatment': [
            'chemical', 'treatment', 'polymer', 'coating', 'process'
        ],
        'Government & Authority': [
            'authority', 'government', 'ministry', 'fund', 'national',
            'municipal', 'public'
        ]
    }
    
    # Check each industry category
    for industry, keywords in industry_keywords.items():
        for keyword in keywords:
            if keyword in company_name_lower:
                if industry not in detected_industries:
                    detected_industries.append(industry)
                break  # Found match in this category, move to next
    
    # If no industry detected, assign based on company structure
    if not detected_industries:
        if any(word in company_name_lower for word in ['ltd', 'llc', 'limited', 'company', 'co.']):
            detected_industries.append('General Trading & Services')
        else:
            detected_industries.append('Other')
    
    return detected_industries

def extract_website_from_detail_page(driver, detail_url, company_name):
    """
    Visit exhibitor detail page to extract website URL
    Returns website URL or empty string
    """
    if not detail_url:
        return ''
    
    try:
        # Save current URL to return to
        current_url = driver.current_url
        
        # Navigate to detail page
        driver.get(detail_url)
        time.sleep(2)  # Wait for page to load
        
        # Try multiple methods to find website
        website = ''
        
        # Method 1: Look for links with common website patterns
        try:
            links = driver.find_elements(By.TAG_NAME, 'a')
            for link in links:
                href = link.get_attribute('href')
                if href:
                    # Filter for actual company websites (exclude internal links)
                    if any(domain in href.lower() for domain in ['.com', '.net', '.org', '.sa', '.ae', '.co']):
                        if 'ifat-saudiarabia.com' not in href and 'dmgevents.com' not in href:
                            # Check if it's not a social media link
                            if not any(social in href.lower() for social in ['facebook', 'twitter', 'linkedin', 'instagram', 'youtube']):
                                website = href
                                break
        except:
            pass
        
        # Method 2: Look for website in contact information
        if not website:
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # Look for elements that might contain website
                text_elements = soup.find_all(['p', 'div', 'span', 'td'])
                for elem in text_elements:
                    text = elem.get_text()
                    # Look for website patterns in text
                    if 'www.' in text.lower() or '.com' in text.lower() or '.net' in text.lower():
                        # Extract URL using regex
                        import re
                        url_pattern = r'(https?://[^\s]+|www\.[^\s]+|\b[a-zA-Z0-9-]+\.(com|net|org|sa|ae|co)[^\s]*)'
                        matches = re.findall(url_pattern, text)
                        if matches:
                            if isinstance(matches[0], tuple):
                                website = matches[0][0]
                            else:
                                website = matches[0]
                            if not website.startswith('http'):
                                website = 'http://' + website
                            break
            except:
                pass
        
        return website
        
    except Exception as e:
        return ''

def extract_exhibitor_from_html(driver):
    """Extract all exhibitors from current page using page_source"""
    exhibitors_data = []
    
    try:
        # Get page source after JavaScript has loaded
        page_source = driver.page_source
        
        # Use BeautifulSoup to parse
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # Find all exhibitor cards
        exhibitor_cards = soup.find_all('div', class_=['col-md-3', 'col-sm-4', 'col-xs-6'])
        
        print(f"  Found {len(exhibitor_cards)} exhibitor cards")
        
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
                detail_url = name_link.get('href', '')
                
                # Find stand number (h6)
                stand_elem = card.find('h6')
                stand_number = stand_elem.text.strip() if stand_elem else "Not specified"
                
                # Get all text from the card
                card_text = card.get_text('\n', strip=True)
                lines = [line for line in card_text.split('\n') if line.strip()]
                
                # Country is typically the last line
                country = "Not specified"
                if len(lines) > 0:
                    for line in reversed(lines):
                        if line and line != company_name and not line.startswith('Stand'):
                            country = line.strip()
                            break
                
                # Detect industry from company name
                industries = detect_industry_from_name(company_name)
                industry_str = ', '.join(industries)
                
                exhibitor_data = {
                    'Company Name': company_name,
                    'Country': country,
                    'Stand Number': stand_number,
                    'Industry': industry_str,
                    'Primary Industry': industries[0] if industries else 'Other',
                    'Website': '',  # Will be populated if we fetch details
                    'Detail URL': detail_url
                }
                
                exhibitors_data.append(exhibitor_data)
                
            except Exception as e:
                continue
        
        return exhibitors_data
        
    except Exception as e:
        print(f"    Error extracting from HTML: {e}")
        return []

def scrape_exhibitors(url, max_pages=None, fetch_websites=False):
    """Scrape all exhibitors from the website"""
    print("Initializing Chrome driver...")
    driver = setup_driver()
    all_exhibitors = []
    
    try:
        print(f"Loading website: {url}")
        driver.get(url)
        
        # Wait for page to load
        print("Waiting for page to load...")
        wait = WebDriverWait(driver, 30)
        
        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, 'h5')))
            print("✓ Page loaded successfully!")
        except TimeoutException:
            print("✗ Timeout waiting for page to load")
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
                    # Optionally fetch website from detail page
                    if fetch_websites and exhibitor.get('Detail URL'):
                        print(f"  [{len(all_exhibitors) + 1:3d}] Fetching details: {exhibitor['Company Name'][:40]:40s}...", end='')
                        website = extract_website_from_detail_page(driver, exhibitor['Detail URL'], exhibitor['Company Name'])
                        exhibitor['Website'] = website
                        # Return to listing page
                        driver.get(url if page_num == 1 else url)
                        # Navigate to correct page if not page 1
                        if page_num > 1:
                            for _ in range(page_num - 1):
                                try:
                                    next_button = driver.find_element(By.LINK_TEXT, '»')
                                    driver.execute_script("arguments[0].click();", next_button)
                                    time.sleep(2)
                                except:
                                    break
                        time.sleep(3)
                        print(f" {'✓' if website else '✗'}")
                    else:
                        print(f"  [{len(all_exhibitors) + 1:3d}] {exhibitor['Company Name'][:45]:45s} | {exhibitor['Country']:20s} | {exhibitor['Primary Industry']}")
                    
                    all_exhibitors.append(exhibitor)
            else:
                print("  No exhibitors found on this page")
            
            # Check if we should continue
            if max_pages and page_num >= max_pages:
                print(f"\n✓ Reached maximum pages limit ({max_pages})")
                break
            
            # Try to find and click next page
            try:
                next_buttons = driver.find_elements(By.LINK_TEXT, '»')
                
                if not next_buttons:
                    print("\n✓ No next button found - reached last page")
                    break
                
                next_button = next_buttons[0]
                
                # Check if button is disabled
                button_class = next_button.get_attribute('class') or ''
                if 'disabled' in button_class:
                    print("\n✓ Next button is disabled - reached last page")
                    break
                
                # Scroll into view and click
                driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                time.sleep(1)
                driver.execute_script("arguments[0].click();", next_button)
                
                print("  → Navigating to next page...")
                time.sleep(5)
                page_num += 1
                
            except (NoSuchElementException, StaleElementReferenceException) as e:
                print(f"\n✓ No more pages to navigate")
                break
            except Exception as e:
                print(f"\n⚠ Error navigating to next page: {e}")
                break
        
        print(f"\n{'='*60}")
        print(f"✓ Total exhibitors scraped: {len(all_exhibitors)}")
        if fetch_websites:
            websites_found = sum(1 for e in all_exhibitors if e.get('Website'))
            print(f"✓ Websites found: {websites_found} out of {len(all_exhibitors)}")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"✗ Error during scraping: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()
    
    return all_exhibitors

def export_to_excel(data, filename='ifat_saudi_arabia_2026_exhibitors_enhanced.xlsx'):
    """Export scraped data to Excel with comprehensive formatting and analysis"""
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
        print("Creating country analysis...")
        country_summary = df['Country'].value_counts().reset_index()
        country_summary.columns = ['Country', 'Number of Exhibitors']
        country_summary.to_excel(writer, sheet_name='By Country', index=False)
        
        # Industry analysis
        print("Creating industry analysis...")
        industry_summary = df['Primary Industry'].value_counts().reset_index()
        industry_summary.columns = ['Industry', 'Number of Exhibitors']
        industry_summary.to_excel(writer, sheet_name='By Industry', index=False)
        
        # Cross-tabulation: Country vs Industry
        print("Creating country-industry matrix...")
        pivot_table = pd.crosstab(df['Country'], df['Primary Industry'], margins=True)
        pivot_table.to_excel(writer, sheet_name='Country-Industry Matrix')
        
        # Create sheets for top countries
        print("Creating country-specific sheets...")
        top_countries = df['Country'].value_counts().head(15).index
        
        for country in top_countries:
            try:
                country_df = df[df['Country'] == country].copy()
                sheet_name = country[:30] if len(country) > 30 else country
                country_df.to_excel(writer, sheet_name=sheet_name, index=False)
            except Exception as e:
                print(f"  Could not create sheet for {country}: {e}")
        
        # Create sheets for top industries
        print("Creating industry-specific sheets...")
        top_industries = df['Primary Industry'].value_counts().head(10).index
        
        for industry in top_industries:
            try:
                industry_df = df[df['Primary Industry'] == industry].copy()
                # Clean sheet name
                sheet_name = industry.replace('&', 'and').replace('/', '-')[:30]
                industry_df.to_excel(writer, sheet_name=sheet_name, index=False)
            except Exception as e:
                print(f"  Could not create sheet for {industry}: {e}")
        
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
            
            if sheet_name == 'Country-Industry Matrix':
                worksheet.set_column('A:A', 30)
                worksheet.set_column('B:Z', 12)
            else:
                # Set column widths
                worksheet.set_column('A:A', 50)  # Company Name
                worksheet.set_column('B:B', 25)  # Country
                worksheet.set_column('C:C', 20)  # Stand Number
                worksheet.set_column('D:D', 40)  # Industry
                worksheet.set_column('E:E', 30)  # Primary Industry
                worksheet.set_column('F:F', 45)  # Website
            
            # Add autofilter to data sheets
            if sheet_name in ['All Exhibitors'] + [c[:30] for c in top_countries]:
                try:
                    max_row = len(df) if sheet_name == 'All Exhibitors' else len(df[df['Country'] == sheet_name])
                    worksheet.autofilter(0, 0, max_row, len(df.columns) - 1)
                except:
                    pass
    
    print(f"\n{'='*60}")
    print(f"✓ Excel file created: {filename}")
    print(f"{'='*60}")
    print(f"\n📊 DATA SUMMARY")
    print(f"{'='*60}")
    print(f"Total Companies: {len(df)}")
    print(f"Countries Represented: {df['Country'].nunique()}")
    print(f"Industries Identified: {df['Primary Industry'].nunique()}")
    
    # Website statistics
    if 'Website' in df.columns:
        websites_found = df['Website'].notna().sum() and (df['Website'] != '').sum()
        if websites_found > 0:
            print(f"Websites Found: {websites_found} ({websites_found/len(df)*100:.1f}%)")
    
    print(f"\n🌍 TOP 10 COUNTRIES:")
    print("-" * 60)
    country_counts = df['Country'].value_counts().head(10)
    for idx, (country, count) in enumerate(country_counts.items(), 1):
        print(f"  {idx:2d}. {country:30s} - {count:3d} exhibitors")
    
    print(f"\n🏭 TOP 10 INDUSTRIES:")
    print("-" * 60)
    industry_counts = df['Primary Industry'].value_counts().head(10)
    for idx, (industry, count) in enumerate(industry_counts.items(), 1):
        print(f"  {idx:2d}. {industry:35s} - {count:3d} companies")
    
    print(f"\n{'='*60}")
    
    # Show some interesting insights
    print(f"\n💡 INSIGHTS:")
    print("-" * 60)
    
    # Largest industry per country
    top_country = df['Country'].value_counts().index[0]
    top_country_df = df[df['Country'] == top_country]
    top_industry_in_country = top_country_df['Primary Industry'].value_counts().index[0]
    print(f"  • {top_country} has the most exhibitors ({len(top_country_df)})")
    print(f"    Main industry: {top_industry_in_country}")
    
    # Most diverse country
    country_diversity = df.groupby('Country')['Primary Industry'].nunique().sort_values(ascending=False)
    most_diverse = country_diversity.index[0]
    print(f"  • Most diverse: {most_diverse} ({country_diversity.iloc[0]} different industries)")
    
    print(f"\n{'='*60}")

def main():
    """Main execution"""
    url = "https://exhibitors.ifat-saudiarabia.com/ifat-saudi-arabia-2026/Exhibitor"
    
    print("="*60)
    print("IFAT SAUDI ARABIA 2026 - ENHANCED EXHIBITOR SCRAPER")
    print("="*60)
    print("\n🎯 Features:")
    print("  • Extracts company names, countries, and stand numbers")
    print("  • Automatically detects industry from company names")
    print("  • OPTIONAL: Fetch website URLs from detail pages")
    print("  • Creates detailed Excel with multiple analysis sheets")
    print("  • Organizes by country AND industry")
    print("="*60)
    
    # Configuration
    MAX_PAGES = None  # Set to a number for testing (e.g., 2), None for all pages
    FETCH_WEBSITES = False  # Set to True to visit each exhibitor page for website
    
    if MAX_PAGES:
        print(f"\n⚠ TEST MODE: Will scrape only {MAX_PAGES} pages")
    else:
        print(f"\n✓ FULL MODE: Will scrape all pages (~442 exhibitors)")
    
    print("="*60)
    print("\n🌐 WEBSITE EXTRACTION:")
    print("-" * 60)
    print("Do you want to extract website URLs?")
    print("  • YES - Visits each exhibitor page (SLOW - ~30-60 minutes)")
    print("  • NO  - Fast scraping, no websites (RECOMMENDED - ~2-5 minutes)")
    
    user_choice = input("\nFetch websites? (yes/no) [default: no]: ").strip().lower()
    if user_choice in ['yes', 'y']:
        FETCH_WEBSITES = True
        print("\n✓ Will fetch websites (this will take longer)")
    else:
        print("\n✓ Will skip websites (faster scraping)")
    
    print("="*60)
    
    # Install beautifulsoup4 if not available
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        print("\nInstalling required package: beautifulsoup4...")
        import subprocess
        subprocess.check_call(['pip', 'install', 'beautifulsoup4', 'lxml'])
        from bs4 import BeautifulSoup
    
    input("\nPress ENTER to start scraping...")
    print("\n🚀 Starting scraper...\n")
    
    # Scrape the data
    start_time = time.time()
    exhibitors = scrape_exhibitors(url, max_pages=MAX_PAGES, fetch_websites=FETCH_WEBSITES)
    elapsed_time = time.time() - start_time
    
    if exhibitors:
        # Export to Excel
        export_to_excel(exhibitors)
        
        print(f"\n⏱ Time taken: {elapsed_time:.1f} seconds ({elapsed_time/60:.1f} minutes)")
        print("\n✅ SCRAPING COMPLETED SUCCESSFULLY!")
        print("\n📋 Your Excel file includes:")
        print("  • All Exhibitors - Complete dataset with websites")
        print("  • By Country - Summary statistics")
        print("  • By Industry - Industry breakdown")
        print("  • Country-Industry Matrix - Cross-tabulation")
        print("  • Individual sheets for top 15 countries")
        print("  • Individual sheets for top 10 industries")
        print("\n💡 TIPS FOR EVENT PLANNING:")
        print("  1. Use filters to focus on your target industries")
        print("  2. Sort by Stand Number to plan your walking route")
        print("  3. Check website column to research companies beforehand")
        print("  4. Check Country-Industry Matrix to find combinations")
        print("  5. Mark priority companies before the event")
        print("\n🎉 Good luck at IFAT Saudi Arabia 2026! 🎉")
    else:
        print("\n✗ No data was scraped.")
        print("\n🔧 TROUBLESHOOTING:")
        print("  1. Make sure you have stable internet connection")
        print("  2. Check if website is accessible in your browser")
        print("  3. Ensure Chrome is updated to latest version")
        print("  4. Try running the script again")
        print("  5. Contact support if issue persists")

if __name__ == "__main__":
    main()