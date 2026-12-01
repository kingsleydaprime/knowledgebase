// Needs podman (or docker) and the images node:24 (about 1.1 GB) and node:24-alpine (about 160 MB), pulled once.
import { after, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { cpSync, mkdtempSync, rmSync, writeFileSync, appendFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const run = execFileSync("sh", ["-c", "command -v podman || command -v docker"]).toString().trim();
const sh = (...args: string[]) => execFileSync(run, args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
const report = (s: string) => console.log(`  # ${s}`);
const app = new URL("./app/", import.meta.url).pathname;
const tag = (n: string) => `localhost/mama-put-lab:${n}-${process.pid}`;
const made: string[] = [];
const dirs: string[] = [];
const build = (ctx: string, file: string, name: string) => {
  const t = performance.now();
  const out = sh("build", "-f", join(ctx, file), "-t", tag(name), ctx);
  made.push(tag(name));
  return { out, ms: performance.now() - t };
};
const size = (name: string) => Number(sh("image", "inspect", "--format", "{{.Size}}", tag(name)).trim());
const ls = (name: string) => sh("run", "--rm", "--entrypoint", "ls", tag(name), "-A", "/app").split("\n").filter(Boolean).sort();
// A copy of the app with a secret in it, the way a developer's folder really looks.
function context(withIgnore: boolean) {
  const d = mkdtempSync(join(tmpdir(), "mama-put-ctx-"));
  dirs.push(d);
  cpSync(app, d, { recursive: true });
  if (!withIgnore) rmSync(join(d, ".dockerignore"));
  writeFileSync(join(d, ".env"), "PAYSTACK_SECRET=sk_live_not_a_real_key\n");
  return d;
}
after(() => {
  for (const t of made) try { sh("rmi", "-f", t); } catch {}
  for (const d of dirs) rmSync(d, { recursive: true, force: true });
});

test("the naive image is several times the size of the multi-stage one", () => {
  build(context(false), "Dockerfile.naive", "naive");
  build(context(true), "Dockerfile", "slim");
  const naive = size("naive"), slim = size("slim");
  report(`naive ${(naive / 1e6).toFixed(0)} MB, multi-stage ${(slim / 1e6).toFixed(0)} MB`);
  assert.ok(slim * 4 < naive, `${slim} vs ${naive}`);
});

test("the naive image has the secret and the dev tools in it; the multi-stage one has only what runs", () => {
  const naive = ls("naive"), slim = ls("slim");
  report(`naive /app: ${naive.join(" ")}; multi-stage /app: ${slim.join(" ")}`);
  assert.ok(naive.includes(".env"));
  assert.ok(!slim.includes(".env"));
  assert.deepEqual(slim, ["node_modules", "package-lock.json", "package.json", "server.ts"]);
  const ts = sh("run", "--rm", "--entrypoint", "ls", tag("slim"), "/app/node_modules").includes("typescript");
  assert.equal(ts, false);
});

test("after a code change, the multi-stage build reuses the installed dependencies; the naive one installs again", () => {
  const n = context(false), s = context(true);
  build(n, "Dockerfile.naive", "naive-a");
  build(s, "Dockerfile", "slim-a");
  for (const d of [n, s]) appendFileSync(join(d, "server.ts"), "\n// a one-line change\n");
  const naive = build(n, "Dockerfile.naive", "naive-b");
  const slim = build(s, "Dockerfile", "slim-b");
  const cached = (out: string) => (out.match(/Using cache/g) ?? []).length;
  report(`rebuild after a one-line change: naive ${(naive.ms / 1000).toFixed(1)} s (${cached(naive.out)} cached steps), multi-stage ${(slim.ms / 1000).toFixed(1)} s (${cached(slim.out)} cached steps)`);
  assert.ok(/RUN npm ci --omit=dev[\s\S]*?Using cache/.test(slim.out) || cached(slim.out) >= 4, slim.out);
  assert.ok(slim.ms < naive.ms, `${slim.ms} vs ${naive.ms}`);
});

test("the multi-stage image runs as the node user, not root", () => {
  const uid = sh("run", "--rm", "--entrypoint", "id", tag("slim"), "-u").trim();
  report(`multi-stage runs as uid ${uid}; naive as uid ${sh("run", "--rm", "--entrypoint", "id", tag("naive"), "-u").trim()}`);
  assert.notEqual(uid, "0");
});
