# SHOPLINE — Admin API, Auth, CLI, Themes, Webhooks

Automation surface for operators. Sources: `developer.shopline.com`, `open-api.docs.shoplineapp.com`.

## Admin REST API
- **Base**: `https://{handle}.myshopline.com/admin/openapi/{version}/...`
- **Versioning**: date-based `vYYYYMMDD` (e.g. `v20260301`); new version ~quarterly; each stable version supported ~12 months. Removed elements fall back to latest stable.
- **⚠️ Version behavior change — `null` on string fields (Update Order / Edit Draft Order):** on `v20260901` and earlier, passing `null` for a string field **overwrites it to empty (`""`)**. From **`v20261201`** onward, passing `null` **preserves the existing value**. To *clear* a field on `v20261201+`, send an explicit `""` (not `null`). Audit integrations before bumping the version. (Confirmed June 2026 API release notes.)
- **Headers**:
  ```
  Authorization: Bearer {access_token}
  Content-Type: application/json; charset=utf-8
  accept: application/json
  ```

### Products
| Op | Method | Path |
|----|--------|------|
| List/get | GET | `/products/products.json` (query: `limit` 1–50, `handle`, `ids`, `collection_id`, `created_at_min/max`, `fields`, `order_by`, `page_info`) |
| Create | POST | `/products/products.json` |
| Get/Update/Delete by id | GET/PUT/DELETE | `/products/products/{id}.json` (confirm per version) |

**Create body** (required: `title`, variant `price`):
```json
{ "product": {
  "title": "A product title",
  "body_html": "This is a description",
  "vendor": "SHOPLINE",
  "product_category": "Electronic",
  "status": "active",
  "options": [{ "name": "Color", "values_images": {"Red": "https://img.myshopline.com/....png"} }],
  "variants": [{ "price": "10.11", "compare_at_price": "11.2", "sku": "T0000000001",
                 "inventory_policy": "deny", "inventory_tracker": true, "weight": "1.2", "weight_unit": "kg" }],
  "media": [{ "content_type": "IMAGE", "original_source": "https://img.myshopline.com/....png" }]
}}
```
Limits: title ≤255, body_html ≤512KB, **max 5 options / 500 variants / 502 media / 250 tags**; price string 2 decimals; `status` `active|draft|archived` (default `draft`); `inventory_policy` `deny|continue`; `weight_unit` `g|kg|lb|oz|zh_kg`; `content_type` `IMAGE|VIDEO|EXTERNAL_VIDEO`.

### Collections / Orders / Customers / Inventory / Discounts
- Smart collection: `POST /products/smart_collections.json` (rule-based; collects not addable via API). Manual: `POST /products/custom_collections.json` (pattern; confirm per version).
- Orders: `GET/POST` order-management endpoints (get/create/update/archive; shipments, split, cancel, tag). Scopes `read_orders`/`write_orders`, `*_draft_orders`.
- Customers: create/manage, tags, groups, store credit, points. Scopes `read_customers`/`write_customers`.
- Inventory/locations: stock by SKU, multi-warehouse, bulk qty. Scopes `read_inventory`/`write_inventory`, `read_location`.
- Discounts/price rules: scopes `read_price_rules`/`write_price_rules`, `read_discounts`/`write_discounts`.

### Flash Sales (App Open API, added 2026-06; needs `write_flash_sales`)
Full CRUD for time-boxed sales + SKU management (SKUs are set separately from activity creation).
- Create: `POST /admin/openapi/v20261201/sales/plugin/flash_sale/activities.json`
  — body: `title` (≤255), `starts_at` (ISO 8601, req), `ends_at`+`has_ends_at`, `combined_with_discounts`, `has_promotion_restrictions`, `promotion_restrictions_type` (1 activity / 2 SKU / 3 product), `applies_to_all_channels`, `applies_to_all_markets`. **Creating the activity does NOT set SKUs.**
- Update / Get / List / Delete activity; **Update SKUs** (bulk, async) + **Get SKUs**; poll **SKU-update task result** and **failed-SKU records** for the async job.

### Member System points (GraphQL, added 2026-06)
- `pointRedemptionRule` — paginated (`first/after/last/before/reverse`, `edges/nodes/pageInfo`) list of active point-redemption rules; optional `channel` filter (default `ONLINE_STORE`).

## Auth
### OAuth 2.0 (public & custom apps)
1. Redirect merchant: `GET https://{handle}.myshopline.com/admin/oauth-web/#/oauth/authorize?appKey={k}&responseType=code&scope={csv}&redirectUri={enc}`
2. Callback receives `code` (**expires 10 min**), `handle`, `timestamp`, `sign`.
3. Exchange: `POST https://{handle}.myshopline.com/admin/oauth/token/create` with headers `appkey/timestamp/sign`, body `{"code":"..."}` → `accessToken`, `expireTime`, `scope`.
- **Access token ~10h**; refresh via `/admin/oauth/token/refresh` before expiry. Adding scopes requires re-authorization.
- **Private apps** (in-store "Develop Apps"): token generated directly, no OAuth; docs note ~3-year validity with 30-min refresh window. Viewing the token emails a verification code.

### Common scopes
`read_products/write_products`, `read_orders/write_orders`, `read_draft_orders/write_draft_orders`, `read_customers/write_customers`, `read_inventory/write_inventory`, `read_location`, `read_price_rules/write_price_rules`, `read_discounts/write_discounts`, `read_themes/write_themes`, `read_content/write_content`, `read_markets/write_markets`, `read_shipping/write_shipping`, `read_gift_card/write_gift_card`, `read_marketing_event/write_marketing_event`, `read_data_report`, `read_bulkoperation/write_bulkoperation`. Storefront (unauthenticated_*): cart, checkouts_info, message, metaobjects.

### Storefront API
`POST /admin/openapi/{version}/storefront_access_tokens.json` (with an Admin token) → JWT storefront token. Storefront GraphQL: `/storefront/graph/{version}/graphql.json`.

## GraphQL Admin API
- `POST https://{handle}.myshopline.com/admin/graph/{version}/graphql.json` (Bearer). Global IDs `gid://shopline/{Object}/{id}`. Max 13 field layers. HTTP 200 with business error codes (`REQUEST_LIMIT_EXCEEDED`, `PARAM_ILLEGAL`, `DATA_NOT_EXIST`); 429 on rate overflow. Use GraphQL for precise multi-resource reads; REST for well-documented CRUD.

## Webhooks
- HTTP POST JSON to your URL; manage via Admin REST webhook resource. Headers: `X-Shopline-Topic`, `X-Shopline-Hmac-Sha256`, `X-Shopline-Shop-Domain`, `X-Shopline-Shop-Id`, `X-Shopline-Merchant-Id`, `X-Shopline-API-Version`, `X-Shopline-Webhook-Id`.
- Topics `entity/action` (e.g. `orders/create`, `orders/update`, `products/update`).
- **Verify**: `HmacSHA256(rawBody, appSecret)` vs header. **At-least-once** delivery (be idempotent); up to **19 retries / 48h**.

## Rate limits & pagination
- **REST**: leaky bucket — burst 40, sustained **4 req/s** per store (Enterprise ~unlimited). 429 on overflow.
- **GraphQL**: cost-based points per query.
- **Storefront**: ~1 req/s per app/IP.
- **Pagination**: cursor via `page_info` (read cursor from response `link` header; pass as `page_info` next call).

## SHOPLINE CLI
Prereqs: partner account + dev store, **Node ≥18**, npm/yarn/pnpm, Git.
- Scaffold app: `npm create @shoplinedev/app@next` then `cd <app> && npm run dev`.
- Global: `npm install --global @shoplinedev/cli`.
- App commands: `shopline app dev` (`--reset`, `--skip-dependencies-installation`), `shopline app build` (→ `dist/`), `config link|push|use` (TOML config).
- `dev` proxies local services via cloudflared and prints a preview link → install into dev store.

## Themes
- Generations: **Themes 2.0** (Handlebars) and **Online Store 3.0** ("Bottle" base; **Sline** engine). Not Liquid.
- Folders: **Layout, Templates, Sections, Snippets, Assets, Config, Locales**.
- Templates: `.html` (static) and `.json` (dynamic, section-driven; blocks nest up to 5 levels; ~25 sections/template). Alternate templates `{type}.{name}.json` (e.g. `product.shoes.json`).
- Section schema declared via Handlebars `{{#schema}}`. App Blocks + App Embed Blocks (activate embeds under Theme Settings > App embeds; not renderable on checkout pages).
- Theme CLI: `shopline theme serve` (dev theme w/ live reload), `shopline theme push`. VS Code extension available. Theme starters: Bottle / Seed. Theme CLI install may use `@shoplineos/cli` for OS 3.0.

## Uncertain / verify per version
Exact REST paths for product update/delete/get-by-id and manual-collection create; full webhook topic catalog; rate-limit response headers; the legacy `open-api.docs.shoplineapp.com` staff "API Auth" manual-token flow (distinct from OAuth).
