import { test } from "node:test";
import assert from "node:assert/strict";
import { EmptyOrderError, inMemoryRepository, makeOrdersService, SoldOutError } from "./orders.ts";

const report = (s: string) => console.log(`  # ${s}`);

test("a business rule is tested with plain calls: no request, no server", () => {
  const service = makeOrdersService(inMemoryRepository({ jollof: 1 }));
  assert.throws(() => service.place("ada", [{ dish: "jollof", plates: 2 }]), SoldOutError);
});

test("an order takes its plates out of the pot", () => {
  const pots = { jollof: 3 };
  const order = makeOrdersService(inMemoryRepository(pots)).place("ada", [{ dish: "jollof", plates: 2 }]);
  report(`order ${order.id}, jollof left: ${pots.jollof}`);
  assert.equal(order.id, 1);
  assert.equal(pots.jollof, 1);
});

test("an empty order is refused in the business's words", () => {
  const service = makeOrdersService(inMemoryRepository({}));
  assert.throws(() => service.place("ada", []), EmptyOrderError);
});

test("every line is checked before any plate is taken", () => {
  const pots = { jollof: 3, egusi: 2 };
  const service = makeOrdersService(inMemoryRepository(pots));
  assert.throws(() => service.place("ada", [{ dish: "jollof", plates: 1 }, { dish: "egusi", plates: 5 }]), SoldOutError);
  report(`after the refused order: jollof ${pots.jollof}, egusi ${pots.egusi}`);
  assert.deepEqual(pots, { jollof: 3, egusi: 2 });
});
