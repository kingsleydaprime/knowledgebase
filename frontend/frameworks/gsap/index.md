# GSAP

## What GSAP is

**GSAP is a JavaScript library for animating anything on a web page, with exact control over timing.** Many award-winning websites use it for their scroll effects and animated sequences.

It tweens any numeric property and gives you real timeline control (sequencing, scroll-linking, drag physics) beyond what CSS transitions can do alone. Part of the [[frontend/index|frontend]] course.

## What you'll be able to do

By the end you'll be able to:

- animate elements with `.to()`, `.from()`, `.fromTo()` and `.set()`, with stagger and easing;
- sequence animations on a timeline with the position parameter and labels;
- link animation to scroll with ScrollTrigger, including scrub and pinning;
- use GSAP in React with `useGSAP`, and keep it fast by animating compositor-only properties.

## Lessons

0. [[frontend/frameworks/gsap/00-introduction|00 — Introduction to GSAP]]: what GSAP is, why timeline control exists, the route through this subject, and what to have ready before 01.
1. [[frontend/frameworks/gsap/01-installing-and-setting-up-gsap|01 — Installing and Setting Up GSAP]]: installing GSAP and its free plugins in a Vite and a Next.js project, registering plugins once, and a first tween that proves it works. *Coming soon.*
2. [[frontend/frameworks/gsap/02-intro|02 — GSAP: Intro]]: what GSAP is, `.to()`/`.from()`/`.fromTo()`/`.set()`, transform vs. layout properties
3. [[frontend/frameworks/gsap/03-tweens-and-easing|03 — Tweens, Stagger, and Easing]]: repeat/yoyo, staggering multiple targets, the easing vocabulary
4. [[frontend/frameworks/gsap/04-timelines|04 — Timelines]]: sequencing, the position parameter, labels, playback control
5. [[frontend/frameworks/gsap/05-scrolltrigger|05 — ScrollTrigger]]: scroll-linked animation, scrub, pinning, toggleActions
6. [[frontend/frameworks/gsap/06-other-plugins|06 — Other Plugins: Draggable, Flip, SplitText, MotionPath]]: Draggable, Flip, SplitText, MotionPathPlugin
7. [[frontend/frameworks/gsap/07-react-integration|07 — GSAP in React]]: `useGSAP`, refs vs. selectors, Next.js specifics
8. [[frontend/frameworks/gsap/08-respecting-reduced-motion|08 — Respecting Reduced Motion]]: the `prefers-reduced-motion` setting, `gsap.matchMedia()` to give those users a calmer version, and testing it. *Coming soon.*
9. [[frontend/frameworks/gsap/09-performance-and-gotchas|09 — Performance and Gotchas]]: compositor-only properties, cleanup, layout thrash

## Related
- [[frontend/index|The frontend course]]
- [[frontend/frameworks/framer-motion/index|Framer Motion]] — the declarative, React-native alternative for component-driven animation

## About this subject

- **Level:** beginner to advanced.
- **Not covered yet:** the lessons marked *Coming soon* above.
