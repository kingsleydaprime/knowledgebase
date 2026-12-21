# Framer Motion

## What Framer Motion is

**Framer Motion is a library for adding animation to React apps.** You describe how something should look when it appears, changes or leaves, and the library animates it for you.

Animation is written as props (`initial`/`animate`/`exit`) that stay in sync with component state, rather than as imperative calls. Part of the [[frontend/index|frontend]] course.

## What you'll be able to do

By the end you'll be able to:

- animate components with `initial`, `animate`, `exit` and `transition`, using springs or tweens;
- respond to hover, tap, drag and scrolling into view;
- orchestrate children with variants, and run exit animations with `AnimatePresence`;
- animate layout changes and shared elements, and link animation to scroll.

## Lessons

0. [[frontend/frameworks/framer-motion/00-introduction|00 — Introduction to Framer Motion]]: what Framer Motion is, why its declarative style fits React, the route through this subject, and what to have ready before 01.
1. [[frontend/frameworks/framer-motion/01-installing-and-setting-up-motion|01 — Installing and Setting Up Motion]]: installing `motion` in a Vite and a Next.js project, the import paths after the rename, client components, and a first animation that proves it works. *Coming soon.*
2. [[frontend/frameworks/framer-motion/02-intro|02 — Framer Motion (Motion): Intro]]: the `motion` component, the Motion rebrand, declarative vs. imperative
3. [[frontend/frameworks/framer-motion/03-animate-props|03 — Animate Props: initial, animate, exit, transition]]: `initial`/`animate`/`exit`/`transition`, spring vs. tween
4. [[frontend/frameworks/framer-motion/04-gestures|04 — Gestures: whileHover, whileTap, drag, whileInView]]: `whileHover`, `whileTap`, `whileInView`, `drag`
5. [[frontend/frameworks/framer-motion/05-variants|05 — Variants: Named States and Orchestration]]: named states, propagation to children, orchestration (`staggerChildren`)
6. [[frontend/frameworks/framer-motion/06-animate-presence|06 — AnimatePresence: Exit Animations]]: making `exit` actually run before unmount
7. [[frontend/frameworks/framer-motion/07-layout-animations|07 — Layout Animations: the `layout` prop]]: the `layout` prop, `layoutId` shared element transitions
8. [[frontend/frameworks/framer-motion/08-scroll-animations|08 — Scroll-Linked Animations: useScroll, useTransform, useSpring]]: `useScroll`, `useTransform`, `useSpring`
9. [[frontend/frameworks/framer-motion/09-respecting-reduced-motion|09 — Respecting Reduced Motion]]: the `prefers-reduced-motion` setting, `useReducedMotion` and `MotionConfig reducedMotion`, and what to keep when motion is off. *Coming soon.*
10. [[frontend/frameworks/framer-motion/10-performance-and-gotchas|10 — Performance and Gotchas]]: `LazyMotion`, SSR, common "why isn't this animating" causes

## Related
- [[frontend/index|The frontend course]]
- [[frontend/frameworks/gsap/index|GSAP]] — the imperative alternative, stronger for timeline/scroll-scrubbing/SVG-path work

## About this subject

- **Level:** beginner to advanced.
- **Not covered yet:** the lessons marked *Coming soon* above.
