// Saving progress as versioned JSON. A save from an older version is upgraded;
// a broken save is replaced by a fresh one instead of crashing the game.

export const SAVE_KEY = "rooftop-runner/save";
export const VERSION = 2;

export type SaveV1 = { version: 1; bestTime: number | null };
export type Save = {
  version: 2;
  bestTimes: Record<string, number>;   // level name → fastest finish, in seconds
  puffPuff: number;                     // collected over all runs
  volume: { music: number; sfx: number };   // dB
};

// The small part of localStorage we use, so tests can pass in a fake.
export type Storage = { getItem(k: string): string | null; setItem(k: string, v: string): void };

export function freshSave(): Save {
  return { version: 2, bestTimes: {}, puffPuff: 0, volume: { music: -12, sfx: 0 } };
}

export function migrate(data: { version?: unknown }): Save {
  if (data.version === 2) return data as Save;
  if (data.version === 1) {
    const old = data as SaveV1;
    const save = freshSave();
    if (old.bestTime !== null) save.bestTimes["level1"] = old.bestTime;   // v1 only had one level
    return save;
  }
  throw new Error(`unknown save version ${String(data.version)}`);
}

export function load(storage: Storage): Save {
  const text = storage.getItem(SAVE_KEY);
  if (text === null) return freshSave();
  try {
    return migrate(JSON.parse(text));
  } catch {
    return freshSave();   // corrupt or from the future: start again rather than crash
  }
}

export function store(storage: Storage, save: Save): void {
  storage.setItem(SAVE_KEY, JSON.stringify(save));
}

// Record a finish; returns true if it's a new best.
export function recordFinish(save: Save, level: string, seconds: number): boolean {
  const best = save.bestTimes[level];
  if (best !== undefined && best <= seconds) return false;
  save.bestTimes[level] = seconds;
  return true;
}
