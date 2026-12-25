cargo build --release --target wasm32-unknown-unknown
wasm-bindgen --target web --out-dir glue target/wasm32-unknown-unknown/release/buka.wasm
