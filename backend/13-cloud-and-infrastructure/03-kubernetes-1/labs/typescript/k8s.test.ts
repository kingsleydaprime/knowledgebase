// Run through ../shared/with-kind.sh, which makes a throwaway cluster and loads the image into it.
import { before, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";

const kubectl = (...args: string[]) => execFileSync("kubectl", args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const here = new URL(".", import.meta.url).pathname;
const pods = () => kubectl("get", "pods", "-l", "app=mama-put", "-o", "jsonpath={range .items[*]}{.metadata.name} {.status.phase} {.metadata.deletionTimestamp}{\"\\n\"}{end}")
  .split("\n").filter(Boolean).map((l) => l.split(" ")).filter(([, , deleting]) => !deleting);
const readyCount = () => Number(kubectl("get", "deployment", "mama-put", "-o", "jsonpath={.status.readyReplicas}") || 0);
async function until(ok: () => boolean, ms = 120_000) {
  const t = Date.now();
  while (!ok()) { if (Date.now() - t > ms) throw new Error("timed out"); await sleep(250); }
  return Date.now() - t;
}

before(async () => {
  kubectl("apply", "-f", `${here}deployment.yaml`, "-f", `${here}service.yaml`);
  kubectl("rollout", "status", "deployment/mama-put", "--timeout=180s");
});

test("the Deployment keeps 3 pods running", () => {
  const p = pods();
  report(`pods: ${p.map(([n, phase]) => `${n} ${phase}`).join(", ")}`);
  assert.equal(p.length, 3);
  assert.ok(p.every(([, phase]) => phase === "Running"));
});

test("delete a pod and a new one replaces it on its own", async () => {
  const [victim] = pods()[0];
  kubectl("delete", "pod", victim, "--wait=false");
  const ms = await until(() => readyCount() === 3 && pods().length === 3 && !pods().some(([n]) => n === victim));
  report(`deleted ${victim}; 3 ready again after ${(ms / 1000).toFixed(1)} s, with ${pods().map(([n]) => n).join(", ")}`);
  assert.ok(!pods().some(([n]) => n === victim));
});

test("the Service spreads requests over the pods", () => {
  const out = kubectl("exec", "deploy/mama-put", "--", "sh", "-c",
    "for i in $(seq 30); do wget -qO- http://mama-put/; echo; done");
  const hosts = new Set(out.split("\n").filter(Boolean).map((l) => JSON.parse(l).host));
  report(`30 requests to http://mama-put reached ${hosts.size} pods: ${[...hosts].join(", ")}`);
  assert.ok(hosts.size >= 2, `${hosts.size}`);
});

test("scaling is one number", async () => {
  kubectl("scale", "deployment/mama-put", "--replicas=5");
  const ms = await until(() => readyCount() === 5);
  report(`scaled to 5 in ${(ms / 1000).toFixed(1)} s`);
  assert.equal(readyCount(), 5);
});
