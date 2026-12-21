---
id: 0a921528-05ea-4309-8eb0-9093ad0dbb1c
---

# Movement and Gravity

**In a game, movement is three numbers changing each other every step.**

## Before you start
<!-- bite: 4042f51b-0ba9-41c9-bbd1-682869b55851 -->

You've done [[game-development/05-input-and-actions|Input and Actions]], and you can multiply a speed by a time ([[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]]).

After this lesson you will be able to:

- move a character with position, velocity and acceleration, one step at a time;
- make running speed up and slow down smoothly instead of starting and stopping dead;
- work out how high a jump goes, by formula and by stepping, and say why they differ;
- choose a jump speed for a jump height you want.

## What movement in a game is
<!-- bite: 1a8cf799-6b21-46d2-9d1b-2362528b3a45 -->

We have a steady clock and clean actions. How does "right is held" become Ada speeding up, and a jump that rises and falls? **Position** is where Ada is. **Velocity** is how fast her position changes. **Acceleration** is how fast her velocity changes. Gravity is just an acceleration that always points down.

Each step does two additions, in this order:

```ts
vy += GRAVITY * DT;   // acceleration changes velocity
y  += vy * DT;        // velocity changes position
```

Updating the velocity first and then using the new velocity is called **semi-implicit Euler**. It's the standard choice for games because it stays stable, where the other order slowly gains energy and things bounce higher each time.

## Think of it like this
<!-- bite: 89214a02-8f5f-43b9-93e8-578261d88f1e -->

Push a loaded wheelbarrow. It doesn't jump to full speed; each push adds a little speed, and when you let go it rolls on and slowly stops. Your push is the acceleration, its speed is the velocity, and where it is on the road is the position. Throw a ball up and gravity does the same thing in reverse: every moment it takes away a little upward speed, until the ball stops and comes back down. Where the picture stops working: a game only changes these numbers 60 times a second, not continuously, and that's why its answers are slightly off from the textbook's.

## Terms used in this lesson
<!-- bite: f85406fc-a8f9-471a-9865-2e3a07f83623 -->

1. **Velocity**: Velocity is speed with a direction, in pixels per second. Here `vx` is sideways (positive is right) and `vy` is up and down (positive is **down**, because y grows downwards).
2. **Acceleration**: Acceleration is how fast velocity changes, in pixels per second per second (px/s²).
3. **Gravity**: Gravity is a constant downward acceleration. Rooftop Runner uses 1800 px/s², chosen for how it feels, not copied from real life.
4. **Semi-implicit Euler**: This is the way of stepping where velocity is updated first and the new velocity moves the position.
5. **Approach**: Approach is a small helper that moves a number towards a target by at most a fixed amount, without overshooting. It makes speeding up and slowing down smooth.

## 1. Running: speeding up to a top speed
<!-- bite: 20fc801d-fad1-4c7d-9a41-188d97dc5510 -->

Ada's numbers: top speed 220 px/s, speeding up at 2000 px/s² while a direction is held, slowing at 2400 px/s² when nothing is.

Each step, her velocity approaches the target (220 if right is held) by at most 2000 × 1/60 = 33.3 px/s:

![Holding right from a stand: speed grows by 33.3 px/s each step and reaches the 220 px/s top speed on the 7th step](images/gd-run-speed.svg)

She reaches top speed on the 7th step, about 0.117 s after the key went down: quick enough to feel responsive, slow enough to see. Slowing down is a little faster (2400 px/s²), so she stops in 6 steps. Tuning these few numbers is a large part of how a platformer feels.

## 2. Jumping: rising, slowing, falling
<!-- bite: 7849222f-f5cc-4eb2-a0a2-0f3f5ae79f45 -->

A jump sets `vy` to −620 (upwards). After that, gravity adds 1800 × 1/60 = 30 px/s every step: −620, −590, −560 … until `vy` crosses zero at the top and Ada falls.

![The jump arc step by step: the textbook formula says 106.8 px, the game reaches 101.7 px at step 20](images/gd-jump-arc.svg)

## 2. Jumping: the formula against the game
<!-- bite: 8f2e9bdf-e4ed-4a6f-99a9-920d907985c6 -->

**The formula.** With launch speed v and gravity g, the highest point is v² ÷ 2g. Put in the values: 620² ÷ (2 × 1800) = 384400 ÷ 3600 = **106.8 px**, reached after v ÷ g = 620 ÷ 1800 = 0.344 s.

**The game.** Stepping at 1/60 s, Ada's highest point is **101.7 px**, after 20 steps. Each step moves her by the velocity **after** gravity has already slowed it, so every step is a little short, and the shortfall adds up to 5 px. That's not a bug: it's the same every time, on every computer, because the step is fixed. Tune by playing, and use the formula only to get close.

## 3. Worked examples
<!-- bite: 73581fe2-81bb-4a17-aa18-a82323231223 -->

**Example 1: a jump speed for a height you want.** You want Ada to clear exactly 3 tiles (96 px) by the formula.

- Formula: height = v² ÷ 2g.
- Knowns: height = 96 px, g = 1800 px/s². Unknown: v = ?
- Rearrange: v² = 2g × height, so v = √(2g × height).
- Put in the values: v = √(2 × 1800 × 96) = √345600 = **587.9 px/s**. (In the game she'd reach a little less; add a few px/s and test.)

**Example 2: time to the top.** With v = 620 px/s and g = 1800 px/s²: time = v ÷ g = 620 ÷ 1800 = **0.344 s**, about 21 steps. The game's apex comes at step 20.

## 3. Worked examples: falling speed and the run-up
<!-- bite: 9b17dbc9-96f1-4ee8-8cd3-2d175702b4d5 -->

**Example 3: a top falling speed.** Without a limit, a long fall keeps getting faster. Rooftop Runner caps `vy` at 900 px/s. At 1/60 s that's 900 ÷ 60 = **15 px per step**, less than half a 32 px tile, which matters for collisions in a few lessons' time.

**Example 4: steps to top speed.** With acceleration 2000 px/s² and top speed 220 px/s, each step adds 33.3 px/s. 220 ÷ 33.3 = 6.6, so it takes **7 steps** (the 7th is capped at exactly 220).

## Common pitfalls
<!-- bite: f8496899-b602-488c-9395-ee5f26b31379 -->

1. **Updating position before velocity.** Plain (explicit) Euler gains energy: bouncing things bounce higher each time. Velocity first.
2. **Forgetting y points down.** A jump is a **negative** `vy`; gravity is **positive**.
3. **Real gravity.** 9.8 m/s² converted to pixels feels floaty and slow in a platformer. Games use much stronger gravity and fast jumps; tune by feel.
4. **Instant speed.** Setting `vx = 220` the moment a key is held feels stiff; `approach` gives the few steps of speeding up that make running feel physical.

## Check your understanding
<!-- bite: 8f3e06cc-1165-4e62-a8d9-edc298d3f7ef -->

1. <!-- q: mcq id="c1d2e3f5" -->
   In semi-implicit Euler, which is updated first each step?

   - [x] the velocity, then the position with the new velocity
   - [ ] the position, then the velocity
   - [ ] both at the same time from the old values

   <details><summary>Answer</summary>

   Velocity first. That order stays stable; the other gains energy.

   </details>

2. <!-- q: exact id="a4b5c6d8" answer="25" -->
   Gravity is 1500 px/s² and the game steps at 1/60 s. By how many px/s does gravity change `vy` each step?

   <details><summary>Answer</summary>

   1500 × 1/60 = 25 px/s per step.

   </details>

3. <!-- q: mcq id="e8f9a0b2" -->
   On a canvas, a character is moving upwards. What sign does `vy` have?

   - [ ] positive
   - [x] negative
   - [ ] zero

   <details><summary>Answer</summary>

   Negative, because y grows downwards.

   </details>

4. <!-- q: open id="c2d3e4f6" -->
   The formula says a jump reaches 106.8 px, but in the game it reaches 101.7 px. Is this a bug? Explain.

   <details><summary>Answer</summary>

   No. The game steps in 1/60 s pieces and each step moves by the velocity after gravity has slowed it, so each step comes up slightly short. Because the step is fixed, the result is the same every time on every computer, which is what matters. The formula is a starting point; the game is tuned by playing.

   </details>

## Check your understanding: worked problems
<!-- bite: cbfcdebf-3de4-4c8d-9e1f-6bc74e9426c5 -->

1. <!-- q: exact id="a6b7c8d0" answer="80" tolerance="0.05" -->
   A character jumps at 400 px/s with gravity 1000 px/s². By the formula v² ÷ 2g, how high does it go, in pixels?

   <details><summary>Answer</summary>

   400² ÷ (2 × 1000) = 160000 ÷ 2000 = 80 px.

   </details>

2. <!-- q: exact id="e0f1a2b4" answer="600" tolerance="0.5" -->
   You want a jump 100 px high with gravity 1800 px/s². What launch speed does the formula give, in px/s?

   <details><summary>Answer</summary>

   v = √(2 × 1800 × 100) = √360000 = 600 px/s.

   </details>

3. <!-- q: exact id="c4d5e6f8" answer="0.4" tolerance="0.005" -->
   A character jumps at 720 px/s with gravity 1800 px/s². How many seconds until it reaches the top, by the formula v ÷ g?

   <details><summary>Answer</summary>

   720 ÷ 1800 = 0.4 s.

   </details>

4. <!-- q: exact id="a8b9c0d2" answer="10" -->
   A character's speeding-up is 1800 px/s² and its top speed is 300 px/s. The game steps at 1/60 s. On which step does it reach top speed?

   <details><summary>Answer</summary>

   Each step adds 1800 × 1/60 = 30 px/s. 300 ÷ 30 = 10, so the 10th step lands exactly on 300.

   </details>

## Before moving on
<!-- bite: 60d24f59-b64c-49d3-b3b8-c7114d9330ba -->

You can step velocity and position by hand, explain why the game's jump is a little lower than the formula, and pick a jump speed for a height.

**Next:** [[game-development/07-tile-maps|Tile Maps]]. Ada can run and jump, but there's nothing to land on yet. The world needs a floor, built from tiles.

## Do it in your tool
<!-- bite: be0ed318-ff3c-4baf-a3d7-08ddba3be9a0 -->

- [[game-development/libraries/canvas-threejs/06-running-and-gravity/index|Canvas and Three.js: Running and Gravity]]

## Related
<!-- bite: 20dc2d46-415f-4335-81a7-8c29eacd6aa2 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-1|Ordinary differential equations]]: Euler's method and why the order matters.
- [[game-development/25-game-physics|Game Physics]]: integration in more depth.

## About this lesson
<!-- bite: 17d31485-a198-4f33-9032-6385ad5b34cb -->

- **Level:** beginner → intermediate. Core lesson 6 of [[game-development/index|Game Development]].
- **Checked:** the run steps, the 106.8 and 101.7 px heights, the step-20 apex, 587.9 px/s and the quiz answers are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
