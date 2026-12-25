---
id: af34cbe9-6edb-412a-a0ef-3b5d59338d7c
---

# Errors and Structured Responses 1: One Shape, in Business Words

**Structured responses are one fixed shape for every success and one problem shape for every failure, chosen once and never mixed.**

## Before you start
<!-- bite: 47a54646-73ef-4a85-970b-b502b730c737 -->

You should have the checked app from [[backend/frameworks/aspnet-core/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]]: one helper answering $400$ with its problem list, a duplicate name refused $422$ by an interim branch, missing dishes answered $404$ from a shared `{error}` body, and the pin at $8$.

After this lesson you will be able to:

1. State the one success shape and the one error shape, and find the stray improvisations they replace.
2. Throw app errors in business words from the service, with no HTTP status anywhere near the rule.
3. Map each error kind to its status in exactly one place, and predict the answer for any refusal by kind alone.

## What structured responses are
<!-- bite: 44756b73-07cf-4244-b3c8-31fd06643e81 -->

**A structured response is an answer whose shape a client can rely on without reading the endpoint.** Successes always wrap their value the same way; failures always arrive as the same problem body — a type naming the trouble, a short title, the status repeated inside, a human detail for this case, and machine-checkable extras. Services describe failures in business words ("dish not found", "name taken") and carry no status codes; one translation place turns each business kind into its HTTP status. The shape is a contract: choose it once, then let every endpoint be a variation inside it, never an exception to it.

## Think of it like this
<!-- bite: a0cd49a8-3479-4c6e-bf5c-368fd2af77e2 -->

Think of Mama Put's receipt book. Every sale gets the same receipt layout — what was sold, what it cost — and every refusal gets the same slip: the reason in kitchen words at the top, the till's code beside it. A customer learns the two forms once and reads any of them forever. Nobody invents a third form for Thursdays.

**Where the analogy stops working.** Receipts are read by people who forgive layout drift. The phone app that reads these bodies forgives nothing: a success without `data` is a crash, a problem without `code` is a guess. The forms hold because one handler writes every failure and one convention wraps every success.

## Where we stopped
<!-- bite: a30b21fe-1d2a-49e9-becf-4f8da046e817 -->

Refusals arrive in four dialects at once. Validation failures are problem details with an `errors` list. The duplicate name is a `Results.Problem` with no code a client can branch on. A missing dish — absent from the list handler's `null`, the patch handler's branch and the delete handler's branch, three times over — is `{ "error": "Dish not found" }` from a shared helper. And the catch-all $500$ is `{ "error": "Something went wrong" }`, a fifth shape wearing the first one's clothes. The service already knows every one of these truths in business words; what is missing is one vocabulary for saying them and one shape for sending them.

## Terms used in this lesson
<!-- bite: 4f3ca3d4-fbeb-45b7-9c99-5ad41df7532b -->

1. **Envelope**: The success wrapper — the value under `data`, list facts under `meta`. One envelope for every success means client code reads `data` without asking which endpoint answered.
2. **Problem details**: The standard error body — `type`, `title`, `status`, `detail`, plus allowed extensions. ASP.NET Core ships the type; the subject fills it uniformly instead of inventing a rival.
3. **Kind**: A business-word category of failure — invalid, not found, rule broken — that a service can name without knowing HTTP. The handler owns the kind-to-status table and nothing else needs it.
4. **Code**: A short machine-checkable word for one specific trouble, such as `dish-not-found`. Clients branch on `code`; humans read `detail`.
5. **App error**: The exception services throw: a kind, a code, a message in business words, and optional details (the validation list). It replaces `null` absences and boolean refusals at the service boundary.
6. **Title**: The problem's short, stable name — the same for every instance of one code. `detail` varies per case; `title` never does.

## Step 1: choose the shapes, once
<!-- bite: b3452c59-ed8a-45b7-9c99-5ad41df7532b -->

Success always looks like this — a single dish:

```json
{ "data": { "id": 2, "name": "Beans and plantain", "priceNaira": 1200, "available": true } }
```

and a list like this, with its count in `meta`:

```json
{ "data": [ { "id": 1, "...": "..." } ], "meta": { "count": 3 } }
```

Failure always looks like this:

```json
{
  "type": "https://mamaput.example/problems/dish-not-found",
  "title": "Dish not found",
  "status": 404,
  "detail": "Dish 99 was not found.",
  "code": "dish-not-found",
  "requestId": "0HNTEST0001"
}
```

Validation failures add one extension, `errors`, carrying the helper's flat list of `{ "field": "...", "message": "..." }` problems. Two ASP.NET decisions are pinned inside the choice. First, errors use the framework's `ProblemDetails` type rather than a hand-written record: the type already serialises to the standard fields, and extensions carry our `code`, `errors` and `requestId` — where a sibling subject hand-rolls its problem record, this subject fills the shipped one. Second, the validation list stays the flat helper list, not the framework's field-grouped dictionary shape: one list produced at one door is summed into every problem the same way, and clients learn one reading rule. The `type` address is a placeholder name in the sibling pattern (`mamaput.example` resolves to nothing; it names the problem kind, it does not fetch a page).

Success wrapping itself lands in the next lesson; the shapes are chosen and frozen here, failures converge on them here, and bare successes are the named interim, not a forgotten third form.

**Done when** both success forms and the problem form can be written from memory, including which fields are extensions and which belong to the standard.

## Step 2: one app error, in business words
<!-- bite: 15df7cb8-d949-47f4-b0ea-d378a7712fd4 -->

`Shared/Errors.cs` defines the kinds, the exception and its factories — and deliberately contains no status code anywhere:

```csharp
namespace MamaPutApi.Shared;

public enum AppErrorKind
{
    Invalid,
    Unauthenticated,
    Forbidden,
    NotFound,
    Conflict,
    RuleBroken
}

public sealed class AppError : Exception
{
    public AppErrorKind Kind { get; }
    public string Code { get; }
    public object? Details { get; }

    public AppError(AppErrorKind kind, string code, string message, object? details = null)
        : base(message)
    {
        Kind = kind;
        Code = code;
        Details = details;
    }

    public static AppError NotFound(string what, object id) => new(
        AppErrorKind.NotFound, $"{what.ToLowerInvariant()}-not-found", $"{what} {id} was not found.");

    public static AppError RuleBroken(string code, string message) => new(
        AppErrorKind.RuleBroken, code, message);

    public static AppError InvalidRequest(IReadOnlyList<InputProblem> problems) => new(
        AppErrorKind.Invalid, "invalid-request", "The request is not valid.", problems);
}
```

The validator's throw changes allegiance: `InputValidationException` leaves `Validation.cs`, and the helper throws `AppError.InvalidRequest(problems)` instead. One exception vocabulary now covers the door and the service alike.

**Done when** the six kinds exist with no status among them, and the validator's list rides as `Details` on an `invalid` app error.

## Step 3: services throw kinds, endpoints stop translating
<!-- bite: 35a22222-f91f-4ea1-a6af-caa1ab9ace0d -->

`MenuService` trades its absences for throws. `Get` answers a dish or throws; `Create` throws on a duplicate instead of returning `null`; `Update` and `Delete` throw on a missing dish instead of signalling through `null` and `false`:

```csharp
public Dish Get(int id) => _store.Get(id) ?? throw AppError.NotFound("Dish", id);

public Dish Create(NewDish input)
{
    var taken = _store.List().Any(d =>
        string.Equals(d.Name.Trim(), input.Name.Trim(), StringComparison.OrdinalIgnoreCase));
    if (taken)
    {
        throw AppError.RuleBroken("dish-name-taken", "A dish with this name is already on the menu.");
    }
    return _store.Create(input);
}

public Dish Update(int id, DishChanges input)
{
    var dish = _store.Get(id) ?? throw AppError.NotFound("Dish", id);
    return MergeAndReplace(dish, input);
}

public void Delete(int id)
{
    if (!_store.Delete(id))
    {
        throw AppError.NotFound("Dish", id);
    }
}
```

Endpoints shrink to translation-free calls, and `Shared/ErrorBodies.cs` — its one body now spoken by throws — is deleted:

```csharp
menu.MapGet("/{dishId:int}", (int dishId, MenuService svc) => Results.Ok(svc.Get(dishId)));

menu.MapPost("/", (MenuService svc, NewDish input) =>
{
    InputValidator.Validate(input);
    var dish = svc.Create(input);
    return Results.Created($"/menu/{dish.Id}", dish);
});

menu.MapDelete("/{dishId:int}", (int dishId, MenuService svc) =>
{
    svc.Delete(dishId);
    return Results.NoContent();
});
```

**Done when** no handler branches on a missing dish, `Create` returns a plain `Dish`, and a grep for `ErrorBodies` finds nothing.

## Step 4: the station maps kinds to statuses
<!-- bite: 4f4aef60-a206-4a3a-873c-521e2a501bc4 -->

Throws need their one translator. The outermost station's validation catch becomes the app-error catch, with the kind table written once, in the open:

```csharp
catch (AppError ex) when (!context.Response.HasStarted)
{
    var status = ex.Kind switch
    {
        AppErrorKind.Invalid => 400,
        AppErrorKind.Unauthenticated => 401,
        AppErrorKind.Forbidden => 403,
        AppErrorKind.NotFound => 404,
        AppErrorKind.Conflict => 409,
        _ => 422,
    };
    var title = char.ToUpperInvariant(ex.Code[0]) + ex.Code[1..].Replace('-', ' ');
    var problem = new ProblemDetails
    {
        Type = "https://mamaput.example/problems/" + ex.Code,
        Title = title,
        Status = status,
        Detail = ex.Message,
    };
    problem.Extensions["code"] = ex.Code;
    problem.Extensions["requestId"] = context.TraceIdentifier;
    if (ex.Details is not null)
    {
        problem.Extensions["errors"] = ex.Details;
    }
    context.Response.StatusCode = status;
    context.Response.ContentType = "application/problem+json";
    await context.Response.WriteAsJsonAsync(problem);
}
```

Read what the switch replaced: the validation list, the duplicate branch and the dish-$404$ branches now converge here — $400$ with `errors`, $422$ dish-name-taken, $404$ dish-not-found, all from `Kind`, `Code` and `Message` the service supplied. A kind the switch does not name falls to the `_` arm's $422$; six kinds are declared, so the table's completeness is checkable by eye against the enum.

**Done when** dish $99$ answers the $404$ problem, the duplicate answers $422$ dish-name-taken, and the bad dish answers $400$ invalid-request with its `errors` list — all through the one catch.

## Seeing the two shapes
<!-- bite: 2e537c6f-e034-4a4b-b914-5b090a982d72 -->

Both forms side by side: the envelope a client unwraps on success, the problem a client branches on by `code` on failure.

![The two answer shapes chosen once: success wraps its value in data with lists adding meta and a count, and failure is a problem details body with type, title, status, detail, code and requestId, validation failures adding an errors list, so the client checks the status then reads data or problem code](../../../images/aspnet2-envelope-problem.svg)

## Worked example 1: the pin after convergence
<!-- bite: 4754ac9a-2a91-4f4e-aa1b-92b50eb66830 -->

Throws, kinds and one translator declare no routes. Count the routing way over the same templates:

$$\begin{aligned}
\text{operations} &= 2 + 6 &&\text{root maps plus menu Map calls}
\\ \text{added by errors and shapes} &= 0 &&\text{translation is not declaration}
\\ \text{pin} &= \mathbf{8} &&\text{still } 5 \text{ reads and } 3 \text{ writes}
\end{aligned}$$

## Worked example 2: kinds become statuses
<!-- bite: 989d209f-0018-4248-834a-29490454cf30 -->

Trace three refusals from the service's throw to the wire:

1. **Dish $99$.** `svc.Get(99)` throws `not_found`, code `dish-not-found`, detail "Dish 99 was not found." The switch reads `NotFound` and answers $404$; the title derives as "Dish not found" from the code's own words.
2. **Duplicate name.** `Create` throws `rule_broken`, code `dish-name-taken`. The switch's fall-through arm answers $422$; title "Dish name taken".
3. **Bad dish.** The helper throws `invalid` with $2$ problems in `Details`. The switch answers $400$; the `errors` extension carries the list, field by field.

Kind tally across the three: $1$ not-found, $1$ rule-broken, $1$ invalid — the three kinds the running app raises today, out of the $6$ declared. Unauthenticated and forbidden are already spoken by the staff guard's future shape, and conflict waits for the data arc's clashes; the table carries all $6$ so no kind can be thrown unmapped.

## Seeing kinds become statuses
<!-- bite: 6a5a36a9-4193-4083-adda-6890a9428fcf -->

The whole translation table in one picture — services on the left speaking business words, statuses on the right, the handler between them the only place the two vocabularies meet.

![Services throw app errors in business words and one handler turns the kind into a status: invalid 400, unauthenticated 401, forbidden 403, not found 404, conflict 409 and rule broken 422, six kinds in all, with no status code appearing in the service](../../../images/aspnet2-kinds-status.svg)

## Worked example 3: the envelope, counted before it wraps
<!-- bite: 3b8b0694-3894-45ec-b622-50b78ad95349 -->

Apply the frozen shapes to the seed menu, on paper, before the next lesson wraps the successes: the list answer carries $3$ dishes, so its `meta` count reads $3$; specials carries $1$ dish (dish $2$ at $1200$), meta count $1$; the available list carries $2$, meta count $2$. Single-dish answers — get, create, patch — carry `data` with no `meta`, because there is no list fact to state. Total success answers in the frozen design: $5$ menu answers with data ($2$ lists, $3$ singles), $1$ empty DELETE, $2$ plain root answers — $5 + 1 + 2 = 8$ operations, the pin wearing its shapes.

## The C# in this lesson
<!-- bite: 279c9d86-d01b-41a3-942e-7b2fc9fdfdcc -->

1. **An enum as the kind vocabulary**: `AppErrorKind` lists the $6$ business categories once. A seventh kind added to the enum without a switch arm lands in the fall-through — visible, numbered, and impossible to miss in review.
2. **Factory methods on the exception**: `NotFound("Dish", 99)` builds code, kind and message from one pattern, so every missing-thing refusal in the app spells `dish-not-found` identically.
3. **`?? throw`**: Null-coalescing into a throw turns "absent" into the app error in one expression — `Get`'s whole body is the pattern.
4. **A switch expression for the table**: `ex.Kind switch { ... }` states the mapping as data. The handler reads as a table because it is one.
5. **Extensions on `ProblemDetails`**: `problem.Extensions["code"] = ...` adds the subject's fields beside the standard ones. The standard fields stay standard; the extensions are where the app's own vocabulary lives.

## Common pitfalls and traps
<!-- bite: 4038df4d-e1ed-4887-a10d-e1d70db8d8ef -->

1. **Status codes leaking into the service.** A `RuleBroken(422, ...)` factory or a status field on the exception re-couples rules to HTTP and breaks the layer rule from Structuring. Kinds in the service, statuses in the handler — the grep from Structuring's practice still applies, now to status literals.
2. **Branching on `title` or `detail` in clients.** Both are human sentences and will be reworded. The branchable field is `code`; the lesson's examples all carry one for exactly that reason.
3. **A kind with no table row.** Throwing a new kind before mapping it sends it to the fall-through $422$ — plausible-looking and wrong. Add the kind, the code and the switch arm in one change, and count the table against the enum ($6$ and $6$).
4. **Keeping the old bodies alive beside the new shape.** Deleting `ErrorBodies.cs` is part of the step, not tidiness: a surviving `{error}` body anywhere reintroduces the second dialect the shapes exist to kill.
5. **Expecting the envelope before it wraps.** Successes answer bare until the next lesson wraps them. A client written against `{data}` today reads `undefined` — the interim is named in step 1 so nobody mistakes it for the destination.
6. **Echoing request text into `detail`.** The not-found message carries the caller-supplied id, which is safe to repeat; a future refusal must not copy arbitrary client text into the problem. Details are the app's sentences, not the client's, echoed back.

## Check your understanding
<!-- bite: 6772650e-8aa5-4a53-a11e-5ed842387ff6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="482a6bf7" -->
   `MenuService.Get(99)` runs against the seed. What leaves the service?

   - [ ] `null`, for the endpoint to translate
   - [x] An `AppError` of kind `NotFound`, code `dish-not-found`, thrown
   - [ ] A $404$ `ProblemDetails`, built beside the rule

   <details><summary>Answer</summary>

   The throw. Absence became an app error at the service boundary; statuses are born only in the handler's switch.

   </details>

2. <!-- q: exact id="d6ff62dd" answer="422" -->
   A duplicate dish name throws kind `RuleBroken`. What status does the table give it?

   <details><summary>Answer</summary>

   $422$ — `RuleBroken` reads the switch's fall-through arm in step 4's table, the business-refusal status pinned in the validation arc.

   </details>

3. <!-- q: gap id="e23ee855" answers="errors" -->
   A validation failure's problem body carries the helper's list under the extension named `___`.

   <details><summary>Answer</summary>

   `errors` — the flat `{field, message}` list, added beside the standard fields from the app error's `Details`.

   </details>

4. <!-- q: mcq id="bfa51845" -->
   Which field may a client safely branch on across reworded messages?

   - [ ] `detail`
   - [ ] `title`
   - [x] `code`

   <details><summary>Answer</summary>

   `code`. It is the stable machine word (`dish-name-taken`); `title` and `detail` are human sentences the app may reword freely.

   </details>

5. <!-- q: open id="926bbb2f" -->
   Why does the switch live in the handler and not beside each throw site?

   <details><summary>Answer</summary>

   One table, read whole, is the API's failure contract: $6$ kinds to $6$ statuses, auditable in one place and changeable without hunting throw sites. Scattered mappings would let the same kind answer $422$ in one endpoint and $409$ in another, and the service would need HTTP knowledge to choose.

   </details>

6. <!-- q: exact id="3fec31ca" answer="6" -->
   Every problem body carries its standard fields plus `code` and `requestId`. How many fields ride on every problem, validation or not?

   <details><summary>Answer</summary>

   $6$: `type`, `title`, `status`, `detail`, `code` and `requestId`. The validation `errors` extension is the seventh field, added only when details exist — every other problem carries exactly these $6$.

   </details>

## Check your understanding: worked problems
<!-- bite: 9c080d25-1e73-4e6d-a0f8-4db6ab5a3c96 -->

1. <!-- q: exact id="3d68bc47" answer="404" -->
   `PATCH /menu/77` with a clean body reaches the service, which throws before merging. What status answers, and what is the code?

   <details><summary>Answer</summary>

   $404$, code `dish-not-found` — `Update` throws `NotFound` on the absent dish, and the word `77` rides in the detail sentence only.

   </details>

2. <!-- q: exact id="781ffb60" answer="3" -->
   The seed list answer wraps $3$ dishes. What does its `meta.count` read in the frozen shape?

   <details><summary>Answer</summary>

   $3$ — worked example 3's count: the list's length, stated in `meta` while the dishes ride in `data`.

   </details>

3. <!-- q: exact id="fdd33966" answer="409" -->
   A future clash throws kind `Conflict`, code `version-clash`. What status answers?

   <details><summary>Answer</summary>

   $409$ — the table's conflict row, declared now for the data arc's version clashes so the kind never arrives unmapped.

   </details>

4. <!-- q: open id="0cc0f575" -->
   A reviewer finds `Results.NotFound(new { error = "Dish not found" })` surviving in one handler. Name the rule it breaks and the repair.

   <details><summary>Answer</summary>

   It breaks the one-shape rule: a second failure dialect beside problem details, with no `code` to branch on. The repair is deletion of the branch — `svc.Get` already throws `not_found`, and the handler's one catch answers the standard problem. Grep for leftover `error =` bodies after the repair; the count must be $0$.

   </details>

## Practice — independent task
<!-- bite: 577fb522-d6c2-4330-b6a0-adcacd43267c -->

1. Close the rename hole from Validation 2's practice in the new vocabulary: `Update` throws `RuleBroken("dish-name-taken", ...)` when the merged name duplicates a *different* dish, and predict the status and code before running.
2. Break a service on purpose — make `List` throw `new Exception("oops-detail")` — and record exactly what the client sees and what the terminal shows. Restore the code afterwards.

**Done when** all three convergences answer through the one catch ($400$ with `errors`, $422$ dish-name-taken, $404$ dish-not-found), the rename duplicate refuses $422$, no `{error}` body survives anywhere, and the pin re-derives to $8$.

## Your project so far
<!-- bite: b2d521f7-45bb-456c-b184-dc205f71497d -->

```text
mama-put-api/
├── <project>.csproj          ← the template's one project file from lesson 001
├── Program.cs                ← 2 registrations; the outermost station maps AppError
│                                 kinds to problem details, then logger, staff guard
├── appsettings.json          ← template configuration, still untouched
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← Dish; NewDish (3 rules), DishChanges (2 rules) described
│       ├── MenuStore.cs      ← IMenuStore plus MenuStore: list, next id 4, the lock
│       ├── MenuService.cs    ← throws AppError kinds; no nulls, no statuses, no HTTP
│       └── MenuEndpoints.cs  ← thin calls: validate, ask, answer bare for one more lesson
├── Shared/
│   ├── Errors.cs             ← AppErrorKind (6), AppError, and its factories
│   └── Validation.cs         ← InputProblem, InputValidator (throws invalid app errors)
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore plus the specials test, no server
```

`ErrorBodies.cs` is gone and `Errors.cs` stands in its place — the file count holds at $9$ on the main track, the pin at $8$, and every failure now speaks one dialect.

## Tradeoffs, limits and extensions
<!-- bite: d882803e-684d-4d39-b704-8cf577c0817d -->

Problem details from the framework were chosen over a hand-rolled problem record, and the flat validation list over the field-grouped dictionary, because one handler should write one body shape with one reading rule — at the cost of extension fields whose flattening is the framework's serialisation behaviour, queued for the live check. Throwing kinds from services costs stack traces on expected refusals; the purchase is handlers too thin to mis-translate. The envelope's success wrap is deliberately deferred one lesson, so the failure convergence can be verified against bare successes before both shapes move at once.

## Before moving on
<!-- bite: 742ab1d4-eadd-40ed-9aaf-9c6b05dc9718 -->

Failures now converge: six kinds, one switch, one problem body with `code`, `errors` where they belong, and a request id already riding along. Two debts remain visible. Successes still answer bare, unwrapped, against the frozen envelope. And the handler is still Middleware's hand-written station, catching locally — binding failures from the framework do not pass through it at all, and unknown exceptions still borrow its temporary shape. One framework exception handler with three doors, the guard aligned to the same body, and every success in `{ data }` closes both debts next.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2: One Error Handler]]. Request IDs, one error handler with three doors, and `{ data }` on every success.

## Related
<!-- bite: 328eea59-f0f5-4901-9f5e-d4b91c090870 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]] — the problem list now carried as app-error details
- [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors 1 in Spring Boot]] — the sibling convergence behind an advice class
- [[backend/frameworks/express/02-the-core-backend/009-errors-1|Errors 1 in Express]] — the same kinds and envelope in the hand-wired subject

## About this lesson
<!-- bite: 61623328-e304-4d74-9ce5-13a8eb850066 -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so the `ProblemDetails` type and its extension serialisation under `WriteAsJsonAsync`, the switch-to-status mapping, and every problem body are what they should do, modelled in `scripts/diagrams/aspnet_batch2.py` (kinds $6$ to statuses $400, 401, 403, 404, 409, 422$; problem base fields $6$ in the picture's count; envelope counts $5 + 1 + 2 = 8$; pin $8$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues extension flattening and the title derivation among its first error-surface checks.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: one success shape, problem details, and business-word kinds.
- **Sources:** this stub's topic list (the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses), the index line for 010, and the Spring Boot and Express errors lessons read for this batch — with the ASP.NET divergence pinned in the open: the framework's `ProblemDetails` type filled uniformly, against Spring's hand-written problem record behind advice doors.
