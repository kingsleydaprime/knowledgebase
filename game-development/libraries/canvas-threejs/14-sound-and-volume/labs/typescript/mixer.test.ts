import { test } from "node:test";
import assert from "node:assert/strict";
import { dbToGain, effectiveGain, gainToDb } from "./mixer.ts";

const near = (a: number, b: number, tol = 0.0005) => Math.abs(a - b) <= tol;

test("decibels to gain", () => {
  assert.equal(dbToGain(0), 1);
  assert.ok(near(dbToGain(-6), 0.501));
  assert.ok(near(dbToGain(-12), 0.251));
  assert.ok(near(dbToGain(-20), 0.1));
});

test("gain to decibels: halving is about −6 dB", () => {
  assert.ok(near(gainToDb(0.5), -6.02, 0.005));
});

test("buses add in decibels: master −6 and music −12 give 0.126", () => {
  assert.ok(near(effectiveGain({ master: -6, music: -12, sfx: 0 }, "music"), 0.126));
  assert.ok(near(effectiveGain({ master: -6, music: -12, sfx: 0 }, "sfx"), 0.501));
});
