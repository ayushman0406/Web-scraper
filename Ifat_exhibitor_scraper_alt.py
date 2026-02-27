"""
IFAT Saudi Arabia 2026 Exhibitor Scraper - Alternative Version
Uses requests-html for JavaScript rendering (lighter than Selenium)
"""

import pandas as pd
from requests_html import HTMLSession
import time
import re

def scrape_with_requests_html(url, max_pages=None):
    """Scrape exhibitors using requests-html"""
    print("Initializing session...")
    session = HTMLSession()
    exhibitors_data = []
    
    try:
        print(f"Loading website: {url}")
        response = session.get(url)
        
        # Render JavaScript
        print("Rendering JavaScript content (this may take a moment)...")
        response.html.render(sleep=3, timeout=20)
        
        # Extract exhibitor information
        exhibitor_cards = response.html.find('.exh-content')
        print(f"Found {len(exhibitor_cards)} exhibitors")
        
        for idx, card in enumerate(exhibitor_cards, 1):
            try:
                # Extract company name
                name_elem = card.find('h5 a', first=True)
                company_name = name_elem.text.strip() if name_elem else "Unknown"
                
                # Extract country - it's the last text element
                text_content = card.text.strip()
                lines = [line.strip() for line in text_content.split('\n') if line.strip()]
                country = lines[-1] if lines else "Not specified"
                
                # Extract stand number
                stand_elem = card.find('h6', first=True)
                stand_number = stand_elem.text.strip() if stand_elem else "Not specified"
                
                exhibitor_data = {
                    'Company Name': company_name,
                    'Country': country,
                    'Stand Number': stand_number,
                    'Industry': 'To be determined'
                }
                
                exhibitors_data.append(exhibitor_data)
                print(f"  [{idx}] {company_name} - {country}")
                
            except Exception as e:
                print(f"  Error extracting card {idx}: {e}")
                continue
        
    except Exception as e:
        print(f"Error during scraping: {e}")
    finally:
        session.close()
    
    return exhibitors_data

def get_exhibitor_details(url):
    """
    Get detailed information for a single exhibitor
    This function can be called for each exhibitor to get industry info
    """
    try:
        session = HTMLSession()
        response = session.get(url)
        response.html.render(sleep=2, timeout=15)
        
        # Extract industry/category information
        # This would depend on the detail page structure
        categories = []
        category_elements = response.html.find('.category, .industry, .sector')
        for elem in category_elements:
            categories.append(elem.text.strip())
        
        session.close()
        return categories if categories else ['General']
        
    except Exception as e:
        print(f"Error getting details from {url}: {e}")
        return ['General']

def export_to_excel(data, filename='ifat_saudi_arabia_2026_exhibitors.xlsx'):
    """Export scraped data to Excel with proper formatting"""
    if not data:
        print("No data to export!")
        return
    
    print(f"\nPreparing to export {len(data)} exhibitors...")
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Clean up country names - remove stand info if it leaked in
    df['Country'] = df['Country'].apply(lambda x: x.split('Stand')[0].strip() if 'Stand' in str(x) else x)
    
    # Create Excel writer
    with pd.ExcelWriter(filename, engine='xlsxwriter') as writer:
        # Write main sheet with all data
        df.to_excel(writer, sheet_name='All Exhibitors', index=False)
        
        # Create country summary
        print("Creating country summary...")
        country_summary = df['Country'].value_counts().reset_index()
        country_summary.columns = ['Country', 'Number of Exhibitors']
        country_summary.to_excel(writer, sheet_name='Country Summary', index=False)
        
        # Create industry summary (when available)
        if 'Industry' in df.columns and df['Industry'].notna().any():
            industry_summary = df['Industry'].value_counts().reset_index()
            industry_summary.columns = ['Industry', 'Number of Exhibitors']
            industry_summary.to_excel(writer, sheet_name='Industry Summary', index=False)
        
        # Create separate sheets for top countries
        print("Creating country-specific sheets...")
        top_countries = df['Country'].value_counts().head(15).index
        for country in top_countries:
            country_df = df[df['Country'] == country].copy()
            # Excel sheet names must be <= 31 characters
            sheet_name = country[:30] if len(country) > 30 else country
            try:
                country_df.to_excel(writer, sheet_name=sheet_name, index=False)
            except Exception as e:
                print(f"Could not create sheet for {country}: {e}")
        
        # Format the sheets
        workbook = writer.book
        
        # Define formats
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
            
            # Add filters
            worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)
    
    print(f"\n{'='*60}")
    print(f"✓ Data successfully exported to: {filename}")
    print(f"{'='*60}")
    print(f"\nExport Summary:")
    print(f"  • Total companies: {len(df)}")
    print(f"  • Countries represented: {df['Country'].nunique()}")
    print(f"\nTop 10 Countries by Exhibitor Count:")
    print(df['Country'].value_counts().head(10).to_string())
    print(f"\n{'='*60}")

def main():
    """Main execution function"""
    url = "https://exhibitors.ifat-saudiarabia.com/ifat-saudi-arabia-2026/Exhibitor"
    
    print("="*60)
    print("IFAT Saudi Arabia 2026 - Exhibitor Data Scraper")
    print("="*60)
    print("\nNote: This scraper collects exhibitor names, countries,")
    print("and stand numbers from the main listing page.")
    print("\nFor industry categories, you may need to visit individual")
    print("exhibitor pages or use the filters on the website.")
    print("="*60)
    
    # Scrape the data
    print("\nStarting scraping process...")
    exhibitors = scrape_with_requests_html(url)
    
    if exhibitors:
        # Export to Excel
        export_to_excel(exhibitors)
        
        print("\n✓ Scraping completed successfully!")
        print(f"✓ Check the Excel file for your data.")
        print("\nTip: Use Excel's filter and sort features to organize by")
        print("     country and industry for your event planning.")
    else:
        print("\n✗ No data was scraped.")
        print("  This could be due to:")
        print("  1. Website structure changed")
        print("  2. JavaScript rendering issues")
        print("  3. Network connectivity problems")
        print("\nTry using the Selenium version instead.")

if __name__ == "__main__":
    main()