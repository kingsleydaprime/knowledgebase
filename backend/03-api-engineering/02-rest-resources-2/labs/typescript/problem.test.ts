import { test } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { problems, readJson, safe, sendProblem, validateOrder } from "./problem.ts";

test("validateOrder collects every bad field", () => {
  assert.deepEqual(validateOrder({ dish: "jollof", plates: 2 }), []);
  assert.deepEqual(validateOrder({ dish: "", plates: 0 }).map((e) => e.field), ["dish", "plates"]);
  assert.deepEqual(validateOrder({ dish: "suya", plates: 2.5 }).map((e) => e.field), ["plates"]);
  assert.deepEqual(validateOrder({ dish: "suya", plates: 21 }).map((e) => e.field), ["plates"]);
  assert.deepEqual(validateOrder(null).map((e) => e.field), ["dish", "plates"]);
});

test("a server that answers every failure as problem+json", async () => {
  const server = http.createServer(safe(async (req, res) => {
    if (req.url === "/boom") throw new Error("database password is hunter2");
    const body = await readJson(req);
    if (!body.ok) return sendProblem(res, body.problem);
    const errors = validateOrder(body.value);
    if (errors.length) return sendProblem(res, problems.invalid(errors));
    res.writeHead(201).end();
  }));
  server.listen(0);
  await once(server, "listening");
  const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  const post = (path: string, body: string) => fetch(base + path, { method: "POST", body });

  const bad = await post("/orders", "{dish: jollof");
  assert.equal(bad.status, 400);
  assert.equal(bad.headers.get("content-type"), "application/problem+json");
  assert.equal((await bad.json()).type, "https://mamaput.example/problems/bad-json");

  const invalid = await post("/orders", JSON.stringify({ dish: "jollof", plates: 0 }));
  assert.equal(invalid.status, 422);
  assert.deepEqual((await invalid.json()).errors, [{ field: "plates", message: "must be a whole number from 1 to 20" }]);

  const ok = await post("/orders", JSON.stringify({ dish: "jollof", plates: 2 }));
  assert.equal(ok.status, 201);

  const original = console.error;
  console.error = () => {}; // keep the test output clean
  const boom = await post("/boom", "{}");
  console.error = original;
  assert.equal(boom.status, 500);
  const text = await boom.text();
  assert.ok(!text.includes("hunter2")); // the secret stayed in the logs
  server.close();
});
