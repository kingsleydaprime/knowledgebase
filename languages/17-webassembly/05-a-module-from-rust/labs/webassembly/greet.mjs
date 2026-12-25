import { readFileSync } from "node:fs";
import { initSync, thanks, total } from "./glue/buka.js";

initSync({ module: readFileSync("glue/buka_bg.wasm") });

console.log(thanks("Adunni"), total("2x1500 1x800 3x500"));
console.log(thanks("ẹba"));
try {
  total("2x1500 fish");
} catch (problem) {
  console.log(String(problem));
}
