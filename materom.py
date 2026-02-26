"""
Nextcloud Scraper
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
LOGIN_URL = "http://109.96.101.208:8080/index.php/login?clear=1"
EMAIL_SELECTOR = "#user"
PASSWORD_SELECTOR = "#password"
LOGIN_BUTTON_SELECTOR = "[data-login-form-submit]"
ERROR_SELECTOR = "#messageText"

# File Navigation Configuration
FILES_URL = "http://109.96.101.208:8080/index.php/apps/files/files/445?dir=/Share%20Folder"
SELECT_ALL_CHECKBOX = "th.files-list__row-checkbox input"
# Using a more robust selector for the overlay download button
OVERLAY_DOWNLOAD_BTN = ".files-list__thead-overlay button.files-list__row-actions-batch-download, .files-list__thead-overlay button:has-text('Download')"
# Updated Selectors for the "Three Dots" menu flow
THREE_DOTS_MENU = ".files-list__thead-overlay [aria-label='Actions']"
# This targets the Download option within the opened dropdown
DROPDOWN_DOWNLOAD = "div.v-popper--theme-nc-popover-8 button:has-text('Download')"

async def login(page, username, password, screenshot_dir):
    """Handle the login process for Nextcloud."""
    logger = logging.getLogger()
    logger.info("ACTION: Navigating to Nextcloud Login")
    
    response = await page.goto(LOGIN_URL, wait_until="networkidle")
    
    if check_server_error(response):
        await log_page_state(page, screenshot_dir, "server_error_at_login", response)
        raise Exception(f"Server error during login: {response.status}")

    await page.fill(EMAIL_SELECTOR, username)
    await page.fill(PASSWORD_SELECTOR, password)
    
    logger.info("ACTION: Submitting Credentials")
    async with page.expect_navigation() as nav_info:
        await page.click(LOGIN_BUTTON_SELECTOR)
    login_response = await nav_info.value
    
    logger.info(f"LOGIN STATUS: {login_response.status}")
    
    if "login" in page.url:
        error_msg = await page.query_selector(ERROR_SELECTOR)
        text = await error_msg.inner_text() if error_msg else "Unknown Error"
        logger.error(f"LOGIN REJECTED: {text.strip()}")
        await log_page_state(page, screenshot_dir, "login_rejected", login_response)
        raise Exception("Login rejected by Nextcloud")

async def navigate_and_download(page, dirs):
    """Navigate, select all, open menu, and trigger bulk download."""
    logger = logging.getLogger()
    
    logger.info(f"ACTION: Navigating to Share Folder: {FILES_URL}")
    response = await page.goto(FILES_URL, wait_until="networkidle")
    
    if check_server_error(response):
        await log_page_state(page, dirs["screenshot_dir"], "folder_nav_error", response)
        raise Exception("Failed to load Share Folder")

    # Ensure files are loaded
    await page.wait_for_selector("tr.files-list__row", state="visible", timeout=20000)

    # 1. Select All Checkbox
    logger.info("ACTION: Selecting all files")
    await page.click(SELECT_ALL_CHECKBOX, force=True)
    
    # Wait for the selection overlay to appear
    await page.wait_for_selector(".files-list__thead-overlay", state="visible")
    selected_count = await page.inner_text(".files-list__selected")
    logger.info(f"UI STATE: {selected_count.strip()}")

    # 2. Click the 3 dots in the selection bar
    logger.info("ACTION: Opening 'More Actions' (3 dots) menu")
    await page.click(THREE_DOTS_MENU)

    # 3. Trigger Bulk Download from the dropdown
    logger.info("ACTION: Triggering bulk download zip from dropdown")
    try:
        # We start the expectation before the click
        async with page.expect_download(timeout=600000) as download_info:
            # Wait for the dropdown button to be visible and click it
            await page.wait_for_selector(DROPDOWN_DOWNLOAD, state="visible")
            await page.click(DROPDOWN_DOWNLOAD)
        
        download = await download_info.value
        suggested_name = download.suggested_filename
        download_path = os.path.join(dirs["download_dir"], suggested_name)
        
        await download.save_as(download_path)
        logger.info(f"SUCCESS: Bulk download saved as {suggested_name}")
        return 1 
        
    except Exception as e:
        logger.error(f"DOWNLOAD ERROR: {str(e)}")
        await log_page_state(page, dirs["screenshot_dir"], "download_failure")
        raise

async def run(username, password, headless=True):
    """Main Nextcloud scraper entry point."""
    dirs = create_run_directory("nextcloud") 
    logger = setup_logging(dirs["base_dir"], dirs["log_dir"])
    
    logger.info(f"--- STARTING NEXTCLOUD SCRAPER: {dirs['run_id']} ---")
    
    playwright, browser, page = await init_browser(headless=headless)
    files_downloaded = 0
    
    try:
        await login(page, username, password, dirs["screenshot_dir"])
        logger.info("SUCCESS: Login verified.")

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
    username, password = get_credentials('materom')
    headless = get_headless()
    
    if not username or not password:
        print("ERROR: Missing MATEROM credentials in .env file")
        exit(1)
    
    run_async(run(username, password, headless=headless))