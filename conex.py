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
BASE_IP_PATH = "185.206.55.141/ucqIC0lqeurYC3d5sPv7VG/"
# Flexible selector: finds any link ending in .csv (case insensitive)
FILE_LINKS_SELECTOR = "a[href$='.csv' i], a[href$='.CSV' i]"

async def navigate_and_download(page, auth_url, dirs):
    """Parse the directory listing and download all CSV files."""
    logger = logging.getLogger()
    download_count = 0
    
    logger.info(f"ACTION: Navigating to Directory via Auth URL")
    
    # Navigate using the URL containing credentials
    response = await page.goto(auth_url, wait_until="networkidle")
    
    if check_server_error(response) or response.status == 401:
        await log_page_state(page, dirs["screenshot_dir"], "auth_error", response)
        raise Exception(f"Failed to authenticate or server error: {response.status}")

    # 1. Locate all CSV file links
    # We wait a moment for the DOM to be certain
    await page.wait_for_load_state("domcontentloaded")
    files = await page.query_selector_all(FILE_LINKS_SELECTOR)
    
    logger.info(f"UI STATE: Found {len(files)} potential CSV files")

    for i, file_link in enumerate(files):
        href = await file_link.get_attribute("href")
        file_name = href.split('/')[-1] if href else f"file_{i}.csv"
        
        # Clean up name for logging
        display_name = file_name.strip()
        logger.info(f"ACTION: Downloading [{i+1}/{len(files)}]: {display_name}")
        
        try:
            async with page.expect_download(timeout=60000) as download_info:
                # Force click to handle potential element overlays
                await file_link.click(force=True)
            
            download = await download_info.value
            save_path = os.path.join(dirs["download_dir"], display_name)
            await download.save_as(save_path)
            
            logger.info(f"SUCCESS: Saved {display_name}")
            download_count += 1
            
        except Exception as e:
            logger.error(f"DOWNLOAD FAILED for {display_name}: {str(e)}")
            continue

    return download_count

async def run(headless=True):
    """Main entry point for directory scraper."""
    # 1. Load credentials
    username, password = get_credentials('conex')
    
    if not username or not password:
        print("ERROR: Missing CONEX credentials in .env file")
        return

    # 2. Construct Auth URL locally to ensure credentials are populated
    auth_url = f"http://{username}:{password}@{BASE_IP_PATH}"
    
    # 3. Setup Environment
    dirs = create_run_directory("conex")
    logger = setup_logging(dirs["base_dir"], dirs["log_dir"])
    
    logger.info(f"--- STARTING DIRECTORY SCRAPER: {dirs['run_id']} ---")
    
    playwright, browser, page = await init_browser(headless=headless)
    files_downloaded = 0
    
    try:
        # Pass the constructed auth_url into the function
        files_downloaded = await navigate_and_download(page, auth_url, dirs)

    except Exception as system_err:
        logger.critical(f"UNEXPECTED SYSTEM ERROR: {str(system_err)}")
        if not page.is_closed():
            await log_page_state(page, dirs["screenshot_dir"], "crash_dump")
    
    finally:
        await cleanup(browser, playwright)
        log_report(logger, files_downloaded, dirs["start_time"])

if __name__ == "__main__":
    is_headless = get_headless()
    run_async(run(headless=is_headless))