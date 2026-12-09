---
id: b558b4cf-4e36-497f-ad24-6174fd4c4c9b
---

# Enemy State Machines

The rooftops are empty. How do you give a goat behaviour that looks like thinking, with nothing clever?

## Before you start
<!-- bite: d38017e1-1464-43ba-a412-2c352c1be507 -->

You've done [[game-development/09-collision-response|Collision Response]] (the goat moves through tiles the same way Ada does).

After this lesson you will be able to:

- write enemy behaviour as a small state machine;
- make an enemy patrol, turning at walls and at drops;
- switch between states with distance rules, and stop it flickering with a gap between them.

## What a state machine is
<!-- bite: e01d07ef-c74c-4aff-9419-f98910c6161f -->

A **state machine** is a way of describing behaviour as a few named **states**, a rule for what to do in each, and **transitions** that say when to move from one state to another. The thing is always in exactly one state.

The goat has two: **patrol** (walk up and down its rooftop) and **chase** (run at Ada). That's enough to look alive. Most game enemies, including famous ones, are a handful of states and transitions.

## Think of it like this
<!-- bite: 9db151f4-9010-4995-9ab2-19862c89b4ee -->

A security man at a gate. Most of the day he walks up and down (patrol). When someone comes close, he walks towards them (chase). When they've gone well away, he goes back to walking up and down. He's never half patrolling and half chasing; he's always doing one thing, and something specific makes him switch. Where the picture stops working: a real guard remembers faces and gets bored; a two-state goat remembers nothing but which state it's in.

## Terms used in this lesson
<!-- bite: 28155322-3bd3-48f6-8ac2-827e893c8e59 -->

1. **State**: A state is one mode of behaviour, such as patrol or chase, with its own rule for moving.
2. **Transition**: A transition is a rule that moves the machine from one state to another, such as "Ada within 160 px → chase".
3. **Hysteresis**: Hysteresis is using two different thresholds to go into and out of a state, so the machine doesn't flicker when a value sits right at one threshold. The word comes from physics, where it means a system's behaviour depending on its history.
4. **Look-ahead**: Look-ahead is checking the tile just in front of a walker before stepping, to find walls and drops.

## 1. Patrol: walk, look ahead, turn
<!-- bite: e8fabc06-d260-49f1-bd27-380583b14100 -->

Each step, the patrolling goat looks one pixel in front of itself:

1. Is the tile at its feet, one pixel ahead, **solid**? That's a **wall**.
2. Is the tile **below** that one **empty**? That's a **drop**.
3. Either way, turn round. Otherwise walk on at 60 px/s.

![The goat patrols between the drop at column 9 and the wall at column 15, turning round at each](images/gd-goat-patrol.svg)

The goat in level 1 starts at tile (12, 7). Its box is 24 × 20, centred on the tile and standing on row 8: x = 12 × 32 + (32 − 24) ÷ 2 = **388**, y = 8 × 32 − 20 = **236**. It walks between the gap at column 9 and the little wall of rooftop at column 15, back and forth for ever. Nobody told it where its patrol ends; the level did.

## 2. Chase: two rules, and a gap between them
<!-- bite: 4406444f-12a4-4fd4-97a7-9304bc228842 -->

![The goat state machine: patrol becomes chase when Ada is within 160 px on its level; chase goes back to patrol past 240 px](images/gd-goat-states.svg)

The transitions, in words first:

1. **Patrol → chase** when Ada is within **160 px** sideways **and** on roughly the same level (feet within 48 px up or down).
2. **Chase → patrol** when Ada is more than **240 px** away, or no longer on its level.

In chase, the goat faces Ada and runs at 110 px/s. At a drop it stops rather than jumping off: goats are brave, not stupid.

## 2. Chase: why two thresholds
<!-- bite: 9fdefeb5-649f-4e83-8a5e-e2a22ce4067e -->

Why 160 to start but 240 to stop? If both were 160, Ada standing exactly 160 px away would make the goat switch state every step, twitching between walking and charging. With a gap, once it starts chasing it keeps going until she's clearly away. That's hysteresis.

## 3. Worked examples
<!-- bite: 78847578-81c3-4dc3-bbf2-539a2a29a249 -->

Distances are sideways from the goat's centre to Ada's centre; both on the same level unless said.

1. **Patrolling, Ada 150 px away.** 150 ≤ 160: **chase**.
2. **Patrolling, Ada 200 px away.** 200 > 160: stays **patrol**.
3. **Chasing, Ada 200 px away.** 200 ≤ 240: stays **chase**. Same distance as example 2, different answer, because the state is different. That's the memory a state machine gives you.
4. **Chasing, Ada 250 px away.** 250 > 240: back to **patrol**.
5. **Patrolling, Ada 100 px away but 96 px higher, on a platform.** 96 > 48: not on its level, so stays **patrol**. The goat can't climb, so chasing would just run it into the wall.

## 4. Why not just if-statements
<!-- bite: 86304d70-fe72-4caa-b485-4fd8281c989e -->

You could write all this as tangled `if`s. The state machine forces two good habits: each state's behaviour is in one place, and every change of behaviour is a named transition you can draw. When the goat does something odd, you look at the picture and ask which transition fired. Games grow from two states to ten (stunned, fleeing, returning home), and the drawing still fits on a page.

## Common pitfalls
<!-- bite: 6bcf8551-d089-4c54-95e3-ba899cba5341 -->

1. **One threshold for both directions.** The enemy flickers at the boundary. Use two.
2. **Checking only distance.** An enemy that chases someone it can't reach looks broken. Add a "can reach" condition (same level here; line of sight or a path in bigger games).
3. **Forgetting the drop check in chase.** The goat follows Ada straight off the roof.
4. **Making it too good.** A goat that turns instantly and runs as fast as Ada can't be dodged, and that isn't fun. [[game-development/28-game-ai-2-behaviour-trees-and-utility|Game AI]] has more on this.

## Check your understanding
<!-- bite: 73433d99-3da0-41a9-84fb-58a41ed88d17 -->

1. <!-- q: mcq id="e1f2a3b5" -->
   A patrolling goat sees solid rooftop at its feet one pixel ahead. What does it do?

   - [x] turns round
   - [ ] jumps
   - [ ] switches to chase
   - [ ] stops

   <details><summary>Answer</summary>

   A solid tile ahead is a wall, so it turns round and keeps patrolling.

   </details>

2. <!-- q: mcq id="c5d6e7f9" -->
   The goat chases at under 160 px and gives up past 240 px. It's chasing, and Ada is 220 px away on its level. What state is it in after this step?

   - [x] chase
   - [ ] patrol

   <details><summary>Answer</summary>

   Chase: 220 is not past 240, so the give-up rule doesn't fire.

   </details>

3. <!-- q: gap id="a9b0c1d3" answers="hysteresis" -->
   Using one threshold to enter a state and a different one to leave it, so it doesn't flicker, is called ___.

   <details><summary>Answer</summary>

   Hysteresis.

   </details>

4. <!-- q: open id="e3f4a5b7" -->
   Why does the goat check that Ada is "on its level" before chasing?

   <details><summary>Answer</summary>

   The goat can't climb or jump. If Ada is on a platform above it, chasing would only run it into the wall below her. Checking the height difference keeps it patrolling until a chase could actually work.

   </details>

## Check your understanding: worked problems
<!-- bite: 531d85b5-775f-47a5-b146-16ac74a8fd79 -->

1. <!-- q: exact id="c7d8e9f1" answer="130" -->
   Tiles are 32 px. An enemy box 28 px wide starts on tile column 4, centred across the tile. What is its x?

   <details><summary>Answer</summary>

   x = 4 × 32 + (32 − 28) ÷ 2 = 128 + 2 = 130.

   </details>

2. <!-- q: mcq id="a1b2c3d6" -->
   An enemy starts chasing within 100 px and gives up past 180 px. It's patrolling and the player is 140 px away on its level. What state is it in after this step?

   - [x] patrol
   - [ ] chase

   <details><summary>Answer</summary>

   Patrol: 140 is more than 100, so the start rule doesn't fire.

   </details>

## Before moving on
<!-- bite: 9779eae5-efe2-4112-8603-88a577af9c66 -->

You can run a two-state machine by hand for any distance, and say why the two thresholds differ.

**Next:** [[game-development/14-character-collisions|Character Collisions]]. The goat charges, and Ada and the goat will touch. Who wins depends on how they met.

## Do it in your tool
<!-- bite: 41934a9f-3ea7-4dae-952c-49394c7420b7 -->

- [[game-development/libraries/canvas-threejs/12-goats-1/index|Canvas and Three.js: Goats 1]] and [[game-development/libraries/canvas-threejs/13-goats-2/index|Goats 2]]

## Related
<!-- bite: 2ba12b40-dd00-4151-b896-bd2056f90318 -->

- [[game-development/28-game-ai-2-behaviour-trees-and-utility|Game AI]]: behaviour trees, utility AI and pathfinding, for when two states aren't enough.
- [[theory-of-computation/index|Theory of Computation]]: finite automata, the same idea in theory.

## About this lesson
<!-- bite: c8e60b17-c2ef-45db-b40f-1a8928a7ea78 -->

- **Level:** beginner → intermediate. Core lesson 13 of [[game-development/index|Game Development]].
- **Checked:** the goat's start (388, 236), the walls of its patrol and the five state examples are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
