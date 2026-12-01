import { test } from "node:test";
import assert from "node:assert/strict";
import { ALLOWED_ORIGIN, startApp } from "./app.ts";

const report = (s: string) => console.log(`  # ${s}`);
const ada = { authorization: "Bearer token-ada" };

async function call(url: string, path: string, init: RequestInit = {}) {
  const res = await fetch(url + path, init);
  const text = await res.text();
  return { status: res.status, headers: res.headers, text, body: text ? JSON.parse(text) : null };
}

test("the right order, end to end: authenticated, parsed, handled, serialised", async () => {
  const app = await startApp();
  try {
    const placed = await call(app.url, "/orders", { method: "POST", headers: { ...ada, "content-type": "application/json" }, body: JSON.stringify({ dish: "jollof", plates: 2 }) });
    assert.equal(placed.status, 201);
    assert.deepEqual(placed.body, { id: "o3", dish: "jollof", plates: 2, status: "placed" }); // no customerId, no internalNotes
    assert.equal(app.state.store.stock.get("jollof"), 1);
    const theirs = await call(app.url, "/orders/o2", { headers: ada });
    const missing = await call(app.url, "/orders/o99", { headers: ada });
    assert.deepEqual([theirs.status, theirs.text], [missing.status, missing.text]); // Bola's order looks like no order
  } finally {
    await app.close();
  }
});

test("every failure gets its own status, and a 500 says nothing useful to an attacker", async () => {
  const app = await startApp({ bodyLimit: 1024 });
  const post = (body: string) => call(app.url, "/orders", { method: "POST", headers: { ...ada, "content-type": "application/json" }, body });
  try {
    assert.equal((await call(app.url, "/me")).status, 401);
    assert.equal((await call(app.url, "/nowhere", { headers: ada })).status, 404);
    const wrongMethod = await call(app.url, "/orders", { method: "DELETE", headers: ada });
    assert.deepEqual([wrongMethod.status, wrongMethod.headers.get("allow")], [405, "POST"]);
    assert.equal((await post("{not json")).status, 400);
    assert.equal((await post(JSON.stringify({ dish: "jollof", plates: 0 }))).status, 422);
    assert.equal((await post(JSON.stringify({ dish: "jollof", plates: 1, note: "x".repeat(2000) }))).status, 413); // refused before parsing
    assert.equal((await post(JSON.stringify({ dish: "jollof", plates: 4 }))).status, 409); // only 3 plates left

    const boom = await call(app.url, "/boom", { headers: ada });
    const id = boom.headers.get("x-request-id");
    assert.deepEqual([boom.status, boom.body], [500, { error: "internal error", requestId: id }]);
    assert.ok(!boom.text.includes("db.internal")); // no detail for the client
    assert.match(app.state.logs.find((l) => l.requestId === id)!.message, /ECONNREFUSED db\.internal:5432/); // it's in the log
  } finally {
    await app.close();
  }
});

test("the request id: kept when sane, replaced when not", async () => {
  const app = await startApp();
  try {
    assert.equal((await call(app.url, "/health", { headers: { "x-request-id": "edge-7f3a" } })).headers.get("x-request-id"), "edge-7f3a");
    const forged = (await call(app.url, "/health", { headers: { "x-request-id": "a".repeat(500) } })).headers.get("x-request-id");
    assert.match(forged!, /^[0-9a-f-]{36}$/); // a fresh UUID instead of 500 bytes of someone else's choosing in our logs
  } finally {
    await app.close();
  }
});

test("order matters: a rate limit in front of auth makes guessing tokens cheap to refuse", async () => {
  const guess = async (url: string) => {
    const statuses = [];
    for (let i = 0; i < 8; i++) statuses.push((await call(url, "/me", { headers: { authorization: `Bearer guess-${i}` } })).status);
    return statuses;
  };
  const right = await startApp({ rateLimit: 5 });
  const wrong = await startApp({ rateLimit: 5, stack: (p) => [p.requestId, p.metrics, p.errors, p.cors, p.authenticate, p.rateLimit] });
  try {
    const r = await guess(right.url), w = await guess(wrong.url);
    report(`limit first: ${r.join(" ")} (${right.state.authChecks} checks) | auth first: ${w.join(" ")} (${wrong.state.authChecks} checks)`);
    assert.deepEqual(r, [401, 401, 401, 401, 401, 429, 429, 429]);
    assert.equal(right.state.authChecks, 5); // three guesses never reached the expensive check
    assert.deepEqual(w, [401, 401, 401, 401, 401, 401, 401, 401]);
    assert.equal(wrong.state.authChecks, 8); // a failed guess throws before it ever reaches the limit
  } finally {
    await right.close();
    await wrong.close();
  }
});

test("order matters: auth in front of CORS breaks every browser, while curl works fine", async () => {
  const preflight = { method: "OPTIONS", headers: { origin: ALLOWED_ORIGIN, "access-control-request-method": "POST", "access-control-request-headers": "authorization" } };
  const right = await startApp();
  const wrong = await startApp({ stack: (p) => [p.requestId, p.metrics, p.errors, p.rateLimit, p.authenticate, p.cors] });
  try {
    const ok = await call(right.url, "/orders", preflight);
    assert.deepEqual([ok.status, ok.headers.get("access-control-allow-origin")], [204, ALLOWED_ORIGIN]);
    assert.equal((await call(wrong.url, "/orders", preflight)).status, 401); // no token on a preflight, so the browser never sends the POST
    assert.equal((await call(wrong.url, "/me", { headers: ada })).status, 200); // and curl, which skips preflights, sees nothing wrong
  } finally {
    await right.close();
    await wrong.close();
  }
});

test("order matters: an error handler inside the rate limiter turns 'slow down' into 'we broke'", async () => {
  const app = await startApp({ rateLimit: 1, stack: (p) => [p.requestId, p.metrics, p.cors, p.rateLimit, p.errors, p.authenticate] });
  try {
    assert.equal((await call(app.url, "/me", { headers: ada })).status, 200);
    assert.equal((await call(app.url, "/me", { headers: ada })).status, 500); // the 429 escaped unmapped
  } finally {
    await app.close();
  }
});

test("metrics by route template: 20 different order ids are 2 series, not 20", async () => {
  const app = await startApp();
  try {
    for (let i = 1; i <= 20; i++) await call(app.url, `/orders/o${i}`, { headers: ada });
    const keys = [...app.state.series.keys()].sort();
    report(`series: ${keys.join(", ")}; raw paths: ${app.state.rawPaths.size}`);
    assert.deepEqual(keys, ["GET /orders/:id 200", "GET /orders/:id 404"]); // only o1 is Ada's
    assert.equal(app.state.series.get("GET /orders/:id 200"), 1);
    assert.equal(app.state.rawPaths.size, 20); // keyed by raw path, every new id would be a new series, forever
  } finally {
    await app.close();
  }
});
