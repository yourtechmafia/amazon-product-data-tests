import logging

from amazon_api import call_amazon

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

asins, sponsored, duplicates = [], 0, 0
status, results, credits = call_amazon(
    "search", {"query": "mechanical keyboard", "domain": "com", "pages": 1}
)
for item in results.get("products", []):
    if item["is_sponsored"]:
        sponsored += 1
    elif item["asin"] in asins:
        duplicates += 1
    else:
        asins.append(item["asin"])

print(f"{len(results.get('products', []))} results: {len(asins)} organic ASINs, "
      f"{sponsored} sponsored, {duplicates} duplicates")
print(asins[:10])

with open("asins.txt", "w") as out:  # input for batch_asins.py
    out.write("\n".join(asins) + "\n")
