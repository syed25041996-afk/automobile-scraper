"""
APF Scraper - Direct Download Style.
Logs into the Wiuse API and downloads every available price list.
"""

import os
import logging
import httpx
from datetime import datetime
from utils import (
    create_run_directory,
    setup_logging,
    check_server_error,
    log_report,
    get_credentials,
    run_async,
)

# API Configuration
BASE_URL = "https://pricing.wiuse.net"
LIST_ENDPOINT = "/pricelists"
DOWNLOAD_ENDPOINT = "/download-pricelist"


async def get_auth_headers(supplier_name):
    """Fetch API key and format for Bearer authentication."""
    logger = logging.getLogger()
    _, api_key = get_credentials(supplier_name)

    if not api_key:
        logger.error(f"CRITICAL: No API key found for {supplier_name}")
        return None

    return {
        "Authorization": (
            api_key if api_key.startswith("Bearer ") else f"Bearer {api_key}"
        )
    }


async def fetch_all_items(client):
    """Get the full list of available price lists without filtering."""
    logger = logging.getLogger()
    logger.info("ACTION: Fetching all available price lists")

    response = client.get(LIST_ENDPOINT)
    response.raise_for_status()

    data = response.json()
    items = data.get("priceLists", [])
    logger.info(f"STATUS: {len(items)} total items discovered on server")
    return items


async def download_file(client, item, download_dir):
    """Execute the download for a specific item."""
    logger = logging.getLogger()
    brand_code = item.get("brandCode", "UNKNOWN")

    # Generate filename based on Brand and Date
    date_str = item.get("createdDateTime", "current")
    if "T" in date_str:
        date_str = date_str.split("T")[0].replace("-", "")

    filename = f"{brand_code}_{date_str}.txt"
    file_path = os.path.join(download_dir, filename)

    try:
        logger.info(f"DOWNLOADING: {brand_code} as {filename}")
        params = {"brandCode": brand_code}

        with client.stream("GET", DOWNLOAD_ENDPOINT, params=params) as response:
            if response.status_code == 200:
                with open(file_path, "wb") as f:
                    for chunk in response.iter_bytes():
                        f.write(chunk)
                return True
            else:
                logger.error(f"SERVER ERROR: {response.status_code} for {brand_code}")
                return False
    except Exception as e:
        logger.error(f"IO ERROR: Failed to save {brand_code}: {str(e)}")
        return False


async def run(supplier_name="apf"):
    """Main execution sequence."""
    dirs = create_run_directory(supplier_name)
    logger = setup_logging(dirs["base_dir"], dirs["log_dir"])

    logger.info(f"--- STARTING APF DIRECT DOWNLOAD: {dirs['run_id']} ---")

    headers = await get_auth_headers(supplier_name)
    if not headers:
        return

    files_downloaded = 0
    try:
        with httpx.Client(base_url=BASE_URL, headers=headers, timeout=120.0) as client:
            # 1. Fetch the full list
            all_items = await fetch_all_items(client)

            # 2. Download everything found
            for item in all_items:
                success = await download_file(client, item, dirs["download_dir"])
                if success:
                    files_downloaded += 1

    except Exception as system_err:
        logger.critical(f"UNEXPECTED SYSTEM ERROR: {str(system_err)}")

    finally:
        logger.info(f"--- COMPLETED: {files_downloaded} files processed ---")
        log_report(logger, files_downloaded, dirs["start_time"])


if __name__ == "__main__":
    run_async(run("apfautoparts"))
