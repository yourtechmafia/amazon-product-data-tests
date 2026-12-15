import json
import sqlite3
import sys

db = sqlite3.connect("observations.db")
db.execute("""CREATE TABLE IF NOT EXISTS observations (
    marketplace TEXT, asin TEXT, context TEXT, captured_at TEXT, parent_asin TEXT,
    price REAL, availability TEXT, buy_box_seller TEXT, rating REAL, review_count INTEGER,
    PRIMARY KEY (marketplace, asin, context, captured_at))""")

for path in sys.argv[1:]:
    rows = [json.loads(line) for line in open(path)]
    with db:  # INSERT OR IGNORE makes reloading the same file harmless
        db.executemany("INSERT OR IGNORE INTO observations VALUES (?,?,?,?,?,?,?,?,?,?)", [
            (r["marketplace"], r["asin"], json.dumps(r["request_context"], sort_keys=True),
             r["captured_at"], r["parent_asin"], r["price"],
             r["availability_normalized"], r["buy_box_seller"], r["rating"], r["review_count"])
            for r in rows])

changes = db.execute("""
    SELECT asin, prev_price, price, prev_availability, availability, prev_seller, buy_box_seller,
           review_count - prev_reviews
    FROM (SELECT *, LAG(captured_at) OVER w AS prev_at, LAG(price) OVER w AS prev_price,
                 LAG(availability) OVER w AS prev_availability,
                 LAG(buy_box_seller) OVER w AS prev_seller, LAG(review_count) OVER w AS prev_reviews
          FROM observations WINDOW w AS (PARTITION BY marketplace, asin, context ORDER BY captured_at))
    WHERE prev_at IS NOT NULL AND (prev_price IS NOT price
          OR prev_availability IS NOT availability OR prev_seller IS NOT buy_box_seller)""")
for asin, old, new, old_stock, stock, old_seller, seller, new_reviews in changes:
    reviews = "reviews n/a" if new_reviews is None else f"{new_reviews:+d} reviews"
    print(f"{asin}: price {old} -> {new}, {old_stock} -> {stock}, "
          f"seller {old_seller} -> {seller}, {reviews}")
