---
id: 8fdef9fe-8b02-48cd-831e-0e3ff0ddf460
---

# Middleware

**Middleware is code composed in a chain around the endpoints: each station may inspect the request, pass it to the next station, answer it itself, or watch the response come back.**

## Before you start
<!-- bite: 1c67d375-bc89-4df6-80bb-bb1cb8450b3b -->

You should have the grouped menu routes from [[backend/frameworks/aspnet-core/02-the-core-backend/004-minimal-apis-and-mvc|004 — Minimal APIs and MVC]]: eight operations on the main track (eleven with the orders practice), handlers named, pin derived at $8$.

After this lesson you will be able to:

1. Explain the middleware chain, what calling the next station does, and what happens when a station does not call it.
2. Write a logging middleware, a write-guarding middleware and an outermost error handler, in the right order.
3. Predict a request's full in-and-out journey — including a refusal that never reaches an endpoint.
4. Say why middleware adds no operations, and re-derive the pin to prove it: still $8$ ($11$ with orders).

## What middleware is
<!-- bite: 51e17674-344f-48d6-a09f-39003eff9e4e -->

Routing's handlers kept repeating the same surrounding work: find the dish or answer 404, and soon log the request, refuse the writes, shape the failure. Copying that into every handler is how a clean app rots. So how does work run *around* many endpoints without being copied into each? The request walks down the chain in composition order, the claimed endpoint runs at the centre, and the response unwinds back up through the same stations in reverse. Logging every request, guarding the writes, and catching every failure in one shape are middleware jobs — the same job done once, around all routes, instead of copied into each handler.

ASP.NET Core composes the chain with `app.Use(...)` lines between `Build()` and the endpoint declarations, in the order [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]] taught: registration closes, composition opens, and among the composing lines the `Use` lines' order *is* the chain's order. This lesson builds three stations: a logger, a staff guard for the writes, and an error handler wrapped outermost. The Express sibling builds the same three jobs as functions in one `next()` chain; the Spring Boot sibling splits them across a filter, an interceptor and an advice class. Here there is one home — the `Use` chain — and its order is behaviour you can read.

## Think of it like this
<!-- bite: 83df09c9-369c-456b-9b78-924cc96b90c6 -->

Think of the stations at an airport. Check-in stamps your ticket and sends you on; security may wave you through or pull you aside; the gate finally boards you. On the way back through arrivals, the same desks see you again in reverse. A desk that pulls you aside does not send you to the gate at all — the journey simply ends there, correctly.

**Where the analogy stops working.** One of our desks also catches falling luggage: the error handler sits outermost precisely so that a collapse at any inner station unwinds into its hands, once, instead of scattering. And unlike the airport, the desks here are your own lambdas — their order is written by you, in lines whose sequence a swap experiment below will show changing what the app observably does.

## Where we stopped
<!-- bite: dce12d47-6cae-47a8-9361-d281d0e3116e -->

Routing and the style decision left all the surrounding work inside handlers: three hand-written dish-404 bodies, no log of who asked what, and writes anyone on the network could perform. This lesson does not touch a single endpoint declaration. It inserts three stations in front of all of them, and the menu answers exactly as before — except now every journey is observed, the writes are guarded, and failures have one catcher.

## Terms used in this lesson
<!-- bite: 84652143-ab2c-4916-94ab-e956fd148d4c -->

1. **Middleware**: A station in the chain. In code it is a delegate handed the request context and a `next` function: do work, call `next` to continue inward, optionally do work again on the way back out.
2. **Next**: The rest of the chain, packaged as one callable. `await next(context)` is the entire act of passing the request on — and the moment the endpoint runs is hidden inside that one call.
3. **Short-circuit**: Answering without calling `next`. The endpoint never runs. Deliberate, it is how guards and caches refuse early; accidental, it is a silent hole where journeys vanish.
4. **Context**: The per-request bundle a station receives — the request's method, path and headers on the way in, its status and body on the way out. One context per request, carried through every station.
5. **Outermost**: First in composition order, hence last to finish unwinding. The error handler belongs here: everything it wraps, it catches.
6. **Staff key**: This lesson's stand-in guard token, the header `X-Staff-Key` with the sibling subjects' value `jollof123`. It is a teaching placeholder for "kitchen staff only", replaced by real authentication in the who-can-do-what arc — never mistaken for security, here or there.

## Step 1: a logger that sees the way in and the way out
<!-- bite: 9696dbc4-ab72-46c7-901c-9655e9cd8387 -->

Insert the first `Use` line after `Build()` and before the endpoint declarations (before the root `MapGet` lines, in this batch's programs):

```csharp
app.Use(async (context, next) =>
{
    var sw = Stopwatch.StartNew();
    await next(context);
    Console.WriteLine($"{context.Request.Path} took {sw.ElapsedMilliseconds}ms");
});
```

Read the station's shape before its content: work before `next` happens on the way in; `await next(context)` runs everything inside — the remaining stations and finally the endpoint; work after it happens on the way back out, when the status is known. The stopwatch's elapsed reading is a duration your run measures, so its number will differ on every machine and every request: this lesson promises the line's *format* and its *once-per-request* behaviour, never a millisecond value. Predicting the log for `GET /menu/2` and for `GET /nope` is worked example territory below.

**Done when** every curl, matched or not, produces exactly one log line naming its path — including the unclaimed paths, which no endpoint ever sees but this station does.

## Step 2: a guard that answers the writes itself
<!-- bite: 565cd0d6-59ff-4336-a2c7-a3c4fd80815a -->

Add the second station, inside the logger:

```csharp
app.Use(async (context, next) =>
{
    var path = context.Request.Path.Value ?? "";
    var isWrite = context.Request.Method != "GET"
        && (path.StartsWith("/menu") || path.StartsWith("/orders"));
    var key = context.Request.Headers["X-Staff-Key"];
    if (isWrite && key != "jollof123")
    {
        context.Response.StatusCode = 401;
        await context.Response.WriteAsJsonAsync(new { error = "Kitchen staff only" });
        return;   // short-circuit: next is never called, no endpoint runs
    }
    await next(context);
});
```

Customers keep reading: the five main-track GETs (six with an orders `GET`) pass unguarded. The three main-track writes — `POST /menu`, `PATCH /menu/{dishId:int}`, `DELETE /menu/{dishId:int}` — must carry the header, and a practice-complete project's two orders writes join them: $3$ guarded writes on the main track, $5$ with orders, classified again in worked example 3. Booking the guard by method-and-path prefix is this batch's honest limitation, stated now: the station runs before routing has chosen an endpoint, so it can only read the raw method and path. The who-can-do-what arc replaces this stand-in with real authentication and per-endpoint policy, where the endpoint is known; today's guard teaches the chain, not the final security shape.

**Done when** `DELETE /menu/1` without the header answers 401 and dish 1 still exists, the same call with `-H "X-Staff-Key: jollof123"` answers 204, and `GET /menu` works with no header at all.

## Step 3: the outermost error handler
<!-- bite: 1e1a20bd-3156-45a9-8d95-c3d1917dab62 -->

Insert the third station *above* the logger — first in composition, outermost in the chain:

```csharp
app.Use(async (context, next) =>
{
    try
    {
        await next(context);
    }
    catch (Exception)
    {
        if (!context.Response.HasStarted)
        {
            context.Response.StatusCode = 500;
            await context.Response.WriteAsJsonAsync(new { error = "Something went wrong" });
        }
        else
        {
            throw;
        }
    }
});
```

The station's whole job is the catch. Everything inside it — logger, guard, endpoints — runs under its `try`; a handler that throws unwinds into this one place, which answers $500$ in the app's one temporary error shape, provided no answer has started streaming yet. If a response *has* started, the honest move is to rethrow: half an answer cannot be unstuck and rewritten as a $500$. There is no throwing endpoint in the project today, so this station's journey is traced on paper in worked example 4 and queued for a first live throw on LIVE 167 — the lesson models it, and says so, rather than inventing a route to break.

The final composition order, top to bottom, is the chain you will read in every later lesson: error handler, logger, guard, then the endpoint declarations.

**Done when** the three `Use` lines sit in that order between `Build()` and the first `MapGet`, and a normal menu curl still answers exactly as it did in routing.

## Seeing the chain
<!-- bite: 9759701b-cbaa-49f0-b73f-a32eed7dec71 -->

One ordinary request's full walk: three stations down, the endpoint once, three stations back up — seven visits, one log line.

![The middleware chain walked in and back out: a GET /menu/2 request enters the error handler, the logger and the staff guard, runs the endpoint once, and unwinds guard, logger, error handler — seven visits in all, with the logger writing one line on the way out](../../../images/aspnet1-middleware-chain.svg)

## Worked example 1: a read's seven visits
<!-- bite: 3bb4ffee-9505-42cb-ad6d-700b35657677 -->

Trace `GET /menu/2` (no key needed — a read) station by station:

1. In: error handler — its `try` opens around everything inside.
2. In: logger — stopwatch starts.
3. In: staff guard — method is GET, so the write test fails and it calls `next`.
4. Centre: the one-dish endpoint runs once, answers dish 2, status $200$.
5. Out: staff guard — nothing further to do.
6. Out: logger — writes its one line for this request.
7. Out: error handler — no exception, the `try` simply ends.

Count the visits: $3$ entries $+ 1$ endpoint $+ 3$ exits $= 7$. Count the log lines: $1$. Both counts are the diagram script's model of this lesson's chain, asserted before the picture was drawn — and both are checkable in your own console after the next curl.

## Worked example 2: a refusal's short journey
<!-- bite: d9303f4b-75b2-4976-9a77-93b79ed33170 -->

Trace `DELETE /menu/1` with no key, from the same seed menu:

1. In: error handler — `try` opens.
2. In: logger — stopwatch starts.
3. In: staff guard — method is not GET, path starts with `/menu`, key missing: the write test passes, so the guard answers **401** itself and returns *without* calling `next`.
4. Centre: **skipped**. The endpoint visits $0$ times; dish 1's count is untouched — the menu still holds $3$ dishes.
5. Out: logger — still runs, because it already paid for the way in: one log line, recording a 401 journey.
6. Out: error handler — no exception; a refusal is an answer, not a failure.

The counts that teach: endpoint visits $0$ against worked example 1's $1$; log lines still $1$, because the logger sits *outside* the guard. Move the guard outside the logger and that second count becomes $0$ — a refusal nobody logs. That swap is the practice below, predicted here so your run has something to be right or wrong about. With the key supplied, the same trace passes the guard at step 3 and reaches the endpoint: visits $1$, answer $204$, menu $3 - 1 = 2$ dishes.

## Seeing the guard and the catcher
<!-- bite: 5628ad64-2e50-4aa1-9b9f-b883d957bc07 -->

The refusal, the pass, and the catch — three outcomes of the same three stations, with the pin untouched at the bottom. Middleware composed around operations; it declared none.

![Two guard outcomes and the error catch: a DELETE without the staff key is refused by the guard with 401 and the endpoint never runs, the same DELETE with the key passes the guard and runs the endpoint once, a handler that raises is caught once by the outermost error handler answering 500, and 3 writes are guarded with 5 reads open and 0 operations added so the pin stays 8](../../../images/aspnet1-middleware-guards.svg)

## Worked example 3: who is guarded, counted
<!-- bite: f54b61b1-395b-4e9a-adf5-994e7f0e8caa -->

Classify the pin through the guard. Main track: reads $5$ (unguarded: `/`, `/health`, list, specials, one dish), writes $3$ (`POST /menu`, `PATCH` one dish, `DELETE` one dish) — guarded writes $3$, and $5 + 3 = 8$. A practice-complete project adds `POST /orders` and `PATCH /orders/{orderId:int}/status`: guarded writes $3 + 2 = 5$, reads $6$, total $11$. The guard's condition — method not GET, path under `/menu` or `/orders` — was written to produce exactly those two counts, and re-deriving them after any future route change is how you will know the condition still matches the table.

And the pin itself: middleware lines added in this lesson: $3$. Operations added: $0$. New pin: $8 + 0 = 8$ (or $11 + 0 = 11$ with orders). The Express and Spring siblings pin the same way — their filters and interceptors added no operations either. A station is not an endpoint, and the recipe-minded reader who counts `Use` lines into the pin will be caught by this arithmetic every time.

## Worked example 4: a raising handler, traced on the model
<!-- bite: c5d2536b-71a7-4195-9eff-7fc7edf25a79 -->

No endpoint in the project throws today, so trace this one the way the diagram script models it — labelled a model, queued for a first live throw. Suppose the one-dish handler threw while reading dish 2:

1. In: error handler, logger, guard (a GET, so it passes) — $3$ entries, exactly as worked example 1.
2. Centre: the endpoint starts and **raises** before any answer is written. Response not started: true.
3. Unwind: the exception passes the guard untouched, and through the logger without its after-`next` line running — in the code as written, `await next(context)` never returns, so the `Console.WriteLine` below it is skipped on this journey. (Whether your run's console agrees is a live-check item; the code reading is this lesson's to teach.)
4. Catch: the outermost error handler catches **once**, writes $500$ with the one error shape.

Counts: catches $1$, answers $500$ exactly once, endpoint completions $0$. The lesson this trace teaches is placement: move the error handler one station inward and the logger's own failures would escape it; outermost is not a preference but the arithmetic of what a `try` wraps.

## The C# in this lesson
<!-- bite: 2653df85-2cc1-4163-9eb5-9aca5448c775 -->

1. **An async lambda station**: `(context, next) => { ... }` with `await` inside. The station *is* a function the pipeline calls per request; the chain is built from these functions in composition order.
2. **`await next(context)`**: The pass-on, awaited because everything inside may itself await. Forget the `await` and the station races its own centre.
3. **`Stopwatch.StartNew()`**: Starts a timer at the station's entry; `ElapsedMilliseconds` read on the way out is the logger's number. Timings are measurements of your run, never constants to memorise.
4. **`try` / `catch` / `throw;`**: The bare `throw;` re-raises the caught exception unchanged — the error handler's honesty when a response has already started and cannot be replaced.
5. **`context.Response.StatusCode = 401`**: Answering from a station is setting the response the context carries. The guard's refusal is not an exception; it is an answer, which is why the error handler lets it pass untouched.

## Common pitfalls and traps
<!-- bite: 1fd962aa-7b1d-4b9b-98bb-a424897cbf8c -->

1. **Forgetting `next(context)`.** A station that does neither answer nor pass hangs the journey with no error printed — the request spins, the menu never answers. If every curl hangs after your edit, read your newest station for the missing call first.
2. **Guarding outside the logger.** Refusals then vanish unlogged: worked example 2's count drops from $1$ log line to $0$, and the morning's audit cannot see the attacks that were refused. Order is observability.
3. **Placing the error handler anywhere but outermost.** A `try` catches only what it wraps. Inside the logger, it would miss the logger's own failures and catch the endpoints' — half a safety net. The same trap shows up with reversed authentication and authorisation make every request anonymous with no warning. Order is behaviour, and the framework will not warn you.
4. **Writing a second body after the response started.** The `HasStarted` check exists because status and body are already with the client. Catching and re-answering anyway produces the classic headers-already-sent failure, downstream of everything.
5. **Mistaking the staff key for security.** A shared literal in source, checked by prefix, is a teaching stand-in. It teaches the chain's shape; the who-can-do-what arc builds the real gate. Shipping step 2's guard as-is would be the one genuinely dangerous reading of this lesson.
6. **Expecting scoped services inside a station constructor.** Middleware stations are built once for the app's life. Remember this for the wiring lesson: a per-request service captured by a long-lived station is captured forever. Today's stations are lambdas over the context, which is why that trap cannot yet spring here.

## Check your understanding
<!-- bite: 4c4342a1-5691-4117-bbc3-26b9839eaaca -->

Try each one before you open the answer.

1. <!-- q: mcq id="be8bd16a" -->
   A write arrives without the staff key. Which station answers it, and does the endpoint run?

   - [x] The staff guard answers 401 itself; the endpoint never runs
   - [ ] The endpoint runs, notices the missing key, and answers 401
   - [ ] The error handler answers 401 from its catch block

   <details><summary>Answer</summary>

   The guard, short-circuiting: worked example 2's trace shows $0$ endpoint visits for a refusal. A refusal is an answer, not an exception, so the error handler never engages.

   </details>

2. <!-- q: exact id="a5a5075f" answer="7" -->
   A clean `GET /menu/2` walks three stations in and out around one endpoint. Total visits?

   <details><summary>Answer</summary>

   $3 + 1 + 3 = 7$: three entries, the endpoint once, three exits — worked example 1's count.

   </details>

3. <!-- q: gap id="9534afc1" answers="next(context)" -->
   Passing a request inward from a station is the single call `await ___`.

   <details><summary>Answer</summary>

   `next(context)`. Everything inside the station — remaining stations, then the endpoint — runs inside that one awaited call.

   </details>

4. <!-- q: mcq id="1c6b0863" -->
   The logger and guard swap places: guard outside, logger inside. A keyless DELETE is refused. What changes observably?

   - [x] The refusal is no longer logged: $0$ log lines instead of $1$
   - [ ] The refusal reaches the endpoint, since the logger no longer precedes it
   - [ ] The pin drops by one operation

   <details><summary>Answer</summary>

   The first. The guard answers before the logger is ever entered, so no log line exists for that journey — order is observability, and worked example 2 counted it.

   </details>

5. <!-- q: open id="031dec92" -->
   Why must the error handler be the outermost station? Answer in terms of what its `try` wraps.

   <details><summary>Answer</summary>

   Because a `try` catches only what runs inside it. Outermost, it wraps the logger, the guard and every endpoint, so any of their failures unwind into the one catch. Placed anywhere inward, failures from stations outside it would escape uncaught.

   </details>

6. <!-- q: exact id="a4638455" answer="8" -->
   Three `Use` lines were added and no declaration changed. What is the main-track pin after middleware?

   <details><summary>Answer</summary>

   $8$: $8 + 0 = 8$. Middleware adds stations, not operations — worked example 3's arithmetic. (A practice-complete project reads $11 + 0 = 11$.)

   </details>

## Check your understanding: worked problems
<!-- bite: a308af91-fa74-408a-a30e-e5617b078638 -->

1. <!-- q: exact id="6a9c8dce" answer="5" -->
   A chain has four stations composed around one endpoint, and a clean GET walks all of them. How many visits in total, counting entries, the endpoint, and exits?

   <details><summary>Answer</summary>

   $4 + 1 + 4 = 9$ visits. The rule generalises worked example 1: $n$ stations give $2n + 1$ visits on a clean journey — here $2 \times 4 + 1 = 9$.

   </details>

2. <!-- q: exact id="c2b68736" answer="0" -->
   `DELETE /menu/2` arrives with no key, guard outside logger in a swapped chain. How many log lines does that journey produce?

   <details><summary>Answer</summary>

   $0$. The guard refuses before the logger is entered, so the logger's after-`next` line never runs — the swap experiment counted in worked example 2.

   </details>

3. <!-- q: exact id="832dfbb9" answer="5" -->
   Read a practice-complete project ($11$ operations: $6$ reads, $5$ writes) through this lesson's guard. How many operations answer only with the staff key?

   <details><summary>Answer</summary>

   $5$: the writes are the key-gated set — the menu's $3$ (`POST`, `PATCH`, `DELETE`) plus the orders practice's $2$ (`POST /orders`, `PATCH` its status), $3 + 2 = 5$. The $6$ reads pass unguarded.

   </details>

4. <!-- q: open id="5e1695a7" -->
   An endpoint throws after it has already written part of its response body. Trace the journey through this lesson's three stations and name each station's observable behaviour.

   <details><summary>Answer</summary>

   The error handler's `try` catches the unwind once, but `HasStarted` is true, so it rethrows with bare `throw;` rather than writing a second $500$ body over a started answer. The logger's after-`next` work does not run on a throwing journey in the code as written — a stated limitation and live-check item. The guard, for a read, already passed the request on and does nothing further. One catch, zero replacement answers: the started response is the client's problem to report, not the chain's to rewrite.

   </details>

## Practice — independent task
<!-- bite: 31e6cbd4-bcbb-4fe9-a35d-667730cdb9f2 -->

1. Confirm the three journeys with your own curls: a good `GET /menu/2` (one log line, $200$), a keyless `DELETE /menu/1` (401, dish intact, one log line), and the same DELETE with the key (204). Add `GET /nope` to the set and observe its log line and its pipeline 404.
2. Predict, then perform, the swap: move the guard's `Use` block above the logger's, rerun the keyless DELETE, and confirm the refusal now logs $0$ lines. Restore the original order (error handler, logger, guard) and confirm the refusal logs $1$ line again.

**Done when** all three journeys match worked examples 1 and 2 line for line, the swap experiment shows the predicted $1 \rightarrow 0 \rightarrow 1$ log-line counts, and your pin, re-derived, is unchanged: $8$ main track, $11$ with orders.

## Your project so far
<!-- bite: f98a08a1-3184-4c50-a7fb-4a1c3732589b -->

```text
mama-put-api/
├── <project>.csproj     ← the template's one project file from lesson 001
├── Program.cs           ← seed list, then Build(), then the chain in order — error handler,
│                            logger, staff guard — then the root declarations and the /menu
│                            MapGroup with its six operations; records at the end of file
└── appsettings.json     ← template configuration, still untouched
```

Same three files, same eight operations. What grew is the space *around* the endpoints: three stations, composed in an order a reader can now predict journeys from.

## Tradeoffs, limits and extensions
<!-- bite: 1784ebc4-a4b2-4bdd-9738-49bfb89a238a -->

The custom outermost `try/catch` was chosen over the framework's built-in exception-handling machinery — which this subject's earlier reference notes name — because every line of a hand-written catcher can be traced in this lesson, and a batch whose code has never compiled should teach the traceable mechanism first. The cost is real: the custom catcher's behaviour on throwing journeys (the logger's skipped line, the `HasStarted` rethrow) is modelled here and queued live, and the errors arc will revisit the choice with the framework's handler as a first-class alternative. The path-prefix guard carries the matching limitation: honest scope for a stand-in, replaced by per-endpoint policy when authentication arrives. Both limitations are stated here so no reader mistakes this batch's scaffolding for the subject's final shapes.

## Before moving on
<!-- bite: 699eb6cd-279b-4163-a059-8c7621a4cbf3 -->

You can now predict any journey through the chain: $7$ visits clean, $0$ endpoint visits on a refusal, one catch on a throw — and the pin stands at **$8$ operations, $5$ reads open and $3$ writes guarded** ($11$ and $6/5$ with orders), because stations are not operations.

But read `Program.cs` whole. Seed data, three stations, two root declarations, a group of six operations and three record types, all in one file, at $150$ lines and honest about none of it. The app has outgrown its one room; the next lesson gives each job a file of its own.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|006 — Structuring an ASP.NET Core App]]. Feature folders for routes, services and stores, and the line between building the app and starting the server.

## Related
<!-- bite: 8dee0f2f-6897-4110-9e82-537355081c75 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|002 — ASP.NET Core and the Pipeline]] — the two phases this chain is composed inside
- [[backend/frameworks/express/02-the-core-backend/004-middleware|Middleware in Express]] — the same three jobs as one `next()` chain
- [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware in Spring Boot]] — the same jobs split across filter, interceptor and advice

## About this lesson
<!-- bite: 0bef2ee5-2327-4470-a08d-8159958dc594 -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so the three `Use` stations' compile, the `HttpContext`/`Response` spellings, `WriteAsJsonAsync`, `HasStarted`, the logger's reach over throwing and unclaimed journeys, and every trace count are what they should do, modelled in `scripts/diagrams/aspnet_batch1.py` (clean journey $3+1+3=7$ visits; refusal endpoint visits $0$ with $1$ log line, $0$ with the swap; guarded writes $3$ main track, $5$ with orders; pin $8+0=8$) — asserted there before drawing, not observed framework behaviour. Durations in log lines are your run's measurements, never asserted values. LIVE entry 167 queues the `Use`-versus-`Map` composition order and the first live throw first among this lesson's risks.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: the chain, passing on, order as behaviour, and the 404 journeys with the error handler outermost.
- **Sources:** this stub's topic list (the chain, passing a request on, order as behaviour, the 404 and error handlers), the index's order-is-behaviour carrying point, this subject's earlier reference middleware fragment for the `Use` shape, and the Express and Spring Boot middleware lessons read for this batch (logger, guard, error home) — with the ASP.NET differences (one `Use` home; guard by raw method-and-path; no-route 404s still the pipeline's) pinned aloud where they occur.
