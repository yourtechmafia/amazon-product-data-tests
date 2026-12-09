"""Feed the saved edge-case probes (research/probes) through article/normalize.py."""
import json, subprocess, sys, pathlib
P = pathlib.Path("../../research/probes")
cases = [("product-rivendell-uk", {"domain": "co.uk"}), ("retest-uk-zip", {"domain": "co.uk", "zip_code": "SW1A 1AA"}),
         ("product-invalid", {"domain": "com"}), ("product-bogus", {"domain": "com"}),
         ("product-notasin", {"domain": "com"}), ("product-hanes", {"domain": "com"})]
rows = []
for name, ctx in cases:
    d = json.load(open(P / f"{name}.json"))
    rows.append({"asin": d["params"]["query"], "status": d["status"], "credits": int(d["headers"].get("spb-cost", 0)),
                 "captured_at": "2026-12-09T12:00:00+00:00", "context": ctx, "body": d["body"]})
# synthetic: wrong types the model must reject
bad = json.loads(json.dumps(rows[-1])); bad["asin"] = "synthetic-bad"; bad["body"]["rating"] = 7; bad["body"]["product_name"] = ""
rows.append(bad)
open("harness/edge/raw.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows))
subprocess.run([sys.executable, "article/normalize.py", "harness/edge/raw.jsonl", "harness/edge/ok.jsonl", "harness/edge/failed.jsonl"], check=True)
for f in ("ok", "failed"):
    for line in open(f"harness/edge/{f}.jsonl"):
        r = json.loads(line); print(f.upper(), r["asin"], r.get("price"), r.get("currency"), r.get("availability_normalized"), r.get("flags"), (r.get("reason") or "")[:230].replace("\n", " | "))
