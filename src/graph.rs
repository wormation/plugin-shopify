use crate::{Result, Route, rest};
use graphql_parser::query::{
    Definition, OperationDefinition as Op, Selection, SelectionSet, Value as Argument, parse_query,
};
use serde_json::{Value, json};
use url::Url;

fn gid(value: &Value, kind: &str) -> Result<Value> {
    let prefix = format!("gid://shopify/{kind}/");
    let s = value.as_str().unwrap_or_default();
    let id = rest::id(&json!(s.strip_prefix(&prefix).unwrap_or(s)), kind)?;
    Ok(json!(format!("{prefix}{id}")))
}

fn sensitive_input(arg: &Argument<'_, String>) -> bool {
    match arg {
        Argument::Object(fields) => fields
            .iter()
            .any(|(k, v)| rest::sensitive(k) || sensitive_input(v)),
        Argument::List(items) => items.iter().any(sensitive_input),
        _ => false,
    }
}

// Inspect the schema field name (including in fragments), never just the output alias.
fn check_fields(set: &SelectionSet<'_, String>) -> Result<()> {
    for selection in &set.items {
        match selection {
            Selection::Field(f) => {
                if rest::sensitive(&f.name)
                    || f.alias.as_deref().is_some_and(rest::sensitive)
                    || matches!(
                        f.name.as_str(),
                        "giftCardCreate"
                            | "giftCardCode"
                            | "giftCardCodes"
                            | "customerPaymentMethods"
                            | "paymentMethod"
                            | "customerGenerateAccountActivationUrl"
                            | "customerRecoveryUrl"
                            | "accountActivationUrl"
                            | "appInstallation"
                            | "bulkOperationRunMutation"
                            | "bulkOperationRunQuery"
                            | "stagedUploadsCreate"
                    )
                    || f.arguments
                        .iter()
                        .any(|(name, value)| rest::sensitive(name) || sensitive_input(value))
                {
                    return Err(
                        "This GraphQL field may require protected input or return secrets".into(),
                    );
                }
                check_fields(&f.selection_set)?;
            }
            Selection::InlineFragment(f) => check_fields(&f.selection_set)?,
            Selection::FragmentSpread(_) => {} // Definitions are inspected separately.
        }
    }
    Ok(())
}

fn custom(v: &Value, mutation: bool) -> Result<Value> {
    let text = v["document"].as_str().ok_or("Enter a GraphQL document")?;
    if text.len() > 32768 {
        return Err("GraphQL documents are limited to 32 KiB".into());
    }
    let document = parse_query::<String>(text).map_err(|_| "Invalid GraphQL document")?;
    let name = v["operationName"].as_str();
    let mut matched = 0;
    for definition in &document.definitions {
        let (op_name, set, write) = match definition {
            Definition::Fragment(f) => {
                check_fields(&f.selection_set)?;
                continue;
            }
            Definition::Operation(Op::SelectionSet(set)) => (None, set, false),
            Definition::Operation(Op::Query(q)) => {
                if q.variable_definitions
                    .iter()
                    .any(|d| d.default_value.as_ref().is_some_and(sensitive_input))
                {
                    return Err("Do not put protected inputs in a GraphQL document".into());
                }
                (q.name.as_deref(), &q.selection_set, false)
            }
            Definition::Operation(Op::Mutation(m)) => {
                if m.variable_definitions
                    .iter()
                    .any(|d| d.default_value.as_ref().is_some_and(sensitive_input))
                {
                    return Err("Do not put protected inputs in a GraphQL document".into());
                }
                (m.name.as_deref(), &m.selection_set, true)
            }
            _ => return Err("Subscriptions cannot run in an HTTP request".into()),
        };
        check_fields(set)?;
        if name.is_some() && name != op_name {
            continue;
        }
        if mutation != write {
            return Err("The GraphQL document does not match Query or Mutation".into());
        }
        if write {
            for entry in &set.items {
                let Selection::Field(f) = entry else {
                    return Err("Select mutation fields directly".into());
                };
                if !f.selection_set.items.iter().any(|s| {
                    matches!(s,Selection::Field(e)
                    if e.name == "userErrors" && e.alias.is_none() && e.directives.is_empty())
                }) {
                    return Err(
                        "Select userErrors { field message } directly on each mutation".into(),
                    );
                }
            }
        }
        matched += 1;
    }
    if matched != 1 {
        return Err("Select exactly one GraphQL operation by name".into());
    }
    let variables = v.get("variables").cloned().unwrap_or_else(|| json!({}));
    if !variables.is_object() {
        return Err("Variables must be a JSON object".into());
    }
    rest::reject_secrets(&variables)?;
    let mut payload = json!({"query":text,"variables":variables});
    if let Some(name) = name {
        payload["operationName"] = name.into();
    }
    Ok(payload)
}

pub fn payload(r: &Route, v: &Value) -> Result<Value> {
    if r.resource == "graphql" {
        return custom(v, r.operation == "mutation");
    }
    if r.resource == "subscription" {
        return subscription(r, v);
    }
    let storefront = r.group == "storefront";
    let fields = match r.resource.as_str() {
        "shop" => {
            if storefront {
                "id name description primaryDomain { url }"
            } else {
                "id name myshopifyDomain currencyCode"
            }
        }
        "product" => {
            if storefront {
                "id title handle availableForSale"
            } else {
                "id title handle status updatedAt"
            }
        }
        "order" => {
            "id name createdAt displayFinancialStatus totalPriceSet { shopMoney { amount currencyCode } }"
        }
        "collection" => "id title handle description",
        _ => return Err("Unknown Shopify GraphQL resource".into()),
    };
    let key = &r.resource;
    if key == "shop" {
        return Ok(json!({"query":format!("query Shop {{ shop {{ {fields} }} }}")}));
    }
    if r.operation == "product_get_by_handle" {
        let handle = v["productHandle"].as_str().unwrap_or_default().trim();
        if handle.is_empty()
            || handle.contains(['/', '?', '#', '\\'])
            || handle.chars().any(char::is_whitespace)
        {
            return Err("Enter the product handle, for example coffee-cup".into());
        }
        let query = format!(
            "query GetProductByHandle($handle: String!) {{ product(handle: $handle) {{ {fields} }} }}"
        );
        return Ok(json!({"query":query,"variables":{"handle":handle}}));
    }
    if r.operation.ends_with("_get") {
        let kind = if key == "product" { "Product" } else { "Order" };
        let query = format!("query Get{kind}($id: ID!) {{ {key}(id: $id) {{ {fields} }} }}");
        return Ok(json!({"query":query,"variables":{"id":gid(&v[format!("{key}Id")],kind)?}}));
    }
    let query = format!(
        "query List($first: Int!, $after: String, $query: String) {{ {key}s(first: $first, after: $after, query: $query) {{ nodes {{ {fields} }} pageInfo {{ hasNextPage endCursor }} }} }}"
    );
    Ok(
        json!({"query":query,"variables":{"first":v["first"],"after":v["after"],"query":v["filter"]}}),
    )
}

const SUB_FIELDS: &str = "id topic uri includeFields metafieldNamespaces filter";

fn destination(v: &Value) -> Result<String> {
    let uri = v["uri"].as_str().unwrap_or_default();
    match v["delivery"].as_str() {
        Some("https") => {
            let url = Url::parse(uri).map_err(|_| "Invalid HTTPS destination")?;
            if url.scheme() != "https"
                || url.password().is_some()
                || !url.username().is_empty()
                || url.fragment().is_some()
                || url.query_pairs().any(|(k, _)| rest::sensitive(&k))
            {
                return Err("Use a public HTTPS destination without credentials".into());
            }
            Ok(uri.into())
        }
        Some("eventbridge")
            if uri.starts_with("arn:aws:events:") && uri.contains(":event-source/") =>
        {
            Ok(uri.into())
        }
        Some("pubsub") => {
            let part = |name: &str| {
                v[name]
                    .as_str()
                    .filter(|s| {
                        !s.is_empty()
                            && s.bytes()
                                .all(|c| c.is_ascii_alphanumeric() || b"-_.".contains(&c))
                    })
                    .ok_or("Enter a valid Pub/Sub project and topic")
            };
            Ok(format!(
                "pubsub://{}:{}",
                part("project")?,
                part("pubTopic")?
            ))
        }
        _ => Err("Invalid webhook delivery destination".into()),
    }
}

fn subscription(r: &Route, v: &Value) -> Result<Value> {
    let topic = v["topic"]
        .as_str()
        .map(|t| t.replace('/', "_").to_ascii_uppercase());
    if r.operation == "subscription_list" {
        let query = format!(
            "query List($first: Int!, $after: String, $topics: [WebhookSubscriptionTopic!]) {{ webhookSubscriptions(first: $first, after: $after, topics: $topics) {{ nodes {{ {SUB_FIELDS} }} pageInfo {{ hasNextPage endCursor }} }} }}"
        );
        return Ok(
            json!({"query":query,"variables":{"first":v["first"],"after":v["after"],"topics":topic.map(|t| vec![t])}}),
        );
    }
    let mut vars = json!({});
    if r.operation != "subscription_create" {
        vars["id"] = gid(&v["subscriptionId"], "WebhookSubscription")?;
    }
    if r.operation == "subscription_delete" {
        return Ok(
            json!({"query":"mutation Delete($id: ID!) { webhookSubscriptionDelete(id: $id) { deletedWebhookSubscriptionId userErrors { field message } } }", "variables":vars}),
        );
    }
    let mut input = json!({"uri":destination(v)?, "format":"JSON"});
    for key in ["includeFields", "metafieldNamespaces"] {
        if let Some(list) = v[key].as_str() {
            input[key] = json!(
                list.split(',')
                    .map(str::trim)
                    .filter(|s| !s.is_empty())
                    .collect::<Vec<_>>()
            );
        }
    }
    if let Some(filter) = v.get("webhookFilter") {
        input["filter"] = filter.clone();
    }
    vars["input"] = input;
    let (verb, arg, ty) = if r.operation == "subscription_create" {
        vars["topic"] = topic.ok_or("Select a webhook topic")?.into();
        ("Create", "topic", "WebhookSubscriptionTopic!")
    } else {
        ("Update", "id", "ID!")
    };
    let query = format!(
        "mutation {verb}(${arg}: {ty}, $input: WebhookSubscriptionInput!) {{ webhookSubscription{verb}({arg}: ${arg}, webhookSubscription: $input) {{ webhookSubscription {{ {SUB_FIELDS} }} userErrors {{ field message }} }} }}"
    );
    Ok(json!({"query":query,"variables":vars}))
}
