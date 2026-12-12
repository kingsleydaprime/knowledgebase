import { test } from "node:test";
import assert from "node:assert/strict";
import { Input } from "./input.ts";
import { parseLevel } from "./level.ts";
import { newPlayer, updatePlayer } from "./player.ts";

const DT = 1 / 60;
// Floor: row 4 from column 4, row 5 under columns 0 to 3.
const level = parseLevel(`
  ..........
  ..........
  ..........
  ..........
  ....######
  ####......
`);

function inAir(coyote: number) {
  const p = newPlayer(6, 1);           // 64 px above the floor: a step of falling won't reach it
  p.coyote = coyote;
  return p;
}

test("coyote time: a press with coyote left still jumps", () => {
  const p = inAir(3), input = new Input();
  input.keyDown("Space");
  updatePlayer(p, input, level, DT);
  assert.ok(p.vy < 0, `vy ${p.vy}`);
});

test("no coyote left: the press doesn't jump", () => {
  const p = inAir(0), input = new Input();
  input.keyDown("Space");
  updatePlayer(p, input, level, DT);
  assert.ok(p.vy > 0);
});

test("jump buffer: pressed a step before landing, jumps the step after", () => {
  const p = newPlayer(1, 4), input = new Input();   // feet 1 px above the row-5 floor
  p.y -= 1; p.vy = 120;
  input.keyDown("Space");
  updatePlayer(p, input, level, DT); input.endStep();      // lands this step, not jumping yet
  assert.ok(p.onGround);
  updatePlayer(p, input, level, DT); input.endStep();      // the remembered press fires
  assert.ok(p.vy < 0);
});

test("jump cut: letting go after 5 steps peaks at 57.6 px instead of 101.7", () => {
  const peak = (releaseAfter: number | null) => {
    const p = newPlayer(1, 4), input = new Input();
    for (let i = 0; i < 3; i++) { updatePlayer(p, input, level, DT); input.endStep(); }   // settle
    const start = p.y;
    input.keyDown("Space");
    let best = 0;
    for (let i = 1; i <= 60; i++) {
      updatePlayer(p, input, level, DT); input.endStep();
      if (releaseAfter !== null && i === releaseAfter) input.keyUp("Space");
      best = Math.max(best, start - p.y);
    }
    return Math.round(best * 10) / 10;
  };
  assert.equal(peak(null), 101.7);
  assert.equal(peak(5), 57.6);
});
