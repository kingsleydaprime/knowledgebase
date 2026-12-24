---
id: 6ec8fb41-0f5e-4841-bdba-fb05a4094d07
---

# Payments and Webhooks 5: Reconciling with Paystack Every Morning

**Reconciliation is comparing your own record of money with someone else's record of the same money, line by line, and explaining every difference.**

## Before you start
<!-- bite: c1efaccd-e1af-4f57-bfaf-2c03f1d5962d -->

You should have the ledger and refunds from [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Payments and Webhooks 4]], and `scheduled_runs`, `OncePerSlot` and the planner from [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Background Jobs and Queues 3]].

After this lesson you will be able to:

1. Fetch one Lagos day of successful payments from Paystack, page by page.
2. Compare them with our payments and ledger, and sort every difference into a kind with its own fix.
3. Fix what's safe to fix automatically, and tell a person about the rest, every morning.

## What reconciliation is
<!-- bite: a42267bb-6b60-4bfb-9f86-3e83a0866e59 -->

Our ledger balances. But a ledger can balance perfectly and still be wrong, if a payment happened that it never heard about. How do we find out what we don't know? Your books can only be checked against themselves; reconciliation checks them against the outside world. Banks, shops and payment companies all do it daily, because a difference found the next morning is a small problem, and one found at the end of the year is a big one.

This is part 5, the last of the payments lessons. Part 4 made our books balance. This part checks they're *true*.

## Where we stopped
<!-- bite: e30da6f3-97de-4a8c-9fbe-5ea451c563c2 -->

We already have two safety nets for lost webhooks: the verify call after checkout (Payments and Webhooks 2) and the hourly check on payments still `started` (Background Jobs 2). Both start from **our** list: they only ask Paystack about payments we know we started.

Reconciliation starts from **Paystack's** list. It asks: "here is everything you say happened yesterday; does our side agree?" That catches things our own lists can't: an amount Paystack collected that differs from what we asked, a payment we marked as succeeded that Paystack never had, and fees that don't match.

## Think of it like this
<!-- bite: 3630899a-9216-4ef5-bbb7-7bb0374e91b4 -->

At the end of the month, Mama's bank sends a statement. She puts it next to her own sales book and ticks off each line that appears in both. What's left over is what she needs to look at: a deposit she forgot to write down, a payment the bank shows for a different amount, a sale she wrote down that the bank never received.

Each kind of leftover has its own fix. A forgotten deposit, she just writes down. A wrong amount, she takes to the bank.

**Where the picture stops working.** Mama's statement and book cover the same month. Paystack's day and ours don't quite line up: Paystack records times in UTC, Mama's day is in Lagos, and a payment made at 23:59 might reach us at 00:01. Step 2 deals with that.

## Terms used in this lesson
<!-- bite: 5c840b1d-530d-4c0c-9fc4-2f54810d6021 -->

1. **Reconciliation**: This is comparing two records of the same money and explaining every difference.
2. **Matched**: This is a payment both sides agree on: same reference, same amount, both succeeded.
3. **Missed webhook**: This is a payment Paystack says succeeded that we still have as `started`.
4. **Amount mismatch**: This is a payment where Paystack collected a different amount from the one we asked for.
5. **Ours only**: This is a payment we have as succeeded that Paystack has no record of. It should never happen.
6. **Report**: This is the saved result of one day's reconciliation: what matched, what was fixed, and what a person must look at.

## Step 1: Paystack's list
<!-- bite: d9cbfedb-3ee6-40a6-8d11-0b96360533d5 -->

Paystack lists transactions with `GET /transaction`, filtered by status and date, 100 at a time. `PaymentProvider` gets one more method. Here Java parts from the siblings, argued aloud: Express hands back an async generator that fetches the next page only when asked, and Flask a sync generator — both lazy, because their runtimes make laziness cheap. Java's lazy streams over a blocking HTTP client are ceremony (a spliterator, a page-fetching iterator, a resource nobody closes), and the comparison in Step 3 materialises a map by reference anyway. So this subject's client **collects the pages into a `List`** — a Lagos day at Mama Put is a few hundred payments, which fits in memory easily; a business with millions a day would compare page by page instead, and the revisit trigger is named rather than discovered. `payments/SeenTransaction.java`:

```java
package com.mamaput.mamaput.payments;

import java.time.OffsetDateTime;

public record SeenTransaction(String reference, int amountKobo, String currency,
                              Integer feesKobo, OffsetDateTime paidAt) {
}
```

and the method in `PaystackClient`, paging until Paystack's own page count says stop:

```java
    record TransactionData(String reference, int amount, String currency, Integer fees, String paidAt) {
    }

    record ListMeta(int page, int pageCount) {
    }

    record ListResponse(boolean status, List<TransactionData> data, ListMeta meta) {
    }

    @Override
    public List<SeenTransaction> listSuccessful(java.time.LocalDate fromDay, java.time.LocalDate toDay) {
        try {
            List<SeenTransaction> all = new java.util.ArrayList<>();
            for (int page = 1; ; page++) {
                final int pageNumber = page;
                ListResponse body = restClient.get()
                        .uri(uriBuilder -> uriBuilder
                                .path("/transaction")
                                .queryParam("status", "success")
                                .queryParam("from", fromDay)
                                .queryParam("to", toDay)
                                .queryParam("perPage", 100)
                                .queryParam("page", pageNumber)
                                .build())
                        .retrieve()
                        .body(ListResponse.class);
                if (body == null || body.data() == null || body.meta() == null) {
                    throw new UpstreamException("payment-provider-bad-response");
                }
                for (TransactionData transaction : body.data()) {
                    all.add(new SeenTransaction(transaction.reference(), transaction.amount(),
                            transaction.currency(), transaction.fees(),
                            OffsetDateTime.parse(transaction.paidAt())));
                }
                if (page >= body.meta().pageCount()) {
                    return all;
                }
            }
        } catch (ProviderRefusedException | UpstreamException ex) {
            throw ex;
        } catch (ResourceAccessException | RestClientResponseException ex) {
            throw new UpstreamException("payment-provider-error");
        }
    }
```

Every page's shape is checked, so a change in Paystack's answer fails loudly instead of quietly reconciling against nothing. `perPage` and `page` ride the URI builder as values, never string-built into the URL text.

## Step 2: which day is a payment in?
<!-- bite: 2b40428f-1b65-4877-b912-82d5617f2f11 -->

Paystack's `paid_at` is in UTC. Mama's day is a Lagos day, one hour ahead. A payment at 23:15 UTC on 8 December was made at 00:15 on the 9th in Lagos, so it belongs to the 9th. Background Jobs 3 already bought the vocabulary for this — `ZoneId.of("Africa/Lagos")` over the injected instant, names not offsets — and `payments/Reconciliation.java` spends it as one method:

```java
    static final java.time.ZoneId LAGOS = java.time.ZoneId.of("Africa/Lagos");

    public static java.time.LocalDate lagosDay(java.time.OffsetDateTime paidAt) {
        return paidAt.atZoneSameInstant(LAGOS).toLocalDate();
    }
```

We don't trust Paystack's `from` and `to` to cut the day where we would. So we fetch a day on either side (`day.minusDays(1)` to `day.plusDays(1)`) and keep only what falls on our day, in Lagos time. The fetched window covers three days; the report covers one. Everything fetched, including the extra days, is still kept for lookups, which Step 3 needs.

## Seeing the day window
<!-- bite: 0531b404-e612-42f4-a037-eb72768cadaf -->

Three payments, and which report each belongs to.

![Which day is a payment in? Paystack's paid_at is in UTC: 23:15 UTC on 8 December is 00:15 on 9 December in Lagos, so it belongs to the 9th; 23:30 UTC on 9 December is 00:30 on the 10th; fetch a day either side and keep only the ones whose Lagos date is the day.](../../../images/sb8-day-window.svg)

## Step 3: comparing
<!-- bite: 7a8b25ae-3e26-4845-98a3-8d0c6e14c049 -->

The comparison as a plain function, with no database and no Paystack in it, so it's easy to test — the whole of `payments/Reconciliation.java`'s logic:

```java
package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class Reconciliation {

    public enum ProblemKind {
        THEIRS_UNKNOWN, AMOUNT_MISMATCH, FEE_MISMATCH, OURS_ONLY,
        UNBALANCED_MOVEMENT, SUCCEEDED_WITHOUT_CAPTURE, REFUND_STUCK_SENDING
    }

    public record Problem(ProblemKind kind, String reference, String detail) {
    }

    public record Comparison(List<String> matched, List<SeenTransaction> missedWebhook,
                             List<Problem> problems,
                             Map<String, SeenTransaction> theirsByRef) {
    }

    private Reconciliation() {
    }

    static final java.time.ZoneId LAGOS = java.time.ZoneId.of("Africa/Lagos");

    public static LocalDate lagosDay(OffsetDateTime paidAt) {
        return paidAt.atZoneSameInstant(LAGOS).toLocalDate();
    }

    public static Comparison compare(LocalDate day, List<SeenTransaction> window,
                                     Map<String, Payment> ours) {
        Map<String, SeenTransaction> theirsByRef = new LinkedHashMap<>();
        for (SeenTransaction transaction : window) {
            theirsByRef.put(transaction.reference(), transaction);
        }
        List<String> matched = new ArrayList<>();
        List<SeenTransaction> missedWebhook = new ArrayList<>();
        List<Problem> problems = new ArrayList<>();
        for (SeenTransaction theirs : window) {
            if (!theirs.reference().startsWith("mp-")
                    || !lagosDay(theirs.paidAt()).equals(day)) {
                continue;
            }
            Payment our = ours.get(theirs.reference());
            if (our == null) {
                problems.add(new Problem(ProblemKind.THEIRS_UNKNOWN, theirs.reference(),
                        "Paystack has this payment; we have no row for it"));
            } else if (!"NGN".equals(theirs.currency())
                    || theirs.amountKobo() != our.amountKobo()) {
                problems.add(new Problem(ProblemKind.AMOUNT_MISMATCH, theirs.reference(),
                        "asked " + our.amountKobo() + " kobo, collected "
                                + theirs.amountKobo() + " kobo"));
            } else if (our.status() != PaymentStatus.SUCCEEDED) {
                missedWebhook.add(theirs);
            } else if (!java.util.Objects.equals(our.feesKobo(), theirs.feesKobo())) {
                problems.add(new Problem(ProblemKind.FEE_MISMATCH, theirs.reference(),
                        "we recorded fee " + our.feesKobo() + ", Paystack took "
                                + theirs.feesKobo()));
            } else {
                matched.add(theirs.reference());
            }
        }
        return new Comparison(matched, missedWebhook, problems, theirsByRef);
    }
}
```

`ours` holds our payments for the window's references plus every payment we settled that day (Step 4's repository method assembles it). The `mp-` check skips anything on Mama's Paystack account that this app didn't start (a payment link Mama sent by hand, say).

## Step 3: the other direction
<!-- bite: e4202d54-a1ec-4267-9b1b-33f80f831b6f -->

That loop starts from Paystack's day. The last check goes the other way: every payment *we* settled that Lagos day must be somewhere in Paystack's window. It lives in the processor (Step 5), because it needs one more ingredient the pure function must not have — a live `verify` call:

```java
        for (Payment our : oursList) {
            if (our.status() == PaymentStatus.SUCCEEDED
                    && !comparison.theirsByRef().containsKey(our.reference())) {
                boolean confirmed = false;
                try {
                    SeenPayment seen = provider.verify(our.reference());
                    confirmed = seen.succeeded() && "NGN".equals(seen.currency())
                            && seen.amountKobo() == our.amountKobo();
                } catch (UpstreamException ex) {
                    LOGGER.log(Level.WARNING, "ours-only re-verify failed for {0}",
                            our.reference());
                }
                if (confirmed) {
                    matched++;   // Paystack's list was simply late; the verify answer is the truth
                } else {
                    problems.add(new Problem(ProblemKind.OURS_ONLY, our.reference(),
                            "we settled this payment; Paystack has no record of it"));
                }
            }
        }
```

The lookup uses the whole three-day window, not just the day. A payment Paystack timed at 23:59 on the 8th that we settled at 00:01 on the 9th is on Paystack's list for the 8th; looking only at the 9th, it would look like it was ours only.

**Ours only** is the most serious line in any report. It means we cooked and handed over food for money that never arrived: a forged webhook getting past the signature check, a bug that marks payments paid, or someone editing the database. Before raising the alarm, the job asks once more with `provider.verify(reference)`, in case Paystack's list was simply late — and only a verify that itself says success, NGN, and the exact amount counts as confirmation. Everything else stays a problem for a person.

## Seeing a reconciliation
<!-- bite: 55a66bb4-f419-40fa-bc24-493e8662ca51 -->

One day, five payments, four kinds of answer.

![Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but is still started here, a lost webhook, so it is settled now; mp-44 collected 200000 kobo where we asked 250000, so a person is told; mp-45 is paid here but Paystack has no record, the most serious line.](../../../images/sb8-reconcile.svg)

## Step 4: fixing what's safe to fix
<!-- bite: 2996d2a5-ba2e-4697-9593-b215e8c91f8d -->

Each kind of difference has its own fix, and only one of them is safe for a machine:

1. **Matched**: nothing to do.
2. **Missed webhook**: settle it now. Paystack says it succeeded, the amount is what we asked, and `settle` is safe to call any number of times. This is the third door into the same room, after the webhook and the verify call.
3. **Amount or fee mismatch**: a person looks. Something sent the wrong amount, or Paystack's fee isn't what it reported. A machine shouldn't guess which side is right.
4. **Theirs unknown**: a payment with our `mp-` prefix that we have no row for. A person looks.
5. **Ours only**: alert at once.

Then the checks on our own books, from part 4 — `unbalancedMovements()` and `succeededWithoutCapture()` joined the `Ledger` door in that lesson for exactly this moment, and the refunds table gains its morning query in this one (`sendingOlderThan(60)`: refunds still in `sending` an hour on, nobody having answered). Each adds its rows to `problems` under its own kind. The repository method the processor assembles `ours` from joins `PaymentsRepository` here — PostgreSQL and twin alike (the twin scans its map; the empty-references guard is SQL's, stated so the twin and the twin-of-the-twin agree) — with the settled-that-day range spelled the Background Jobs 3 way:

```java
    @Override
    public List<Payment> forReconciliation(java.time.LocalDate day, List<String> references) {
        Map<String, Payment> byReference = new java.util.LinkedHashMap<>();
        if (!references.isEmpty()) {   // IN (:references) with no values is not a query Postgres accepts
            jdbc.query("SELECT * FROM payments WHERE reference IN (:references)",
                    Map.of("references", references), ROW_MAPPER)
                    .forEach(payment -> byReference.put(payment.reference(), payment));
        }
        jdbc.query("SELECT * FROM payments WHERE status = 'succeeded' "
                        + "AND settled_at >= (CAST(:day AS date)::timestamp AT TIME ZONE 'Africa/Lagos') "
                        + "AND settled_at < ((CAST(:day AS date) + 1)::timestamp AT TIME ZONE 'Africa/Lagos')",
                Map.of("day", day), ROW_MAPPER)
                .forEach(payment -> byReference.put(payment.reference(), payment));
        return List.copyOf(byReference.values());
    }
```

## Worked example 1: 9 December, five references, four answers
<!-- bite: 9662f301-2e6f-44de-92b2-2c914f0d0234 -->

For 9 December, Paystack lists mp-41 (300,000 kobo), mp-42 (150,000), mp-43 (450,000) and mp-44 (200,000). Our side has mp-41 and mp-42 succeeded with those amounts, mp-43 `started` for 450,000, mp-44 `started` for 250,000, and mp-45 succeeded for 120,000.

| Reference | Theirs | Ours | Kind |
|---|---|---|---|
| mp-41 | 300,000 succeeded | 300,000 succeeded, fee agrees | **matched** |
| mp-42 | 150,000 succeeded | 150,000 succeeded, fee agrees | **matched** |
| mp-43 | 450,000 succeeded | 450,000, still `started` | **missed webhook** — settle now |
| mp-44 | 200,000 succeeded | 250,000 asked | **amount mismatch** — a person |
| mp-45 | not listed | 120,000 succeeded | **ours only** after re-verify fails to confirm |

Counts for the report: matched **2**, fixed **1** (mp-43 through the same `settle`, capture posted by part 4's machinery), problems **2** before the book checks. One more line walks the day boundary: a sixth payment at `2026-12-09T23:30:00Z` is 00:30 Lagos on the 10th, so it belongs to the 10th's report — fetched in the window, filtered out of the 9th.

## Step 5: the report
<!-- bite: 4fe1301f-08cf-4efd-9081-82dd0a35971d -->

Flyway's next number is **V017** — `src/main/resources/db/migration/V017__reconciliation_reports.sql`:

```sql
CREATE TABLE reconciliation_reports (
  day         date        PRIMARY KEY,         -- a Lagos day
  matched     integer     NOT NULL,
  fixed       integer     NOT NULL,            -- missed webhooks settled by this run
  problems    jsonb       NOT NULL,            -- [] on a good day
  finished_at timestamptz NOT NULL DEFAULT now()
);
```

`payments/ReconciliationReports.java`, with the PostgreSQL twin upserting on the day — running a day again replaces its report, which matters because a person who fixes a mismatch will want to run the day again and see it clean. The problems ride as one `jsonb` array written by the same `ObjectMapper` every other payload uses; the `Problem` record (kind, reference, detail) is the stored shape, read back with a `TypeReference`:

```java
package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Optional;

public interface ReconciliationReports {

    record Report(LocalDate day, int matched, int fixed,
                  List<Reconciliation.Problem> problems, OffsetDateTime finishedAt) {
    }

    void save(Report report);

    Optional<Report> findByDay(LocalDate day);
}
```

```java
package com.mamaput.mamaput.payments;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.sql.Date;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgReconciliationReports implements ReconciliationReports {

    private static final TypeReference<List<Reconciliation.Problem>> PROBLEMS_TYPE =
            new TypeReference<>() {
            };

    private final NamedParameterJdbcTemplate jdbc;
    private final ObjectMapper objectMapper;

    public PgReconciliationReports(NamedParameterJdbcTemplate jdbc, ObjectMapper objectMapper) {
        this.jdbc = jdbc;
        this.objectMapper = objectMapper;
    }

    @Override
    public void save(Report report) {
        String problemsJson;
        try {
            problemsJson = objectMapper.writeValueAsString(report.problems());
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("reconciliation problems unserialisable", ex);
        }
        jdbc.update(
                "INSERT INTO reconciliation_reports (day, matched, fixed, problems) "
                        + "VALUES (:day, :matched, :fixed, CAST(:problems AS jsonb)) "
                        + "ON CONFLICT (day) DO UPDATE SET matched = EXCLUDED.matched, "
                        + "fixed = EXCLUDED.fixed, problems = EXCLUDED.problems, "
                        + "finished_at = now()",
                Map.of("day", report.day(), "matched", report.matched(),
                        "fixed", report.fixed(), "problems", problemsJson));
    }

    @Override
    public Optional<Report> findByDay(LocalDate day) {
        List<Report> found = jdbc.query(
                "SELECT day, matched, fixed, problems, finished_at "
                        + "FROM reconciliation_reports WHERE day = :day",
                Map.of("day", day),
                (rs, rowNum) -> {
                    try {
                        return new Report(rs.getObject("day", LocalDate.class),
                                rs.getInt("matched"), rs.getInt("fixed"),
                                objectMapper.readValue(rs.getString("problems"), PROBLEMS_TYPE),
                                rs.getObject("finished_at", OffsetDateTime.class));
                    } catch (JsonProcessingException ex) {
                        throw new IllegalStateException("stored reconciliation unreadable", ex);
                    }
                });
        return found.isEmpty() ? Optional.empty() : Optional.of(found.get(0));
    }
}
```

(The unused `java.sql.Date` import a careful reader spots is not printed in the real file — the day binds as `LocalDate` and reads back as one. The in-memory twin keeps reports in a synchronized map keyed by day, same upsert-by-put semantics.)

The job, in `Processors` — which by now gains `Ledger`, `RefundsRepository`, `ReconciliationReports` and the summary address by constructor injection, appended after part 4's additions (this subject's tool-belt class, built once per composition root, exactly as Background Jobs 1 framed it). The run itself goes through Background Jobs 3's slot claim, which is the whole point of that machinery arriving before this lesson:

```java
    public String reconcilePayments(Job job) throws Exception {
        String dayText = objectMapper.readTree(job.payloadJson()).get("day").asText();
        return OncePerSlot.run(runs, "reconcile-payments", dayText,
                PgScheduledRuns.workerName(),
                () -> reconcileDay(java.time.LocalDate.parse(dayText)));
    }

    private String reconcileDay(java.time.LocalDate day) {
        var window = provider.listSuccessful(day.minusDays(1), day.plusDays(1));
        List<Payment> oursList = payments.forReconciliation(day,
                window.stream().map(SeenTransaction::reference).toList());
        Map<String, Payment> ours = new java.util.LinkedHashMap<>();
        oursList.forEach(payment -> ours.put(payment.reference(), payment));

        var comparison = Reconciliation.compare(day, window, ours);
        List<Reconciliation.Problem> problems = new java.util.ArrayList<>(comparison.problems());
        int matched = comparison.matched().size();
        int fixed = 0;
        for (SeenTransaction missed : comparison.missedWebhook()) {
            paymentsService.settle(missed.reference(), new SeenPayment(true,
                    missed.amountKobo(), missed.currency(), missed.feesKobo()));
            fixed++;
        }
        // Step 3's other direction: ours-only, re-verified before it may alarm (body above).
        // ...re-verify loop adds to problems and matched...

        ledger.unbalancedMovements().forEach(id -> problems.add(new Reconciliation.Problem(
                Reconciliation.ProblemKind.UNBALANCED_MOVEMENT, String.valueOf(id),
                "ledger movement " + id + " does not add up to zero")));
        ledger.succeededWithoutCapture().forEach(reference -> problems.add(
                new Reconciliation.Problem(
                        Reconciliation.ProblemKind.SUCCEEDED_WITHOUT_CAPTURE, reference,
                        "succeeded payment with no capture movement")));
        refunds.sendingOlderThan(60).forEach(id -> problems.add(new Reconciliation.Problem(
                Reconciliation.ProblemKind.REFUND_STUCK_SENDING, String.valueOf(id),
                "refund " + id + " has had no answer from Paystack for over an hour")));

        reports.save(new ReconciliationReports.Report(day, matched, fixed,
                List.copyOf(problems), null));
        if (!problems.isEmpty()) {
            LOGGER.log(Level.WARNING, "reconciliation for {0} found {1} problems",
                    new Object[]{day, problems.size()});
            String lines = problems.stream()
                    .map(problem -> problem.kind() + ": " + problem.detail())
                    .collect(java.util.stream.Collectors.joining("\n"));
            mailer.send(accountsEmail, "Mama Put: " + problems.size()
                    + " payment problems on " + day, lines);
        }
        return "matched=" + matched + ",fixed=" + fixed + ",problems=" + problems.size();
    }
```

(`reports.save` overwrites `finishedAt` with the database's `now()` whatever the record carries — the `null` above is the honest placeholder for "the row will say". The `sendingOlderThan(int minutes)` query joins `RefundsRepository` in this lesson, twin included, in the same shape as `requestedOlderThan` from part 4.)

## Step 5: running it every morning
<!-- bite: b78784a1-3974-4321-84a3-228424c1fb62 -->

Reconciliation is a daily job where each day is its own report, which is exactly the `EVERY` policy from Background Jobs 3. So it joins the same planner — one line in `SCHEDULES`, half an hour after the summary so that late-night webhooks and Paystack's own settling have had time to land (a payment made at 23:58 may be retried for a while; a few hours' gap means the report shows real problems, not ones that would have fixed themselves by breakfast):

```java
    public static final java.util.List<Schedule> SCHEDULES = java.util.List.of(
            new Schedule("daily-summary", 6, 0, CatchUp.EVERY),
            new Schedule("reconcile-payments", 6, 30, CatchUp.EVERY));
```

with the worker's kind table gaining `"reconcile-payments"` at concurrency 1 and `runOne`'s switch its case, and the `Jobs` door gaining `reconcileDay(LocalDate day)` (kind `reconcile-payments`, payload `{"day":"..."}`, dedupe key `reconcile-payments-<day>`) for the staff rerun below. Retiring the 06:30 run later is deleting its line, exactly as Background Jobs 3 taught for schedules.

Two admin routes, new this lesson in `payments/ReconciliationController.java`, behind the same `JOBS_READ` permission Background Jobs 2 and 3 already argued for — schedules, queues and morning money reports are one staff-operations question, and minting `payments:read` for a second look at the same screens would be a second action for the same pair of eyes. (The money-*moving* action from part 4 stays separate on purpose: reading a report and sending money back are not the same trust.)

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.jobs.Jobs;
import com.mamaput.mamaput.shared.Envelope;
import java.time.LocalDate;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ReconciliationController {

    public record Queued(LocalDate day, String status) {
    }

    private final ReconciliationReports reports;
    private final Jobs jobs;

    public ReconciliationController(ReconciliationReports reports, Jobs jobs) {
        this.reports = reports;
        this.jobs = jobs;
    }

    @GetMapping("/admin/reconciliations/{day}")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<ReconciliationReports.Report> byDay(
            AuthUser currentUser,
            @PathVariable @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate day) {
        return new Envelope<>(reports.findByDay(day)
                .orElseThrow(() -> new ReconciliationNotFoundException(day)), null);
    }

    @PostMapping("/admin/reconciliations/{day}")
    @RequiresPermission(Action.JOBS_READ)
    public ResponseEntity<Envelope<Queued>> rerun(
            AuthUser currentUser,
            @PathVariable @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate day) {
        jobs.reconcileDay(day);
        return ResponseEntity.status(202)
                .body(new Envelope<>(new Queued(day, "queued"), null));
    }
}
```

with `ReconciliationNotFoundException` in the established shape (kind `NOT_FOUND`, code `reconciliation-not-found`, "No reconciliation report for <day> yet."). The rerun enqueues through the door under the planner's own dedupe key, so the button and the 06:30 tick can never queue the day twice at once — and the slot claim decides any remaining race at run time, as Background Jobs 3 promised.

The pin moves again, derived in the open: **45 + 2 (the report read and the rerun) = 47**, permission set 24 → 26 — 14 public + 7 login + 26 permission now. The contract test moves in the same change:

```java
        assertEquals(47, countOperations(document));   // 45 (refunds) + 2 reconciliation operations
```

## The Java in this lesson
<!-- bite: abc4886d-8a35-41c1-8219-0e3c607d6eae -->

1. **`atZoneSameInstant(LAGOS)`**: An `OffsetDateTime` already knows its offset; converting the *instant* through the named zone is what makes a UTC timestamp land on its Lagos date. The offset-only shortcut (`plusHours(1)`) goes stale the day a zone's rules change — Background Jobs 3's argument, spent again.
2. **`Collectors.joining("\n")` on problem details**: The report's problems are records with a pre-rendered `detail`, so the email, the stored row and the admin answer are three spellings of one list — written once, in `compare`, never re-derived per surface.
3. **`IN (:references)` with a named `List` parameter**: `NamedParameterJdbcTemplate` expands the collection, Background Jobs 1's claim query habit — with the empty-list guard printed, because expansion of nothing is not a query Postgres accepts.
4. **`ON CONFLICT (day) DO UPDATE`**: The report table's primary key is the day, so a rerun replaces rather than duplicates. Storage shaping the rerun button's semantics, in one clause.
5. **`OncePerSlot.run(...)` around the whole day**: The slot claim from Background Jobs 3 is reused unmodified — wake with the planner, arbitrate in Postgres. A reconciliation that runs twice would settle missed webhooks twice into the same no-op and save the same report, but "harmless" is not "free", and the claim costs one row.
6. **`@PathVariable @DateTimeFormat(iso = DATE) LocalDate`**: MVC converts the path segment to a `LocalDate` at the door, so a bodyless POST rerun needs no parsing code and a malformed day is a door refusal, not a service surprise.

## Your project so far
<!-- bite: 5bb4669b-2fb2-4b84-bcba-e0b1dbf0873e -->

```text
mama-put/
├── src/main/resources/db/migration/
│   └── V017__reconciliation_reports.sql ← NEW: one report per Lagos day
└── src/main/java/com/mamaput/mamaput/
    ├── payments/
    │   ├── SeenTransaction.java        ← NEW: reference, amount, currency, fee, paidAt
    │   ├── PaymentProvider.java        ← + listSuccessful(fromDay, toDay), pages collected
    │   ├── PaystackClient.java         ← pages of 100 until pageCount, shape checked per page
    │   ├── Reconciliation.java         ← NEW: lagosDay, compare (plain function), Problem kinds
    │   ├── PaymentsRepository.java     ← + forReconciliation(day, references)
    │   ├── PgPaymentsRepository.java   ← window refs + settled-that-day, merged by reference
    │   ├── ReconciliationReports.java  ← NEW: save (upsert by day), findByDay
    │   ├── PgReconciliationReports.java← NEW @Profile("postgres"): problems as one jsonb array
    │   ├── ReconciliationController.java ← NEW: GET + POST /admin/reconciliations/{day} (pin 47)
    │   ├── ReconciliationNotFoundException.java ← NEW
    │   └── RefundsRepository.java      ← + sendingOlderThan(minutes) for the stuck list
    └── jobs/
        ├── Planner.java                ← SCHEDULES gains reconcile-payments 06:30 EVERY
        ├── Jobs.java                   ← + reconcileDay(day)
        ├── Processors.java             ← + reconcilePayments through OncePerSlot; books checked
        └── WorkerLoop.java             ← kind table gains "reconcile-payments" (concurrency 1)
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 8ca747a0-1baf-4db7-bdd9-d3d214dda369 -->

1. **Reconciling only from your own list.** You'll never find what you don't know about. Start from the provider's list too.
2. **Cutting the day in UTC.** Lagos is an hour ahead, so an hour of payments lands on the wrong day. Convert with the zone's name.
3. **Looking for "ours only" in one day of their list.** Payments near midnight sit on the other day. Look in the whole window.
4. **Letting the machine fix mismatches.** Only a missed webhook is safe to fix automatically, because `settle` checks everything. The rest need a person.
5. **A report nobody reads.** Send the problems to a person, and alert when a day has none saved at all.
6. **Comparing fees by calculating them.** Compare the fee we recorded with the fee the provider's list reports — a calculated expectation is a second opinion nobody paid.

## Check your understanding
<!-- bite: b6ab4b53-e951-4f89-b4ba-4c537ca9b8a6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6b6f2917" -->
   Paystack lists a payment with `paid_at` `2026-12-09T23:30:00Z`. Which Lagos day's report does it belong to?

   - [x] 10 December
   - [ ] 9 December
   - [ ] Both, because it's near midnight
   - [ ] Neither, because it's in UTC

   <details><summary>Answer</summary>

   10 December. Lagos is one hour ahead of UTC, so 23:30 UTC on the 9th is 00:30 on the 10th in Lagos.

   </details>

2. <!-- q: open id="feb13a58" -->
   For 9 December, Paystack lists mp-41 (300,000 kobo), mp-42 (150,000), mp-43 (450,000) and mp-44 (200,000). Our side has mp-41 and mp-42 succeeded with those amounts, mp-43 `started` for 450,000, mp-44 `started` for 250,000, and mp-45 succeeded for 120,000. Sort each reference into a kind.

   <details><summary>Answer</summary>

   mp-41 and mp-42: matched. mp-43: missed webhook (Paystack has it, the amount matches, ours is still `started`). mp-44: amount mismatch (collected 200,000, we asked 250,000). mp-45: ours only after the re-verify fails to confirm it (we have it succeeded, Paystack has no record).

   </details>

3. <!-- q: mcq id="69988854" -->
   Which kind does the job fix by itself?

   - [x] Missed webhook, by calling `settle`
   - [ ] Amount mismatch, by changing our amount to Paystack's
   - [ ] Ours only, by marking the payment failed
   - [ ] Fee mismatch, by posting a correction

   <details><summary>Answer</summary>

   Only the missed webhook. Paystack says it succeeded for exactly the amount we asked, and `settle` checks all of that again and is safe to call twice. Every other kind means something is wrong that a person must understand first.

   </details>

4. <!-- q: open id="a681a3ab" -->
   We settled mp-50 at 00:01 on 9 December (Lagos). Paystack's `paid_at` for it is 22:59 UTC on 8 December. Why would checking "ours only" against Paystack's 9 December list alone raise a false alarm, and what does the job do instead?

   <details><summary>Answer</summary>

   22:59 UTC on the 8th is 23:59 on the 8th in Lagos, so Paystack's day for it is the 8th, not the 9th. On the 9th's list alone, mp-50 looks like ours only. The job fetched a day either side, so it looks the reference up in the whole window (`theirsByRef`) and finds it — and if even the window misses it, it re-verifies live before alarming.

   </details>

5. <!-- q: mcq id="79903501" -->
   Why is the comparison written as a plain function, `compare(day, window, ours)`, with no database or Paystack inside it?

   - [x] So it can be tested with small made-up lists, quickly and exactly
   - [ ] Because `RestClient` can't return lists
   - [ ] So Paystack can call it directly
   - [ ] Because the worker only runs plain functions

   <details><summary>Answer</summary>

   The comparison is where the rules live. As a plain function, a test can hand it five made-up payments and check every kind comes out right, with no network and no database.

   </details>

6. <!-- q: open id="30d5d1a7" -->
   A person fixes the cause of an amount mismatch on 9 December and presses rerun. Why doesn't the second run add a second report for the same day?

   <details><summary>Answer</summary>

   `reconciliation_reports` has `day` as its primary key, and `save` is an `INSERT ... ON CONFLICT (day) DO UPDATE`. Running a day again replaces its report, so the latest run is the one `GET /admin/reconciliations/{day}` shows.

   </details>

## Check your understanding: worked problems
<!-- bite: df83c791-ce78-4099-a94e-5e9a32742b32 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="e799eab0" answer="3" -->
   Paystack lists 250 successful transactions in the three-day window, 100 per page. How many `GET /transaction` calls does `listSuccessful` make?

   <details><summary>Answer</summary>

   Pages of 100, 100 and 50: page 1, page 2, page 3 — page 3 reaches `pageCount`, so the loop returns without a fourth call. **3**.

   </details>

2. <!-- q: exact id="3dfb85d9" answer="2" -->
   On one day: 40 payments on Paystack's list, all ours and all succeeded with fees agreeing, except 2 that we still hold as `started` with matching amounts. The run settles those 2. What does the saved report say for `fixed`?

   <details><summary>Answer</summary>

   Matched is 38; the 2 are missed webhooks, each settled through `settle` and counted in `fixed`: **2**.

   </details>

3. <!-- q: mcq id="261a655f" -->
   A payment's `paidAt` is `2026-12-09T22:59:00Z`. Which Lagos day's report owns it?

   - [x] 9 December — 23:59 in Lagos on the 9th
   - [ ] 8 December
   - [ ] 10 December
   - [ ] Whichever day we run the job on

   <details><summary>Answer</summary>

   9 December. One hour ahead of UTC puts 22:59Z at 23:59 Lagos the same day — the last minute that still belongs to the 9th.

   </details>

4. <!-- q: open id="ec025307" -->
   The book checks find one unbalanced movement, one succeeded payment with no capture, and two refunds stuck in `sending`. The provider comparison is clean. What does the morning mail say, and to whom?

   <details><summary>Answer</summary>

   Four problem lines — one `UNBALANCED_MOVEMENT`, one `SUCCEEDED_WITHOUT_CAPTURE`, two `REFUND_STUCK_SENDING` — mailed to the summary address (the same staff inbox the daily summary uses), because a clean provider comparison with dirty books is still a person-shaped problem.

   </details>

## Practice
<!-- bite: 28dfde5e-4a83-46f1-bcd1-ec2f40470443 -->

1. Add `listSuccessful`, `Reconciliation.compare` with its morning queries, and the report table.
2. Write a test for `compare` with the five payments from question 2, plus one payment at 23:30 UTC that belongs to the next day.
3. With Paystack's test keys, pay for an order with your webhook URL switched off, then run reconciliation for that day (the rerun route or the planner).

**Done when** the test sorts all six correctly; the payment with no webhook is settled by the reconciliation run and gets a capture movement; the saved report shows `fixed: 1` and no problems; running the day again replaces the report instead of adding one; and a forced provider outage leaves the day unreported and the slot unclaimed-failed rather than half-saved.

## Tradeoffs and limits
<!-- bite: 6d7ebeb9-ff5a-451f-a18c-19d4676f528e -->

- **The whole three-day window is held in memory.** Right at Mama Put's scale; named as the paging revisit trigger in Step 1 rather than hidden. The comparison needs the map anyway, so the list is not wasted work — it is the map's source.
- **Only missed webhooks self-heal.** Every other kind waits for a person, including a fee mismatch that is probably a price change. That wait is the design: the alternative is a machine guessing which side of someone else's money is right.
- **The rerun is enqueue-and-trust.** `POST` answers 202 and the report updates whenever the worker next claims the slot; there is no synchronous "run it now in this request", because a day's reconciliation makes a dozen provider calls and belongs in the worker that already owns them.
- **`JOBS_READ` now covers money reports.** The sharing was argued in Step 5; the cost is that a future split of read permissions must touch one annotation in one controller, which is the cheapest possible place for that decision to live.

## Before moving on
<!-- bite: d9f78cac-7f10-4e18-9179-d26e7bca85e1 -->

Every morning at 06:30, Lagos time, Mama Put compares its books with Paystack's, fixes the one kind of difference that's safe to fix, and tells a person about the rest. Together with the ledger, that's a payment system an accountant can trust.

That's the end of the payments lessons. And Redis is still not running — this subject's queue is Postgres, so no cache has had anywhere to live yet. It's very good at one more thing. Every time someone opens the app, we ask Postgres for the menu, the same menu, hundreds of times a minute at lunch, though Mama changes it maybe twice a day. Asking the database the same question again and again, when the answer barely changes, is the job a **cache** is made for.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]]. What to cache and how stale is fine, a first Redis for copies, a cache-aside helper, and caching at the right layer.

## Related
<!-- bite: b1e0e98c-4ff4-4677-8c82-e57021c4308b -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Previous: Payments and Webhooks 4]] — the ledger and refunds being checked here
- [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Background Jobs and Queues 3]] — the planner and `OncePerSlot` this job runs on

## About this lesson
<!-- bite: d6cd13b9-ef71-4c1d-87e9-4bf935afadc4 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/043-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]]. Written from that lesson in Spring idiom (the provider's pages collected into a `List` by the synchronous client instead of the siblings' generators, argued aloud with the memory revisit named; Lagos days by `atZoneSameInstant` through the named zone, Background Jobs 3's habit; the comparison as a plain static function over records, the ours-only re-verify kept in the processor where the provider call belongs; the report upserted by day with problems as one `jsonb` array; the morning run riding the planner's `EVERY` policy and `OncePerSlot` unmodified; both admin routes behind the existing `JOBS_READ`, argued against a new payments-read action), against the post-Payments-4 state (pin 45 → 47 = 14 public + 7 login + 26 permission), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the Lagos window (23:30Z → next day, 22:59Z → same day), the five-reference sorting (2 matched, 1 fixed, amount-mismatch and ours-only reported) and the page counts (250 at 100 a page = 3 calls) were modelled in the batch diagram script (`scripts/diagrams/spring_batch8.py`, asserted before drawing) — but no Maven resolution, no provider paging call, no `OffsetDateTime.parse` binding through the client, no planner tick for the new schedule and no HTTP answer was observed, there being no Spring jars locally and no network installs; the URI-builder lambda binding, named-list expansion in `IN (:references)` with its empty guard, `CAST(:day AS date)` through the template and `@DateTimeFormat` path conversion head this batch's live-check list. Lessons pin `postgres:17`; the `V017` report upsert and the day-range and capture-check SQL were exercised verbatim on a labelled scratch `postgres:16-alpine`.
- **Level:** Advanced. Lesson 45, part 5 of 5 on payments (numbering continues the payments arc across the jobs lessons), in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers reconciliation against Paystack's transaction list with pages collected, Lagos days against UTC times over a three-day window, sorting differences into kinds with their own fixes, settling missed webhooks automatically, re-verifying ours-only before alarming, the three book checks, and a daily report run once per Lagos day by the planner.
