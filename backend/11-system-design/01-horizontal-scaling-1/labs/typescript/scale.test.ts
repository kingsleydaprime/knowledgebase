// No services needed: every server is a process on this machine.
import { test } from "node:test";
import assert from "node:assert/strict";
import { cpus } from "node:os";
import { load, startFleet } from "./fleet.ts";

const CPU_MS = 20;
const REQUESTS = 60;
const report = (s: string) => console.log(`  # ${s}`);
const port = () => 20000 + Math.floor(Math.random() * 12000);

async function run(n: number) {
  const p = port();
  const fleet = await startFleet(n, p, CPU_MS);
  try {
    await load(`http://127.0.0.1:${p}/price`, 5);      // warm up: the first requests compile the code
    return await load(`http://127.0.0.1:${p}/price`, REQUESTS);
  } finally {
    await fleet.stop();
  }
}

test("one process does one request at a time, however many cores the machine has", async () => {
  const r = await run(1);
  report(`1 process, ${cpus().length} cores: ${REQUESTS} requests in ${r.ms} ms; answered by ${Object.keys(r.byPid).length} process`);
  assert.ok(r.ms >= REQUESTS * CPU_MS, `${r.ms}`);
  assert.equal(Object.keys(r.byPid).length, 1);
});

test("three processes on one port share the requests and finish in well under half the time", async () => {
  assert.ok(cpus().length >= 4, "needs at least 4 cores");
  const one = await run(1);
  const three = await run(3);
  report(`1 process ${one.ms} ms, 3 processes ${three.ms} ms; shares ${Object.values(three.byPid).join(", ")}`);
  assert.equal(Object.keys(three.byPid).length, 3);
  for (const n of Object.values(three.byPid)) assert.ok(n >= 5, `${n}`);
  assert.ok(three.ms < one.ms * 0.6, `${three.ms} vs ${one.ms}`);
});

test("more processes than cores stops helping", async () => {
  const cores = cpus().length;
  // Best of 3, taking turns: other programs on the machine want the cores too.
  let atCores = Infinity, twice = Infinity;
  for (let i = 0; i < 3; i++) {
    atCores = Math.min(atCores, (await run(cores)).ms);
    twice = Math.min(twice, (await run(cores * 2)).ms);
  }
  report(`${cores} processes ${atCores} ms, ${cores * 2} processes ${twice} ms`);
  assert.ok(twice > atCores * 0.7, `${twice} vs ${atCores}`);   // nowhere near half the time
});
