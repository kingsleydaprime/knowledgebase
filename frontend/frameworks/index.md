---
subject_group: true
---

# Frontend Frameworks

**Frontend frameworks are the tools that put the frontend course's ideas into practice: how one stack does components, state, styling, content and animation.** Sections 01–07 of [[frontend/index|the frontend course]] hold the ideas that are true in any framework; each subject here is one tool's way of doing them, the same split as [[backend/frameworks/index|Backend Frameworks]].

There's no reading order. Pick the one you're using.

## What you'll be able to do

By the end of a subject here you will be able to:

- build Mama Put Web, the customer site for the Mama Put API, in React or in Next.js, and compare the two lesson by lesson;
- choose a styling approach and use Tailwind or Sass;
- model content in Sanity and query it with GROQ;
- animate a page with GSAP or Framer Motion, and draw 3D scenes with Three.js;
- explain how React's reactivity model differs from Vue's and Svelte's.

## The map

| | Covers |
|---|---|
| **[[frontend/frameworks/react/index\|React]]** | Mama Put Web, the React way: components, state, data, forms, login, payments, live updates, rendering, testing, deploying |
| **[[frontend/frameworks/next/index\|Next.js]]** | Mama Put Web, the Next.js way: the same list, with routing, server components, caching and server actions built in |
| **[[frontend/frameworks/css/index\|Styling Approaches]]** | **Set-up, CSS Modules, Tailwind, Sass** |
| **[[frontend/frameworks/sanity/index\|Sanity]]** | **Headless CMS**: set-up, the document model, GROQ, Portable Text, Next.js, previews |
| **[[frontend/frameworks/gsap/index\|GSAP]]** | Set-up, tweens, timelines, ScrollTrigger, plugins, reduced motion |
| **[[frontend/frameworks/framer-motion/index\|Framer Motion]]** | Set-up, animate props, gestures, variants, layout, reduced motion |
| **[[frontend/frameworks/threejs/index\|Three.js]]** | Set-up, scene/camera/renderer, materials, models, R3F |

React and Next.js share one lesson list that builds Mama Put Web, the customer site for the Mama Put API, so they compare lesson by lesson. The animation and 3D subjects teach the compositor, `requestAnimationFrame`, and why `transform` beats `top`, which **most frontend candidates cannot talk about** → [[frontend/interview/index|interview prep]].

## The same concepts, per stack

| Course concept | React | Vue | Svelte |
|---|---|---|---|
| **Component** | function returning JSX | SFC | `.svelte` file |
| **Local state** | `useState` | `ref` / `reactive` | `$state` (runes) |
| **Derived value** | compute in render | `computed` | `$derived` |
| **Side effect** | `useEffect` | `watchEffect` | `$effect` |
| **Ambient value** | Context | `provide`/`inject` | context API |
| **Reactivity model** | **re-run the component** | **fine-grained proxies** | **compiled fine-grained** |

**That last row is the real difference.** React re-runs your whole component function and diffs; Vue and Svelte track dependencies precisely and update only what changed. **It's why React needs `memo` and the others largely don't** → [[frontend/frameworks/react/02-the-browser/003-from-jsx-to-the-dom|the React model]].

## Related
- [[frontend/index|the frontend course]] · [[backend/frameworks/index|Backend Frameworks]]

## About this subject

- **Level:** beginner to advanced; each subject starts with installing its tool.
- **Not covered yet:** most React and Next.js lessons, and the set-up, reduced-motion and model-loading lessons marked *Coming soon* in each subject. Vue and Svelte appear only in the comparison table above.
