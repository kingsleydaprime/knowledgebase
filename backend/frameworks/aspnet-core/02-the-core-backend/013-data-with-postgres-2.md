---
id: 1bd690ff-9c76-4fd4-8fe0-8ced0c57ce26
---

# Data with PostgreSQL 2: The Pool and a Real Repository

**A repository on Postgres is the menu's data access rewritten in SQL behind the same service seam, borrowing a pooled connection per call and sending every value as a parameter.**

## Before you start
<!-- bite: faa29df5-e86c-4afb-9139-f1003c29c0d2 -->

You should have the built tables from [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|012 — Data with PostgreSQL 1: Tables and Migrations]]: `dishes` and `orders` created by migrations $001$ and $002$, seeded with $3$ dishes, the connection string arriving through `ConnectionStrings__MamaPut`, and the pin at $8$ — with the app still answering from the in-memory store. The Dapper package joins the project in step 3, named without a version like its driver.

After this lesson you will be able to:

1. Explain where the connection pool lives in this stack and count checkouts against physical connections.
2. Grow `dishes` by migration $003$, and carry `portions_left` through the record, the service and the tests.
3. Run the menu repository on Postgres behind the service, with row mapping by alias and every value a placeholder.
4. Show a SQL-injection payload stored as a plain dish name, with the table standing.

## What a repository on Postgres is
<!-- bite: cbf782dc-89a1-42b8-9ed6-31f0a8d1e7d1 -->

**A repository on Postgres is the store's job — list, get, create, replace, delete — performed by SQL statements against the tables, behind an interface the service already trusts.** The service's rules do not move: specials, filtering, the duplicate rule and the merge stay where Structuring put them. What changes is the chair the store sat in. `MenuStore`'s list is replaced by `PostgresMenuRepository`'s queries, the service goes async because database calls are async, and the composition root swaps one registration line. Requests now borrow connections from the driver's pool, run one statement, and hand the connection back.

## Think of it like this
<!-- bite: acea29ae-6d80-41d4-9b5a-6d81c29b6e79 -->

Think of the shop's order book from the last lesson, finally being used in anger. The storekeeper no longer carries dishes in memory; for every ask, a runner fetches the book from the shelf — one of a small stack of waiting books the shop keeps ready — reads or writes the page, and slides the book back onto the stack for the next ask. Nobody rebinds a new book per ask (the shelf stack is the pool), and nobody writes an order *into the book's binding* (client words never become book structure; they are written on the page lines only — the placeholders).

**Where the analogy stops working.** Books are lentwhole; connections are lent clean. Returning a connection mid-statement or holding one across asks would corrupt the stack's promise — which is why every repository call opens, uses and disposes its connection inside the call, never storing it on the repository.

## Where we stopped
<!-- bite: 6d81c29b-9c81-4413-9221-c1a7257707cb -->

The database exists and the app ignores it. `dishes` stands seeded with ids $1$–$3$ while every curl answers from `MenuStore`'s list — a created dish still multiplies in memory only, still vanishes on restart, and the tables' constraints guard rows nobody writes. Two things are also missing for the arc ahead: no stock column counts the plates (the last-plate lesson needs `portions_left`), and no code path runs a parameterised query, so the injection lesson has no stage. Both gaps close here.

## Terms used in this lesson
<!-- bite: 9ea8b5b6-6e86-4b3e-8490-db58a59a0f17 -->

1. **Repository**: The data-access part behind an interface — here `IMenuRepository` with five async operations mirroring the store's five. The service depends on the interface; only the registration knows Postgres is behind it.
2. **Connection pool**: The driver's stack of reusable physical connections, keyed by connection string. Opening a connection rents one from the pool; disposing it returns it clean for the next renter.
3. **Checkout**: One rent-and-return cycle. Sequential calls reuse one physical connection through many checkouts; concurrent calls hold several at once.
4. **Row mapping**: Turning a result row's columns into a `Dish`. The repository aliases columns (`price_naira AS PriceNaira`) so names match the record's properties exactly, and the mapper fills the record from them.
5. **Placeholder**: A named slot in SQL text (`@name`, `@id`) whose value travels separately to the database. The statement's structure is fixed by the app; client text can only ever fill a slot.
6. **Portions left**: The new `dishes.portions_left` count — plates the kitchen can still serve. Seeded $10$, $8$, $0$ over the dishes here; spent and restocked by the lessons ahead.

## Step 1: the pool, inside the driver
<!-- bite: 552ac2c9-281e-494d-9004-fef61174abce -->

No pool object appears in app code, and that absence is the design. Npgsql pools physical connections per connection string internally: `new NpgsqlConnection(cs)` is cheap because the expensive act — the real socket to Postgres — is amortised by the pool behind it. The discipline the repository owes is rent-and-return inside every call:

```csharp
await using var connection = new NpgsqlConnection(_connectionString);
await connection.OpenAsync();
```

`OpenAsync` performs a checkout (a pooled connection if one waits, a new physical one if the stack is empty); leaving the `await using` scope disposes and returns it. A connection is never stored in a field — a scoped repository reused concurrently by two handlers would share one connection and corrupt both journeys — and never held across calls. Pool sizing defaults (how many physical connections the stack may grow to, how long idle ones live) are driver configuration the subject records on its live run rather than printing as promises; the counts that matter here are checkouts, and worked example 2 counts them.

**Done when** every repository method shown below opens with the two lines above — and no field in the repository holds a connection.

## Step 2: dishes gain portions_left, everywhere
<!-- bite: 2eb81fc4-3dcc-46b8-a244-08cac65e2f46 -->

The next migration number is derived from this subject's own sequence, exactly as [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|lesson 012]] derived the first two: migrations $001$ and $002$ stand applied, the folder's next number is $2 + 1 = 3$, and `003_add_portions_left.sql` carries the change — applied files stay untouched, always:

```sql
ALTER TABLE dishes
    ADD COLUMN portions_left integer NOT NULL DEFAULT 0
    CHECK (portions_left >= 0);

UPDATE dishes SET portions_left = 10 WHERE id = 1;
UPDATE dishes SET portions_left = 8 WHERE id = 2;
UPDATE dishes SET portions_left = 0 WHERE id = 3;
```

`dotnet run -- --migrate` applies exactly $1$ pending file ($3$ on disk minus $2$ recorded). The record gains the field, the fake test's dishes gain values to match, and the merge carries the count untouched — portions are kitchen state, not client input, so `NewDish` and `DishChanges` do not grow fields here:

```csharp
public record Dish(int Id, string Name, int PriceNaira, bool Available, int PortionsLeft);
```

```csharp
// in MenuServiceTests' FakeMenuStore — the three dishes, portions added:
new(7, "Fake rice", 1400, true, 3),
new(8, "Fake stew", 1600, true, 5),
new(9, "Fake beans", 900, false, 0),
```

**Done when** migration $003$ stands applied once, the seed select shows portions $10$, $8$, $0$, the record carries five properties, and the fake test still passes over its updated dishes.

## Step 3: the menu repository, for real
<!-- bite: 7f4bcd51-4774-4a0a-b888-17999d7598c4 -->

Add the Dapper package (again, no version printed) and write `Features/Menu/MenuRepository.cs` — interface, connection handling, five statements:

```bash
dotnet add package Dapper
```

```csharp
using Dapper;
using Npgsql;

namespace MamaPutApi.Features.Menu;

public interface IMenuRepository
{
    Task<List<Dish>> ListAsync(bool? available);
    Task<Dish?> GetAsync(int id);
    Task<Dish> CreateAsync(NewDish input);
    Task<bool> ReplaceAsync(Dish dish);
    Task<bool> DeleteAsync(int id);
}

public sealed class PostgresMenuRepository : IMenuRepository
{
    private const string DishColumns =
        "id AS Id, name AS Name, price_naira AS PriceNaira, available AS Available, portions_left AS PortionsLeft";

    private readonly string _connectionString;

    public PostgresMenuRepository(IConfiguration configuration)
    {
        _connectionString = configuration.GetConnectionString("MamaPut")
            ?? throw new InvalidOperationException("ConnectionStrings__MamaPut is not set.");
    }

    public async Task<List<Dish>> ListAsync(bool? available)
    {
        await using var connection = new NpgsqlConnection(_connectionString);
        await connection.OpenAsync();
        var dishes = await connection.QueryAsync<Dish>(
            "SELECT " + DishColumns + " FROM dishes " +
            "WHERE (@available IS NULL OR available = @available) ORDER BY id",
            new { available });
        return dishes.ToList();
    }

    public async Task<Dish?> GetAsync(int id)
    {
        await using var connection = new NpgsqlConnection(_connectionString);
        await connection.OpenAsync();
        return await connection.QueryFirstOrDefaultAsync<Dish>(
            "SELECT " + DishColumns + " FROM dishes WHERE id = @id",
            new { id });
    }

    public async Task<Dish> CreateAsync(NewDish input)
    {
        await using var connection = new NpgsqlConnection(_connectionString);
        await connection.OpenAsync();
        return await connection.QueryFirstAsync<Dish>(
            "INSERT INTO dishes (name, price_naira, available, portions_left) " +
            "VALUES (@name, @priceNaira, true, 0) RETURNING " + DishColumns,
            new { name = input.Name, priceNaira = input.PriceNaira });
    }

    public async Task<bool> ReplaceAsync(Dish dish)
    {
        await using var connection = new NpgsqlConnection(_connectionString);
        await connection.OpenAsync();
        var rows = await connection.ExecuteAsync(
            "UPDATE dishes SET name = @name, price_naira = @priceNaira, " +
            "available = @available, portions_left = @portionsLeft WHERE id = @id",
            new { dish.Name, dish.PriceNaira, dish.Available, dish.PortionsLeft, dish.Id });
        return rows == 1;
    }

    public async Task<bool> DeleteAsync(int id)
    {
        await using var connection = new NpgsqlConnection(_connectionString);
        await connection.OpenAsync();
        var rows = await connection.ExecuteAsync(
            "DELETE FROM dishes WHERE id = @id", new { id });
        return rows == 1;
    }
}
```

Three reading notes. The aliases do the row mapping's naming: columns arrive as `Id`, `Name`, `PriceNaira`, `Available`, `PortionsLeft` — exactly the record's property names — because `price_naira` unaliased would not match `PriceNaira` and would map to its silent default instead. The one piece of string concatenation in the file joins a compile-time constant column list (`DishColumns`); no client value ever touches SQL text — every value rides in the anonymous parameter object behind its placeholder. And `created_at` is simply not selected: the record does not carry it, so the statement does not fetch it.

The service goes async over the new seam — signatures change, rules do not:

```csharp
public async Task<Dish> GetAsync(int id) =>
    await _repository.GetAsync(id) is { } dish
        ? dish
        : throw AppError.NotFound("Dish", id);

public async Task<Dish> CreateAsync(NewDish input)
{
    var dishes = await _repository.ListAsync(null);
    if (dishes.Any(d =>
        string.Equals(d.Name.Trim(), input.Name.Trim(), StringComparison.OrdinalIgnoreCase)))
    {
        throw AppError.RuleBroken("dish-name-taken", "A dish with this name is already on the menu.");
    }
    return await _repository.CreateAsync(input);
}
```

`ListAsync`, `SpecialsAsync`, `UpdateAsync` (merge, then `ReplaceAsync`) and `DeleteAsync` follow the same shape; endpoints become `async` lambdas awaiting the service. `UpdateAsync`'s merge is `dish with { ... }` exactly as before — `PortionsLeft` rides through untouched by the `with`.

**Done when** the repository compiles-conceptually against its five statements, the service's rules read identically one layer up, and a restart now keeps every created dish.

## Step 4: switch it on with one registration
<!-- bite: 8c3c29de-c624-485c-8145-f45ae23d405e -->

The composition root changes two lines — the seam type and the lifetime, nothing else:

```csharp
// before: builder.Services.AddSingleton<IMenuStore, MenuStore>();
builder.Services.AddScoped<IMenuRepository, PostgresMenuRepository>();
builder.Services.AddScoped<MenuService>();
```

Scoped, because the repository is stateless per call — it holds only the connection string and rents per operation — and because the lessons ahead will hang per-request work (transactions, conditional updates) off this registration. `MenuStore.cs` is deleted whole: interface, list, lock and next-id counter, retired by the tables that replaced them. The connection string variable from [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|lesson 012]] must be exported in the app's shell, or the first repository construction throws the runner's same loud sentence.

The fake test crosses the swap by moving to the new seam — same controlled dishes, async signatures, an awaited assertion, still no server:

```csharp
private sealed class FakeMenuStore : IMenuRepository
{
    public Task<List<Dish>> ListAsync(bool? available) =>
        Task.FromResult(List());
    public Task<Dish?> GetAsync(int id) =>
        Task.FromResult(List().FirstOrDefault(d => d.Id == id));
    public Task<Dish> CreateAsync(NewDish input) =>
        throw new NotSupportedException("fake is read-only");
    public Task<bool> ReplaceAsync(Dish dish) =>
        throw new NotSupportedException("fake is read-only");
    public Task<bool> DeleteAsync(int id) =>
        throw new NotSupportedException("fake is read-only");
}

[Fact]
public async Task Specials_keeps_only_dishes_under_1500()
{
    var svc = new MenuService(new FakeMenuStore());
    var specials = await svc.SpecialsAsync();
    Assert.Equal(new[] { 7, 9 }, specials.Select(d => d.Id).ToArray());
}
```

The fake's private `List()` helper and its three dishes are wiring's, unchanged; only the seam's signatures moved around them.

**Done when** `GET /menu` answers the seeded rows from Postgres, a created dish survives an app restart with its database id, and `MenuStore.cs` exists nowhere.

## Why placeholders matter: SQL injection
<!-- bite: 33a9b311-f1c2-4067-83d9-99eb7fc0138e -->

Send a hostile name through the create door:

```bash
curl -s -X POST http://localhost:<printed-port>/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"name":"x'\''; DROP TABLE dishes; --","priceNaira":700}'
```

The name is $26$ characters, so validation passes it; the price is positive. What protects the table is not the validator — it is the shape of `CreateAsync`'s statement. The SQL text the database parses is fixed: `INSERT INTO dishes (name, price_naira, available, portions_left) VALUES (@name, @priceNaira, true, 0)`. The payload travels in the separate parameter channel as the *value* of `@name`. The database stores it word for word as a dish name — a dish the menu now lists, retrievable by its id — because at no point was the payload parsed as SQL structure. Had the name been concatenated into the text, the same bytes would have terminated the insert and dropped the table; the placeholder is the entire difference between data and code. (The shell quoting above is the curl's problem, not the statement's; inside the app, the parameter object carries the string untouched. The parameterised shape and this payload were also exercised on scratch Postgres during writing, through a prepared statement with the same value-as-data behaviour.)

**Done when** the payload dish exists by name, `SELECT count(*) FROM dishes` has grown by the insert alone ($3 \to 4$ on a fresh seed), and the table answers every query afterwards.

## Seeing the two ways
<!-- bite: 99eb7fc0-540a-47f6-a06f-2625cdd77066 -->

Open the placeholder section's picture: fixed SQL text over here, travelling values over there, the payload arriving safely as the second kind.

![Why placeholders stop injection: the insert SQL carries the placeholders @name and @priceNaira with no client text in its structure, the payload x-quote-semicolon DROP TABLE travels as the name value sent separately, it is stored word for word as a dish name growing the count from 3 to 4 by the insert alone, and the dishes table stands answering queries afterwards](../../../images/aspnet2-placeholders-values.svg)

## Worked example 1: counting files, migrations and operations
<!-- bite: 1f5dc94b-0301-41eb-b310-a1340ff7d66a -->

Files on the main track, the lesson-006 counting way, and the pin beside them:

$$\begin{aligned}
\text{files} &= 13 + 1 + 1 - 1 &&\text{add repository and 003, retire the store}
\\ \text{files} &= \mathbf{14} &&\text{fourteen files on the main track}
\\ \text{migrations} &= 2 + 1 &&\text{next number derived: } 3
\\ \text{operations} &= 2 + 6 + 0 = \mathbf{8} &&\text{still } 5 \text{ reads and } 3 \text{ writes}
\end{aligned}$$

The repository swap is the largest change in the programme so far and moves neither count that clients see: $14$ files where the dish lives in code, $8$ operations where it answers.

## Worked example 2: pool checkouts, counted
<!-- bite: 9770be75-8dec-491c-975a-ea305c1725cb -->

Count physical connections against checkouts over two afternoons of traffic:

1. **Sequential.** Five calls one after another — list, get, specials (a second list inside), get, list. Checkouts: $5$. The pool lends the returned connection each time: physical connections opened $1$.
2. **Overlapping.** Three calls outstanding at the same moment (three customers, three concurrent requests, each holding its connection mid-statement). Checkouts out together: $3$. No returned connection is free to lend, so physical connections opened $3$ — the peak, after which each return feeds the next borrower.

The ratio is the pool's whole economics: sequential load costs $5$ checkouts for $1$ socket; concurrency costs sockets only while calls overlap, and every return is a socket the next checkout does not pay to open. (Modelled counts, as everywhere labelled; the driver's own defaults for stack growth are recorded on the live run.)

## Seeing the pool
<!-- bite: 779f5e74-9a54-4a86-88be-1ce53cad7d5d -->

The two afternoons as one picture: reuse under sequence, growth only under overlap.

![The connection pool in counts: 5 sequential repository calls make 5 checkouts reusing 1 physical connection opened once, while 3 calls outstanding at the same moment hold 3 physical connections, and each call returns its connection to the pool when it finishes so the next checkout lends it again without opening a new socket](../../../images/aspnet2-pool-checkouts.svg)

## Worked example 3: the payload, traced
<!-- bite: c4e28353-8dca-4185-9309-babf0f8eda59 -->

The injection attempt from the placeholder section, step by step over a fresh seed:

1. **Door.** Name length $26$ (within $1$–$80$), price $700 > 0$: validation passes $0$ problems. The payload is, by the description, a perfectly good dish name.
2. **Statement.** `CreateAsync` sends the fixed insert text; `@name` carries `x'; DROP TABLE dishes; --` in the parameter channel. The text contains $0$ characters of the payload.
3. **Storage.** The row lands with the payload as its `name`, id $4$ (next identity after the seed's $1$–$3$), price $700$, portions $0$.
4. **Aftermath.** Dishes count $4$ — grown by the insert alone, $3 + 1$. `GET /menu` lists the payload dish by its literal name. The table was never dropped, because it was never parsed.

The counterfactual is worth stating once: interpolated into the SQL text, the same $26$ characters would have closed the intended statement and executed the drop. Placeholders are not a style preference; they are the boundary between the app's sentences and the client's nouns.

## The C# in this lesson
<!-- bite: 73ccf620-9e47-42e1-8c01-e4899a2b2fed -->

1. **`QueryAsync<Dish>` and constructor mapping**: Dapper fills the record from the row by name — which is why the aliases matter. `QueryFirstOrDefaultAsync<Dish>` is the same mapping keeping the empty answer as `null` for the get-by-id statement.
2. **`await using` on the connection**: Disposal at scope end is the pool return. Forgetting the `using` leases sockets until finalisation and starves the pool under load.
3. **`new { available }` parameter objects**: Anonymous-object properties become named parameters by property name — `@available` meets `available`. The mapping is name-to-name, stated once per statement.
4. **`ExecuteAsync` returning a row count**: `ReplaceAsync` and `DeleteAsync` answer `rows == 1` — Dapper reports affected rows, and the service's not-found throw reads exactly that.
5. **`IConfiguration` injected into the repository**: The connection string arrives through the same configuration system as the runner's — one env var, two readers, $0$ secrets in files.
6. **`RETURNING` on the insert**: Postgres returns the stored row (identity id included) in the same statement, so the create answer is the row itself, no second round trip to re-read it.

## Common pitfalls and traps
<!-- bite: 1d690a7a-eb98-468f-8b29-7b7d5905374a -->

1. **Interpolating a value into SQL text.** `"WHERE id = " + id` rebuilds injection one careless concatenation at a time. The only concatenation allowed anywhere in the repository is the constant `DishColumns` — code the author wrote, never text a client sent.
2. **Storing the connection on the repository.** A field-held connection shared by concurrent scoped calls corrupts both journeys and leaks checkouts. Rent inside the method, return at scope end — the stack discipline is the method shape.
3. **Sync-over-async.** Blocking on `Task` results to keep signatures synchronous deadlocks under load and wastes the thread pool the async APIs exist to serve. The service went async whole; partial async is the trap.
4. **Forgetting the alias.** Selecting bare `price_naira` maps to nothing on the record — the property keeps its default $0$ and the menu silently fills with free dishes. Aliases are part of the statement's correctness, not decoration.
5. **Editing `002` to add portions.** The column arrives by `003`, as derived — editing the applied file forks databases that ran it from databases that will. Append-only is the migration rule, restated with a column at stake.
6. **Trusting the duplicate check under concurrency.** Two simultaneous creates with the same name can both pass the service's read-then-insert check — no database uniqueness guards the name. The rule as written is a single-writer promise; the transactions arc inherits the race honestly.

## Check your understanding
<!-- bite: ba33e399-ae87-4c5e-981b-75a79ea9a60b -->

Try each one before you open the answer.

1. <!-- q: mcq id="de23cf40" -->
   A repository method finishes its statement. What happens to its connection?

   - [ ] It is closed forever; the next call opens a new socket
   - [x] It returns to the pool, clean, for the next checkout
   - [ ] It stays open on the repository for the next method

   <details><summary>Answer</summary>

   Returned. `await using` disposes into the pool at scope end — the rent-and-return discipline of step 1, and exactly what a field-held connection would break.

   </details>

2. <!-- q: exact id="f689eb2f" answer="3" -->
   Migrations $001$ and $002$ stand applied. What number does the portions file carry?

   <details><summary>Answer</summary>

   $3$ — derived, not chosen: applied count $2$, next number $2 + 1 = 3$, the subject's own sequence continuing.

   </details>

3. <!-- q: gap id="305b02bf" answers="@name" -->
   In `CreateAsync`'s insert, the dish name travels behind the placeholder `___`.

   <details><summary>Answer</summary>

   `@name` — named from the parameter object's `name` property, carrying the value outside the SQL text entirely.

   </details>

4. <!-- q: mcq id="f0bc6eca" -->
   The payload dish is created through the API. Where does its name end up?

   - [ ] Nowhere: the table is dropped and the request fails
   - [x] Stored word for word as `dishes.name` — a value, never parsed as SQL
   - [ ] Refused by validation for its characters

   <details><summary>Answer</summary>

   Stored. Length $26$ passes the description, and the placeholder keeps the bytes on the data side of the boundary — worked example 3's trace.

   </details>

5. <!-- q: open id="8da44d9f" -->
   Why is `PostgresMenuRepository` registered scoped while holding no connection between calls?

   <details><summary>Answer</summary>

   Scoped costs one small object per request and matches the service that consumes it; more importantly it is the lifetime the next lessons need, when per-request transaction work hangs off the repository. Holding no connection is precisely why scoped is safe here — statelessness is what makes the lifetime cheap, not what forbids it.

   </details>

6. <!-- q: exact id="e2e7d862" answer="18" -->
   Portions after migration $003$ read $10$, $8$ and $0$ across the seed dishes. What is their total?

   <details><summary>Answer</summary>

   $10 + 8 + 0 = 18$ plates the kitchen can serve — the stock the last-plate race will spend from.

   </details>

## Check your understanding: worked problems
<!-- bite: 8c33bb00-beeb-485b-a1f6-a0e8c6f5504e -->

1. <!-- q: exact id="72b87d35" answer="1" -->
   Four repository calls run strictly one after another. How many physical connections does the pool open?

   <details><summary>Answer</summary>

   $1$ — $4$ checkouts, each returning the connection the next rents. Physical growth happens only under overlap.

   </details>

2. <!-- q: exact id="b83e92e0" answer="4" -->
   A fresh seed holds $3$ dishes. The payload create of worked example 3 succeeds. How many dishes now stand in the table?

   <details><summary>Answer</summary>

   $4 = 3 + 1$: the payload is one inserted row, and the table it named in the payload is untouched.

   </details>

3. <!-- q: exact id="c5de9c47" answer="8" -->
   After migration $003$, how many portions does dish $2$ (Beans and plantain) hold?

   <details><summary>Answer</summary>

   $8$ — the backfill's second update, in the $10 + 8 + 0 = 18$ total.

   </details>

4. <!-- q: open id="2484dd82" -->
   A `SELECT` forgets the `AS PriceNaira` alias, reading bare `price_naira`. Predict the menu's prices and name the repair.

   <details><summary>Answer</summary>

   Every dish maps with `PriceNaira` at its default $0$ — the name match fails silently, so specials (under $1500$) suddenly lists everything and creates answer free dishes. The repair is the alias: `price_naira AS PriceNaira` in the shared `DishColumns`, one place, restoring the name the record expects.

   </details>

## Practice — independent task
<!-- bite: abc08ea8-72d7-4369-8961-386b320a9625 -->

1. Restart the app mid-afternoon: create a dish, restart, list again — the dish and its database id survive. Then stop the database container and observe the failure mode your doors give $500$ journeys (predict it first: door $3$, nothing leaked).
2. Send the payload create and the duplicate create back to back; record the dish count, the payload dish's literal name, and the duplicate's $422$.

**Done when** the menu reads and writes Postgres through the repository, portions stand $10$/$8$/$0$ with total $18$, $5$ sequential calls opened $1$ physical connection in the modelled count your run corroborates, the payload stores as data with the table standing, and the pin re-derives to $8$ with files at $14$.

## Your project so far
<!-- bite: cd8c1d16-1857-40bc-8f19-78821a829293 -->

```text
mama-put-api/
├── <project>.csproj          ← template project file, holding Npgsql and Dapper (versions recorded, not pinned)
├── Program.cs                ← scoped repository registration; --migrate mode; the
│                                 exception handler outermost, logger, guard; Run()
├── appsettings.json          ← still untouched: no connection string, no password
├── migrations/
│   ├── 001_create_dishes.sql ← dishes: identity id, name/price checks
│   ├── 002_create_orders.sql ← orders: dish foreign key, quantity/status checks
│   └── 003_add_portions_left.sql ← portions_left plus the 10/8/0 backfill
├── Data/
│   └── MigrationRunner.cs    ← applies pending files once each, in their own transactions
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← Dish with PortionsLeft; described input records
│       ├── MenuRepository.cs ← IMenuRepository + PostgresMenuRepository, five statements
│       ├── MenuService.cs    ← async rules over IMenuRepository, throwing kinds
│       └── MenuEndpoints.cs  ← async handlers, enveloped successes
├── Shared/
│   ├── Errors.cs             ← AppErrorKind (6), AppError, and its factories
│   ├── Validation.cs         ← InputProblem, InputValidator
│   └── AppExceptionHandler.cs← the one handler service: three doors
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore (async seam) plus the specials test
```

`MenuStore.cs` is gone — deleted whole — and the menu lives in Postgres: $14$ files, $8$ operations, $3$ migrations, and every value reaching the database behind a placeholder.

## Tradeoffs, limits and extensions
<!-- bite: 5ac4acbf-b10b-477e-b8ad-204fe1f7b9bc -->

Hand-written SQL through Dapper was chosen over EF Core's LINQ-and-model machinery for this arc, because the statements, the aliases and the placeholders are the curriculum — with EF Core's fuller treatment waiting in the subject's Data Access lesson, where swapping the repository behind the same interface is a registration change, not a rewrite. The async conversion of the service is accepted churn: database latency belongs in the signatures, and sync-over-async starves the very pool this lesson rents from. Named limits, stated plainly: dish-name uniqueness is an application check with a concurrent-create race (no database constraint backs it), pool sizing is driver configuration recorded live rather than taught as constants, and `created_at` is stored but deliberately not yet modelled on the record.

## Before moving on
<!-- bite: 554d164e-dc1e-4184-836f-8fa4ff83aa8a -->

The menu now lives in Postgres behind `IMenuRepository`: pooled connections rented per call, five parameterised statements mapping rows by alias, portions standing $10$/$8$/$0$, an injection payload stored as data, and the store's chair empty and deleted. What the database still cannot do is keep a promise under pressure: two customers can still be sold the last plate, because checking portions and taking them remain separate acts — and the orders table waits, built and empty, for the feature that will race it. One conditional update, one transaction, and one line in the composition root take the last plate next.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3: The Last Plate]]. A race condition, a conditional `UPDATE`, a transaction, and one line in the composition root.

## Related
<!-- bite: 9782e3fb-a94f-46f2-98b2-573990efc19c -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|012 — Data with PostgreSQL 1: Tables and Migrations]] — the tables and runner this repository reads
- [[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]] — the seam and registration this swap spends
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2 in Spring Boot]] — the sibling repository over Spring JDBC instead of Dapper

## About this lesson
<!-- bite: 3faa2123-61d7-4f6b-9df8-58a3b11937fe -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the Dapper package add, `QueryAsync<Dish>` constructor mapping by alias, the pool's checkout behaviour, the async service and handlers, and the payload's journey through the API are what they should do, modelled in `scripts/diagrams/aspnet_batch2.py` (next migration $3$; portions $10 + 8 + 0 = 18$; pool $5$ sequential checkouts on $1$ physical, $3$ overlapping on $3$; payload stored literal, count $3 \to 4$; files $13 + 1 + 1 - 1 = 14$; pin $8$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the mapping, pool and placeholder surfaces first among this lesson's risks.
- **Scratch-verified (SQL):** migration `003` exactly as printed was applied verbatim on the same labelled scratch PostgreSQL as [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|lesson 012]] (verification image `postgres:16-alpine`; the lesson pins no tag): portions backfilled $10$, $8$, $0$ totalling $18$, and the payload string inserted through a prepared (parameterised) statement was stored word for word with the dish count growing $3 \to 4$ and the table answering afterwards — the value-as-data behaviour the repository's placeholders rely on, observed in the database if not yet through the app.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: the pool, the real repository, row mapping, and placeholders against injection.
- **Sources:** this stub's topic list (a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection), the index line for 013, and the Spring Boot and Express data lessons read for this batch — with ASP.NET divergences pinned in the open: Npgsql's internal pool rented per call instead of a visible pool object, Dapper hand-SQL instead of Spring JDBC or EF Core's generated queries for the underneath arc, and migrations continued from this subject's own $001$ sequence at $003$.