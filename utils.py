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
    
    # Map supplier names to env variable prefixes
    prefix_map = {
        'autocar': 'AUTOCAR',
        'brechmann': 'BRECHMANN',
        'conex': 'CONEX',
        'materom': 'MATEROM',
        'neoparta': 'NEOPARTA',
        'technoparts': 'TECHNOPARTS',
    }
    
    prefix = prefix_map.get(supplier, supplier.upper())
    
    # Try both email and username variations
    username = os.getenv(f'{prefix}_EMAIL') or os.getenv(f'{prefix}_USERNAME')
    password = os.getenv(f'{prefix}_PASSWORD')
    
    return username, password


def get_headless() -> bool:
    """Get headless mode setting from environment variables."""
    headless_str = os.getenv('HEADLESS', 'true').lower()
    return headless_str in ('true', '1', 'yes')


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
    """
    start_time = datetime.now()
    run_id = start_time.strftime("%Y-%b-%d_%H%M")
    base_dir = f"runs/{source_name}_run_{run_id}"
    download_dir = os.path.join(base_dir, "files")
    screenshot_dir = os.path.join(base_dir, "screenshots")
    
    os.makedirs(download_dir, exist_ok=True)
    os.makedirs(screenshot_dir, exist_ok=True)
    
    return {
        "run_id": run_id,
        "base_dir": base_dir,
        "download_dir": download_dir,
        "screenshot_dir": screenshot_dir,
        "start_time": start_time
    }


def setup_logging(base_dir):
    """Setup structured logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] %(levelname)s: %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(base_dir, "execution_report.log")),
            logging.StreamHandler()
        ]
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
        logger.critical(f"SERVER ERROR DETECTED: {response.status} - {response.status_text}")
        return True
    return False


async def init_browser(headless=True, slow_mo=300):
    """Initialize browser and return playwright, browser, context, page."""
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=headless, slow_mo=slow_mo)
    context = await browser.new_context(accept_downloads=True)
    page = await context.new_page()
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
