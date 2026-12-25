---
id: 3a57267f-781f-4646-83cc-d2b9d56e6d79
---

# Wiring Dependencies

**Wiring dependencies is building each part from the parts it needs, in one declared place, instead of every part constructing its own helpers by hand.**

## Before you start
<!-- bite: 1b6c2efd-9091-4c11-80ec-ea8c9ccdc9fe -->

You should have the layered app from [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|006 — Structuring an ASP.NET Core App]]: `Program.cs` hand-builds the store and service, the menu answers through `MenuEndpoints`, and the pin stands at $8$ operations ($5$ reads, $3$ writes; $11$ for a project that also built the orders practice).

After this lesson you will be able to:

1. Register the store and service with ASP.NET Core's built-in container before `Build()`, and say which lifetime each one gets and why.
2. Have endpoints receive the service instead of the root passing a hand-built instance around.
3. Build the service over a fake store in a test, with no server and no real menu.
4. Re-derive the pin and show wiring changed no operation: still $8$.

## What wiring dependencies is
<!-- bite: 81979010-3883-4312-a893-0e73ed701754 -->

**Wiring dependencies is deciding, in the composition root, which object supplies each part's constructor needs — and letting the framework's container build them in that order.** `MenuService` needs a store, so the root says which store, and who builds it, once per lifetime. After wiring, `Program.cs` no longer calls `new MenuStore()` or `new MenuService(store)`: it registers types, asks for them where they are needed, and the container assembles the graph.

## Think of it like this
<!-- bite: e9b349d7-3162-4ec6-84a2-4f110ee1bc1c -->

Think of the opening lista posted by the door: the cook works only with the storekeeper on duty, the storekeeper is one named person for the whole day, and a fresh cook is called in for every ticket. Nobody hires their own storekeeper mid-service. The lista is the registration block — who supplies whom, and for how long — and the kitchen just reads it.

**Where the analogy stops working.** A lista is advice; a registration is enforced. Ask the container for a service whose dependency nobody registered and the request fails loudly at first use, instead of quietly building a second storekeeper with a second, disagreeing pantry.

## Where we stopped
<!-- bite: 0a9b540e-2a6d-411f-ab5e-50241c26405f -->

Structuring ended with the right rooms and a hand-built root. The store holds its list, its next id and its lock; the service holds the rules; the endpoints hold the HTTP. But `Program.cs` still constructs both by hand, so a test that wants the service over a fake store must first run the whole root — and a second feature would mean remembering the construction order in yet another place. The constructors already declare the whole graph. Wiring writes that graph down as registrations and hands the building to the container.

## Terms used in this lesson
<!-- bite: 181a2bca-8ab2-4235-8072-44c28822b6e6 -->

1. **Dependency injection (DI)**: Building a part by handing it the parts it needs through its constructor, instead of letting it construct them itself. `MenuService(MenuStore store)` already works this way; wiring only changes who does the handing.
2. **Container**: The framework object that reads the registrations and builds requested parts, supplying each constructor argument from an earlier registration. ASP.NET Core ships one built in; there is nothing extra to add.
3. **Registration**: One line in the composition root saying which type to build when a given type is asked for, and how long each built instance lives. Two registrations wire the whole menu.
4. **Lifetime**: How long a built instance is kept. **Singleton** means one instance for the app's life. **Scoped** means one instance per request. **Transient** means a fresh instance at every resolution.
5. **Seam**: The place where a test swaps a real part for a fake one. The service's constructor is the seam here, once the store stands behind an interface.
6. **Fake**: A test double that answers like the real part for the cases under test and refuses everything else, loudly. A fake store that throws on writes it does not implement is a feature, not a gap.

## The container is the composition root, chosen out loud
<!-- bite: 953f3737-4baf-483c-afa4-73afc0040215 -->

ASP.NET Core's answer is the built-in container, and the choice is stated against its siblings. Spring Boot finds collaborators by scanning for annotated classes; Express and Flask subjects wire by hand with factories in the root. Here there is no scanning and no annotation hunt: the root declares two registrations in the open, before `Build()`, and that declaration is the wiring diagram a reader can diff. Hand construction, [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|lesson 006]]'s scaffolding, is refused for one exact reason — it makes the root an author of objects instead of a declarer of them, and every later feature would re-decide construction order by habit. The cost of the container is real and named in the pitfalls: a missing registration fails at first request, not at compile time, so the two lines carry weight.

Lifetimes are decided by state, not by taste. The store holds the list, the next id and the lock — shared mutable state — so it is a **singleton**: one list for the whole app, guarded by its one lock. The service holds no state of its own; it only applies rules over the store. It is **scoped**: one fresh service per request, cheap to build, and free to grow per-request state later without silently sharing it. Transient would also work for a stateless service, and this subject does not use it, because scoped is the lifetime ASP.NET services conventionally take and the one the data lessons will need, where a repository borrows a pooled connection per request.

## Step 1: the seam — an interface for the store
<!-- bite: f0136c34-08e5-4bbc-8c35-311acca3b22d -->

A fake can only stand where the service depends on an abstraction. `MenuStore` is a concrete class, so the service's constructor currently names the one real store. Give the store's five operations an interface, in the same file, and point the service at it:

```csharp
namespace MamaPutApi.Features.Menu;

public interface IMenuStore
{
    List<Dish> List();
    Dish? Get(int id);
    Dish Create(NewDish input);
    void Replace(Dish dish);
    bool Delete(int id);
}
```

`MenuStore` declares that it implements the interface, and `MenuService`'s constructor parameter changes type — nothing else in the service moves:

```csharp
public class MenuStore : IMenuStore
{
    // body unchanged from Structuring
}

public class MenuService
{
    private readonly IMenuStore _store;

    public MenuService(IMenuStore store)
    {
        _store = store;
    }
    // rules unchanged
}
```

**Done when** the service depends on `IMenuStore`, the real store implements it with the body from Structuring, and no behaviour has moved.

## Step 2: register before Build
<!-- bite: 1617b459-49eb-41e3-83a3-76026c22fdf9 -->

Replace the two hand constructions in `Program.cs` with two registrations, at the same spot in phase one — after `CreateBuilder(args)`, before `builder.Build()`:

```csharp
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSingleton<IMenuStore, MenuStore>();
builder.Services.AddScoped<MenuService>();

var app = builder.Build();
```

Read the lines as the lista from the analogy. The first says: when `IMenuStore` is asked for, build a `MenuStore`, once, and keep it. The second says: when `MenuService` is asked for, build one per request, supplying its `IMenuStore` from the first line. Registration closes at `Build()` — a registration added after it is not seen by the container the app was built with, which is [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]]'s phase rule wearing wiring clothes.

**Done when** `Program.cs` contains the two `Add...` lines before `Build()` and no `new MenuStore()` or `new MenuService(...)` anywhere.

## Step 3: endpoints receive the service
<!-- bite: c2267f79-4aa2-4ca3-9953-6171648454e4 -->

Minimal API handlers may declare a registered service as a parameter, and the framework supplies it per request. The endpoints file drops the service parameter from its static method, and each handler takes `MenuService svc` among its parameters:

```csharp
public static class MenuEndpoints
{
    public static void MapMenuEndpoints(WebApplication app)
    {
        var menu = app.MapGroup("/menu");

        menu.MapGet("/", (MenuService svc, [FromQuery] bool? available) =>
            Results.Ok(svc.List(available)));

        menu.MapGet("/{dishId:int}", (int dishId, MenuService svc) =>
            svc.Get(dishId) is { } dish
                ? Results.Ok(dish)
                : Results.NotFound(ErrorBodies.DishNotFound()));
        // specials, add, change, remove likewise: svc by parameter, answers unchanged
    }
}
```

The root call loses its second argument: `MenuEndpoints.MapMenuEndpoints(app);`. A declared handler parameter that matches a registration is a service; one that matches a body shape, a route slot or a query name binds from the request as before — `NewDish input` in the create handler is still the body, because nobody registered `NewDish`. The two kinds of parameter sit side by side in one lambda, told apart by the registrations block just read.

**Done when** all six menu curls from Structuring answer identically, and `Program.cs` holds registrations, then the three middleware lines, the two root declarations, the group call, and `Run()`.

## Seeing the wiring
<!-- bite: 74262600-b941-4a98-8619-2d87b85e3c13 -->

The graph the container builds, with the lifetimes on the nodes: the root declares, the endpoints ask per request, the scoped service is assembled around the one singleton store.

![The wiring graph after registration: Program.cs registers IMenuStore to MenuStore as a singleton and MenuService as scoped before Build, the menu endpoints receive the service as a handler parameter, the scoped service is built per request around the one store, 2 registrations and 2 edges in all with 0 hand-built instances](../../../images/aspnet2-wiring-graph.svg)

## Worked example 1: counting registrations, edges and instances
<!-- bite: 0e1f3e80-3408-497d-8ee5-c60f00f3e271 -->

Three requests walk the graph. Count what the container builds:

$$\begin{aligned}
\text{registrations} &= 1 + 1 &&\text{singleton store, scoped service}
\\ \text{edges} &= 2 &&\text{endpoints to service, service to store}
\\ \text{singleton built} &= \mathbf{1} &&\text{once for the app, reused by all 3 requests}
\\ \text{scoped built} &= 3 &&\text{one service per request}
\\ \text{hand-built} &= \mathbf{0} &&\text{no new MenuStore call survives}
\end{aligned}$$

The arithmetic that matters is the lifetime column: $3$ requests produce $1$ store and $3$ services, where hand construction in the root produced the same objects by imperative habit. Ask for a service with the store registration deleted and the count changes kind: the container cannot supply the constructor argument, and the first menu request fails instead of wiring. That loud failure is preferable to the hand-built failure it replaces — a second store with its own list, answering some requests from a pantry the others cannot see.

## Step 4: a first test with a fake
<!-- bite: 0bb210b4-b144-48b8-9d37-7943fde5ff4b -->

The seam pays off immediately. Add a test project beside the app with the template's test shape — `dotnet new xunit -n MamaPutApi.Tests`, the project framework added to the solution by your usual template command, its exact spelling a first-compile check — and write the service's first test against a fake store. The fake answers `List()` with three controlled dishes and refuses the write operations it does not implement:

```csharp
using MamaPutApi.Features.Menu;
using Xunit;

public class MenuServiceTests
{
    private sealed class FakeMenuStore : IMenuStore
    {
        public List<Dish> List() => new()
        {
            new(7, "Fake rice", 1400, true),
            new(8, "Fake stew", 1600, true),
            new(9, "Fake beans", 900, false),
        };

        public Dish? Get(int id) => List().FirstOrDefault(d => d.Id == id);
        public Dish Create(NewDish input) => throw new NotSupportedException("fake is read-only");
        public void Replace(Dish dish) => throw new NotSupportedException("fake is read-only");
        public bool Delete(int id) => throw new NotSupportedException("fake is read-only");
    }

    [Fact]
    public void Specials_keeps_only_dishes_under_1500()
    {
        var svc = new MenuService(new FakeMenuStore());

        var specials = svc.Specials();

        Assert.Equal(new[] { 7, 9 }, specials.Select(d => d.Id).ToArray());
    }
}
```

No server starts, no port opens, no container exists, and the real store's seed is irrelevant: the test would still pass on a machine where the app's list held entirely different dishes. That independence is the point of the seam. `dotnet test` runs it like any other test project; the run itself is queued on LIVE 170, since no SDK exists on the authoring machine.

**Done when** the test project builds and the specials test passes over the fake alone — run it where a SDK exists; on the authoring machine it is written, not run.

## Seeing the fake test
<!-- bite: a10f9845-c21e-4a88-a136-493f559eb0ca -->

The test's whole world, pictured: a fake store with three controlled prices, the real service constructed over it by hand — plain construction, the container nowhere in sight — and the specials rule answering 2.

![The fake-store test: FakeMenuStore holds dishes 7, 8 and 9 priced 1400, 1600 and 900 naira, MenuService is constructed directly over the fake, Specials asks for prices under 1500 keeping 1400 and 900, so the answer is dishes 7 and 9, count 2, with no server, container or real store involved](../../../images/aspnet2-fake-test.svg)

## Worked example 2: the pin after wiring
<!-- bite: 8ab21bbf-1e2c-4063-8fe6-88694a969f2a -->

Count operations the routing way, over the same declarations: $2$ root maps in `Program.cs`, $6$ `Map...` calls in the endpoints file, registrations adding $0$ operations because a registration declares a type, not a route. The pin is $2 + 6 + 0 = 8$, still $5$ reads and $3$ writes. A reader who counts the two `Add...` lines into the pin has confused the lista with the tickets it serves — the same category error as counting middleware stations, one layer down.

## Worked example 3: a request through the graph
<!-- bite: 10a1faed-73c9-49d8-ae7e-c91a05e054d2 -->

Trace `GET /menu/2` from the seed menu after wiring:

1. **Endpoints.** The handler declares `MenuService svc`, so the framework resolves a service for this request before the lambda runs — scoped instance number one for this journey.
2. **Service.** `Get(2)` asks its store for dish $2$ and receives "Beans and plantain" at $1200$ naira from the one singleton list.
3. **Store.** The singleton built when the app started answers; its list still holds $3$ dishes, because a read changes nothing.

Back in the endpoints room the dish answers $200$, wrapped exactly as Structuring wrapped it. Three requests traced this way build $3$ scoped services and $1$ store — worked example 1's counts, now wearing a real journey.

## The C# in this lesson
<!-- bite: a9739cba-04fe-40ee-b092-5203b11f9b68 -->

1. **An interface as a constructor type**: `MenuService(IMenuStore store)` depends on the operations it needs, not on the class that happens to provide them. The declaration is the seam; swapping the implementation touches registrations, never the service.
2. **`builder.Services.AddSingleton<IMenuStore, MenuStore>()`**: Two type arguments — the type asked for, and the type built. The container supplies the second wherever the first is requested, for the lifetime named by the method.
3. **`AddScoped<MenuService>()`**: One new service per request scope. In Minimal APIs a request is the scope, so a handler parameter of this type arrives fresh for every journey and dies with it.
4. **Service parameters in handlers**: A lambda parameter whose type is registered is resolved from the container; a parameter matching a route slot, a query name or a body shape binds from the request. Both kinds share one parameter list.
5. **A fake that throws**: `throw new NotSupportedException(...)` on `Create`, `Replace` and `Delete` turns "the test did not expect a write" into a loud failure instead of a silent wrong answer. A fake should refuse honestly outside its one job.
6. **Plain construction in tests**: `new MenuService(new FakeMenuStore())` builds the same graph the container would, with the fake at the seam. The container is a convenience for the running app, never a prerequisite for testing a part.

## Common pitfalls and traps
<!-- bite: 8eefdb99-38e2-4777-bbab-0dce5713dc44 -->

1. **Registering after `Build()`.** The container is sealed when the app is built; a registration below that line is invisible, and the first request needing the service fails. Registrations live in phase one, with `CreateBuilder`, or they do not live at all.
2. **A scoped service over a transient store — or the reverse mistake.** The store is singleton because its list must be the one list. Register it transient or scoped and each request builds a fresh, empty-seeded store: dishes created by one request vanish for the next, a bug that looks exactly like the restart amnesia the database lessons will cure properly.
3. **Capturing a scoped service in a singleton.** A long-lived part that holds a per-request service keeps that one request's service forever — stale state answering for every later journey. The store is the only singleton here, and it holds data, not a service.
4. **Depending on the concrete store from a new part.** A second feature whose constructor names `MenuStore` cannot be tested over a fake and cannot swap implementations later. New dependencies take the interface; the registration stays the one place that names the real class.
5. **Counting registrations as operations.** Two `Add...` lines and three middleware stations are composition, not routes. The pin counts declared operations: $8$ before wiring, $8$ after, re-derived in worked example 2.
6. **Testing through the container when the seam suffices.** Resolving the service from a built container in a unit test couples the test to registration order for no gain. Construct over the fake directly; reserve container tests for the wiring itself.

## Check your understanding
<!-- bite: 9b52f1e1-d641-41f0-b258-760b6dfa16c8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd5f1c03" -->
   Where do the two registrations belong in `Program.cs`?

   - [x] Between `CreateBuilder(args)` and `builder.Build()`, in phase one
   - [ ] After `Build()`, beside the `Map...` lines
   - [ ] Inside `MenuEndpoints.MapMenuEndpoints`, next to the group

   <details><summary>Answer</summary>

   Phase one. The container closes at `Build()`; below that line a registration is invisible to the built app.

   </details>

2. <!-- q: exact id="56386369" answer="1" -->
   The store is registered singleton. Over $10$ menu requests, how many `MenuStore` instances does the container build?

   <details><summary>Answer</summary>

   $1$. Singleton means one for the app's life — the $1$ in worked example 1's count, whatever the request total.

   </details>

3. <!-- q: gap id="0645c316" answers="AddSingleton" -->
   Supplying `IMenuStore` with `MenuStore` for the app's life is the one call `builder.Services.___`.

   <details><summary>Answer</summary>

   `AddSingleton`. The lifetime decides the reuse; the two type arguments decide which type is asked for and which is built.

   </details>

4. <!-- q: mcq id="7b65750b" -->
   A handler declares `(int dishId, MenuService svc, NewDish input)`. Where does `input` come from?

   - [ ] The container, freshly built per request
   - [x] The request body, because `NewDish` matches no registration
   - [ ] The store, through the service

   <details><summary>Answer</summary>

   The body. Registered types resolve from the container; the rest bind from the request by slot, query name or body shape.

   </details>

5. <!-- q: open id="932ba2c8" -->
   Why is `MenuService` scoped rather than singleton in the registration block?

   <details><summary>Answer</summary>

   The service holds no shared state — only rules over the store — so one per request is enough and safe. Scoped also leaves room for per-request state later without sharing it across journeys, and matches the lifetime the data lessons need for connection-borrowing repositories. The singleton is the store, because its list and lock must be the one list and lock.

   </details>

6. <!-- q: exact id="17adcc09" answer="2" -->
   A fake store holds dishes priced $1400$, $1600$ and $900$. The specials rule keeps prices under $1500$. How many specials?

   <details><summary>Answer</summary>

   $2$: $1400 < 1500$ and $900 < 1500$ are true; $1600 < 1500$ is false — the fake test's counted answer.

   </details>

## Check your understanding: worked problems
<!-- bite: c3510a5c-c827-4098-9b4a-adc912d74e3a -->

1. <!-- q: exact id="7fc9e402" answer="10" -->
   A scoped service serves $10$ requests, and a singleton store serves the same $10$. How many instances does the container build across the two registrations?

   <details><summary>Answer</summary>

   Scoped: $10$, one per request. Singleton: $1$. Total $10 + 1 = 11$ instances — the lifetime column of worked example 1, with bigger numbers.

   </details>

2. <!-- q: exact id="cfbbc090" answer="0" -->
   `Program.cs` still contains the line `var svc = new MenuService(new MenuStore());` below the registrations. How many hand-built instances does the running app use?

   <details><summary>Answer</summary>

   $0$ are used by the endpoints — they resolve the service by parameter — but the line still builds a second, orphan store whenever the root runs. Delete it: an unused constructor call is a silent second pantry, and the grep in Practice is how you prove it is gone.

   </details>

3. <!-- q: exact id="59f5e6de" answer="8" -->
   After wiring, the root holds $2$ `MapGet` lines, the endpoints file holds its $6$ `Map...` calls, and the registrations block holds $2$ `Add...` lines. What is the pin?

   <details><summary>Answer</summary>

   $2 + 6 = 8$ operations, $5$ reads and $3$ writes. Registrations declare types, not routes, and add $0$ to the pin.

   </details>

4. <!-- q: open id="c7de85a3" -->
   A test needs `MenuService.Specials()` over dishes priced $2000$ and $700$ only. Name the seam, the fake's answer, and the expected result.

   <details><summary>Answer</summary>

   The seam is the `IMenuStore` constructor parameter. The fake's `List()` returns the two controlled dishes and its writes throw `NotSupportedException`. Expected: specials keeps only the $700$ dish — $700 < 1500$ true, $2000 < 1500$ false — count $1$, with no container built.

   </details>

## Practice — independent task
<!-- bite: 69eda85d-20d8-4d89-98f6-ba4b098bd704 -->

1. Delete the hand-built lines and confirm by grep that `new MenuStore()` and `new MenuService(` occur nowhere in `Program.cs`; the only constructions left are the fake test's.
2. Add a second test over a differently seeded fake: `Get(9)` returns the fake's dish $9$ (absent, so `null`), and `List()` filtered by unavailable keeps exactly the dishes the fake marked unavailable. State each expected count before running.

**Done when** the registrations sit before `Build()`, every curl from Structuring answers identically through container-built parts, the pin re-derives to $8$, and both fake tests pass with no server started.

## Your project so far
<!-- bite: 774ce9f0-8c9c-46f1-b312-56fc3cd83bfa -->

```text
mama-put-api/
├── <project>.csproj          ← the template's one project file from lesson 001
├── Program.cs                ← the composition root: 2 registrations before Build(),
│                                 the 3 middleware lines in order, 2 root declarations,
│                                 MapMenuEndpoints(app), Run()
├── appsettings.json          ← template configuration, still untouched
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← Dish, NewDish, DishChanges records
│       ├── MenuStore.cs      ← IMenuStore plus MenuStore: the list, next id 4, the lock
│       ├── MenuService.cs    ← the rules, now over IMenuStore
│       └── MenuEndpoints.cs  ← MapGroup /menu: handler parameters carry the service
├── Shared/
│   └── ErrorBodies.cs        ← DishNotFound(): the one temporary error body, shared
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore plus the specials test, no server
```

Eight files on the main track plus one test file, operations still pinned at $8$: $2$ registrations changed who builds the parts, not what the app answers. (A project that built the orders practice in Structuring carries its feature files alongside, wired the same way.)

## Tradeoffs, limits and extensions
<!-- bite: 10cf8970-f3fc-40da-83da-2420e2c35f7c -->

The built-in container was chosen over hand construction kept forever and over a scanning container in another framework's style, because ASP.NET Core's registrations are visible in one block at the root — the wiring diagram is greppable and diffable — at the cost of failures that surface at first request rather than at compile time. The interface seam costs one extra type in the menu feature and buys the fake test plus the repository swap the data lessons will perform by changing a registration, not the service. Scoped services over a singleton store is the conservative lifetime pairing: it spends one small allocation per request to keep per-request state impossible to share by accident.

## Before moving on
<!-- bite: 9562b177-ae8d-4208-b142-14321cf6d2d1 -->

The root now declares instead of constructing, the endpoints ask instead of receiving, and the service is testable over a fake with nothing else started: $2$ registrations, $1$ singleton, $1$ scoped, pin still $8$.

But nothing yet stands between a client and the service except the staff guard. A `POST /menu` with no name and a price of `"free"` — or of $0$ — still creates a dish, because nobody has said what good input is, let alone enforced it. Describing good input on the records themselves is next.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|008 — Input Validation 1: Describing Good Input]]. Describing good input, stripping unknown fields, coercing URL text, and one schema giving one type.

## Related
<!-- bite: 1516044c-ef88-4d9e-aa1a-866d1e9e652f -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|006 — Structuring an ASP.NET Core App]] — the hand-built root and layers replaced here
- [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies in Spring Boot]] — the same seam found by scanning stereotypes
- [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies in Express]] — the same graph wired by hand, with no container

## About this lesson
<!-- bite: 5b7899ef-9dbf-45de-b9f0-7e65ec1a3277 -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine, so the two registrations, the handler-parameter resolution, the lifetime counts and the fake test are what they should do, modelled in `scripts/diagrams/aspnet_batch2.py` (registrations $2$: $1$ singleton, $1$ scoped; $3$ requests build $1$ store and $3$ services; fake specials $[7, 9]$ over prices $1400, 1600, 900$; pin $8$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the SDK and feed check first, then the registration order against `Build()`, the `dotnet new xunit` template spelling, and the fake test's first run.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: the built-in container, lifetimes, and a first test with a fake.
- **Sources:** this stub's topic list (building parts from their dependencies, a composition root, and a first test with a fake), the index line for 007, and the Spring Boot and Express wiring lessons read for this batch — with the ASP.NET divergence pinned in the open: a built-in container declared in the root, against Spring's scanned stereotypes and Express's hand-wired factories.
