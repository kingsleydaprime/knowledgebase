import { test } from "node:test";
import assert from "node:assert/strict";
import { compose, requestContext } from "./scope.ts";

const report = (s: string) => console.log(`  # ${s}`);

test("BUG: a per-request field on a shared instance records the wrong user", async () => {
  const { log, buggy } = compose();
  const handle = async (user: string) => {
    buggy.setUser(user);
    await buggy.record("viewed order 7");
  };
  await Promise.all([handle("ada"), handle("bola")]); // two requests at once
  report(`buggy: ${log.entries.join(" | ")}`);
  assert.deepEqual(log.entries, ["bola: viewed order 7", "bola: viewed order 7"]);
});

test("FIX 1: pass request data as an argument", async () => {
  const { log, audit } = compose();
  await Promise.all([audit.record("ada", "viewed order 7"), audit.record("bola", "viewed order 7")]);
  assert.deepEqual(log.entries.sort(), ["ada: viewed order 7", "bola: viewed order 7"]);
});

test("FIX 2: AsyncLocalStorage gives each request its own context", async () => {
  const { log, contextAudit } = compose();
  const handle = (user: string) => requestContext.run({ user }, () => contextAudit.record("viewed order 7"));
  await Promise.all([handle("ada"), handle("bola")]);
  assert.deepEqual(log.entries.sort(), ["ada: viewed order 7", "bola: viewed order 7"]);
});
