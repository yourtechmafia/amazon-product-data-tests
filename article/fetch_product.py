import json
import logging

from amazon_api import call_amazon

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

status, product, credits = call_amazon("product", {"query": "B0BNWCWG7L", "domain": "com"})

fields = ["asin", "parent_asin", "product_name", "brand", "price", "price_buybox",
          "currency", "stock", "rating", "reviews_count", "url"]
print(json.dumps({name: product.get(name) for name in fields}, indent=2))
