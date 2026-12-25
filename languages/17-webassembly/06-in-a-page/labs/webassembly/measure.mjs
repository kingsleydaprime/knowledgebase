import { readFileSync } from "node:fs";
import { makeRaces, run } from "./race.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("race.wasm"));

for (const race of makeRaces(instance.exports)) {
  console.log(race.name);
  for (const { who, ms } of run(race)) console.log(`  ${who.padEnd(22)}${ms.toFixed(1).padStart(6)} ms`);
}
