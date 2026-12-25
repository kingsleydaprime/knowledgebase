import { readFileSync } from "node:fs";
import { initSync } from "./glue/buka.js";

// initSync gives back the module's own functions, without the glue around them.
const wasm = initSync({ module: readFileSync("glue/buka_bg.wasm") });

const letters = new TextEncoder().encode("ẹba");
const at = wasm.__wbindgen_malloc(letters.length, 1);
new Uint8Array(wasm.memory.buffer).set(letters, at);
console.log("the name takes", letters.length, "bytes");

const [address, length] = wasm.thanks(at, letters.length);
const text = new Uint8Array(wasm.memory.buffer, address, length);
console.log("the answer takes", length, "bytes:", new TextDecoder().decode(text));
wasm.__wbindgen_free(address, length, 1);
