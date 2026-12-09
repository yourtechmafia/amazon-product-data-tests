"""Check call_amazon's retry path against a local server: 429, 503, then 200; and 404 is not retried."""
import json, logging, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
sys.path.insert(0, "article")
import amazon_api
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
script = {"product": [429, 503, 200], "missing": [404]}
seen = []
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        ep = self.path.split("/")[-1].split("?")[0]; code = script[ep].pop(0); seen.append((ep, code, self.headers.get("Authorization", "")[:7]))
        self.send_response(code); self.send_header("Spb-cost", "5" if code in (200, 404) else "0"); self.end_headers()
        self.wfile.write(json.dumps({"ok": code == 200} if code != 404 else {"error": "Product not found"}).encode())
    def log_message(self, *a): pass
srv = HTTPServer(("127.0.0.1", 8765), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
amazon_api.BASE_URL = "http://127.0.0.1:8765"
print(amazon_api.call_amazon("product", {"query": "B0BNWCWG7L"}))
print(amazon_api.call_amazon("missing", {"query": "B0ZZZZZZZ9"}))
print("server saw:", seen)
srv.shutdown()
