"""
Common utility functions for all scrapers (Functional Programming style).
"""

import os
import asyncio
import logging
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright
from dotenv import load_dotenv
from playwright_stealth import stealth

# Load environment variables from .env file
load_dotenv()


def get_credentials(supplier: str) -> tuple:
    """Get credentials for a specific supplier from environment variables.

    Args:
        supplier: Supplier name (e.g., 'autocar', 'materom', 'neoparta', etc.)

    Returns:
        tuple: (username, password) or (None, None) if not found
    """
    supplier = supplier.lower()

    # Map supplier names to env variable prefixes (using SCRAPER_ prefix)
    prefix_map = {
        "autocar": "SCRAPER_AUTOCAR",
        "brechmann": "SCRAPER_BRECHMANN",
        "conex": "SCRAPER_CONNEX",
        "materom": "SCRAPER_MATEROM",
        "neoparta": "SCRAPER_NEOPARTA",
        "technoparts": "SCRAPER_TECHNOPARTS",
        "apfautoparts": "SCRAPER_APF",
    }

    prefix = prefix_map.get(supplier, f"SCRAPER_{supplier.upper()}")

    if supplier == "apfautoparts":
        # For APF, check for an API key first
        api_token = os.getenv(f"SCRAPER_APF_API_KEY")
        if api_token:
            return None, api_token

    # Get username and password from environment variables
    username = os.getenv(f"{prefix}_USERNAME") or os.getenv(f"{prefix}_EMAIL")
    password = os.getenv(f"{prefix}_PASSWORD")

    return username, password


def get_headless() -> bool:
    """Get headless mode setting from environment variables."""
    headless_str = os.getenv("HEADLESS", "true").lower()
    return headless_str in ("true", "1", "yes")


def run_async(coro):
    """Common async runner for all suppliers.

    This function provides a centralized way to run async code,
    making it easy to add common error handling, logging, or retries
    in one place without modifying supplier logic.

    Args:
        coro: Coroutine to run

    Returns:
        Result of the coroutine
    """
    return asyncio.run(coro)


def create_run_directory(source_name="run"):
    """Create run directories with timestamp and source name.

    Args:
        source_name: Name of the scraper source (e.g., 'autocar', 'materom')
                     Used to prefix the run folder.
    
    New structure:
        runs/BRANDNAME/
            BRANDNAME_latest -> (symlink to latest run)
            BRANDNAME_YEAR_MONTH_DATE_TIME/
                FILES/
                SCREENSHOTS/
                LOGS/
    """
    import shutil
    
    start_time = datetime.now()
    # Format: YEAR_MONTH_DATE_TIME (e.g., 2026_Feb_23_2017)
    run_id = start_time.strftime("%Y_%b_%d_%H%M")
    # New structure: runs/BRANDNAME/BRANDNAME_YEAR_MONTH_DATE_TIME/
    base_dir = f"runs/{source_name}/{source_name}_{run_id}"
    latest_dir = f"runs/{source_name}/{source_name}_latest"
    files_dir = os.path.join(base_dir, "FILES")
    screenshot_dir = os.path.join(base_dir, "SCREENSHOTS")
    log_dir = os.path.join(base_dir, "LOGS")

    os.makedirs(files_dir, exist_ok=True)
    os.makedirs(screenshot_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)

    # Create/update the latest symlink
    if os.path.islink(latest_dir):
        os.unlink(latest_dir)
    elif os.path.isdir(latest_dir):
        shutil.rmtree(latest_dir)
    os.symlink(base_dir, latest_dir)

    return {
        "run_id": run_id,
        "base_dir": base_dir,
        "latest_dir": latest_dir,
        "download_dir": files_dir,
        "screenshot_dir": screenshot_dir,
        "log_dir": log_dir,
        "start_time": start_time,
    }


def setup_logging(base_dir, log_dir=None):
    """Setup structured logging configuration.
    
    Args:
        base_dir: Base directory for the run
        log_dir: Optional log directory. If not provided, uses base_dir for backward compatibility.
    """
    # Use log_dir if provided, otherwise fall back to base_dir for backward compatibility
    log_location = log_dir if log_dir else base_dir
    
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(levelname)s: %(message)s",
        handlers=[
            logging.FileHandler(os.path.join(log_location, "execution_report.log")),
            logging.StreamHandler(),
        ],
    )
    return logging.getLogger()


async def log_page_state(page, screenshot_dir, label, response=None):
    """Capture screenshot and log page state."""
    timestamp = datetime.now().strftime("%H-%M-%S")
    screenshot_path = os.path.join(screenshot_dir, f"{timestamp}_{label}.png")
    await page.screenshot(path=screenshot_path)

    status_info = f" | Status: {response.status}" if response else ""
    logger = logging.getLogger()
    logger.info(f"AUDIT | Label: {label}{status_info} | URL: {page.url}")


def check_server_error(response):
    """Check for 5xx server errors."""
    if response and response.status >= 500:
        logger = logging.getLogger()
        logger.critical(
            f"SERVER ERROR DETECTED: {response.status} - {response.status_text}"
        )
        return True
    return False


async def init_browser(headless=True):
    """Initialize playwright with stealth to avoid bot detection."""
    from playwright.async_api import async_playwright

    playwright = await async_playwright().start()
    # Using a realistic User-Agent is key
    browser = await playwright.chromium.launch(
        headless=headless, args=["--disable-blink-features=AutomationControlled"]
    )

    # Create a context with a standard viewport and user agent
    context = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        viewport={"width": 1920, "height": 1080},
    )

    page = await context.new_page()

    # Apply stealth scripts to the page
    # stealth(page)

    return playwright, browser, page


async def download_file(page, button, download_dir):
    """Download a file from a button click. Returns (file_name, success, error)."""
    file_name = (await button.get_attribute("data-name")).strip().replace("/", "_")
    try:
        async with page.expect_download(timeout=90000) as download_info:
            await button.click()

        download = await download_info.value
        await download.save_as(os.path.join(download_dir, file_name))
        return file_name, True, None
    except Exception as e:
        return file_name, False, str(e)


def get_duration(start_time):
    """Calculate duration since start_time."""
    return datetime.now() - start_time


async def cleanup(browser, playwright):
    """Clean up browser and playwright resources."""
    await browser.close()
    await playwright.stop()


def log_report(logger, files_downloaded, start_time):
    """Print final report."""
    duration = get_duration(start_time)
    logger.info("--- FINAL REPORT ---")
    logger.info(f"Duration: {duration}")
    logger.info(f"Successful Downloads: {files_downloaded}")
