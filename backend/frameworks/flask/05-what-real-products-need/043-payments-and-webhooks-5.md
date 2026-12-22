---
id: 7b919b42-36c2-4e2b-98ac-b9dcfac92a2b
---

# Payments and Webhooks 5: Reconciling with Paystack Every Morning

**Reconciliation is comparing what an outside system says happened with what our book says happened, for one day at a time, fixing the differences that are safe to fix and reporting the rest to a person.**

## Before you start
<!-- bite: 4e3a2073-400d-4428-8cd3-f5e13b61bc9f -->

You should have the ledger, refunds and `settle` from [[backend/frameworks/flask/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4: Refunds and a Ledger That Balances]], and scheduled slot claims from Background Jobs 3.

After this lesson you will be able to:

1. List a Lagos day of Paystack's successful payments through the sync client, paging with a generator.
2. Compare the two sides with a plain `compare()` — matched, missed webhook, mismatches, theirs-unknown, ours-only — each with its own fix-or-report rule.
3. Run it every morning at 06:30 through the timetable, upsert a daily report, and re-run a day from the staff-gated admin routes after a fix.

## What reconciliation is
<!-- bite: 386fb4ad-c431-474b-8ae8-3802f4f28307 -->

The ledger balances with itself, webhooks settle exactly once, refunds never double. But does our book match Paystack's? So how do we compare a whole Lagos day of their payments against ours, fix what's safe, and report the rest? Every system disagrees with every other system eventually — lost webhooks, late lists, wrong amounts. Reconciliation is the daily appointment where the disagreements get found while they're still cheap.

This is part 5 of 5, and the end of the payments arc's first pass. We list Paystack's day, bucket it by Lagos date, compare both directions, settle the one fixable kind, check our own books, and save a report.

## Where we stopped
<!-- bite: f9b4f192-47f5-488c-9cb8-29d6f3d203ce -->

Part 4 ended with books that balance internally. Internal balance proves our arithmetic, not our truth: a lost webhook leaves a payment `started` forever while Paystack holds the money; a forged or buggy `settle` could mark unpaid food paid; a fee that stops matching goes unnoticed. Nobody has yet asked Paystack "what do *you* think happened yesterday?"

## Think of it like this
<!-- bite: fee7ebc9-1c80-4c28-8036-486209a332a2 -->

Every evening Mama counts the cash tin and compares it with her notebook. Tin says ₦50,000, notebook says ₦48,000 — someone miscounted, someone forgot to write a sale, or someone helped themselves. The counting doesn't accuse anyone; it just refuses to let the two stories drift apart unnoticed. And most mornings the fix is boring: "ah, that sale at 23:40, I wrote it on the next page."

**Where the picture stops working.** Cash is physical; you can recount it. Paystack's list is an API, paging and filtering by *its* clock, and a payment can be on the wrong side of midnight in two different time zones at once. The counting has a time-zone problem a cash tin never had — Step 2.

## Terms used in this lesson
<!-- bite: adf9d85b-71b1-44a1-b085-1f0b67202e8b -->

1. **Reconcile**: This is comparing two records of the same money — Paystack's list and our `payments` table — for one day.
2. **Matched**: This is a payment both sides agree on completely: same reference, amount, currency, fee, and our status `succeeded`.
3. **Missed webhook**: This is a payment Paystack succeeded that we still hold as `started` — the webhook (and any verify) never landed. Safe to settle now.
4. **Ours-only**: This is a payment we settled that Paystack's window doesn't contain at all. The most serious line in any report: we may have cooked food for money that never arrived.

## Step 1: Paystack's list
<!-- bite: c475c95d-19e6-4fc6-97d8-95e8f82c9e35 -->

Paystack lists transactions with `GET /transaction`, filtered by status and date, 100 at a time. `PaymentProvider` gets one more method, written as a **sync generator**, which hands back one transaction at a time and fetches the next page only when it's needed:

In `app/payments/paystack.py`:

```python
from collections.abc import Iterator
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


@dataclass(frozen=True)
class TheirPayment:
    reference: str
    amount_kobo: int
    currency: str
    fees_kobo: int
    paid_at: datetime
```

```python
# Add this method to PaystackClient (from Payments and Webhooks 1):
    def list_successful(self, *, from_day: str, to_day: str) -> Iterator[TheirPayment]:
        page = 1
        while True:
            body = self._call(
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

`_call` keeps its 10-second timeout and checks every page's shape, so a change in Paystack's answer fails loudly instead of quietly reconciling against nothing. The generator shape matters at scale: a day of ten thousand payments pages through a hundred at a time, and the caller can stop early (take the first problem, say) without fetching the rest — an async twin in the FastAPI sibling fetches lazily the same way; ours yields between blocking calls, which is the sync spelling of the same idea.

## Step 2: which day is a payment in?
<!-- bite: b20d4986-2ff2-4087-b7cf-daa1ee214228 -->

Paystack's `paid_at` is in UTC. Mama's day is a Lagos day, one hour ahead. A payment at 23:15 UTC on 8 December was made at 00:15 on the 9th in Lagos, so it belongs to the 9th.

We don't trust Paystack's `from` and `to` to cut the day where we would. So we fetch a day on either side and keep only what falls on our day, in Lagos time:

```python
LAGOS = ZoneInfo("Africa/Lagos")     # the same named zone Background Jobs 3 used


def lagos_day(moment: datetime) -> str:
    return moment.astimezone(LAGOS).date().isoformat()   # 'YYYY-MM-DD'
```

The fetched window covers three days; the report covers one. Everything fetched, including the extra days, is still kept for lookups, which Step 3 needs. (`paid_at` must be *aware* for `astimezone` to mean anything: Pydantic parses Paystack's `Z` suffix into an aware UTC datetime, and a naive one would raise rather than silently convert from the server's zone — which is the failure you want.)

## Seeing the day window
<!-- bite: a859cdc3-0698-4bf2-b94d-3dcc12ab29ce -->

Three payments, and which report each belongs to.

![Which day is a payment in? Paystack's paid_at is in UTC and aware: 23:15 UTC on 8 December is 00:15 on 9 December in Lagos, so it belongs to the 9th report; 12:00 UTC on 9 December is still the 9th in Lagos; 23:30 UTC on 9 December is 00:30 on the 10th; fetch a day either side and keep the ones whose lagos_day(paid_at) equals the day, converting by zone name never by a hand-written offset](../../../images/fl-lagos-window.svg)

## Step 3: comparing
<!-- bite: afd1d8c4-ce84-4ca7-ba26-f0108237ac31 -->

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

`ours` holds our payments for the day's references plus every payment we settled that day. The `mp-` check skips anything on Mama's Paystack account that this app didn't start (a payment link Mama sent by hand, say). The order of the checks matters: amount is compared before status, so a started payment with the wrong amount is a mismatch for a person, never an automatic settle of the wrong sum.

## Step 3 (continued): the other direction
<!-- bite: cb074e25-a58a-4b28-a889-f8ec4398393b -->

That loop starts from Paystack's day. The last check goes the other way: every payment *we* settled that Lagos day must be somewhere in Paystack's window.

```python
def ours_only(provider, settled_that_day: list[OursPayment], theirs_by_ref: dict) -> list[dict]:
    problems = []
    for o in settled_that_day:
        if o.status == "succeeded" and o.reference not in theirs_by_ref:
            # Ask once more before raising the alarm: the list may simply be late.
            seen = provider.verify(o.reference)
            if seen.succeeded and seen.amount_kobo == o.amount_kobo and seen.currency == "NGN":
                continue                    # Paystack has it; the day's list was late
            problems.append({"kind": "ours-only", "reference": o.reference})
    return problems
```

The lookup uses the whole three-day window, not just the day. A payment Paystack timed at 23:59 on the 8th that we settled at 00:01 on the 9th is on Paystack's list for the 8th; looking only at the 9th, it would look like it was ours only. And before alarming, we re-verify with Paystack directly: lists can lag, and "ours-only" is the one line that should never cry wolf.

**Ours only** is the most serious line in any report. It means we cooked and handed over food for money that never arrived: a forged webhook getting past the signature check, a bug that marks payments paid, or someone editing the database.

## Seeing a reconciliation
<!-- bite: 18970b80-0558-4fe8-ac33-f9548d8c8357 -->

One day, five payments, four kinds of answer.

![Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but is still started here, a lost webhook, so it is settled now (the only automatic fix); mp-44 collected 200,000 kobo where we asked 250,000, so a person is told; mp-45 is paid here but Paystack has no record even after a re-verify, the most serious line](../../../images/fl-reconcile-kinds.svg)

## Step 4: fixing what's safe to fix
<!-- bite: efcce977-848d-467c-8a6f-b01418d19d24 -->

Each kind of difference has its own fix, and only one of them is safe for a machine:

1. **Matched**: nothing to do.
2. **Missed webhook**: settle it now. Paystack says it succeeded, the amount is what we asked, and `settle` is safe to call any number of times. This is the third door into the same room, after the webhook and the verify call.
3. **Amount or fee mismatch**: a person looks. Something sent the wrong amount, or Paystack's fee isn't what it reported. A machine shouldn't guess which side is right.
4. **Theirs unknown**: a payment with our `mp-` prefix that we have no row for. A person looks.
5. **Ours only**: alert at once.

Then the checks on our own books, from Payments and Webhooks 4:

```python
problems += deps.ledger.unbalanced_movements()          # should always be empty
problems += deps.ledger.succeeded_without_capture()     # succeeded payments with no capture movement
problems += deps.refunds.sending_older_than(minutes=60) # refunds with no answer from Paystack
```

`succeeded_without_capture` is one `LEFT JOIN` from `payments` to `ledger_movements` on `'capture:' || reference`, keeping rows with no movement. Each of the three adds tagged problems of its own kind: `unbalanced-movement`, `uncaptured-payment`, and `refund-stuck-sending`.

## Step 5: the report
<!-- bite: ea760ce1-d557-4d0f-973d-ec4b079f528c -->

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
def reconcile_payments(deps, payload: dict):
    def work():
        day = payload["day"]
        first = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
        last = (date.fromisoformat(day) + timedelta(days=1)).isoformat()
        window = list(deps.provider.list_successful(from_day=first, to_day=last))
        refs = [t.reference for t in window]
        ours_rows, settled_rows = deps.payments.for_reconciliation(day, refs)
        ours = {ref: OursPayment(r["reference"], r["status"], r["amount_kobo"], r["fees_kobo"])
                for ref, r in ours_rows.items()}
        settled = [OursPayment(r["reference"], r["status"], r["amount_kobo"], r["fees_kobo"])
                   for r in settled_rows]
        result = compare(day, window, ours)

        for t in result["missed_webhook"]:
            deps.payments_service.settle(
                t.reference,
                SeenPayment(succeeded=True, amount_kobo=t.amount_kobo,
                            currency=t.currency, fees_kobo=t.fees_kobo),
            )
        problems = result["problems"]
        problems += ours_only(deps.provider, settled, result["theirs_by_ref"])
        problems += book_checks(deps)

        deps.reports.save(day, len(result["matched"]), len(result["missed_webhook"]), problems)
        if problems:
            print(f"reconciliation {day} found {len(problems)} problems")
            deps.mailer.send(
                to=deps.accounts_email,
                subject=f"Mama Put: {len(problems)} payment problems on {day}",
                text="\n".join(describe(p) for p in problems),
            )
        return {"matched": len(result["matched"]), "fixed": len(result["missed_webhook"]),
                "problems": len(problems)}

    return once_per_slot(deps.runs, "reconcile-payments", payload["day"], work)
```

`list(…)` collects the generator into a list. A day at Mama Put is a few hundred payments, which fits in memory easily; a business with millions a day would compare page by page instead, and the generator shape is what makes that possible without restructuring. (`for_reconciliation` is two queries on the payments repository: our rows for the window's references, and every row we settled on that Lagos day — `settled_at` ranged with the same `AT TIME ZONE 'Africa/Lagos'` expression the daily summary uses.)

`reports.save` is an `INSERT … ON CONFLICT (day) DO UPDATE`, so running a day again replaces its report. That matters, because a person who fixes a mismatch will want to run the day again and see it clean.

## Step 5 (continued): running it every morning
<!-- bite: f33cc1b3-7549-4cc9-94f2-c4e0c1d106c2 -->

Reconciliation is a daily job where each day is its own report, which is exactly the "every" policy from Background Jobs 3. So it joins the same planner. In `app/jobs/schedules.py`:

```python
SCHEDULES = [
    Schedule(task="daily-summary", hour=6, minute=0, catch_up="every"),
    Schedule(task="reconcile-payments", hour=6, minute=30, catch_up="every"),
]
```

Why 06:30 and not just after midnight? A payment made at 23:58 may have its webhook retried for a while, and Paystack's own records can take a little time to settle. A few hours' gap means the report shows real problems, not ones that would have fixed themselves by breakfast. (The slot claim keeps the 06:30 run once-per-day even when it has to catch up a missed day at startup.)

Add two admin routes behind the staff gate from Authorization 2 (`require_permission("order:list-all")` as used in Background Jobs 2, until a dedicated action earns its row in `PERMISSIONS`): `GET /admin/reconciliations/{day}` returns the saved report, and `POST` on the same path enqueues the day again for after a fix:

```python
@admin_bp.get("/reconciliations/<day>")
@require_permission("order:list-all")
def get_report(day):
    report = reports.find(date.fromisoformat(day)) if reports is not None else None
    if report is None:
        raise not_found("Reconciliation report", day)
    return ok(report)


@admin_bp.post("/reconciliations/<day>")
@require_permission("order:list-all")
def rerun_report(day):
    date.fromisoformat(day)
    if jobs_store is not None:
        jobs_store.enqueue("reconcile_payments", {"day": day},
                           dedupe_key=f"reconcile-payments-{day}")
    return ok({"day": day, "queued": True}, status=202)
```

These two routes add two operations: regenerate `openapi.json` and update the contract pin, 44 → **46**. (Count them from the served spec as always: the `{day}` path appears once with two methods.)

## The Python in this lesson
<!-- bite: 04c8d7f8-4e12-4c22-88bc-5aec4cbf9a28 -->

1. **`def list_successful(...)` with `yield`**: A sync generator. It hands back values one at a time with `yield`, and the caller reads them with `list(...)` or a `for` loop. The next page is fetched only when the caller asks for more — the blocking spelling of the async generator the FastAPI sibling uses.
2. **`moment.astimezone(LAGOS).date().isoformat()`**: Converting an aware datetime into the named zone and reading its calendar date. `zoneinfo` does the offset arithmetic per date, so no hand-rolled "+1 hour" can go stale.
3. **`{t.reference: t for t in window}`**: A dict keyed by reference, for lookups in both directions — the same shape `compare` needs on our side, passed in as `ours`.
4. **`INSERT … ON CONFLICT (day) DO UPDATE`**: Re-running a day replaces its report in one statement, so the latest run is the one shown and there is never a second row for a day.
5. **`list(generator)` to collect a day**: One comprehension-free call turns the paging generator into the list `compare` wants. At Mama Put's scale a day fits in memory; the generator stays so a bigger day can stream instead.

## Your project so far
<!-- bite: 8e4c1923-d3a6-45ed-bb7b-612543bcf970 -->

```text
mama-put/
├── migrations/
│   └── 016_reconciliation_reports.sql  ← NEW: one upserted report per Lagos day
├── openapi.json                        ← regenerated: 46 operations (reconciliation routes x2)
└── app/
    ├── admin/routes.py                 ← gains GET/POST /admin/reconciliations/<day>
    ├── jobs/
    │   ├── processors.py               ← gains reconcile_payments through once_per_slot
    │   └── schedules.py                ← reconcile-payments joins at 06:30, catch_up every
    └── payments/
        ├── paystack.py                 ← list_successful paging generator + TheirPayment
        ├── pg_repository.py            ← for_reconciliation (window refs + settled that day)
        ├── reconcile.py                ← NEW: lagos_day, compare(), ours_only(), describe()
        └── reports.py                  ← NEW: PgReports save (upsert) / find
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 0aa6ed76-7a2d-448a-bbb5-f10579e9652d -->

1. **Trusting Paystack's `from`/`to` to cut the Lagos day.** Their filter is theirs. Fetch day±1 and keep `lagos_day(paid_at) == day` yourself.
2. **Hand-rolled timezone offsets.** "+1 hour" rots. `astimezone(ZoneInfo("Africa/Lagos"))` on aware datetimes, always.
3. **Auto-fixing mismatches.** Only the missed webhook is safe to settle blind. Amount and fee disagreements are for people; the machine reports.
4. **Alarming on ours-only without re-verifying.** Lists lag. One direct `verify` call separates "late list" from "money never arrived".
5. **Comparing only one direction.** Their-day-vs-ours misses the payment only we believe in. Both directions, every time.
6. **A second report row per day.** Upsert on the day key: re-runs replace, never accumulate.

## Check your understanding
<!-- bite: e0b181d9-1e62-43c4-b384-52407cb3925a -->

Try each one before you open the answer.

1. <!-- q: mcq id="2436377f" -->
   A payment's `paid_at` is 23:15 UTC on 8 December. Which day's report compares it, and why?

   - [x] 9 December: in Lagos (UTC+1 by name) that moment is 00:15 on the 9th, and `lagos_day` buckets by the Lagos calendar date
   - [ ] 8 December: Paystack timestamps it on the 8th, so the 8th owns it
   - [ ] Both days, once each
   - [ ] Neither; it falls between the days

   <details><summary>Answer</summary>

   Reports are Lagos days because Mama's business day is. The window fetched (day±1) contains the payment either way; `lagos_day(paid_at) == day` decides which report it belongs to.

   </details>

2. <!-- q: open id="6f7746d0" -->
   `mp-43` is listed by Paystack as succeeded for exactly what we asked, but our row is still `started`. What does reconciliation do, and why is this the only automatic fix?

   <details><summary>Answer</summary>

   It settles the payment through the same `settle` the webhook uses — amount and currency already matched, so the conditional UPDATE does the rest safely. Every other difference involves disagreeing about what the truth *is* (amounts, fees, existence), where guessing wrong moves real money; this one is only about a notification that never arrived.

   </details>

3. <!-- q: mcq id="064d3a3a" -->
   `mp-45` is `succeeded` in our book but absent from Paystack's three-day window. What happens first, before any alarm?

   - [x] The processor re-verifies `mp-45` directly with Paystack; only if that also fails to confirm does it report ours-only
   - [ ] It is marked failed automatically
   - [ ] It is reported ours-only immediately
   - [ ] The day's report is discarded as unreliable

   <details><summary>Answer</summary>

   Lists can lag behind the verify endpoint. One direct `verify` separates "the list was late" (Paystack confirms; nothing to report) from "we settled money that never arrived" (the serious line).

   </details>

4. <!-- q: exact id="8492ae8e" answer="3" -->
   The report for 9 December is fetched with a window from the 8th to the 10th. How many calendar days does that window span?

   <details><summary>Answer</summary>

   3 — day−1, day, day+1. The extra days are never reported on, but they serve the both-directions lookups: a payment timed just either side of our midnight is found instead of misjudged.

   </details>

5. <!-- q: open id="2aed8015" -->
   Why does reconciliation run at 06:30 Lagos rather than at 00:05, just after the day ends?

   <details><summary>Answer</summary>

   Late-evening payments may still have webhooks in flight or retries pending, and Paystack's own list can lag. At 06:30 those have settled, so the report shows real problems instead of transient ones that would have fixed themselves by breakfast — and the slot claim still guarantees one run per day after any outage.

   </details>

6. <!-- q: mcq id="b8b30b1b" -->
   A person fixes an amount mismatch during the day and POSTs `/admin/reconciliations/<day>` again. What happens to the saved report?

   - [x] The job re-runs the day and the upsert replaces the report, so the latest run is the one shown
   - [ ] A second report row is added for the same day
   - [ ] The old report is kept and the new run's problems are appended in a log
   - [ ] The POST is refused because the day already has a report

   <details><summary>Answer</summary>

   `day` is the primary key and `save` is `INSERT … ON CONFLICT (day) DO UPDATE`: one row per day, always the latest run. That is what "run it again and see it clean" means mechanically.

   </details>

## Practice
<!-- bite: 34f94d6c-180f-4faf-ab26-9442958170d7 -->

1. Run reconciliation against the fake provider's scripted list (matched, missed, mismatch, ours-only) and read the saved report: one `fixed`, problems tagged `amount-mismatch` and `ours-only`, the missed payment now `succeeded`.
2. Break a book invariant on purpose in a scratch copy (delete a capture movement) and watch the next run report `uncaptured-payment` — then re-run the day after restoring it and see the report go clean.

**Done when** a scripted day reconciles to matched/fixed counts with the right tagged problems, the missed webhook is settled by the run itself, an ours-only payment is re-verified before it alarms, the 06:30 slot appears in `/admin/schedules`, and re-running a fixed day replaces its report clean.

## Before moving on
<!-- bite: 7318cdb6-bb38-4b0d-94ef-8a680ab35f13 -->

Mama Put can now take money, believe Paystack exactly once, tell riders reliably, run work in the background on a trustworthy timetable, refund without doubling, and prove its books against Paystack's every morning. The payments arc — five lessons from "nobody pays" to a daily reconciliation — is done.

Next, a problem every menu will have: it gets read far more than it changes. Caching with Redis starts there.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/044-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]]. What to cache, a second Redis, a cache-aside helper, and caching below the presenter.

## Related
<!-- bite: 2e3d0d5b-92cb-4963-9d85-00c33b280247 -->

- [[backend/frameworks/flask/05-what-real-products-need/042-payments-and-webhooks-4|Previous: Payments and Webhooks 4]]
- [[backend/frameworks/flask/05-what-real-products-need/041-background-jobs-3|Background Jobs 3]] — the slot claim this job rides on

## About this lesson
<!-- bite: 5320b613-ba5a-4e2f-8158-98c52dec30cb -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/043-payments-and-webhooks-5|Payments and Webhooks 5]] in Flask idiom (sync paging generator `list_successful` collected with `list(...)`; `lagos_day` over aware datetimes from Pydantic, fetched day±1; plain `compare()` with tagged kinds and re-verify-before-alarm `ours_only`), and not run as a whole. Verified in scratch while writing against real Postgres and a fake provider: a scripted day reconciles to matched 1 / fixed 1 with problems tagged `amount-mismatch` and `ours-only`, the missed webhook settles through the run itself, the Lagos bucketing cases (23:15Z on the 8th lands on the 9th, 23:30Z on the 9th lands on the 10th) hold, the report upserts per day, and the admin routes answer staff 200 / customer 403 with a 202 re-run enqueue. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Migration added: `016_reconciliation_reports.sql`. Contract pin 44 → 46 (two reconciliation routes, one mount in this subject). This lesson's Next points at Caching 1, untouched.
- **Level:** Advanced. Lesson 43, part 5 of 5 on payments and webhooks, in [[backend/frameworks/flask/index|Flask]]. Covers listing a day of Paystack payments through a sync paging generator, bucketing by Lagos day via `zoneinfo` over aware datetimes, comparing in both directions with tagged kinds, settling only the missed-webhook fix, re-verifying before alarming on ours-only, the three book checks, an upserted daily report, and a 06:30 timetable slot with staff-gated re-run routes.
