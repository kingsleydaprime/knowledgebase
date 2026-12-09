// What happens when Ada and a goat touch: landing on it from above wins, anything else hurts.
import { type Box, overlaps } from "./collide.ts";

export const STOMP_BOUNCE = 400;   // px/s, Ada's upward speed after a stomp
export const STOMP_SLACK = 4;      // px: her feet may be this far below the goat's top last step

export type Hit = "none" | "stomp" | "hurt";

// prevBottom: where Ada's feet were before this step's move.
export function touch(ada: Box & { vy: number }, prevBottom: number, goat: Box & { alive: boolean }): Hit {
  if (!goat.alive || !overlaps(ada, goat)) return "none";
  if (ada.vy > 0 && prevBottom <= goat.y + STOMP_SLACK) return "stomp";
  return "hurt";
}
