"""Expand the reviewed tables in ENDPOINTS.md, independently of Shopify availability."""

import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "5e67bb5eef675191612cab275a10a5d1400e3d36"
VERSION = "2026-10"
ADMIN = f"/admin/api/{VERSION}/"
STOREFRONT = f"/api/{VERSION}/"
VERBS = {
    "L": ("Get", "All", "", "List"),
    "G": ("Get", "Find", "/{id}", "Get"),
    "N": ("Get", "Count", "/count", "Count"),
    "C": ("Post", "Create", "", "Create"),
    "U": ("Put", "Update", "/{id}", "Update"),
    "D": ("Delete", "Delete", "/{id}", "Delete"),
    "S": ("Get", "Find", "", "Get"),
    "A": ("Get", "Find", "", "Get by key"),
    "W": ("Put", "Create", "", "Create"),
    "R": ("Put", "Update", "", "Update"),
    "X": ("Delete", "Delete", "", "Delete"),
}
TOPICS = [
    "orders/create",
    "orders/updated",
    "orders/paid",
    "orders/cancelled",
    "orders/fulfilled",
    "orders/partially_fulfilled",
    "orders/delete",
    "products/create",
    "products/update",
    "products/delete",
    "customers/create",
    "customers/update",
    "customers/delete",
    "customers/enable",
    "customers/disable",
    "collections/create",
    "collections/update",
    "collections/delete",
    "checkouts/create",
    "checkouts/update",
    "checkouts/delete",
    "carts/create",
    "carts/update",
    "fulfillments/create",
    "fulfillments/update",
    "refunds/create",
    "app/uninstalled",
    "shop/update",
    "themes/create",
    "themes/update",
    "themes/publish",
    "themes/delete",
    "inventory_levels/update",
    "inventory_levels/connect",
    "inventory_levels/disconnect",
    "inventory_items/create",
    "inventory_items/update",
    "inventory_items/delete",
]


def inventory():
    rows, helpers = [], []
    for line in (ROOT / "ENDPOINTS.md").read_text().splitlines():
        if not line.startswith("| "):
            continue
        parts = [v.strip(" `") for v in line.split("|")[1:-1]]
        if len(parts) != 4:
            continue
        group, module, base, actions = parts
        if re.fullmatch("[LGNCUDSAWRX]+", actions):
            for code in actions:
                method, action, suffix, label = VERBS[code]
                rows.append((group, module, method, action, base + suffix, label, code))
        elif base in ("GET", "POST", "PUT", "DELETE"):
            helpers.append((group, module, base, actions))
    assert len(rows) == 242 and len(helpers) == 42
    pairs = {(r[2].upper(), r[4]) for r in rows} | {(r[2], r[3]) for r in helpers}
    assert Counter(m for m, _ in pairs) == {"GET": 142, "POST": 68, "PUT": 38, "DELETE": 34}
    return rows, helpers


def route_path(path):
    if path == "oauth/access_scopes":
        return "/admin/oauth/access_scopes.json"
    return ADMIN + path + ".json"


def resource(module, path):
    parent = path.split("/")[0]
    if module == "metafield":
        return (parent[:-1] if parent != "metafields" else "shop") + "_metafield"
    if module == "event" and parent != "events":
        return parent[:-1] + "_event"
    if module == "comment" and parent == "articles":
        return "article_comment"
    if module == "variant" and parent == "variants":
        return "standalone_variant"
    return module


def rest_routes():
    rows, helpers = inventory()
    groups = {r[1]: r[0] for r in rows} | {"collection_trait": "catalog"}
    for module, label, method, path in helpers:
        rows.append((groups[module], module, method, "", path, label, ""))
    for group, module, method, _, path, label, code in rows:
        name = resource(module, path)
        if module == "collection_trait":
            name = "collection"
        if module == "metafield" and name.split("_")[0] in ("collection", "page", "blog", "article"):
            group = "contentmeta"
        operation = name + "_" + label.lower().replace(" ", "_")
        # IDs stay unambiguous in nested operations and service lookups.
        record = name if module == "metafield" else module
        path = path.replace("{id}", "{" + record + "_id}")
        blocked = operation in {
            "storefront_access_token_list",
            "storefront_access_token_create",
            "gift_card_create",
        }
        yield {
            "group": group,
            "module": module,
            "resource": name,
            "operation": operation,
            "label": label,
            "method": method.upper(),
            "path": route_path(path),
            "code": code,
            "blocked": blocked,
        }


def verify_upstream():
    """Explicit network check only. Never fetch dependencies during form generation."""
    import io
    import tarfile
    import urllib.request

    url = "https://codeload.github.com/saschabratton/shopify-api-rust/tar.gz/" + PIN
    with (
        urllib.request.urlopen(url, timeout=30) as reply,
        tarfile.open(fileobj=io.BytesIO(reply.read())) as archive,
    ):
        compare_archive(archive)


def compare_archive(archive):
    rows, helpers = inventory()
    expected = sorted((m, verb, action, path) for _, m, verb, action, path, _, _ in rows)
    special = sorted((m, method, path) for m, _, method, path in helpers)
    for version in ("v2025_10", "v2026_04"):
        declarations, extra = [], []
        for member in archive.getmembers():
            path = member.name.partition("/")[2]
            if not member.isfile() or not path.startswith(f"src/rest/resources/{version}/"):
                continue
            module = Path(path).stem
            src = archive.extractfile(member).read().decode().split("#[cfg(test)]")[0]
            src = "\n".join(l.strip() for l in src.splitlines() if not l.strip().startswith("//"))
            if path.endswith("common/webhook.rs") and version == "v2026_04":
                assert re.findall(r'rename = "([^"]+)"', src) == TOPICS
            paths = re.findall(
                r'ResourcePath::new\(\s*HttpMethod::(\w+),\s*ResourceOperation::(\w+),\s*&\[.*?\],\s*"([^"]+)"',
                src,
                re.DOTALL,
            )
            assert len(paths) == src.count("ResourcePath::new(")
            declarations.extend((module, *row) for row in paths)
            for body in re.split(r"(?:async )?fn \w+", src)[1:]:
                target = re.search(r'let (?:path|url) = (?:format!\()?"([^"]+)"', body)
                verb = re.search(r"client\.(get|put|post|delete)\(", body)
                if target and verb and (verb[1].title(), target[1]) not in [(a, c) for a, _, c in paths]:
                    extra.append((module, verb[1].upper(), target[1].removesuffix("{query_string}")))
        assert sorted(declarations) == expected, version
        assert sorted(extra) == special, version
        print(version, "242 declarations and 42 helper routes match")


if __name__ == "__main__":
    verify_upstream()
