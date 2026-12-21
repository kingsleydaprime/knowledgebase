# State and Data

**State and data are the information a page keeps while you use it and the information it fetches from a server.** It is the hardest part of frontend work.

## What you'll be able to do

By the end of this section you will be able to:

- decide where a piece of client state should live;
- treat server data as a cache, and handle the five states a fetch can be in;
- prevent the search race condition and request waterfalls, and write optimistic updates;
- model content in a headless CMS so a non-technical editor can change it without breaking the page.

## Lessons

1. [[frontend/03-state-and-data/01-state-management|01 — State Management]] — the client half
2. [[frontend/03-state-and-data/02-data-fetching-and-server-state|02 — Data Fetching and Server State]] — **server state is a cache, not state**, the five states everyone forgets, the search race condition, waterfalls, optimistic updates, **and why filters belong in the URL**
3. [[frontend/03-state-and-data/03-content-modeling-and-headless-cms|03 — Content Modelling and the Headless CMS]] — the third design discipline: **what should a non-technical person be able to change, and how badly can they break the page doing it?** Ordering, singletons, **why `required()` is a form check and not a constraint**, presentation coupling, and the fallback pattern's silent failure

## Related
- [[frontend/index|The frontend course]] · [[backend/03-api-engineering/08-idempotency-and-retries-1/index|the other end of the same problem]]

## About this section

- **Level:** intermediate.
