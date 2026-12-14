import json
import re
import sys

from product_record import ProductRecord

CURRENCY = {"com": "USD", "co.uk": "GBP", "de": "EUR", "fr": "EUR", "ca": "CAD", "co.jp": "JPY"}
# Check "currently unavailable" first: that message also says "back in stock".
STOCK = [("currently unavailable", "unavailable"), ("out of stock", "out_of_stock"),
         ("in stock soon", "out_of_stock"), (r"only \d+ left", "low_stock"),
         ("^in stock", "in_stock")]


def positive(value):
    """The API uses 0 and -1 when there's no price. Treat both as missing."""
    return float(value) if isinstance(value, (int, float)) and value > 0 else None


def availability(stock):
    text = (stock or "").strip().lower()
    return next((label for pattern, label in STOCK if re.search(pattern, text)), "unknown")


def normalize(row):
    body, context = row["body"], row["context"]
    details, delivery = body.get("product_details") or {}, body.get("delivery") or []
    record = {
        "source": "scrapingbee",
        "marketplace": f"amazon.{context['domain']}",
        "asin": body["asin"],
        "parent_asin": body.get("parent_asin") or None,
        "captured_at": row["captured_at"],
        "request_context": context,
        "title": body.get("product_name"),
        "brand": body.get("brand") or details.get("brand_name"),
        "currency": body.get("currency"),
        "price": positive(body.get("price_buybox")),
        "list_price": positive(body.get("price_strikethrough")),
        "shipping": 0.0 if any(d.get("type") == "FREE delivery" for d in delivery) else None,
        "availability_raw": body.get("stock") or None,
        "availability_normalized": availability(body.get("stock")),
        "rating": positive(body.get("rating")),
        "review_count": body.get("reviews_count"),
        "buy_box_seller": (body.get("featured_merchant") or {}).get("name"),
        "variation_count": len(body.get("variations") or []),
        "flags": [],
    }
    if record["price"] is None:  # -1 means no Buy Box. Any other gap is unexplained.
        no_buy_box = body.get("price_buybox") == -1
        record["flags"].append("no_buy_box_price" if no_buy_box else "price_missing")
    if record["currency"] != CURRENCY.get(context["domain"], record["currency"]):
        record["flags"].append("currency_mismatch")
    return record


with open(sys.argv[2], "w") as good, open(sys.argv[3], "w") as failed:
    for line in open(sys.argv[1]):
        row = json.loads(line)
        try:
            if row["status"] != 200:
                raise ValueError(f"HTTP {row['status']}: {row['body']}")
            good.write(ProductRecord(**normalize(row)).model_dump_json() + "\n")
        except (ValueError, KeyError, AttributeError, TypeError) as exc:  # bad or odd bodies
            failed.write(json.dumps({"asin": row["asin"], "captured_at": row["captured_at"],
                                     "reason": str(exc)}) + "\n")
