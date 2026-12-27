"""Scripted HTTP fixtures for the compiled WASM guest. No real shop or tokens."""

import re
import sys
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).parent / "tools"))
from generate import nodes

ORIGIN = "https://demo.myshopify.com"
ROOT = ORIGIN + "/tenant"
API = ROOT + "/admin/api/2026-10/"
cases = []


def case(name, kind, config, http, expect, **extra):
    storefront = kind == "storefront"
    connection = {"origin": ORIGIN, "url": ROOT, "type": "storefront" if storefront else "admin"}
    credential = {
        "origin": ORIGIN,
        "connection": connection,
        "header": "X-Shopify-Storefront-Access-Token" if storefront else "X-Shopify-Access-Token",
    }
    cases.append(
        dict(
            name=name,
            kind="shopify." + kind,
            config=config,
            http=http,
            credential=credential,
            expect={"requests": len(http), **expect},
            **extra,
        )
    )


def failure(text, kind="execution"):
    return {"error": {"type": kind, "contains": text, "excludes": "PRIVATE"}}


def fixture(route, fields):
    op = route["operation"]
    config = {"resource": route["resource"], "operation": op}
    if route["blocked"]:
        case(op + " denied", route["group"], config, [], failure("operation", "config"))
        return
    for field in fields:
        if op not in field.get("showIf", {}).get("operation", []):
            continue
        key = field["name"]
        if key.endswith("_id"):
            config[key] = "123"
        elif key.startswith("confirm_"):
            config[key] = op
    # Include stale hidden inputs to exercise switching operations in saved drafts.
    config.update(
        assetKey="assets/logo.svg",
        assetContent="test",
        quantity="-3",
        available="17",
        discountCode="WINTER +",
        giftQuery="active",
        productOrder="12,34",
        address="https://example.org/hook",
        topic="orders/create",
        title="Draft",
        lineItems=[{"variant_id": 15, "quantity": 1}],
        codes=[{"code": "ABC"}],
        inventoryLocation="123",
        inventoryIds="123",
        discount="TEST",
        fromPath="/old",
        newFulfillAt="2027-01-15T12:00:00Z",
        holdReason="other",
        tracking={"number": "123"},
        amount="9.00",
        transactionKind="capture",
        parentTxn="123",
        chargeName="Example",
        chargePrice="9.00",
        returnUrl="https://example.org/billing",
        cap="90",
        namespace="custom",
        metaKey="material",
        metaType="single_line_text_field",
        metaValue="Wool",
    )
    if route["code"] in ("C", "U"):
        config["body"] = {"note": "test"}
    if op == "order_cancel":
        config["body"] = {"amount": "10.00", "currency": "USD"}
    if op == "refund_calculate":
        config["refundItems"] = [{"line_item_id": 123, "quantity": 1, "restock_type": "no_restock"}]
    params = {}
    if any(f["name"] == "limit" and op in f["showIf"]["operation"] for f in fields):
        params["limit"] = 25
    if op in ("order_list", "order_count"):
        params["status"] = "open"
    params.update(
        {
            "asset_get_by_key": {"asset[key]": "assets/logo.svg"},
            "asset_delete": {"asset[key]": "assets/logo.svg"},
            "inventory_level_disconnect": {"inventory_item_id": 123, "location_id": 123},
            "inventory_level_list": {"location_ids": 123},
            "inventory_item_list": {"ids": 123},
            "discount_code_look_up_code": {"code": "WINTER +"},
            "gift_card_search": {"query": "active"},
            "draft_order_complete": {"payment_pending": "false"},
            "smart_collection_reorder_products": {"products[]": [12, 34]},
            "recurring_application_charge_customize": {
                "recurring_application_charge[capped_amount]": "90"
            },
        }.get(op, {})
    )
    path = re.sub(r"{\w+}", "123", route["path"])
    url = ROOT + path + ("?" + urlencode(sorted(params.items()), doseq=True) if params else "")
    row = {"id": 123, "lines": [1, 2]}
    module = route["module"]
    singular = "image" if module == "product_image" else module
    response = {singular: row}
    if op == "draft_order_send_invoice":
        response = {"draft_order_invoice": row}
    expected = [row]
    if route["method"] == "DELETE":
        response, expected = {}, [{}]
    elif route["code"] == "L":
        response = {path.split("/")[-1][:-5]: [row]}
    elif path.endswith("/count.json"):
        response, expected = {"count": 2}, [{"count": 2}]
    elif op in [
        "collection_list_products",
        "location_list_inventory_levels",
        "gift_card_search",
        "discount_code_list_batch_codes",
    ]:
        response = {
            {
                "collection_list_products": "products",
                "location_list_inventory_levels": "inventory_levels",
                "gift_card_search": "gift_cards",
                "discount_code_list_batch_codes": "discount_codes",
            }[op]: [row]
        }
    elif op in ["discount_code_create_batch", "discount_code_get_batch_status"]:
        response = {"discount_code_creation": row}
    req = {"url": url, "method": route["method"], "json": response}
    if route["code"] in ("C", "U"):
        data = {"note": "test"}
        if route["code"] == "U":
            data["id"] = 123
        if op in (
            "custom_collection_create",
            "smart_collection_create",
            "blog_create",
            "article_create",
            "page_create",
            "price_rule_create",
        ):
            data["title"] = "Draft"
        if op in ("order_create", "draft_order_create"):
            data["line_items"] = [{"variant_id": 15, "quantity": 1}]
        if module == "metafield":
            data["value"] = "Wool"
            if route["code"] == "C":
                data.update(namespace="custom", key="material", type="single_line_text_field")
        if module == "discount_code":
            data["code"] = "TEST"
        if op == "webhook_create":
            data.update(topic="orders/create", address="https://example.org/hook")
        if op == "redirect_create":
            data["path"] = "/old"
        if op == "transaction_create":
            data.update(kind="capture", amount="9.00", parent_id=123)
        if route["group"] == "billing":
            data["price"] = "9.00"
            if op != "usage_charge_create":
                data.update(name="Example", return_url="https://example.org/billing")
        req["expect_json"] = {singular: data}
    elif route["method"] in ("PUT", "POST") and op not in (
        "smart_collection_reorder_products",
        "recurring_application_charge_customize",
    ):
        req["expect_json"] = {}
    for name, payload in {
        "order_cancel": {"amount": "10.00", "currency": "USD"},
        "refund_calculate": {
            "refund": {
                "refund_line_items": [{"line_item_id": 123, "quantity": 1, "restock_type": "no_restock"}]
            }
        },
        "discount_code_create_batch": {"discount_codes": [{"code": "ABC"}]},
        "asset_create": {"asset": {"key": "assets/logo.svg", "value": "test"}},
        "asset_update": {"asset": {"key": "assets/logo.svg", "value": "test"}},
        "fulfillment_order_hold": {"fulfillment_hold": {"reason": "other"}},
        "fulfillment_update_tracking": {"fulfillment": {"tracking_info": {"number": "123"}}},
        "inventory_level_adjust": {
            "inventory_item_id": 123,
            "location_id": 123,
            "available_adjustment": -3,
        },
        "inventory_level_connect": {"inventory_item_id": 123, "location_id": 123},
        "inventory_level_set": {"inventory_item_id": 123, "location_id": 123, "available": 17},
        "fulfillment_order_move_location": {"fulfillment_order": {"new_location_id": 123}},
        "product_create": {"product": {"title": "Draft", "note": "test", "status": "draft"}},
        "fulfillment_order_reschedule": {
            "fulfillment_order": {"new_fulfill_at": "2027-01-15T12:00:00Z"}
        },
        "product_image_update": {"image": {"id": 123, "note": "test"}},
    }.items():
        if name == op:
            req["expect_json"] = payload
    case(op, route["group"], config, [req], {"items": expected, "origins": [0]})
    case(
        op + " denied by shop",
        route["group"],
        config,
        [{"url": url, "method": route["method"], "status": 403, "body": "PRIVATE"}],
        failure("403"),
    )
    if route["confirm"]:
        bad = {**config, "confirm_" + op: "wrong"}
        case(op + " confirmation", route["group"], bad, [], failure("Confirm", "config"))


for node in nodes():
    for route in node["routes"]:
        if "code" in route:
            fixture(route, node["form"]["fields"])

for location, expected in [
    (API + "price_rules/12/discount_codes/34.json", {"items": [{"price_rule_id": "12", "id": "34"}]}),
    ("https://other.example/price_rules/12/discount_codes/34.json", failure("Invalid discount")),
    (API + "products/34.json", failure("Invalid discount")),
]:
    case(
        "discount 303 " + location,
        "discounts",
        {"resource": "discount_code", "operation": "discount_code_look_up_code", "discountCode": "SALE"},
        [
            {
                "method": "GET",
                "url": API + "discount_codes/lookup.json?code=SALE",
                "status": 303,
                "headers": {"Location": location},
            }
        ],
        expected,
    )

case(
    "binary theme upload",
    "themes",
    {
        "resource": "asset",
        "operation": "asset_update",
        "confirm_asset_update": "asset_update",
        "theme_id": "5",
        "assetKey": "assets/icon.png",
        "assetMode": "base64",
        "assetContent": "aWNvbg==",
    },
    [
        {
            "method": "PUT",
            "url": API + "themes/5/assets.json",
            "expect_json": {"asset": {"key": "assets/icon.png", "attachment": "aWNvbg=="}},
            "json": {"asset": {"key": "assets/icon.png"}},
        }
    ],
    {"items": [{"key": "assets/icon.png"}]},
)

case(
    "current recurring charge",
    "billing",
    {
        "resource": "recurring_application_charge",
        "operation": "recurring_application_charge_list",
        "query": [{"name": "status", "value": "active"}],
        "limit": 1,
    },
    [
        {
            "method": "GET",
            "url": API + "recurring_application_charges.json?limit=1&status=active",
            "json": {"recurring_application_charges": [{"id": 123}]},
        }
    ],
    {"items": [{"id": 123}]},
)

order = {"resource": "order", "operation": "order_get", "order_id": "{{ $json.id }}"}
items = [{"id": i + 1} for i in range(17)]
responses = [
    {"method": "GET", "url": API + f"orders/{i + 1}.json", "json": {"order": item}}
    for i, item in enumerate(items)
]
case(
    "two batch windows",
    "orders",
    order,
    responses,
    {"items": items, "origins": list(range(17))},
    items=items,
)
for status in (301, 401, 403, 404, 422, 429, 500):
    case(
        f"HTTP {status}",
        "orders",
        order,
        [responses[0], {"status": status, "body": "PRIVATE"}],
        failure(str(status)),
        items=items[:3],
    )
case(
    "continue after missing order",
    "orders",
    order,
    [responses[0], {"status": 404}, responses[2]],
    {"items": [items[0], items[2]], "origins": [0, 2], "item_errors": [{"index": 1, "contains": "404"}]},
    items=items[:3],
    continue_on_item_errors=True,
)
case("no inputs", "orders", order, [], {"items": []}, items=[])
case(
    "lost write",
    "orders",
    {
        "resource": "order",
        "operation": "order_cancel",
        "order_id": "2",
        "confirm_order_cancel": "order_cancel",
    },
    [{"method": "POST", "error": "PRIVATE"}],
    failure("outcome unknown"),
    items=[{}, {}],
)
case(
    "invalid pagination",
    "orders",
    {"resource": "order", "operation": "order_list", "maxPages": 12},
    [],
    failure("maxPages", "config"),
)
case(
    "malformed Shopify response",
    "orders",
    order,
    [{"body": "PRIVATE"}],
    failure("invalid JSON"),
    items=items[:1],
)
case("hidden binding", "orders", {**order, "useRawData": "false"}, [], failure("boolean", "config"))
orders = API + "orders.json"
for raw in [False, True]:
    cfg = {"resource": "order", "operation": "order_list", "maxPages": 2, "useRawData": raw}
    pages = [
        {
            "url": orders + "?limit=25&status=open",
            "headers": {
                "link": f'<{orders}?page_info=a%2Bb&bad=x>; rel="next"',
                "Set-Cookie": "PRIVATE",
                "X-Request-Id": "abc",
            },
            "json": {"orders": [{"id": 1, "token": "PRIVATE"}]},
        },
        {"url": orders + "?limit=25&page_info=a%2Bb", "json": {"orders": [{"id": 2}]}},
    ]
    result = (
        [{"status": 200, "headers": {"x-request-id": "abc"}, "body": {"orders": items[:2]}}]
        if raw
        else items[:2]
    )
    case(
        "two pages raw=" + str(raw),
        "orders",
        cfg,
        pages,
        {"items": result, "origins": [0] * len(result)},
    )

for group, url in [("admin", API + "graphql.json"), ("storefront", ROOT + "/api/2026-10/graphql.json")]:
    case(
        group + " shop",
        group,
        {"resource": "shop", "operation": "shop_get"},
        [{"method": "POST", "url": url, "json": {"data": {"shop": {"name": "Demo"}}}}],
        {"items": [{"name": "Demo"}]},
    )
    query = "query Products($first: Int!) { products(first: $first) { nodes { title } } }"
    doc = {
        "resource": "graphql",
        "operation": "query",
        "document": query,
        "variables": {"first": 2},
        "debug": True,
    }
    case(
        group + " custom query",
        group,
        doc,
        [
            {
                "method": "POST",
                "url": url + "?debug=true",
                "expect_json": {"query": query, "variables": {"first": 2}},
                "json": {"data": {"products": {"nodes": []}}},
            }
        ],
        {"items": [{"products": {"nodes": []}}]},
    )
    case(
        group + " throttle",
        group,
        doc,
        [
            {
                "json": {
                    "data": {},
                    "errors": [{"message": "PRIVATE", "extensions": {"code": "THROTTLED"}}],
                }
            }
        ],
        failure("throttled"),
    )
    mutation = {
        "resource": "graphql",
        "operation": "mutation",
        "confirm_mutation": "mutation",
        "document": 'mutation { update: productUpdate(product: {id: "gid://shopify/Product/14", title:"Cup"}) { userErrors { message field } } }'
        if group == "admin"
        else "mutation { update: cartCreate { userErrors { message field } } }",
    }
    case(
        group + " user errors",
        group,
        mutation,
        [
            {
                "json": {
                    "data": {
                        "update": {"userErrors": [{"field": ["input", "id"], "message": "PRIVATE"}]}
                    }
                }
            }
        ],
        failure("input.id"),
    )
    ok = {"update": {"userErrors": []}}
    case(
        group + " successful mutation",
        group,
        mutation,
        [
            {
                "method": "POST",
                "url": url,
                "expect_json": {"query": mutation["document"], "variables": {}},
                "json": {"data": ok},
            }
        ],
        {"items": [ok]},
    )
    case(
        group + " disallow token query",
        group,
        {**doc, "document": "{ shop { x: storefrontAccessTokens { nodes { id } } } }"},
        [],
        failure("protected"),
    )
for group, resources in [("admin", ["product", "order"]), ("storefront", ["product", "collection"])]:
    url = (API if group == "admin" else ROOT + "/api/2026-10/") + "graphql.json"
    for resource in resources:
        row = {"id": "gid://shopify/" + resource.title() + "/14"}
        cfg = {"resource": resource, "operation": resource + "_list"}
        reply = {
            "data": {
                resource + "s": {
                    "nodes": [row],
                    "pageInfo": {"hasNextPage": True, "endCursor": "cursor"},
                }
            }
        }
        case(
            group + " " + resource + " list",
            group,
            cfg,
            [{"url": url, "method": "POST", "json": reply}],
            {"items": [row]},
        )
        if resource != "collection":
            cfg = {"resource": resource, "operation": resource + "_get", resource + "Id": "14"}
            case(
                group + " " + resource + " get",
                group,
                cfg,
                [{"url": url, "method": "POST", "json": {"data": {resource: row}}}],
                {"items": [row]},
            )

case(
    "required product ID cannot come from an optional picker filter",
    "catalog",
    {"resource": "product", "operation": "product_get", "picker_product_id": "44"},
    [],
    failure("Enter Product ID", "config"),
)
case(
    "saved standalone variant needs no product filter",
    "catalog",
    {
        "resource": "standalone_variant",
        "operation": "standalone_variant_get",
        "variant_id": "7",
        "product_id": "99",
    },
    [{"method": "GET", "url": API + "variants/7.json", "json": {"variant": {"id": 7}}}],
    {"items": [{"id": 7}]},
)
handle = {"resource": "product", "operation": "product_get_by_handle", "productId": "14"}
case(
    "storefront uses handle as a variable and ignores stale ID",
    "storefront",
    {**handle, "productHandle": "coffee-cup"},
    [
        {
            "method": "POST",
            "url": ROOT + "/api/2026-10/graphql.json",
            "expect_json": {
                "query": "query GetProductByHandle($handle: String!) { product(handle: $handle) { id title handle availableForSale } }",
                "variables": {"handle": "coffee-cup"},
            },
            "json": {"data": {"product": {"handle": "coffee-cup"}}},
        }
    ],
    {"items": [{"handle": "coffee-cup"}]},
)
case("missing handle", "storefront", handle, [], failure("Enter Product handle", "config"))
case(
    "storefront rejects product URL",
    "storefront",
    {**handle, "productHandle": "https://example.org/products/cup"},
    [],
    failure("Enter the product handle"),
)

for verb in ["create", "update", "delete"]:
    op = "subscription_" + verb
    result = {"id": "gid://shopify/WebhookSubscription/14"}
    cfg = {
        "resource": "subscription",
        "operation": op,
        "confirm_" + op: op,
        "subscriptionId": "14",
        "topic": "orders/create",
        "delivery": "https",
        "uri": "https://example.org/hook",
    }
    payload = (
        {"deletedWebhookSubscriptionId": result["id"]}
        if verb == "delete"
        else {"webhookSubscription": result}
    )
    reply = {"data": {"webhookSubscription" + verb.title(): {**payload, "userErrors": []}}}
    case(
        op,
        "subscriptions",
        cfg,
        [{"url": API + "graphql.json", "method": "POST", "json": reply}],
        {"items": [reply["data"]["webhookSubscriptionDelete"] if verb == "delete" else result]},
    )

for method in ["post", "put", "delete"]:
    path = "products" if method == "post" else "products/1"
    cfg = {
        "resource": "rest",
        "operation": method,
        "confirm_" + method: method,
        "path": path,
        "body": {"product": {"title": "Cup"}},
    }
    case(
        "advanced " + method,
        "request",
        cfg,
        [{"method": method.upper(), "url": API + path + ".json", "status": 204}],
        {"items": [{}]},
    )

case(
    "webhook list",
    "subscriptions",
    {"resource": "subscription", "operation": "subscription_list"},
    [
        {
            "method": "POST",
            "url": API + "graphql.json",
            "json": {"data": {"webhookSubscriptions": {"nodes": [{"id": "abc"}]}}},
        }
    ],
    {"items": [{"id": "abc"}]},
)
case(
    "advanced response",
    "request",
    {"resource": "rest", "operation": "get", "path": "products.json"},
    [{"method": "GET", "url": API + "products.json", "json": [{"name": "shirt"}, 1, None]}],
    {"items": [{"name": "shirt"}, {"value": 1}, {"value": None}]},
)
case(
    "deny secret endpoint",
    "request",
    {"resource": "rest", "operation": "get", "path": "storefront_access_tokens"},
    [],
    failure("enabled relative REST path"),
)

# Exercise access denial once per non-REST operation against the same target as its happy path.
checked = set()
for sample in cases.copy():
    group = sample["kind"].split(".")[1]
    key = (group, sample["config"]["operation"])
    if group not in ("admin", "storefront", "subscriptions", "request") or key in checked:
        continue
    if "items" not in sample["expect"]:
        continue
    checked.add(key)
    req = sample["http"][0]
    case(
        "denied " + " ".join(key),
        group,
        sample["config"],
        [{"method": req["method"], "url": req["url"], "status": 403, "body": "PRIVATE"}],
        failure("403"),
    )
assert checked == {
    (route["group"], route["operation"])
    for node in nodes()
    for route in node["routes"]
    if "code" not in route
}
