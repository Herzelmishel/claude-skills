# SHOPLINE Admin — Capability Map

The full merchant-admin surface of SHOPLINE (`{handle}.myshopline.com/admin`). Facts below are from official `help.shopline.com` / `developer.shopline.com`; hard limits come from the Admin API docs. Two help domains exist: `help.shopline.com` (current global platform) and legacy `support.shoplineapp.com`.

Left-nav modules: **Home · Orders · Products (Inventory, Transfer, Purchase orders, Collections, Gift cards) · Customers · Discounts · Marketing · Analytics · Content · Markets · Settings**, plus **Apps** and **Channels** groups.

---

## Orders
- **Order list** with preset tabs (To Ship, Canceled, Processing, Today's Orders); multi-filter + search (order #, tracking, SKU, product, amount); **archive** completed orders (hidden from default list).
- **Order detail**: timeline/history, **Remarks** (notes), **Order tags**, payment/shipment/return state.
- **Draft orders** (Orders > Draft orders > Create): manual/wholesale/phone orders, catalog + custom line items, per-line or order discounts, **reserve inventory**, email a secure **checkout link**, mark as paid / collect payment to convert to a live order.
- **Fulfillment**: "Mark as Shipped" (manual tracking + carrier) or "Shipping by Carrier" (integrated app); **partial/multi-shipment** at line level; **Bulk Shipping** via template upload; multi-location fulfillment; shipping labels.
- **Returns & refunds** are **merchant-initiated only** (customers can't self-serve). Refund to original method / mark as refunded / store credit; partial refunds incl. shipping; optional restock to a chosen location. A refunded fulfilled item can no longer be returned.
- **Abandoned checkouts**: manual recovery emails (single or batch). Automated recovery moved to **SmartPush** (since 2023-07-01).
- **Statuses** (API enums): payment `unpaid|authorized|pending|partially_paid|paid|partially_refunded|refunded`; fulfillment `unshipped|partial|shipped`; order `open|cancelled|any`.
- Order emails: Confirmation, Edit Order, Shipping Update, Fulfillment Update, Cancellation, Refund, Return, Returned, Abandoned-checkout recovery.

## Products
- **Create**: title (≤255), `body_html` description (≤512 KB), vendor (≤255), media, organization, SEO. Status `active|draft|archived` (**API create defaults to `draft`**).
- **Variants/options — hard limits: max 5 options, max 500 variants, max 502 media, max 250 tags (≤255 each).** Options support color swatches + per-value images; SKU matrix auto-generated. "Increase Product Variants by 400" app raises the cap on O2O/Enterprise.
- **Media**: images ≤10 MB (jpg/png/webp/gif/svg/…); video MP4 ≤20 MB; `EXTERNAL_VIDEO` for hosted; 3D/AR via app.
- **Type vs taxonomy**: free-text **Product Type** (one per product) *and* **Standard Product Taxonomy** (`product_taxonomy_node_id`, e.g. "Apparel & Accessories > Clothing > …"). Category trees are a separate (Limited Access) hierarchy.
- **Inventory**: per-SKU tracking ("Track quantity with orders"), **multi-location**, bulk Set/Add/Reduce, optional change-reason audit, **continue selling when out of stock**, low-stock alerts, **bulk inventory update via CSV**.
- **Transfer** (Products > Transfer): move stock between locations; Draft → To pick up → Receive (all/reject/partial). Also via POS app.
- **Purchase orders**: a dedicated vendor-PO object is **unverified** in official docs; the documented incoming-stock flow is Transfers.
- **Collections**: **Manual** (hand-picked) or **Smart/automated** (rule-based; no manual adds). Smart-collection condition columns: `title, type, product_taxonomy_node_id, vendor, tag, sale_price, compared_at_price, variant_title, variant_weight, inventory, created_at, sales, view, add_to_cart, product_metafield_definition`; operators `equals/not_equals/starts_with/ends_with/contains/not_contains/greater_than/less_than/is_set/is_not_set`; AND/OR via `disjunctive`. ~43 sort orders incl. best-selling windows.
- **Gift cards**: dedicated product type; default denominations $10/$25/$50/$100 (customizable); manual issuance; Settings > Gift cards for expiry/notify; usable as payment.
- **Bulk import/export**: Products > Import > **Import locally** (CSV/XLSX). Required: Handle, Product Name, valid main image. Up to **20,000 rows/import** (one row per variant). **Upsert by Handle** (matching handle updates; no handle creates). Don't rename/reorder headers. See [product-import.md](product-import.md).

## Customers
- **Profiles**: name, email (≤50), phone (≤20), gender, birthday (yyyyMMdd), language, currency; **tags** (≤100, ≤1000 chars total); staff **notes** (≤1000); **metafields**; email/SMS marketing consent; order history (`orders_count`, `total_spent`); up to **50 addresses**; per-customer **tax exemption**. Import/export + **merge** duplicates.
- **Segments** (Customers > Segments): 4 built-ins (New, Returning, Abandoned checkouts, High-value >$1000/90d); drag-and-drop **Advanced filter** (and/or/not condition groups). Feed marketing targeting.
- **Companies / B2B** (Enterprise): company profiles with multiple **locations**, associated buyers, per-location shipping/billing, **catalogs = price lists** (% + fixed per-product), **payment terms & credit limit**, tax exemption, self-service company applications. B2B requires **New Customer Account**. Separate Wholesale feature also exists.
- **Customer accounts** (Settings > Customer account): **Classic** (email/phone + password) or **New** (email + one-time code; optional password). Third-party login: Google, Facebook, LINE, TikTok; **Multipass** SSO.

## Discounts
- **Types**: Amount off products, Amount off order, **Buy X Get Y** (Free/%/amount), **Free shipping** (per-zone, cap over-amount). Also Discount on Nth item, Buy M for $N.
- **Mechanism**: **Discount code** (typed or generated; optional auto-apply) or **Automatic discount** (no code). Only **one automatic discount per product**; conflict warning; most-specific scope wins (SKU → SPU → category).
- **Limits/settings**: total usage limit, per-customer limit (by email/phone), once-per-order, min order value/qty, eligibility (all / specific customers / groups / member tiers), active dates.
- **Stacking**: three categories (order/product/shipping); each discount opts into "Stack discounts" + "Advanced stacking"; **max 5 codes/order**; priority = codes-first or automatic-first; **BXGY only stacks with shipping discounts**.

## Marketing (app-delivered)
- **SmartPush** — email + SMS campaigns, drag-and-drop + AI editor, templates, segmentation; automations (Welcome, Order confirmation, Abandoned checkout/cart, Reactivation). Enterprise: 10,000 emails/mo included. Also Klaviyo/Mailchimp.
- **Flow Automation** — trigger → condition → action workflows across product/customer/order; **Scheduled Trigger** (daily/weekly/monthly) for recurring reports/tasks; publish-to-storefront action.
- **Affiliate Marketing** — affiliate links w/ UTM, groups + commission rates (basic + per-product), multi-level, order/commission mgmt.
- **Marketing Tools** — pop-ups (email/phone/birthday capture, coupons; multiple active), Announcement Bar (≤200 chars, 4 styles), Countdown Timer, Sales Popup, bundle pop-ups.
- **SEO** — per-object SEO (title ≤70, meta ≤158), store SEO settings, image alt, auto **sitemap.xml** (per-market), **EasyRank SEO** app (structured data: Breadcrumb/Logo/Product&Review/Delivery&Return, FAQ/GEO). Custom URL structure = Enterprise.
- **Ad tracking**: Google Ads conversion + remarketing, Meta Pixel + CAPI, Google PMax via Smart Ads. **Matrix** = all-in-one integrating layer; **Member System** feeds segmentation.

## Analytics
- **Overview** dashboard (sessions, sales, orders, conversion funnel, traffic sources; customizable cards), **Live View** (real-time visitors map + orders, last 10 min), **Reports** (70+ prebuilt: Sales, Finance/Profit Margin [needs cost-per-item], Customers/cohort retention, Products/Inventory [7 reports], Traffic/Actions/Marketing/Insights). **Custom reports** (up to 200/store).
- **Export** to CSV (Finance also PDF); UI shows ≤1000 rows but full dataset exports; large exports async/email. No native report scheduler — use **Flow Automation Scheduled Trigger**.
- **SHOPLINE QL** (added 2026-06): a query language for custom analytics — pick metrics/filters/dimensions and define custom calculations for ad-hoc reports beyond the prebuilt/custom set.

## Content
- **Metafields** on shop/products/variants/collections/customers/orders/pages/blogs/articles/locations. Types incl. text, `color, date, date_time, url, file_reference, json, weight, dimension, number_integer, number_decimal, rating, *_reference, boolean, money` and `list.*`. Key 3–30 chars, namespace 2–50; list ≤128 values; ≤25 metafields/request. Visibility MERCHANT_READ_WRITE/READ, PUBLIC_READ, PRIVATE, NONE.
- **Metaobjects** — standalone reusable structured content (define schema → add entries → bind to theme). **OS 3.0 themes** can render metaobject content on storefront pages via dynamic sources in the theme editor (added 2026-06). UGC Multi-Language Translator now covers **metaobjects + rich-text & multi-value single-line metafields**.
- **Navigation** (Online Store > Navigation): Main + footer menus, item types (Page, Product Category, Blog Posts, Blog Categories, External Link, Promotion Pages), drag reorder, nesting; Mega Menu Builder app.
- **Pages** (Online Store > Page): rich-text custom pages; 8 undeletable system pages (Home, About, Shop All, Terms, Privacy, Return, Delivery, Anti-Fraud); SHOP Builder on select themes.
- **Blogs** (Online Store > Blog): blogs → articles (cover, tags, author, template, schedule/hide), categories, SEO slug.
- **Files** (Settings > File Library): images ≤10 MB, video MP4 ≤20 MB, PDFs; alt text; reuse across store.

## Markets (Settings > Markets)
- Up to **50 markets**; single- or multi-country. Primary market drives main-domain markets.
- **Multi-currency**: local-currency display, auto or **manual rates**, conversion fee, **price rounding** (Preferences); 150 currency formats. Formula: price × rate + fee → rounding.
- **Multi-language**: add store languages first (Settings > Languages), assign per market, set default; **Multi-Language Translator** app (auto-translate; 2 auto languages/store; localized > general).
- **Domains**: main domain / subfolder (`/jp-`) / subdomain (`jp.`); auto geo-redirect; `myshopline.com` domains not eligible for custom redirect.
- **International pricing**: per-market **% price adjustment** (stacks with conversion). **Tax**: Settings > Taxes and Fees, manual rates auto-collected at checkout (SHOPLINE does **not** file/pay taxes), tax-inclusive option, duties (DDP).

## Sales Channels (Channels group)
- **Online Store** (native themed storefront), **POS** (Lite/Pro; stores→registers, offline mode, BOPIS, staff PINs), **WhatsApp** (1 WABA/store, templates, broadcast), **Facebook/Instagram** (product sync, shoppable, 7-day page-admin requirement), **Telegram** (bot token), **Post Shopping** (comment-keyword → draft order + checkout link; +1 live sales), **Live Shopping** (livestream keywords → checkout link), **Messages** = Message Center inbox (FB Messenger, IG, WhatsApp, Telegram, LINE, Email), **Marketplaces** via **Multichannel Connect** (Amazon, eBay, TikTok Shop, Shopee, Lazada, Faire, Mirakl, ZALORA).

## Settings
- **Basic Settings**: store name, countries/regions, **92 time zones**, payment/base currency, custom currency formats (150 currencies), units.
- **Payments**: SHOPLINE Payments (cards, Apple/Google Pay, regional: HK/AU/ID/MY/SG/UK/US/CN; 3DS default; region-based payouts) + third-party (PayPal, Stripe, Asiabill, Oceanpayment, Pacypay, Tyro…). **Only one card gateway at a time**, but **SHOPLINE Payments + PayPal can run together**. Custom/manual methods (COD, bank transfer, proof upload). BNPL (Affirm/Afterpay/Klarna).
- **Shipping & delivery**: shipping profiles + **zones**; rates by **weight/quantity/flat**, conditioned on price/weight/qty; free shipping; carrier-calculated (Easyship/OneShip); local delivery + in-store pickup; package presets; labels.
- **Taxes and Fees**: manual rates auto-collected by shipping address; custom/override rates (category, state, postal code); tax-inclusive/exclusive; **advanced tax (up to 200 zone rules)**; tax-free; Stripe Tax/Avalara connectors. SHOPLINE does not file taxes.
- **Checkout settings**: guest vs member purchase; account type (Classic/New); contact + marketing consent; **1-page or 3-page checkout**; custom fields; **Checkout Customizer** (sort/hide/rename payment & shipping methods by country/amount); tipping; third-party login.
- **Locations**: add/disable/delete; per-location inventory; transfers; market-based inventory.
- **Notifications**: email templates (Orders + Customer + Merchant categories), editor with variables/logo/components, auto content review.
- **Staff and Permissions**: invite staff, roles (Admin+POS or POS-only; Full/Limited), custom permissions; **staff counts by plan** (e.g., from 2026-03-31 Starter ≤5, Essential ≤35); Enterprise Admin.
- **Plan/billing** (Settings > Subscriptions): **Starter, Essential, Premium, Enterprise** (+14-day trial); monthly/annual; card or PayPal; transaction fees vary by plan (SHOPLINE Payments avoids the extra platform fee). Verify live prices on shopline.com/pricing.
- **Policies** (Terms and Policies): Refund, Privacy, Terms, Shipping (rich text or from template) → checkout footer/system pages.
- **Domains**: free `myshopline.com` subdomain; connect external domain (GoDaddy/NameSilo/…); primary + multiple; per-market subdomains; redirections (excludes `myshopline.com`/market subdomains); Enterprise URL structure.

## Apps
- **App Store** (Apps > Apps Store / apps.shopline.com): categories across Marketing, Sales Channels, Product Mgmt, Store Design, Store Management, Order/Logistics. Free / Free-trial / paid; 14-day trial; paid billed via My Subscription & Billing (one-time fees not prorated; auto-renew).
- **App types**: **Public** (marketplace, reviewed 1–2 biz days), **Custom** (Developer Center, multi-store same merchant, no review), **Private** (in-store "SHOPLINE Develop Apps", direct access token, no OAuth).
- Install shows requested scopes → accept ToS → **Install & authorize**. Uninstalling revokes tokens.
- First-party: SHOPLINE POS, SHOPLINE Payments, SmartPush, Affiliate Marketing, EasyRank SEO, Multi-language & Multi-currency Assistant, Shopper App.

## Themes / Online Store (summary; see api-cli-themes.md)
- **Theme OS 3.0** (current) / Themes 2.0. Templating: **Handlebars** (2.0) / **Sline** engine (OS 3.0) — **not Liquid**.
- Theme editor: Sections + Blocks (up to 5 nested levels in OS 3.0), global settings, header/footer, desktop/mobile, preview + QR. JSON templates (dynamic, editable) vs `.html` (static). Theme library: duplicate/publish/preview/rename/upload/download ZIP/**Edit code** (Layout, Templates, Sections, Snippets, Assets, Config, Locales). App Blocks + App Embed Blocks (not on checkout pages).

## Recent platform updates (2026-06 / 07)
- **Store Management — comments & @mentions**: collaborate inside **orders, customer profiles, and discount records** (comments, file attachments, @mention teammates).
- **Admin — screen watermarks**: overlay user-identifying info across Admin/Dashboard to deter leaks; configured under Staff & Permissions.
- **Subscriptions — discount controls**: choose whether a discount applies to subscription orders / one-time / both, and cap how many renewal cycles it stays active.
- **POS — item-level sales attribution**: credit multiple staff to individual items within one order.
- **Product Reviews — aggregated ratings for Combined Listings** (pools associated products' reviews on the combined PDP).
- **SHOPLINE Payments — failed-payout email alerts** now in all regions (was HK-only).
- **Multichannel Connect — abnormal-order email alerts** for imported orders.
- **Analytics — SHOPLINE QL** (see Analytics); **Metaobjects on OS 3.0 storefronts** (see Content); **Flash Sales API** + **points-redemption GraphQL** (see api-cli-themes.md); **`null`-on-string API version change** v20261201 (see api-cli-themes.md).

For API endpoints, scopes, CLI, themes and webhooks see [api-cli-themes.md](api-cli-themes.md).
