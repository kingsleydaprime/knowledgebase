// The game's screens as a state machine: one mode at a time, and a table of
// which event moves to which mode.

export type Mode = "title" | "playing" | "paused" | "won" | "over";
export type GameEvent = "start" | "pause" | "resume" | "reachFlag" | "loseLastLife" | "backToTitle";

const NEXT: Record<Mode, Partial<Record<GameEvent, Mode>>> = {
  title: { start: "playing" },
  playing: { pause: "paused", reachFlag: "won", loseLastLife: "over" },
  paused: { resume: "playing", backToTitle: "title" },
  won: { backToTitle: "title" },
  over: { start: "playing", backToTitle: "title" },
};

// An event that makes no sense in this mode is ignored, not an error.
export function next(mode: Mode, event: GameEvent): Mode {
  return NEXT[mode][event] ?? mode;
}

// Only "playing" moves the world. Every mode still draws.
export function simulates(mode: Mode): boolean {
  return mode === "playing";
}
