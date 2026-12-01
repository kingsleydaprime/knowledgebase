import { test } from "node:test";
import assert from "node:assert/strict";
import { auth, forgetful, logger, mamaPutRoutes, matchPath, startServer } from "./http.ts";

const report = (s: string) => console.log(`  # ${s}`);
const ada = { authorization: "Bearer ada" };

test("routing matches a template against a path, and pulls out the parameters", () => {
  assert.deepEqual(matchPath("/orders/:id", "/orders/7"), { id: "7" });
  assert.equal(matchPath("/orders/:id", "/orders"), null); // a different number of segments
  assert.equal(matchPath("/orders/:id", "/menu/7"), null); // a fixed segment that differs
  assert.deepEqual(matchPath("/orders", "/orders"), {});
});

test("three places input comes from: the path, the query string and the body", async () => {
  const app = startServer(mamaPutRoutes(), [auth]);
  const url = await app.ready;
  try {
    const one = await (await fetch(`${url}/orders/2`, { headers: ada })).json(); // the path
    assert.equal(one.dish, "egusi");
    const paid = await (await fetch(`${url}/orders?status=paid`, { headers: ada })).json(); // the query string
    assert.deepEqual(paid.map((o: { id: number }) => o.id), [1]);
    const res = await fetch(`${url}/orders`, { method: "POST", headers: ada, body: JSON.stringify({ dish: "jollof", plates: 3 }) }); // the body
    report(`POST /orders: ${res.status}, location ${res.headers.get("location")}`);
    assert.deepEqual([res.status, res.headers.get("location")], [201, "/orders/3"]);
  } finally {
    await app.close();
  }
});

test("a path nobody serves is 404; a path served under another method is 405 with Allow", async () => {
  const app = startServer(mamaPutRoutes(), [auth]);
  const url = await app.ready;
  try {
    assert.equal((await fetch(`${url}/menu`, { headers: ada })).status, 404);
    const res = await fetch(`${url}/orders`, { method: "DELETE", headers: ada });
    report(`DELETE /orders: ${res.status}, allow: ${res.headers.get("allow")}`);
    assert.deepEqual([res.status, res.headers.get("allow")], [405, "GET, POST"]);
  } finally {
    await app.close();
  }
});

test("middleware can stop the chain: no customer, no handler", async () => {
  const lines: string[] = [];
  const app = startServer(mamaPutRoutes(), [auth, logger(lines)]);
  const url = await app.ready;
  try {
    assert.equal((await fetch(`${url}/orders`)).status, 401);
    assert.deepEqual(lines, []); // auth answered and never called next(), so the logger after it never ran
  } finally {
    await app.close();
  }
});

test("order matters: a logger before auth writes customer=undefined", async () => {
  const before: string[] = [], after: string[] = [];
  const wrong = startServer(mamaPutRoutes(), [logger(before), auth]);
  const right = startServer(mamaPutRoutes(), [auth, logger(after)]);
  try {
    await fetch(`${await wrong.ready}/orders`, { headers: ada });
    await fetch(`${await right.ready}/orders`, { headers: ada });
    report(`logger first: ${before[0]} | auth first: ${after[0]}`);
    assert.deepEqual(before, ["GET /orders customer=undefined"]); // auth hadn't run yet
    assert.deepEqual(after, ["GET /orders customer=ada"]);
  } finally {
    await wrong.close();
    await right.close();
  }
});

test("a middleware that forgets next() leaves the request hanging", async () => {
  const app = startServer(mamaPutRoutes(), [forgetful, auth]);
  const url = await app.ready;
  try {
    await assert.rejects(fetch(`${url}/orders`, { headers: ada, signal: AbortSignal.timeout(500) }), { name: "TimeoutError" });
  } finally {
    await app.close();
  }
});
