"""Build the 100-ASIN test list: organic search results for 8 keywords, deduped, round-robin."""
import json
import sys
from itertools import zip_longest

sys.path.insert(0, "article")
from amazon_api import call_amazon  # noqa: E402

KEYWORDS = ["mechanical keyboard", "coffee maker", "running shoes men", "lego set",
            "protein powder", "iphone 16 case", "board games for adults", "vitamin d3"]
per_keyword, log = [], {}
for kw in KEYWORDS:
    status, res, credits = call_amazon("search", {"query": kw, "domain": "com", "pages": 1})
    items = res.get("products", [])
    organic = []
    for it in items:
        if not it["is_sponsored"] and it["asin"] not in organic:
            organic.append(it["asin"])
    log[kw] = {"status": status, "credits": credits, "rows": len(items),
               "unique_asins": len({i["asin"] for i in items}),
               "sponsored": sum(i["is_sponsored"] for i in items),
               "price_zero_or_missing": sum(1 for i in items if not i.get("price")),
               "organic_unique": len(organic)}
    per_keyword.append(organic)
    print(kw, log[kw])

asins = []
for row in zip_longest(*per_keyword):
    for a in row:
        if a and a not in asins:
            asins.append(a)
asins = asins[:100]
open("data/asins.txt", "w").write("\n".join(asins) + "\n")
json.dump(log, open("data/search_stats.json", "w"), indent=2)
print(len(asins), "ASINs written")
