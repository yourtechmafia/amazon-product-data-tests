"""Same ASINs under different delivery locations and marketplaces."""
import json, sys
sys.path.insert(0, "article")
from amazon_api import call_amazon
from concurrent.futures import ThreadPoolExecutor
asins = open("data/asins.txt").read().split()
us = asins[:10]
jobs = [(a, {"domain": "com"}) for a in us] + [(a, {"domain": "com", "zip_code": z}) for a in us for z in ("90210", "60601")]
jobs += [(a, {"domain": d}) for a in us[:5] for d in ("co.uk", "de")]
def run(job):
    a, ctx = job
    s, b, c = call_amazon("product", {"query": a, **ctx})
    keep = {k: b.get(k) for k in ("price", "price_buybox", "currency", "stock", "delivery", "product_name")} if s == 200 else b
    return {"asin": a, "context": ctx, "status": s, "credits": c, "result": keep}
with ThreadPoolExecutor(5) as pool:
    out = list(pool.map(run, jobs))
json.dump(out, open("data/localization.json", "w"), indent=1)
print(sum(r["credits"] for r in out), "credits;", sum(r["status"] == 200 for r in out), "/", len(out), "ok")
