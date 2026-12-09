// One round of Market Maze: the list, the clock, goat bumps, winning and losing,
// and the goat's three-branch behaviour tree.
export const ROUND_SECONDS = 120;
export const HIT_PENALTY = 10;     // seconds lost when a goat bumps Ada
export const RUN_HOME_FOR = 3;     // seconds a goat runs home after a bump
export const NOTICE = 10;          // m: a goat chases Ada inside this distance

export type Round = {
  timeLeft: number;
  needed: Set<string>;
  got: Set<string>;
  state: "shopping" | "won" | "lost";
};

export const newRound = (items: string[]): Round => ({ timeLeft: ROUND_SECONDS, needed: new Set(items), got: new Set(), state: "shopping" });

function loseTime(r: Round, seconds: number): void {
  r.timeLeft = Math.max(0, r.timeLeft - seconds);
  if (r.timeLeft === 0) r.state = "lost";
}

export function tick(r: Round, dt: number): void {
  if (r.state === "shopping") loseTime(r, dt);
}

export function goatBump(r: Round): void {
  if (r.state === "shopping") loseTime(r, HIT_PENALTY);
}

// True only the first time an item on the list is picked up.
export function collect(r: Round, code: string): boolean {
  if (r.state !== "shopping" || !r.needed.has(code) || r.got.has(code)) return false;
  r.got.add(code);
  return true;
}

// The exit wins only with everything on the list.
export function reachExit(r: Round): void {
  if (r.state === "shopping" && r.got.size === r.needed.size) r.state = "won";
}

// The goat's behaviour tree: a selector over run home, chase, wander.
export function goatChoice(secondsSinceBump: number, distanceToAda: number): "home" | "chase" | "wander" {
  if (secondsSinceBump < RUN_HOME_FOR) return "home";
  if (distanceToAda <= NOTICE) return "chase";
  return "wander";
}
