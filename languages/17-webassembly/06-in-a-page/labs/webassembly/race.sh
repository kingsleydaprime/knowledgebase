clang --target=wasm32 -nostdlib -O3 -fvisibility=default \
  -Wl,--no-entry -Wl,--export-dynamic -Wl,--strip-all \
  -o race.wasm race.c
