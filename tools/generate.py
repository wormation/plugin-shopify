"""Compile the inventory to static descriptors and executable routing metadata."""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from catalog import ADMIN, ROOT, STOREFRONT, TOPICS, VERSION, rest_routes

ROUTES = list(rest_routes())
TITLES = {
    "admin": "Admin",
    "storefront": "Storefront",
    "subscriptions": "Webhook Subscriptions",
    "request": "REST Request",
    "contentmeta": "Content Metafields",
    "metadata": "Metafields",
    "access": "Storefront Access",
    "events": "Events and Webhooks",
}
DESCRIPTIONS = {
    "admin": "Query products, orders and shop details or run an Admin GraphQL document.",
    "storefront": "Read the storefront catalog or run Storefront GraphQL with a public token.",
    "subscriptions": "Manage GraphQL webhook subscriptions for HTTPS, Pub/Sub and EventBridge.",
    "request": "Send an advanced Shopify request to a reviewed legacy REST route.",
    "access": "Revoke a Storefront token by ID. Listing and issuing tokens require protected responses.",
}
LABELS = {
    "standalone_variant": "Variant by ID",
    "variant": "Product variant",
    "collect": "Collect (collection membership)",
    "collection": "Collection products",
    "access_scope": "Granted scope",
    "article_comment": "Comments by article",
    "graphql": "GraphQL document",
    "rest": "REST request",
    "subscription": "Webhook subscription",
}
SCOPES = {
    "products": "product product_image variant collect collection_trait custom_collection smart_collection",
    "orders": "order transaction refund",
    "draft_orders": "draft_order",
    "customers": "customer",
    "content": "blog page article comment redirect",
    "themes": "theme asset",
    "inventory": "inventory_item inventory_level",
    "locations": "location",
    "gift_cards": "gift_card",
    "price_rules": "price_rule discount_code",
    "shipping": "country province",
    "fulfillments": "fulfillment fulfillment_service",
    "script_tags": "script_tag",
    "users": "user",
}


def title(name):
    return LABELS.get(name, name.replace("_", " ").capitalize())


def options(values):
    return [{"value": v, "label": title(v)} for v in values]


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)


def scope(route):
    module = route["module"]
    if module == "metafield":
        module = route["resource"].removesuffix("_metafield")
    if route["operation"] == "refund_calculate":
        return "read_orders"
    for key, names in SCOPES.items():
        if module in names.split():
            return ("read_" if route["method"] == "GET" else "write_") + key
    return {
        "fulfillment_order": "Fulfillment order role",
        "webhook": "Topic scope",
        "event": "Resource scope",
        "storefront_access_token": "Storefront access",
        "collection": "Collection scope",
    }.get(module, "Shop/app access")


def field(name, label, kind="string", **kw):
    f = dict(name=name, label=label, type=kind, **kw)
    if kind in ("string", "text", "code", "keyValue") and kw.get("runtimeExpression", True):
        f["expression"] = True
    else:
        f["runtimeExpression"] = False
    if kind == "code":
        f["jsonTemplate"] = True
    if kind == "keyValue":
        f["templateKeyValues"] = True
    if kind == "boolean":
        f.update(widget="checkbox", default=False)
    return f


def picker(path, label, detail="id", value="id", *, items=None, search=None, **params):
    key = items or path.split("/")[-1]
    query = {"limit": {"value": "25"}, **{k: {"value": v} for k, v in params.items()}}
    if key not in {"assets", "fulfillment_orders", "inventory_levels"}:
        query["fields"] = {"value": ",".join(dict.fromkeys([label, detail, value]))}
    out = {
        "path": ADMIN + path + ".json",
        "items": "/" + key,
        "value": "/" + value,
        "label": ["/" + label, "/" + value],
        "detail": "/" + detail,
        "query": query,
    }
    if search:
        out["search"] = search
    return out


PICKERS = {
    "product_id": picker("products", "title", "handle", search="title"),
    "product_image_id": picker("products/{product_id}/images", "alt", "position"),
    "variant_id": picker("products/{product_id}/variants", "title", "sku"),
    "customer_id": picker("customers/search", "last_name", items="customers", search="query"),
    "order_id": picker("orders", "name", "financial_status", status="any"),
    "country_id": picker("countries", "name", "code"),
    "inventory_item_id": picker("products/{product_id}/variants", "title", "sku", "inventory_item_id"),
    "fulfillment_order_id": picker("orders/{order_id}/fulfillment_orders", "id", "status"),
    "comment_id": picker("comments", "id", "status"),
    "article_id": picker("blogs/{blog_id}/articles", "title"),
    "province_id": picker("countries/{country_id}/provinces", "name", "code"),
    "discount_code_id": picker("price_rules/{price_rule_id}/discount_codes", "code"),
    "assetKey": picker("themes/{theme_id}/assets", "key", "content_type", "key"),
    "usage_charge_id": picker(
        "recurring_application_charges/{recurring_application_charge_id}/usage_charges",
        "description",
        "price",
    ),
    "collection_id": picker("custom_collections", "title", "handle"),
}
for key in ("refund", "transaction", "fulfillment"):
    PICKERS[key + "_id"] = picker(
        "orders/{order_id}/" + key + "s", "id", "created_at" if key == "refund" else "status"
    )
for key, label in {
    "location": "name",
    "theme": "name",
    "blog": "title",
    "page": "title",
    "price_rule": "title",
    "user": "last_name",
    "redirect": "path",
    "smart_collection": "title",
    "custom_collection": "title",
    "webhook": "topic",
    "draft_order": "name",
    "fulfillment_service": "name",
    "application_charge": "name",
    "recurring_application_charge": "name",
    "script_tag": "event",
    "collect": "product_id",
    "event": "verb",
}.items():
    PICKERS[key + "_id"] = picker(key + "s", label)


def needs_confirmation(r):
    if r["method"] == "GET" or r["operation"] == "refund_calculate":
        return False
    return (
        r["method"] == "DELETE"
        or r["group"]
        in {
            "request",
            "billing",
            "themes",
            "orders",
            "inventory",
            "fulfillment",
            "subscriptions",
            "content",
            "catalog",
            "events",
            "admin",
            "storefront",
        }
        or r["module"] == "gift_card"
    )


class Form:
    def __init__(self, group, routes):
        self.group = group
        self.routes = routes
        self.fields = {}
        self.lookups = {}
        resources = options(dict.fromkeys(r["resource"] for r in routes))
        for choice in resources:
            if choice["value"] in ("product", "variant", "inventory_item"):
                choice["aliases"] = ["SKU"]
            if choice["value"] == "order":
                choice["aliases"] = ["Order number"]
        actions = []
        for r in routes:
            choice = {"value": r["operation"], "label": r["label"], "parents": [r["resource"]]}
            if r.get("blocked"):
                choice.update(disabled=True, label=r["label"] + " (requires protected capture)")
            actions.append(choice)
        self.add("resource", "Resource", "select", required=True, searchable=True, options=resources)
        self.add(
            "operation",
            "Operation",
            "select",
            required=True,
            searchable=True,
            dependsOn="resource",
            options=actions,
        )

    def add(self, name, label, kind="string", *, ops=None, lookup=None, **kw):
        if ops is not None:
            if not ops:
                return
            kw["showIf"] = {"operation": ops}
        assert name not in self.fields, name
        self.fields[name] = field(name, label, kind, **kw)
        if lookup:
            self.lookups[name] = lookup

    def matching(self, predicate):
        return [r["operation"] for r in self.routes if not r.get("blocked") and predicate(r)]

    def split_picker_parent(self, key, required, optional):
        """Use a separate filter when the ID is only needed to browse child records."""
        helper = "picker_" + key
        for target, route in list(self.lookups.items()):
            token = "{" + key + "}"
            if token not in route["path"]:
                continue
            ops = self.fields[target]["showIf"]["operation"]
            filtered = [op for op in ops if op in optional]
            if not filtered:
                continue
            alternate = dict(route, path=route["path"].replace(token, "{" + helper + "}"))
            nested = [op for op in ops if op in required]
            if not nested:
                self.lookups[target] = alternate
                continue
            for grant, lookup, actions in (
                (target, route, nested),
                ("picker_" + target, alternate, filtered),
            ):
                self.lookups[grant] = dict(
                    lookup, target=target, connection="admin", when={"operation": actions}
                )

    def rest(self):
        active = [r for r in self.routes if not r["blocked"]]
        required, optional = defaultdict(list), defaultdict(list)
        pickers = PICKERS.copy()
        for r in active:
            if r["module"] == "metafield" and r["code"] == "L":
                pickers[r["resource"] + "_id"] = picker(r["path"][len(ADMIN) : -5], "key", "namespace")
        for r in active:
            op = r["operation"]
            ids = re.findall(r"{(\w+)}", r["path"])
            if op in (
                "inventory_level_connect",
                "inventory_level_adjust",
                "inventory_level_set",
                "inventory_level_disconnect",
            ):
                ids += ["location_id", "inventory_item_id"]
            if op == "fulfillment_order_move_location":
                ids.append("location_id")
            if r["code"] in ("A", "W", "R", "X"):
                ids.append("assetKey")
            for name in ids:
                required[name].append(op)
                if name in pickers:
                    for parent in re.findall(r"{(\w+)}", pickers[name]["path"]):
                        if parent not in ids:
                            optional[parent].append(op)
        ordered = dict.fromkeys(
            [
                "product_id",
                "order_id",
                "blog_id",
                "theme_id",
                "price_rule_id",
                "country_id",
                "recurring_application_charge_id",
                *[k for k in required if not k.endswith("_metafield_id")],
                *required,
            ]
        )
        for key in ordered:
            ops = required[key] or optional[key]
            if not ops:
                continue
            help_text = (
                "Choose a record or enter its ID." if key in pickers else "Enter the decimal Shopify ID."
            )
            if not required[key]:
                help_text = "Optional. Choose a product to browse its variants, or enter the inventory item ID directly."
            if key == "batch_id":
                help_text = "Use the job ID returned by Create batch. Shopify has no batch list."
            if key == "gift_card_id":
                help_text = "Use the record ID from Gift card → List. Never enter a redeemable code."
            if key == "storefront_access_token_id":
                help_text = "Enter the record ID from the installing app. Never paste the token."
            if key == "assetKey":
                help_text = "For example, assets/theme.css. The key stays in the query or body."
            if key == "collection_id":
                help_text = "Choose a custom collection or enter a smart collection ID."
            self.add(
                key,
                "Asset key" if key == "assetKey" else title(key[:-3]) + " ID",
                ops=ops,
                required=bool(required[key]),
                lookup=pickers.get(key),
                description=help_text,
                placeholder="{{ $json.id }}" if key != "assetKey" else "assets/theme.css",
            )
            if required[key] and optional[key]:
                self.add(
                    "picker_" + key,
                    title(key[:-3]) + " ID for lookup",
                    ops=optional[key],
                    lookup=pickers[key],
                    description="Optional. Choose a parent to browse its records, or enter the child ID directly.",
                )

        for key in ordered:
            if required[key] and optional[key]:
                self.split_picker_parent(key, required[key], optional[key])

        def exact(*names):
            return self.matching(lambda r: r["operation"] in names)

        self.add(
            "status",
            "Order status",
            "select",
            ops=exact("order_list", "order_count"),
            options=options(["open", "closed", "cancelled", "any"]),
            default="open",
        )
        self.add(
            "since",
            "Updated since",
            ops=exact("order_list", "product_list", "customer_list"),
            placeholder="2026-10-01T00:00:00Z",
            description="ISO 8601 date and time with a time zone.",
        )
        self.add(
            "orderCustomer",
            "Customer",
            ops=exact("order_list"),
            lookup=PICKERS["customer_id"],
            description="Optional. Choose a customer or enter their ID.",
        )
        self.add(
            "orderFinancial",
            "Payment status",
            "select",
            ops=exact("order_list", "order_count"),
            options=options(
                [
                    "authorized",
                    "pending",
                    "paid",
                    "partially_paid",
                    "refunded",
                    "voided",
                    "partially_refunded",
                    "unpaid",
                    "any",
                ]
            ),
        )
        self.add(
            "inventoryLocation",
            "Location",
            ops=exact("inventory_level_list"),
            lookup=PICKERS["location_id"],
            description="Choose a location or provide location_ids or inventory_item_ids below.",
        )
        self.add(
            "inventoryIds",
            "Inventory item IDs",
            ops=exact("inventory_item_list"),
            required=True,
            placeholder="123,456",
            description="Comma-separated inventory item IDs from product variants.",
        )
        self.add(
            "quantity",
            "Adjustment (+/−)",
            ops=exact("inventory_level_adjust"),
            required=True,
            description="Signed whole units added to available stock.",
            placeholder="-2",
        )
        self.add(
            "available",
            "Available quantity",
            ops=exact("inventory_level_set"),
            required=True,
            description="Replaces the available stock level in units.",
            placeholder="50",
        )
        self.add("discountCode", "Discount code", ops=exact("discount_code_look_up_code"), required=True)
        self.add("giftQuery", "Search query", ops=exact("gift_card_search"), required=True)
        self.add("paymentPending", "Payment pending", "boolean", ops=exact("draft_order_complete"))
        self.add(
            "productOrder",
            "Product IDs in order",
            ops=exact("smart_collection_reorder_products"),
            required=True,
            placeholder="123,456",
        )
        self.add(
            "codes",
            "Discount codes",
            "code",
            ops=exact("discount_code_create_batch"),
            required=True,
            placeholder='[{"code":"WELCOME"}]',
        )
        self.add(
            "assetMode",
            "Content format",
            "select",
            ops=exact("asset_create", "asset_update"),
            options=options(["text", "base64"]),
            default="text",
        )
        self.add(
            "assetContent",
            "Asset content",
            "text",
            ops=exact("asset_create", "asset_update"),
            required=True,
        )
        self.add(
            "title",
            "Title",
            ops=exact(
                *[
                    k + "_create"
                    for k in (
                        "product",
                        "custom_collection",
                        "smart_collection",
                        "blog",
                        "page",
                        "article",
                        "price_rule",
                    )
                ]
            ),
            required=True,
        )
        self.add(
            "productStatus",
            "Product status",
            "select",
            ops=exact("product_create"),
            options=options(["draft", "active", "archived"]),
            default="draft",
            description="Draft keeps the new product off sales channels.",
        )
        self.add(
            "tags",
            "Tags",
            ops=exact("product_create", "product_update", "customer_create", "customer_update"),
            placeholder="Summer, New",
            description="Comma-separated. Setting tags replaces the existing list.",
        )
        self.add(
            "email",
            "Customer email",
            ops=exact("customer_create", "customer_update", "draft_order_create", "order_create"),
            placeholder="buyer@example.org",
        )
        self.add(
            "sku",
            "SKU",
            ops=exact("variant_create", "variant_update", "standalone_variant_update"),
            description="Stock keeping unit.",
        )
        self.add(
            "price",
            "Price",
            ops=exact("variant_create", "variant_update", "standalone_variant_update"),
            placeholder="19.95",
            description="Decimal amount in the shop currency.",
        )
        self.add(
            "discount", "Code", ops=exact("discount_code_create", "discount_code_update"), required=True
        )
        self.add(
            "target",
            "Redirect target",
            ops=exact("redirect_create", "redirect_update"),
            placeholder="/collections/new",
        )
        self.add(
            "fromPath", "Redirect from", ops=exact("redirect_create"), required=True, placeholder="/old"
        )
        self.add(
            "content",
            "Content (HTML)",
            "text",
            ops=exact("page_create", "page_update", "article_create", "article_update"),
        )
        self.add(
            "newFulfillAt",
            "Fulfill at",
            ops=exact("fulfillment_order_reschedule"),
            required=True,
            placeholder="2027-01-15T12:00:00Z",
        )
        self.add(
            "holdReason",
            "Hold reason",
            "select",
            ops=exact("fulfillment_order_hold"),
            required=True,
            options=options(
                [
                    "awaiting_payment",
                    "high_risk_of_fraud",
                    "incorrect_address",
                    "inventory_out_of_stock",
                    "other",
                ]
            ),
        )
        self.add(
            "tracking",
            "Tracking details",
            "code",
            ops=exact("fulfillment_update_tracking"),
            required=True,
            placeholder='{"number":"123","company":"UPS"}',
        )
        self.add(
            "message",
            "Message",
            "text",
            ops=self.matching(
                lambda r: (
                    r["operation"].startswith(
                        (
                            "fulfillment_order_request_",
                            "fulfillment_order_accept_",
                            "fulfillment_order_reject_",
                        )
                    )
                    or r["operation"] == "fulfillment_order_close"
                )
            ),
        )
        self.add(
            "currency",
            "Currency",
            ops=exact("refund_calculate", "refund_create", "transaction_create"),
            placeholder="USD",
            description="Three-letter currency code. Use the order currency.",
        )
        self.add("amount", "Amount", ops=exact("transaction_create"), placeholder="19.95", required=True)
        self.add(
            "transactionKind",
            "Transaction type",
            "select",
            ops=exact("transaction_create"),
            required=True,
            options=options(["capture", "void"]),
            description="Capture funds or void a previous authorization.",
        )
        self.add(
            "parentTxn",
            "Parent transaction",
            ops=exact("transaction_create"),
            required=True,
            lookup=PICKERS["transaction_id"],
            description="Choose the original authorized transaction for this order.",
        )
        self.add(
            "chargeName",
            "Charge name",
            ops=exact("application_charge_create", "recurring_application_charge_create"),
            required=True,
        )
        self.add(
            "chargePrice",
            "Price (USD)",
            ops=exact(
                "application_charge_create", "recurring_application_charge_create", "usage_charge_create"
            ),
            required=True,
            placeholder="12.50",
        )
        self.add(
            "returnUrl",
            "Merchant return URL",
            ops=exact("application_charge_create", "recurring_application_charge_create"),
            required=True,
            placeholder="https://example.org/billing/return",
        )
        self.add(
            "cap",
            "New capped amount (USD)",
            ops=exact("recurring_application_charge_customize"),
            required=True,
        )
        create_meta = self.matching(lambda r: r["module"] == "metafield" and r["code"] == "C")
        self.add("namespace", "Namespace", ops=create_meta, required=True, placeholder="custom")
        self.add("metaKey", "Key", ops=create_meta, required=True, placeholder="material")
        self.add(
            "metaType",
            "Metafield type",
            ops=create_meta,
            required=True,
            placeholder="single_line_text_field",
        )
        self.add(
            "metaValue",
            "Value",
            "text",
            ops=self.matching(lambda r: r["module"] == "metafield" and r["code"] in ("C", "U")),
            required=True,
            description="Shopify stores metafield values as strings, including serialized JSON.",
        )
        self.add(
            "lineItems",
            "Line items",
            "code",
            ops=exact("draft_order_create", "order_create"),
            required=True,
            placeholder='[{"variant_id":123,"quantity":1}]',
        )
        self.add(
            "refundItems",
            "Refund line items",
            "code",
            ops=exact("refund_calculate", "refund_create"),
            placeholder='[{"line_item_id":123,"quantity":1,"restock_type":"no_restock"}]',
        )
        self.add(
            "topic",
            "Topic",
            "select",
            ops=exact("webhook_create"),
            required=True,
            searchable=True,
            options=options(TOPICS),
        )
        self.add(
            "address",
            "Delivery URL",
            ops=exact("webhook_create"),
            required=True,
            placeholder="https://example.org/shop-events",
        )
        self.add(
            "body",
            "Additional fields (JSON)",
            "code",
            ops=self.matching(
                lambda r: (
                    r["method"] in ("PUT", "POST")
                    and r["operation"]
                    not in {
                        "discount_code_create_batch",
                        "recurring_application_charge_customize",
                        "smart_collection_reorder_products",
                    }
                )
            ),
            description="Enter the inner object without its resource key. Do not repeat guided fields.",
            placeholder='{"note":"Reviewed"}',
        )
        self.add(
            "query",
            "Query parameters",
            "keyValue",
            templateKeyValues=True,
            description="Optional Shopify filters. Do not duplicate the fields above.",
        )
        pages = self.matching(
            lambda r: (
                r["code"] == "L"
                and r["module"]
                not in {
                    "access_scope",
                    "currency",
                    "policy",
                    "asset",
                    "fulfillment_order",
                    "fulfillment_service",
                }
                or r["operation"]
                in {"collection_list_products", "gift_card_search", "location_list_inventory_levels"}
            )
        )
        self.add("limit", "Records per page", "number", ops=pages, default=25, description="1–250")
        self.add(
            "maxPages",
            "Max pages",
            "number",
            ops=pages,
            default=1,
            description="1–10. Stops at the last page.",
        )

    def graph(self):
        exact = lambda *ops: self.matching(lambda r: r["operation"] in ops)
        custom = exact("query", "mutation")
        self.add(
            "document",
            "GraphQL document",
            "text",
            ops=custom,
            required=True,
            runtimeExpression=False,
            placeholder="query Shop { shop { name } }",
            description="Use variables for dynamic values. Select userErrors in mutations.",
        )
        self.add("variables", "Variables (JSON)", "code", ops=custom, placeholder='{"first":10}')
        self.add("operationName", "Operation name", ops=custom)
        for key in ("product", "order"):
            look = None
            help_text = "Enter a GraphQL global ID or a decimal ID."
            if self.group == "admin":
                look = picker(
                    key + "s",
                    "name" if key == "order" else "title",
                    value="admin_graphql_api_id",
                    **({"status": "any"} if key == "order" else {}),
                )
            elif self.group == "storefront":
                help_text = (
                    "Map {{ $json.id }} from Product → List, enter an ID or choose Get by handle."
                )
            self.add(
                key + "Id",
                title(key) + " ID",
                ops=exact(key + "_get"),
                required=True,
                lookup=look,
                description=help_text,
            )
        self.add(
            "productHandle",
            "Product handle",
            ops=exact("product_get_by_handle"),
            required=True,
            placeholder="coffee-cup",
            description="Use the part after /products/ in the product URL, or map {{ $json.handle }} from List.",
        )
        self.add(
            "first",
            "First records",
            "number",
            ops=self.matching(lambda r: r["operation"].endswith("_list")),
            default=25,
            description="1–250",
        )
        self.add(
            "after",
            "After cursor",
            ops=self.matching(lambda r: r["operation"].endswith("_list")),
            description="Copy pageInfo.endCursor from the full response.",
        )
        self.add(
            "filter",
            "Search",
            ops=exact("product_list", "order_list", "collection_list"),
            placeholder="title:shirt",
        )
        self.add("debug", "Request Shopify debug information", "boolean", ops=custom)

    def subscriptions(self):
        ops = ["subscription_create", "subscription_update"]
        self.add(
            "subscriptionId",
            "Subscription ID",
            ops=["subscription_update", "subscription_delete"],
            required=True,
            placeholder="gid://shopify/WebhookSubscription/123",
            lookup=PICKERS["webhook_id"],
            description="Choose a webhook by topic and ID. For subscriptions absent from REST, map {{ $json.id }} from List.",
        )
        self.add(
            "topic",
            "Topic",
            "select",
            ops=["subscription_create", "subscription_list"],
            searchable=True,
            options=options(TOPICS),
            description="Required when creating a subscription.",
        )
        self.add(
            "delivery",
            "Delivery",
            "select",
            ops=ops,
            options=options(["https", "eventbridge", "pubsub"]),
            default="https",
        )
        self.add(
            "uri",
            "HTTPS URL or EventBridge ARN",
            showIf={"operation": ops, "delivery": ["https", "eventbridge"]},
            required=True,
            placeholder="https://example.org/shop-events",
        )
        for name, label in [("project", "Google Cloud project ID"), ("pubTopic", "Pub/Sub topic ID")]:
            self.add(name, label, required=True, showIf={"operation": ops, "delivery": ["pubsub"]})
        self.add("includeFields", "Payload fields", ops=ops, placeholder="id,name,updated_at")
        self.add("metafieldNamespaces", "Metafield namespaces", ops=ops, placeholder="custom,inventory")
        self.add("webhookFilter", "Event filter", ops=ops, placeholder="financial_status:paid")

    def finish(self):
        if self.group in ("admin", "storefront", "subscriptions"):
            if self.group == "subscriptions":
                self.subscriptions()
            self.graph()
        elif self.group == "request":
            self.add(
                "path",
                "Relative REST path",
                required=True,
                placeholder="products/123.json",
                description="Only routes in the plugin inventory are allowed. Omit the API prefix.",
            )
            self.add("query", "Query parameters", "keyValue", templateKeyValues=True)
            self.add("body", "Full request body (JSON)", "code", ops=["post", "put"], required=True)
        else:
            self.rest()
        for r in self.routes:
            op = r["operation"]
            r["confirm"] = needs_confirmation(r) and not r.get("blocked")
            if r["confirm"]:
                consequence = {
                    "order_cancel": "Cancels this order and may refund payment or restock items.",
                    "refund_create": "Submits the refund to Shopify. Check the calculated amounts first.",
                    "transaction_create": "Captures funds or voids an authorization.",
                    "draft_order_send_invoice": "Sends an invoice to the customer.",
                    "draft_order_complete": "Converts this draft into an order.",
                    "inventory_level_adjust": "Applies the adjustment once per input item.",
                    "inventory_level_set": "Replaces the available quantity at this location.",
                    "storefront_access_token_delete": "Revokes access for clients using this token.",
                    "mutation": "Executes the selected GraphQL mutation for each input.",
                }.get(
                    op,
                    "Deletes the selected record."
                    if r["method"] == "DELETE"
                    else "Applies this change once for each input item.",
                )
                self.add(
                    "confirm_" + op,
                    "Confirm",
                    "select",
                    ops=[op],
                    required=True,
                    confirmationFor="operation",
                    description=consequence,
                    options=[{"value": op, "label": r["label"] + " · " + title(r["resource"])}],
                )
        self.add(
            "useRawData",
            "Raw data (full response)",
            "boolean",
            description="Keep status, safe headers and the full response body together.",
        )
        schema = {"fields": list(self.fields.values())}
        requires = ["expressions", "http", "batch", "dependent-choices"]
        if "maxPages" in self.fields:
            schema["pagedReads"] = True
            requires.append("paged-reads")
        if self.lookups:
            schema["lookups"] = self.lookups
            requires += ["choices:" + key for key in self.lookups]
        assert len(self.lookups) <= 16 and len(compact(schema).encode()) <= 32768, self.group
        return schema, requires


def nodes():
    groups = defaultdict(list)
    for group in ("admin", "storefront", "subscriptions"):
        resources = (
            {"subscription": ["list", "create", "update", "delete"]}
            if group == "subscriptions"
            else {
                "shop": ["get"],
                "product": ["list", "get", "get_by_handle"]
                if group == "storefront"
                else ["list", "get"],
                **({"order": ["list", "get"]} if group == "admin" else {"collection": ["list"]}),
                "graphql": ["query", "mutation"],
            }
        )
        for resource, verbs in resources.items():
            for v in verbs:
                op = v if resource == "graphql" else resource + "_" + v
                groups[group].append(
                    {
                        "resource": resource,
                        "operation": op,
                        "label": title(v),
                        "group": group,
                        "module": resource,
                        "method": "POST" if v in ("create", "update", "delete", "mutation") else "GET",
                        "path": (STOREFRONT if group == "storefront" else ADMIN) + "graphql.json",
                    }
                )
    for r in ROUTES:
        groups[r["group"]].append(r)
    for method in ("GET", "POST", "PUT", "DELETE"):
        groups["request"].append(
            {
                "resource": "rest",
                "operation": method.lower(),
                "method": method,
                "module": "rest",
                "label": method,
                "group": "request",
                "path": "",
            }
        )
    for group, routes in groups.items():
        assert len({r["operation"] for r in routes}) == len(routes)
        form, requires = Form(group, routes).finish()
        name = TITLES.get(group, title(group))
        description = DESCRIPTIONS.get(
            group, f"Manage {name.lower()} through Shopify's legacy REST Admin API."
        )
        yield {
            "kind": "shopify." + group,
            "name": "Shopify " + name,
            "description": description,
            "form": form,
            "requires": requires,
            "routes": routes,
        }


def manifest(all_nodes):
    version = re.search(r'^version = "(.+)"', (ROOT / "Cargo.toml").read_text(), re.MULTILINE)[1]
    kinds = [n["kind"] for n in all_nodes]
    lines = [
        "# Generated by tools/generate.py",
        'id = "shopify"',
        f'version = "{version}"',
        f"kinds = {json.dumps(kinds)}",
        "hosts = []",
        "hosts_from_credentials = true",
        'protocol = "0.3.0"',
        'icon = "plugin:shopify"',
        "",
        "[icons]",
        'shopify = "icons/shopify.svg"',
        "",
    ]
    for n in all_nodes:
        lines += [
            f'[execution."{n["kind"]}"]',
            "automatic_retry = false",
            f"requires = {json.dumps(n['requires'])}",
            "",
        ]
    for key, label, header in [
        ("admin", "Admin", "X-Shopify-Access-Token"),
        ("storefront", "Storefront", "X-Shopify-Storefront-Access-Token"),
    ]:
        bound = [k for k in kinds if (k == "shopify.storefront") == (key == "storefront")]
        token = "Admin API access token" if key == "admin" else "Public Storefront access token"
        lines += [
            "[[credential_types]]",
            f'id = "{key}"',
            f'label = "Shopify {label}"',
            "expose = true",
            'service_url = { label = "API base URL", path = true, placeholder = "https://example-shop.myshopify.com", description = "Use the HTTPS shop root without /admin, /api or a version." }',
            'fields = [{ name = "token", label = "' + token + '", secret = true }]',
            'auth = { kind = "header", name = "' + header + '", value = "token" }',
        ]
        if key == "admin":
            lines.append('test_path = "/admin/oauth/access_scopes.json"')
        lines += [
            "",
            "[[credential_bindings]]",
            f'type = "{key}"',
            f"kinds = {json.dumps(bound)}",
            "required = true",
            "",
        ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    all_nodes = list(nodes())
    if args.out:
        lines = [
            f'const ADMIN_ROOT: &str = "{ADMIN}";',
            f'const API_VERSION: &str = "{VERSION}";',
            "static NODES: &[Node] = &[",
        ]
        for n in all_nodes:
            data = [f"{k}: {compact(n[k])}" for k in ("kind", "name", "description")]
            for key in ("form", "routes"):
                filename = n["kind"] + "." + key + ".json"
                (args.out / filename).write_text(compact(n[key]))
                data.append(f'{key}: include_str!("{filename}")')
            lines.append("Node { " + ", ".join(data) + " },")
        (args.out / "nodes.rs").write_text("\n".join(lines + ["];"]))
        return
    report = [
        "# Shopify REST operation mapping",
        "",
        (
            "Generated from [the inventory](ENDPOINTS.md). "
            "Scopes are starting points; Shopify can require additional approval. "
            "Blocked rows cannot send a request. All other rows require live verification."
        ),
        "",
        "| Kind | Resource | Operation | Request | Scope | Status |",
        "|---|---|---|---|---|---|",
    ]
    for r in ROUTES:
        state = (
            "Blocked: sensitive response"
            if r["blocked"]
            else "Confirmation"
            if r["confirm"]
            else "Enabled"
        )
        report.append(
            f"| {r['group']} | {r['resource']} | `{r['operation']}` | `{r['method']} {r['path']}` | {scope(r)} | {state} |"
        )
    report += [
        "",
        "## Editor lookups",
        "",
        (
            "All pickers use the saved Admin connection and an individual `choices:<key>` permission. "
            "The key is the field name unless a separate grant is shown. "
            "Manual values and expressions work without picker access. "
            "The customer search endpoint is used only for the picker."
        ),
        "",
        "| Kind | Field | GET path | Record list → value | Scope hint |",
        "|---|---|---|---|---|",
    ]
    sources = {r["path"]: scope(r) for r in ROUTES if r["code"] == "L" and not r["blocked"]}
    sources[ADMIN + "customers/search.json"] = "read_customers"
    for node in all_nodes:
        for grant, lookup in node["form"].get("lookups", {}).items():
            path = lookup["path"]
            field_name = lookup.get("target", grant)
            grant_note = f" (grant `{grant}`)" if grant != field_name else ""
            source = path.replace("{picker_", "{")
            report.append(
                f"| {node['kind']} | `{field_name}`{grant_note} | `{path}` | `{lookup['items']}` → `{lookup['value']}` | {sources[source]} |"
            )
    for name, text in [
        ("manifest.toml", manifest(all_nodes)),
        ("OPERATIONS.md", "\n".join(report) + "\n"),
    ]:
        if args.check:
            if (ROOT / name).read_text() != text:
                raise SystemExit(f"Regenerate {name} with python3 -B tools/generate.py")
        else:
            (ROOT / name).write_text(text)
    for n in all_nodes:
        print(
            n["kind"],
            len(n["routes"]),
            "actions,",
            len(n["form"].get("lookups", {})),
            "lookups,",
            len(compact(n["form"]).encode()),
            "bytes",
        )


if __name__ == "__main__":
    main()
