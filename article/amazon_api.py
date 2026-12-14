import logging
import os
import random
import time

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["SCRAPINGBEE_API_KEY"]
BASE_URL = "https://app.scrapingbee.com/api/v1/amazon"
RETRY_STATUSES = {429, 500, 502, 503, 504}

log = logging.getLogger("amazon")


def call_amazon(endpoint, params, max_attempts=4):
    """Call a ScrapingBee Amazon endpoint. Returns (status, body, credits for all attempts)."""
    credits = 0
    for attempt in range(1, max_attempts + 1):
        try:
            resp = requests.get(
                f"{BASE_URL}/{endpoint}",
                headers={"Authorization": f"Bearer {API_KEY}"},
                params=params,
                timeout=60,  # the API retries internally for up to 30 s
            )
        except requests.RequestException as exc:  # timeouts, dropped connections
            status, body = None, {"error": type(exc).__name__}
        else:
            status = resp.status_code
            credits += int(resp.headers.get("Spb-cost", 0))
            try:
                body = resp.json()
            except ValueError:
                body = {"error": resp.text[:200]}
            if status not in RETRY_STATUSES:
                log.info("%s %s -> %s, %s credits", endpoint, params, status, credits)
                return status, body, credits
        if attempt < max_attempts:
            delay = 2**attempt + random.uniform(0, 1)  # 2, 4, 8 s plus jitter
            log.warning("%s %s -> %s, retry %d in %.1f s", endpoint, params, status, attempt, delay)
            time.sleep(delay)
    log.error("%s %s failed after %d attempts", endpoint, params, max_attempts)
    return status, body, credits
