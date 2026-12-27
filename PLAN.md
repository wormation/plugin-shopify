# 459 — Shopify plugin for Wormation

Status: draft · Milestone: M6 Ecosystem · Depends on: [243](../../specs/plans/archive/243-plugin-api-extensions.md), [277](../../specs/plans/archive/277-plugin-form-components.md), [283](../../specs/plans/archive/283-plugin-response-contract.md), [317](../../specs/plans/archive/317-plugin-configuration-choices.md), [382](../../specs/plans/archive/382-plugin-declared-pickers.md), [392](../../specs/plans/archive/392-faster-plugin-releases.md), [448](../../specs/plans/archive/448-scoped-plugin-lookups.md)

**Repository-local proposal, 2026-12-27.** 459 is provisional. The links to
platform decisions assume the Wormation workspace layout. Recheck the number
if the maintainer authorizes registration in `specs`. All deliverables belong
in `plugin-shopify`. Obtain confirmation before changing any other repository,
including the roadmap, catalog, credential providers, SDK, host and release action.

## What a flow author can do

Save a Shopify connection once. Choose **Shopify Orders → Order → List**,
select **Open**, and connect the results to **Refund → Calculate** with
`{{ $json.id }}`. Preview the amounts before explicitly choosing **Create refund**.
For a single order, pick its number instead of copying an ID. For new public
apps, start with **Shopify Admin → Products → List** using GraphQL.

The [endpoint inventory](ENDPOINTS.md) defines the acceptance target:
**282 distinct REST routes**, both GraphQL clients, webhook management and the
OAuth endpoints of `shopify-sdk` 2.2.1. Count routes separately from editor
operations, SDK helper methods and successful Shopify calls. Resolve the
[coverage decisions](#coverage-decisions) before claiming full parity.

## Package and connection

- Target GitHub `wormation/plugin-shopify`, package ID `shopify`, Rust
  `cdylib`, locked `wormation-plugin-sdk = "=0.9.0"` with `guest-v3` and
  `forms`, protocol `0.3.0`. Start from the Rust API starter and use the
  existing Shopware plugin's build and release conventions. Verify on stock
  Wormation 0.70.0 across CLI, CI verifier, server, editor and workers.
- Use the pinned Shopify SDK as the API inventory. Its `reqwest`/Tokio
  transport, session storage and retries do not belong in the WASM guest.
  Use host HTTP, expressions, batching and item outcomes per the
  [execution ADR](../../specs/adr/adr-plugin-execution-capabilities.md).
- Define two required, plugin-local credential types, each bound only to
  its own kinds. `hosts = []`, `hosts_from_credentials = true`, no fixed
  `origin`, `expose = true`, `service_url.path = true`. Leave generic
  `http_credential` off. Never add a guest `credential` field.

| Connection | API base URL example | Secret header applied by the host | Connection check |
|---|---|---|---|
| Shopify Admin | `https://example-shop.myshopify.com` | `X-Shopify-Access-Token` | `GET /admin/oauth/access_scopes.json` |
| Shopify Storefront | `https://example-shop.myshopify.com` | `X-Shopify-Storefront-Access-Token` | Explicit **Shop → Get** GraphQL query; omit GET `test_path` |

Use the shop root, without `/admin`, `/api` or a version. Explain this next
to **API base URL**. Build every request below `config.credential.url`,
preserving an approved path prefix. Append the fixed paths in the inventory
once. Use the same relative routes for worker lookups and credential tests.
Reject missing URLs, insecure schemes, userinfo, query, fragment, duplicated
API roots and path escapes. Encode each identifier and query value once.
Never accept a node-level host, `Host` override, auth header, redirect or
absolute pagination URL as a destination. Webhook delivery addresses are
Shopify payload data only.

Pin `2026-10` in one plugin constant shared by execution and generated
lookups, matching the SDK's latest stable version at review. Check
`X-Shopify-API-Version` for fall-forward where available. Record mismatches,
warn on deprecated operations and revalidate before a version change.
Document installation, token rotation, minimum scopes per action and
lookup, protected customer data, restricted orders and app/plan restrictions.

## Editor and lookups

Use one package with related kinds under **Integrations**. Start with
`shopify.admin` and `shopify.storefront` for GraphQL, `shopify.subscriptions`
for guided webhook management, and `shopify.<group>` for each REST group in
the inventory. Mark REST kinds **Legacy REST** in their descriptions.
Split only at resource boundaries if a form exceeds 32 KiB or 16 lookup
declarations, including variants. Keep field keys and operation values stable.

1. **Connection → Resource → Operation → required inputs → optional filters,
   paging and output.** Make both selects searchable literals. Filter one
   operation select with `dependsOn`, `parents` and `dependent-choices`.
   Include aliases such as SKU and order number. Preserve the connection,
   clear incompatible actions and never preselect a write.
2. Show only active fields with `showIf`. Use typed controls, meaningful
   units, examples, date formats, currency and enum labels. For **Adjust
   inventory** show location, inventory item and signed delta; **Set** asks
   for an absolute quantity. Offer JSON for nested objects, line items and
   advanced optional fields. Reject conflicts with guided fields. Validate
   active values again per item, supply omitted defaults and ignore stale
   hidden settings. Keep decimal money precise and IDs lossless as strings.
3. Give destructive, financial, publishing and notification actions explicit
   labels and consequences. Require action-specific confirmation with
   `confirmationFor: "operation"` and recheck in the guest. Distinguish
   refund calculation from submission, and draft completion from invoicing.
4. Ship an original green shopping bag with a contrasting handle and tag
   in `icons/shopify.svg`. Use a simple `viewBox`, allowed shapes and solid
   colors, below 8 KiB. Set `[icons] shopify = "icons/shopify.svg"` and
   `icon = "plugin:shopify"` on the package and each descriptor. Verify
   the packed icon in both themes, palette, inspector, canvas and Marketplace.

For every identifier, record the lookup route or why manual entry is needed.
Use SDK-validated `lookups`, a `choices:<key>` grant per route and `http`.
Follow the [declared](../../specs/adr/adr-plugin-declared-lookups.md) and
[scoped](../../specs/adr/adr-scoped-plugin-lookups.md) lookup decisions.
Examples below omit the versioned Admin prefix and `.json`.

| Editable target | GET source → list | Display → stored value |
|---|---|---|
| Product | `products` → `/products` | title, handle → `/id` |
| Variant / inventory item | `products/{productId}/variants` → `/variants` | title, SKU → `/id` or `/inventory_item_id` respectively |
| Product image | `products/{productId}/images` → `/images` | alt text or position → `/id` |
| Order | `orders` with `status=any` → `/orders` | order number/name, status → `/id` |
| Refund, transaction, fulfillment, fulfillment order | `orders/{orderId}/…` → matching list | ID, status or kind → `/id` |
| Customer | `customers/search` with `query` → `/customers` | minimal permitted name and ID → `/id` |
| Location, price rule, theme, blog | corresponding plural list | name or title → `/id` |
| Discount code, article, province, asset | selected price rule, blog, country or theme → child list | code, title, name or asset key → `/id` or `/key` |
| Metafield | shop or selected owner's `metafields` → `/metafields` | key, namespace → `/id` |

Use a single explicit GET with a bounded `limit` and minimal fields where
supported. Only offer search for real query parameters. Use literal parents
declared earlier; select disjoint variants by resource and connection.
Project a GraphQL GID only where a permitted GET provides
`admin_graphql_api_id`. Keep text, expressions and copyable upstream examples
for every ID. GraphQL POST, multi-step searches, sensitive records and
unavailable REST scopes need manual fallback. Shopify's `Link` header cannot
drive a JSON-pointer lookup cursor. Explain how to narrow results or use
**List** in a preceding node. Opening or saving must issue zero calls.

## Execution and outputs

- Generate descriptors, manifest requirements, route dispatch, scope help
  and coverage reports from one reviewed catalog. Pre-render large schemas.
  Set `automatic_retry = false` for all kinds capable of writes. Use only
  required capabilities. Preflight shared settings and batch budgets before
  dispatch. Preserve input port, original index including batch offset, order
  and duplicates across multiple pages and items.
- REST defaults: one page, 25 records where supported, optional **Max pages**
  1–10 for paged GETs. Respect lower endpoint limits, the 1,024-request
  invocation ceiling and host byte/item limits. Follow only validated
  same-origin, same-path `rel=next` cursors. Rebuild the route from the
  credential with opaque `page_info` and permitted parameters. Reject
  repeated cursors, malformed links and budget overruns. No implicit
  multi-page POST. Expose GraphQL `pageInfo` for explicit continuation.
- Unwrap the documented resource key for guided reads and writes. Emit one
  item per record, no items for an empty list, `{count: n}` for counts and
  `{}` for a successful empty response. Preserve nested arrays. Generic
  GraphQL emits the `data` object; guided connections can emit `nodes`.
  Generic REST follows HTTP Request v2, splitting a top-level array once.
  **Raw data (full response)** (`useRawData`, static boolean, default false)
  returns one sanitized `{status, headers, body}` per successful input;
  for combined pages use the first metadata and combined rows. Never expose
  secrets through raw output.
- Treat GraphQL top-level `errors`, mutation `userErrors` and throttling as
  failures even on HTTP 200. Require guided mutations to select error fields.
  Report safe field paths, request ID, status, scope hints and rate-limit
  information. Distinguish expired tokens, denied grants, unavailable legacy
  routes, invalid IDs, validation failures, redirects, malformed responses,
  size limits and unknown write outcomes. A timeout after sending a write
  requires reconciliation in Shopify. Never replay it automatically.

## Coverage decisions

The plugin can use existing Admin and public Storefront tokens. Three cases
need evidence or a maintainer decision before full coverage can be declared:

1. **OAuth and private Storefront credentials.** Wormation's
   [connection-relative OAuth](../../specs/adr/adr-connection-token-endpoints.md)
   applies a Bearer token; Shopify documents a dedicated Admin header.
   The plugin header allowlist rejects `Shopify-Storefront-Private-Token`.
   Authorization-code consent requires a separate provider with fixed
   endpoints. Keep OAuth installation, exchange, refresh and migration in
   the credential setup guide with explicit unsupported modes. Do not send
   app secrets or session tokens through a workflow. Obtain approval for
   any requirement to extend the host or to accept these gaps.
2. **Secret-bearing operations.** Check Storefront token listing/creation,
   gift card creation, sensitive transaction fields and GraphQL mutations
   against the [protected HTTP contract](../../specs/adr/adr-protected-plugin-http-transfers.md).
   Verify the worker can remove or capture sensitive data before guest access.
   Block unsafe requests if it cannot. Test aliases, fragments, variables and
   nested responses. Restrict advanced requests to reviewed operations and
   fields if needed; no unrestricted alternative route. Record blocked
   operations explicitly, including any resulting generic-client limitations.
3. **Legacy availability.** Shopify requires GraphQL for new public apps.
   Check every REST entry against current docs and a development shop,
   especially fulfillment, billing, discount lookup redirects and product
   writes. Document the equivalent GraphQL action where available. Require
   approval for missing functionality; keep denied, retired and untested
   routes separate from verified successes. Do not silently substitute a
   write or broaden permissions.

## Delivery and acceptance

1. **Freeze coverage.** Check in a source revision, normalized operation
   catalog and reproducible comparison tool. For each inventory entry track
   resource/operation, method, path, parents, query/body, response key,
   scopes, risk, lookup, fixture and live result. Verify both SDK trees and
   hand-written helpers. Fail CI on missing mappings, ambiguous routes,
   unreviewed exclusions or generated drift. A custom request alone cannot
   satisfy a typed operation.
2. **Prove the connection.** Build a vertical slice: Admin shop query,
   order lookup and list, Storefront shop query and a calculated refund.
   Verify isolation with two shop credentials, wrong bindings, revoked
   grants, hostile URLs, credential rotation and zero secret leakage.
   Resolve the decisions above before enabling sensitive operations.
3. **Complete the catalog.** Implement the remaining groups, webhook
   subscriptions and advanced clients. Script positive and failure fixtures
   for each operation and lookup. Check exact URL, method, body, encoding,
   output, confirmation and error. Exercise 17+ inputs, cursor loops, raw
   mode, 401/403/404/422/429/5xx, partial GraphQL data and lost write replies.
   Run `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`,
   `cargo test --locked`, `sh build.sh` and `python3 check.py`. Check WIT,
   manifest/descriptor parity, sizes, fuel and stock `plugin pack`. Test
   both `plugin.wasm` and the bundle. CLI tests alone cannot verify HTTP.
4. **Verify the installed bundle.** In an authorized development shop and
   disposable tenant, test least-privilege connections, manual and picked
   IDs, denied lookups, stale parent replies, saved drafts, keyboard order
   in both inspectors, MCP discovery and lookup consent. Test one reversible
   draft product lifecycle, inventory adjustment on test stock, refund
   preview, webhook subscription cleanup and Storefront product query.
   Avoid real charges, customer messages and production changes. Publish
   sanitized results by route and document any unverified paths. Include
   setup, scope tables, examples and troubleshooting in the plugin README.
5. **GitHub release.** Use read-only push/PR CI with
   `wormation/plugin-release-action@b0ce8b56c37d37ea177e3751d9dcd1ecfcf74a58`
   (v1.18.0). On `v*` tags require CI first, then call
   `wormation/plugin-release-action/.github/workflows/release.yml@b0ce8b56c37d37ea177e3751d9dcd1ecfcf74a58`
   with `contents: write` restricted to the release job. Follow the
   [pinned tools ADR](../../specs/adr/adr-plugin-release-tools.md). Match
   tag, manifest and Cargo versions. Check `shopify-<version>.wormation-plugin`,
   bundle and component hashes, independent verification and installation
   of the exact published asset. Keep old versions available for pinned
   flows. Use the `wormation-plugin` repository topic on publication.
   Commit as **Christian Münch &lt;christian@muench.dev&gt;** for both author
   and committer. No publication or catalog edit is part of this draft.
