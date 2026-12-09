import json
import logging
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

from amazon_api import call_amazon

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
MAX_WORKERS = 5  # match your plan's concurrency limit
CONTEXT = {"domain": "com", "light_request": "true"}


def fetch(asin):
    start = time.perf_counter()
    status, body, credits = call_amazon("product", {"query": asin, **CONTEXT})
    return {"asin": asin, "status": status, "credits": credits,
            "seconds": round(time.perf_counter() - start, 2),
            "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "context": CONTEXT, "body": body}


asins = open(sys.argv[1]).read().split()
ok = failed = credits = 0
with open(sys.argv[2], "w") as out, ThreadPoolExecutor(MAX_WORKERS) as pool:
    for future in as_completed(pool.submit(fetch, asin) for asin in asins):
        row = future.result()
        out.write(json.dumps(row) + "\n")
        credits += row["credits"]
        if row["status"] == 200:
            ok += 1
        else:
            failed += 1

print(f"{ok} ok, {failed} failed, {credits} credits")
