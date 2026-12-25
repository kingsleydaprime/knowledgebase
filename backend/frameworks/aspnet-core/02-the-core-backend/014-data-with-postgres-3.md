---
id: c57873bc-a0ce-4af7-957e-dfed5e6dcb20
---

# Data with PostgreSQL 3: The Last Plate

**Placing an order on Postgres is two writes that must stand or fall together — portions spent from a dish row, an order row inserted — performed by one conditional statement and one transaction on one connection.**

## Before you start
<!-- bite: 76d16d64-f4c7-41b7-8a84-a4af08cc5257 -->

You should have the menu repository on Postgres from [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|013 — Data with PostgreSQL 2]]: migrations $001$–$003$ applied, portions standing $10$, $8$, $0$, the pin at $8$, and the `orders` table built by migration $002$ but still empty — no code has ever written to it.

After this lesson you will be able to:

1. Spot a check-then-act race, and fix it with a conditional `UPDATE` whose `WHERE` carries the check.
2. Carry "take the portions, write the order" on one borrowed connection inside one transaction.
3. Build the orders feature on the main track — records, repository, service, endpoints — and re-derive the pin from $8$ to $11$.

## What placing an order on Postgres is
<!-- bite: a44d9f0b-081a-4e21-bd96-825cf1409c5e -->

The service keeps its rules (the dish exists, it is available, the quantity is sane); the database keeps the promise the service cannot: that the count it checked is the count it spends, even when another customer is checking at the same moment.

## Think of it like this
<!-- bite: 0256980f-e44f-4738-bf51-f5ff9031ca25 -->

Mama has one plate of jollof left. Ada looks at the pot: "1 left." She lifts her plate. Bayo looks at the pot — in the bad version of this story, before Ada's hand moves — also sees "1 left", and lifts his. Two plates raised over one plate of rice.

The fix is to stop looking and then lifting, and lift in the same motion as the looking, guarded by what the pot actually holds when the hand lands: "take one, but only if at least one is still there." Ada's hand lands first. Bayo's hand lands on a pot that now says $0$, and his guard refuses.

**Where the picture stops working.** A hand is instant; a network request is not. Ada's application looked, decided, and wrote across three separate moments, and Bayo's whole request fitted between the first two. The conditional `UPDATE` collapses looking and lifting into one statement Postgres executes under the row's lock — there is no "between" left for Bayo to fit into.

## Where we stopped
<!-- bite: c69a3acd-c765-40ee-b058-aab377a0c03e -->

The menu lives in Postgres and the orders table waits, built and empty. Routing's practice built a small in-memory orders feature ($3$ operations, taking a practice-complete project to $11$) and Structuring's practice repeated it — but the main track never carried it, so the pin still reads $8$ and the guard's orders half still guards paths that answer $404$. This lesson promotes that practice trio onto Postgres, whole, and meets the hardest bug in the subject so far on the way.

## Terms used in this lesson
<!-- bite: 211ebc9a-d744-47e6-97aa-c00bc51b416c -->

1. **Race condition**: This is two requests whose read-decide-write steps interleave so the decision is made on a value the other request has already changed. Each request is correct alone; together they break the rule.
2. **Conditional UPDATE**: This is one `UPDATE` whose `WHERE` carries the condition that must still hold at write time — here `portions_left >= @quantity`. Postgres checks it while holding the row lock, so the check and the write cannot be split by another request.
3. **Transaction**: This is a group of statements on one connection that succeed or fail together: `BEGIN`, the statements, then `COMMIT` to keep them all or `ROLLBACK` to undo them all.
4. **Row lock**: This is the mark Postgres puts on a row being updated. Another transaction updating the same row waits until the first commits or rolls back, then re-checks its own `WHERE` against the new value.

## Step 1: the race, written plainly
<!-- bite: 11c1458c-3c76-49b6-8815-c4ea4af3514f -->

Write the obvious version first, to see it break:

```csharp
var dish = await menu.GetAsync(id);                       // Ada sees 1 left. Bayo sees 1 left.
if (dish.PortionsLeft < quantity) throw /* not-enough */; // both pass
await menu.ReplaceAsync(dish with { PortionsLeft = dish.PortionsLeft - quantity }); // both write 0
await orders.CreateAsync(/* the order */);                // two orders, one plate
```

Between "look" and "take", the other request slipped in. Nothing here is wrong line by line — the bug lives between the lines, in the gap where the value went stale. And it hides: run it alone on your laptop and it works every time, because alone there is nobody to slip in. It shows up on the first busy Friday.

**Done when** you can point at the exact moment the decision goes stale: the `if`, comparing against a value another request may already have spent.

## Step 2: look and take in one statement
<!-- bite: 6e5382f4-416f-4d21-85de-32041765c588 -->

The fix's first half puts the condition where the write happens:

```sql
UPDATE dishes
   SET portions_left = portions_left - @quantity
 WHERE id = @dishId AND available AND portions_left >= @quantity
RETURNING price_naira
```

Postgres locks the dish row while it updates it. If Ada's statement goes first, Bayo's waits on that row lock; when Ada commits, Bayo's statement re-checks `portions_left >= @quantity` against the new value, finds $0$, and updates **nothing**. No row comes back — that absence is the answer, and the service reads it as not-enough-portions. There is no gap left to race through, and no second copy of the app can sneak past it either: the lock and the condition live in the shared database, not in any process.

The statement also `RETURNING`s the price, read inside the same act that spends the portions. The order is charged at the price standing at the moment of ordering; if Mama changes the price a second later, this order keeps the price the customer saw.

**Done when** the statement can be read aloud as one sentence — "take this many, only if the dish is available and at least this many remain" — with the guard inside it, not before it.

## Seeing the last plate
<!-- bite: 481fc68c-3df1-4003-8c5b-055de09e34d3 -->

Both ways side by side: looking then taking on the left, one conditional `UPDATE` on the right.

![The last plate two ways: Ada and Bayo both look then write, so both see 1 portion left and two orders are made for one plate; with one conditional UPDATE, Ada takes the portion and places her order, Bayo waits on the row lock, finds 0 left, updates nothing, and is refused](../../../images/aspnet3-last-plate.svg)

## Step 3: one connection carries the transaction
<!-- bite: d79a6c11-9336-45f9-b0e7-123cbab142a6 -->

The fix's second half: if the portion is taken and the order insert then fails — a bug, a crash between the statements — the pot shows one plate fewer and nobody has an order. Both writes belong to one transaction, and a transaction exists on **one** connection: `BEGIN` on one pooled connection and statements on another is no transaction at all, however correctly each line is spelled. So the transaction helper borrows one connection, runs all the work on it, and always gives it back. `Data/Transactions.cs` — the subject's helper, in the same plain style as the migration runner:

```csharp
using Npgsql;

namespace MamaPutApi.Data;

public static class Transactions
{
    public static async Task<T> InTransactionAsync<T>(
        string connectionString, Func<NpgsqlConnection, Task<T>> work)
    {
        await using var connection = new NpgsqlConnection(connectionString);
        await connection.OpenAsync();
        await new NpgsqlCommand("BEGIN", connection).ExecuteNonQueryAsync();
        try
        {
            var result = await work(connection);
            await new NpgsqlCommand("COMMIT", connection).ExecuteNonQueryAsync();
            return result;
        }
        catch
        {
            await new NpgsqlCommand("ROLLBACK", connection).ExecuteNonQueryAsync();
            throw;
        }
    }
}
```

Three discipline points. The connection is disposed at scope end whatever happened — `await using` is the pool return, and a forgotten return would starve the pool one leaked checkout per failure. The `catch` rolls back and rethrows, so a failure inside the work can never leave a half-order standing. And the helper takes no isolation level yet: default Read Committed is enough for one conditional statement, and the lesson that needs more will extend this signature in the open (Transactions 1, two lessons on).

**Done when** the helper can be recited: borrow one, begin, work, commit or roll back, dispose — with the dispose outside every branch.

## Step 4: the orders records
<!-- bite: 6b294122-2397-4615-92ed-cd0c53d324b7 -->

The feature gets its travelling shapes in `Features/Orders/Order.cs`, the orders twin of the menu's `Dish.cs` — the record routing's practice described, grown by the columns migration $002$ actually stores (`total_naira` joins it; `created_at` stays unmodelled for the same reason the dish's does, until the listing lessons need it):

```csharp
namespace MamaPutApi.Features.Orders;

public record Order(int Id, int DishId, int Quantity, int TotalNaira, string Status);

public record NewOrder(
    [property: Range(1, int.MaxValue, ErrorMessage = "dishId must be at least 1")]
    int DishId,
    [property: Range(1, 20, ErrorMessage = "quantity must be 1 to 20 plates")]
    int Quantity);

public record ChangeStatus(
    [property: Required(ErrorMessage = "status is required")]
    string Status);
```

The quantity rule $1$ to $20$ is stated here, at the door the validation lessons built, and restated by the table's `CHECK` — two statements of one rule, the door's answer a $400$ and the database's a refusal no code path can walk around. `Status` here is only a non-empty word for now; which words are legal is the service's rule, in step 6.

**Done when** the three records stand in one file, and a reader can predict the verdicts for `{"dishId":1,"quantity":21}` ($400$) and `{"dishId":1,"quantity":2}` (clean) without running anything.

## Step 5: the orders repository
<!-- bite: aafdaefe-1a94-4dbb-84b2-e8ef1b92d567 -->

`Features/Orders/OrdersRepository.cs` — interface, then the Postgres implementation. `PlaceTakingPortionsAsync` is the lesson in one method: the conditional update and the insert run inside the helper's transaction, on the one borrowed connection, and a $0$-row update answers `null` after rolling the (empty) transaction back cleanly:

```csharp
public interface IOrdersRepository
{
    Task<Order?> PlaceTakingPortionsAsync(int dishId, int quantity);
    Task<Order?> GetAsync(int id);
    Task<Order?> UpdateStatusAsync(int id, string status);
}

public async Task<Order?> PlaceTakingPortionsAsync(int dishId, int quantity)
{
    return await Transactions.InTransactionAsync(_connectionString, async connection =>
    {
        var price = await connection.QueryFirstOrDefaultAsync<int?>(
            "UPDATE dishes SET portions_left = portions_left - @quantity " +
            "WHERE id = @dishId AND available AND portions_left >= @quantity " +
            "RETURNING price_naira",
            new { dishId, quantity });
        if (price is null) return null;

        return await connection.QueryFirstAsync<Order>(
            "INSERT INTO orders (dish_id, quantity, total_naira) " +
            "VALUES (@dishId, @quantity, @totalNaira) RETURNING " + OrderColumns,
            new { dishId, quantity, totalNaira = price.Value * quantity });
    });
}
```

Is it odd that the *orders* repository updates the *dishes* table? A little, and it is a real trade-off, stated rather than hidden: the transaction must see both tables, so one repository owns the one operation that spans them. The alternative is a unit of work the service opens and hands to both repositories — cleaner on paper, but then the service knows about connections. With one cross-table operation, keeping the transaction inside this method is the smaller machine; when cross-table work multiplies, that is when the unit of work earns its keep.

`GetAsync` is the menu repository's get with `OrderColumns` aliased the same way. `UpdateStatusAsync` spends the forward-only rule in SQL, in one statement, so two staff marking at the same moment cannot both succeed:

```sql
UPDATE orders SET status = @status
 WHERE id = @id AND status = 'pending'
RETURNING id AS Id, dish_id AS DishId, quantity AS Quantity,
          total_naira AS TotalNaira, status AS Status
```

Zero rows back means missing order or already moved — the service separates those two in step 6; the statement itself refuses to move anything that is not standing at `pending`. (The table's status pair is `pending`/`ready` from migration $002$; a third status, when a later lesson needs one, arrives by a new migration, never by editing $002$.)

**Done when** the three statements can each be read aloud with their guard inside them, and the insert's total is visibly the price the conditional update returned, multiplied in the open.

## Step 6: the orders service
<!-- bite: ca069bf9-92ba-4767-8472-00c77b8695a3 -->

`Features/Orders/OrdersService.cs` keeps the business meanings. It depends on the orders repository and on `MenuService` — one scoped service asking another, no new seam invented:

```csharp
public async Task<Order> PlaceAsync(NewOrder input)
{
    var dish = await _menu.GetAsync(input.DishId);            // throws dish-not-found
    if (!dish.Available)
    {
        throw AppError.RuleBroken("dish-unavailable", $"{dish.Name} is finished for today.");
    }
    var order = await _orders.PlaceTakingPortionsAsync(input.DishId, input.Quantity);
    if (order is null)
    {
        throw AppError.RuleBroken("not-enough-portions",
            $"There isn't enough {dish.Name} left for {input.Quantity}.");
    }
    return order;
}

public async Task<Order> MarkReadyAsync(int id, ChangeStatus input)
{
    if (input.Status != "ready")
    {
        throw AppError.RuleBroken("bad-status-change", "Only 'ready' can be set here, and only from 'pending'.");
    }
    var order = await _orders.UpdateStatusAsync(id, input.Status);
    if (order is not null) return order;
    if (await _orders.GetAsync(id) is null) throw AppError.NotFound("Order", id);
    throw new AppError(AppErrorKind.Conflict, "order-not-pending", $"Order {id} has already moved on.");
}
```

`GetAsync` on the service is the menu's shape: the order, or a thrown `AppError.NotFound("Order", id)`. The `null` from the repository reaches the service exactly once, in `PlaceAsync`, and there it becomes the business sentence "not enough left" — the repository reported a database fact (no row updated), the service names what it means.

**Done when** every refusal a client can meet has a kind and a code spoken in this file: $404$ dish or order missing, $422$ unavailable, not-enough-portions, bad-status-change, and $409$ order-not-pending.

## Step 7: the orders endpoints, and one registration line
<!-- bite: fd740503-4342-4078-a89d-0a4bb5726904 -->

`Features/Orders/OrdersEndpoints.cs` declares Routing's practice trio now on the main track, handler-injected and validated as the menu's writes are:

```csharp
orders.MapPost("/", async (OrdersService svc, NewOrder input) =>
{
    InputValidator.Validate(input);
    var order = await svc.PlaceAsync(input);
    return Results.Created($"/orders/{order.Id}", order);
});
orders.MapGet("/{orderId:int}", async (int orderId, OrdersService svc) =>
    Results.Ok(await svc.GetAsync(orderId)));
orders.MapPatch("/{orderId:int}/status", async (int orderId, OrdersService svc, ChangeStatus input) =>
{
    InputValidator.Validate(input);
    return Results.Ok(await svc.MarkReadyAsync(orderId, input));
});
```

The composition root gains the orders registrations beside the menu's — scoped, like everything that rents connections:

```csharp
builder.Services.AddScoped<IOrdersRepository, PostgresOrdersRepository>();
builder.Services.AddScoped<OrdersService>();
OrdersEndpoints.MapOrdersEndpoints(app);
```

That is the stub's promised "one line in the composition root" grown honest: two registration lines and the map call, because this subject registers services in the container where Express constructs objects. Nothing in `MenuService`, the menu endpoints, or the error station changes for the menu's sake — orders is additive, which is what the seam was bought for. And the kitchen guard from Middleware, written in [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|lesson 005]] to cover `/menu` and `/orders` alike, starts really guarding: its guarded-write count of $5$ ($3$ menu $+$ $2$ orders) is now the main track's own, not the practice's.

**Done when** `POST /orders` answers $201$ with a `Location`, the order survives an app restart, and the dish's portions in `GET /menu` dropped by exactly the quantity ordered.

## Worked example 1: the pin after orders
<!-- bite: 0adf29ba-8246-4c6c-b796-de63ee8e68a8 -->

The pin, re-derived the routing way, one addition per line:

$$\begin{aligned}
\text{pin} &= 8 + 3 &&\text{the practice trio joins the main track} \\
\text{reads} &= 5 + 1 = 6 &&\text{GET one order} \\
\text{writes} &= 3 + 2 = 5 &&\text{POST an order, PATCH its status} \\
\text{pin} &= \mathbf{11} &&\text{serving } 200 \text{ eight times, } 201 \text{ twice, } 204 \text{ once}
\end{aligned}$$

The classified counts are the same sentence as routing's practice answer — $8 + 3 = 11$, $6$ reads and $5$ writes — because the operations are the same operations; only their chair changed, from memory to Postgres, under a transaction.

## Seeing the counts so far
<!-- bite: 61830090-a794-4814-bce3-db72b1b71fa2 -->

The pin's road across the batch, with this lesson's step highlighted by its neighbours: $8$ through 013, $11$ here.

![The operation pin across batch 3: the main track stands at 8 operations through lesson 013, the orders trio promoted in 014 takes it to 11, 016 changes only files behind the seam, transactions 1 adds 3 operations for 14, and the batch restock in transactions 2 makes 15](../../../images/aspnet3-pin-counts.svg)

## Worked example 2: five portions, twenty buyers
<!-- bite: c038f29d-975e-4a46-a056-64c9307903e2 -->

A dish stands at $5$ portions. Twenty customers order $1$ plate each at the same moment, each through the conditional update:

$$\begin{aligned}
\text{placed} &= 5 &&\text{the first five statements find portions} \geq 1 \\
\text{refused} &= 20 - 5 = 15 &&\text{the rest update 0 rows} \\
\text{left} &= 5 - 5 = 0 &&\text{the pot empties exactly, never below}
\end{aligned}$$

Under check-then-act, all $20$ buyers read $5$, all $20$ pass their check, and $20$ orders are placed against $5$ plates — the count in step 1's plainly-written version. The diagram script models both traces and asserts these numbers before drawing.

## The C# in this lesson
<!-- bite: 211d6cf8-c292-4883-be62-ad82d8f2ba32 -->

1. **`Func<NpgsqlConnection, Task<T>> work`**: The helper is handed the work as a function receiving the one borrowed connection. `Task<T>` is whatever the work returns — here an `Order?` — so one helper serves every transactional shape the arc ahead needs.
2. **`QueryFirstOrDefaultAsync<int?>` on an UPDATE**: An update that returns a scalar column maps like a select. No row back is `null`, and `null` is exactly the too-late answer the service spends.
3. **`price.Value * quantity`**: `.Value` takes the integer out of the `int?` after the null check — the compiler tracks that the check happened on this path.
4. **`dish with { ... }` it is not**: The service never computes a new `PortionsLeft` at all. The arithmetic `portions_left - @quantity` happens in SQL, under the lock — that relocation *is* the fix, stated as a code-reading fact.
5. **`new AppError(AppErrorKind.Conflict, ...)`**: The conflict factory was never given a shorthand in [[backend/frameworks/aspnet-core/02-the-core-backend/010-errors-1|lesson 010]]; the public constructor is the door, and the status mapping to $409$ already exists there.

## Common pitfalls and traps
<!-- bite: 6d79317e-e0f3-41cc-b7a0-1bc7a08c22ae -->

1. **Splitting the transaction across connections.** Opening a second connection for the insert — a second pool checkout — puts the two writes in two different transactions, and the rollback protects neither. If it is not on the borrowed connection, it is not in the transaction.
2. **Forgetting the dispose on the failure path.** A connection returned only on success leaks one checkout per failed order; after a busy lunch the pool is empty and every request queues forever. Dispose wraps the whole helper body, success or throw.
3. **Checking in the service, spending in the repository.** Any read-decide-write whose decision is computed in C# from a fetched value reopens the race, however tidy the layers look. The condition belongs in the spending statement's `WHERE`.
4. **Reading the price outside the transaction.** A price fetched before the update can be changed between fetch and insert, and the order totals at a price nobody saw. The `RETURNING` price is read by the statement that spends the portions.
5. **Letting the status PATCH move anything.** An unconditional `SET status` lets a second tap move `ready` back to `pending` or sideways anywhere. The transition lives in the statement's `WHERE` (`status = 'pending'`), and the legal target word is the service's one rule.

## Check your understanding
<!-- bite: f9379ef5-e6f4-4625-80ec-c13e1e83b53d -->

Try each one before you open the answer.

1. <!-- q: open id="07257ec4" -->
   `PlaceTakingPortionsAsync` runs its `UPDATE` and its `INSERT` on two separately opened connections, with `BEGIN` on the first. What is lost?

   <details><summary>Answer</summary>

   Everything the transaction promised. The insert runs outside any transaction: if it fails after the update commits, a portion is spent and no order exists. `BEGIN` on connection one does nothing for connection two — a transaction is a property of one connection.

   </details>

2. <!-- q: mcq id="a6387e47" -->
   Two copies of the app run behind a load balancer, both on the same Postgres. Does the last-plate fix still hold?

   - [x] Yes: the row lock and the condition are in the shared database
   - [ ] No: each copy needs its own lock
   - [ ] Only if both orders land on the same copy
   - [ ] Only with an extra lock service

   <details><summary>Answer</summary>

   Yes. Both copies' statements contend on the same row lock in the one database they share, and the second re-checks `portions_left >= @quantity` after the first commits. No process-local lock is involved anywhere.

   </details>

3. <!-- q: exact id="6c2887c3" answer="5" accept="five" -->
   A dish has $5$ portions left. $20$ customers each order $1$ plate at the same moment through the conditional update. How many orders are placed?

   <details><summary>Answer</summary>

   $5$. Each statement waits its turn on the row lock; after five succeed the condition is false, and the other fifteen update $0$ rows and answer `not-enough-portions`.

   </details>

4. <!-- q: mcq id="907b9d4b" -->
   Why does the helper dispose the connection with `await using` outside its try/catch?

   - [x] So the connection returns to the pool on the failure path too, not only on success
   - [ ] Because `using` is required inside a transaction
   - [ ] To commit the transaction
   - [ ] So the rollback runs first

   <details><summary>Answer</summary>

   Disposal at scope end runs whether the work succeeded or threw. Returned only on success, every failed order would leak a checkout until the pool starved.

   </details>

5. <!-- q: open id="48ad390a" -->
   The service checks the dish is available before calling the repository, and the UPDATE repeats `available` in its `WHERE`. Is the second check redundant?

   <details><summary>Answer</summary>

   No. The service's check is a business sentence ("finished for today") made on a value that can change a moment later — Mama can close the dish between the check and the statement. The `WHERE` check is the one that cannot be outrun, and it makes the too-late answer self-explaining. Belt and braces, each guarding a different moment.

   </details>

## Check your understanding: worked problems
<!-- bite: e1864e18-31f9-43a5-b777-5a6426e1d4cc -->

1. <!-- q: exact id="db29c1a0" answer="11" accept="eleven" -->
   The main track stands at a pin of $8$. This lesson adds `POST /orders`, `GET /orders/{orderId:int}` and `PATCH /orders/{orderId:int}/status`. What is the pin now?

   <details><summary>Answer</summary>

   $8 + 3 = 11$: eight main-track operations plus the three orders operations. Classified: $6$ reads ($5 + 1$) and $5$ writes ($3 + 2$); by status, $200$ eight times, $201$ twice, $204$ once.

   </details>

2. <!-- q: exact id="9ae56b68" answer="2999" -->
   Jollof stands at $1500$ naira with $10$ portions. Bayo orders $2$ plates, then the price is unchanged but Ada orders $1$ more. What are the two orders' totals, and what total does the pot's portion count show afterwards?

   <details><summary>Answer</summary>

   Bayo: $2 \times 1500 = 3000$. Ada: $1 \times 1500 = 1500$. Portions: $10 - 2 - 1 = 7$. (Worked one operation per line: $10 - 2 = 8$; $8 - 1 = 7$.)

   </details>

3. <!-- q: exact id="6e1e1ac1" answer="0" accept="zero" -->
   Beans stands at $8$ portions. Three orders arrive together: quantities $5$, $5$ and $3$, each through the conditional update, in that order of arrival. How many portions remain?

   <details><summary>Answer</summary>

   $0$, with the third order refused. Step by step: $5$ placed leaves $8 - 5 = 3$; the second $5$ finds $5 > 3$, updates nothing, $422$; the third $3$ finds $3 \leq 3$, placed, leaving $3 - 3 = 0$.

   </details>

## Practice — independent task
<!-- bite: 21524da0-a21a-4adc-9316-0429f88fd567 -->

1. Build the orders feature whole as printed. Set jollof to order in the $10$-portion seed state (it starts there from migration $003$ on a fresh database; on a used one, note the current count from `GET /menu` first).
2. Run the race for real: $20$ parallel `POST /orders` of $1$ plate of jollof (`for i in $(seq 20); do curl ... & done; wait`). Predict the $201$ count before you run it.
3. Restart the app and `GET` the first order by its id. Then double-PATCH its status to `ready` twice and record the second answer.

**Done when** the $20$-for-$10$ race places exactly $10$ orders with $10$ `not-enough-portions` answers and the dish standing at $0$ portions; the order survives the restart; the second status patch answers $409$ `order-not-pending`; and your pin re-derivation reads $11$ in the open.

## Your project so far
<!-- bite: a26ef422-2aca-47d7-b5f2-56829554cc13 -->

```text
mama-put-api/
├── <project>.csproj          ← template project file, holding Npgsql and Dapper (versions recorded, not pinned)
├── Program.cs                ← orders registrations and map call added beside the menu's
├── appsettings.json          ← still untouched: no connection string, no password
├── migrations/
│   ├── 001_create_dishes.sql ← dishes: identity id, name/price checks
│   ├── 002_create_orders.sql ← orders: dish foreign key, quantity/status checks
│   └── 003_add_portions_left.sql ← portions_left plus the 10/8/0 backfill; still the last migration
├── Data/
│   ├── MigrationRunner.cs    ← applies pending files once each, in their own transactions
│   └── Transactions.cs       ← NEW: InTransactionAsync opens one connection, BEGIN to COMMIT
├── Features/
│   ├── Menu/
│   │   ├── Dish.cs           ← Dish with PortionsLeft; described input records
│   │   ├── MenuRepository.cs ← IMenuRepository + PostgresMenuRepository, five statements
│   │   ├── MenuService.cs    ← async rules over IMenuRepository, throwing kinds
│   │   └── MenuEndpoints.cs  ← async handlers, enveloped successes
│   └── Orders/
│       ├── Order.cs          ← NEW: Order, NewOrder, ChangeStatus records
│       ├── OrdersRepository.cs ← NEW: conditional UPDATE + INSERT in one transaction
│       ├── OrdersService.cs  ← NEW: place, get, mark-ready; business refusals named
│       └── OrdersEndpoints.cs← NEW: POST, GET one, PATCH status under /orders
├── Shared/
│   ├── Errors.cs             ← AppErrorKind (6), AppError, and its factories
│   ├── Validation.cs         ← InputProblem, InputValidator
│   └── AppExceptionHandler.cs← the one handler service: three doors
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore (async seam) plus the specials test
```

Files, counted the 013 way: $14 + 5 = 19$ — the orders feature's four files and `Transactions.cs` added, nothing retired, migrations still $3$, pin $11$.

## Tradeoffs, limits and extensions
<!-- bite: 4701cd6b-e7d9-4d3d-8a63-344084a577e0 -->

The orders repository owning a dishes-table update was chosen over a service-held unit of work, because one cross-table operation does not yet pay for a second concept — with the revisit trigger named: the second operation that must spend portions and write elsewhere (changing a pending order's quantity, two lessons on) either joins this repository or forces the unit-of-work conversation in the open. Named limits: the status vocabulary is the pair migration $002$ built, so `collected` and its migration are later lessons' work; an order's `created_at` is stored but, like the dish's, not yet modelled on the record; and the mark-ready service's exists-or-moved check reads once after the failed update, which is honest at this traffic and would become a single conditional statement's richer answer if the race ever mattered here.

## Before moving on
<!-- bite: 232ec730-7583-4e36-937d-f5ae2190ade7 -->

Mama Put can now take an order that survives a restart, and the last plate goes to exactly one customer — but only because one statement carried its own check. Staff restocking the same pot by sending new totals, customers editing a pending order, and the kitchen reading several numbers at once are races of the wider kind, where the decision needs values read moments earlier. Those are Transactions 1's subject.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/015-do-you-need-an-orm|015 — Do You Need an ORM?]]. Raw Npgsql, Dapper or EF Core, and which of these two repositories' methods you would hand to a library that writes the SQL.

## Related
<!-- bite: 44a0411b-93d2-4f40-a12a-43bdc42a2fbf -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|013 — Data with PostgreSQL 2]] — the pool and the menu repository this transaction spends
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] — the last plate sold twice, stepped through in any framework
- [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3 in Express]] — the same feature over `pg`, where the transaction helper is a TypeScript function

## About this lesson
<!-- bite: 5ce933f8-9f94-41e9-8bc6-1c656b1fee72 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the helper's pool behaviour, the conditional update through Dapper, the service's refusals and every status answer are what they should do, modelled in `scripts/diagrams/aspnet_batch3.py` (pin $8 + 3 = 11$, classified $6$ reads $+$ $5$ writes, $200 \times 8 + 201 \times 2 + 204 \times 1$; files $14 + 5 = 19$; last plate $1$ of $2$ buyers, $5$ of $20$ at $5$ portions; migrations $3$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the manual-`BEGIN` helper, the $0$-row update answer and the orders journeys among its first checks.
- **Scratch-verified (SQL):** the conditional update exactly as printed was run on the labelled scratch PostgreSQL (verification image `postgres:16-alpine`; the lesson pins no tag) in two interleaved sessions: the first took the last portion and inserted its order, the second's identical UPDATE waited on the row lock, then updated $0$ rows returning nothing, with portions standing $0$ and exactly $1$ order present after both committed — the database half of this lesson, observed; the C# half is the modelled half above.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part 3 of the PostgreSQL arc — the check-then-act race, the conditional update, one transaction on one connection, and the orders feature promoted from routing's practice to Postgres.
- **Sources:** this stub's topic list (a race condition, a conditional `UPDATE`, a transaction, and the composition-root lines), the index line for 014, routing's practice trio and its pin derivation, and the Express sibling read for this batch — with ASP.NET divergences pinned in the open: manual `BEGIN` text on one Npgsql connection where Express passes a `pg` client, container registrations where Express constructs, and the status pair `pending`/`ready` that migration $002$ built.
