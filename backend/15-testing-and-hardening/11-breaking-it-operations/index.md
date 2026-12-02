---
id: 89b23c6a-a2d6-4335-909d-0095aff47471
---

# Breaking It: Operations, Emails, Errors, Private Data and Backups

**Some failures never show on a screen until they matter: a receipt email lost in an outage, an error page that shows the database's table names, an API that returns the password hash because it returned the whole row, a backup nobody ever restored; each can be tested like any other feature, and should be, before the day it's needed.**

## What operations testing is
<!-- bite: e5ef7b23-4c9a-4d20-be5f-00bc392296f7 -->

The Breaking It lessons so far tested what customers do. This one tests what the business relies on without looking at: the **emails** that must go out (signup, receipt, reset), the **errors** that must be recorded in full for the team and shown to customers without internals, the **private data** that must never leave in an answer, and the **backup** that must restore when the database is lost.

None of these fails loudly. A lost email is a customer who never got their receipt. A leaked stack trace is a map for an attacker. A password hash in an API response sits in browser caches and logs. A backup that doesn't restore is discovered on the worst day of the year. This lesson tests each.

## Before you start
<!-- bite: ae6c7363-d443-48ed-b182-891039348ed1 -->

You should have finished [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]], and the outbox from [[backend/12-microservices/03-the-outbox-1/index|The Outbox 1]].

After this lesson you will be able to:

1. Queue emails with the change they're about, and prove none is lost in a mail outage.
2. Record unexpected errors with an id, and answer customers with only that id.
3. Return private records through an allowlist of fields.
4. Restore a backup into a fresh database and check it against the original.

## Where we stopped
<!-- bite: 9612afbf-2fb2-44de-8405-3501b0a75a76 -->

Payments are safe against double taps and dropped connections. Today `ops.sql` holds customers (with a password hash and staff notes), orders, and an `emails` table, and `ops.ts` has an order that queues its receipt, an email sender, an error handler, a `me` endpoint, and backup and restore.

## Think of it like this
<!-- bite: ba3d7aa7-36bf-417c-912b-b17de6133a3f -->

Mama Put promises every customer a written receipt. On the day the printer breaks, the cashier writes "receipt owed" on each order, and when the printer is fixed, she prints them all.

When something goes wrong in the kitchen, the cook writes the full story in the kitchen book, with a number, and tells the customer "sorry, problem number 7f3a, we're on it", not "the gas pipe behind the third stove has a crack".

The customer card shows the customer's name and number. It doesn't show the staff's private notes, or the secret word.

And every night Mama Put copies the order book. Once a month she checks she can actually run the shop from yesterday's copy.

**Where the picture stops working.** A copy of a book either has all its pages or it doesn't, and you can see. A database backup can be missing a table, be unreadable, or restore into something subtly different, and only restoring it shows that.

## Terms used in this lesson
<!-- bite: 7959119e-420c-4d76-b6af-8a2a9bf9f394 -->

1. **Transactional email**: This is an email the business must send because of something a customer did, such as a receipt or a reset link.
2. **Error id**: This is a short id given to an unexpected error, logged with its details and shown to the customer, so support can find the details from the id.
3. **Allowlist**: This is a list of the fields allowed out, as opposed to a list of fields to remove, which misses new ones.
4. **Backup and restore**: A backup is a copy of the data; a restore puts it back into a working database. Only a restore proves a backup.
5. **`pg_dump` and `pg_restore`**: These are PostgreSQL's tools for making a logical backup and restoring it.

## Step 1: tables
<!-- bite: abfe1f1f-128c-40d4-98a4-4903e2705207 -->

Create `ops.sql`:

```sql
CREATE TABLE customers (id bigserial PRIMARY KEY, email text NOT NULL, name text NOT NULL,
                        password_hash text NOT NULL, staff_notes text);
CREATE TABLE orders (id bigserial PRIMARY KEY, customer_id bigint NOT NULL REFERENCES customers, total_kobo int NOT NULL);
-- Emails waiting to go out, written in the same transaction as what they're about (The Outbox 1).
CREATE TABLE emails (id bigserial PRIMARY KEY, to_address text NOT NULL, template text NOT NULL,
                     status text NOT NULL DEFAULT 'pending', attempts int NOT NULL DEFAULT 0);
```

**Done when** `ops.sql` exists.

## Step 2: the operations code
<!-- bite: 5a16466d-e7d6-4f20-b55b-91f17a5d564b -->

Create `ops.ts`:

```ts
import { execFileSync } from "node:child_process";
import { randomUUID } from "node:crypto";
import type pg from "pg";

// ---- Emails that must go out: queued with the change, sent by a worker that retries.

export async function placeOrder(db: pg.Pool, customerId: number, total: number) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    await c.query("INSERT INTO orders (customer_id, total_kobo) VALUES ($1, $2)", [customerId, total]);
    await c.query(`INSERT INTO emails (to_address, template)
                   SELECT email, 'order-receipt' FROM customers WHERE id = $1`, [customerId]);
    await c.query("COMMIT");
  } catch (e) { await c.query("ROLLBACK"); throw e; } finally { c.release(); }
}
// Send pending emails through `send`. A failure leaves the email pending for the next run.
export async function sendEmails(db: pg.Pool, send: (to: string, template: string) => Promise<void>) {
  const { rows } = await db.query("SELECT * FROM emails WHERE status = 'pending' ORDER BY id");
  for (const e of rows) {
    try {
      await send(e.to_address, e.template);
      await db.query("UPDATE emails SET status = 'sent', attempts = attempts + 1 WHERE id = $1", [e.id]);
    } catch {
      await db.query("UPDATE emails SET attempts = attempts + 1 WHERE id = $1", [e.id]);
    }
  }
}

// ---- Errors: logged in full with an id, answered with only the id.

export function handleError(e: unknown, log: (line: object) => void, careful: boolean) {
  const id = randomUUID().slice(0, 8);
  log({ level: "error", error_id: id, message: (e as Error).message, stack: (e as Error).stack });
  return careful
    ? { status: 500, body: { error: "something went wrong", error_id: id } }
    : { status: 500, body: { error: (e as Error).message, stack: (e as Error).stack } };
}

// ---- Private data: answer with an allowlist of fields, never the whole row.

const PUBLIC_FIELDS = ["id", "email", "name"] as const;
export async function me(db: pg.Pool, id: number, careful: boolean) {
  const { rows: [c] } = await db.query("SELECT * FROM customers WHERE id = $1", [id]);
  return careful ? Object.fromEntries(PUBLIC_FIELDS.map((k) => [k, c[k]])) : c;
}

// ---- Backups: a dump is only a backup once it has been restored somewhere and checked.

export function backup(file: string, tables?: string[]) {
  execFileSync("pg_dump", ["--format=custom", `--file=${file}`, ...(tables ?? []).flatMap((t) => ["--table", t])]);
}
export function restoreInto(database: string, file: string) {
  execFileSync("createdb", [database]);
  execFileSync("pg_restore", ["--no-owner", `--dbname=${database}`, file]);
}
```

**Done when** `ops.ts` exists.

## Step 3: receipts during a mail outage
<!-- bite: 19f2c5e3-9a00-444a-9209-a559599f4070 -->

Place 200 orders. Run the sender while the mail provider is down, then again once it's back.

<details><summary>What you should see</summary>

0 sent during the outage, 200 after, 0 still pending. Each order queued its receipt in its own transaction, so no order exists without one, and a failed send stays pending for the next run. Sending straight from the request, as many first versions do, would have lost all 200, or failed the orders. Add an alert on pending emails older than a few minutes, and on emails with many attempts, which may need a person.

</details>

**Done when** all 200 receipts went out after the outage.

## Step 4: an unexpected error
<!-- bite: bbe2eb16-3ce5-473c-966f-15e450d1b7ea -->

Cause a database error (a query on a table that doesn't exist) and pass it to the error handler, carelessly and carefully.

<details><summary>What you should see</summary>

Careless: the response body has the database's message, naming the table, and the stack trace with file paths. That tells an attacker your table names, your framework and your folder layout. Careful: `{ "error": "something went wrong", "error_id": "…" }`, and the log line with the same `error_id` holds the message and stack. A customer who reports "error 7f3a1c2e" gives support everything needed to find it in the logs from [[backend/14-production-engineering/01-observability-1/index|Observability 1]].

</details>

![An unexpected error answered two ways: carelessly with the database message and stack trace; carefully with only an error id, while the log holds the details under the same id](../../images/bt-error-id.svg)

**Done when** the careful body held only an id.

## Step 5: the whole row
<!-- bite: 5104d7dc-7b12-43b5-9154-743a126fb659 -->

Call `me` for customer 1, carelessly and carefully, and list the fields.

<details><summary>What you should see</summary>

Careless: every column, including `password_hash` and `staff_notes`. The hash can be attacked offline; the staff note ("refund abuse?") is something no customer should read about themselves. Careful: `id`, `email` and `name`, from an allowlist. A blocklist ("remove `password_hash`") fails the day someone adds a column; an allowlist leaks nothing new by default. The same rule keeps private data out of logs and out of the browser's console and storage, which the frontend subject's checks cover.

</details>

**Done when** only the three allowed fields came back.

## Step 6: restoring the backups
<!-- bite: 27c6b9d3-4c9b-45db-9a65-0310d433f802 -->

Make two dumps: one of only `orders`, as a hurried script might, and one of everything. Restore each into a fresh database, and compare the full restore's counts and order total with the original.

<details><summary>What you should see</summary>

The orders-only dump doesn't restore: its foreign key points at a `customers` table it doesn't contain. Nobody would know until they needed it. The full dump restores, and 50 customers, 200 orders and the same order total match the original. Do this on a schedule, into an isolated database (never production's), with checks like these, and time it: how long a restore takes is how long Mama Put is down after losing its database. Managed databases (RDS, from [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|A Cloud Provider]]) take backups for you; restoring and checking them is still your job.

</details>

![Two backups restored into fresh databases: the orders-only dump fails because orders refer to customers; the full dump restores with the same counts and total as the original](../../images/bt-restore.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py breaking-it-operations/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code. It needs `pg_dump`, `pg_restore` and `createdb`, which come with PostgreSQL.

**Done when** the full restore matched the original.

## Step 7: your turn
<!-- bite: 47d6f0ee-850c-436c-88c3-422f6a5e6aa9 -->

On your own, without the lab: write Mama Put's restore drill as a checklist a teammate could follow without you, including what "the restore worked" means.

<details><summary>What you should see</summary>

1. Pick the latest backup and note its time. 2. Restore it into a new, isolated database (a separate staging instance, never next to production's data, and with outgoing email and SMS switched off). 3. Time the restore. 4. Check: row counts per table against the backup's own record of them (or against production at the backup's time), the sum of order totals and payments for the last day, that the newest order is from just before the backup time, and that the app starts against it and can log a test customer in. 5. Record the restore time and how much data would have been lost (time since the backup), and compare them with what the business accepts. 6. Delete the restored copy, since it holds real customer data. 7. Do it monthly, and after any change to how backups are made.

</details>

**Done when** someone else could run your drill.

## Check your understanding
<!-- bite: f3ed3dd1-3044-411b-b3a6-ec3dae6c96a4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9ebd2359" -->
   Why is the receipt email written to an `emails` table in the order's transaction instead of sent from the request?

   - [ ] it's faster to write a row
   - [x] so an order never exists without its receipt queued, and a mail outage delays receipts instead of losing them
   - [ ] the mail provider requires it
   - [ ] to avoid spam filters

   <details><summary>Answer</summary>

   It's the outbox again: the change and the message about it are saved together, and sending is retried until it succeeds.

   </details>

2. <!-- q: mcq id="a529a155" -->
   What should a customer see when the server hits an unexpected error?

   - [ ] the error message and stack trace, to help them report it
   - [x] a plain apology and an error id, while the details are logged under that id
   - [ ] nothing: an empty page
   - [ ] `404`

   <details><summary>Answer</summary>

   Internals help attackers and confuse customers. The id connects the customer's report to the details in the logs.

   </details>

3. <!-- q: exact id="5639bc64" answer="3" -->
   With this lesson's allowlist, how many fields does `me` return for a customer row that has 5 columns?

   <details><summary>Answer</summary>

   3: `id`, `email` and `name`. `password_hash` and `staff_notes` aren't on the list.

   </details>

4. <!-- q: mcq id="dacde22d" -->
   Why use an allowlist of fields rather than removing the sensitive ones?

   - [ ] allowlists are faster
   - [x] a column added later is kept out automatically; with removal, it leaks until someone remembers to remove it too
   - [ ] JSON can't remove fields
   - [ ] the database requires it

   <details><summary>Answer</summary>

   Safe by default: new data stays private until someone decides to show it.

   </details>

5. <!-- q: open id="c54ff837" -->
   Mama Put has had nightly backups for a year and has never restored one. The team says "the backups are fine, the job reports success every night". Explain what that success does and doesn't prove, and what you'd do this week.

   <details><summary>Answer</summary>

   It proves a file was written. It doesn't prove the file contains every table (a script might dump only some, like this lab's orders-only dump), that it can be read by the PostgreSQL version you'd restore into, that it's complete (a dump cut short by a timeout can still "succeed" in some scripts), that it's stored somewhere that would survive whatever destroyed the database, or how long a restore would take. This week: restore last night's backup into an isolated database, time it, run checks (row counts, recent totals, the app starting and logging in), write the steps down as a drill, and schedule it monthly. Then fix whatever it found before you need it for real.

   </details>

## Before moving on
<!-- bite: ca0d7d07-04cb-4fbd-9821-a05e56af3fde -->

That completes the section, and the testing of everything the course has built. The last section, [[backend/16-build-real-systems/index|Build Real Systems]], puts the whole course to work: five systems designed from scratch, each one using the ideas from sections 01 to 15 together.

## Related
<!-- bite: d174c126-a783-4795-9ddc-140f057a1feb -->

- [[backend/12-microservices/03-the-outbox-1/index|The Outbox 1]]: why emails go through a table.
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: failing clearly and safely.
- [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|A Cloud Provider]]: managed backups, and what they don't do for you.

## About this lesson
<!-- bite: 7f939b5a-b874-446c-9605-03e8095e1c83 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 15.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and the PostgreSQL client tools, with 50 customers and 200 orders, and asserts: no receipts are sent while the mailer fails and all 200 after, with none pending; a careless error body contains the missing table's name and a careful one has only an error id, which matches a log line holding the name; the careless `me` has `password_hash` and `staff_notes` and the careful one exactly `id`, `email`, `name`; an orders-only dump fails to restore into a fresh database, and a full dump restores with the same customer count, order count and order total. Step 7 is the learner's own and isn't in the lab.
