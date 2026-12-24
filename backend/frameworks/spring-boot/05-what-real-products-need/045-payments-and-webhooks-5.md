---
id: 6ec8fb41-0f5e-4841-bdba-fb05a4094d07
---

# Payments and Webhooks 5: Reconciling with Paystack Every Morning

**Reconciling means putting two lists of the same money next to each other, and explaining every difference.**

## Before you start
<!-- bite: c1efaccd-e1af-4f57-bfaf-2c03f1d5962d -->

You should have the ledger from [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Payments and Webhooks 4]] and the timetable from [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Background Jobs 3]].

After this lesson you will be able to:

1. Compare your payments for one day with Paystack's list.
2. Decide which differences a program may fix, and which need a person.
3. Run a day again when somebody has fixed something.

## What reconciliation is
<!-- bite: a42267bb-6b60-4bfb-9f86-3e83a0866e59 -->

Our ledger adds up to zero. It still can be wrong. If a payment came in that nobody told us about, it's missing on both sides, and the sum doesn't notice.

You can't find that by looking at your own books again. You need a second list from somebody else. Paystack has one. So every morning we put the two next to each other: is everything on both? Are the numbers the same?

Banks and shops do this every day. A difference from yesterday is a small puzzle. A difference from last March is a big one.

## Where we stopped
<!-- bite: e30da6f3-97de-4a8c-9fbe-5ea451c563c2 -->

Once an hour, `CheckPaymentsJob` asks Paystack about payments that aren't finished. But it starts from **our** list. It can only ask about what we know, and it never looks at a payment again that we've counted.

This time we start from **their** list.

## Think of it like this
<!-- bite: 3630899a-9216-4ef5-bbb7-7bb0374e91b4 -->

Mama gets a statement from her bank. She puts it next to her notebook and ticks off every line that's in both.

What's left without a tick? A payment she forgot to write down: she writes it down. One with a different amount: she calls the bank. And one that's only in *her* book: that one scares her. She gave somebody food for money that never came.

**Where the picture stops working.** Her bank and she both live in Lagos, so they agree on what "Tuesday" is. Paystack counts in UTC. Step 2 is about that.

## Terms used in this lesson
<!-- bite: 5c840b1d-530d-4c0c-9fc4-2f54810d6021 -->

1. **Reconciling**: Comparing two lists of the same money, and explaining each difference.
2. **Matched**: On both lists, with the same amount and the same fee.
3. **Page**: A long list comes in pieces. Paystack gives us 100 payments at a time.
4. **Correction**: A movement in the ledger that puts an earlier one right.

## Step 1: their list
<!-- bite: d9cbfedb-3ee6-40a6-8d11-0b96360533d5 -->

`payments/SeenTransaction.java`:

```java
package com.mamaput.mamaput.payments;

import java.time.Instant;

/** One line of the payment company's list. status is their word, like "success". */
public record SeenTransaction(String reference, String status, int amountKobo, String currency, Integer feesKobo,
                              Instant paidAt) {
}
```

A new method in `PaymentProvider`:

```java
    /** Everything they were paid on these days, in their own time zone. Also what went back later. */
    List<SeenTransaction> paidBetween(LocalDate from, LocalDate to);
```

And in `PaystackClient`:

```java
    record ListAnswer(List<ListData> data, ListMeta meta) {
    }

    record ListData(String reference, String status, int amount, String currency, Integer fees,
                    @JsonProperty("paid_at") Instant paidAt) {
    }

    record ListMeta(int pageCount) {
```

```java
    }
```

```java
    @Override
    public List<SeenTransaction> paidBetween(LocalDate from, LocalDate to) {
        List<SeenTransaction> all = new ArrayList<>();
        int pages = 1;
        for (int page = 1; page <= pages; page++) {
            int wanted = page;
            ListAnswer answer = ask(() -> paystack.get()
                    .uri("/transaction?from={from}&to={to}&perPage=100&page={page}", from, to, wanted)
                    .retrieve()
                    .body(ListAnswer.class));
            if (answer == null || answer.data() == null || answer.meta() == null) {
                LOG.warn("Paystack's list has no page {}", page);
                throw new PaymentCompanyException();   // half a list would look like missing money
            }
            for (ListData one : answer.data()) {
                if (one.paidAt() != null && !"failed".equals(one.status())) {
                    all.add(new SeenTransaction(one.reference(), one.status(), one.amount(), one.currency(),
                            one.fees(), one.paidAt()));
                }
            }
            pages = answer.meta().pageCount();
        }
        return all;
    }
```

Two things here are easy to get wrong:

1. **We don't ask for `status=success`.** Paystack could filter for us. But when money goes back, their documentation says the payment becomes `reversed`. With the filter, every refunded payment would be missing from the list, and we'd think that we counted money which never came.
2. **Half a list is worse than none.** If page 3 fails, we stop with an error. Otherwise everything on page 3 would look like missing money.

We keep the whole list in memory. For a few hundred payments a day that's fine. For a million you'd compare page by page.

## Step 2: which day is it?
<!-- bite: 2b40428f-1b65-4877-b912-82d5617f2f11 -->

Somebody pays at 00:15 on the 9th, in Lagos. In UTC it's still 23:15 on the 8th. So Paystack puts the payment on another day than Mama does.

We solve it in two steps:

1. We ask for one day more on both sides: for the 9th, we get the 8th to the 10th.
2. Then we look at `paidAt` ourselves, and count only what was on the 9th **in Lagos**.

The extra days aren't thrown away. Say Ada pays at 23:59 on the 8th, and the webhook reaches us at 00:01 on the 9th. We counted it on the 9th, and they on the 8th. Without the extra day, we'd look for it in vain.

## Seeing the three days
<!-- bite: 0531b404-e612-42f4-a037-eb72768cadaf -->

![We ask Paystack for 8 to 10 December in UTC. The day in Lagos starts at 23:00 UTC on the 8th and ends at 23:00 UTC on the 9th. A payment at 22:59 UTC on the 8th belongs to the 8th. Payments at 23:15 UTC on the 8th and at 12:00 on the 9th belong to the 9th. A payment at 23:30 UTC on the 9th belongs to the 10th.](../../../images/sb8-day-window.svg)

## Step 3: comparing
<!-- bite: 7a8b25ae-3e26-4845-98a3-8d0c6e14c049 -->

`payments/Problem.java`:

```java
package com.mamaput.mamaput.payments;

/** Something that a person must look at. */
public record Problem(String kind, String reference, String detail) {
}
```

`payments/Comparison.java`:

```java
package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Our books next to Paystack's list, for one day in Lagos.
 * toSettle: they have the money and we didn't know. onlyHere: we counted money that isn't on their list.
 */
public record Comparison(int matched, List<SeenTransaction> toSettle, List<Payment> onlyHere, List<Problem> problems) {

    private static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");

    /** theirs, ours and fees all by reference. theirs is a day longer on both sides. fees is what our ledger says. */
    static Comparison of(LocalDate day, Map<String, SeenTransaction> theirs, Map<String, Payment> ours,
                         Map<String, Long> fees) {
        int matched = 0;
        List<SeenTransaction> toSettle = new ArrayList<>();
        List<Problem> problems = new ArrayList<>();
        for (SeenTransaction seen : theirs.values()) {
            if (!seen.reference().startsWith("mp-") || !seen.paidAt().atZone(LAGOS).toLocalDate().equals(day)) {
                continue;   // not from this app, or from another day
            }
            Payment our = ours.get(seen.reference());
            Long fee = fees.get(seen.reference());
            if (our == null) {
                problems.add(new Problem("unknown-here", seen.reference(), "Paystack has " + seen.amountKobo()
                        + " kobo, and we never started this payment"));
            } else if (seen.amountKobo() != our.amountKobo() || !"NGN".equals(seen.currency())) {
                problems.add(new Problem("wrong-amount", seen.reference(), "we asked for " + our.amountKobo()
                        + " kobo, and they took " + seen.amountKobo() + " " + seen.currency()));
            } else if (!our.status().equals("succeeded")) {
                toSettle.add(seen);
            } else if (fee == null) {
                problems.add(new Problem("not-in-the-books", seen.reference(), "it counts as paid, but the ledger has no line"));
            } else if (seen.feesKobo() == null || seen.feesKobo().longValue() != fee) {
                problems.add(new Problem("wrong-fee", seen.reference(), "our books say " + fee
                        + " kobo, and they kept " + seen.feesKobo()));
            } else {
                matched++;
            }
        }
        List<Payment> onlyHere = ours.values().stream()
                .filter(our -> our.status().equals("succeeded") && !theirs.containsKey(our.reference())).toList();
        return new Comparison(matched, toSettle, onlyHere, problems);
    }
}
```

There's no database in here and no Paystack. Lists go in, and lists come out. That's on purpose: all the rules are in this one place, and a test can try them in a millisecond.

Names that don't start with `mp-` aren't ours. Mama may have sent somebody a payment link by hand.

## Seeing a comparison
<!-- bite: 55a66bb4-f419-40fa-bc24-493e8662ca51 -->

![Five payments of 9 December. mp-41 and mp-42 are on both lists and match. mp-43 is paid at Paystack and still started here, so it is settled now. mp-44 was 200000 kobo there, and we asked for 250000, so a person must look. mp-45 is only here, so we ask Paystack once more, and then a person must look.](../../../images/sb8-reconcile.svg)

## Step 4: what we need from our side
<!-- bite: e4202d54-a1ec-4267-9b1b-33f80f831b6f -->

In `PaymentsRepository`, and then in `PgPaymentsRepository`:

```java
    /** What we counted on this day in Lagos, and everything with one of these references. */
    List<Payment> toCompare(LocalDate day, Set<String> references);
```

```java
    @Override
    public List<Payment> toCompare(LocalDate day, Set<String> references) {
        return jdbc.query("SELECT " + COLUMNS + """
                 FROM payments
                WHERE reference = ANY (:references)
                   OR (status = 'succeeded'
                       AND settled_at >= CAST(:day AS timestamp) AT TIME ZONE 'Africa/Lagos'
                       AND settled_at < CAST(:next AS timestamp) AT TIME ZONE 'Africa/Lagos')""",
                Map.of("references", references.toArray(String[]::new), "day", day, "next", day.plusDays(1)),
                (rs, rowNum) -> toPayment(rs));
    }
```

`= ANY (:references)` takes a whole array. An empty one is fine, too. `IN (:references)` would crash on it.

`Ledger` gets two questions:

```java
    /** What Paystack kept of these payments, corrections included. No entry if a payment isn't in the books. */
    Map<String, Long> fees(Set<String> paymentReferences);
```

```java
    /** Movements that don't add up to zero. There should never be one. */
    List<String> unbalanced();
```

In `PgLedger`:

```java
    @Override
    public Map<String, Long> fees(Set<String> paymentReferences) {
        Map<String, Long> fees = new HashMap<>();
        jdbc.query("""
                SELECT split_part(m.reference, ':', 2) AS payment, sum(e.amount_kobo) AS fee
                FROM ledger_movements m JOIN ledger_entries e ON e.movement_id = m.id
                WHERE e.account = 'paystack_fees' AND m.reference = ANY (:names)
                GROUP BY payment""",
                Map.of("names", paymentReferences.stream()
                        .flatMap(reference -> Stream.of("capture:" + reference, "correction:" + reference))
                        .toArray(String[]::new)),
                rs -> { fees.put(rs.getString("payment"), rs.getLong("fee")); });
        return fees;
    }
```

```java
    @Override
    public List<String> unbalanced() {
        return jdbc.queryForList("SELECT m.reference FROM ledger_movements m JOIN ledger_entries e "
                + "ON e.movement_id = m.id GROUP BY m.id HAVING sum(e.amount_kobo) <> 0", Map.of(), String.class);
    }
```

One question for all fees, not one for each payment. That would be the "N+1" from [[backend/frameworks/spring-boot/02-the-core-backend/015b-spring-data-jpa-2-orders-relations-and-raw-sql|Spring Data JPA 2]].

And refunds that nobody answered. In `RefundsRepository` and `PgRefundsRepository`:

```java
    /** Still in sending, and older than an hour. */
    List<Refund> stuck();
```

```java
    @Override
    public List<Refund> stuck() {
        return jdbc.query("SELECT " + COLUMNS + " FROM refunds WHERE status = 'sending' "
                + "AND created_at < now() - interval '1 hour' ORDER BY id", (rs, rowNum) -> toRefund(rs));
    }
```

The twins in memory, for `InMemoryPaymentsRepository`, `InMemoryLedger` and `InMemoryRefundsRepository`:

```java
    @Override
    public synchronized List<Payment> toCompare(LocalDate day, Set<String> references) {   // it knows no days either
        return byReference.values().stream().filter(payment -> references.contains(payment.reference())).toList();
    }
```

```java
    @Override
    public synchronized Map<String, Long> fees(Set<String> paymentReferences) {
        return paymentReferences.stream().filter(reference -> movements.containsKey("capture:" + reference))
                .collect(Collectors.toMap(reference -> reference,
                        reference -> movements.get("capture:" + reference).entries().get(Account.PAYSTACK_FEES)));
    }
```

```java
    @Override
    public List<String> unbalanced() {
        return List.of();   // a Movement that doesn't balance can't be made
    }
```

```java
    @Override
    public synchronized List<Refund> stuck() {   // it doesn't know how old they are
        return byId.values().stream().filter(refund -> refund.status().equals("sending")).toList();
    }
```

## Step 5: the report
<!-- bite: 4fe1301f-08cf-4efd-9081-82dd0a35971d -->

`V017__reconciliation_reports.sql`:

```sql
CREATE TABLE reconciliation_reports (
  day         date        PRIMARY KEY,   -- a day in Lagos
  matched     integer     NOT NULL,
  settled     integer     NOT NULL,      -- payments we hadn't heard of until now
  problems    jsonb       NOT NULL,      -- [] on a good day
  finished_at timestamptz NOT NULL DEFAULT now()
);
```

```java
package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.List;

public record ReconciliationReport(LocalDate day, int matched, int settled, List<Problem> problems) {
}
```

```java
package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.Optional;

public interface ReconciliationReports {

    /** Keeps this report. An older one for the same day is replaced. */
    void save(ReconciliationReport report);

    Optional<ReconciliationReport> of(LocalDate day);
}
```

```java
package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

@Repository
@Profile("postgres")
public class PgReconciliationReports implements ReconciliationReports {

    private static final TypeReference<List<Problem>> PROBLEMS = new TypeReference<>() { };

    private final NamedParameterJdbcTemplate jdbc;
    private final ObjectMapper objectMapper;

    public PgReconciliationReports(NamedParameterJdbcTemplate jdbc, ObjectMapper objectMapper) {
        this.jdbc = jdbc;
        this.objectMapper = objectMapper;
    }

    @Override
    public void save(ReconciliationReport report) {
        jdbc.update("""
                INSERT INTO reconciliation_reports (day, matched, settled, problems)
                VALUES (:day, :matched, :settled, CAST(:problems AS jsonb))
                ON CONFLICT (day) DO UPDATE SET matched = EXCLUDED.matched, settled = EXCLUDED.settled,
                    problems = EXCLUDED.problems, finished_at = now()""",
                Map.of("day", report.day(), "matched", report.matched(), "settled", report.settled(),
                        "problems", objectMapper.writeValueAsString(report.problems())));
    }

    @Override
    public Optional<ReconciliationReport> of(LocalDate day) {
        return jdbc.query("SELECT matched, settled, problems FROM reconciliation_reports WHERE day = :day",
                Map.of("day", day), (rs, rowNum) -> new ReconciliationReport(day, rs.getInt("matched"),
                        rs.getInt("settled"), objectMapper.readValue(rs.getString("problems"), PROBLEMS)))
                .stream().findFirst();
    }
}
```

```java
package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryReconciliationReports implements ReconciliationReports {

    private final Map<LocalDate, ReconciliationReport> byDay = new ConcurrentHashMap<>();

    @Override
    public void save(ReconciliationReport report) {
        byDay.put(report.day(), report);
    }

    @Override
    public Optional<ReconciliationReport> of(LocalDate day) {
        return Optional.ofNullable(byDay.get(day));
    }
}
```

The problems are a list of any length, and we only ever read them together with their report. So they go into one `jsonb` column. If we wanted to ask "how many wrong fees were there this year?", a table of their own would be better.

## Step 6: what a program may fix
<!-- bite: 2996d2a5-ba2e-4697-9593-b215e8c91f8d -->

| What we find | Who fixes it |
|---|---|
| They have it, and we never heard | The program: it calls `settle` |
| Different amount or fee | A person |
| They have it, and we never started it | A person |
| Only we have it | We ask Paystack once more, then a person |

Why only the first one? Because `settle` checks everything again, and it can be called as often as you like. For all the others, somebody must find out *which* side is wrong. A program would only guess, and with money that's a bad idea.

First, a helper in `SeenPayment`:

```java
package com.mamaput.mamaput.payments;

/** What the payment company says about a payment. status is their word, like "success". feesKobo is null before that. */
public record SeenPayment(String status, int amountKobo, String currency, Integer feesKobo) {

    /** "reversed" means that it came and went back later. */
    boolean moneyCame() {
        return "success".equals(status) || (status != null && status.startsWith("revers"));
    }
}
```

`payments/ReconcileJob.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Mailer;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** Puts our books for one day next to Paystack's. */
@Component
public class ReconcileJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(ReconcileJob.class);

    private final PaymentProvider provider;
    private final PaymentsRepository payments;
    private final PaymentsService service;
    private final Ledger ledger;
    private final RefundsRepository refunds;
    private final ReconciliationReports reports;
    private final Mailer mailer;
    private final String mamasEmail;

    public ReconcileJob(PaymentProvider provider, PaymentsRepository payments, PaymentsService service, Ledger ledger,
                        RefundsRepository refunds, ReconciliationReports reports, Mailer mailer,
                        @Value("${mama.put.summary-email}") String mamasEmail) {
        this.provider = provider;
        this.payments = payments;
        this.service = service;
        this.ledger = ledger;
        this.refunds = refunds;
        this.reports = reports;
        this.mailer = mailer;
        this.mamasEmail = mamasEmail;
    }

    @Override
    public JobKind kind() {
        return JobKind.RECONCILE;
    }

    @Override
    public void run(String about) {
        LocalDate day = LocalDate.parse(about);
        Map<String, SeenTransaction> theirs = new LinkedHashMap<>();   // by reference, so nothing counts twice
        provider.paidBetween(day.minusDays(1), day.plusDays(1)).forEach(seen -> theirs.put(seen.reference(), seen));
        Map<String, Payment> ours = payments.toCompare(day, theirs.keySet()).stream()
                .collect(Collectors.toMap(Payment::reference, payment -> payment));
        Comparison comparison = Comparison.of(day, theirs, ours, ledger.fees(ours.keySet()));

        int settled = 0;
        List<Problem> problems = new ArrayList<>(comparison.problems());
        for (SeenTransaction seen : comparison.toSettle()) {
            Outcome outcome = service.settle(seen.reference(),
                    new SeenPayment(seen.status(), seen.amountKobo(), seen.currency(), seen.feesKobo()));
            LOG.info("we hadn't heard of {}: {}", seen.reference(), outcome);
            if (outcome == Outcome.PAID || outcome == Outcome.SENT_BACK) {
                settled++;
            } else if (outcome != Outcome.ALREADY_COUNTED) {
                problems.add(new Problem("not-settled", seen.reference(), "Paystack says " + seen.status()
                        + ", and we could only say " + outcome));
            }
        }
        for (Payment our : comparison.onlyHere()) {   // maybe their list is late, so we ask about this one
            SeenPayment seen = provider.verify(our.reference());
            if (!seen.moneyCame() || seen.amountKobo() != our.amountKobo()) {
                problems.add(new Problem("only-here", our.reference(), "we counted " + our.amountKobo()
                        + " kobo, and Paystack says " + seen.status()));
            }
        }
        ledger.unbalanced().forEach(reference -> problems.add(
                new Problem("unbalanced", reference, "the entries don't add up to zero")));
        refunds.stuck().forEach(refund -> problems.add(new Problem("refund-stuck", "refund:" + refund.id(),
                "sent more than an hour ago, and Paystack doesn't know it")));

        reports.save(new ReconciliationReport(day, comparison.matched(), settled, problems));
        if (!problems.isEmpty()) {
            mailer.send(mamasEmail, problems.size() + " payment problems on " + day, problems.stream()
                    .map(problem -> problem.kind() + " " + problem.reference() + ": " + problem.detail())
                    .collect(Collectors.joining("; ")));
        }
    }
}
```

If Paystack doesn't answer, the job throws. Then there's no report at all, and the worker tries again later. That's better than a report that says "all fine" about a list we never saw.

## Step 7: every morning, and once more
<!-- bite: b78784a1-3974-4321-84a3-228424c1fb62 -->

A new line in `JobKind` and one in `Schedule.ALL`, half an hour after the summary:

```java
    RECONCILE("reconcile", 1, 10),
```

```java
            new Schedule(JobKind.RECONCILE, LocalTime.of(6, 30), CatchUp.EVERY, LocalDate.of(2026, 12, 1)),
```

That's all. Every day gets its own report, and after a break the planner catches up, up to a week.

But when somebody has fixed a problem, they want to run that day *again*. `store.add` says no, because the job of that name exists already. So `JobsStore` needs one more method. This is how it looks in `JobsStore`, `PgJobsStore` and `InMemoryJobsStore`:

```java
    /** Writes the job down, or starts it from the beginning if it's done or given up. */
    void redo(JobKind kind, String about);
```

```java
    @Override
    public void redo(JobKind kind, String about) {
        jdbc.update("""
                INSERT INTO jobs (kind, about) VALUES (:kind, :about)
                ON CONFLICT (kind, about) DO UPDATE SET status = 'waiting', attempts = 0, run_at = now()
                WHERE jobs.status IN ('done', 'failed')""", Map.of("kind", kind.wire(), "about", about));
    }
```

```java
    @Override
    public synchronized void redo(JobKind kind, String about) {
        rows.removeIf(row -> row.job.kind() == kind && row.job.about().equals(about)
                && (row.status.equals("done") || row.status.equals("failed")));
        add(kind, about, Duration.ZERO);
    }
```

The last `WHERE` matters: a job that somebody is doing right now is left alone.

`payments/ReconciliationController.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneId;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
public class ReconciliationController {

    private final ReconciliationReports reports;
    private final JobsStore jobs;
    private final Clock clock;

    public ReconciliationController(ReconciliationReports reports, JobsStore jobs, Clock clock) {
        this.reports = reports;
        this.jobs = jobs;
        this.clock = clock;
    }

    @Operation(summary = "Do our books agree with Paystack's for this day?")
    @GetMapping("/admin/reconciliations/{day}")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<ReconciliationReport> report(@PathVariable LocalDate day) {
        return new Envelope<>(reports.of(day).orElseThrow(DayNotCheckedException::new), null);
    }

    @Operation(summary = "Compare this day again. The worker does it soon.")
    @PostMapping("/admin/reconciliations/{day}")
    @RequiresPermission(Action.JOBS_RUN)
    @ResponseStatus(HttpStatus.ACCEPTED)
    public void again(@PathVariable LocalDate day) {
        if (!day.isBefore(LocalDate.ofInstant(clock.instant(), ZoneId.of("Africa/Lagos")))) {
            throw new DayNotOverException();
        }
        jobs.redo(JobKind.RECONCILE, day.toString());
    }
}
```

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DayNotCheckedException extends ApiException {

    public DayNotCheckedException() {
        super(ErrorKind.NOT_FOUND, "day-not-checked", "Nobody has compared the books for this day yet.");
    }
}
```

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DayNotOverException extends ApiException {

    public DayNotOverException() {
        super(ErrorKind.RULE_BROKEN, "day-not-over", "This day isn't over yet, so its books aren't complete.");
    }
}
```

Starting a job isn't reading, so there's a new permission next to `JOBS_READ`, in `Action` and in the first line of the `switch` in `Policy`:

```java
    JOBS_RUN("jobs:run"),
```

## Step 8: the tests, and a fake with a list
<!-- bite: 9662f301-2e6f-44de-92b2-2c914f0d0234 -->

`tools/FakePaystack.java` needs the list, and a way to have been paid yesterday. A `Sale` now remembers `Instant paidAt` as its last field (`null` in `initialize`), and there's a new mood, `lost-yesterday`:

```java
    static String json(String reference, Sale sale) {
        return "{\"reference\":\"%s\",\"status\":\"%s\",\"amount\":%d,\"currency\":\"NGN\",\"fees\":%s,\"paid_at\":%s}"
                .formatted(reference, sale.status(), sale.amount(), sale.paidAt() == null ? null : sale.fees(),
                        sale.paidAt() == null ? null : "\"" + sale.paidAt() + "\"");
    }
```

```java
    /** All payments, 100 on a page. They count days in UTC. Payments that never happened come from today. */
    static void list(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        Map<String, String> asked = Arrays.stream(call.getRequestURI().getQuery().split("&"))
                .map(one -> one.split("=")).collect(Collectors.toMap(one -> one[0], one -> one[1]));
        List<String> found = SALES.entrySet().stream().filter(sale -> {
            Instant when = sale.getValue().paidAt() == null ? Instant.now() : sale.getValue().paidAt();
            String day = when.toString().substring(0, 10);
            return day.compareTo(asked.get("from")) >= 0 && day.compareTo(asked.get("to")) <= 0;
        }).map(sale -> json(sale.getKey(), sale.getValue())).toList();
        int perPage = Integer.parseInt(asked.get("perPage"));
        int page = Integer.parseInt(asked.get("page"));
        answer(call, 200, "application/json", found.stream().skip((page - 1L) * perPage).limit(perPage)
                .collect(Collectors.joining(",", "{\"status\":true,\"data\":[", "],\"meta\":{\"page\":%d,\"pageCount\":%d}}"
                        .formatted(page, (found.size() + perPage - 1) / perPage))));
    }
```

In `main`, and in `pay` instead of the two lines that change `SALES` and send the webhook:

```java
        server.createContext("/transaction", FakePaystack::list);
```

```java
            boolean lost = mood.equals("lost-yesterday");
            Instant paidAt = Instant.now().minus(lost ? 1 : 0, ChronoUnit.DAYS);
            SALES.put(reference, new Sale(sale.email(), sale.amount(), good ? "success" : "failed", good ? paidAt : null));
            if (good && !lost && !mood.equals("silent")) {
```

The new imports are `java.time.Instant`, `java.time.temporal.ChronoUnit`, `java.util.Arrays` and `java.util.List`.

`payments/ComparisonTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.time.LocalDate;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** 9 December in Lagos runs from 23:00 on the 8th to 23:00 on the 9th in UTC. */
class ComparisonTest {

    private final Map<String, SeenTransaction> theirs = new LinkedHashMap<>();
    private final Map<String, Payment> ours = new LinkedHashMap<>();
    private final Map<String, Long> fees = new LinkedHashMap<>();

    private void theirs(String reference, int amountKobo, String paidAt) {
        theirs.put(reference, new SeenTransaction(reference, "success", amountKobo, "NGN", 100, Instant.parse(paidAt)));
    }

    private void ours(String reference, int amountKobo, String status) {
        ours.put(reference, new Payment(1, 1, reference, amountKobo, status, false));
        if (status.equals("succeeded")) {
            fees.put(reference, 100L);
        }
    }

    private Comparison compare() {
        return Comparison.of(LocalDate.of(2026, 12, 9), theirs, ours, fees);
    }

    @Test
    void everyDifferenceHasItsKind() {
        theirs("mp-41", 300_000, "2026-12-09T11:00:00Z");
        ours("mp-41", 300_000, "succeeded");
        theirs("mp-42", 150_000, "2026-12-09T11:00:00Z");
        ours("mp-42", 150_000, "succeeded");
        theirs("mp-43", 450_000, "2026-12-09T11:00:00Z");
        ours("mp-43", 450_000, "started");
        theirs("mp-44", 200_000, "2026-12-09T11:00:00Z");
        ours("mp-44", 250_000, "started");
        ours("mp-45", 120_000, "succeeded");
        theirs("mp-46", 100_000, "2026-12-09T11:00:00Z");
        theirs("mp-47", 100_000, "2026-12-09T11:00:00Z");
        ours("mp-47", 100_000, "succeeded");
        fees.put("mp-47", 0L);
        theirs("mp-48", 100_000, "2026-12-09T11:00:00Z");
        ours("mp-48", 100_000, "succeeded");
        fees.remove("mp-48");
        theirs("a-link-mama-sent", 100_000, "2026-12-09T11:00:00Z");

        Comparison result = compare();
        assertEquals(2, result.matched());
        assertEquals(List.of("mp-43"), result.toSettle().stream().map(SeenTransaction::reference).toList());
        assertEquals(List.of("mp-45"), result.onlyHere().stream().map(Payment::reference).toList());
        assertEquals(List.of("wrong-amount mp-44", "unknown-here mp-46", "wrong-fee mp-47", "not-in-the-books mp-48"),
                result.problems().stream().map(problem -> problem.kind() + " " + problem.reference()).toList());
    }

    @Test
    void theDayIsADayInLagos() {
        theirs("mp-1", 100, "2026-12-08T22:59:59Z");   // one second before midnight, so still the 8th
        theirs("mp-2", 100, "2026-12-08T23:00:00Z");
        theirs("mp-3", 100, "2026-12-09T22:59:59Z");
        theirs("mp-4", 100, "2026-12-09T23:00:00Z");   // the 10th already
        theirs.keySet().forEach(reference -> ours(reference, 100, "succeeded"));
        assertEquals(2, compare().matched());
        assertEquals(List.of(), compare().onlyHere());   // the neighbours are on the list, so nobody misses them
        theirs.keySet().forEach(reference -> ours(reference, 100, "started"));
        assertEquals(List.of("mp-2", "mp-3"), compare().toSettle().stream().map(SeenTransaction::reference).toList());
    }
}
```

`payments/ReconcileJobTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.contains;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.shared.Mailer;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** Uses a day in 2001, so that it can't meet the payments of other tests. */
@SpringBootTest
@ActiveProfiles("postgres")
class ReconcileJobTest {

    private static final LocalDate DAY = LocalDate.of(2001, 3, 9);

    @Autowired
    ReconcileJob job;

    @Autowired
    ReconciliationReports reports;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    Ledger ledger;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    PaymentProvider paystack;

    @MockitoBean
    Mailer mailer;

    long dishId;
    long orderId;
    String reference;

    @BeforeEach
    void anOrderWithAPayment() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira) "
                + "VALUES ('Reconcile test rice', 3000) RETURNING id", Long.class);
        orderId = jdbc.queryForObject("INSERT INTO orders (dish_id, quantity, total_naira) "
                + "VALUES (?, 1, 3000) RETURNING id", Long.class, dishId);
        reference = "mp-" + System.nanoTime();
        payments.create(orderId, reference, 300_000);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM payments WHERE order_id = ?", orderId);
        jdbc.update("DELETE FROM orders WHERE id = ?", orderId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM reconciliation_reports WHERE day = ?", DAY);
    }

    private void paystackLists(String status, int feesKobo) {
        when(paystack.paidBetween(DAY.minusDays(1), DAY.plusDays(1))).thenReturn(List.of(new SeenTransaction(
                reference, status, 300_000, "NGN", feesKobo, Instant.parse("2001-03-09T12:00:00Z"))));
    }

    private ReconciliationReport report() {
        job.run(DAY.toString());
        return reports.of(DAY).orElseThrow();
    }

    /** We counted it that day, with a fee of 14,500 in the books. */
    private void weCountedIt() {
        payments.markSucceeded(reference);
        ledger.post(Movement.capture(reference, 300_000, 14_500));
        jdbc.update("UPDATE payments SET settled_at = '2001-03-09T22:59:59Z' WHERE reference = ?", reference);
    }

    @Test
    void aPaymentWeNeverHeardOfIsCountedNow() {
        paystackLists("success", 14_500);
        assertEquals(new ReconciliationReport(DAY, 0, 1, List.of()), report());
        assertEquals("succeeded", payments.findByReference(reference).orElseThrow().status());
        assertEquals(new ReconciliationReport(DAY, 1, 0, List.of()), report());   // the second run replaces the first
        verify(mailer, never()).send(any(), any(), any());
    }

    @Test
    void moneyThatPaystackDoesNotKnowIsAnAlarm() {
        weCountedIt();
        when(paystack.verify(reference)).thenReturn(new SeenPayment("unknown", 0, "NGN", null));
        assertEquals("only-here", report().problems().get(0).kind());
        verify(mailer).send(anyString(), eq("1 payment problems on 2001-03-09"), contains(reference));
    }

    @Test
    void aLateListIsNoAlarm() {
        weCountedIt();
        when(paystack.verify(reference)).thenReturn(new SeenPayment("reversed", 300_000, "NGN", 14_500));
        assertEquals(List.of(), report().problems());
    }

    @Test
    void aWrongFeeIsPutRightWithACorrection() {
        weCountedIt();
        paystackLists("success", 15_000);
        assertEquals(new Problem("wrong-fee", reference, "our books say 14500 kobo, and they kept 15000"),
                report().problems().get(0));
        ledger.post(new Movement("correction:" + reference,
                Map.of(Account.MAMA_PUT, -500L, Account.PAYSTACK_FEES, 500L)));
        assertEquals(new ReconciliationReport(DAY, 1, 0, List.of()), report());
    }

    @Test
    void whatWasPaidAndWentBackStaysAProblem() {
        paystackLists("reversed", 14_500);   // we never heard of it, and somebody already gave it back
        assertEquals("not-settled", report().problems().get(0).kind());
    }

    @Test
    void withoutTheirListThereIsNoReport() {
        when(paystack.paidBetween(any(), any())).thenThrow(new PaymentCompanyException());
        assertThrows(PaymentCompanyException.class, () -> job.run(DAY.toString()));
        assertTrue(reports.of(DAY).isEmpty());
    }

    @Test
    void anOldRefundWithoutAnAnswerIsMentioned() {
        weCountedIt();
        paystackLists("success", 14_500);
        jdbc.update("INSERT INTO refunds (payment_id, amount_kobo, reason, status, created_at) SELECT id, 500, 'staff', "
                + "'sending', now() - interval '61 minutes' FROM payments WHERE reference = ?", reference);
        try {
            assertEquals("refund-stuck", report().problems().get(0).kind());
        } finally {
            jdbc.update("DELETE FROM refunds WHERE payment_id = (SELECT id FROM payments WHERE reference = ?)", reference);
        }
    }
}
```

In `PaystackClientTest`:

```java
    @Test
    void readsEveryPageOfTheList() {
        String page = """
                {"status": true, "meta": {"page": %d, "pageCount": 2}, "data": [
                 {"reference": "mp-%d", "status": "%s", "amount": 100, "currency": "NGN", "fees": 2,
                  "paid_at": "2026-12-09T11:00:00.000Z"},
                 {"reference": "mp-9", "status": "abandoned", "amount": 100, "currency": "NGN", "fees": null, "paid_at": null}]}""";
        String url = "https://paystack.test/transaction?from=2026-12-08&to=2026-12-10&perPage=100&page=";
        paystack.expect(requestTo(url + 1)).andRespond(withSuccess(page.formatted(1, 1, "success"), MediaType.APPLICATION_JSON));
        paystack.expect(requestTo(url + 2)).andRespond(withSuccess(page.formatted(2, 2, "reversed"), MediaType.APPLICATION_JSON));
        assertEquals(List.of("mp-1", "mp-2"), client.paidBetween(LocalDate.of(2026, 12, 8), LocalDate.of(2026, 12, 10))
                .stream().map(SeenTransaction::reference).toList());
        paystack.verify();
    }
```

```java
    @Test
    void halfAListIsNoList() {
        paystack.expect(requestTo("https://paystack.test/transaction?from=2026-12-08&to=2026-12-10&perPage=100&page=1"))
                .andRespond(withSuccess("""
                        {"status": true, "data": []}""", MediaType.APPLICATION_JSON));
        assertThrows(PaymentCompanyException.class,
                () -> client.paidBetween(LocalDate.of(2026, 12, 8), LocalDate.of(2026, 12, 10)));
    }
```

In `JobsStoreTest`:

```java
    @Test
    void aJobThatIsDoneCanBeDoneAgain() {
        store.redo(KIND, "17");   // nobody wrote it down before
        Job job = claimOne();
        store.redo(KIND, "17");   // somebody is busy with it, so nothing changes
        assertTrue(store.claim(KIND, 1).isEmpty());
        store.failed(job, "no mail", null);
        store.redo(KIND, "17");
        assertEquals(1, claimOne().attempts());
    }
```

There are 48 routes now, in `RouteAuditTest` and `OpenApiContractTest`. In the map of `RouteAuditTest`, `GET /admin/reconciliations/{day}` belongs to `JOBS_READ`, and the other one is new:

```java
                Action.JOBS_RUN, Set.of("POST /admin/reconciliations/{day}"),
```

In `PermissionsTableTest`:

```text
            GET    /admin/reconciliations/{day} | 401   | 403      | in    | in
            POST   /admin/reconciliations/{day} | 401   | 403      | in    | in
```

## Trying it
<!-- bite: 6d7ebeb9-ff5a-451f-a18c-19d4676f528e -->

We put the fake into the mood `lost-yesterday`, and Ada paid for three orders. Then we made a mess on purpose. We let the app hear of only two of them. We changed the fee of `mp-3` in the books. And we wrote a paid payment into the database that never happened, `mp-1-forged`.

Then we started a worker. It wrote seven reports, one for each day of the last week. Six said that nothing had happened. The seventh:

```json
{"day":"2026-12-23","matched":1,"settled":1,"problems":[
 {"kind":"wrong-fee","reference":"mp-3-6daa4526-…","detail":"our books say 14000 kobo, and they kept 14500"},
 {"kind":"only-here","reference":"mp-1-forged","detail":"we counted 300000 kobo, and Paystack says unknown"}]}
```

Mama got an email with the same two lines, and the log says:

```text
we hadn't heard of mp-2-f32222fe-…: PAID
```

We deleted the forged payment and called `POST /admin/reconciliations/2026-12-23`. Now it said `"matched":2,"settled":0`, with only the wrong fee left.

**How do you fix a wrong fee?** Not by changing the old line, because the ledger refuses that. You add a correction. Its name must be `correction:` and the payment's reference, because that's where `fees` looks:

```sql
WITH m AS (INSERT INTO ledger_movements (reference) VALUES ('correction:mp-3-6daa4526-…') RETURNING id)
INSERT INTO ledger_entries (movement_id, account, amount_kobo)
SELECT m.id, line.account, line.kobo
FROM m, (VALUES ('mama_put', -500), ('paystack_fees', 500)) AS line (account, kobo);
```

Last, we broke the fake and asked for the day again. No new report came, the old one stayed, and the job waited for its second try:

```text
reconcile 2026-12-23: failed, PaymentCompanyException, again in 35 s
```

## The Java in this lesson
<!-- bite: abc4886d-8a35-41c1-8219-0e3c607d6eae -->

1. **`Collectors.toMap(a, b)`**: Makes a map. `a` says what the key is, and `b` the value.
2. **`payment -> payment`**: The value is the payment itself.
3. **`split_part(text, ':', 2)`**: This one is SQL. It cuts the text at each colon and takes the second piece.
4. **`new TypeReference<List<Problem>>() { }`**: Tells the JSON library that we want a list *of problems*. `List.class` can't say that.
5. **`@ResponseStatus(HttpStatus.ACCEPTED)`**: The answer is always `202`, without a body.

## Your project so far
<!-- bite: 5bb4669b-2fb2-4b84-bcba-e0b1dbf0873e -->

```text
mama-put/
├── tools/FakePaystack.java                       ← + a list, and yesterday
└── src/
    ├── main/
    │   ├── java/com/mamaput/mamaput/
    │   │   ├── auth/Action.java · Policy.java    ← + JOBS_RUN
    │   │   ├── jobs/
    │   │   │   ├── JobKind.java · Schedule.java  ← + RECONCILE
    │   │   │   └── JobsStore · Pg… · InMemory…   ← + redo
    │   │   └── payments/
    │   │       ├── SeenTransaction · Problem · Comparison   ← NEW
    │   │       ├── ReconciliationReport · ReconciliationReports · Pg… · InMemory…   ← NEW
    │   │       ├── ReconcileJob · ReconciliationController   ← NEW
    │   │       ├── DayNotCheckedException · DayNotOverException   ← NEW
    │   │       ├── PaystackClient.java           ← + paidBetween
    │   │       ├── Ledger · Pg… · InMemory…      ← + fees, unbalanced
    │   │       └── the repositories              ← + toCompare, stuck
    │   └── resources/db/migration/V017__reconciliation_reports.sql   ← NEW
    └── test/java/com/mamaput/mamaput/payments/
        ├── ComparisonTest.java                   ← NEW
        └── ReconcileJobTest.java                 ← NEW
```

## Common pitfalls
<!-- bite: 8ca747a0-1baf-4db7-bdd9-d3d214dda369 -->

1. **Starting only from your own list.** You can't find what you don't know about.
2. **Asking only for `success`.** Refunded payments disappear from the list.
3. **Cutting the day in UTC.** One hour of payments lands on the wrong day.
4. **Letting the program fix everything.** It would hide the mistake that you wanted to find.
5. **A report that nobody reads.** That's why problems go out by email.

What this version doesn't see:

- A refund that somebody made on Paystack's website. We compare what came in, not what went back.
- The money that Paystack pays out to Mama's bank. That's a third list.
- A payment that we settle today for yesterday counts in *today's* summary, because `paid_at` is the moment we heard of it.

## Check your understanding
<!-- bite: b6ab4b53-e951-4f89-b4ba-4c537ca9b8a6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6b6f2917" -->
   Paystack says that a payment was made at `2026-12-09T23:30:00Z`. In which day's report is it?

   - [x] 10 December
   - [ ] 9 December
   - [ ] In both, because it's close to midnight
   - [ ] In none

   <details><summary>Answer</summary>

   Lagos is one hour ahead. There it was 00:30 on the 10th.

   </details>

2. <!-- q: mcq id="69988854" -->
   Which difference may the program fix by itself?

   - [x] Paystack has the money, and our payment is still `started`
   - [ ] The amounts are different
   - [ ] Only we have the payment
   - [ ] The fees are different

   <details><summary>Answer</summary>

   `settle` checks the amount again and can't count twice. In the other cases, somebody must first find out which side is wrong.

   </details>

3. <!-- q: open id="a681a3ab" -->
   Paystack says a payment was made at 22:59 UTC on 8 December. Our webhook came two minutes later. In whose list is it on which day, and why is there no alarm?

   <details><summary>Answer</summary>

   22:59 UTC is 23:59 in Lagos, so for Paystack's time it's the 8th. We counted it at 00:01 on the 9th. When we check the 9th, we also have their list for the 8th. The payment is there, so it isn't "only here".

   </details>

4. <!-- q: mcq id="79903501" -->
   Why is there no database in `Comparison`?

   - [x] So that a test can try every rule quickly, with a few made-up payments
   - [ ] Because a record can't use a database
   - [ ] Because Paystack doesn't allow it
   - [ ] So that it runs on two threads

   <details><summary>Answer</summary>

   All rules are in one place that needs nothing else. The job around it fetches the lists.

   </details>

5. <!-- q: exact id="e799eab0" answer="3" -->
   In three days there were 250 payments. How many pages do we fetch?

   <details><summary>Answer</summary>

   100, 100 and 50, so **3**. After the first page we know `pageCount`, and we stop after the last one.

   </details>

6. <!-- q: open id="30d5d1a7" -->
   Paystack's list has 40 payments for a day. We know all of them, but 2 are still `started`. What does the report say? And what does it say if you run the same day again?

   <details><summary>Answer</summary>

   First `matched` 38 and `settled` 2. The second time `matched` 40 and `settled` 0. The day is the key of the table, so the new report replaces the old one.

   </details>

## Practice
<!-- bite: 28dfde5e-4a83-46f1-bcd1-ec2f40470443 -->

1. Pay in the mood `lost-yesterday`, and ask for yesterday's report. Then stop the fake and ask again. What does the job do, and what happens to the old report?
2. Change `Comparison` so that it counts days in UTC. Which test fails? Write down the payment that it's about.
3. The report is good at finding things, but who notices when there's *no* report? Look at `/admin/schedules`. What does it say about `reconcile`?

**Done when** a payment without a webhook is settled in the morning, a forged one brings an email, and a second run replaces the report.

## Before moving on
<!-- bite: d9f78cac-7f10-4e18-9179-d26e7bca85e1 -->

That's the end of the payments. Money comes in, goes back, is written down, and every morning somebody checks.

Now to something different. At lunch, hundreds of people open the menu every minute. Each time we ask the database the same question, and get the same answer. Mama changes the menu perhaps twice a day.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]]. We keep the answer for a while.

## Related
<!-- bite: b1e0e98c-4ff4-4677-8c82-e57021c4308b -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Previous: Payments and Webhooks 4]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Background Jobs 3]]: days in Lagos, and catching up

## About this lesson
<!-- bite: d6cd13b9-ef71-4c1d-87e9-4bf935afadc4 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. The app, a worker and the fake Paystack ran as separate programs for "Trying it". The real Paystack was never called: the shape of its list comes from [its documentation](https://docs-v2.paystack.com/docs/api/transaction/). That it calls a refunded payment `reversed` comes from [the page about refunds](https://docs-v2.paystack.com/docs/payments/refunds/), and we couldn't try it. We broke it on purpose nine times (days in UTC, only one day of their list, amounts not compared, no second question, only the first page, corrections ignored, a running job started again, nothing counted as settled, our own day cut wrongly), and the tests noticed each one. One of the tests was too weak for that at first: it counted two payments and didn't look which two.
- **Level:** Advanced. Lesson 45, part 5 of 5 on payments, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers comparing two lists of the same money, days in Lagos against days in UTC, what a program may fix, corrections in the ledger, and running a day again.
