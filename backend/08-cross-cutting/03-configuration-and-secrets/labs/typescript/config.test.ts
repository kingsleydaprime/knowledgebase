import { test } from "node:test";
import assert from "node:assert/strict";
import { loadConfig, overdueFlags, redact, type Env } from "./config.ts";

const report = (s: string) => console.log(`  # ${s}`);
const good: Env = {
  PORT: "8080", DATABASE_URL: "postgres://mama:hunter2@db.internal/mamaput", LOG_LEVEL: "info",
  PAYMENT_SECRET: "mp_live_labonlynotarealkey000000", FLAG_NEW_CHECKOUT: "on", FLAG_PROMO_BANNER: "off",
};
// A deploy where someone mistyped the log level and forgot the payment key.
const broken: Env = { ...good, LOG_LEVEL: "verbose", PAYMENT_SECRET: undefined };

// The lazy way: each handler reads the environment when it runs.
function lazyApp(env: Env) {
  return {
    menu: () => "menu",
    pay: () => { if (!env.PAYMENT_SECRET) throw new Error("payment failed: PAYMENT_SECRET is not set"); return "paid"; },
  };
}

test("lazy config starts fine and fails at the first payment; loaded config refuses to start", () => {
  const app = lazyApp(broken);
  const log: string[] = [];
  for (const route of ["menu", "menu", "menu", "pay"] as const) {
    try { log.push(app[route]()); } catch (e) { log.push((e as Error).message); }
  }
  report(`lazy: started, then ${log.join(" | ")}`);
  assert.equal(log[3], "payment failed: PAYMENT_SECRET is not set");

  let refusal = "";
  try { loadConfig(broken); } catch (e) { refusal = (e as Error).message; }
  report(`loaded: ${refusal.replaceAll("\n", " /")}`);
  assert.match(refusal, /LOG_LEVEL/);
  assert.match(refusal, /PAYMENT_SECRET/);
  assert.equal(refusal.split("\n").length, 3);              // the heading and both problems, at once
});

test("a good environment gives a typed, frozen config, with flags", () => {
  const cfg = loadConfig(good);
  report(`port ${cfg.port} (${typeof cfg.port}), flags ${JSON.stringify(cfg.flags)}`);
  assert.equal(cfg.port, 8080);
  assert.deepEqual(cfg.flags, { new_checkout: true, promo_banner: false });
  assert.throws(() => { (cfg as any).port = 1; });
});

test("the startup log line hides secrets by name and the password inside the database URL", () => {
  const line = JSON.stringify(redact(loadConfig(good)));
  report(`logged: ${line}`);
  assert.ok(!line.includes("hunter2"));
  assert.ok(!line.includes("mp_live_"));
  assert.ok(line.includes("postgres://mama:[hidden]@db.internal/mamaput"));
});

test("release flags past their removal date are listed; ops flags may live on", () => {
  const overdue = overdueFlags([
    { name: "new_checkout", kind: "release", removeBy: "2026-11-15" },
    { name: "promo_banner", kind: "release", removeBy: "2027-01-31" },
    { name: "jollof_ai", kind: "release" },
    { name: "kill_recommendations", kind: "ops" },
  ], "2026-12-01");
  report(`overdue on 2026-12-01: ${overdue.join(", ")}; 10 on/off flags make ${2 ** 10} combinations`);
  assert.deepEqual(overdue, ["new_checkout", "jollof_ai"]);
});
