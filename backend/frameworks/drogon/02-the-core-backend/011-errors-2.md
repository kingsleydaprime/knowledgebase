---
id: e5a56058-88ec-4e2a-8ffb-89181f610bcc
---

# Errors and Structured Responses 2: One Error Handler

**One error handler means a single door where every thrown failure becomes the problem shape — by kind for our errors, by refusal for the guard, and by catch-all for our bugs — with a request id tying each answer to its log line.**

## Before you start
<!-- bite: ff46233a-3ed8-446b-947a-4baf3b2b9618 -->

You should already have [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s shapes and throws: `AppError` kinds with no statuses stored, services translating absence into `notFound`, enveloped successes, and six interim per-handler catches passing an empty request id.

After this lesson you will be able to:

1. Give every matched request an id that appears in every answer — success, problem and refusal alike.
2. Replace six interim catches with one outermost catch filter, and fold the guard's refusal into the same problem shape.
3. Keep unknown bugs generic for the client and complete in the log, under the same request id.
4. State the door that stays outside the handler — the framework's unmatched-path $404$ — and recount visits, doors and the pin.

## What one error handler is
<!-- bite: 87b42ada-16c4-4f89-81d1-212cd506651e -->

**One error handler is the single place failures become answers: every kind of problem enters through it and leaves in the shape [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] chose.** This is part 2 of 2 on errors. A request-id filter mints the id first, an error-catch filter wraps everything inside it, the guard's refusal becomes a thrown kind answered by that same catch, and the six per-handler catches from [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] are deleted. What deliberately stands outside the handler — an address no template claimed — is named in step 4 and counted in worked example 3, because hiding it would teach a door that does not exist in the chosen shape.

## Think of it like this
<!-- bite: 1ad98ce0-ffee-463b-b1fa-113e630283c4 -->

Mama's notebook now has a number on every page. When a problem is told at the counter, the helper writes the number on the slip the customer carries home and the same number in the notebook's full story. Weeks later, "my slip says 41" finds page 41 — the polite words outside, the whole truth inside, one number joining them.

**Where the analogy stops working.** A notebook page is written after the conversation. A request id is minted before anything runs and must survive being carried through filters, handlers and a throw — in code it travels on the request itself, which is why step 1 parks it there rather than in a variable each handler re-derives.

## Where we stopped
<!-- bite: f926761d-3a6e-4505-bacc-079960179dad -->

[[backend/frameworks/drogon/02-the-core-backend/010-errors-1|Lesson 010]] ended with the right shapes behind the wrong plumbing:

1. Six handlers each repeat the same try/catch — forget one in the next handler you write and its failures fall to the framework unshaped.
2. Every problem body carries an empty `requestId`, so a customer's "it failed" matches no log line.
3. The staff guard still answers $401$ in [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s `{ error }` shape — the one refusal in the app that never met the problem object.
4. A genuine bug — an exception that is not `AppError` — falls wherever an uncaught throw in a coroutine handler lands, with no generic promise to the client.

## Terms used in this lesson
<!-- bite: 72b19c84-fdf1-4b7f-8e55-eda515de1598 -->

1. **Catch filter**: A filter standing outside the others whose `fchain()` call is wrapped in `try/catch`, so throws from everything inside it — guard, endpoint — arrive at its catch. Registered outermost-of-the-risky-parts, it is this subject's one handler door.
2. **Request id**: A unique label minted for each request, carried on the request, written into every answer and every log line it produces.
3. **Bug door**: The catch-all branch for exceptions nobody predicted. The client sees a generic $500$ problem; the log keeps the exception, the stack story your logger can print, and the request id.
4. **Headers already sent**: The state where a response has begun leaving. Nothing can change its status then — the Express sibling hands such errors to its framework; here the catch filter answers what it can and the divergence is named in step 3.
5. **Framework door**: The answer for a path no template claimed, produced by Drogon itself before any filter runs. It is a door of the system, but not of the handler — counted separately in worked example 1.

## Step 1: a request id for every request
<!-- bite: e0823824-fd14-455d-b80c-fa245fdf6ef9 -->

Add two filters to `src/filters/RequestFilters.h` — the request-id minter and the catch filter — and register them in `main.cpp` ahead of [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s pair. Order is the lesson's whole subject, as it was in Middleware: minter first (everybody downstream reads the id), logger second (its line can carry the id), catch third (it wraps the guard and the endpoint), guard last of the four:

```cpp
// src/filters/RequestFilters.h (appended; LoggerFilter and StaffGuardFilter stand,
// the guard is reshaped in step 2)

#include <random>
#include <sstream>

namespace {

std::string mintRequestId()
{
    // 16 hex digits from the platform generator: unique enough to join a log
    // line to an answer, with no external service involved. Record yours:
    // the exact generator spelling is a first-compile item (LIVE entry 172).
    static thread_local std::mt19937_64 rng{std::random_device{}()};
    std::ostringstream out;
    out << std::hex << rng();
    return out.str();
}

std::string requestIdOf(const drogon::HttpRequestPtr &req)
{
    auto &attrs = req->attributes();  // chosen shape: the request's own attribute bag
    auto it = attrs.find("requestId");
    return it == attrs.end() ? std::string{} : std::any_cast<std::string>(it->second);
}

}  // namespace

class RequestIdFilter : public drogon::HttpFilter<RequestIdFilter>
{
public:
    void doFilter(const drogon::HttpRequestPtr &req,
                  drogon::FilterCallback &&fcb,
                  drogon::FilterChain &&fchain) override
    {
        req->attributes()["requestId"] = mintRequestId();
        fchain();
    }
};
```

## Step 1: the attribute bag, chosen out loud
<!-- bite: be64a488-2051-4188-999b-a99cebf6b325 -->

The minter stands written; why the id travels on the request itself is stated here.

The attribute bag is this subject's chosen shape for carrying the id — the request object itself is the one carrier every filter and handler already shares, so no thread-local and no signature threading is needed. Whether your recorded Drogon package spells request attributes exactly so is a first-compile item on LIVE entry 172; the contract taught — mint once, read anywhere downstream — is package-independent.

## Step 1: register the widened chain
<!-- bite: 0e1b5043-b9d6-4bbb-81e0-0795c8c40ef7 -->

The minter stands written; the four-filter registration order is fixed here.

Register the pair in [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s order-extended chain:

```cpp
drogon::app().addFilter<RequestIdFilter>();
drogon::app().addFilter<LoggerFilter>();
drogon::app().addFilter<ErrorCatchFilter>();  // step 2 adds the class beside this one
drogon::app().addFilter<StaffGuardFilter>();
```

**Done when** four filters stand registered in that order, and `GET /menu/2` still answers its dish — the minter changed nothing observable yet, which is the correct first state for plumbing.

## Step 2: the catch filter, and the guard folded in
<!-- bite: 7c4c74d9-20ad-41b5-94a9-5fe2a8b5b7e0 -->

Now the handler itself. The catch filter wraps its `fchain()` call: pass-on inside the `try`, throw anything from inside — guard refusal, service `AppError`, validation — and the catch turns it into the problem answer through [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s one helper, now with the real request id and the finished content type. The guard stops answering directly: it throws its kind into this same catch, so door two of worked example 1 is the guard's shape made uniform:

```cpp
// src/filters/RequestFilters.h (appended)
#include "shared/Errors.h"
#include "shared/Responses.h"

class ErrorCatchFilter : public drogon::HttpFilter<ErrorCatchFilter>
{
public:
    void doFilter(const drogon::HttpRequestPtr &req,
                  drogon::FilterCallback &&fcb,
                  drogon::FilterChain &&fchain) override
    {
        const std::string requestId = requestIdOf(req);
        try
        {
            fchain();
        }
        catch (const shared::AppError &err)
        {
            fcb(shared::problemResponse(err, requestId));
        }
        catch (const std::exception &err)
        {
            std::cerr << "requestId=" << requestId
                      << " method=" << static_cast<int>(req->getMethod())
                      << " path=" << req->getPath()
                      << " bug: " << err.what() << "\n";
            fcb(shared::problemResponse(
                shared::AppError(shared::ErrorKind::RuleBroken,  // placeholder kind
                                 "internal-error",
                                 "Something went wrong on our side. "
                                 "Quote the request ID if you contact us."),
                requestId, 500));
        }
    }
};
```

## Step 2: two finishings, stated
<!-- bite: 1f7ccb7c-a8f9-4487-9c81-b18f4471aaa8 -->

The catch stands written; the content-type and title finishings it rides with are named here.

Two finishings ride along, both stated rather than smuggled. The problem content type becomes `application/problem+json` — `problemResponse` gains an overload setting it, replacing [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s interim JSON type — and `title` stops repeating the code: a small `titleFor` in the header turns `dish-not-found` into `Dish not found` by the same first-letter rule `Errors.h` already uses. The bug catch's placeholder kind is ugly on purpose in the sketch: the finished helper takes the $500$ explicitly (the overload's third argument above), because no kind maps to $500$ — bugs are not a kind, and forcing one into the enum would teach the lookup a lie.

## Step 2: the guard throws into the catch
<!-- bite: c0a16a07-4d02-4529-a267-d81ee13a6bfb -->

The catch filter stands; the guard now throws its kind into it instead of answering in the old shape.

And the guard, reshaped to throw its kind into the catch instead of answering in the old shape:

```cpp
// src/filters/RequestFilters.h (StaffGuardFilter's refusal branch, reshaped)
        if (write && onMenu && req->getHeader("X-Staff-Key") != "demo-staff-key")
        {
            throw shared::AppError(shared::ErrorKind::Unauthenticated,
                                   "staff-key-required",
                                   "Kitchen staff only.");
        }
        fchain();
```

The placeholder key comparison is untouched — real authentication is Part 3's work, as [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]] stated. What changed is only the exit: the refusal used to build its own $\{ error \}$ body, now it throws kind `Unauthenticated` and the one catch answers it with the $401$ problem, code `staff-key-required`, request id attached.

One honesty flag belongs in this step, not buried: whether a throw from inside the chain — a guard today, a coroutine endpoint tomorrow — propagates back through `fchain()` into this catch on your recorded package is the first item of this batch's live checks (LIVE entry 172). The taught contract is the filter-catch shape; if your package answers handler throws differently, the interim per-handler catches of [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] are the fallback the shape degrades to, and the lesson's counts still describe the intended journeys.

**Done when** the catch filter class stands registered third, the guard throws instead of answering, a keyless DELETE answers the $401$ problem with a non-empty `requestId`, and `grep -c "fcb" src/filters/RequestFilters.h` shows the guard's direct answer gone.

## Step 3: delete the interim catches, finish the shapes
<!-- bite: bab06ca9-22f5-4b7f-b3bd-d69b69256feb -->

With the catch filter live, the six per-handler catches of [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]] come out — handlers keep their `try`-less bodies (parse, throw on failure, call the service, answer success), and the filter owns every failure:

```cpp
// src/menu/MenuController.cpp (getDish after the deletion; the other five likewise)
drogon::Task<> MenuController::getDish(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback,
    int64_t dishId)
{
    Dish dish = menuService().get(dishId);  // throws: caught by ErrorCatchFilter
    callback(drogon::HttpResponse::newHttpJsonResponse(
        shared::dataJson(shared::dishJson(dish))));
    co_return;
}
```

Validation failures throw `ValidationError` from the parse branch the same way — [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|lesson 009]]'s direct `validationError` callback call is gone, its issues riding in the thrown error. The two finishings from step 2 land here in the shared helper: problem content type `application/problem+json`, human titles from codes. Successes were already enveloped in [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]; $204$s stay empty and the text roots stay text, exemptions restated once so the finished app's shape is sayable in one sentence: *every JSON answer is enveloped or a problem, $204$ is empty, text is text.*

## Step 3: the headers-sent divergence, named
<!-- bite: 96ffb744-e3d8-4675-b05a-5d06757710dd -->

The interim catches are deleted; the one case this shape cannot answer perfectly is named here.

The headers-sent divergence, named plainly: the Express sibling's handler checks whether its response already started and hands off to the framework to close the connection. This subject's catch filter has no such second move in the chosen shape — a throw after a partial answer is answered as well as it can be, and the case is recorded on LIVE entry 172 rather than papered over with an invented API. For this app's handlers, which answer exactly once through their callback, the case does not arise on any journey traced below.

**Done when** `grep -c "catch (const shared::AppError" src/menu/MenuController.cpp` prints $0$, `grep -c "problemResponse" src/menu/MenuController.cpp` prints $0$, and every curl from [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s set answers identically except for a real `requestId` and the problem content type.

## Seeing the doors
<!-- bite: 8a76a7c0-3ccf-4617-91a4-85875d5d63cc -->

The handler as one picture: three doors inside the chain, one door outside it that no filter can reach.

![One handler with three doors inside the chain plus the framework door outside: an AppError becomes its problem by kind with code, detail and request id, the guard refusal answers 401 in the same problem shape with 0 endpoint visits and 1 log line, anything else is logged in full and answered 500 with 6 client fields and 0 stack lines, and unmatched paths earn the framework 404 with 0 filters visited and 0 log lines](../../../images/drogon2-error-doors.svg)

## Step 4: try every door
<!-- bite: 0fb72e5b-c931-4e00-a1a4-bcaa965ab014 -->

```bash
curl -s http://localhost:8080/menu/2
# { "data": { "id": 2, "name": "Beans and plantain", "priceNaira": 1200, "available": true } }

curl -s http://localhost:8080/menu/99
# 404 problem: code dish-not-found, requestId non-empty

curl -s -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: demo-staff-key" \
  -d '{"priceNaira": "free"}'
# 400 problem: code invalid-request, errors lists name and priceNaira

curl -s -i -X DELETE http://localhost:8080/menu/1 | head -n 5
# 401 problem: code staff-key-required (no key sent)

curl -s http://localhost:8080/suya
# the framework's own 404: no filter visited, no log line, no problem shape
```

## Step 4: break it on purpose
<!-- bite: 7ea5d22c-03ef-41a0-b947-c17d2317aa4d -->

The four curls stand predicted; the deliberate bug is the fifth journey, tried now.

Then break something on purpose: make `listMenu` throw `std::runtime_error("oops")` for one request. Predict before running — the client gets the generic $500$ problem (`internal-error`, six fields, the request id, no `oops` anywhere), your terminal gets the full line with the same id and the message. Restore the handler afterwards. The last curl is the lesson's honest edge: `/suya` matches no template, so no filter — logger included — ever runs, and the framework answers in its own shape. That is door four, outside the handler, and [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] counted its journey before this lesson existed.

**Done when** each curl above answers its predicted door and status, the deliberate bug shows generic-outside/complete-inside under one id, and your notes state the four doors with their visit counts.

## Worked example 1: counting doors and visits
<!-- bite: 5ee70f0e-5a60-42bd-85e2-e60f5d547285 -->

Formula first — doors are counted by who answers, visits by who ran:

$$\text{doors} = 3 + 1 \qquad \text{visits (clean pass)} = 4 + 1$$

What we know: inside the chain, `AppError` (door 1), the guard's thrown refusal (door 2) and the bug catch-all (door 3) all answer through the one catch; unmatched paths answer at the framework (door 4). The chain now holds $4$ filters — request-id, logger, error-catch, guard — then the endpoint. What we want: doors $=?$, clean visits $=?$

$$\begin{aligned}
\text{doors} &= 3 + 1 &&\text{three inside, one framework} \\
\text{doors} &= \mathbf{4} &&\text{four answerers in the whole system} \\
\text{visits} &= 4 + 1 &&\text{four filters, then the endpoint} \\
\text{visits} &= \mathbf{5} &&\text{on any journey that reaches the endpoint} \\
\text{log lines (refusal)} &= \mathbf{1} &&\text{logger stands outside the guard} \\
\text{log lines (framework)} &= \mathbf{0} &&\text{no filter runs at all}
\end{aligned}$$

The framework door is the count that keeps this honest: an Express-shaped lesson would report $3$ doors and stop, because its catch-all route handler converts unmatched paths into its own error kind. Drogon's unmatched journey never enters the chain in the chosen shape, so the fourth door is the framework's, wearing the framework's shape — stated, counted, and queued for the live check rather than folded into a promise.


## Seeing doors and visits counted
<!-- bite: 45770395-7946-4990-94a8-5b0d2b1ced9a -->

The counts as one picture, beside the worked example that derives them.

![Counting doors and visits after lesson 011: 3 doors inside the chain plus the framework door outside it make 4 answerers, a clean pass visits 4 filters then the endpoint for 5 visits, a guard refusal logs 1 line, and a framework answer visits 0 filters with 0 log lines](../../../images/drogon2-doors-counts.svg)

## Worked example 2: the bug door, both sides
<!-- bite: 604089d5-d1fb-4e01-9df0-394679fe1173 -->

The deliberate `oops` throw from step 4, counted as disclosure:

| Side | Sees | Fields |
|---|---|---|
| client | generic $500$ problem | $6$ fields, $0$ stack lines, $0$ internal messages |
| your terminal | the `std::cerr` line | request id, method, path, and `oops` in full |

One request id joins the two rows: the id in the client's `requestId` field is string-equal to the id prefixing your log line, so "quote the request ID if you contact us" is a working instruction, not decoration. That equality is the entire feature — mint once in step 1, read in the catch, written to both sides.

## Seeing successes finished
<!-- bite: 9fffa269-e3d1-4fca-9882-e0b5f8240605 -->

The success side of the finished app, as one picture beside the doors.

![Successes after lesson 011: one dish answers in data, a list answers data plus meta with count 3, DELETE answers 204 empty with no envelope, and the two text roots GET / and GET /health stay plain text unchanged by the envelope](../../../images/drogon2-envelope-success.svg)

## Worked example 3: the pin, re-derived (the handler adds no operation)
<!-- bite: bfae02f9-69e6-410f-9b96-b20a7102d40b -->

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$; two new filters declare $0$ pairs. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations, plus } 0 \text{ from the handler}
\end{aligned}$$

Classification carried whole: $5$ reads $+$ $3$ writes $= 8$; $6 \times 200$, $1 \times 201$, $1 \times 204$. Filters now stand at $4$ and operations at $8$ — [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s warning, kept: the two counts answer different questions, and only one of them is the pin. Files unchanged at $18$: the new filters joined the existing header.

## The C++ in this lesson
<!-- bite: 0481ed99-fc0d-4fb4-b067-9debf424f793 -->

1. **Wrapping `fchain()` in `try/catch`**: The pass-on call becomes the supplier of everything the catch handles. Code before it (minting, logging) runs outside the catch's reach by design — a failure in the minter itself is not this door's to answer, and the registration order says so.
2. **Throwing from a filter (`throw AppError(...)` in the guard)**: Refusal becomes data carried by an exception to the one answerer. The guard's two exits from [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]] — pass on, or answer — gain a third spelling in this subject's shape: throw, and let the outside catch answer uniformly.
3. **Catching by const reference (`catch (const AppError &err)`)**: Softer and cheaper than by value — no copy of the error object on its way to the answer, and slicing is impossible through a reference to the base. The derived `ValidationError` arrives whole through the same catch.
## The C++ in this lesson: continued
<!-- bite: 59eacfdc-4875-4c44-83a3-4c3275a9c249 -->

The last three language points, numbering on from the first half.

4. **The bug catch printing the id (`std::cerr` with `requestId=`)**: The log line is built from the same string the problem body carries — one variable, two destinations, which is what makes support's lookup mechanical instead of hopeful.
5. **An explicit $500$ overload**: Bugs are not a kind, so the answer helper takes the status directly for door three rather than borrowing `RuleBroken` and lying in the lookup table. The enum keeps exactly the six operational kinds.
6. **Minting once, reading anywhere**: The request-attribute bag is the carrier — filters before the handlers write it, the catch and any future log line read it. No handler signature changes to thread the id through hand-written plumbing.

## Common pitfalls and traps
<!-- bite: d31cddde-1d46-4d5c-b5d7-c957513ef13e -->

1. **Registering the catch inside the guard.** A catch filter registered after the guard never wraps the guard's throw — refusals fall to the framework unshaped while endpoint errors answer perfectly, the worst split to debug. The catch stands third, outside the guard, on purpose.
2. **Sending `err.what()` for unknown errors.** An unrecognised exception's message can hold table names, paths or data. Door three's promise is generic outside, complete inside — a `std::runtime_error`'s text belongs only in the log line.
3. **Keeping one interim per-handler catch.** A leftover catch answers that handler's failures in [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s shape (empty id, JSON type) while its neighbours wear the finished shape — two dialects of the same problem. Step 3's greps exist to prove $0$ remain.
## Common pitfalls and traps: continued
<!-- bite: d8af8695-7ba9-4cab-b230-e83781990591 -->

The remaining pitfalls, numbering on from the first half.

4. **Promising the problem shape for unmatched paths.** `/suya` never enters the chain and earns the framework's own $404$. Clients must be told that door exists; hiding it in the lesson makes the first unknown-route curl look like a bug in their code.
5. **Minting the id inside the handlers.** Per-handler minting gives one request several ids — one in the log, another in the answer — and support's join breaks exactly when it is needed. Mint once, in the outermost filter, before anything can throw.
6. **Counting filters as operations.** Four filters now wrap eight operations. The pin counts declared pairs: $8$, $8 + 0 = 8$ after every filter this subject adds.

## Check your understanding
<!-- bite: 45215bc0-40eb-40ce-94c3-decc3d84dc20 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fe63105b" -->
   A service throws `AppError(RuleBroken, "dish-unavailable", ...)`. The catch filter answers it. What does the client get?

   - [x] $422$ problem with code `dish-unavailable`, its detail, and a non-empty `requestId`
   - [ ] $500$ — only validation errors get answered by the catch
   - [ ] $200$ with `{ "error": "dish-unavailable" }`

   <details><summary>Answer</summary>

   Door one: the kind chose $422$ in the lookup, the code and detail ride from the throw, and the id minted by the outermost filter fills the `requestId` field.

   </details>

2. <!-- q: exact id="7a2fe37a" answer="4" -->
   How many answer doors does the finished app have, counting the framework's unmatched-path answer?

   <details><summary>Answer</summary>

   $4$: three inside the chain (app errors, guard refusal, bug catch-all) plus the framework door — $3 + 1 = 4$.

   </details>

3. <!-- q: gap id="5a7ecbe5" answers="application/problem+json" -->
   Finished problem responses are served with content type `___`.

   <details><summary>Answer</summary>

   `application/problem+json` — [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s interim JSON type corrected in step 2, so clients and tools recognise the shape by its type as well as its fields.

   </details>

4. <!-- q: mcq id="754d24e8" -->
   `GET /suya` arrives at the finished app. What answers, and how many log lines appear?

   - [ ] Door one: a $404$ problem with a request id, $1$ log line
   - [x] The framework door: its own $404$, $0$ filters visited, $0$ log lines
   - [ ] The guard: $401$, since the path is unknown

   <details><summary>Answer</summary>

   The framework door. No template claimed the path, so the chain — minter, logger, catch, guard — never ran; the fourth door is the framework's, stated rather than hidden.

   </details>

5. <!-- q: open id="c029d11e" -->
   Why does the bug door never send the exception's own message to the client? Answer in two sentences.

   <details><summary>Answer</summary>

   An unknown exception's message can hold table names, file paths or data — the inside of your system, visible to anyone who asks. The client gets the generic $500$ with the request id; the full message stays in the log line under that same id.

   </details>

6. <!-- q: exact id="a5cb72bc" answer="5" -->
   Registration order is request-id, logger, error-catch, guard, then the endpoint. On a clean GET, how many visits in total?

   <details><summary>Answer</summary>

   $4 + 1 = 5$: four filters entered, then the endpoint once.

   </details>


## Check your understanding: worked problems
<!-- bite: 7fec8054-1c07-413c-8a96-128ce88fe109 -->

1. <!-- q: exact id="4c76037a" answer="0" -->
   A keyless DELETE is refused by the reshaped guard, which throws into the catch. How many times does the endpoint run?

   <details><summary>Answer</summary>

   $0$. The throw unwinds past the endpoint entirely; the catch answers $401$ with visits logger $1$, endpoint $0$ — [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]'s refusal counts in the new shape.

   </details>

2. <!-- q: open id="9f72b087" -->
   The deliberate `oops` bug is thrown during `GET /menu`. State both sides of door three: the client's fields and status, and your terminal's line, and the one string that joins them.

   <details><summary>Answer</summary>

   Client: $500$ problem, $6$ fields (`internal-error`, generic detail, request id), $0$ occurrences of `oops`. Terminal: the `std::cerr` line with method, path and the full `oops` message. The request id string is byte-identical in both — that equality is the join support uses.

   </details>

3. <!-- q: exact id="2c561042" answer="8" -->
   The chain holds $4$ filters after this lesson and the templates carry $1 + 1 + 2 + 1 + 3$ operations. What is the pin?

   <details><summary>Answer</summary>

   $1 + 1 + 2 + 1 + 3 = 8$ operations. Filters declare $0$ pairs — $8 + 0 = 8$, however many wrap them.

   </details>

4. <!-- q: mcq id="fe52975b" -->
   A handler still contains [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s `catch (const shared::AppError ...)` answering with an empty id. Step 3's grep for that catch prints $1$. What is wrong?

   - [ ] Nothing: belt and braces, both catches may coexist
   - [x] That handler answers in the interim dialect (empty id, old content type) while its neighbours wear the finished shape
   - [ ] The grep pattern is case-sensitive

   <details><summary>Answer</summary>

   The leftover catch shadows the filter's door for that handler only — two shapes for one problem kind. The greps to $0$ are the deletion's proof.

   </details>

## Practice — independent task
<!-- bite: 27456708-cc0d-4330-9ca7-0352833460f7 -->

1. Run step 4's full curl set plus the deliberate bug, predicting door, status, visits and log lines for each before running. Record the actual `requestId` from one success, one problem and the bug line, and confirm all three are non-empty and distinct.
2. Delete the `ErrorCatchFilter` registration (leave the class), rebuild, and record what your package does with the thrown guard refusal and the thrown `notFound` — then restore the registration. This is the live-shape risk of step 2, measured on your machine first.

**Done when** all five doors answer as predicted, the bug's two sides share string-equal ids, the registration-deletion experiment is recorded in your notes with the line restored, and the pin re-derives to $8$ with visits at $5$ on the clean pass.

## Your project so far
<!-- bite: bb8de745-6c3b-4803-a821-28ef54bb2e70 -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds the app (with MenuSchemas.cpp) and the test target
├── DECISION-cpp.md             ← lesson 003's decision paragraph, unchanged
└── src/
    ├── main.cpp                ← root: holder, then RequestId, Logger, ErrorCatch,
    │                             StaffGuard filters, handlers, listener, run()
    ├── filters/
    │   └── RequestFilters.h    ← RequestIdFilter, LoggerFilter, ErrorCatchFilter,
    │                             StaffGuardFilter (throws its kind now)
    ├── shared/
    │   ├── Responses.h         ← dishJson, dishListJson, dataJson, dishListDataJson,
    │   │                         problemResponse (problem+json, titled), statusFor
    │   ├── Errors.h            ← ErrorKind (6), AppError, ValidationError, factories
    │   ├── AppServices.h       ← the holder: 1 store, 1 service, install-once
    │   └── Validation.h        ← Issue, Parsed<T>
    └── menu/
        ├── Dish.h              ← Dish, NewDish, DishChanges (plain shapes)
        ├── MenuStore.h         ← IMenuStore plus MenuStore behind it
        ├── MenuStore.cpp
        ├── MenuService.h       ← the rules; throws AppError kinds, no HTTP anywhere
        ├── MenuService.cpp
        ├── MenuSchemas.h       ← the three descriptions of good input
        ├── MenuSchemas.cpp     ← hand parses, unchanged
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← parse, call, answer — throws only; handler catches $0$
tests/
└── MenuServiceTest.cpp         ← fake-store checks, parse checks, throw check
```

Eighteen files, $8$ operations, $4$ filters, $4$ doors — three inside the chain wearing one shape, one outside wearing the framework's. Every success is enveloped, every matched failure is a problem, and every bug is generic outside and complete inside under its id.

## Tradeoffs, limits and extensions
<!-- bite: c8483bca-b8be-4977-9dde-80fe9c689a89 -->

The catch-filter shape was chosen over keeping per-handler catches forever and over inventing a framework error-hook spelling this subject cannot verify: wrapping `fchain()` spends one filter to delete six repeated catches and to give the guard's refusal the same shape as every other failure, at the cost of depending on throw-propagation through the chain — the one behaviour this batch cannot observe without a real package, queued first on LIVE entry 172 with [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s interim catches named as the fallback. The framework door's persistence is the honest residue: a sibling subject folds unmatched paths into its handler because its catch-all route exists; here the unmatched journey never enters the chain, so the $404$ for `/suya` stays the framework's shape until a later lesson's routing work says otherwise — counted as door four rather than wished away. Request ids minted per request spend one generator call each to buy the support join; at this scale that trade is not close.

## Before moving on
<!-- bite: 124e9fb7-528f-4721-8b29-643ac1e2185f -->

Every matched answer now arrives enveloped or as a problem, under its request id, through one catch: **$4$ filters, $5$ visits on the clean pass, $3$ inner doors plus the framework's, pin still $8$.**

But all of this uniformity sits on data that vanishes at every restart. The menu the store seeded, every dish created through the API — gone with the process. The shapes are finished; the storage is next, and it begins where every data arc in this vault begins: a real database, built by numbered migrations.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|012 — JSON and Serialisation]]. The hand-written mapping this whole arc has been paying for, priced in full — and the neighbour libraries weighed against it, out loud.

## Related
<!-- bite: 95eeb38a-f2cb-494f-86e8-1fd5651bf748 -->

- [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1: One Shape, in Business Words]] — the shapes and kinds this handler spends
- [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2 in Express]] — the same three doors where a catch-all route exists
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework

## About this lesson
<!-- bite: 4b80c953-6524-404f-a30d-6183e7cc5e55 -->

- **Not run against real Drogon yet:** the request-id attribute spelling, the catch filter's throw-propagation through `fchain()`, the guard's throw-into-catch, and the finished `application/problem+json` helper are written-not-run in this subject's chosen spelling, modelled in `scripts/diagrams/drogon_batch2.py` (doors $3 + 1 = 4$, clean visits $4 + 1 = 5$, refusal endpoint visits $0$ with $1$ log line, framework door $0$ visits and $0$ log lines, pin $8$, files $18$), asserted there before drawing, not observed framework behaviour. Propagation is the first batch-2 item on LIVE entry 172, with [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s per-handler catches named as the fallback shape. The framework door's persistence is a stated divergence from the Express sibling, whose catch-all route folds unmatched paths into its handler.
- **Level:** Beginner. Part of [[backend/frameworks/drogon/index|Drogon]]: request IDs, one error handler with three doors, and `{ data }` on every success.
- **Sources:** this stub's topic list (request IDs, one error handler with three doors, `{ data }` on every success), [[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]] and [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|lesson 010]]'s chain and interim catches, and the Express errors-2 lesson read for this batch — with Drogon divergences pinned in the open: the catch filter wrapping `fchain()` instead of an error-middleware slot, and the framework's unmatched-path $404$ retained as a fourth door outside the handler.
