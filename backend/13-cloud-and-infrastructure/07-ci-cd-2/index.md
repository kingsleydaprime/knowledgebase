---
id: 3a8b6630-96d2-441c-9701-e2444939ab12
---

# CI/CD 2: Changing the Database Without Downtime

**During a rolling deploy, the old and new releases of the code run at the same time against one database, so every schema change must work with both; renaming a column in one step breaks the old release, and expand and contract makes the change in small steps that each version can live with.**

## What makes database changes the dangerous part
<!-- bite: a935c0ca-c25b-4790-b422-370006eda9cb -->

[[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]] replaced pods one at a time without dropping a request. For those minutes, some pods run the old release and some the new. The code is fine with that. The database isn't, unless you plan for it.

Mama Put wants to rename `orders.phone` to `orders.customer_phone`. The obvious way is one migration, `RENAME COLUMN`, then deploy the code that uses the new name. But the migration runs before the deploy finishes, and every old pod still running is now sending `INSERT INTO orders (phone)` to a table with no `phone` column.

**Expand and contract** does it in steps. **Expand**: add the new column, so the schema suits both releases. Deploy code that writes both columns. **Backfill**: copy old rows across. Deploy code that reads the new column. **Contract**: once nothing uses the old column, remove it. Each step is safe beside the one before it, and each can be rolled back. This lesson measures the one-step rename and every stage of expand and contract with both releases running.

## Before you start
<!-- bite: 8a972b74-f2f5-450e-8dfb-8a9ab8d3b783 -->

You should have finished [[backend/13-cloud-and-infrastructure/06-ci-cd-1/index|CI/CD 1]], and migrations from [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]].

After this lesson you will be able to:

1. Explain why a schema change has to suit two releases at once.
2. Break a rename into expand, backfill and contract steps.
3. Order migrations and deploys so each pair of running releases works.
4. Say when it's safe to roll back, and when it stops being safe.

## Where we stopped
<!-- bite: d9fd8888-6c48-46be-9c2d-9bb7d980ceb1 -->

The pipeline builds and tests an image for every change. Today `migrate.ts` holds four releases of the order code, `v1` to `v4`, and the migrations between them, and the lab runs two releases side by side after each migration, as a rolling deploy would.

## Think of it like this
<!-- bite: d2a07de8-3194-4dec-9d32-7bc234d736d2 -->

The order book has a column headed "phone". Mama Put wants it headed "customer phone". She crosses out "phone" and writes "customer phone" at lunchtime. The new waiters are happy; the old waiters, still on shift, look for "phone", can't find it, and stop taking orders.

The careful way: first add a new column, "customer phone", beside the old one. Tell every waiter to fill in both. Copy the old numbers across. Then tell waiters to read from the new column. Weeks later, when no waiter on any shift still looks at "phone", tear it out.

**Where the picture stops working.** In a book you can see who's still using the old column. In a system you have to know, from your deploys, that no running release reads it, before you drop it.

## Terms used in this lesson
<!-- bite: bce13fa7-6327-4ef2-b899-95489d6b55cd -->

1. **Rolling deploy**: This is replacing a release's instances a few at a time, so two releases run at once for a while.
2. **Backward-compatible migration**: This is a schema change the currently running code still works with.
3. **Expand and contract**: This is making a breaking schema change as several compatible steps: add the new shape, move to it, then remove the old shape. It's also called parallel change.
4. **Backfill**: This is filling a new column or table from existing rows.
5. **Dual write**: Here, writing the same value to the old and the new column, so either release can read it.

## Step 1: four releases and their migrations
<!-- bite: efd6bfc7-45c5-4b22-a2e0-e5dbc008348a -->

Create `migrate.ts`:

```ts
import type pg from "pg";

// Renaming orders.phone to orders.customer_phone. During a rolling deploy the old and new versions of the
// code run at the same time, against the same database, for minutes. Each version is how one release of
// Mama Put's code places and reads orders.
export type Version = {
  place: (db: pg.Pool, phone: string) => Promise<number>;
  phoneOf: (db: pg.Pool, id: number) => Promise<string | null>;
};
const insert = async (db: pg.Pool, sql: string, args: unknown[]) => Number((await db.query(sql, args)).rows[0].id);
const read = async (db: pg.Pool, col: string, id: number) =>
  (await db.query(`SELECT ${col} AS p FROM orders WHERE id = $1`, [id])).rows[0]?.p ?? null;

export const versions: Record<string, Version> = {
  // The release running today: only knows `phone`.
  v1: { place: (db, p) => insert(db, "INSERT INTO orders (phone) VALUES ($1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "phone", id) },
  // Writes both columns, still reads the old one. Safe beside v1.
  v2: { place: (db, p) => insert(db, "INSERT INTO orders (phone, customer_phone) VALUES ($1, $1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "phone", id) },
  // Writes both, reads the new one. Safe beside v2, once old rows are backfilled.
  v3: { place: (db, p) => insert(db, "INSERT INTO orders (phone, customer_phone) VALUES ($1, $1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "customer_phone", id) },
  // Only knows the new column. Safe beside v3, once `phone` may be left empty.
  v4: { place: (db, p) => insert(db, "INSERT INTO orders (customer_phone) VALUES ($1) RETURNING id", [p]),
        phoneOf: (db, id) => read(db, "customer_phone", id) },
};

// The one-step way: rename the column, then deploy code that uses the new name.
export const renameInOneStep = "ALTER TABLE orders RENAME COLUMN phone TO customer_phone";

// Expand and contract: each migration only adds what the next release needs, or removes what no running
// release uses any more. Each runs between two rolling deploys.
export const expandContract = {
  expand: "ALTER TABLE orders ADD COLUMN customer_phone text",                           // before v2
  backfill: "UPDATE orders SET customer_phone = phone WHERE customer_phone IS NULL",       // before v3
  relax: "ALTER TABLE orders ALTER COLUMN phone DROP NOT NULL",                            // before v4
  contract: "ALTER TABLE orders DROP COLUMN phone",                                        // after v4 is everywhere
};
```

Read the comments as a deploy plan: each migration runs, then the next release rolls out, beside the last one, until it's everywhere. Each release is a small change from the one before it.

**Done when** `migrate.ts` exists.

## Step 2: the rename in one step
<!-- bite: a805b87c-f3e2-439b-8397-80e65bb115fe -->

With 200 existing orders, run `renameInOneStep`, then run `v1` and `v4` together, each placing 50 orders and reading back every order.

<details><summary>What you should see</summary>

Hundreds of errors: every one of `v1`'s inserts and reads fails with "column phone does not exist". In a real deploy that's every request on every old pod until the last one is replaced, a few minutes of failed orders. Doing the migration after the deploy instead just moves the problem: then the new pods fail until it runs.

</details>

![A one-step rename during a rolling deploy: once the column is renamed, every old pod still running fails on every query until it's replaced](../../images/bk-rename.svg)

**Done when** you've seen the old release fail.

## Step 3: expand and contract
<!-- bite: 9866560c-933b-4378-b5a4-f451f7059a3b -->

Start again. Run each migration in turn, and after each, run the old and the new release together: `expand` then `v1` with `v2`, `backfill` then `v2` with `v3`, `relax` then `v3` with `v4`, and finally `contract` with only `v4`.

<details><summary>What you should see</summary>

Every stage: 0 errors and 0 reads without a phone. After `expand`, both columns exist; `v1` writes one, `v2` writes both, and both read the old one. After `backfill`, every row has the new column filled, so `v3` can read it. After `relax`, `phone` may be empty, so `v4` can stop writing it. Only once `v4` runs everywhere does `contract` drop the old column.

</details>

![Expand and contract: add the column, write both, backfill, read the new one, stop writing the old one, drop it; at every step the two releases running together both work](../../images/bk-expand-contract.svg)

The whole rename took four deploys instead of one. That's the price, and it's paid in time, not in failed orders. Teams often do several unrelated expand steps together and contract weeks later, in a clean-up release.

**Done when** every stage had no errors.

## Step 4: rolling back halfway
<!-- bite: a309d91a-0d81-4390-9c21-fa4bc802c38c -->

After `expand` and `backfill`, run `v3` with `v2`, as if `v3` had a bug and was being rolled back.

<details><summary>What you should see</summary>

0 errors, 0 missing. Because both columns are still written and kept in step, either release can run. Rollback stays safe until `relax` and `v4`: once a release stops writing `phone`, rolling back to one that reads it would find new orders without a phone. The contract step is the point of no return; leave time before it.

</details>

**Done when** the rollback had no errors.

## Step 5: skipping the backfill
<!-- bite: 463423ac-d4b1-411a-9ddd-d98157d6a5db -->

After `expand` only, run `v2` with `v3`.

<details><summary>What you should see</summary>

No errors, and 200 reads without a phone: every order from before the change, read by `v3`, has an empty `customer_phone`. Nothing fails; customers just stop getting texts. The quietest mistakes are in the data, which is why the lab checks reads, not just errors.

</details>

On a big table, run the backfill in batches (`… WHERE id BETWEEN $1 AND $2`), not one `UPDATE`, which would lock and rewrite millions of rows in one transaction.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py ci-cd-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** you've seen the missing phones.

## Step 6: your turn
<!-- bite: 423273cc-84c5-43b3-af9b-2413319670f8 -->

On your own, without the lab: Mama Put wants to split `orders.total_kobo` into `subtotal_kobo` and `delivery_kobo`, where the total is their sum. Write the sequence of migrations and releases, saying what each release writes and reads.

<details><summary>What you should see</summary>

Expand: add `subtotal_kobo` and `delivery_kobo`, both nullable. Release A: writes all three (the total as their sum), reads `total_kobo`. Backfill: for old rows, set `subtotal_kobo = total_kobo` and `delivery_kobo = 0`, or work them out from order items if that's true to the data, which is a product question worth asking. Release B: writes all three, reads the two new ones (and adds them up where a total is needed). Make the new columns `NOT NULL` once every row has them. Release C: stops writing `total_kobo` (after making it nullable, or a generated column `GENERATED ALWAYS AS (subtotal_kobo + delivery_kobo) STORED` so old readers still work). Contract: drop `total_kobo`, weeks later.

</details>

**Done when** every pair of releases running together works.

## Check your understanding
<!-- bite: de91131c-f842-40f7-8941-0c8dd26e2d56 -->

Try each one before you open the answer.

1. <!-- q: mcq id="48bb96ff" -->
   Why does renaming a column in one migration break a rolling deploy?

   - [ ] PostgreSQL locks the table for the whole deploy
   - [x] old instances still running use the old name, and it no longer exists
   - [ ] new instances can't start
   - [ ] the migration can't run while traffic flows

   <details><summary>Answer</summary>

   For the length of the rollout, old code runs against the new schema. Every change must suit both.

   </details>

2. <!-- q: exact id="c1bec04d" answer="4" -->
   How many migrations did this lesson's expand and contract use to rename one column?

   <details><summary>Answer</summary>

   4: expand (add the column), backfill (copy old rows), relax (let the old column be empty) and contract (drop it), with a release rolled out between each.

   </details>

3. <!-- q: mcq id="ba6003e9" -->
   At which point does rolling back stop being safe?

   - [ ] after the expand migration
   - [ ] after the backfill
   - [x] once a release stops writing the old column, since older releases read it
   - [ ] never

   <details><summary>Answer</summary>

   While both columns are written, any of the releases can run. After v4, rows exist without `phone`, which v3 and earlier can't read correctly.

   </details>

4. <!-- q: mcq id="d91cd213" -->
   A team adds a `NOT NULL` column with no default in one migration, then deploys code that fills it. What happens to old instances during the rollout?

   - [ ] nothing
   - [x] their inserts fail, because they don't set the new column
   - [ ] PostgreSQL fills it with null
   - [ ] the migration fails

   <details><summary>Answer</summary>

   Add it nullable (or with a default) first, deploy code that fills it, backfill, then add `NOT NULL`.

   </details>

5. <!-- q: open id="5a3a3741" -->
   A teammate says: "Expand and contract is four deploys for a rename. Let's just take five minutes of downtime at 3 a.m. instead." Give the case for each, and when you'd accept the downtime.

   <details><summary>Answer</summary>

   Downtime: one simple migration, no dual writes, no period with two columns to keep in step; for a small internal tool or a change that truly can't be done in steps (some data type changes on huge tables), it can be the honest choice. Against it: Mama Put takes orders at 3 a.m. too, someone has to be awake, a migration that takes longer than planned stretches the window, and rolling back means more downtime. Expand and contract costs engineering time but no customer ever notices, every step can be rolled back until the contract, and it's the only way once deploys happen many times a day. Accept downtime when the business agrees to it in advance, the change can't be split, and there's a tested way back.

   </details>

## Before moving on
<!-- bite: 5bf3b8e8-ab53-4a8c-8e8d-0864c81d4776 -->

Mama Put can now be built, tested, packed and deployed without anyone noticing. The last piece is where it runs. [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|A Cloud Provider]] maps everything from sections 09 to 13 onto AWS's managed services, and counts what it costs.

## Related
<!-- bite: 53adf720-6ce8-48a8-ac2a-15094a062f91 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: writing and running migrations.
- [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]]: the same idea for events whose shape changes.
- [[devops/05-ci-cd/09-cd-and-deployment|CD and Deployment]]: the deploy pipeline and releases.
- [[devops/05-ci-cd/11-deployment-strategies-2/index|Deployment Strategies 2: Blue-Green]]: where expand and contract is what keeps the switch back working.

## About this lesson
<!-- bite: 09675567-8fc5-4ad0-b588-2afbc86055b3 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on CI/CD, backend section 13.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1, with 200 orders placed by `v1` first, and asserts: after the one-step rename, `v1` beside `v4` gives at least 300 errors; after each of expand, backfill and relax, the old and new release together give 0 errors and 0 reads without a phone, and so does `v4` alone after contract; after expand and backfill, `v3` beside `v2` gives 0 and 0; after expand without backfill, `v2` beside `v3` gives 0 errors and at least 200 reads without a phone. Step 6 is the learner's own and isn't in the lab.
