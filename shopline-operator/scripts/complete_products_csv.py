#!/usr/bin/env python3
"""
Fill EMPTY optional fields in an existing SHOPLINE product-import CSV with sane,
realistic values so a test/demo catalog looks production-grade.

Only fills cells that are BLANK (never overwrites your data).
Leaves variant/Option columns untouched (blank = correct for single-SKU rows).

Usage:
  python3 complete_products_csv.py --in import.csv                 # in place (+ .bak)
  python3 complete_products_csv.py --in import.csv --out done.csv  # to new file
  python3 complete_products_csv.py --in import.csv --cost-ratio 0.8 --barcode-prefix 860

Fills: Subtitle, SEO title, SEO description, SEO keywords, SPU, Path,
Cost per item (price*ratio), Barcode (valid UPC-A), SKU tax policy=T,
SKU shipping policy=T, Published/Status defaults.
"""
import argparse
import csv
import os
import re


def upc_a(num11):
    d = [int(c) for c in num11]
    total = sum(d[0::2]) * 3 + sum(d[1::2])
    return num11 + str((10 - total % 10) % 10)


def strip_html(s):
    return re.sub(r"<[^>]+>", " ", s or "").replace("&amp;", "&").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", default=None, help="default: overwrite --in (+ .bak backup)")
    ap.add_argument("--cost-ratio", type=float, default=0.82, help="Cost per item = price * ratio")
    ap.add_argument("--barcode-prefix", default="860", help="UPC-A leading digits")
    ap.add_argument("--store-name", default="", help="appended to SEO titles, e.g. '| My Store'")
    args = ap.parse_args()
    src = os.path.expanduser(args.src)
    out = os.path.expanduser(args.out) if args.out else src

    with open(src, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    desc_row, header = rows[0], rows[1]
    data = [r for r in rows[2:] if any(c.strip() for c in r)]
    idx = {h.strip(): i for i, h in enumerate(header)}

    def col(name):
        if name in idx:
            return idx[name]
        for k, v in idx.items():
            if k.rstrip("*").strip() == name.rstrip("*").strip():
                return v
        return None

    def setblank(row, name, value):
        i = col(name)
        if i is not None and i < len(row) and not row[i].strip():
            row[i] = value

    for seq, row in enumerate(data, start=1):
        if len(row) < len(header):
            row += [""] * (len(header) - len(row))
        title = row[col("Title")] if col("Title") is not None else ""
        vendor = row[col("Vendor")] if col("Vendor") is not None else ""
        handle = row[col("Handle")] if col("Handle") is not None else ""
        cat = row[col("Custom Product Type")] if col("Custom Product Type") is not None else ""
        price = row[col("SKU price")] if col("SKU price") is not None else "0"
        plain = strip_html(row[col("Product description html")]) if col("Product description html") is not None else ""
        m = re.search(r"\(([^)]*)\)", title)
        spec = m.group(1).strip() if m else ""

        setblank(row, "Subtitle", spec.replace("/", " · ") if spec else (f"{vendor} {cat}".strip()))
        setblank(row, "SPU", f"SPU-{seq:04d}")
        setblank(row, "SEO title", (f"{title} {args.store_name}".strip())[:255])
        setblank(row, "SEO description",
                 f"Buy the {title}. {plain} In stock now with fast shipping.".strip()[:1024])
        kw = [x for x in ([vendor, cat] + spec.split("/")) if x]
        setblank(row, "SEO keywords", ",".join(kw)[:500])
        setblank(row, "Path", f"/products/{handle}" if handle else "")
        try:
            setblank(row, "Cost per item", f"{float(price) * args.cost_ratio:.2f}")
        except ValueError:
            pass
        setblank(row, "Barcode (ISBN, UPC, GTIN, etc.)", upc_a(f"{args.barcode_prefix}{seq:08d}"[:11].ljust(11, '0')))
        setblank(row, "SKU tax policy", "T")
        setblank(row, "SKU shipping policy", "T")
        setblank(row, "Published", "Y")
        setblank(row, "Status", "Y")

    if out == src:
        with open(src, "r", encoding="utf-8-sig", newline="") as a, \
             open(src + ".bak", "w", encoding="utf-8-sig", newline="") as b:
            b.write(a.read())
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        w.writerow(desc_row)
        w.writerow(header)
        w.writerows(data)
    print(f"Completed {len(data)} rows -> {out}" + ("" if out != src else f" (backup: {src}.bak)"))


if __name__ == "__main__":
    main()
