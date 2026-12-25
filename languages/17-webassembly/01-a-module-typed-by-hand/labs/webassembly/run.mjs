import { readFileSync } from "node:fs";

const { instance } = await WebAssembly.instantiate(readFileSync("add.wasm"));
const { add } = instance.exports;

console.log(add(1500, 800));
