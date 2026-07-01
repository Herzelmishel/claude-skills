#!/usr/bin/env python3
"""
Build a SHOPLINE product-import CSV from a simple products JSON, matching the
OFFICIAL template headers exactly.

Why read the template instead of hardcoding headers?
  The SHOPLINE "Import locally" file has TWO leading rows:
    row 1 = human-readable field descriptions
    row 2 = machine field keys (Handle, Title*, SKU price, ...)
  The importer needs BOTH rows present. Header names also change across
  template versions, so we copy the real ones from the downloaded template.

Usage:
  # In the store admin: Products > Import > Import locally > "Product template"
  # download it, then:
  python3 build_products_csv.py \
      --template ~/Downloads/template_product_shopline.csv \
      --products products.json \
      --out import.csv

products.json = a JSON list of objects. Recognized keys (all optional except
title + price):
  title, description(html or text), vendor, category, price, compare_at_price,
  sku, image (main image URL), images (list -> first is main), tags (list or
  csv string), collections (list or csv string of collection HANDLES),
  status ("active"|"draft"|"archived" -> Y/N/archived), quantity, weight,
  weight_unit (g|kg|lb|oz), barcode, cost, subtitle, seo_title, seo_description,
  handle (else auto-slug from title).

Non-variant (single SKU) products only. Leave Option* columns empty here;
filling Option1 name turns a product into a variant product.
"""
import argparse
import csv
import io
import json
import os
import re


def slug(title):
    keep = []
    for ch in title.lower():
        if ch.isalnum():
            keep.append(ch)
        elif ch in " -/_":
            keep.append("-")
    s = "".join(keep)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")[:120]


def as_csv(val):
    if val is None:
        return ""
    if isinstance(val, (list, tuple)):
        return ",".join(str(v) for v in val)
    return str(val)


STATUS_MAP = {"active": "Y", "draft": "N", "archived": "archived", "": ""}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True, help="Official SHOPLINE product template CSV")
    ap.add_argument("--products", required=True, help="products JSON (list of objects)")
    ap.add_argument("--out", required=True, help="output CSV path")
    args = ap.parse_args()

    with open(os.path.expanduser(args.template), "r", encoding="utf-8-sig", newline="") as f:
        tmpl = list(csv.reader(f))
    desc_row, header = tmpl[0], tmpl[1]
    ncols = len(header)
    idx = {h.strip(): i for i, h in enumerate(header)}

    def col(name):
        if name in idx:
            return idx[name]
        for k, v in idx.items():
            if k.rstrip("*").strip() == name.rstrip("*").strip():
                return v
        raise KeyError(f"Template column not found: {name}")

    with open(os.path.expanduser(args.products), "r", encoding="utf-8") as f:
        products = json.load(f)

    out_rows = []
    for p in products:
        title = p["title"]
        img = p.get("image") or (p.get("images") or [""])[0]
        desc = p.get("description", "")
        if desc and "<" not in desc:
            desc = f"<p>{desc}</p>"
        row = [""] * ncols
        row[col("Handle")] = p.get("handle") or slug(title)
        row[col("Title")] = title
        row[col("Subtitle")] = p.get("subtitle", "")
        row[col("Product description html")] = desc
        row[col("Vendor")] = p.get("vendor", "")
        row[col("Tags")] = as_csv(p.get("tags"))
        row[col("Collections")] = as_csv(p.get("collections"))
        row[col("Custom Product Type")] = p.get("category", "")
        row[col("Master image")] = img
        row[col("Image")] = img
        if img:
            row[col("Image Alt Text")] = title
            row[col("SKU Image Alt Text")] = title
        row[col("SEO title")] = p.get("seo_title", "")
        row[col("SEO description")] = p.get("seo_description", "")
        row[col("Published")] = "Y" if p.get("status", "active") != "draft" else "N"
        row[col("Status")] = STATUS_MAP.get(str(p.get("status", "active")).lower(), "Y")
        row[col("SKU")] = p.get("sku", "")
        row[col("SKU price")] = f'{float(p["price"]):.2f}'
        if p.get("compare_at_price") not in (None, ""):
            row[col("SKU compare at price")] = f'{float(p["compare_at_price"]):.2f}'
        if p.get("cost") not in (None, ""):
            row[col("Cost per item")] = f'{float(p["cost"]):.2f}'
        row[col("SKU weight")] = f'{float(p["weight"]):.2f}' if p.get("weight") else ""
        row[col("SKU weight unit")] = p.get("weight_unit", "kg") if p.get("weight") else ""
        row[col("SKU Inventory Tracker")] = "T"
        row[col("SKU Inventory Policy")] = p.get("inventory_policy", "deny")
        if p.get("quantity") not in (None, ""):
            row[col("SKU Inventory Quantity")] = str(int(p["quantity"]))
        row[col("Barcode (ISBN, UPC, GTIN, etc.)")] = p.get("barcode", "")
        out_rows.append(row)

    buf = io.StringIO()
    w = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
    w.writerow(desc_row)
    w.writerow(header)
    w.writerows(out_rows)
    with open(os.path.expanduser(args.out), "w", encoding="utf-8-sig", newline="") as f:
        f.write(buf.getvalue())
    print(f"Wrote {len(out_rows)} products -> {args.out} ({ncols} columns)")


if __name__ == "__main__":
    main()
