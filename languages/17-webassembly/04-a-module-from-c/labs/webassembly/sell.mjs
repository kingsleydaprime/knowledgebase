import { readFileSync } from "node:fs";
import { makeOrder } from "./order.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("order.wasm"));
const { order, look } = makeOrder(instance.exports);

console.log("thanks is at", instance.exports.thanks.value);
console.log("plates is at", instance.exports.plates.value);
console.log(order("Adunni", [[2, 1500], [1, 800], [3, 500]]));
console.log([0, 1, 2].map(look).join("\n"));
