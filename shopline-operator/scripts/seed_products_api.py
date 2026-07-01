#!/usr/bin/env python3
"""
Create products in a SHOPLINE store via the Admin REST API (bulk).

Auth: needs a store handle + an Admin API access token with `write_products`.
  export SHOPLINE_HANDLE=yourhandle          # from yourhandle.myshopline.com
  export SHOPLINE_TOKEN=eyJ...               # Bearer access token
  export SHOPLINE_API_VERSION=v20260301      # optional, date-based version

Usage:
  python3 seed_products_api.py --products products.json --check    # verify auth
  python3 seed_products_api.py --products products.json --dry-run  # print 1 payload
  python3 seed_products_api.py --products products.json            # create all

products.json = list of objects; keys: title (req), price (req), vendor,
category, description, image (or images[]), sku, compare_at_price, quantity,
status ("active"|"draft"|"archived"), tags[], weight, weight_unit.
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error

API_VERSION = os.environ.get("SHOPLINE_API_VERSION", "v20260301")
HANDLE = os.environ.get("SHOPLINE_HANDLE", "").strip()
TOKEN = os.environ.get("SHOPLINE_TOKEN", "").strip()
PAUSE = 0.6  # seconds between calls (be gentle on rate limits)


def api_url(path):
    return f"https://{HANDLE}.myshopline.com/admin/openapi/{API_VERSION}/{path}"


def request(method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {TOKEN}")
    req.add_header("Content-Type", "application/json; charset=utf-8")
    req.add_header("accept", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")
    except urllib.error.URLError as e:
        return 0, str(e)


def payload(p):
    img = p.get("image") or (p.get("images") or [None])[0]
    desc = p.get("description", "")
    if desc and "<" not in desc:
        desc = f"<p>{desc}</p>"
    prod = {
        "title": p["title"],
        "body_html": desc,
        "vendor": p.get("vendor", ""),
        "product_category": p.get("category", ""),
        "status": p.get("status", "active"),
        "tags": p.get("tags", []),
        "variants": [{
            "sku": p.get("sku", ""),
            "price": f'{float(p["price"]):.2f}',
            "inventory_tracker": True,
            "inventory_policy": p.get("inventory_policy", "deny"),
            "required_shipping": True,
            "taxable": True,
        }],
    }
    if p.get("compare_at_price") not in (None, ""):
        prod["variants"][0]["compare_at_price"] = f'{float(p["compare_at_price"]):.2f}'
    if p.get("weight"):
        prod["variants"][0]["weight"] = f'{float(p["weight"]):.2f}'
        prod["variants"][0]["weight_unit"] = p.get("weight_unit", "kg")
    if img:
        prod["media"] = [{"content_type": "IMAGE", "original_source": img, "alt": p["title"]}]
    return {"product": prod}


def preflight():
    if not HANDLE or not TOKEN:
        sys.exit("ERROR: set SHOPLINE_HANDLE and SHOPLINE_TOKEN env vars.")
    status, body = request("GET", api_url("products/products.json?limit=1"))
    print(f"[preflight] GET products -> HTTP {status}\n{body[:400]}")
    if status not in (200, 201):
        sys.exit("Auth/connection failed. Fix credentials/scope (write_products) first.")
    print("[preflight] OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--products", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(os.path.expanduser(args.products), "r", encoding="utf-8") as f:
        products = json.load(f)

    if args.dry_run:
        print(json.dumps(payload(products[0]), indent=2))
        print(f"\nTotal to create: {len(products)}")
        return
    preflight()
    if args.check:
        return
    ok = fail = 0
    for i, p in enumerate(products):
        status, body = request("POST", api_url("products/products.json"), payload(p))
        if status in (200, 201):
            ok += 1
            print(f"[{i+1}/{len(products)}] OK   {p['title']}")
        else:
            fail += 1
            print(f"[{i+1}/{len(products)}] FAIL {status} {p['title']}: {body[:200]}")
        time.sleep(PAUSE)
    print(f"\nDone. Created {ok}, failed {fail}, total {len(products)}.")


if __name__ == "__main__":
    main()
