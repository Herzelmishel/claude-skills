# SHOPLINE Product CSV Import — Field Reference & Traps

The fast path for bulk catalog work. Verified hands-on against a live `myshopline.com` store.

## Where
Admin → **Products → Import → Import locally**. Download the **Product template** link inside that dialog first. (There are other Import options — "Import from Shopify", "Shopify one-click migration" — ignore them for local CSV.)

> ⚠️ **The #1 trap: wrong importer.** The **Inventory** page (Products → Inventory → Import) also has an importer, but it expects an *inventory* template (SKU/location/qty). Feeding it a product CSV fails with **"Illegal parameter"**. Product/collection data must go through **Products → Import → Import locally**.

## Template shape (CRITICAL)
The downloaded template has **TWO leading rows**, then data:
- **Row 1** = human-readable field descriptions
- **Row 2** = machine field keys (the real headers)
- **Row 3+** = data

The importer needs **both** rows. Keep them verbatim; append data from row 3. Don't rename/reorder headers. Save as **UTF-8 with BOM** to avoid garbled text. `Title*` is the only required product field (plus a variant `price`); a valid main image and Handle are strongly recommended.

## The 50 columns (exact header keys, in order)
```
Handle, Variant id, Title*, Subtitle, Product description html, SPU, Vendor, Tags,
Collections, Master image, Image Alt Text, SEO title, SEO description, SEO keywords,
Published, Status, Standardized Product Type, Custom Product Type, SKU,
Option1 name, Option1 value, Option2 name, Option2 value, Option3 name, Option3 value,
Option4 name, Option4 value, Option5 name, Option5 value,
Option1 value image, Option2 value image, Option3 value image, Option4 value image, Option5 value image,
Image, SKU Image Alt Text, SKU price, SKU compare at price, SKU weight, SKU weight unit,
SKU Inventory Tracker, SKU Inventory Policy, SKU Inventory Quantity, Cost per item,
Barcode (ISBN, UPC, GTIN, etc.), SKU tax policy, SKU shipping policy, Path, HS code, Shipping origin
```

### Key column semantics
- **Handle** — unique product id; auto-slugged from title if blank. **Same handle = update existing product** (upsert). Distinct titles → distinct handles.
- **Title*** — required, ≤255.
- **Product description html** — plain or HTML (`<p>`, `<ul>` supported).
- **Master image** vs **Image** — Master = product main image; Image = variant/SKU image. For single-SKU set both to the URL. Images must be **public, hotlinkable URLs** (SHOPLINE fetches them). jpg/jpeg/png/gif/webp, ≤10 MB.
- **Published** — `Y`/`N`. **Status** — `Y`(active)/`N`(draft)/`archived`. (Note: API create defaults to draft; CSV defaults to Y if blank.)
- **Custom Product Type** — free-text type. **Standardized Product Type** — must match SHOPLINE's standard taxonomy name (e.g. `Laptops`, `Desktop Computers`, `Tablet Computers`); leave blank if unsure to avoid mapping errors.
- **Collections** — comma-separated collection **handles** (no spaces; use `-`). Only **manual** collections resolve here — the collection must already exist or the row's collection link is skipped (smart collections aren't targetable this way).
- **SKU** — keep **unique**; auto-truncation of long names can create dup SKUs.
- **SKU price / SKU compare at price / Cost per item** — numbers only, 2 decimals, no currency symbol.
- **SKU weight** + **SKU weight unit** (`g|kg|lb|oz`).
- **SKU Inventory Tracker** `T|F`; **SKU Inventory Policy** `deny|continue`; **SKU Inventory Quantity** integer.
- **SKU tax policy** / **SKU shipping policy** — `T|F`.
- **Barcode** — UPC/EAN/ISBN/GTIN.
- **HS code** — 6–12 digits. **Shipping origin** — country code (e.g. `CN`, `US`).
- **Path** — custom product URL, e.g. `/products/{handle}`.

### Variants
Leave all **Option\*** columns blank for single-SKU products — filling **Option1 name** turns the product into a variant product. For variants, put the product's shared fields on the first row and one row per variant (each row = one SKU); repeat the same Handle. Up to 5 options / 500 variants.

## Big gotchas (learned the hard way)
1. **Multi-location inventory ignores the CSV quantity.** If the store has multiple locations, `SKU Inventory Quantity` does **not** apply on import — products land **out of stock**. Set stock afterward via **Inventory → Import** (inventory template, per location) or the Inventory UI.
2. **Wrong importer → "Illegal parameter"** (see top).
3. **Duplicate SKUs** from truncating long titles. Generate deterministic SKUs like `VENDOR-CATEGORY-###`.
4. **Collections must pre-exist** as manual collections with exactly matching handles, or products won't be grouped. Create them first (see playbooks).
5. **Re-import overwrites by handle** when "Override the same handle products" is checked (default). Great for bulk edits; dangerous if handles collide with real products. Keep a backup.
6. **Encoding** — use UTF-8 BOM; otherwise accents/quotes garble.
7. Row cap ~**20,000 rows/import**; one row per variant.

## Scripts in this skill
- `scripts/build_products_csv.py` — products JSON → import CSV (reads the official template for correct headers).
- `scripts/complete_products_csv.py` — fill blank optional fields (SEO, cost, barcode, SPU, path) realistically.
- `scripts/seed_products_api.py` — create products via the Admin API instead of CSV (needs token + `write_products`).
