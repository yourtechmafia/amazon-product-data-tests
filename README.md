# Amazon product data tests

The test code and results behind ScrapingBee's guide [How to scrape Amazon product data](https://www.scrapingbee.com/blog/how-to-scrape-amazon-product-data/). Every script in the article is a file in `article/`, and every number in the article comes from a run recorded in `data/`.

Tested on December 9, 2026, with Python 3.15.2, requests 2.34.2, pydantic 2.14.4 and python-dotenv 1.2.4, against the ScrapingBee Amazon API (Product, Search and Pricing endpoints) on amazon.com, amazon.co.uk and amazon.de.

## Results at a glance

| Test | Result |
| --- | --- |
| 100-ASIN batch, 5 workers (run 1) | 96 ok, 4 failed, 480 credits, 122 s; median 3.69 s, p95 4.77 s per product |
| Failures | All 4 were vitamin D3 ASINs that redirect to pharmacy.amazon.com: `500 Amazon returned an empty page` on every attempt (including a full-mode retry), 0 credits |
| Run 2, about 10 minutes later | Same 96/4 split. 0 price changes, 4 Buy Box seller changes |
| Search, 8 keywords | 491 rows, 464 unique ASINs, 163 sponsored (33%), 6 with price 0 |
| Field completeness (96 products) | See `data/run1_completeness.json`. Top-level brand 85% (100% with `product_details` fallback), review text 0% |
| 3 US delivery locations (default New York 10017, 90210, 60601), 10 ASINs | Price identical 10/10, delivery promise different 10/10 |
| amazon.co.uk and amazon.de, 5 ASINs | Same ASIN, different availability and price. Black+Decker coffee maker `B01GJOMWVA`: $34.99 and in stock on .com, "Currently unavailable" on .co.uk and .de. Brooks `B0DM37H7G6`: $109.95 on .com, no Buy Box (`price_buybox: -1`) on .co.uk, €191 on .de |
| Localization parameters | `country` matching `domain` (us on .com): 400, 0 credits. `currency=EUR` on .com: still USD. `language` set (es on .com, en on .de): 500 on 3 of 3 requests, 0 credits |
| Search-to-product chain (Dec 14) | 1 search page ("mechanical keyboard") gave 16 organic ASINs; batch fetched 16/16 in 12 s; all 16 normalized; 85 credits (5 + 80). Files in `data/chain/` |
| Error billing | Malformed ASIN: 400, 0 credits. Well-formed ASIN that doesn't exist: 404, 5 credits (3 of 3) |

## Layout

- `article/`: the scripts exactly as printed in the article.
  - `amazon_api.py`: the shared request helper (Bearer auth, timeout, retries with backoff and jitter, logging).
  - `asin_from_url.py`, `fetch_product.py`, `search_asins.py`, `fetch_offers.py`, `batch_asins.py`.
  - `product_record.py` (pydantic model) and `normalize.py`.
  - `history.py`: SQLite observations and change detection.
- `harness/`: the extra test scripts.
  - `build_asin_list.py`: the 100-ASIN list from 8 searches.
  - `completeness.py`: per-field presence.
  - `localization.py`: ZIP and marketplace matrix.
  - `retry_test.py`: retry path against a local server.
  - `edge_cases.py`: saved edge cases through the normalizer. The raw probe files it reads aren't published.
- `data/chain/`: the Dec 14 search-to-product chain run (ASIN list, batch log, normalized records).
- `data/`: ASIN list, search stats, normalized runs, failure files, completeness, localization results and logs (`data/runs/`). Raw API responses (`data/raw/`) aren't published, because they're copies of Amazon page content.

## Run it

```bash
uv sync
echo "SCRAPINGBEE_API_KEY=your_api_key_here" > .env
cd article
uv run python fetch_product.py
uv run python batch_asins.py ../data/asins.txt run1.jsonl
uv run python normalize.py run1.jsonl run1_normalized.jsonl run1_failed.jsonl
uv run python history.py run1_normalized.jsonl
```

A full 100-ASIN run costs about 500 ScrapingBee credits. Amazon's [Conditions of Use](https://www.amazon.com/conditionsofuse) apply to how you use the data, so check them for your use case.
