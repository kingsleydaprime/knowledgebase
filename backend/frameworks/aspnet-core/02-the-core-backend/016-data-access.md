---
id: 7cb3c6d7-52f5-4a08-a3a5-afd89a32b2fa
---

# Data Access

**Data access is the layer that turns your C# objects into database rows and back — in this subject, either by statements you write yourself over Npgsql and Dapper, or by EF Core translating LINQ queries into SQL for you, behind the same repository interface either way.**

## Before you start
<!-- bite: e5a9d430-5076-4ae3-b604-a73f2997effc -->

You should have both repositories on Postgres from [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|013]] and [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|014]]: `IMenuRepository` and `IOrdersRepository` registered scoped, hand-written SQL behind Dapper aliases, migrations $001$–$003$ owning the schema, the pin at $11$ and $19$ files counted the 013 way.

After this lesson you will be able to:

1. Build an EF Core repository behind the same `IMenuRepository` seam — and say aloud why it is built but deliberately not registered.
2. Count the N+1 an ORM hides, and fix it with `Include`, watching query counts instead of wall-clock.
3. Find the `IQueryable` boundary where filtering leaves SQL for memory, and keep reads untracked with `AsNoTracking`.
4. Choose, with reasons stated, why the main track stays on hand-written SQL while EF Core waits behind the seam.

## What data access is
<!-- bite: 972bb441-cbe6-4831-a273-689f2936e2fa -->

**Data access is the code that owns the translation between the objects your features travel in and the rows the database stores — the only layer allowed to know SQL exists.** Everything above it speaks `Dish`, `Order` and async methods; everything below it speaks tables, columns and placeholders. This lesson builds the second translator EF Core offers for that seam, counts what it costs when used carelessly, and then decides — in the open, where a later lesson can reverse it — which translator the main track runs.

## Think of it like this
<!-- bite: c3ee5dac-18f8-4f64-b55b-5e7f8dab9a09 -->

Mama's runner from the pool lesson — the one who fetches the order book, reads a page, writes a line — can work two ways. She can carry each dish's details in her head and write the exact line herself every time: slow to brief, but she knows precisely what lands on the page. Or she can describe what she wants in her own words — "all pending orders with their dishes, total above $3000$" — and let the book's own machinery turn her words into woven lines. The second way is faster to ask. It is also how a careless ask quietly becomes thirteen trips to the shelf instead of one.

**Where the picture stops working.** A runner's words are the ask; LINQ is code the compiler checks, and EF Core's translation has edges a human brief does not — a method it cannot translate throws instead of improvising, and the moment `.ToList()` runs, the remaining filtering happens in the runner's memory, not in the book. The counts below exist to make those edges visible before they are expensive.

## Where we stopped
<!-- bite: ddd15c25-6a31-4c76-8c0e-29255c95db2e -->

The main track runs hand-written SQL: Dapper statements behind aliases in 013, a conditional update inside a transaction in 014, and a hand-numbered migration runner owning the schema. That was a teaching choice with a date on it — [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|lesson 013]] named EF Core's fuller treatment as waiting here, in this lesson. This is that lesson: EF Core gets built, counted, and weighed against the SQL already running, and the decision is recorded where the next reader can argue with it.

## Terms used in this lesson
<!-- bite: 81546d73-4610-48b7-8bc2-270b1fa8e475 -->

1. **ORM**: This is object-relational mapping — a library that turns object queries into SQL and result rows back into objects, so features code against objects. EF Core is this subject's ORM candidate; Dapper, which only maps rows to objects and leaves the SQL to you, is deliberately not one.
2. **DbContext**: This is EF Core's session object: it tracks the entities it has loaded or added, translates queries to SQL, and writes pending changes in `SaveChanges`. One context per request, never shared across requests.
3. **IQueryable boundary**: This is the point where a deferred LINQ query becomes SQL. Composing operators before materialising (`ToList`, `ToArray`, `AsEnumerable`) keeps the work in the database; after it, the work is in memory.
4. **Change tracking**: This is the context remembering every entity it handed out, to compute what changed at `SaveChanges`. Right for writes, pure overhead for reads nobody will save — `AsNoTracking` opts a query out.
5. **N+1**: This is the query pattern where one query loads a list and then one more query per item fetches its related rows: $1 + N$ round trips for $N$ items. `Include` replaces it with one joined query.

## EF Core
<!-- bite: f060ddc0-f7da-4252-b989-66b5dea83b0b -->

The default ORM for .NET: LINQ-to-SQL translation, a change tracker, and its own migrations machinery. Add the packages — named, not versioned, check-and-record as everywhere in this subject:

```bash
dotnet add package Microsoft.EntityFrameworkCore
dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL
```

The model EF reads is `Data/AppDbContext.cs`. Two choices are stated before the code. First, the entities are plain classes, not the feature records: EF materialises and tracks mutable entities, while `Dish` is the feature's travelling shape — the repository translates between them at the seam, exactly where Dapper's aliases translated columns. Second, the model maps onto the tables migrations $001$–$003$ already built (`ToTable`, column names spelled out), because the hand runner owns this schema; EF's own migrations are weighed under Migrations below:

```csharp
using Microsoft.EntityFrameworkCore;

namespace MamaPutApi.Data;

public class DishEntity
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public int PriceNaira { get; set; }
    public bool Available { get; set; }
    public int PortionsLeft { get; set; }
}

public class OrderEntity
{
    public int Id { get; set; }
    public int DishId { get; set; }
    public int Quantity { get; set; }
    public int TotalNaira { get; set; }
    public string Status { get; set; } = "pending";
    public DishEntity Dish { get; set; } = null!;
}

public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public DbSet<DishEntity> Dishes => Set<DishEntity>();
    public DbSet<OrderEntity> Orders => Set<OrderEntity>();

    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<DishEntity>(e =>
        {
            e.ToTable("dishes");
            e.Property(d => d.Name).HasColumnName("name");
            e.Property(d => d.PriceNaira).HasColumnName("price_naira");
            e.Property(d => d.Available).HasColumnName("available");
            e.Property(d => d.PortionsLeft).HasColumnName("portions_left");
        });
        model.Entity<OrderEntity>(e =>
        {
            e.ToTable("orders");
            e.Property(o => o.DishId).HasColumnName("dish_id");
            e.Property(o => o.Quantity).HasColumnName("quantity");
            e.Property(o => o.TotalNaira).HasColumnName("total_naira");
            e.Property(o => o.Status).HasColumnName("status");
            e.HasOne(o => o.Dish).WithMany().HasForeignKey(o => o.DishId);
        });
    }
}
```

One divergence from the generic EF advice, said aloud: the usual counsel to map money with a precision (`HasPrecision(18, 2)` over `decimal`) belongs to schemas that store fractional currency. Mama Put's `price_naira` and `total_naira` are integers by migration $001$'s design — whole naira, no kobo fractions — so the entities mirror `int`, and the two statements of the money rule stay in step. If fractional money ever arrives, it arrives as a migration and an entity change together, never as one without the other.

`Features/Menu/EfMenuRepository.cs` then implements the same `IMenuRepository` the Dapper repository serves — list with `AsNoTracking`, get, create through the tracker, replace, delete:

```csharp
public sealed class EfMenuRepository(AppDbContext db) : IMenuRepository
{
    public async Task<List<Dish>> ListAsync(bool? available)
    {
        var query = db.Dishes.AsNoTracking().AsQueryable();
        if (available is not null) query = query.Where(d => d.Available == available.Value);
        return await query.OrderBy(d => d.Id).Select(ToDish()).ToListAsync();
    }
    // GetAsync, CreateAsync, ReplaceAsync, DeleteAsync follow the same shape:
    // track for writes, project to Dish before materialising, SaveChanges once per call.
}
```

And the decision, stated plainly because it is the lesson's spine: **this repository is built and registered nowhere.** The composition root still registers `PostgresMenuRepository`; swapping would be one registration line — `AddDbContext<AppDbContext>(...)` beside it and EfMenuRepository in the menu's chair — because the service asks the interface. The main track stays on Dapper for the reason 013 gave: the statements, aliases and placeholders are the curriculum, and the transactions arc ahead (014's helper, 017's locks) teaches from SQL you can read. EF Core is here so the comparison is counted, not rumoured — and so adopting it later is a registration, not a rewrite.

**Done when** both implementations exist behind `IMenuRepository`, only one registration line names either, and the pin above the seam still derives to $11$ untouched.

## Seeing two repositories, one seam
<!-- bite: 46ed2fa2-ea34-47c1-a156-e1de797d447e -->

The Dapper repository the main track runs, and the EF Core repository built beside it in this lesson, under the one interface the service trusts.

![Two repositories behind one interface: the Dapper repository that the main track runs, writing its SQL by hand, and the EF Core repository built behind the same IMenuRepository in this lesson and registered nowhere, so the service and the operation pin above it cannot tell which one answers](../../../images/aspnet3-ef-or-dapper.svg)

## The three mistakes
<!-- bite: 0a1bdf7d-0686-4ad3-a3aa-2e000562c5f4 -->

The three mistakes EF Core lets you make carelessly, each counted on Mama Put's own shapes. (Dapper's hand-written SQL prevents the first two by construction — there is no navigation to lazy-load and no query to compose wrongly — which is part of the weighing, not a free pass: hand SQL has its own mistakes, and 013's pitfalls list is theirs.)

**1. N+1 — the most common, in every ORM.** Load orders, then touch each order's dish:

```csharp
var orders = await db.Orders.ToListAsync();          // 1 query
foreach (var o in orders) Console.WriteLine(o.Dish.Name);  // + 1 query per order, if lazy loading is on
```

EF Core's lazy-loading proxies are off unless explicitly enabled, which surfaces this mistake as a null navigation instead of hiding it — a genuinely good default. The eager fix joins in the same round trip:

```csharp
var orders = await db.Orders.Include(o => o.Dish).ToListAsync();   // 1 query, a JOIN
```

**Watch the query count, not the wall clock.** On a local database with $12$ orders the lazy version still feels instant; the count — $1 + 12 = 13$ against $1$ — is what grows teeth in production, and worked example 1 counts it in the open.

**2. The IQueryable boundary.** Composing before materialising keeps the filter in SQL; after `ToList()`, the rest runs in C# over every row hauled home:

```csharp
db.Dishes.Where(d => d.Available).ToListAsync()        // ✓ WHERE runs in SQL
db.Dishes.ToList().Where(d => d.Available)             // ✗ loads the whole table first
```

Those differ by the entire table — worked example 2 counts rows materialised, $7$ against $1{,}000$ on a thousand-dish menu. And not all C# translates: calling your own method inside a `Where` throws, because EF cannot turn it into SQL. Push translatable predicates into the query and do the rest after materialising, deliberately.

**3. Tracking you don't need.**

```csharp
db.Dishes.AsNoTracking().Where(d => d.Available)    // read-only: skips the change tracker
```

The change tracker snapshots every entity so `SaveChanges` can compute a diff. On a read-only query that is pure overhead, paid per row per request. The repository above projects to `Dish` with `AsNoTracking` for exactly this reason — and projecting before materialising means the tracker never sees the entities either way.

**Done when** each mistake can be pointed at in the code above with its cost counted: $13$ queries against $1$, $1{,}000$ rows against $7$, tracked snapshots against none.

## Seeing the N+1 counts
<!-- bite: 0320f99a-22f5-47da-a4b3-9e4438f99a33 -->

Twelve orders naming their dishes, lazy against eager.

![The N plus 1 in counts: 12 orders each naming a customer cost 13 queries with lazy loading, 1 for the orders and 1 per order, against 1 query with Include, which joins the dishes in the same round trip](../../../images/aspnet3-nplus1-counts.svg)

## Migrations
<!-- bite: 5b1ca3d5-c73f-456a-96f8-7b0b6dd54df5 -->

EF Core ships its own migrations machinery — model snapshots, generated SQL, `dotnet ef migrations add`:

```bash
dotnet ef migrations add AddOrderStatusIndex
dotnet ef database update
dotnet ef migrations script --idempotent      # for production
```

**Always read the generated migration before applying it.** EF infers intent from a model diff, and a rename is frequently detected as **drop-and-create — which is data loss**. That warning is the hand runner's discipline in another uniform, and this subject keeps the hand version: migrations $001$–$003$ are numbered `.sql` files a person wrote and read, applied once each by `MigrationRunner`. Two migration systems owning one schema would fork it — each believing it alone recorded what happened — so the EF model maps onto the existing tables and EF migrations are **not** applied here. If a future lesson adopts EF Core for real, the adoption begins with a baseline migration that matches the standing schema and a deliberate retirement of the hand runner, stated as its own change. **In production, whichever system owns the schema, apply migrations deliberately** — a generated or reviewed SQL script run by your deploy pipeline, not `Database.Migrate()` on startup, which races between instances and gives you no rollback.

**Done when** the ownership sentence can be said without looking: hand files own this schema, EF maps onto it, and the day that changes is a named change.

## Dapper
<!-- bite: 9510cf1a-0e8b-4f94-8c4a-eaa77a320a08 -->

A micro-ORM: you write the SQL, it maps the results — the translator this main track already runs:

```csharp
var dishes = await connection.QueryAsync<Dish>(
    "SELECT " + DishColumns + " FROM dishes WHERE available = @available ORDER BY id",
    new { available = true });
```

**No change tracking, no migrations, no LINQ translation** — consequently no surprises about what SQL runs, because the SQL is the code you wrote in 013 and 014. **When to prefer it:** exactly this subject's situation — the statements are the lesson, transactions ride on explicit connections, and the queries that matter are few enough to write by hand behind repository interfaces. **What EF Core gets in return:** model-first speed when the schema is EF's to own, migrations generated from the model, and navigation queries like `Include` for free. A very common production architecture is both — EF Core for the domain writes, Dapper for the hot read paths — and this subject has now built both halves of that sentence, with the registration keeping Dapper in the chair and EF behind the seam.

**Done when** the choice can be defended either way in one breath each: what hand SQL buys here, what EF buys elsewhere, and what would have to change to swap the chair.

## Transactions and concurrency
<!-- bite: 6649ee52-91d8-48a0-93df-65e1470ae12e -->

EF Core's side of the story, briefly, because the next two lessons build the deep version on the Dapper side where the SQL is visible:

```csharp
await using var tx = await db.Database.BeginTransactionAsync(ct);
// ... several SaveChangesAsync calls ...
await tx.CommitAsync(ct);
```

`SaveChanges` is already atomic for a single call — an explicit transaction is for spanning several, or for setting an isolation level, the same rule 014's helper obeys. **Optimistic concurrency** — a version or timestamp column EF checks in the `WHERE` clause, throwing a concurrency exception on a $0$-row update — belongs to schemas that carry such a column. Mama Put's tables do not: portions are protected by conditional updates (014), order edits by row locks (next lesson), each guarding the value it spends. Adding a version column to imitate EF's pattern would duplicate protection the SQL already provides more precisely, so it is named and not adopted; if a future table needs check-what-you-read protection without a lock, that is its revisit trigger.

**Parameters are non-negotiable in either tool.** Interpolated SQL text is injection in hand SQL; in EF Core the translation parameterises values for you, but raw SQL escapes (`FromSqlRaw` with interpolation gone wrong) rebuild the hole by hand. The boundary is the same shape as 013's: counsel text is fixed by the app, client words fill slots.

## Connection pooling
<!-- bite: b339fbed-e3d5-4790-bd8c-4fb021a7a073 -->

A `DbContext` is scoped — one per request, built by the container, disposed at request end — for the same reason the repositories are scoped: per-request state must be impossible to share by accident. The underlying *connections* are pooled by the ADO.NET provider underneath EF Core regardless, exactly as in 013; a context rents a pooled connection per query, not per lifetime.

**`AddDbContextPool` also pools the contexts themselves**, which helps under high load — with the caveat that any state you put on your `DbContext` subclass survives into the next request, so pooled contexts must be resettable by construction. **A `DbContext` is not thread-safe.** Using one across parallel tasks throws, and that is the framework protecting you: two journeys sharing one context would entangle their change trackers into a single fiction. Neither registration is made in this lesson — the EF repository is built, not registered — but the lifetimes are the ones its registration would spend, stated here so the swap, when it comes, is a line and not a surprise.

## Worked example 1: the N+1, counted
<!-- bite: e45cea80-11d6-4eac-aec6-dd6c31f013a6 -->

The kitchen screen lists $12$ pending orders with each dish's name. Lazy against eager, one operation per line:

$$\begin{aligned}
\text{lazy queries} &= 1 + 12 &&\text{the orders, then one per dish} \\
&= 13 &&\text{13 round trips} \\
\text{include queries} &= 1 &&\text{one joined query} \\
\text{saved} &= 13 - 1 = 12 &&\text{12 round trips, at any table size}
\end{aligned}$$

On $12$ local rows both versions render instantly — which is why the wall clock is the wrong instrument and the query count is the right one. At $1{,}200$ orders the lazy count is $1{,}201$ and the eager count is still $1$: the mistake scales with the data, the fix does not. The diagram script asserts the $13$ against $1$ before drawing.

## Seeing the counts so far
<!-- bite: 8299de75-7b54-4f48-9ae4-8bfda832fc8c -->

The pin's road across the batch: $8$ through 013, $11$ after 014, and still $11$ here — this lesson's $+0$ is a step on the same road, taken in files instead of operations.

![The operation pin across batch 3: the main track stands at 8 operations through lesson 013, the orders trio promoted in 014 takes it to 11, 016 changes only files behind the seam, transactions 1 adds 3 operations for 14, and the batch restock in transactions 2 makes 15](../../../images/aspnet3-pin-counts.svg)

## Worked example 2: counting rows home, and the pin that did not move
<!-- bite: c082b0ab-9d07-4b20-9554-2243d219982b -->

Two counts, because this lesson moves files and not operations. First, the boundary: a menu of $1{,}000$ dishes, $7$ of them matching a filter:

$$\begin{aligned}
\text{filter in SQL} &= 7 &&\text{rows materialised} \\
\text{filter after ToList} &= 1000 &&\text{every row hauled home} \\
\text{wasted} &= 1000 - 7 = 993 &&\text{rows fetched to be thrown away}
\end{aligned}$$

Second, the pin and the files, re-derived in the open:

$$\begin{aligned}
\text{pin} &= 11 + 0 &&\text{building behind the seam declares no operation} \\
\text{files} &= 19 + 2 = 21 &&\text{AppDbContext and EfMenuRepository added} \\
\text{migrations} &= 3 + 0 = 3 &&\text{the hand runner still owns the schema}
\end{aligned}$$

A lesson that adds a whole second data tool and moves the pin by $0$ is either a waste or the seam working as bought; the registration line that was *not* written is the evidence for the second reading.

## The C# in this lesson
<!-- bite: 86471172-5722-4fa0-8fc6-ecdfc69506e7 -->

1. **`DbSet<DishEntity>`**: A typed handle on a table. Querying it composes an `IQueryable`; nothing touches the database until materialisation — the boundary the second mistake abuses.
2. **`Select(ToDish())` before `ToListAsync()`**: The projection to the feature record happens inside the translated query, so entities are never materialised for reads — tracking skipped by construction, with `AsNoTracking` as the same intent spelled on the entity path.
3. **`e.ToTable("dishes")`**: The model maps onto the hand-migrated tables. Without it EF would invent table names from the sets, and the two schemas would drift apart silently.
4. **`HasOne(o => o.Dish).WithMany()`**: Declares the navigation the $002$ foreign key already enforces in SQL — the model telling the truth about a constraint that exists either way.
5. **`SaveChangesAsync` once per repository call**: One call, one atomic commit — the same all-or-nothing unit 014's helper builds by hand, spent here by the tracker.

## Common pitfalls and traps
<!-- bite: 2a1397c8-0034-4fcf-ac4b-49554201f026 -->

1. **Trusting the wall clock for N+1.** Locally, $13$ fast queries look like $1$. Count queries (logs, or the provider's command output) — the count is the portable fact.
2. **Materialising before filtering.** `ToList()` early turns every later operator into in-memory work over the whole table. Compose first, materialise last, and know which side of the boundary each line sits on.
3. **Tracking reads by habit.** A tracked list query pays snapshot costs for entities nobody saves. Read paths are `AsNoTracking` or projected — the repository's shape says so once, for every caller.
4. **Running two migration systems on one schema.** EF migrations applied over hand-migrated tables (or the reverse) fork the record of what happened. One owner per schema, named in the open, changes by named changes.
5. **Registering the shiny repository because it exists.** Built-behind-the-seam is a complete state with a reason attached. Registration is the decision, and it happens with its trigger named — not because a file is sitting there.

## Check your understanding
<!-- bite: 0c6dd583-8e02-4932-81ab-6e94a22968f8 -->

Try each one before you open the answer.

1. <!-- q: open id="41e2ba9d" -->
   `EfMenuRepository` is built in this lesson and registered nowhere. Is that unfinished work?

   <details><summary>Answer</summary>

   No — it is the lesson's decision, stated in the open. The main track stays on Dapper because the SQL is the curriculum and the transactions arc teaches from visible statements. Building EF behind the same interface proves the swap costs one registration line, and counts EF's mistakes on Mama Put's own shapes. Registering it anyway would swap the teaching tool for the lesson's sake, not the product's.

   </details>

2. <!-- q: mcq id="8ee58a10" -->
   A screen lists $12$ orders with their dishes. Lazy loading costs how many queries, and `Include` how many?

   - [x] $13$ against $1$
   - [ ] $12$ against $12$
   - [ ] $1$ against $13$
   - [ ] $24$ against $2$

   <details><summary>Answer</summary>

   $13$ against $1$: one query for the orders plus one per order for its dish, against one joined query with `Include`. Worked: $1 + 12 = 13$; saved $13 - 1 = 12$ round trips.

   </details>

3. <!-- q: open id="e530f5fd" -->
   `db.Dishes.ToList().Where(d => d.Available)` — where does the filtering happen, and what does it cost on a $1{,}000$-dish menu with $7$ available?

   <details><summary>Answer</summary>

   In memory, after materialisation. All $1{,}000$ rows are hauled home so C# can keep $7$ — $993$ wasted fetches. Composing `Where` before `ToListAsync()` moves the filter into SQL and materialises only the $7$.

   </details>

4. <!-- q: mcq id="500e5a13" -->
   Why does this lesson map EF onto the existing tables instead of applying EF migrations?

   - [x] One schema needs one migration owner; the hand runner owns it, and two systems would fork the record
   - [ ] EF migrations cannot create these tables
   - [ ] `ToTable` is required by EF Core itself
   - [ ] Migrations $001$–$003$ would be deleted

   <details><summary>Answer</summary>

   Migration $001$–$003$ stand applied and recorded by the hand runner. EF migrations applied over them would create a second, divergent record of the same schema. Adoption, if it comes, starts with a baseline migration and a named retirement of the runner.

   </details>

5. <!-- q: open id="0e2967b6" -->
   What state survives between requests if `AddDbContextPool` is used carelessly, and why does that matter?

   <details><summary>Answer</summary>

   Anything stored on the context instance — cached entities, a changed tracker — is handed to the next request. A pooled context must therefore be resettable by construction, or one customer's leftovers answer another customer's queries. Scoped contexts (the default) dispose per request and cannot leak this way.

   </details>

## Check your understanding: worked problems
<!-- bite: bcdc8fa5-d4f1-4392-86a4-ad6da8a22550 -->

1. <!-- q: exact id="6563143b" answer="1" accept="one" -->
   The orders screen grows from $12$ pending orders to $120$. With lazy loading, how many queries does listing them with dishes cost?

   <details><summary>Answer</summary>

   $1 + 120 = 121$. The eager version stays at $1$ joined query — that asymmetry is the whole lesson of the count.

   </details>

2. <!-- q: exact id="80dc0be8" answer="250" -->
   A menu holds $300$ dishes, $50$ available. A handler materialises first, then filters. How many rows are wasted?

   <details><summary>Answer</summary>

   $300 - 50 = 250$. Composing the filter before materialising materialises only the $50$.

   </details>

3. <!-- q: exact id="9c84b325" answer="21" accept="twenty-one" -->
   Files stand at $19$ after [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|lesson 014]], and the pin at $11$. This lesson adds two files behind the seam and no operations. State both counts.

   <details><summary>Answer</summary>

   Files $19 + 2 = 21$; pin $11 + 0 = 11$. Migrations stay $3$ — counted the 013 way, as worked example 2 derives.

   </details>

## Practice — independent task
<!-- bite: f672a54d-881c-4900-8ca2-48e035c110f5 -->

1. Build `AppDbContext.cs` and `EfMenuRepository.cs` as printed. Register neither. Confirm by curl that every answer still comes from the Dapper repository (stop Postgres and watch the Dapper-shaped failure, or simply re-read the composition root aloud).
2. Write the two query shapes for the orders-with-dishes screen — lazy and `Include` — and enable the provider's SQL logging in a scratch run. Count the statements each shape emits. Predict first: $13$ against $1$ at $12$ orders.
3. Take one read in the EF repository and rewrite it both ways across the boundary (`Where` before and after `ToListAsync`), recording rows materialised each way on a seeded $1{,}000$-row scratch menu.

**Done when** the EF pair compiles-conceptually behind the seam with the Dapper registration untouched and the pin re-deriving to $11$; your scratch counts read $13$ against $1$; and you can say which migration system owns the schema and what an adoption would begin with.

## Your project so far
<!-- bite: 34a343e8-9114-43c6-b904-d6999569754f -->

```text
mama-put-api/
├── <project>.csproj          ← EF Core packages added (named, versions recorded); Dapper stays
├── Program.cs                ← unchanged this lesson: registration deliberately not written
├── appsettings.json          ← still untouched: no connection string, no password
├── migrations/
│   ├── 001_create_dishes.sql ← dishes: identity id, name/price checks
│   ├── 002_create_orders.sql ← orders: dish foreign key, quantity/status checks
│   └── 003_add_portions_left.sql ← portions_left plus the 10/8/0 backfill; still the last migration
├── Data/
│   ├── MigrationRunner.cs    ← still the one schema owner
│   ├── Transactions.cs       ← one connection, BEGIN to COMMIT (014)
│   └── AppDbContext.cs       ← NEW: entities mapped onto the hand-migrated tables
├── Features/
│   ├── Menu/
│   │   ├── Dish.cs           ← Dish with PortionsLeft; described input records
│   │   ├── MenuRepository.cs ← the registered Dapper repository, five statements
│   │   ├── EfMenuRepository.cs ← NEW: same interface over EF Core, registered nowhere
│   │   ├── MenuService.cs    ← asks IMenuRepository; cannot tell the chair changed
│   │   └── MenuEndpoints.cs  ← async handlers, enveloped successes
│   └── Orders/
│       ├── Order.cs          ← Order, NewOrder, ChangeStatus records
│       ├── OrdersRepository.cs ← conditional UPDATE + INSERT in one transaction
│       ├── OrdersService.cs  ← place, get, mark-ready; business refusals named
│       └── OrdersEndpoints.cs← POST, GET one, PATCH status under /orders
├── Shared/
│   ├── Errors.cs             ← AppErrorKind (6), AppError, and its factories
│   ├── Validation.cs         ← InputProblem, InputValidator
│   └── AppExceptionHandler.cs← the one handler service: three doors
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore (async seam) plus the specials test
```

Files $19 + 2 = 21$, pin $11 + 0 = 11$, migrations $3$ — counted the 013 way, and derived in worked example 2.

## Tradeoffs, limits and extensions
<!-- bite: 394d35fa-0d3a-4f19-8c33-97d2b86ceb29 -->

Dapper-main-track over EF-main-track was chosen for this programme, with the revisit trigger named: when a lesson's curriculum stops being the SQL itself — the listing and performance arcs will argue it — adopting EF behind the seam is one registration plus a baseline migration, and this lesson is the receipt that both halves exist. Named limits: the EF repository covers the menu only (orders over EF would repeat the pattern, not extend the lesson); lazy loading is discussed as a counted shape, with proxies off by default in this stack; and the money-is-integer divergence from generic EF advice holds only while migration $001$'s design does.

## Before moving on
<!-- bite: f1d2b853-38b3-42eb-98e4-4994b38232aa -->

Both data tools now stand behind the seam, and the choice between them is recorded with its reasons. What neither tool settles by itself is behaviour under simultaneous use: staff restocking by totals, customers editing pending orders, the kitchen reading numbers that must agree. EF Core and Dapper both ride on the same PostgreSQL transactions — and those are the next two lessons, where the SQL becomes visible again precisely because the races need it.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/017-transactions-and-isolation-1|017 — Transactions and Isolation 1]]. Restocks sent as changes, a lock before deciding, and a summary from one snapshot.

## Related
<!-- bite: 320795d5-9ebc-4f04-a170-ac3568d1c354 -->

- [[backend/frameworks/aspnet-core/04-who-can-do-what/038-testing-and-production|testing and production]]
- [[databases/index|the databases course]] — what EF generates, and why it matters
- [[backend/05-database-internals/index|data and persistence]] — ORMs in general
- [[languages/07-csharp/index|the C# course]] — LINQ and EF Core from the language side

## About this lesson
<!-- bite: 347c987f-7af4-4c7c-b577-c5111ff7d026 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the EF package adds, the model mapping, the translated SQL, the query counts as emitted statements and every HTTP answer are what they should do, modelled in `scripts/diagrams/aspnet_batch3.py` (N+1 $1 + 12 = 13$ against $1$; boundary $1{,}000$ rows against $7$, $993$ wasted; files $19 + 2 = 21$; pin $11 + 0 = 11$; migrations $3$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the package resolves, the model-to-table mapping and the `Include` SQL among its first checks.
- **Level:** Intermediate. **Covers:** EF Core built behind `IMenuRepository` and deliberately unregistered, the three expensive ORM mistakes counted, migration ownership, Dapper's case for staying, and context lifetimes. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]].
- **Sources:** the pre-existing reference note this lesson replaces in place (its EF Core / three-mistakes / migrations / Dapper / pooling substance carried over and re-shaped to Mama Put, bite ids kept where headings kept), this subject's 012–014 lessons read for the seam it builds behind, and the Express sibling's data arc — with divergences pinned in the open: entities distinct from feature records, integer money mirroring migration $001$, and the hand migration runner keeping schema ownership while EF maps onto its tables.
