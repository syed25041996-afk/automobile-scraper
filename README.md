# UCAL Scraper - Complete Guide for Beginners

> A complete step-by-step guide for beginners to understand and run the UCAL scraper project from scratch.

---

## 🎯 What Does This Program Do?

This program automatically logs into different automotive parts supplier websites and downloads their price lists (Excel and CSV files) for you. Instead of manually visiting each website and downloading files one by one, this scraper does it all automatically!

**Supported Suppliers:**
- **AutoCar** - Dutch automotive parts portal
- **Materom** - European parts supplier
- **Neoparta** - European automotive parts
- **Brechmann** - German parts supplier
- **Conex** - Parts distribution
- **Technoparts** - Technical parts portal
- **APF Autoparts** - Auto parts supplier

---

## 📋 Prerequisites

Before you begin, make sure you have:

1. **Python installed** on your computer (version 3.8 or higher)
   - Download from: https://www.python.org/downloads/

2. **A code editor** (optional but recommended)
   - VS Code: https://code.visualstudio.com/
   - Or use Notepad/Notepad++

---

## 🚀 Step-by-Step Setup Guide

### Step 1: Install Python

1. Go to https://www.python.org/downloads/
2. Click the "Download Python" button
3. Run the installer
4. **IMPORTANT:** Check the box that says "Add Python to PATH"
5. Click "Install Now"

### Step 2: Download the Project

1. Download the project files (or clone from git)
2. Extract the zip file to a folder
3. Open your terminal/command prompt
4. Navigate to the project folder:
   ```
   cd path/to/UCAL Scraper
   ```

### Step 3: Install Required Libraries

In your terminal, run this command:

```bash
pip install playwright pandas openpyxl python-dotenv
```

Then install the browser:

```bash
playwright install chromium
```

### Step 4: Set Up Your Credentials

This is the most important step! You need to create a `.env` file with your login credentials.

1. Create a new file named `.env` in the project folder
2. Copy the example below and fill in your credentials:

```env
# NEOPARTA credentials
SCRAPER_NEOPARTA_USERNAME=your_email@company.com
SCRAPER_NEOPARTA_PASSWORD=your_password

# APF credentials
SCRAPER_APF_USERNAME=your_email@company.com
SCRAPER_APF_PASSWORD=your_password
SCRAPER_APF_API_KEY=your_api_key_here

# BRECHMANN credentials
SCRAPER_BRECHMANN_USERNAME=your_email@company.com
SCRAPER_BRECHMANN_PASSWORD=your_password

# CONEX credentials
SCRAPER_CONNEX_USERNAME=your_username
SCRAPER_CONNEX_PASSWORD=your_password

# TECHNOPARTS credentials
SCRAPER_TECHNOPARTS_USERNAME=your_username
SCRAPER_TECHNOPARTS_PASSWORD=your_password

# MATEROM credentials
SCRAPER_MATEROM_USERNAME=your_username
SCRAPER_MATEROM_PASSWORD=your_password

# AUTOCAR credentials
SCRAPER_AUTOCAR_USERNAME=your_email@company.com
SCRAPER_AUTOCAR_PASSWORD=your_password
```

**Important:** Replace all the placeholder values (`your_email@company.com`, `your_password`, etc.) with your actual login credentials for each website.

---

## ▶️ How to Run the Program

### Option 1: Run All Scrapers at Once

This will run ALL scrapers one after another:

```bash
python extract.py
```

### Option 2: Run Just One Scraper

If you only want to download from one supplier:

```bash
# Run only AutoCar
python autobot.py

# Run only Materom
python materom.py

# Run only Neoparta
python neoparta.py

# Run only Brechmann
python brechmann.py

# Run only Conex
python conex.py

# Run only Technoparts
python technoparts.py

# Run only APF Autoparts
python apfautoparts.py
```

### Option 3: Run with Visible Browser (For Debugging)

If something isn't working and you want to see what's happening:

1. Open the scraper file (e.g., `autobot.py`)
2. Find the line that says `headless=True`
3. Change it to `headless=False`
4. Run the scraper again

Now you'll see the browser window open and you can watch the program work!

---

## 📁 Where Are My Downloaded Files?

After running a scraper, your files will be saved in the `runs/` folder. The structure looks like this:

```
runs/
├── autobot_run_2026-Feb-25_0900/
│   ├── FILES/           # Your downloaded Excel/CSV files go here
│   ├── SCREENSHOTS/    # Debug screenshots
│   └── LOGS/           # Log files
│
├── materom_run_2026-Feb-25_0915/
│   ├── FILES/
│   ├── SCREENSHOTS/
│   └── LOGS/
│
└── (and so on for each supplier)
```

The folders are automatically created with timestamps so you know when each run happened.

---

## 🔧 Troubleshooting Common Problems

### Problem: "ModuleNotFoundError: No module named 'playwright'"

**Solution:** Run this command:
```bash
pip install playwright pandas openpyxl python-dotenv
```

### Problem: "Browser won't launch" or "Can't find chromium"

**Solution:** Install the browser:
```bash
playwright install chromium
```

### Problem: "Login Failed" or "Can't access the website"

**Solution:**
1. Check your credentials in the `.env` file
2. Make sure there are no extra spaces or quotes
3. Run with `headless=False` to see what's happening
4. Check the log files in the `runs/` folder

### Problem: Files aren't downloading

**Possible reasons:**
- The website might have changed its layout
- You might need to accept terms/conditions on the website first
- The download buttons might be in a different location

**Solution:**
1. Run with `headless=False` to see the browser
2. Check the screenshots in `runs/{scraper_name}_run_*/SCREENSHOTS/`
3. Check the log files for error messages

### Problem: "Permission denied" or "Can't create folder"

**Solution:**
- Make sure you're not running the program from a read-only location
- Try running your terminal as Administrator (Windows) or with sudo (Mac/Linux)

---

## 📖 Understanding the Code Files

Here's what each file does:

| File | What It Does |
|------|--------------|
| `utils.py` | Common functions used by all scrapers (login, download, etc.) |
| `extract.py` | Master file that runs all scrapers at once |
| `autobot.py` | Scraper for AutoCar website |
| `materom.py` | Scraper for Materom website |
| `neoparta.py` | Scraper for Neoparta website |
| `brechmann.py` | Scraper for Brechmann website |
| `conex.py` | Scraper for Conex website |
| `technoparts.py` | Scraper for Technoparts website |
| `apfautoparts.py` | Scraper for APF Autoparts website |
| `.env` | Your credentials (username/password) - YOU create this file |

---

## 📊 How to Read the Log Files

After each run, a log file is created showing what happened:

```
[2026-02-25 09:00:15] INFO: --- STARTING SCRAPER: autobot ---
[2026-02-25 09:00:20] INFO: LOGIN STATUS: Success
[2026-02-25 09:00:25] INFO: Found 25 price files
[2026-02-25 09:00:30] INFO: DOWNLOADED: BMW_prices.xlsx
[2026-02-25 09:00:35] INFO: DOWNLOADED: FORD_prices.xlsx
[2026-02-25 09:05:00] INFO: --- FINAL REPORT ---
[2026-02-25 09:05:00] INFO: Duration: 0:04:45
[2026-02-25 09:05:00] INFO: Successful Downloads: 25
```

- **INFO** = Normal information
- **WARNING** = Something might be wrong
- **ERROR** = Something went wrong
- **CRITICAL** = Serious problem, the scraper stopped

---

## 🆘 Getting More Help

If you need help:

1. **Check the logs** - Open `runs/{scraper}/LOGS/execution_report.log`
2. **Look at screenshots** - Check `runs/{scraper}/SCREENSHOTS/`
3. **Run in visible mode** - Set `headless=False` to watch the browser
4. **Ask for help** - Write down the exact error message and what you were trying to do

---

## 📌 Quick Reference Cheat Sheet

```bash
# First time setup
pip install playwright pandas openpyxl python-dotenv
playwright install chromium

# Run everything
python extract.py

# Run one scraper
python autobot.py
python materom.py
python neoparta.py

# View downloaded files
# Open the runs/FILES/ folder
```

---

## ⚙️ Advanced: Adding a New Supplier

Want to add a new supplier? Here's how:

1. **Create a new file** (e.g., `new_supplier.py`)
2. **Copy the structure** from one of the existing scrapers
3. **Change these settings** at the top of the file:
   ```python
   LOGIN_URL = "https://new-supplier.com/login"
   USERNAME_SELECTOR = "#username"      # CSS selector for username
   PASSWORD_SELECTOR = "#password"        # CSS selector for password
   LOGIN_BUTTON_SELECTOR = "#submit"      # Login button
   DOWNLOAD_BUTTON_SELECTOR = ".download" # Download button
   ```
4. **Add to extract.py** - Import your new scraper and add it to the list

---

**Happy Scraping! 🚗📦**

If you have any questions or run into issues, don't hesitate to ask for help!
