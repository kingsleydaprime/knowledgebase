---
id: f6d769df-3a72-4294-bc35-03b02f4cf11d
---

# Routing

**Routing is how the app decides which declared endpoint should answer a request, by matching the request's method and path against the templates it declared.**

## Before you start
<!-- bite: eb5690dd-a6b1-44cd-8e22-2e5b19a40d96 -->

You should have the two-phase program from [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|002 — ASP.NET Core and the Pipeline]] running: `GET /` answering 200, `/suya` answering 404, and — if you did its practice — `GET /health` answering `ok`. If the health route is missing, add its one line now:

```csharp
app.MapGet("/health", () => "ok");
```

After this lesson you will be able to:

1. Declare the menu's routes for GET, POST, PATCH and DELETE, grouped under one `MapGroup`.
2. Read a dish id from a typed path slot, a filter from the query string, and new data from the body.
3. Answer each success with its right status — 200, 201 with a `Location`, 204 — and each missing dish with a handler 404.
4. Count the operations declared, classify them, and pin the total with arithmetic anyone can re-run.

## What routing is
<!-- bite: 7c3b2a10-9c47-4002-8702-bc41e16bde41 -->

[[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|Lesson 002]]'s app answered exactly one address. But Mama's customers need the whole menu, one dish by its number, and changes to both. So how does ASP.NET Core decide which declaration answers which request? `/menu` is the collection, `/menu/{dishId:int}` is one item of it, and the same path can mean "list it" or "add to it" depending on the method. In this lesson the menu gets all the jobs a resource needs, data is read from the three places a request carries it — path, query string and body — and every declaration is counted.

## Think of it like this
<!-- bite: 95680600-0577-4135-831b-ea0b343ada58 -->

Think of a post office with labelled pigeonholes. An envelope arrives with an address and an intention — deliver, collect, return — and the clerk drops it in the hole whose label matches both, or into the returns tray if none does. Nobody opens your envelope to guess which hole you meant.

**Where the analogy stops working.** One of our holes has a typed slot: the dish hole only accepts numbers. `/menu/specials` therefore never falls into the dish hole demanding a dish called "specials" — the slot itself refuses the text before any handler runs. That typed refusal, and the 404 it produces, is the first thing this lesson makes you predict.

## Where we stopped
<!-- bite: 378940c0-4910-4ed0-8644-470ebc188af5 -->

Remember [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]]? Two declarations answered two fixed addresses, and everything else met the pipeline's own 404. Mama's kitchen needs more than a welcome message:

1. See the whole menu, or only what is available today, or only today's specials.
2. See one dish, by its number.
3. Add a new dish — she has started selling ofada rice.
4. Change a dish — the price of beans went up again.
5. Remove a dish.

Five jobs on the menu, plus the two root answers already running. Each job is a route, and method plus path tell them apart.

## Terms used in routing
<!-- bite: 84b5951b-113d-4bf8-90ee-d2a465391fad -->

1. **Method**: This is also called the **HTTP verb**. It is the word at the front of a request saying what action the client wants: GET means "give me", POST means "create this", PATCH means "change part of this", DELETE means "remove this".
2. **Path template**: The declared shape of a path, like `/menu/{dishId:int}`. Trailing text after the domain must fit the template for the route to match.
3. **Route parameter**: A named slot in a template, written in braces. `{dishId}` is a slot; the request's text for that segment arrives bound to a handler parameter of the same name.
4. **Constraint**: A rule attached to a slot, written after a colon: `:int` accepts only int-shaped segment text. A constraint is a matching rule, not validation — text that fails it simply matches no route, which is why `/menu/abc` earns a 404 and not a 400.
5. **Query string**: The part after a `?` in an address, like `?available=true`. It carries optional extras that change how you get the resource, not which resource. Everything in a URL is text.
6. **Body**: The data a client sends inside the request, usually JSON, to create or change something. In a Minimal API handler, a complex-typed parameter is bound from the body by convention.
7. **Resource, collection, item**: A **resource** is one kind of thing the API is about — here, the menu. The **collection** path is `/menu`; an **item** path is `/menu/{dishId:int}`, one dish of it.
8. **Group**: A `MapGroup("/menu")` declaration that carries a shared prefix, so every call on the group writes its path relative to `/menu` instead of repeating it.

## The menu as a resource
<!-- bite: 8c58ff20-46e7-45de-9ca5-64129e870046 -->

Design the routes around the resource, not the action. One template for the collection, one literal for specials, one typed slot for an item — and the method says what to do. The two root routes from [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]] stand first, because they already exist and the count at the end of this lesson must include them:

| Method | Path template | What it does | Status on success |
|---|---|---|---|
| GET | `/` | welcome text | 200 OK |
| GET | `/health` | `ok` | 200 OK |
| GET | `/menu` | list dishes, optionally filtered | 200 OK |
| GET | `/menu/specials` | dishes under 1500 naira | 200 OK |
| GET | `/menu/{dishId:int}` | one dish | 200 OK |
| POST | `/menu` | add a dish | 201 Created |
| PATCH | `/menu/{dishId:int}` | change some fields | 200 OK |
| DELETE | `/menu/{dishId:int}` | remove a dish | 204 No Content |

Notice there is no `/addDish` or `/deleteDish`: the method already says "add" and "delete", so the path only says *what*. That is the REST style [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] explains properly; here we just use it, the same table the Express and Spring Boot subjects reach in their routing lessons.

One divergence from those siblings is pinned here, aloud. Their early dish ids are text (`"2"` in Express). Ours are integers from this lesson on, because the template above declares `{dishId:int}` — the slot and the id type are one decision, and changing either later would re-derive the pin in the open rather than drift.

## Seeing the menu as a resource
<!-- bite: 6229aa06-67e2-4290-aead-9e5ed092f943 -->

The same eight operations as a picture: two root reads, then three menu templates carrying six operations between them.

![The menu as a resource on the main track: GET / and GET /health as root reads, /menu holding GET list 200 and POST create 201, /menu/specials as one read, and /menu/{dishId:int} holding GET 200, PATCH 200 and DELETE 204 — 8 operations, 5 reads and 3 writes](../../../images/aspnet1-menu-resource.svg)

## Step 1: a place to keep the dishes
<!-- bite: 77ed0df0-fdd2-4f07-b9bd-8dc39a39c6f6 -->

No database yet — that arc starts at [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]]. For now, a list in memory does, kept beside the root declarations. In a top-level-statements file the type declarations go at the end of the file, after `Run()`; add the records there, and the data just above the builder lines:

```csharp
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/", () => "Mama Put is open!");
app.MapGet("/health", () => "ok");
```

```csharp
var dishes = new List<Dish>
{
    new(1, "Jollof rice", 1500, true),
    new(2, "Beans and plantain", 1200, true),
    new(3, "Pounded yam and egusi", 2500, false),
};
var nextId = 4;
```

```csharp
// at the very end of the file, after app.Run();
public record Dish(int Id, string Name, int PriceNaira, bool Available);
public record NewDish(string Name, int PriceNaira);
public record DishChanges(string? Name, int? PriceNaira, bool? Available);
```

The list resets on every restart, which is fine while learning. `DishChanges` fields are nullable — `string?` and so on — because a PATCH sends only the fields it changes, and "not sent" must be distinguishable from any sent value. That hole you can already see — nothing checks that a new dish's name is present or its price sane — is input validation's job later; keep the hole in mind and in the open.

**Done when** the file still runs your two root answers with the seed list declared and unused so far.

## Step 2: list the menu, with the available filter from the query
<!-- bite: 1c65a610-d5ca-4581-8e50-d8a64be91b0a -->

Create the group, then declare the collection route relative to it:

```csharp
var menu = app.MapGroup("/menu");

menu.MapGet("/", ([FromQuery] bool? available) =>
    available is null
        ? Results.Ok(dishes)
        : Results.Ok(dishes.Where(d => d.Available == available.Value)));
```

```bash
curl http://localhost:<printed-port>/menu
curl "http://localhost:<printed-port>/menu?available=true"
curl "http://localhost:<printed-port>/menu?available=false"
```

Predict each answer before running: no query gives all $3$ dishes; `available=true` gives dishes $1$ and $2$; `available=false` gives dish $3$ alone. The query value arrives as text and the framework binds it to the `bool?` parameter named `available` — `[FromQuery]` says in so many words that this parameter comes from the query string, instead of letting convention guess. Should the binding of `false` ever surprise you on your LTS line, that is a live check on this batch's list; the trace above is the contract this lesson promises.

**Done when** the three curls answer 3, 2 and 1 dishes respectively.

## Step 3: specials, and one dish by its typed slot
<!-- bite: ea31ee56-e398-4fb2-825a-22ae75ff3f6a -->

Declare the literal route and the typed route inside the same group:

```csharp
menu.MapGet("/specials", () => Results.Ok(dishes.Where(d => d.PriceNaira < 1500)));

menu.MapGet("/{dishId:int}", (int dishId) =>
{
    var dish = dishes.FirstOrDefault(d => d.Id == dishId);
    return dish is null
        ? Results.NotFound(new { error = "Dish not found" })
        : Results.Ok(dish);
});
```

```bash
curl http://localhost:<printed-port>/menu/specials
curl -i http://localhost:<printed-port>/menu/2
curl -i http://localhost:<printed-port>/menu/99
curl -i http://localhost:<printed-port>/menu/abc
```

Predict all four. Specials: dishes under 1500 naira — dish $2$ at 1200 alone, because dish $1$ costs exactly 1500 and "under" excludes its own boundary. `/menu/2`: the slot binds `2` as an `int`, the handler finds Beans and plantain, 200. `/menu/99`: the slot binds fine, the lookup finds nothing, and our handler answers its own 404 — a different journey from [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]]'s. `/menu/abc`: the `:int` constraint refuses the text, the template matches nothing, no handler runs, and the pipeline answers its 404. Two 404s, two journeys: route-matched-but-missing (ours) against no-route-at-all (the pipeline's).

**Done when** you can say, for each of the four, which journey answered — before running the curl that proves it.

## Step 4: add a dish from the body
<!-- bite: 35f22fc2-a6d8-4c40-b308-32ca64ddc0fb -->

```csharp
menu.MapPost("/", (NewDish input) =>
{
    var dish = new Dish(nextId++, input.Name, input.PriceNaira, true);
    dishes.Add(dish);
    return Results.Created($"/menu/{dish.Id}", dish);
});
```

```bash
curl -i -X POST http://localhost:<printed-port>/menu \
  -H "Content-Type: application/json" \
  -d '{"name":"Ofada rice","priceNaira":2000}'
```

The complex-typed parameter `input` is bound from the JSON body by convention. `nextId` starts at $4$, so the new dish takes id $4$ — read the increment as "use it, then count on", the way `nextId++` hands over the current value before adding one. The answer is **201 Created**, not 200, because something new now exists, and `Location: /menu/4` tells the client where to find it. The list has grown $3 \rightarrow 4$. There is the named hole again: send `{"priceNaira": "free"}` with no name and binding itself is the only gate today. Validation closes it at [[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|lesson 008]], not by wishful thinking here.

**Done when** the POST answers 201 with a `Location` header, and `GET /menu/4` returns the Ofada rice you just made.

## Step 5: change some fields, remove a dish
<!-- bite: 6c0ac0b1-dde2-48cc-b00a-3f56fa9378f4 -->

```csharp
menu.MapPatch("/{dishId:int}", (int dishId, DishChanges input) =>
{
    var index = dishes.FindIndex(d => d.Id == dishId);
    if (index == -1)
        return Results.NotFound(new { error = "Dish not found" });
    var dish = dishes[index];
    dishes[index] = dish with
    {
        Name = input.Name ?? dish.Name,
        PriceNaira = input.PriceNaira ?? dish.PriceNaira,
        Available = input.Available ?? dish.Available
    };
    return Results.Ok(dishes[index]);
});

menu.MapDelete("/{dishId:int}", (int dishId) =>
{
    var index = dishes.FindIndex(d => d.Id == dishId);
    if (index == -1)
        return Results.NotFound(new { error = "Dish not found" });
    dishes.RemoveAt(index);
    return Results.NoContent();
});
```

```bash
curl -X PATCH http://localhost:<printed-port>/menu/2 \
  -H "Content-Type: application/json" -d '{"priceNaira":1400}'
curl -i -X DELETE http://localhost:<printed-port>/menu/3
```

PATCH merges: `??` keeps the old field when the sent one is absent, so beans rises $1200 \rightarrow 1400$ naira and keeps its name. DELETE answers **204 No Content**: it worked, and there is nothing more to say — after removal the list holds $2$ dishes.

**Done when** PATCH changes the price and nothing else, DELETE answers 204, and both answer the handler 404 for dish 99.

## Step 6: count the operations, and pin the number
<!-- bite: 1e22087c-e083-4548-be7d-54447b324f0f -->

Now the habit this subject keeps for its whole life: count what you declared, classify the count, and pin it with arithmetic a reader can re-run. List every declaration in the file by template, counting one operation per method-and-template pair:

| Template | Operations on it | Running total |
|---|---|---|
| `/` | GET: $1$ | $1$ |
| `/health` | GET: $1$ | $1 + 1 = 2$ |
| `/menu` | GET, POST: $2$ | $2 + 2 = 4$ |
| `/menu/specials` | GET: $1$ | $4 + 1 = 5$ |
| `/menu/{dishId:int}` | GET, PATCH, DELETE: $3$ | $5 + 3 = 8$ |

**The pin: 8 operations**, on the main track. Classify it two more ways, because each classification will matter in a later arc. By method: GET $5$ (the two roots, list, specials, one dish), POST $1$, PATCH $1$, DELETE $1$ — and $5 + 1 + 1 + 1 = 8$. By effect: reads $5$, writes $3$, and $5 + 3 = 8$. By success status: $200$ six times (five GETs and the PATCH), $201$ once, $204$ once — $6 + 1 + 1 = 8$.

What the pin excludes, by name: the pipeline's no-route 404 is not an operation (nothing was declared), the template sample from [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]] was replaced and counts $0$, and documentation machinery does not exist in this project yet — when the OpenAPI arc arrives it will be excluded by name the same way, in its own lesson. When the route table changes, this arithmetic changes in the same change, or the pin is a rumour. Practice below adds three orders operations; a project that did it carries $8 + 3 = 11$, classified there.

## Worked example 1: deriving the pin
<!-- bite: 73ddac20-f822-4876-be78-17d10fceb694 -->

Formula first, as the standard requires. The pin is the sum over templates of the methods declared on each:

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId:int}` carries $3$. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates, in table order} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations}
\end{aligned}$$

Cross-check by effect, one line: $\text{reads} + \text{writes} = 5 + 3 = 8$. Two classifications agreeing is not redundancy; it is how a later reader catches a miscounted table.

## Seeing the pin counted
<!-- bite: 6a7badc9-55a7-4df2-86e2-db0bea6f42a3 -->

The derivation as a picture: the main-track sum, its classifications, and the practice project's larger sum under the same counting rule.

![Counting the operations before anyone pins them: the main track sums 1 + 1 + 2 + 1 + 3 over 5 templates to a pin of 8 operations, classified 5 reads and 3 writes and 6 answers of 200, 1 of 201 and 1 of 204, while the orders practice adds 3 operations for a pin of 11](../../../images/aspnet1-pin-counts.svg)

## Worked example 2: matching three paths
<!-- bite: 52ba53d2-a789-4b7f-b0ed-9a38261ea6d9 -->

Fresh seed, three requests. For each: does a template match, and if so which handler runs?

| Request | Segment test | Journey | Answer |
|---|---|---|---|
| `GET /menu/specials` | `specials` read literally; not int-shaped, so the slot never claims it | literal route's handler | 200, specials `[2]` |
| `GET /menu/2` | `2` is int-shaped: the slot binds `dishId = 2` | one-dish handler, dish found | 200, Beans and plantain |
| `GET /menu/abc` | `abc` is not int-shaped and equals no literal | no route: no handler runs | 404 from the pipeline |

The Express sibling needed route order to solve its specials problem, because its slot accepted any text. Here the `:int` constraint solves this case by shape before order is consulted — and step 3 declared specials first anyway, because readable order costs nothing and will matter the day a slot accepts text.

## Seeing the matching decided
<!-- bite: 67565394-8f63-4258-a64a-628f6dbd521d -->

The three journeys and the create that follows them, side by side. Look for the empty box: `/menu/abc` is the one with no handler in it.

![How three menu paths are decided: /menu/specials answered by its literal route because specials is not int-shaped, /menu/2 fitted to the dishId int slot reaching dish 2, /menu/abc fitting no template so the framework answers 404, and POST /menu creating dish 4 with 201 and Location /menu/4](../../../images/aspnet1-route-matching.svg)

## Worked example 3: the filter over the seed menu
<!-- bite: c01bca91-cb4d-4a07-8395-5a3c010c0bc4 -->

Seed, reset: dish $1$ Jollof rice 1500 available, dish $2$ Beans and plantain 1200 available, dish $3$ Pounded yam and egusi 2500 not available.

| Query | Test per dish | Kept ids | Count |
|---|---|---|---|
| *(absent)* | no test | $[1, 2, 3]$ | $3$ |
| `available=true` | `Available == true` | $[1, 2]$ | $2$ |
| `available=false` | `Available == false` | $[3]$ | $1$ |

Counts, one operation per line: absent keeps $3 - 0 = 3$; true drops dish $3$, keeping $3 - 1 = 2$; false keeps only the dropped one, $1$. The specials test from step 3 over the same seed: $1500 < 1500$ is false, $1200 < 1500$ is true, $2500 < 1500$ is false — kept $[2]$, count $1$. Boundary values are where slips live, so the boundary is the worked example.

## Worked example 4: create, change, remove — counted
<!-- bite: a7be7914-5796-465b-b828-dce65bbe4d1d -->

From the fresh seed, three operations in sequence:

1. **Create.** `nextId` is $4$. The new dish takes id $4$, then $\text{nextId} = 4 + 1 = 5$. List length: $3 + 1 = 4$. Answer work: $201$ with `Location: /menu/4` — the path is built from the id just taken, so it cannot point at the wrong dish.
2. **Change.** PATCH dish $2$ with `{"priceNaira":1400}`. Sent price $1400$ replaces $1200$; unsent name keeps "Beans and plantain" by the `??` rule; unsent available keeps `true`. Length unchanged: $4$.
3. **Remove.** DELETE dish $3$. Length: $4 - 1 = 3$. Answer work: $204$, no body — the changed state, not a copy of it, is the reply.

Each step changed exactly one thing — the count, the price, the membership — and the list after all three is $[1, 2, 4]$ at prices $1500, 1400, 2000$.

## The C# in this lesson
<!-- bite: e4349b2a-732a-4f7b-91c5-c61e2de95786 -->

1. **`record Dish(int Id, ...)`**: A record with a positional parameter list declares properties and value-style equality in one line. Records are this subject's shapes for data that travels — dishes, requests, changes.
2. **`string?`, `int?`, `bool?`**: The `?` makes a nullable type: the field may be absent, which is exactly what PATCH needs to tell "not sent" from "sent as a value".
3. **`dishes.Where(d => ...)`**: LINQ's filter: keep the items whose test passes. `FirstOrDefault` is its hunting cousin — first match, or a default (here, nothing) when no item passes.
4. **`dish with { ... }`**: A record copy with some fields replaced. The original dish value is untouched; the list slot receives the copy.
5. **`$"/menu/{dish.Id}"`**: String interpolation. The `$` switches on holes in braces, filled from the values named — the `Location` cannot drift from the id it points at.
6. **`new { error = "Dish not found" }`**: An anonymous type: a shape invented inline for one answer body. The unified error shape arrives in the errors arc; today an anonymous object is the honest temporary.

## Common pitfalls and traps
<!-- bite: 4f8a84ce-4f82-4b06-a85e-9cac75b2b9bf -->

1. **Calling the constraint validation.** `/menu/abc` matching nothing and earning 404 is the constraint doing matching work. Validation — refusing well-shaped but senseless input — is a later lesson's job, with its own status.
2. **Expecting `/menu/abc` to reach the handler.** No handler ran on that journey; there is nowhere to put a breakpoint that fires. If your debugging assumes the handler saw it, the trace in worked example 2 is the correction.
3. **Treating query text as already-typed values.** `available=true` arrives as text and is bound to `bool?` by the parameter you declared. Declare the type you mean, or convert on purpose — guessing at the text in the handler is the Express beginner trap wearing C# clothes.
4. **Answering 200 for everything.** Created is 201 with `Location`, removed is 204 empty, missing dish is the handler's 404. Clients branch on these; a flat 200 forces them to guess.
5. **Verbs in paths.** `/menu/delete/3` duplicates what DELETE already says. The template is the noun; the method is the verb.
6. **Declaring records above the top-level statements.** In this file shape, type declarations live at the end, after `Run()`. A record block pasted at the top is a compile error with a clear message — move it, do not fight it.

## Check your understanding
<!-- bite: d411f67c-93c7-4502-83c5-118fd906adfc -->

Try each one before you open the answer.

1. <!-- q: mcq id="d3d407cb" -->
   A client wants today's available dishes only. Which request fits?

   - [x] `GET /menu?available=true`
   - [ ] `GET /menu/available`
   - [ ] `POST /menu/filter` with `{ "available": true }`

   <details><summary>Answer</summary>

   The first: still the menu, filtered — the filter belongs in the query string, where the `bool? available` parameter picks it up.

   </details>

2. <!-- q: exact id="65136f96" answer="8" -->
   Count the main track by template: `/` $1$, `/health` $1$, `/menu` $2$, `/menu/specials` $1$, `/menu/{dishId:int}` $3$. What is the pin?

   <details><summary>Answer</summary>

   $1 + 1 + 2 + 1 + 3 = 8$ operations. The full derivation is worked example 1.

   </details>

3. <!-- q: exact id="809eaf2a" answer="201" -->
   `POST /menu` succeeds and dish 4 now exists. What status fits, and what header points at it?

   <details><summary>Answer</summary>

   $201$ Created, with `Location: /menu/4` — built from the id just taken, so it cannot point elsewhere.

   </details>

4. <!-- q: mcq id="a955fa0e" -->
   `GET /menu/abc` arrives. What happens?

   - [x] The `:int` constraint refuses the segment, no template matches, and the pipeline answers 404 with no handler running
   - [ ] The one-dish handler runs with `dishId` set to the text `"abc"` and answers its dish-not-found 404
   - [ ] Binding refuses the text with a 400 naming the parameter

   <details><summary>Answer</summary>

   The first. A constraint is a matching rule: `/menu/abc` matched nothing, unlike `/menu/99`, which matched and reached the handler.

   </details>

5. <!-- q: open id="5e0492fb" -->
   The one-dish handler answers dish 99 a 404, and `/menu/abc` also answers 404. Explain, in two sentences, why these are different journeys with the same status.

   <details><summary>Answer</summary>

   For 99 the template matched, the slot bound, and our handler looked, found nothing, and answered its own 404 body. For abc no template matched at all — the constraint refused the segment before any handler existed on that journey — so the pipeline itself answered, with no code of ours run.

   </details>

6. <!-- q: exact id="9413b6b4" answer="204" -->
   `DELETE /menu/3` succeeds. What status fits an answer with no body?

   <details><summary>Answer</summary>

   $204$ No Content: the removal worked, and the changed list — not a copy of it — is the reply.

   </details>

## Check your understanding: worked problems
<!-- bite: ed53a2c4-b57f-4807-bf9c-36fb2773b642 -->

1. <!-- q: exact id="7598fa7c" answer="1" -->
   Seed dishes cost 1500, 1200 and 2500 naira. Today's specials are the dishes under 1500 naira. How many specials are there, and which ids?

   <details><summary>Answer</summary>

   $1500 < 1500$ is false; $1200 < 1500$ is true; $2500 < 1500$ is false. Exactly $1$ special: dish $2$ alone. The boundary dish at exactly 1500 is this problem's trap.

   </details>

2. <!-- q: exact id="dd3eeb1c" answer="11" -->
   The main-track pin is $8$. A project adds `POST /orders`, `GET /orders/{orderId:int}` and `PATCH /orders/{orderId:int}/status`. What is its pin, re-derived?

   <details><summary>Answer</summary>

   $8 + 3 = 11$: eight main-track operations plus three orders operations, one per new method-and-template pair. Classification: $6$ reads and $5$ writes, since the orders additions split $1$ read and $2$ writes.

   </details>

3. <!-- q: exact id="b08ddd16" answer="2" -->
   A fresh menu holds dishes at prices 900, 1600, 1400 and 2000 naira, ids 5, 6, 7, 8, all available. How many dishes does `GET /menu/specials` return, specials being under 1500 naira?

   <details><summary>Answer</summary>

   $900 < 1500$ true; $1600 < 1500$ false; $1400 < 1500$ true; $2000 < 1500$ false. Kept: ids $5$ and $7$ — a count of $2$.

   </details>

4. <!-- q: open id="79a804ef" -->
   `GET /menu/7` and `GET /menu/seven` both arrive at an app whose templates are exactly this lesson's table. For each, name the journey and the status. Then say what one change to the template would do to both answers.

   <details><summary>Answer</summary>

   `/menu/7`: slot binds $7$, handler runs, dish found or handler-404 — not a pipeline 404 either way. `/menu/seven`: constraint refuses, no template matches, pipeline 404. Dropping `:int` to a bare `{dishId}` slot would let `seven` reach the handler as text to fail against — changing both the journey and the type story, which is why this subject pins `:int` with its integer ids in the open.

   </details>

## Practice — independent task
<!-- bite: e44f7d25-0e36-4619-89b4-81e09864e64b -->

Mama Put needs orders. Add a second list above the builder lines, `var orders = new List<Order>();` with its own `nextOrderId = 1` and an `Order` record at the end (`int Id, int DishId, int Quantity, string Status`), declare its routes after the menu group, and add:

1. `POST /orders` with a body like `{"dishId":1,"quantity":2}`. Answer 201 with the new order — `id`, `dishId`, `quantity`, `status: "pending"` — and a `Location` of `/orders/<id>`.
2. `GET /orders/{orderId:int}` returns one order, or the handler 404.
3. `PATCH /orders/{orderId:int}/status` with `{"status":"ready"}` changes the status.

Edge case: ordering a dish that does not exist (try dishId 99) must answer the handler 404 and create nothing.

**Done when** you can create an order with curl, fetch it, mark it ready, fetch it again to see `ready`, and state your project's pin re-derived: $8 + 3 = 11$ operations, $6$ reads and $5$ writes.

## Your project so far
<!-- bite: 29ec8f45-e07a-4b2a-b6d0-e0706d78db3f -->

```text
mama-put-api/
├── <project>.csproj     ← the template's one project file from lesson 001
├── Program.cs           ← everything: seed list, root routes, the /menu MapGroup with 6 menu
│                            operations, the Dish/NewDish/DishChanges records at the end of file,
│                            and — if you did the Practice — the orders list and its 3 operations
└── appsettings.json     ← template configuration, still untouched
```

Main-track files: still the same three. What grew is the inside of `Program.cs` — which is precisely the complaint the style and structuring lessons take up next.

## Tradeoffs, limits and extensions
<!-- bite: e2fe4905-2427-489d-940d-e2c65672db4d -->

Integer ids bought the typed slot and its clean specials story, at the cost of a divergence from the text-id siblings that must be carried consciously: when the Postgres arc assigns database ids, any type change is a route-table change whose pin is re-derived, not a silent edit. The in-memory list bought zero setup, at the cost of forgetting everything on restart and of a shared list whose thread story this batch has not yet earned — the structuring lesson gives the store a lock, and the data lessons replace the list entirely. The specials rule, "under 1500", is Mama's current wish frozen in code; the day she means "under 1500, available only", the service layer — not the route — is where that sentence changes.

## Before moving on
<!-- bite: 53e08458-3951-43d7-9cc4-c6b5841d67fc -->

You can now declare a resource's routes, read the path slot, the query and the body in their proper places, answer with the right statuses, and pin the count: **8 operations on the main track ($5$ reads $+$ $3$ writes), 11 in a practice-complete project**, with both classifications stated.

But look at the file. Every menu declaration is still a line in one program, and nothing so far says whether this subject's apps declare endpoints as handler lambdas on the app or as controller actions in classes — the two styles ASP.NET Core genuinely offers its own. Choosing between them, in the open, is next.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/004-minimal-apis-and-mvc|004 — Minimal APIs and MVC]]. Same pipeline, same pin either way; the difference is how an endpoint is declared, and this subject picks one main style aloud.

## Related
<!-- bite: 86d3c972-984a-462b-958a-78105f28ad06 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — the design ideas behind these routes
- [[backend/frameworks/express/02-the-core-backend/003-routing|Routing in Express]] — the same menu table where ids are text and order does the specials work
- [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Routing in Spring Boot]] — the same table where conversion refuses for you

## About this lesson
<!-- bite: 4950a727-924a-4963-b436-f03ab885dac3 -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so the `MapGroup` regrouping, every binding, both 404 journeys, the status answers and the JSON field casing are what they should do, modelled in `scripts/diagrams/aspnet_batch1.py` (pin $1+1+2+1+3=8$ with classifications $5{+}3$, $6{\times}200{+}1{\times}201{+}1{\times}204$, and $11$ with orders; specials $[2]$; filter counts $3/2/1$; create id $4$; patch merge; delete $3\to2$) — asserted there before drawing, not observed framework behaviour. LIVE entry 167 queues first: template `using` lines, the `[FromQuery]` lambda parameter, `Results.Created/NoContent` spellings, literal-vs-typed matching, and the `abc` no-route journey.
- **Level:** Beginner. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: the menu resource over an in-memory list, operation pin derived and classified in-lesson.
- **Sources:** this stub's topic list (resources, methods, parameters, bodies, statuses, grouping), the index's route-constraint carrying point ($\{id:int\}$ gives a 404, not a 400), the Express and Spring Boot routing lessons for the shared menu table, and this subject's earlier reference fragments for the `Results.*` declaration shapes.
