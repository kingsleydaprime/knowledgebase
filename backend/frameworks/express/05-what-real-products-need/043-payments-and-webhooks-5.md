---
id: 9f336c94-5f21-4db4-9133-2a8a3dae3bfe
---

# Payments and Webhooks 5: Reconciling with Paystack Every Morning

**Reconciliation is comparing your own record of money with someone else's record of the same money, line by line, and explaining every difference.**

## Before you start
<!-- bite: 8fdc31a9-1a81-4c5d-9d7d-484a7f22ff11 -->

You should have the ledger and refunds from [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]], and `scheduled_runs`, `oncePerSlot` and the planner from [[backend/frameworks/express/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]].

After this lesson you will be able to:

1. Fetch one Lagos day of successful payments from Paystack, page by page.
2. Compare them with our payments and ledger, and sort every difference into a kind with its own fix.
3. Fix what's safe to fix automatically, and tell a person about the rest, every morning.

## What reconciliation is
<!-- bite: eeec425e-f41c-4d8d-a10f-5dcbe5319763 -->

Our ledger balances. But a ledger can balance perfectly and still be wrong, if a payment happened that it never heard about. How do we find out what we don't know? **Your books can only be checked against themselves; reconciliation checks them against the outside world.** Banks, shops and payment companies all do it daily, because a difference found the next morning is a small problem, and one found at the end of the year is a big one.

This is part 5, the last of the payments lessons. Part 4 made our books balance. This part checks they're *true*.

## Where we stopped
<!-- bite: ba3492b2-5697-4597-8d48-234229a7b8d4 -->

We already have two safety nets for lost webhooks: the verify call after checkout (Payments and Webhooks 2) and the hourly check on payments still `started` (Background Jobs and Queues 2). Both start from **our** list: they only ask Paystack about payments we know we started.

Reconciliation starts from **Paystack's** list. It asks: "here is everything you say happened yesterday; does our side agree?" That catches things our own lists can't: an amount Paystack collected that differs from what we asked, a payment we marked as succeeded that Paystack never had, and fees that don't match.

## Think of it like this
<!-- bite: 18e8b41f-b6cb-4230-a8f1-4cdd4c656bda -->

At the end of the month, Mama's bank sends a statement. She puts it next to her own sales book and ticks off each line that appears in both. What's left over is what she needs to look at: a deposit she forgot to write down, a payment the bank shows for a different amount, a sale she wrote down that the bank never received.

Each kind of leftover has its own fix. A forgotten deposit, she just writes down. A wrong amount, she takes to the bank.

**Where the picture stops working.** Mama's statement and book cover the same month. Paystack's day and ours don't quite line up: Paystack records times in UTC, Mama's day is in Lagos, and a payment made at 23:59 might reach us at 00:01. Step 2 deals with that.

## Terms used in this lesson
<!-- bite: 263bbffb-7720-4f58-bebb-2a61d57a67d4 -->

1. **Reconciliation**: This is comparing two records of the same money and explaining every difference.
2. **Matched**: This is a payment both sides agree on: same reference, same amount, both succeeded.
3. **Missed webhook**: This is a payment Paystack says succeeded that we still have as `started`.
4. **Amount mismatch**: This is a payment where Paystack collected a different amount from the one we asked for.
5. **Ours only**: This is a payment we have as succeeded that Paystack has no record of. It should never happen.
6. **Report**: This is the saved result of one day's reconciliation: what matched, what was fixed, and what a person must look at.

## Step 1: Paystack's list
<!-- bite: e96e372e-d616-438e-ab89-e56ec691ad21 -->

Paystack lists transactions with `GET /transaction`, filtered by status and date, 100 at a time. `PaymentProvider` gets one more method, written as an **async generator**, which hands back one transaction at a time and fetches the next page only when it's needed.

In `paystack.ts`:

```ts
const ListResponse = z.object({
  status: z.literal(true),
  data: z.array(z.object({
    reference: z.string(),
    amount: z.number().int(),
    currency: z.string(),
    fees: z.number().int(),
    paid_at: z.string(),           // ISO time, in UTC
  })),
  meta: z.object({ page: z.number().int(), pageCount: z.number().int() }),
});

async *listSuccessful({ fromDay, toDay }) {
  for (let page = 1; ; page++) {
    const q = new URLSearchParams({ status: "success", from: fromDay, to: toDay, perPage: "100", page: String(page) });
    const body = await call(`/transaction?${q}`, ListResponse);
    for (const t of body.data) {
      yield { reference: t.reference, amountKobo: t.amount, currency: t.currency, feesKobo: t.fees, paidAt: t.paid_at };
    }
    if (page >= body.meta.pageCount) return;
  }
},
```

`call` keeps its 10-second timeout and checks every page's shape, so a change in Paystack's answer fails loudly instead of quietly reconciling against nothing.

## Step 2: which day is a payment in?
<!-- bite: a641b8f3-20a8-48b8-9498-f9ba08c20e4a -->

Paystack's `paid_at` is in UTC. Mama's day is a Lagos day, one hour ahead. A payment at 23:15 UTC on 8 December was made at 00:15 on the 9th in Lagos, so it belongs to the 9th.

We don't trust Paystack's `from` and `to` to cut the day where we would. So we fetch a day on either side and keep only what falls on our day, in Lagos time:

```ts
const LAGOS_DAY = new Intl.DateTimeFormat("en-CA", { timeZone: "Africa/Lagos" });   // gives YYYY-MM-DD

export function lagosDay(isoTime: string) {
  return LAGOS_DAY.format(new Date(isoTime));
}
```

`en-CA` is a trick worth knowing: Canada writes dates as `2026-12-09`, the same shape as our slots, so no rearranging is needed. The fetched window covers three days; the report covers one. Everything fetched, including the extra days, is still kept for lookups, which step 3 needs.

## Seeing the day window
<!-- bite: c2fd2361-fecd-409e-88aa-d453a081bea1 -->

Three payments, and which report each belongs to.

![Which day is a payment in? Paystack's paid_at is in UTC: 23:15 UTC on 8 December is 00:15 on 9 December in Lagos, so it belongs to the 9th; 23:30 UTC on 9 December is 00:30 on the 10th; fetch a day either side and keep the ones whose Lagos date is the day](../../../images/ex-day-window.svg)

## Step 3: comparing
<!-- bite: 2f693bbb-ce89-4922-bc32-82b97bce7ef4 -->

`src/payments/reconcile.ts`, the comparison as a plain function, with no database and no Paystack in it, so it's easy to test:

```ts
export type Theirs = { reference: string; amountKobo: number; currency: string; feesKobo: number; paidAt: string };
export type Ours = { reference: string; status: PaymentStatus; amountKobo: number; feesKobo: number | null };

export function compare(day: string, window: Theirs[], ours: Map<string, Ours>) {
  const theirsByRef = new Map(window.map((t) => [t.reference, t]));
  const theirDay = window.filter((t) => t.reference.startsWith("mp-") && lagosDay(t.paidAt) === day);

  const result = { matched: [] as string[], missedWebhook: [] as Theirs[], problems: [] as Problem[] };
  for (const t of theirDay) {
    const o = ours.get(t.reference);
    if (!o) result.problems.push({ kind: "theirs-unknown", reference: t.reference });
    else if (t.currency !== "NGN" || t.amountKobo !== o.amountKobo)
      result.problems.push({ kind: "amount-mismatch", reference: t.reference, asked: o.amountKobo, collected: t.amountKobo });
    else if (o.status !== "succeeded") result.missedWebhook.push(t);
    else if (o.feesKobo !== t.feesKobo)
      result.problems.push({ kind: "fee-mismatch", reference: t.reference, ours: o.feesKobo, theirs: t.feesKobo });
    else result.matched.push(t.reference);
  }
  return { ...result, theirsByRef };
}
```

`ours` holds our payments for the day's references plus every payment we settled that day. The `mp-` check skips anything on Mama's Paystack account that this app didn't start (a payment link Mama sent by hand, say).

## Step 3: the other direction
<!-- bite: cbb7b5e5-9b12-4614-a023-64f4143884f9 -->

That loop starts from Paystack's day. The last check goes the other way: every payment *we* settled that Lagos day must be somewhere in Paystack's window.

```ts
for (const o of oursSettledThatDay) {
  if (o.status === "succeeded" && !theirsByRef.has(o.reference)) {
    problems.push({ kind: "ours-only", reference: o.reference });
  }
}
```

The lookup uses the whole three-day window, not just the day. A payment Paystack timed at 23:59 on the 8th that we settled at 00:01 on the 9th is on Paystack's list for the 8th; looking only at the 9th, it would look like it was ours only.

**Ours only** is the most serious line in any report. It means we cooked and handed over food for money that never arrived: a forged webhook getting past the signature check, a bug that marks payments paid, or someone editing the database. Before raising the alarm, the job asks once more with `provider.verify(reference)`, in case Paystack's list was simply late.

## Seeing a reconciliation
<!-- bite: c7ae98c7-53cf-4d33-9bec-ec89c2381dbb -->

One day, five payments, four kinds of answer.

![Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but is still started here, a lost webhook, so it is settled now; mp-44 collected 200,000 kobo where we asked 250,000, so a person is told; mp-45 is paid here but Paystack has no record, the most serious line](../../../images/ex-reconcile.svg)

## Step 4: fixing what's safe to fix
<!-- bite: 7e50a803-fe33-4101-9b86-e760aad2c2f0 -->

Each kind of difference has its own fix, and only one of them is safe for a machine:

1. **Matched**: nothing to do.
2. **Missed webhook**: settle it now. Paystack says it succeeded, the amount is what we asked, and `settle` is safe to call any number of times. This is the third door into the same room, after the webhook and the verify call.
3. **Amount or fee mismatch**: a person looks. Something sent the wrong amount, or Paystack's fee isn't what it reported. A machine shouldn't guess which side is right.
4. **Theirs unknown**: a payment with our `mp-` prefix that we have no row for. A person looks.
5. **Ours only**: alert at once.

Then the checks on our own books, from part 4:

```ts
const unbalanced = await ledger.unbalancedMovements();          // should always be empty
const uncaptured = await ledger.succeededWithoutCapture();      // succeeded payments with no capture movement
const stuck = await refunds.sendingOlderThan("1 hour");         // refunds with no answer from Paystack
```

`succeededWithoutCapture` is one `LEFT JOIN` from `payments` to `ledger_movements` on `'capture:' || reference`, keeping rows with no movement. Each of the three adds its rows to `problems`.

## Step 5: the report
<!-- bite: a315e903-c36d-4685-ad68-3cf082792155 -->

`migrations/018_reconciliation_reports.sql`:

```sql
CREATE TABLE reconciliation_reports (
  day         date        PRIMARY KEY,         -- a Lagos day
  matched     integer     NOT NULL,
  fixed       integer     NOT NULL,            -- missed webhooks settled by this run
  problems    jsonb       NOT NULL,            -- [] on a good day
  finished_at timestamptz NOT NULL DEFAULT now()
);
```

The job, `src/jobs/processors/reconcile-payments.ts`:

```ts
export async function reconcilePayments(deps: ReconcileDeps, day: string) {
  const window = await collect(deps.provider.listSuccessful({ fromDay: addDays(day, -1), toDay: addDays(day, 1) }));
  const ours = await deps.payments.forReconciliation(day, window.map((t) => t.reference));
  const { matched, missedWebhook, problems, theirsByRef } = compare(day, window, ours);

  for (const t of missedWebhook) {
    await deps.paymentsService.settle(t.reference, { succeeded: true, ...t });
  }
  problems.push(...(await oursOnly(deps, day, ours, theirsByRef)), ...(await bookChecks(deps)));

  await deps.reports.save({ day, matched: matched.length, fixed: missedWebhook.length, problems });
  if (problems.length > 0) {
    deps.log.error({ day, problems: problems.length }, "reconciliation found problems");
    await deps.mailer.send({ to: deps.accountsEmail, subject: `Mama Put: ${problems.length} payment problems on ${day}`,
      text: problems.map(describe).join("\n") });
  }
  return { matched: matched.length, fixed: missedWebhook.length, problems: problems.length };
}
```

`collect` turns the async generator into an array. A day at Mama Put is a few hundred payments, which fits in memory easily; a business with millions a day would compare page by page instead.

`reports.save` is an `INSERT ... ON CONFLICT (day) DO UPDATE`, so running a day again replaces its report. That matters, because a person who fixes a mismatch will want to run the day again and see it clean.

## Step 5: running it every morning
<!-- bite: bb4329b3-d762-448f-9f75-a0e4698bc0db -->

Reconciliation is a daily job where each day is its own report, which is exactly the "every" policy from part 3. So it joins the same planner. In `schedules.ts`:

```ts
{ id: "plan-daily", repeat: { pattern: "30 6 * * *", tz: LAGOS }, catchUp: "every" },
```

and the planner case becomes a loop over the daily tasks, each with its own run hour:

```ts
for (const task of [{ name: "daily-summary", hour: 6 }, { name: "reconcile-payments", hour: 6 }]) {
  for (const day of await deps.runs.missingDays(task.name, task.hour, 7)) {
    await queueOnce(deps.queues.maintenance, task.name, day);   // the getJob / retry / add from part 3
  }
}
```

with `reconcile-payments` run through `oncePerSlot(runs, "reconcile-payments", day, "30 minutes", ...)`. Rename `plan-daily-summaries` to `plan-daily` in `SCHEDULES`, and `applySchedules` removes the old name from Redis by itself.

Why 06:30 and not just after midnight? A payment made at 23:58 may have its webhook retried for a while, and Paystack's own records can take a little time to settle. A few hours' gap means the report shows real problems, not ones that would have fixed themselves by breakfast.

Add one admin route, `GET /v2/admin/reconciliations/:day`, that returns the saved report, and a button (`POST`, same path) that queues the day again for after a fix.

## The TypeScript in this lesson
<!-- bite: eacf86f9-df20-4132-ae0c-3c0df9a3aca0 -->

1. **`async *listSuccessful(...)` and `yield`**: An async generator. It hands back values one at a time with `yield`, and the caller reads them with `for await (const t of ...)`. The next page is only fetched when the caller asks for more.
2. **`new Map(window.map((t) => [t.reference, t]))`**: A `Map` built from `[key, value]` pairs, for a quick lookup by reference.
3. **`[] as string[]`**: An empty array literal has no element type yet; `as string[]` gives it one, so `push` is checked.
4. **`problems.push(...(await a()), ...(await b()))`**: Spreading two arrays into one `push`.

## Your project so far
<!-- bite: b581aba9-ee77-409e-80a0-7a78222d5f07 -->

```text
mama-put-api/
├── migrations/
│   └── 018_reconciliation_reports.sql ← NEW: one report per Lagos day
└── src/
    ├── payments/
    │   ├── paystack.ts           ← listSuccessful: an async generator over pages
    │   ├── reconcile.ts          ← NEW: lagosDay, compare (plain function), oursOnly
    │   └── payments.pg-repository.ts ← forReconciliation(day, references)
    ├── ledger/ledger.ts          ← unbalancedMovements, succeededWithoutCapture
    ├── jobs/
    │   ├── schedules.ts          ← plan-daily at 06:30 Lagos (was plan-daily-summaries)
    │   └── processors/
    │       ├── maintenance.ts    ← the planner loops over daily-summary and reconcile-payments
    │       └── reconcile-payments.ts ← NEW: fetch, compare, settle missed webhooks, save, tell a person
    └── admin/                    ← GET and POST /v2/admin/reconciliations/:day
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 5f17ba89-8398-4736-a16c-f36102697393 -->

1. **Reconciling only from your own list.** You'll never find what you don't know about. Start from the provider's list too.
2. **Cutting the day in UTC.** Lagos is an hour ahead, so an hour of payments lands on the wrong day. Convert with the zone's name.
3. **Looking for "ours only" in one day of their list.** Payments near midnight sit on the other day. Look in the whole window.
4. **Letting the machine fix mismatches.** Only a missed webhook is safe to fix automatically, because `settle` checks everything. The rest need a person.
5. **A report nobody reads.** Send the problems to a person, and alert when a day has none saved at all.

## Check your understanding
<!-- bite: 04502155-9641-4ff3-a5da-6db930fe100e -->

Try each one before you open the answer.

1. <!-- q: mcq id="454d7438" -->
   Paystack lists a payment with `paid_at` `2026-12-09T23:30:00Z`. Which Lagos day's report does it belong to?

   - [x] 10 December
   - [ ] 9 December
   - [ ] Both, because it's near midnight
   - [ ] Neither, because it's in UTC

   <details><summary>Answer</summary>

   10 December. Lagos is one hour ahead of UTC, so 23:30 UTC on the 9th is 00:30 on the 10th in Lagos.

   </details>

2. <!-- q: open id="7f7374dc" -->
   For 9 December, Paystack lists mp-41 (300,000 kobo), mp-42 (150,000), mp-43 (450,000) and mp-44 (200,000). Our side has mp-41 and mp-42 succeeded with those amounts, mp-43 started for 450,000, mp-44 started for 250,000, and mp-45 succeeded for 120,000. Sort each reference into a kind.

   <details><summary>Answer</summary>

   mp-41 and mp-42: matched. mp-43: missed webhook (Paystack has it, the amount matches, ours is still started). mp-44: amount mismatch (collected 200,000, we asked 250,000). mp-45: ours only (we have it succeeded, Paystack has no record).

   </details>

3. <!-- q: mcq id="667ae9a3" -->
   Which kind does the job fix by itself?

   - [x] Missed webhook, by calling `settle`
   - [ ] Amount mismatch, by changing our amount to Paystack's
   - [ ] Ours only, by marking the payment failed
   - [ ] Fee mismatch, by posting a correction

   <details><summary>Answer</summary>

   Only the missed webhook. Paystack says it succeeded for exactly the amount we asked, and `settle` checks all of that again and is safe to call twice. Every other kind means something is wrong that a person must understand first.

   </details>

4. <!-- q: open id="35fea821" -->
   We settled mp-50 at 00:01 on 9 December (Lagos). Paystack's `paid_at` for it is 22:59 UTC on 8 December. Why would checking "ours only" against Paystack's 9 December list alone raise a false alarm, and what does the job do instead?

   <details><summary>Answer</summary>

   22:59 UTC on the 8th is 23:59 on the 8th in Lagos, so Paystack's day for it is the 8th, not the 9th. On the 9th's list alone, mp-50 looks like ours only. The job fetched a day either side, so it looks the reference up in the whole window and finds it.

   </details>

5. <!-- q: mcq id="4c8b0778" -->
   Why is the comparison written as a plain function, `compare(day, window, ours)`, with no database or Paystack inside it?

   - [x] So it can be tested with small made-up lists, quickly and exactly
   - [ ] Because async functions can't use a `Map`
   - [ ] So Paystack can call it directly
   - [ ] Because BullMQ only runs plain functions

   <details><summary>Answer</summary>

   The comparison is where the rules live. As a plain function, a test can hand it five made-up payments and check every kind comes out right, with no network and no database.

   </details>

6. <!-- q: open id="852e9367" -->
   A person fixes the cause of an amount mismatch on 9 December and runs that day again. Why doesn't the second run add a second report for the same day?

   <details><summary>Answer</summary>

   `reconciliation_reports` has `day` as its primary key, and `save` is an `INSERT ... ON CONFLICT (day) DO UPDATE`. Running a day again replaces its report, so the latest run is the one shown.

   </details>

## Practice
<!-- bite: 7f2e4a2a-7547-4783-86f0-16f36bb4f186 -->

1. Add `listSuccessful`, `reconcile.ts` and the report table.
2. Write a test for `compare` with the five payments from question 2, plus one payment at 23:30 UTC that belongs to the next day.
3. With Paystack's test keys, pay for an order with your webhook URL switched off, then run reconciliation for that day.

**Done when** the test sorts all six correctly; the payment with no webhook is settled by the reconciliation run and gets a capture movement; the saved report shows `fixed: 1` and no problems; and running the day again replaces the report instead of adding one.

## Before moving on
<!-- bite: b742fc29-31f8-4d0e-8ee2-b627d178596e -->

Every morning at 06:30, Lagos time, Mama Put compares its books with Paystack's, fixes the one kind of difference that's safe to fix, and tells a person about the rest. Together with the ledger, that's a payment system an accountant can trust.

That's the end of the payments lessons. And Redis is running now, for the queues. It's very good at one more thing. Every time someone opens the app, we ask Postgres for the menu, the same menu, hundreds of times a minute at lunch, though Mama changes it maybe twice a day. Asking the database the same question again and again, when the answer barely changes, is the job a **cache** is made for.

**Next:** [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1]]. What to cache and how stale is fine, a cache-aside helper, and caching at the right layer.

## Related
<!-- bite: 14688192-ada1-4b80-9c46-241e468ddf95 -->

- [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]]: reconciling against a provider's report, built from scratch
- [[backend/frameworks/express/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]]: the planner and `oncePerSlot` this job runs on
- [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Previous: Payments and Webhooks 4]]

## About this lesson
<!-- bite: 10dae957-67f4-4b1d-8dfe-5632cc022351 -->

**Level:** Advanced. Lesson 43, part 5 of the payments lessons, in [[backend/frameworks/express/index|Express]]. Covers reconciliation against Paystack's transaction list, paging with an async generator, Lagos days against UTC times, sorting differences into kinds with their own fixes, settling missed webhooks automatically, checks on the ledger, and a daily report run once per day by the planner. Added on 2026-12-10 as one of the missing Mama Put steps. Written against Paystack's REST API and `pg` 8; not run yet (see the subject's live-run list).
