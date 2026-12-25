import { readFileSync } from "node:fs";
import { makeReceipt } from "./receipt.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("receipt.wasm"));
const { receipt, look } = makeReceipt(instance.exports);

console.log(receipt("Adunni", [1500, 800, 500]));
console.log(look(0));
console.log(look(8));
console.log(look(256));
