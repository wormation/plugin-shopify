"""Verify the component and the package with a local stock Wormation CLI."""

import base64
import json
import os
import subprocess
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory


def main():
    cli = os.environ.get("WORMATION_SERVER", "wormation-server")
    component = Path("plugin.wasm")
    manifest = tomllib.loads(Path("manifest.toml").read_text())
    wit = subprocess.check_output(["wasm-tools", "component", "wit", component], text=True)
    if "export wormation:node/node@0.3.0;" not in wit or "import wasi:" in wit:
        raise SystemExit("Expected the Wormation v3 component without WASI imports")
    with TemporaryDirectory(dir="target") as tmp:
        bundle = Path(tmp) / "shopify.wormation-plugin"
        subprocess.run(
            [
                cli,
                "plugin",
                "pack",
                "--manifest",
                "manifest.toml",
                "--component",
                component,
                "--output",
                bundle,
            ],
            check=True,
        )
        packaged = json.loads(bundle.read_bytes())
        if base64.b64decode(packaged["component"]) != component.read_bytes():
            raise SystemExit("Bundle did not contain the tested component")
        for key in ["id", "version", "protocol", "icon"]:
            if packaged["manifest"][key] != manifest[key]:
                raise SystemExit(f"Unexpected packed {key}")
        if sorted(packaged["manifest"]["kinds"]) != sorted(manifest["kinds"]):
            raise SystemExit("Unexpected packed kinds")
        for kind, policy in manifest["execution"].items():
            packed = packaged["manifest"]["execution"][kind]
            if packed["automatic_retry"] or sorted(policy["requires"]) != sorted(packed["requires"]):
                raise SystemExit(f"Unexpected execution policy: {kind}")
        items = Path(tmp) / "items.json"
        config = Path(tmp) / "config.json"
        items.write_text("[{}]")
        config.write_text('{"resource":"shop","operation":"shop_get"}')
        # CLI test supplies no connection. It must fail before dispatch in both formats.
        for source in [component, bundle]:
            result = subprocess.run(
                [
                    cli,
                    "plugin",
                    "test",
                    source,
                    "--kind",
                    "shopify.admin",
                    "--items",
                    items,
                    "--config",
                    config,
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            if result.returncode == 0 or "Select a saved Shopify connection" not in result.stderr:
                raise SystemExit(f"{source}: unexpected missing-credential result: {result.stderr}")
    print("Component, packaged bytes and both missing-connection checks passed.")


if __name__ == "__main__":
    main()
