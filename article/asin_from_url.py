import re

ASIN_IN_URL = re.compile(r"/(?:dp|gp/product|gp/aw/d|product-reviews)/([A-Z0-9]{10})(?=[/?#]|$)")


def asin_from_url(url):
    match = ASIN_IN_URL.search(url)
    return match.group(1) if match else None


for url in [
    "https://www.amazon.com/LEGO-Lord-Rings-Rivendell-10316/dp/B0BNWCWG7L/ref=sr_1_1",
    "https://www.amazon.co.uk/gp/product/B0BNWCWG7L?th=1",
    "https://www.amazon.com/dp/B00KBZOVVS#customerReviews",
    "https://www.amazon.com/s?k=lego+rivendell",
]:
    print(asin_from_url(url), url)
