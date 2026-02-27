# IFAT Saudi Arabia 2026 Exhibitor Scraper

This tool scrapes exhibitor data from the IFAT Saudi Arabia 2026 exhibition website and exports it to Excel format, organized by country and industry.

## Event Details
- **Event:** IFAT Saudi Arabia 2026
- **Date:** 26-28 January 2026
- **Location:** Riyadh Front Exhibition & Conference Center

## Features

- ✓ Scrapes all exhibitor information from the website
- ✓ Exports to Excel (.xlsx) format
- ✓ Organizes data by country and industry
- ✓ Creates separate sheets for each country
- ✓ Generates summary statistics
- ✓ Includes company name, country, stand number, and industry

## Output Structure

The Excel file will contain:
1. **All Exhibitors** - Complete list with all data
2. **Country Summary** - Count of exhibitors per country
3. **Individual Country Sheets** - Separate sheets for top 15 countries
4. **Industry Summary** - Classification by industry sector

### Columns
- **Company Name** - Full exhibitor name
- **Country** - Country of origin
- **Stand Number** - Exhibition stand location
- **Industry** - Industry category/sector

## Prerequisites

### System Requirements
- Python 3.8 or higher
- Google Chrome browser (for Selenium version)
- ChromeDriver (for Selenium version)

### Python Packages
Install required packages using:

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install selenium pandas openpyxl xlsxwriter requests-html beautifulsoup4 lxml
```

## Installation

1. **Clone or download the files:**
   - `ifat_exhibitor_scraper.py` (Selenium version - more reliable)
   - `ifat_exhibitor_scraper_alt.py` (requests-html version - lighter)
   - `requirements.txt`
   - `README.md`

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **For Selenium version, install ChromeDriver:**
   
   **Option A - Automatic (Recommended):**
   ```bash
   pip install webdriver-manager
   ```
   Then modify the script to use:
   ```python
   from webdriver_manager.chrome import ChromeDriverManager
   driver = webdriver.Chrome(ChromeDriverManager().install())
   ```
   
   **Option B - Manual:**
   - Download ChromeDriver from: https://chromedriver.chromium.org/
   - Match your Chrome browser version
   - Add to system PATH or place in script directory

## Usage

### Method 1: Selenium Version (Recommended)

```bash
python ifat_exhibitor_scraper.py
```

**Advantages:**
- More reliable for JavaScript-heavy sites
- Better pagination handling
- Can scrape all pages automatically

**Note:** Runs in headless mode (no browser window). Remove `--headless` argument in code to see browser.

### Method 2: Requests-HTML Version (Lighter)

```bash
python ifat_exhibitor_scraper_alt.py
```

**Advantages:**
- Lighter weight
- Faster setup
- No ChromeDriver needed

**Limitations:**
- May have issues with complex JavaScript
- Might only scrape first page

## Configuration

### Limit Pages (for testing)
To scrape only a few pages for testing, edit the script:

```python
# In main() function, change:
exhibitors = scrape_exhibitors(url, max_pages=2)  # Scrape only 2 pages
# To:
exhibitors = scrape_exhibitors(url, max_pages=None)  # Scrape all pages
```

### Output Filename
Change the output filename by modifying:

```python
export_to_excel(exhibitors, filename='your_custom_name.xlsx')
```

## Output File

The script generates: `ifat_saudi_arabia_2026_exhibitors.xlsx`

### Sheet Structure:
1. **All Exhibitors**: Complete dataset
2. **Country Summary**: Exhibitor count by country
3. **Saudi Arabia**, **UAE**, **Germany**, etc.: Individual country sheets
4. **Industry Summary**: Classification by sector (when available)

## Data Available

Based on the website structure, the scraper collects:
- ✓ Company/Exhibitor Name
- ✓ Country
- ✓ Stand Number
- ⚠ Industry Categories (requires additional processing)

### Getting Industry Data

The main listing page doesn't always show industry categories. To get this data:

**Option 1 - Manual via Website:**
1. Use the industry filters on the website
2. Export results for each industry category

**Option 2 - Enhanced Scraping:**
The script includes a `get_exhibitor_details()` function that can visit individual exhibitor pages to extract categories. This requires:
- More time (visits each exhibitor page)
- Modify the main loop to call this function
- Uncomment the detailed scraping section

**Option 3 - Use Website Filters:**
The website has these industry filters:
- Air pollution control and noise reduction
- Decontamination of old sites / soil treatment
- Digitalization Water
- Energy efficiency technologies
- Environment management and services
- Generating energy from waste materials
- Hydraulic engineering and well construction
- Measuring, control and laboratory technology
- Mechanical engineering
- Science, research, technology transfer
- Solid waste management and recycling
- Water and sewage treatment
- Water supply and sewerage systems

## Troubleshooting

### Problem: No data scraped
**Solutions:**
1. Check internet connection
2. Verify website is accessible
3. Try alternative scraper version
4. Check if website structure changed

### Problem: Selenium ChromeDriver error
**Solutions:**
1. Install webdriver-manager: `pip install webdriver-manager`
2. Update Chrome browser to latest version
3. Download matching ChromeDriver manually
4. Use requests-html version instead

### Problem: Only first page scraped
**Solutions:**
1. Use Selenium version (better pagination)
2. Increase sleep/wait times in script
3. Check if "Next" button selector changed

### Problem: Missing industry data
**Solutions:**
1. Use website filters to categorize manually
2. Enable detailed scraping (visits each exhibitor page)
3. Cross-reference with exhibitor websites

## Legal & Ethical Considerations

- ✓ Use responsibly and respect website terms of service
- ✓ Implement rate limiting (included in script)
- ✓ Data is for personal event planning use
- ✓ Don't overload the server with requests
- ✓ Respect robots.txt guidelines

## Tips for Event Planning

Once you have the Excel file:

1. **Country Analysis:**
   - Use the Country Summary sheet
   - Filter by your target countries
   - Identify regional clusters

2. **Stand Mapping:**
   - Sort by Stand Number
   - Plan your route through halls
   - Group nearby exhibitors

3. **Pre-Event Research:**
   - Use company names to research online
   - Prepare meeting requests
   - Schedule appointments

4. **Categorization:**
   - Use Excel filters to organize by industry
   - Create custom categories based on your interests
   - Add notes column for priorities

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Verify all prerequisites are installed
3. Try both scraper versions
4. Check website is still using same structure

## Updates

The website structure may change. If scraper stops working:
1. Inspect the website HTML structure
2. Update CSS selectors in the code
3. Adjust the data extraction logic

## License

This tool is for personal use. Respect the exhibition website's terms of service.

---

**Created for:** IFAT Saudi Arabia 2026 Event Planning  
**Last Updated:** January 2026  
**Website:** https://exhibitors.ifat-saudiarabia.com/