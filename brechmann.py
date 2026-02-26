# """
# Brechmann Parts Scraper - Email triggered download
# """
# import asyncio
# import logging
# import os
# from utils import (
#     create_run_directory,
#     setup_logging,
#     log_page_state,
#     check_server_error,
#     init_browser,
#     cleanup,
#     log_report
# )

# # Site-specific configuration
# LOGIN_URL = "https://www.brechmann.parts/account/login"
# USERNAME_SELECTOR = "#loginMail"
# PASSWORD_SELECTOR = "#loginPassword"
# LOGIN_BUTTON_SELECTOR = 'button.btn-primary:has-text("Login")'

# # Cookie Popup Selectors
# COOKIE_MODAL = ".ccm-modal-inner"
# ACCEPT_ALL_BUTTON = "button.ccm--button-primary[data-full-consent='true']"

# # Dashboard & Export Selectors
# EXPORT_PAGE_URL = "https://www.brechmann.parts/dashboard/price-list" # Adjust based on actual navigation
# DROPDOWN_CONTAINER = ".choices__inner"
# # Targets only selectable items, ignoring those with 'choices__item--disabled'
# AVAILABLE_BRANDS_SELECTOR = ".choices__list--dropdown .choices__item--selectable:not(.choices__item--disabled)"
# SUBMIT_EXPORT_BUTTON = "button[type='submit']"

# # Error message container
# ERROR_SELECTOR = ".alert-danger, .flashbags .alert"

# async def handle_cookies(page):
#     """Detect and accept the cookie consent modal."""
#     logger = logging.getLogger()
#     try:
#         logger.info("ACTION: Checking for cookie consent modal")
#         # Wait a short period for the modal to pop up
#         await page.wait_for_selector(COOKIE_MODAL, timeout=5000)
#         logger.info("UI STATE: Cookie modal detected. Clicking 'Accept all'.")
#         await page.click(ACCEPT_ALL_BUTTON)
#         # Wait for modal to disappear
#         await page.wait_for_hidden(COOKIE_MODAL)
#     except Exception:
#         logger.info("UI STATE: No cookie modal appeared or already accepted.")

# async def login(page, username, password, screenshot_dir):
#     """Handle the login process for Brechmann Parts."""
#     logger = logging.getLogger()
#     logger.info("ACTION: Navigating to Brechmann Login")
    
#     response = await page.goto(LOGIN_URL, wait_until="networkidle")
    
#     if check_server_error(response):
#         await log_page_state(page, screenshot_dir, "server_error_at_login", response)
#         raise Exception(f"Server error during login: {response.status}")

#     # Handle the cookie popup before interacting with login
#     await handle_cookies(page)

#     # 1. Fill Credentials
#     logger.info("ACTION: Entering Credentials")
#     await page.wait_for_selector(USERNAME_SELECTOR, state="visible")
#     await page.fill(USERNAME_SELECTOR, username)
#     await page.fill(PASSWORD_SELECTOR, password)
    
#     # 2. Submit
#     logger.info("ACTION: Submitting Login")
#     async with page.expect_navigation(wait_until="networkidle"):
#         await page.click(LOGIN_BUTTON_SELECTOR)
    
#     # 3. Check for failure
#     if await page.query_selector(ERROR_SELECTOR):
#         error_text = await page.inner_text(ERROR_SELECTOR)
#         logger.error(f"LOGIN REJECTED: {error_text.strip()}")
#         await log_page_state(page, screenshot_dir, "login_rejected")
#         raise Exception("Login rejected by Brechmann")
    
#     logger.info("SUCCESS: Logged in to Brechmann")

# async def navigate_and_export(page, dirs):
#     """Identify available brands and trigger exports."""
#     logger = logging.getLogger()
#     export_count = 0
    
#     logger.info(f"ACTION: Navigating to Export Page: {EXPORT_PAGE_URL}")
#     await page.goto(EXPORT_PAGE_URL, wait_until="networkidle")

#     # 1. Open the Choices.js dropdown
#     await page.wait_for_selector(DROPDOWN_CONTAINER)
#     await page.click(DROPDOWN_CONTAINER)

#     # 2. Identify available brands (excluding disabled ones)
#     brand_elements = await page.query_selector_all(AVAILABLE_BRANDS_SELECTOR)
    
#     brands_to_process = []
#     for el in brand_elements:
#         name = (await el.inner_text()).strip()
#         val = await el.get_attribute("data-value")
#         element_id = await el.get_attribute("id")
#         # Only add if it has a value (disabled items usually have empty data-value)
#         if val:
#             brands_to_process.append({"name": name, "id": element_id})

#     logger.info(f"UI STATE: Found {len(brands_to_process)} available brands for export.")

#     for brand in brands_to_process:
#         logger.info(f"ACTION: Processing Export for brand: {brand['name']}")
#         try:
#             # Ensure dropdown is open
#             if not await page.is_visible(f"#{brand['id']}"):
#                 await page.click(DROPDOWN_CONTAINER)
            
#             # Select the brand and click export
#             await page.click(f"#{brand['id']}")
#             await page.click(SUBMIT_EXPORT_BUTTON)
            
#             logger.info(f"SUCCESS: Export triggered for {brand['name']}")
#             export_count += 1
            
#             # Wait for any success message or UI reset
#             await asyncio.sleep(2)
#             # Re-navigate if the form submission changed the URL
#             if page.url != EXPORT_PAGE_URL:
#                 await page.goto(EXPORT_PAGE_URL, wait_until="networkidle")
                
#         except Exception as e:
#             logger.error(f"FAILED to trigger export for {brand['name']}: {str(e)}")
#             continue

#     return export_count

# async def run(username, password, headless=True):
#     """Main Brechmann scraper entry point."""
#     dirs = create_run_directory("brechmann") 
#     logger = setup_logging(dirs["base_dir"], dirs["log_dir"])
    
#     logger.info(f"--- STARTING BRECHMANN SCRAPER ---")
    
#     playwright, browser, page = await init_browser(headless=headless)
#     exports_triggered = 0
    
#     try:
#         await login(page, username, password, dirs["screenshot_dir"])
#         exports_triggered = await navigate_and_export(page, dirs)

#     except Exception as system_err:
#         logger.critical(f"UNEXPECTED SYSTEM ERROR: {str(system_err)}")
#         if not page.is_closed():
#             await log_page_state(page, dirs["screenshot_dir"], "crash_dump")
    
#     finally:
#         await cleanup(browser, playwright)
#         log_report(logger, exports_triggered, dirs["start_time"])

# if __name__ == "__main__":
#     # Insert credentials here
#     asyncio.run(run("orders@ucalexports.com", "ucalexports", headless=False))