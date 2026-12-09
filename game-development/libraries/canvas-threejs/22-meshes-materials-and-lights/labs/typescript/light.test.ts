import { test } from "node:test";
import assert from "node:assert/strict";
import { lambert, shade } from "./light.ts";
import { vec } from "./space.ts";

const r3 = (n: number) => Math.round(n * 1000) / 1000;
const up = vec(0, 1, 0);

test("the sun straight overhead lights the floor fully; 60 degrees off, half", () => {
  assert.equal(lambert(up, up), 1);
  const sixty = (60 * Math.PI) / 180;
  assert.equal(r3(lambert(up, vec(Math.sin(sixty), Math.cos(sixty), 0))), 0.5);
});

test("one sun, two faces of a stall: top 0.8, side 0.6", () => {
  const sun = vec(0.6, 0.8, 0);
  assert.equal(r3(lambert(up, sun)), 0.8);
  assert.equal(r3(lambert(vec(1, 0, 0), sun)), 0.6);
});

test("a face turned away gets 0, not negative light", () => {
  assert.equal(lambert(up, vec(0, -1, 0)), 0);
});

test("with ambient 0.25: the top shows 0.85 of its colour, a face turned away 0.25", () => {
  assert.equal(r3(shade(up, vec(0.6, 0.8, 0))), 0.85);
  assert.equal(shade(vec(1, 0, 0), vec(-1, 0, 0)), 0.25);
});
