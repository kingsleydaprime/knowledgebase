---
id: 9b2fafa1-738e-4de1-95ca-0edc2ceeba51
---

# Input and Actions

The world moves in steady steps, but players press keys whenever they like. How does a game turn that into "jump, once"?

## Before you start
<!-- bite: 6a9b214d-994e-41a9-842d-4f0237cf103d -->

You've done [[game-development/04-the-fixed-timestep|The Fixed Timestep]]: you know a frame can run 0, 1 or several steps.

After this lesson you will be able to:

- turn keys into actions, so the game never asks about a particular key;
- tell "held" from "pressed" and "released", and say which each game action needs;
- clear one-off events at the right moment, so one press jumps once.

## What actions are
<!-- bite: 6cf19a2c-cb8a-48e2-a1f4-539d66bdb28a -->

An **action** is something the player means, such as "left", "right" or "jump", as opposed to the physical key they used. The game asks "is jump held?", never "is the space bar down?". A small table maps keys to actions: Space, W and the up arrow all mean jump.

That one layer pays off three ways: players can change their keys, a game controller can feed the same actions, and the game code stays readable.

## Think of it like this
<!-- bite: da7d3fb7-b35c-4c94-a0db-9e1e9ed44bc2 -->

A restaurant waiter writes "one jollof" on the order pad, whether the customer pointed at the menu, said it in Yoruba or held up one finger. The kitchen only ever reads "one jollof". The keys are how the customer asked; the action is what the kitchen cooks. Where the picture stops working: a waiter writes each order once, but a game also needs to know whether the customer is **still** holding up that finger.

## Terms used in this lesson
<!-- bite: 970f2dfb-9d59-4b60-afb3-39598648d51a -->

1. **Held**: An action is held while its key is down. Running uses this: Ada runs for as long as right is held.
2. **Pressed**: An action was pressed if its key went down since the last step. It's true for exactly one step. Jumping uses this: one press, one jump.
3. **Released**: An action was released if its key came up since the last step. Also true for one step. A short jump uses this: let go early and the jump is cut short.
4. **Key repeat**: Key repeat is the keyboard sending "down" again and again while a key is held, after a short pause. The game must ignore those extra "downs", or holding jump would look like many presses.

## 1. Held, pressed and released, step by step
<!-- bite: 0fd200ba-02ee-4cd3-a7d7-b92488b1fadd -->

Here jump goes down during step 2 and comes up during step 7:

![The jump key goes down on step 2 and up on step 7: held is true on steps 2 to 6, pressed only on step 2, released only on step 7](images/gd-input-edges.svg)

1. **Held** is true from step 2 to step 6: five steps.
2. **Pressed** is true only on step 2.
3. **Released** is true only on step 7.

The input object keeps three sets. A key going down adds its action to **held** and **pressed**; a key coming up removes it from **held** and adds it to **released**. At the end of **every step**, pressed and released are emptied.

## 2. Why "every step", not "every frame"
<!-- bite: 945cd8ec-4f92-4c6f-9933-59f89c9252af -->

Remember that one frame can run several steps. If pressed were cleared once per frame and a frame ran 3 steps, all 3 would see "jump pressed" and Ada would try to jump three times. Clearing after each step means the first step sees the press and the others don't.

The opposite case matters too. If a frame runs **no** steps, the press isn't cleared, so it waits for the next step. A quick tap is never lost.

## 3. Which actions need which question
<!-- bite: 8e259444-6aee-4088-9bef-e698a0bec901 -->

| Action | Ask | Why |
|---|---|---|
| run left or right | held | keeps going while the key is down |
| jump | pressed | one press, one jump, even if the key stays down |
| short jump | released | letting go early cuts the jump |
| pause | pressed | one press toggles once |

## Worked example: one tap, two frames
<!-- bite: 0ac5c1fc-3297-4b1e-a848-bd47e8bcad5f -->

The player taps jump. The key goes down and comes up again within 10 ms, all inside one frame that runs no step.

1. Down: held = {jump}, pressed = {jump}.
2. Up: held = {}, released = {jump}.
3. The frame runs 0 steps, so nothing is cleared.
4. Next frame runs 1 step. It sees pressed = {jump}: Ada jumps. It also sees released = {jump}, so the jump is cut short: a tap gives a small hop, which is exactly right. Then both sets are cleared.

## Common pitfalls
<!-- bite: 01cc0908-52c8-4546-bd9c-a8882288c3a3 -->

1. **Reading the key directly in game code.** `if (key === "Space")` scattered through the game makes rebinding and controllers impossible. Read actions.
2. **Treating key repeat as presses.** Ignore a "down" for an action that's already held.
3. **Clearing pressed per frame.** One press, three jumps when the game catches up.
4. **Losing focus with a key held.** If the window loses focus while right is held, the "up" never arrives and Ada runs forever. Clear held when the window loses focus.

## Check your understanding
<!-- bite: 4569f63a-877b-4f1d-9492-93cb3b1f0348 -->

1. <!-- q: mcq id="b1c2d3e4" -->
   Which question should a running character ask about the "right" action?

   - [x] is it held?
   - [ ] was it pressed this step?
   - [ ] was it released this step?

   <details><summary>Answer</summary>

   Held: she runs for as long as the key is down.

   </details>

2. <!-- q: exact id="f5a6b7c8" answer="4" -->
   Jump goes down during step 3 and comes up during step 7. On how many steps is jump held? (Held is true from the step it goes down until the step before it comes up.)

   <details><summary>Answer</summary>

   Steps 3, 4, 5 and 6: 4 steps.

   </details>

3. <!-- q: exact id="d9e0f1a2" answer="1" -->
   One frame runs 3 steps. The jump key went down just before the frame. Pressed is cleared after every step. On how many of the 3 steps is jump pressed?

   <details><summary>Answer</summary>

   1: the first step sees it, then it's cleared.

   </details>

4. <!-- q: gap id="b3c4d5e6" answers="repeat|key repeat" -->
   Holding a key down makes the keyboard send extra "down" events after a short pause. This is called key ___, and the game must ignore it.

   <details><summary>Answer</summary>

   Key repeat.

   </details>

5. <!-- q: open id="f7a8b9c0" -->
   Why does a game map keys to actions instead of asking about keys directly? Give two reasons.

   <details><summary>Answer</summary>

   Players can rebind keys by changing one table; a controller can feed the same actions; several keys can mean one action; and the game code reads as what the player means ("jump"), not which key ("Space").

   </details>

## Before moving on
<!-- bite: 5f943c2d-d539-424a-b28d-50fcdc8312ad -->

You can say which of held, pressed and released each action needs, and why pressed is cleared after each step.

**Next:** [[game-development/06-movement-and-gravity|Movement and Gravity]]. Now the actions can drive something: speed, acceleration, and a jump that rises and falls.

## Do it in your tool
<!-- bite: 84576ada-d0df-4f09-925d-df8a3eeaa8b3 -->

- [[game-development/libraries/canvas-threejs/04-input-and-actions/index|Canvas and Three.js: Input and Actions]]

## About this lesson
<!-- bite: 5d7a69a2-b43e-4fb8-93ea-ea3affd0877b -->

- **Level:** beginner. Core lesson 5 of [[game-development/index|Game Development]].
- **Checked:** the held, pressed and released counts in the picture are asserted by `scripts/diagrams/gamedev.py`.
- **Written:** 2026-12-09.
