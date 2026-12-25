import * as plain from "./plain.mjs";

const ORDER = "2x1500 1x800 3x500";
const ROUNDS = 11;

export function median(times) {
  const sorted = times.toSorted((a, b) => a - b);
  return sorted[(sorted.length - 1) / 2];
}

// Do the work 11 times. Give back the middle time, and the answer.
function measure(work) {
  const times = [];
  let answer;
  for (let round = 0; round < ROUNDS; round++) {
    const start = performance.now();
    answer = work();
    times.push(performance.now() - start);
  }
  return { ms: median(times), answer };
}

// Every runner has its own loop, so that one can't slow down another.
export function makeRaces(wasm) {
  const letters = new Uint8Array(wasm.memory.buffer, wasm.text.value, 1000);
  const encoder = new TextEncoder();
  return [
    { name: "add, 10,000,000 times", runners: {
      "JavaScript": () => { let sum = 0; for (let i = 0; i < 10_000_000; i++) sum = plain.add(sum, i & 7); return sum; },
      "WebAssembly": () => { let sum = 0; for (let i = 0; i < 10_000_000; i++) sum = wasm.add(sum, i & 7); return sum; },
    } },
    { name: "read an order, 100,000 times", runners: {
      "JavaScript, split": () => { let sum = 0; for (let i = 0; i < 100_000; i++) sum += plain.totalSplit(ORDER); return sum; },
      "JavaScript, by letter": () => { let sum = 0; for (let i = 0; i < 100_000; i++) sum += plain.total(ORDER); return sum; },
      "WebAssembly": () => { let sum = 0; for (let i = 0; i < 100_000; i++) sum += wasm.total(encoder.encodeInto(ORDER, letters).written); return sum; },
    } },
    { name: "ways to pay ₦100,000, 100 times", runners: {
      "JavaScript": () => { let sum = 0; for (let i = 0; i < 100; i++) sum += plain.ways(100_000); return sum; },
      "WebAssembly": () => { let sum = 0; for (let i = 0; i < 100; i++) sum += wasm.ways(100_000); return sum; },
    } },
  ];
}

export function run({ name, runners }) {
  const results = Object.entries(runners).map(([who, work]) => ({ who, ...measure(work) }));
  // Different answers would mean different jobs, and then the times say nothing.
  if (results.some(({ answer }) => answer !== results[0].answer)) throw new Error(`${name}: the answers differ`);
  return results;
}
