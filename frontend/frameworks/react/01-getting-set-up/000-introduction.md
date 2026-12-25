---
id: cfca9d87-e28d-4501-bc91-15f5299e2d0d
---

# Introduction to React

**React is a JavaScript library for building user interfaces out of components, where you describe what the page should look like for the current data and React works out what to change on the screen when that data changes.**

## Before you start
<!-- bite: 9f9fbf53-dd38-4e26-8ade-8957ca49c770 -->

You know basic JavaScript → [[languages/13-javascript/index|JavaScript]], and how a page reaches the browser → [[frontend/01-foundations/02-the-browser-and-the-dom|The Browser and the DOM]]. Nothing needs installing for this lesson.

By the end of this lesson you can:

1. Say what React is for, in your own words.
2. Name the route through this subject, from setting up to deployment.
3. Say what you will build: Mama Put Web, the customer site for the Mama Put API.
4. Say what to have ready before [[frontend/frameworks/react/01-getting-set-up/001-installing-and-setting-up-react|lesson 001]], which sets up Node 24 LTS, an editor, the browser's developer tools, the `mama-put-web` project with React and TypeScript, and the Mama Put API running beside it.

## What React is
<!-- bite: db6c972e-ccf0-44d2-81db-b09b77e488e3 -->

React gives you components, state and hooks, and nothing else: no routing, no data fetching, no server.

That narrowness is the point. React exists so that interface code can be built from components whose output follows from their inputs, instead of every change to the screen being written by hand. It sits on the browser and on core frontend material, and it is chosen when you want to pick the routing, data and server pieces yourself — or when you want only the interface library, with a framework such as [[frontend/frameworks/next/index|Next.js]] supplying the rest around it.

## Think of it like this
<!-- bite: ff6d17a0-44c5-4392-af7c-e90536a253e8 -->

Think of a React component as a recipe card for one small piece of a page. The card says what that piece looks like for the ingredients it is given right now. When the ingredients change, you hand the card the new ingredients and the piece is described again — you do not reach in and repaint the old result by hand.

**Where the analogy stops working.** A recipe card does not decide which pages a whole application has, where data is fetched from, or how the finished app is deployed. React on its own also does not: those surrounding decisions are yours to make, or to leave to a framework built on React.

## The key ideas, before you start
<!-- bite: 84a1fe65-04be-42d9-b988-388a812ac5a8 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **The screen follows the data.** You describe what the page should look like for the current data, and React works out what to change on the screen ([[frontend/frameworks/react/02-the-browser/002-your-first-react-page|lesson 002]]).
2. **Pages are built from components.** A component is a small reusable piece, such as a dish card, and props pass data into it ([[frontend/frameworks/react/03-building-pages-from-pieces/006-components-and-props|lesson 006]] and [[frontend/frameworks/react/03-building-pages-from-pieces/007-composition-and-children|lesson 007]]).
3. **State is data that changes.** When the cart changes, React draws the parts of the page that depend on it again ([[frontend/frameworks/react/04-keeping-track-of-information/012-state-1|lesson 012]] and [[frontend/frameworks/react/04-keeping-track-of-information/013-state-2|lesson 013]]).
4. **Effects are for the outside world.** Talking to a server or starting a timer goes in an effect; ordinary calculations do not ([[frontend/frameworks/react/04-keeping-track-of-information/014-effects|lesson 014]]).
5. **Where the page gets built is a choice.** A page can be drawn in the browser, on the server, or ahead of time, and each choice changes speed and freshness ([[frontend/frameworks/react/07-where-the-page-gets-built/042-rendering-strategies-1|lesson 042]] to [[frontend/frameworks/react/07-where-the-page-gets-built/044-hydration|lesson 044]]).

## What you'll learn in this subject
<!-- bite: 9b17d3bd-ea37-47ef-a6a1-0ad69467a696 -->

This subject builds one real web app from the first lesson to the last, the React way: **Mama Put Web**, the customer site for the Mama Put API. Customers browse the menu, fill a cart, pay with Paystack, track their order live and chat with the rider; the kitchen gets a board of orders that updates itself. Then it is made accessible, fast, tested and deployed. [[frontend/frameworks/next/index|Next.js]] builds the same app in the same order, so the two compare lesson by lesson.

The lessons, in order:

- **Getting set up, then the browser:** installing and setting up, the React model, how a render reaches the screen, events and handlers, and TypeScript for components.
- **Building pages from pieces:** components and props, composition, lists and keys, routing in two lessons, and structuring a React app.
- **Keeping track of information:** state, effects, shared state, fetching data, forms, placing an order, logging in, paying, live updates, the kitchen screen, and content from Sanity.
- **Making it look right:** styling, responsive layout, images and fonts, and motion.
- **Making it work for everyone:** accessibility, the errors the user sees, dates and languages, and security in the browser.
- **Where the page gets built:** rendering strategies, server and client components, hydration, server actions, caching, streaming, and sharing.
- **Practices:** performance, testing, working offline, observability, production configuration, and deployment.

Nearly all of those lessons are still coming soon; only a couple are written.

## Check your understanding
<!-- bite: 8ee520e5-10fb-4d09-887c-fe4680a97c20 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5aa282ec" -->
   Which list belongs to React itself, rather than to pieces you choose around it?

   - [x] Components, state and hooks
   - [ ] Routing, data fetching and a server
   - [ ] A complete build and deploy setup

   <details><summary>Answer</summary>

   Components, state and hooks. React gives you those and nothing else: no routing, no data fetching, no server.

   </details>

2. <!-- q: open id="a68eb07b" -->
   In your own words, what will you build across this subject, and what is it for?

   <details><summary>Answer</summary>

   Mama Put Web, the customer site for the Mama Put API: customers browse the menu, fill a cart, pay, and track their order, while the kitchen gets a self-updating order board. It is then made accessible, fast, tested and deployed.

   </details>

3. <!-- q: gap id="20eeed81" answers="components" -->
   In React you build an interface out of ___, and describe what the page should look like for the current data.

   <details><summary>Answer</summary>

   Components. React works out what to change on the screen when the data changes.

   </details>

## Before moving on
<!-- bite: efa324e1-0884-4382-8f5a-cc8ae435281a -->

**Done when** you can summarise this subject in your own words: what React is for, what it deliberately leaves out, the route from setting up to deployment, and the Mama Put Web app you will build.

**Next:** [[frontend/frameworks/react/01-getting-set-up/001-installing-and-setting-up-react|001 — Installing and Setting Up React]] gets the tool working. That lesson is still coming soon.

## Related
<!-- bite: 501b8e5f-bc67-4915-ad5d-ff4616fec17d -->

- [[frontend/frameworks/index|All frontend frameworks]] · [[frontend/frameworks/react/index|React subject index]]
- [[frontend/frameworks/react/01-getting-set-up/001-installing-and-setting-up-react|001 — Installing and Setting Up React]]
- [[frontend/frameworks/next/index|Next.js]]: the same app, with routing and server rendering built in

## About this lesson
<!-- bite: 16f944f9-64d5-47d6-be54-94fe0a10f4ba -->

**Level:** beginner. **Covers:** what React is, why it exists, what it leaves out, and the route through this subject. **Sources:** the [[frontend/frameworks/react/index|React subject index]] for the definition and lesson route, and the planned 001 stub for what to ready before it. Nearly all lessons on that route are still stubs.
