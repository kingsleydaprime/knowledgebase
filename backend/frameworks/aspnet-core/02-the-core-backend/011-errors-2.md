---
id: 8b4270d9-d99a-4ae3-a2f0-bf43c8e76d98
---

# Errors and Structured Responses 2: One Error Handler

**An error handler is the one place failures become answers.**

## Before you start
<!-- bite: 3ccad454-a2b1-4954-9b3a-d2bd7563dc01 -->

You should have the converged failures from [[backend/frameworks/aspnet-core/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1: One Shape, in Business Words]]: services throwing app-error kinds, one station switch mapping kinds to statuses, problem details carrying `code`, `errors` and `requestId` — with successes still bare and binding failures still outside the station's reach. Pin at $8$.

After this lesson you will be able to:

1. Say which door answers any failure — app error, binding failure, or unknown bug — and predict its body.
2. Quote one request id across the response header, the problem body and the log line for the same journey.
3. Wrap every menu success in `{ data }` (lists with `meta`) while the empty and plain answers keep their honest forms.

## What an error handler is
<!-- bite: 7d48ff86-2e1f-4705-8e47-8f8d67b38271 -->

Endpoints and services raise; the handler catches, each failure leaving through one door: our own app errors translated by kind, framework binding failures answered with a fixed $400$ sentence, and anything else logged in full and answered $500$ with nothing leaked.

One handler means one switch table, one body shape, one place a reader audits every way the API can say no. In ASP.NET Core the handler is a framework station (`UseExceptionHandler`) driving a service registered in the composition root — Middleware's hand-written station, promoted into the container wiring from [[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|lesson 007]].

## Think of it like this
<!-- bite: ffd73a5d-39a6-41a3-b76c-c38467e01c2e -->

Think of the headwaiter at the pass, collecting every dropped tray personally. A tray dropped by the kitchen's own slip gets logged with its ticket number and replaced quietly. A tray that arrives already broken from the supplier — the unreadable order — goes back with the house's standard slip: "we could not read this". A tray dropped by an unknown cause is logged in full for the morning review, and the guest is told only that something went wrong and which ticket to quote. Three doors, one waiter, every guest reading the same slips.

**Where the analogy stops working.** The headwaiter can improvise a replacement dish. The handler must not: once a response has started streaming to the client, no door can rewrite it, and the honest move is to decline — which is why the handler checks `HasStarted` before anything else.

## Where we stopped
<!-- bite: 7675579b-5e31-42fb-ac15-855e340dabb3 -->

Three debts from the convergence remain. Binding failures — broken JSON, `available=maybe` — never enter the station at all: the framework refuses them before the chain, in whatever body its defaults choose, so the $400$ dialect still has an unstandardised corner. Unknown exceptions fall into Middleware's catch-all, answering the temporary `{error}` shape that Errors 1 was supposed to retire everywhere. And the staff guard still writes its old `{error: "Kitchen staff only"}` body, a fourth dialect standing in the last doorway. Successes, meanwhile, answer bare against the frozen envelope. One handler with three doors, the guard aligned, and `{ data }` everywhere it belongs, closes all four.

## Terms used in this lesson
<!-- bite: ef71ce38-e98e-4596-93b9-058c90c95321 -->

1. **Door**: One ordered branch of the handler. Door $1$ answers our app errors by kind, door $2$ answers framework binding failures, door $3$ logs and answers $500$. Every failure exits by exactly one door.
2. **Trace identifier**: The framework's per-request id, carried on the request context from the first station. The subject adopts it as the request id — echoed in a header, stamped into every problem, printed in every log line.
3. **Binding failure**: Text that cannot become its declared type, refused by the framework before binding completes. Door $2$ shapes these into the problem dialect with one fixed sentence and no echoed client text.
4. **Exception handler service**: A registered service the framework's exception-handling station calls with the caught exception and the request context. It returns `true` when it answered, `false` when it declined (a started response).
5. **Envelope**: The success wrapper being completed here — `data` always, `meta` on lists. Empty ($204$) and plain-text root answers are the stated exceptions, not oversights.

## Step 1: the request id the framework already stamps
<!-- bite: b0f0644f-b454-480b-91e5-8a20090a7b5b -->

Sibling subjects generate a request id and thread it through middleware items. ASP.NET Core stamps one itself: every request context carries a `TraceIdentifier`, unique per journey, before any station runs. The subject adopts it, so the id plumbing is three readings of one property — the handler echoes it as the `X-Request-Id` response header and the problem's `requestId` extension, and logs under it. The logger joins the system with one edit, printing the id it already could read:

```csharp
app.Use(async (context, next) =>
{
    var sw = Stopwatch.StartNew();
    await next(context);
    Console.WriteLine($"[{context.TraceIdentifier}] {context.Request.Path} took {sw.ElapsedMilliseconds}ms");
});
```

One value, three mentions per journey: header, problem (on failures), log line (always). Support reads the header from a customer's report, finds the identical bracketed id in the terminal, and reads the journey whole. No generator, no storage, no collision policy to invent.

**Done when** a refused request's header, problem `requestId` and log line show the same identifier, character for character.

## Step 2: one handler service, three doors
<!-- bite: 15a95648-9af2-40f9-a556-d3b32d501550 -->

`Shared/AppExceptionHandler.cs` implements the framework's handler contract. `TryHandleAsync` reads the doors in order — app error by kind, binding failure, catch-all — and answers in the problem shape from Errors 1:

```csharp
using System.Text.Json;
using Microsoft.AspNetCore.Diagnostics;

namespace MamaPutApi.Shared;

public sealed class AppExceptionHandler : IExceptionHandler
{
    public async Task<bool> TryHandleAsync(
        HttpContext httpContext, Exception exception, CancellationToken cancellationToken)
    {
        if (httpContext.Response.HasStarted)
        {
            return false;   // a started answer cannot be rewritten; decline honestly
        }

        (int status, string code, string title, string detail, object? errors) = exception switch
        {
            AppError app => (StatusFor(app.Kind), app.Code, TitleFor(app.Code), app.Message, app.Details),
            BadHttpRequestException or JsonException => (
                400, "invalid-request", "Invalid request",
                "The request could not be read as sent.", null),
            _ => (
                500, "internal-error", "Internal error",
                "Something went wrong on our side. Quote the request ID if you contact us.", null),
        };

        if (status == 500)
        {
            Console.Error.WriteLine(
                $"Unhandled error [{httpContext.TraceIdentifier}]: {exception}");
        }

        var problem = new ProblemDetails
        {
            Type = "https://mamaput.example/problems/" + code,
            Title = title,
            Status = status,
            Detail = detail,
        };
        problem.Extensions["code"] = code;
        problem.Extensions["requestId"] = httpContext.TraceIdentifier;
        if (errors is not null)
        {
            problem.Extensions["errors"] = errors;
        }
        httpContext.Response.Headers["X-Request-Id"] = httpContext.TraceIdentifier;
        httpContext.Response.StatusCode = status;
        httpContext.Response.ContentType = "application/problem+json";
        await httpContext.Response.WriteAsJsonAsync(problem, cancellationToken);
        return true;
    }

    private static int StatusFor(AppErrorKind kind) => kind switch
    {
        AppErrorKind.Invalid => 400,
        AppErrorKind.Unauthenticated => 401,
        AppErrorKind.Forbidden => 403,
        AppErrorKind.NotFound => 404,
        AppErrorKind.Conflict => 409,
        _ => 422,
    };

    private static string TitleFor(string code) =>
        char.ToUpperInvariant(code[0]) + code[1..].Replace('-', ' ');
}
```

Read the doors as the headwaiter's three trays. Door $1$ is Errors 1's switch, moved into the handler service intact. Door $2$ covers the framework's binding refusals — broken JSON and wrong-type text arrive here as `BadHttpRequestException` (wrapping low-level JSON failures) — and answers one fixed sentence with no echoed values: the exception does not reliably say *which* text failed, so pretending to more precision would mean quoting the client's text back, which door discipline forbids. (Spring's advice can separate unreadable-body from type-mismatch doors; this subject states plainly that its one binding door does not.) Door $3$ logs the whole exception under the trace identifier to the terminal and tells the client only the fixed sentence and the id to quote. The framework permits several handler services tried in registration order; the subject registers exactly one, with the doors inside it — the Express sibling's single-handler shape, and the simplest honest reading of this framework's contract.

**Done when** a thrown app error, a broken-JSON body and a forced `throw new Exception("oops-detail")` each exit by their door, and the third's client body contains no trace of `oops-detail`.

## Step 3: register the handler, compose it outermost
<!-- bite: 5450feb4-6e3a-45a2-bd07-7a2a4ade4126 -->

Wiring's container takes the handler the same way it took the store. Two registrations join the block before `Build()`, and Middleware's hand-written catch station is replaced by the framework's station, first among the `Use` lines:

```csharp
builder.Services.AddSingleton<IMenuStore, MenuStore>();
builder.Services.AddScoped<MenuService>();
builder.Services.AddExceptionHandler<AppExceptionHandler>();
builder.Services.AddProblemDetails();
```

```csharp
var app = builder.Build();

app.UseExceptionHandler();   // outermost: wraps logger, guard and endpoints
app.Use(async (context, next) => { /* the logger from Middleware, id-stamped */ });
app.Use(async (context, next) => { /* the staff guard, aligned in step 4 */ });
```

`AddProblemDetails` registers the framework's problem-writing service the built-in station expects beside a custom handler; `UseExceptionHandler()` with no argument asks the container for the registered handler. The station must sit outermost for the same arithmetic as Middleware's catcher: its `try` — the framework's, this time — wraps only what composes inside it. The custom station's `HasStarted` logic is not lost; it lives in the handler's first three lines, where returning `false` declines and lets the framework close the journey as Middleware's rethrow did.

**Done when** the hand-written catch station is gone, `UseExceptionHandler()` heads the chain, and the three journeys of step 2 answer through the framework station.

## Step 4: the guard aligns its shape
<!-- bite: f4e67c86-8f52-4ab3-8806-f2e75379393d -->

The staff guard still answers writes without the key in the retired dialect. It is not an exception — a refusal is an answer, so no door sees it — and alignment means the guard itself now writes the problem shape, with the same trace identifier reading:

```csharp
if (isWrite && key != "jollof123")
{
    var problem = new ProblemDetails
    {
        Type = "https://mamaput.example/problems/staff-key-required",
        Title = "Kitchen staff only",
        Status = 401,
        Detail = "Writes need the X-Staff-Key header.",
    };
    problem.Extensions["code"] = "staff-key-required";
    problem.Extensions["requestId"] = context.TraceIdentifier;
    context.Response.StatusCode = 401;
    context.Response.ContentType = "application/problem+json";
    context.Response.Headers["X-Request-Id"] = context.TraceIdentifier;
    await context.Response.WriteAsJsonAsync(problem);
    return;   // short-circuit, exactly as Middleware taught it
}
```

A keyless `DELETE /menu/1` now answers the $401$ problem with code `staff-key-required`, dish $1$ untouched, the refusal still logged once by the logger outside it. Four dialects became two invocations of one shape — handler-written and guard-written — and the `{error}` body has no surviving writer anywhere in the app.

**Done when** the keyless write answers the $401$ problem with header, body id and log line agreeing, and a grep for `"Kitchen staff only"` finds exactly the guard's title.

## Step 5: every success in the envelope
<!-- bite: 0b6d1a2a-a0e4-4ee8-956e-a52df1b87ee5 -->

The frozen success shape wraps the menu answers. Lists carry the dishes and their count; singles carry the dish; the delete answer and the two root answers keep their stated forms:

```csharp
menu.MapGet("/", (MenuService svc, [FromQuery] bool? available) =>
{
    var dishes = svc.List(available);
    return Results.Ok(new { data = dishes, meta = new { count = dishes.Count } });
});

menu.MapGet("/{dishId:int}", (int dishId, MenuService svc) =>
    Results.Ok(new { data = svc.Get(dishId) }));

menu.MapPost("/", (MenuService svc, NewDish input) =>
{
    InputValidator.Validate(input);
    var dish = svc.Create(input);
    return Results.Created($"/menu/{dish.Id}", new { data = dish });
});
```

Specials wraps like the list, patch like the single. `DELETE` stays $204$ empty — "no content" means exactly that, and an empty envelope would be a lie in two fields. `/` and `/health` stay plain text: they are liveness answers for humans and probes, not API resources, and wrapping them would make the health check depend on parsing. So the envelope's jurisdiction is stated exactly: the $5$ menu successes with values (2 lists with `meta`, 3 singles), never the $1$ empty answer, never the $2$ plain ones.

One stated residue: a path no endpoint claims still answers the pipeline's empty $404$, and a wrong method on a known path its empty $405$ — no exception is raised on those journeys, so no door can shape them. Adding a fallback endpoint to dress them would declare a new operation-shaped catch-all; the subject leaves the framework's bare answers standing and says so, rather than quietly changing the pin's meaning.

**Done when** the five menu successes read `data` (lists with `meta.count` $3$, $1$, $2$ over the seed cases), DELETE still answers $204$ with no body, and `/` still answers its plain sentence.

## Seeing the doors
<!-- bite: 8df6c600-bf8c-479c-99d8-d2b55c2dc36c -->

Every failure in the app, leaving by exactly one door, in the order the handler reads them.

![One exception handler reading three doors in order: door 1 turns our own app errors into problem details by kind with code and detail, door 2 turns framework binding failures into a 400 problem with one fixed sentence and no echoed text, and door 3 logs anything else in full under the request id while the client receives a 500 problem leaking nothing](../../../images/aspnet2-error-doors.svg)

## Worked example 1: the pin after one handler
<!-- bite: d49bbde3-7894-425c-8c66-a03271dd146b -->

A handler service, a framework station and success wrappers declare no routes. Count the routing way:

$$\begin{aligned}
\text{operations} &= 2 + 6 &&\text{root maps plus menu Map calls}
\\ \text{added by handler, guard shape, envelope} &= 0 &&\text{one shape for answers already declared}
\\ \text{pin} &= \mathbf{8} &&\text{still } 5 \text{ reads and } 3 \text{ writes}
\end{aligned}$$

## Worked example 2: trying every door
<!-- bite: 9adc3c44-75da-45e2-930b-991088bee3f6 -->

Four journeys, doors predicted before curls:

1. `GET /menu/99` — the service throws `not_found`. Door $1$: $404$, code `dish-not-found`, the journey's trace identifier in header, body and log.
2. `POST /menu` with body `{"name":"Ofada rice"` (unclosed) — binding fails inside the framework. Door $2$: $400$, code `invalid-request`, detail "The request could not be read as sent.", no client text echoed.
3. `POST /menu` with `{"name":"","priceNaira":0}` — binds, fails $2$ rules, throws `invalid`. Door $1$ again: $400$ with the `errors` list. Same status as case $2$, different door — the body tells them apart: only case $3$ carries `errors`.
4. A forced `throw new Exception("oops-detail")` in a scratch handler — door $3$: terminal shows the full exception under the trace id; the client gets $500$ `internal-error` and the fixed sentence. The string `oops-detail` appears $0$ times in the client body.

Door tally: door $1$ twice, door $2$ once, door $3$ once — and the guard's self-answered $401$ problem stands outside the tally entirely, because a refusal is an answer, not a failure.

## Seeing ids and envelopes together
<!-- bite: ed434856-4c16-4c18-bb59-c9d08baa6801 -->

The finished surface in one picture: ids agreeing across three mentions, successes enveloped, and the two stated exceptions standing plain.

![Request ids and success envelopes together: the framework trace identifier is echoed as X-Request-Id and carried in every problem under the same value the log line uses, the 5 menu successes wrap values in data with 2 lists carrying meta and 3 singles, the DELETE answer stays 204 empty, and the root and health answers stay plain text, 5 plus 1 plus 2 operations for a pin of 8](../../../images/aspnet2-request-id-success.svg)

## Worked example 3: envelope counts over the seed
<!-- bite: de6f2e29-8619-43cc-bdd8-72b4db3cf4b3 -->

Count the wrapped answers over the unchanged seed ($3$ dishes: $1500$ available, $1200$ available, $2500$ unavailable):

1. `GET /menu` — $3$ dishes in `data`, `meta.count` $3$.
2. `GET /menu?available=true` — $2$ dishes, `meta.count` $2$.
3. `GET /menu/specials` — $1$ dish (the $1200$ one), `meta.count` $1$.
4. `GET /menu/2`, the create, the patch — $3$ singles in `data`, no `meta`.

Enveloped answers: $2$ lists described three ways plus $3$ singles $= 5$ menu successes; with the empty DELETE ($1$) and plain roots ($2$), the jurisdiction sums $5 + 1 + 2 = 8$ — the pin, classified by answer shape instead of by method.

## The C# in this lesson
<!-- bite: 3b0e6814-1540-415c-9b72-fdbf2589c43f -->

1. **`IExceptionHandler` and `TryHandleAsync`**: The framework's contract — handed the context, the exception and a cancellation token; returning `true` means "answered", `false` means "declined". One service, registered like any other scoped dependency's sibling.
2. **`UseExceptionHandler()` with no argument**: Asks the container for the registered handler and composes its catch outermost. The station is framework machinery; the doors are the subject's own code.
3. **A tuple switch over exception types**: `(status, code, title, detail, errors)` per door, stated as data. The app-error arm delegates to the kind switch; the binding arm needs no data at all, by design.
4. **`context.TraceIdentifier`**: Read three ways — header, extension, log bracket — from the one property the framework stamps per request. Identical readings are a property read, not a threading problem.
5. **Declining with `false`**: When the response has started, returning `false` hands the journey back to the framework exactly as Middleware's bare rethrow did. The semantics survived the move from hand-written catch to handler service.

## Common pitfalls and traps
<!-- bite: 8d305566-d83b-4a37-8704-740ff1a31d6c -->

1. **Composing the handler station inside the logger.** The framework station catches only what composes inside it; logger failures outside it escape uncaught — Middleware's outermost arithmetic, unchanged by the promotion to a service.
2. **Registering the handler after `Build()`.** Like every registration since wiring, the handler must exist before the container closes. A handler registered late is a handler the station cannot find, and failures answer in framework defaults instead of the subject's doors.
3. **Echoing the binding failure's text.** Door $2$ exists to stop exactly that: exception messages carry client text and offsets into the body. The fixed sentence plus the request id is the whole safe answer.
4. **Logging door $3$'s exception into the client body.** The full `oops-detail` belongs in the terminal under the trace id; the client body carries the fixed sentence and nothing else. One leak and the $500$ door is a debugging oracle for strangers.
5. **Wrapping the empty and plain answers anyway.** A `{ data: null }` on DELETE and an enveloped health text both lie about their kind. The exceptions are stated shape law: $204$ stays empty, liveness stays text.
6. **Generating a second request id.** A hand-rolled id minted beside `TraceIdentifier` produces two truths per journey — header disagrees with log, support quotes the wrong one. Read the stamped property; mint nothing.

## Check your understanding
<!-- bite: 9109caff-1f40-4485-b4eb-09076834dd55 -->

Try each one before you open the answer.

1. <!-- q: mcq id="81321858" -->
   Unclosed JSON arrives on a create. Which door answers, and with what code?

   - [ ] Door $1$, code `invalid-request` with the `errors` list
   - [x] Door $2$, code `invalid-request` with the fixed sentence and no `errors`
   - [ ] Door $3$, code `internal-error`

   <details><summary>Answer</summary>

   Door $2$. Broken text never binds, so no app error exists to carry a list; the binding door answers $400$ with the fixed sentence — worked example 2, case $2$ against case $3$.

   </details>

2. <!-- q: exact id="8045873f" answer="1" -->
   A journey fails at door $1$. In how many places does its trace identifier appear: header, problem body, log line?

   <details><summary>Answer</summary>

   $3$ mentions, $1$ value — the stamped property read three ways, step 1's agreement.

   </details>

3. <!-- q: gap id="1f27f836" answers="UseExceptionHandler()" -->
   Composing the framework's handler station outermost is the one call `app.___`.

   <details><summary>Answer</summary>

   `UseExceptionHandler()`. It asks the container for the registered handler service and wraps everything composed inside it.

   </details>

4. <!-- q: mcq id="e48fede2" -->
   The handler finds the response already started. What does returning `false` mean?

   - [x] "Declined" — a started answer cannot be rewritten, so the journey ends as Middleware's rethrow ended it
   - [ ] "Handled" — write a second problem body over the first
   - [ ] "Retry" — re-run the endpoint

   <details><summary>Answer</summary>

   Declined. `HasStarted` is checked first for exactly this reason: status and partial body are already the client's.

   </details>

5. <!-- q: open id="819b370f" -->
   Why does door $2$ answer one fixed sentence instead of naming the failing field?

   <details><summary>Answer</summary>

   The binding exception does not reliably identify which text failed, and naming it would mean quoting the client's bytes or the parser's offsets back to them. One fixed sentence plus the request id is the precise-looking answer that is also safe; Spring separates its binding doors further, and the subject states plainly that its one door does not.

   </details>

6. <!-- q: exact id="0f318ceb" answer="5" -->
   How many menu successes carry a `data` envelope after step 5?

   <details><summary>Answer</summary>

   $5$: the list, specials, one-dish, create and patch. The DELETE ($204$ empty) and the $2$ root texts stand outside the envelope by stated law — $5 + 1 + 2 = 8$.

   </details>

## Check your understanding: worked problems
<!-- bite: 512b14e5-e902-4a31-9799-dcae538dce9a -->

1. <!-- q: exact id="fe0492b5" answer="2" -->
   `GET /menu?available=true` over the seed answers a list. What does `meta.count` read?

   <details><summary>Answer</summary>

   $2$ — dishes $1$ and $2$ are available; worked example 3's middle count.

   </details>

2. <!-- q: exact id="b6f23ece" answer="1" -->
   A scratch handler throws `new Exception("oops-detail")`. In how many of the client's $500$ body fields does `oops-detail` appear?

   <details><summary>Answer</summary>

   $0$. The full exception goes to the terminal under the trace identifier; the body carries the fixed sentence, code `internal-error`, and the id to quote.

   </details>

3. <!-- q: exact id="f646155c" answer="401" -->
   A keyless `DELETE /menu/1` reaches the aligned guard. What status and code answer?

   <details><summary>Answer</summary>

   $401$, code `staff-key-required` — the guard writes the problem shape itself, short-circuits, and dish $1$ survives.

   </details>

4. <!-- q: open id="587d02c7" -->
   A client reports `GET /suya` answering an empty body. Name the journey and why no door dressed it.

   <details><summary>Answer</summary>

   No endpoint claimed the path, so no exception was ever raised — routing answered the pipeline's bare $404$. Doors shape failures that raise; dressing unmatched paths would need a fallback declaration the subject deliberately does not add, keeping the pin's meaning intact.

   </details>

## Practice — independent task
<!-- bite: 2129a586-99c8-4da3-b026-4b0151785e6d -->

1. Run the four journeys of worked example 2 against your app, plus the keyless DELETE: record status, code, and whether the header id equals the body id and the log bracket, for each.
2. Force a door-$3$ failure from a scratch route, verify $0$ occurrences of your marker string in the client body and its presence in the terminal, then remove the scratch route.

**Done when** every door's prediction matches its answer, the guard's $401$ carries the problem shape, the $5$ menu successes read `data` with list counts $3$, $2$, $1$ over the seed cases, and the pin re-derives to $8$.

## Your project so far
<!-- bite: 5ac6004d-08ab-42d9-b713-d092a0e636bf -->

```text
mama-put-api/
├── <project>.csproj          ← the template's one project file from lesson 001
├── Program.cs                ← 4 registrations (store, service, handler, problem
│                                 details); UseExceptionHandler() outermost, then the
│                                 id-stamped logger and the aligned guard; Run()
├── appsettings.json          ← template configuration, still untouched
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← Dish; NewDish (3 rules), DishChanges (2 rules) described
│       ├── MenuStore.cs      ← IMenuStore plus MenuStore: list, next id 4, the lock
│       ├── MenuService.cs    ← throws AppError kinds, no HTTP anywhere
│       └── MenuEndpoints.cs  ← thin calls; successes wrapped in { data [, meta] }
├── Shared/
│   ├── Errors.cs             ← AppErrorKind (6), AppError, and its factories
│   ├── Validation.cs         ← InputProblem, InputValidator (throws invalid app errors)
│   └── AppExceptionHandler.cs← the one handler service: three doors, one shape
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore plus the specials test, no server
```

One handler file replaced a hand-written station; the registration block grew to $4$ lines and the pin holds at $8$ — errors and envelopes shape answers, they do not declare them.

## Tradeoffs, limits and extensions
<!-- bite: 89f10e7d-37d9-4ea6-9794-ca498bd7a501 -->

The framework's exception-handler station with one registered service and three internal doors was chosen over keeping Middleware's hand-written catch and over several single-door handler services, because the built-in station already solved outermost composition, response-started declining and handler discovery — at the cost of the station's exact clearing behaviour joining the live-check list. Adopting the stamped trace identifier trades generators for a framework property whose format the subject does not control; same-value agreement across three mentions is worth more than a prettier id shape. The bare pipeline $404$/$405$ for unmatched paths is a stated residue: a fallback could dress them, at the price of the pin's clean meaning.

## Before moving on
<!-- bite: 6dfbc5f5-b83d-4290-bba8-24938d484b8a -->

The API's surface is now uniform: $5$ enveloped successes, $1$ empty answer, $2$ plain texts, and every failure a problem through one of three doors under one request id. Yet everything the app knows is still in memory — the seed list dies with the process, a created dish vanishes on restart, and two copies of the app would disagree about the same menu. Where the data really lives, and how its tables are built the same way on every machine, is the next arc's subject.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|012 — Data with PostgreSQL 1: Tables and Migrations]]. Postgres in a container, `.env`, tables with constraints, and a migration runner.

## Related
<!-- bite: a6d97a0e-ffa4-457b-af45-fa927a76cbd9 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1: One Shape, in Business Words]] — the kinds and shapes this handler serves
- [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors 2 in Spring Boot]] — the advice-class doors this handler replaces, door for door
- [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors 2 in Express]] — the single-handler shape this design mirrors

## About this lesson
<!-- bite: f8b7f2df-f4c6-4ddf-89e6-e8dffd33a25f -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so `UseExceptionHandler()` with a registered `IExceptionHandler`, `AddProblemDetails`, the binding door's exception types, the handler's response-clearing behaviour on started answers, and every door trace are what they should do, modelled in `scripts/diagrams/aspnet_batch2.py` (doors $3$ in order; request id $3$ mentions, $1$ value; enveloped $5 + 1$ empty $+ 2$ plain $= 8$; pin $8$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the exception-handler station's composition and the binding door's exception type first among this lesson's risks.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: request ids, one handler with three doors, and `{ data }` on every success.
- **Sources:** this stub's topic list (request IDs, one error handler with three doors, and `{ data }` on every success), the index line for 011, and the Spring Boot and Express errors lessons read for this batch — with the ASP.NET divergence pinned in the open: one framework exception-handler service reading three doors inside it, against Spring's specificity-chosen advice methods.
