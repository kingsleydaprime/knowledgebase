import { test } from "node:test";
import assert from "node:assert/strict";
import { collect, goatBump, goatChoice, newRound, reachExit, tick } from "./round.ts";

const LIST = ["T", "Y", "O", "R", "F"];

test("37.5 s of shopping and one bump leave 72.5 s", () => {
  const r = newRound(LIST);
  for (let i = 0; i < 2250; i++) tick(r, 1 / 60);   // 2250 steps of 1/60 s = 37.5 s
  goatBump(r);
  assert.equal(Math.round(r.timeLeft * 1000) / 1000, 72.5);
  assert.equal(r.state, "shopping");
});

test("a bump with 5 s left runs the clock out: lost", () => {
  const r = newRound(LIST);
  r.timeLeft = 5;
  goatBump(r);
  assert.equal(r.timeLeft, 0);
  assert.equal(r.state, "lost");
});

test("an item counts once, and only if it's on the list", () => {
  const r = newRound(LIST);
  assert.equal(collect(r, "Y"), true);
  assert.equal(collect(r, "Y"), false);
  assert.equal(collect(r, "Z"), false);
  assert.equal(r.got.size, 1);
});

test("the exit wins only with all five; after that the clock stops", () => {
  const r = newRound(LIST);
  collect(r, "T");
  reachExit(r);
  assert.equal(r.state, "shopping");
  for (const c of LIST) collect(r, c);
  reachExit(r);
  assert.equal(r.state, "won");
  const left = r.timeLeft;
  tick(r, 1);
  assert.equal(r.timeLeft, left);
});

test("the goat: home for 3 s after a bump, then chase inside 10 m, else wander", () => {
  assert.equal(goatChoice(1, 7), "home");
  assert.equal(goatChoice(4, 7), "chase");
  assert.equal(goatChoice(4, 15), "wander");
  assert.equal(goatChoice(4, 10), "chase");
});
