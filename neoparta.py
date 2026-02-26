"""
Neoparta Price List Scraper
"""
import asyncio
import logging
import os
from utils import (
    create_run_directory,
    setup_logging,
    log_page_state,
    check_server_error,
    init_browser,
    cleanup,
    log_report,
    get_credentials,
    get_headless,
    run_async
)

# Site-specific configuration
LOGIN_URL = "https://selfservice.neoparta.com/login"
PRICE_LIST_URL = "https://selfservice.neoparta.com/price-list/genuine"

# Selectors - Login
EMAIL_SELECTOR = "input[formcontrolname='username']"
PASSWORD_SELECTOR = "input[formcontrolname='password']"
SUBMIT_BUTTON = "button.submit-btn"

# Selectors - Navigation & Download
TABS_SELECTOR = "nav.tabs ul li a"
GENUINE_TAB = "a[href='/price-list/genuine']"
AFTERMARKET_TAB = "a[href='/price-list/aftermarket']"
# Target the FAB buttons inside the table rows
DOWNLOAD_BUTTONS = "tr.mat-mdc-row button.mat-mdc-mini-fab"
BRAND_NAME_SELECTOR = "td.mat-column-Brand"

async def login(page, username, password, screenshot_dir):
    """Perform login."""
    logger = logging.getLogger()
    logger.info("ACTION: Navigating to Neoparta Login")
    
    await page.goto(LOGIN_URL, wait_until="networkidle")
    
    logger.info("ACTION: Entering credentials")
    await page.wait_for_selector(EMAIL_SELECTOR)
    await page.fill(EMAIL_SELECTOR, username)
    await page.fill(PASSWORD_SELECTOR, password)
    
    async with page.expect_navigation(wait_until="networkidle"):
        await page.click(SUBMIT_BUTTON)
    
    if "login" in page.url:
        await log_page_state(page, screenshot_dir, "login_failed")
        raise Exception("Login failed - still on login page")
    
    logger.info("SUCCESS: Logged in successfully")

async def download_tab_content(page, tab_name, base_download_dir):
    """Download all items from the current active tab."""
    logger = logging.getLogger()
    
    # Create tab-specific directory
    tab_dir = os.path.join(base_download_dir, tab_name)
    if not os.path.exists(tab_dir):
        os.makedirs(tab_dir)
        
    logger.info(f"ACTION: Starting downloads for tab: {tab_name}")
    
    # Wait for the table to load
    await page.wait_for_selector("tr.mat-mdc-row")
    rows = await page.query_selector_all("tr.mat-mdc-row")
    
    count = 0
    for row in rows:
        try:
            # Extract brand name for logging/naming
            brand_cell = await row.query_selector(BRAND_NAME_SELECTOR)
            brand_text = (await brand_cell.inner_text()).strip().split('\n')[0]
            
            download_btn = await row.query_selector("button.mat-mdc-mini-fab")
            
            if download_btn:
                logger.info(f"ACTION: Downloading {brand_text}")
                async with page.expect_download() as download_info:
                    await download_btn.click()
                
                download = await download_info.value
                # The site might provide a default name, but we can enforce brand_name.xlsx
                suggested_filename = download.suggested_filename
                save_path = os.path.join(tab_dir, f"{brand_text}_{suggested_filename}")
                
                await download.save_as(save_path)
                count += 1
        except Exception as e:
            logger.error(f"Error downloading row: {str(e)}")
            continue
            
    return count

async def run(username, password, headless=True):
    """Main execution logic."""
    dirs = create_run_directory("neoparta")
    logger = setup_logging(dirs["base_dir"], dirs["log_dir"])
    
    playwright, browser, page = await init_browser(headless=headless)
    total_downloads = 0
    
    try:
        # 1. Login
        await login(page, username, password, dirs["screenshot_dir"])
        
        # 2. Go to Price Lists
        await page.goto(PRICE_LIST_URL, wait_until="networkidle")
        
        # 3. Process Genuine Tab (Default)
        logger.info("UI STATE: Processing Genuine Tab")
        total_downloads += await download_tab_content(page, "Genuine", dirs["download_dir"])
        
        # 4. Navigate to Aftermarket Tab
        logger.info("ACTION: Switching to Aftermarket Tab")
        await page.click(AFTERMARKET_TAB)
        await asyncio.sleep(2) # Allow Angular to swap component content
        
        # 5. Process Aftermarket Tab
        total_downloads += await download_tab_content(page, "Aftermarket", dirs["download_dir"])

    except Exception as err:
        logger.error(f"SYSTEM CRASH: {str(err)}")
        await log_page_state(page, dirs["screenshot_dir"], "crash_dump")
    
    finally:
        await cleanup(browser, playwright)
        log_report(logger, total_downloads, dirs["start_time"])

if __name__ == "__main__":
    # Load credentials from environment variables
    username, password = get_credentials('neoparta')
    headless = get_headless()
    
    if not username or not password:
        print("ERROR: Missing NEOPARTA credentials in .env file")
        exit(1)
    
    run_async(run(username, password, headless=headless))