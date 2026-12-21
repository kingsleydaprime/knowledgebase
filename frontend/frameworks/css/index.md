# Styling Approaches

**Styling approaches are the tools a team picks to write and organise CSS: CSS Modules, Tailwind and Sass.** The ideas underneath — cascade, specificity, tokens, modern CSS — are in [[frontend/04-styling/index|Styling]]; this subject is how specific tools do it.

## What you'll be able to do

By the end you'll be able to:

- add PostCSS, Tailwind v4 and Sass to a Vite and a Next.js project;
- scope styles with CSS Modules;
- style with Tailwind utilities, merge classes with `cn()`, and avoid the dynamic-class-name bug;
- say what Sass still does better than native CSS, and pick one approach for a project.

## Lessons

0. [[frontend/frameworks/css/00-introduction|00 — Introduction to CSS]]: what this styling subject is, why it exists beside the core styling concepts, the route through CSS Modules, Tailwind and Sass, and what to have ready before 01.
1. [[frontend/frameworks/css/01-setting-up-styling|01 — Setting Up Styling]]: PostCSS, Tailwind v4 and Sass added to a Vite and a Next.js project, editor support, and a page that proves each one works. *Coming soon.*
2. [[frontend/frameworks/css/02-css-modules|02 — CSS Modules]]: `.module.css` files, class names scoped by the build, composing classes, and why they are the plain default in Next.js. *Coming soon.*
3. [[frontend/frameworks/css/03-tailwind|03 — Tailwind CSS]]: the utility-first argument and the strongest objection to it, v4's move into CSS, `cn()`, and the dynamic-class-name bug that fails silently
4. [[frontend/frameworks/css/04-sass|04 — Sass]]: what it gave CSS, how much is now native, what it still does better, and whether to start a new project with it

## Choosing

| | Use when |
|---|---|
| **Tailwind** | Application UI, a component layer, consistency without a CSS review culture |
| **CSS Modules** | You want scoping and plain CSS. **The boring correct answer for a lot of projects** |
| **Sass** | Maintaining existing Sass, or you genuinely need loops to generate scales |
| **CSS-in-JS** | Highly dynamic styling — and mind the runtime cost and RSC fit |
| **vanilla-extract / Panda** | Types and zero runtime |

**Whatever you choose, choose one.** The bad outcome is Tailwind *and* styled-components *and* three global stylesheets — at which point nobody can predict what a change does → [[frontend/04-styling/01-css-architecture|CSS architecture]].

## Related
- [[frontend/04-styling/index|Styling]] — the concepts
- [[frontend/frameworks/index|Frontend Frameworks]] · [[frontend/05-cross-cutting/01-accessibility|accessibility]]

## About this subject

- **Level:** beginner to intermediate.
- **Sources:** the Tailwind CSS v4 documentation and the Sass documentation.
- **Not covered yet:** lessons 01 (Setting Up Styling) and 02 (CSS Modules).
