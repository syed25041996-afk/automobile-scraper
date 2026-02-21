# UCAL Scraper - Complete Guide

> A beginner-friendly guide to understanding and running the UCAL scraper project.

---

## 📚 What Does This Project Do?

This project automatically downloads price files (Excel and CSV) from multiple automotive supplier portals:

- **AutoCar** - Dutch automotive parts portal
- **Materom** - Parts supplier
- **Neoparta** - European automotive parts
- **Brechmann** - German parts supplier
- **Conex** - Parts distribution
- **Technoparts** - Technical parts portal

The downloaded files contain parts data (part numbers, prices, descriptions, brands) that are used for inventory and pricing.

---

## 🗂️ Project Structure

```
UCAL Scraper/
├── utils.py              # Common functions used by all scrapers
├── extract.py            # Master runner - runs all scrapers at once
├── README.md             # You're reading this!
│
├── Source Scrapers/      # Individual scrapers for each supplier
│   ├── autobot.py
│   ├── materom.py
│   ├── neoparta.py
│   ├── brechmann.py
│   ├── conex.py
│   └── technoparts.py
│
└── runs/                 # Where downloaded files are saved
    └── {source}_run_{timestamp}/
        ├── files/        # Downloaded Excel/CSV files
        ├── screenshots/ # Debug screenshots
        └── execution_report.log  # Log file
```

---

## ⚙️ How It Works (Code Flow)

### 1. START: Master Runner (`extract.py`)

```python
# This is the entry point - it runs ALL scrapers
import autobot
import materom
# ... imports other scrapers

# For each scraper, it calls:
await module.run(headless=True)
```

### 2. SETUP: Create Directories (`utils.py`)

Each run creates a timestamped folder:
```
runs/autocar_run_2026-Feb-19_0900/
```

This keeps downloads organized by date and time.

### 3. LOGIN: Authenticate (`autobot.py` and others)

Each scraper:
1. Opens a browser (Chrome)
2. Goes to the supplier's login page
3. Enters username and password
4. Clicks login

### 4. NAVIGATE: Find Price Files

After login, the scraper:
1. Goes to the "Price Files" or "Downloads" section
2. Finds all download buttons
3. Takes a screenshot for debugging

### 5. DOWNLOAD: Save Files

For each file button:
1. Clicks the download button
2. Waits for the file to download
3. Saves it to `runs/{source}_run_{timestamp}/files/`

### 6. REPORT: Log Results

The scraper logs:
- How many files were downloaded
- Any errors that occurred
- Total time taken

---

## 🚀 How to Run (Step by Step)

### Prerequisites

You need Python installed. Install dependencies:

```bash
pip install playwright pandas openpyxl
playwright install chromium
```

### Option 1: Run All Scrapers at Once

```bash
python extract.py
```

This will run ALL scrapers sequentially. All files will be saved in timestamped folders.

### Option 2: Run a Single Scraper

```bash
# Run only AutoCar
python autobot.py

# Run only Materom
python materom.py
```

### Option 3: Run with Visible Browser (for debugging)

```bash
# In autobot.py, change:
asyncio.run(run("email", "password", headless=False))

# This opens the browser window so you can see what's happening
```

---

## 📁 Where Are My Files?

After running, check the `runs/` folder:

```
runs/
├── autobot_run_2026-Feb-19_0900/
│   ├── files/
│   │   ├── BMW_price_list.xlsx
│   │   ├── FORD_prices.csv
│   │   └── ...
│   ├── screenshots/
│   └── execution_report.log
│
├── materom_run_2026-Feb-19_0915/
│   └── ...
│
└── master_batch_run_2026-Feb-19_0900/
    └── ...
```

---

## 🔧 Common Issues & Solutions

### "ModuleNotFoundError: No module named 'playwright'"

**Solution:**
```bash
pip install playwright pandas openpyxl
```

### "Browser won't launch"

**Solution:**
```bash
playwright install chromium
```

### "Login failed" or "Can't find the download button"

**Solution:**
1. Run with `headless=False` to see the browser
2. Check the screenshots in `runs/{source}_run_*/screenshots/`
3. Check `execution_report.log` for error messages

### Files aren't downloading

**Solution:**
- Some suppliers require you to accept terms first
- Check if the website layout changed
- Look at screenshots to see what's on the page

---

## 📝 Editing Credentials

Each scraper has credentials at the bottom of the file:

```python
# In autobot.py (at the bottom)
if __name__ == "__main__":
    asyncio.run(run("your-email@example.com", "your-password", headless=False))
```

**For Materom** (in materom.py):
```python
if __name__ == "__main__":
    asyncio.run(run("materom.user", "1ZlP8DFfqtfl!", headless=False))
```

---

## 🔄 Adding a New Scraper

Want to add a new supplier? Here's how:

1. **Create a new file** (e.g., `new supplier.py`)

2. **Copy the structure from autobot.py** - it has all the common functions

3. **Change these settings** at the top:
```python
LOGIN_URL = "https://new-supplier.com/login"
EMAIL_SELECTOR = "#username"     # CSS selector for email field
PASSWORD_SELECTOR = "#password"   # CSS selector for password
LOGIN_BUTTON_SELECTOR = "#submit" # Login button selector
DOWNLOAD_BUTTON_SELECTOR = ".download-btn" # Download button
```

4. **Add to extract.py**:
```python
import new_supplier

# In the scrapers list:
("New Supplier", new_supplier),
```

5. **Run it**:
```bash
python new_supplier.py
```

---

## 📊 Understanding the Logs

The `execution_report.log` file shows:

```
[2026-02-19 09:00:15] INFO: --- STARTING SCRAPER: autobot_run_2026-Feb-19_0900 ---
[2026-02-19 09:00:16] INFO: ACTION: Navigating to Login
[2026-02-19 09:00:20] INFO: LOGIN STATUS: 200
[2026-02-19 09:00:21] INFO: ACTION: Navigating to Price Files
[2026-02-19 09:00:25] INFO: FILES FOUND: 25
[2026-02-19 09:00:30] INFO: DOWNLOADED (1/25): BMW_prices.xlsx
[2026-02-19 09:00:35] INFO: DOWNLOADED (2/25): FORD_prices.xlsx
...
[2026-02-19 09:05:00] INFO: --- FINAL REPORT ---
[2026-02-19 09:05:00] INFO: Duration: 0:04:45
[2026-02-19 09:05:00] INFO: Successful Downloads: 25
```

---

## 🆘 Need Help?

1. **Check the logs** - `execution_report.log` has detailed errors
2. **Check the screenshots** - See what the browser saw
3. **Run in visible mode** - Set `headless=False` to watch the browser work
4. **Ask for help** - Note the exact error message and what you were trying to do

---

## 📌 Quick Reference Commands

```bash
# Install everything
pip install playwright pandas openpyxl
playwright install chromium

# Run all scrapers
python extract.py

# Run one scraper
python autobot.py
python materom.py
python neoparta.py

# Run with visible browser (debugging)
# Edit the file and change headless=False
```

---

**Happy Scraping! 🚗📦**
