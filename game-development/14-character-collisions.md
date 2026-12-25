---
id: 942ce9d4-7513-42e3-8c2d-f88549fbea92
---

# Character Collisions

**Character collisions are characters touching each other, where instead of a push-back something happens: a goat stomped, a life lost, a puff-puff collected, the level won.**

## Before you start
<!-- bite: e8690f73-6a6c-4b70-a7e2-ef84090ef08e -->

You've done [[game-development/08-collision-detection|Collision Detection]] and [[game-development/13-enemy-state-machines|Enemy State Machines]].

After this lesson you will be able to:

- tell a stomp from a hit using the previous step's position and the direction of movement;
- choose what each outcome does (bounce, lose a life, respawn);
- handle collectables and the goal with the same overlap test.

## What character collisions are
<!-- bite: a2892d9b-b217-4fee-840c-0967afaad013 -->

Ada and a goat touch. Who loses? The overlap looks the same either way; the answer is where she was a moment ago. Tiles push characters back; characters touching **each other** usually don't push at all. So these collisions are detection (the overlap test) followed by a **game rule**, not a push-back.

The hard part is the rule for the goat, because "Ada overlaps the goat" is true both when she lands on it and when she walks into it.

## Think of it like this
<!-- bite: b1430715-7f7f-482c-8799-0b6ab4831fd8 -->

Two photos of a football match can look the same: a player's boot touching another player's leg. Whether it's a fair tackle or a foul depends on what happened just before: where the boot came from. The referee replays the moment before contact. The game does the same with one number: where Ada's feet were in the previous step. Where the picture stops working: a referee can be wrong; the rule is applied the same way every time.

## Terms used in this lesson
<!-- bite: 2df0c057-74c0-49dc-814b-48be66045d7f -->

1. **Stomp**: A stomp is Ada landing on top of a goat while falling. The goat is defeated and Ada bounces up.
2. **Hurt**: Hurt is any other touch between Ada and a goat. Ada loses a life and goes back to the start.
3. **Previous bottom**: The previous bottom is the y of Ada's feet before this step's move. It's saved before moving.
4. **Slack**: The slack is a small allowance, here 4 px, so a stomp still counts when her feet were very slightly below the goat's top last step.

## 1. The rule
<!-- bite: ec3f2809-4481-4187-b624-1c93b1d92773 -->

It's a stomp when all three are true:

1. Ada and the goat overlap now.
2. Ada is falling (`vy` > 0).
3. Last step, her feet were at or above the goat's top, give or take the 4 px slack: previous bottom ≤ goat's top + 4.

Anything else that overlaps is **hurt**.

![Stomp or hurt: falling with feet at 234 last step, above the goat's top at 236 plus 4, is a stomp; walking in from the side with feet at 256 is hurt](images/gd-stomp-vs-hurt.svg)

## 2. Worked examples
<!-- bite: 1c1c4b5d-4d55-4aea-9375-b21c61a9e1cd -->

The goat is at (388, 236), 24 × 20, so its top is y = 236 and the stomp line is 236 + 4 = **240**. Ada is 20 × 28.

**Example 1: falling onto it.** Ada is now at (390, 210), falling at `vy` = 300. Last step her feet were at 234.

- Overlap? x: 390 < 412 and 388 < 410, yes. y: 210 < 256 and 236 < 238, yes.
- Falling? 300 > 0, yes.
- 234 ≤ 240? Yes. → **stomp.**

## 2. Worked examples: from the side, and from too low
<!-- bite: 6d2d2e77-0610-4b27-a516-110ff067be0e -->

**Example 2: walking into it.** Ada is at (370, 228), `vy` = 0 (standing on the roof), feet last step at 256.

- Overlap? x: 370 < 412 and 388 < 390, yes. y: 228 < 256 and 236 < 256, yes.
- Falling? `vy` = 0, no. → **hurt.**

**Example 3: falling, but from too low.** Ada is at (390, 214), falling at `vy` = 300, feet last step at 248.

- Overlap: yes. Falling: yes.
- 248 ≤ 240? No: she was already below the goat's top, so she came in from the side. → **hurt.**

## 3. What each outcome does
<!-- bite: 22895019-a73f-4d32-8d92-c38bd31b5256 -->

| Outcome | What happens |
|---|---|
| stomp | goat defeated (stops moving and drawing); Ada's `vy` = −400, a bounce, and a sound |
| hurt | Ada loses a life; with lives left she goes back to the start; with none, the game is over |

The bounce matters for feel: it rewards the stomp and lifts Ada clear, so she isn't still overlapping next step.

## 4. The same test for everything else
<!-- bite: 5da5c707-cd79-4521-8bdb-5cf0571bfe79 -->

Puff-puff and the flag use the same overlap test with simpler rules:

- **Puff-puff** (16 × 16 boxes): overlap → collected, counter up, short sound. Mark it collected so it isn't counted twice.
- **The flag** (one tile): overlap → level won.
- **Falling off the level:** not an overlap at all, but the same kind of rule: Ada's top below the level's bottom → hurt.

## Common pitfalls
<!-- bite: 05c58b87-8ca9-44f4-9012-76c737c44193 -->

1. **Using the current position to decide.** By the time they overlap, her feet are always below the goat's top. Save the position before moving.
2. **No slack.** At 15 px a step, Ada can go from 2 px above the goat to 13 px into it in one step. With no slack, some honest stomps count as hurt.
3. **Counting a collectable every step.** Without a "collected" flag, standing on a puff-puff scores 60 a second.
4. **No bounce.** Without it Ada is still overlapping the goat's last position next step, and depending on the order of checks she can be hurt by the goat she just stomped.

## Check your understanding
<!-- bite: bdb90d60-ed41-4059-91a0-54058e1f34a7 -->

1. <!-- q: mcq id="f1a2b3c5" -->
   Why does the stomp rule need Ada's feet from the previous step?

   - [x] because at the moment of overlap, a landing and a walk-in can look the same
   - [ ] because the current position isn't known yet
   - [ ] to save memory
   - [ ] because the goat moves first

   <details><summary>Answer</summary>

   Overlap alone can't say how they met. Where her feet were just before tells you whether she came from above.

   </details>

2. <!-- q: mcq id="d5e6f7a0" -->
   A goat's top is at y = 300 and the slack is 4 px. Ada is falling and overlapping it; her feet were at 302 last step. Stomp or hurt?

   - [x] stomp
   - [ ] hurt

   <details><summary>Answer</summary>

   302 ≤ 300 + 4 = 304, and she's falling: stomp.

   </details>

3. <!-- q: mcq id="b9c0d1e4" -->
   Same goat (top 300, slack 4). Ada is falling and overlapping it; her feet were at 310 last step. Stomp or hurt?

   - [ ] stomp
   - [x] hurt

   <details><summary>Answer</summary>

   310 > 304: she was already lower than the goat's top, so she came from the side. Hurt.

   </details>

4. <!-- q: open id="f3a4b5c8" -->
   Why does a stomp bounce Ada upwards instead of just letting her land on the goat?

   <details><summary>Answer</summary>

   The bounce rewards the stomp and feels good, and it lifts her clear of the goat's box straight away. Without it she'd still overlap the goat next step, which can cause a second, wrong collision.

   </details>

## Check your understanding: worked problems
<!-- bite: 9b5676f9-841e-42f2-800c-043c95ecb7b7 -->

1. <!-- q: mcq id="d7e8f9a2" -->
   A goat is at (500, 200), 24 × 20. Ada (20 × 28) is at (510, 180), `vy` = 200, and her feet were at 203 last step. Slack is 4. What happens?

   - [x] stomp
   - [ ] hurt
   - [ ] nothing: they don't overlap

   <details><summary>Answer</summary>

   Overlap: x 510 < 524 and 500 < 530; y 180 < 220 and 200 < 208: yes. Falling: yes. 203 ≤ 200 + 4 = 204: yes. Stomp.

   </details>

## Before moving on
<!-- bite: 8b71b632-cb8b-46e5-91bc-0ff33a85fa79 -->

You can decide stomp or hurt by hand from two boxes, a velocity and the previous feet position.

**Next:** [[game-development/15-game-audio|Game Audio]]. Stomps, jumps and puff-puff happen silently. Sound is half of how a game feels.

## Do it in your tool
<!-- bite: daf2ad33-8130-4089-933b-a32e0cc8b306 -->

- [[game-development/libraries/canvas-threejs/14-goats-2/index|Canvas and Three.js: Goats 2]]

## About this lesson
<!-- bite: c946e642-de9f-4640-943d-c0862a60b936 -->

- **Level:** intermediate. A core lesson of [[game-development/index|Game Development]].
- **Checked:** the three examples (stomp, hurt, hurt) are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
