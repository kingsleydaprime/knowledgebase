import { readFileSync } from "node:fs";

const { instance } = await WebAssembly.instantiate(readFileSync("bill.wasm"));
const { total, each, left, days } = instance.exports;

console.log("3 plates: ", total(1550, 3));
console.log("10 plates:", total(1550, 10));
console.log("each pays:", each(15000, 7), "and", left(15000, 7), "is left");
console.log("day:      ", days(1000, 100));
