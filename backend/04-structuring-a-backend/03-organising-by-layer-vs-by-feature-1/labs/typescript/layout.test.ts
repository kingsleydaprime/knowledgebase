import { test } from "node:test";
import assert from "node:assert/strict";
import { foldersTouched, violations } from "./layout.ts";

const report = (s: string) => console.log(`  # ${s}`);

// The ticket: let customers use a discount code on an order. Same five edits, two layouts.
const byLayer = [
  "controllers/orders.controller.ts",
  "services/orders.service.ts",
  "repositories/orders.repository.ts",
  "dtos/create-order.dto.ts",
  "tests/orders.test.ts",
];
const byFeature = [
  "features/orders/orders.controller.ts",
  "features/orders/orders.service.ts",
  "features/orders/orders.repository.ts",
  "features/orders/create-order.dto.ts",
  "features/orders/orders.test.ts",
];

test("one change opens five folders by layer, one by feature", () => {
  report(`by layer: ${foldersTouched(byLayer).join(", ")}`);
  report(`by feature: ${foldersTouched(byFeature).join(", ")}`);
  assert.equal(foldersTouched(byLayer).length, 5);
  assert.deepEqual(foldersTouched(byFeature), ["features/orders"]);
});

test("a feature may use another through its index.ts, and its own files freely", () => {
  assert.deepEqual(
    violations({
      "features/orders/orders.service.ts": ["features/customers/index.ts", "features/orders/orders.repository.ts", "shared/db.ts"],
    }),
    [],
  );
});

test("reaching into another feature's insides is caught", () => {
  const found = violations({ "features/orders/orders.service.ts": ["features/customers/customers.repository.ts"] });
  report(found[0]);
  assert.equal(found.length, 1);
  assert.match(found[0], /use features\/customers\/index\.ts/);
});

test("shared/ importing a feature is caught, even through its index.ts", () => {
  const found = violations({ "shared/receipt.ts": ["features/orders/index.ts"] });
  assert.equal(found.length, 1);
  assert.match(found[0], /shared\/ must not depend on a feature/);
});
