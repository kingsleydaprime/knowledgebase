---
id: 7ae59719-dacc-45ed-bbc9-2e276d6ebef8
---

# Input Validation 2: Checking Every Request

**Checking a request means running each piece of it through its description before the handler does anything else, and stopping if any piece fails.**

## Before you start
<!-- bite: b4f45744-b9f3-4782-9b77-5a35056fe135 -->

You should have the described records from [[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|008 — Input Validation 1: Describing Good Input]]: `NewDish` with $3$ rules, `DishChanges` with $2$, unknown fields stripped at binding, and the pin at $8$. The bad dish `{"name":"","priceNaira":0}` still stores at this point — descriptions run nowhere.

After this lesson you will be able to:

1. Run one helper at the body door of every write, collecting all problems instead of stopping at the first.
2. Answer every door failure $400$ with the full problem list, and say which failures never reach the helper.
3. Tell a validation refusal ($400$) from a business refusal ($422$) and a missing dish ($404$) with cases.

## What checking a request means
<!-- bite: 93c82d65-08ce-4d85-bd9f-112252515bdd -->

For a write, the piece that carries rules is the body record.

One helper runs the record's attributes, gathers *every* problem into a list, and throws that list at the door; nothing downstream runs on a refused request. Text that cannot even bind — `"free"` for an integer price, `maybe` for the query flag — is refused earlier still, by the framework, before any record exists to check. Both refusals answer $400$; they are different moments, and the helper owns only one of them.

## Think of it like this
<!-- bite: 4182dc30-2c60-4721-a3be-b2c7e93b6432 -->

Think of the till pad from the last lesson getting its checker. The checker reads the whole ticket, marks every rule it breaks — no name *and* zero price, both marked in one pass — and sends the ticket back with the marks showing. The cook never sees a marked ticket, and the customer fixes everything in one trip instead of discovering one problem per retry.

**Where the analogy stops working.** A checker can only mark tickets that were written in a readable hand. `priceNaira: "free"` is not a bad ticket but an unreadable one; the framework refuses it before the checker is even called, which is why the door has more than one moment.

## Where we stopped
<!-- bite: 17ab8a6d-542d-40fd-8979-1ead974af4b5 -->

Five rules describe good input and enforce nothing. The proof is one curl away: `POST /menu` with `{"name":"","priceNaira":0}` and the staff key creates a nameless dish at $0$ naira, the menu growing $3 \to 4$ on a fresh seed. Restarting clears it, which is the only reason the experiment is cheap. Enforcement belongs at exactly one place — the door, before the service — so that the service keeps trusting its records and every current and future write inherits the same check.

## Terms used in this lesson
<!-- bite: b06d2781-d990-4c90-ba76-9cfb49f008ed -->

1. **Helper**: The one function that runs a record's description and collects its problems. Every write calls the same helper; the rules still live on the records.
2. **Problem list**: Every broken rule on one request, as field-and-message pairs — `name` is required, `priceNaira` must be greater than $0$. The door answers with the whole list, never just the first failure.
3. **Binding failure**: Request text that cannot become its declared type (`"free"` into an `int`, `maybe` into a `bool?`, broken JSON). Refused by the framework before binding completes; the helper runs $0$ times on such requests.
4. **Business rule**: A house rule no record can state, because answering needs knowledge beyond the request — this lesson's example is the menu already listing that name. Well-formed input that breaks one answers $422$.
5. **Door**: The moment a request is checked, before the service runs. The door has three moments in this app — binding, description-checking, business — and each refusal says which moment refused it, by its status.

## Pinning the door status, out loud
<!-- bite: 782f5a28-73b8-435d-970d-2b9a399b3e88 -->

Every door failure answers **$400$**, and business rules answer **$422$** — the same split the Express, Flask and Spring siblings pin, chosen here against two native temptations. The first temptation is to let each hosting style speak its default: controller-style automatic validation answers $400$ with a `ValidationProblemDetails` body, while some frameworks (FastAPI's native $422$ for validation is the famous case) fold malformed input into $422$. One API, one dialect: the subject pins $400$ for "the request itself is not usable" whether the framework refused it at binding or the helper refused it at the description, because a client reading $400$ learns one sentence — fix the request you sent. The second temptation is to reserve $422$ for validation too, as "processed but unusable" stretched thin; refused, because then $422$ stops meaning the interesting thing: *the request was fine, and the answer is no, for a house reason* — the duplicate dish name, the finished dish, the oversized order. $404$ keeps its own meaning beside both: the thing does not exist.

## Step 1: one helper that collects every problem
<!-- bite: 47f2d974-23a3-48b9-985c-ca8d4a0c3ab7 -->

`Shared/Validation.cs` holds the problem shape, the exception that carries the list, and the helper that runs a record's attributes through the framework's built-in `Validator`:

```csharp
using System.ComponentModel.DataAnnotations;

namespace MamaPutApi.Shared;

public sealed record InputProblem(string Field, string Message);

public sealed class InputValidationException : Exception
{
    public IReadOnlyList<InputProblem> Problems { get; }

    public InputValidationException(IReadOnlyList<InputProblem> problems)
        : base("The request is not valid.") => Problems = problems;
}

public static class InputValidator
{
    public static void Validate(object instance)
    {
        var results = new List<ValidationResult>();
        var valid = Validator.TryValidateObject(
            instance, new ValidationContext(instance), results,
            validateAllProperties: true);
        if (!valid)
        {
            throw new InputValidationException(results.Select(r => new InputProblem(
                r.MemberNames.FirstOrDefault() ?? "",
                r.ErrorMessage ?? "Invalid value")).ToList());
        }
    }
}
```

`validateAllProperties: true` is the line that makes the list complete: the validator runs every attribute and returns every failure, instead of stopping at the first field. A whitespace-only name fails the required rule as the helper reads it — required means present *and* non-blank — which is the reading pinned in the previous lesson. The pattern is the sibling pattern in C# dress: zod's `safeParse` issues and Pydantic's error list are the same "everything at once" answer, here produced by attributes the records already carry.

**Done when** `InputValidator.Validate(badDish)` collects $2$ problems for `{"name":"","priceNaira":0}` and $0$ — no throw — for the clean dish.

## Step 2: call it at every body door
<!-- bite: be1edee9-3359-4faf-a8fb-54f755cccd8c -->

The two writes that carry bodies call the helper as their first statement, before the service is touched:

```csharp
menu.MapPost("/", (MenuService svc, NewDish input) =>
{
    InputValidator.Validate(input);
    var dish = svc.Create(input);
    return dish is null
        ? Results.Problem(
            detail: "A dish with this name is already on the menu.",
            title: "Dish name taken",
            statusCode: 422,
            type: "https://mamaput.example/problems/dish-name-taken")
        : Results.Created($"/menu/{dish.Id}", dish);
});

menu.MapPatch("/{dishId:int}", (int dishId, MenuService svc, DishChanges input) =>
{
    InputValidator.Validate(input);
    return svc.Update(dishId, input) is { } dish
        ? Results.Ok(dish)
        : Results.NotFound(ErrorBodies.DishNotFound());
});
```

Reads need no call: the query flag and route slot are coercion, handled before handlers exist, and there is no record to describe-check. `Results.Problem(...)` in the create handler is the business door's interim answer — step 4.

**Done when** a bad create throws before the service runs (menu count unchanged) and a clean create still answers $201$.

## Step 3: the station answers 400 with the whole list
<!-- bite: df2f8c87-3d2e-4743-8d0c-8c92c8c8405e -->

The thrown list must become the $400$ answer. Middleware's outermost station gains one named catch above its catch-all, writing the problem-details shape the error lessons will standardise:

```csharp
app.Use(async (context, next) =>
{
    try
    {
        await next(context);
    }
    catch (InputValidationException ex) when (!context.Response.HasStarted)
    {
        var problem = new ProblemDetails
        {
            Type = "https://mamaput.example/problems/invalid-request",
            Title = "Invalid request",
            Status = 400,
            Detail = "The request is not valid.",
        };
        problem.Extensions["code"] = "invalid-request";
        problem.Extensions["errors"] = ex.Problems;
        problem.Extensions["requestId"] = context.TraceIdentifier;
        context.Response.StatusCode = 400;
        context.Response.ContentType = "application/problem+json";
        await context.Response.WriteAsJsonAsync(problem);
    }
    catch (Exception)
    {
        // the catch-all from Middleware, unchanged: 500, one temporary shape
    }
});
```

Three details carry weight. The named catch sits *above* the catch-all, because a `catch (Exception)` first would swallow the validation list into a $500$. The `errors` extension rides inside the problem body, so the client receives the helper's list whole — both problems, one answer. And the response-started guard from Middleware still rules: a failure after streaming began cannot be rewritten, so that journey falls through to the catch-all's rethrow behaviour rather than writing a second body.

**Done when** the bad dish answers $400$ naming `name` and `priceNaira`, the menu count is untouched, and a clean dish still answers $201$.

## Step 4: the business line — a duplicate name is 422
<!-- bite: 4a14eca9-9a8b-4341-b29a-8808c642daff -->

The remaining refusal is not malformed at all. `POST /menu` with `{"name":"jollof RICE","priceNaira":1800}` passes every described rule — present name, sane price — and breaks a house rule: the menu already lists Jollof rice. The check lives in the service, where menu knowledge lives, comparing trimmed names case-insensitively and answering with the `null` absence the endpoints already translate:

```csharp
public Dish? Create(NewDish input)
{
    var taken = _store.List().Any(d =>
        string.Equals(d.Name.Trim(), input.Name.Trim(), StringComparison.OrdinalIgnoreCase));
    return taken ? null : _store.Create(input);
}
```

The create handler's `dish is null` branch (step 2) turns that absence into the $422$ problem above. The rule covers creation only in this shape — renaming a dish onto another's name through PATCH is the practice's problem to close — and the $422$ body is interim: the error lessons replace the branch with a thrown app error mapped in one place.

**Done when** the duplicate answers $422$, the clean dish answers $201$ with the next id, and `GET /menu/99` still answers $404$ — three statuses, three meanings.

## Seeing the helper at the door
<!-- bite: d4b512eb-3825-42dc-9f7d-2d3f416dc783 -->

One request through the helper: binding first, then every rule collected into one list, then either the $400$ with both problems or a trusted record reaching the service.

![One validation helper at the body door: a body that cannot bind, such as price text free, is refused 400 before the helper runs, a bound bad dish with empty name and price 0 collects 2 problems and answers 400 listing both with the service visited 0 times, and a clean dish collects 0 problems and reaches the service once](../../../images/aspnet2-validation-helper.svg)

## Worked example 1: the pin after checking
<!-- bite: ff7cb0db-5542-4848-be6e-cf969e1a0825 -->

A helper and a catch declare no routes. Count the routing way over the unchanged templates:

$$\begin{aligned}
\text{operations} &= 2 + 6 &&\text{root maps plus menu Map calls}
\\ \text{added by the helper and catch} &= 0 &&\text{checking guards answers, it declares none}
\\ \text{pin} &= \mathbf{8} &&\text{still } 5 \text{ reads and } 3 \text{ writes}
\end{aligned}$$

## Worked example 2: five cases through three door moments
<!-- bite: 19924ddb-707e-4cda-a1fa-f9c18d27c2db -->

Put five requests against the door, in check order:

1. `{"name":"","priceNaira":0}` binds, then fails $2$ rules. The helper runs, the service runs $0$ times, the answer is $400$ listing `name` and `priceNaira`.
2. `{"name":"Ofada rice","priceNaira":"free"}` never binds — `"free"` is not an integer. The helper runs $0$ times; the framework refuses at binding, $400$.
3. `{"name":"Ofada rice","priceNaira":2000}` binds and passes $0$ problems. The service runs once; $201$ with id $4$ on a fresh seed.
4. `{"name":"jollof RICE","priceNaira":1800}` passes the description and breaks the house rule. $422$, dish-name-taken.
5. `GET /menu?available=maybe` never binds the query flag. The handler runs $0$ times; $400$ at coercion.

Door-status tally for the five: $400$ three times (cases $1$, $2$, $5$ — two different moments wearing one status), $422$ once, $201$ once. The helper owns exactly one of the three $400$s; a design that credits it with all three will misdebug the other two.

## Seeing which status
<!-- bite: 920d23c5-85cc-4bc3-b981-580b40cc17c8 -->

The status line as one picture: the shape of the request decides the status, and the business decides only the middle row.

![The line between validation and business rules: an empty name with price 0 answers 400 listing 2 problems, unbindable text such as price free or available maybe answers 400 at binding, a well-formed duplicate name Jollof rice answers 422 as a business rule, and dish 99 answers 404 because it does not exist](../../../images/aspnet2-status-line.svg)

## Worked example 3: the duplicate, counted
<!-- bite: 219aba75-1912-4788-9cfd-4158091ffc38 -->

Seed names, normalised by trim and case-folding: `jollof rice`, `beans and plantain`, `pounded yam and egusi` — $3$ names. The incoming `jollof RICE` normalises to `jollof rice`, which matches $1$ of the $3$. Rule verdict: taken, so the service answers absence and the endpoint answers $422$. Menu count after: still $3$ — a refusal creates nothing, exactly as a $400$ creates nothing, though for the opposite reason. A genuinely new name, `Ofada rice`, matches $0$ of $3$ and creates dish $4$: count $3 \to 4$, the one case in this lesson where a write grows the menu.

## The C# in this lesson
<!-- bite: 7e6042b3-c1cc-496b-8420-1a990383c12c -->

1. **`Validator.TryValidateObject(..., validateAllProperties: true)`**: Runs every attribute on the instance and collects every failure. The `true` is the difference between a complete list and a first-error-only answer.
2. **Throwing the list**: `InputValidationException` carries `IReadOnlyList<InputProblem>` so the station can write the whole list without re-running anything. The throw unwinds past the handler to the one catcher.
3. **A named catch above the catch-all**: Specificity is order here — the validation catch must precede `catch (Exception)`, or the catch-all's $500$ swallows the $400$.
4. **`Results.Problem(statusCode: 422, ...)`**: The framework's problem-details result for the one interim business answer. Named arguments keep type, title and status visibly separate.
5. **`OrdinalIgnoreCase`**: The duplicate comparison's case rule, named at the call site. Trimming both sides first makes `" jollof rice "` and `"Jollof rice"` the same dish name, because the menu reader would say they are.

## Common pitfalls and traps
<!-- bite: 0eb95628-a878-45ee-81f4-86e542410c5c -->

1. **Crediting the helper with binding failures.** `"free"` into an `int` and `maybe` into a `bool?` fail before a record exists; the helper runs $0$ times. Debugging a $400$ starts by asking which moment refused it.
2. **Stopping at the first problem.** A validator configured to fail fast would answer the bad dish with only `name`, forcing a second round trip for `priceNaira`. Collect-all is the door's contract: $2$ problems, $1$ answer.
3. **Checking in the service instead of at the door.** Rules enforced after the service starts run once per service method and are forgotten by the next caller. The helper at the handler keeps one door for every entry path — including tomorrow's second caller.
4. **Answering business refusals with $400$.** A duplicate name is a well-formed request the house refuses; $400$ would tell the client its code sent garbage, which is false and teaches it to ignore the distinction. $422$ exists for exactly this row of the table.
5. **Letting the catch-all swallow the list.** Order the catches specific-first, or `InputValidationException` becomes a $500$ and clients lose the one thing the helper exists to give them.
6. **Comparing names raw.** Case-sensitive equality lets `jollof RICE` duplicate `Jollof rice` past the rule. Normalise — trim, then ignore case — where the rule reads names, never by mutating the stored dish.

## Check your understanding
<!-- bite: 89943c36-3a7f-4757-9215-40a640f72069 -->

Try each one before you open the answer.

1. <!-- q: mcq id="18c5d5fc" -->
   `{"name":"","priceNaira":0}` reaches the app. What answers, and what runs?

   - [x] $400$ listing both problems; the helper runs, the service runs $0$ times
   - [ ] $422$ for the zero price; the service runs once
   - [ ] $201$; the binder strips both bad fields

   <details><summary>Answer</summary>

   The first. The body binds (both fields are the right JSON kinds), the helper collects $2$ problems, and the station answers $400$ before the service is touched.

   </details>

2. <!-- q: exact id="1b4c9a32" answer="2" -->
   `PATCH /menu/2` sends `{"name":"","priceNaira":0}`. How many problems does the helper collect?

   <details><summary>Answer</summary>

   $2$ — the length rule fails on the empty name (present-but-empty is not absent), and the range rule fails on $0$.

   </details>

3. <!-- q: gap id="e28d9a6c" answers="Validate" -->
   The endpoint's first statement on a write is `InputValidator.___(input)`.

   <details><summary>Answer</summary>

   `Validate`. One call, first line, before the service — the same door for both body-carrying writes.

   </details>

4. <!-- q: mcq id="7094e0ca" -->
   A create sends `"priceNaira":"free"`. Why does the helper not run?

   - [ ] The helper skips string prices
   - [x] Binding refuses the text before a `NewDish` exists to check
   - [ ] The staff guard answers first

   <details><summary>Answer</summary>

   Binding. `"free"` cannot become an `int`, so no record reaches the handler — a coercion failure, answered $400$ at an earlier door moment.

   </details>

5. <!-- q: open id="28a35d1f" -->
   Why does the duplicate-name refusal answer $422$ while the zero price answers $400$?

   <details><summary>Answer</summary>

   The zero price breaks the record's printed description — the request itself is unusable, $400$. The duplicate name satisfies every described rule and breaks a house rule that needs menu knowledge to answer; $422$ says the request was fine and the answer is no. The status carries the reason's kind, not just its existence.

   </details>

6. <!-- q: exact id="1b2e277a" answer="422" -->
   `POST /menu` sends `{"name":"JOLLOF RICE","priceNaira":1800}` against the seed menu. What status answers?

   <details><summary>Answer</summary>

   $422$: well-formed, description-clean, and a duplicate by the trimmed case-insensitive comparison — dish-name-taken.

   </details>

## Check your understanding: worked problems
<!-- bite: 44d69abc-20e9-49a6-90e3-951536a88d92 -->

1. <!-- q: exact id="97909c99" answer="2" -->
   A create sends a name of three spaces and `priceNaira` $-5$. How many problems are listed?

   <details><summary>Answer</summary>

   $2$: the name is blank as the helper reads required (whitespace-only counts as absent), and $-5$ fails the positive range. The list names both in one answer.

   </details>

2. <!-- q: exact id="7a810038" answer="0" -->
   A PATCH sends only `available` set to `false`. How many problems?

   <details><summary>Answer</summary>

   $0$: absent name and price pass their optional rules (absent is not a failure), and `false` is a good boolean. The change proceeds to the service.

   </details>

3. <!-- q: exact id="76d7a779" answer="422" -->
   The seed menu lists "Pounded yam and egusi". A create sends `"pounded YAM and EGUSI"` at $2600$ naira. What status answers?

   <details><summary>Answer</summary>

   $422$: the description passes (name present, price positive), and the trimmed case-insensitive comparison finds the duplicate — a business refusal, not a validation one.

   </details>

4. <!-- q: open id="5594ab08" -->
   Three requests fail at the door: unclosed JSON on a create, `available=maybe` on the list, and `{"name":"","priceNaira":0}` on a create. Name each refusal's moment and status.

   <details><summary>Answer</summary>

   Unclosed JSON and `maybe` are binding failures — no typed value exists, the helper runs $0$ times, both answer $400$ from the framework's moment. The bad dish binds cleanly and fails $2$ described rules; the helper runs and the station answers $400$ listing both. Three refusals, two moments, one status — the door counting of worked example 2.

   </details>

## Practice — independent task
<!-- bite: f3875d0e-2964-4f0d-bbe5-4684d4e37c96 -->

1. Close the rename hole the create rule left open: a PATCH that renames dish $2$ to `"Jollof rice"` must refuse the same way. Decide where the check lives (the service's `Update`, comparing against the *other* dishes), and predict the status before running.
2. Send the three door moments from worked example 2 plus the duplicate, and record each status and problem count against the predictions.

**Done when** the bad dish answers $400$ with both problems and the menu count untouched, the duplicate answers $422$, a missing dish still answers $404$, the rename duplicate refuses $422$ in your shape, and the pin re-derives to $8$.

## Your project so far
<!-- bite: 5fcaba6d-c5fa-4199-86cf-0b502ca1f852 -->

```text
mama-put-api/
├── <project>.csproj          ← the template's one project file from lesson 001
├── Program.cs                ← 2 registrations; the outermost station now answers the
│                                 $400 problem list, then logger, staff guard; 2 root
│                                 declarations, MapMenuEndpoints(app), Run()
├── appsettings.json          ← template configuration, still untouched
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← Dish; NewDish (3 rules), DishChanges (2 rules) described
│       ├── MenuStore.cs      ← IMenuStore plus MenuStore: list, next id 4 (Create), the lock
│       ├── MenuService.cs    ← rules over IMenuStore, plus the duplicate-name check on create
│       └── MenuEndpoints.cs  ← Validate first on both writes; duplicate answers interim 422
├── Shared/
│   ├── ErrorBodies.cs        ← DishNotFound(): the temporary body, soon replaced
│   └── Validation.cs         ← InputProblem, InputValidationException, InputValidator
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore plus the specials test, no server
```

Validation.cs is the ninth file on the main track; operations stay pinned at $8$, because the helper guards answers rather than declaring them.

## Tradeoffs, limits and extensions
<!-- bite: 4ec17e1f-45df-4c80-b886-3055593df392 -->

Collected-all problems at one door were chosen over fail-fast checks and over per-handler ad hoc answers, at the cost of an exception type and a station catch that the error lessons will fold into one handler. The $400$/$422$ line is a subject pin, argued against the native defaults of other frameworks, because a status that carries the refusal's *kind* teaches clients what to fix: their request, or their expectation. The duplicate-name rule is deliberately narrow — create-only, name-only — stated as a limit and handed to Practice, rather than grown silently into a general uniqueness system.

## Before moving on
<!-- bite: 92fcf137-ee25-4f21-92b2-bfa580437816 -->

Every write now passes the description before the service runs: $2$ problems listed in one $400$, binding failures refused earlier at the same status, a duplicate name refused $422$ for a house reason, and a missing dish still $404$. The shapes, though, are still improvised per refusal — an `errors` extension here, an interim `Results.Problem` there, the old `{error}` bodies everywhere else. One success shape and one error shape, with services speaking in business-word kinds, replaces the improvisation next.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1: One Shape, in Business Words]]. The `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses.

## Related
<!-- bite: c5f1f33c-5ea8-4845-872e-b36a510adcb2 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|008 — Input Validation 1: Describing Good Input]] — the five rules this helper runs
- [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Input Validation 2 in Spring Boot]] — the same three door moments behind an advice class
- [[backend/frameworks/express/02-the-core-backend/008-validation-2|Input Validation 2 in Express]] — the helper-and-400 pattern in the sibling subjects

## About this lesson
<!-- bite: c7409b81-e0ae-4599-a3b0-158fb7237dab -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so `Validator.TryValidateObject` with all-properties, the station's `ProblemDetails` writing (extension flattening under `WriteAsJsonAsync`), the framework's binding-refusal bodies, and `Results.Problem` are what they should do, modelled in `scripts/diagrams/aspnet_batch2.py` (bad dish $2$ problems; five door cases tally $3 \times 400$, $1 \times 422$, $1 \times 201$; duplicate normalises to a seed match; pin $8$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the validator semantics (whitespace-only name, collect-all) and the binding moments first among this lesson's risks.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: one helper at every door, the $400$ list, and the $400$/$422$ line.
- **Sources:** this stub's topic list (one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422)), the index line for 009, and the Spring Boot and Express validation lessons read for this batch — with the ASP.NET divergence pinned in the open: framework binding moments kept distinct from the description check, and the siblings' $400$/$422$ split adopted over native alternatives, with reasons.
