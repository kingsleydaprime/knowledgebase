import { test } from "node:test";
import assert from "node:assert/strict";
import { type GameEvent, type Mode, next, simulates } from "./modes.ts";

test("a whole game: title, play, pause, resume, win, back to the title", () => {
  let mode: Mode = "title";
  const events: GameEvent[] = ["start", "pause", "resume", "reachFlag", "backToTitle"];
  const seen = events.map((e) => (mode = next(mode, e)));
  assert.deepEqual(seen, ["playing", "paused", "playing", "won", "title"]);
});

test("events that make no sense here are ignored", () => {
  assert.equal(next("title", "pause"), "title");
  assert.equal(next("paused", "pause"), "paused");
  assert.equal(next("won", "loseLastLife"), "won");
});

test("game over can restart", () => {
  assert.equal(next(next("playing", "loseLastLife"), "start"), "playing");
});

test("only playing moves the world", () => {
  const modes: Mode[] = ["title", "playing", "paused", "won", "over"];
  assert.deepEqual(modes.filter(simulates), ["playing"]);
});
