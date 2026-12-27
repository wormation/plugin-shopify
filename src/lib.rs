//! Shopify Admin and Storefront integrations for Wormation.
use serde::Deserialize;
use serde_json::{Value, json};
use url::Url;
use wormation_plugin_sdk::guest_v3::{
    self as api, Capability, Context, Descriptor, ItemError, NodeError, NodeResult, Outcome,
    OutputItem, Source, exports::wormation::node::node::Guest, host,
};

mod graph;
mod reply;
mod rest;
#[cfg(test)]
mod tests;

type Result<T> = std::result::Result<T, String>;
const BODY_LIMIT: usize = 2 * 1024 * 1024;
const OUTPUT_LIMIT: usize = 16 * 1024 * 1024;

struct Node {
    kind: &'static str,
    name: &'static str,
    description: &'static str,
    form: &'static str,
    routes: &'static str,
}

include!(concat!(env!("OUT_DIR"), "/nodes.rs"));

#[derive(Deserialize, Debug)]
struct Route {
    resource: String,
    operation: String,
    method: String,
    path: String,
    group: String,
    module: String,
    label: String,
    confirm: bool,
    #[serde(default)]
    code: String,
    #[serde(default)]
    blocked: bool,
}

impl Node {
    fn routes(&self) -> Vec<Route> {
        serde_json::from_str(self.routes).expect("generated Shopify routes")
    }

    fn schema(&self) -> Value {
        serde_json::from_str(self.form).expect("generated Shopify schema")
    }
}

struct Settings {
    base: String,
    route: Route,
    fields: Vec<Value>,
    raw: bool,
    pages: u32,
}

fn base_url(credential: &Value, storefront: bool) -> Result<String> {
    let expected = if storefront { "storefront" } else { "admin" };
    if let Some(kind) = credential.get("type")
        && kind != expected
    {
        return Err(format!("Select a Shopify {expected} connection"));
    }
    let text = credential["url"]
        .as_str()
        .ok_or("Select a saved Shopify connection with an API base URL")?;
    let url = Url::parse(text).map_err(|_| "Invalid Shopify API base URL")?;
    if !text.starts_with("https://")
        || !url.has_host()
        || text.contains(['@', '\\', '?', '#', '%'])
        || text.chars().any(char::is_whitespace)
        || text
            .split('/')
            .any(|p| matches!(p, "." | ".." | "admin" | "api"))
        || credential
            .get("origin")
            .is_some_and(|o| o != &url.origin().ascii_serialization())
    {
        return Err(
            "Use the HTTPS shop root without /admin, /api, parameters or credentials".into(),
        );
    }
    Ok(url.as_str().trim_end_matches('/').to_owned())
}

fn unsigned(value: &Value, name: &str, max: u32) -> Result<u32> {
    value
        .as_u64()
        .filter(|n| (1..=u64::from(max)).contains(n))
        .map(|n| n as u32)
        .ok_or_else(|| format!("{name} must be a whole number from 1 to {max}"))
}

fn blank(value: &Value) -> bool {
    value.is_null() || value.as_str().is_some_and(|s| s.trim().is_empty())
}

impl Settings {
    fn new(node: &Node, config: &Value, total: u32) -> Result<Self> {
        let route = node
            .routes()
            .into_iter()
            .find(|r| r.resource == config["resource"] && r.operation == config["operation"])
            .ok_or("Choose a valid Shopify resource and operation")?;
        if route.blocked {
            return Err(
                "This operation returns a secret. The host cannot capture Shopify secrets safely."
                    .into(),
            );
        }
        if route.confirm && config[format!("confirm_{}", route.operation)] != route.operation {
            return Err(format!(
                "Confirm {} before running this operation",
                route.label
            ));
        }
        let base = base_url(&config["credential"], route.group == "storefront")?;
        let schema = node.schema();
        let all = schema["fields"].as_array().unwrap();
        let mut active = Vec::new();
        let mut pages = 1;
        let mut raw = false;
        for field in all {
            let name = field["name"].as_str().unwrap();
            if field["showIf"].as_object().is_some_and(|conditions| {
                conditions.iter().any(|(key, values)| {
                    let selected = config.get(key).unwrap_or_else(|| {
                        &all.iter().find(|f| f["name"] == *key).unwrap()["default"]
                    });
                    !values.as_array().unwrap().contains(selected)
                })
            }) {
                continue;
            }
            let value = config.get(name).unwrap_or(&field["default"]);
            if field["required"] == true && blank(value) {
                return Err(format!("Enter {}", field["label"].as_str().unwrap()));
            }
            if field["type"] == "select"
                && !blank(value)
                && !field["options"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .any(|o| o["value"] == *value && o["disabled"] != true)
            {
                return Err(format!("Invalid choice for {name}"));
            }
            if field["type"] == "boolean" && !value.is_boolean() {
                return Err(format!("{name} must be a boolean"));
            }
            match name {
                "maxPages" => pages = unsigned(value, name, 10)?,
                "limit" | "first" => {
                    unsigned(value, name, 250)?;
                }
                "useRawData" => raw = value == true,
                _ => {}
            }
            active.push(field.clone());
        }
        if total > 1024 / pages {
            return Err("Too many inputs for Max pages (1,024 requests per run). Reduce pages or use a Loop.".into());
        }
        Ok(Self {
            base,
            route,
            fields: active,
            pages,
            raw,
        })
    }

    fn render(&self, config: &Value, render: impl Fn(&str) -> Result<Value>) -> Result<Value> {
        let mut values = json!({});
        for f in &self.fields {
            let name = f["name"].as_str().unwrap();
            let mut v = config.get(name).unwrap_or(&f["default"]).clone();
            if blank(&v) {
                continue;
            }
            if f["expression"] == true {
                v = render(name)?;
                if blank(&v) {
                    if f["required"] == true {
                        return Err(format!("Missing {name} for this input"));
                    }
                    continue;
                }
            }
            if f["type"] == "code"
                && let Some(s) = v.as_str()
            {
                v = serde_json::from_str(s).map_err(|_| format!("Enter valid JSON in {name}"))?;
            }
            if f["type"] == "string" && v.is_number() {
                v = Value::String(v.to_string());
            }
            if matches!(f["type"].as_str(), Some("string" | "text")) && !v.is_string() {
                return Err(format!("Enter a single text value for {name}"));
            }
            values[name] = v;
        }
        Ok(values)
    }

    fn request(&self, values: &Value) -> Result<host::HttpRequest> {
        let r = &self.route;
        let graph = matches!(r.group.as_str(), "admin" | "storefront" | "subscriptions");
        let (url, body) = if graph {
            let debug = if values["debug"] == true {
                "?debug=true"
            } else {
                ""
            };
            (
                format!("{}{}{debug}", self.base, r.path),
                Some(graph::payload(r, values)?),
            )
        } else {
            rest::request(&self.base, r, values)?
        };
        let mut headers = vec![("accept".into(), "application/json".into())];
        let body = body.map(|b| b.to_string().into_bytes());
        if let Some(bytes) = &body {
            if bytes.len() > BODY_LIMIT {
                return Err("Shopify request exceeds 2 MiB".into());
            }
            headers.push(("content-type".into(), "application/json".into()));
        }
        Ok(host::HttpRequest {
            method: if graph {
                "POST".into()
            } else {
                r.method.clone()
            },
            url,
            headers,
            body,
            max_response_bytes: BODY_LIMIT as u32,
            timeout_ms: 15_000,
        })
    }
}

struct Shopify;
impl Guest for Shopify {
    fn descriptors() -> Vec<Descriptor> {
        NODES
            .iter()
            .map(|n| Descriptor {
                kind: n.kind.into(),
                display_name: n.name.into(),
                description: n.description.into(),
                category: "Integrations".into(),
                icon: "plugin:shopify".into(),
                inputs: vec!["main".into()],
                outputs: vec!["main".into()],
                dynamic_outputs: false,
                automatic_retry: false,
                requires: vec![Capability::Http, Capability::Expressions, Capability::Batch],
                config_schema: n.form.into(),
            })
            .collect()
    }

    fn output_ports(_: String, _: String) -> Vec<String> {
        vec!["main".into()]
    }

    fn execute(kind: String, ctx: Context) -> std::result::Result<NodeResult, NodeError> {
        let node = NODES
            .iter()
            .find(|n| n.kind == kind)
            .ok_or_else(|| NodeError::Config("Unknown Shopify kind".into()))?;
        let batch = ctx
            .batch
            .filter(|_| !ctx.resumed)
            .ok_or_else(|| NodeError::Config("Shopify requires a fresh batch".into()))?;
        let config: Value = serde_json::from_str(&ctx.config)
            .map_err(|_| NodeError::Config("Invalid Shopify settings".into()))?;
        let settings = Settings::new(node, &config, batch.total).map_err(NodeError::Config)?;
        let mut outcomes = Vec::new();
        let mut bytes = 0;
        for input in ctx.inputs.iter().filter(|i| i.port == "main") {
            let items: Vec<serde::de::IgnoredAny> = serde_json::from_str(&input.items)
                .map_err(|_| NodeError::Config("Expected an array of input items".into()))?;
            for i in 0..items.len() {
                let source = Source {
                    port: input.port.clone(),
                    index: batch.offset + i as u32,
                };
                let result = settings
                    .render(&config, |field| {
                        host::render(field, &source)
                            .ok()
                            .and_then(|s| serde_json::from_str(&s).ok())
                            .ok_or_else(|| format!("Check {field} or its expression"))
                    })
                    .and_then(|v| settings.request(&v))
                    .and_then(|req| reply::send(&settings, req, reply::fetch));
                match result {
                    Ok(rows) => {
                        for row in rows {
                            let item = row.to_string();
                            bytes += item.len() + 1;
                            if bytes > OUTPUT_LIMIT || outcomes.len() >= 100_000 {
                                return Err(NodeError::Execution(
                                    "Shopify output limit reached. Use fewer records or fields."
                                        .into(),
                                ));
                            }
                            outcomes.push(Outcome::Item(OutputItem {
                                port: "main".into(),
                                origin: Some(source.clone()),
                                item,
                            }));
                        }
                    }
                    Err(message) if ctx.collect_item_errors => {
                        outcomes.push(Outcome::Failure(ItemError {
                            origin: source,
                            message,
                        }))
                    }
                    Err(message) => return Err(NodeError::Execution(message)),
                }
            }
        }
        Ok(NodeResult::Output(outcomes))
    }
}
api::export_v3!(Shopify with_types_in api);
