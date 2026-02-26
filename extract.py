"""
master_runner.py - Orchestrates all extractors
"""
import asyncio
import logging
import apfautoparts
from utils import setup_logging, create_run_directory, get_credentials, get_headless, run_async

# Import your scripts (ensure they have an async run() function)
import autocar
import brechmann
import conex
import materom
import neoparta
import technoparts

async def main():
    """Main orchestrator for all scrapers."""
    # Setup a master log for this entire batch
    dirs = create_run_directory("master_batch")
    logger = setup_logging(dirs["base_dir"], dirs["log_dir"])
    logger.info("--- STARTING ALL SCRAPERS ---")
    
    # Get global settings
    headless = get_headless()
    
    # Define scrapers with their required credentials
    # Each tuple: (name, module, credential_key)
    scrapers = [
        ("AutoCar", autocar, 'autocar'),
        # ("Brechmann", brechmann, 'brechmann'), # Commented out as the downloaded files go to the email and not the local system
        ("Conex", conex, 'conex'),
        ("Materom", materom, 'materom'),
        ("Neoparta", neoparta, 'neoparta'),
        ("Technoparts", technoparts, 'technoparts'),
        ("APF Auto Parts", apfautoparts, 'apfautoparts'),  # Using APF's module as an example
    ]
    
    results = []
    
    for name, module, cred_key in scrapers:
        logger.info(f"STARTING: {name}")
        try:
            # Get credentials for this supplier
            username, password = get_credentials(cred_key)
            
            if not username or not password:
                logger.warning(f"SKIPPED: {name} - Missing credentials in .env file")
                results.append((name, False, "Missing credentials"))
                continue
            
            # Run the scraper with its credentials
            # Most scrapers take (username, password, headless)
            await module.run(username, password, headless=headless)
            logger.info(f"FINISHED: {name}")
            results.append((name, True, None))
            
        except Exception as e:
            logger.error(f"FAILED: {name} with error: {e}")
            results.append((name, False, str(e)))

    # Summary report
    logger.info("--- SCRAPER SUMMARY ---")
    for name, success, error in results:
        status = "SUCCESS" if success else f"FAILED: {error}"
        logger.info(f"  {name}: {status}")
    
    logger.info("--- ALL SCRAPERS COMPLETED ---")

if __name__ == "__main__":
    run_async(main())
