"""
Technoparts Scraper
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
LOGIN_URL = "https://storetp.technoparts.it/"
USERNAME_SELECTOR = "#username"
PASSWORD_SELECTOR = "#password"
LANG_SELECTOR = "#language"
LOGIN_BUTTON_SELECTOR = "button.btn-login"
# Common error message container for this platform
ERROR_SELECTOR = ".alert-danger, .error-message" 
# Configuration for the Price Lists page
PRICE_LIST_URL = "https://storetp.technoparts.it/application/price-lists#month"
TABLE_SELECTOR = "table.elenco-file-lastminute"
DOWNLOAD_LINKS_SELECTOR = "a.btndownlPrice"

async def login(page, username, password, screenshot_dir):
    """Handle the login process for Technoparts."""
    logger = logging.getLogger()
    logger.info("ACTION: Navigating to Technoparts Login")
    
    response = await page.goto(LOGIN_URL, wait_until="networkidle")
    
    if check_server_error(response):
        await log_page_state(page, screenshot_dir, "server_error_at_login", response)
        raise Exception(f"Server error during login: {response.status}")

    # 1. Set Language to English (Optional but recommended for consistency)
    logger.info("ACTION: Setting language to English")
    await page.select_option(LANG_SELECTOR, value="en")

    # 2. Fill Credentials
    logger.info("ACTION: Entering Credentials")
    await page.fill(USERNAME_SELECTOR, username)
    await page.fill(PASSWORD_SELECTOR, password)
    
    # 3. Submit
    logger.info("ACTION: Submitting Login")
    # Using wait_until="networkidle" because Technoparts often loads user data post-login
    async with page.expect_navigation(wait_until="networkidle") as nav_info:
        await page.click(LOGIN_BUTTON_SELECTOR)
    
    login_response = await nav_info.value
    
    if login_response:
        logger.info(f"LOGIN STATUS: {login_response.status}")

    # Check for failure
    if await page.query_selector(ERROR_SELECTOR):
        error_text = await page.inner_text(ERROR_SELECTOR)
        logger.error(f"LOGIN REJECTED: {error_text.strip()}")
        await log_page_state(page, screenshot_dir, "login_rejected")
        raise Exception("Login rejected by Technoparts")
    
    logger.info("SUCCESS: Logged in to Technoparts")


async def navigate_and_download(page, dirs):
    """Navigate to the price list page and download all files from the table."""
    logger = logging.getLogger()
    download_count = 0
    
    logger.info(f"ACTION: Navigating to Price Lists: {PRICE_LIST_URL}")
    await page.goto(PRICE_LIST_URL, wait_until="networkidle")
    
    # Wait for the table to be visible
    try:
        await page.wait_for_selector(TABLE_SELECTOR, timeout=15000)
    except Exception:
        logger.error("TIMEOUT: Price list table not found.")
        await log_page_state(page, dirs["screenshot_dir"], "table_not_found")
        return 0

    # Locate all download buttons
    buttons = await page.query_selector_all(DOWNLOAD_LINKS_SELECTOR)
    logger.info(f"UI STATE: Found {len(buttons)} files to download")

    for i, button in enumerate(buttons):
        # Extract filename from the custom attribute 'data-nome-file'
        # This helps us log exactly what we are grabbing
        raw_name = await button.get_attribute("data-nome-file")
        clean_name = raw_name.replace("+", " ") if raw_name else f"file_{i}"
        
        logger.info(f"ACTION: Downloading [{i+1}/{len(buttons)}]: {clean_name}")
        
        try:
            # Start waiting for the download event
            async with page.expect_download(timeout=60000) as download_info:
                await button.click()
            
            download = await download_info.value
            
            # Save the file
            suggested_name = download.suggested_filename
            save_path = os.path.join(dirs["download_dir"], suggested_name)
            await download.save_as(save_path)
            
            logger.info(f"SUCCESS: Saved to {suggested_name}")
            download_count += 1
            
            # Optional: Small delay to prevent overwhelming the server
            await asyncio.sleep(1) 
            
        except Exception as e:
            logger.error(f"DOWNLOAD FAILED for {clean_name}: {str(e)}")
            continue

    return download_count

async def run(username, password, headless=True):
    """Main Technoparts scraper entry point."""
    dirs = create_run_directory("technoparts") 
    logger = setup_logging(dirs["base_dir"], dirs["log_dir"])
    
    logger.info(f"--- STARTING TECHNOPARTS SCRAPER: {dirs['run_id']} ---")
    
    playwright, browser, page = await init_browser(headless=headless)
    files_downloaded = 0
    
    try:
        await login(page, username, password, dirs["screenshot_dir"])
        
        # Next: Add your navigation/download logic here
        files_count = await navigate_and_download(page, dirs)
        files_downloaded = files_count

    except Exception as system_err:
        logger.critical(f"UNEXPECTED SYSTEM ERROR: {str(system_err)}")
        if not page.is_closed():
            await log_page_state(page, dirs["screenshot_dir"], "crash_dump")
    
    finally:
        await cleanup(browser, playwright)
        log_report(logger, files_downloaded, dirs["start_time"])

if __name__ == "__main__":
    # Load credentials from environment variables
    username, password = get_credentials('technoparts')
    headless = get_headless()
    
    if not username or not password:
        print("ERROR: Missing TECHNOPARTS credentials in .env file")
        exit(1)
    
    run_async(run(username, password, headless=headless))