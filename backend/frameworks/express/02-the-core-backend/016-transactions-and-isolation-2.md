---
id: 4573720b-1048-4dda-995e-97f3d315bd5d
---

# Transactions and Isolation 2: Write Skew, Serializable and Deadlocks

**Write skew is when two transactions read the same rows, each decides from what it read that its own change is allowed, and each writes something different.**

## Before you start
<!-- bite: 5b826d16-d250-4873-b382-0fe8aa510b58 -->

You should have `inTransaction` with isolation options, the restock route and `SELECT ... FOR UPDATE` from [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Recognise write skew: two transactions that each check a rule, both pass, and together break it.
2. Run a transaction at Serializable and retry it when Postgres refuses it.
3. Explain a deadlock, and avoid it by always locking rows in the same order.

## What write skew is
<!-- bite: 1c55feaa-f30d-4ace-b25b-603f3bc90f4f -->

Mama's kitchen can only have 30 plates waiting at once. Checking "is there room?" means adding up many orders, and the order that would break the rule doesn't exist yet. So what do you lock when there's nothing to lock? **Neither overwrites the other, so no row lock notices, but together they break a rule that each one checked.** It's the race that Read Committed and even Repeatable Read let through.

This is part 2 of 2. We add Mama's kitchen limit, watch it break, fix it with Serializable and a retry, and then meet the other way two transactions can trip over each other: a deadlock.

## Where we stopped
<!-- bite: fe071e3b-1ed7-4da0-adc8-0d6e3f11938b -->

Part 1 fixed lost updates by writing changes instead of totals, and by locking a row with `FOR UPDATE` before deciding. Both worked because there was one row that everyone touched: the dish, or the order.

## Think of it like this
<!-- bite: 1e8636ed-83d1-4b0c-b502-87bfd92554e1 -->

Mama's rule: no more than 30 plates on the pass at once, or food goes cold before anyone collects it. Two waiters each glance at the pass. Each counts 28 plates. Each thinks "2 more is fine" and puts down 2. Now there are 32.

Neither waiter moved the other's plates. Neither did anything wrong by their own count. The rule broke in the gap between counting and putting down, and it broke because they counted the same thing and added different things.

**Where the picture stops working.** In a kitchen, the second waiter would see the first one's plates land. Two transactions at Repeatable Read each see their own snapshot, taken before the other's plates landed, until both have committed. Only Serializable notices that their two counts can't both have been true.

## Terms used in this lesson
<!-- bite: 0df56649-6dda-4d51-a680-935248c02a00 -->

1. **Write skew**: This is two transactions reading overlapping data, writing different rows, and together breaking a rule each one checked.
2. **Serializable**: This is the isolation level where Postgres guarantees the result is the same as if the transactions had run one after another, in some order. When it can't, it refuses one of them.
3. **Serialization failure**: This is the error Postgres gives the transaction it refuses, with code `40001`. It means "nothing was saved; run me again".
4. **Deadlock**: This is two transactions each holding a lock the other is waiting for. Neither can go on, so Postgres stops one with code `40P01`.

## Step 1: the kitchen limit, and how it breaks
<!-- bite: 34b20314-d8e4-45d7-a2e5-47cad854b87e -->

The rule goes into `placeTakingPortions` from Data with PostgreSQL 3, before taking the portions:

```ts
const KITCHEN_LIMIT = 30;

const load = await tx.query<{ plates: number }>(
  "SELECT coalesce(sum(quantity), 0)::int AS plates FROM orders WHERE status = 'pending'",
);
if (load.rows[0].plates + quantity > KITCHEN_LIMIT) return { kind: "kitchen-full" } as const;
// ... then the last-plate UPDATE and the INSERT, as before
```

The repository now returns a small result like part 1's `changeQuantity` (`placed`, `not-enough` or `kitchen-full`), and the service turns `kitchen-full` into `422 kitchen-full`: "The kitchen is full right now. Try again in a few minutes."

Now the lunch rush. 28 plates are waiting. Ada orders 2 jollof and Bayo orders 2 rice, at the same moment, in two transactions:

1. Ada's transaction sums the pending plates: 28. 28 + 2 is fine.
2. Bayo's transaction sums the pending plates: 28. Ada hasn't committed, so he can't see her order. Fine.
3. Ada's takes 2 jollof and inserts her order. Commits.
4. Bayo's takes 2 rice and inserts his order. Commits.

32 plates are waiting. The two transactions touched **different** dish rows and inserted **different** order rows, so no row lock ever made one wait for the other.

Can part 1's tools fix it? Not well. `FOR UPDATE` can lock the pending orders that exist, but the danger is the orders that *don't exist yet*: Ada's new row. (And Postgres doesn't allow `FOR UPDATE` with `sum()` anyway.) Repeatable Read gives each transaction a steadier snapshot, but both snapshots still say 28.

## Seeing write skew
<!-- bite: 8e5678d8-1d4c-4084-a5e5-a65aecf69c92 -->

Ada's and Bayo's orders against the 30-plate limit, at Read Committed and at Serializable.

![28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, Ada commits, Bayo's commit is refused with 40001, his retry counts 30, and he is told the kitchen is full](../../../images/ex-write-skew.svg)

## Step 2: Serializable, and trying again
<!-- bite: 47c81c89-1027-466f-b032-5b4fc516f1af -->

At **Serializable**, Postgres watches what each transaction read and what each one wrote. If Ada's writes change what Bayo read (his sum), and the two can't be put in an order that would give the same result, it refuses one of them with `40001`. Nothing of that transaction is saved.

That refusal is not a bug. It's Postgres saying "run me again". When Bayo's transaction runs again, Ada's order has committed, the sum says 30, and he gets `kitchen-full`. Correct.

So Serializable always comes with a retry. `src/db/transaction.ts` gets one more helper:

```ts
const RETRYABLE = new Set(["40001", "40P01"]);   // serialization failure, deadlock

export async function inSerializableTransaction<T>(
  pool: pg.Pool,
  work: (tx: pg.PoolClient) => Promise<T>,
  tries = 3,
): Promise<T> {
  for (let attempt = 1; ; attempt++) {
    try {
      return await inTransaction(pool, work, { isolation: "serializable" });
    } catch (err) {
      const code = (err as { code?: string }).code;
      if (!code || !RETRYABLE.has(code) || attempt === tries) throw err;
      const wait = 20 * 2 ** attempt;                     // 40 ms, then 80 ms
      await new Promise((r) => setTimeout(r, wait / 2 + Math.random() * wait));
    }
  }
}
```

and `placeTakingPortions` uses it instead of `inTransaction`. If all three tries are refused, the error reaches the service, which throws `conflict("busy-try-again", "Lots of orders right now. Please try again.")`, a 409 the app can retry.

## Step 2: rules for the retry
<!-- bite: e0c85af5-acfe-4ca3-a3e0-6077f14e7c40 -->

The retry is simple, but it has rules, and breaking them brings the races back.

1. **The whole transaction runs again, from `BEGIN`.** Not just the last statement. The sum must be read again, or the retry decides from the old 28.
2. **Nothing outside the database happens inside `work`.** No email, no call to Paystack, no message to a queue. A retried transaction would do it twice. Do those after the commit (Background Jobs and Queues 1 and Splitting Out a Microservice 2 show the safe ways).
3. **Few tries, with a growing, random wait.** Like the retries in Calling Other Services Safely 1 later: two busy transactions that retry at the same instant just clash again.
4. **Every transaction that can break the rule must be Serializable.** Postgres only checks transactions running at Serializable against each other. Part 1's `changeQuantity`, which can add plates, gets the kitchen check and `inSerializableTransaction` too. The kitchen marking orders ready only *lowers* the load, so it can stay at Read Committed.

There's a second way to protect this rule: keep one row with the number of pending plates, and change it with the last-plate trick (`UPDATE kitchen SET pending = pending + $1 WHERE pending + $1 <= 30`). Then the rule lives on one row, and plain row locks are enough. It's faster under heavy load, but every path that changes pending plates must remember to update that row. Serializable needs no extra bookkeeping. For Mama Put's traffic, Serializable is the simpler choice.

## Step 3: two transactions waiting for each other
<!-- bite: 6f100f60-81a2-4f0e-bb74-5946a639d16a -->

The kitchen tablet now restocks several dishes at once at the start of a shift: `POST /menu/restock` with `[{"dishId": "1", "add": 10}, {"dishId": "2", "add": 5}]`, in one transaction, one `UPDATE` per dish.

Tunde's tablet sends jollof then rice. Kemi's sends rice then jollof. At the same moment:

1. Tunde's transaction updates jollof and holds its row lock.
2. Kemi's transaction updates rice and holds its row lock.
3. Tunde's now wants rice. Kemi holds it, so he waits.
4. Kemi's now wants jollof. Tunde holds it, so she waits.

Each waits for the other, forever. That's a **deadlock**. Postgres checks for one after a second of waiting (its `deadlock_timeout`), finds the circle, and stops one transaction with `40P01`. The other carries on.

The retry helper would cope, since `40P01` is in `RETRYABLE`. Better is never to deadlock. A deadlock needs two transactions taking the same locks **in different orders**, so the fix is to always take them in the same order. In `menu.pg-repository.ts`:

```ts
restockMany(items) {
  const sorted = [...items].sort((a, b) => Number(a.dishId) - Number(b.dishId));
  return inTransaction(pool, async (tx) => {
    const dishes = [];
    for (const { dishId, add } of sorted) {
      const { rows } = await tx.query<DishRow>(
        "UPDATE dishes SET portions_left = portions_left + $2 WHERE id = $1 RETURNING *",
        [dishId, add],
      );
      if (rows[0]) dishes.push(toDish(rows[0]));
    }
    return dishes;
  });
},
```

Now both tablets lock jollof (id 1) first. Kemi's transaction waits at jollof, *before* it holds rice, so Tunde can finish. Waiting, not deadlocking.

## Seeing the deadlock
<!-- bite: fa71b976-b843-4c7f-8082-13f977260a44 -->

Two batch restocks, in opposite orders and in the same order.

![Tunde's batch locks jollof then wants rice while Kemi's locks rice then wants jollof: each waits for the other in a circle until Postgres stops one with 40P01 after a second; sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes](../../../images/ex-deadlock.svg)

## Step 4: testing a race
<!-- bite: c8ec1390-652b-4f1d-aaaf-c7a313a8dd1a -->

A race needs two connections and a pause in the middle, or it passes by luck. Testing 2 sets up the database tests properly; for now, a test that runs against your local database, `orders.race.test.ts`:

```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import pg from "pg";

test("Serializable refuses the second of two orders that break the kitchen limit", async () => {
  const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL, max: 2 });
  const [ada, bayo] = [await pool.connect(), await pool.connect()];
  const sum = "SELECT coalesce(sum(quantity), 0)::int AS plates FROM orders WHERE status = 'pending'";
  try {
    await ada.query("BEGIN ISOLATION LEVEL SERIALIZABLE");
    await bayo.query("BEGIN ISOLATION LEVEL SERIALIZABLE");
    await ada.query(sum);
    await bayo.query(sum);                                   // both have now read the load
    await ada.query("INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 2, 3000)");
    await ada.query("COMMIT");
    // Bayo's insert or his commit is refused: Postgres may notice at either one.
    await assert.rejects(
      (async () => {
        await bayo.query("INSERT INTO orders (dish_id, quantity, total_naira) VALUES (2, 2, 2400)");
        await bayo.query("COMMIT");
      })(),
      { code: "40001" },
    );
  } finally {
    await ada.query("ROLLBACK").catch(() => {});
    await bayo.query("ROLLBACK").catch(() => {});
    ada.release();
    bayo.release();
    await pool.end();
  }
});
```

The two `BEGIN`s and the two sums happen before either insert, exactly the moment the race needs. `(async () => { ... })()` wraps Bayo's two statements in one promise, so the test passes whichever of them Postgres refuses. Run it at Read Committed (change both `BEGIN`s) and the `assert.rejects` fails: both commit. That failing version is worth seeing once. (The test leaves Ada's order behind; Testing 2 gives each test a clean database.)

## The TypeScript in this lesson
<!-- bite: e4164e67-b454-4e18-bb81-28f0d8979c3e -->

1. **`new Set(["40001", "40P01"])` and `RETRYABLE.has(code)`**: A set of the error codes worth retrying, checked in one step.
2. **`(err as { code?: string }).code`**: `pg` puts Postgres's error code on the error object. Saying what shape we expect lets us read it from an error of unknown type.
3. **`[...items].sort((a, b) => Number(a.dishId) - Number(b.dishId))`**: Copy the array first (`[...items]`), because `sort` changes the array it's called on, then sort by id as numbers. Sorting the texts `"10"` and `"9"` would put `"10"` first.
4. **`const [ada, bayo] = [await pool.connect(), await pool.connect()]`**: Two connections, given names by destructuring. A race test needs two, because one connection runs one transaction at a time.
5. **`assert.rejects(promise, { code: "40001" })`**: Passes only if the promise fails with an error whose `code` is `"40001"`.

## Your project so far
<!-- bite: 77f729ec-52c9-42a8-b6f5-68c20adc61fe -->

```text
mama-put-api/
└── src/
    ├── db/
    │   └── transaction.ts        ← NEW: inSerializableTransaction (retries 40001 and 40P01)
    ├── menu/
    │   ├── menu.pg-repository.ts ← restockMany: locks dishes in id order
    │   └── menu.routes.ts        ← POST /menu/restock (staff, a list)
    └── orders/
        ├── orders.pg-repository.ts ← the 30-plate kitchen limit, at Serializable, in place and changeQuantity
        ├── orders.service.ts     ← 422 kitchen-full, 409 busy-try-again
        └── orders.race.test.ts   ← NEW: two connections, one refused with 40001
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: bbee0b77-55ce-4858-9893-3aa8a82688a4 -->

1. **Using Serializable without a retry.** Refusals are normal at Serializable. Without a retry, they reach customers as errors.
2. **Retrying only the last statement.** The decision was made from an earlier read. Run the whole transaction again.
3. **Side effects inside a transaction that may be retried.** The email goes out twice. Send after commit.
4. **Making only some of the rule's transactions Serializable.** Postgres only checks Serializable transactions against each other. Every path that can break the rule needs it.
5. **Locking the same rows in different orders.** That's how deadlocks are made. Sort first.

## Check your understanding
<!-- bite: d392b42e-615c-4c51-bd79-f05f7c60af46 -->

Try each one before you open the answer.

1. <!-- q: open id="725db496" -->
   28 plates are waiting, and the limit is 30. Ada orders 2 jollof and Bayo orders 2 rice at the same moment, at Read Committed. Why doesn't a row lock stop them both getting through?

   <details><summary>Answer</summary>

   They lock different rows: Ada's takes the jollof row and inserts her own order, Bayo's takes the rice row and inserts his. Neither ever waits for the other. Each counted 28 before the other committed, so each check passed, and 32 plates end up waiting.

   </details>

2. <!-- q: mcq id="30d87560" -->
   At Serializable, Bayo's transaction is refused with `40001`. What should the code do?

   - [x] Run the whole transaction again from `BEGIN`, a few times at most
   - [ ] Run only the failed `INSERT` again
   - [ ] Tell Bayo his order was placed
   - [ ] Switch to Read Committed and try again

   <details><summary>Answer</summary>

   Run the whole transaction again. Nothing was saved, and the retry must read the sum again: it will now see Ada's order, count 30, and answer `kitchen-full`.

   </details>

3. <!-- q: open id="555356cf" -->
   Why must no email be sent inside the function passed to `inSerializableTransaction`?

   <details><summary>Answer</summary>

   Because that function can run more than once. If the first try sends an email and is then refused with `40001`, the retry sends it again, even though only one order was saved. Anything outside the database happens after the commit.

   </details>

4. <!-- q: mcq id="d93e4cbf" -->
   Tunde's batch locks jollof then rice. Kemi's locks rice then jollof. What stops them deadlocking?

   - [x] Sorting each batch by dish id, so both lock jollof first
   - [ ] Running both at Serializable
   - [ ] A longer `deadlock_timeout`
   - [ ] Using `FOR UPDATE` on both dishes

   <details><summary>Answer</summary>

   A deadlock needs the same locks taken in different orders. Sorted, both take jollof first, so Kemi waits before she holds anything, and Tunde can finish. Serializable or `FOR UPDATE` would still take the locks in opposite orders.

   </details>

5. <!-- q: gap id="fbfb15ed" answers="40001" -->
   The Postgres error code for a serialization failure, which means "nothing was saved; run me again", is ___.

   <details><summary>Answer</summary>

   `40001`. A deadlock is `40P01`. The retry helper retries both.

   </details>

6. <!-- q: open id="ae73cbf9" -->
   Part 1's `changeQuantity` can raise an order from 2 plates to 6. Does it need to be Serializable too? Why?

   <details><summary>Answer</summary>

   Yes. It adds plates to the kitchen, so it can break the 30-plate limit with a new order placed at the same moment. Postgres only checks Serializable transactions against each other, so every path that can add plates must check the limit and run at Serializable.

   </details>

## Practice
<!-- bite: 6bce9105-e824-45fe-988e-f5a815855629 -->

1. Add the kitchen limit to `placeTakingPortions` and `changeQuantity`, both through `inSerializableTransaction`.
2. Add `POST /menu/restock` for a batch, sorted by id.
3. Write the race test, run it, then change both `BEGIN`s to Read Committed and watch it fail.
4. With 28 plates waiting, send 10 orders of 2 plates at once with `curl ... &`.

**Done when** the race test passes at Serializable and fails at Read Committed; the 10 parallel orders leave exactly 30 plates waiting, with one `201` and the rest `kitchen-full` or `busy-try-again`; and two opposite batch restocks run together ten times without a `40P01` in the logs.

## Before moving on
<!-- bite: ff0b21c6-d9a3-418f-a2b2-e7342f97119d -->

Mama Put now keeps rules that span many rows: the kitchen never has more than 30 plates waiting, even at the lunch rush, and batch restocks never deadlock.

Meanwhile the orders keep coming. Soon there are thousands, and the kitchen screen still asks for `GET /orders`, all of them at once.

**Next:** [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]]. Filters, search, sort, field selection and page numbers, built safely on top of SQL.

## Related
<!-- bite: 995405ca-9a2d-4d49-8f4f-6e0409dfc4fb -->

- [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]]: write skew and the retry, stepped through on two connections
- [[databases/index|Databases]]: how Postgres's Serializable works inside
- [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|Previous: Transactions and Isolation 1]]

## About this lesson
<!-- bite: cab3a10f-4c2d-4563-a98d-c516738fa7c2 -->

**Level:** Intermediate → Advanced. Lesson 16, part 2 of 2 on transactions and isolation, in [[backend/frameworks/express/index|Express]]. Covers write skew on a rule across many rows (the 30-plate kitchen limit), Serializable with a whole-transaction retry and its rules, the single-counter-row alternative, deadlocks and locking in a fixed order, and testing a race with two connections. Added on 2026-12-10 as one of the missing Mama Put steps. Written against `pg` 8 and PostgreSQL 17; not run yet (see the subject's live-run list).
