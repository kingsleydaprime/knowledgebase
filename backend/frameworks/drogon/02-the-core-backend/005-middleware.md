---
id: 4b5b216b-5ca1-4707-b927-77b9f6d5234f
---

# Middleware

**Drogon calls its middleware filters: small objects a matched request visits in registration order before the endpoint, each holding two obvious powers — call `fchain()` to pass the request on to the next filter or the endpoint, or call the filter callback `fcb(response)` to answer the request itself and end its journey there.**

## Before you start
<!-- bite: a8a2db6a-f887-48ee-a960-73fc25c87e64 -->

You should already have [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s menu running: eight operations declared, the pin at $8$, and both 404 journeys — handler and framework — predicted correctly before curling.

After this lesson you will be able to:

1. Write two Drogon filters: a logger that passes every request on, and a staff guard that refuses writes without a key.
2. Register the filters in an order you chose on purpose, and say what changes if the order swaps.
3. Trace one request through the chain — entries visited, endpoint reached or not, log lines written.
4. Name the three answer doors (filter refusal, handler answer, framework 404) and state why the pin stays at $8$.

## What middleware is
<!-- bite: 1f0c28a2-7c0f-4144-8055-d903e27ab043 -->

That pair of powers is the whole subject. A logger uses only the first. A guard uses both. The endpoint runs only if every filter in front of it chose to pass the request on — which is why registration order is behaviour, not decoration: whichever filter stands first gets the first decision, and a refusal from an outer filter means inner filters and the endpoint never run at all.

Two honest boundaries, stated up front. The staff key below is a placeholder that makes the guard's *mechanics* visible; real authentication arrives in Part 3, and nothing here is security. And the chain wraps *matched* requests: an address no template claimed earns the framework's 404 without visiting any filter, a claim the live-check list verifies against a real build first.

## Think of it like this
<!-- bite: 0d1625f9-fc76-475f-8166-2a22e4ee98b8 -->

Think of a nightclub door with two staff in a row. The first checks your name against the guest list and waves you through to the second; the second checks your coat ticket, and if it is missing, sends you away right there — the dance floor inside never sees you at all. Swap the two staff and the same guest gets a different evening: refused by the first man, he never reaches the second man's clipboard.

**Where the analogy stops working.** Door staff see the guest; filters see a request object they can inspect, stamp and hand onward — and a filter that answers does not merely turn the guest away, it writes the refusal slip (here, a 401 with a JSON body) and hands *that* back down the line. The order point survives intact: whoever stands first decides first, and the inside never hears about the turned-away.

## Where we stopped
<!-- bite: f39a8a10-430c-4d7e-96fd-d98e26797715 -->

Remember [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]? Eight operations, every one answering directly: a stranger's POST to `/menu` created a dish as happily as Mama's own. Two jobs now belong in front of the handlers, done once for all of them:

1. **See every request** — one log line per matched request, whichever handler answers.
2. **Keep strangers from writing** — POST, PATCH and DELETE on the menu require the staff key; reads stay open.

Both jobs are filters. Neither adds an operation, so the pin stays at $8$ — the recount is step 4.

## Terms used in middleware
<!-- bite: d8427b84-0466-48e1-8859-678a44df3360 -->

1. **Filter**: A small object with one `doFilter` method, visited by a matched request before the endpoint. It receives the request, a way to answer (`fcb`) and a way to pass on (`fchain`).
2. **Chain**: The filters in registration order, outermost first. The first registered filter is visited first; the endpoint is visited last, and only if every filter passed the request on.
3. **Pass on**: Calling `fchain()`: "continue to the next filter, or to the endpoint if I am last." A filter that neither passes on nor answers stalls the request forever, so every filter must do exactly one of the two.
4. **Short-circuit (answer)**: Calling `fcb(response)`: "this request ends here, with my answer." Inner filters and the endpoint never run. A refusal is a short-circuit with a status code attached.
5. **Header**: A named text field on a request or response beside the body, like `X-Staff-Key: demo-staff-key`. Headers carry the small per-request facts — here, a placeholder key; in Part 3, real credentials and request ids.
6. **401**: Unauthorized: the request lacks acceptable authentication for what it tried. The guard answers it for writes without the key. (Refusing a *signed-in but not allowed* user is 403's job, in Part 3's authorization lessons.)

## Step 1: two filters in one header
<!-- bite: da596add-9a54-4c95-ac11-54dac91f4dce -->

Create `src/filters/RequestFilters.h` with both filters. Read the guard slowly: it reads the method and the path, decides whether this request is a menu write, and checks the placeholder key — `demo-staff-key` is a made-up teaching value, obviously not a credential. A failed check answers 401 through `fcb` and returns *without* calling `fchain()`: that missing call is the whole refusal. A passed (or read, or non-menu) request calls `fchain()` and gets out of the way:

```cpp
// src/filters/RequestFilters.h
#pragma once

#include <drogon/drogon.h>
#include <iostream>
#include <string>

class LoggerFilter : public drogon::HttpFilter<LoggerFilter>
{
public:
    void doFilter(const drogon::HttpRequestPtr &req,
                  drogon::FilterCallback &&fcb,
                  drogon::FilterChain &&fchain) override
    {
        std::cout << "request: " << req->getPath() << "\n";
        fchain();
    }
};

class StaffGuardFilter : public drogon::HttpFilter<StaffGuardFilter>
{
public:
    void doFilter(const drogon::HttpRequestPtr &req,
                  drogon::FilterCallback &&fcb,
                  drogon::FilterChain &&fchain) override
    {
        const auto method = req->getMethod();
        const std::string path = req->getPath();
        const bool write = method == drogon::HttpMethod::Post ||
                           method == drogon::HttpMethod::Patch ||
                           method == drogon::HttpMethod::Delete;
        const bool onMenu = path == "/menu" || path.starts_with("/menu/");
        if (write && onMenu && req->getHeader("X-Staff-Key") != "demo-staff-key")
        {
            Json::Value json;
            json["error"] = "staff key required";
            auto resp = drogon::HttpResponse::newHttpJsonResponse(json);
            resp->setStatusCode(drogon::k401Unauthorized);
            fcb(resp);
            return;
        }
        fchain();
    }
};
```

## Step 1: reading the guard's two exits
<!-- bite: 6936a2a7-e2fc-41d5-a94c-7db87f427a4a -->

Predict before running: the logger always passes on, so its line appears for every matched request; the guard answers only writes on the menu without the key; reads never meet a refusal. Note what is *not* here: no login, no user, no permission — the key is one shared string, and Part 3 replaces it with real authentication. The filter's job in this lesson is the mechanics of refusing, nothing more.

**Done when** the header exists with both filters, and you can point at the exact line whose absence performs the refusal.

## Step 2: register the chain, and watch it work
<!-- bite: 276760c4-0df8-4c75-af12-fd072716bb82 -->

Register both filters in `src/main.cpp`, before the handler registrations, logger first — that order is a decision, and step 3 shows its price. Add the include and the two lines:

```cpp
#include "filters/RequestFilters.h"

// inside main(), before the registerHandler calls:
drogon::app().addFilter<LoggerFilter>();
drogon::app().addFilter<StaffGuardFilter>();
```

```bash
cmake --build build
./build/mama-put-api
# in a second terminal:
curl -i http://localhost:8080/menu/2
curl -i -X DELETE http://localhost:8080/menu/1
curl -i -X DELETE http://localhost:8080/menu/1 -H "X-Staff-Key: demo-staff-key"
```

Predict all three. The GET enters logger, enters guard (a read passes), reaches the endpoint: 200, and one log line in the app's terminal. The DELETE without the key enters logger, enters guard, and is answered there: 401, endpoint visits $0$, the dish stays, still one log line. The same DELETE with the key passes both filters and reaches the endpoint: 204, the dish is gone.

**Done when** the three answers are 200, 401 and 204 in that order, the app's terminal shows one `request:` line per curl, and dish 1 survived the refused DELETE (fetch it before the keyed one if you want the proof in order).

## Step 3: swap the order, and watch the behaviour change
<!-- bite: a76b3248-0b38-419c-a883-32725e1be185 -->

Now the experiment the whole lesson exists for. Swap the two registration lines — guard first, logger second — rebuild, and repeat the keyless DELETE:

```bash
curl -i -X DELETE http://localhost:8080/menu/<a-dish-that-exists>
# predict first: status? log lines in the app terminal?
```

Predict before running: the guard now stands outside the logger. It refuses, `fchain()` is never called, the logger is never entered — **0 log lines** for that refusal, though the answer is the same 401. Swap the lines back. The chain's order decided whether the refusal was observed at all, which is the entire content of the slogan "order is behaviour": not a style preference, a difference in what the system does.

**Done when** you have observed (or, failing a live build yet, traced in worked example 2) the swapped refusal logging $0$ lines against the restored order's $1$, and your notes say which order the project keeps and why: logger outside guard, so refusals are seen.

## Step 4: the three answer doors, and the pin recount
<!-- bite: 06895e9f-c185-4932-bb94-efa0a9ec24e9 -->

Every answer in this API now comes through one of three doors. Name them, because later lessons will add a fourth (real login) and doors are easier to keep straight than statuses:

| Door | Who answers | Filters visited? | Example |
|---|---|---|---|
| Filter refusal | the guard, via `fcb` | filters up to the guard | keyless DELETE: 401, endpoint visits $0$ |
| Handler answer | a controller method, via its callback | all filters, then the endpoint | missing dish: handler 404, endpoint visits $1$ |
| Framework answer | Drogon itself | none (no template matched) | `/menu/abc`: 404, endpoint visits $0$, log lines $0$ |

The exception door is the coroutine handler's own `try` block from [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]: code that throws inside a handler is caught there and answered 500 once, inside the endpoint visit — filters neither see it nor need to. (Whether an *uncaught* throw in a filter or handler is caught by the framework on your recorded package is a live-check item; the taught shape is the handler's own catch.)

Recount the pin by the rule from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] — one operation per declared method-and-template pair: the filters declared $0$ pairs, so $8 + 0 = 8$. The pin does not move. A project that also did [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s orders practice guards $5$ writes instead of $3$ and still pins at $11$: $8 + 3 = 11$ operations, $5$ of them behind the guard.

**Done when** you can place any curl you have run this lesson behind exactly one of the three doors, and state the pin as $8 + 0 = 8$.

## Seeing the chain walked
<!-- bite: 0eb2dab9-6db5-40d3-977c-85ff6b043278 -->

The clean journey as a picture: three visits, one log line, and the endpoint reached because both filters chose to pass the request on.

![A GET /menu/2 request entering the logger then the staff guard then running the endpoint once: 3 visits in all, with the logger writing 1 log line when the request enters it, because it stands outside the guard](../../../images/drogon1-filter-chain.svg)

## Worked example 1: the clean journey, counted
<!-- bite: 70fc6f5b-1037-44a0-a530-4a241bc646b6 -->

`GET /menu/2`, chain registered logger then guard. Trace it filter by filter:

| Visit | Filter | Decision | Log lines so far |
|---|---|---|---|
| $1$ | logger | pass on (`fchain()`) | $1$ |
| $2$ | staff guard | read, so pass on | $1$ |
| $3$ | endpoint | handler answers dish 2 | $1$ |

Visits: $2$ filters $+$ $1$ endpoint $= 3$. Log lines: the logger writes on entry and the guard writes none, so $1$. Status: $200$ from the handler. Every number in that row is decided by the registration order in step 2 — swap the filters and a *refused* request's row changes (worked example 2), even though this clean row looks the same.

## Worked example 2: the refusal, and the swap
<!-- bite: 8d88a2b3-bd7d-4b05-9234-894b3ffec1ac -->

`DELETE /menu/1` with no key, both orders. First the project's order (logger outside guard):

| Visit | Filter | Decision | Log lines |
|---|---|---|---|
| $1$ | logger | pass on | $1$ |
| $2$ | staff guard | **answer 401, no `fchain()`** | $1$ |

Endpoint visits: $0$. Dish 1: still in the list, $3$ dishes before and after. Now swap the registration (guard outside logger): the guard is visit $1$, answers 401, and the logger is never entered — log lines $0$, endpoint visits $0$, status still $401$. One line moved; the *observable behaviour* of the system changed (a refusal became invisible) while every status code stayed put. That is order-as-behaviour, counted.

## Seeing the guards decided
<!-- bite: 5137b750-2b09-4c70-9935-d07745492813 -->

The refusal, the keyed pass and the swap as one picture — look at the log-line count, which is the only number the swap changes.

![Two guard outcomes and an order experiment: a DELETE without the staff key refused with 401 and 0 endpoint visits while the dish stays, the same DELETE with the key reaching the endpoint once, and the swapped order losing the log line entirely (0 lines), with the pin unchanged at 8 because filters add 0 operations](../../../images/drogon1-filter-guards.svg)

## Worked example 3: what the guard guards
<!-- bite: 1099d7e5-3993-49a0-9965-d55e26392480 -->

Count the guarded operations from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s table. Writes on the menu: POST `/menu`, PATCH `/menu/{dishId}`, DELETE `/menu/{dishId}` — that is $3$. Reads: the five GETs. $3 + 5 = 8$, the pin, split by who may pass the guard: writes need the key, reads do not.

Fresh case, same counting: a project that did the orders practice adds POST `/orders` and PATCH `/orders/{orderId}/status` as writes ($3 + 2 = 5$ guarded) and GET `/orders/{orderId}` as a read ($5 + 1 = 6$ reads) — $5 + 6 = 11$, the practice pin, with the guard's reach grown by exactly the two new writes and not one operation more. The guard's own test, `write && onMenu`, decides reach per request; the counting here is how you audit that the decision covers what you meant.

## Worked example 4: three doors, one status each
<!-- bite: eae5f486-e354-4eaa-9694-7aee7ff0d71e -->

Three requests, one per door. For each: visits, log lines, status.

| Request | Door | Visits | Log lines | Status |
|---|---|---|---|---|
| `DELETE /menu/1`, no key | filter refusal | logger, guard | $1$ | $401$ |
| `GET /menu/99` | handler answer | logger, guard, endpoint | $1$ | $404$ (ours) |
| `GET /menu/abc` | framework answer | none | $0$ | $404$ (framework's) |

The two 404s differ in visits and log lines while agreeing on status — the same lesson as [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s two 404 journeys, now with the chain's observation attached: a framework 404 is the only door that never reaches the logger. If your live build shows the logger line for `/menu/abc`, the contract in step 4 is wrong for your package and that is exactly what the live-check entry exists to catch.

## The C++ in this lesson
<!-- bite: 436974d1-90bf-42ee-80a2-bf0297f997aa -->

1. **`drogon::HttpFilter<LoggerFilter>`**: The filter base, templated on the derived class (the base learns the derived type as a template argument, so registration can name the type). Each filter derives from its own instantiation — `HttpFilter<StaffGuardFilter>` for the guard — so registration can name the type.
2. **`doFilter(req, fcb, fchain)`**: The one method every filter writes. `fcb` answers, `fchain` passes on, and the override must do one or the other on every path — falling off the end doing neither stalls the request.
3. **`req->getMethod()` returning an enum**: Method comparisons are against `drogon::HttpMethod::Post` and friends, never string compares — the type makes "Pastch" unrepresentable.
4. **`path.starts_with("/menu/")`**: C++20's string prefix test. The guard's reach is a prefix test plus one exact match (`path == "/menu"` for the collection itself), which is the whole of "on the menu" in one expression.
5. **`req->getHeader("X-Staff-Key")`**: Header lookup by name, returning the value as text (empty when absent). The comparison is against the placeholder string, in the open, where Part 3 will replace it.
6. **`std::cout` in the logger**: Deliberate minimalism. A real system logs through a logging library with levels and destinations; here one line on stdout is enough to *count*, and counting is the lesson.

## Common pitfalls and traps
<!-- bite: 2d299e45-0e4b-4f40-a8ca-2411d5576242 -->

1. **Forgetting both exits.** A filter path that neither calls `fchain()` nor answers `fcb` stalls the request forever — no status, no error, just silence. Every branch must do exactly one.
2. **Registering the guard outside the logger by accident.** The refusals still work (401 either way) and become invisible (0 log lines). Order is behaviour: choose it, then write down why.
3. **Believing the placeholder key is authentication.** `demo-staff-key` is one shared string in the source. It teaches the refusal mechanics; Part 3's real login is a different lesson with different machinery, and worked example 3's counts are about reach, not security.
4. **Expecting filters to run for unmatched paths.** On the taught contract, `/menu/abc` never enters the chain (0 log lines). Debugging "why didn't my filter log that 404?" starts at the door table, not at the filter.
5. **Guarding reads by momentum.** The guard's test is `write && onMenu`; widening it to every method quietly locks the public menu and breaks [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s curls. The guarded set is $3$ writes — recount it after any route change.
6. **Counting filters as operations.** The pin counts declared method-and-template pairs: $8 + 0 = 8$. A filter is not an operation, however important its behaviour.

## Check your understanding
<!-- bite: a568d2f2-6101-4c8d-87e7-086aa8ad58b5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="583e6749" -->
   A filter receives a request it intends to refuse. What must it do, and not do?

   - [x] Answer through `fcb(response)` and not call `fchain()`
   - [ ] Call `fchain()` first, then answer, so inner filters see it too
   - [ ] Return a response value and let the framework deliver it

   <details><summary>Answer</summary>

   The first. Answering ends the journey at this filter; passing on is the opposite choice, and a handler-style return delivers nothing in filter land.

   </details>

2. <!-- q: exact id="74dd5127" answer="0" -->
   With the guard registered *outside* the logger, a keyless DELETE is refused. How many log lines does that refusal produce?

   <details><summary>Answer</summary>

   $0$. The guard answers before the logger is ever entered — the swap experiment of step 3.

   </details>

3. <!-- q: gap id="272f8f32" answers="fchain()" -->
   A filter that wants the next filter (or the endpoint) to see the request calls `___`.

   <details><summary>Answer</summary>

   `fchain()` — pass-on. The only other legal move is answering through `fcb`.

   </details>

4. <!-- q: mcq id="3649d1e4" -->
   `GET /menu/abc` arrives at the app from step 2. On the contract this lesson promises, which door answers, and how many log lines appear?

   - [ ] The filter door: the guard refuses it, 1 log line
   - [x] The framework door: no template matched, 0 log lines
   - [ ] The handler door: the one-dish handler answers, 1 log line

   <details><summary>Answer</summary>

   The framework door. The chain wraps matched requests; an unmatched path enters no filter and reaches no endpoint.

   </details>

5. <!-- q: open id="ab0a3bd0" -->
   A classmate registers the guard before the logger "because security should come first", and reports the menu is now impossible to debug: refused writes leave no trace. Answer in two sentences: what did the swap change, and what is the project's order and why?

   <details><summary>Answer</summary>

   The swap changed observability, not statuses: with the guard outside, a refusal short-circuits before the logger runs, so 401s are invisible. The project registers logger first and guard second, so every matched request — refused or not — is logged before any decision is made.

   </details>

6. <!-- q: exact id="02306a4e" answer="8" -->
   The pin was $8$ before the filters. Filters declared $0$ operations. What is the pin after this lesson?

   <details><summary>Answer</summary>

   $8 + 0 = 8$. Operations are declared method-and-template pairs; filters add none.

   </details>

## Check your understanding: worked problems
<!-- bite: da890645-dacb-49a7-845c-ecc694aade77 -->

1. <!-- q: exact id="f641166f" answer="3" -->
   Chain: logger, guard, endpoint. A keyed DELETE reaches the endpoint. How many visits in total (filters entered plus endpoint)?

   <details><summary>Answer</summary>

   $2 + 1 = 3$: logger, guard, endpoint — the same walk as the clean GET in worked example 1.

   </details>

2. <!-- q: exact id="8874bc82" answer="5" -->
   [[backend/frameworks/drogon/02-the-core-backend/004-routing|Lesson 004]]'s practice project pins at $11$ operations, of which the writes are POST `/menu`, PATCH and DELETE on a dish, POST `/orders`, and PATCH an order's status. How many operations does the staff guard cover there?

   <details><summary>Answer</summary>

   $5$: the three menu writes plus the two order writes. The six reads pass open — $5 + 6 = 11$.

   </details>

3. <!-- q: open id="0184a176" -->
   `POST /menu` arrives with the correct key, then with the key mis-spelt `demo-staff-kee`. For each: door, status, endpoint visits, log lines. One table row each.

   <details><summary>Answer</summary>

   With the key: pass-on through both filters, handler door, endpoint visits $1$, log lines $1$, status $201$. Mis-spelt: the guard's comparison fails, filter door, endpoint visits $0$, log lines $1$ (logger stands outside), status $401$ — and nothing was created, so a following `GET /menu` still lists the old count.

   </details>

4. <!-- q: mcq id="8fc33bf8" -->
   A filter's middle branch neither calls `fchain()` nor answers `fcb`. What does the client experience?

   - [ ] A 500 from the framework, immediately
   - [x] Nothing: the request stalls indefinitely on that branch
   - [ ] The endpoint runs anyway after a timeout this subject defines

   <details><summary>Answer</summary>

   Nothing at all. Pass-on or answer are the only two exits; taking neither leaves the request held forever, which is pitfall 1.

   </details>

## Practice — independent task
<!-- bite: ff788737-7e9d-4979-a172-9632f62ce690 -->

Run the swap experiment on your own project and record it like a measurement: (1) with the project's order, a keyless DELETE — status, log lines, dish count after; (2) swap the registrations, rebuild, repeat — status, log lines; (3) swap back. Then repeat the keyless DELETE once more with the key header added and mis-spelt, once each.

**Done when** your notes hold the four-row table (order × key present/absent) with statuses and log-line counts that match worked example 2's predictions, the project's order is restored to logger-then-guard, and the dish you attacked survived every keyless attempt.

## Your project so far
<!-- bite: 72fde50f-7231-4325-8252-e331cf8b072d -->

```text
mama-put-api/
├── CMakeLists.txt          ← builds main.cpp, MenuController.cpp (header-only filters need no line)
├── DECISION-cpp.md         ← lesson 003's decision paragraph
└── src/
    ├── main.cpp            ← now registers LoggerFilter, then StaffGuardFilter, then the 2 root handlers
    ├── filters/
    │   └── RequestFilters.h ← both filters: pass-on logger, key-checking guard
    └── menu/
        ├── MenuController.h
        └── MenuController.cpp  ← 6 handlers, unchanged by the filters
```

Files: six on the main track. Operations: still $8$ — the filters wrap the handlers without becoming any.

## Tradeoffs, limits and extensions
<!-- bite: fb235b64-d826-41fa-8369-58d40552d219 -->

Registering the logger outside the guard buys observability for refusals at the cost of logging requests a stricter design might drop unheard — the right trade for a kitchen API, and the wrong one to make silently, which is why step 3 exists. The bigger limit is the placeholder key itself: one shared string, compared in the open, is a teaching stand-in that Part 3 must replace wholesale with per-user authentication, and the guard's reach counts (worked example 3) will need re-deriving when it does. Two spellings are queued for the first live compile: how filters are registered on your recorded Drogon package, and whether post-`fchain()` code or an uncaught throw behaves as modelled — the chain *logic* in this lesson is package-independent and is what to keep either way.

## Before moving on
<!-- bite: 0eeb7f6a-dcea-45b8-9b41-b604c0f33e9f -->

You can run a chain in a chosen order, pass a request on or answer it, and trace exactly who was visited and what was logged: **two filters ($2$ entries), the endpoint reached only when every filter passes on, log lines $1$ outside and $0$ inside, pin unchanged at $8$.**

**Next:** [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|006 — Structuring a Drogon App]]. The behaviour is right; the shape is not — six handlers, a shared list and two filters are still squeezed into a handler file and a `main`. Splitting them into layers is next.

## Related
<!-- bite: a2d5efe0-ee9d-461e-9edc-8c48874ffe57 -->

- [[backend/frameworks/drogon/02-the-core-backend/004-routing|004 — Routing]] — the eight operations these filters wrap
- [[backend/frameworks/drogon/index|Drogon]] — the subject index, whose middleware line this lesson fulfils
- [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|Middleware in ASP.NET Core]] — the same chain idea where `await next()` makes the way back explicit

## About this lesson
<!-- bite: 42ae56e2-0e7f-4a2b-afd0-da5fe049c79a -->

- **Not run against real Drogon yet:** the two filters and the registration lines were compiled in scratch against hand-written fake Drogon headers defining the filter base, the callback/chain callables and `addFilter` registration. What the fake cannot prove is queued first in LIVE entry 172: the real registration spelling and whether registration order is visit order on your package, `getHeader`/`getMethod` behaviour for absent and mis-spelt keys, whether unmatched paths skip the chain (the $0$-log framework door), and what an uncaught throw does. The chain counts — clean $3$ visits and $1$ log, refusal $0$ endpoint visits, swapped $0$ logs, guarded writes $3$ (main) and $5$ (with orders), pin $8 + 0 = 8$ — are modelled in `scripts/diagrams/drogon_batch1.py`, asserted before drawing. The key value `demo-staff-key` is a made-up placeholder, labelled as not-authentication wherever it appears.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: the filter chain, pass-on versus answer, order as behaviour, and the 404 and error doors.
- **Sources:** this stub's topic list (the chain, passing a request on, why order is behaviour, the 404 and error handlers), [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s route table and pin, the index's middleware line, and the sibling chain lessons for the refusal-and-swap experiment shape.
