import { readFileSync } from "node:fs";
import { initSync, play } from "./glue/suya.js";

const ROOM = 1024 * 1024;  // the stack is the first 1 MB of the memory
const wasm = initSync({ module: readFileSync("glue/suya_bg.wasm") });
globalThis.show = () => {};

// Paint the empty stack, run the program, and look how much of the paint is gone.
function used(program) {
  new Uint8Array(wasm.memory.buffer).fill(170, 0, ROOM - 1000);
  play(program);
  return ROOM - new Uint8Array(wasm.memory.buffer).findIndex((byte) => byte !== 170);
}

const small = (more) => `fn f(n) { if n == 0 { return 0; } return 1 + f(n - 1); } f(${more});`;
const heavy = (more) => `fn f(n) { if n == 0 { return 0; } while true { if true { return 1 + (1 * (0 + f(n - 1))); } } } f(${more});`;

for (const calls of [101, 201, 500]) {
  console.log(calls, "calls:", used(small(calls - 1)), "bytes, or", used(heavy(calls - 1)), "for a heavy function");
}
