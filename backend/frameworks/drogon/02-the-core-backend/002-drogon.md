---
id: d0547435-6665-41a5-9e28-fe25709706ea
---

# Drogon and the C++ Landscape

**Drogon is a complete web framework for C++: it brings the runtime C++ does not have — an async event loop underneath, nearly always with asio doing the waiting — and puts routing, data access, live connections and coroutines in that one runtime.**

## Before you start
<!-- bite: 6dc9c1f4-0985-4b41-9e0e-0e23cbb84dd0 -->

You should already have:

1. [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|Lesson 001]]'s project running: the minimal program built, started, asked a question with curl, and stopped — with your compiler, CMake and Drogon package records in your notes.
2. Enough [[languages/05-cpp/index|the C++ course]] to read a lambda, a `std::function` and a class declaration without getting lost.

After this lesson you will be able to:

1. Place Drogon among the other C++ web options, and say when each other one wins.
2. Write the first Mama Put route, `GET /`, and answer it with a response you build yourself.
3. Read a callback-style handler and its coroutine twin, and say what each one costs when calls chain.
4. Explain why a lambda that captures by reference can read a dead local, and fix it by moving ownership instead.

## What Drogon is
<!-- bite: ad0ac679-6f9d-42d4-ae4b-aea0e7b1beff -->

A handler in Drogon does not return a response. It receives the request and a callback, and it calls that callback when it has a response, possibly much later, from a different thread. That one inversion is the shape every later lesson in this subject is written in, so it gets met here, on the smallest route that exists.

The landscape comes first, because "use Drogon" is only a good answer after you can say what the other answers were. The callback style and the coroutine style get compared on the same small job, and the lifetime trap that sits between them gets named while the code is still too small to hide it in.

## Think of it like this
<!-- bite: 32840c18-c60d-459a-a214-cdc6aba6240b -->

Think of the difference between handing a hotel concierge one message at a time and leaving him a list. With messages, each errand waits for the last: you ask, he goes, he returns, you ask the next thing. With the list, you hand over all three errands at once — "book the car, order the food, wake me at six" — and one note covers you if any of them fails.

**Where the analogy stops working.** In the hotel the concierge remembers your errands in his own head. In Drogon the callback style remembers them in lambdas you wrote, and a lambda that only *refers* to your local notes reads whatever is in that memory slot later — by then the handler that wrote the note has returned, and the slot is someone else's. The coroutine style fixes this the honest way: the notes live in the coroutine's own frame, which stays alive until the list finishes.

## Where we stopped
<!-- bite: 79fc239b-90f0-4d1c-8546-b5afa06138b5 -->

Remember [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]? The program listened on port 8080, declared no route, and answered every address with the framework's own response. One route changes that completely:

1. `GET /` answers "Mama Put is open!" with status 200 — the first words our code ever sends.
2. Every other address still earns the framework's answer, which is how the next lesson's routes will know they are new.

Along the way: where Drogon sits among Crow, oat++, Pistache, Boost.Beast and cpp-httplib, and why this subject builds on Drogon rather than any of them.

## Seeing the landscape
<!-- bite: b0da2d41-2630-4fd1-ab4d-81bfbae18bef -->

The six C++ options, as one picture: one complete framework, four smaller answers, and one set of primitives that is not a framework at all.

![Drogon\'s landscape: Drogon the most complete with routing, ORM, WebSockets and coroutines, Crow header-only for embedding, oat++ documentation first, Pistache for Linux REST, Boost.Beast as HTTP and WebSocket primitives on asio rather than a framework, and cpp-httplib single-header and blocking](../../../images/drogon1-landscape.svg)

## Terms used in this lesson
<!-- bite: 27911bfe-02f2-416e-bf6d-113c8675e99a -->

1. **Event loop**: The one thread (per core, here) that waits for work, always ready with the next request. A handler that blocks the loop blocks every request behind it, which is why handlers hand work off and answer later through a callback instead of waiting in place.
2. **Callback**: A function handed to the code that will do async work, to be called when that work finishes. The handler's response is delivered by calling the callback it was given; nothing is returned.
3. **Handler**: The function a matched route runs. In this lesson a handler is a lambda given to `registerHandler`; from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] the menu's handlers are controller methods instead, with the same receive-request-and-callback shape.
4. **Coroutine**: A function that can pause at `co_await`, hand control back, and resume later with its locals intact. `co_await` turns a chain of callbacks into straight-line code under one `try` block.
5. **Capture**: The list in brackets at the front of a lambda, naming which surrounding locals the lambda carries with it. `[x]` copies `x` in; `[&x]` only refers to the original `x`, wherever it lives — and dies — afterwards.
6. **ORM**: This is short for **object-relational mapping**: the part of a framework that turns rows in a database into values your code can hold, and back. Drogon's ORM arrives in the data lessons; here it is only named so the landscape table reads honestly.

## The landscape
<!-- bite: 77d699d0-8e4c-4cce-aac6-f79758521247 -->

The six options side by side. One is not a framework at all:

| Option | Character | Use it when |
|---|---|---|
| **Drogon** | the most complete: HTTP/1.1 and 2, WebSockets, ORM, templates, **coroutines** | a real C++ web application — the usual first choice |
| **Crow** | header-only, Flask-like routing | embedding something small in a program that already exists |
| **oat++** | zero-dependency, documentation-first | API documentation generation matters more than completeness |
| **Pistache** | modern C++ REST, Linux-focused | a Linux REST service and nothing more |
| **Boost.Beast** | **not a framework**: HTTP and WebSocket primitives on asio | you want control, or you are building the framework yourself |
| **cpp-httplib** | single header, blocking | a test server or a small tool, genuinely tiny |

Drogon is the default recommendation for anything substantial, and the reason is completeness rather than any single benchmark: it is the only row that brings routing, an ORM, sessions, templates and coroutine support together. This subject builds Mama Put on Drogon, and [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|lesson 003]] argues the prior question — whether the service should be C++ at all — before the route table grows.

## Step 1: the first route, written all at once
<!-- bite: bb5e5e97-bcfa-4760-8ea3-18f02245c842 -->

Replace `src/main.cpp` with the program below. It keeps [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s listener lines and adds one handler before them: `registerHandler` attaches a lambda to `GET /`, and the lambda builds a response, sets its status and body, and hands it to the callback it was given. Registration order is the whole program's order — register first, then listen, then run.

```cpp
// src/main.cpp
#include <drogon/drogon.h>
#include <functional>

int main()
{
    drogon::app().registerHandler(
        "/",
        [](const drogon::HttpRequestPtr &req,
           std::function<void(const drogon::HttpResponsePtr &)> &&callback) {
            auto resp = drogon::HttpResponse::newHttpResponse();
            resp->setStatusCode(drogon::k200OK);
            resp->setBody("Mama Put is open!");
            callback(resp);
        });

    drogon::app()
        .addListener("0.0.0.0", 8080)
        .setThreadNum(0)  // 0 = one event loop per CPU core
        .run();
    return 0;
}
```

Predict the run before you make it: `GET /` matches the one registered handler, the lambda runs, status 200 with our body comes back. `GET /suya` matches nothing, no lambda runs, and the framework answers on its own. Two journeys, and only one of them contains our code — keep that distinction, because [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]'s whole table is built from it.

```bash
cmake --build build
./build/mama-put-api
# in a second terminal:
curl -i http://localhost:8080/
curl -i http://localhost:8080/suya
```

**Done when** `GET /` answers 200 with "Mama Put is open!" and `GET /suya` answers the framework's own response with no handler of ours run — and you can say, before running, which journey each address takes.

## Step 2: the same job, callback style (reading fragment)
<!-- bite: 516252ce-43dd-4fa0-9b80-a067e915d02e -->

No database exists in this project yet — that arc starts at [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|lesson 013]] — so the next two fragments are reading code, not steps: one job written both ways, so the shape difference is visible before the data lessons make you live in it. The job is "look one user up by id and answer with their email, or 404, or 500 if the lookup fails." Callback style first. Read it as a list of errands, each nested inside the previous one's success path:

```cpp
// Fragment: not wired into the project. The database call's exact spelling is
// checked against a real Drogon build in the data lessons (its first live risk).
void getUser(const drogon::HttpRequestPtr &req,
             std::function<void(const drogon::HttpResponsePtr &)> &&callback,
             int64_t id)
{
    auto client = drogon::app().getDbClient();
    client->execSqlAsync(
        "SELECT id, email FROM users WHERE id = $1",
        [callback = std::move(callback)](const drogon::orm::Result &r) {
            if (r.empty()) {
                auto resp = drogon::HttpResponse::newHttpResponse();
                resp->setStatusCode(drogon::k404NotFound);
                callback(resp);
                return;
            }
            drogon::orm::Result row = r;
            callback(drogon::HttpResponse::newHttpJsonResponse(
                jsonWith(row[0]["id"].as<int64_t>(), row[0]["email"].as<std::string>())));
        },
        [callback](const drogon::orm::DrogonDbException &e) {
            auto resp = drogon::HttpResponse::newHttpResponse();
            resp->setStatusCode(drogon::k500InternalServerError);
            callback(resp);
        },
        id);
}
```

Count what the nesting already cost on the first call: one success lambda, one error lambda, and the success path living *inside* the first. Chain a second and third database call after this one and each adds another level with its own error lambda — that growth is the whole complaint about callback style in C++, and worked example 1 counts it.

## Step 3: the same job, coroutine style (reading fragment)
<!-- bite: 7b61fe2e-f33f-43c7-b6bf-6376d25b4cd0 -->

The coroutine twin of the same fragment. Three calls would be three straight lines under the one `try` block; the error path is written once; and the request arrives **by value** (`HttpRequestPtr req`, not a reference), because a reference parameter to a coroutine can outlive the caller's argument — the by-value rule is the lifetime lesson of step 4, applied early:

```cpp
// Fragment: not wired into the project, for the same reason as step 2.
drogon::Task<> getUser(drogon::HttpRequestPtr req,
                       std::function<void(const drogon::HttpResponsePtr &)> callback,
                       int64_t id)
{
    auto client = drogon::app().getDbClient();
    try {
        auto result = co_await client->execSqlCoro(
            "SELECT id, email FROM users WHERE id = $1", id);

        if (result.empty()) {
            auto resp = drogon::HttpResponse::newHttpResponse();
            resp->setStatusCode(drogon::k404NotFound);
            callback(resp);
            co_return;
        }
        callback(drogon::HttpResponse::newHttpJsonResponse(
            jsonWith(result[0]["id"].as<int64_t>(), result[0]["email"].as<std::string>())));
    } catch (const drogon::orm::DrogonDbException &e) {
        auto resp = drogon::HttpResponse::newHttpResponse();
        resp->setStatusCode(drogon::k500InternalServerError);
        callback(resp);
    }
}
```

The standing advice: **if you are writing Drogon today, use the coroutine API.** The catch: C++ standardised the coroutine *mechanism* (`co_await`, `co_return`) without a shared awaitable type, so `drogon::Task`, asio's awaitable and cppcoro's task do not interoperate. The coroutine handlers from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] on stay inside Drogon's own `Task`, and that boundary is never crossed silently in this subject.

## Step 4: the lifetime trap, and its fix (reading fragment)
<!-- bite: e128c8ac-0038-4d98-8a6b-8dc9ddadbdaf -->

Here is the place C++ bites hardest in callback code. Do not type this version — read it, predict, then look at the fix. A handler submits async work and returns at once; a lambda that captured the locals *by reference* runs later, after the handler's frame is gone:

```cpp
// Fragment: DELIBERATELY WRONG -- do not run. Both captures dangle.
void handler(const drogon::HttpRequestPtr &req,
             std::function<void(const drogon::HttpResponsePtr &)> &&callback)
{
    std::string userId = req->getParameter("id");        // a local
    db->execSqlAsync(sql,
        [&userId, &callback](const drogon::orm::Result &r) mutable {
            callback(makeResponse(userId));             // both are DEAD by now
        },
        errorCb);
}                                                         // the handler returns here
```

The fix is to move ownership into the lambda: capture the string *by value* and move the callback in, so the lambda carries its own copies and stays valid however long the work takes:

```cpp
// Fragment: the fix -- ownership moved into the lambda.
db->execSqlAsync(sql,
    [userId, callback = std::move(callback)](const drogon::orm::Result &r) mutable {
        callback(makeResponse(userId));
    },
    errorCb);
```

One more shape of the same trap, for member functions on heap objects: keep the object alive across the await by holding a `shared_from_this` copy inside the lambda. The coroutine style mostly removes the trap — locals live in the heap-allocated coroutine frame across suspension — which is the second reason (after readability) this subject's handlers are coroutines from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] on. The one residue: a reference *parameter* can still dangle, hence `HttpRequestPtr req` by value in step 3.

**Done when** you can point at the `[&userId, &callback]` line and say which two locals dangle, and at the fix and say which two things now own their own copies.

## Seeing callback and coroutine side by side
<!-- bite: 2bb230f7-345c-4d34-8b41-a0963001703a -->

The two fragment shapes as one picture, with the lifetime trap between them — because in practice the trap is where a reader who only learned the syntax gets hurt.

![The same chained lookup load in callback style with 3 nesting levels and 3 error callbacks, against the coroutine style with 3 straight lines under 1 try block, and the lifetime trap between them where a lambda capturing by reference reads a dead local](../../../images/drogon1-callback-coroutine.svg)

## Worked example 1: counting the nesting
<!-- bite: ce4a2947-d0a2-4ff1-82f8-f04c88299e4c -->

The fragments chain three database calls. Count each style the way step 2 grew:

| Chained calls | Callback nesting levels | Callback error sites | Coroutine lines | Coroutine catches |
|---|---|---|---|---|
| $1$ | $1$ | $1$ | $1$ | $1$ |
| $2$ | $2$ | $2$ | $2$ | $1$ |
| $3$ | $3$ | $3$ | $3$ | $1$ |

One operation per line for the last row: levels grow $2 + 1 = 3$ while catches stay at $1 + 0 = 1$. The difference at three calls is $3 - 1 = 2$ fewer error-handling sites in coroutine style — and the gap widens by one with every call added. Readability is the usual sales pitch; the counted version is that error handling stops being copy-pasted per level.

## Worked example 2: tracing the dangling capture
<!-- bite: 20a5ad2d-c900-4b1d-a819-c549bd20099c -->

Predict each line of the wrong fragment before reading the trace. The handler runs top to bottom; the database answers later.

| Moment | `userId` the string | `callback` the function | Alive? |
|---|---|---|---|
| Handler starts | built from the request | received as a parameter | both alive |
| Work submitted | captured by `[&userId, ...]` — a *reference* kept | captured by `[..., &callback]` — a *reference* kept | both alive |
| Handler returns | frame destroyed | frame destroyed | **both dead** |
| Database answers, lambda runs | reads freed memory | invokes a freed function object | undefined behaviour |

Two captured locals, two dangling references, zero compiler warnings — the compiler cannot see that the lambda outlives the frame. That silence is the trap: the code compiles, runs in a quiet test, and breaks under load when the freed slot holds something else.

## Worked example 3: choosing from the landscape
<!-- bite: 8c960ae7-7c26-47ff-a213-1ffe281da843 -->

Four small jobs, one row each from the landscape table. For each: which option, and why?

| Job | Choice | Why, from the table |
|---|---|---|
| The Mama Put API, a real application | Drogon | the only complete row: routing, ORM, WebSockets, coroutines together |
| A tiny status page embedded in an existing C++ tool | Crow or cpp-httplib | header-only embedding is their whole character |
| A tool that must speak HTTP exactly its own way | Boost.Beast | primitives, not a framework — you build the layer you need |
| A throwaway test server for one afternoon | cpp-httplib | single header, blocking, genuinely tiny |

Count the verdicts: Drogon $1$, embedding options $2$, primitives $1$, tiny tool $1$ — joined as $1 + 2 + 1 + 1 = 5$ verdicts over $4$ jobs, because the embedded status page names two acceptable rows. The table is a menu, not a ranking: each row wins the job its character fits.

## The C++ in this lesson
<!-- bite: 7555f14e-67c1-454a-8dc2-796f2836d803 -->

1. **`std::function<void(const HttpResponsePtr &)>`**: The callback's type, spelled out. `std::function` holds any callable with that signature — a lambda, a bound method, a free function — which is what lets the framework store and later invoke your handler without knowing its concrete type.
2. **`HttpRequestPtr` / `HttpResponsePtr`**: Shared-ownership handles (`std::shared_ptr` to the request and response objects). Passing the pointer by value in a coroutine signature copies the handle, not the request — and the copy is what keeps the request alive across suspension.
3. **`[callback = std::move(callback)]`**: An init-capture. The bracketed name is a new variable inside the lambda, move-initialised from the outer callback, so the lambda owns the only reference that matters after the handler returns.
4. **`mutable` on a lambda**: Lets the lambda modify its own captured copies. Needed the moment a captured-by-value callback is invoked in a `const`-default lambda — call it the lambda's own local permission slip.
5. **`co_await` / `co_return`**: The coroutine keywords. `co_await` pauses the function until the awaited work completes; `co_return` ends it. A function containing either is a coroutine, and its locals live in a frame allocated for exactly that pausing.
6. **`registerHandler`**: Drogon's simple-handler registration — a path and a callable. [[backend/frameworks/drogon/02-the-core-backend/004-routing|Lesson 004]] meets the controller form (`HttpController` methods declared by macro list); both forms end at the same place: a matched request runs your function with a callback to answer through.

## Common pitfalls and traps
<!-- bite: a6e00094-084e-4d84-9e1a-098b6726d803 -->

1. **Returning a response instead of calling the callback.** `return resp;` compiles the handler fine and answers nobody — the framework is waiting on the callback, not on a return value. In callback style the answer *is* the callback invocation.
2. **Capturing by reference into an async lambda.** Step 4's trap. The compiler will not warn; the failure shows up under load. Capture by value or move, every time a lambda leaves the frame.
3. **Taking the request by reference in a coroutine handler.** The caller's argument can die across suspension. By value (`HttpRequestPtr req`) is the rule from [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] on.
4. **Blocking the event loop to "just wait" for a result.** A blocking wait inside a handler stalls every request that loop serves. Async work is handed off and answered through the callback — that is the loop's whole design.
5. **Reaching for a benchmark ranking to pick a framework.** The index's own framing is completeness for a real application, not a topped chart. Pick by the job the landscape table describes; [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|lesson 003]] does the honest version of this argument for the language itself.
6. **Mixing awaitable types across libraries.** `drogon::Task`, asio awaitables and cppcoro tasks do not interoperate. Stay inside one vocabulary per function, or the compile error is the least of it.

## Check your understanding
<!-- bite: a4f55705-e135-4b92-86a0-fa426069f519 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e567f524" -->
   A client asks for `GET /suya` on the app after step 1. What happens?

   - [x] No handler matches, no lambda of ours runs, and the framework answers on its own
   - [ ] Our `/` lambda runs anyway and answers "Mama Put is open!" for every path
   - [ ] The program refuses to start because `/suya` was never declared

   <details><summary>Answer</summary>

   The first. Registration is by path: `/` claimed one address, `/suya` claimed none, so the journey contains no code of ours.

   </details>

2. <!-- q: exact id="266c6ccd" answer="3" -->
   Three database calls chain in callback style, one nesting level and one error callback per call. How many error-callback sites does the third call leave you writing?

   <details><summary>Answer</summary>

   $3$: one per level, where the coroutine twin keeps $1$ catch for all three.

   </details>

3. <!-- q: gap id="bf391626" answers="callback" -->
   A Drogon handler does not return its response. It delivers it by invoking the ___ it was given.

   <details><summary>Answer</summary>

   The callback. Returning a response into the void is pitfall 1; the callback invocation is the answer.

   </details>

4. <!-- q: mcq id="13523438" -->
   Which row of the landscape is *not* a framework?

   - [ ] Drogon
   - [ ] Crow
   - [x] Boost.Beast — HTTP and WebSocket primitives on asio

   <details><summary>Answer</summary>

   Boost.Beast. It is the layer you build a framework *on*, which is exactly why the table calls it out.

   </details>

5. <!-- q: open id="5f91fe52" -->
   A handler captures `[&userId, &callback]` into an async lambda and the demo works all week. Why is it still broken? Answer in two sentences naming the moment it breaks.

   <details><summary>Answer</summary>

   Both captures are references to stack locals in the handler's frame. The handler returns as soon as the work is submitted, freeing both, so when the lambda later runs it reads freed memory — the demo passing only means the freed slot still held the old bytes that day.

   </details>

6. <!-- q: exact id="16925621" answer="200" -->
   `GET /` after step 1 answers with which status code, set explicitly by our lambda?

   <details><summary>Answer</summary>

   $200$ OK — `resp->setStatusCode(drogon::k200OK)` in the handler, with our body.

   </details>

## Check your understanding: worked problems
<!-- bite: 6245e557-bd84-406f-a2ea-5bb77e3fbb3c -->

1. <!-- q: exact id="f894ef56" answer="4" -->
   Four database calls chain in callback style (one nesting level and one error callback per call) and in coroutine style (one line per call, one catch total). How many error-handling sites does the callback version have?

   <details><summary>Answer</summary>

   $4$ sites, one per level — against $1$ catch in the coroutine version. The levels grow $1 + 1 + 1 + 1 = 4$ while the catch stays at $1$.

   </details>

2. <!-- q: open id="7cbc8948" -->
   A coroutine handler is declared with `const drogon::HttpRequestPtr &req`. The work suspends twice with `co_await`. Name the risk, and the one-word fix.

   <details><summary>Answer</summary>

   The reference can outlive the caller's argument across suspension, leaving the coroutine reading a dead request. The fix is by value: `HttpRequestPtr req` — copying the shared handle, not the request.

   </details>

3. <!-- q: exact id="baddb45e" answer="2" -->
   A lambda captures `[&userId, &callback]` (both by reference) and in the fixed version `[userId, callback = std::move(callback)]` (both owned). How many dangling references does the fixed version leave?

   <details><summary>Answer</summary>

   $2 - 2 = 0$. The fixed captures own their copies, so nothing refers back to the returning frame.

   </details>

4. <!-- q: mcq id="4d7d0178" -->
   You must embed a tiny health page inside an existing C++ program that will outlive it. From the landscape table, the first candidates are:

   - [x] Crow or cpp-httplib — header-only, built for embedding
   - [ ] Boost.Beast alone, because primitives are always simplest
   - [ ] Drogon with its ORM, because completeness is free

   <details><summary>Answer</summary>

   The first. Embedding small is Crow's and cpp-httplib's stated character; Beast is for building your own layer, and Drogon's ORM is weight this job never asked for.

   </details>

## Practice — independent task
<!-- bite: d9c43c2c-3b7b-40db-9e3d-a0a697350284 -->

In a second terminal, predict then check three journeys against the running step 1 app: `GET /`, `GET /health` (no Practice was set for it — predict carefully), and `POST /`. Then stop the app, and change exactly one thing in the lambda: the status line. Set the body to `"Mama Put (chapter 2)"` and rebuild.

Edge case to predict first: does `POST /` reach our lambda? Write your prediction down before curling.

**Done when** you have recorded all three journeys with the statuses your run showed, your prediction for `POST /` checked against the run, and the rebuilt app answering the new body on `GET /` — with the `POST /` verdict stated in one sentence (matched or not, and why).

## Your project so far
<!-- bite: 845e99be-ec92-4550-883d-ee9e40ce55a1 -->

```text
mama-put-api/
├── CMakeLists.txt     ← unchanged from lesson 001: finds Drogon, builds src/main.cpp
└── src/
    └── main.cpp       ← one registered handler for GET /, answering 200 with our text
```

The two reading fragments (callback and coroutine lookups) live in this lesson only. [[backend/frameworks/drogon/02-the-core-backend/004-routing|Lesson 004]] wires the menu handlers for real, in coroutine form.

## Tradeoffs, limits and extensions
<!-- bite: 5378da74-926f-49f2-b18e-87dd9881acf0 -->

The simple-handler registration used here is the smallest honest shape, at the cost of a program that grows by loose lambdas in `main` — [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]] replaces it with a controller for anything beyond the root, because a menu of six routes written as six lambdas in `main` is a structure problem wearing a disguise. The coroutine fragments are reading code at this stage: their database spellings are this subject's chosen shape from the earlier reference note, and the first compile against a real Drogon build is queued live (see About). The landscape table itself is the index's own framing, completeness over rankings; [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|lesson 003]] now argues whether C++ should host the service at all.

## Before moving on
<!-- bite: c9d15644-08e7-462e-a214-edf5e018b35f -->

You can place Drogon among its neighbours, write and answer the first route, and read both async styles without being fooled by the capture trap: **callback answers through the callback it was given; coroutine answers in straight lines with locals kept alive by its frame; and ownership moves by value or move whenever a lambda leaves the frame.**

**Next:** [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|003 — When to Choose C++]]. One route runs in C++. Now the honest question underneath the whole subject: the performance is real, the build cost is real, and neither one, alone, is a reason.

## Related
<!-- bite: 99e2d07b-64ee-4eb9-b9ed-65e11f1e336c -->

- [[backend/frameworks/drogon/index|Drogon]] — the subject index, with the full options table
- [[backend/frameworks/boost-beast/02-the-core-backend/003-async-models-and-asio|Async Models and asio]] — the layer underneath all of these
- [[languages/05-cpp/14-concurrency|C++: Concurrency]] — coroutines in context
- [[backend/frameworks/crow/02-the-core-backend/002-crow|Crow]] · [[backend/frameworks/boost-beast/02-the-core-backend/002-boost-beast|Boost.Beast]] — the lighter options

## About this lesson
<!-- bite: 298beeb2-534f-4c57-a0ea-f2f0e592a2c1 -->

- **Not run against real Drogon yet:** step 1's program and the two reading fragments use spellings carried from this subject's earlier reference note (`registerHandler`, `getDbClient`, `execSqlAsync`/`execSqlCoro`, the status constants, the `jsonWith` placeholder for building a JSON body). That placeholder is fragment shorthand, to be replaced by the JSON lesson's real body writing when the data lessons wire these fragments for real. The printed step 1 program was compiled in scratch against hand-written fake Drogon headers, and the nesting, lifetime and landscape counts are modelled in `scripts/diagrams/drogon_batch1.py`, asserted before drawing. First real compile is LIVE entry 172.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]: the C++ landscape, the first route, and the callback-versus-coroutine shape every handler inherits.
- **Sources:** the subject index (the options table, the coroutine framing, the async-runtime note), this subject's earlier reference note on Drogon (the listener program, the controller macro shape, both lookup fragments, the lifetime trap and its fix), and [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s project state.
