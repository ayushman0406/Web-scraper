# QUICK START GUIDE
## IFAT Saudi Arabia 2026 Exhibitor Scraper

### Choose Your Script

**1. Basic Scraper (Recommended for most users)**
```bash
python ifat_exhibitor_scraper.py
```
- Fast and reliable
- Gets: Name, Country, Stand Number
- Creates organized Excel file

**2. Alternative Scraper (Lightweight)**
```bash
python ifat_exhibitor_scraper_alt.py
```
- Lighter, no ChromeDriver needed
- Same basic data as #1
- Good if Selenium has issues

**3. Enhanced Scraper (Most detailed)**
```bash
python ifat_exhibitor_scraper_enhanced.py
```
- Visits each exhibitor page
- Gets: Industry categories, descriptions, websites
- Much slower (for 442 exhibitors: ~30-60 minutes)

### Quick Setup

**Step 1: Install Python packages**
```bash
pip install -r requirements.txt
```

**Step 2: Run the scraper**
```bash
python ifat_exhibitor_scraper.py
```

**Step 3: Open the Excel file**
The script creates: `ifat_saudi_arabia_2026_exhibitors.xlsx`

### What You Get

**Excel Sheets:**
- **All Exhibitors** - Complete list (442 exhibitors)
- **Country Summary** - Count per country
- **Saudi Arabia, UAE, Germany, etc.** - Individual country sheets
- **Industry Summary** - By sector (if enhanced version used)

**Data Columns:**
- Company Name
- Country
- Stand Number
- Industry (basic in simple version, detailed in enhanced)

### Troubleshooting

**"No module named selenium"**
```bash
pip install selenium
```

**"ChromeDriver error"**
```bash
pip install webdriver-manager
```

**Only getting first page**
- Use the Selenium version (ifat_exhibitor_scraper.py)
- Check internet connection

**Want to test first?**
Edit the script, change:
```python
exhibitors = scrape_exhibitors(url, max_pages=2)  # Test with 2 pages only
```

### Tips for Event Planning

1. **Before the event:**
   - Filter Excel by your target countries
   - Highlight companies you want to visit
   - Note their stand numbers

2. **Create your route:**
   - Sort by Hall/Stand Number
   - Plan logical walking path
   - Group nearby stands

3. **Research companies:**
   - Use company names to find websites
   - Prepare questions
   - Schedule meetings in advance

4. **At the event:**
   - Bring printed list on tablet
   - Check off companies as you visit
   - Add notes in Excel

### Event Info
- **Dates:** January 26-28, 2026
- **Location:** Riyadh Front Exhibition & Conference Center
- **Website:** https://www.ifat-saudiarabia.com/

### Need Help?
1. Check README.md for full documentation
2. Verify all files are in same folder
3. Make sure Python 3.8+ is installed
4. Try alternative scraper if one doesn't work

---
Good luck at the exhibition! 🎯