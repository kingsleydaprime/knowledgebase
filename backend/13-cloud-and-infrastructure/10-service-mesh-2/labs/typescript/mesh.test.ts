// Run through ../shared/with-kind.sh, which makes a throwaway cluster and loads the image into it.
// Needs the linkerd CLI on PATH, and network to fetch the Gateway API CRDs and Linkerd's images.
import { before, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, execSync } from "node:child_process";

const kubectl = (...args: string[]) => execFileSync("kubectl", args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
const sh = (cmd: string) => execSync(cmd, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const here = new URL(".", import.meta.url).pathname;
const GATEWAY_API = "https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.2.1/standard-install.yaml";

// A meshed pod inside the cluster that calls http://mama-put/ every 50 ms for `seconds`, printing the answer's
// greeting, or FAIL. Its own sidecar is the one that retries and splits, so it must be meshed too.
async function load(seconds: number) {
  kubectl("delete", "pod", "load", "--ignore-not-found", "--wait=true");
  kubectl("run", "load", "--image=localhost/mama-put:lab", "--image-pull-policy=Never", "--restart=Never",
    "--annotations=linkerd.io/inject=enabled", "--command", "--",
    "sh", "-c", `end=$(($(date +%s)+${seconds})); while [ $(date +%s) -lt $end ]; do ` +
    `out=$(wget -qO- -T 2 http://mama-put/ 2>/dev/null | grep -o 'greeting":"v[12]'); ` +
    `if [ -n "$out" ]; then echo "$out" | cut -d'"' -f3; else echo FAIL; fi; sleep 0.05; done; sleep 3600`);
  kubectl("wait", "pod/load", "--for=condition=Ready", "--timeout=120s");
  await sleep((seconds + 3) * 1000);
  const lines = kubectl("logs", "load", "-c", "load").split("\n").filter(Boolean);
  const count = (s: string) => lines.filter((l) => l === s).length;
  return { total: lines.length, failed: count("FAIL"), v1: count("v1"), v2: count("v2") };
}
const rollout = (d: string) => kubectl("rollout", "status", `deployment/${d}`, "--timeout=180s");

before(() => {
  kubectl("apply", "-f", GATEWAY_API);
  sh("linkerd install --crds | kubectl apply -f -");
  sh("linkerd install | kubectl apply -f -");
  sh("linkerd check --wait 5m");
  sh("linkerd viz install | kubectl apply -f -");
  sh("linkerd viz check --wait 5m");
  kubectl("apply", "-f", `${here}deployment.yaml`);
  rollout("mama-put-v1");
});

test("every Mama Put pod has a Linkerd proxy beside it", () => {
  const names = kubectl("get", "pods", "-l", "app=mama-put", "-o",
    "jsonpath={range .items[*]}{.spec.initContainers[*].name} {.spec.containers[*].name}{\"\\n\"}{end}").split("\n");
  report(`containers per pod: ${names.join(" | ")}`);
  assert.equal(names.length, 2);
  for (const n of names) assert.match(n, /linkerd-proxy/);
});

test("with no retries set, about 20% of calls fail", async () => {
  const r = await load(20);
  report(`no retries: ${r.failed} of ${r.total} failed (${((100 * r.failed) / r.total).toFixed(1)}%)`);
  assert.ok(r.total > 200, `${r.total}`);
  assert.ok(r.failed / r.total > 0.15 && r.failed / r.total < 0.25, `${r.failed}/${r.total}`);
});

test("the calls between the load pod and Mama Put were encrypted with mTLS", () => {
  const edges = sh("linkerd viz edges pod");
  const line = edges.split("\n").find((l) => l.startsWith("load ") && l.includes("mama-put-v1")) ?? "";
  report(`edge: ${line.replace(/\s+/g, " ")}`);
  assert.match(line, /√/);
});

test("one annotation on the Service: retries, and almost nothing fails", async () => {
  kubectl("annotate", "service", "mama-put", "--overwrite",
    "retry.linkerd.io/http=5xx", "retry.linkerd.io/limit=2", "timeout.linkerd.io/request=2s");
  await sleep(5000);
  const r = await load(20);
  report(`retries on: ${r.failed} of ${r.total} failed (${((100 * r.failed) / r.total).toFixed(1)}%)`);
  assert.ok(r.total > 200, `${r.total}`);
  assert.ok(r.failed / r.total < 0.02, `${r.failed}/${r.total}`);
});

test("a 90/10 split sends about a tenth of the calls to v2", async () => {
  kubectl("set", "env", "deployment/mama-put-v1", "FAIL_EVERY=0");
  rollout("mama-put-v1");
  kubectl("apply", "-f", `${here}v2.yaml`);
  rollout("mama-put-v2");
  kubectl("apply", "-f", `${here}route.yaml`);
  await sleep(5000);
  const r = await load(30);
  const share = r.v2 / (r.v1 + r.v2);
  report(`split 90/10: v1 ${r.v1}, v2 ${r.v2} (${(100 * share).toFixed(1)}% to v2), failed ${r.failed}`);
  assert.ok(r.v1 + r.v2 > 300, `${r.v1 + r.v2}`);
  assert.ok(share > 0.05 && share < 0.15, `${share}`);
  assert.equal(r.failed, 0);
});
