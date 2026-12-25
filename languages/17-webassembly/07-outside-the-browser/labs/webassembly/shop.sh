cargo build --release --target wasm32-wasip1 --manifest-path shop/Cargo.toml
cp shop/target/wasm32-wasip1/release/shop.wasm shop.wasm
