---
id: 25b2602c-bba3-4d73-a7a3-a3a40e234944
---

# The Standard Library and Ecosystem

**The standard library is the ready-made code that ships with .NET, and the ecosystem is the wider world of packages and tools around C# — so most real programmes, `menu/` included, spend their time calling library code they did not write.**

## Before you start
<!-- bite: ff4abbad-0d10-4dec-b6ca-80bd8b214424 -->

You should have `menu/` from [[languages/07-csharp/10-pattern-matching-and-modern-csharp|10 — Pattern Matching and Modern C#]]: order states decided by switch arms, discounts by property pattern, and the modern shapes with their honest limits attached.

After this lesson you will be able to:

1. Map a `menu/` task — reading names, building a receipt line, totalling a bill — to the area of the standard library that does it, and name the type.
2. Predict a UTF-8 byte count for a receipt line, and say why plain letters and the naira sign cost different amounts.
3. State the three traps by rule: reuse `HttpClient`, carry instants in `DateTimeOffset`, never use `Random` for secrets.
4. Count dependency-injection lifetimes and Entity Framework query shapes in the model, and name the bug where a scoped service is captured by a singleton.

`menu/` now decides by pattern and is written without the old ceremony. What it still does by hand — reading names, counting bytes, totalling money, knowing the time — is exactly what the library around it is for.

## What the standard library and ecosystem are
<!-- bite: 53e824da-15cc-44af-879d-2db1da67c1e0 -->

Remember the library watched from inside `menu/` for ten lessons — `Console`, `List`, `Task`, `Span`, all called and never examined as a *set* behind the programme? The set has a name for its shipped part and another for everything gathered around it. The shipped part, the base class library, is the code every .NET programme already has. The ecosystem is the rest: packages other people publish, and the web and data frameworks built on top. This lesson walks the shipped part over `menu/`'s own tasks, counts the two patterns that bite in production — service lifetimes and ORM queries — and marks, by name, the parts this subject deliberately does not teach.

## Think of it like this
<!-- bite: a11b78b0-72e2-4ed1-87d8-f564ffec0b37 -->

Think of a restaurant kitchen before anyone cooks. The pantry shelves are already stocked — rice, beans, oil, salt, every knife in its block — and what the kitchen sells is cooking, not growing rice. The market down the road is the wider world: suppliers you order from when the pantry runs out, ordered in, checked, and put away on a shelf of their own. A good kitchen knows which shelf every ingredient came from before it starts cooking.

**Where the analogy stops working.** Pantry stock does nothing until someone cooks with it, and library code does nothing until a programme calls it — the shelf is not the meal. And unlike a pantry, the shipped shelves arrive with the building but can be removed at compile time by trimming: code the programme never calls may simply not be carried, which is why the same library can weigh very differently in different builds, in [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]]'s territory.

## Where we stopped
<!-- bite: b92f8248-a38f-4a3f-ba43-bf9f2c747237 -->

`menu/` carries nine files and decides by pattern, but it is still a programme that hard-codes its dish names, builds its lines character by character, and constructs everything it uses directly inside `Program.cs`. It has no clock, no file reading, and no named services for another part of the programme to receive. This lesson reads the names through the library's file and text types, totals the bill the library's way, gives the menu a clock and composed services, and counts — in the model, not on a live database — the queries a data layer would spend.

## Terms used in this lesson
<!-- bite: ecc765b2-23d5-4b79-9201-ab38c2e749d5 -->

1. **Base class library (BCL)**: The standard library that ships with .NET — the types every programme can call without adding anything. A concrete example: `File`, `Path`, `Encoding` and `DateTimeOffset` are already there.
2. **Ecosystem**: The wider world gathered around the language — published packages, tools and frameworks other people maintain. A concrete example: a logging package added by name from NuGet is ecosystem, not BCL.
3. **Composition**: Assembling a programme from services handed to it, rather than each part constructing what it needs. Dependency injection below is composition with rules.
4. **Lifetime**: In dependency injection, how long one constructed service instance is kept before a new one is made — one per process, one per request, or one per resolution, the three the next sections count.

## Terms used in this lesson: composition, generation and reflection
<!-- bite: df19449a-5495-42dc-8d76-2609381a6453 -->

5. **Dependency injection (DI)**: Handing a class the services it needs instead of letting it create them, so the caller — usually a composition root — decides which instances exist and how long they live. It is in the platform here, not bolted on.
6. **Reflection**: Code that inspects types and members at run time — asking a type for its properties by name while the programme runs. It can reach types the compiler could not see, and it pays for that reach in speed and lost checking.
7. **Source generator**: Code that runs *during compilation* and writes more C# for the compiler to compile — for example the JSON helpers generated from a type's shape. Writing depth on generators is a named gap in this subject.
8. **Interop**: Calling code that is not .NET — operating-system functions, native libraries. Platform invoke, usually written P/Invoke, is its spelling here, and teaching its depth is likewise a named gap.

## The BCL
<!-- bite: 3e5acc7c-8cba-4a10-b777-c62e59327943 -->

.NET's Base Class Library is large and unusually coherent — one vendor, one design review, consistent naming.

| Need | Type |
|---|---|
| Files and paths | `File`, `Directory`, `Path`, `FileStream` |
| HTTP | **`HttpClient`** |
| JSON | **`System.Text.Json`** |
| Dates | `DateTime`, **`DateTimeOffset`**, `TimeSpan`, `DateOnly`/`TimeOnly` |

## The BCL: the rest of the table
<!-- bite: 978792d3-5ae3-4f61-9e1a-63e6016a1f94 -->

The remaining rows of the same table — the parts `menu/` calls less often, so their names here, their depth where they belong:

| Need | Type |
|---|---|
| Regex | `System.Text.RegularExpressions` |
| Crypto | `System.Security.Cryptography`, `RandomNumberGenerator` |
| Concurrency | `Task`, `Channel<T>`, `SemaphoreSlim`, `Interlocked`, `Concurrent*` |
| Logging abstraction | `Microsoft.Extensions.Logging` |
| Config | `Microsoft.Extensions.Configuration` |
| DI | `Microsoft.Extensions.DependencyInjection` |

Three traps in this table are worth naming in their own bites now, because each has caused real production incidents: the reused HTTP client, the unambiguous instant, and the secure random source.

## Files, paths and streams
<!-- bite: e1e5c376-af84-40c0-8e2e-24f622fdb9e9 -->

Reading dish names off disk is the first `menu/` task the library takes over — one call for the whole file, or a stream when the file is too big to hold at once. These are fragment spellings, labelled as such: no file was read by this vault, so no output is claimed for them.

```csharp
var lines = File.ReadAllLines("dishes.txt");          // whole file, one call
var path = Path.Combine("menu-data", "dishes.txt");   // separators done right, per OS
using var reader = new StreamReader(path);            // a stream, disposed on the way out
```

`Path.Combine` exists so separators are never typed by hand for one operating system and broken on another — the Windows-shaped assumption [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]] warned about, avoided in one call. The `using` is the disposal rule from [[languages/07-csharp/08-memory-gc-and-spans|08 — Memory, GC and Spans]], applied to a reader instead of a buffer.

## Text, encoding and JSON
<!-- bite: e40b8ac7-34f4-4f12-b70c-fea12d7bcdc4 -->

Text crosses the boundary between characters and bytes through an *encoding*, and UTF-8 is the one that matters here: plain ASCII letters cost $1$ byte each, other characters cost more, and the count is knowable before any file is touched — Worked example 1 counts it. The byte-count spelling the menu step uses is a fragment:

```csharp
int bytes = Encoding.UTF8.GetByteCount(text);         // spelling; the count is modelled below
```

JSON is the boundary format for structured text, and `System.Text.Json` is the shipped serialiser — the spelling, again as a fragment with no claimed output:

```csharp
var json = JsonSerializer.Serialize(draft);           // spelling only; field survival is modelled in the diagram script
```

Raw string literals from [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]] are what such JSON looks like when a person writes it by hand. Deep JSON work, and the source generators that speed it up under Native AOT, are named gaps below, not taught here.

## Numbers, dates and randomness
<!-- bite: 313c5f0a-cd66-4581-bee2-ad7ebb0625d5 -->

Money on `menu/` is already `decimal` — the prices are written $2500$m, $1400$m, $900$m — and that choice is a library fact worth stating once: `decimal` is the base-10 type that represents money amounts exactly as written, where binary floating point approximates them. The total the model counts is whole units: $2500 + 1400 = 3900$, then $3900 + 900 = 4800$. `Math` and the numerics types sit beside it for the operations money does not need.

**`DateTime` is ambiguous; `DateTimeOffset` isn't.** `DateTime` carries a `Kind` (Utc/Local/Unspecified) that is easy to lose across serialisation. **Store UTC, use `DateTimeOffset` for anything with a real instant**, and `DateOnly` for birthdays and calendar dates → [[languages/06-python/11-the-standard-library|the same rule in Python]]. The modelled conversion in Worked example territory: $12{:}30$ at offset $+1$ hour is $12 - 1 = 11$, so $11{:}30$ UTC — one subtraction, asserted in the model.

**`Random` is not secure.** For tokens, passwords or anything an attacker benefits from predicting, use `RandomNumberGenerator` → [[cybersecurity/05-cryptography/index|cryptography]]. The spelling is `RandomNumberGenerator.GetInt32(...)`, a fragment here; the rule is the reusable part, and like the HTTP rule below it is stated, not run.

## HttpClient, reused not remade
<!-- bite: 7f3e7e51-c93d-48ff-9874-0e2353d81d8c -->

**`HttpClient` must be reused, not created per request.** A `using var client = new HttpClient()` in a loop exhausts sockets — disposed clients leave connections in `TIME_WAIT` → [[networking/06-tcp-connection-lifecycle|TCP]]. **Use `IHttpClientFactory`**, which also handles DNS rotation, which a long-lived static `HttpClient` does not.

The model counts the shape plainly: $100$ requests against $1$ reused client, against $100$ clients created one per request. Which of those exhausts sockets in practice is a stated rule of the platform, labelled reference in "About this lesson" — no request was made, and no socket count was observed, here.

## Seeing the library over the menu tasks
<!-- bite: 1573a31c-23b9-415c-85dd-25d83b6fe7be -->

The table and the traps above, drawn over the jobs `menu/` actually has. The diagram model asserts the receipt line's $19$ bytes, the bill's $4800$ before delivery, and the $12{:}30$-to-$11{:}30$ conversion before drawing — the boundary box at the bottom is drawn to the same size as the knowledge it carries: named, not taught here.

![The base class library mapped over menu tasks: files and paths read the menu, text and encoding build a receipt line of 19 bytes, decimal numbers total 2500 plus 1400 plus 900 as 4800, DateTimeOffset converts 12:30 at plus 1 to 11:30 UTC, one reused HttpClient carries requests, dependency injection composes services by lifetime, and ASP.NET Core and Entity Framework Core are named at the boundary in backend frameworks](images/cs-bcl-ecosystem.svg)

## Step 1: MenuFiles.cs on menu/
<!-- bite: a5e2b29d-a07f-4460-9536-e87a28214345 -->

Create `MenuFiles.cs` in `menu/` — the file-and-text work of the last bites, as two small functions:

```csharp
using System.Text;

public static class MenuFiles
{
    public static string ReceiptLine(string[] names) => string.Join(";", names) + ";";
    public static int Utf8Bytes(string text) => Encoding.UTF8.GetByteCount(text);
}
```

Nothing here is clever, on purpose: the library does the joining and the counting, and `menu/` keeps the two decisions — the separator, and that the count is UTF-8's.

## Step 1 continued: spend it in Program.cs
<!-- bite: bd725b99-b7ad-4edb-b28b-4c686b5303dc -->

Now spend both functions from `Program.cs`:

```csharp
var names = new[] { "Jollof", "Beans", "Salad" };
var line = MenuFiles.ReceiptLine(names);
Console.WriteLine(line);
Console.WriteLine(MenuFiles.Utf8Bytes(line));
Console.WriteLine(MenuFiles.Utf8Bytes("₦"));
```

**Done when** the programme should print `Jollof;Beans;Salad;`, then $19$, then $3$ — the joined line, its UTF-8 byte count, and the naira sign's three bytes, all modelled in the diagram script and asserted there before the picture was drawn.

## Dependency injection, built in
<!-- bite: ccdb9751-6378-4eec-bcf6-abd5eee625b9 -->

**This is a genuine structural difference from most ecosystems.** DI isn't a framework you add; it's in the platform, and the whole ASP.NET Core stack is built on it. The platform spelling — a labelled fragment, with the web hosting it belongs to named at the boundary rather than taught in this subject:

```csharp
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSingleton<IClock, SystemClock>();      // one, forever
builder.Services.AddScoped<IOrderService, OrderService>(); // one per request
builder.Services.AddTransient<IEmailSender, SmtpSender>(); // one per resolution
builder.Services.AddHttpClient<GitHubClient>();

var app = builder.Build();
```

## The three lifetimes and the capture bug
<!-- bite: 8fc4269a-3e5a-4596-9c64-a1ec77df7666 -->

**The three lifetimes, and the bug they cause:**

| | One instance per | Use for |
|---|---|---|
| **Singleton** | Process | Stateless services, caches, config |
| **Scoped** | Request | Anything holding per-request state — a `DbContext` |
| **Transient** | Resolution | Cheap, stateless, short-lived |

**The classic bug: injecting a Scoped service into a Singleton.** The scoped service is then captured for the lifetime of the singleton — so a `DbContext` meant to live for one request lives forever, accumulating tracked entities and becoming thread-unsafe. **.NET detects this at startup in development** (`ValidateScopes`), which is worth leaving on.

**Why this matters beyond convenience:** because DI is universal here, C# code is *structurally* testable — you substitute an interface rather than patching. It's the practical answer to the Singleton problem → [[concepts/interview/02-patterns-code-quality-and-review|why Singleton is global state]]. The instance counts behind the table are Worked example 2.

## Step 2: compose the menu services
<!-- bite: c7824d76-22cf-4525-b47e-a1694896e322 -->

Give `menu/` the clock the platform fragment promised, as its own file — interfaces first, then the one shipped implementation:

```csharp
public interface IClock
{
    DateTimeOffset Now { get; }
}

public sealed class SystemClock : IClock
{
    public DateTimeOffset Now => DateTimeOffset.UtcNow;
}
```

Create `Clocks.cs` with that shape. The registration spelling from the platform fragment — `AddSingleton<IClock, SystemClock>` on a `ServiceCollection`, then `BuildServiceProvider()` — is a fragment for the console programme, labelled as such: no provider was built by this vault and no resolution output is claimed. **Done when** `menu/` has `Clocks.cs`, the programme still should print Step 1's three lines unchanged, and you can say which lifetime `IClock` was registered with and why a clock tolerates being a singleton: it holds no per-request state.

## The packages you'll actually meet
<!-- bite: ca04a303-3c82-443a-8a85-1645ac444573 -->

| | |
|---|---|
| **ASP.NET Core** | Web APIs, MVC, Blazor, SignalR — **in the SDK, not a package** |
| **Entity Framework Core** | The default ORM → [[databases/index\|databases]] |
| **Dapper** | Micro-ORM; you write the SQL. Faster, more control |
| **Serilog** | Structured logging → [[devops/07-observability/index\|observability]] |
| **xUnit / NUnit** | Testing — the next lesson's whole subject |

## The packages you'll actually meet: the rest
<!-- bite: 4117c4a7-ccef-40ef-a630-adb76b3f3ff8 -->

| | |
|---|---|
| **FluentValidation** | Validation rules as code |
| **MediatR** | In-process messaging; popular, and easy to overuse |
| **Polly** | Retries, circuit breakers, timeouts |
| **BenchmarkDotNet** | **The standard microbenchmark tool**, and genuinely excellent |
| **AutoMapper** | Object mapping. Widely used, widely regretted — it hides mistakes the compiler would catch |

ASP.NET Core's row carries the boundary of this subject in one line: it is *in the SDK* — part of what the platform ships — and teaching web hosting in it belongs to [[backend/frameworks/index|backend/frameworks]], stated here and not taught here.

## NuGet and composition, honestly
<!-- bite: ba87dac6-39fe-4bcf-9ccc-b07d373009b1 -->

**NuGet** is the package manager; `dotnet add package` is the interface. The spelling, as a fragment — no package was restored by this vault, so no restore output exists to claim:

```bash
dotnet add package Serilog
```

Composition honesty, stated once: adding a package changes the project file, pins a version someone must defend later, and pulls a dependency tree into the build. That is a decision, not a free upgrade, and it is why this lesson adds no package to `menu/`: the parts used so far ship with the platform, and the parts that do not — web hosting, a database — are the boundary subjects named above. What ships in the SDK and what arrives by NuGet is the distinction the packages table is really teaching.

## EF Core, and the trap
<!-- bite: 98fa2355-e83a-43a6-b2eb-9266b5a88da9 -->

Entity Framework Core is the default ORM — the object-relational mapper that turns queries into SQL. The eager shape, a fragment spelling with no query run here:

```csharp
var orders = await db.Orders
    .Include(o => o.Customer)                     // eager load — avoids N+1
    .Where(o => o.Total > 100)
    .AsNoTracking()                               // read-only: faster
    .ToListAsync(ct);
```

**The N+1 problem is identical to every other ORM's** → [[backend/frameworks/django/02-the-core-backend/002-django|Django]]:

```csharp
foreach (var o in db.Orders.ToList())     // 1 query
    Console.WriteLine(o.Customer.Name);   // + 1 per order
```

## EF Core, and the trap: the fix and the boundary
<!-- bite: 6ec4b418-feb7-4085-95db-56aadaf9f74a -->

The fix is one eager load, and the boundary around it is the part that bites.

**`Include` is the fix; lazy loading is the cause.** And `AsNoTracking` on read-only queries is free performance — the change tracker is doing work you're throwing away.

**The `IQueryable` boundary matters most here** — `.ToList()` in the wrong place moves the filter from SQL into C# and loads the whole table → [[languages/07-csharp/04-collections-and-linq|note 04]]. The query arithmetic itself is Worked example 3; the SQL a real query generates is backend-framework territory, counted there against a live database.

## Reflection, honestly
<!-- bite: 39eab4b1-599b-4782-82eb-e2f2106baad7 -->

Reflection's honest shape: it reaches types and members by *name at run time*, so the compiler cannot check the name, and every reach costs time the direct call does not. The spelling, as a fragment with no claimed output:

```csharp
var dishType = typeof(Dish);
var price = dishType.GetProperty("Price");        // a string where a reference would do
```

`menu/` does not need it — records, generics and interfaces already say everything the programme asks — and that is the general rule presentation: reach for reflection only at true boundaries that must discover shapes they cannot name, such as serialisers and DI containers, and prefer source generators there where the shape is known at compile time. Under Native AOT in [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]], reflection-heavy paths are restricted by trimming, stated there as a rule. Nothing in this lesson ran a reflection call.

## Source generators and interop: the named gaps
<!-- bite: 99674771-8037-4770-9c8d-592f45555186 -->

Three areas are named here so their absence is a decision on the record, not a hole nobody mentioned — the same three the subject lists as missing from its coverage:

1. **Source generators**: compile-time code generation, including the `System.Text.Json` generators that exist precisely for Native AOT. Their shape is one paragraph above; their depth is not taught in this subject.
2. **Interop, spelled P/Invoke**: calling operating-system and native-library functions from C#, with `[DllImport]` as the attribute spelling. Stated, not taught — `menu/` stays inside the managed world.
3. **Roslyn as a platform**: the compiler exposed as a library for writing analyzers of your own. Analyzers *used* are [[languages/07-csharp/12-testing-and-tooling|lesson 12]]; analyzers *written* are a gap.

Each is a real door in the language. Naming them here means a reader who meets one later knows it was deferred on purpose, and where the deferral sits.

## What .NET does badly
<!-- bite: 07b217e3-db5a-4488-af5c-41ecf2dd8bcd -->

**Windows-shaped assumptions** persist in older libraries and in a lot of documentation, even though the platform is genuinely cross-platform now.

**The ecosystem is narrower than the JVM's or Python's** for data science, ML and scientific computing — ML.NET exists and is not where the field is.

**Microsoft dependency.** Open source, .NET Foundation governed, and still overwhelmingly one company's roadmap. **Some people consider that a risk; it's a legitimate input to a trade study** → [[systems-engineering/08-trade-studies|trade studies]].

## Worked example 1: the bytes in the receipt line
<!-- bite: 6d4bc8f6-4b26-44b2-b95b-e146cae4a168 -->

Building `Jollof;Beans;Salad;` and counting its UTF-8 bytes, one addition per line:

1. **First name.** `Jollof` is $6$ letters. Add the separator: $6 + 1 = 7$. Running line: `Jollof;`.
2. **Second name.** `Beans` is $5$ letters, plus its separator $1$ gives $6$. Add to the running line: $7 + 6 = 13$. Running line: `Jollof;Beans;`.
3. **Third name.** `Salad` is $5$ letters, plus $1$ separator: $6$. Add: $13 + 6 = 19$.
4. **Bytes.** Every character so far is a plain ASCII letter or `;`, so each costs $1$ byte: $19$ characters, $19$ bytes — Step 1's second printed line.
5. **The other case.** The naira sign `₦` is one character and $3$ UTF-8 bytes in the model — Step 1's third printed line. One character, three bytes: the variable-length rule in a single sign.

**Answer:** the line is $19$ characters and $19$ bytes; `₦` alone is $1$ character and $3$ bytes — both asserted in the diagram model.

## Worked example 2: lifetimes, counted
<!-- bite: eecae166-c3d9-410e-8c58-2b6de42f946e -->

Three resolutions-hours through the modelled lifetimes, counted as distinct instances:

1. **Singleton.** Resolution 1: $+1$ instance, running total $1$. Resolution 2: same instance, total stays $1$. Resolution 3: same instance, total stays $1$. **Distinct instances: $1$.**
2. **Scoped.** Request A resolves its service twice: $1$ instance for that request. Request B resolves twice: $1$ more. **Distinct instances across the two requests: $1 + 1 = 2$.**
3. **Transient.** Resolution 1: $1$. Resolution 2: $+1$, total $2$. Resolution 3: $+1$, total $3$. **Distinct instances: $3$.**

**Answer:** singleton $1$, scoped $1$ per request ($2$ across two requests), transient $3$ — asserted in the model, where the count is *distinct instances*, the number the capture bug stretches: a scoped service captured by a singleton is counted on the singleton's row, forever.

## Worked example 3: five queries against one
<!-- bite: 7837e5f8-83ba-4b01-91d9-44a7cf1a9e9f -->

Printing the customer name of $4$ orders, the lazy way first, one query per line:

1. **Load the orders.** $1$ query loads all $4$ orders, customer references still unloaded.
2. **Order 1's customer.** $1 + 1 = 2$ queries so far.
3. **Order 2's customer.** $2 + 1 = 3$ queries.
4. **Order 3's customer.** $3 + 1 = 4$ queries.
5. **Order 4's customer.** $4 + 1 = 5$ queries — the N+1, counted: $1$ plus one per order.

The eager way: the same $4$ orders with `.Include(o => o.Customer)` load customers in the first query — **$1$ query in all**. Difference: $5 - 1 = 4$ queries saved, one per order beyond the first load.

**Answer:** naive $5$, eager $1$, saving $4$ — asserted in the model as query *shapes*. No database was queried; the counts are what the two spellings above describe, and a live SQL log is the backend subjects' evidence, not this lesson's.

## The C# in this lesson
<!-- bite: 49f8cf82-6dca-4c5a-b419-e62ee1921b3b -->

1. **One library, two shelves**: the BCL ships with every programme; the ecosystem — NuGet packages, ASP.NET Core, Entity Framework Core — is gathered around it, and the SDK-versus-package line is a real boundary.
2. **Traps as rules**: reuse `HttpClient` or exhaust sockets, carry instants in `DateTimeOffset` or lose the offset, use `RandomNumberGenerator` where an attacker cares — each stated, none run here.
3. **DI lifetimes**: singleton, scoped and transient are distinct-instance counts, and a scoped service captured into a singleton is the platform's classic lifetime bug, detectable at startup in development.

## The C# in this lesson: data, reflection and the gaps
<!-- bite: acfd60e6-9c52-41b6-875e-dd86c2da4386 -->

The remaining points are the data layer and the honest edges:

4. **The ORM trap is arithmetic**: lazy customer access costs $1 + N$ queries for $N$ orders; `.Include` makes it $1$, and `.ToList()` in the wrong place hauls the table into memory instead — the [[languages/07-csharp/04-collections-and-linq|lesson 04]] boundary again.
5. **Reflection by name**: run-time member lookup trades compile-time checking for run-time reach, with trimming restrictions under AOT — a boundary tool, not a `menu/` tool.
6. **Named gaps stay named**: source generators, P/Invoke interop and Roslyn-as-a-platform are deferred on the record, as are ASP.NET Core's depths, which belong to backend frameworks.

## Common pitfalls and traps
<!-- bite: 21306ec1-c6f1-4536-a54d-8d95cace3d33 -->

1. **A new `HttpClient` per request.** Each disposed client strands its connections in `TIME_WAIT`; on a busy loop the sockets run out before the work is noticed. Reuse one, or take clients from `IHttpClientFactory` — which also rotates DNS.
2. **Losing an instant's offset.** A `DateTime` serialised without its `Kind` read back on another machine is a different moment wearing the same numbers. `DateTimeOffset` carries the offset in the value; store UTC.
3. **Predictable randomness for secrets.** `Random` is seeded and guessable in the ways that matter for tokens. Where prediction costs money, `RandomNumberGenerator` is the only spelling in this lesson.

## Common pitfalls and traps: continued
<!-- bite: ae287bee-385a-4040-a922-90078f669e25 -->

The remaining traps are about lifetimes, queries and boundaries:

4. **Scoped captured by singleton.** The instance count is the tell: what should be $1$ per request behaves as $1$ per process, accumulating state and thread unsafety. Leave `ValidateScopes` on in development and let startup say it.
5. **Materialising before filtering.** `.ToList()` before `.Where` moves the filter into C# and hauls every row across — $1000$ rows carried to keep $7$ in the model's count. Filter in the query, materialise at the boundary.
6. **Packages as free upgrades.** Every `dotnet add package` pins versions and a dependency tree; composition is a decision recorded in the project file, not a shelf you browse idly.
7. **Reading the boundary as coverage.** ASP.NET Core and Entity Framework Core are named here because a `menu/` reader meets their names in every job advertisement — their teaching lives in backend frameworks, and pretending otherwise would be the trap.

## Check your understanding
<!-- bite: d60e2ada-043c-4c7a-8bfc-6b83f1f37c81 -->

Try each one before you open the answer.

1. <!-- q: mcq id="780a1e15" -->
   Why must `HttpClient` be reused rather than created per request?

   - [ ] A new client is slower to construct, and that is the whole problem
   - [x] Disposed clients strand connections in TIME_WAIT, so a loop exhausts sockets — and a static client also misses DNS rotation, which `IHttpClientFactory` handles
   - [ ] `HttpClient` constructors are private after the first call

   <details><summary>Answer</summary>

   Socket exhaustion and stale DNS. Reuse one client through the factory: fewer sockets, and addresses refreshed underneath you, instead of a new stranded connection per request.

   </details>

2. <!-- q: exact id="9adfdb0c" answer="19" -->
   `MenuFiles.ReceiptLine` joins `Jollof`, `Beans` and `Salad` with `;` separators and a trailing `;`, giving `Jollof;Beans;Salad;`. How many UTF-8 bytes does that line cost?

   <details><summary>Answer</summary>

   $19$ — every character is ASCII, so characters and bytes coincide: $7 + 6 = 13$, then $13 + 6 = 19$.

   </details>

3. <!-- q: gap id="605ca657" answers="DateTimeOffset" -->
   An instant that must survive serialisation without losing its UTC offset belongs in a `___`, not a bare `DateTime`.

   <details><summary>Answer</summary>

   `DateTimeOffset` — the offset travels inside the value, where `DateTime.Kind` can be dropped on the way out.

   </details>

4. <!-- q: open id="df70efbd" -->
   A scoped `DbContext` is injected into a singleton service. What goes wrong, in instance-count terms, and what startup setting catches it in development?

   <details><summary>Answer</summary>

   Model answer: the context that should count as $1$ instance per request is captured by the singleton and counts as $1$ per process — living forever, accumulating tracked entities and losing thread safety. `ValidateScopes` detects the capture at startup in development.

   </details>

5. <!-- q: mcq id="7274eaf7" -->
   Which of these arrives *in the SDK* rather than by NuGet package?

   - [ ] Serilog
   - [ ] Dapper
   - [x] ASP.NET Core — in the SDK, not a package

   <details><summary>Answer</summary>

   ASP.NET Core ships in the SDK. Serilog and Dapper are NuGet packages — added by name, pinned by version, exactly the composition decision the NuGet bite describes.

   </details>

6. <!-- q: exact id="66b32437" answer="5" -->
   Four orders are loaded, then each order's customer is read lazily, one extra query per order. How many queries in all?

   <details><summary>Answer</summary>

   $1 + 4 = 5$ — one load, then $2$, $3$, $4$, $5$ as each customer is touched. With `.Include` the same work is $1$ query.

   </details>

## Check your understanding: worked problems
<!-- bite: 8c6558cc-e1f0-4eac-bc3d-19ec552ca84b -->

1. <!-- q: exact id="cfc357cf" answer="6" -->
   The modelled UTF-8 counts are $1$ byte per plain letter and $3$ bytes for `₦`. How many bytes is `₦Ada`?

   <details><summary>Answer</summary>

   $3 + 1 + 1 + 1 = 6$ bytes — the sign costs $3$, each of the three letters $1$.

   </details>

2. <!-- q: exact id="b2f31863" answer="7" -->
   A pickup is booked at $09{:}00$ with offset $+2$ hours. Modelled as a UTC hour: $9 - 2 = ?$ Give the hour number.

   <details><summary>Answer</summary>

   $7$ — $09{:}00$ at $+2$ is $07{:}00$ UTC, the same one-subtraction shape as the lesson's $12{:}30$ case.

   </details>

3. <!-- q: gap id="5e833961" answers="Include" -->
   In Entity Framework Core, eagerly loading customers with the orders — so the loop spends $1$ query instead of $5$ — is done with `___(o => o.Customer)`.

   <details><summary>Answer</summary>

   `Include` — the eager load that folds the per-order queries into the first one.

   </details>

4. <!-- q: open id="b2660032" -->
   A clock service is registered transient but resolved once at startup and stored in a field. Predict its distinct-instance count after three more resolutions through that field, and name the lifetime lesson this illustrates.

   <details><summary>Answer</summary>

   Model answer: $1$ instance serves all three — storing a transient in a field captures it, turning $3$ resolutions into $1$ long-lived instance, the same capture shape as scoped-into-singleton with the lifetimes swapped. Lifetime is decided by how the instance is *held*, not only how it is registered.

   </details>

## Practice — independent task
<!-- bite: ea1d7d3b-1431-4f03-9059-14ea211b6376 -->

1. On `menu/`, add a fourth name, `Moin`, to Step 1's array. Predict the receipt line and its byte count before running: the line gains `Moin;`, $5$ bytes on $19$.
2. Register `IClock` twice on paper — once singleton, resolved into a stored field and read $3$ times; once transient, resolved fresh $3$ times — and count distinct instances in the model before saying which registration `menu/` should keep.

**Done when** `menu/` should print `Jollof;Beans;Salad;Moin;` then $24$ then $3$, and you can recite the two rules the counts prove: bytes are counted per character in UTF-8, and lifetimes are counted in distinct instances held, not in registrations written.

## Your project so far
<!-- bite: 0e5d1ff3-217f-4382-b791-1634870d8d92 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ, generics, events, report, slices, errors, decisions, and the library calls
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
├── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
├── MenuReport.cs        ← concurrent fetches assembled with Task.WhenAll
├── BillBuffer.cs        ← Sum over a Span view, no copied sub-bills
├── MenuErrors.cs        ← DishNotFoundException, MenuSession, and the throwing lookup
├── OrderRules.cs        ← Customer, Bill, and the status and discount switches
├── MenuFiles.cs         ← receipt line joined by the library, UTF-8 bytes counted
└── Clocks.cs            ← IClock and SystemClock, the composable time
```

$11$ files. The menu now reads through the library's text types, counts its bytes, knows its time through an interface, and composes services by lifetime — with the web and data frameworks named at the boundary and counted as shapes, not run. What it still lacks is proof: nothing yet checks that the decisions of [[languages/07-csharp/06-delegates-events-and-lambdas|lesson 06]]–[[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]] still hold after every change.

## Tradeoffs, limits and extensions
<!-- bite: dcb3c777-51ac-4e65-b1f5-83ee0ccc1a49 -->

The shipped library trades breadth for coherence: one vendor's design review gives consistent naming across files, text, time and DI, at the price of a roadmap overwhelmingly one company's and an ecosystem narrower than the JVM's in data science. DI's universality makes code structurally testable and makes lifetime bugs structural too — the capture bug is a registration shape, detectable at startup in development and silent in production. Entity Framework trades hand-written SQL for query shapes whose cost — $1 + N$ against $1$ — is invisible until somebody counts queries, which is why this lesson counts shapes and leaves live SQL to the backend subjects. Reflection and the named gaps — source generators, P/Invoke, Roslyn as a platform — are stated rules and spellings here: the byte counts, lifetime counts and query counts are modelled and asserted; socket exhaustion, DNS rotation, `ValidateScopes` detection and SQL translation were not observed, and the first real SDK run is queued in "About this lesson".

## Before moving on
<!-- bite: 5cefe0bc-13c7-4e09-a556-6c6fa1b77a51 -->

`menu/` reads through the library, counts its bytes, carries its time by interface, and composes services by lifetime — and every claim in this lesson is a count asserted in a model, with the web and data frameworks honestly parked at the boundary. A programme this size is now changing faster than memory can verify: ten lessons of decisions sit in eleven files, and the next change can break any of them silently.

**Next:** [[languages/07-csharp/12-testing-and-tooling|12 — Testing and Tooling]]. A test project for `menu/` itself: facts, theories and fixtures over [[languages/07-csharp/10-pattern-matching-and-modern-csharp|lesson 10]]'s switches, hand-rolled doubles, analyzers, and coverage labelled measured against modelled — every spelling a fragment, every count asserted, until the first real SDK run.

## Related
<!-- bite: 95fdb2bb-8743-419c-9d0c-61c3044307be -->
- [[languages/07-csharp/12-testing-and-tooling|testing and tooling]]
- [[backend/index|the backend course]] — the concepts ASP.NET Core implements
- [[databases/index|databases]] — what EF generates

## About this lesson
<!-- bite: e3663066-7072-4b20-ab80-d4df89fadd9f -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so every file, encoding, DI and EF spelling above is what those programmes should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (receipt line `Jollof;Beans;Salad;` at $19$ UTF-8 bytes, `₦` at $3$, money $2500 + 1400 + 900 = 4800$ then $5200$ with the $400$ line, $12{:}30$ at $+1$ modelled as $11$ UTC, JSON fields surviving as a model not an output, lifetimes singleton $1$ / scoped $2$ across two requests / transient $3$, EF queries naive $5$ against eager $1$ over $4$ orders) — asserted there before drawing, not observed .NET behaviour. `HttpClient` reuse and `TIME_WAIT`, DNS rotation through `IHttpClientFactory`, `ValidateScopes` detection, EF SQL translation, reflection trimming and the source-generator and P/Invoke gaps are stated as platform rules following the original text, labelled reference — no restore, request or query run observed them. A LIVE-style queue entry for this subject puts the UTF-8 byte count, the DI registration spelling and the $5$-against-$1$ query shape first among this lesson's risks on the first real SDK run.
- **Level:** Intermediate. Part of [[languages/07-csharp/index|C#]]: what .NET ships with, the packages everyone uses, and dependency injection as a first-class citizen. `[reference]` — from the .NET documentation, Aug 2026; no C# projects in this vault.
- **Sources:** the .NET documentation (reference, Aug 2026).
