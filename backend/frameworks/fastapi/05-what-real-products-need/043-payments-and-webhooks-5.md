---
id: 25ce398d-3d72-463c-839a-69d93491b01f
---

# Payments and Webhooks 5: Reconciling with Paystack Every Morning

**Reconciliation is comparing your own record of money with someone else's record of the same money, line by line, and explaining every difference.**

## Before you start
<!-- bite: ca267a25-fac6-4e6c-9f69-01677c89cbb0 -->

You should have the ledger and refunds from [[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]], and `scheduled_runs`, `once_per_slot` and the planner from [[backend/frameworks/fastapi/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]].

After this lesson you will be able to:

1. Fetch one Lagos day of successful payments from Paystack, page by page.
2. Compare them with our payments and ledger, and sort every difference into a kind with its own fix.
3. Fix what's safe to fix automatically, and tell a person about the rest, every morning.

## What reconciliation is
<!-- bite: f168e9c6-0727-4225-af9e-aa5e4aa55865 -->

Our ledger balances. But a ledger can balance perfectly and still be wrong, if a payment happened that it never heard about. How do we find out what we don't know? **Your books can only be checked against themselves; reconciliation checks them against the outside world.** Banks, shops and payment companies all do it daily, because a difference found the next morning is a small problem, and one found at the end of the year is a big one.

This is part 5, the last of the payments lessons. Part 4 made our books balance. This part checks they're *true*.

## Where we stopped
<!-- bite: 0d91eca9-f8d5-4326-9c75-8e6eea804460 -->

We already have two safety nets for lost webhooks: the verify call after checkout (Payments and Webhooks 2) and the hourly check on payments still `started` (Background Jobs and Queues 2). Both start from **our** list: they only ask Paystack about payments we know we started.

Reconciliation starts from **Paystack's** list. It asks: "here is everything you say happened yesterday; does our side agree?" That catches things our own lists can't: an amount Paystack collected that differs from what we asked, a payment we marked as succeeded that Paystack never had, and fees that don't match.

## Think of it like this
<!-- bite: 3513abdf-4bac-4149-aebc-cf387a48622f -->

At the end of the month, Mama's bank sends a statement. She puts it next to her own sales book and ticks off each line that appears in both. What's left over is what she needs to look at: a deposit she forgot to write down, a payment the bank shows for a different amount, a sale she wrote down that the bank never received.

Each kind of leftover has its own fix. A forgotten deposit, she just writes down. A wrong amount, she takes to the bank.

**Where the picture stops working.** Mama's statement and book cover the same month. Paystack's day and ours don't quite line up: Paystack records times in UTC, Mama's day is in Lagos, and a payment made at 23:59 might reach us at 00:01. Step 2 deals with that.

## Terms used in this lesson
<!-- bite: 4c2a9462-b850-495a-9aa8-0bb4943caf16 -->

1. **Reconciliation**: This is comparing two records of the same money and explaining every difference.
2. **Matched**: This is a payment both sides agree on: same reference, same amount, both succeeded.
3. **Missed webhook**: This is a payment Paystack says succeeded that we still have as `started`.
4. **Amount mismatch**: This is a payment where Paystack collected a different amount from the one we asked for.
5. **Ours only**: This is a payment we have as succeeded that Paystack has no record of. It should never happen.
6. **Report**: This is the saved result of one day's reconciliation: what matched, what was fixed, and what a person must look at.

## Step 1: Paystack's list
<!-- bite: f62acaf9-4fe4-4abf-83ae-f33ace3ea27b -->

Paystack lists transactions with `GET /transaction`, filtered by status and date, 100 at a time. `PaymentProvider` gets one more method, written as an **async generator**, which hands back one transaction at a time and fetches the next page only when it's needed.

In `app/payments/paystack.py`:

```python
from collections.abc import AsyncIterator
from datetime import datetime

from pydantic import Field


class _ListedTransaction(BaseModel):
    reference: str
    amount: int
    currency: str
    fees: int
    paid_at: datetime               # aware datetime, in UTC


class _ListMeta(BaseModel):
    page: int
    page_count: int = Field(alias="pageCount")


class _ListResponse(BaseModel):
    status: bool
    data: list[_ListedTransaction]
    meta: _ListMeta


class TheirPayment(BaseModel):
    reference: str
    amount_kobo: int
    currency: str
    fees_kobo: int
    paid_at: datetime
```

```python
# Add this method to PaystackClient (from Payments and Webhooks 1):
    async def list_successful(self, *, from_day: str, to_day: str) -> AsyncIterator[TheirPayment]:
        page = 1
        while True:
            body = await self._call(
                "GET", "/transaction", _ListResponse,
                params={"status": "success", "from": from_day, "to": to_day, "perPage": 100, "page": page},
            )
            for t in body.data:
                yield TheirPayment(
                    reference=t.reference, amount_kobo=t.amount, currency=t.currency,
                    fees_kobo=t.fees, paid_at=t.paid_at,
                )
            if page >= body.meta.page_count:
                return
            page += 1
```

`_call` keeps its 10-second timeout and checks every page's shape, so a change in Paystack's answer fails loudly instead of quietly reconciling against nothing.

## Step 2: which day is a payment in?
<!-- bite: 3dc09643-df14-4774-bbe0-92ebea260306 -->

Paystack's `paid_at` is in UTC. Mama's day is a Lagos day, one hour ahead. A payment at 23:15 UTC on 8 December was made at 00:15 on the 9th in Lagos (23:15 + 1 hour), so it belongs to the 9th.

We don't trust Paystack's `from` and `to` to cut the day where we would. So we fetch a day on either side and keep only what falls on our day, in Lagos time:

```python
LAGOS = ZoneInfo("Africa/Lagos")     # the same named zone Background Jobs 3 used


def lagos_day(moment: datetime) -> str:
    return moment.astimezone(LAGOS).date().isoformat()   # 'YYYY-MM-DD'
```

The fetched window covers three days; the report covers one. Everything fetched, including the extra days, is still kept for lookups, which Step 3 needs.

## Seeing the day window
<!-- bite: b3fba527-50cf-4c66-9b73-5859336cf7b4 -->

Three payments, and which report each belongs to.

![Which day is a payment in? Paystack's paid_at is in UTC: 23:15 UTC on 8 December is 00:15 on 9 December in Lagos, so it belongs to the 9th; 12:00 UTC on 9 December is still 9 December in Lagos; 23:30 UTC on 9 December is 00:30 on the 10th; fetch a day either side and keep the ones whose Lagos date is the day, always converting from the aware datetime and never trusting a fixed +1 offset by hand](../../../images/fa-lagos-window.svg)

## Step 3: comparing
<!-- bite: f00215af-3013-4e49-ad25-5241b42cb688 -->

`app/payments/reconcile.py`, the comparison as a plain function, with no database and no Paystack in it, so it's easy to test:

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class OursPayment:
    reference: str
    status: str
    amount_kobo: int
    fees_kobo: int | None


def compare(day: str, window: list[TheirPayment], ours: dict[str, OursPayment]) -> dict:
    theirs_by_ref = {t.reference: t for t in window}
    their_day = [t for t in window if t.reference.startswith("mp-") and lagos_day(t.paid_at) == day]

    matched: list[str] = []
    missed_webhook: list[TheirPayment] = []
    problems: list[dict] = []
    for t in their_day:
        o = ours.get(t.reference)
        if o is None:
            problems.append({"kind": "theirs-unknown", "reference": t.reference})
        elif t.currency != "NGN" or t.amount_kobo != o.amount_kobo:
            problems.append({"kind": "amount-mismatch", "reference": t.reference,
                             "asked": o.amount_kobo, "collected": t.amount_kobo})
        elif o.status != "succeeded":
            missed_webhook.append(t)
        elif o.fees_kobo != t.fees_kobo:
            problems.append({"kind": "fee-mismatch", "reference": t.reference,
                             "ours": o.fees_kobo, "theirs": t.fees_kobo})
        else:
            matched.append(t.reference)
    return {"matched": matched, "missed_webhook": missed_webhook,
            "problems": problems, "theirs_by_ref": theirs_by_ref}
```

`ours` holds our payments for the day's references plus every payment we settled that day. The `mp-` check skips anything on Mama's Paystack account that this app didn't start (a payment link Mama sent by hand, say).

## Step 3 (continued): the other direction
<!-- bite: 5fbb07e6-0ded-4fab-8287-0d1ac0ee0559 -->

That loop starts from Paystack's day. The last check goes the other way: every payment *we* settled that Lagos day must be somewhere in Paystack's window.

```python
async def ours_only(deps, day: str, settled_that_day: list[OursPayment], theirs_by_ref: dict) -> list[dict]:
    problems = []
    for o in settled_that_day:
        if o.status == "succeeded" and o.reference not in theirs_by_ref:
            # Ask once more before raising the alarm: the list may simply be late.
            seen = await deps.provider.verify(o.reference)
            if seen.succeeded and seen.amount_kobo == o.amount_kobo and seen.currency == "NGN":
                continue                    # Paystack has it; the day's list was late
            problems.append({"kind": "ours-only", "reference": o.reference})
    return problems
```

The lookup uses the whole three-day window, not just the day. A payment Paystack timed at 23:59 on the 8th that we settled at 00:01 on the 9th is on Paystack's list for the 8th; looking only at the 9th, it would look like it was ours only.

**Ours only** is the most serious line in any report. It means we cooked and handed over food for money that never arrived: a forged webhook getting past the signature check, a bug that marks payments paid, or someone editing the database.

## Seeing a reconciliation
<!-- bite: 3ab385da-d01f-47ae-9a98-c1777073bf1b -->

One day, five payments, four kinds of answer.

![Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but is still started here, a lost webhook, so it is settled now; mp-44 collected 200,000 kobo where we asked 250,000, so a person is told; mp-45 is paid here but Paystack has no record, the most serious line](../../../images/fa-reconcile-kinds.svg)

## Step 4: fixing what's safe to fix
<!-- bite: 3d131cfe-952b-4a06-b8fa-1f9da7bb598c -->

Each kind of difference has its own fix, and only one of them is safe for a machine:

1. **Matched**: nothing to do.
2. **Missed webhook**: settle it now. Paystack says it succeeded, the amount is what we asked, and `settle` is safe to call any number of times. This is the third door into the same room, after the webhook and the verify call.
3. **Amount or fee mismatch**: a person looks. Something sent the wrong amount, or Paystack's fee isn't what it reported. A machine shouldn't guess which side is right.
4. **Theirs unknown**: a payment with our `mp-` prefix that we have no row for. A person looks.
5. **Ours only**: alert at once.

Then the checks on our own books, from Payments and Webhooks 4:

```python
problems += await ledger.unbalanced_movements()          # should always be empty
problems += await ledger.succeeded_without_capture()     # succeeded payments with no capture movement
problems += await refunds.sending_older_than("1 hour")   # refunds with no answer from Paystack
```

`succeeded_without_capture` is one `LEFT JOIN` from `payments` to `ledger_movements` on `'capture:' || reference`, keeping rows with no movement. Each of the three adds tagged problems of its own kind: `unbalanced-movement`, `uncaptured-payment`, and `refund-stuck-sending`.

## Step 5: the report
<!-- bite: 100ad12e-138d-436f-b562-c6ab30337afc -->

`migrations/016_reconciliation_reports.sql` (the next number after `015_ledger_and_refunds.sql`):

```sql
CREATE TABLE reconciliation_reports (
  day         date        PRIMARY KEY,         -- a Lagos day
  matched     integer     NOT NULL,
  fixed       integer     NOT NULL,            -- missed webhooks settled by this run
  problems    jsonb       NOT NULL DEFAULT '[]'::jsonb,   -- [] on a good day
  finished_at timestamptz NOT NULL DEFAULT now()
);
```

The job, in `app/jobs/processors.py`, runs through Background Jobs 3's slot wrapper so a day is reconciled once per slot however often the job is delivered:

```python
async def reconcile_payments(deps, payload: dict) -> dict:
    async def work():
        day = payload["day"]
        first = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
        last = (date.fromisoformat(day) + timedelta(days=1)).isoformat()
        window = [t async for t in deps.provider.list_successful(from_day=first, to_day=last)]
        refs = [t.reference for t in window]
        ours, settled = await deps.payments.for_reconciliation(day, refs)
        result = compare(day, window, ours)

        for t in result["missed_webhook"]:
            await deps.payments_service.settle(
                t.reference,
                SeenPayment(succeeded=True, amount_kobo=t.amount_kobo,
                            currency=t.currency, fees_kobo=t.fees_kobo),
            )
        problems = result["problems"]
        problems += await ours_only(deps, day, settled, result["theirs_by_ref"])
        problems += await book_checks(deps)      # the three queries from Step 4

        await deps.reports.save(day, len(result["matched"]), len(result["missed_webhook"]), problems)
        if problems:
            print(f"reconciliation {day} found {len(problems)} problems")
            await deps.mailer.send(
                to=deps.accounts_email,
                subject=f"Mama Put: {len(problems)} payment problems on {day}",
                text="\n".join(describe(p) for p in problems),
            )
        return {"matched": len(result["matched"]), "fixed": len(result["missed_webhook"]),
                "problems": len(problems)}

    return await once_per_slot(deps.runs, "reconcile-payments", payload["day"], work)
```

Collecting with `[t async for t in ...]` turns the generator into a list. A day at Mama Put is a few hundred payments, which fits in memory easily; a business with millions a day would compare page by page instead.

`reports.save` is an `INSERT ... ON CONFLICT (day) DO UPDATE`, so running a day again replaces its report. That matters, because a person who fixes a mismatch will want to run the day again and see it clean.

## Step 5 (continued): running it every morning
<!-- bite: 4e37fccf-6106-4aee-8935-2efaa624d0f9 -->

Reconciliation is a daily job where each day is its own report, which is exactly the "every" policy from Background Jobs 3. So it joins the same planner. In `app/jobs/schedules.py`:

```python
SCHEDULES = [
    Schedule(task="daily-summary", hour=6, minute=0, catch_up="every"),
    Schedule(task="reconcile-payments", hour=6, minute=30, catch_up="every"),
]
```

Why 06:30 and not just after midnight? A payment made at 23:58 may have its webhook retried for a while, and Paystack's own records can take a little time to settle. A few hours' gap means the report shows real problems, not ones that would have fixed themselves by breakfast. (The slot claim keeps the 06:30 run once-per-day even when it has to catch up a missed day at startup.)

Add two admin routes behind the staff gate from Authorization 2 (`require_permission("order:list-all")` as used in Background Jobs 2, until a dedicated action earns its row in `RULES`): `GET /admin/reconciliations/{day}` returns the saved report, and `POST` on the same path enqueues the day again for after a fix:

```python
@admin_router.get("/reconciliations/{day}", response_model=Envelope[ReportOut])
async def get_report(day: date, staff: AuthUser = Depends(require_permission("order:list-all"))):
    report = await reports.find(day)
    if report is None:
        raise not_found("Reconciliation report", day.isoformat())
    return {"data": report}


@admin_router.post("/reconciliations/{day}", status_code=202)
async def rerun_report(day: date, staff: AuthUser = Depends(require_permission("order:list-all"))):
    await jobs_store.enqueue("reconcile-payments", {"day": day.isoformat()},
                             dedupe_key=f"reconcile-payments-{day.isoformat()}")
    return {"data": {"day": day.isoformat(), "queued": True}}
```

These two routes add two operations per mount: regenerate `openapi.json` and update the contract pin, 79 → **85**.

## The Python in this lesson
<!-- bite: 762c4196-f36d-4f45-9a2f-13c4a8c1f99a -->

1. **`async def ... AsyncIterator[...]` with `yield`**: An async generator. It hands back values one at a time with `yield`, and the caller reads them with `[t async for t in ...]`. The next page is fetched only when the caller asks for more.
2. **`moment.astimezone(LAGOS).date().isoformat()`**: Converting an aware datetime into the named zone and reading its calendar date. `zoneinfo` does the offset arithmetic per date, so no hand-rolled "+1 hour" can go stale.
3. **`{t.reference: t for t in window}`**: A dict keyed by reference, for lookups in both directions — the same shape `compare` needs on our side, passed in as `ours`.
4. **`INSERT ... ON CONFLICT (day) DO UPDATE`**: Re-running a day replaces its report in one statement, so the latest run is the one shown and there is never a second row for a day.
5. **`[t async for t in generator]`**: Collecting an async generator into a list in one comprehension, the async spelling of "gather the pages, then compare".

## Your project so far
<!-- bite: 4ec5a4ef-9c2d-402c-b3ba-9db52dae5e4e -->

```text
mama-put/
├── migrations/
│   └── 016_reconciliation_reports.sql   ← NEW: one report per Lagos day
├── openapi.json                         ← regenerated: 85 operations (admin reconciliation routes x3 mounts)
└── app/
    ├── payments/
    │   ├── paystack.py                  ← list_successful: an async generator over pages
    │   ├── reconcile.py                 ← NEW: lagos_day, compare (plain function), ours_only
    │   └── pg_repository.py             ← for_reconciliation(day, references)
    ├── ledger/
    │   └── ledger.py                    ← unbalanced_movements, succeeded_without_capture
    ├── jobs/
    │   ├── schedules.py                 ← reconcile-payments at 06:30 Lagos joins daily-summary at 06:00
    │   └── processors.py                ← reconcile_payments through once_per_slot
    └── admin routes                     ← GET and POST /admin/reconciliations/{day} (staff-gated)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 8dfe5810-88b6-4a98-bbfd-115093dc2ffb -->

1. **Reconciling only from your own list.** You'll never find what you don't know about. Start from the provider's list too.
2. **Cutting the day in UTC.** Lagos is an hour ahead, so an hour of payments lands on the wrong day. Convert with the zone's name.
3. **Looking for "ours only" in one day of their list.** Payments near midnight sit on the other day. Look in the whole window.
4. **Letting the machine fix mismatches.** Only a missed webhook is safe to fix automatically, because `settle` checks everything. The rest need a person.
5. **A report nobody reads.** Send the problems to a person, and alert when a day has none saved at all.

## Check your understanding
<!-- bite: 6ce2142d-91f8-4937-bf53-5f44b8700d30 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0a661fe9" -->
   Paystack lists a payment with `paid_at` `2026-12-09T23:30:00Z`. Which Lagos day's report does it belong to?

   - [x] 10 December
   - [ ] 9 December
   - [ ] Both, because it's near midnight
   - [ ] Neither, because it's in UTC

   <details><summary>Answer</summary>

   10 December. Lagos is one hour ahead of UTC, so 23:30 UTC on the 9th is 00:30 on the 10th in Lagos (23:30 + 1 hour).

   </details>

2. <!-- q: open id="c27b14d8" -->
   For 9 December, Paystack lists mp-41 (300,000 kobo), mp-42 (150,000), mp-43 (450,000) and mp-44 (200,000). Our side has mp-41 and mp-42 succeeded with those amounts, mp-43 started for 450,000, mp-44 started for 250,000, and mp-45 succeeded for 120,000. Sort each reference into a kind.

   <details><summary>Answer</summary>

   mp-41 and mp-42: matched. mp-43: missed webhook (Paystack has it, the amount matches, ours is still started). mp-44: amount mismatch (collected 200,000, we asked 250,000). mp-45: ours only (we have it succeeded, Paystack has no record).

   </details>

3. <!-- q: mcq id="6d86d2b4" -->
   Which kind does the job fix by itself?

   - [x] Missed webhook, by calling `settle`
   - [ ] Amount mismatch, by changing our amount to Paystack's
   - [ ] Ours only, by marking the payment failed
   - [ ] Fee mismatch, by posting a correction

   <details><summary>Answer</summary>

   Only the missed webhook. Paystack says it succeeded for exactly the amount we asked, and `settle` checks all of that again and is safe to call twice. Every other kind means something is wrong that a person must understand first.

   </details>

4. <!-- q: open id="a1daa150" -->
   We settled mp-50 at 00:01 on 9 December (Lagos). Paystack's `paid_at` for it is 22:59 UTC on 8 December. Why would checking "ours only" against Paystack's 9 December list alone raise a false alarm, and what does the job do instead?

   <details><summary>Answer</summary>

   22:59 UTC on the 8th is 23:59 on the 8th in Lagos (22:59 + 1 hour), so Paystack's day for it is the 8th, not the 9th. On the 9th's list alone, mp-50 looks like ours only. The job fetched a day either side, so it looks the reference up in the whole window and finds it.

   </details>

5. <!-- q: mcq id="f55d0d05" -->
   Why is the comparison written as a plain function, `compare(day, window, ours)`, with no database or Paystack inside it?

   - [x] So it can be tested with small made-up lists, quickly and exactly
   - [ ] Because async generators can't build dicts
   - [ ] So Paystack can call it directly
   - [ ] Because the worker only runs plain functions

   <details><summary>Answer</summary>

   The comparison is where the rules live. As a plain function, a test can hand it five made-up payments and check every kind comes out right, with no network and no database.

   </details>

6. <!-- q: open id="d163f512" -->
   A person fixes the cause of an amount mismatch on 9 December and runs that day again. Why doesn't the second run add a second report for the same day?

   <details><summary>Answer</summary>

   `reconciliation_reports` has `day` as its primary key, and `save` is an `INSERT ... ON CONFLICT (day) DO UPDATE`. Running a day again replaces its report, so the latest run is the one shown.

   </details>

## Practice
<!-- bite: a648dc4a-1793-47cd-babc-a03e3e26709f -->

1. Add `list_successful`, `reconcile.py` and the report table.
2. Write a plain test script for `compare` with the five payments from question 2, plus one payment at 23:30 UTC that belongs to the next day.
3. With Paystack's test keys, pay for an order with your webhook URL switched off, then run reconciliation for that day (POST the admin route, or enqueue the job by hand).

**Done when** the test sorts all six correctly; the payment with no webhook is settled by the reconciliation run and gets a capture movement; the saved report shows `fixed: 1` and no problems; and running the day again replaces the report instead of adding one.

## Before moving on
<!-- bite: 8b0ff1d6-51bf-40e3-b364-69f6a32a83e4 -->

Every morning at 06:30, Lagos time, Mama Put compares its books with Paystack's, fixes the one kind of difference that's safe to fix, and tells a person about the rest. Together with the ledger, that's a payment system an accountant can trust.

That's the end of the payments lessons. And every time someone opens the app, we ask Postgres for the menu, the same menu, hundreds of times a minute at lunch, though Mama changes it maybe twice a day. Asking the database the same question again and again, when the answer barely changes, is the job a **cache** is made for.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/044-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]]. What to cache and how stale is fine, a cache-aside helper, and caching at the right layer.

## Related
<!-- bite: e7f76bee-7217-456c-949b-96a6a61f53c7 -->

- [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]] — reconciling against a provider's report, built from scratch
- [[backend/frameworks/fastapi/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]] — the planner and `once_per_slot` this job runs on
- [[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Previous: Payments and Webhooks 4]]

## About this lesson
<!-- bite: a9dbdb4b-fa81-49cd-a181-98b7c56edd78 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/043-payments-and-webhooks-5|Payments and Webhooks 5]] in FastAPI/asyncpg idiom, and not run. Adaptations pinned: Paystack's list is an async generator (`async def ... AsyncIterator` + `yield`) collected with `[t async for t in ...]`; Lagos days use `zoneinfo.ZoneInfo("Africa/Lagos")` with aware datetimes (never a fixed offset or server-local clock); `compare()` is a plain function sorting differences into tagged kinds, with ours-only re-verified before it alerts; the daily slot rides Background Jobs 3's `once_per_slot` with catch-up `every` at 06:30 Lagos, beside daily-summary at 06:00. Migration added: `016_reconciliation_reports.sql`. The two admin routes (×3 mounts, staff-gated) take the contract pin 79 → 85. Live-check risks: Paystack list response field names (`pageCount` alias, `paid_at`, `fees`), aware-datetime parsing of `paid_at` through Pydantic, `for_reconciliation` window queries against the real tables, and `ON CONFLICT (day) DO UPDATE` report replacement.
- **Level:** Advanced. Lesson 43, part 5 of 5 on payments and webhooks, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers comparing one Lagos day of Paystack's payments against ours, paging the provider's list with an async generator, sorting differences into kinds with their own fixes, settling missed webhooks automatically, book checks on the ledger and stuck refunds, and an upserted daily report with staff routes to read and re-run it.
