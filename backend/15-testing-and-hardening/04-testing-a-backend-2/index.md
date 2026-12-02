---
id: 4db586a5-4b99-4dc3-ab83-1d8f66560b1e
---

# Testing a Backend 2: Time, Auth and Flaky Tests

**The tests most suites lack are the ones about time and about who may see what: inject the clock so expiry rules can be tested in a second, test every endpoint logged out and as the wrong customer, and treat a flaky test as a bug, because most come from shared state, real time or work nobody waited for.**

## What these tests are for
<!-- bite: 036a80f8-38cd-4fa5-85c0-7372960a43b1 -->

[[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend 1]] made the database real. Two other things in every backend are hard to test until you change how the code gets them.

**Time.** A reset link that lasts an hour can't be tested by waiting an hour, and a rule like "orders placed today" behaves differently at 00:30 than at noon. If the code reads the clock itself, tests can't choose the time, so they test whatever time it is when they run. Passing the clock in fixes it.

**Who's asking.** Every endpoint has three cases: the right customer, nobody logged in, and a logged-in customer asking for someone else's data. Most suites test the first. The third is where the most common serious API vulnerability lives. This lesson tests both, then goes through why suites become flaky.

## Before you start
<!-- bite: aba3da7b-ba14-46b9-b25c-b98fd2b314d8 -->

You should have finished [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]], and know authorisation from [[backend/07-auth/05-authorization-1/index|Authorization]].

After this lesson you will be able to:

1. Inject a clock and test expiry and "today" rules at any moment.
2. Find a time-zone bug that only shows for one hour a day.
3. Test the three cases every endpoint has, and catch broken object-level authorisation.
4. Name the usual causes of flaky tests, and what to do about each.

## Where we stopped
<!-- bite: aeb35e97-5d2c-4dfa-b52e-dea730280192 -->

`orders.ts` is tested against the real database. Today `rules.ts` holds three pieces of Mama Put: password reset links that last an hour, an "is this order from today?" check, and `GET /orders/:id`, each written so a test can supply the clock or the caller.

## Think of it like this
<!-- bite: f66eebe4-98a4-4d51-aa00-c5295e56669e -->

Mama Put's vouchers say "valid for one hour". To check the till refuses an old voucher, nobody wants to stand there for an hour. So she sets the till's clock forward by hand and tries it.

Her daily sales sheet starts at midnight. The till's clock is set to London time, an hour behind Lagos. Every night from midnight to one, orders go on yesterday's sheet. Nobody notices, because nobody checks at 00:30.

And the till shows any order if you type its number. A customer types her own order number plus one and sees a stranger's address.

**Where the picture stops working.** Moving a till's clock by hand is clumsy. In code, the clock is just a function the test passes in.

## Terms used in this lesson
<!-- bite: b99ca29f-d56c-4063-8e38-fcc96274d663 -->

1. **Injected clock**: This is the current time given to code as a function or object, so tests can choose it.
2. **Time zone**: This is the offset of local time from UTC. Lagos is UTC+1 all year.
3. **Authentication and authorisation**: Authentication is who you are (no valid login: `401`). Authorisation is what you may do (not yours: `403`, or `404` to avoid confirming it exists).
4. **Broken object-level authorisation (BOLA)**: This is an API returning an object by its id without checking the caller may see it.
5. **Flaky test**: This is a test that sometimes passes and sometimes fails with no change to the code.

## Step 1: rules that take a clock and a caller
<!-- bite: 2cfe68a1-6119-47b7-b67d-57542107a9f6 -->

Create `rules.ts`:

```ts
import { randomBytes } from "node:crypto";
import { createServer } from "node:http";

// The clock as something passed in. Production passes `() => new Date()`; a test passes a clock it controls.
export type Clock = () => Date;

// Password reset links that last one hour.
export function resetLinks(clock: Clock) {
  const issued = new Map<string, { email: string; expires: number }>();
  return {
    issue(email: string) {
      const token = randomBytes(16).toString("hex");
      issued.set(token, { email, expires: clock().getTime() + 60 * 60 * 1000 });
      return token;
    },
    redeem(token: string) {
      const t = issued.get(token);
      if (!t || clock().getTime() >= t.expires) return null;
      issued.delete(token);                    // a link works once
      return t.email;
    },
  };
}

// "Was this order placed today?" The first version compares UTC dates; Mama Put's day is Lagos's day (UTC+1).
export const isTodayUtc = (placed: Date, clock: Clock) =>
  placed.toISOString().slice(0, 10) === clock().toISOString().slice(0, 10);
const lagosDate = (d: Date) => new Intl.DateTimeFormat("en-CA", { timeZone: "Africa/Lagos" }).format(d);
export const isTodayLagos = (placed: Date, clock: Clock) => lagosDate(placed) === lagosDate(clock());

// GET /orders/:id for a customer identified by their token. The first version checks the caller is logged
// in, and forgets to check the order is theirs. The second answers 404 for someone else's order, so it
// doesn't even confirm the order exists.
const ORDERS = new Map([[512, { id: 512, customer: "ada", total: 3000, address: "12 Herbert Macaulay Way" }],
                        [513, { id: 513, customer: "bola", total: 1500, address: "4 Awolowo Road" }]]);
const TOKENS = new Map([["token-ada", "ada"], ["token-bola", "bola"]]);
export function ordersApi(checkOwner: boolean) {
  return createServer((req, res) => {
    const who = TOKENS.get((req.headers.authorization ?? "").replace("Bearer ", ""));
    const send = (status: number, body: object) => { res.statusCode = status; res.end(JSON.stringify(body)); };
    if (!who) return send(401, { error: "log in first" });
    const order = ORDERS.get(Number(req.url!.split("/").pop()));
    if (!order || (checkOwner && order.customer !== who)) return send(404, { error: "no such order" });
    send(200, order);
  });
}
```

**Done when** `rules.ts` exists.

## Step 2: an hour in a second
<!-- bite: a4553f82-e580-4e24-9818-b22be58a1343 -->

With a fake clock at 09:00, issue two reset links. Move the clock to 09:59:59 and redeem one, then to 10:00:00 and redeem the other. Then redeem a link twice.

<details><summary>What you should see</summary>

The first works; the second is refused; a link used once is refused the second time. The test runs in a millisecond and is exact to the second, so the boundary (`>=` against `>`) is tested, not guessed. The same applies to retries, subscriptions, the saga timeouts from [[backend/12-microservices/07-sagas-2/index|Sagas 2]], and anything else that's "after N minutes". Ordering is time too: `ORDER BY created_at` with two rows made in the same millisecond returns them in any order, so order by something unique.

</details>

**Done when** you've tested the hour's boundary to the second.

## Step 3: the hour each night that's wrong
<!-- bite: 09f01675-dbea-4892-b31d-3aeaae6746ea -->

Set the clock to 00:30 Lagos time on 1 December (23:30 UTC on 30 November) and ask whether an order from 00:10 and one from 21:00 the evening before are "today", in UTC and in Lagos time.

<details><summary>What you should see</summary>

Lagos: the 00:10 order is today, the 21:00 one isn't. UTC: both are "today", because in UTC it's still 30 November. Between midnight and 01:00 every night, daily totals, "one free delivery a day" rules and "today's orders" screens are wrong. No test at a normal hour finds it; one test with the clock at 00:30 does. Store times in UTC, and turn them into the business's local day at the edge, with a named time zone, never by adding an hour.

</details>

![The same moment in two time zones: 23:30 on 30 November in UTC is 00:30 on 1 December in Lagos, so a UTC date check puts the first hour of each Lagos day on the previous day](../../images/bt-timezone.svg)

**Done when** you've seen UTC count last night's order as today's.

## Step 4: the three cases
<!-- bite: 95184c48-4dcf-47b0-ada5-a45500c96ded -->

Call `GET /orders/512` as Ada (her order), with no token, and `GET /orders/513` as Ada (Bola's), first against the version that forgets to check the owner, then against the one that checks.

<details><summary>What you should see</summary>

Both versions: Ada's own order `200`, no token `401`. Forgetting the owner: Bola's order `200`, with her address in the body, to anyone logged in who guesses a number. Checking: `404`. That's broken object-level authorisation, and it's trivial to test: two customers, one asks for the other's thing, assert it fails. Write that test for every endpoint that takes an id.

</details>

**Done when** the test caught the leak and passed on the fixed version.

## Step 5: why suites go flaky
<!-- bite: df7443f3-79f3-432a-a6d1-c2d2ea1796fa -->

The usual causes, most common first:

1. **Shared state between tests**: a row, a cache entry, a module-level variable left by one test for the next. It passes alone and fails in the suite, or in one order. Isolate data as in Testing a Backend 1, and run tests in random order now and then to flush these out.
2. **Real time**: the cases in Steps 2 and 3, and `sleep(100)` "to let the job finish".
3. **Work nobody waited for**: an un-`await`ed promise or a background job, so the assertion runs before it's done, and fails only on a slow or busy CI machine. Wait for the thing itself (poll its result with a deadline), not for a guessed time.
4. **Ports and parallel runs**: two suites binding the same port. Let the system pick one, as these labs do with port 0.
5. **The internet**: any test that calls a real outside service will fail one day for reasons unrelated to your code.

A flaky test is worse than none: it teaches the team to rerun CI without reading the failure. Fix it, or delete it with an issue to replace it.

**Done when** you can name the cause of the last flaky test you met.

## Step 6: what not to test
<!-- bite: 34f4476b-2d7e-4285-8904-6d1b49f18718 -->

Don't test the framework (that your ORM saves a row), getters and setters, other people's libraries, or generated code. Coverage is a way to find untested code, not a target: once it becomes one, people write tests that run lines and assert nothing, and the number rises as the safety net weakens. Spend the effort on the cases in this lesson, which coverage can't see: the boundary second, the hour after midnight, the wrong customer.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py testing-a-backend-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** you can name one test you'd delete and one you'd add.

## Step 7: your turn
<!-- bite: 88e7e61d-70dd-44a0-bde2-eb66935261f7 -->

On your own, without the lab: Mama Put's free-delivery rule is "your first order of each calendar month delivers free". Write the list of test cases, with the clock time for each, that would convince you it's right.

<details><summary>What you should see</summary>

A first order on 1 March at 12:00 (free); a second on 15 March (not free); the first in April (free again). The boundaries: an order at 23:59:59 on 31 March and one at 00:00:00 on 1 April, in Lagos time, which are 22:59:59 and 23:00:00 UTC on 31 March (the second is free). An order at 00:30 Lagos on the 1st, which is still the previous month in UTC. February in a leap year (29 February 2028) and not. A customer with only cancelled orders this month (decide whether a cancelled order "used" the free one; that's a product question). Each test sets the clock; none waits.

</details>

**Done when** your cases include both sides of every month boundary in Lagos time.

## Check your understanding
<!-- bite: 40238e2e-ac90-4a64-a745-0d2876e65c70 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ee1e483e" -->
   Why pass the clock into the reset-link code instead of calling `new Date()` inside it?

   - [ ] it's faster
   - [x] so a test can set the time to just before and just after the expiry, without waiting
   - [ ] `new Date()` is unreliable
   - [ ] links need a time zone

   <details><summary>Answer</summary>

   Code that reads the clock itself can only be tested at whatever time the test runs.

   </details>

2. <!-- q: exact id="9af551e1" answer="1" -->
   Lagos is UTC+1 all year. For how many hours of each Lagos day does a UTC date check give the wrong "today"?

   <details><summary>Answer</summary>

   1: from 00:00 to 01:00 Lagos time, when UTC is still on the previous date.

   </details>

3. <!-- q: mcq id="3e7e3931" -->
   A logged-in customer requests `GET /orders/513`, which belongs to someone else. What should the API answer?

   - [ ] `200` with the order
   - [ ] `401`
   - [x] `403`, or `404` so it doesn't even confirm the order exists
   - [ ] `500`

   <details><summary>Answer</summary>

   They're authenticated, so not `401`; they're not allowed, so `403`, or `404` to give nothing away. Returning it is broken object-level authorisation.

   </details>

4. <!-- q: mcq id="d39caa1c" -->
   A test passes when run alone and fails when the whole suite runs. What's the most likely cause?

   - [ ] the test is too slow
   - [x] another test left state behind (rows, a cache entry, a module variable) that this one sees
   - [ ] the database is down
   - [ ] the CI machine is different

   <details><summary>Answer</summary>

   "Passes alone, fails together" is the signature of shared state. Find what the earlier test leaves behind.

   </details>

5. <!-- q: open id="c505fcee" -->
   A test does `placeOrder(...)` and then `await sleep(200)` before checking that the "order received" text was queued. It fails about once a week in CI. Explain why, and rewrite the wait properly.

   <details><summary>Answer</summary>

   The 200 ms is a guess about how long the background work takes; on a busy CI machine it sometimes takes longer, so the check runs too early. It also wastes 200 ms every run when the work takes 5. Wait for the outcome, with a deadline: poll the jobs table (or the fake SMS provider) every 10 ms until the text is there or 5 seconds pass, and fail with a clear message on the deadline. Better still, if the code can return the promise for the work it started, `await` it directly, so there's nothing to poll. The deadline should be generous, because it only costs time when the test is failing anyway.

   </details>

## Before moving on
<!-- bite: 87f252a0-868f-49fe-b449-abaac8615d7b -->

Single requests are now tested at any time and as any caller. [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] goes back to the crowd: more than normal, a sudden spike, and the point where Mama Put's menu stops coping.

## Related
<!-- bite: bb380b0b-a2be-4e04-a87a-9b98fa3cc856 -->

- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend 1]]: the real database and isolated test data.
- [[backend/07-auth/05-authorization-1/index|Authorization]]: what the third case checks.
- [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input Validation and Output Encoding]]: more ways an API trusts too much.

## About this lesson
<!-- bite: 22a62d68-8a29-48aa-8465-f96586dd741f -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on testing a backend, backend section 15. Its sections on time, auth, flakiness and what not to test come from the earlier single "Testing a Backend" lesson.
- **Checked (once run):** the lab asserts, with a fake clock: a reset link redeems at 59:59 and not at 60:00, and only once; at 23:30 UTC on 30 November, the Lagos check calls an order from 23:10 UTC today and one from 20:00 UTC not, while the UTC check calls both today; and, against `GET /orders/:id`, the owner gets `200` and no token `401` from both versions, and another customer's order gives `200` without the owner check and `404` with it. Step 7 is the learner's own and isn't in the lab.
