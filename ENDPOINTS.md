# Shopify SDK endpoint inventory

This is the coverage target for the [implementation plan](PLAN.md), not a
list of tested Shopify calls. Baseline: [`shopify-sdk` 2.2.1, commit
`5e67bb5`](https://github.com/saschabratton/shopify-api-rust/tree/5e67bb5eef675191612cab275a10a5d1400e3d36/src).
Compare `src/rest/resources/v2025_10` and `v2026_04` at that revision.
Their method, operation and path tables match. Count them once. The resource
module name and the [requested API version](https://shopify.dev/docs/api/usage/versioning)
are independent. Do not send requests to the retired `2025-10` version.

## Counting rules

| REST source | GET | POST | PUT | DELETE | Total |
|---|---:|---:|---:|---:|---:|
| `ResourcePath::new` declarations | 135 | 38 | 36 | 33 | 242 |
| Distinct declared method/path pairs | 134 | 38 | 35 | 33 | 240 |
| Additional helper routes | 8 | 30 | 3 | 1 | 42 |
| **Distinct REST routes** | **142** | **68** | **38** | **34** | **282** |

Asset list and find share GET; asset create and update share PUT. Keep all
four behaviors. Count each owner path separately. Query options, debug mode,
retry variants, API versions and convenience wrappers do not add routes.
GraphQL and OAuth are listed separately below.

## Resource paths

For each row, expand each action against its base `B`. Prefix the path with
`/admin/api/2026-10/` and append `.json` **before** the query. The sole
exception is [AccessScope](https://shopify.dev/docs/api/admin-rest/2026-04/resources/accessscope),
which Shopify serves at `/admin/oauth/access_scopes.json` without a version.
Retain the SDK-relative path below for the source comparison.

| Code | Operation | Request |
|---|---|---|
| L | List | `GET B` |
| G | Get | `GET B/{id}` |
| N | Count | `GET B/count` |
| C | Create | `POST B` |
| U | Update | `PUT B/{id}` |
| D | Delete | `DELETE B/{id}` |
| S | Get current shop | `GET B` |
| A | Get asset by key | `GET B` with `asset[key]` |
| W | Create asset | `PUT B` with `asset.key` |
| R | Update asset | `PUT B` with `asset.key` |
| X | Delete asset | `DELETE B` with `asset[key]` |

The **Module** column names all 42 resource files without `.rs`. Rows
sharing a module are distinct parent contexts in the same form. Use
human-readable, singular resource names. Expose a literal owner selector
where necessary. For example, an event can belong to the shop, an order
or a product. Do not infer the owner from a retained hidden ID.

| Group | Module | Base path | Actions |
|---|---|---|---|
| store | access_scope | `oauth/access_scopes` | L |
| store | shop | `shop` | S |
| store | user | `users` | LG |
| store | country | `countries` | LGNCUD |
| store | province | `countries/{country_id}/provinces` | LGNU |
| store | currency | `currencies` | L |
| store | policy | `policies` | L |
| catalog | product | `products` | LGNCUD |
| catalog | product_image | `products/{product_id}/images` | LGNCUD |
| catalog | variant | `products/{product_id}/variants` | LGNCUD |
| catalog | variant | `variants` | GU |
| catalog | collect | `collects` | LGNCD |
| catalog | custom_collection | `custom_collections` | LGNCUD |
| catalog | smart_collection | `smart_collections` | LGNCUD |
| inventory | inventory_item | `inventory_items` | LGU |
| inventory | inventory_level | `inventory_levels` | L |
| inventory | location | `locations` | LGN |
| orders | customer | `customers` | LGNCUD |
| orders | draft_order | `draft_orders` | LGNCUD |
| orders | order | `orders` | LGNCUD |
| orders | refund | `orders/{order_id}/refunds` | LGC |
| orders | transaction | `orders/{order_id}/transactions` | LGNC |
| fulfillment | fulfillment | `orders/{order_id}/fulfillments` | LGNCU |
| fulfillment | fulfillment_order | `orders/{order_id}/fulfillment_orders` | L |
| fulfillment | fulfillment_order | `fulfillment_orders` | G |
| fulfillment | fulfillment_service | `fulfillment_services` | LGCUD |
| discounts | price_rule | `price_rules` | LGNCUD |
| discounts | discount_code | `price_rules/{price_rule_id}/discount_codes` | LGNCUD |
| discounts | gift_card | `gift_cards` | LGNCU |
| content | blog | `blogs` | LGNCUD |
| content | article | `blogs/{blog_id}/articles` | LGNCUD |
| content | comment | `comments` | LGNCUD |
| content | comment | `articles/{article_id}/comments` | LN |
| content | page | `pages` | LGNCUD |
| content | redirect | `redirects` | LGNCUD |
| themes | theme | `themes` | LGCUD |
| themes | asset | `themes/{theme_id}/assets` | LAWRX |
| themes | script_tag | `script_tags` | LGNCUD |
| metadata | metafield | `metafields` | LGNCUD |
| metadata | metafield | `products/{product_id}/metafields` | LGNCUD |
| metadata | metafield | `variants/{variant_id}/metafields` | LGNCUD |
| metadata | metafield | `customers/{customer_id}/metafields` | LGNCUD |
| metadata | metafield | `orders/{order_id}/metafields` | LGNCUD |
| metadata | metafield | `collections/{collection_id}/metafields` | LGNCUD |
| metadata | metafield | `pages/{page_id}/metafields` | LGNCUD |
| metadata | metafield | `blogs/{blog_id}/metafields` | LGNCUD |
| metadata | metafield | `articles/{article_id}/metafields` | LGNCUD |
| events | event | `events` | LGN |
| events | event | `orders/{order_id}/events` | LN |
| events | event | `products/{product_id}/events` | LN |
| events | webhook | `webhooks` | LGNCUD |
| billing | application_charge | `application_charges` | LGC |
| billing | recurring_application_charge | `recurring_application_charges` | LGCD |
| billing | usage_charge | `recurring_application_charges/{recurring_application_charge_id}/usage_charges` | LGC |
| access | storefront_access_token | `storefront_access_tokens` | LCD |

## Additional routes in helper methods

Apply the same versioned prefix and `.json` suffix. The collection trait
serves both custom and smart collections. Send `payment_pending` on draft
completion and `code` on discount lookup as query parameters. For disconnect
inventory, supply both `location_id` and `inventory_item_id` in the query.

| Module | Operation | Method | Path |
|---|---|---|---|
| collection_trait | List products | GET | `collections/{collection_id}/products` |
| collection_trait | Count products | GET | `collections/{collection_id}/products/count` |
| smart_collection | Reorder products | PUT | `smart_collections/{id}/order` |
| comment | Approve | POST | `comments/{id}/approve` |
| comment | Mark as spam | POST | `comments/{id}/spam` |
| comment | Mark as not spam | POST | `comments/{id}/not_spam` |
| comment | Remove | POST | `comments/{id}/remove` |
| comment | Restore | POST | `comments/{id}/restore` |
| discount_code | Look up code | GET | `discount_codes/lookup` |
| discount_code | Create batch | POST | `price_rules/{price_rule_id}/batch` |
| discount_code | Get batch status | GET | `price_rules/{price_rule_id}/batch/{batch_id}` |
| discount_code | List batch codes | GET | `price_rules/{price_rule_id}/batch/{batch_id}/discount_codes` |
| draft_order | Complete | PUT | `draft_orders/{id}/complete` |
| draft_order | Send invoice | POST | `draft_orders/{id}/send_invoice` |
| fulfillment | Cancel | POST | `orders/{order_id}/fulfillments/{id}/cancel` |
| fulfillment | Update tracking | POST | `fulfillments/{id}/update_tracking` |
| fulfillment_order | Cancel | POST | `fulfillment_orders/{id}/cancel` |
| fulfillment_order | Close | POST | `fulfillment_orders/{id}/close` |
| fulfillment_order | Hold | POST | `fulfillment_orders/{id}/hold` |
| fulfillment_order | Move location | POST | `fulfillment_orders/{id}/move` |
| fulfillment_order | Open | POST | `fulfillment_orders/{id}/open` |
| fulfillment_order | Release hold | POST | `fulfillment_orders/{id}/release_hold` |
| fulfillment_order | Reschedule | POST | `fulfillment_orders/{id}/reschedule` |
| fulfillment_order | Request fulfillment | POST | `fulfillment_orders/{fulfillment_order_id}/fulfillment_request` |
| fulfillment_order | Accept fulfillment | POST | `fulfillment_orders/{fulfillment_order_id}/fulfillment_request/accept` |
| fulfillment_order | Reject fulfillment | POST | `fulfillment_orders/{fulfillment_order_id}/fulfillment_request/reject` |
| fulfillment_order | Request cancellation | POST | `fulfillment_orders/{fulfillment_order_id}/cancellation_request` |
| fulfillment_order | Accept cancellation | POST | `fulfillment_orders/{fulfillment_order_id}/cancellation_request/accept` |
| fulfillment_order | Reject cancellation | POST | `fulfillment_orders/{fulfillment_order_id}/cancellation_request/reject` |
| gift_card | Disable | POST | `gift_cards/{id}/disable` |
| gift_card | Search | GET | `gift_cards/search` |
| inventory_level | Adjust | POST | `inventory_levels/adjust` |
| inventory_level | Connect | POST | `inventory_levels/connect` |
| inventory_level | Set | POST | `inventory_levels/set` |
| inventory_level | Disconnect | DELETE | `inventory_levels` |
| location | List inventory levels | GET | `locations/{id}/inventory_levels` |
| order | Cancel | POST | `orders/{id}/cancel` |
| order | Close | POST | `orders/{id}/close` |
| order | Open | POST | `orders/{id}/open` |
| recurring_application_charge | Customize | PUT | `recurring_application_charges/{id}/customize` |
| refund | Calculate | POST | `orders/{order_id}/refunds/calculate` |
| user | Get current user | GET | `users/current` |

Convenience operations need their own behavior checks. **Current recurring
charge** lists with `status=active` and takes the first match. Test theme
asset text and Base64 upload/download via the same asset routes. Refund
`count_with_parent` returns an error locally and usage charge has no Count
path. Neither defines an additional HTTP endpoint.

## Generic clients and webhook registry

| SDK surface | Endpoint or action | Form and acceptance |
|---|---|---|
| `clients/rest/client.rs` | GET, POST, PUT, DELETE below the versioned Admin root | Advanced **REST request** with reviewed relative paths, query rows, optional JSON body for POST/PUT and `.json` normalization. Enforce the same safety checks as guided operations. `*_with_tries` adds no route. |
| `clients/graphql/client.rs` | `POST /admin/api/2026-10/graphql.json` | **Admin GraphQL → Query / Mutation**. Include guided Shop → Get, Products → List/Get and Orders → List/Get. |
| `clients/storefront/client.rs` | `POST /api/2026-10/graphql.json` | **Storefront GraphQL → Query / Mutation**. Include guided Shop → Get, Products → List/Get and Collections → List. Use the Storefront binding exclusively. |
| `webhooks/registry.rs` | `webhookSubscriptions`, `webhookSubscriptionCreate`, `webhookSubscriptionUpdate`, `webhookSubscriptionDelete` on Admin GraphQL | **Webhook subscription → List / Create / Update / Delete**. Keep separate from REST webhook records. Verify operation names and input shapes against the selected Shopify schema. |

For both GraphQL clients, provide a document editor, variables JSON,
operation name and opt-in `debug=true` corresponding to `query_with_debug`.
Validate the parsed operation against the chosen action. Preserve variables,
fragments, aliases and pagination data within the approved field set. Never
infer read safety from HTTP POST or the first word of the document. The SDK
offers a document client; it does not enumerate every Shopify schema field.

Generate searchable topic choices from the SDK `common/webhook.rs` enum and
check each REST and GraphQL spelling. Support HTTPS, EventBridge ARN and
Google Pub/Sub project/topic, include fields, metafield namespaces and
filter where supported. For register/unregister and their bulk helpers,
provide a flow recipe: list by topic, compare destination and settings,
leave matches alone, then create, update or explicitly delete by ID per
input. Never remove unrelated subscriptions. Test no match, unchanged,
changed, ambiguous match and partial failure. Inbound HMAC verification,
handler dispatch and session serialization are local SDK facilities. No
Shopify callback endpoint is supplied by these routines.

## OAuth setup endpoints

| Method and path | SDK flow | Handling |
|---|---|---|
| `GET /admin/oauth/authorize` | `begin_auth` with state, scopes and redirect URI | Merchant authorization in the installing app's browser. The app owns the callback and validation. |
| `POST /admin/oauth/access_token` | Authorization code, client credentials, online/offline session token exchange, refresh token and migration to expiring offline tokens | Connection lifecycle. Document each grant, eligibility, expiry and rotation; keep credentials and token replies out of node data. |

The [coverage decisions](PLAN.md#coverage-decisions) apply to every row,
including generic requests. Reconcile SDK and Shopify discrepancies against
the [REST](https://shopify.dev/docs/api/admin-rest),
[Admin GraphQL](https://shopify.dev/docs/api/admin-graphql),
[Storefront](https://shopify.dev/docs/api/storefront) and
[authentication](https://shopify.dev/docs/apps/build/authentication-authorization)
references. Keep the original SDK mapping alongside any approved correction.
