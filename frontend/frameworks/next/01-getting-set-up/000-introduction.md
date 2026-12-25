---
id: ee51d78b-4b27-45d6-8412-005fca024cc2
---

# Introduction to Next.js

**Next.js is a framework built on React that adds pages, routing, server rendering and a build and deploy setup, so a React interface becomes a complete multi-page web application.**

## Before you start
<!-- bite: 1842c2c9-ae82-4ded-942f-36cc100af1b3 -->

You know basic JavaScript → [[languages/13-javascript/index|JavaScript]], and how a page reaches the browser → [[frontend/01-foundations/02-the-browser-and-the-dom|The Browser and the DOM]]. Nothing needs installing for this lesson.

By the end of this lesson you can:

1. Say what Next.js is for, in your own words.
2. Name the route through this subject, from setting up to deployment.
3. Say what you will build: Mama Put Web, the customer site for the Mama Put API.
4. Say what to have ready before [[frontend/frameworks/next/01-getting-set-up/001-installing-and-setting-up-next|lesson 001]], which sets up Node 24 LTS, an editor, the browser's developer tools, the `mama-put-web` project with Next.js and TypeScript, and the Mama Put API running beside it.

## What Next.js is
<!-- bite: 80581bfd-86e0-4b39-a757-883f27a8d818 -->

Next.js decides which page each address shows, where each page is rendered — in the browser, on the server, or ahead of time — and how it all gets built.

That is why Next.js exists: a multi-page application needs more than components on their own. It needs pages, routing between them, a choice about where rendering happens, and a build and deploy setup. The current model is the App Router, with file-system routing and Server Components by default.

Next.js sits on top of React and the core frontend material. It is chosen when you want those surrounding decisions made for you as part of the framework, rather than assembling them yourself around a bare React library. Later lessons cover where the server and client boundary falls, why rendering is chosen per route, and why caching needs care.

## Think of it like this
<!-- bite: 9c862dba-ceef-4e75-ba96-e2db10e1b8f4 -->

Think of React as the person who arranges the furniture in one room. Next.js is the building around the rooms: it decides which room each doorway leads to, whether a room is prepared before visitors arrive or arranged on the spot, and how the whole building is put together and opened to the public.

**Where the analogy stops working.** A building does not redraw its rooms when the furniture moves. Next.js still relies on React components to describe what each page shows for the current data, and on the browser to display the result; it adds the structure around those components, not a replacement for them.

## The key ideas, before you start
<!-- bite: c82595db-9bd9-444a-9b01-c04e3646495f -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Next.js is React with the rest of the app added.** Everything you know about components and state still applies; Next.js adds pages, routing, server rendering and deployment ([[frontend/frameworks/next/01-getting-set-up/001-installing-and-setting-up-next|lesson 001]]).
2. **Folders are addresses.** A page file inside a folder becomes the page at that address, so the folder tree is the site map ([[frontend/frameworks/next/03-building-pages-from-pieces/009-routing-1|lesson 009]] and [[frontend/frameworks/next/03-building-pages-from-pieces/010-routing-2|lesson 010]]).
3. **Components run on the server unless you say otherwise.** Only the pieces marked for the client run in the browser, which keeps the download small ([[frontend/frameworks/next/07-where-the-page-gets-built/042-rendering-strategies-1|lesson 042]] and [[frontend/frameworks/next/07-where-the-page-gets-built/043-rendering-strategies-2|lesson 043]]).
4. **Server code can live beside the pages.** Server actions and route handlers let a form or a webhook run code on the server inside the same project ([[frontend/frameworks/next/07-where-the-page-gets-built/045-server-actions-and-route-handlers|lesson 045]]).
5. **Caching decides how fresh a page is.** Next.js keeps results to stay fast, and you tell it when data has changed so it fetches again ([[frontend/frameworks/next/07-where-the-page-gets-built/046-caching-and-revalidation|lesson 046]]).

## What you'll learn in this subject
<!-- bite: 2e96c2a6-d639-4d28-8d7a-237219879c88 -->

This subject builds one real web app from the first lesson to the last: **Mama Put Web**. Customers browse the menu, fill a cart, pay with Paystack, track their order live and chat with the rider; the kitchen gets a board of orders that updates itself. Then it is made accessible, fast, tested and deployed. The [[frontend/frameworks/react/index|React subject]] builds the same app in the same order, so the two compare lesson by lesson.

The lessons, in order:

- **Getting set up, then the browser:** installing and setting up, your first Next.js page, how a render reaches the screen, events and handlers, and TypeScript for components.
- **Building pages from pieces:** components and props, composition, lists and keys, routing in two lessons, and structuring a Next.js app.
- **Keeping track of information:** state, effects, shared state, fetching data, forms, placing an order, logging in, paying, live updates, the kitchen screen, and content from Sanity.
- **Making it look right:** styling, responsive layout, images and fonts, and motion.
- **Making it work for everyone:** accessibility, the errors the user sees, dates and languages, and security in the browser.
- **Where the page gets built:** rendering strategies, server and client components, hydration, server actions, caching, streaming, and sharing.
- **Practices:** performance, testing, working offline, observability, production configuration, and deployment.

Most of those lessons are still coming soon.

## Check your understanding
<!-- bite: 98a6726a-ebe5-4490-84fb-855bd2a00d13 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7f001faa" -->
   What does Next.js add on top of React?

   - [ ] A replacement that removes the need for components
   - [x] Pages, routing, server rendering choices, and a build and deploy setup
   - [ ] Only a different way to write styling rules

   <details><summary>Answer</summary>

   Pages, routing, server rendering and a build and deploy setup. React still draws the interface; Next.js decides which page an address shows and where that page is rendered.

   </details>

2. <!-- q: open id="fe42c05f" -->
   In your own words, what will you build across this subject, and what is it for?

   <details><summary>Answer</summary>

   Mama Put Web, the customer site for the Mama Put API: customers browse the menu, fill a cart, pay, and track their order, while the kitchen gets a self-updating order board. It is then made accessible, fast, tested and deployed.

   </details>

3. <!-- q: gap id="0117e380" answers="per route" -->
   Rendering in Next.js is chosen ___ — different pages can be rendered in the browser, on the server, or ahead of time.

   <details><summary>Answer</summary>

   Per route. Mixing rendering choices deliberately, page by page, is the point.

   </details>

## Before moving on
<!-- bite: 9acd5e63-11f4-41f9-bdec-e554c54015d4 -->

**Done when** you can summarise this subject in your own words: what Next.js is for, the route from setting up to deployment, and the Mama Put Web app you will build — and you know what [[frontend/frameworks/next/01-getting-set-up/001-installing-and-setting-up-next|lesson 001]] will ask you to ready.

**Next:** [[frontend/frameworks/next/01-getting-set-up/001-installing-and-setting-up-next|001 — Installing and Setting Up Next.js]] gets the tool working. That lesson is still coming soon.

## Related
<!-- bite: 301817ba-6c31-469d-bd2e-28c2af408e5a -->

- [[frontend/frameworks/index|All frontend frameworks]] · [[frontend/frameworks/next/index|Next.js subject index]]
- [[frontend/frameworks/next/01-getting-set-up/001-installing-and-setting-up-next|001 — Installing and Setting Up Next.js]]
- [[frontend/frameworks/react/index|React]]: the same app, built with the library alone

## About this lesson
<!-- bite: 8e12d109-901e-4dc9-9109-2f4bd553d069 -->

**Level:** beginner. **Covers:** what Next.js is, why it exists, and the route through this subject. **Sources:** the [[frontend/frameworks/next/index|Next.js subject index]] for the definition and lesson route, and the planned 001 stub for what to ready before it. Most lessons on that route are still stubs.
