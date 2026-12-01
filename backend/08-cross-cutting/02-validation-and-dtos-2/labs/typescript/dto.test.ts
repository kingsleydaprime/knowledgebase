import { test } from "node:test";
import assert from "node:assert/strict";
import { applyUpdate, parseUpdate, showTrusting, toView, updateTrusting, type CustomerRow } from "./dto.ts";

const report = (s: string) => console.log(`  # ${s}`);
const ada = (): CustomerRow => ({
  id: 7, name: "Ada", email: "ada@example.ng", passwordHash: "$argon2id$v=19$m=65536,t=3,p=4$c2FsdA$aGFzaA",
  role: "customer", walletKobo: 500_000, internalNotes: "asked for a refund twice in November", createdAt: new Date("2025-03-14T10:00:00Z"),
});
const sneaky = { name: "Ada O.", role: "admin", walletKobo: 99_999_900 };

test("mass assignment: the trusting update lets a customer make herself an admin with ₦999,999", () => {
  const after = updateTrusting(ada(), sneaky);
  report(`trusting: role ${after.role}, wallet ${after.walletKobo} kobo`);
  assert.equal(after.role, "admin");
  assert.equal(after.walletKobo, 99_999_900);
});

test("the DTO refuses the fields a customer can't set, and changes nothing", () => {
  const r = parseUpdate(sneaky);
  assert.ok(!r.ok);
  report(`careful: refused ${r.errors.map((e) => `${e.field} (${e.message})`).join(", ")}`);
  assert.deepEqual(r.errors.map((e) => e.field), ["role", "walletKobo"]);
  const ok = parseUpdate({ name: " Ada O. ", email: "Ada@Example.NG" });
  assert.ok(ok.ok);
  const after = applyUpdate(ada(), ok.value);
  report(`a real profile change: name "${after.name}", email ${after.email}, role still ${after.role}`);
  assert.equal(after.role, "customer");
});

test("the trusting response sends the password hash and staff notes; the view sends four fields", () => {
  const raw = showTrusting(ada());
  const view = JSON.stringify(toView(ada()));
  report(`trusting response: ${Object.keys(JSON.parse(raw)).length} fields, has passwordHash: ${raw.includes("passwordHash")}, has internalNotes: ${raw.includes("internalNotes")}`);
  report(`view: ${view}`);
  assert.ok(raw.includes("$argon2id$"));
  assert.deepEqual(Object.keys(JSON.parse(view)), ["id", "name", "email", "memberSince"]);
});

test("a column the database adds later stays private, because the view names its fields", () => {
  const row = { ...ada(), bvn: "22212345678" } as CustomerRow;     // added by a migration next year
  report(`after adding bvn: trusting response has it: ${showTrusting(row).includes("22212345678")}; view has it: ${JSON.stringify(toView(row)).includes("22212345678")}`);
  assert.ok(showTrusting(row).includes("22212345678"));
  assert.ok(!JSON.stringify(toView(row)).includes("22212345678"));
});
