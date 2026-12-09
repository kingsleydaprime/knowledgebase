import { test } from "node:test";
import assert from "node:assert/strict";
import { Input } from "./input.ts";

test("a press is pressed for one step, held until the key comes up", () => {
  const input = new Input();
  input.keyDown("Space");
  assert.ok(input.wasPressed("jump") && input.isHeld("jump"));
  input.endStep();
  assert.ok(!input.wasPressed("jump") && input.isHeld("jump"));
  input.keyUp("Space");
  assert.ok(input.wasReleased("jump") && !input.isHeld("jump"));
  input.endStep();
  assert.ok(!input.wasReleased("jump"));
});

test("key repeat is not a second press", () => {
  const input = new Input();
  input.keyDown("Space");
  input.endStep();
  input.keyDown("Space");               // the keyboard repeating while held
  assert.ok(!input.wasPressed("jump"));
});

test("three keys mean jump, and unknown keys are ignored", () => {
  for (const code of ["Space", "KeyW", "ArrowUp"]) {
    const input = new Input();
    input.keyDown(code);
    assert.ok(input.wasPressed("jump"), code);
  }
  const input = new Input();
  input.keyDown("KeyQ");
  assert.equal(input.held.size, 0);
});

test("a tap inside one frame with no step is still seen by the next step", () => {
  const input = new Input();
  input.keyDown("Space");
  input.keyUp("Space");                 // down and up before any step ran
  assert.ok(input.wasPressed("jump") && input.wasReleased("jump") && !input.isHeld("jump"));
});
