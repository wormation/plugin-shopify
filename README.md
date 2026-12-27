# Shopify for Wormation

Connect a Shopify store to Wormation with an Admin API token or a public
Storefront token. Start with **Shopify Admin → Shop → Get** to verify the
shop name and currency. All 17 nodes appear under **Integrations**.

Version `0.2.0` targets Shopify API `2026-10`, Wormation `0.71.0`,
plugin SDK `0.10.0` and protocol `0.3.0`. The automated checks use scripted
Shopify responses. Verify app permissions and sales channel visibility on a
test store before enabling writes.

## Set up a connection

1. Install a Shopify app on the intended development store. Request the
   minimum [access scopes](https://shopify.dev/docs/api/usage/access-scopes)
   for the operations and optional pickers you need. Use a separate app
   or account for production.
2. In **Admin settings → Plugins**, install the `.wormation-plugin` bundle.
   Review its HTTP, connection and individual lookup permissions. Enable the
   version on a fleet with protocol `0.3.0` active.
3. Add a Shopify node. In **Connection**, select or create the correct
   credential. Set **API base URL** to `https://example-shop.myshopify.com`,
   replacing `example-shop` with the shop's permanent subdomain. Leave off
   `/admin`, `/api`, version and query parameters. If an approved reverse
   proxy has a path prefix, include the prefix in this URL.
4. Choose **Resource**, then **Operation**. Use **Shop → Get** with one
   input item before enabling any writes. Confirm the returned shop.

| Credential | Used for | Token and check |
|---|---|---|
| Shopify Admin | Admin GraphQL, subscriptions and legacy REST | Installed app's Admin token. The host sets `X-Shopify-Access-Token`. Test reads `/admin/oauth/access_scopes.json`. |
| Shopify Storefront | Storefront GraphQL | Public Storefront token. The host sets `X-Shopify-Storefront-Access-Token`. Use **Shop → Get** for a POST-based check. |

Store tokens only in the credential. The installing app owns browser
authorization, session-token exchange, client credentials, refresh and
migration to expiring tokens. Update the saved connection when a token
expires or rotates. See [Shopify authentication](https://shopify.dev/docs/apps/build/authentication-authorization).
Private Storefront headers and automatic Shopify OAuth renewal are unavailable
in this package. The guest receives the approved destination and no token.

## Choose a node

| Node | Use it for |
|---|---|
| **Shopify Admin** | Shop details, orders, products or custom GraphQL queries and mutations. Start here for new public apps. |
| **Shopify Storefront** | Public shop details, collections, products or Storefront GraphQL documents. |
| **Shopify Webhook Subscriptions** | List, create, update and delete subscriptions for HTTPS, Pub/Sub and EventBridge. |
| **Shopify Catalog**, **Inventory**, **Orders**, **Fulfillment**, **Discounts** | Legacy REST products, variants, stock, customers, orders, refunds, discounts and fulfillment actions. |
| **Shopify Store**, **Content**, **Themes**, **Events**, **Billing**, **Storefront Access** | Legacy REST store settings, pages, assets, events, webhooks, charges and token revocation. |
| **Shopify Metafields**, **Content Metafields** | Shop, product, variant, order, customer, collection, page, blog and article metafields. Select the owner in Resource. |
| **Shopify REST Request** | Advanced requests within the enabled inventory. Enter `products/123.json`, for example. The guest adds the version prefix. Use the complete Shopify body, including its outer key. |

[OPERATIONS.md](OPERATIONS.md) lists each REST operation, path, scope hint and
confirmation requirement. The [SDK inventory](ENDPOINTS.md) covers 282 distinct
REST routes. **279 are enabled**. Two pairs of asset operations share request
paths, yielding 281 enabled guided REST actions. Storefront token list/create
and gift card creation are blocked because the host cannot safely capture their
secret responses. The advanced REST node enforces the same route restrictions.
The [Shopify reference comparison](REFERENCE.md) links to the REST examples
and related GraphQL operations. Of 284 guided actions, 12 have no exact
method/path match in the 2026-10 reference. These include nested variant
reads and updates, older fulfillment writes, comment routes and counts.
Use **Variant by ID** for standalone variant reads and updates. Check Shopify's
current documentation before relying on any legacy action.

Shopify considers the [REST Admin API](https://shopify.dev/docs/api/admin-rest)
legacy. New public apps must use GraphQL. A REST picker may be unavailable
even when a GraphQL operation works. Some apps need approval for protected
customer data, orders older than 60 days (`read_all_orders` in addition to
order access), theme assets or fulfillment order roles. Storefront visibility
depends on the app's unauthenticated scopes and publication to its sales channel.

### Find records

Use the picker next to an ID to request choices. A lookup makes one authorized
GET to the saved shop. For nested records, select the parent first: product
before variant, order before refund, blog before article, theme before asset.
For inventory items the optional product picker supplies a variant list whose
stored value is the inventory item ID. A collection picker suggests custom
collections; enter smart collection IDs directly.

The 71 declarations request up to 25 choices each. Use search where offered.
Shopify uses `Link` headers for further pages, which the editor's JSON
lookups cannot follow. For other values, paste an ID or use an expression
from an earlier step, such as `{{ $json.id }}`. Admin GraphQL accepts a
decimal ID or `gid://shopify/Product/123`. Recheck saved IDs
after switching stores. Lookup grants are optional. The
[lookup table](OPERATIONS.md#editor-lookups) lists the required parent,
projected value and scope hint per picker. For gift cards, use the record ID
from **List**. Use **Create batch** for a discount job ID and the installing
app for a Storefront token ID. Keep the token itself out of these fields.

- **Storefront → Product → Get by handle** accepts `coffee-cup` from
  `/products/coffee-cup`. To browse the channel, use **Product → List** and
  map `{{ $json.id }}` into **Get** or `{{ $json.handle }}` into **Get by handle**.
  Storefront search requires GraphQL POST. Editor pickers only support GET.
- **Webhook Subscriptions → Update or Delete** offers the current app's REST
  webhooks by topic and numeric ID. Verify the destination using **List** before
  confirming a change, especially if topics repeat. For subscriptions absent
  from REST, use the GraphQL ID from **List**.

### Upgrade from 0.1.0

Review the new optional lookup permissions and select the matching connection
when upgrading a saved node. Product, blog and order IDs used in request paths
are marked required. A separate **ID for lookup** field appears when the parent
only helps browse children. Existing child IDs still work. To browse again,
select the parent in this new field. For example, **Variant by ID → Get**
needs only the variant ID, while **Product variant → Get** requires both IDs.

### Example flows

- **Read products:** Shopify Admin → Product → List. Set **First records**
  to 10 and **Search** to `title:Shirt*` for titles starting with Shirt. Connect the results to Product →
  Get and set Product ID to `{{ $json.id }}`. Each product keeps its
  original input index.
- **Preview a refund:** Shopify Orders → Order → List → Open. In a second
  Shopify Orders node choose Refund → Calculate, map Order ID from
  `{{ $json.id }}` and enter the refund line items, for example
  `[{"line_item_id":123,"quantity":1,"restock_type":"no_restock"}]`.
  Review the calculation. Creating the refund is a separate, confirmed write.
- **Change test stock:** Shopify Inventory → Inventory level → Adjust.
  Pick the location and inventory item. A delta of `-2` removes two units.
  **Set** replaces the available quantity. Verify the resulting stock before
  running another adjustment.
- **Look up a discount:** Shopify Discounts → Discount code → Look up code.
  When Shopify returns HTTP 303, the node reads `price_rule_id` and `id`
  from a matching shop URL without following it. Raw mode puts these IDs
  under `match`. Use them in **Get** to read the discount.
- **Find the current recurring charge:** Shopify Billing → Recurring
  application charge → List. Add `status` = `active` in Query parameters
  and set Records per page to `1`.
- **Reconcile subscriptions:** List subscriptions by topic and compare their
  destination, filter and included fields. For exactly one match, update by
  subscription GID only when settings differ. Create for a missing match.
  Stop on ambiguous matches. Delete only a deliberately selected subscription.
  Iterate one desired subscription per input. The destination must be a public
  HTTPS endpoint, a Pub/Sub project/topic or an EventBridge event source ARN.
  Use a receiver that verifies Shopify's webhook signature. This plugin manages
  subscriptions; it does not operate a webhook receiver.

For guided REST writes, put only the **inner** resource fields in
**Additional fields (JSON)**. A draft product with Title set can use
`{"vendor":"Example","product_type":"Shirts"}`. Do not duplicate the title
or any other guided value in JSON. Set refund and transaction amounts as
decimal strings. Use the order currency. Never include card data, tokens or
passwords in a document, variable, URL, body or query row.

### Custom GraphQL

Choose **GraphQL document → Query**, then enter:

```graphql
query Products($first: Int!) {
  products(first: $first) {
    nodes { id title }
    pageInfo { hasNextPage endCursor }
  }
}
```

Set **Variables** to `{"first":10}`. Specify **Operation name** for multiple
operations. For writes, select **Mutation**, request `userErrors { field message }`
directly on each mutation, and confirm the action. The guest checks the parsed
operation, fragments, sensitive fields and variable keys. Token issuance,
gift card creation, bulk jobs and other sensitive operations are restricted.
The checks cannot determine whether arbitrary text contains confidential data.

## Results and errors

Guided lists emit one item per record. Nested arrays stay intact. Empty lists
emit no items, counts return `{"count": n}` and empty successes return `{}`.
Custom GraphQL emits the `data` object. **Raw data (full response)** keeps
status, selected response headers and sanitized body together per input.
Payment details, receipts and known secret fields are filtered. Treat other
output, including customer information, as sensitive.

- REST defaults to one page of 25 where supported. Choose up to 10 pages
  and 250 records per page, subject to Shopify's endpoint limits. Raw mode
  combines lists under the first response's metadata. For GraphQL, use
  `pageInfo.endCursor` from the full response as **After cursor**.
- Each input normally makes one request. Keep the maximum requested total
  within 1,024 requests. Replies are limited to 2 MiB per request. Use
  narrower fields, smaller pages or a Loop for large workloads.
- `401`: check the shop and token. `403`: check app scopes, approvals and
  tenant grants. `404`/`410`: check IDs, parent and API availability.
  Redirects are refused. `422`: check the body and current record state.
  `429` or GraphQL `THROTTLED`: reduce concurrency and respect `Retry-After`.
  GraphQL errors and mutation user errors fail even with HTTP 200.
- A timeout or lost write reply can mean Shopify committed the change.
  Check Shopify before retrying. All nodes disable automatic retry.

## Build and verify

Requirements: Rust 1.99 with `wasm32-unknown-unknown`, `wasm-tools`,
Python 3.11+, `uv` for the HTTP fixtures, and `wormation-server` on PATH
or as `WORMATION_SERVER`. Run from this repository's root:

```sh
export WORMATION_SERVER="$PWD/../../wormation/target/debug/wormation-server"
python3 -B tools/generate.py --check
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
sh build.sh
python3 check.py
lab=../../agent-skills/skills/wormation-plugin-development/scripts/plugin_lab.py
uv run "$lab" manifest
uv run "$lab" test cases.py
mkdir -p dist
"$WORMATION_SERVER" plugin pack --manifest manifest.toml --component plugin.wasm \
  --output dist/shopify-0.2.0.wormation-plugin
```

Use a fresh output filename for each pack. The lab path assumes a Wormation
workspace; CI checks out the pinned public `wormation/agent-skills` revision.
`check.py` verifies packaged bytes and both CLI missing-credential paths.
`cases.py` exercises the component with synthetic HTTP responses. The tests
verify routing and behavior, not Shopify's acceptance of example payloads.

`python3 -B tools/catalog.py` compares the checked-in endpoint tables and topics
with the pinned Shopify SDK over HTTPS. `python3 -B tools/reference.py` refreshes
the REST documentation comparison. Both network checks run separately from
offline generation. After changing the tables or form definitions, run
`python3 -B tools/generate.py` and review `manifest.toml` and `OPERATIONS.md`.
Cargo generates the runtime schemas and dispatch data in its build directory.

Before publishing, install the exact package in a disposable tenant. Check
connection-first tab order, both inspectors, icon contrast, lookup denial,
stale parent changes, manual entry, saved drafts and MCP lookup consent.
Test a draft product lifecycle, reversible test stock change, refund preview,
subscription cleanup and a Storefront read with approved development accounts.
Keep real payments, production changes and customer notifications out of tests.

GitHub CI uses `wormation/plugin-release-action` v1.19.0. Matching `v*` tags
run checks first and call its reusable release workflow. The publisher verifies
the bundle independently. Set the `wormation-plugin` repository topic on
publication. Keep earlier versions available for pinned workflows.
