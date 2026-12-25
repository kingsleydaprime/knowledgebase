---
id: 57d82e69-11fa-4723-920c-47b2a1f69c98
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions each check a rule, both pass, and together break it — and Serializable is the isolation level that refuses one of them with "run me again", which is only half a fix until the retry is written.**

## Before you start
<!-- bite: 1a792350-8afb-4016-b53c-d5785816f4c9 -->

You should have the extended transaction helper, the locked quantity edit and the snapshot summary from [[backend/frameworks/aspnet-core/02-the-core-backend/017-transactions-and-isolation-1|017 — Transactions and Isolation 1]], with the pin at $14$ and $21$ files.

After this lesson you will be able to:

1. Recognise write skew: a rule across many rows that no single-row lock can guard.
2. Run a transaction at Serializable, and retry the *whole* transaction when Postgres refuses it with `40001`.
3. Explain a deadlock, and prevent it by always locking rows in the same order.

## What write skew is
<!-- bite: e387f2fe-ca66-47d4-885f-8ad4fb2d75e4 -->

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different. Neither overwrites the other, so no row lock notices, but together they break a rule that each one checked.** It is the race Read Committed and even Repeatable Read let through, because their snapshots still agree with each other — both say the rule holds.

This is part 2 of 2. We add Mama's kitchen limit, watch it break, fix it with Serializable and a retry, and then meet the other way two transactions trip over each other: a deadlock.

## Think of it like this
<!-- bite: d8493bca-9197-4223-83e1-9f29e5279276 -->

Mama's rule: no more than $30$ plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts $28$ plates. Each thinks "$2$ more is fine" and puts down $2$. Now there are $32$.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, and it broke because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each freeze their own snapshot, taken before the other's plates landed, until both commit. Only Serializable notices, at commit time, that their two counts cannot both have been true in any single ordering of events.

## Where we stopped
<!-- bite: 82aff6bb-f534-4aee-823f-d2a9c1790e81 -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row before deciding. Both worked because there was one row everyone touched — the dish, or the order. Mama's new rule touches every pending order at once, and the thing that would break it is an order that does not exist yet. There is nothing to lock.

## Terms used in this lesson
<!-- bite: b67223fe-aa6b-469a-9283-fbc68cede908 -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where Postgres guarantees the result is the same as if the transactions had run one after another, in some order. When it cannot arrange that, it refuses one of them.
3. **Serialization failure**: This is the error Postgres gives the transaction it refuses, SQLSTATE `40001`. It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with SQLSTATE `40P01`.

## Step 1: the kitchen limit, and how it breaks
<!-- bite: d55a6301-643f-4c79-8e37-f83fde55111e -->

The rule goes into `PlaceTakingPortionsAsync` before anything is spent: pending plates plus this order must not pass $30$. The repository's return grows kinds the way 017's did — the service will name each one:

```csharp
public enum PlaceKind { Placed, NotEnough, KitchenFull, Busy }
public sealed record PlaceResult(PlaceKind Kind, Order? Order);

private const int KitchenLimit = 30;

public async Task<PlaceResult> PlaceTakingPortionsAsync(int dishId, int quantity)
{
    try
    {
        return await Transactions.InSerializableTransactionAsync(_connectionString, async connection =>
        {
            var load = await connection.QueryFirstAsync<int>(
                "SELECT coalesce(sum(quantity), 0)::int FROM orders WHERE status = 'pending'");
            if (load + quantity > KitchenLimit)
            {
                return new PlaceResult(PlaceKind.KitchenFull, null);
            }
            // ...the conditional UPDATE and INSERT from 014, unchanged...
        });
    }
    catch (PostgresException ex) when (ex.SqlState is "40001" or "40P01")
    {
        return new PlaceResult(PlaceKind.Busy, null);
    }
}
```

Now the lunch rush. $28$ plates are waiting. Ada orders $2$ jollof and Bayo orders $2$ rice at the same moment, in two transactions. Each sums $28$ — the other's order uncommitted, invisible. Each passes $28 + 2 \leq 30$. Each takes portions from a *different* dish row and inserts a *different* order row: no row lock ever makes one wait. Both commit. $32$ plates are waiting, and every check in the system honestly passed.

Can part 1's tools fix it? Not well. `FOR UPDATE` locks rows that exist; the danger is Ada's row, which does not exist yet — and Postgres will not `FOR UPDATE` a `sum()` anyway. Repeatable Read steadies each snapshot, but both snapshots say $28$. The rule is about a set, and sets need a stronger promise.

**Done when** the break can be narrated step by step — two sums, two passes, two commits, $32$ — with the reason no lock fired stated plainly: different rows, different inserts, one shared count.

## Seeing write skew
<!-- bite: 7421a6fa-5bfa-46b7-a541-a89866f28a7f -->

Ada's and Bayo's orders against the $30$-plate limit, at Read Committed and at Serializable.

![Ada and Bayo against the 30 plate kitchen limit with 28 waiting: at Read Committed each counts 28, adds 2 to different rows, and both commit for 32 waiting; at Serializable the second commit is refused with 40001, its retry counts 30, and it is told the kitchen is full](../../../images/aspnet3-write-skew.svg)

## Step 2: Serializable, and trying again
<!-- bite: 6a00c5a6-f058-49f0-9240-b644629ded65 -->

At **Serializable**, Postgres watches what each transaction read and what each wrote. If Ada's writes change what Bayo read — his sum — and the two cannot be ordered so both results stand, it refuses one with `40001`. Nothing of that transaction is saved. In the scratch verification for this lesson the refusal landed exactly at Bayo's insert: `40001: could not serialize access due to read/write dependencies among transactions`, hint attached by Postgres itself: *"The transaction might succeed if retried."*

That refusal is not a bug. It is Postgres saying "run me again" — and when Bayo's transaction runs again, Ada's order has committed, the sum says $30$, and the answer is `kitchen-full`: correct, and kinder than a wrong success. So Serializable always arrives with its retry. `Transactions.cs` grows the sibling helper; `40P01` (deadlock, next step) is worth the same retry, so both codes ride:

```csharp
public static async Task<T> InSerializableTransactionAsync<T>(
    string connectionString, Func<NpgsqlConnection, Task<T>> work, int tries = 3)
{
    for (var attempt = 1; ; attempt++)
    {
        try
        {
            return await InTransactionAsync(connectionString, work, "serializable");
        }
        catch (PostgresException ex) when (ex.SqlState is "40001" or "40P01")
        {
            if (attempt == tries) throw;
            await Task.Delay(20 * 2 ** attempt + Random.Shared.Next(0, 20 * 2 ** attempt));
        }
    }
}
```

Read the helper slowly. The retry is of the **whole** work function — the sum is re-read, never reused from the refused attempt, or Bayo decides from the old $28$ forever. The wait grows ($40$, then $80$ milliseconds, plus jitter): two busy transactions retrying at the same instant would just collide again. Three tries, then the exception reaches the repository's catch above and becomes `Busy` — the service's $409$ `busy-try-again`, a refusal the client can retry at the door, which is the system's last resort speaking plainly.

**Done when** the helper can be recited: whole transaction, three tries, growing jittered waits, `40001` and `40P01` only — every other exception travelling straight through untouched.

## Step 2: rules for the retry
<!-- bite: a0cbecb8-ef34-464c-bc58-97f00a7e9352 -->

The retry is simple, but it has rules, and breaking them brings the races back:

1. **Nothing outside the database happens inside the work.** No email, no Paystack call, no queue message. A retried transaction runs its work *again* — a side effect sent inside would happen twice for one saved order. Outside effects wait until after the commit that stands, the pattern the jobs lessons build.
2. **Every transaction that can break the rule must be Serializable.** Postgres only checks Serializable transactions against each other. A Read Committed writer adding plates beside a Serializable checker is unchecked — so `ChangeQuantityAsync` gets the kitchen check and the serializable helper too, with its own sum arithmetic stated: the pending load *includes this order at its old quantity*, so the projection is `load - order.Quantity + quantity`, and only a rise can break the limit. The kitchen marking orders ready only *lowers* the load and stays Read Committed.
3. **Refusal is a normal outcome, priced in.** At busy moments some Serializable transactions will be refused and retried; that is the level working, not failing. The $409$ after exhausted tries is the pressure valve, sized at $3$ tries so ordinary contention never reaches it.

There is a second way to protect this rule: one counter row — `UPDATE kitchen SET pending = pending + @delta WHERE pending + @delta <= 30` — reusing 014's conditional-update trick on a single row everyone contends for. Then plain row locks suffice, faster under heavy load, but every path that changes pending plates must remember the counter. Serializable needs no extra bookkeeping. For Mama Put's traffic, Serializable is the simpler choice — stated, with its alternative on the record.

## Step 3: two transactions waiting for each other
<!-- bite: c9d7356e-51c2-4d19-b80e-3b018304c5be -->

The kitchen tablet now restocks several dishes at once at shift start: `POST /menu/restock` with `[{"dishId":1,"add":10},{"dishId":2,"add":5}]`, one transaction, one relative update per dish (017's statement). Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment:

1. Tunde's transaction updates jollof and holds its row lock.
2. Kemi's updates rice and holds its row lock.
3. Tunde's wants rice. Kemi holds it: he waits.
4. Kemi's wants jollof. Tunde holds it: she waits.

Each waits for the other, forever. That is a **deadlock**. Postgres detects the circle after its `deadlock_timeout` (one second by default), stops one transaction with `40P01`, and lets the other carry on — in this lesson's scratch verification, the $40P01$ arrived with the two processes named in its detail, waiting on each other's locks. The retry helper would cope, since `40P01` rides in it — but a deadlock avoided is better than a deadlock retried, and avoidance here is one sort:

```csharp
public async Task<List<Dish>> RestockManyAsync(List<RestockItem> items)
{
    var sorted = items.OrderBy(i => i.DishId).ToList();
    return await Transactions.InTransactionAsync(_connectionString, async connection =>
    {
        var dishes = new List<Dish>();
        foreach (var item in sorted)
        {
            var dish = await connection.QueryFirstOrDefaultAsync<Dish>(
                "UPDATE dishes SET portions_left = portions_left + @add WHERE id = @dishId RETURNING " + DishColumns,
                new { item.DishId, item.Add });
            if (dish is not null) dishes.Add(dish);
        }
        return dishes;
    });
}
```

Now both batches lock jollof (id $1$) first. Kemi's transaction waits *at jollof, before it holds anything*, so Tunde can finish and release rice into her waiting hands. Waiting, not deadlocking. The service guards the batch before the repository spends it — every `Add` inside $-200$..$200$ and non-zero, the same two rules 017 stated for single restocks, checked in one loop so a bad batch refuses whole rather than half-landing (the transaction would roll back anyway; the check exists so the refusal names the item, in the open).

**Done when** two opposite batch restocks run together ten times with no `40P01` in any answer, and the lock-order sentence can be said: sorted by id, both take lock $1$ first, so no circle can form.

## Seeing the deadlock
<!-- bite: b8b87b9b-ceaa-4a3a-a9c9-af308c98e19f -->

Two batch restocks, in opposite orders and in one order.

![Two batch restocks in opposite lock orders and in one lock order: Tunde locks jollof then wants rice while Kemi locks rice then wants jollof, each waiting for the other until Postgres stops one with 40P01; sorted by dish id, both lock jollof first, so Kemi waits holding nothing and Tunde finishes](../../../images/aspnet3-deadlock-order.svg)

## Step 4: testing a race
<!-- bite: 72551e2a-b48f-4d7b-b579-0613f2242336 -->

A race needs two connections and a pause in the middle, or it passes by luck. One test, in `MamaPutApi.Tests/RaceTests.cs`, drives the interleaving directly against the same database the app uses (connection string from the same environment variable the composition root reads; the test run fails loudly without it, by design):

```csharp
[Fact]
public async Task Serializable_refuses_the_second_order_that_breaks_the_kitchen_limit()
{
    var cs = Environment.GetEnvironmentVariable("ConnectionStrings__MamaPut")!;
    await using var ada = new NpgsqlConnection(cs);
    await using var bayo = new NpgsqlConnection(cs);
    await ada.OpenAsync();
    await bayo.OpenAsync();
    const string sum = "SELECT coalesce(sum(quantity), 0)::int FROM orders WHERE status = 'pending'";

    await new NpgsqlCommand("BEGIN ISOLATION LEVEL SERIALIZABLE", ada).ExecuteNonQueryAsync();
    await new NpgsqlCommand("BEGIN ISOLATION LEVEL SERIALIZABLE", bayo).ExecuteNonQueryAsync();
    var adaLoad = await ada.QueryFirstAsync<int>(sum);
    var bayoLoad = await bayo.QueryFirstAsync<int>(sum);          // both have now read the load
    Assert.Equal(adaLoad, bayoLoad);

    await ada.ExecuteAsync("INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 2, 3000)");
    await new NpgsqlCommand("COMMIT", ada).ExecuteNonQueryAsync();

    var refused = await Record.ExceptionAsync(async () =>
    {
        await bayo.ExecuteAsync("INSERT INTO orders (dish_id, quantity, total_naira) VALUES (2, 2, 2400)");
        await new NpgsqlCommand("COMMIT", bayo).ExecuteNonQueryAsync();
    });
    Assert.IsType<PostgresException>(refused);
    Assert.Equal("40001", ((PostgresException)refused!).SqlState);
}
```

The two `BEGIN`s and the two sums happen before either insert — exactly the moment the race needs — and the assertion accepts the refusal at Bayo's insert *or* his commit, wrapped in one delegate, because Postgres may notice at either. Run the same test with both `BEGIN`s at Read Committed and it fails: both commit, and the limit stands broken at $32$ in the test's own data. That failing version is worth seeing once, which is Practice step 3. (The test leaves Ada's order behind; the testing lessons give each test a clean database.)

**Done when** the test passes at Serializable and fails — visibly, instructively — at Read Committed, with the load both connections read asserted equal before either writes.

## Worked example 1: write skew, counted
<!-- bite: d7602d1a-076d-4631-9cfe-8ef830535e89 -->

$28$ plates waiting, limit $30$, two orders of $2$, one line per operation:

$$\begin{aligned}
\text{Read Committed final} &= 28 + 2 + 2 = 32 &&\text{both checks pass, rule broken} \\
\text{Serializable: placed} &= 1 &&\text{Ada commits; Bayo refused 40001} \\
\text{Bayo retry sees} &= 28 + 2 = 30 &&\text{his check: } 30 + 2 > 30, \text{ kitchen-full} \\
\text{final} &= \mathbf{30} &&\text{at the limit, never over}
\end{aligned}$$

And the rush version the diagram script models: $10$ orders of $2$ against the $28$-waiting limit, each retried whole until it stands or refuses — exactly $1$ placed, $9$ answered `kitchen-full` (or, under heavier contention than the model, `busy-try-again`), waiting standing at $30$ when the dust settles.

## Seeing the counts so far
<!-- bite: 2cb67194-cd33-4f18-8266-7fe9441c1e6a -->

The pin's road across the batch, arriving at its end: $14$ after transactions 1, $15$ here.

![The operation pin across batch 3: the main track stands at 8 operations through lesson 013, the orders trio promoted in 014 takes it to 11, 016 changes only files behind the seam, transactions 1 adds 3 operations for 14, and the batch restock in transactions 2 makes 15](../../../images/aspnet3-pin-counts.svg)

## Worked example 2: the pin after transactions 2
<!-- bite: 6fbbce18-6c8b-4038-b082-4edf8bd613cc -->

One operation joins — the batch restock — re-derived beside the retries it rides on:

$$\begin{aligned}
\text{pin} &= 14 + 1 &&\text{POST /menu/restock} \\
\text{reads} &= 7 &&\text{unchanged} \\
\text{writes} &= 7 + 1 = 8 &&\text{the batch joins the writes} \\
\text{pin} &= \mathbf{15} &&\text{200 twelve times, 201 twice, 204 once}
\end{aligned}$$

Files: $21 + 1 = 22$ (the race test joins `MamaPutApi.Tests`); migrations still $3$ — the kitchen limit is an application rule over standing tables, and no schema change carries it.

## The C# in this lesson
<!-- bite: 0ff1afc6-6573-4298-a146-f014327f1ce8 -->

1. **`ex.SqlState is "40001" or "40P01"`**: Pattern matching on strings — the catch fires only for the two codes worth retrying, and the pattern reads as the membership test it is.
2. **`await Task.Delay(20 * 2 ** attempt + Random.Shared.Next(...))`**: Exponential backoff with jitter. `**` is power; `Random.Shared` is the thread-safe shared instance — no lock, no seed bookkeeping.
3. **`items.OrderBy(i => i.DishId)`**: LINQ ordering the batch copy before any lock is taken. The sort is the deadlock fix; everything after it is ordinary work.
4. **`Record.ExceptionAsync`**: xUnit's capture-a-failure helper — the test asserts *which* failure, SQLSTATE included, instead of merely hoping one arrives.
5. **`load - order.Quantity + quantity`**: The kitchen projection for an edit, computed in the open: the pending sum already counts this order at its old quantity, so the check must swap old for new before comparing with $30$.

## Common pitfalls and traps
<!-- bite: e47da95a-504d-4ff2-9f41-7b3933f6d82a -->

1. **Serializable without a retry.** Refusals are the level working as designed; unwrapped, they reach customers as errors. Every Serializable transaction ships with its whole-transaction retry or it does not ship.
2. **Retrying only the failed statement.** The decision was made from an earlier read. Re-running the insert alone re-decides from the refused attempt's stale sum — run the work again from `BEGIN`.
3. **Side effects inside retried work.** An email sent in attempt one arrives twice when attempt two succeeds. Database writes inside; the world outside waits for the commit.
4. **One writer left at Read Committed.** Postgres serialises Serializable transactions *among themselves*. Every path that can add plates — place and change-quantity alike — must run Serializable and check the same sum, or the rule has an unguarded door.
5. **Locking in arrival order.** Batches locked in request order deadlock by symmetry. Sort by id first; let others wait holding nothing.

## Check your understanding
<!-- bite: f31bca7a-c309-4dec-a4d7-4efb99bb7dda -->

Try each one before you open the answer.

1. <!-- q: open id="d4676467" -->
   $28$ plates are waiting, limit $30$. Ada orders $2$ jollof and Bayo $2$ rice at the same moment at Read Committed. Why does no row lock stop them both?

   <details><summary>Answer</summary>

   They lock different rows: Ada's takes the jollof row and inserts her own order, Bayo's the rice row and his. Neither waits for the other. Each summed $28$ before the other committed, so both checks pass and $28 + 2 + 2 = 32$ plates end up waiting.

   </details>

2. <!-- q: mcq id="8806cd0c" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should the code do?

   - [x] Run the whole transaction again from `BEGIN`, a few times at most
   - [ ] Run only the failed `INSERT` again
   - [ ] Tell Bayo his order was placed
   - [ ] Drop to Read Committed and try again

   <details><summary>Answer</summary>

   Run the whole transaction again. Nothing was saved; the retry re-reads the sum, sees Ada's committed $2$ (load $30$), and answers `kitchen-full` correctly.

   </details>

3. <!-- q: open id="9b027e25" -->
   Why must no email be sent inside the work passed to `InSerializableTransactionAsync`?

   <details><summary>Answer</summary>

   The work can run more than once. If attempt one sends the email and is then refused, attempt two sends it again — two emails for zero saved orders on that path, or two for one. Anything outside the database happens after the commit that stands.

   </details>

4. <!-- q: mcq id="e8b7225a" -->
   Tunde's batch locks jollof ($1$) then rice ($2$). Kemi's locks rice then jollof. What stops the deadlock?

   - [x] Sorting each batch by dish id, so both lock $1$ first
   - [ ] Running both batches at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Adding `FOR UPDATE` to both updates

   <details><summary>Answer</summary>

   Consistent lock order. Sorted, Kemi waits at jollof before holding rice, so Tunde finishes and releases both. Serializable and `FOR UPDATE` change *how* conflicts resolve, not the order locks are taken in — the circle still forms.

   </details>

5. <!-- q: exact id="ee330c9d" answer="40001" -->
   The Postgres SQLSTATE for a serialization failure — "nothing was saved; run me again" — is what?

   <details><summary>Answer</summary>

   `40001`. Its sibling `40P01` is deadlock-detected. The retry helper retries both, three tries with growing jittered waits, then surfaces `busy-try-again`.

   </details>

## Check your understanding: worked problems
<!-- bite: 3f69879e-9863-4ead-b9f9-f63a82f0214f -->

1. <!-- q: exact id="3698954c" answer="30" accept="thirty" -->
   $28$ plates wait. Ten orders of $2$ plates arrive together, each at Serializable with whole-transaction retry. How many plates wait when it settles, and how many orders placed?

   <details><summary>Answer</summary>

   $30$ waiting, $1$ placed. The first commit stands at $28 + 2 = 30$; every other order's retry re-reads $30$, finds $30 + 2 > 30$, and answers `kitchen-full` (or `busy-try-again` under heavier contention than the model).

   </details>

2. <!-- q: exact id="064906b2" answer="31" accept="thirty-one" -->
   $27$ plates wait. An order edit raises a pending $2$-plate order to $6$. What is the projected load the kitchen check must compute, and does it pass a limit of $30$?

   <details><summary>Answer</summary>

   $27 - 2 + 6 = 31$ — refused, `kitchen-full`. The load already counts this order at its old $2$; the projection swaps old for new. One operation per line: $27 - 2 = 25$; $25 + 6 = 31$; $31 > 30$.

   </details>

3. <!-- q: exact id="de79cef4" answer="15" accept="fifteen" -->
   The pin stands at $14$ ($7$ reads, $7$ writes). This lesson adds only `POST /menu/restock`. Re-derive the pin and the file count ($21$ files before, one race-test file added).

   <details><summary>Answer</summary>

   Pin $14 + 1 = 15$: reads $7$, writes $7 + 1 = 8$; statuses $200$ twelve times, $201$ twice, $204$ once. Files $21 + 1 = 22$. Migrations stay $3$.

   </details>

## Practice — independent task
<!-- bite: 7317b011-c7ca-40a8-9b70-8850ea94dcad -->

1. Add the kitchen check to `PlaceTakingPortionsAsync` and `ChangeQuantityAsync`, both through `InSerializableTransactionAsync`; map `KitchenFull` to $422$ `kitchen-full` and `Busy` to $409$ `busy-try-again` in the services.
2. Add `POST /menu/restock` for batches, sorted by dish id in the repository.
3. Write the race test. Run it. Then change both `BEGIN`s to Read Committed and watch it fail — the instructive failure, kept.
4. With $28$ plates waiting, send $10$ orders of $2$ plates at once with `curl ... &`.

**Done when** the race test passes at Serializable and fails at Read Committed with $32$ standing in its data; the $10$-order rush leaves exactly $30$ plates waiting with one $201$ and the rest refused; and two opposite batch restocks run together ten times with no `40P01` answered to any client.

## Your project so far
<!-- bite: e32cd228-58c6-44b7-98c9-68738e1e46cb -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 016)
    ├── Data/
    │   └── Transactions.cs        ← NEW: InSerializableTransactionAsync (40001/40P01, 3 tries)
    ├── Features/
    │   ├── Menu/
    │   │   ├── Dish.cs            ← NEW records: RestockItem, BatchRestockRequest
    │   │   ├── MenuRepository.cs  ← RestockManyAsync: sorted by id, one transaction
    │   │   ├── MenuService.cs     ← batch guards (range + zero, per item, in the open)
    │   │   └── MenuEndpoints.cs   ← POST /menu/restock (staff-guarded write)
    │   └── Orders/
    │       ├── OrdersRepository.cs← kitchen limit in place + changeQuantity, at Serializable
    │       └── OrdersService.cs   ← kitchen-full 422, busy-try-again 409
    └── MamaPutApi.Tests/
        └── RaceTests.cs           ← NEW: two connections, one refused with 40001
```

Files $21 + 1 = 22$, migrations $3$, pin $14 + 1 = 15$.

## Tradeoffs, limits and extensions
<!-- bite: 87d65b77-8a7a-414e-914d-136eafd0f771 -->

Serializable-plus-retry was chosen over the single-counter-row design for this traffic, with the alternative on the record in step 2 and its revisit trigger named: sustained refusal rates visible in logs would argue for the counter row, which trades bookkeeping on every pending-changing path for fewer retries under contention. Named limits: the retry's $3$ tries and $40$/$80$ millisecond waits are this subject's chosen shape, not measured optima; the race test needs the database env var and leaves its order behind until the testing lessons give it a clean database; and `changeQuantity`'s projection arithmetic assumes the pending sum it reads includes the order being edited — true while the edit holds its `FOR UPDATE` lock inside the same Serializable transaction, and the reason both guards ride in one transaction or none.

## Before moving on
<!-- bite: 1ac32d0e-aead-4c28-a108-83247db97bcf -->

Mama Put now keeps rules that span many rows: the kitchen never has more than $30$ plates waiting even at the lunch rush, batch restocks never deadlock, and a refused transaction runs again whole instead of failing sideways. Meanwhile the orders keep coming — soon there are thousands, and every screen still asks for all of them at once.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/019-listing-1|019 — Pagination, Filtering, Searching, Sorting and Field Selection 1]]. Filters, search, sort, field selection and page numbers, built safely on top of SQL.

## Related
<!-- bite: 9609af7c-bacc-45ba-bf4d-a757790151e1 -->

- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]] — write skew and the retry stepped through in any framework
- [[databases/index|Databases]] — how Postgres's Serializable works inside
- [[backend/frameworks/aspnet-core/02-the-core-backend/017-transactions-and-isolation-1|017 — Transactions and Isolation 1]] — the locks and snapshot this lesson builds past

## About this lesson
<!-- bite: 0238c7f9-003c-4d14-8bff-8922d0339775 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the serializable helper, the kitchen kinds, the sorted batch restock, the race test's first run and every status answer are what they should do, modelled in `scripts/diagrams/aspnet_batch3.py` (write skew $28 + 2 + 2 = 32$ at Read Committed, $1$ of $10$ placed at Serializable leaving $30$; retry codes `40001`/`40P01`, waits $40$/$80$ over $3$ tries; deadlock circle against sorted $[1, 2]$; pin $14 + 1 = 15$, files $21 + 1 = 22$, migrations $3$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the refusal code's arrival point (insert or commit), the retry timings and the deadlock detector among its first checks.
- **Scratch-verified (SQL):** the write skew exactly as narrated was run on the labelled scratch PostgreSQL (verification image `postgres:16-alpine`; the lesson pins no tag) in two interleaved Serializable sessions — both sums read $28$, the first insert committed standing at $30$, the second refused `40001` *"could not serialize access due to read/write dependencies among transactions"* with Postgres's own hint that retrying might succeed; and the unsorted batch restocks deadlocked with `40P01`, each process named waiting on the other's lock. The database half observed; the C# half modelled above.
- **Level:** Intermediate to Advanced. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part 2 of 2 on transactions and isolation — write skew, Serializable with a whole-transaction retry and its rules, deadlocks and fixed lock order, and testing a race with two connections.
- **Sources:** this stub's topic list (the $30$-plate kitchen limit, Serializable with a retry, locking in a fixed order), the index line for 018, Express's Transactions 2 read for this batch, and [[backend/frameworks/aspnet-core/02-the-core-backend/014-data-with-postgres-3|lesson 014]]–[[backend/frameworks/aspnet-core/02-the-core-backend/017-transactions-and-isolation-1|lesson 017]] here for the helper, kinds and sums extended — with divergences pinned in the open: SQLSTATE pattern-matching where Express checks a `pg` error code, result kinds carried in records where Express returns tagged objects, and the edit-projection arithmetic (`load - old + new`) that ASP.NET's shape makes explicit.
