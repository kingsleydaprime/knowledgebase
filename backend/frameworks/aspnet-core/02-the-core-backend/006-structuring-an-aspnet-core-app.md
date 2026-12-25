---
id: 80b03033-f80a-45e5-8f71-c45317c7cdd6
---

# Structuring an ASP.NET Core App

**Structuring an app is giving each job its own file, so a reader finds the dishes, the rules and the HTTP by folder instead of by memory.**

## Before you start
<!-- bite: 489c6258-f3c7-4982-868b-d23a4550607f -->

You should have the chained program from [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|005 — Middleware]]: error handler, logger and staff guard composed around the menu group, pin at $8$ on the main track ($11$ with the orders practice, whose routes may still sit in `Program.cs` — this lesson moves the menu, and the practice moves orders).

After this lesson you will be able to:

1. Split the menu into a feature folder with an endpoints file, a service and a store, each doing only its own job.
2. Say what each layer may talk about — and prove, by inspection, that HTTP lives only where it should.
3. Separate building the app from starting the server, in ASP.NET Core's own spelling.
4. Re-derive both pins — files and operations — and show restructuring changed neither count's meaning.

## What structuring an app is
<!-- bite: 513e2b2c-c06b-46eb-b8bc-16b76de8d701 -->

Middleware wrapped the endpoints, and the style lesson named the declarations, but everything still lives in one file. Dishes, rules, HTTP and records share a single `Program.cs` with no rooms. So how does the app get a structure a maintainer can navigate? The menu's data lives in a store, the menu's rules live in a service, and the menu's HTTP lives in an endpoints file that maps a group of routes onto that service. `Program.cs` stops being a room where everything lives and becomes what [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]]'s phases always said it was: the composition root, the short program that builds the pieces, composes the chain in order, and starts the server.

The framework will not impose any of this for you — that is the subject's one idea, from [[backend/frameworks/aspnet-core/02-the-core-backend/004-minimal-apis-and-mvc|lesson 004]]. What it gives you is the raw material: one folder per feature, ordinary classes for the layers, and a composition root whose order is the app's behaviour made readable. Spring Boot prescribes more of this shape; Express prescribes none. This subject imposes it itself, in this lesson, on purpose.

## Think of it like this
<!-- bite: 898eabcb-0c3b-461a-b4b1-1510f0105cd0 -->

Think of Mama Put's kitchen finally getting stations. The storekeeper owns the pantry shelves and hands up what is asked for. The cook owns the recipes and rules — what counts as a special, how a change merges. The pass owns the tickets: orders in, dishes out, in the house's language. Nobody does everybody's job, and a new helper finds each station by its sign.

**Where the analogy stops working.** Kitchen stations are enforced by walls and habit; files are enforced by nothing but discipline and a grep. A service *can* import HTTP types today, today, in one careless line — the compiler will happily compile the leak. The structure holds because the practice's inspection makes leaks visible, not because the folder names are magic.

## Where we stopped
<!-- bite: 71dff2d3-9d37-4936-bf2d-7843c394b37c -->

Middleware stopped with a correct app in one crowded file — seed list, three stations, eight operations, three records, all in `Program.cs`, readable top-to-bottom as behaviour and navigable by nobody. This lesson moves the menu into its own folder and layer files, thins the program to composition, and changes no answer, no status and no count along the way. If a curl from routing changes its reply after this lesson, the move broke something; that is the test.

## Terms used in this lesson
<!-- bite: 658f0aa2-f228-4396-a416-8ef94c1ca10d -->

1. **Feature folder**: A folder named for one thing the app is about — here `Features/Menu/` — holding that thing's endpoints, service, store and records together, instead of one folder per technical layer across the whole app.
2. **Endpoints**: The HTTP-facing file of a feature. It declares the group's routes and answers, translating each request into a service call and each service answer into a result. Nothing else in the feature knows HTTP exists.
3. **Service**: The file holding a feature's rules: what counts as available, what a special is, how a change merges. It speaks in dishes and answers, never in status codes.
4. **Store**: The file holding the feature's data itself — the list, the next id, the lock that guards them. The repository word arrives with the database lessons; today the store is the same job over a list.
5. **Composition root**: The one place that builds the pieces and hands them to each other — `Program.cs`, in this subject. Everything is wired there, in the open, before `Build()` closes registration.
6. **App versus server**: The **app** is the built `WebApplication` object: composed, inspectable, owned by your statements. The **server** is what `Run()` starts listening. Building the app and starting the server are different statements, and step 5 makes you say which is which.

## Step 1: the menu folder and its records
<!-- bite: 91cce02c-7313-4339-b770-161c0f68cd36 -->

Create `Features/Menu/` and move the three records out of `Program.cs` into `Dish.cs` there. C# files in a project declare a namespace — use the root namespace your template generated (shown here as `MamaPutApi`, the shape a project folder named for this app produces; if your template generated a different root, yours replaces this one everywhere below, and reconciling the exact root is a first-compile check on LIVE 167):

```csharp
namespace MamaPutApi.Features.Menu;

public record Dish(int Id, string Name, int PriceNaira, bool Available);
public record NewDish(string Name, int PriceNaira);
public record DishChanges(string? Name, int? PriceNaira, bool? Available);
```

One file carries the feature's three travelling shapes this batch; the data lessons will give bigger shapes files of their own.

**Done when** `Features/Menu/Dish.cs` holds the three records and `Program.cs` no longer declares them.

## Step 2: the store — where the dishes live
<!-- bite: 9686e8e1-034a-4c39-b5a0-a7d586ae6957 -->

`Features/Menu/MenuStore.cs` owns the list, the next id and a lock, and nothing else:

```csharp
namespace MamaPutApi.Features.Menu;

public class MenuStore
{
    private readonly List<Dish> _dishes = new()
    {
        new(1, "Jollof rice", 1500, true),
        new(2, "Beans and plantain", 1200, true),
        new(3, "Pounded yam and egusi", 2500, false),
    };
    private readonly object _gate = new();
    private int _nextId = 4;

    public List<Dish> List()
    {
        lock (_gate) { return new List<Dish>(_dishes); }
    }

    public Dish? Get(int id)
    {
        lock (_gate) { return _dishes.FirstOrDefault(d => d.Id == id); }
    }

    public Dish Create(NewDish input)
    {
        lock (_gate)
        {
            var dish = new Dish(_nextId++, input.Name, input.PriceNaira, true);
            _dishes.Add(dish);
            return dish;
        }
    }

    public void Replace(Dish dish)
    {
        lock (_gate)
        {
            var index = _dishes.FindIndex(d => d.Id == dish.Id);
            if (index >= 0) _dishes[index] = dish;
        }
    }

    public bool Delete(int id)
    {
        lock (_gate)
        {
            var index = _dishes.FindIndex(d => d.Id == id);
            if (index == -1) return false;
            _dishes.RemoveAt(index);
            return true;
        }
    }
}
```

Two decisions, stated aloud. The lock exists because this app serves requests on a thread pool, and a shared list mutated from many threads at once is a race wearing no uniform; [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]]'s async thread-pool note is the same fact in reverse. And `List()` hands back a copy, not the list itself: the store's shelves are not the callers' to rearrange. The copy's cost at three dishes is nothing; the habit is the point.

**Done when** the store compiles-conceptually on its own terms — seeds $3$, next id $4$ — and no rule about specials, filters or merging appears in it.

## Step 3: the service — where the rules live
<!-- bite: 3e2ef1c8-ebfb-40eb-80df-329c03c61c93 -->

`Features/Menu/MenuService.cs` takes the store through its constructor and applies the rules routing scattered through handlers:

```csharp
namespace MamaPutApi.Features.Menu;

public class MenuService
{
    private readonly MenuStore _store;

    public MenuService(MenuStore store)
    {
        _store = store;
    }

    public List<Dish> List(bool? available)
        => _store.List().Where(d => available is null || d.Available == available.Value).ToList();

    public List<Dish> Specials()
        => _store.List().Where(d => d.PriceNaira < 1500).ToList();

    public Dish? Get(int id) => _store.Get(id);

    public Dish Create(NewDish input) => _store.Create(input);

    public Dish? Update(int id, DishChanges input)
    {
        var dish = _store.Get(id);
        if (dish is null) return null;
        return MergeAndReplace(dish, input);
    }

    private Dish MergeAndReplace(Dish dish, DishChanges input)
    {
        var updated = dish with
        {
            Name = input.Name ?? dish.Name,
            PriceNaira = input.PriceNaira ?? dish.PriceNaira,
            Available = input.Available ?? dish.Available
        };
        _store.Replace(updated);
        return updated;
    }

    public bool Delete(int id) => _store.Delete(id);
}
```

Read what is *not* here: no `Results`, no status codes, no paths. "Dish not found" is a `null` answer the endpoints translate; "under 1500" is a rule the service owns and the endpoint merely asks for. When Mama changes the specials rule, this file is the only one that changes — that sentence is the layer's whole justification, and routing's handler-scattered version could not make it.

**Done when** every rule from routing — filter, specials, merge — is findable in this one file, and no HTTP word appears in it.

## Step 4: the endpoints — where HTTP lives
<!-- bite: 2a4616a8-7960-4827-b2e6-736619ad4d73 -->

`Features/Menu/MenuEndpoints.cs` declares the same group routing declared, now as one static method the composition root calls:

```csharp
namespace MamaPutApi.Features.Menu;

public static class MenuEndpoints
{
    public static void MapMenuEndpoints(WebApplication app, MenuService svc)
    {
        var menu = app.MapGroup("/menu");

        menu.MapGet("/", ([FromQuery] bool? available) => Results.Ok(svc.List(available)));
        menu.MapGet("/specials", () => Results.Ok(svc.Specials()));

        menu.MapGet("/{dishId:int}", (int dishId) =>
            svc.Get(dishId) is { } dish
                ? Results.Ok(dish)
                : Results.NotFound(ErrorBodies.DishNotFound()));

        menu.MapPost("/", (NewDish input) =>
        {
            var dish = svc.Create(input);
            return Results.Created($"/menu/{dish.Id}", dish);
        });

        menu.MapPatch("/{dishId:int}", (int dishId, DishChanges input) =>
            svc.Update(dishId, input) is { } dish
                ? Results.Ok(dish)
                : Results.NotFound(ErrorBodies.DishNotFound()));

        menu.MapDelete("/{dishId:int}", (int dishId) =>
            svc.Delete(dishId)
                ? Results.NoContent()
                : Results.NotFound(ErrorBodies.DishNotFound()));
    }
}
```

The repeated 404 body now has one home, `Shared/ErrorBodies.cs`:

```csharp
namespace MamaPutApi.Shared;

public static class ErrorBodies
{
    public static object DishNotFound() => new { error = "Dish not found" };
}
```

Six operations, same templates, same statuses as routing — compare the table in [[backend/frameworks/aspnet-core/02-the-core-backend/003-routing|003 — Routing]] line by line and find no difference to report. That sameness is the acceptance test.

**Done when** all six menu curls from routing answer identically, now through the endpoints file.

## Step 5: the thinned composition root
<!-- bite: c2961e85-8215-4d75-a720-b3a61e86b442 -->

`Program.cs` now reads as [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]]'s phases with the pieces named — construction before the boundary's spirit, composition after `Build()`, the chain's order still written out where anyone can read it:

```csharp
var builder = WebApplication.CreateBuilder(args);

var store = new MenuStore();
var svc = new MenuService(store);

var app = builder.Build();

// the three middleware lines from Middleware follow here, copied whole,
// order unchanged: error handler (outermost), logger, staff guard

app.MapGet("/", () => "Mama Put is open!");
app.MapGet("/health", () => "ok");

MenuEndpoints.MapMenuEndpoints(app, svc);

app.Run();
```

The middleware lambdas stay in the root deliberately: their *order* is the app's behaviour, and composition roots exist so order is read in one place — the Express sibling keeps the same order visible in its `app.ts` for the same reason. Moving the stations into a shared file is the practice's optional second half, never a silent refactor of this lesson's steps.

One honesty note belongs here, because the next lesson owns it: the store and service above are constructed by hand in the root. That is scaffolding with a date on it — [[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]] moves construction into registered services at this same root, where the framework's container builds them. Handing pieces to constructors now is what makes that lesson a move instead of a rewrite: the constructors already declare the whole wiring diagram.

**Done when** `Program.cs` is build, compose, run — readable in one screen — and the file inventory below counts $8$.

## Seeing the layers
<!-- bite: 3547e357-8cda-41d1-8a91-be25edc4ad73 -->

The menu feature as a picture: HTTP at the pass, rules at the cook, data at the shelves — and the arrows only ever pointing one way.

![The menu feature in three layers: MenuEndpoints talking HTTP through a MapGroup with its 6 operations, MenuService holding the rules such as specials under 1500 and the available filter, and MenuStore holding the 3 seeded dishes and next id 4, so the same numbers Routing reached are now reached one layer down](../../../images/aspnet1-layers.svg)

## Worked example 1: the service over the seed, counted
<!-- bite: 1bf0f246-79f6-4f2b-8584-e0f70ec05985 -->

Same seed, new rooms. The store hands up $3$ dishes: id $1$ at $1500$ available, id $2$ at $1200$ available, id $3$ at $2500$ not.

1. **Specials.** The service asks: price under $1500$? $1500 < 1500$ false, $1200 < 1500$ true, $2500 < 1500$ false. Kept: $[2]$, count $1$ — routing's answer, reached one layer down.
2. **Available list.** The service filters $3$ dishes by `available=true`: keeps ids $1$ and $2$, count $2$. The available seed dishes total, for the kitchen's ear: $1500 + 1200 = 2700$ naira, one addition written out because money arithmetic in a lesson should always show its line.
3. **Create.** The store takes the next id: $4$, then $\text{nextId} = 4 + 1 = 5$. List length $3 + 1 = 4$; specials unchanged, since the new dish costs $2000$, and $2000 < 1500$ is false.

Every number routing produced is reproduced here, because restructuring that changes a number is a bug with good intentions.

## Worked example 2: a PATCH through three rooms
<!-- bite: bdbba47f-8fb2-4cb0-9706-da17f55950f7 -->

`PATCH /menu/2` with `{"priceNaira":1400}`, walked layer by layer:

1. **Endpoints room.** The slot binds `dishId = 2`, the body binds `DishChanges` with only `PriceNaira` sent: $1400$, the rest absent.
2. **Service room.** `Update` asks the store for dish $2$ — present, at $1200$. The merge rule applies the `??` ladder: sent $1400$ wins for price; absent name keeps "Beans and plantain"; absent available keeps `true`. One dish value comes back changed in exactly one field.
3. **Store room.** `Replace` writes that value into slot $2$ under the lock. List length: still $3$ before this lesson's creates, $4$ after worked example 1's — the count is whatever the seed-plus-history says, and the service's answer does not depend on knowing it.

Back in the endpoints room, the updated dish answers $200$. Three rooms, three jobs, one changed field — and the missing-dish journey exits at the service room's first question, answered by the endpoints room's shared $404$ body.

## Seeing app versus server
<!-- bite: 8e6b5b5b-50d7-466f-b95a-eebdcd5c5df7 -->

Step 5's program as a picture, with the line the whole lesson turns on: everything before `Run()` builds an app; `Run()` alone starts a server.

![Building the app and starting the server as different statements: CreateBuilder, hand-built store and service, and Build make the app object; the 6 lines after Build and before Run compose 3 middleware, 2 root maps and 1 menu group; Run alone starts listening, and without Run there is no listener to curl](../../../images/aspnet1-app-vs-server.svg)

## Worked example 3: counting files and operations after the move
<!-- bite: c8ffacb7-610a-4233-9a2a-abc439e352d4 -->

Inventory the project root by root, one addition per line:

$$\begin{aligned}
\text{files} &= 3 &&\text{root: project file, Program.cs, appsettings.json} \\
\text{files} &= 3 + 4 &&\text{add the menu feature's 4 files} \\
\text{files} &= 7 &&\text{add once} \\
\text{files} &= 7 + 1 &&\text{add Shared/ErrorBodies.cs} \\
\text{files} &= \mathbf{8} &&\text{eight files on the main track}
\end{aligned}$$

Operations, by the routing recipe, unchanged by moving: root declarations $2$, menu `Map...` calls in the endpoints file $6$, total $2 + 6 = \mathbf{8}$, still $5$ reads and $3$ writes. The two counts answer different questions — *where does code live* ($8$ files) against *what does the app answer* ($8$ operations) — and confusing them is this lesson's favourite trap: the numbers coincide at $8$ by accident of this batch's size, and the practice, which adds a whole feature, will happily pull them apart ($12$ files, $11$ operations).

## The C# in this lesson
<!-- bite: 8a345895-f635-4b1d-a3b5-80dfe24d4419 -->

1. **A file-scoped namespace**: `namespace MamaPutApi.Features.Menu;` — one line at the top naming the file's home. Folder and namespace mirror each other by this subject's convention, so a reader can find a type by either.
2. **Constructor injection, by hand**: `MenuService(MenuStore store)` declares its dependency as a parameter and keeps it in a field. Whoever constructs the service — the root today, the container tomorrow — must supply a store. The declaration *is* the wiring diagram.
3. **`lock (_gate)`**: A mutual-exclusion block: one thread inside at a time. It is the store's whole concurrency story at this batch's scale, and it is deliberately boring.
4. **Returning a copy**: `new List<Dish>(_dishes)` inside the lock. Callers may sort or filter their copy freely; the shelves cannot be rearranged from outside.
5. **`Dish?` returns**: Nullable reference returns let "not found" travel as an honest absence the endpoints translate, instead of an exception thrown for control flow or a status smuggled into the service.

## Common pitfalls and traps
<!-- bite: d484d9d7-8308-4073-a125-ab4fe7df4c80 -->

1. **HTTP words leaking into the service.** A `Results.` or status code in `MenuService` means the pass is doing the cook's job. The tell is greppable: HTTP vocabulary belongs in endpoints, the root and shared error bodies — the practice runs exactly that inspection.
2. **The store answer is the live list.** Handing out `_dishes` itself lets any caller add, clear or reorder the shelves mid-service. The copy in `List()` is one line buying the layer's integrity; skip it and the isolation is fiction.
3. **Moving files, smuggling behaviour.** Reordering the three `Use` lines while "just moving code" changes logging and catching observably — middleware's lesson counted it. Composition order is preserved by copying the block whole, or not at all.
4. **Namespace drift.** A file whose namespace disagrees with its folder convention still compiles today and confuses every reader tomorrow. Match the template's root namespace first (step 1), mirror folders second, in that order.
5. **Counting the coincidence.** $8$ files and $8$ operations on the main track is this batch's accident. The pin counts operations; the inventory counts files; worked example 3's practice-complete numbers ($12$ files, $11$ operations) are the standing reminder.
6. **Registering in the wrong phase while thinning the root.** Hand construction sits before `Build()` in step 5's program because the root's registrations and constructions belong to phase one; the wiring lesson moves them into the container at this same spot. A construction slipped below the boundary still runs — and teaches the wrong phase anyway.

## Check your understanding
<!-- bite: 266dfabe-8b5d-4284-949d-2e253730ed6c -->

Try each one before you open the answer.

1. <!-- q: mcq id="0399c541" -->
   Which file owns the rule "specials are dishes under 1500 naira" after structuring?

   - [x] `MenuService.cs`, in its `Specials()` rule
   - [ ] `MenuEndpoints.cs`, beside the `/specials` route
   - [ ] `MenuStore.cs`, beside the list

   <details><summary>Answer</summary>

   The service. The rule is business meaning, not HTTP and not storage — so it lives with the other rules, and the endpoint merely asks for specials by name.

   </details>

2. <!-- q: exact id="6fc3b3cd" answer="8" -->
   Count the main-track files: $3$ at the root, $4$ in the menu feature, $1$ shared. How many files?

   <details><summary>Answer</summary>

   $3 + 4 = 7$; $7 + 1 = 8$ files — worked example 3's inventory. (The operation pin is also $8$ today, by coincidence: the practice pulls them apart.)

   </details>

3. <!-- q: gap id="7bac5122" answers="Run()" -->
   In step 5's program, the single statement that starts the server listening is `app.___`.

   <details><summary>Answer</summary>

   `Run()`. Everything before it builds and composes the app object; `Run()` alone opens the listener.

   </details>

4. <!-- q: mcq id="3b3a4b67" -->
   A service method needs to answer "dish not found". How does this lesson's service say it, without HTTP leaking in?

   - [x] It returns `null` (a `Dish?` absence), and the endpoints file translates that into its 404 result
   - [ ] It returns `Results.NotFound(...)` directly from the service
   - [ ] It throws, and the endpoints file catches it per route

   <details><summary>Answer</summary>

   The first. Absence travels up as a nullable answer; status codes are born in the endpoints room, where the shared error body already lives.

   </details>

5. <!-- q: open id="b7e1d480" -->
   Why did this lesson leave the three middleware lines in `Program.cs` instead of moving them into `Shared/` during the steps?

   <details><summary>Answer</summary>

   Because their order is the app's behaviour, and the composition root is where behaviour-by-order should be read in one place. Moving them while restructuring would risk a silent reorder — middleware counted how a swap changes logging observably — so the steps copy the block whole and leave relocation to a deliberate practice step.

   </details>

6. <!-- q: exact id="d807cf3e" answer="6" -->
   How many `Map...` calls sit inside `MenuEndpoints.MapMenuEndpoints`, under the one group?

   <details><summary>Answer</summary>

   $6$: list, specials, one dish, add, change, remove — the menu's six operations, unchanged from routing, with the $2$ root declarations making the pin $8$ in the root file.

   </details>

## Check your understanding: worked problems
<!-- bite: e0e84956-6523-4dba-9fed-9940b1ba8510 -->

1. <!-- q: exact id="6e553e02" answer="2" -->
   A store is seeded with dishes at 900, 1600, 1400 and 2000 naira. The service's specials rule keeps prices under 1500. How many specials does it return?

   <details><summary>Answer</summary>

   $900 < 1500$ true; $1600 < 1500$ false; $1400 < 1500$ true; $2000 < 1500$ false. Kept: $2$ dishes — the boundary-free version of routing's worked example.

   </details>

2. <!-- q: exact id="9ce30bf5" answer="12" -->
   The main track holds $8$ files. A practice-complete project adds an orders feature of $4$ files (`Order.cs`, `OrdersStore.cs`, `OrdersService.cs`, `OrdersEndpoints.cs`). How many files then?

   <details><summary>Answer</summary>

   $8 + 4 = 12$ files — while its operation pin becomes $8 + 3 = 11$. Two counts, two questions; worked example 3's warning, exercised.

   </details>

3. <!-- q: exact id="c4e8eca7" answer="2700" -->
   The seed store holds available dishes at 1500 and 1200 naira and an unavailable one at 2500. What is the total price of the available dishes, showing one addition per line?

   <details><summary>Answer</summary>

   Start with the first available dish: $1500$. Add the second: $1500 + 1200 = 2700$. The unavailable $2500$ contributes nothing — total $\mathbf{2700}$ naira.

   </details>

4. <!-- q: open id="e37a2c5b" -->
   After your practice feature lands, a grep for HTTP vocabulary outside the endpoints files, the root and `Shared/` finds one hit inside a service file. Name the leak, its file, and the repair that keeps the layer rule.

   <details><summary>Answer</summary>

   The leak is any `Results.`/status-code/path vocabulary in the service layer — the file the grep names. The repair: delete the HTTP word from the service, return the plain answer or absence (`Dish?`, a count, a created dish), and let the endpoints file do the single translation into `Results` and statuses, reusing the shared error bodies for refusals.

   </details>

## Practice — independent task
<!-- bite: 875f36ca-1a9d-40d7-b6e2-7300eecf2e4e -->

1. Give orders the same rooms the menu has: create `Features/Orders/` with `Order.cs` (the record from routing's practice), `OrdersStore.cs` (the orders list, its next id, its lock), `OrdersService.cs` (the dish-exists rule and the status field — the transition rule stays as routing left it), and `OrdersEndpoints.cs` (the three operations under an `/orders` group). Construct both services in the root and call both endpoint methods. If you did not do routing's orders practice, build the feature whole here.
2. Optional second half: move the three middleware stations into `Shared/` as you see fit, copying the block whole and preserving composition order exactly.

**Done when** every curl from routing and middleware answers identically, your counts are stated in the open — $12$ files and $11$ operations in a practice-complete project ($8$ and $8$ for a menu-only one that skipped orders) — and a grep for HTTP vocabulary (`Results.`, `StatusCode`, `HttpContext`) outside the endpoints files, `Program.cs` and `Shared/` finds nothing.

## Your project so far
<!-- bite: 57896a64-39d9-41cf-b641-807c0689d71c -->

```text
mama-put-api/
├── <project>.csproj          ← the template's one project file from lesson 001
├── Program.cs                ← the composition root: hand-build store and service, Build(),
│                                 the 3 middleware lines in order, 2 root declarations,
│                                 MapMenuEndpoints(app, svc), Run()
├── appsettings.json          ← template configuration, still untouched
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← Dish, NewDish, DishChanges records — the feature's shapes
│       ├── MenuStore.cs      ← the list, next id 4, the lock; copies out, nothing else
│       ├── MenuService.cs    ← the rules: available filter, specials under 1500, patch merge
│       └── MenuEndpoints.cs  ← MapGroup /menu: the six operations, HTTP in and out
└── Shared/
    └── ErrorBodies.cs        ← DishNotFound(): the one temporary error body, shared
```

Eight files on the main track, operations still pinned at $8$ — the coincidence worked example 3 warned you not to marry. Template extras from [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]] remain as your notes recorded them.

## Tradeoffs, limits and extensions
<!-- bite: 855bd57b-1177-4e74-a76a-6954c9e7b0e5 -->

Feature folders were chosen over one folder per layer app-wide, because a feature's four files are then the whole story of that feature — the shape the data and wiring lessons will keep extending — at the cost of knowing the layer names per folder rather than finding all services in one sweep. Hand construction in the root was chosen over immediate container registration so the layers are visible before the container lesson explains the machinery; the cost is a root that does by hand, for one batch, what registration will do by declaration next. The lock-and-copy store is deliberately plain: it buys a correct thread story today and a clearly marked edge where the Postgres repositories — with their pool, which the index promises — will replace it whole.

## Before moving on
<!-- bite: d6adc8af-5416-4c3b-baa6-2156f04ec94d -->

You can now navigate the app by job — endpoints talk HTTP, services hold rules, stores hold data, the root composes — and you have separated, in code, the app you build from the server `Run()` starts. Files $8$, operations $8$, and you know why the equality is an accident.

But step 5 left a hand-built wiring diagram in the root: `new MenuStore()`, `new MenuService(store)`. Who *should* call those constructors, with what, in what order — and how would a test hand the service a fake store without the root existing at all? ASP.NET Core's built-in answer to that question is the next lesson's whole subject.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]]. Building parts from their dependencies, the composition root as the registered container, and a first test with a fake.

## Related
<!-- bite: d3c4ca1e-5c86-461b-b350-4c14e8f19565 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/004-minimal-apis-and-mvc|004 — Minimal APIs and MVC]] — the style decision this folder discipline completes
- [[backend/frameworks/express/02-the-core-backend/005-structuring-an-express-app|Structuring an Express App]] — the sibling split: routes, service, repository, app versus server
- [[backend/04-structuring-a-backend/index|Structuring a backend]] — the layering theory this subject's folders enact

## About this lesson
<!-- bite: a9a104cb-0538-43d7-a5ef-b4993881d03f -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so the namespace root, every file's compile, the lock and copy semantics under real concurrent requests, the `[FromQuery]` lambda parameter and the `MapGroup` packing are what they should do, modelled in `scripts/diagrams/aspnet_batch1.py` (seed specials $[2]$; available total $2700$; files $3+4+1=8$ main track, $12$ with the orders feature; operations $8$, $11$ with orders; after-`Build()` composition lines $6$) — asserted there before drawing, not observed framework behaviour. LIVE entry 167 queues the template's root namespace and the first compile of the full tree first among this lesson's risks.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: feature folders, routes, services and stores, and the app versus the server.
- **Sources:** this stub's topic list (feature folders, routes, services and repositories, the app versus the server), the index (structure yours; the composition-root carrying points), the Express and Spring Boot structuring lessons read for this batch (feature rooms, service rules, store-ahead-of-the-database, app-versus-server), adapted to this subject's hand-built-first wiring, which [[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|lesson 007]] replaces in the open.
