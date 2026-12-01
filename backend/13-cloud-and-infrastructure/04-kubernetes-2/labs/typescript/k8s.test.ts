// Run through ../shared/with-kind.sh, which makes a throwaway cluster and loads the image into it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";

const kubectl = (...args: string[]) => execFileSync("kubectl", args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const here = new URL(".", import.meta.url).pathname;

// A pod inside the cluster that calls http://mama-put/ every 50 ms for `seconds`, printing OK or FAIL each time.
function startLoad(seconds: number) {
  kubectl("delete", "pod", "load", "--ignore-not-found", "--wait=true");
  kubectl("run", "load", "--image=localhost/mama-put:lab", "--image-pull-policy=Never", "--restart=Never", "--command", "--",
    "sh", "-c", `end=$(($(date +%s)+${seconds})); while [ $(date +%s) -lt $end ]; do ` +
    `wget -qO- -T 2 http://mama-put/ >/dev/null 2>&1 && echo OK || echo FAIL; sleep 0.05; done`);
  kubectl("wait", "pod/load", "--for=condition=Ready", "--timeout=60s");
}
function loadResult() {
  kubectl("wait", "pod/load", "--for=jsonpath={.status.phase}=Succeeded", "--timeout=120s");
  const lines = kubectl("logs", "load").split("\n");
  return { ok: lines.filter((l) => l === "OK").length, failed: lines.filter((l) => l === "FAIL").length };
}
// Deploy `file`, then change the greeting during steady traffic, which replaces every pod one by one.
async function rollingUpdateUnderLoad(file: string) {
  kubectl("delete", "deployment", "mama-put", "--ignore-not-found", "--wait=true");
  kubectl("apply", "-f", `${here}${file}`, "-f", `${here}service.yaml`);
  kubectl("rollout", "status", "deployment/mama-put", "--timeout=180s");
  startLoad(60);
  await sleep(5000);
  kubectl("set", "env", "deployment/mama-put", "GREETING=v2");
  kubectl("rollout", "status", "deployment/mama-put", "--timeout=180s");
  return loadResult();
}
const pod = () => kubectl("get", "pods", "-l", "app=mama-put", "-o", "jsonpath={.items[0].metadata.name}");
const status = (p: string, path: string) => kubectl("get", "pod", p, "-o", `jsonpath={.status.containerStatuses[0].${path}}`);
async function until(ok: () => boolean, ms = 120_000) {
  const t = Date.now();
  while (!ok()) { if (Date.now() - t > ms) throw new Error("timed out"); await sleep(500); }
  return Date.now() - t;
}

test("a rolling update with the plain Deployment drops requests", async () => {
  const r = await rollingUpdateUnderLoad("deployment-plain.yaml");
  report(`plain Deployment, rolling update under load: ${r.ok} ok, ${r.failed} failed`);
  assert.ok(r.failed > 0, `${r.failed}`);
});

test("with probes, a clean stop and maxUnavailable 0, the same update drops none", async () => {
  const r = await rollingUpdateUnderLoad("deployment.yaml");
  report(`safe Deployment, rolling update under load: ${r.ok} ok, ${r.failed} failed`);
  assert.ok(r.ok > 500, `${r.ok}`);
  assert.equal(r.failed, 0);
});

test("a broken pod fails its liveness probe and its container is restarted", async () => {
  const p = pod();
  const before = Number(status(p, "restartCount"));
  kubectl("exec", p, "--", "wget", "-qO-", "--post-data=", "http://localhost:3000/break");
  const ms = await until(() => Number(status(p, "restartCount")) > before);
  report(`broken at t=0; restarted after ${(ms / 1000).toFixed(1)} s (liveness every 3 s, 2 failures)`);
  assert.ok(ms < 30_000);
});

test("a pod that passes its memory limit is killed, and the reason says so", async () => {
  await until(() => kubectl("get", "deployment", "mama-put", "-o", "jsonpath={.status.readyReplicas}") === "3");
  const p = pod();
  kubectl("exec", p, "--", "wget", "-qO-", "--post-data=", "http://localhost:3000/leak");
  await until(() => status(p, "lastState.terminated.reason") !== "");
  const reason = status(p, "lastState.terminated.reason");
  report(`after /leak with a 128Mi limit: last state ${reason}`);
  assert.equal(reason, "OOMKilled");
});
