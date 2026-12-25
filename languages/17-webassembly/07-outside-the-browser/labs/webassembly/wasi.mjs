import { readFileSync } from "node:fs";
import { WASI } from "node:wasi";

const wasi = new WASI({
  version: "preview1",
  args: ["shop.wasm", "orders/monday.txt"],
  preopens: { orders: "orders" },  // the only folder it gets
});
const { instance } = await WebAssembly.instantiate(readFileSync("shop.wasm"), wasi.getImportObject());
wasi.start(instance);
