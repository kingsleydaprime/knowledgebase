import { test } from "node:test";
import assert from "node:assert/strict";
import { recordCall, splitVersion, toV1, toV2, v1Callers, versionHeaders } from "./versions.ts";

const order = { id: 7, dish: "jollof", plates: 2, totalKobo: 450_000 };

test("one order, two views", () => {
  assert.deepEqual(toV1(order), { id: 7, dish: "jollof", plates: 2, price: 4500 });
  assert.deepEqual(toV2(order), { id: 7, items: [{ dish: "jollof", plates: 2 }], total: { amount: 450000, currency: "NGN" } });
});

test("v1 responses carry the retirement headers, v2 doesn't", () => {
  assert.deepEqual(versionHeaders("v1"), {
    Deprecation: "@1796083200",
    Sunset: "Wed, 30 Jun 2027 23:59:59 GMT",
    Link: '</v2/orders>; rel="successor-version"',
  });
  assert.deepEqual(versionHeaders("v2"), {});
});

test("splitting the version off the path", () => {
  assert.deepEqual(splitVersion("/v1/orders/7"), { version: "v1", path: "/orders/7" });
  assert.deepEqual(splitVersion("/v2/orders"), { version: "v2", path: "/orders" });
  assert.equal(splitVersion("/v3/orders"), null);
  assert.equal(splitVersion("/orders"), null);
});

test("counting who still calls v1", () => {
  recordCall("v1", "chops-app");
  recordCall("v1", "chops-app");
  recordCall("v2", "chops-app");
  recordCall("v1", "kitchen-tablet");
  assert.deepEqual([...v1Callers], [["chops-app", 2], ["kitchen-tablet", 1]]);
});
