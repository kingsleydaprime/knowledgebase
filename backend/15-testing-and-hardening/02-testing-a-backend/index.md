---
id: bc728575-0cc9-4ccf-947f-eabb9a039f4a
---

# Testing a Backend 1: The Real Database, Not a Fake

**Testing a backend means checking code that talks to other things, above all its database, and the bugs that ship live in those conversations; a fake database passes tests the real one fails, so test against a real PostgreSQL, and keep each test's rows from leaking into the next.**

## What backend testing is about
<!-- bite: e0b3ca9c-2219-4b56-8a40-951110f26493 -->

A function that adds two numbers is easy to test: give it 2 and 2, expect 4. A backend isn't like that. It talks to a database, a clock, a payment provider, a queue and other services, and the bugs that reach customers are almost always in those conversations: a query that returns a type you didn't expect, a constraint the code relied on, a transaction that doesn't do what you thought.

So the main decision in backend testing is, for each thing the code talks to, whether a test uses the real one, a fake, or nothing. This lesson makes that decision for the database, by running the same tests against a quick fake and against PostgreSQL, and then deals with the cost of a real database: tests that share it can see each other's rows.

## Before you start
<!-- bite: 9d6a45c1-d363-4a40-b4fd-26bc0201e579 -->

You should have finished [[backend/14-production-engineering/index|section 14, Production Engineering]], and know the testing pyramid from [[concepts/01-best-practices/03-testing-fundamentals/index|Testing Fundamentals]].

After this lesson you will be able to:

1. Decide what to fake and what to test for real, and why the database is always real.
2. Show a bug a fake hides and PostgreSQL catches.
3. Keep tests that share a database from seeing each other's data, two ways.
4. Say what to test at each layer: unit, integration, API.

## Where we stopped
<!-- bite: 418c6882-0d5f-4fb1-8b11-5143c9eb8500 -->

Sections 11 to 14 tested each idea in its own lab. Today we test Mama Put's own code the way its team would. `orders.ts` holds an `OrderRepo` with a PostgreSQL version and a fake, and the rule `spentAfter`, which a loyalty message uses.

## Think of it like this
<!-- bite: 5f62e570-ba11-444f-ab93-9fad569591d3 -->

A new cook practises jollof on a toy stove that's always the same heat. Every practice pot comes out perfect. On her first day at the real stove, which runs hot on the left, she burns the rice. The toy stove agreed with her about everything she already knew, and nothing she didn't.

Practising on the real stove is slower, and cooks share it. If one cook leaves her pot on it, the next cook's test is ruined. So each cook clears the stove before she starts, or cooks in her own pot and takes it away after.

**Where the picture stops working.** A real database for tests costs seconds, not a day's wages. The slowness that made fakes tempting is mostly gone.

## What to fake and what to keep real
<!-- bite: 5553ba3d-65a7-4c70-96eb-8324a870b9a6 -->

The rule worth remembering is: **use a real database; fake what you don't own.**

1. **Your database**: real, in a container or a throwaway cluster like the labs' `with-postgres.sh`. Its bugs are in types, constraints, transactions and SQL, which a fake doesn't have.
2. **Your cache and queue**: real too, for the same reason, as the section 09 and 10 labs did.
3. **Other companies' APIs** (payments, SMS): fake at the HTTP boundary. You don't control them, and your tests shouldn't fail because their sandbox is slow.
4. **Time and randomness**: injected, so a test can choose them. [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]] does this.
5. **Email, SMS and push**: faked, and the test checks what would have been sent.

## Terms used in this lesson
<!-- bite: 4edb0855-8712-4d1d-8df4-41e8232abb40 -->

1. **Fake**: This is a simple stand-in for a real dependency, such as a repository that keeps rows in an array.
2. **Integration test**: This is a test of your code with its real collaborators, such as a repository against a real database.
3. **Test isolation**: This is each test seeing only its own data, whatever ran before it.
4. **Factory**: This is a function that makes a valid row with sensible defaults, so each test sets only the fields it cares about.
5. **Testcontainers**: This is a library that starts throwaway containers, such as PostgreSQL, from inside a test suite.

## Step 1: the code and its two repositories
<!-- bite: 4ae4d5ac-4864-48bc-abe6-16173601f19f -->

Create `orders.ts`:

```ts
import type pg from "pg";

// What the order code needs from storage, so a test can hand it the real database or a fake.
export interface OrderRepo {
  addOrder(phone: string, totalKobo: number): Promise<void>;
  addCustomer(email: string): Promise<void>;
  spentBy(phone: string): Promise<number>;
}

// The real one. Two things PostgreSQL does that a fake easily doesn't: sum() of an integer column is a bigint,
// which the pg driver returns as a string (a bigint can be bigger than a JavaScript number can hold exactly),
// and a unique index on lower(email) refuses Ada@x.ng when ada@x.ng exists.
export const schema = `
  CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);
  CREATE TABLE customers (id bigserial PRIMARY KEY, email text NOT NULL);
  CREATE UNIQUE INDEX customers_email ON customers (lower(email));`;
export function pgRepo(db: pg.Pool | pg.PoolClient): OrderRepo {
  return {
    async addOrder(phone, total) { await db.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2)", [phone, total]); },
    async addCustomer(email) { await db.query("INSERT INTO customers (email) VALUES ($1)", [email]); },
    async spentBy(phone) {
      const { rows } = await db.query("SELECT coalesce(sum(total_kobo), 0) AS spent FROM orders WHERE phone = $1", [phone]);
      return rows[0].spent;       // the bug: this is the string "5000", typed as a number
    },
  };
}

// A fake, the kind written in five minutes to make tests fast. It agrees with the real one on everything
// its author thought of.
export function fakeRepo(): OrderRepo {
  const orders: { phone: string; total: number }[] = [];
  const emails = new Set<string>();
  return {
    async addOrder(phone, total) { orders.push({ phone, total }); },
    async addCustomer(email) { if (emails.has(email)) throw new Error("duplicate email"); emails.add(email); },
    async spentBy(phone) { return orders.filter((o) => o.phone === phone).reduce((t, o) => t + o.total, 0); },
  };
}

// The rule under test, for a loyalty message: what a customer will have spent after their next order.
// This is the line where a string turns "5000" + 1500 into "50001500".
export async function spentAfter(repo: OrderRepo, phone: string, nextOrderKobo: number) {
  return (await repo.spentBy(phone)) + nextOrderKobo;
}
```

**Done when** `orders.ts` exists.

## Step 2: the same test, fake and real
<!-- bite: fc7c5c67-cbf3-4baf-bd03-4088ef3885b8 -->

Add a ₦50 order for a customer, then ask `spentAfter` what they'll have spent after a ₦15 order, once with the fake and once with PostgreSQL.

<details><summary>What you should see</summary>

The fake: 6,500 kobo, correct. PostgreSQL: the string `"50001500"`. `sum()` of an `int` column is a `bigint`, and the `pg` driver returns `bigint` as a string, because a `bigint` can be larger than a JavaScript number holds exactly. TypeScript didn't object, because `rows[0]` is typed as anything. With only the fake, every test passes and customers get "you've spent ₦500,015" in a text.

</details>

![The same test against a fake and against PostgreSQL: the fake returns the number 6,500; PostgreSQL's sum returns a string, and adding to it concatenates](../../images/bt-fake-vs-real.svg)

The fix is in the repository: `return Number(rows[0].spent)`, or `sum(total_kobo)::int`, or setting the driver's type parser. The point is that only a test against the real database could find it.

**Done when** you've seen the string.

## Step 3: what else the fake doesn't know
<!-- bite: e6670adc-f765-4e03-b40a-05718899efa6 -->

Add `ada@mamaput.example` as a customer, then `Ada@MamaPut.example`, to each.

<details><summary>What you should see</summary>

The fake accepts the second; PostgreSQL refuses it, because of the unique index on `lower(email)`. Here the real database is stricter, so code tested only against the fake could rely on a check that the fake never makes it handle: the "email already taken" error path is never run.

</details>

**Done when** the fake accepted the duplicate and PostgreSQL refused it.

## Step 4: what to test at each layer
<!-- bite: a2d30c8b-2870-4cb4-b7d7-e6921042a315 -->

1. **Unit tests**: pure rules with no input or output, such as pricing, state changes and permission checks. Fast; no database needed, because there's nothing to talk to.
2. **Integration tests**: a repository against the real database, a service with its real collaborators. These catch the most real bugs per test in a typical backend.
3. **API tests**: send a real HTTP request and check the status, the body and the database afterwards. Cover each endpoint's main path and its auth failures, and keep the number modest; they're the slowest.

Test through the public entry point where you can. A test that calls the HTTP route survives a refactor of the layers behind it; one that calls a private function breaks on every rename.

**Done when** you can say which layer each test in this lab belongs to.

## Step 5: tests that see each other's data
<!-- bite: a0b5e2e5-e6f7-4e82-802b-43cfe173351f -->

Run 200 tiny tests against the shared database, each adding an order for one of 10 phones and expecting it to be that phone's only order: first with nothing to isolate them, then truncating the table before each, then running each inside a transaction that's rolled back.

<details><summary>What you should see</summary>

No isolation: 190 fail. Only the first test for each phone passes; every later one sees the orders earlier tests left behind. In a real suite this shows up as tests that pass alone and fail together, or fail only in some orders. Truncating: 0 fail. Rolling back: 0 fail, and faster than truncating, because nothing is ever committed. Rollback breaks when the code under test commits on its own, as `placeOrder` in CQRS 2 does; then truncate.

</details>

![200 tests sharing a database: with nothing isolating them 190 fail; truncating before each or rolling back each test's transaction fails none, and rollback is faster](../../images/bt-isolation.svg)

Build each test's rows with a **factory**, `makeOrder({ phone })` with everything else defaulted, not a shared fixtures file. Forty tests depending on "customer 3 has exactly two orders" make a file nobody dares change.

**Done when** both kinds of isolation passed all 200.

## Step 6: the real database, anywhere
<!-- bite: 13aa1f1c-7f0f-44f4-8147-58ad7c1b6d2f -->

The labs start PostgreSQL with a shell script. In a project, **Testcontainers** does the same from inside the test suite, on any machine with Docker or podman:

```ts
import { PostgreSqlContainer } from "@testcontainers/postgresql";

const container = await new PostgreSqlContainer("postgres:18-alpine").start();   // once per suite, not per test
const db = new pg.Pool({ connectionString: container.getConnectionUri() });
await runMigrations(db);       // the real migrations, so they're tested too
```

Run the real migrations against it, not a schema written for tests, so a broken migration fails a test instead of a deploy. Start one container for the whole suite; one per test turns 20 seconds into 10 minutes.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py testing-a-backend/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** you can say where your project's tests would get their database.

## Step 7: your turn
<!-- bite: e75238ce-99fd-4764-84b8-b06d4228d3ef -->

On your own, without the lab: fix `pgRepo.spentBy` so the first test gets a number, then write one more test that would have caught it without comparing to the fake.

<details><summary>What you should see</summary>

`return Number(rows[0].spent);`, or cast in SQL: `SELECT coalesce(sum(total_kobo), 0)::int AS spent`, if totals can't pass about ₦21 million (the `int` limit, 2,147,483,647 kobo). The test: `assert.equal(typeof await repo.spentBy(phone), "number")`, or `assert.strictEqual(await spentAfter(repo, phone, 1500), 6500)`, which fails on `"50001500"` because `strictEqual` doesn't convert types. Use strict assertions (`node:assert/strict`, as these labs do); a loose `==` would have compared `"6500"` and `6500` as equal and hidden a different bug.

</details>

**Done when** the real repository returns a number and a test proves it.

## Check your understanding
<!-- bite: 96890c28-08f0-4bb7-96ec-7198ddb0a77d -->

Try each one before you open the answer.

1. <!-- q: mcq id="18a342d0" -->
   Why does `sum()` of an integer column come back from the `pg` driver as a string?

   - [ ] PostgreSQL stores numbers as text
   - [x] the sum is a `bigint`, which can be larger than a JavaScript number holds exactly, so the driver returns it as text by default
   - [ ] it's a bug in `pg`
   - [ ] the column was text

   <details><summary>Answer</summary>

   It's a deliberate default to avoid silently losing digits. Convert it yourself when you know the values fit.

   </details>

2. <!-- q: exact id="64de37ee" answer="190" -->
   200 tests run against a shared database with no cleanup. Each adds an order for one of 10 phones and expects it to be that phone's only order. How many fail?

   <details><summary>Answer</summary>

   The first test for each phone passes, 10 in all. The other 190 see earlier tests' orders.

   </details>

3. <!-- q: mcq id="773733cb" -->
   Which should a backend's tests use the real thing for?

   - [x] the database
   - [ ] the card provider's API
   - [ ] the SMS gateway
   - [ ] the system clock

   <details><summary>Answer</summary>

   The database is yours and its behaviour is where your bugs are. The others are outside your control or need controlling, so they're faked or injected.

   </details>

4. <!-- q: mcq id="9a6ddaf8" -->
   When does rolling back a transaction after each test not isolate it?

   - [ ] when the test is slow
   - [x] when the code under test commits its own transaction, so its writes survive the rollback
   - [ ] when tests run in parallel
   - [ ] never

   <details><summary>Answer</summary>

   A rollback only undoes what's inside the test's transaction. Code that opens and commits its own escapes it; truncate instead.

   </details>

5. <!-- q: open id="95dcfc7c" -->
   A teammate argues: "Our tests with an in-memory fake run in 2 seconds; with PostgreSQL they take 40. Let's keep the fake." Make the case for the real database, and suggest how to keep the suite fast.

   <details><summary>Answer</summary>

   Fast tests that pass while production breaks are worse than slow ones, because they're trusted; this lesson's fake passed a test that would have sent customers a wrong total, and never exercised the duplicate-email path. Keep the real database for anything that touches storage, and get the speed back: start one PostgreSQL for the whole suite, not per test; isolate with transactions rolled back, which are fast; run migrations once; run test files in parallel against separate databases or schemas; keep pure rules in unit tests that need no database at all. Most suites end up within a few seconds of the fake, and the 40 seconds usually came from starting the database too often.

   </details>

## Before moving on
<!-- bite: 517af031-2abb-44e7-afa7-728197f5396c -->

The database is real now. Time isn't: a reset link that expires in an hour can't be tested by waiting an hour, and some tests pass at 14:00 and fail at 23:59. [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]] injects the clock, tests the 401 and 403 cases most suites skip, and goes through why suites go flaky. First, [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]] tests the same server under many users at once.

## Related
<!-- bite: 8c6f31e6-9cac-4685-8da5-a70eff1e3d18 -->

- [[concepts/01-best-practices/03-testing-fundamentals/index|Testing Fundamentals]]: the pyramid and test-driven development.
- [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]]: time, auth and flaky tests.
- [[backend/13-cloud-and-infrastructure/06-ci-cd-1/index|CI/CD 1]]: running these tests on every change.

## Seen in the wild
<!-- bite: 6e21b52e-d354-4d7c-9d97-f37497ce19a7 -->

- Gees Arise: Playwright, a real end-to-end suite driving a sign-up flow in a browser, walked through line by line.
- strictenv: testing and packaging a library, where the public surface is the contract.

## About this lesson
<!-- bite: 272d10c6-a798-45d4-9f13-f86bc72fbda7 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on testing a backend, backend section 15. Rewritten 2026-11-30 from the earlier single "Testing a Backend" lesson; its sections on time, auth, flakiness and what not to test moved to part 2.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and asserts: after a 5,000-kobo order, `spentAfter(…, 1500)` gives 6,500 with the fake and the string `"50001500"` with PostgreSQL; the fake accepts `Ada@MamaPut.example` after `ada@mamaput.example` and PostgreSQL refuses it; of 200 tests sharing 10 phones, 190 fail with no isolation, none with truncation or rollback, and rollback is faster. Step 7 is the learner's own and isn't in the lab.
