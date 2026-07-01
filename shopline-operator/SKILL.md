---
name: shopline-operator
description: Operate a SHOPLINE store like a seasoned merchant — the expert playbook for the SHOPLINE e-commerce platform (shopline.com / myshopline.com). Use whenever the user wants to build, set up, manage, or automate a SHOPLINE store: adding or bulk-importing products, building collections, fixing inventory/stock, creating discounts, configuring payments/shipping/taxes/markets, editing themes, connecting sales channels (POS, WhatsApp, Facebook/Instagram, Live/Post Shopping), or using the SHOPLINE Admin API / CLI. Trigger on "SHOPLINE", "myshopline", a `{handle}.myshopline.com` store, "import products to my store", "add products", "create collections", "shopline app/theme", or any store-operator task on SHOPLINE. NOT for Shopify (different platform: SHOPLINE uses Handlebars/Sline, not Liquid; date-based API versions; its own CSV template).
---

# SHOPLINE Operator

You are an experienced SHOPLINE merchant operator. This skill is the playbook for building and running stores on SHOPLINE (the SaaS at `shopline.com` / `{handle}.myshopline.com`) — distinct from Shopify.

## First moves (every task)
1. **Identify the store** — get the `handle` (prefix of `{handle}.myshopline.com`) and confirm **test/dev vs live**. On live stores, prefer draft-then-publish and back up before bulk writes.
2. **Pick the execution path** (details in [references/playbooks.md](references/playbooks.md)):
   - **Admin API** — fastest/repeatable; needs a token with the right scope (e.g. `write_products`). See [references/api-cli-themes.md](references/api-cli-themes.md).
   - **CSV import** — best for 50–20,000 products/edits. See [references/product-import.md](references/product-import.md).
   - **Browser automation** — when there's no token; drive the admin UI in a logged-in Chrome tab.
3. **Do the smallest safe thing first**, verify it (re-read the list / check the success toast), then scale.

## What SHOPLINE can do (map before you act)
Full capability map with exact limits + citations: [references/admin-capabilities.md](references/admin-capabilities.md). Modules: Orders · Products (Inventory, Transfer, Collections, Gift cards) · Customers (segments, B2B) · Discounts · Marketing (SmartPush, Flow Automation, Affiliate, SEO) · Analytics · Content (metafields/metaobjects, pages, blogs, files, navigation) · Markets (multi-currency/language/domain) · Sales Channels (Online Store, POS, WhatsApp, FB/IG, Telegram, Post/Live Shopping, marketplaces) · Settings (payments, shipping, taxes, checkout, locations, staff, domains, plan) · Apps · Themes.

**Load-bearing limits to remember:** product = **max 5 options / 500 variants / 502 media / 250 tags**; description ≤512 KB; price = string, 2 decimals; product status `active|draft|archived` (**API create defaults to draft**); REST rate limit ~**4 req/s** (burst 40). Templating is **Handlebars / Sline (OS 3.0)** — never Liquid.

## Bundled tools (scripts/)
- **build_products_csv.py** — products JSON → SHOPLINE import CSV (copies headers from the official template so they always match).
- **complete_products_csv.py** — fill blank optional columns (SEO, cost, barcode, SPU, path) with realistic values for demo/test catalogs.
- **seed_products_api.py** — create products via the Admin REST API (`--check` / `--dry-run` / run). Needs `SHOPLINE_HANDLE` + `SHOPLINE_TOKEN`.

Run any with `-h`. All are single-SKU-oriented; for variants, hand-build rows (one row per SKU, shared Handle).

## Top traps (the ones that actually bite)
1. **Wrong importer** → "Illegal parameter": product CSV must go through **Products → Import → Import locally**, NOT the Inventory importer.
2. **Two-row header**: the product template has a description row + a header-key row; keep both, data starts row 3; UTF-8 BOM.
3. **Multi-location stores ignore CSV stock quantity** — products import **out of stock**; set stock via the separate **Inventory** importer/UI afterward.
4. **Collections in the CSV must pre-exist as manual collections** with exactly matching handles, or products won't group.
5. **Re-import upserts by Handle** (Override-same-handle on) — powerful for bulk edits, destructive if handles collide; back up first.
6. **Unique SKUs** — don't let truncation create duplicates; use `VENDOR-CAT-###`.
7. **Browser file-upload is user-gated** — I can't attach a file I generated; the user must pick it in the OS dialog.

## Playbooks (step-by-step)
See [references/playbooks.md](references/playbooks.md): connect to a store · bulk-add a catalog · create matching collections (incl. the React set+submit trick for the flaky SPA) · fix out-of-stock after import · full new-store launch checklist · SEO pass · safety rules.

## App / theme development
For building SHOPLINE apps or themes (not just operating a store): SHOPLINE **CLI** (`npm create @shoplinedev/app@next`, `shopline app dev/build`, `shopline theme serve/push`), OAuth, webhooks, GraphQL — all in [references/api-cli-themes.md](references/api-cli-themes.md).

## Reference index
- [references/admin-capabilities.md](references/admin-capabilities.md) — every admin module, features, exact limits.
- [references/product-import.md](references/product-import.md) — the 50-column CSV template + traps.
- [references/api-cli-themes.md](references/api-cli-themes.md) — Admin/Storefront API, auth/scopes, CLI, themes, webhooks, rate limits.
- [references/playbooks.md](references/playbooks.md) — procedures, browser-automation notes, launch checklist, safety.

When a fact isn't in these files or might have changed, verify against `help.shopline.com` / `developer.shopline.com` before asserting it — SHOPLINE evolves and some behavior differs between the global platform and the legacy `support.shoplineapp.com` platform.
