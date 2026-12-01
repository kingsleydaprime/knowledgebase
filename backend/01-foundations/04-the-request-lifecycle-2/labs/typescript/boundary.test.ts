import { test } from "node:test";
import assert from "node:assert/strict";
import {
  NotFoundError, OutOfStockError, parseCreateOrder, seedStore, toHttp, toOrderResponse, toUserResponse, UnauthorizedError, ValidationError,
} from "./boundary.ts";

const report = (s: string) => console.log(`  # ${s}`);
const issues = (input: unknown) => {
  try {
    parseCreateOrder(input);
    return [];
  } catch (err) {
    return (err as ValidationError).issues;
  }
};

test("parse, don't validate: one typed value out, or every problem at once", () => {
  assert.deepEqual(parseCreateOrder({ dish: "jollof", plates: 2 }), { dish: "jollof", plates: 2 });
  assert.deepEqual(issues({ dish: "jollof", plates: 2, status: "paid", customerId: "c8" }), ["unknown field: status", "unknown field: customerId"]);
  assert.deepEqual(issues({ dish: "'; drop table", plates: 1.5 }), ["dish must be a name like jollof", "plates must be a whole number from 1 to 100"]);
  assert.deepEqual(issues({ dish: "jollof", plates: "2" }), ["plates must be a whole number from 1 to 100"]); // a string isn't a number
  assert.deepEqual(issues([1, 2]), ["body must be a JSON object"]);
  report(`{ plates: "2" } → ${issues({ dish: "jollof", plates: "2" })}`);
});

test("ownership in the query: Ada asking for Bola's order gets the same nothing as a missing one", () => {
  const store = seedStore();
  assert.equal(store.findById("o2")?.customerId, "c8"); // the IDOR-shaped query hands it to anyone
  assert.equal(store.findOwned("o1", "c7")?.dish, "jollof");
  assert.equal(store.findOwned("o2", "c7"), undefined); // Bola's
  assert.equal(store.findOwned("o99", "c7"), undefined); // nobody's
});

test("response shapes list what may leave: no password hash, no fraud score", () => {
  const store = seedStore();
  const me = toUserResponse(store.users.get("token-ada")!);
  const order = toOrderResponse(store.orders.get("o1")!);
  report(`GET /me → ${JSON.stringify(me)}`);
  assert.deepEqual(me, { id: "c7", name: "Ada", email: "ada@example.test" });
  assert.deepEqual(order, { id: "o1", dish: "jollof", plates: 1, status: "placed" });
});

test("one table turns errors into status codes, and a 500 keeps its secrets", () => {
  assert.equal(toHttp(new ValidationError(["x"]), "r1").status, 422);
  assert.deepEqual(toHttp(new UnauthorizedError(), "r1").headers, { "www-authenticate": "Bearer" });
  assert.equal(toHttp(new NotFoundError(), "r1").status, 404);
  assert.equal(toHttp(new OutOfStockError(), "r1").status, 409);
  const bug = toHttp(new Error("connect ECONNREFUSED db.internal:5432 as mamaput_admin"), "req-42");
  report(`a bug becomes ${bug.status} ${JSON.stringify(bug.body)}`);
  assert.deepEqual(bug, { status: 500, body: { error: "internal error", requestId: "req-42" } });
});
