---
id: 113ac0f5-ac06-4949-84ef-28726c3c5d22
---

# Minimal APIs and MVC

**Every endpoint in ASP.NET Core can be written in two styles, and a project is easier to read when it picks one.**

## Before you start
<!-- bite: a5ab8111-784b-40f3-b6c1-0b57508bfd4a -->

You should have the menu routes from [[backend/frameworks/aspnet-core/02-the-core-backend/003-routing|003 — Routing]] working in `Program.cs`: the `/menu` group answering its six operations, the two root reads, and your pin at $8$ on the main track ($11$ if you did the orders practice, whose lines carry over unchanged through this lesson).

After this lesson you will be able to:

1. Say what Minimal APIs and MVC each are, and name what they share underneath.
2. Read the same one-dish endpoint declared in both styles, and count the lines each fragment costs as printed.
3. State this subject's style decision and the index-supported reasons for it, aloud.
4. Re-derive the operation pin under either style and show it does not move.

## What the two styles are
<!-- bite: a645dc17-b6c9-4acf-aafc-65390dddd6ed -->

Routing left every menu declaration as a call on the app, written inline in one program. That is the first style, the **Minimal API**: you declare an endpoint where you stand, as a call like `menu.MapGet("/{dishId:int}", handler)`. The second style is the **MVC controller**: it declares endpoints as methods on a class, each method's route written as an attribute above it. Underneath, both feed the same routing engine, the same dependency injection and the same pipeline, so you are choosing a style, not a framework.

That shared underneath is what makes the choice a declaration choice rather than a capability cliff. Nothing in routing's pin, statuses or journeys changes when the declaration changes; what changes is how much ceremony stands between the reader and the handler, and who imposes the application's structure — the framework or you.

## Think of it like this
<!-- bite: a0496e87-af83-4d21-a4bf-4e9acad8d272 -->

Think of one kitchen with two ways to write a ticket. In the first, the cook calls the order across the pass and starts cooking: short, immediate, part of the conversation. In the second, every order gets a printed ticket clipped to a rail by station, in neat rows: more ceremony up front, and the whole board readable at a glance by anyone walking past.

**Where the analogy stops working.** The kitchen and the food are identical either way — the same cooks cook, the same pass serves. Only the ticket differs. In ASP.NET Core the shared kitchen is literal: one pipeline, one routing engine, one service container, whichever ticket style a feature uses. That is why the pin, next, cannot move.

## Where we stopped
<!-- bite: 7bf86396-a9d5-4700-96fd-a7ff3d4c8ce5 -->

Routing stopped with a working menu and a crowded file: eight operations declared as calls in `Program.cs`, conventions doing the binding, and a handler 404 written by hand in three places. This lesson changes no behaviour at all. It names the style you have been writing, reads the alternative once, and decides — in the open — which style this subject's apps will grow in.

## Terms used in this lesson
<!-- bite: 6be7eb66-031d-4710-84c0-5673c46295d7 -->

1. **Minimal API**: An endpoint declared by a `Map...` call on the app or a group, with its handler written inline or named beside it. No class ceremony stands between the declaration and the handler.
2. **MVC**: Short for **model-view-controller**, the style that splits an app into data, display, and the code joining them. In an API project the view half sleeps, and the controller is the declaration surface.
3. **Controller**: A class whose methods are endpoints. The fragment below is a `MenuController`; each attributed method on it is one operation.
4. **Action**: One controller method that answers one operation — the controller word for what a Minimal API handler is.
5. **Attribute**: Metadata written in square brackets above a class or method, like `[HttpGet("{dishId:int}")]`, that the framework reads at start-up to learn the declaration. Attributes are inert until something reads them — the same honesty Spring Boot's annotations carry in its sibling lessons.
6. **Handler**: The code an endpoint runs. In Minimal APIs it is usually a lambda; in a controller it is the action method's body. Either way it is your code, called by the framework.
7. **MapGroup**: The grouping declaration from routing, reused here: one prefix carried by many `Map...` calls. It is the Minimal style's answer to "routes scattered unless organised".

## Step 1: name what you already wrote
<!-- bite: 69963cdd-a6e5-4786-9dd8-34ff70ef3447 -->

Your routing program is already a Minimal API, line for line: `app.MapGet`, `menu.MapPost`, a handler lambda taking `(int dishId)`, results returned from the lambda. Nothing to add here — only the name to attach. Parameters resolve by the conventions routing used: route values by name, a complex type from the JSON body, a declared service from dependency injection when the wiring lesson arms it, and `[FromQuery]` when you want the source said aloud.

**Done when** you can point at any `Map...` line in your program and say "that is a Minimal API endpoint, and this lambda is its handler".

## Step 2: read the same endpoint as a controller — do not add it
<!-- bite: 5f57f5f1-af27-4a3b-b733-64c9ee43996d -->

Here is the one-dish GET from routing, declared the MVC way. Read it; do not paste it into the project, for a reason the pin section will make counted and exact:

```csharp
[ApiController]
[Route("api/[controller]")]
public class MenuController(MenuService svc) : ControllerBase
{
    [HttpGet("{dishId:int}")]
    public ActionResult<Dish> Get(int dishId)
        => svc.Get(dishId) is { } dish ? Ok(dish) : NotFound();
}
```

Read it as the same journey in other clothes — with one path difference to name before counting anything. `[Route("api/[controller]")]` scopes every action under a prefix built from the class's own name, so as printed this fragment would serve `/api/Menu/...`, not our `/menu/...`. A conversion that kept Mama Put's public paths would set that one attribute to `menu`; converting verbatim would move every path while leaving the operation count untouched. `[HttpGet(...)]` is the method-and-template declaration the `MapGet` call made. The action signature takes the same `dishId`, asks the same service the same question, and answers `Ok` or `NotFound` — the handler's two answers from routing, spelled `Ok(dish)` and `NotFound()` here instead of `Results.Ok(dish)` and `Results.NotFound(...)`. The class takes its service through its constructor parameters, `MenuController(MenuService svc)` — a primary constructor, whose details the wiring lesson owns.

And `[ApiController]` is doing real work in that fragment: automatic model-state validation answering 400, binding-source inference, and requiring attribute routing. This subject meets validation properly in its own arc ([[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|lesson 008]]–[[backend/frameworks/aspnet-core/02-the-core-backend/009-validation-2|lesson 009]]); what matters now is only that none of that work changes the operation being declared, its path, or its pin.

**Done when** you can walk the fragment top to bottom and name, for each line, the Minimal line it replaces.

## Step 3: decide, in the open
<!-- bite: 28a51b50-e4a1-4fa3-8460-83b20f17b82c -->

**Decision: Mama Put's ASP.NET Core track is Minimal APIs.** The controller fragment above is taught once, read carefully, and left out of the project. The reasons, each tied to a claim this subject has actually made:

1. **The structure is yours either way.** ASP.NET Core is batteries-included but unopinionated about structure: layering and boundaries are entirely yours. For Minimal APIs that means they scale fine, but *you* impose the structure, or you get a sprawling `Program.cs`. A controller class imposes grouping by class for free, which would be a genuine gift in a framework that prescribed structure. This one does not, so the gift is smaller than it looks: the class groups declarations, and it does not layer the app for you. Spring Boot is the sibling where grouping-by-class comes with a prescribed-ish structure around it; in ASP.NET Core, structure is yours.

2. **The sibling comparison cuts the same way.** Express declares routes as functions on an app or router — the Minimal shape — and its subject pays for that freedom with structure lessons of its own. Spring Boot declares controllers and its subject receives structure early. An ASP.NET Core app written Minimal-style is the Express-shaped declaration inside a batteries-included host; written controller-style it is the Spring-shaped declaration inside a host that, per the index, will not impose Spring's layers. This subject already budgets its structuring lesson (006) to impose order; spending that budget once, visibly, beats importing a class shape that hides half the wiring this course teaches in the open.

3. **The build is an API.** Nothing in the first arcs renders server pages from these routes; the build is a food-ordering API with, later, a live kitchen screen served as a stream. The controller style's view half earns its keep where pages are rendered; here it would be ceremony carried for a guest who has not arrived. If a later arc genuinely needs server-rendered pages, the index keeps both styles in this one subject for exactly that day — and that day's lesson will re-derive its pin in the open, the way this one does.

4. **One style per feature, not both.** The styles share a pipeline, so mixing is possible — and still declined. Two declaration dialects in one feature means every reader must hold both spellings of every journey, and every grep for "where is this answered" searches two grammars. The pin counts operations either way (next section), so mixing buys no count advantage; it buys only dialect tax.

Against the decision, honestly: a large team may prefer the class rail precisely because grouping arrives free, and the subject's earlier reference notes say so. Mama Put here is one learner imposing structure on purpose, in a lesson (006) built for exactly that imposing. The decision is revisable by a later lesson in the open; it is not revisable by drifting.

**Done when** you can state the decision, the four reasons, and the one honest counter-argument — without opening this section.

## Worked example 1: counting the two fragments as printed
<!-- bite: 3615fda7-eaf9-46a5-b33d-15c51dcda9b6 -->

Ceremony claims should be counted, not felt. Count the non-blank lines of the two fragments that declare the same one-dish GET. The Minimal fragment, as routing's handler reads when its service exists:

```csharp
menu.MapGet("/{dishId:int}", (int dishId, MenuService svc) =>
    svc.Get(dishId) is { } dish
        ? Results.Ok(dish)
        : Results.NotFound(ErrorBodies.DishNotFound()));
```

Formula: $\text{difference} = \text{controller lines} - \text{minimal lines}$. What we know: minimal fragment $4$ non-blank lines; controller fragment $8$ non-blank lines (count the class block in step 2: three declaration lines, the opening brace, two signature lines, the body line, the closing brace). What we want: $\text{difference} = ?$

$$\begin{aligned}
\text{difference} &= 8 - 4 &&\text{the formula, with values} \\
\text{difference} &= \mathbf{4} &&\text{subtract once}
\end{aligned}$$

Four printed lines of ceremony, for this one endpoint, before a single rule of business logic appears. That number is a property of these two fragments as printed — the diagram script counts them the same way and asserts $4$ against $8$ — not a law of the frameworks. It is evidence for step 3's first reason, sized honestly.

## Seeing the two declarations
<!-- bite: 6da11363-a025-42e7-ae17-18bdbc73f3ef -->

The two fragments and the pin they share, in one picture. Look at the bottom box: it is the worked example's conclusion, and neither style can change it.

![The same one-dish GET declared two ways: the Minimal fragment as printed is 4 lines and the controller fragment is 8 lines, both declaring the one-dish GET once the controller prefix is set to menu, answering 200 or a handler 404, and converting every operation keeps the pin at 8 because a pin counts operations declared, not the style declaring them](../../../images/aspnet1-two-styles.svg)

## Worked example 2: the pin under either style
<!-- bite: 43779cc4-0d19-4404-a64c-ed9c330c81c4 -->

Convert, on paper, all $8$ main-track operations from Minimal declarations to controller actions, setting the class route attribute to `menu` so the public templates stay the same. Methods and statuses unchanged; the pin counts operations, so even the verbatim `api/[controller]` prefix would leave it at $8$ while moving every path — counted in step 2, and exactly the kind of silent path drift a conversion must re-derive in the open.

$$\begin{aligned}
\text{converted} &= 6 + 2 &&\text{6 menu actions + 2 root actions} \\
\text{converted} &= \mathbf{8} &&\text{add once}
\end{aligned}$$

So the pin under controllers is $8$ — the same $8$: $5$ reads and $3$ writes, $6 \times 200$, $1 \times 201$, $1 \times 204$. Classification counts do not move, because a pin counts operations declared, and both styles declare the same eight.

Now the trap step 2 warned about, counted: paste the controller fragment in *besides* the Minimal declarations and the app holds $8 + 8 = 16$ declarations aimed at $8$ operations. Sixteen declarations, eight journeys, one reader asking which copy answered. The fragment stays out of the project for counted reasons, not taste.

## Worked example 3: regrouping changes no operation
<!-- bite: ee537faf-b799-4f16-be47-c7a719c4aaf6 -->

Routing grouped with one `MapGroup("/menu")` and six `Map...` calls beneath it. Count the declarations the group costs and produces:

First count declarations, then count operations — they are different counts. Declarations the group costs: $1$ group line $+ 6$ `Map...` calls $= 7$ declaration lines. Operations those lines produce: the group line produces none (it carries a prefix), and the six calls produce $6$ menu operations. Add the $2$ root operations that stand outside the group:

$$\begin{aligned}
\text{pin} &= 6 + 2 &&\text{6 menu operations inside the group + 2 root operations outside it} \\
\text{pin} &= \mathbf{8} &&\text{add once}
\end{aligned}$$

The slip this example exists to catch: adding the group *line* into the pin ($7 + 1$), double-counting the prefix as an operation. The grouping changed where the prefix is written and nothing the pin counts — which is the whole point of pinning operations rather than lines of code.

## Seeing the group counted
<!-- bite: a2f16ae1-d6ec-4df6-8d4c-78ae7edda91d -->

The regrouping as a picture, with the corrected count at the bottom: $6 + 2 = 8$, group line excluded by name.

![Grouping the menu routes: one MapGroup declaration for /menu plus one Map call per menu operation gives the same 6 menu operations as six full paths, and the 2 root operations stay outside the group for a pin of 6 + 2 = 8](../../../images/aspnet1-map-group.svg)

## A preview done honestly: validation and error shapes
<!-- bite: 3da7a5d8-67a0-4c3d-b91f-aa1903357c26 -->

Neither style, as this batch uses it today, validates a request body beyond binding: routing's hole — a nameless, priceless dish stored happily — stands open in both spellings. The controller fragment's `[ApiController]` brings automatic model-state answers with it; the Minimal style will get its validation in the validation arc, where this subject chooses its approach in the open (the index's [[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|lesson 008]]–[[backend/frameworks/aspnet-core/02-the-core-backend/009-validation-2|lesson 009]]) rather than smuggling a package choice into a style lesson. Likewise the error *shape*: today the handler 404 body is an anonymous `{ error = ... }` object repeated where needed. The errors arc ([[backend/frameworks/aspnet-core/02-the-core-backend/010-errors-1|lesson 010]]–[[backend/frameworks/aspnet-core/02-the-core-backend/011-errors-2|lesson 011]]) gives every answer one shape; naming that future work here is enough, because a style lesson that quietly standardised errors would be teaching two lessons badly.

## The C# in this lesson
<!-- bite: 34f4363d-c9d7-4219-808b-a5702cda694d -->

1. **Attributes in square brackets**: `[HttpGet("{dishId:int}")]` is metadata the framework reads at start-up. Nothing runs when the line is compiled; the reader that matters is the routing machinery, later.
2. **A primary constructor**: `MenuController(MenuService svc)` declares the constructor parameter and the property it populates in one gesture. The wiring lesson traces who calls it and with what.
3. **`ActionResult<Dish>`**: The controller spelling of "an answer that is either a `Dish` or an error status". Compare routing's ternary over `Results.Ok` and `Results.NotFound` — same journey shape, different result type.
4. **`is { } dish`**: Pattern matching that succeeds when the service's answer is present at all, binding it as `dish` for the `Ok` branch. The `null` case falls to `NotFound()` by elimination.

## Common pitfalls and traps
<!-- bite: 559dc9fa-0844-4ddd-a60e-10a1aaf90919 -->

1. **Adding the controller fragment beside the Minimal routes.** Sixteen declarations over eight operations is not "both styles supported"; it is two answers queued for every journey. Read the fragment, keep the project single-style.
2. **Believing the class imposes the architecture.** `[Route]` groups paths; it does not layer services, repositories or rules. The index's structure-is-yours claim survives the class — [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|lesson 006]] still owes you folders.
3. **Scattering Minimal declarations without a group.** Ungrouped `Map...` calls are the style's known failure mode — the sprawling single file. `MapGroup` per feature, from the first route, is the discipline step 3 promised.
4. **Expecting either style to validate today's bodies.** Binding is not validation: a missing name binds as an empty value and sails through. The validation arc closes routing's hole deliberately, not by style choice.
5. **Counting lines of code as the pin.** The pin counts operations. Regrouping, reformatting and converting styles all move lines while the pin stands at $8$ — worked examples 2 and 3 exist to make that reflex automatic.
6. **Treating the styles as rival frameworks.** They share pipeline, routing and injection. A reader who believes choosing Minimal forfeits controllers forever has misread the index: this subject keeps both, teaches one as its main track, and can revisit by arc.

## Check your understanding
<!-- bite: 5fe4832c-98e2-4c41-9225-8f490fd99c8c -->

Try each one before you open the answer.

1. <!-- q: mcq id="93058f0e" -->
   What do Minimal APIs and MVC in ASP.NET Core share underneath their different declarations?

   - [x] The same pipeline, routing engine and dependency injection
   - [ ] Nothing: they are rival frameworks with rival servers
   - [ ] Only the C# language

   <details><summary>Answer</summary>

   The same pipeline, routing and injection. The index is explicit: two styles within ASP.NET Core, not competing frameworks — which is why the pin cannot move between them.

   </details>

2. <!-- q: exact id="2bee6736" answer="8" -->
   All $8$ main-track operations are converted from Minimal declarations to controller actions, templates and statuses unchanged. What is the pin now?

   <details><summary>Answer</summary>

   Still $8$: $6$ menu actions $+ 2$ root actions $= 8$, with the same $5$ reads $+$ $3$ writes. A pin counts operations, not the style declaring them.

   </details>

3. <!-- q: gap id="166c0fab" answers="yours|your responsibility" -->
   The index's structural claim, the one step 3 leans on: in ASP.NET Core, layering and boundaries are entirely ___.

   <details><summary>Answer</summary>

   Yours. Batteries-included for the everyday jobs; the app's structure is the part the framework does not decide — in either declaration style.

   </details>

4. <!-- q: exact id="6a524ecb" answer="16" -->
   A learner pastes the controller fragment in beside the existing Minimal declarations for all eight operations. How many declarations now aim at the eight operations?

   <details><summary>Answer</summary>

   $8 + 8 = 16$ declarations over $8$ operations — the counted reason step 2's fragment stays out of the project.

   </details>

5. <!-- q: open id="f3617e38" -->
   State this subject's style decision and give the strongest counter-argument step 3 admitted against it.

   <details><summary>Answer</summary>

   Minimal APIs are the main track; the controller style is taught once and left out. The counter-argument: grouping-by-class arrives free with controllers, which a large team may rightly prefer — step 3 answered that the framework here still leaves layering to you, and [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|lesson 006]] budgets the structure work explicitly instead.

   </details>

6. <!-- q: mcq id="f24973dc" -->
   Your `/menu` routes live under one `MapGroup`. What does the group declaration itself add to the operation pin?

   - [ ] One operation: the group is itself an endpoint
   - [x] Nothing: the pin counts the six `Map...` operations under it, not the line carrying the prefix
   - [ ] Six operations before any `Map...` call is written

   <details><summary>Answer</summary>

   Nothing. Counting operations only: $6$ menu $+ 2$ root $= 8$ — worked example 3's corrected line.

   </details>

## Check your understanding: worked problems
<!-- bite: ed2d940d-aa0e-4e78-8969-c403203ab548 -->

1. <!-- q: exact id="712bcb41" answer="4" -->
   A fragment as printed has $11$ non-blank lines. Its Minimal twin has $7$. Using this lesson's formula, what is the ceremony difference?

   <details><summary>Answer</summary>

   $\text{difference} = 11 - 7 = 4$ lines — the same subtraction step 3's fragments performed as $8 - 4 = 4$.

   </details>

2. <!-- q: exact id="7f47788d" answer="5" -->
   A project declares $5$ operations Minimal-style and converts $3$ of them to controller actions, leaving $2$ Minimal. Themes aside — how many operations does its pin count?

   <details><summary>Answer</summary>

   $5$: $3$ converted $+ 2$ unconverted $= 5$. Conversion moves declarations between styles and moves the pin by $0$; mixing is what step 3 declined for dialect reasons, not count reasons.

   </details>

3. <!-- q: exact id="fbe5b3d1" answer="8" -->
   Count again, cold: templates `/` ($1$), `/health` ($1$), `/menu` ($2$), `/menu/specials` ($1$), `/menu/{dishId:int}` ($3$). Pin?

   <details><summary>Answer</summary>

   $1 + 1 = 2$; $2 + 2 = 4$; $4 + 1 = 5$; $5 + 3 = 8$. Eight operations — and if your project also carries the orders practice, add its $3$ in the same breath: $11$.

   </details>

4. <!-- q: open id="c2cfd283" -->
   A teammate proposes adding controllers "just for the menu writes, since classes group nicely", keeping Minimal for the reads. Give the two counted objections from this lesson.

   <details><summary>Answer</summary>

   First, the count objection inverted: the pin would still read $8$, so the split buys no operation advantage — only two declaration dialects for one feature's journeys. Second, duplicated-or-split declarations invite the $16$-declaration trap wherever a journey drifts between spellings. Grouping was already available, free, via `MapGroup` — the writes group under `/menu` today without a class.

   </details>

## Practice — independent task
<!-- bite: 2dafbcf6-60fd-4ff5-bae6-8b0344061d80 -->

Without changing any path, method or status: turn each of routing's six handler lambdas in `Program.cs` into a named local function declared above its `Map...` line (same signatures, same bodies), so the declarations read as a table and the handlers read as named code. Keep the group and every `Results` answer exactly as they are.

**Done when** all eight main-track curls answer exactly as they did in routing, your re-count still derives the pin $8$ ($6 + 2$), and no controller class exists in the project — the decision made visible in the file.

## Your project so far
<!-- bite: 6fa4f3de-a239-4722-b9bf-8d408ae6459c -->

```text
mama-put-api/
├── <project>.csproj     ← the template's one project file from lesson 001
├── Program.cs           ← Minimal style, confirmed: root declarations, the /menu MapGroup,
│                            six menu operations with handler lambdas now named functions
│                            (Practice), records at the end of file. No controller anywhere.
└── appsettings.json     ← template configuration, still untouched
```

Same files as routing ended with; what changed is a decision with a name on it, and handlers with names of their own — ready to move into rooms of their own.

## Tradeoffs, limits and extensions
<!-- bite: 25b04c83-f2dd-422e-892c-8aff2e7264d7 -->

Minimal-as-main-track spends ceremony saved now on discipline owed forever: every feature must earn its group, its named handlers and its folder, or the style decays into a sprawling `Program.cs`. The controller style would have prepaid part of that discipline with class grouping, at the price of hiding the wiring this course exists to teach. The honest limit of step 3: its reasons lean on this subject's index (structure yours; one build; styles within one framework) and on the sibling shapes read for this batch — Express's functional declarations, Spring Boot's prescribed-ish controllers — and a team whose facts differ should re-run the decision there, not inherit it here.

## Before moving on
<!-- bite: 1191f7ad-2b2f-46fe-a25e-f2978131b11f -->

You can now name the style you are writing, read its alternative, and defend the choice: **Minimal APIs as the main track, operations unchanged at a pin of $8$** ($11$ with orders), because the pin counts operations and both styles declare the same eight.

But look at what every route still does by hand. Logging each request, refusing writes to non-staff, shaping the 404s and the 500s — the same surrounding work, about to be copied into handlers or grown ad hoc. The pipeline has a name for work that wraps many endpoints at once, and ASP.NET Core composes it in lines you have not written yet.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|005 — Middleware]]. The chain, passing a request on, why order is behaviour, and the 404 and error handlers.

## Related
<!-- bite: bb596c42-3d3d-40d6-91d8-6e838a105674 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|002 — ASP.NET Core and the Pipeline]] — the two phases both styles live inside
- [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|Web Frameworks in Spring Boot]] — the sibling that chose its stack aloud the same way
- [[backend/04-structuring-a-backend/index|Structuring a backend]] — the layering no declaration style gives you free

## About this lesson
<!-- bite: dfed625a-6899-48c5-835e-0063108ca2dc -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so the controller fragment's compile, the `[ApiController]` behaviours claimed for it, and every `Results` spelling are what they should do, modelled in `scripts/diagrams/aspnet_batch1.py` (fragment lines $4$ against $8$, asserted there; pin $8$ under either style; $16$ declarations if both are pasted in) — not observed C# behaviour. LIVE entry 167 queues the fragment's first compile and the attribute spellings.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: two declaration styles compared, one chosen aloud, pin re-derived under both.
- **Decision sources, stated plainly:** the index (styles within one framework; structure yours; Minimal APIs scale but you impose the structure; the comparison table's "Yours" against Spring Boot's "Prescribed-ish"), the Express and Spring Boot batch-1 siblings read for this batch, and the fragment line counts asserted by this batch's diagram script. No version, package or feed fact is used or claimed.
- **Sources:** this subject's earlier reference notes on the two styles (narrowed to the claims above), the index, and lessons 002–003 of this subject.
