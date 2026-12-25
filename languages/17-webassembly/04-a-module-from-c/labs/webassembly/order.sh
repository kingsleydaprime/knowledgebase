clang --target=wasm32 -nostdlib -Os -fvisibility=default \
  -Wl,--no-entry -Wl,--export-dynamic -Wl,--strip-all \
  -o order.wasm order.c
