---
id: e1e70cf4-676b-4d12-97e4-a2724d455231
---

# Transactions and Isolation 1: Lost Updates and Consistent Reads

**Isolation is how much one transaction is allowed to see of the others running at the same time — Postgres lets you choose a level per transaction, and this lesson spends two of them: Read Committed, loosened wisely, and Repeatable Read, spent on a summary whose numbers must agree.**

## Before you start
<!-- bite: 54399331-8a84-4dec-9e22-90166dfeaa80 -->

You should have the conditional update and `InTransactionAsync` on one borrowed connection from [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3]], with both features on Postgres, the pin at $11$ and $21$ files after [[backend/frameworks/aspnet-core/02-the-core-backend/016-data-access|016 — Data Access]].

After this lesson you will be able to:

1. Spot a lost update caused by client-side arithmetic, and fix it by sending the change and adding it in SQL.
2. Lock a row with `SELECT ... FOR UPDATE` inside a transaction when the code must read before it decides.
3. Read several numbers from one consistent snapshot at Repeatable Read, read-only — and say why that transaction can never be refused.

## What isolation is
<!-- bite: c1010899-f518-4f9a-90eb-86f016304fa6 -->

The three levels are Read Committed (the default), Repeatable Read and Serializable. The higher the level, the more it behaves as if each transaction ran alone, and the more often Postgres has to refuse one and ask you to try again. A transaction makes its own changes all-or-nothing — that was 014. Isolation is about everyone else's changes, arriving in the middle of yours.

This is part 1 of 2. Here we fix two races Read Committed allows — a lost restock and a double-edited order — and give the kitchen a summary whose numbers agree. Part 2 meets a rule no single row can protect, and Serializable.

## Think of it like this
<!-- bite: 80381736-e3c2-4788-b944-3999a465f422 -->

Mama has one notebook where she writes how many plates are left. Tunde cooks $10$ more plates of jollof. He looks: "$3$ left." He goes to wash his hands. Meanwhile Kemi cooks $5$ more, looks ("$3$ left"), and writes "$8$". Tunde comes back and writes "$13$". The pot holds $18$ plates; the notebook says $13$ (or $8$, whoever wrote last). Plates vanished from the books, though nobody ate them.

The fix is to stop writing the answer and start writing the change: "add $10$", "add $5$". Whoever writes second adds to what is there *now*.

**Where the picture stops working.** In Mama's notebook Kemi can see Tunde's pen hovering. A database transaction cannot see another's uncommitted work at all, and at Read Committed each *statement* sees the latest committed value — not the value your transaction saw at its first statement. That gap between two statements is where every race in this lesson lives.

## Where we stopped
<!-- bite: 6ca4771c-7f0d-412e-b305-dc631f2c81f1 -->

Every statement so far ran at Postgres's default level, **Read Committed**, and for 014's one conditional statement it was enough — one statement, one check, no gap. But Mama Put now has three more jobs that read and then write: staff restocking the pot, customers changing a pending order, and the kitchen reading its numbers for the day. Each has a gap between its statements, and each gap is a race of a different shape.

## Terms used in this lesson
<!-- bite: 6138e7f3-4064-48b4-8dca-7107fea5ddff -->

1. **Isolation level**: This is the setting that decides what a transaction sees of other transactions' committed changes while it runs.
2. **Read Committed**: This is Postgres's default level. Each statement sees everything committed before that statement started, so two statements in one transaction can see different data.
3. **Repeatable Read**: This is the level where the whole transaction sees one **snapshot**: the database as it was when the transaction's first statement ran.
4. **Lost update**: This is when two transactions read the same value, each computes a new one, and the second write silently replaces the first.
5. **Row lock**: This is a mark Postgres puts on a row being changed — or read with `FOR UPDATE`. Another transaction that wants to change or lock the same row waits until the first commits or rolls back.

## Step 1: the lost restock
<!-- bite: 2770c9ed-5758-4b0a-97cb-9e521f7c9ec4 -->

Today staff restock through `PATCH /menu/{dishId:int}` sending the new total: `{"portionsLeft": 13}` — except the patch record carries no portions field (013 kept portions out of client input deliberately), so the kitchen tablet works the sum out itself: read the dish, add what was cooked, send the result. That is the notebook story exactly. Two tablets read $3$, two writes land, one restock is lost. Nothing is wrong with either request alone; the client did arithmetic on a value already stale at arrival, and no server isolation level repairs two separate requests.

The fix sends the *change*, and SQL adds it to whatever stands at the moment of writing:

```sql
UPDATE dishes
   SET portions_left = portions_left + @add
 WHERE id = @dishId
RETURNING id AS Id, name AS Name, price_naira AS PriceNaira,
          available AS Available, portions_left AS PortionsLeft
```

`portions_left + @add` is computed by Postgres while it holds the row lock. If Tunde's update runs first, Kemi's waits, then adds $5$ to $13$. Nothing is lost, whichever tablet lands second.

**Done when** the restock can be said as one sentence — "add this change to whatever stands" — and the totals version can be named as the bug: arithmetic performed on somebody else's stale read.

## Step 2: restock through the feature
<!-- bite: f8516a8c-ca77-41f5-b289-98760d7ebb0a -->

The record joins the menu's shapes in `Dish.cs`, described like the others. A range attribute can bound the change but cannot say "and not zero" — `Range(-200, 200)` happily admits $0$ — so the zero rule is the service's, stated below as a deliberate door choice rather than a custom attribute invented for one field:

```csharp
public record RestockRequest(
    [property: Range(-200, 200, ErrorMessage = "add must be between -200 and 200 plates")]
    int Add);
```

The repository spends the relative update, returning the dish or `null` when no dish stands there. The service throws the kinds: missing dish, zero change, and — when a correction would take the pot below zero — the table's `CHECK` refusing with SQLSTATE `23514`, caught at the seam and named in business words (`not-enough-portions`, the same code an order meets):

```csharp
public async Task<Dish> RestockAsync(int id, RestockRequest input)
{
    if (input.Add == 0)
    {
        throw AppError.RuleBroken("nothing-to-restock", "add can't be 0 — send the change you want made.");
    }
    var dish = await _repository.GetAsync(id) ?? throw AppError.NotFound("Dish", id);
    try
    {
        return await _repository.RestockAsync(id, input.Add)
            ?? throw AppError.NotFound("Dish", id);
    }
    catch (PostgresException ex) when (ex.SqlState == "23514")
    {
        throw AppError.RuleBroken("not-enough-portions",
            $"Removing {-input.Add} plates would take {dish.Name} below 0.");
    }
}
```

The route is one more guarded write under the staff key the middleware already enforces for `/menu` writes — no new guard work, which is [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|lesson 005]]'s condition paying its second dividend:

```csharp
menu.MapPost("/{dishId:int}/restock", async (int dishId, MenuService svc, RestockRequest input) =>
{
    InputValidator.Validate(input);
    return Results.Ok(await svc.RestockAsync(dishId, input));
});
```

**Done when** `POST /menu/1/restock` with `{"add":10}` and `{"add":5}` sent together always lands $15$ portions added, a $-99$ correction on a $10$-portion dish answers $422$, and `{"add":0}` answers $422$ `nothing-to-restock` by the service's named rule.

## Seeing the lost restock
<!-- bite: 5b622732-16da-40f8-8087-f49ad46d33dc -->

Tunde's and Kemi's restocks, sent as totals and sent as changes.

![The lost restock two ways: Tunde and Kemi each read 3 portions and send totals of 13 and 8, so the last write wins and 10 cooked plates vanish from the books; sent as changes, the second update adds 5 to the 13 already there, and the pot holds the true 18](../../../images/aspnet3-lost-restock.svg)

## Step 3: when the code has to read first
<!-- bite: 3b9270b3-8eee-4bff-a83e-e4fe9d8bc337 -->

Some changes cannot be one `UPDATE`, because the code must look before it decides. Customers can now change a pending order's quantity: `PATCH /orders/{orderId:int}`. The steps are arithmetic on a remembered value:

1. Read the order: its dish, its quantity, and whether it is still pending.
2. Work out the difference: $2$ plates to $3$ takes one more portion; $3$ to $1$ gives two back.
3. Take or return that many portions, and save the new quantity at today's price.

Two edits at once — a phone that sent twice, two family members on one account — both read "$2$ plates", both compute their difference from $2$, and the pot ends wrong: a lost update again, this time inside our own code, where one statement cannot carry the decision because the decision needs three values read together.

## Step 4: changeQuantity, under lock
<!-- bite: d8b0cc2e-b956-46e6-9aac-88941ae87abd -->

The fix locks the order row at the read, with `SELECT ... FOR UPDATE`, inside 014's transaction — now spent by the orders repository on its borrowed connection. Expected refusals come back as a result kind, the repository reporting facts and the service naming them, as 014's `null` did:

```csharp
public enum ChangeQuantityKind { Changed, NotFound, TooLate, NotEnough }
public sealed record ChangeQuantityResult(ChangeQuantityKind Kind, Order? Order);

public async Task<ChangeQuantityResult> ChangeQuantityAsync(int orderId, int quantity)
{
    return await Transactions.InTransactionAsync(_connectionString, async connection =>
    {
        var order = await connection.QueryFirstOrDefaultAsync<Order>(
            "SELECT " + OrderColumns + " FROM orders WHERE id = @orderId FOR UPDATE",
            new { orderId });
        if (order is null) return new ChangeQuantityResult(ChangeQuantityKind.NotFound, null);
        if (order.Status != "pending") return new ChangeQuantityResult(ChangeQuantityKind.TooLate, null);

        var difference = quantity - order.Quantity;
        var price = await connection.QueryFirstOrDefaultAsync<int?>(
            "UPDATE dishes SET portions_left = portions_left - @difference " +
            "WHERE id = @dishId AND portions_left >= @difference AND (available OR @difference <= 0) " +
            "RETURNING price_naira",
            new { dishId = order.DishId, difference });
        if (price is null) return new ChangeQuantityResult(ChangeQuantityKind.NotEnough, null);

        var changed = await connection.QueryFirstAsync<Order>(
            "UPDATE orders SET quantity = @quantity, total_naira = @totalNaira " +
            "WHERE id = @orderId RETURNING " + OrderColumns,
            new { orderId, quantity, totalNaira = price.Value * quantity });
        return new ChangeQuantityResult(ChangeQuantityKind.Changed, changed);
    });
}
```

Three things to slow down for. **`FOR UPDATE` locks only inside this transaction** — released at `COMMIT` or `ROLLBACK`, which the helper always reaches; outside a transaction the lock would end with its own statement and protect nothing. **The status check sits inside the lock**: if the kitchen marks the order ready while the customer edits, one waits for the other, and the edit either sees `pending` and finishes or sees `ready` and answers too-late — never both. **Giving portions back spends the same statement**: a negative difference makes `portions_left - (-2)` add $2$ back and `portions_left >= -2` trivially true, with `(available OR @difference <= 0)` letting a finished dish receive returns but not give more out.

The service turns the kinds into the kinds clients meet: `NotFound` → $404$ order-not-found, `TooLate` → $409$ order-not-pending, `NotEnough` → $422$ not-enough-portions, `Changed` → $200$ with the order at today's price (a business choice stated in 014's sibling and kept here: Mama charges the price standing when the quantity changes).

**Done when** two parallel edits of one $2$-plate order to $3$ and $4$ leave the pot matching the final quantity exactly, and editing a ready order answers $409$.

## Seeing the order edit with a lock
<!-- bite: 3dbea105-0870-4c8d-b2af-5e482c45d258 -->

Two edits of one order, at the same moment, without and with the lock.

![Editing one order to 3 plates and to 4 at the same moment, without and with a lock: unlocked, both edits read 2 and take 3 portions in all for an order that needed 2 more; with SELECT FOR UPDATE inside a transaction, the second edit waits, reads 3, takes 1 more, and the books match](../../../images/aspnet3-order-edit-lock.svg)

## Step 5: a summary whose numbers agree
<!-- bite: 638a251a-4af2-4e69-939a-e4fe9d8bc337 -->

The kitchen wants one screen at shift start: orders waiting, plates that is, today's takings. Three queries, run at Read Committed, each true alone and together possibly false — order $13$ committed between the first and second makes the screen show $12$ orders waiting beside takings that already include the $13$th. The fix is one snapshot: 014's helper grows the two options, its `BEGIN` text built only from a fixed switch, never from request text:

```csharp
public static async Task<T> InTransactionAsync<T>(
    string connectionString, Func<NpgsqlConnection, Task<T>> work,
    string isolation = "read committed", bool readOnly = false)
{
    var level = isolation switch
    {
        "read committed" => "READ COMMITTED",
        "repeatable read" => "REPEATABLE READ",
        "serializable" => "SERIALIZABLE",
        _ => throw new ArgumentOutOfRangeException(nameof(isolation), isolation, "fixed list only")
    };
    var begin = $"BEGIN ISOLATION LEVEL {level}" + (readOnly ? " READ ONLY" : "");
    // ...borrow, begin, work, commit or roll back, dispose — as 014 printed it...
}
```

The summary then runs its three queries inside `InTransactionAsync(..., "repeatable read", readOnly: true)`, exposed as `GET /orders/summary` behind the staff key (the `{orderId:int}` slot never matches the word `summary`, so no ordering trap waits here — typed slots refuse non-numbers before handlers exist, routing's rule). `READ ONLY` makes Postgres refuse any write in the transaction, documenting intent and catching mistakes. And a read-only Repeatable Read transaction is never refused: only transactions that *write* can meet the "could not serialize" error part 2 lives with.

**Done when** the summary, run while orders land, always shows numbers that were simultaneously true, and the helper's isolation text can be traced to the three-word switch and nowhere else.

## Seeing one snapshot
<!-- bite: a893d9e9-a0c4-4585-9f87-e71ad8355d31 -->

The same three queries, with an order placed between the first and the second.

![The kitchen summary with an order committed between its first and second queries: at Read Committed the counts see 12 orders waiting while the takings already include the 13th; at Repeatable Read all three queries see the one snapshot from the first, and order 13 appears in the next summary](../../../images/aspnet3-snapshot.svg)

## Worked example 1: the lost restock, counted
<!-- bite: 6e04f6ec-7934-4455-9786-ef0b5a58be2f -->

Jollof stands at $3$. Tunde cooks $10$, Kemi cooks $5$. Sent as totals, one operation per line:

$$\begin{aligned}
\text{Tunde writes} &= 3 + 10 = 13 &&\text{read 3, add 10, send 13} \\
\text{Kemi writes} &= 3 + 5 = 8 &&\text{read 3 — stale — add 5, send 8} \\
\text{books show} &= 8 &&\text{whichever landed last} \\
\text{pot holds} &= 3 + 10 + 5 = 18 &&\text{what was actually cooked} \\
\text{vanished} &= 18 - 8 = 10 &&\text{Tunde's ten, from the books}
\end{aligned}$$

Sent as changes, the same arrivals: $3 + 10 = 13$, then the waiting update adds to what stands, $13 + 5 = 18$. The diagram script asserts both traces before drawing the picture.

## Seeing the counts so far
<!-- bite: d6ca571d-3998-4248-b9bc-a9778ff14fa8 -->

The pin's road across the batch, arriving at this lesson's step: $11$ after 014 and 016, $14$ here.

![The operation pin across batch 3: the main track stands at 8 operations through lesson 013, the orders trio promoted in 014 takes it to 11, 016 changes only files behind the seam, transactions 1 adds 3 operations for 14, and the batch restock in transactions 2 makes 15](../../../images/aspnet3-pin-counts.svg)

## Worked example 2: the pin after transactions 1
<!-- bite: 0672996d-a9df-4b3f-bb20-34404b347e6e -->

Three operations join, re-derived one line at a time:

$$\begin{aligned}
\text{pin} &= 11 + 3 &&\text{restock, change quantity, summary} \\
\text{reads} &= 6 + 1 = 7 &&\text{the summary joins the reads} \\
\text{writes} &= 5 + 2 = 7 &&\text{restock and the quantity patch} \\
\text{pin} &= \mathbf{14} &&\text{200 eleven times, 201 twice, 204 once}
\end{aligned}$$

Files do not move: restock grows `Dish.cs`, the menu repository, service and endpoints in place; the quantity edit and summary grow the orders files; `Transactions.cs` gains options in its own file. $21$ files, $3$ migrations, pin $14$ — all three counts stated so the next lesson's derivations start from agreed numbers.

## The C# in this lesson
<!-- bite: 09d9b51f-6c78-4466-9878-43fb622813f9 -->

1. **`ex.SqlState == "23514"`**: Npgsql puts Postgres's five-character SQLSTATE on the exception. `23514` is check-violation — named here, at the one seam that translates it, never matched on message text.
2. **`catch ... when (...)`**: The filter refuses the catch unless the code matches, so unrelated database failures keep travelling instead of becoming business answers.
3. **`SELECT ... FOR UPDATE` through Dapper**: A locking read is an ordinary parameterised query to Dapper; the lock's lifetime belongs to the surrounding transaction, not to the call.
4. **`enum` + result record**: Expected refusals are return values the service switches over. Exceptions stay reserved for the unexpected — the error lessons' vocabulary, spent consistently.
5. **The isolation switch**: Text reaches the `BEGIN` statement only from three compile-time strings. A caller passing anything else gets an argument exception before any SQL exists — the injection-shaped hole closed by construction.

## Common pitfalls and traps
<!-- bite: fe2045b2-af9e-40b6-a034-88e75ea5068a -->

1. **Sending totals for things changed by adding.** Two clients, one lost. Send the change; add it in SQL under the row lock.
2. **Reading, deciding, writing without a lock.** The gap between statements is the race. When the decision needs read values, `SELECT ... FOR UPDATE` inside the transaction makes the read and the writes one act.
3. **Locking outside a transaction.** Without `BEGIN`, the lock dies with its statement. The helper's borrow-begin-work-commit shape is the lock's container.
4. **Letting the lock guard the wrong row.** Locking the dish when the decision reads the order (or the reverse) protects a bystander. Lock the row whose values the decision spends.
5. **Building related numbers at Read Committed.** Each statement true, the set false. One Repeatable Read, read-only transaction — and never let request text choose its level.

## Check your understanding
<!-- bite: 8958417b-73c0-4ac3-95ad-e487a7a5c27b -->

Try each one before you open the answer.

1. <!-- q: open id="96dac093" -->
   Jollof has $3$ portions. Tunde's tablet sends a total of $13$ and Kemi's a total of $8$, both worked out from $3$. What does the database show, and what does the pot hold?

   <details><summary>Answer</summary>

   Whichever landed last, $8$ or $13$. The pot holds $18$. Each tablet summed on a stale value, so one restock was lost — sent as changes ($+10$, $+5$) both land: $3 + 10 + 5 = 18$.

   </details>

2. <!-- q: mcq id="116557d0" -->
   Which restock is safe however many staff send at the same moment?

   - [x] `UPDATE dishes SET portions_left = portions_left + @add WHERE id = @dishId`
   - [ ] `UPDATE dishes SET portions_left = 8 WHERE id = 1`
   - [ ] Read the dish, add in C#, send the new total
   - [ ] The same total sent at Repeatable Read

   <details><summary>Answer</summary>

   The first. Postgres adds to the standing value under the row lock, so concurrent restocks queue and accumulate. The others all write a number derived from a value that may already be stale; isolation levels do not repair separate requests.

   </details>

3. <!-- q: mcq id="b68176f3" -->
   Why does `ChangeQuantityAsync` read the order with `FOR UPDATE`?

   - [x] So a second edit of the same order waits, then reads the new quantity
   - [ ] So the kitchen cannot read the order at all
   - [ ] Because `SELECT` cannot run inside a transaction without it
   - [ ] So Postgres checks the quantity range

   <details><summary>Answer</summary>

   The difference is computed from the quantity read. With the lock, a second edit waits for the first commit and computes from the new quantity — the pot and the order stay in step. Ordinary reads are not blocked by a write lock this way.

   </details>

4. <!-- q: open id="7082a0c5" -->
   An order for $2$ plates is edited to $3$ and to $4$ at the same moment with no lock. How many portions are taken, and how many should have been?

   <details><summary>Answer</summary>

   $3$ taken: $(3 - 2) + (4 - 2) = 1 + 2$. The order ends at whichever wrote last — say $4$ plates, needing only $4 - 2 = 2$ more than the original. One portion vanished from the pot. Locked, the second edit reads $3$ and takes $1$ more: $2$ in all, matching.

   </details>

5. <!-- q: open id="05289723" -->
   The summary runs at Repeatable Read, read-only. Can Postgres refuse it with a serialization error? Why or why not?

   <details><summary>Answer</summary>

   No. Refusals happen to transactions whose writes conflict with what another transaction committed after the snapshot. A read-only transaction writes nothing, reads its snapshot, and always succeeds — it can be slow, never refused.

   </details>

## Check your understanding: worked problems
<!-- bite: 5f5b129f-e5b8-4053-a4a5-37d2c449db7d -->

1. <!-- q: exact id="581296d6" answer="18" accept="eighteen" -->
   Jollof stands at $3$. Restocks of $+10$ and $+5$ arrive together as changes. What does the pot show afterwards, however they order?

   <details><summary>Answer</summary>

   $18$: $3 + 10 = 13$, then $13 + 5 = 18$ — or the reverse order, $3 + 5 = 8$, then $8 + 10 = 18$. Addition under the lock commutes; totals did not.

   </details>

2. <!-- q: exact id="50b110fc" answer="2" accept="two" -->
   An order stands at quantity $2$, portions at $20$. It is edited to $4$ under lock, twice over in sequence (first to $3$ committed, then to $4$). How many portions were taken in all?

   <details><summary>Answer</summary>

   $2$: first edit $3 - 2 = 1$ (portions $20 - 1 = 19$), second reads $3$, takes $4 - 3 = 1$ (portions $19 - 1 = 18$). Unlocked, the same pair takes $(3-2) + (4-2) = 3$ and loses one to the books.

   </details>

3. <!-- q: exact id="cc3c84f1" answer="14" accept="fourteen" -->
   The pin stands at $11$. This lesson adds the restock write, the quantity patch and the summary read. Re-derive it.

   <details><summary>Answer</summary>

   $11 + 3 = 14$: reads $6 + 1 = 7$, writes $5 + 2 = 7$; by status $200$ eleven times (the restock answers $200$ with the updated dish), $201$ twice, $204$ once.

   </details>

## Practice — independent task
<!-- bite: fe620798-091b-4b9a-bc46-64a0974031d9 -->

1. Add the restock route and change the kitchen tablet's instructions to send changes. Keep `PATCH` for name, price and availability.
2. Add `PATCH /orders/{orderId:int}` with the locked `ChangeQuantityAsync`, and `GET /orders/summary` at Repeatable Read read-only.
3. Run the races by hand: ten rounds of paired `+10`/`+5` restocks started together with `&`, then paired edits of one order to $3$ and $4$.

**Done when** ten paired restocks always add exactly $15$; the paired edits leave the pot matching the final quantity to the plate; editing a ready order answers $409$; and the summary never shows a count beside takings it did not both see at one moment.

## Your project so far
<!-- bite: 7b735f39-0086-4937-8f71-462e708972d2 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 016)
    ├── Data/
    │   └── Transactions.cs        ← helper grows { isolation, readOnly } from a fixed switch
    ├── Features/
    │   ├── Menu/
    │   │   ├── Dish.cs            ← NEW record: RestockRequest (Range -200..200)
    │   │   ├── MenuRepository.cs  ← RestockAsync: relative UPDATE ... RETURNING
    │   │   ├── MenuService.cs     ← RestockAsync: zero rule, 23514 named not-enough-portions
    │   │   └── MenuEndpoints.cs   ← POST /menu/{dishId:int}/restock (staff-guarded write)
    │   └── Orders/
    │       ├── Order.cs           ← NEW record: ChangeQuantityRequest; result kinds
    │       ├── OrdersRepository.cs← ChangeQuantityAsync (FOR UPDATE); SummaryAsync (snapshot)
    │       ├── OrdersService.cs   ← kind-to-kind mapping: 404 / 409 / 422
    │       └── OrdersEndpoints.cs ← PATCH /orders/{orderId:int}; GET /orders/summary (staff)
```

Files unchanged at $21$, migrations $3$, pin $11 + 3 = 14$ — the counts worked example 2 derives.

## Tradeoffs, limits and extensions
<!-- bite: 6a504c7b-505e-46e9-b309-420f163137e2 -->

Result kinds over exceptions for expected refusals were chosen so the service's mapping is one visible switch and the error station still owns every translation to HTTP — with the cost named: both kinds and their result record travel in `Order.cs`, and a third refusal kind is a three-place change (enum, member, mapping) made in the open. Named limits: the zero-restock rule lives in the service because the range attribute cannot state it, so a second caller of the repository must not bypass the service; the price charged on edit is today's, Mama's stated choice, which a future lesson may revisit; and Repeatable Read read-only is spent only on the summary — writers stay at Read Committed until part 2 shows what that costs.

## Before moving on
<!-- bite: c9a1481d-f8cf-4a2d-8603-e44aedc9fc03 -->

Mama Put no longer loses restocks or miscounts edited orders, and the kitchen's summary numbers were all true at the same moment. Every fix so far locked a row that already existed. But Mama has a new rule: the kitchen can only have $30$ plates waiting at once. "Is there room?" is a question about many orders, including ones that do not exist yet — there is no single row to lock.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/018-transactions-and-isolation-2|018 — Transactions and Isolation 2]]. A rule across many rows, Serializable with a retry, and two transactions waiting for each other forever.

## Related
<!-- bite: 8021aa41-3953-4b47-ba60-7f535e08a746 -->

- [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]] — Read Committed and Repeatable Read stepped through in any framework
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]] — atomic updates and `FOR UPDATE`
- [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3]] — the conditional update this lesson's edits spend

## About this lesson
<!-- bite: 5fae32b9-55e5-419f-8572-eaf315dee08e -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the helper's isolation switch, the locking read, the snapshot summary and every status answer are what they should do, modelled in `scripts/diagrams/aspnet_batch3.py` (lost restock shown $8$ of $18$ real; order edit $3$ taken unlocked against $2$ locked; snapshot $12$ agreeing at Repeatable Read; pin $11 + 3 = 14$, files $21$, migrations $3$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the `FOR UPDATE` wait, the read-only snapshot and the $23514$ naming among its first checks.
- **Scratch-verified (SQL):** the relative restock, its $23514$ refusal at $-84$ portions, the conditional update's blocked-then-$0$-rows wait, the summary queries and the `FOR UPDATE` handover (waiter read the committed quantity $3$) were run on the labelled scratch PostgreSQL (verification image `postgres:16-alpine`; the lesson pins no tag) in interleaved sessions — the database half observed, the C# half modelled above.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part 1 of 2 on transactions and isolation — lost updates from totals, changes added in SQL, a locked read-decide-write, and a snapshot summary.
- **Sources:** this stub's topic list (restocks as changes, `SELECT ... FOR UPDATE`, a summary from one snapshot), the index line for 017, Express's Transactions 1 read for this batch, and [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|lesson 014]]–[[backend/frameworks/aspnet-core/02-the-core-backend/016-data-access|lesson 016]] here for the helper and seams extended — with divergences pinned in the open: manual `BEGIN` text from a fixed switch where Express builds the same sentence in TypeScript, SQLSTATE naming where Express catches the pg error code, and result kinds where Express returns tagged objects.
