use super::*;
use std::collections::BTreeSet;

const SHOP: &str = "https://demo.myshopify.com/proxy";

fn config(resource: &str, operation: &str) -> Value {
    json!({"resource":resource,"operation":operation,"credential":{"url":SHOP,"type":"admin"}})
}

fn settings(kind: &str, value: &Value) -> Result<Settings> {
    let node = NODES.iter().find(|n| n.kind == kind).unwrap();
    Settings::new(node, value, 1)
}

fn request(kind: &str, value: &Value) -> Result<host::HttpRequest> {
    let s = settings(kind, value)?;
    s.request(&s.render(value, |name| Ok(value[name].clone()))?)
}

fn body(req: &host::HttpRequest) -> Value {
    serde_json::from_slice(req.body.as_ref().unwrap()).unwrap()
}

#[test]
fn all_schemas_routes_and_lookups_are_consistent() {
    let mut keys = BTreeSet::new();
    let mut lookups = 0;
    let mut blocked = 0;
    for node in NODES {
        let schema = wormation_plugin_sdk::forms::schema(node.schema())
            .unwrap_or_else(|e| panic!("{}: {e}", node.kind));
        assert_eq!(schema["fields"][0]["name"], "resource");
        assert_eq!(schema["fields"][1]["dependsOn"], "resource");
        let choices = schema["fields"][1]["options"].as_array().unwrap();
        assert_eq!(choices.len(), node.routes().len());
        for r in node.routes() {
            assert!(
                choices
                    .iter()
                    .any(|o| o["value"] == r.operation && o["parents"][0] == r.resource)
            );
            if !r.path.is_empty() && !r.path.ends_with("/graphql.json") {
                keys.insert((r.method.clone(), r.path.clone()));
                if !r.blocked {
                    for part in r.path.split('{').skip(1) {
                        let name = part.split_once('}').unwrap().0;
                        assert!(
                            schema["fields"].as_array().unwrap().iter().any(|f| {
                                f["name"] == name
                                    && f["required"] == true
                                    && f["showIf"]["operation"]
                                        .as_array()
                                        .unwrap()
                                        .contains(&json!(r.operation))
                            }),
                            "{} requires {name}",
                            r.operation
                        );
                    }
                }
            }
            if r.blocked {
                blocked += 1;
                assert!(Settings::new(node, &config(&r.resource, &r.operation), 1).is_err());
            }
            if r.confirm {
                assert!(
                    Settings::new(node, &config(&r.resource, &r.operation), 1)
                        .err()
                        .unwrap()
                        .starts_with("Confirm")
                );
            }
        }
        if let Some(routes) = schema["lookups"].as_object() {
            for (name, lookup) in routes {
                lookups += 1;
                let path = lookup["path"].as_str().unwrap();
                let target = lookup["target"].as_str().unwrap_or(name);
                assert!(path.starts_with(ADMIN_ROOT) && path.ends_with(".json"));
                assert!(
                    schema["fields"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .any(|f| f["name"] == target && f["expression"] == true)
                );
                assert_eq!(lookup["query"]["limit"]["value"], "25");
                assert!(!path.contains("access_tokens"));
            }
        }
    }
    assert_eq!(keys.len(), 282);
    assert_eq!(blocked, 3);
    assert_eq!(lookups, 71);
}

#[test]
fn picker_routes_have_visible_parents_for_each_operation() {
    for node in NODES {
        let schema = node.schema();
        let Some(routes) = schema["lookups"].as_object() else {
            continue;
        };
        let fields = schema["fields"].as_array().unwrap();
        for r in node.routes().into_iter().filter(|r| !r.blocked) {
            let visible = |key: &str| {
                fields.iter().any(|f| {
                    f["name"] == key
                        && f["showIf"]["operation"]
                            .as_array()
                            .is_some_and(|ops| ops.contains(&json!(r.operation)))
                })
            };
            let mut active = BTreeSet::new();
            for (key, route) in routes {
                let target = route["target"].as_str().unwrap_or(key);
                if !visible(target)
                    || route["when"]["operation"]
                        .as_array()
                        .is_some_and(|ops| !ops.contains(&json!(r.operation)))
                {
                    continue;
                }
                assert!(active.insert(target));
                for part in route["path"].as_str().unwrap().split('{').skip(1) {
                    assert!(
                        visible(part.split_once('}').unwrap().0),
                        "{}: {key}",
                        r.operation
                    );
                }
            }
            for (key, route) in routes {
                let target = route["target"].as_str().unwrap_or(key);
                assert!(
                    !visible(target) || active.contains(target),
                    "{}: {key}",
                    r.operation
                );
            }
        }
    }
}

#[test]
fn rejects_invalid_configuration_before_http() {
    let mut c = config("order", "order_list");
    let n = NODES.iter().find(|n| n.kind == "shopify.orders").unwrap();
    c["maxPages"] = json!(10);
    assert!(Settings::new(n, &c, 103).is_err());
    assert!(Settings::new(n, &c, 102).is_ok());
    for (k, v) in [
        ("maxPages", json!(11)),
        ("limit", json!(0)),
        ("useRawData", json!("false")),
        ("resource", json!("customer")),
        ("credential", Value::Null),
        ("status", json!("invalid")),
    ] {
        let mut bad = c.clone();
        bad[k] = v;
        assert!(request(n.kind, &bad).is_err(), "{k}");
    }
    for root in [
        "http://shop.test",
        "https://a@shop.test",
        "https://shop.test/admin/api/2026-10",
        "https://shop.test/?key=x",
        "https://shop.test/#page",
        "https://shop.test/%2e%2e",
    ] {
        assert!(base_url(&json!({"url":root}), false).is_err());
    }
    assert!(base_url(&json!({"url":SHOP,"origin":"https://other.example"}), false).is_err());
    assert!(base_url(&json!({"url":SHOP,"type":"admin"}), true).is_err());
}

#[test]
fn ignores_hidden_fields_and_requires_numeric_ids() {
    let mut c = config("order", "order_get");
    c["order_id"] = json!("9007199254740993");
    c["body"] = json!("broken");
    c["limit"] = json!(-10);
    c["status"] = json!("any");
    let req = request("shopify.orders", &c).unwrap();
    assert_eq!(
        req.url,
        format!("{SHOP}/admin/api/2026-10/orders/9007199254740993.json")
    );
    assert!(req.body.is_none());
    for value in [
        "../other",
        "0",
        "12?other=1",
        "-1",
        "1.1",
        "18446744073709551616",
    ] {
        c["order_id"] = json!(value);
        assert!(request("shopify.orders", &c).is_err());
    }
}

#[test]
fn custom_rest_cannot_escape_or_issue_tokens() {
    let mut c = config("rest", "post");
    c["confirm_post"] = json!("post");
    c["body"] = json!({"product":{"title":"Cup"}});
    for path in [
        "https://other.test/products",
        "/products",
        "../products",
        "products/../products",
        "products%2f1",
        "products?next=1",
        "storefront_access_tokens.json",
        "gift_cards",
        "graphql.json",
    ] {
        c["path"] = json!(path);
        assert!(request("shopify.request", &c).is_err(), "{path}");
    }
    c["path"] = json!("products.json");
    assert_eq!(body(&request("shopify.request", &c).unwrap()), c["body"]);
    c["body"] = json!({"products":[{"password":"fixture"}]});
    assert!(request("shopify.request", &c).is_err());
}

#[test]
fn custom_graphql_checks_actual_operation_and_nested_fields() {
    let mut c = config("graphql", "query");
    for text in [
        "mutation Test { productDelete { userErrors { message } } }",
        "{ shop { hidden: storefrontAccessTokens { nodes { id } } } }",
        "{ order { transactions { gatewayData: receiptJson } } }",
        "{ order { transactions { paymentDetails { __typename } } } }",
        "query { shop { ...Read } } fragment Read on Shop { t: storefrontAccessTokens { nodes { id } } }",
        "query A { shop { name } } query B { shop { name } }",
        "malformed",
    ] {
        c["document"] = json!(text);
        assert!(request("shopify.admin", &c).is_err(), "{text}");
    }
    c["document"] =
        json!("query A { shop { ...ShopName } } fragment ShopName on Shop { title: name }");
    c["operationName"] = json!("A");
    assert_eq!(
        body(&request("shopify.admin", &c).unwrap())["operationName"],
        "A"
    );
    c["variables"] = json!({"input":[{"accessToken":"fixture"}]});
    assert!(request("shopify.admin", &c).is_err());
    let mut m = config("graphql", "mutation");
    m["confirm_mutation"] = json!("mutation");
    for text in [
        "mutation { customerCreate(input:{password:\"redacted\"}) { userErrors { message } } }",
        "mutation M($input: Input = {nested: [{token:\"redacted\"}]}) { update(input:$input) { userErrors { message } } }",
        "mutation { token: productDelete { userErrors { message } } }",
    ] {
        m["document"] = json!(text);
        assert!(request("shopify.admin", &m).is_err());
    }
    m["document"] = json!("mutation { giftCardCreate { userErrors { message } } }");
    assert!(request("shopify.admin", &m).is_err());
    m["document"] = json!("mutation { productDelete { deletedProductId } }");
    assert!(request("shopify.admin", &m).is_err());
}

#[test]
fn subscription_destinations_and_guided_graphql_parse() {
    for node in NODES.iter().take(3) {
        for r in node.routes().iter().filter(|r| r.resource != "graphql") {
            for (delivery, uri, expected) in [
                ("pubsub", "", "pubsub://project:events"),
                (
                    "https",
                    "https://example.org/hook",
                    "https://example.org/hook",
                ),
                (
                    "eventbridge",
                    "arn:aws:events:us-east-1::event-source/shopify/x",
                    "arn:aws:events:us-east-1::event-source/shopify/x",
                ),
            ] {
                let mut c = config(&r.resource, &r.operation);
                c["credential"]["type"] = json!(if r.group == "storefront" {
                    "storefront"
                } else {
                    "admin"
                });
                c[format!("confirm_{}", r.operation)] = json!(r.operation);
                c["productHandle"] = json!("coffee-cup");
                for key in ["subscriptionId", "productId", "orderId"] {
                    c[key] = json!("14");
                }
                c["delivery"] = json!(delivery);
                c["topic"] = json!("orders/create");
                c["project"] = json!("project");
                c["pubTopic"] = json!("events");
                c["uri"] = json!(uri);
                let req = request(node.kind, &c).unwrap();
                let data = body(&req);
                graphql_parser::parse_query::<String>(data["query"].as_str().unwrap()).unwrap();
                if r.operation == "subscription_create" {
                    assert_eq!(data["variables"]["input"]["uri"], expected);
                    assert_eq!(data["variables"]["topic"], "ORDERS_CREATE");
                }
                if r.operation == "product_get" {
                    assert_eq!(data["variables"]["id"], "gid://shopify/Product/14");
                }
                if r.operation == "product_get_by_handle" {
                    assert_eq!(data["variables"], json!({"handle":"coffee-cup"}));
                }
                if matches!(
                    r.operation.as_str(),
                    "subscription_update" | "subscription_delete"
                ) {
                    assert_eq!(
                        data["variables"]["id"],
                        "gid://shopify/WebhookSubscription/14"
                    );
                }
            }
        }
    }
}

#[test]
fn pagination_checks_origin_path_and_loops() {
    let mut c = config("order", "order_list");
    c["maxPages"] = json!(3);
    let s = settings("shopify.orders", &c).unwrap();
    let req = request("shopify.orders", &c).unwrap();
    for (link, expected_calls) in [
        ("https://other.test/admin/orders.json", 1),
        (
            "https://demo.myshopify.com/proxy/admin/api/2026-10/products.json",
            1,
        ),
        (
            "https://demo.myshopify.com/proxy/admin/api/2026-10/orders.json",
            2,
        ),
    ] {
        let mut calls = 0;
        let result = reply::send(&s, req.clone(), |_| {
            calls += 1;
            Ok(host::HttpResponse {
                status: 200,
                headers: vec![("link".into(), format!("<{link}?page_info=a>; rel=\"next\""))],
                body: br#"{"orders":[]}"#.to_vec(),
            })
        });
        assert!(result.is_err());
        assert_eq!(calls, expected_calls);
    }
}

#[test]
fn validates_query_and_guided_payload_conflicts() {
    let mut c = config("inventory_level", "inventory_level_adjust");
    c["confirm_inventory_level_adjust"] = json!("inventory_level_adjust");
    c["quantity"] = json!("-2");
    c["inventory_item_id"] = json!("12");
    c["location_id"] = json!(7);
    assert_eq!(
        body(&request("shopify.inventory", &c).unwrap()),
        json!({"available_adjustment":-2,"inventory_item_id":12,"location_id":7})
    );
    c["body"] = json!({"available_adjustment":1});
    assert!(request("shopify.inventory", &c).is_err());
    let mut c = config("order", "order_list");
    c["query"] = json!([{"name":"limit","value":"500"}]);
    assert!(request("shopify.orders", &c).is_err());
}
