cd suya
cargo build --release --target wasm32-unknown-unknown
cd ..
wasm-bindgen --target web --out-dir glue suya/target/wasm32-unknown-unknown/release/suya.wasm
