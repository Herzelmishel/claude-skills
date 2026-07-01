# SHOPLINE Operator Playbooks

Repeatable procedures + hard-won operating notes. Pair with [product-import.md](product-import.md) and [api-cli-themes.md](api-cli-themes.md).

## Connecting to a store — pick the path
| Path | Use when | Needs |
|------|----------|-------|
| **Admin API** | Bulk/scriptable, repeatable, no clicking | store `handle` + access token with the right scopes (`write_products` etc.). Token via private app ("Develop Apps") or OAuth (~10h). |
| **Browser automation** (Claude in Chrome) | No token available; UI-only features | a Chrome tab logged into the store admin |
| **CSV import** | 50–20,000 products/edits at once | just the admin UI + the template |

Always confirm the store **handle** (prefix of `{handle}.myshopline.com`) and whether it's a **test/dev store** before writing.

## Browser-automation operating notes (Claude in Chrome)
The SHOPLINE admin is a heavy SPA. Lessons that save hours:
- **Direct URL navigation can bounce** back to a default page (e.g. `/admin/inventory`) on a stale tab. Fix: open a **fresh tab** and navigate there, or click the in-app sidebar link.
- **`find`/screenshots sometimes miss right-side buttons.** Use `read_page` (interactive) or `javascript_tool` to get element refs / bounding rects, then click by coordinate.
- **Creating records fast via JS.** Native React inputs ignore naive value sets. To set a field and submit reliably:
  ```js
  const inp = document.querySelector('input[placeholder*="..."]');
  const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
  set.call(inp, 'My Value');
  inp.dispatchEvent(new Event('input',{bubbles:true}));
  inp.dispatchEvent(new Event('change',{bubbles:true}));
  await new Promise(r=>setTimeout(r,500));      // let React commit state
  document.querySelector('button[type=submit]').click();
  ```
  This pattern created 9 collections in ~1 min when the UI form was flaky.
- **File upload is user-gated.** The browser file-upload tool only accepts files the user shared with the session — it rejects agent-generated files (even from Downloads). For CSV import you must **open the picker and have the user select the file** (or drag-drop). Plan for one manual step.
- **Don't fight bulk-select bars.** Lists may load with rows pre-selected and a Delete action visible — never click Delete by reflex.
- Verify each mutation (re-read the list / check the success toast) before moving on.

## Playbook: bulk-add a product catalog
1. Admin → Products → Import → **Import locally** → download **Product template**.
2. Build the data JSON, then `python3 scripts/build_products_csv.py --template <downloaded> --products data.json --out import.csv`.
   (Or fill a test catalog's blanks: `scripts/complete_products_csv.py --in import.csv`.)
3. Import dialog → keep **Override same-handle** on for upsert → user selects `import.csv` → Import.
4. Verify count on the Products list. If multi-location, **set stock separately** (see below).
5. Prefer **status = draft** for a first import if you want to review before going live.

## Playbook: create collections (manual, matching CSV handles)
Collections referenced in a product CSV must exist as **manual** collections with **exact** handles.
1. List distinct handles needed (from the CSV `Collections` column).
2. Admin → Products → Collections → **Add collection** (opens `/admin/categories/new`).
3. For each: set **Title** so the auto-handle matches (e.g. "Gaming Laptops" → `gaming-laptops`, "2-in-1 Tablets" → `2-in-1-tablets`, "All Products" → `all-products`), leave type = **Manual**, Save. Use the JS set+submit pattern above to batch them.
4. **Verify each handle** from the SEO section: `.../collections/<handle>`. Fix in the SEO/URL field if it doesn't match.
5. Re-import the product CSV so the `Collections` column links products in. (Or make them **Smart** collections keyed on product type/tag to auto-populate — but then the CSV column won't link them.)

## Playbook: fix "out of stock" after import (multi-location)
CSV `SKU Inventory Quantity` is ignored when the store has >1 location.
1. Admin → Products → **Inventory** → **Import** → download the **inventory template**.
2. Fill SKU + per-location quantity → import. (This is a *different* template from the product import.)
3. Or set quantities per SKU/location in the Inventory UI (bulk Set/Add/Reduce).

## Playbook: new store launch checklist
- **Settings**: store name/timezone/currency; Payments (SHOPLINE Payments and/or PayPal — only one card gateway); Shipping zones + rates; Taxes (regions/rates); Locations; Policies (Refund/Privacy/Terms/Shipping); Checkout (guest vs member, 1- vs 3-page); Domains (connect custom domain, set primary).
- **Catalog**: products imported, images present, collections built, navigation menu linked, at least one product in stock.
- **Content**: Home/About/policy pages; a theme published (duplicate before editing); nav + footer menus.
- **Marketing**: SmartPush welcome + abandoned-cart automations; a launch discount; SEO (per-page titles/meta, sitemap submitted).
- **Channels**: connect the ones you'll use (Online Store live; POS/WhatsApp/FB/IG as needed).
- **Test**: place a test order end-to-end (checkout, email notifications, fulfillment, refund).

## Playbook: SEO pass
- Per product/page: title ≤70, meta ≤158 (key info first 120), unique slugs, image alt text.
- Store: enable sitemap.xml, submit to Search Console; EasyRank SEO for structured data (Product/Review, Breadcrumb) + FAQ/GEO schema.
- Use metafields for spec tables; keep handles stable (changing a handle changes the URL).

## Safety rules for operators
- Confirm test vs live store before any write. On live stores, **draft first, publish after review**.
- Bulk imports overwrite by handle — **back up** (export products) before a big re-import.
- Rotate any Admin API token pasted into a chat; treat tokens as secrets.
- Never bulk-delete without reading what you're deleting; the admin's pre-selected rows are a footgun.
- Respect rate limits (REST ~4 req/s); add pauses in loops.
