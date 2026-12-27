# Shopify REST operation mapping

Generated from [the inventory](ENDPOINTS.md). Scopes are starting points; Shopify can require additional approval. Blocked rows cannot send a request. All other rows require live verification.

| Kind | Resource | Operation | Request | Scope | Status |
|---|---|---|---|---|---|
| store | access_scope | `access_scope_list` | `GET /admin/oauth/access_scopes.json` | Shop/app access | Enabled |
| store | shop | `shop_get` | `GET /admin/api/2026-10/shop.json` | Shop/app access | Enabled |
| store | user | `user_list` | `GET /admin/api/2026-10/users.json` | read_users | Enabled |
| store | user | `user_get` | `GET /admin/api/2026-10/users/{user_id}.json` | read_users | Enabled |
| store | country | `country_list` | `GET /admin/api/2026-10/countries.json` | read_shipping | Enabled |
| store | country | `country_get` | `GET /admin/api/2026-10/countries/{country_id}.json` | read_shipping | Enabled |
| store | country | `country_count` | `GET /admin/api/2026-10/countries/count.json` | read_shipping | Enabled |
| store | country | `country_create` | `POST /admin/api/2026-10/countries.json` | write_shipping | Enabled |
| store | country | `country_update` | `PUT /admin/api/2026-10/countries/{country_id}.json` | write_shipping | Enabled |
| store | country | `country_delete` | `DELETE /admin/api/2026-10/countries/{country_id}.json` | write_shipping | Confirmation |
| store | province | `province_list` | `GET /admin/api/2026-10/countries/{country_id}/provinces.json` | read_shipping | Enabled |
| store | province | `province_get` | `GET /admin/api/2026-10/countries/{country_id}/provinces/{province_id}.json` | read_shipping | Enabled |
| store | province | `province_count` | `GET /admin/api/2026-10/countries/{country_id}/provinces/count.json` | read_shipping | Enabled |
| store | province | `province_update` | `PUT /admin/api/2026-10/countries/{country_id}/provinces/{province_id}.json` | write_shipping | Enabled |
| store | currency | `currency_list` | `GET /admin/api/2026-10/currencies.json` | Shop/app access | Enabled |
| store | policy | `policy_list` | `GET /admin/api/2026-10/policies.json` | Shop/app access | Enabled |
| catalog | product | `product_list` | `GET /admin/api/2026-10/products.json` | read_products | Enabled |
| catalog | product | `product_get` | `GET /admin/api/2026-10/products/{product_id}.json` | read_products | Enabled |
| catalog | product | `product_count` | `GET /admin/api/2026-10/products/count.json` | read_products | Enabled |
| catalog | product | `product_create` | `POST /admin/api/2026-10/products.json` | write_products | Confirmation |
| catalog | product | `product_update` | `PUT /admin/api/2026-10/products/{product_id}.json` | write_products | Confirmation |
| catalog | product | `product_delete` | `DELETE /admin/api/2026-10/products/{product_id}.json` | write_products | Confirmation |
| catalog | product_image | `product_image_list` | `GET /admin/api/2026-10/products/{product_id}/images.json` | read_products | Enabled |
| catalog | product_image | `product_image_get` | `GET /admin/api/2026-10/products/{product_id}/images/{product_image_id}.json` | read_products | Enabled |
| catalog | product_image | `product_image_count` | `GET /admin/api/2026-10/products/{product_id}/images/count.json` | read_products | Enabled |
| catalog | product_image | `product_image_create` | `POST /admin/api/2026-10/products/{product_id}/images.json` | write_products | Confirmation |
| catalog | product_image | `product_image_update` | `PUT /admin/api/2026-10/products/{product_id}/images/{product_image_id}.json` | write_products | Confirmation |
| catalog | product_image | `product_image_delete` | `DELETE /admin/api/2026-10/products/{product_id}/images/{product_image_id}.json` | write_products | Confirmation |
| catalog | variant | `variant_list` | `GET /admin/api/2026-10/products/{product_id}/variants.json` | read_products | Enabled |
| catalog | variant | `variant_get` | `GET /admin/api/2026-10/products/{product_id}/variants/{variant_id}.json` | read_products | Enabled |
| catalog | variant | `variant_count` | `GET /admin/api/2026-10/products/{product_id}/variants/count.json` | read_products | Enabled |
| catalog | variant | `variant_create` | `POST /admin/api/2026-10/products/{product_id}/variants.json` | write_products | Confirmation |
| catalog | variant | `variant_update` | `PUT /admin/api/2026-10/products/{product_id}/variants/{variant_id}.json` | write_products | Confirmation |
| catalog | variant | `variant_delete` | `DELETE /admin/api/2026-10/products/{product_id}/variants/{variant_id}.json` | write_products | Confirmation |
| catalog | standalone_variant | `standalone_variant_get` | `GET /admin/api/2026-10/variants/{variant_id}.json` | read_products | Enabled |
| catalog | standalone_variant | `standalone_variant_update` | `PUT /admin/api/2026-10/variants/{variant_id}.json` | write_products | Confirmation |
| catalog | collect | `collect_list` | `GET /admin/api/2026-10/collects.json` | read_products | Enabled |
| catalog | collect | `collect_get` | `GET /admin/api/2026-10/collects/{collect_id}.json` | read_products | Enabled |
| catalog | collect | `collect_count` | `GET /admin/api/2026-10/collects/count.json` | read_products | Enabled |
| catalog | collect | `collect_create` | `POST /admin/api/2026-10/collects.json` | write_products | Confirmation |
| catalog | collect | `collect_delete` | `DELETE /admin/api/2026-10/collects/{collect_id}.json` | write_products | Confirmation |
| catalog | custom_collection | `custom_collection_list` | `GET /admin/api/2026-10/custom_collections.json` | read_products | Enabled |
| catalog | custom_collection | `custom_collection_get` | `GET /admin/api/2026-10/custom_collections/{custom_collection_id}.json` | read_products | Enabled |
| catalog | custom_collection | `custom_collection_count` | `GET /admin/api/2026-10/custom_collections/count.json` | read_products | Enabled |
| catalog | custom_collection | `custom_collection_create` | `POST /admin/api/2026-10/custom_collections.json` | write_products | Confirmation |
| catalog | custom_collection | `custom_collection_update` | `PUT /admin/api/2026-10/custom_collections/{custom_collection_id}.json` | write_products | Confirmation |
| catalog | custom_collection | `custom_collection_delete` | `DELETE /admin/api/2026-10/custom_collections/{custom_collection_id}.json` | write_products | Confirmation |
| catalog | smart_collection | `smart_collection_list` | `GET /admin/api/2026-10/smart_collections.json` | read_products | Enabled |
| catalog | smart_collection | `smart_collection_get` | `GET /admin/api/2026-10/smart_collections/{smart_collection_id}.json` | read_products | Enabled |
| catalog | smart_collection | `smart_collection_count` | `GET /admin/api/2026-10/smart_collections/count.json` | read_products | Enabled |
| catalog | smart_collection | `smart_collection_create` | `POST /admin/api/2026-10/smart_collections.json` | write_products | Confirmation |
| catalog | smart_collection | `smart_collection_update` | `PUT /admin/api/2026-10/smart_collections/{smart_collection_id}.json` | write_products | Confirmation |
| catalog | smart_collection | `smart_collection_delete` | `DELETE /admin/api/2026-10/smart_collections/{smart_collection_id}.json` | write_products | Confirmation |
| inventory | inventory_item | `inventory_item_list` | `GET /admin/api/2026-10/inventory_items.json` | read_inventory | Enabled |
| inventory | inventory_item | `inventory_item_get` | `GET /admin/api/2026-10/inventory_items/{inventory_item_id}.json` | read_inventory | Enabled |
| inventory | inventory_item | `inventory_item_update` | `PUT /admin/api/2026-10/inventory_items/{inventory_item_id}.json` | write_inventory | Confirmation |
| inventory | inventory_level | `inventory_level_list` | `GET /admin/api/2026-10/inventory_levels.json` | read_inventory | Enabled |
| inventory | location | `location_list` | `GET /admin/api/2026-10/locations.json` | read_locations | Enabled |
| inventory | location | `location_get` | `GET /admin/api/2026-10/locations/{location_id}.json` | read_locations | Enabled |
| inventory | location | `location_count` | `GET /admin/api/2026-10/locations/count.json` | read_locations | Enabled |
| orders | customer | `customer_list` | `GET /admin/api/2026-10/customers.json` | read_customers | Enabled |
| orders | customer | `customer_get` | `GET /admin/api/2026-10/customers/{customer_id}.json` | read_customers | Enabled |
| orders | customer | `customer_count` | `GET /admin/api/2026-10/customers/count.json` | read_customers | Enabled |
| orders | customer | `customer_create` | `POST /admin/api/2026-10/customers.json` | write_customers | Confirmation |
| orders | customer | `customer_update` | `PUT /admin/api/2026-10/customers/{customer_id}.json` | write_customers | Confirmation |
| orders | customer | `customer_delete` | `DELETE /admin/api/2026-10/customers/{customer_id}.json` | write_customers | Confirmation |
| orders | draft_order | `draft_order_list` | `GET /admin/api/2026-10/draft_orders.json` | read_draft_orders | Enabled |
| orders | draft_order | `draft_order_get` | `GET /admin/api/2026-10/draft_orders/{draft_order_id}.json` | read_draft_orders | Enabled |
| orders | draft_order | `draft_order_count` | `GET /admin/api/2026-10/draft_orders/count.json` | read_draft_orders | Enabled |
| orders | draft_order | `draft_order_create` | `POST /admin/api/2026-10/draft_orders.json` | write_draft_orders | Confirmation |
| orders | draft_order | `draft_order_update` | `PUT /admin/api/2026-10/draft_orders/{draft_order_id}.json` | write_draft_orders | Confirmation |
| orders | draft_order | `draft_order_delete` | `DELETE /admin/api/2026-10/draft_orders/{draft_order_id}.json` | write_draft_orders | Confirmation |
| orders | order | `order_list` | `GET /admin/api/2026-10/orders.json` | read_orders | Enabled |
| orders | order | `order_get` | `GET /admin/api/2026-10/orders/{order_id}.json` | read_orders | Enabled |
| orders | order | `order_count` | `GET /admin/api/2026-10/orders/count.json` | read_orders | Enabled |
| orders | order | `order_create` | `POST /admin/api/2026-10/orders.json` | write_orders | Confirmation |
| orders | order | `order_update` | `PUT /admin/api/2026-10/orders/{order_id}.json` | write_orders | Confirmation |
| orders | order | `order_delete` | `DELETE /admin/api/2026-10/orders/{order_id}.json` | write_orders | Confirmation |
| orders | refund | `refund_list` | `GET /admin/api/2026-10/orders/{order_id}/refunds.json` | read_orders | Enabled |
| orders | refund | `refund_get` | `GET /admin/api/2026-10/orders/{order_id}/refunds/{refund_id}.json` | read_orders | Enabled |
| orders | refund | `refund_create` | `POST /admin/api/2026-10/orders/{order_id}/refunds.json` | write_orders | Confirmation |
| orders | transaction | `transaction_list` | `GET /admin/api/2026-10/orders/{order_id}/transactions.json` | read_orders | Enabled |
| orders | transaction | `transaction_get` | `GET /admin/api/2026-10/orders/{order_id}/transactions/{transaction_id}.json` | read_orders | Enabled |
| orders | transaction | `transaction_count` | `GET /admin/api/2026-10/orders/{order_id}/transactions/count.json` | read_orders | Enabled |
| orders | transaction | `transaction_create` | `POST /admin/api/2026-10/orders/{order_id}/transactions.json` | write_orders | Confirmation |
| fulfillment | fulfillment | `fulfillment_list` | `GET /admin/api/2026-10/orders/{order_id}/fulfillments.json` | read_fulfillments | Enabled |
| fulfillment | fulfillment | `fulfillment_get` | `GET /admin/api/2026-10/orders/{order_id}/fulfillments/{fulfillment_id}.json` | read_fulfillments | Enabled |
| fulfillment | fulfillment | `fulfillment_count` | `GET /admin/api/2026-10/orders/{order_id}/fulfillments/count.json` | read_fulfillments | Enabled |
| fulfillment | fulfillment | `fulfillment_create` | `POST /admin/api/2026-10/orders/{order_id}/fulfillments.json` | write_fulfillments | Confirmation |
| fulfillment | fulfillment | `fulfillment_update` | `PUT /admin/api/2026-10/orders/{order_id}/fulfillments/{fulfillment_id}.json` | write_fulfillments | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_list` | `GET /admin/api/2026-10/orders/{order_id}/fulfillment_orders.json` | Fulfillment order role | Enabled |
| fulfillment | fulfillment_order | `fulfillment_order_get` | `GET /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}.json` | Fulfillment order role | Enabled |
| fulfillment | fulfillment_service | `fulfillment_service_list` | `GET /admin/api/2026-10/fulfillment_services.json` | read_fulfillments | Enabled |
| fulfillment | fulfillment_service | `fulfillment_service_get` | `GET /admin/api/2026-10/fulfillment_services/{fulfillment_service_id}.json` | read_fulfillments | Enabled |
| fulfillment | fulfillment_service | `fulfillment_service_create` | `POST /admin/api/2026-10/fulfillment_services.json` | write_fulfillments | Confirmation |
| fulfillment | fulfillment_service | `fulfillment_service_update` | `PUT /admin/api/2026-10/fulfillment_services/{fulfillment_service_id}.json` | write_fulfillments | Confirmation |
| fulfillment | fulfillment_service | `fulfillment_service_delete` | `DELETE /admin/api/2026-10/fulfillment_services/{fulfillment_service_id}.json` | write_fulfillments | Confirmation |
| discounts | price_rule | `price_rule_list` | `GET /admin/api/2026-10/price_rules.json` | read_price_rules | Enabled |
| discounts | price_rule | `price_rule_get` | `GET /admin/api/2026-10/price_rules/{price_rule_id}.json` | read_price_rules | Enabled |
| discounts | price_rule | `price_rule_count` | `GET /admin/api/2026-10/price_rules/count.json` | read_price_rules | Enabled |
| discounts | price_rule | `price_rule_create` | `POST /admin/api/2026-10/price_rules.json` | write_price_rules | Enabled |
| discounts | price_rule | `price_rule_update` | `PUT /admin/api/2026-10/price_rules/{price_rule_id}.json` | write_price_rules | Enabled |
| discounts | price_rule | `price_rule_delete` | `DELETE /admin/api/2026-10/price_rules/{price_rule_id}.json` | write_price_rules | Confirmation |
| discounts | discount_code | `discount_code_list` | `GET /admin/api/2026-10/price_rules/{price_rule_id}/discount_codes.json` | read_price_rules | Enabled |
| discounts | discount_code | `discount_code_get` | `GET /admin/api/2026-10/price_rules/{price_rule_id}/discount_codes/{discount_code_id}.json` | read_price_rules | Enabled |
| discounts | discount_code | `discount_code_count` | `GET /admin/api/2026-10/price_rules/{price_rule_id}/discount_codes/count.json` | read_price_rules | Enabled |
| discounts | discount_code | `discount_code_create` | `POST /admin/api/2026-10/price_rules/{price_rule_id}/discount_codes.json` | write_price_rules | Enabled |
| discounts | discount_code | `discount_code_update` | `PUT /admin/api/2026-10/price_rules/{price_rule_id}/discount_codes/{discount_code_id}.json` | write_price_rules | Enabled |
| discounts | discount_code | `discount_code_delete` | `DELETE /admin/api/2026-10/price_rules/{price_rule_id}/discount_codes/{discount_code_id}.json` | write_price_rules | Confirmation |
| discounts | gift_card | `gift_card_list` | `GET /admin/api/2026-10/gift_cards.json` | read_gift_cards | Enabled |
| discounts | gift_card | `gift_card_get` | `GET /admin/api/2026-10/gift_cards/{gift_card_id}.json` | read_gift_cards | Enabled |
| discounts | gift_card | `gift_card_count` | `GET /admin/api/2026-10/gift_cards/count.json` | read_gift_cards | Enabled |
| discounts | gift_card | `gift_card_create` | `POST /admin/api/2026-10/gift_cards.json` | write_gift_cards | Blocked: sensitive response |
| discounts | gift_card | `gift_card_update` | `PUT /admin/api/2026-10/gift_cards/{gift_card_id}.json` | write_gift_cards | Confirmation |
| content | blog | `blog_list` | `GET /admin/api/2026-10/blogs.json` | read_content | Enabled |
| content | blog | `blog_get` | `GET /admin/api/2026-10/blogs/{blog_id}.json` | read_content | Enabled |
| content | blog | `blog_count` | `GET /admin/api/2026-10/blogs/count.json` | read_content | Enabled |
| content | blog | `blog_create` | `POST /admin/api/2026-10/blogs.json` | write_content | Confirmation |
| content | blog | `blog_update` | `PUT /admin/api/2026-10/blogs/{blog_id}.json` | write_content | Confirmation |
| content | blog | `blog_delete` | `DELETE /admin/api/2026-10/blogs/{blog_id}.json` | write_content | Confirmation |
| content | article | `article_list` | `GET /admin/api/2026-10/blogs/{blog_id}/articles.json` | read_content | Enabled |
| content | article | `article_get` | `GET /admin/api/2026-10/blogs/{blog_id}/articles/{article_id}.json` | read_content | Enabled |
| content | article | `article_count` | `GET /admin/api/2026-10/blogs/{blog_id}/articles/count.json` | read_content | Enabled |
| content | article | `article_create` | `POST /admin/api/2026-10/blogs/{blog_id}/articles.json` | write_content | Confirmation |
| content | article | `article_update` | `PUT /admin/api/2026-10/blogs/{blog_id}/articles/{article_id}.json` | write_content | Confirmation |
| content | article | `article_delete` | `DELETE /admin/api/2026-10/blogs/{blog_id}/articles/{article_id}.json` | write_content | Confirmation |
| content | comment | `comment_list` | `GET /admin/api/2026-10/comments.json` | read_content | Enabled |
| content | comment | `comment_get` | `GET /admin/api/2026-10/comments/{comment_id}.json` | read_content | Enabled |
| content | comment | `comment_count` | `GET /admin/api/2026-10/comments/count.json` | read_content | Enabled |
| content | comment | `comment_create` | `POST /admin/api/2026-10/comments.json` | write_content | Confirmation |
| content | comment | `comment_update` | `PUT /admin/api/2026-10/comments/{comment_id}.json` | write_content | Confirmation |
| content | comment | `comment_delete` | `DELETE /admin/api/2026-10/comments/{comment_id}.json` | write_content | Confirmation |
| content | article_comment | `article_comment_list` | `GET /admin/api/2026-10/articles/{article_id}/comments.json` | read_content | Enabled |
| content | article_comment | `article_comment_count` | `GET /admin/api/2026-10/articles/{article_id}/comments/count.json` | read_content | Enabled |
| content | page | `page_list` | `GET /admin/api/2026-10/pages.json` | read_content | Enabled |
| content | page | `page_get` | `GET /admin/api/2026-10/pages/{page_id}.json` | read_content | Enabled |
| content | page | `page_count` | `GET /admin/api/2026-10/pages/count.json` | read_content | Enabled |
| content | page | `page_create` | `POST /admin/api/2026-10/pages.json` | write_content | Confirmation |
| content | page | `page_update` | `PUT /admin/api/2026-10/pages/{page_id}.json` | write_content | Confirmation |
| content | page | `page_delete` | `DELETE /admin/api/2026-10/pages/{page_id}.json` | write_content | Confirmation |
| content | redirect | `redirect_list` | `GET /admin/api/2026-10/redirects.json` | read_content | Enabled |
| content | redirect | `redirect_get` | `GET /admin/api/2026-10/redirects/{redirect_id}.json` | read_content | Enabled |
| content | redirect | `redirect_count` | `GET /admin/api/2026-10/redirects/count.json` | read_content | Enabled |
| content | redirect | `redirect_create` | `POST /admin/api/2026-10/redirects.json` | write_content | Confirmation |
| content | redirect | `redirect_update` | `PUT /admin/api/2026-10/redirects/{redirect_id}.json` | write_content | Confirmation |
| content | redirect | `redirect_delete` | `DELETE /admin/api/2026-10/redirects/{redirect_id}.json` | write_content | Confirmation |
| themes | theme | `theme_list` | `GET /admin/api/2026-10/themes.json` | read_themes | Enabled |
| themes | theme | `theme_get` | `GET /admin/api/2026-10/themes/{theme_id}.json` | read_themes | Enabled |
| themes | theme | `theme_create` | `POST /admin/api/2026-10/themes.json` | write_themes | Confirmation |
| themes | theme | `theme_update` | `PUT /admin/api/2026-10/themes/{theme_id}.json` | write_themes | Confirmation |
| themes | theme | `theme_delete` | `DELETE /admin/api/2026-10/themes/{theme_id}.json` | write_themes | Confirmation |
| themes | asset | `asset_list` | `GET /admin/api/2026-10/themes/{theme_id}/assets.json` | read_themes | Enabled |
| themes | asset | `asset_get_by_key` | `GET /admin/api/2026-10/themes/{theme_id}/assets.json` | read_themes | Enabled |
| themes | asset | `asset_create` | `PUT /admin/api/2026-10/themes/{theme_id}/assets.json` | write_themes | Confirmation |
| themes | asset | `asset_update` | `PUT /admin/api/2026-10/themes/{theme_id}/assets.json` | write_themes | Confirmation |
| themes | asset | `asset_delete` | `DELETE /admin/api/2026-10/themes/{theme_id}/assets.json` | write_themes | Confirmation |
| themes | script_tag | `script_tag_list` | `GET /admin/api/2026-10/script_tags.json` | read_script_tags | Enabled |
| themes | script_tag | `script_tag_get` | `GET /admin/api/2026-10/script_tags/{script_tag_id}.json` | read_script_tags | Enabled |
| themes | script_tag | `script_tag_count` | `GET /admin/api/2026-10/script_tags/count.json` | read_script_tags | Enabled |
| themes | script_tag | `script_tag_create` | `POST /admin/api/2026-10/script_tags.json` | write_script_tags | Confirmation |
| themes | script_tag | `script_tag_update` | `PUT /admin/api/2026-10/script_tags/{script_tag_id}.json` | write_script_tags | Confirmation |
| themes | script_tag | `script_tag_delete` | `DELETE /admin/api/2026-10/script_tags/{script_tag_id}.json` | write_script_tags | Confirmation |
| metadata | shop_metafield | `shop_metafield_list` | `GET /admin/api/2026-10/metafields.json` | Shop/app access | Enabled |
| metadata | shop_metafield | `shop_metafield_get` | `GET /admin/api/2026-10/metafields/{shop_metafield_id}.json` | Shop/app access | Enabled |
| metadata | shop_metafield | `shop_metafield_count` | `GET /admin/api/2026-10/metafields/count.json` | Shop/app access | Enabled |
| metadata | shop_metafield | `shop_metafield_create` | `POST /admin/api/2026-10/metafields.json` | Shop/app access | Enabled |
| metadata | shop_metafield | `shop_metafield_update` | `PUT /admin/api/2026-10/metafields/{shop_metafield_id}.json` | Shop/app access | Enabled |
| metadata | shop_metafield | `shop_metafield_delete` | `DELETE /admin/api/2026-10/metafields/{shop_metafield_id}.json` | Shop/app access | Confirmation |
| metadata | product_metafield | `product_metafield_list` | `GET /admin/api/2026-10/products/{product_id}/metafields.json` | read_products | Enabled |
| metadata | product_metafield | `product_metafield_get` | `GET /admin/api/2026-10/products/{product_id}/metafields/{product_metafield_id}.json` | read_products | Enabled |
| metadata | product_metafield | `product_metafield_count` | `GET /admin/api/2026-10/products/{product_id}/metafields/count.json` | read_products | Enabled |
| metadata | product_metafield | `product_metafield_create` | `POST /admin/api/2026-10/products/{product_id}/metafields.json` | write_products | Enabled |
| metadata | product_metafield | `product_metafield_update` | `PUT /admin/api/2026-10/products/{product_id}/metafields/{product_metafield_id}.json` | write_products | Enabled |
| metadata | product_metafield | `product_metafield_delete` | `DELETE /admin/api/2026-10/products/{product_id}/metafields/{product_metafield_id}.json` | write_products | Confirmation |
| metadata | variant_metafield | `variant_metafield_list` | `GET /admin/api/2026-10/variants/{variant_id}/metafields.json` | read_products | Enabled |
| metadata | variant_metafield | `variant_metafield_get` | `GET /admin/api/2026-10/variants/{variant_id}/metafields/{variant_metafield_id}.json` | read_products | Enabled |
| metadata | variant_metafield | `variant_metafield_count` | `GET /admin/api/2026-10/variants/{variant_id}/metafields/count.json` | read_products | Enabled |
| metadata | variant_metafield | `variant_metafield_create` | `POST /admin/api/2026-10/variants/{variant_id}/metafields.json` | write_products | Enabled |
| metadata | variant_metafield | `variant_metafield_update` | `PUT /admin/api/2026-10/variants/{variant_id}/metafields/{variant_metafield_id}.json` | write_products | Enabled |
| metadata | variant_metafield | `variant_metafield_delete` | `DELETE /admin/api/2026-10/variants/{variant_id}/metafields/{variant_metafield_id}.json` | write_products | Confirmation |
| metadata | customer_metafield | `customer_metafield_list` | `GET /admin/api/2026-10/customers/{customer_id}/metafields.json` | read_customers | Enabled |
| metadata | customer_metafield | `customer_metafield_get` | `GET /admin/api/2026-10/customers/{customer_id}/metafields/{customer_metafield_id}.json` | read_customers | Enabled |
| metadata | customer_metafield | `customer_metafield_count` | `GET /admin/api/2026-10/customers/{customer_id}/metafields/count.json` | read_customers | Enabled |
| metadata | customer_metafield | `customer_metafield_create` | `POST /admin/api/2026-10/customers/{customer_id}/metafields.json` | write_customers | Enabled |
| metadata | customer_metafield | `customer_metafield_update` | `PUT /admin/api/2026-10/customers/{customer_id}/metafields/{customer_metafield_id}.json` | write_customers | Enabled |
| metadata | customer_metafield | `customer_metafield_delete` | `DELETE /admin/api/2026-10/customers/{customer_id}/metafields/{customer_metafield_id}.json` | write_customers | Confirmation |
| metadata | order_metafield | `order_metafield_list` | `GET /admin/api/2026-10/orders/{order_id}/metafields.json` | read_orders | Enabled |
| metadata | order_metafield | `order_metafield_get` | `GET /admin/api/2026-10/orders/{order_id}/metafields/{order_metafield_id}.json` | read_orders | Enabled |
| metadata | order_metafield | `order_metafield_count` | `GET /admin/api/2026-10/orders/{order_id}/metafields/count.json` | read_orders | Enabled |
| metadata | order_metafield | `order_metafield_create` | `POST /admin/api/2026-10/orders/{order_id}/metafields.json` | write_orders | Enabled |
| metadata | order_metafield | `order_metafield_update` | `PUT /admin/api/2026-10/orders/{order_id}/metafields/{order_metafield_id}.json` | write_orders | Enabled |
| metadata | order_metafield | `order_metafield_delete` | `DELETE /admin/api/2026-10/orders/{order_id}/metafields/{order_metafield_id}.json` | write_orders | Confirmation |
| contentmeta | collection_metafield | `collection_metafield_list` | `GET /admin/api/2026-10/collections/{collection_id}/metafields.json` | Collection scope | Enabled |
| contentmeta | collection_metafield | `collection_metafield_get` | `GET /admin/api/2026-10/collections/{collection_id}/metafields/{collection_metafield_id}.json` | Collection scope | Enabled |
| contentmeta | collection_metafield | `collection_metafield_count` | `GET /admin/api/2026-10/collections/{collection_id}/metafields/count.json` | Collection scope | Enabled |
| contentmeta | collection_metafield | `collection_metafield_create` | `POST /admin/api/2026-10/collections/{collection_id}/metafields.json` | Collection scope | Enabled |
| contentmeta | collection_metafield | `collection_metafield_update` | `PUT /admin/api/2026-10/collections/{collection_id}/metafields/{collection_metafield_id}.json` | Collection scope | Enabled |
| contentmeta | collection_metafield | `collection_metafield_delete` | `DELETE /admin/api/2026-10/collections/{collection_id}/metafields/{collection_metafield_id}.json` | Collection scope | Confirmation |
| contentmeta | page_metafield | `page_metafield_list` | `GET /admin/api/2026-10/pages/{page_id}/metafields.json` | read_content | Enabled |
| contentmeta | page_metafield | `page_metafield_get` | `GET /admin/api/2026-10/pages/{page_id}/metafields/{page_metafield_id}.json` | read_content | Enabled |
| contentmeta | page_metafield | `page_metafield_count` | `GET /admin/api/2026-10/pages/{page_id}/metafields/count.json` | read_content | Enabled |
| contentmeta | page_metafield | `page_metafield_create` | `POST /admin/api/2026-10/pages/{page_id}/metafields.json` | write_content | Enabled |
| contentmeta | page_metafield | `page_metafield_update` | `PUT /admin/api/2026-10/pages/{page_id}/metafields/{page_metafield_id}.json` | write_content | Enabled |
| contentmeta | page_metafield | `page_metafield_delete` | `DELETE /admin/api/2026-10/pages/{page_id}/metafields/{page_metafield_id}.json` | write_content | Confirmation |
| contentmeta | blog_metafield | `blog_metafield_list` | `GET /admin/api/2026-10/blogs/{blog_id}/metafields.json` | read_content | Enabled |
| contentmeta | blog_metafield | `blog_metafield_get` | `GET /admin/api/2026-10/blogs/{blog_id}/metafields/{blog_metafield_id}.json` | read_content | Enabled |
| contentmeta | blog_metafield | `blog_metafield_count` | `GET /admin/api/2026-10/blogs/{blog_id}/metafields/count.json` | read_content | Enabled |
| contentmeta | blog_metafield | `blog_metafield_create` | `POST /admin/api/2026-10/blogs/{blog_id}/metafields.json` | write_content | Enabled |
| contentmeta | blog_metafield | `blog_metafield_update` | `PUT /admin/api/2026-10/blogs/{blog_id}/metafields/{blog_metafield_id}.json` | write_content | Enabled |
| contentmeta | blog_metafield | `blog_metafield_delete` | `DELETE /admin/api/2026-10/blogs/{blog_id}/metafields/{blog_metafield_id}.json` | write_content | Confirmation |
| contentmeta | article_metafield | `article_metafield_list` | `GET /admin/api/2026-10/articles/{article_id}/metafields.json` | read_content | Enabled |
| contentmeta | article_metafield | `article_metafield_get` | `GET /admin/api/2026-10/articles/{article_id}/metafields/{article_metafield_id}.json` | read_content | Enabled |
| contentmeta | article_metafield | `article_metafield_count` | `GET /admin/api/2026-10/articles/{article_id}/metafields/count.json` | read_content | Enabled |
| contentmeta | article_metafield | `article_metafield_create` | `POST /admin/api/2026-10/articles/{article_id}/metafields.json` | write_content | Enabled |
| contentmeta | article_metafield | `article_metafield_update` | `PUT /admin/api/2026-10/articles/{article_id}/metafields/{article_metafield_id}.json` | write_content | Enabled |
| contentmeta | article_metafield | `article_metafield_delete` | `DELETE /admin/api/2026-10/articles/{article_id}/metafields/{article_metafield_id}.json` | write_content | Confirmation |
| events | event | `event_list` | `GET /admin/api/2026-10/events.json` | Resource scope | Enabled |
| events | event | `event_get` | `GET /admin/api/2026-10/events/{event_id}.json` | Resource scope | Enabled |
| events | event | `event_count` | `GET /admin/api/2026-10/events/count.json` | Resource scope | Enabled |
| events | order_event | `order_event_list` | `GET /admin/api/2026-10/orders/{order_id}/events.json` | Resource scope | Enabled |
| events | order_event | `order_event_count` | `GET /admin/api/2026-10/orders/{order_id}/events/count.json` | Resource scope | Enabled |
| events | product_event | `product_event_list` | `GET /admin/api/2026-10/products/{product_id}/events.json` | Resource scope | Enabled |
| events | product_event | `product_event_count` | `GET /admin/api/2026-10/products/{product_id}/events/count.json` | Resource scope | Enabled |
| events | webhook | `webhook_list` | `GET /admin/api/2026-10/webhooks.json` | Topic scope | Enabled |
| events | webhook | `webhook_get` | `GET /admin/api/2026-10/webhooks/{webhook_id}.json` | Topic scope | Enabled |
| events | webhook | `webhook_count` | `GET /admin/api/2026-10/webhooks/count.json` | Topic scope | Enabled |
| events | webhook | `webhook_create` | `POST /admin/api/2026-10/webhooks.json` | Topic scope | Confirmation |
| events | webhook | `webhook_update` | `PUT /admin/api/2026-10/webhooks/{webhook_id}.json` | Topic scope | Confirmation |
| events | webhook | `webhook_delete` | `DELETE /admin/api/2026-10/webhooks/{webhook_id}.json` | Topic scope | Confirmation |
| billing | application_charge | `application_charge_list` | `GET /admin/api/2026-10/application_charges.json` | Shop/app access | Enabled |
| billing | application_charge | `application_charge_get` | `GET /admin/api/2026-10/application_charges/{application_charge_id}.json` | Shop/app access | Enabled |
| billing | application_charge | `application_charge_create` | `POST /admin/api/2026-10/application_charges.json` | Shop/app access | Confirmation |
| billing | recurring_application_charge | `recurring_application_charge_list` | `GET /admin/api/2026-10/recurring_application_charges.json` | Shop/app access | Enabled |
| billing | recurring_application_charge | `recurring_application_charge_get` | `GET /admin/api/2026-10/recurring_application_charges/{recurring_application_charge_id}.json` | Shop/app access | Enabled |
| billing | recurring_application_charge | `recurring_application_charge_create` | `POST /admin/api/2026-10/recurring_application_charges.json` | Shop/app access | Confirmation |
| billing | recurring_application_charge | `recurring_application_charge_delete` | `DELETE /admin/api/2026-10/recurring_application_charges/{recurring_application_charge_id}.json` | Shop/app access | Confirmation |
| billing | usage_charge | `usage_charge_list` | `GET /admin/api/2026-10/recurring_application_charges/{recurring_application_charge_id}/usage_charges.json` | Shop/app access | Enabled |
| billing | usage_charge | `usage_charge_get` | `GET /admin/api/2026-10/recurring_application_charges/{recurring_application_charge_id}/usage_charges/{usage_charge_id}.json` | Shop/app access | Enabled |
| billing | usage_charge | `usage_charge_create` | `POST /admin/api/2026-10/recurring_application_charges/{recurring_application_charge_id}/usage_charges.json` | Shop/app access | Confirmation |
| access | storefront_access_token | `storefront_access_token_list` | `GET /admin/api/2026-10/storefront_access_tokens.json` | Storefront access | Blocked: sensitive response |
| access | storefront_access_token | `storefront_access_token_create` | `POST /admin/api/2026-10/storefront_access_tokens.json` | Storefront access | Blocked: sensitive response |
| access | storefront_access_token | `storefront_access_token_delete` | `DELETE /admin/api/2026-10/storefront_access_tokens/{storefront_access_token_id}.json` | Storefront access | Confirmation |
| catalog | collection | `collection_list_products` | `GET /admin/api/2026-10/collections/{collection_id}/products.json` | read_products | Enabled |
| catalog | collection | `collection_count_products` | `GET /admin/api/2026-10/collections/{collection_id}/products/count.json` | read_products | Enabled |
| catalog | smart_collection | `smart_collection_reorder_products` | `PUT /admin/api/2026-10/smart_collections/{smart_collection_id}/order.json` | write_products | Confirmation |
| content | comment | `comment_approve` | `POST /admin/api/2026-10/comments/{comment_id}/approve.json` | write_content | Confirmation |
| content | comment | `comment_mark_as_spam` | `POST /admin/api/2026-10/comments/{comment_id}/spam.json` | write_content | Confirmation |
| content | comment | `comment_mark_as_not_spam` | `POST /admin/api/2026-10/comments/{comment_id}/not_spam.json` | write_content | Confirmation |
| content | comment | `comment_remove` | `POST /admin/api/2026-10/comments/{comment_id}/remove.json` | write_content | Confirmation |
| content | comment | `comment_restore` | `POST /admin/api/2026-10/comments/{comment_id}/restore.json` | write_content | Confirmation |
| discounts | discount_code | `discount_code_look_up_code` | `GET /admin/api/2026-10/discount_codes/lookup.json` | read_price_rules | Enabled |
| discounts | discount_code | `discount_code_create_batch` | `POST /admin/api/2026-10/price_rules/{price_rule_id}/batch.json` | write_price_rules | Enabled |
| discounts | discount_code | `discount_code_get_batch_status` | `GET /admin/api/2026-10/price_rules/{price_rule_id}/batch/{batch_id}.json` | read_price_rules | Enabled |
| discounts | discount_code | `discount_code_list_batch_codes` | `GET /admin/api/2026-10/price_rules/{price_rule_id}/batch/{batch_id}/discount_codes.json` | read_price_rules | Enabled |
| orders | draft_order | `draft_order_complete` | `PUT /admin/api/2026-10/draft_orders/{draft_order_id}/complete.json` | write_draft_orders | Confirmation |
| orders | draft_order | `draft_order_send_invoice` | `POST /admin/api/2026-10/draft_orders/{draft_order_id}/send_invoice.json` | write_draft_orders | Confirmation |
| fulfillment | fulfillment | `fulfillment_cancel` | `POST /admin/api/2026-10/orders/{order_id}/fulfillments/{fulfillment_id}/cancel.json` | write_fulfillments | Confirmation |
| fulfillment | fulfillment | `fulfillment_update_tracking` | `POST /admin/api/2026-10/fulfillments/{fulfillment_id}/update_tracking.json` | write_fulfillments | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_cancel` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/cancel.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_close` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/close.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_hold` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/hold.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_move_location` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/move.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_open` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/open.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_release_hold` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/release_hold.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_reschedule` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/reschedule.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_request_fulfillment` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/fulfillment_request.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_accept_fulfillment` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/fulfillment_request/accept.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_reject_fulfillment` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/fulfillment_request/reject.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_request_cancellation` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/cancellation_request.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_accept_cancellation` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/cancellation_request/accept.json` | Fulfillment order role | Confirmation |
| fulfillment | fulfillment_order | `fulfillment_order_reject_cancellation` | `POST /admin/api/2026-10/fulfillment_orders/{fulfillment_order_id}/cancellation_request/reject.json` | Fulfillment order role | Confirmation |
| discounts | gift_card | `gift_card_disable` | `POST /admin/api/2026-10/gift_cards/{gift_card_id}/disable.json` | write_gift_cards | Confirmation |
| discounts | gift_card | `gift_card_search` | `GET /admin/api/2026-10/gift_cards/search.json` | read_gift_cards | Enabled |
| inventory | inventory_level | `inventory_level_adjust` | `POST /admin/api/2026-10/inventory_levels/adjust.json` | write_inventory | Confirmation |
| inventory | inventory_level | `inventory_level_connect` | `POST /admin/api/2026-10/inventory_levels/connect.json` | write_inventory | Confirmation |
| inventory | inventory_level | `inventory_level_set` | `POST /admin/api/2026-10/inventory_levels/set.json` | write_inventory | Confirmation |
| inventory | inventory_level | `inventory_level_disconnect` | `DELETE /admin/api/2026-10/inventory_levels.json` | write_inventory | Confirmation |
| inventory | location | `location_list_inventory_levels` | `GET /admin/api/2026-10/locations/{location_id}/inventory_levels.json` | read_locations | Enabled |
| orders | order | `order_cancel` | `POST /admin/api/2026-10/orders/{order_id}/cancel.json` | write_orders | Confirmation |
| orders | order | `order_close` | `POST /admin/api/2026-10/orders/{order_id}/close.json` | write_orders | Confirmation |
| orders | order | `order_open` | `POST /admin/api/2026-10/orders/{order_id}/open.json` | write_orders | Confirmation |
| billing | recurring_application_charge | `recurring_application_charge_customize` | `PUT /admin/api/2026-10/recurring_application_charges/{recurring_application_charge_id}/customize.json` | Shop/app access | Confirmation |
| orders | refund | `refund_calculate` | `POST /admin/api/2026-10/orders/{order_id}/refunds/calculate.json` | read_orders | Enabled |
| store | user | `user_get_current_user` | `GET /admin/api/2026-10/users/current.json` | read_users | Enabled |

## Editor lookups

All pickers use the saved Admin connection and an individual `choices:<key>` permission. The key is the field name unless a separate grant is shown. Manual values and expressions work without picker access. The customer search endpoint is used only for the picker.

| Kind | Field | GET path | Record list → value | Scope hint |
|---|---|---|---|---|
| shopify.admin | `productId` | `/admin/api/2026-10/products.json` | `/products` → `/admin_graphql_api_id` | read_products |
| shopify.admin | `orderId` | `/admin/api/2026-10/orders.json` | `/orders` → `/admin_graphql_api_id` | read_orders |
| shopify.subscriptions | `subscriptionId` | `/admin/api/2026-10/webhooks.json` | `/webhooks` → `/id` | Topic scope |
| shopify.store | `country_id` | `/admin/api/2026-10/countries.json` | `/countries` → `/id` | read_shipping |
| shopify.store | `user_id` | `/admin/api/2026-10/users.json` | `/users` → `/id` | read_users |
| shopify.store | `province_id` | `/admin/api/2026-10/countries/{country_id}/provinces.json` | `/provinces` → `/id` | read_shipping |
| shopify.catalog | `product_id` | `/admin/api/2026-10/products.json` | `/products` → `/id` | read_products |
| shopify.catalog | `picker_product_id` | `/admin/api/2026-10/products.json` | `/products` → `/id` | read_products |
| shopify.catalog | `product_image_id` | `/admin/api/2026-10/products/{product_id}/images.json` | `/images` → `/id` | read_products |
| shopify.catalog | `variant_id` | `/admin/api/2026-10/products/{product_id}/variants.json` | `/variants` → `/id` | read_products |
| shopify.catalog | `collect_id` | `/admin/api/2026-10/collects.json` | `/collects` → `/id` | read_products |
| shopify.catalog | `custom_collection_id` | `/admin/api/2026-10/custom_collections.json` | `/custom_collections` → `/id` | read_products |
| shopify.catalog | `smart_collection_id` | `/admin/api/2026-10/smart_collections.json` | `/smart_collections` → `/id` | read_products |
| shopify.catalog | `collection_id` | `/admin/api/2026-10/custom_collections.json` | `/custom_collections` → `/id` | read_products |
| shopify.catalog | `variant_id` (grant `picker_variant_id`) | `/admin/api/2026-10/products/{picker_product_id}/variants.json` | `/variants` → `/id` | read_products |
| shopify.inventory | `product_id` | `/admin/api/2026-10/products.json` | `/products` → `/id` | read_products |
| shopify.inventory | `inventory_item_id` | `/admin/api/2026-10/products/{product_id}/variants.json` | `/variants` → `/inventory_item_id` | read_products |
| shopify.inventory | `location_id` | `/admin/api/2026-10/locations.json` | `/locations` → `/id` | read_locations |
| shopify.inventory | `inventoryLocation` | `/admin/api/2026-10/locations.json` | `/locations` → `/id` | read_locations |
| shopify.orders | `order_id` | `/admin/api/2026-10/orders.json` | `/orders` → `/id` | read_orders |
| shopify.orders | `customer_id` | `/admin/api/2026-10/customers/search.json` | `/customers` → `/id` | read_customers |
| shopify.orders | `draft_order_id` | `/admin/api/2026-10/draft_orders.json` | `/draft_orders` → `/id` | read_draft_orders |
| shopify.orders | `refund_id` | `/admin/api/2026-10/orders/{order_id}/refunds.json` | `/refunds` → `/id` | read_orders |
| shopify.orders | `transaction_id` | `/admin/api/2026-10/orders/{order_id}/transactions.json` | `/transactions` → `/id` | read_orders |
| shopify.orders | `orderCustomer` | `/admin/api/2026-10/customers/search.json` | `/customers` → `/id` | read_customers |
| shopify.orders | `parentTxn` | `/admin/api/2026-10/orders/{order_id}/transactions.json` | `/transactions` → `/id` | read_orders |
| shopify.fulfillment | `order_id` | `/admin/api/2026-10/orders.json` | `/orders` → `/id` | read_orders |
| shopify.fulfillment | `picker_order_id` | `/admin/api/2026-10/orders.json` | `/orders` → `/id` | read_orders |
| shopify.fulfillment | `fulfillment_id` | `/admin/api/2026-10/orders/{order_id}/fulfillments.json` | `/fulfillments` → `/id` | read_fulfillments |
| shopify.fulfillment | `fulfillment_order_id` | `/admin/api/2026-10/orders/{picker_order_id}/fulfillment_orders.json` | `/fulfillment_orders` → `/id` | Fulfillment order role |
| shopify.fulfillment | `fulfillment_service_id` | `/admin/api/2026-10/fulfillment_services.json` | `/fulfillment_services` → `/id` | read_fulfillments |
| shopify.fulfillment | `location_id` | `/admin/api/2026-10/locations.json` | `/locations` → `/id` | read_locations |
| shopify.fulfillment | `fulfillment_id` (grant `picker_fulfillment_id`) | `/admin/api/2026-10/orders/{picker_order_id}/fulfillments.json` | `/fulfillments` → `/id` | read_fulfillments |
| shopify.discounts | `price_rule_id` | `/admin/api/2026-10/price_rules.json` | `/price_rules` → `/id` | read_price_rules |
| shopify.discounts | `discount_code_id` | `/admin/api/2026-10/price_rules/{price_rule_id}/discount_codes.json` | `/discount_codes` → `/id` | read_price_rules |
| shopify.content | `blog_id` | `/admin/api/2026-10/blogs.json` | `/blogs` → `/id` | read_content |
| shopify.content | `picker_blog_id` | `/admin/api/2026-10/blogs.json` | `/blogs` → `/id` | read_content |
| shopify.content | `article_id` | `/admin/api/2026-10/blogs/{blog_id}/articles.json` | `/articles` → `/id` | read_content |
| shopify.content | `comment_id` | `/admin/api/2026-10/comments.json` | `/comments` → `/id` | read_content |
| shopify.content | `page_id` | `/admin/api/2026-10/pages.json` | `/pages` → `/id` | read_content |
| shopify.content | `redirect_id` | `/admin/api/2026-10/redirects.json` | `/redirects` → `/id` | read_content |
| shopify.content | `article_id` (grant `picker_article_id`) | `/admin/api/2026-10/blogs/{picker_blog_id}/articles.json` | `/articles` → `/id` | read_content |
| shopify.themes | `theme_id` | `/admin/api/2026-10/themes.json` | `/themes` → `/id` | read_themes |
| shopify.themes | `assetKey` | `/admin/api/2026-10/themes/{theme_id}/assets.json` | `/assets` → `/key` | read_themes |
| shopify.themes | `script_tag_id` | `/admin/api/2026-10/script_tags.json` | `/script_tags` → `/id` | read_script_tags |
| shopify.metadata | `product_id` | `/admin/api/2026-10/products.json` | `/products` → `/id` | read_products |
| shopify.metadata | `picker_product_id` | `/admin/api/2026-10/products.json` | `/products` → `/id` | read_products |
| shopify.metadata | `order_id` | `/admin/api/2026-10/orders.json` | `/orders` → `/id` | read_orders |
| shopify.metadata | `variant_id` | `/admin/api/2026-10/products/{picker_product_id}/variants.json` | `/variants` → `/id` | read_products |
| shopify.metadata | `customer_id` | `/admin/api/2026-10/customers/search.json` | `/customers` → `/id` | read_customers |
| shopify.metadata | `shop_metafield_id` | `/admin/api/2026-10/metafields.json` | `/metafields` → `/id` | Shop/app access |
| shopify.metadata | `product_metafield_id` | `/admin/api/2026-10/products/{product_id}/metafields.json` | `/metafields` → `/id` | read_products |
| shopify.metadata | `variant_metafield_id` | `/admin/api/2026-10/variants/{variant_id}/metafields.json` | `/metafields` → `/id` | read_products |
| shopify.metadata | `customer_metafield_id` | `/admin/api/2026-10/customers/{customer_id}/metafields.json` | `/metafields` → `/id` | read_customers |
| shopify.metadata | `order_metafield_id` | `/admin/api/2026-10/orders/{order_id}/metafields.json` | `/metafields` → `/id` | read_orders |
| shopify.contentmeta | `blog_id` | `/admin/api/2026-10/blogs.json` | `/blogs` → `/id` | read_content |
| shopify.contentmeta | `picker_blog_id` | `/admin/api/2026-10/blogs.json` | `/blogs` → `/id` | read_content |
| shopify.contentmeta | `collection_id` | `/admin/api/2026-10/custom_collections.json` | `/custom_collections` → `/id` | read_products |
| shopify.contentmeta | `page_id` | `/admin/api/2026-10/pages.json` | `/pages` → `/id` | read_content |
| shopify.contentmeta | `article_id` | `/admin/api/2026-10/blogs/{picker_blog_id}/articles.json` | `/articles` → `/id` | read_content |
| shopify.contentmeta | `collection_metafield_id` | `/admin/api/2026-10/collections/{collection_id}/metafields.json` | `/metafields` → `/id` | Collection scope |
| shopify.contentmeta | `page_metafield_id` | `/admin/api/2026-10/pages/{page_id}/metafields.json` | `/metafields` → `/id` | read_content |
| shopify.contentmeta | `blog_metafield_id` | `/admin/api/2026-10/blogs/{blog_id}/metafields.json` | `/metafields` → `/id` | read_content |
| shopify.contentmeta | `article_metafield_id` | `/admin/api/2026-10/articles/{article_id}/metafields.json` | `/metafields` → `/id` | read_content |
| shopify.events | `product_id` | `/admin/api/2026-10/products.json` | `/products` → `/id` | read_products |
| shopify.events | `order_id` | `/admin/api/2026-10/orders.json` | `/orders` → `/id` | read_orders |
| shopify.events | `event_id` | `/admin/api/2026-10/events.json` | `/events` → `/id` | Resource scope |
| shopify.events | `webhook_id` | `/admin/api/2026-10/webhooks.json` | `/webhooks` → `/id` | Topic scope |
| shopify.billing | `recurring_application_charge_id` | `/admin/api/2026-10/recurring_application_charges.json` | `/recurring_application_charges` → `/id` | Shop/app access |
| shopify.billing | `application_charge_id` | `/admin/api/2026-10/application_charges.json` | `/application_charges` → `/id` | Shop/app access |
| shopify.billing | `usage_charge_id` | `/admin/api/2026-10/recurring_application_charges/{recurring_application_charge_id}/usage_charges.json` | `/usage_charges` → `/id` | Shop/app access |
