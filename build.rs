use std::{env, process::Command};

fn main() {
    for path in ["ENDPOINTS.md", "Cargo.toml", "tools"] {
        println!("cargo:rerun-if-changed={path}");
    }
    let status = Command::new("python3")
        .args(["-B", "tools/generate.py", "--out"])
        .arg(env::var_os("OUT_DIR").unwrap())
        .status()
        .expect("Python 3 is required to generate Shopify forms");
    assert!(status.success(), "Shopify catalog generation failed");
}
