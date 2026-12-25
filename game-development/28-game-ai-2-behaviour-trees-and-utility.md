---
id: 650cf51d-e573-456c-b50f-887c327161fc
---

# Game AI 2: Behaviour Trees and Utility

**Game AI is the code that decides what the characters the player doesn't control will do.**

## Before you start
<!-- bite: 372fdbd2-1a32-403c-a9e8-fd4cdb581dd0 -->

You've done [[game-development/13-enemy-state-machines|Enemy State Machines]] and [[game-development/27-game-ai-1-pathfinding|Game AI 1: Pathfinding]].

After this lesson you will be able to:

- say where state machines stop scaling;
- read and write a behaviour tree with selectors and sequences, and tick it by hand;
- choose an action by utility scores;
- explain why game AI aims to be fun and readable, not smart.

## What game AI is
<!-- bite: ffbb73f2-d0e7-4cf5-bb3c-46b2f94ce8a2 -->

The goat can find its way to Ada. But should it? Maybe it was just hit and should run home. Maybe there's a yam on a stall it would rather eat. How does a game character decide what to do? Game AI is almost all hand-written rules, not machine learning, and its goal isn't to win: it's to be **interesting to play against**. A goat that always takes the perfect path and never misses would be a goat nobody wants to play against.

And the player has to be able to *tell* what it's thinking. A goat that lowers its head and paws the ground before charging reads as smart; one that silently appears behind you reads as unfair. That's why so many game enemies shout "There he is!" The shout isn't for realism. It's so you can see the intelligence.

## Think of it like this
<!-- bite: fe29527c-89f2-436a-a58f-0ce0b4ab3972 -->

Think of a market woman's rules for her day, in order of importance. "If there's a fire, run. Otherwise, if a customer is at my stall, sell. Otherwise, if my stock is low, restock. Otherwise, gist with my neighbour." She checks from the top every few minutes and does the first one that applies. That's a **behaviour tree**. Adding "if it rains, cover the goods" is one new line in the right place, not a rewrite.

Where the picture stops working: she can do two things at once. A simple tree picks one.

## Terms used in this lesson
<!-- bite: 31b8b729-e368-4bd2-9573-ac16749afa85 -->

1. **Tick**: A tick is one evaluation of the AI, usually a few times a second, not every frame.
2. **Behaviour tree**: A behaviour tree is a tree of nodes, evaluated from the top each tick, whose leaves are conditions and actions.
3. **Selector**: A selector tries its children left to right and succeeds with the first one that succeeds. It's an OR.
4. **Sequence**: A sequence runs its children left to right and fails at the first one that fails. It's an AND.
5. **Utility**: Utility is a score for how good an action is right now, worked out from numbers about the world.

## 1. Where state machines stop
<!-- bite: df00d8df-7874-408a-8819-ea73c8b0ef4f -->

Rooftop Runner's goat had two states and two transitions. A real enemy might have patrol, chase, attack, flee, search, eat and sleep. With 10 states, each could in principle move to any of the other 9: up to **90 transitions** to write and keep straight. Adding an eleventh state means checking all of them again. The diagram stops fitting on a page, and bugs hide in transitions nobody drew.

**Hierarchical** state machines help, by nesting (a "fight" state that holds attack, reload and take-cover). Behaviour trees go further.

## 2. Behaviour trees
<!-- bite: f027710b-d87c-49fa-980d-1c6f575fe18e -->

![A goat's behaviour tree: a selector tries run home (if just hit), then chase Ada (if within 10 m), then wander](images/gd3-behaviour-tree.svg)

The goat's tree, ticked twice a second:

1. **Selector** at the top: try each branch in turn, take the first that works.
2. **Run home** (a sequence): *hit in the last 3 s?* AND *go to start cell*.
3. **Chase Ada** (a sequence): *Ada within 10 m?* AND *follow the A\* path*.
4. **Wander**: always succeeds, the fallback.

Priority is just **position**: higher up and further left wins. Adding "eat a yam if one is close" is one new sequence slotted in where you want it; nothing else changes. That's why behaviour trees became the industry standard for complex characters, and why designers can build them in a visual editor without a programmer.

## 3. Worked example: ticking the tree
<!-- bite: 204a4b20-cb0e-41ef-8335-d1cd379b00a4 -->

**Tick 1.** Ada is 7 m away; the goat wasn't hit. Run home: *hit?* fails, so the sequence fails. Chase: *within 10 m?* succeeds, *follow path* runs. The selector succeeds with **chase**.

**Tick 2.** The goat bumped into Ada 1 s ago, which counts as a hit. Run home: *hit in the last 3 s?* succeeds, so it **runs home**, even though Ada is close. The higher branch wins.

**Tick 3.** 4 s later, Ada 15 m away. Run home fails (hit 4 s ago). Chase fails (15 > 10). **Wander.**

A tree has no memory between ticks by itself. "Hit in the last 3 s" needs the time of the last hit kept somewhere: the **blackboard**, a small store of facts the tree's nodes read and write.

## 4. Utility: scoring every action
<!-- bite: fd7a04a2-974d-4424-bd85-04899e838b2f -->

Instead of fixed priorities, score each action from 0 to 1 and pick the highest:

$$\text{score}(\text{action}) = \text{factor}_1 \times \text{factor}_2 \times \cdots$$

In words: each factor is a number from 0 to 1 about the world, and multiplying means any factor near 0 kills the action.

![Utility scores for a goat: eat 0.4, chase 0.54, rest 0.4, so it chases](images/gd3-utility.svg)

## Utility in numbers
<!-- bite: 4a31d5ca-8854-4b08-b3b2-a2c2958ddb09 -->

**Example 1.** hunger 0.8, food nearby 0.5, Ada near 0.9, energy 0.6.

- eat = 0.8 × 0.5 = 0.4
- chase = 0.9 × 0.6 = **0.54**
- rest = (1 − 0.6) × 1 = 0.4

Chase wins.

**Example 2.** A yam is right there (food nearby 0.9) and Ada has wandered off (Ada near 0.3). eat = 0.8 × 0.9 = **0.72**, chase = 0.3 × 0.6 = 0.18, rest 0.4. The goat eats.

Utility gives smooth, believable choices that change with the situation. Its weakness: when a goat does something odd, the answer is "the numbers said so", and finding which number is tuning, not debugging. Many games use a behaviour tree for the structure and utility scores inside one of its nodes. *The Sims* is the famous all-utility example.

## 5. Where machine learning fits
<!-- bite: ae23c8ad-3ae5-49b0-a27e-6e0c4420a552 -->

Rarely in the enemies you fight. Designers need to say "a bit more aggressive on level 3" and be sure the enemy won't do something absurd; a trained network can't promise either. Where learning does show up in games: **testing** (agents that play thousands of hours looking for places to get stuck), **animation** (picking motion clips that blend well), and tools that help make content. Learned opponents like AlphaStar are research projects, superhuman and no fun to play against. See [[machine-learning/index|Machine Learning]] for the other kind of AI.

## Common pitfalls
<!-- bite: 026c5236-d71e-4a17-86a3-1ec713d1ae47 -->

1. **A perfect enemy.** Perfect aim and instant reactions feel like cheating. Add reaction time and mistakes on purpose.
2. **Invisible thinking.** If the player can't tell why the goat charged, it looks random. Show the decision: a sound, a pose, a pause.
3. **Ticking everything every frame.** Twice a second is plenty for most decisions, and much cheaper.
4. **Utility factors that don't reach 0 or 1.** If "Ada near" never drops below 0.5, chase never fully switches off.

## Check your understanding
<!-- bite: 97d55dcb-b8e9-49ab-a73c-3c4daf3adf93 -->

1. <!-- q: mcq id="9a8d6750" -->
   A selector has three children. The first fails, the second succeeds. What happens?

   - [ ] it runs the third child too
   - [x] it succeeds and doesn't run the third
   - [ ] it fails, because one child failed
   - [ ] it starts again from the first child

   <details><summary>Answer</summary>

   A selector is an OR: it stops at the first child that succeeds and succeeds itself.

   </details>

2. <!-- q: exact id="0959f660" answer="90" -->
   A state machine has 10 states and any state may move to any other. How many transitions could there be?

   <details><summary>Answer</summary>

   Each of the 10 states can go to 9 others: 10 × 9 = 90.

   </details>

3. <!-- q: open id="1a543700" -->
   Why do many game enemies announce what they're about to do?

   <details><summary>Answer</summary>

   So the player can see the AI thinking. Intelligence the player can't perceive looks like randomness or cheating; a shout or a wind-up makes the enemy's decision readable and fair.

   </details>

## Check your understanding: worked problems
<!-- bite: da5cd02f-287a-4f66-b4f0-4a2e777b7d78 -->

1. <!-- q: exact id="08daec08" answer="0.72" tolerance="0.001" -->
   Hunger is 0.8 and food nearby is 0.9. What is the score for eat = hunger × food nearby?

   <details><summary>Answer</summary>

   0.8 × 0.9 = 0.72.

   </details>

2. <!-- q: mcq id="afae4ef9" -->
   Scores: attack = 0.7 × 0.3, flee = 0.4 × 0.6, guard = 0.2. Which action is chosen?

   - [ ] attack
   - [x] flee
   - [ ] guard
   - [ ] none

   <details><summary>Answer</summary>

   attack = 0.21, flee = 0.24, guard = 0.2. Flee is highest.

   </details>

## Before moving on
<!-- bite: c0ec58e3-a36b-4dee-af99-6b815eb9efc9 -->

You can say why state machines stop scaling, tick a behaviour tree by hand, pick an action by utility, and explain why game AI aims to be fun and readable.

**Next:** [[game-development/29-multiplayer-and-networking|Multiplayer and Networking]]. One player against goats is hard enough. Two players in two cities, sharing one market, is harder.

## Do it in your tool
<!-- bite: 28812763-7258-4b48-9238-38e96a6fb355 -->

- [[game-development/libraries/canvas-threejs/29-the-shopping-list-and-the-clock/index|Canvas and Three.js: The Shopping List and the Clock]], where the goat's run-home rule lives.

## About this lesson
<!-- bite: e3d01e06-4165-4774-9bdf-cd717b22d8c8 -->

- **Level:** intermediate. A core lesson of [[game-development/index|Game Development]].
- **Rewritten:** 2026-12-09, from the August 2026 note "Game AI" (note 05, then 26). Pathfinding moved to [[game-development/27-game-ai-1-pathfinding|lesson 27]].
- **Checked:** the utility scores (0.4, 0.54, 0.72) and the 90 transitions are asserted by `scripts/diagrams/gamedev3d.py`.
- **Source:** checked against the [roadmap.sh game developer roadmap](https://roadmap.sh/game-developer).
