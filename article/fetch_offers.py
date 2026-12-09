import logging

from amazon_api import call_amazon

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

status, offers, credits = call_amazon("pricing", {"asin": "B0BNWCWG7L", "domain": "com"})

for offer in offers.get("pricing", []):
    total = offer["price"] + offer["price_shipping"]
    print(f"{offer['seller']:<24} {offer['condition']:<5} "
          f"{offer['price']:>8.2f} + {offer['price_shipping']:>5.2f} shipping = {total:>8.2f} {offer['currency']}")
