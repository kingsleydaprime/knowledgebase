import { test } from "node:test";
import assert from "node:assert/strict";
import { catcher, compose, layer, timing, type Middleware, type Traced } from "./onion.ts";

const report = (s: string) => console.log(`  # ${s}`);
const handler = (said: string): Middleware<Traced> => async (ctx) => void ctx.trace.push(said);
const boom: Middleware<Traced> = async () => {
  throw new Error("boom");
};

test("the onion: each layer runs on the way in and on the way out", async () => {
  const ctx: Traced = { trace: [] };
  await compose([layer("timing"), layer("auth"), handler("handler")])(ctx);
  report(ctx.trace.join(" → "));
  assert.deepEqual(ctx.trace, ["timing in", "auth in", "handler", "auth out", "timing out"]);
});

test("a throw skips the rest of the way in, and the way out of every layer without a finally", async () => {
  const durations: number[] = [];
  const ctx: Traced = { trace: [] };
  await compose([catcher, timing(durations), layer("auth"), boom, handler("never reached")])(ctx);
  report(ctx.trace.join(" → "));
  assert.deepEqual(ctx.trace, ["auth in", "timing out (finally)", "caught: boom"]);
  assert.equal(durations.length, 1); // the failed request was still timed
});

test("with no catcher outside, the error escapes the whole stack", async () => {
  await assert.rejects(compose([timing([]), boom])({ trace: [] }), /boom/);
});

test("calling next() twice is a bug, and compose says so", async () => {
  const twice: Middleware<Traced> = async (_ctx, next) => {
    await next();
    await next();
  };
  await assert.rejects(compose([twice, handler("handler")])({ trace: [] }), /next\(\) called twice/);
});
