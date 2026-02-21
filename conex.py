"""
Conex - HTTP Directory Scraper (Basic Auth)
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
# Note: Basic Auth is best handled by embedding credentials in the URL for automation
BASE_URL = "http://185.206.55.141/ucqIC0lqeurYC3d5sPv7VG/"

# Credentials will be loaded from environment variables in __main__
# and embedded into the URL for authentication
USERNAME = None
PASSWORD = None

# Embed credentials into the URL: http://user:pass@ip/path
AUTH_URL = f"http://{USERNAME}:{PASSWORD}@185.206.55.141/ucqIC0lqeurYC3d5sPv7VG/"

# Target selectors for directory listing
# Directory listings usually wrap links in a <pre> tag
FILE_LINKS_SELECTOR = "pre a[href$='.csv']" 

async def navigate_and_download(page, dirs):
    """Parse the directory listing and download all CSV files."""
    logger = logging.getLogger()
    download_count = 0
    
    logger.info(f"ACTION: Navigating to Directory: {BASE_URL}")
    
    # We use AUTH_URL to bypass the 'Sign in' popup automatically
    response = await page.goto(AUTH_URL, wait_until="networkidle")
    
    if check_server_error(response):
        await log_page_state(page, dirs["screenshot_dir"], "auth_error", response)
        raise Exception(f"Failed to authenticate: {response.status}")

    # 1. Locate all CSV file links
    files = await page.query_selector_all(FILE_LINKS_SELECTOR)
    logger.info(f"UI STATE: Found {len(files)} CSV files in directory")

    for i, file_link in enumerate(files):
        file_name = (await file_link.inner_text()).strip()
        
        # Skip 'To Parent Directory' or navigation links
        if "[To Parent Directory]" in file_name:
            continue

        logger.info(f"ACTION: Downloading [{i+1}/{len(files)}]: {file_name}")
        
        try:
            # In directory listings, clicking usually triggers an immediate download
            async with page.expect_download(timeout=60000) as download_info:
                await file_link.click()
            
            download = await download_info.value
            save_path = os.path.join(dirs["download_dir"], file_name)
            await download.save_as(save_path)
            
            logger.info(f"SUCCESS: Saved {file_name}")
            download_count += 1
            
        except Exception as e:
            logger.error(f"DOWNLOAD FAILED for {file_name}: {str(e)}")
            continue

    return download_count

async def run(headless=True):
    """Main entry point for directory scraper."""
    global USERNAME, PASSWORD
    
    # Load credentials from environment variables
    username, password = get_credentials('conex')
    
    if not username or not password:
        raise ValueError("Missing CONEX credentials in .env file")
    
    USERNAME = username
    PASSWORD = password
    
    # Embed credentials into the URL: http://user:pass@ip/path
    AUTH_URL = f"http://{USERNAME}:{PASSWORD}@185.206.55.141/ucqIC0lqeurYC3d5sPv7VG/"
    
    dirs = create_run_directory("conex")
    logger = setup_logging(dirs["base_dir"])
    
    logger.info(f"--- STARTING DIRECTORY SCRAPER: {dirs['run_id']} ---")
    
    playwright, browser, page = await init_browser(headless=headless)
    files_downloaded = 0
    
    try:
        # For this specific site, 'login' and 'navigation' happen in one step via AUTH_URL
        files_downloaded = await navigate_and_download(page, dirs)

    except Exception as system_err:
        logger.critical(f"UNEXPECTED SYSTEM ERROR: {str(system_err)}")
        if not page.is_closed():
            await log_page_state(page, dirs["screenshot_dir"], "crash_dump")
    
    finally:
        await cleanup(browser, playwright)
        log_report(logger, files_downloaded, dirs["start_time"])

if __name__ == "__main__":
    headless = get_headless()
    run_async(run(headless=headless))