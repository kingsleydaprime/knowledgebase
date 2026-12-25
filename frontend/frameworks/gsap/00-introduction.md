---
id: 859e3baf-5eea-435c-b263-0ead490ee64b
---

# Introduction to GSAP

**GSAP is a JavaScript library for animating anything on a web page with exact control over timing, sequencing and scroll-linked movement.**

## Before you start
<!-- bite: d48d7cd4-bb1d-4209-ab69-5efe8aa293df -->

The next lesson, 01 — Installing and Setting Up GSAP, is planned around installing GSAP and its free plugins in a Vite and a Next.js project, registering plugins once, and a first tween that proves it works.

By the end of this lesson you can:

- say what GSAP is for, in your own words;
- name the route through this subject, from setting up to performance;
- say what you will build: timed, sequenced animation on a real page;
- know what to ready before [[frontend/frameworks/gsap/01-installing-and-setting-up-gsap|lesson 01]].

## What GSAP is
<!-- bite: abeb3521-a0d8-4086-9968-fe3e9ea7a721 -->

It tweens any numeric property, moving it smoothly from one value to another, and its timelines give sequencing, scroll-linking and drag physics beyond what CSS transitions can do alone. Many award-winning websites use it for scroll effects and animated sequences.

It exists for the cases where a simple transition is not enough control: several movements sequenced precisely, tied to scrolling, or built from reusable plugins. Its style is imperative: you call for a movement, `to`, `from` or `set`, and GSAP carries it out on the target you named.

It sits in the browser on top of the page's own content, in any framework or in none — the subject includes a lesson on using it inside React. It is chosen when exact timing and sequencing matter most. Compare it with [[frontend/frameworks/framer-motion/index|Framer Motion]], the declarative, React-native alternative for component-driven animation.

## Think of it like this
<!-- bite: 5469a396-572e-46d0-9155-45c96376216b -->

Think of building a short film from shots. A tween is one shot: this object moves from here to there over this long. A timeline is the edit: the shots in order, with overlaps and pauses where you place them. GSAP is the editing bench — you give direct instructions for each movement and when it happens.

**Where the analogy stops working.** A film is fixed once edited. Page animation answers to the live page: it can be tied to scroll position, interrupted by a user, or played differently for someone who has asked for reduced motion, because the browser is performing it, not playing back a recording.

## The key ideas, before you start
<!-- bite: 8c3f4442-b28a-4887-bb13-27918f2bc865 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A tween moves one value over time.** It takes something from one value to another, and the ease decides how it speeds up and slows down ([[frontend/frameworks/gsap/03-tweens-and-easing|lesson 03]]).
2. **A timeline puts tweens in order.** A whole sequence lives in one place, so changing one step moves everything after it ([[frontend/frameworks/gsap/04-timelines|lesson 04]]).
3. **Animation can follow the scroll.** ScrollTrigger starts, pauses or scrubs an animation as the reader scrolls the page ([[frontend/frameworks/gsap/05-scrolltrigger|lesson 05]]).
4. **In React, animations must be cleaned up.** When a component leaves the page, its animations have to stop with it, or they keep running and pile up ([[frontend/frameworks/gsap/07-react-integration|lesson 07]]).
5. **Some people need less movement.** Many devices let a person ask for reduced motion, and a good site listens and calms its animations down ([[frontend/frameworks/gsap/08-respecting-reduced-motion|lesson 08]]).

## What you'll learn in this subject
<!-- bite: 79b9559b-3457-4015-b889-e5c441e1ec0e -->

There are nine lessons, in order:

- **01 — Installing and Setting Up GSAP:** installing GSAP and its free plugins in a Vite and a Next.js project, registering plugins once, and a first tween that proves it works. Still a stub.
- **02 — Intro:** what GSAP is, its basic movement calls, and transform versus layout properties.
- **03 — Tweens, Stagger, and Easing:** repeating and reversing, staggering several targets, and the easing vocabulary.
- **04 — Timelines:** sequencing movements, placing them by position, labels, and playback control.
- **05 — ScrollTrigger:** scroll-linked animation, scrubbing, pinning, and actions on entering and leaving.
- **06 — Other Plugins:** dragging, flipping between states, splitting text, and motion along a path.
- **07 — GSAP in React:** the React integration the subject provides, references versus selectors, and Next.js specifics.
- **08 — Respecting Reduced Motion:** the reduced-motion setting, giving those users a calmer version, and testing it. Still a stub.
- **09 — Performance and Gotchas:** compositor-only properties, cleanup, and avoiding layout thrash.

By the end you will be able to build a timed sequence on a page — tween by tween, on a timeline, tied to scroll where the design wants it — and clean it up properly.

## Check your understanding
<!-- bite: a157a776-535e-408f-9e3f-ab76f7ca3676 -->

Try each one before you open the answer.

1. <!-- q: mcq id="de79ea59" -->
   Which need is GSAP chosen for?

   - [x] Exact control over timing, sequencing and scroll-linked animation
   - [ ] Storing page content separately from the page's code
   - [ ] Rendering three-dimensional scenes in the browser

   <details><summary>Answer</summary>

   Exact control over timing — tweening numeric properties with timeline control, sequencing and scroll-linking beyond what transitions alone can do.

   </details>

2. <!-- q: open id="9c75d619" -->
   In your own words, how is GSAP's imperative style different from the declarative alternative, Framer Motion?

   <details><summary>Answer</summary>

   You call for each movement directly — this target, from here to there, over this time — and GSAP carries it out. The declarative alternative, Framer Motion, instead describes poses as props that stay in sync with component state.

   </details>

3. <!-- q: gap id="9cdc15a3" answers="timeline" -->
   A GSAP ___ is the edit that sequences several tweens in order, with positions and labels for where each one belongs.

   <details><summary>Answer</summary>

   A timeline. Sequencing tweens on a timeline, with a position parameter and labels, is a later lesson in this subject.

   </details>

## Before moving on
<!-- bite: 6f55e1be-303d-48af-9927-fde4be5dfc1f -->

**Done when** you can summarise this subject in your own words: what GSAP is for, why timelines give more control than a lone transition, the route from setting up to performance, and the sequenced animation you will build.

**Next:** [[frontend/frameworks/gsap/01-installing-and-setting-up-gsap|01 — Installing and Setting Up GSAP]] gets the library working in a project. That lesson is still a stub, so expect a planned lesson there rather than a written one.

## Related
<!-- bite: c98ad072-03eb-4b6c-bf86-da9271291742 -->

- [[frontend/frameworks/index|All frontend frameworks]] · [[frontend/frameworks/gsap/index|GSAP subject index]]
- [[frontend/frameworks/gsap/01-installing-and-setting-up-gsap|01 — Installing and Setting Up GSAP]]
- [[frontend/frameworks/framer-motion/index|Framer Motion]]: the declarative, React-native alternative for component-driven animation

## About this lesson
<!-- bite: 49054cde-88d5-4439-be7d-b9f78fa38af5 -->

**Level:** beginner. **Covers:** what GSAP is, why timeline control exists, and the route through this subject only. **Sources:** the [[frontend/frameworks/gsap/index|GSAP subject index]] for the definition and lesson route, and the planned 01 stub for what to ready before it.
