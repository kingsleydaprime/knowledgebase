---
id: 95c27f46-3a7d-4a2f-a91f-d4dda38abb00
kind: interview-bank
---

# Frontend Interview Questions: State, Data and Architecture

This round separates "I can build a component" from "I can structure an application". Senior frontend interviews spend most of their time here, and the answers are judgement, not recall: where state lives, how data is fetched, how a codebase is laid out, and where the server ends and the browser begins.

## State

### Where state lives
<!-- q: interview id="912fce1b" level="intermediate" hot="2" -->

How do you decide where a piece of state lives?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Start local, lift state only when it's really shared, and reach for a global store last.
- Local UI (is this dropdown open) lives in `useState`; shared UI (theme, collapsed sidebar) in context or a small store; form fields in a form library.
- URL state (filters, page, tab, search) belongs in the URL: if a user would share the link and expect the same view, it goes there.
- Server data (the user, the product list) isn't state but a *cache* of someone else's state, so it belongs in a query library that handles staleness and refetching.
- Most "state management problems" are really data-fetching problems.

**Follow-up:** Once server data lives in a query library, how much client state is usually left?

**Detail worth adding:** Very little, often a theme and a few toggles. That's why reaching for Redux first describes how apps were built around 2018; today the store is often unnecessary, and what remains fits in local state or a small store like Zustand.

**Revise:** [[frontend/03-state-and-data/01-state-management|State Management]].

</details>

### Context re-renders everything
<!-- q: interview id="8966712a" level="intermediate" hot="2" -->

People say React context re-renders everything. Is that true, and what do you do about it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- When a context's value changes, every consumer re-renders, and `memo` can't stop it because it isn't a prop change.
- `<Ctx.Provider value={{ user, setUser }}>` creates a new object every render, so consumers re-render even when nothing changed; wrap the value in `useMemo` as the minimum fix.
- Split contexts: one that rarely changes and one that changes often, so consumers subscribe only to what they need.
- Put state and dispatch in separate contexts: dispatch never changes, so components that only dispatch never re-render.
- When consumers need fine-grained subscriptions, use a store with selectors (Zustand, Jotai, Redux), which context structurally can't do.

**Follow-up:** So what is context actually for?

**Detail worth adding:** It's dependency injection, not a state manager: a way to hand things down the tree without threading props. It's excellent for values that rarely change (theme, locale, the signed-in user, an API client) and a poor fit for anything updating many times a second.

**Revise:** [[frontend/03-state-and-data/01-state-management|State Management]], [[frontend/frameworks/react/02-the-browser/002-the-react-model|The React Model]].

</details>

## Data

### Fetching data properly
<!-- q: interview id="def8d762" level="intermediate" hot="2" -->

Walk me through fetching data in a component properly.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Handle every state, including the ones people forget: loading, error, *empty*, stale and refetching.
- Race conditions: in a search box, responses come back out of order and an older one can land last and win; cancel with `AbortController` or drop responses that don't match the current query.
- Cache with stale-while-revalidate (show cached data at once, refresh in the background), and de-duplicate, so three components asking for one user send one request.
- Avoid waterfalls of dependent fetches down the tree by hoisting the fetch, prefetching on the route, or fetching on the server.
- Optimistic updates, rolled back if the request fails.

**Follow-up:** "I'd just use React Query." When is that a strong answer?

**Detail worth adding:** Only when you can say what it does for you: de-duplication, caching, retries, background revalidation, cancellation and the loading and error lifecycle. Naming the library without that list sounds like copying what everyone uses; with it, it shows you know the problem it solves.

**Revise:** [[frontend/03-state-and-data/02-data-fetching-and-server-state|Data Fetching and Server State]].

</details>

## Architecture

### Structuring a shared codebase
<!-- q: interview id="b9522f26" level="intermediate" hot="1" -->

How do you structure a frontend codebase that four people work in?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- By feature, not by file type: `features/checkout/{components,hooks,api,types}` instead of one top-level `components/` folder with 200 files.
- A change to checkout then touches one folder, and two people on different features stop colliding.
- A shared `ui/` folder of truly generic pieces, kept free of business logic.
- Import boundaries: features don't reach into each other's internals, enforced with lint rules.
- One typed API client, not `fetch` calls scattered through components, and tests kept next to the code they test.

**Follow-up:** What does Conway's law have to do with folder structure?

**Detail worth adding:** Systems end up shaped like the teams that build them, so lay out the code the way you want people to work in parallel: one team or person per feature folder, with narrow, deliberate interfaces between them. Barrel files (`index.ts`) are part of that boundary but can hurt tree-shaking and build time, so know the trade-off.

**Revise:** [[frontend/02-structuring-a-frontend/01-components-and-composition|Components and Composition]], [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].

</details>

### The server and client boundary in Next.js
<!-- q: interview id="eda4c50e" level="advanced" hot="1" -->

Where would you put the rendering boundary in a Next.js app?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Server Components render on the server and send no JavaScript; Client Components are hydrated in the browser.
- Push the boundary as far down the tree as you can, because `"use client"` makes everything imported below it client code; one directive near the root ships the whole tree.
- Data fetching, secrets and heavy libraries stay on the server, so a date library used only there never reaches the bundle.
- Only serialisable props cross the boundary; you can't pass a function from a Server Component to a Client one.
- Streaming with Suspense sends the page shell at once and fills slow parts as they're ready.

**Follow-up:** Is moving to Server Components always worth it?

**Detail worth adding:** No. It's an optimisation for bundle size and keeping data close to the server, and it adds real complexity. A content-heavy commerce site gains a lot; a highly interactive dashboard, where most components need the browser anyway, gains little. Saying that honestly is the senior answer.

**Revise:** [[frontend/06-rendering/02-hydration-and-the-server-boundary|Hydration and the Server Boundary]].

</details>

### Accessibility in a component, in detail
<!-- q: interview id="b7d70e7f" level="intermediate" hot="1" -->

You're building a modal dialog. What makes it accessible?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- When it opens, focus moves into the dialog, and Tab stays trapped inside it.
- Escape closes it, and closing returns focus to the button that opened it.
- It has `role="dialog"` (or uses the native `<dialog>` element) with `aria-modal="true"` and a label from its title via `aria-labelledby`.
- The page behind is inert, so screen readers and the keyboard can't wander into it.
- Buttons inside are real `<button>`s with a visible focus outline.

**Follow-up:** How would you test that it really works?

**Detail worth adding:** Use it with the keyboard alone: open it, tab around, press Escape, check where focus lands. Then use a screen reader (VoiceOver or NVDA) to hear what's announced, and run axe or Lighthouse to catch what you missed. Automated tools find only part of the problems, which is why the keyboard and screen-reader pass matter.

**Revise:** [[frontend/05-cross-cutting/01-accessibility|Accessibility]].

</details>

### Diagnosing a slow page with field data
<!-- q: interview id="e53ff8c2" level="advanced" hot="1" -->

Lighthouse gives your page 95, but users say it's slow. How do you investigate?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Lighthouse is a lab test on your machine; field data from real users on real devices is the truth, so look at real-user metrics (the Chrome UX Report or your own monitoring).
- Find which metric is bad in the field: LCP (main content late), INP (input slow, main thread busy) or CLS (layout jumps).
- Then decide network or CPU: the waterfall for large bundles, unoptimised images and blocking requests; the Performance panel for long tasks.
- Fix, then measure again in the field.

**Follow-up:** Which single change is often the biggest win, and the least technical?

**Detail worth adding:** Deferring or removing third-party scripts: chat widgets, analytics, ad and A/B-testing tags. They load on every page, run on the main thread and are often added by other teams. After that come code splitting per route, responsive modern images, preloading the LCP resource and virtualising long lists.

**Revise:** [[frontend/07-practices/02-performance|Performance]].

</details>

## Related
<!-- bite: fc682173-20ab-403b-b8c7-5218497e7b72 -->
- [[frontend/interview/01-react-rendering-and-performance|React, rendering and performance]]
- [[frontend/interview/02-javascript-and-typescript|JavaScript and TypeScript]]
- [[concepts/interview/01-apis-auth-and-practices|APIs, auth and practices]]
- [[architecture/interview/index|Architecture interview prep]]: the system-design round
