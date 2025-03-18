#!/usr/bin/env python3
"""
Kalshi PDF Scraper - Minimal Final
----------------------------------
- Assumes "View full rules" always opens a new tab with the PDF's S3 URL.
- Minimizes logging.
- Uses a local directory ('pdfs') for storing downloaded PDFs.
- API key placeholders are loaded from config.py.
"""

import os
import time
import requests
from typing import List, Dict
from urllib.parse import urlsplit, urlunsplit

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException
)
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from webdriver_manager.chrome import ChromeDriverManager
from concurrent.futures import ThreadPoolExecutor, as_completed

import config

# ----------- CONFIG ------------
# Use API keys from config
API_PUBLIC = config.API_PUBLIC.strip()
API_PRIVATE = config.API_PRIVATE.strip()
EVENTS_API_URL = config.EVENTS_API_URL

# Use a local directory for storing downloaded PDFs
DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "pdfs")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

MAX_RETRIES_EVENT = 3
MAX_WORKERS = 5
WAIT_REDIRECT_SEC = 10
WAIT_BUTTON_SEC = 10
WAIT_NEW_TAB_SEC = 10
PDF_URL_DOMAIN = "kalshi-public-docs.s3.amazonaws.com/contract_terms/"

# --------------------------------

def create_driver() -> webdriver.Chrome:
    """
    Create a fresh Chrome driver in headless mode, with minimal logs.
    """
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(60)
    return driver

def fetch_events(api_public: str, api_private: str) -> List[Dict]:
    """
    Grab all events from the Kalshi API with minimal backoff on 429 responses.
    """
    events = []
    s = requests.Session()
    cursor = None

    while True:
        params = {"cursor": cursor} if cursor else {}
        resp_data = None
        for attempt in range(5):
            try:
                resp = s.get(
                    EVENTS_API_URL,
                    headers={
                        "X-API-PUBLIC": api_public,
                        "X-API-PRIVATE": api_private,
                        "Content-Type": "application/json",
                    },
                    params=params,
                    timeout=30
                )
                if resp.status_code == 429:
                    time.sleep(1 << attempt)  # Exponential backoff
                elif resp.status_code == 200:
                    resp_data = resp.json()
                    break
                else:
                    break
            except Exception as ex:
                print(f"Error fetching events: {ex}")
        if not resp_data:
            break

        new_events = resp_data.get("events", [])
        events.extend(new_events)
        cursor = resp_data.get("cursor")
        if not cursor:
            break

    return events

def download_pdf(pdf_url: str, local_path: str) -> bool:
    """
    Download the file from `pdf_url` to `local_path`.
    Skip download if the file already exists.
    Return True if the download was successful.
    """
    if os.path.exists(local_path):
        return True

    s = requests.Session()
    try:
        r = s.get(pdf_url, stream=True, timeout=30)
        if r.status_code == 200:
            with open(local_path, "wb") as f:
                for chunk in r.iter_content(4096):
                    if chunk:
                        f.write(chunk)
            return True
    except Exception as ex:
        print(f"Error downloading PDF: {ex}")
    return False

def wait_for_redirect(driver: webdriver.Chrome, old_url: str, timeout=WAIT_REDIRECT_SEC) -> None:
    """
    Wait up to `timeout` seconds for the driver's current URL to differ from old_url.
    """
    start = time.time()
    while time.time() - start < timeout:
        if driver.current_url != old_url:
            return
        time.sleep(0.5)

def process_event(e: Dict, idx: int, total: int) -> bool:
    """
    Process an event:
    - Navigate to the event URL.
    - Wait for redirect.
    - Find and click the "View full rules" button.
    - Wait for a new tab and switch to it.
    - Check the URL and download the PDF.
    """
    ticker = e.get("series_ticker")
    title = e.get("title", ticker)
    if not ticker:
        return False

    event_url = f"https://kalshi.com/markets/{ticker.lower()}"
    driver = create_driver()
    try:
        print(f"[{idx}/{total}] Processing: {title}")
        driver.get(event_url)

        # Wait for redirect from partial to canonical URL
        old_url = driver.current_url
        wait_for_redirect(driver, old_url)

        # Wait for presence of "View full rules" button
        wait = WebDriverWait(driver, WAIT_BUTTON_SEC)
        button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'View full rules')]"))
        )

        # Grab original handle, then click the button
        original_handle = driver.current_window_handle
        button.click()

        # Wait for new tab
        start = time.time()
        pdf_tab_handle = None
        while time.time() - start < WAIT_NEW_TAB_SEC:
            if len(driver.window_handles) > 1:
                for h in driver.window_handles:
                    if h != original_handle:
                        pdf_tab_handle = h
                        break
            if pdf_tab_handle:
                break
            time.sleep(0.5)

        if not pdf_tab_handle:
            return False

        # Switch to the new tab
        driver.switch_to.window(pdf_tab_handle)

        # Wait for the URL to include the expected PDF domain
        s_start = time.time()
        pdf_url = None
        while time.time() - s_start < WAIT_NEW_TAB_SEC:
            cur = driver.current_url
            if PDF_URL_DOMAIN in cur:
                pdf_url = cur
                break
            time.sleep(0.5)

        if not pdf_url:
            return False

        # Download PDF
        safe_title = title.replace("/", "_").replace(" ", "_")
        local_path = os.path.join(DOWNLOAD_DIR, f"{safe_title}_full_rules.pdf")
        ok = download_pdf(pdf_url, local_path)
        return ok
    except Exception as ex:
        print(f"Error processing event: {ex}")
        return False
    finally:
        driver.quit()

def worker_wrapper(e: Dict, idx: int, total: int) -> bool:
    """
    Retry processing an event up to MAX_RETRIES_EVENT times.
    """
    for attempt in range(1, MAX_RETRIES_EVENT + 1):
        ok = process_event(e, idx, total)
        if ok:
            return True
        time.sleep(1)
    return False

def main():
    print("Fetching events ...")
    events = fetch_events(API_PUBLIC, API_PRIVATE)
    total = len(events)
    print(f"Fetched {total} events.")

    success_count = 0
    fail_count = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_map = {
            executor.submit(worker_wrapper, e, i, total): e
            for i, e in enumerate(events, start=1)
        }
        for future in as_completed(future_map):
            e = future_map[future]
            ok = future.result()
            if ok:
                success_count += 1
            else:
                fail_count += 1

    print(f"Done. Success={success_count}, Fail={fail_count}, Total={total}")

if __name__ == "__main__":
    main()
