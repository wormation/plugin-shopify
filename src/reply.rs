use crate::{
    OUTPUT_LIMIT, Result, Route, Settings,
    host::{HttpRequest, HttpResponse},
    rest,
};
use serde_json::{Value, json};
use std::collections::BTreeSet;
use url::Url;

fn header<'a>(response: &'a HttpResponse, name: &str) -> Option<&'a str> {
    response
        .headers
        .iter()
        .find(|(k, _)| k.eq_ignore_ascii_case(name))
        .map(|(_, v)| v.as_str())
}

pub fn fetch(request: &HttpRequest) -> Result<HttpResponse> {
    use crate::host::{self, LogLevel};
    let response = host::http_fetch(request)?;
    if header(&response, "x-shopify-api-version")
        .is_some_and(|version| version != crate::API_VERSION)
    {
        host::log(
            LogLevel::Warn,
            "Shopify served a different API version. Review the plugin version before continuing.",
        );
    }
    if header(&response, "x-shopify-api-deprecated-reason").is_some() {
        host::log(
            LogLevel::Warn,
            "Shopify marked this call deprecated. Check its GraphQL replacement.",
        );
    }
    Ok(response)
}

fn metadata(res: &HttpResponse) -> Value {
    let mut headers = json!({});
    for (name, value) in &res.headers {
        let name = name.to_ascii_lowercase();
        if matches!(
            name.as_str(),
            "x-request-id"
                | "x-shopify-api-version"
                | "x-shopify-shop-api-call-limit"
                | "retry-after"
                | "content-type"
                | "x-shopify-api-deprecated-reason"
        ) {
            headers[name] = value.clone().into();
        }
    }
    json!({"status":res.status, "headers":headers})
}

fn http_error(res: &HttpResponse) -> String {
    let hint = match res.status {
        300..=399 => "Redirect refused. Check the shop root or use a direct resource ID.",
        401 => "Check the selected shop and rotate expired tokens.",
        403 => "Check app scopes, store plan and protected customer data access.",
        404 | 410 => "Check the parent and record IDs, version and legacy REST availability.",
        422 => "Check the fields and current resource state.",
        429 => "Shopify rate limit reached. Reduce the batch size.",
        500..=599 => "Shopify service error. Reconcile any write before retrying.",
        _ => "Check the operation, filters and request fields.",
    };
    let mut message = format!("Shopify HTTP {}. {hint}", res.status);
    for key in ["x-request-id", "retry-after"] {
        if let Some(value) = header(res, key)
            && value.len() <= 100
            && value
                .bytes()
                .all(|c| c.is_ascii_alphanumeric() || c == b'-')
        {
            message.push_str(&format!(" {key}: {value}"));
        }
    }
    message
}

fn sanitize(value: &mut Value) {
    match value {
        Value::Object(map) => {
            map.retain(|key, _| !rest::sensitive(key));
            for v in map.values_mut() {
                sanitize(v);
            }
        }
        Value::Array(rows) => {
            for v in rows {
                sanitize(v);
            }
        }
        _ => {}
    }
}

fn user_error(v: &Value) -> Option<String> {
    match v {
        Value::Object(obj) => {
            if let Some(err) = v["userErrors"].as_array().and_then(|a| a.first()) {
                let path = err["field"]
                    .as_array()
                    .into_iter()
                    .flatten()
                    .filter_map(Value::as_str)
                    .filter(|s| {
                        s.len() <= 64 && s.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
                    })
                    .take(8)
                    .collect::<Vec<_>>()
                    .join(".");
                return Some(if path.is_empty() {
                    "Shopify rejected the mutation".into()
                } else {
                    format!("Shopify rejected the mutation. Check {path}")
                });
            }
            obj.values().find_map(user_error)
        }
        Value::Array(rows) => rows.iter().find_map(user_error),
        _ => None,
    }
}

fn graph_result(r: &Route, body: &Value) -> Result<Value> {
    if let Some(errors) = body
        .get("errors")
        .filter(|e| !e.is_null() && !e.as_array().is_some_and(Vec::is_empty))
    {
        let reason = match errors[0]["extensions"]["code"].as_str() {
            Some("THROTTLED") => "GraphQL throttled. Reduce query cost or batch size.",
            Some("ACCESS_DENIED") => "GraphQL access denied. Check app scopes.",
            _ => "Shopify reported GraphQL errors. Check the document and variables.",
        };
        return Err(reason.into());
    }
    let data = &body["data"];
    if !data.is_object() {
        return Err("Missing Shopify GraphQL data".into());
    }
    if let Some(error) = user_error(data) {
        return Err(error);
    }
    let key = match r.operation.as_str() {
        "query" | "mutation" => return Ok(data.clone()),
        "subscription_create" => "webhookSubscriptionCreate",
        "subscription_update" => "webhookSubscriptionUpdate",
        "subscription_delete" => "webhookSubscriptionDelete",
        "subscription_list" => "webhookSubscriptions",
        "product_list" => "products",
        "order_list" => "orders",
        "collection_list" => "collections",
        _ => &r.resource,
    };
    let result = if r.operation.ends_with("_list") {
        &data[key]["nodes"]
    } else if matches!(
        key,
        "webhookSubscriptionCreate" | "webhookSubscriptionUpdate"
    ) {
        &data[key]["webhookSubscription"]
    } else {
        &data[key]
    };
    if result.is_null() {
        return Err(format!(
            "Shopify returned no {key}. Check the ID and access."
        ));
    }
    Ok(result.clone())
}

fn rest_key(r: &Route) -> String {
    match r.operation.as_str() {
        "draft_order_send_invoice" => "draft_order_invoice".into(),
        "collection_list_products" => "products".into(),
        "discount_code_create_batch" | "discount_code_get_batch_status" => {
            "discount_code_creation".into()
        }
        "discount_code_list_batch_codes" => "discount_codes".into(),
        "location_list_inventory_levels" => "inventory_levels".into(),
        "gift_card_search" => "gift_cards".into(),
        _ if r.code == "L" => r
            .path
            .trim_end_matches(".json")
            .rsplit('/')
            .next()
            .unwrap()
            .into(),
        _ => rest::singular(&r.module).into(),
    }
}

// Shopify returns the matching record's location. Extract IDs only; never follow the URL.
fn discount_match(original: &str, response: &HttpResponse) -> Result<Value> {
    let invalid = "Invalid discount lookup location";
    let url = Url::parse(original).map_err(|_| invalid)?;
    let dest = url
        .join(header(response, "location").ok_or(invalid)?)
        .map_err(|_| invalid)?;
    let root = url
        .path()
        .strip_suffix("discount_codes/lookup.json")
        .ok_or(invalid)?;
    if url.origin() != dest.origin()
        || !dest.username().is_empty()
        || dest.password().is_some()
        || dest.query().is_some()
        || dest.fragment().is_some()
    {
        return Err(invalid.into());
    }
    let path = dest
        .path()
        .strip_prefix(root)
        .and_then(|s| s.strip_suffix(".json"))
        .ok_or(invalid)?;
    let parts: Vec<_> = path.split('/').collect();
    let ["price_rules", rule, "discount_codes", code] = parts.as_slice() else {
        return Err(invalid.into());
    };
    let rule = rest::id(&json!(rule), "Price rule")?;
    let code = rest::id(&json!(code), "Discount code")?;
    Ok(json!({"price_rule_id":rule.to_string(),"id":code.to_string()}))
}

fn map_items(data: Value) -> Vec<Value> {
    let rows = match data {
        Value::Null => return vec![json!({})],
        Value::Array(rows) => rows,
        obj => vec![obj],
    };
    rows.into_iter()
        .map(|v| if v.is_object() { v } else { json!({"value":v}) })
        .collect()
}

fn next_page(
    original: &str,
    response: &HttpResponse,
    seen: &mut BTreeSet<String>,
) -> Result<Option<String>> {
    let mut next = None;
    for (_, link) in response
        .headers
        .iter()
        .filter(|(k, _)| k.eq_ignore_ascii_case("link"))
    {
        for part in link.split(',') {
            let mut fields = part.split(';');
            let target = fields.next().unwrap().trim();
            if !fields.any(|f| matches!(f.trim(), "rel=\"next\"" | "rel=next")) {
                continue;
            }
            let invalid = "Invalid or repeated Shopify pagination link";
            let candidate = target
                .strip_prefix('<')
                .and_then(|s| s.strip_suffix('>'))
                .and_then(|s| Url::parse(s).ok())
                .ok_or(invalid)?;
            let mut url = Url::parse(original).map_err(|_| invalid)?;
            if next.is_some()
                || candidate.origin() != url.origin()
                || candidate.path() != url.path()
                || !candidate.username().is_empty()
                || candidate.password().is_some()
                || candidate.fragment().is_some()
            {
                return Err(invalid.into());
            }
            let mut pairs = candidate.query_pairs().filter(|(k, _)| k == "page_info");
            let (_, cursor) = pairs.next().ok_or(invalid)?;
            if cursor.is_empty()
                || cursor.len() > 4096
                || pairs.next().is_some()
                || !seen.insert(cursor.to_string())
            {
                return Err(invalid.into());
            }
            let keep: Vec<_> = url
                .query_pairs()
                .into_owned()
                .filter(|(k, _)| matches!(k.as_str(), "limit" | "fields"))
                .collect();
            url.set_query(None);
            url.query_pairs_mut()
                .extend_pairs(keep)
                .append_pair("page_info", &cursor);
            next = Some(url.into());
        }
    }
    Ok(next)
}

pub fn send(
    settings: &Settings,
    mut request: HttpRequest,
    mut fetch: impl FnMut(&HttpRequest) -> Result<HttpResponse>,
) -> Result<Vec<Value>> {
    let r = &settings.route;
    let graph = r.path.ends_with("/graphql.json");
    let original = request.url.clone();
    let mut seen = BTreeSet::new();
    let mut combined = Value::Null;
    let mut envelope = Value::Null;
    let mut total = 0;
    let key = rest_key(r);
    for page in 0..settings.pages {
        let response = fetch(&request).map_err(|_| {
            if r.method == "GET" {
                "Shopify request failed. Check the connection, grants and 2 MiB response limit."
            } else {
                "Shopify write outcome unknown. Check the shop before retrying."
            }
        })?;
        if response.status == 303 && r.operation == "discount_code_look_up_code" {
            let ids = discount_match(&original, &response)?;
            if settings.raw {
                let mut raw = metadata(&response);
                raw["body"] = Value::Null;
                raw["match"] = ids;
                return Ok(vec![raw]);
            }
            return Ok(vec![ids]);
        }
        if !(200..300).contains(&response.status) {
            return Err(http_error(&response));
        }
        total += response.body.len();
        if total > OUTPUT_LIMIT {
            return Err("Combined Shopify reply exceeds 16 MiB. Reduce Max pages.".into());
        }
        let mut body: Value = if response.body.is_empty() {
            Value::Null
        } else {
            serde_json::from_slice(&response.body).map_err(|_| if r.method == "GET" || r.operation=="refund_calculate" {
                "Shopify returned invalid JSON"
            } else {
                "Shopify returned invalid JSON. Write outcome unknown. Check the shop before retrying."
            })?
        };
        sanitize(&mut body);
        if page == 0 {
            envelope = metadata(&response);
        }
        if graph {
            let result = graph_result(r, &body)?;
            if !settings.raw {
                return Ok(map_items(result));
            }
            combined = body;
            break;
        }
        if page == 0 {
            combined = body;
        } else {
            let list = combined[&key]
                .as_array_mut()
                .ok_or("Missing first page list")?;
            list.append(body[&key].as_array_mut().ok_or("Missing next page list")?);
        }
        if page + 1 == settings.pages {
            break;
        }
        let Some(next) = next_page(&original, &response, &mut seen)? else {
            break;
        };
        request.url = next;
    }
    if settings.raw {
        envelope["body"] = combined;
        return Ok(vec![envelope]);
    }
    if r.group != "request"
        && combined
            .as_object()
            .is_some_and(|o| o.len() == 1 && o.contains_key(&key))
    {
        combined = combined[&key].take();
    }
    Ok(map_items(combined))
}
