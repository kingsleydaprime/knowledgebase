---
subject_group: true
---

# frontend/frameworks/ — The Implementations

**Sections `01`–`07` are the course — true regardless of framework. This folder is how a given stack does it.** Same convention as [[backend/frameworks/index|backend/frameworks/]].

**Not numbered** — there's no reading order. Pick the one you're using.

## The map

| | Covers | Status |
|---|---|---|
| **[[frontend/frameworks/react/index\|react/]]** | Mama Put Web, the React way: components, state, data, forms, login, payments, live updates, rendering, testing, deploying | 59 lessons on the shared list (2 written, 57 stubs) |
| **[[frontend/frameworks/next/index\|next/]]** | Mama Put Web, the Next.js way: the same list, with routing, server components, caching and server actions built in | 59 lessons on the shared list (all stubs) |
| **[[frontend/frameworks/css/index\|css/]]** | **Set-up, CSS Modules, Tailwind, Sass** | 4 lessons (2 written, 2 stubs) |
| **[[frontend/frameworks/sanity/index\|sanity/]]** | **Headless CMS**: set-up, the document model, GROQ, Portable Text, Next.js, previews | 6 lessons (3 written, 3 stubs) |
| **[[frontend/frameworks/gsap/index\|gsap/]]** | Set-up, tweens, timelines, ScrollTrigger, plugins, reduced motion | 9 lessons (7 written, 2 stubs) |
| **[[frontend/frameworks/framer-motion/index\|framer-motion/]]** | Set-up, animate props, gestures, variants, layout, reduced motion | 10 lessons (8 written, 2 stubs) |
| **[[frontend/frameworks/threejs/index\|threejs/]]** | Set-up, scene/camera/renderer, materials, models, R3F | 10 lessons (8 written, 2 stubs) |

**Note the shape of that table.** React and Next.js share one lesson list that builds Mama Put Web, the customer site for the Mama Put API, so they compare lesson by lesson. The animation and 3D courses are the deepest written material here — unusual, and worth leaning into: **most frontend candidates cannot talk about the compositor, `requestAnimationFrame`, or why `transform` beats `top`** → [[frontend/interview/index|interview prep]].

## The same concepts, per stack

| Course concept | React | Vue | Svelte |
|---|---|---|---|
| **Component** | function returning JSX | SFC | `.svelte` file |
| **Local state** | `useState` | `ref` / `reactive` | `$state` (runes) |
| **Derived value** | compute in render | `computed` | `$derived` |
| **Side effect** | `useEffect` | `watchEffect` | `$effect` |
| **Ambient value** | Context | `provide`/`inject` | context API |
| **Reactivity model** | **re-run the component** | **fine-grained proxies** | **compiled fine-grained** |

**That last row is the real difference.** React re-runs your whole component function and diffs; Vue and Svelte track dependencies precisely and update only what changed. **It's why React needs `memo` and the others largely don't** → [[frontend/frameworks/react/02-the-browser/002-the-react-model|the React model]].

## The filing rule

- *True whether you use React, Vue or Svelte?* → a numbered section in [[frontend/index|the course]]
- *How one stack does it?* → here
- *How it went in one of my projects?* → projects/

## Related
- [[frontend/index|the frontend course]] · [[backend/frameworks/index|backend/frameworks/]]
