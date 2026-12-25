---
id: d9df00c7-c832-400c-bba6-a64ee3f128a1
---

# Introduction to Framer Motion

**Framer Motion, now presented through the `motion` package, is a library for adding animation to React apps by describing how something should look when it appears, changes or leaves.**

## Before you start
<!-- bite: 4c209df4-d6b9-4788-8887-d106966b0a76 -->

The next lesson, 01 — Installing and Setting Up Motion, is planned around installing `motion` in a Vite and a Next.js project, the import paths after the rename, client components, and a first animation that proves it works.

By the end of this lesson you can:

- say what Framer Motion is for, in your own words;
- name the route through this subject, from setting up to performance;
- say what you will build: animated React components in a real project;
- know what to ready before [[frontend/frameworks/framer-motion/01-installing-and-setting-up-motion|lesson 01]].

## What Framer Motion is
<!-- bite: 30deab87-a8b3-42c3-a4c8-b8488063425e -->

Animation is written as props such as `initial`, `animate` and `exit` that stay in sync with component state, rather than as step-by-step calls, and the library animates each change for you.

It exists because animation tied by hand to component changes is easy to get out of sync: a component appears, changes state or leaves the page, and the movement that should match each moment has to be remembered and triggered separately. Describing the poses alongside the component keeps the animation and the state telling the same story.

It sits on top of React in the browser, and in a Next.js project it belongs on the client side — [[frontend/frameworks/framer-motion/01-installing-and-setting-up-motion|lesson 01]] plans for client components for exactly that reason. It is chosen for component-driven animation inside React: entrances, exits, gestures, layout changes and scroll-linked movement expressed declaratively. Compare it with [[frontend/frameworks/gsap/index|GSAP]], the imperative alternative that is stronger for timeline, scroll-scrubbing and path work.

## Think of it like this
<!-- bite: d1be933e-19f2-49c6-9136-1c06df14ef5b -->

Think of the difference between telling a dancer the poses — standing here, then there, then gone — and pulling the dancer's arms through every movement yourself. Framer Motion is the first way: you describe the starting pose, the ending pose and the exit, and the library works out the movement in between.

That is the declarative idea: animation expressed as props that stay in sync with component state, rather than as imperative calls you must remember to fire at the right moment.

**Where the analogy stops working.** A dancer tires and can improvise. The library does exactly what the described poses and timing say, every render, and if the description is wrong it will faithfully animate the wrong thing.

## The key ideas, before you start
<!-- bite: 6552429c-cff9-4a2a-b5ef-c0d80d8f88d6 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **You describe states, not frames.** You say how something looks at the start and the end, and Motion animates the in-between ([[frontend/frameworks/framer-motion/03-animate-props|lesson 03]]).
2. **Variants are named states children can follow.** Give the menu a "shown" state and each dish in it can animate in, one after another ([[frontend/frameworks/framer-motion/05-variants|lesson 05]]).
3. **Leaving needs help.** React removes an element at once, so AnimatePresence keeps it on screen until its exit animation finishes ([[frontend/frameworks/framer-motion/06-animate-presence|lesson 06]]).
4. **Layout changes can animate too.** When an item moves or changes size, Motion slides it to its new place instead of letting it jump ([[frontend/frameworks/framer-motion/07-layout-animations|lesson 07]]).
5. **Some people need less movement.** Many devices let a person ask for reduced motion, and a good site listens and calms its animations down ([[frontend/frameworks/framer-motion/09-respecting-reduced-motion|lesson 09]]).

## What you'll learn in this subject
<!-- bite: 3fbd29b4-b6db-4a68-9c1e-d0a84f4616f4 -->

There are ten lessons, in order:

- **01 — Installing and Setting Up Motion:** installing `motion` in a Vite and a Next.js project, the import paths after the rename, client components, and a first animation that proves it works. Still a stub.
- **02 — Intro:** the `motion` component, the Motion rebrand, and declarative versus imperative animation.
- **03 — Animate Props:** `initial`, `animate`, `exit` and `transition`, and spring versus tween movement.
- **04 — Gestures:** responding while hovering, while tapped, while in view, and dragging.
- **05 — Variants:** named states, passing them to children, and orchestrating their timing.
- **06 — AnimatePresence:** making an exit animation actually run before a component leaves.
- **07 — Layout Animations:** the `layout` prop and shared-element transitions.
- **08 — Scroll-Linked Animations:** tying animation to scroll position, with smoothing where the lesson calls for it.
- **09 — Respecting Reduced Motion:** the reduced-motion setting, and what to keep when motion is off. Still a stub.
- **10 — Performance and Gotchas:** lighter loading, server rendering considerations, and common reasons an animation does not run.

By the end you will be able to add component-driven animation to a React app and say, for each piece, which pose, gesture or layout change it is describing.

## Check your understanding
<!-- bite: ac47306f-c224-4d0e-a304-f64026a09076 -->

Try each one before you open the answer.

1. <!-- q: mcq id="98d8da50" -->
   What makes Framer Motion declarative?

   - [x] Animation is expressed as props that stay in sync with component state
   - [ ] Animation is triggered only by imperative calls made by hand
   - [ ] Animation replaces the component's own state entirely

   <details><summary>Answer</summary>

   Animation expressed as props — `initial`, `animate`, `exit` — staying in sync with component state, rather than imperative calls.

   </details>

2. <!-- q: open id="51f9ddf4" -->
   In your own words, when would you reach for Framer Motion instead of the imperative alternative, GSAP?

   <details><summary>Answer</summary>

   For component-driven animation inside React — entrances, exits, gestures and layout changes described alongside the component. GSAP is the stronger choice for timeline sequencing, scroll-scrubbing and path-based work.

   </details>

3. <!-- q: gap id="52616b1d" answers="exit" -->
   Framer Motion lets you describe how something looks when it appears, when it changes, and when it ___.

   <details><summary>Answer</summary>

   It leaves — its exit. Describing the exit pose is part of the same declarative description as the entrance.

   </details>

## Before moving on
<!-- bite: 94915bf4-79e9-4145-8b66-4fa77d158e57 -->

**Done when** you can summarise this subject in your own words: what Framer Motion is for, why describing poses fits React state, the route from setting up to performance, and the animated components you will build.

**Next:** [[frontend/frameworks/framer-motion/01-installing-and-setting-up-motion|01 — Installing and Setting Up Motion]] gets the library working in a project. That lesson is still a stub, so expect a planned lesson there rather than a written one.

## Related
<!-- bite: 63975933-104d-4fbc-ae17-6af11779f969 -->

- [[frontend/frameworks/index|All frontend frameworks]] · [[frontend/frameworks/framer-motion/index|Framer Motion subject index]]
- [[frontend/frameworks/framer-motion/01-installing-and-setting-up-motion|01 — Installing and Setting Up Motion]]
- [[frontend/frameworks/gsap/index|GSAP]]: the imperative alternative for timeline and scroll work

## About this lesson
<!-- bite: 7785d30e-a9d2-478f-917e-1545ad8eceab -->

**Level:** beginner. **Covers:** what Framer Motion is, why its declarative style fits React, and the route through this subject only. **Sources:** the [[frontend/frameworks/framer-motion/index|Framer Motion subject index]] for the definition and lesson route, and the planned 01 stub for what to ready before it.
