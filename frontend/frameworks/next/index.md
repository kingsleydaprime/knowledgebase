# Next.js

## What Next.js is

**Next.js is a framework built on React that adds pages, routing, server rendering and a build and deploy setup.** React draws the interface; Next decides which page each address shows, where each page is rendered (in the browser, on the server, or ahead of time), and how it all gets built.

## The shape

**App Router** (the current model) over the older Pages Router:

```text
app/
├── layout.tsx           # shared shell, persists across navigation
├── page.tsx             # the route
├── loading.tsx          # Suspense fallback, automatically
├── error.tsx            # error boundary, automatically
└── products/[id]/page.tsx
```

**File-system routing**, with **Server Components by default** → [[frontend/06-rendering/02-hydration-and-the-server-boundary|the server boundary]].

## The things worth knowing

**Server Components are the default; `"use client"` opts out.** That directive marks a _boundary_ — everything imported below it becomes client code, so **one misplaced directive near the root ships your whole tree** → [[frontend/06-rendering/02-hydration-and-the-server-boundary|note 02]].

**Rendering is per route, not per app.** Static, dynamic, or revalidating — and mixing them deliberately is the whole point → [[frontend/06-rendering/01-rendering-strategies|rendering strategies]].

**Server Actions** let a form call a server function directly, with no API route. Convenient, and **they are public HTTP endpoints** — authorise inside them exactly as you would a route handler → [[backend/08-cross-cutting/01-validation-and-dtos-1/index|validation]].

**Caching is the hard part.** Next has had several caching layers with defaults that changed across versions, and "why is my data stale" is the most common complaint. **Read your version's caching docs specifically** — this is the area where an out-of-date tutorial will hurt you most.

**`next/image` and `next/font`** solve two real Core Web Vitals problems — layout shift from unsized images, and font-swap flash → [[frontend/07-practices/02-performance|performance]].

## What you'll be able to do

By the end you'll be able to:

- build Mama Put Web with the App Router, file-system routing and layouts;
- decide which code runs as a Server Component and where `"use client"` goes;
- render each route statically, dynamically or with revalidation, and control caching;
- write Server Actions that check who is calling, and deploy the app with CI.

## Lessons

This subject builds **one real web app** from the first lesson to the last, the Next.js way: **Mama Put Web**, the customer site for the [[backend/frameworks/express/index|Mama Put API]]. Customers browse the menu, fill a cart, pay with Paystack, track their order live and chat with the rider; the kitchen gets a board of orders that updates itself. Then it is made accessible, fast, tested and deployed. [[frontend/frameworks/react/index|React]] builds the same app in the same order, so the two compare lesson by lesson. Each stop below is one lesson; a stop marked *Coming soon* is still to write.

### Getting set up
- [[frontend/frameworks/next/01-getting-set-up/000-introduction|000 — Introduction to Next.js]]: what Next.js is, why it exists, the route through this subject building Mama Put Web, and what to have ready before 001.
- [[frontend/frameworks/next/01-getting-set-up/001-installing-and-setting-up-next|001 — Installing and Setting Up Next.js]]: Node 24 LTS, an editor and the browser's developer tools, the `mama-put-web` project with Next.js and TypeScript, and the Mama Put API running beside it, each with a check that it works. *Coming soon.*

### Part 1: the browser
- [[frontend/frameworks/next/02-the-browser/002-your-first-next-page|002 — Your First Next.js Page]]: what Next.js is, a page that shows Mama Put's name and today's specials, and what the browser actually received. *Coming soon.*
- [[frontend/frameworks/next/02-the-browser/003-from-jsx-to-the-dom|003 — From JSX to the DOM]]: JSX as function calls, how a render becomes changes to the DOM, and seeing both in the developer tools. *Coming soon.*
- [[frontend/frameworks/next/02-the-browser/004-events-and-handlers|004 — Events and Handlers]]: clicks, typing and submitting, the event object, and stopping a form from reloading the page. *Coming soon.*
- [[frontend/frameworks/next/02-the-browser/005-typescript-for-components|005 — TypeScript for Components]]: typing props, events and API responses, and one `Dish` type that matches the Mama Put API. *Coming soon.*

### Part 2: building pages from pieces
- [[frontend/frameworks/next/03-building-pages-from-pieces/006-components-and-props|006 — Components and Props]]: the dish card, props as a component's inputs, and why a component never changes its own props. *Coming soon.*
- [[frontend/frameworks/next/03-building-pages-from-pieces/007-composition-and-children|007 — Composition and Children]]: a page shell with a header, a cart button and a footer, `children`, and composing instead of adding options. *Coming soon.*
- [[frontend/frameworks/next/03-building-pages-from-pieces/008-lists-and-keys|008 — Lists and Keys]]: the menu as a list of dish cards, why keys must be stable ids, and the bug an index key causes. *Coming soon.*
- [[frontend/frameworks/next/03-building-pages-from-pieces/009-routing-1|009 — Routing 1: Pages and Links]]: the menu, dish, cart and orders pages, links that don't reload the page, and showing the active link. *Coming soon.*
- [[frontend/frameworks/next/03-building-pages-from-pieces/010-routing-2|010 — Routing 2: Dynamic Routes, Layouts and Not Found]]: a page per dish, shared layouts, a 404 page, and redirects. *Coming soon.*
- [[frontend/frameworks/next/03-building-pages-from-pieces/011-structuring-a-next-app|011 — Structuring a Next.js App]]: feature folders for the menu, cart, orders and kitchen, shared UI pieces, and where API calls live. *Coming soon.*

### Part 3: keeping track of information
- [[frontend/frameworks/next/04-keeping-track-of-information/012-state-1|012 — State 1: The Cart]]: `useState`, the cart's dishes and counts, and why changing state draws the page again. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/013-state-2|013 — State 2: Derived Values and Lifting State]]: a total that is worked out instead of stored, state shared by lifting it up, and one source of truth. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/014-effects|014 — Effects and When Not to Use Them]]: what an effect is for, keeping the cart in storage, cleaning up, and the effects you should delete. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/015-shared-state-1|015 — Shared State 1: Context for the Cart]]: the cart on every page, a context and its provider, and what draws again when it changes. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/016-shared-state-2|016 — Shared State 2: Reducers and a Store]]: cart actions in a reducer, when a store (Zustand or Redux Toolkit) earns its place, and testing a reducer. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/017-fetching-data-1|017 — Fetching Data 1: The Menu from the API]]: a typed client for the Mama Put API, loading and error states, and the `{ data }` envelope. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/018-fetching-data-2|018 — Fetching Data 2: Server State with a Cache]]: a server-state cache (TanStack Query or the framework's own), cache keys, stale times and refetching. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/019-fetching-data-3|019 — Fetching Data 3: Search, Filters and Pages in the URL]]: the URL as state, filters and sorting the API understands, and cursor pages with "load more". *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/020-forms-1|020 — Forms 1: The Checkout Form]]: controlled and uncontrolled inputs, a form library, and a schema that matches the API's. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/021-forms-2|021 — Forms 2: Showing the API's Errors]]: the API's 400 list shown beside each field, 422 business errors as messages, and stopping double submits. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/022-placing-an-order|022 — Placing an Order: Mutations and Optimistic Updates]]: an `Idempotency-Key` per checkout, updating the screen before the server answers, undoing it on failure, and refreshing the right data. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/023-logging-in-1|023 — Logging In 1: Sign-up, Login and Where Tokens Live]]: the sign-up and login forms, the access token kept in memory, the refresh token in an `httpOnly` cookie, and why not `localStorage`. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/024-logging-in-2|024 — Logging In 2: Refreshing, Protected Pages and Roles]]: refreshing before the token runs out, retrying a 401 once, pages only for signed-in customers, and staff-only pages. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/025-paying-with-paystack|025 — Paying with Paystack]]: starting a checkout, the redirect and the return page, and waiting for the webhook instead of trusting the URL. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/026-live-updates-1|026 — Live Updates 1: Tracking an Order]]: a stream of one order's changes, a status timeline, and reconnecting after the phone sleeps. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/027-live-updates-2|027 — Live Updates 2: Chatting with the Rider]]: a WebSocket chat, messages numbered once, filling gaps after a reconnect, and a typing indicator. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/028-the-kitchen-screen-1|028 — The Kitchen Screen 1: A Board That Updates Itself]]: the kitchen's order board filled from the stream, columns by status, and a sound for each new order. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/029-the-kitchen-screen-2|029 — The Kitchen Screen 2: Moving Orders Along]]: buttons that move an order on, moves the server can refuse, and two cooks pressing at once. *Coming soon.*
- [[frontend/frameworks/next/04-keeping-track-of-information/030-content-from-sanity|030 — Content from Sanity]]: the specials banner and the about page from a content system, typed queries, and updating when the content changes. *Coming soon.*

### Part 4: making it look right
- [[frontend/frameworks/next/05-making-it-look-right/031-styling-1|031 — Styling 1: Choosing How to Style]]: CSS Modules or Tailwind, keeping styles scoped, and one approach for the whole app. *Coming soon.*
- [[frontend/frameworks/next/05-making-it-look-right/032-styling-2|032 — Styling 2: Design Tokens, Themes and Dark Mode]]: Mama Put's colours and spacing as tokens, a theme switch, and following the phone's own setting. *Coming soon.*
- [[frontend/frameworks/next/05-making-it-look-right/033-responsive-layout|033 — Responsive Layout]]: the menu on a small phone first, grid and flexbox, and container queries for the dish card. *Coming soon.*
- [[frontend/frameworks/next/05-making-it-look-right/034-images-and-fonts|034 — Images and Fonts]]: dish photos sized so the page doesn't jump, images that fit the screen, and fonts without a flash. *Coming soon.*
- [[frontend/frameworks/next/05-making-it-look-right/035-motion|035 — Motion]]: transitions for the cart drawer, a list that animates, and respecting reduced motion. *Coming soon.*

### Part 5: making it work for everyone
- [[frontend/frameworks/next/06-making-it-work-for-everyone/036-accessibility-1|036 — Accessibility 1: Semantics, Labels and Landmarks]]: real buttons and links, labelled inputs, headings and landmarks, and the page read out by a screen reader. *Coming soon.*
- [[frontend/frameworks/next/06-making-it-work-for-everyone/037-accessibility-2|037 — Accessibility 2: Keyboard and Focus]]: ordering with only a keyboard, a cart drawer that holds focus and gives it back, and focus you can see. *Coming soon.*
- [[frontend/frameworks/next/06-making-it-work-for-everyone/038-accessibility-3|038 — Accessibility 3: Announcing Changes and Testing]]: announcing order status changes, axe in the tests, and a check with the monitor off. *Coming soon.*
- [[frontend/frameworks/next/06-making-it-work-for-everyone/039-errors-the-user-sees|039 — Errors the User Sees]]: error boundaries, empty and offline states, and error messages in plain words. *Coming soon.*
- [[frontend/frameworks/next/06-making-it-work-for-everyone/040-naira-dates-and-languages|040 — Naira, Dates and Languages]]: prices formatted with `Intl`, Lagos time, and translating the interface. *Coming soon.*
- [[frontend/frameworks/next/06-making-it-work-for-everyone/041-security-in-the-browser|041 — Security in the Browser]]: cross-site scripting and why `dangerouslySetInnerHTML` has that name, a content security policy, and what must never go in the bundle. *Coming soon.*

### Part 6: where the page gets built
- [[frontend/frameworks/next/07-where-the-page-gets-built/042-rendering-strategies-1|042 — Rendering Strategies 1: Which Page Renders Where]]: rendering in the browser, on the server, at build time and on a timer, chosen page by page for Mama Put Web. *Coming soon.*
- [[frontend/frameworks/next/07-where-the-page-gets-built/043-rendering-strategies-2|043 — Rendering Strategies 2: Server and Client Components]]: server components by default, the client boundary, and passing data across it. *Coming soon.*
- [[frontend/frameworks/next/07-where-the-page-gets-built/044-hydration|044 — Hydration and Its Errors]]: what hydration does, mismatches from dates and `window`, and how to fix them. *Coming soon.*
- [[frontend/frameworks/next/07-where-the-page-gets-built/045-server-actions-and-route-handlers|045 — Server Actions and Route Handlers]]: a small server in front of the Mama Put API, actions as public endpoints, and checking the user inside every one. *Coming soon.*
- [[frontend/frameworks/next/07-where-the-page-gets-built/046-caching-and-revalidation|046 — Caching and Revalidation]]: what the framework caches, refreshing the menu when the kitchen changes it, and stale data on purpose. *Coming soon.*
- [[frontend/frameworks/next/07-where-the-page-gets-built/047-streaming-and-suspense|047 — Streaming and Suspense]]: sending the page's frame first, Suspense around slow parts, and loading skeletons. *Coming soon.*
- [[frontend/frameworks/next/07-where-the-page-gets-built/048-seo-and-sharing|048 — SEO and Sharing]]: page titles and metadata, a share picture for each dish, a sitemap, and `robots.txt`. *Coming soon.*

### Part 7: practices
- [[frontend/frameworks/next/08-practices/049-performance-1|049 — Performance 1: Measuring Web Vitals]]: LCP, CLS and INP on the menu page, lab numbers against real users' numbers, and a budget. *Coming soon.*
- [[frontend/frameworks/next/08-practices/050-performance-2|050 — Performance 2: Bundle Size and Code Splitting]]: what's in the bundle, loading the kitchen screen and the chat only when needed, and trimming dependencies. *Coming soon.*
- [[frontend/frameworks/next/08-practices/051-performance-3|051 — Performance 3: Re-renders and Long Lists]]: finding wasted renders, memoising only where it pays, and a long order history that stays smooth. *Coming soon.*
- [[frontend/frameworks/next/08-practices/052-testing-1|052 — Testing 1: Components with Testing Library]]: testing what the user sees, finding elements by role, and the cart's behaviour. *Coming soon.*
- [[frontend/frameworks/next/08-practices/053-testing-2|053 — Testing 2: Mocking the API]]: Mock Service Worker standing in for the Mama Put API, errors and slow answers, and types that match the API. *Coming soon.*
- [[frontend/frameworks/next/08-practices/054-testing-3|054 — Testing 3: End to End with Playwright]]: ordering a meal from menu to payment against a test API, and running it in CI. *Coming soon.*
- [[frontend/frameworks/next/08-practices/055-working-offline|055 — Working Offline]]: a service worker, the menu kept for bad networks, an order queued and sent once, and installing the app on a phone. *Coming soon.*
- [[frontend/frameworks/next/08-practices/056-observability|056 — Observability in the Browser]]: error reports with source maps, Web Vitals from real users, and one request id shared with the API. *Coming soon.*
- [[frontend/frameworks/next/08-practices/057-production-config|057 — Production Config]]: build-time and run-time settings, secrets that must stay on the server, and checking settings at start-up. *Coming soon.*
- [[frontend/frameworks/next/08-practices/058-ci-and-deployment-1|058 — CI and Deployment 1: A Pipeline and Previews]]: type-checks, tests and a build on every change, and a preview link for each pull request. *Coming soon.*
- [[frontend/frameworks/next/08-practices/059-ci-and-deployment-2|059 — CI and Deployment 2: Hosting and Rollbacks]]: a host or your own server behind Caddy, a domain with HTTPS, caching at the edge, and rolling back. *Coming soon.*

## More Next.js in the project notes

More on the App Router and routing model sits in the project notes, against real code: routing in nextvibe, the App Router in socioboom, and the App Router with ISR and a CMS on Next 16 in munakalati (async `params` and `searchParams`, private folders, `typedRoutes`).

## Related
- [[frontend/frameworks/react/index|React]] · [[frontend/frameworks/index|All frontend frameworks]]
- [[frontend/06-rendering/index|Rendering]]: the ideas Next.js puts into practice
- [[backend/frameworks/express/index|Express]]: the Mama Put API this app talks to

## About this subject

- **Level:** beginner to intermediate; lesson 000 is beginner.
- **Not covered yet:** every lesson marked *Coming soon*.
