---
id: a4a4bb06-c520-4e19-948e-d7ddd057518a
---

# Introduction to CSS

**CSS is the styling language of the web, and this subject is about the specific tools used to write, scope and build that styling in a real project.**

## Before you start
<!-- bite: 19266380-d6b3-4e8d-b3c2-6af99ccc7ceb -->

The next lesson, 01 — Setting Up Styling, is planned around PostCSS, Tailwind v4 and Sass added to a Vite and a Next.js project, editor support, and a page that proves each one works.

By the end of this lesson you can:

- say what this styling subject is for, in your own words;
- name the route through this subject, from setting up to Sass;
- say what you will build: a proved styling setup, then a working knowledge of each approach;
- know what to ready before [[frontend/frameworks/css/01-setting-up-styling|lesson 01]].

## What CSS is
<!-- bite: 29e504ec-f12d-46e9-97ab-5ebabb23a3c0 -->

The concepts — the cascade, specificity, tokens and modern CSS — live in the core styling material. This subject is how specific tools do the styling job in practice. That split is its reason for existing: knowing what styling means is one thing, and having a project set up with working tools is another.

Three approaches get their own lessons here:

- **CSS Modules:** styling files whose class names are scoped by the build, so one component's styles do not leak into another's. The plain default in Next.js projects.
- **Tailwind:** a utility-first approach, where small ready-made utility classes are combined in the markup, with its own honest objection and a silent dynamic-class-name bug to watch for.
- **Sass:** an older extension of CSS that adds things such as loops; the lesson weighs what it gave CSS, what is now native, and whether a new project should start with it.

Choosing comes down to one rule: whatever you choose, choose one approach for the project, rather than mixing several styling systems at once.

## Think of it like this
<!-- bite: 37f52808-27ac-47d6-83ba-a9821e4ee661 -->

Think of a web page's content as the words and furniture in a room. Styling is the decorating: paint colours, spacing, and where everything sits. Plain CSS is the decorator's own instructions, written directly. The tools in this subject are different ways of organising and delivering those instructions, so they stay tidy as a project grows.

**Where the analogy stops working.** Paint a wall once and it stays painted. Styling rules, by contrast, keep reacting: the same page can be restyled for a narrow phone screen or a dark theme without changing its content, because the browser applies the rules to the content every time it draws the page.

## The key ideas, before you start
<!-- bite: f08117c6-02a6-4726-aa3b-bc8ca70751a2 -->

Four ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A build step turns what you write into the CSS the browser gets.** Tailwind, Sass and scoped classes all pass through it, so setting it up comes first ([[frontend/frameworks/css/01-setting-up-styling|lesson 01]]).
2. **Plain CSS is global, so styles can clash.** Every rule can reach the whole page; CSS Modules fix that by renaming each file's classes so they belong to that file alone ([[frontend/frameworks/css/02-css-modules|lesson 02]]).
3. **Tailwind styles with small ready-made classes.** You put classes for spacing, colour and size straight in the markup, and only the classes you use are shipped ([[frontend/frameworks/css/03-tailwind|lesson 03]]).
4. **Sass adds what CSS once lacked.** Nesting, reusable chunks and functions are written in Sass and turned back into plain CSS ([[frontend/frameworks/css/04-sass|lesson 04]]).

## What you'll learn in this subject
<!-- bite: fc2d086c-49df-4341-8b24-5631c5777565 -->

There are four lessons, in order:

- **01 — Setting Up Styling:** PostCSS, Tailwind v4 and Sass added to a Vite and a Next.js project, editor support, and a page that proves each one works. This lesson is still coming soon.
- **02 — CSS Modules:** `.module.css` files, class names scoped by the build, composing classes, and why they are the plain default in Next.js. Also still a stub.
- **03 — Tailwind CSS:** the utility-first argument and the honest objection, the move of Tailwind into CSS itself, and the dynamic-class-name bug that fails silently.
- **04 — Sass:** what Sass gave CSS, how much of it is now native, what it still does better, and whether to start a new project with it.

By the end you will not have memorised one tool's syntax. You will have a proved setup and a fair picture of when plain CSS with modules, Tailwind, or Sass is the right choice for a project.

## Check your understanding
<!-- bite: ac152749-59fa-467d-8034-4d2349be34dc -->

Try each one before you open the answer.

1. <!-- q: mcq id="483b7a8a" -->
   What is this subject about, as opposed to the core styling material?

   - [ ] The concepts of cascade and specificity, taught from scratch
   - [x] How specific styling tools — CSS Modules, Tailwind and Sass — are set up and used
   - [ ] How to write the content of a web page

   <details><summary>Answer</summary>

   The specific tools. The concepts live in the core styling material; this subject is how the tools do the job in a real project.

   </details>

2. <!-- q: open id="364f0252" -->
   In your own words, why should you choose one styling approach for a project?

   <details><summary>Answer</summary>

   Because mixing several systems — for example Tailwind alongside styled components and several global stylesheets — leaves nobody able to predict what a change will do. One approach keeps styling predictable.

   </details>

3. <!-- q: gap id="e8756671" answers="scoped" -->
   With CSS Modules, class names are ___ by the build, so one component's styles do not leak into another's.

   <details><summary>Answer</summary>

   Scoped. Class names from a `.module.css` file are made unique to that file by the build.

   </details>

## Before moving on
<!-- bite: f0b8ff3a-c6e9-4925-be8f-21d800afeefa -->

**Done when** you can summarise this subject in your own words: what the styling subject covers, the route from setting up through CSS Modules and Tailwind to Sass, and the proved setup you will have before choosing an approach for real work.

**Next:** [[frontend/frameworks/css/01-setting-up-styling|01 — Setting Up Styling]] gets the tools working in a project. That lesson is still a stub, so expect a planned lesson there rather than a written one.

## Related
<!-- bite: 360c820b-eb58-421c-8a1d-5adf49bdd38f -->

- [[frontend/frameworks/index|All frontend frameworks]] · [[frontend/frameworks/css/index|CSS subject index]]
- [[frontend/frameworks/css/01-setting-up-styling|01 — Setting Up Styling]]

## About this lesson
<!-- bite: 4d98437b-e979-4131-a487-a01d17ecf38d -->

**Level:** beginner. **Covers:** what this styling subject is, why it exists beside the core styling concepts, and the route through its four lessons only. **Sources:** the [[frontend/frameworks/css/index|CSS subject index]] for the definition, choosing guidance and lesson route, and the planned 01 stub for what to ready before it.
