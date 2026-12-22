---
id: cad7f4ec-bf9e-4f03-9a11-744362f787e0
---

# Payments and Webhooks 5: Reconciling with Paystack Every Morning

**Reconciliation is comparing your own record of money with someone else's record of the same money, line by line, and explaining every difference.**

## Before you start
<!-- bite: 3f55d699-6715-4101-a671-76d84d0d14ea -->

You should have the ledger and refunds from [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]], and delayed jobs and the Lagos timetable from [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]].

After this lesson you will be able to:

1. Fetch one Lagos day of successful payments from Paystack, page by page.
2. Compare them with our payments and ledger, and sort every difference into a kind with its own fix.
3. Fix what's safe to fix automatically, and tell a person about the rest, every morning.

## What reconciliation is
<!-- bite: 78cc5fbc-6a7c-4e8b-94ba-99937b990c7e -->

Our ledger balances. But a ledger can balance perfectly and still be wrong, if a payment happened that it never heard about. How do we find out what we don't know? **Your books can only be checked against themselves; reconciliation checks them against the outside world.** Banks, shops and payment companies all do it daily, because a difference found the next morning is a small problem, and one found at the end of the year is a big one.

This is part 5, the last of the payments lessons. [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]] made our books balance. This part checks they're *true*.

## Where we stopped
<!-- bite: fdd59d89-c6d0-409c-ae15-8dcb15aa796a -->

We already have two safety nets for lost webhooks: the verify call after checkout ([[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-2|Payments and Webhooks 2]]) and the hourly check on payments still `started` ([[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]]). Both start from **our** list: they only ask Paystack about payments we know we started.

Reconciliation starts from **Paystack's** list. It asks: "here is everything you say happened yesterday; does our side agree?" That catches things our own lists can't: an amount Paystack collected that differs from what we asked, a payment we marked as succeeded that Paystack never had, and fees that don't match.

## Think of it like this
<!-- bite: 29742439-5600-4f22-8275-058c9cb98784 -->

At the end of the month, Mama's bank sends a statement. She puts it next to her own sales book and ticks off each line that appears in both. What's left over is what she needs to look at: a deposit she forgot to write down, a payment the bank shows for a different amount, a sale she wrote down that the bank never received.

Each kind of leftover has its own fix. A forgotten deposit, she just writes down. A wrong amount, she takes to the bank.

**Where the picture stops working.** Mama's statement and book cover the same month. Paystack's day and ours don't quite line up: Paystack records times in UTC, Mama's day is in Lagos, and a payment made at 23:59 might reach us at 00:01. Step 2 deals with that.

## Terms used in this lesson
<!-- bite: 86c3ac36-51f9-4b14-a31e-767f1ae670ff -->

1. **Reconciliation**: This is comparing two records of the same money and explaining every difference.
2. **Matched**: This is a payment both sides agree on: same reference, same amount, both succeeded.
3. **Missed webhook**: This is a payment Paystack says succeeded that we still have as `started`.
4. **Amount mismatch**: This is a payment where Paystack collected a different amount from the one we asked for.
5. **Ours only**: This is a payment we have as succeeded that Paystack has no record of. It should never happen.
6. **Report**: This is the saved result of one day's reconciliation: what matched, what was fixed, and what a person must look at.

## Step 1: Paystack's list
<!-- bite: 7cc5c20c-79a9-45e7-8f6f-062a77cf1aa8 -->

Paystack lists transactions with `GET /transaction`, filtered by status and date, 100 at a time. `Provider` gets one more method. Rust has no async generator in stable use here, so the paging loop lives inside `paystack.rs` and hands back the whole window as a `Vec` — a Mama Put day is a few hundred payments, which fits in memory easily; a business with millions a day would compare page by page instead.

In `src/payments/model.rs`, the shape of one of theirs:

```rust
/// One successful payment, as Paystack lists it.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Theirs {
    pub reference: String,
    pub amount: Kobo,
    pub currency: String,
    pub fees: Kobo,
    /// When Paystack took the money. ISO time, in UTC.
    pub paid_at: String,
}
```

In `paystack.rs`, beside `verify`:

```rust
#[derive(Deserialize)]
struct ListPage {
    data: Vec<Listed>,
    meta: Meta,
}

#[derive(Deserialize)]
struct Listed {
    reference: String,
    amount: i64,
    currency: String,
    fees: i64,
    paid_at: String,
}

#[derive(Deserialize)]
struct Meta {
    #[serde(rename = "pageCount")]
    page_count: i64,
}

    /// Every successful payment Paystack lists between two days (ISO dates), page by page.
    async fn list_successful(&self, from_day: &str, to_day: &str) -> Result<Vec<Theirs>, ProviderError> {
        let mut all = Vec::new();
        let mut page = 1;
        loop {
            let query = [
                ("status", "success".to_owned()),
                ("from", from_day.to_owned()),
                ("to", to_day.to_owned()),
                ("perPage", "100".to_owned()),
                ("page", page.to_string()),
            ];
            let sent = self
                .client
                .get(self.url(&["transaction"]))
                .query(&query)
                .bearer_auth(&self.secret_key)
                .send()
                .await;
            let listed: ListPage = Self::answer(sent).await?;
            all.extend(listed.data.into_iter().map(|t| Theirs {
                reference: t.reference,
                amount: Kobo(t.amount),
                currency: t.currency,
                fees: Kobo(t.fees),
                paid_at: t.paid_at,
            }));
            if page >= listed.meta.page_count {
                return Ok(all);
            }
            page += 1;
        }
    }
```

`answer` keeps its timeout (now 8 seconds, from [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-1|Payments and Webhooks 1]]) and checks every page's shape, so a change in Paystack's answer fails loudly instead of quietly reconciling against nothing.

## Step 2: which day is a payment in?
<!-- bite: 4802c765-1466-4185-a6a4-ac57ee454510 -->

Paystack's `paid_at` is in UTC. Mama's day is a Lagos day, one hour ahead. A payment at 23:15 UTC on 8 December was made at 00:15 on the 9th in Lagos, so it belongs to the 9th.

We don't trust Paystack's `from` and `to` to cut the day where we would. So we fetch a day on either side and keep only what falls on our day, in Lagos time. With jiff, the zone's name does the converting:

```rust
/// The Lagos day (`YYYY-MM-DD`) an ISO time falls on.
pub fn lagos_day(iso_time: &str) -> Result<String, jiff::Error> {
    let at: jiff::Timestamp = iso_time.parse()?;
    Ok(at.to_zoned(jiff::tz::TimeZone::get("Africa/Lagos")?).date().to_string())
}
```

A civil date prints as `2026-12-09`, the same shape as our slots, so no rearranging is needed. The fetched window covers three days; the report covers one. Everything fetched, including the extra days, is still kept for lookups, which step 4 needs.

## Seeing the day window
<!-- bite: dba4e716-a67d-4741-a465-f92d98834220 -->

Three payments, and which report each belongs to.

![Paystack's paid_at is in UTC and Mama's day is in Lagos, one hour ahead: 23:15 UTC on 8 December is 00:15 on the 9th in Lagos, so fetch a day either side and keep only the payments whose Lagos date is the day being reconciled](../../../images/ax-day-window.svg)

## Step 3: comparing
<!-- bite: b8052e1a-e059-4a00-92c0-ce40d95da210 -->

`src/payments/reconcile.rs`, the comparison as a plain function, with no database and no Paystack in it, so it's easy to test:

```rust
/// One of our payments, for the comparison.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Ours {
    pub status: PaymentStatus,
    pub amount: Kobo,
    pub fees: Option<Kobo>,
}

/// One difference a person must look at, with everything needed to say what it is.
#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum Problem {
    TheirsUnknown { reference: String },
    AmountMismatch { reference: String, asked: Kobo, collected: Kobo },
    FeeMismatch { reference: String, ours: Option<Kobo>, theirs: Kobo },
    OursOnly { reference: String },
    Unbalanced { movement_id: i64, total: i64 },
    Uncaptured { reference: String },
    RefundStuck { refund_id: i64 },
}

/// The whole comparison for one day.
#[derive(Clone, Debug, Default)]
pub struct Comparison {
    pub matched: Vec<String>,
    pub missed_webhook: Vec<Theirs>,
    pub problems: Vec<Problem>,
    /// Everything fetched, all three days, by reference: step 4 looks here, not just at the day.
    pub theirs_by_ref: HashMap<String, Theirs>,
}

pub fn compare(day: &str, window: &[Theirs], ours: &HashMap<String, Ours>) -> Comparison {
    let theirs_by_ref: HashMap<String, Theirs> = window.iter().map(|t| (t.reference.clone(), t.clone())).collect();
    let mut result = Comparison { theirs_by_ref, ..Default::default() };
    for t in window.iter().filter(|t| t.reference.starts_with("mp-")) {
        if lagos_day(&t.paid_at).ok().as_deref() != Some(day) {
            continue;
        }
        match ours.get(&t.reference) {
            None => result.problems.push(Problem::TheirsUnknown { reference: t.reference.clone() }),
            Some(o) if t.currency != "NGN" || t.amount != o.amount => {
                result.problems.push(Problem::AmountMismatch { reference: t.reference.clone(), asked: o.amount, collected: t.amount });
            }
            Some(o) if o.status != PaymentStatus::Succeeded => result.missed_webhook.push(t.clone()),
            Some(o) if o.fees != Some(t.fees) => {
                result.problems.push(Problem::FeeMismatch { reference: t.reference.clone(), ours: o.fees, theirs: t.fees });
            }
            Some(_) => result.matched.push(t.reference.clone()),
        }
    }
    result
}
```

The `mp-` check skips anything on Mama's Paystack account that this app didn't start (a payment link Mama sent by hand, say). `ours` holds our payments for the day's references plus every payment we settled that day; the store builds it in step 6.

## Step 4: the other direction
<!-- bite: 261c22b6-c137-404c-9e14-86964e7ca335 -->

That loop starts from Paystack's day. The last check goes the other way: every payment *we* settled that Lagos day must be somewhere in Paystack's window.

```rust
/// Settled here, nowhere on Paystack's list — after asking once more, in case the list was late.
async fn ours_only(
    provider: &dyn Provider,
    settled_that_day: &[String],
    ours: &HashMap<String, Ours>,
    theirs_by_ref: &HashMap<String, Theirs>,
) -> Vec<Problem> {
    let mut problems = Vec::new();
    for reference in settled_that_day {
        if theirs_by_ref.contains_key(reference) {
            continue;
        }
        let confirmed = match provider.verify(reference).await {
            Ok(seen) => seen.succeeded && ours.get(reference).is_some_and(|o| seen.amount == o.amount),
            Err(_) => false,
        };
        if !confirmed {
            problems.push(Problem::OursOnly { reference: reference.clone() });
        }
    }
    problems
}
```

The lookup uses the whole three-day window, not just the day. A payment Paystack timed at 23:59 on the 8th that we settled at 00:01 on the 9th is on Paystack's list for the 8th; looking only at the 9th, it would look like it was ours only.

**Ours only** is the most serious line in any report. It means we cooked and handed over food for money that never arrived: a forged webhook getting past the signature check, a bug that marks payments paid, or someone editing the database. Before raising the alarm, the job asks once more with `provider.verify(reference)`, in case Paystack's list was simply late.

## Seeing a reconciliation
<!-- bite: b5e64c4d-05b6-404c-855f-335fce9b18ca -->

One day, five payments, four kinds of answer.

![Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but is still started here, a lost webhook, so it is settled now; mp-44 collected 200,000 kobo where we asked 250,000, so a person is told; mp-45 is paid here but Paystack has no record, the most serious line](../../../images/ax-reconcile.svg)

## Step 5: fixing what's safe to fix
<!-- bite: 962976a9-b386-4207-b46f-c7f99658e74c -->

Each kind of difference has its own fix, and only one of them is safe for a machine:

1. **Matched**: nothing to do.
2. **Missed webhook**: settle it now. Paystack says it succeeded, the amount is what we asked, and `settle` is safe to call any number of times. This is the third door into the same room, after the webhook and the verify call.
3. **Amount or fee mismatch**: a person looks. Something sent the wrong amount, or Paystack's fee isn't what it reported. A machine shouldn't guess which side is right.
4. **Theirs unknown**: a payment with our `mp-` prefix that we have no row for. A person looks.
5. **Ours only**: alert at once.

Then the checks on our own books, from [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]]:

```rust
let mut problems = comparison.problems;
for (movement_id, total) in ledger::unbalanced_movements(&pool).await? {
    problems.push(Problem::Unbalanced { movement_id, total }); // should always be empty
}
for reference in store.succeeded_without_capture().await? {
    problems.push(Problem::Uncaptured { reference }); // succeeded, but no capture movement
}
for refund_id in refunds.sending_older_than(Duration::from_secs(3600)).await? {
    problems.push(Problem::RefundStuck { refund_id }); // a refund with no answer from Paystack
}
```

`succeeded_without_capture` is one `LEFT JOIN` from `payments` to `ledger_movements` on `'capture:' || reference`, keeping rows with no movement. Each of the three adds its rows to `problems`.

## Step 6: the report
<!-- bite: 319d6e48-f41b-45b3-9667-fd848647a5ce -->

`migrations/0012b_reconciliation_reports.sql`:

```sql
CREATE TABLE reconciliation_reports (
  day         date        PRIMARY KEY,         -- a Lagos day
  matched     integer     NOT NULL,
  fixed       integer     NOT NULL,            -- missed webhooks settled by this run
  problems    jsonb       NOT NULL,            -- [] on a good day
  finished_at timestamptz NOT NULL DEFAULT now()
);
```

The job, in `reconcile.rs`. It is an apalis job like the others — queue `reconciliations`, keyed by the day and by when this run was asked for, so a rerun after a fix is a new job, while three timetables ticking at 06:30 add one:

```rust
/// Reconcile one Lagos day against Paystack's list.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ReconcileDay {
    pub day: String,
    /// When this run was asked for, seconds since 1970. The timetable's tick, or the admin button's click.
    pub due: i64,
}

impl Job for ReconcileDay {
    const QUEUE: &'static str = "reconciliations";
    const MAX_ATTEMPTS: usize = 2;

    fn key(&self) -> String {
        format!("reconcile-{}-{}", self.day, self.due)
    }
}

pub struct Reconciler {
    pub payments: PaymentService,
    pub store: PgPaymentStore,
    pub refunds: PgRefundStore,
    pub pool: PgPool,
    pub mail: Arc<dyn Mailer>,
    /// Where problem reports go. `None` (the setting is unset) means: log loudly, email nobody.
    pub accounts_email: Option<String>,
}
```

```rust
    /// Fetches a day either side of `day`, compares, settles the missed webhooks, runs the book
    /// checks, saves the report (replacing any earlier one for the day), and tells a person if
    /// anything is left unexplained.
    pub async fn run(&self, day: &str) -> Result<Report, Failure> {
        let date: jiff::civil::Date = day.parse()?;
        let from = (date - jiff::Span::new().days(1)).to_string();
        let to = (date + jiff::Span::new().days(1)).to_string();
        let window = self.payments.list_successful(&from, &to).await.map_err(|e| hopeless(e.to_string()))?;
        let (ours, settled_that_day) = self.store.for_reconciliation(day, &window).await?;
        let mut comparison = compare(day, &window, &ours);

        for t in &comparison.missed_webhook {
            let seen = Seen { succeeded: true, amount: t.amount, currency: t.currency.clone(), fees: t.fees };
            self.payments.settle(&t.reference, seen).await?;
        }
        comparison.problems.extend(ours_only(self.payments.provider(), &settled_that_day, &ours, &comparison.theirs_by_ref).await);
        comparison.problems.extend(self.book_checks().await?);

        let report = self.store.save_report(day, comparison.matched.len(), comparison.missed_webhook.len(), &comparison.problems).await?;
        if !comparison.problems.is_empty() {
            tracing::error!(day, problems = comparison.problems.len(), "reconciliation found problems");
            if let Some(to) = &self.accounts_email {
                let text = comparison.problems.iter().map(describe).collect::<Vec<_>>().join("\n");
                self.mail.send(to, &format!("Mama Put: {} payment problems on {day}", comparison.problems.len()), &text).await?;
            }
        }
        Ok(report)
    }
```

A few honest adaptations, because Axum's state is not Express's:

- **No planner.** [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]]' timetable only adds jobs keyed by their moment; there is no `scheduled_runs` planner catching up missed days. A morning every worker was down is rerun by hand from the admin route below.
- **The list call is not a generator.** `list_successful` collects its pages into a `Vec` inside `paystack.rs` (step 1), and `PaymentService` grows a `list_successful` delegating to the provider, plus a `provider()` accessor for `ours_only`'s confirm call.
- **`for_reconciliation(day, window)`** is two store queries: our rows for the window's references (the `ours` map), and every reference we settled on that Lagos day (`settled_at` between the day's Lagos midnights, `AT TIME ZONE 'Africa/Lagos'` as in [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Payments and Webhooks 4]]).
- **Saving replaces.** `save_report` is an `INSERT ... ON CONFLICT (day) DO UPDATE`, so running a day again replaces its report. That matters, because a person who fixes a mismatch will want to run the day again and see it clean.

And the admin route, in `reconcile.rs` beside the job, behind a new admin-only permission in the policy (`Action::ReconcilePayments`, `Can<ReconcilePayments>`):

- `GET /v2/admin/reconciliations/{day}` returns the saved report.
- `POST /v2/admin/reconciliations/{day}` queues `ReconcileDay { day, due: now }` through `jobs::Queue` (the handler takes `State<Queue>`, as the photo handler does) and answers `202`.

The worker builds the `Reconciler` (it already builds the payments service, the stores, `LogMailer`, and reads settings; `ACCOUNTS_EMAIL` is one new optional env setting, added to `.env` next to the Paystack ones), registers a `reconciliations` worker calling `run`, and `TestApp` builds the same pieces with its fake mailer.

## Step 7: running it every morning
<!-- bite: b9863007-38ad-4f18-8145-9d111af63afd -->

Reconciliation is a daily job where each day is its own report. In Axum it joins the timetable from [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]], in `worker.rs` beside the hourly check — a third timetable worker, patterned on `add_check_unsettled`:

```rust
        .register({
            let (pool, me, lagos) = (deps.pool.clone(), me.clone(), lagos.clone());
            move |_| {
                let every_morning = JiffSchedule::from_str("0 30 6 * * *").expect("a valid cron pattern"); // 06:30, every morning
                WorkerBuilder::new(format!("timetable-reconcile-{me}"))
                    .backend(CronScheduler::new(every_morning).with_timezone(lagos.clone()))
                    .data(pool.clone())
                    .build(add_reconcile_day)
            }
        })
```

Its tick handler only adds: it takes the tick's moment, walks one day back in Lagos time (the day that just ended), and queues `ReconcileDay { day, due: tick_second }`. Three workers ticking add the same keyed job once; the admin `POST` above uses the click's second as `due`, so a rerun is a new job and never collides with the morning's.

Why 06:30 and not just after midnight? A payment made at 23:58 may have its webhook retried for a while, and Paystack's own records can take a little time to settle. A few hours' gap means the report shows real problems, not ones that would have fixed themselves by breakfast.

## Step 8: testing it
<!-- bite: 09e13451-f8e0-4762-a135-ef4458b814e3 -->

`compare` is a plain function, so its test is plain too — no database, no network:

```rust
#[test]
fn compare_sorts_mp_41_to_mp_45() {
    let theirs = vec![
        Theirs { reference: "mp-41".into(), amount: Kobo(300000), currency: "NGN".into(), fees: Kobo(4500), paid_at: "2026-12-09T08:00:00Z".into() },
        Theirs { reference: "mp-42".into(), amount: Kobo(150000), currency: "NGN".into(), fees: Kobo(2250), paid_at: "2026-12-09T09:00:00Z".into() },
        Theirs { reference: "mp-43".into(), amount: Kobo(450000), currency: "NGN".into(), fees: Kobo(6750), paid_at: "2026-12-09T10:00:00Z".into() },
        Theirs { reference: "mp-44".into(), amount: Kobo(200000), currency: "NGN".into(), fees: Kobo(3000), paid_at: "2026-12-09T11:00:00Z".into() },
        // 23:30 UTC on the 9th is 00:30 on the 10th in Lagos: not the 9th's report.
        Theirs { reference: "mp-46".into(), amount: Kobo(90000), currency: "NGN".into(), fees: Kobo(1350), paid_at: "2026-12-09T23:30:00Z".into() },
    ];
    let ours: HashMap<String, Ours> = [
        ("mp-41", Ours { status: PaymentStatus::Succeeded, amount: Kobo(300000), fees: Some(Kobo(4500)) }),
        ("mp-42", Ours { status: PaymentStatus::Succeeded, amount: Kobo(150000), fees: Some(Kobo(2250)) }),
        ("mp-43", Ours { status: PaymentStatus::Started, amount: Kobo(450000), fees: None }),
        ("mp-44", Ours { status: PaymentStatus::Started, amount: Kobo(250000), fees: None }),
        ("mp-45", Ours { status: PaymentStatus::Succeeded, amount: Kobo(120000), fees: Some(Kobo(1800)) }),
    ]
    .into_iter()
    .map(|(r, o)| (r.to_owned(), o))
    .collect();

    let got = compare("2026-12-09", &theirs, &ours);
    assert_eq!(got.matched, ["mp-41", "mp-42"]);
    assert_eq!(got.missed_webhook.len(), 1);
    assert_eq!(got.missed_webhook[0].reference, "mp-43");
    assert!(matches!(got.problems[0], Problem::AmountMismatch { ref reference, .. } if reference == "mp-44"));
    assert_eq!(got.problems.len(), 1); // mp-45 is the other direction's check; mp-46 is the 10th's
}
```

And one whole-run test in `tests/`: the fake provider gains a `listed: Vec<Theirs>` field that its `list_successful` returns, the test starts mp-43, runs `Reconciler::run("2026-12-09")`, and checks the report says `fixed: 1` with `mp-43` now succeeded and its capture posted — then runs the day again and finds one report row, replaced, not doubled.

## The Rust in this lesson
<!-- bite: 63d36bda-f3fc-425a-a4b5-abdbd7d1a02a -->

1. **A paging loop**, `loop { ... if page >= page_count { return } page += 1 }`, with `.query(&[("status", "success"), ...])` building the parameters: pages are fetched until Paystack says there are no more.
2. **jiff time zones**, `Timestamp::parse`, `.to_zoned(TimeZone::get("Africa/Lagos")?)`, `.date().to_string()`: a moment in one zone, read as a civil date in another (`YYYY-MM-DD` for free). `date - Span::new().days(1)` walks a day back.
3. **`window.iter().map(|t| (t.reference.clone(), t.clone())).collect()`** into a `HashMap`: a lookup by reference, built from clones because the window is borrowed.
4. **An internally tagged enum**, `#[serde(tag = "kind", rename_all = "snake_case")]`: each `Problem` variant serializes as `{"kind": "amount_mismatch", ...}` — the report's `jsonb` shape.
5. **`match` guards on `Option` values**, `Some(o) if t.amount != o.amount => ...`: the look-up and the test in one arm.

## Your project so far
<!-- bite: f3ef6f2c-ade1-4772-9cc7-e9969eeadeff -->

```text
mama-put/
├── .env                          ← ACCOUNTS_EMAIL (optional: where problem reports are mailed)
├── migrations/
│   └── 0012b_reconciliation_reports.sql ← NEW: one report per Lagos day
├── src/
│   ├── bin/worker.rs             ← the 06:30 timetable worker; Deps gains the Reconciler
│   └── payments/
│       ├── model.rs              ← Theirs
│       ├── provider.rs           ← list_successful on the trait
│       ├── paystack.rs           ← list_successful: the paging loop over /transaction
│       ├── service.rs            ← list_successful and provider() delegations
│       ├── store.rs              ← for_reconciliation, succeeded_without_capture, save_report
│       ├── refunds.rs            ← sending_older_than (the RefundStuck check)
│       └── reconcile.rs          ← NEW: lagos_day, compare, ours_only, describe, ReconcileDay, Reconciler, admin routes
└── tests/
    └── common/mod.rs             ← FakePaystack gains a listed window
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: c44bd2d3-34d5-48ef-a209-53b155e47e5e -->

1. **Reconciling only from your own list.** You'll never find what you don't know about. Start from the provider's list too.
2. **Cutting the day in UTC.** Lagos is an hour ahead, so an hour of payments lands on the wrong day. Convert with the zone's name.
3. **Looking for "ours only" in one day of their list.** Payments near midnight sit on the other day. Look in the whole window.
4. **Letting the machine fix mismatches.** Only a missed webhook is safe to fix automatically, because `settle` checks everything. The rest need a person.
5. **A report nobody reads.** Send the problems to a person, and alert when a day has none saved at all.

## Check your understanding
<!-- bite: 444b5266-f9b9-4b1a-a696-773b96a5cc90 -->

Try each one before you open the answer.

1. <!-- q: mcq id="21ea827b" -->
   Paystack lists a payment with `paid_at` `2026-12-09T23:30:00Z`. Which Lagos day's report does it belong to?

   - [x] 10 December
   - [ ] 9 December
   - [ ] Both, because it's near midnight
   - [ ] Neither, because it's in UTC

   <details><summary>Answer</summary>

   10 December. Lagos is one hour ahead of UTC, so 23:30 UTC on the 9th is 00:30 on the 10th in Lagos.

   </details>

2. <!-- q: open id="b742f904" -->
   For 9 December, Paystack lists mp-41 (300,000 kobo), mp-42 (150,000), mp-43 (450,000) and mp-44 (200,000). Our side has mp-41 and mp-42 succeeded with those amounts, mp-43 started for 450,000, mp-44 started for 250,000, and mp-45 succeeded for 120,000. Sort each reference into a kind.

   <details><summary>Answer</summary>

   mp-41 and mp-42: matched. mp-43: missed webhook (Paystack has it, the amount matches, ours is still started). mp-44: amount mismatch (collected 200,000, we asked 250,000). mp-45: ours only (we have it succeeded, Paystack has no record).

   </details>

3. <!-- q: mcq id="c8c8be8f" -->
   Which kind does the job fix by itself?

   - [x] Missed webhook, by calling `settle`
   - [ ] Amount mismatch, by changing our amount to Paystack's
   - [ ] Ours only, by marking the payment failed
   - [ ] Fee mismatch, by posting a correction

   <details><summary>Answer</summary>

   Only the missed webhook. Paystack says it succeeded for exactly the amount we asked, and `settle` checks all of that again and is safe to call twice. Every other kind means something is wrong that a person must understand first.

   </details>

4. <!-- q: open id="e6e826d0" -->
   We settled mp-50 at 00:01 on 9 December (Lagos). Paystack's `paid_at` for it is 22:59 UTC on 8 December. Why would checking "ours only" against Paystack's 9 December list alone raise a false alarm, and what does the job do instead?

   <details><summary>Answer</summary>

   22:59 UTC on the 8th is 23:59 on the 8th in Lagos, so Paystack's day for it is the 8th, not the 9th. On the 9th's list alone, mp-50 looks like ours only. The job fetched a day either side, so it looks the reference up in the whole window and finds it.

   </details>

5. <!-- q: mcq id="97e73b36" -->
   Why is the comparison written as a plain function, `compare(day, window, ours)`, with no database or Paystack inside it?

   - [x] So it can be tested with small made-up lists, quickly and exactly
   - [ ] Because async functions can't use a `HashMap`
   - [ ] So Paystack can call it directly
   - [ ] Because apalis only runs plain functions

   <details><summary>Answer</summary>

   The comparison is where the rules live. As a plain function, a test can hand it five made-up payments and check every kind comes out right, with no network and no database.

   </details>

6. <!-- q: open id="2a947099" -->
   A person fixes the cause of an amount mismatch on 9 December and runs that day again from the admin route. Why doesn't the second run add a second report for the same day?

   <details><summary>Answer</summary>

   `reconciliation_reports` has `day` as its primary key, and `save_report` is an `INSERT ... ON CONFLICT (day) DO UPDATE`. Running a day again replaces its report, so the latest run is the one shown. (The rerun queues as a new job — its `due` is the click's second — but it writes to the same day's row.)

   </details>

## Practice
<!-- bite: a98db4f0-2016-4194-b433-536a57d7b027 -->

1. Add `list_successful`, `reconcile.rs` and the report table.
2. Write a test for `compare` with the five payments from question 2, plus one payment at 23:30 UTC that belongs to the next day.
3. With Paystack's test keys, pay for an order with your webhook URL switched off, then run reconciliation for that day.

**Done when** the test sorts all six correctly; the payment with no webhook is settled by the reconciliation run and gets a capture movement; the saved report shows `fixed: 1` and no problems; and running the day again replaces the report instead of adding one.

## Before moving on
<!-- bite: 681cb0b9-9ae1-4848-a780-a725d65a109a -->

Every morning at 06:30, Lagos time, Mama Put compares its books with Paystack's, fixes the one kind of difference that's safe to fix, and tells a person about the rest. Together with the ledger, that's a payment system an accountant can trust.

That's the end of the payments lessons. And now the menu worry: every time someone opens the app, we ask Postgres for the menu, the same menu, hundreds of times a minute at lunch, though Mama changes it maybe twice a day. Asking the database the same question again and again, when the answer barely changes, is the job a **cache** is made for.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]]. What to cache and how stale is fine, a cache-aside helper, and caching at the right layer.

## Related
<!-- bite: dbfc883d-e77f-4da0-9e45-c08fb58774c6 -->

- [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]]: reconciling against a provider's report, built from scratch
- [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]]: the timetable this job runs on
- [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-4|Previous: Payments and Webhooks 4]]

## About this lesson
<!-- bite: 57a43e39-0b8d-4da1-adf9-af912e708ec9 -->

- **Not run yet:** written from the [[backend/frameworks/express/05-what-real-products-need/043-payments-and-webhooks-5|Express version]] in Rust on 2026-12-12, without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 48, part 5 of 5 on payments and webhooks, in [[backend/frameworks/axum/index|Axum]]. Covers reconciliation against Paystack's transaction list with a paging `list_successful`, Lagos days against UTC times through jiff, sorting differences into kinds with their own fixes in a plain tested `compare`, settling missed webhooks automatically, the ours-only check across a three-day window with a confirm verify, ledger book checks (unbalanced, uncaptured, stuck refunds), a daily report upserted by day, an apalis timetable job at 06:30 Lagos with an admin rerun route, and problem mail to an optional accounts address. Migration `0012b` sits between `0012a` and `0013` until the subject's migrations are renumbered together.
- **Written:** added on 2026-12-10 as a stub from the missing Mama Put steps; written 2026-12-12 from the Express version, adapted to Axum's state after [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]] (an apalis-cron timetable adding keyed jobs and an admin rerun instead of Express's planner with missed-day catch-up; a collecting paging loop instead of an async generator).