"""
Autocar scraper - Functional Programming style.
"""
import asyncio
import logging
from utils import (
    create_run_directory,
    setup_logging,
    log_page_state,
    check_server_error,
    init_browser,
    download_file,
    cleanup,
    log_report,
    get_credentials,
    get_headless,
    run_async
)


# Site-specific configuration
LOGIN_URL = "https://dashboard.autocar.nl/customer/account/login/"
PRICE_FILES_URL = "https://dashboard.autocar.nl/customer/pricefiles/index"
EMAIL_SELECTOR = "#email"
PASSWORD_SELECTOR = "#pass"
LOGIN_BUTTON_SELECTOR = "#send2"
ERROR_SELECTOR = ".message-error"
DOWNLOAD_BUTTON_SELECTOR = "button.download-price-file"


async def login(page, username, password, screenshot_dir):
    """Handle the login process."""
    logger = logging.getLogger()
    logger.info("ACTION: Navigating to Login")
    
    response = await page.goto(LOGIN_URL, wait_until="networkidle")
    
    if check_server_error(response):
        await log_page_state(page, screenshot_dir, "server_error_at_login", response)
        raise Exception("Server error during login")

    await page.fill(EMAIL_SELECTOR, username)
    await page.fill(PASSWORD_SELECTOR, password)
    
    async with page.expect_navigation() as nav_info:
        await page.click(LOGIN_BUTTON_SELECTOR)
    login_response = await nav_info.value
    
    logger.info(f"LOGIN STATUS: {login_response.status}")
    
    error_msg = await page.query_selector(ERROR_SELECTOR)
    if error_msg:
        text = await error_msg.inner_text()
        logger.error(f"LOGIN REJECTED: {text.strip()}")
        await log_page_state(page, screenshot_dir, "login_rejected", login_response)
        raise Exception("Login rejected")


async def navigate_to_price_files(page, screenshot_dir):
    """Navigate to the price files dashboard."""
    logger = logging.getLogger()
    logger.info("ACTION: Navigating to Price Files")
    
    response = await page.goto(PRICE_FILES_URL, wait_until="networkidle")
    
    if check_server_error(response):
        await log_page_state(page, screenshot_dir, "server_error_at_price_files", response)
        raise Exception("Server error at price files")

    await log_page_state(page, screenshot_dir, "files_dashboard", response)


async def download_files(page, download_dir, screenshot_dir):
    """Download all available price files."""
    logger = logging.getLogger()
    buttons = await page.query_selector_all(DOWNLOAD_BUTTON_SELECTOR)
    logger.info(f"FILES FOUND: {len(buttons)}")
    
    files_downloaded = 0
    
    for i, button in enumerate(buttons):
        file_name, success, error = await download_file(page, button, download_dir)
        
        if success:
            logger.info(f"DOWNLOADED ({i+1}/{len(buttons)}): {file_name}")
            files_downloaded += 1
        else:
            logger.error(f"FILE FAILED: {file_name} | {str(error)}")
            await log_page_state(page, screenshot_dir, f"fail_file_{i}")
    
    return files_downloaded


async def run(username, password, headless=True):
    """Main scraper entry point."""
    # Initialize directories and logging
    dirs = create_run_directory("autocar")
    logger = setup_logging(dirs["base_dir"], dirs["log_dir"])
    
    logger.info(f"--- STARTING SCRAPER: {dirs['run_id']} ---")
    
    playwright, browser, page = await init_browser(headless=headless)
    
    files_downloaded = 0
    
    try:
        # 1. Login
        await login(page, username, password, dirs["screenshot_dir"])
        
        # 2. Navigate to Price Files
        await navigate_to_price_files(page, dirs["screenshot_dir"])
        
        # 3. Download Files
        files_downloaded = await download_files(page, dirs["download_dir"], dirs["screenshot_dir"])

    except Exception as system_err:
        logger.critical(f"UNEXPECTED SYSTEM ERROR: {str(system_err)}")
        await log_page_state(page, dirs["screenshot_dir"], "crash_dump")
    
    finally:
        await cleanup(browser, playwright)
        log_report(logger, files_downloaded, dirs["start_time"])


if __name__ == "__main__":
    # Load credentials from environment variables
    username, password = get_credentials('autocar')
    headless = get_headless()
    
    if not username or not password:
        print("ERROR: Missing AUTOCAR credentials in .env file")
        exit(1)
    
    run_async(run(username, password, headless=headless))
