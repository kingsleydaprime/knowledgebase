// Needs podman (or docker) and node:24-alpine, pulled once.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";

const run = execFileSync("sh", ["-c", "command -v podman || command -v docker"]).toString().trim();
const sh = (...args: string[]) => execFileSync(run, args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const app = new URL("./app/", import.meta.url).pathname;
const IMG = `localhost/mama-put-lab:run-${process.pid}`, WRAPPED = `localhost/mama-put-lab:wrapped-${process.pid}`;
const port = () => String(20000 + Math.floor(Math.random() * 40000));
const containers: string[] = [];

async function start(image: string, env: Record<string, string>, extra: string[] = []) {
  const p = port();
  const id = sh("run", "-d", "-p", `127.0.0.1:${p}:3000`, ...extra,
                ...Object.entries(env).flatMap(([k, v]) => ["-e", `${k}=${v}`]), image);
  containers.push(id);
  for (let i = 0; i < 100; i++) {
    try { await fetch(`http://127.0.0.1:${p}/`); break; } catch { await sleep(100); }
  }
  return { id, url: `http://127.0.0.1:${p}` };
}
// How long `stop` takes, with a 10-second grace period before it kills the container.
function stopSeconds(id: string) {
  const t = performance.now();
  sh("stop", "-t", "10", id);
  return (performance.now() - t) / 1000;
}

before(() => {
  sh("build", "-t", IMG, app);
  sh("build", "-f", `${app}Dockerfile.wrapped`, "-t", WRAPPED, app);
});
after(() => {
  for (const c of containers) try { sh("rm", "-f", c); } catch {}
  for (const i of [IMG, WRAPPED]) try { sh("rmi", "-f", i); } catch {}
});

test("one image, two environments: settings come from the environment, not the image", async () => {
  const a = await start(IMG, { GREETING: "staging" }), b = await start(IMG, { GREETING: "production" });
  const [x, y] = [await (await fetch(a.url)).json(), await (await fetch(b.url)).json()];
  report(`same image: ${x.greeting} and ${y.greeting}; running as uid ${x.uid}`);
  assert.equal(x.greeting, "staging");
  assert.equal(y.greeting, "production");
  assert.notEqual(x.uid, 0);
});

test("Node as PID 1 with no SIGTERM handler ignores the stop and is killed after 10 seconds", async () => {
  const c = await start(IMG, {});
  const s = stopSeconds(c.id);
  report(`no handler: stop took ${s.toFixed(1)} s`);
  assert.ok(s >= 9.5, `${s}`);
});

test("--init, or a handler in the code, stops it in well under a second", async () => {
  const withInit = stopSeconds((await start(IMG, {}, ["--init"])).id);
  const withHandler = stopSeconds((await start(IMG, { HANDLE_SIGTERM: "1" })).id);
  report(`--init: ${withInit.toFixed(1)} s; SIGTERM handler: ${withHandler.toFixed(1)} s`);
  assert.ok(withInit < 2 && withHandler < 2, `${withInit}, ${withHandler}`);
});

test("started through a shell, even the handler never hears SIGTERM", async () => {
  const s = stopSeconds((await start(WRAPPED, { HANDLE_SIGTERM: "1" })).id);
  report(`wrapped in sh -c: stop took ${s.toFixed(1)} s`);
  assert.ok(s >= 9.5, `${s}`);
});

test("with the handler, a request in flight when the stop arrives still gets its answer", async () => {
  const c = await start(IMG, { HANDLE_SIGTERM: "1" });
  const slow = fetch(`${c.url}/slow`).then((r) => r.status, () => 0);
  await sleep(200);
  stopSeconds(c.id);
  const status = await slow;
  report(`a 1.5 s request in flight during the stop answered ${status}`);
  assert.equal(status, 200);
});
