"""Per-field presence across the successful product responses of a batch run."""
import json, sys
B = [r["body"] for r in map(json.loads, open(sys.argv[1])) if r["status"] == 200]
pos = lambda v: isinstance(v, (int, float)) and v > 0
checks = {
    "asin": lambda b: bool(b.get("asin")),
    "parent_asin": lambda b: bool(b.get("parent_asin")),
    "parent_asin differs (has variants)": lambda b: b.get("parent_asin") not in (None, b.get("asin")),
    "variations list": lambda b: bool(b.get("variations")),
    "product_name": lambda b: bool(b.get("product_name")),
    "brand (top-level)": lambda b: bool(b.get("brand")),
    "brand (top-level or product_details)": lambda b: bool(b.get("brand") or (b.get("product_details") or {}).get("brand_name")),
    "description": lambda b: bool(b.get("description")),
    "bullet_points": lambda b: bool(b.get("bullet_points")),
    "price_buybox > 0": lambda b: pos(b.get("price_buybox")),
    "price_strikethrough > 0 (list price)": lambda b: pos(b.get("price_strikethrough")),
    "price_shipping > 0": lambda b: pos(b.get("price_shipping")),
    "coupon": lambda b: bool(b.get("coupon")),
    "currency": lambda b: bool(b.get("currency")),
    "stock text": lambda b: bool(b.get("stock")),
    "featured_merchant name": lambda b: bool((b.get("featured_merchant") or {}).get("name")),
    "Buy Box seller is Amazon.com": lambda b: (b.get("featured_merchant") or {}).get("name") == "Amazon.com",
    "rating": lambda b: pos(b.get("rating")),
    "reviews_count": lambda b: pos(b.get("reviews_count")),
    "reviews (text)": lambda b: bool(b.get("reviews")),
    "images": lambda b: bool(b.get("images")),
    "has_videos": lambda b: b.get("has_videos") is True,
    "category": lambda b: bool(b.get("category")),
    "sales_rank": lambda b: bool(b.get("sales_rank")),
    "delivery": lambda b: bool(b.get("delivery")),
    "is_prime": lambda b: b.get("is_prime") is True,
}
out = {k: {"present": sum(1 for b in B if f(b)), "of": len(B)} for k, f in checks.items()}
for k, v in out.items(): print(f"{k:40} {v['present']:3}/{v['of']} ({100*v['present']/v['of']:.0f}%)")
json.dump(out, open(sys.argv[2], "w"), indent=1)
