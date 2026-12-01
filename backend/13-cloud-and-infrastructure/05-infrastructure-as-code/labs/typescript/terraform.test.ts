// Needs terraform, podman with its API socket running (`systemctl --user start podman.socket`), and
// postgres:18-alpine and postgres:17-alpine, which Terraform pulls the first time.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { cpSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const dir = mkdtempSync(join(tmpdir(), "mama-put-tf-"));   // a copy, so the state file never lands in the vault
const host = `unix://${process.env.XDG_RUNTIME_DIR}/podman/podman.sock`;
const tf = (...args: string[]) => execFileSync("terraform", [`-chdir=${dir}`, ...args],
  { encoding: "utf8", env: { ...process.env, TF_VAR_docker_host: host, TF_IN_AUTOMATION: "1" }, stdio: ["ignore", "pipe", "pipe"] });
const podman = (...args: string[]) => execFileSync("podman", args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
// "Plan: 1 to add, 0 to change, 1 to destroy." → { add: 1, change: 0, destroy: 1 }; no changes → all 0.
const plan = (...vars: string[]) => {
  const out = tf("plan", "-no-color", "-input=false", ...vars.flatMap((v) => ["-var", v]));
  const m = out.match(/Plan: (\d+) to add, (\d+) to change, (\d+) to destroy/);
  return m ? { add: +m[1], change: +m[2], destroy: +m[3], out } : { add: 0, change: 0, destroy: 0, out };
};

before(() => {
  cpSync(new URL("./infra/", import.meta.url).pathname, dir, { recursive: true });
  tf("init", "-no-color", "-input=false");
});
after(() => {
  try { tf("destroy", "-auto-approve", "-no-color", "-input=false"); } catch {}
  rmSync(dir, { recursive: true, force: true });
});

test("the first plan says what it will make, before anything exists", () => {
  const p = plan();
  report(`first plan: ${p.add} to add, ${p.change} to change, ${p.destroy} to destroy`);
  assert.deepEqual([p.add, p.change, p.destroy], [3, 0, 0]);
  assert.throws(() => podman("container", "exists", "mama-put-lab-db"));
});

test("apply makes it, and the database answers", async () => {
  tf("apply", "-auto-approve", "-no-color", "-input=false");
  let ready = false;
  for (let i = 0; i < 60 && !ready; i++) {
    try { podman("exec", "mama-put-lab-db", "pg_isready", "-U", "postgres"); ready = true; } catch { await sleep(500); }
  }
  report(`after apply: container ${podman("inspect", "-f", "{{.State.Status}}", "mama-put-lab-db")}, pg_isready ${ready}`);
  assert.ok(ready);
});

test("a plan straight after apply has nothing to do", () => {
  const p = plan();
  report(`plan after apply: ${p.add}/${p.change}/${p.destroy}`);
  assert.match(p.out, /No changes/);
});

test("someone deletes the container by hand: the plan notices the drift and would put it back", () => {
  podman("rm", "-f", "mama-put-lab-db");
  const p = plan();
  report(`after a manual delete: plan ${p.add} to add`);
  assert.equal(p.add, 1);
  tf("apply", "-auto-approve", "-no-color", "-input=false");
});

test("changing the PostgreSQL version shows as a replacement, before you run it", () => {
  const p = plan("postgres_version=17-alpine");
  report(`version 18 → 17: plan ${p.add} to add, ${p.destroy} to destroy (the container must be replaced)`);
  assert.ok(p.destroy >= 1 && p.add >= 1);
  assert.match(p.out, /must be replaced/);
});
