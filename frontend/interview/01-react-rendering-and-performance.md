---
id: da3eb4ad-00fa-497e-b948-a83c39919bbe
kind: interview-bank
---

# Frontend Interview Questions: React, Rendering and Performance

These questions check whether you know what the browser and React are doing under your components: what a re-render really costs, where a page is rendered, why one animation is smooth and another stutters. Interviewers listen for the pipeline underneath, not the API names.

## React

### What happens when state changes
<!-- q: interview id="c8077c83" level="beginner" hot="2" -->

What actually happens when React state changes?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Setting state schedules a re-render: React calls your component function again and gets a new element tree.
- It compares the new tree with the old one (reconciliation) and applies only the DOM changes needed.
- Rendering isn't touching the DOM: a re-render that produces the same output costs CPU but no DOM work.
- Updates are batched, so several state updates in one handler give one render (since React 18, in promises and timeouts too).
- Reading the state variable right after setting it gives the old value, so use the updater form `setX(x => x + 1)` when the new value depends on the old.

**Follow-up:** Why shouldn't you use the array index as a list item's `key`?

**Detail worth adding:** Keys tell React which old element matches which new one. With index keys, when the list is reordered or an item is removed, React matches the wrong elements, so state inside the children ends up on the wrong row: the classic "the ticked checkbox moved to another item" bug. Use a stable ID from the data.

**Revise:** [[frontend/frameworks/react/02-the-browser/002-the-react-model|The React Model]].

</details>

### useEffect running twice or forever
<!-- q: interview id="121dd377" level="intermediate" hot="2" -->

Why does my `useEffect` run twice, or loop forever?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Twice in development is StrictMode mounting effects twice on purpose to expose missing cleanup; it doesn't happen in production.
- If running twice breaks the component, there's a real bug, such as a listener never removed or a fetch never aborted.
- An infinite loop means a dependency is recreated on every render (an inline object, array or function), so the effect reruns, sets state, renders, and reruns.
- Fix it by memoising the value (`useMemo`, `useCallback`), moving it out of the component, or restructuring so no effect is needed.

**Follow-up:** When do you actually need an effect at all?

**Detail worth adding:** Only to keep in sync with something outside React: a subscription, a timer, a WebSocket, an imperative library. Deriving values from props should be calculated during render, and reacting to a click belongs in the click handler. Most effects in real codebases are unnecessary and are where these bugs live.

**Revise:** [[frontend/frameworks/react/02-the-browser/002-the-react-model|The React Model]].

</details>

### Where state should live
<!-- q: interview id="aacf264b" level="intermediate" hot="1" -->

How do you handle state management, and when do you need a library?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Split state into kinds first, because mixing them is the real mistake.
- Server state (data the backend owns) needs caching, refetching and de-duplication: TanStack Query or SWR, not Redux.
- Client state (open modals, drafts) lives in `useState`, or a small store like Zustand when widely shared.
- URL state (filters, page number, tab) belongs in the URL so it can be shared and survives a refresh, and it's often forgotten.
- Form state is its own problem, with tools such as React Hook Form.

**Follow-up:** A team says "we need Redux". What do you check first?

**Detail worth adding:** Whether most of that "global state" is really server data being cached badly. Once server data moves into a query library, what's left is usually small enough for local state, context or a tiny store. Start local and lift state only when something needs it; premature global state is the frontend's premature microservices.

**Revise:** [[frontend/03-state-and-data/01-state-management|State Management]], [[frontend/03-state-and-data/02-data-fetching-and-server-state|Data Fetching and Server State]].

</details>

## Rendering

### CSR, SSR, SSG or ISR
<!-- q: interview id="980cba5a" level="intermediate" hot="2" -->

CSR, SSR, SSG, ISR: pick one and defend it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- CSR renders in the browser: fine for logged-in dashboards, but a slow first paint and weak SEO.
- SSR renders on the server for every request: personalised pages that need SEO, at the cost of server time, and time-to-first-byte includes your data fetching.
- SSG renders at build time: content that rarely changes, but updating means a rebuild, which gets slow with many pages.
- ISR builds pages and refreshes them in the background: large content sites, at the price of a stale window.
- It's a decision per route, not per app: marketing pages static, a dashboard client-rendered, a product page with live stock server-rendered.

**Follow-up:** What does hydration cost, and what are server components trying to fix?

**Detail worth adding:** SSR sends the HTML *and* the JavaScript to make it interactive, so the markup is paid for twice, and there's a gap where the page looks ready but ignores clicks. React Server Components send parts that never need client JS as plain output, and streaming with selective hydration lets interactive islands wake up one at a time.

**Revise:** [[frontend/06-rendering/01-rendering-strategies|Rendering Strategies]], [[frontend/06-rendering/02-hydration-and-the-server-boundary|Hydration and the Server Boundary]].

</details>

## Performance

### Core Web Vitals
<!-- q: interview id="2dd6bfde" level="intermediate" hot="1" -->

What are the Core Web Vitals, and how do you fix each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- LCP (Largest Contentful Paint) is when the main content appears; fix it mostly at the network layer: preload the hero image, use a CDN and modern image formats, cut round trips.
- INP (Interaction to Next Paint, which replaced FID) is how fast the page responds to input across the visit; fix it by breaking up long tasks, deferring non-critical JS and moving work off the main thread.
- CLS (Cumulative Layout Shift) is how much the page jumps; fix it by reserving space: width and height on images, `aspect-ratio`, no content injected above what's there, fonts with matched fallbacks.
- Most LCP problems are network problems and most INP problems are main-thread problems, so knowing which you face tells you where to look.

**Follow-up:** LCP is 4 seconds on mobile. Where do you look first?

**Detail worth adding:** At the network waterfall for the LCP element: how late the browser *discovers* the image (is it in CSS, or added by JavaScript?), render-blocking CSS and scripts in front of it, and its size. Preloading the image and serving a smaller, modern version often halves LCP without touching any component code.

**Revise:** [[frontend/07-practices/02-performance|Performance]], [[networking/15-network-performance|Network performance]].

</details>

### Animating transform versus top and left
<!-- q: interview id="199bcb23" level="intermediate" hot="2" -->

Why is animating `transform` faster than animating `top` or `left`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The browser draws a frame in four stages: style, layout, paint, composite.
- Changing `top`, `left` or `width` changes geometry, so layout and paint run again on every frame, for that element and maybe its neighbours.
- Changing `transform` or `opacity` can be done by the compositor alone, often on the GPU, skipping layout and paint.
- At 60 frames a second you have 16.7 ms per frame for everything, and layout on a complex page can use all of it.
- Use `requestAnimationFrame`, not `setInterval`, so updates line up with frames.

**Follow-up:** What is layout thrashing, and how do you avoid it?

**Detail worth adding:** Reading a layout value (`offsetHeight`) right after writing a style forces the browser to run layout immediately so the read is correct. Do that inside a loop and you get one forced layout per item, and the page freezes. Batch all the reads first, then all the writes. And use `will-change: transform` deliberately: each promoted layer costs memory, so promoting everything makes things worse.

**Revise:** [[frontend/07-practices/02-performance|Performance]], [[frontend/frameworks/gsap/09-performance-and-gotchas|GSAP performance and gotchas]].

</details>

### Debugging a slow page
<!-- q: interview id="ae203689" level="intermediate" hot="1" -->

How would you debug "the page is slow"?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- First ask which slow: the first load, responding to clicks, or scrolling and animation, because each is a different investigation.
- The Network tab's waterfall: render-blocking resources, too many round trips, huge images, and whether time-to-first-byte (the server) or transfer (the payload) is the slow part.
- The Performance panel: long tasks over 50 ms block input; look for layout thrashing and heavy scripting.
- The React Profiler shows which components re-render and why; often a context value recreated each render re-renders the whole tree.
- The Coverage tab and a bundle analyser find unused JS, often a date library or icon set imported whole.

**Follow-up:** It's fast on your laptop but users complain. Why might that be?

**Detail worth adding:** Your laptop has a fast CPU and office Wi-Fi; your users may have a mid-range Android on a slow mobile network. Measure with CPU and network throttling turned on, or on a real cheap phone, before optimising anything; the users you're losing are the ones you're not testing as.

**Revise:** [[frontend/07-practices/02-performance|Performance]].

</details>

## Accessibility and security

### Making an app accessible
<!-- q: interview id="8618b2a9" level="intermediate" hot="1" -->

How do you make a web app accessible, and why does it matter beyond compliance?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Semantic HTML first: a `<button>` gives keyboard use, focus and screen-reader meaning for free; a `<div onClick>` gives none of it.
- ARIA only for what HTML can't express, because wrong ARIA is worse than none.
- Every control reachable by keyboard, with a visible focus outline (never `outline: none` without a replacement).
- Enough colour contrast, labelled form inputs, and alt text that says what the image is for.
- Respect `prefers-reduced-motion` in animations.

**Follow-up:** Why does `prefers-reduced-motion` matter so much in an animation-heavy site?

**Detail worth adding:** For people with vestibular disorders, parallax and large motion can cause real nausea and dizziness, so it's harm, not polish. It's also one media query to honour. Beyond that, semantic markup helps SEO and keyboard support helps power users, so accessibility work pays for everyone.

**Revise:** [[frontend/05-cross-cutting/01-accessibility|Accessibility]].

</details>

### Where to store an auth token
<!-- q: interview id="7577065a" level="intermediate" hot="2" -->

Where do you store an auth token in a browser?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `localStorage` is readable by any JavaScript on the page, so one XSS bug or a compromised npm package can steal every user's token.
- An `httpOnly` cookie is invisible to JavaScript, so XSS can't read it, but it's sent automatically, so you need CSRF protection; `SameSite=Lax` or `Strict` covers most of it.
- In memory is safest but lost on refresh, so pair it with a refresh token in an `httpOnly` cookie.
- A strong setup: refresh token in an `httpOnly`, `Secure`, `SameSite` cookie, access token in memory.

**Follow-up:** If you use `httpOnly` cookies, are you safe from XSS?

**Detail worth adding:** No. An attacker running script on your page can't read the cookie, but can still send requests from the user's browser, and the browser attaches the cookie for them. Token storage limits the damage (the token can't be carried away and reused elsewhere); it doesn't replace preventing XSS with output encoding and a Content Security Policy.

**Revise:** [[backend/07-auth/02-authentication-2/index|Authentication 2: Sessions and Cookies]], [[cybersecurity/04-web-security/index|Web security]].

</details>
