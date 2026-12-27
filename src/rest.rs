use crate::{ADMIN_ROOT, NODES, Result, Route};
use serde_json::{Value, json};
use std::collections::BTreeMap;
use url::Url;

pub fn id(value: &Value, name: &str) -> Result<u64> {
    value
        .as_str()
        .filter(|s| s.bytes().all(|b| b.is_ascii_digit()))
        .and_then(|s| s.parse().ok())
        .or_else(|| value.as_u64())
        .filter(|id| *id > 0)
        .ok_or_else(|| format!("Enter a positive decimal ID for {name}"))
}

pub fn singular(module: &str) -> &str {
    match module {
        "product_image" => "image",
        _ => module,
    }
}

// Compare the entire path with a reviewed template. Dynamic segments are decimal IDs.
fn matches_path(template: &str, path: &str) -> bool {
    let mut actual = path.split('/');
    for part in template.split('/') {
        let Some(segment) = actual.next() else {
            return false;
        };
        if part.starts_with('{') {
            let Some(number) =
                segment.strip_suffix(if part.ends_with(".json") { ".json" } else { "" })
            else {
                return false;
            };
            if !number.bytes().all(|c| c.is_ascii_digit())
                || number.parse::<u64>().unwrap_or(0) == 0
            {
                return false;
            }
        } else if part != segment {
            return false;
        }
    }
    actual.next().is_none()
}

fn advanced_path(method: &str, path: &str) -> Result<String> {
    let relative = path.strip_suffix(".json").unwrap_or(path);
    let path = if relative == "oauth/access_scopes" {
        "/admin/oauth/access_scopes.json".to_string()
    } else {
        format!("{ADMIN_ROOT}{relative}.json")
    };
    if path.len() > 512
        || !NODES.iter().flat_map(|node| node.routes()).any(|r| {
            !r.blocked
                && !matches!(
                    r.group.as_str(),
                    "admin" | "storefront" | "subscriptions" | "request"
                )
                && r.method == method
                && matches_path(&r.path, &path)
        })
    {
        return Err(
            "Use an enabled relative REST path from OPERATIONS.md with the matching HTTP method"
                .into(),
        );
    }
    Ok(path)
}

fn inner_key(r: &Route) -> &str {
    match r.operation.as_str() {
        "draft_order_send_invoice" => "draft_order_invoice",
        "fulfillment_order_hold" => "fulfillment_hold",
        op if op.ends_with("_cancellation") => "cancellation_request",
        op if op.ends_with("_fulfillment") => "fulfillment_request",
        _ => singular(&r.module),
    }
}

pub fn sensitive(key: &str) -> bool {
    let k = key.replace(['_', '-'], "").to_ascii_lowercase();
    k.contains("token")
        || k.contains("password")
        || k.contains("secret")
        || matches!(
            k.as_str(),
            "authorization"
                | "authorizationcode"
                | "accountnumber"
                | "receipt"
                | "receiptjson"
                | "paymentdetails"
                | "paymentmethods"
                | "orderstatusurl"
                | "statuspageurl"
                | "unsubscribeurl"
                | "creditcard"
                | "creditcardnumber"
                | "cardnumber"
                | "cvv"
                | "verificationvalue"
                | "apikey"
                | "giftcardcode"
                | "privatekey"
        )
}

fn check_amount(value: &str, field: &str) -> Result<()> {
    let (whole, fraction) = value.split_once('.').unwrap_or((value, "0"));
    if whole.is_empty()
        || fraction.is_empty()
        || !whole
            .bytes()
            .chain(fraction.bytes())
            .all(|b| b.is_ascii_digit())
    {
        return Err(format!("Use a decimal amount for {field}"));
    }
    Ok(())
}

pub fn reject_secrets(body: &Value) -> Result<()> {
    match body {
        Value::Array(values) => {
            for v in values {
                reject_secrets(v)?;
            }
        }
        Value::Object(map) => {
            for (k, v) in map {
                if sensitive(k) {
                    return Err(
                        "Do not supply credentials, tokens or card details in Shopify data".into(),
                    );
                }
                reject_secrets(v)?;
            }
        }
        _ => {}
    }
    Ok(())
}

fn payload(r: &Route, v: &Value) -> Result<Value> {
    let mut data = v.get("body").cloned().unwrap_or_else(|| json!({}));
    if !data.is_object() {
        return Err("Request fields must be a JSON object".into());
    }
    reject_secrets(&data)?;
    if r.group == "request" {
        return Ok(data);
    }
    let key = inner_key(r);
    if data.get(key).is_some() {
        return Err(format!(
            "Enter the fields inside {key}, without the outer key"
        ));
    }
    let mut add = |name: &str, value: Value| -> Result<()> {
        if data.get(name).is_some() {
            return Err(format!("Remove duplicate field {name} from JSON"));
        }
        data[name] = value;
        Ok(())
    };
    for (field, target) in [
        ("title", "title"),
        ("lineItems", "line_items"),
        ("refundItems", "refund_line_items"),
        ("topic", "topic"),
        ("address", "address"),
        ("productStatus", "status"),
        ("tags", "tags"),
        ("email", "email"),
        ("sku", "sku"),
        ("discount", "code"),
        ("fromPath", "path"),
        ("target", "target"),
        ("content", "body_html"),
        ("newFulfillAt", "new_fulfill_at"),
        ("holdReason", "reason"),
        ("tracking", "tracking_info"),
        ("message", "message"),
        ("transactionKind", "kind"),
        ("chargeName", "name"),
        ("returnUrl", "return_url"),
        ("namespace", "namespace"),
        ("metaKey", "key"),
        ("metaType", "type"),
        ("metaValue", "value"),
    ] {
        if let Some(value) = v.get(field) {
            if matches!(field, "lineItems" | "refundItems")
                && !value
                    .as_array()
                    .is_some_and(|a| !a.is_empty() && a.iter().all(Value::is_object))
            {
                return Err(format!("Enter a nonempty array of objects for {field}"));
            }
            if field == "tracking" && !value.is_object() {
                return Err("Enter tracking details as an object".into());
            }
            if field == "returnUrl" && !value.as_str().is_some_and(|s| s.starts_with("https://")) {
                return Err("Use an HTTPS return address".into());
            }
            reject_secrets(value)?;
            add(target, value.clone())?;
        }
    }
    if let Some(value) = v["currency"].as_str() {
        if value.len() != 3 || !value.bytes().all(|c| c.is_ascii_alphabetic()) {
            return Err("Currency must be a three-letter code such as USD".into());
        }
        add("currency", value.to_ascii_uppercase().into())?;
    }
    if let Some(txn) = v.get("parentTxn") {
        add("parent_id", id(txn, "Parent transaction")?.into())?;
    }
    for (field, key) in [
        ("chargePrice", "price"),
        ("price", "price"),
        ("amount", "amount"),
    ] {
        if let Some(value) = v[field].as_str() {
            check_amount(value, field)?;
            add(key, value.into())?;
        }
    }
    match r.operation.as_str() {
        "order_cancel" => return Ok(data),
        "inventory_level_adjust" | "inventory_level_connect" | "inventory_level_set" => {
            for name in ["inventory_item_id", "location_id"] {
                add(name, id(&v[name], name)?.into())?;
            }
            for (name, target) in [
                ("quantity", "available_adjustment"),
                ("available", "available"),
            ] {
                if let Some(value) = v[name].as_str() {
                    let n = value
                        .parse::<i32>()
                        .map_err(|_| "Enter a whole inventory quantity")?;
                    add(target, n.into())?;
                }
            }
            return Ok(data);
        }
        "discount_code_create_batch" => {
            if !v["codes"].as_array().is_some_and(|a| {
                (1..=100).contains(&a.len())
                    && a.iter()
                        .all(|c| c["code"].as_str().is_some_and(|s| !s.trim().is_empty()))
            }) {
                return Err("Enter 1–100 objects with a discount code".into());
            }
            reject_secrets(&v["codes"])?;
            return Ok(json!({"discount_codes":v["codes"]}));
        }
        "asset_create" | "asset_update" => {
            add("key", v["assetKey"].clone())?;
            let content = &v["assetContent"];
            let binary = v["assetMode"] == "base64";
            if binary
                && !content.as_str().is_some_and(|s| {
                    s.len() % 4 == 0
                        && s.bytes()
                            .all(|c| c.is_ascii_alphanumeric() || b"+/=".contains(&c))
                })
            {
                return Err("Enter Base64 content without a data URL prefix".into());
            }
            add(if binary { "attachment" } else { "value" }, content.clone())?;
            if data.get("attachment").is_some() && data.get("value").is_some() {
                return Err("Choose text or Base64 asset content".into());
            }
        }
        "fulfillment_order_move_location" => {
            add("new_location_id", id(&v["location_id"], "Location")?.into())?
        }
        "webhook_create" => {
            let uri = Url::parse(v["address"].as_str().unwrap_or_default())
                .map_err(|_| "Invalid webhook URL")?;
            if uri.scheme() != "https" || !uri.username().is_empty() || uri.password().is_some() {
                return Err("Use a public HTTPS webhook URL without credentials".into());
            }
        }
        _ => {}
    }
    if matches!(r.code.as_str(), "C" | "U") && data == json!({}) {
        return Err(format!("Enter fields for {}", r.label));
    }
    if r.code == "U" {
        let field = format!(
            "{}_id",
            if r.module == "metafield" {
                &r.resource
            } else {
                &r.module
            }
        );
        add_id(&mut data, id(&v[&field], &field)?)?;
    }
    if data == json!({}) {
        Ok(data)
    } else {
        Ok(json!({(key):data}))
    }
}

fn add_id(data: &mut Value, value: u64) -> Result<()> {
    if data.get("id").is_some() {
        return Err("Set ID in the record picker only".into());
    }
    data["id"] = value.into();
    Ok(())
}

pub fn request(base: &str, r: &Route, v: &Value) -> Result<(String, Option<Value>)> {
    let mut path = r.path.clone();
    if r.group == "request" {
        path = advanced_path(&r.method, v["path"].as_str().unwrap_or_default())?;
    } else {
        while let Some((_, rest)) = path.split_once('{') {
            let (field, _) = rest.split_once('}').ok_or("Invalid route")?;
            let value = id(&v[field], field)?;
            path = path.replace(&format!("{{{field}}}"), &value.to_string());
        }
    }
    let mut url = Url::parse(&format!("{base}{path}")).map_err(|_| "Invalid Shopify API path")?;
    let mut query = BTreeMap::new();
    for (field, name) in [
        ("status", "status"),
        ("limit", "limit"),
        ("giftQuery", "query"),
        ("discountCode", "code"),
        ("paymentPending", "payment_pending"),
        ("since", "updated_at_min"),
        ("orderCustomer", "customer_id"),
        ("orderFinancial", "financial_status"),
        ("inventoryLocation", "location_ids"),
        ("inventoryIds", "ids"),
    ] {
        if let Some(value) = v.get(field) {
            query.insert(
                name.to_string(),
                value
                    .as_str()
                    .map_or_else(|| value.to_string(), str::to_owned),
            );
        }
    }
    if matches!(r.code.as_str(), "A" | "X") {
        query.insert(
            "asset[key]".into(),
            v["assetKey"].as_str().unwrap_or_default().into(),
        );
    }
    if r.operation == "inventory_level_disconnect" {
        for key in ["inventory_item_id", "location_id"] {
            query.insert(key.into(), id(&v[key], key)?.to_string());
        }
    }
    if let Some(rows) = v.get("query") {
        for row in rows
            .as_array()
            .ok_or("Use name/value rows for query parameters")?
        {
            let name = row["name"].as_str().ok_or("Missing query parameter name")?;
            if name.is_empty()
                || !name
                    .bytes()
                    .all(|c| c.is_ascii_alphanumeric() || b"_[]-".contains(&c))
                || sensitive(name)
                || matches!(name, "_method" | "callback" | "method" | "format")
            {
                return Err("Invalid or sensitive query parameter".into());
            }
            let val = &row["value"];
            if !val.is_string() && !val.is_number() && !val.is_boolean() {
                return Err("Invalid query value".into());
            }
            let value = val.as_str().map_or_else(|| val.to_string(), str::to_owned);
            if query.insert(name.to_owned(), value).is_some() {
                return Err(format!("Duplicate query parameter: {name}"));
            }
        }
    }
    if r.operation == "inventory_level_list"
        && !query.contains_key("location_ids")
        && !query.contains_key("inventory_item_ids")
    {
        return Err("Choose a location or provide inventory_item_ids".into());
    }
    for key in ["ids", "location_ids", "inventory_item_ids", "customer_id"] {
        if let Some(list) = query.get(key) {
            for value in list.split(',') {
                id(&json!(value.trim()), key)?;
            }
        }
    }
    if let Some(cap) = v["cap"].as_str() {
        check_amount(cap, "cap")?;
        if query
            .insert(
                "recurring_application_charge[capped_amount]".into(),
                cap.into(),
            )
            .is_some()
        {
            return Err("Set the capped amount only once".into());
        }
    }
    if !query.is_empty() {
        url.query_pairs_mut().extend_pairs(query);
    }
    if let Some(ids) = v["productOrder"].as_str() {
        for part in ids.split(',') {
            let number = id(&json!(part.trim()), "Product order")?;
            url.query_pairs_mut()
                .append_pair("products[]", &number.to_string());
        }
    }
    let body = if matches!(r.method.as_str(), "POST" | "PUT")
        && !matches!(
            r.operation.as_str(),
            "recurring_application_charge_customize" | "smart_collection_reorder_products"
        ) {
        Some(payload(r, v)?)
    } else {
        None
    };
    Ok((url.into(), body))
}
