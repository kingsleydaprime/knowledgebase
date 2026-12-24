---
id: abe9717e-aa20-4581-85b2-af3e7716486d
---

# Payments and Webhooks 4: Refunds and a Ledger That Balances

**A ledger is a list of every movement of money. Lines are added to it, and never changed.**

## Before you start
<!-- bite: bfeb978e-b7e2-4209-91f7-1f6e08a581d1 -->

You should have `settle` from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]] and the jobs from [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Background Jobs 3]]. `FOR UPDATE` comes from [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Write down every movement of money so that lost money shows.
2. Give back all or part of a payment, and never more than came in.
3. Send a refund so that it can't go out twice, even when nobody answers.

## What a ledger is
<!-- bite: c2f833cf-408d-4a90-bd6d-9660b44ae878 -->

Ada paid ₦3,000. Our table `payments` says so. But how much of it does Mama have? Paystack kept a fee. Then ₦500 went back, because the suya was cold. The table can't tell you.

A **ledger** can. Each time money moves, we write down where it left and where it arrived. What left is a minus, what arrived is a plus. Together that must be zero, because money doesn't appear or disappear. It only changes places.

People have kept books like this for more than 500 years. It's called **double entry**: every amount is written at least twice. If somebody forgets one side, the sum isn't zero, and you see it.

## Where we stopped
<!-- bite: 8c9ada3e-74ea-4a60-b89a-85cd29392380 -->

Two things are still open:

1. **Money that no order needs.** Ada pays in two tabs. Or she pays for one plate, and the order says five by now. We only wrote `GIVE MONEY BACK` into the log.
2. **The fee.** Paystack tells us how much it kept, and we ignore it.

## Think of it like this
<!-- bite: d81458fc-7bf9-4791-9550-1d4edf045009 -->

Mama has a thick notebook and a pen, but no eraser. For ₦3,000 she writes three lines: 3,000 from the customer, 2,855 for me, 145 for the payment company. Cold suya? Two more lines: 500 out of my money, 500 back to the customer.

How much does she have? She adds up her own lines. She doesn't keep that number anywhere else, so it can't be wrong on its own.

And if she makes a mistake, she doesn't tear out the page. She adds lines that put it right.

**Where the picture stops working.** The notebook knows only what Mama writes into it. If money came that nobody told her about, all her sums are zero and the book is still wrong. That's the next lesson.

## Terms used in this lesson
<!-- bite: 5132705d-cb8e-4899-b6ad-46a9d495f6af -->

1. **Account**: A place where money can be. We have three: `customers`, `mama_put` and `paystack_fees`.
2. **Entry**: One line: an account and an amount.
3. **Movement**: All entries of one event. They add up to zero.
4. **Capture**: The movement for money that came in.
5. **Refund**: Money that goes back to the customer. A part of it is a refund, too.
6. **Kobo**: 100 kobo are one naira. We count money in kobo, so that there's never a fraction.

## Step 1: a movement that must balance
<!-- bite: 047ea1ad-0fad-49b7-857d-ef80c9e885c7 -->

Everything in this lesson goes into the package `payments`, unless it says something else. `Account.java`:

```java
package com.mamaput.mamaput.payments;

/** The places where money can be. */
public enum Account {
    /** What customers gave us. Below zero, because the money left them. */
    CUSTOMERS("customers"),
    /** What belongs to Mama. */
    MAMA_PUT("mama_put"),
    /** What Paystack kept for its work. */
    PAYSTACK_FEES("paystack_fees");

    private final String wire;

    Account(String wire) {
        this.wire = wire;
    }

    public String wire() {
        return wire;
    }
}
```

`Movement.java`:

```java
package com.mamaput.mamaput.payments;

import java.util.Map;

/** One event that moves money. A movement that doesn't add up to zero can't be made. */
public record Movement(String reference, Map<Account, Long> entries) {

    public Movement {
        long sum = entries.values().stream().mapToLong(Long::longValue).sum();
        if (sum != 0) {
            throw new IllegalArgumentException(reference + " adds up to " + sum + ", not to 0");
        }
    }

    static Movement capture(String paymentReference, long amountKobo, long feesKobo) {
        return new Movement("capture:" + paymentReference, Map.of(
                Account.CUSTOMERS, -amountKobo,
                Account.MAMA_PUT, amountKobo - feesKobo,
                Account.PAYSTACK_FEES, feesKobo));
    }

    static Movement refund(long refundId, long amountKobo) {
        return new Movement("refund:" + refundId, Map.of(
                Account.MAMA_PUT, -amountKobo,
                Account.CUSTOMERS, amountKobo));
    }
}
```

The check sits in the constructor. So it's not a rule that somebody must remember: a wrong movement can't even exist.

Now with numbers. Ada pays 300,000 kobo, and Paystack says its fee was 14,500:

```text
customers      -300000     the money left Ada
mama_put       +285500     300000 - 14500
paystack_fees   +14500     what Paystack kept
                ------
                     0
```

Later she gets everything back: `mama_put` −300,000 and `customers` +300,000. That's zero again. And what's left for Mama? 285,500 − 300,000 = **−14,500**. She lost ₦145, because Paystack [doesn't return its fee](https://support.paystack.com/en/articles/2127106). Nobody had to remember that. The books show it.

**Take the fee they report. Don't calculate it.** Prices change, and cards from other countries cost more.

## Seeing the ledger
<!-- bite: b1f0fe60-5627-4fa7-901c-d63666907251 -->

![Two movements for one order. The capture takes 300000 kobo from customers, gives 285500 to Mama and 14500 to Paystack. The refund takes 300000 from Mama and gives them back to customers. Each movement adds up to zero. At the end customers has 0, Mama has minus 14500, and Paystack has 14500.](../../../images/sb8-ledger.svg)

## Step 2: the tables, and writing into them
<!-- bite: 7027f785-a2a1-4f73-a171-9c959918fd9b -->

`V016__ledger_and_refunds.sql`:

```sql
CREATE TABLE ledger_movements (
  id         bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  reference  text        NOT NULL UNIQUE,   -- 'capture:mp-42-…' or 'refund:7', so nothing is written down twice
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE ledger_entries (
  movement_id bigint NOT NULL REFERENCES ledger_movements (id),
  account     text   NOT NULL CHECK (account IN ('customers', 'mama_put', 'paystack_fees')),
  amount_kobo bigint NOT NULL,
  PRIMARY KEY (movement_id, account)
);

-- What was paid before today. Nobody kept the fees, so for these payments they're missing.
INSERT INTO ledger_movements (reference, created_at)
  SELECT 'capture:' || reference, coalesce(settled_at, created_at) FROM payments WHERE status = 'succeeded';
INSERT INTO ledger_entries (movement_id, account, amount_kobo)
  SELECT m.id, side.account, side.sign * p.amount_kobo
  FROM payments p JOIN ledger_movements m ON m.reference = 'capture:' || p.reference
  CROSS JOIN (VALUES ('customers', -1), ('mama_put', 1), ('paystack_fees', 0)) AS side (account, sign);

-- From here on, lines can only be added.
CREATE FUNCTION refuse_ledger_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'the ledger never changes: add a movement that corrects it';
END $$;
CREATE TRIGGER ledger_movements_never_change BEFORE UPDATE OR DELETE OR TRUNCATE ON ledger_movements
  EXECUTE FUNCTION refuse_ledger_change();
CREATE TRIGGER ledger_entries_never_change BEFORE UPDATE OR DELETE OR TRUNCATE ON ledger_entries
  EXECUTE FUNCTION refuse_ledger_change();

CREATE TABLE refunds (
  id           bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  payment_id   bigint      NOT NULL REFERENCES payments (id),
  amount_kobo  integer     NOT NULL CHECK (amount_kobo > 0),
  reason       text        NOT NULL CHECK (reason IN ('not-needed', 'staff')),
  requested_by bigint      REFERENCES users (id),
  status       text        NOT NULL DEFAULT 'requested'
               CHECK (status IN ('requested', 'sending', 'pending', 'processed', 'failed')),
  provider_id  text        UNIQUE,
  created_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX refunds_payment_id_idx ON refunds (payment_id);
```

Four things to notice:

1. **There's no balance anywhere.** A stored balance can say something different from the entries, and then you don't know which one is right. The sum of the entries can't.
2. **The movement has a name.** `UNIQUE` on `reference` stops us from counting the same payment twice.
3. **The old payments come in, too.** We never kept their fees, so for them the books say 0. That's wrong, but it's honest: nobody knows better.
4. **A trigger refuses every change.** A **trigger** is a small function that the database calls by itself, here before each change. Whoever owns the table can still remove it. It stops accidents, not a thief with the keys.

Now the code that writes into them. `Ledger.java`:

```java
package com.mamaput.mamaput.payments;

/** Mama's books. Lines are added and never changed. */
public interface Ledger {

    /** Call this inside a transaction. False if this movement is in the books already. */
    boolean post(Movement movement);
}
```

`PgLedger.java`:

```java
package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgLedger implements Ledger {

    private final NamedParameterJdbcTemplate jdbc;

    public PgLedger(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public boolean post(Movement movement) {
        List<Long> ids = jdbc.queryForList("INSERT INTO ledger_movements (reference) VALUES (:reference) "
                + "ON CONFLICT (reference) DO NOTHING RETURNING id", Map.of("reference", movement.reference()), Long.class);
        if (ids.isEmpty()) {
            return false;
        }
        movement.entries().forEach((account, amountKobo) -> jdbc.update(
                "INSERT INTO ledger_entries (movement_id, account, amount_kobo) VALUES (:id, :account, :amountKobo)",
                Map.of("id", ids.get(0), "account", account.wire(), "amountKobo", amountKobo)));
        return true;
    }
}
```

"Call this inside a transaction" matters. The payment, the paid order and the books must change together, or not at all. `NamedParameterJdbcTemplate` joins the transaction that's open already, so `post` doesn't need to do anything for it. The price is that you can't see it in the code. That's why the comment says it.

The twin in memory, `InMemoryLedger.java`:

```java
package com.mamaput.mamaput.payments;

import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryLedger implements Ledger {

    private final Map<String, Movement> movements = new LinkedHashMap<>();

    @Override
    public synchronized boolean post(Movement movement) {
        return movements.putIfAbsent(movement.reference(), movement) == null;
    }
}
```

## Step 3: the fee, and the money nobody needs
<!-- bite: f3ce6124-4aff-4f4d-a11b-c9fc51856f51 -->

`SeenPayment` gets the fee:

```java
package com.mamaput.mamaput.payments;

/** What the payment company says about a payment. status is their word, like "success". feesKobo is null before that. */
public record SeenPayment(String status, int amountKobo, String currency, Integer feesKobo) {
}
```

Paystack sends it as `fees`, in the answer to `verify` and in the webhook. So in `PaystackClient`:

```java
    record VerifyData(String status, int amount, String currency, Integer fees) {
    }
```

The last lines of `verify` pass it on. The payment that Paystack doesn't know gets `null`: `new VerifyData("unknown", 0, "NGN", null)`.

```java
        return new SeenPayment(answer.data().status(), answer.data().amount(), answer.data().currency(),
                answer.data().fees());
```

In `PaystackWebhookController`, `Charge` gets `Integer fees` as its last field, and passes on `charge.fees()`.

It's an `Integer` and not an `int`, because before a payment succeeds there's no fee, and Paystack sends `null`.

`Outcome` gets a new value, and an old one means less now:

```java
    SENT_BACK,
    /** Not the amount we asked for. Somebody must look. */
    NEEDS_A_PERSON,
```

And the end of `settle` in `PaymentsService`. Its constructor also takes a `Ledger ledger` and the `RefundsService refunds` from the next step:

```java
        if (seen.feesKobo() == null) {
            LOG.warn("Paystack didn't say what it kept of {}, so the books say 0", reference);
        }
        int feesKobo = seen.feesKobo() == null ? 0 : seen.feesKobo();
        return transactions.inTransaction(() -> {
            if (!payments.markSucceeded(reference)) {
                return Outcome.ALREADY_COUNTED;
            }
            ledger.post(Movement.capture(reference, payment.amountKobo(), feesKobo));   // it came, needed or not
            if (!orders.markPaid(payment.orderId(), payment.amountKobo() / 100)) {
                refunds.writeDown(payment, payment.amountKobo(), "not-needed", null);
                LOG.warn("{} goes back: order {} was paid before, or costs something else now",
                        reference, payment.orderId());
                return Outcome.SENT_BACK;
            }
            jobs.add(JobKind.SEND_RECEIPT, String.valueOf(payment.id()), Duration.ZERO);
            return Outcome.PAID;
```

```java
        });
    }
```

The old block that logged `GIVE MONEY BACK` is gone.

Look at the order of the lines. The money is written into the books *before* we ask if the order needs it. It really came, so it belongs there. Then it goes back, and that will be a second movement.

And everything is one transaction. If the program dies in the middle, nothing happened, and Paystack's next webhook starts again.

## Step 4: writing a refund down
<!-- bite: b303364d-0293-419c-baf3-8f4397f285e8 -->

A refund has a life of its own: `requested`, `sending`, `pending`, `processed` or `failed`.

```java
package com.mamaput.mamaput.payments;

/** status is requested, sending, pending, processed or failed. providerId is Paystack's number for it, once we know it. */
public record Refund(long id, long paymentId, int amountKobo, String reason, String status, String providerId) {
}
```

```java
package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Optional;

public interface RefundsRepository {

    /** requestedBy is null when the app decided it by itself. */
    Refund create(long paymentId, int amountKobo, String reason, Long requestedBy);

    Optional<Refund> findById(long id);

    List<Refund> ofPayment(long paymentId);

    /** From requested to sending. True only for the first caller, so only one may call Paystack. */
    boolean startSending(long id);

    /** From sending to pending: Paystack has it, and this is its number for it. */
    void markPending(long id, String providerId);

    /** From pending to processed. True only for the first caller. */
    boolean markProcessed(long id);

    /** True only for the first caller. */
    boolean markFailed(long id);

    /** The payments with a refund on its way. At most 100, the oldest first. */
    List<String> referencesOnTheWay();
}
```

`PgRefundsRepository.java`. Every change says from which status it may come, so two workers can't both do it:

```java
package com.mamaput.mamaput.payments;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgRefundsRepository implements RefundsRepository {

    private static final String COLUMNS = "id, payment_id, amount_kobo, reason, status, provider_id";

    private final NamedParameterJdbcTemplate jdbc;

    public PgRefundsRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static Refund toRefund(ResultSet rs) throws SQLException {
        return new Refund(rs.getLong("id"), rs.getLong("payment_id"), rs.getInt("amount_kobo"),
                rs.getString("reason"), rs.getString("status"), rs.getString("provider_id"));
    }

    @Override
    public Refund create(long paymentId, int amountKobo, String reason, Long requestedBy) {
        Map<String, Object> values = new HashMap<>();   // Map.of doesn't take null, and requestedBy may be null
        values.put("paymentId", paymentId);
        values.put("amountKobo", amountKobo);
        values.put("reason", reason);
        values.put("requestedBy", requestedBy);
        return jdbc.queryForObject("INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by) "
                + "VALUES (:paymentId, :amountKobo, :reason, :requestedBy) RETURNING " + COLUMNS,
                values, (rs, rowNum) -> toRefund(rs));
    }

    @Override
    public Optional<Refund> findById(long id) {
        return jdbc.query("SELECT " + COLUMNS + " FROM refunds WHERE id = :id",
                Map.of("id", id), (rs, rowNum) -> toRefund(rs)).stream().findFirst();
    }

    @Override
    public List<Refund> ofPayment(long paymentId) {
        return jdbc.query("SELECT " + COLUMNS + " FROM refunds WHERE payment_id = :paymentId ORDER BY id",
                Map.of("paymentId", paymentId), (rs, rowNum) -> toRefund(rs));
    }

    @Override
    public boolean startSending(long id) {
        return jdbc.update("UPDATE refunds SET status = 'sending' WHERE id = :id AND status = 'requested'",
                Map.of("id", id)) == 1;
    }

    @Override
    public void markPending(long id, String providerId) {
        jdbc.update("UPDATE refunds SET status = 'pending', provider_id = :providerId "
                + "WHERE id = :id AND status = 'sending'", Map.of("id", id, "providerId", providerId));
    }

    @Override
    public boolean markProcessed(long id) {
        return jdbc.update("UPDATE refunds SET status = 'processed' WHERE id = :id AND status = 'pending'",
                Map.of("id", id)) == 1;
    }

    @Override
    public boolean markFailed(long id) {
        return jdbc.update("UPDATE refunds SET status = 'failed' WHERE id = :id AND status IN ('sending', 'pending')",
                Map.of("id", id)) == 1;
    }

    @Override
    public List<String> referencesOnTheWay() {
        return jdbc.queryForList("SELECT p.reference FROM refunds r JOIN payments p ON p.id = r.payment_id "
                + "WHERE r.status IN ('sending', 'pending') GROUP BY p.reference ORDER BY min(r.id) LIMIT 100",
                Map.of(), String.class);
    }
}
```

`InMemoryRefundsRepository.java`:

```java
package com.mamaput.mamaput.payments;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryRefundsRepository implements RefundsRepository {

    private final Map<Long, Refund> byId = new LinkedHashMap<>();
    private final PaymentsRepository payments;

    public InMemoryRefundsRepository(PaymentsRepository payments) {
        this.payments = payments;
    }

    @Override
    public synchronized Refund create(long paymentId, int amountKobo, String reason, Long requestedBy) {
        Refund refund = new Refund(byId.size() + 1, paymentId, amountKobo, reason, "requested", null);
        byId.put(refund.id(), refund);
        return refund;
    }

    @Override
    public synchronized Optional<Refund> findById(long id) {
        return Optional.ofNullable(byId.get(id));
    }

    @Override
    public synchronized List<Refund> ofPayment(long paymentId) {
        return byId.values().stream().filter(refund -> refund.paymentId() == paymentId).toList();
    }

    @Override
    public boolean startSending(long id) {
        return change(id, Set.of("requested"), "sending", null);
    }

    @Override
    public void markPending(long id, String providerId) {
        change(id, Set.of("sending"), "pending", providerId);
    }

    @Override
    public boolean markProcessed(long id) {
        return change(id, Set.of("pending"), "processed", null);
    }

    @Override
    public boolean markFailed(long id) {
        return change(id, Set.of("sending", "pending"), "failed", null);
    }

    private synchronized boolean change(long id, Set<String> from, String to, String providerId) {
        Refund old = byId.get(id);
        if (!from.contains(old.status())) {
            return false;
        }
        byId.put(id, new Refund(id, old.paymentId(), old.amountKobo(), old.reason(), to,
                providerId == null ? old.providerId() : providerId));
        return true;
    }

    @Override
    public synchronized List<String> referencesOnTheWay() {
        return byId.values().stream().filter(refund -> Set.of("sending", "pending").contains(refund.status()))
                .map(refund -> payments.findById(refund.paymentId()).orElseThrow().reference()).distinct().toList();
    }
}
```

In `PaymentsRepository` there's one new method, `Optional<Payment> findByReferenceForUpdate(String reference)`. In `PgPaymentsRepository`:

```java
    @Override
    public Optional<Payment> findByReferenceForUpdate(String reference) {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE reference = :reference FOR UPDATE",
                Map.of("reference", reference), (rs, rowNum) -> toPayment(rs)).stream().findFirst();
    }
```

In memory it just calls `findByReference`.

Two exceptions say no:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class PaymentNotSucceededException extends ApiException {

    public PaymentNotSucceededException() {
        super(ErrorKind.CONFLICT, "payment-not-succeeded", "No money came in with this payment, so none can go back.");
    }
}
```

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class RefundTooLargeException extends ApiException {

    public RefundTooLargeException(int leftKobo) {
        super(ErrorKind.RULE_BROKEN, "refund-too-large",
                "Only " + leftKobo + " kobo of this payment can still go back.");
    }
}
```

What the staff sees:

```java
package com.mamaput.mamaput.payments;

public record RefundView(long id, int amountKobo, String reason, String status) {

    static RefundView of(Refund refund) {
        return new RefundView(refund.id(), refund.amountKobo(), refund.reason(), refund.status());
    }
}
```

And `RefundsService.java`. This is the whole file. Read `request` and `writeDown` now, and `check` in step 6:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.List;
import java.util.Optional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class RefundsService {

    private static final Logger LOG = LoggerFactory.getLogger(RefundsService.class);

    private final PaymentsRepository payments;
    private final RefundsRepository refunds;
    private final Ledger ledger;
    private final PaymentProvider provider;
    private final Transactions transactions;
    private final JobsStore jobs;

    public RefundsService(PaymentsRepository payments, RefundsRepository refunds, Ledger ledger,
                          PaymentProvider provider, Transactions transactions, JobsStore jobs) {
        this.payments = payments;
        this.refunds = refunds;
        this.ledger = ledger;
        this.provider = provider;
        this.transactions = transactions;
        this.jobs = jobs;
    }

    /** Somebody from the staff gives money back. */
    public RefundView request(AuthUser actor, String reference, int amountKobo) {
        return transactions.inTransaction(() -> {
            Payment payment = payments.findByReferenceForUpdate(reference).orElseThrow(PaymentNotFoundException::new);
            if (!payment.status().equals("succeeded")) {
                throw new PaymentNotSucceededException();
            }
            int given = refunds.ofPayment(payment.id()).stream()
                    .filter(refund -> !refund.status().equals("failed")).mapToInt(Refund::amountKobo).sum();
            if (amountKobo > payment.amountKobo() - given) {
                throw new RefundTooLargeException(payment.amountKobo() - given);
            }
            return RefundView.of(writeDown(payment, amountKobo, "staff", actor.id()));
        });
    }

    /** The refund and its job. Call this inside a transaction, so that there's never one without the other. */
    Refund writeDown(Payment payment, int amountKobo, String reason, Long requestedBy) {
        Refund refund = refunds.create(payment.id(), amountKobo, reason, requestedBy);
        jobs.add(JobKind.SEND_REFUND, String.valueOf(refund.id()), Duration.ZERO);
        return refund;
    }

    public List<RefundView> of(String reference) {
        Payment payment = payments.findByReference(reference).orElseThrow(PaymentNotFoundException::new);
        return refunds.ofPayment(payment.id()).stream().map(RefundView::of).toList();
    }

    /** Asks Paystack what became of the refunds of this payment. It may be called as often as you like. */
    public void check(String reference) {
        if (payments.findByReference(reference).isEmpty()) {
            LOG.warn("news about a refund of a payment we never started: {}", reference);
            return;
        }
        List<SeenRefund> theirs = provider.refundsOf(reference);   // first the slow call, then the lock
        transactions.inTransaction(() -> {
            Payment payment = payments.findByReferenceForUpdate(reference).orElseThrow();
            for (SeenRefund seen : theirs) {
                ours(payment, seen).ifPresentOrElse(refund -> update(refund, seen), () -> LOG.warn(
                        "Paystack has a refund {} for {} that we didn't ask for", seen.providerId(), reference));
            }
            return null;
        });
    }

    /** The refund with their number. Or else one we sent without hearing the number, if the amount is the same. */
    private Optional<Refund> ours(Payment payment, SeenRefund seen) {
        List<Refund> ours = refunds.ofPayment(payment.id());
        return ours.stream().filter(refund -> seen.providerId().equals(refund.providerId())).findFirst()
                .or(() -> ours.stream().filter(refund -> refund.status().equals("sending")
                        && refund.amountKobo() == seen.amountKobo()).findFirst());
    }

    private void update(Refund refund, SeenRefund seen) {
        refunds.markPending(refund.id(), seen.providerId());   // changes nothing if we knew the number
        switch (seen.status()) {
            case "processed" -> {
                if (refunds.markProcessed(refund.id())) {
                    ledger.post(Movement.refund(refund.id(), refund.amountKobo()));
                }
            }
            case "failed" -> {
                if (refunds.markFailed(refund.id())) {
                    LOG.error("the bank didn't take refund {}: the money is back with us", refund.id());
                }
            }
            case "needs-attention" -> LOG.error("refund {} needs the customer's bank details, see Paystack", refund.id());
            default -> { }   // "pending" or "processing": we ask again later
        }
    }
}
```

Try `request` with numbers. 300,000 came in. 100,000 went back, and another refund of 50,000 failed. How much is left? The failed one doesn't count, because that money never moved: 300,000 − 100,000 = 200,000. So 200,000 is fine, and 200,001 is refused.

**Why lock the payment?** Two cooks press the button at the same moment. Without the lock, both read "200,000 left", and both send it. With `FOR UPDATE`, the second one waits until the first is done, and then reads 0.

## Step 5: sending it, but never twice
<!-- bite: 9ba0dd4f-5546-430a-834e-cf49946146b5 -->

`JobKind` gets `SEND_REFUND("send-refund", 1, 5)`. `PaymentProvider` gets two methods:

```java
    /** Gives money back, and returns their number for this refund. Calling it twice gives it back twice. */
    String refund(String reference, int amountKobo);
```

```java
    /** All refunds they have for this payment. */
    List<SeenRefund> refundsOf(String reference);
```

```java
package com.mamaput.mamaput.payments;

/** What the payment company says about a refund. status is their word, like "pending" or "processed". */
public record SeenRefund(String providerId, int amountKobo, String status) {
}
```

```java
package com.mamaput.mamaput.payments;

/** The payment company said no. That's an answer, so we know that no money moved. */
public class RefundRefusedException extends RuntimeException {

    public RefundRefusedException(String message) {
        super(message);
    }
}
```

In `PaystackClient`:

```java
    record RefundAnswer(RefundData data) {
    }

    record RefundsAnswer(List<RefundData> data) {
    }

    record RefundData(long id, int amount, String status) {
```

```java
    }
```

```java
    @Override
    public String refund(String reference, int amountKobo) {
        RefundAnswer answer = ask(() -> {
            try {
                return paystack.post()
                        .uri("/refund")
                        .contentType(MediaType.APPLICATION_JSON)
                        .body(Map.of("transaction", reference, "amount", amountKobo))
                        .retrieve()
                        .body(RefundAnswer.class);
            } catch (HttpClientErrorException ex) {   // any 4xx: they understood us, and said no
                throw new RefundRefusedException("status " + ex.getStatusCode().value());
            }
        });
        if (answer == null || answer.data() == null) {
            LOG.warn("Paystack gave no number for a refund of {}", reference);
            throw new PaymentCompanyException();
        }
        return String.valueOf(answer.data().id());
    }
```

```java
    @Override
    public List<SeenRefund> refundsOf(String reference) {
        RefundsAnswer answer = ask(() -> paystack.get()
                .uri("/refund?reference={reference}", reference)
                .retrieve()
                .body(RefundsAnswer.class));
        if (answer == null || answer.data() == null) {
            LOG.warn("Paystack said nothing about the refunds of {}", reference);
            throw new PaymentCompanyException();
        }
        return answer.data().stream()
                .map(refund -> new SeenRefund(String.valueOf(refund.id()), refund.amount(), refund.status())).toList();
    }
```

There are two very different ways to fail here. A `400` means **no**: Paystack understood, and no money moved. A timeout means **we don't know**. Maybe they never heard us. Maybe the money is already on its way.

`RefundJob.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** Sends a refund to Paystack: once, or not at all. Never twice. */
@Component
public class RefundJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(RefundJob.class);

    private final RefundsRepository refunds;
    private final PaymentsRepository payments;
    private final PaymentProvider provider;

    public RefundJob(RefundsRepository refunds, PaymentsRepository payments, PaymentProvider provider) {
        this.refunds = refunds;
        this.payments = payments;
        this.provider = provider;
    }

    @Override
    public JobKind kind() {
        return JobKind.SEND_REFUND;
    }

    @Override
    public void run(String refundId) {
        Refund refund = refunds.findById(Long.parseLong(refundId)).orElseThrow();
        String reference = payments.findById(refund.paymentId()).orElseThrow().reference();
        if (!refunds.startSending(refund.id())) {
            return;   // an earlier try came this far, and nobody knows how much further
        }
        try {
            refunds.markPending(refund.id(), provider.refund(reference, refund.amountKobo()));
        } catch (RefundRefusedException ex) {
            refunds.markFailed(refund.id());
            LOG.error("Paystack refused refund {} of {}: {}", refund.id(), reference, ex.getMessage());
        } catch (PaymentCompanyException ex) {
            LOG.error("NO ANSWER about refund {} of {}: it stays in sending until we know more", refund.id(), reference);
        }
    }
}
```

With a receipt we said: send first, then mark it. Two receipts are better than none. With money it's the other way round: **mark first, then send**.

| If the program dies in between | Mark, then send | Send, then mark |
|---|---|---|
| What happens | The money may not go out | The money may go out twice |
| How you fix it | Look, and send it again | Ask the customer to give it back |

So this job isn't "at least once" like the others. It's "at most once". It never throws when there's no answer, because a job that throws is tried again.

## Seeing a refund's life
<!-- bite: 2e4a37c0-8e28-4d6f-b411-559b9c4867d7 -->

![The life of a refund. It starts as requested. The job marks it as sending before it calls Paystack. If Paystack gives a number, it becomes pending, and if it says no, failed. Without an answer it stays in sending and is never sent again, until we find it in Paystack's list. When the bank is done, pending becomes processed, and only then it goes into the books. If the bank refuses, it becomes failed.](../../../images/sb8-refund-states.svg)

## Step 6: what became of it?
<!-- bite: 991f59dd-1005-46f7-ada4-187344bc2a00 -->

A bank needs days for a refund. Then Paystack sends a webhook, `refund.processed` or `refund.failed`. This is [the example from their documentation](https://docs-v2.paystack.com/docs/payments/refunds/), shortened:

```json
{"event": "refund.processed", "data": {"status": "processed",
 "transaction_reference": "T2154954_412829_3be32076_6lcg3", "refund_reference": "132013318360",
 "amount": "5000", "currency": "NGN"}}
```

Look for the number that `POST /refund` gave us. It isn't there. The news says which *payment* it's about, but a payment can have three refunds. So which one is done?

We don't guess. We take the news as a hint, and ask for the list: `GET /refund?reference=…`. That list has the numbers. In `PaystackWebhookController`, which now also gets the `RefundsService`:

```java
            String name = event.path("event").asString("");
            if (name.startsWith("refund.")) {
                // The news doesn't say which refund it means. So we only take the hint, and ask.
                refundsService.check(event.path("data").path("transaction_reference").asString(""));
                return;
            }
            if (!name.equals("charge.success")) {
```

Now read `check` in `RefundsService` again:

1. It asks first, and takes the lock afterwards. Otherwise a slow Paystack would hold our lock for ten seconds.
2. It finds the refund by its number. If we never heard the number, it looks for one in `sending` with the same amount. That's how a refund without an answer finds its way home.
3. It writes into the books only when the refund is `processed`. Until then the money hasn't moved. And `markProcessed` is true only once, so the books get it once.

Somebody could also press "Refund" on Paystack's website. We only log that, so our books are wrong until a person corrects them.

Webhooks get lost. So `CheckPaymentsJob`, which runs every hour, also asks about refunds. It gets two more fields, `RefundsRepository refunds` and `RefundsService refundsService`, and this before the last log line:

```java
        for (String reference : refunds.referencesOnTheWay()) {
            try {
                refundsService.check(reference);
            } catch (PaymentCompanyException ex) {
                if (++noAnswer == 5) {
                    throw ex;
                }
            }
        }
```

## Step 7: two routes for the staff
<!-- bite: 8bf142be-0ba8-4e71-914a-3eeaeab4f76d -->

A new permission in `Action`, and `PAYMENTS_REFUND` in the first line of the `switch` in `Policy`, next to `JOBS_READ`:

```java
    PAYMENTS_REFUND("payments:refund");
```

```java
package com.mamaput.mamaput.payments;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

public record RefundRequest(@NotNull @Positive Integer amountKobo) {
}
```

In `PaymentsController`, which also gets the `RefundsService`:

```java
    @Operation(summary = "Give money back, all of it or a part. 202: it's on its way, but not there yet.")
    @PostMapping("/payments/{reference}/refunds")
    @RequiresPermission(Action.PAYMENTS_REFUND)
    public ResponseEntity<Envelope<RefundView>> refund(AuthUser currentUser, @PathVariable String reference,
``` refund(>>

```java
    @Operation(summary = "What went back of this payment? status is requested, sending, pending, processed or failed.")
    @GetMapping("/payments/{reference}/refunds")
    @RequiresPermission(Action.PAYMENTS_REFUND)
    public Envelope<List<RefundView>> refunds(@PathVariable String reference) {
        return new Envelope<>(refundsService.of(reference), null);
    }
``` refunds(>>

The answer is `202 Accepted`, not `201`. It means: we've written it down, but it isn't done. The header `Location` says where you can look.

A double tap on "Refund" mustn't make two. In `IdempotencyFilter`:

```java
    // The POSTs that must not happen twice: placing an order, paying for one, giving money back.
    private static final Pattern ROUTES = Pattern.compile("/orders|/orders/\\d+/payments|/payments/[^/]+/refunds");
```

## Step 8: the tests, and a fake that gives money back
<!-- bite: ee9d180a-df6e-484f-b073-f594776af0af -->

We still have no real Paystack. `tools/FakePaystack.java` learns to report fees and to give money back. This is new in it:

```java
    record Sale(String email, int amount, String status) {

        /** 1.5 % and 100 naira on top, but no 100 naira below 2,500, and never more than 2,000. */
        int fees() {
            return Math.min(200_000, amount * 15 / 1000 + (amount < 250_000 ? 0 : 10_000));
        }
    }
```

```java
    record Refund(int id, String reference, int amount, String status) {
    }
```

```java
    static final Map<Integer, Refund> REFUNDS = new ConcurrentHashMap<>();
    static volatile String mood = "normal";   // or "slow", "broken", "silent" (no webhooks), "bank-says-no" (refunds fail)
```

```java
        server.createContext("/refund", FakePaystack::refund);
```

```java
    static String json(String reference, Sale sale) {
        return "{\"reference\":\"%s\",\"status\":\"%s\",\"amount\":%d,\"currency\":\"NGN\",\"fees\":%s}"
                .formatted(reference, sale.status(), sale.amount(), sale.status().equals("success") ? sale.fees() : null);
    }

    /** POST asks for a refund. GET ?reference=… lists the refunds of one payment. */
    static void refund(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        if (call.getRequestMethod().equals("GET")) {
            String reference = call.getRequestURI().getQuery().replace("reference=", "");
            answer(call, 200, "application/json", REFUNDS.values().stream().filter(one -> one.reference().equals(reference))
                    .map(FakePaystack::json).collect(Collectors.joining(",", "{\"status\":true,\"data\":[", "]}")));
            return;
        }
        String body = new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        Refund refund = accept(field(body, "transaction"), Integer.parseInt(field(body, "amount")));
        if (refund == null) {
            answer(call, 400, "application/json", "{\"status\":false,\"message\":\"This can't be refunded\"}");
            return;
        }
        Thread.startVirtualThread(() -> finish(refund));   // even if the shop has stopped waiting for our answer
        answer(call, 200, "application/json", "{\"status\":true,\"data\":" + json(refund) + "}");
    }

    static synchronized Refund accept(String reference, int amount) {
        Sale sale = SALES.get(reference);
        int given = REFUNDS.values().stream().filter(one -> one.reference().equals(reference)
                && !one.status().equals("failed")).mapToInt(Refund::amount).sum();
        if (sale == null || !sale.status().equals("success") || given + amount > sale.amount()) {
            return null;
        }
        Refund refund = new Refund(3_018_284 + REFUNDS.size(), reference, amount, "pending");
        REFUNDS.put(refund.id(), refund);
        return refund;
    }

    /** The bank needs a second. In real life it's days. */
    static void finish(Refund refund) {
        try {
            Thread.sleep(1000);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        }
        String status = mood.equals("bank-says-no") ? "failed" : "processed";
        REFUNDS.put(refund.id(), new Refund(refund.id(), refund.reference(), refund.amount(), status));
        System.out.println("refund " + refund.id() + " of " + refund.reference() + " is " + status);
        if (!mood.equals("silent")) {   // like the real news: no id, and the amount is a text
            sendWebhook(refund.reference(), "refund." + status, """
                    {"status":"%s","transaction_reference":"%s","refund_reference":null,"amount":"%d","currency":"NGN"}"""
                    .formatted(status, refund.reference(), refund.amount()));
        }
    }

    static String json(Refund refund) {
        return "{\"id\":%d,\"amount\":%d,\"status\":\"%s\",\"currency\":\"NGN\"}"
                .formatted(refund.id(), refund.amount(), refund.status());
    }

    /** Tells the shop about it, signed with the key we share. The real Paystack tries again if this fails. */
    static void sendWebhook(String reference, String event, String data) {
```

```java
        String body = "{\"event\":\"" + event + "\",\"data\":" + data + "}";
```

The rest of `sendWebhook` stays. `pay` now calls `sendWebhook(reference, "charge.success", json(reference, SALES.get(reference)))`, and there's one more import, `java.util.stream.Collectors`.

`LedgerTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class LedgerTest {

    @Autowired
    Ledger ledger;

    @Autowired
    JdbcTemplate jdbc;

    @Test
    void aMovementThatLosesMoneyCannotBeMade() {
        assertThrows(IllegalArgumentException.class, () -> new Movement("lost",
                Map.of(Account.CUSTOMERS, -300_000L, Account.MAMA_PUT, 285_500L)));
    }

    @Test
    void theSameMovementIsWrittenDownOnce() {
        String reference = UUID.randomUUID().toString();
        assertTrue(ledger.post(Movement.capture(reference, 300_000, 14_500)));
        assertFalse(ledger.post(Movement.capture(reference, 300_000, 14_500)));
        assertEquals(3, jdbc.queryForObject("SELECT count(*) FROM ledger_entries JOIN ledger_movements m "
                + "ON m.id = movement_id WHERE m.reference = ?", Integer.class, "capture:" + reference));
    }

    @ParameterizedTest
    @ValueSource(strings = {"UPDATE ledger_entries SET amount_kobo = 0", "DELETE FROM ledger_entries",
            "UPDATE ledger_movements SET reference = 'x'", "TRUNCATE ledger_movements, ledger_entries"})
    void nobodyChangesTheBooks(String sql) {
        String answer = assertThrows(DataAccessException.class, () -> jdbc.update(sql)).getMessage();
        assertTrue(answer.contains("the ledger never changes"), answer);
    }
}
```

`RefundsTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** Every test starts with a payment of 300,000 kobo that has come in. */
@SpringBootTest
@ActiveProfiles("postgres")
class RefundsTest {

    @Autowired
    RefundsService service;

    @Autowired
    RefundJob job;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    PaymentProvider paystack;

    AuthUser cook;
    long dishId;
    long orderId;
    String reference;

    @BeforeEach
    void aPaymentCameIn() {
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira) "
                + "VALUES ('Refund test rice', 3000) RETURNING id", Long.class);
        orderId = jdbc.queryForObject("INSERT INTO orders (dish_id, quantity, total_naira) "
                + "VALUES (?, 1, 3000) RETURNING id", Long.class, dishId);
        reference = newPayment();
    }

    private String newPayment() {
        String made = payments.create(orderId, "mp-" + UUID.randomUUID(), 300_000).reference();
        payments.markSucceeded(made);
        return made;
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM refunds WHERE payment_id IN (SELECT id FROM payments WHERE order_id = ?)", orderId);
        jdbc.update("DELETE FROM payments WHERE order_id = ?", orderId);
        jdbc.update("DELETE FROM orders WHERE id = ?", orderId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private long ask(int amountKobo) {
        return service.request(cook, reference, amountKobo).id();
    }

    private String statusOf(long id) {
        return service.of(reference).stream().filter(refund -> refund.id() == id).findFirst().orElseThrow().status();
    }

    private int inTheBooks(long id) {
        return jdbc.queryForObject("SELECT count(*) FROM ledger_movements WHERE reference = ?", Integer.class, "refund:" + id);
    }

    @Test
    void neverGivesBackMoreThanCameIn() {
        ask(100_000);
        assertEquals("Only 200000 kobo of this payment can still go back.",
                assertThrows(RefundTooLargeException.class, () -> ask(200_001)).getMessage());
        ask(200_000);
        assertThrows(RefundTooLargeException.class, () -> ask(1));
    }

    @Test
    void tenCooksAtOnceGiveItBackOnce() throws Exception {
        for (int round = 0; round < 20; round++) {
            String paid = newPayment();
            CountDownLatch start = new CountDownLatch(1);
            List<Future<RefundView>> answers = new ArrayList<>();
            try (var threads = Executors.newFixedThreadPool(10)) {
                for (int i = 0; i < 10; i++) {
                    answers.add(threads.submit(() -> {
                        start.await();
                        return service.request(cook, paid, 300_000);
                    }));
                }
                start.countDown();
            }
            assertEquals(1, answers.stream().filter(answer -> answer.state() == Future.State.SUCCESS).count());
        }
    }

    @Test
    void noMoneyCameSoNoneGoesBack() {
        String started = payments.create(orderId, "mp-" + UUID.randomUUID(), 300_000).reference();
        assertThrows(PaymentNotSucceededException.class, () -> service.request(cook, started, 1));
        assertThrows(PaymentNotFoundException.class, () -> service.request(cook, "mp-nobody", 1));
    }

    @Test
    void theBooksChangeOnlyWhenPaystackIsDone() {
        when(paystack.refund(reference, 50_000)).thenReturn("no-1-" + reference);
        long id = ask(50_000);
        job.run(String.valueOf(id));
        assertEquals("pending", statusOf(id));
        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-1-" + reference, 50_000, "processing")),
                List.of(new SeenRefund("no-1-" + reference, 50_000, "processed")));
        service.check(reference);
        assertEquals(0, inTheBooks(id));
        service.check(reference);
        service.check(reference);
        assertEquals("processed", statusOf(id));
        assertEquals(1, inTheBooks(id));
    }

    @Test
    void withoutAnAnswerItIsNeverSentAgain() {
        when(paystack.refund(any(), anyInt())).thenThrow(new PaymentCompanyException());
        long id = ask(50_000);
        job.run(String.valueOf(id));
        job.run(String.valueOf(id));
        verify(paystack, times(1)).refund(reference, 50_000);
        assertEquals("sending", statusOf(id));

        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-5-" + reference, 70_000, "processed")));
        service.check(reference);
        assertEquals("sending", statusOf(id));   // that's another one, so they don't know ours
        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-2-" + reference, 50_000, "pending")));
        service.check(reference);
        assertEquals("pending", statusOf(id));   // they had it all the time
    }

    @Test
    void aRefusedRefundDoesNotCount() {
        when(paystack.refund(any(), anyInt())).thenThrow(new RefundRefusedException("status 400"));
        long id = ask(300_000);
        job.run(String.valueOf(id));
        assertEquals("failed", statusOf(id));
        ask(300_000);   // so it can be asked for again
    }

    @Test
    void aFailedOrForeignRefundStaysOutOfTheBooks() {
        when(paystack.refund(reference, 50_000)).thenReturn("no-3-" + reference);
        long id = ask(50_000);
        job.run(String.valueOf(id));
        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-3-" + reference, 50_000, "failed"),
                new SeenRefund("no-4-" + reference, 70_000, "processed")));   // somebody used Paystack's website
        service.check(reference);
        assertEquals("failed", statusOf(id));
        assertEquals(0, inTheBooks(id));
    }
}
```

**The old tests need changes, too:**

1. `SeenPayment` has a fourth value. In `SettleTest`, `ReceiptTest`, `CheckPaymentsJobTest`, `PaystackWebhookTest` and `PaystackClientTest`, add a fee such as `1_500`. Use `null` where the status isn't `success`. In the two Paystack tests, also add `"fees"` to the JSON.
2. In `SettleTest`, money that isn't needed is now `SENT_BACK`. `cleanUp` must delete the refunds first:

```java
        jdbc.update("DELETE FROM refunds WHERE payment_id IN (SELECT id FROM payments WHERE order_id = ?)", order.id());
```

```java
    @Test
    void payingInTwoTabsSendsTheSecondBackOnce() {
        String otherTab = newPayment();
        assertEquals(Outcome.PAID, service.settle(reference, PAID));
        assertEquals(Outcome.SENT_BACK, service.settle(otherTab, PAID));
        assertEquals(Outcome.ALREADY_COUNTED, service.settle(otherTab, PAID));
        assertEquals(1, jdbc.queryForObject("SELECT count(*) FROM refunds r JOIN jobs j ON j.about = r.id::text "
                + "AND j.kind = 'send-refund' WHERE r.amount_kobo = 100000 AND r.reason = 'not-needed' "
                + "AND r.payment_id = (SELECT id FROM payments WHERE reference = ?)", Integer.class, otherTab));
    }
```

```java
    @Test
    void theBooksSayWhereEveryKoboWent() {
        service.settle(reference, PAID);
        service.settle(reference, PAID);
        assertEquals(List.of("customers -100000", "mama_put 98500", "paystack_fees 1500"), jdbc.queryForList(
                "SELECT account || ' ' || amount_kobo FROM ledger_entries JOIN ledger_movements m ON m.id = movement_id "
                        + "WHERE m.reference = 'capture:' || ? ORDER BY account", String.class, reference));
    }
```

3. `PaystackWebhookTest` needs a `@MockitoBean RefundsService refunds`, and:

```java
    @Test
    void newsAboutARefundIsAHintToAsk() throws Exception {
        String refund = """
                {"event": "refund.processed", "data": {"status": "processed", "transaction_reference": "mp-1-x",
                 "refund_reference": "132013318360", "amount": "50000", "currency": "NGN"}}""";
        assertEquals(401, send(refund, "not a signature"));
        verify(refunds, never()).check(any());
        assertEquals(200, send(refund, sign(refund)));
        verify(refunds).check("mp-1-x");
    }
```

4. In `CheckPaymentsJobTest`, build the job with the two new things:

```java
    private final RefundsRepository refunds = new InMemoryRefundsRepository(payments);
    private final RefundsService refundsService = mock(RefundsService.class);
    private final CheckPaymentsJob job = new CheckPaymentsJob(payments, service, provider, refunds, refundsService);
```

```java
    @Test
    void asksAboutRefundsThatAreOnTheirWay() {
        startPayments(2);
        when(provider.verify(anyString())).thenReturn(PAID);
        refunds.startSending(refunds.create(1, 500, "staff", 1L).id());
        refunds.create(2, 500, "staff", 1L);   // not sent yet, so there's nothing to ask
        job.run("this hour");
        verify(refundsService).check("mp-1");
        verify(refundsService, never()).check("mp-2");
    }
```

5. `PaystackClientTest` also gets:

```java
    @Test
    void asksForARefundAndReadsTheirNumber() {
        paystack.expect(requestTo("https://paystack.test/refund"))
                .andExpect(content().json("""
                        {"transaction": "mp-42-x", "amount": 50000}"""))
                .andRespond(withSuccess("""
                        {"status": true, "data": {"id": 3018284, "amount": 50000, "status": "pending"}}""",
                        MediaType.APPLICATION_JSON));
        assertEquals("3018284", client.refund("mp-42-x", 50_000));
    }
```

```java
    @Test
    void aNoIsNotTheSameAsNoAnswer() {
        paystack.expect(requestTo("https://paystack.test/refund")).andRespond(withBadRequest());
        assertThrows(RefundRefusedException.class, () -> client.refund("mp-42-x", 50_000));
        paystack.reset();
        paystack.expect(requestTo("https://paystack.test/refund")).andRespond(withServerError());
        assertThrows(PaymentCompanyException.class, () -> client.refund("mp-42-x", 50_000));
    }
```

```java
    @Test
    void readsAllRefundsOfAPayment() {
        paystack.expect(requestTo("https://paystack.test/refund?reference=mp-42-x")).andRespond(withSuccess("""
                {"status": true, "data": [{"id": 7, "amount": 50000, "status": "processed"}]}""",
                MediaType.APPLICATION_JSON));
        assertEquals(List.of(new SeenRefund("7", 50_000, "processed")), client.refundsOf("mp-42-x"));
    }
```

6. There are 46 routes now, in `RouteAuditTest` and `OpenApiContractTest`. `RouteAuditTest` also wants the new permission in its map, and `PermissionsTableTest` two new lines:

```java
                Action.PAYMENTS_REFUND, Set.of("GET /payments/{reference}/refunds", "POST /payments/{reference}/refunds"),
```

```text
            GET    /payments/{reference}/refunds | 401  | 403      | in    | in
            POST   /payments/{reference}/refunds | 401  | 403      | in    | in
```

## Trying it
<!-- bite: d60006a8-c61a-491b-a096-7b1208796909 -->

We started three programs: the app, a worker, and the fake Paystack. Ada opened order 1 (₦3,000) in two tabs and paid in both. This question shows what's in the books:

```sql
SELECT account, sum(amount_kobo) FROM ledger_entries GROUP BY account ORDER BY account;
```

| After | customers | mama_put | paystack_fees |
|---|---|---|---|
| the first payment | −300,000 | 285,500 | 14,500 |
| the second payment | −600,000 | 571,000 | 29,000 |
| the second went back by itself | −300,000 | 271,000 | 29,000 |
| Tunde gave ₦500 back | −250,000 | 221,000 | 29,000 |

Then Tunde asked for too much:

```json
{"title":"Refund too large","status":422,"detail":"Only 250000 kobo of this payment can still go back.","code":"refund-too-large"}
```

Now the interesting one. We made the fake slow, so that it answers after 30 seconds. Our app waits only 10. Tunde asked for ₦200. After 11 seconds the worker wrote:

```text
ERROR … RefundJob : NO ANSWER about refund 3 of mp-1-db484b5a-…: it stays in sending until we know more
INFO  … Worker    : send-refund 3: done
```

A program that tries again would now send a second ₦200. Ours waited. And 32 seconds after Tunde's tap, the refund was `processed`. The fake had it all the time. Its webhook came, we asked for the list, and there it was.

This one should never find anything. If it does, stop and look, because money got lost:

```sql
SELECT movement_id FROM ledger_entries GROUP BY movement_id HAVING sum(amount_kobo) <> 0;
```

**What a person does** when a refund stays in `sending`, and Paystack's website doesn't show it either. Then it really never arrived, and it's safe to send it again:

```sql
UPDATE refunds SET status = 'requested' WHERE id = 3 AND status = 'sending';
UPDATE jobs SET status = 'waiting', attempts = 0, run_at = now() WHERE kind = 'send-refund' AND about = '3';
```

## The Java in this lesson
<!-- bite: cc87fee6-a589-4d8e-96b8-2653961385b4 -->

1. **`public Movement { … }`**: A constructor for a record, without the round brackets. It runs before the fields are set, so it's the right place to refuse nonsense.
2. **`Map.of(...)` and `null`**: `Map.of` doesn't allow `null`. A `HashMap` does.
3. **`ifPresentOrElse(a, b)`**: Does `a` with the value, or `b` if there's none.
4. **`.or(() -> …)`**: Another `Optional`, if the first one is empty.
5. **`FOR EACH STATEMENT`**: What a trigger does if you don't say `FOR EACH ROW`: it's called once for each command.

## Your project so far
<!-- bite: 056bb1c2-3adf-4a66-8413-488a161a3203 -->

```text
mama-put/
├── tools/FakePaystack.java                       ← + fees and refunds
└── src/
    ├── main/
    │   ├── java/com/mamaput/mamaput/
    │   │   ├── auth/Action.java · Policy.java    ← + PAYMENTS_REFUND
    │   │   ├── jobs/JobKind.java                 ← + SEND_REFUND
    │   │   ├── payments/
    │   │   │   ├── Account · Movement            ← NEW
    │   │   │   ├── Ledger · Pg… · InMemory…      ← NEW
    │   │   │   ├── Refund · RefundView · RefundRequest · SeenRefund   ← NEW
    │   │   │   ├── RefundsRepository · Pg… · InMemory…   ← NEW
    │   │   │   ├── RefundsService · RefundJob    ← NEW
    │   │   │   ├── three new exceptions          ← NEW
    │   │   │   ├── PaymentsService.java          ← books, and money that goes back
    │   │   │   ├── PaystackClient.java           ← + refund, refundsOf
    │   │   │   ├── PaystackWebhookController.java ← + refund.…
    │   │   │   ├── CheckPaymentsJob.java         ← + refunds
    │   │   │   └── PaymentsController.java       ← + two routes
    │   │   └── shared/IdempotencyFilter.java     ← + refunds
    │   └── resources/db/migration/V016__ledger_and_refunds.sql   ← NEW
    └── test/java/com/mamaput/mamaput/payments/
        ├── LedgerTest.java                       ← NEW
        └── RefundsTest.java                      ← NEW
```

## Common pitfalls
<!-- bite: 3abbfa69-2958-46d5-8438-5a7fb547e0d0 -->

1. **Keeping a balance in a column.** One day it disagrees with the entries.
2. **Correcting an old line.** Then nobody can see what happened. Add a movement that puts it right.
3. **Trying a refund again after a timeout.** That's how money goes out twice.
4. **Writing it into the books when the staff asks.** The bank may still say no.
5. **Trusting the news to name the refund.** It names the payment. Ask for the list.

What this version doesn't do:

- A refund doesn't change the order. A paid order whose money went back still looks paid, and Mama's daily summary still counts it.
- Paystack can answer `needs-attention`: then it wants the customer's bank account. We only log that.
- The customer gets no email about it. That's practice 2.
- Paystack gives nothing back [after a year](https://support.paystack.com/en/articles/2127106). It says no, and the refund is `failed`.

## Check your understanding
<!-- bite: 03bfcf73-65e0-4706-bfc2-e1432ca4c61c -->

Try each one before you open the answer.

1. <!-- q: open id="87d5788f" -->
   A payment of 250,000 kobo comes in, and Paystack reports a fee of 7,500 kobo. Write down the three entries, and check that they add up to zero.

   <details><summary>Answer</summary>

   `customers` −250,000, `mama_put` +242,500, `paystack_fees` +7,500. And 242,500 + 7,500 = 250,000, so the sum is zero.

   </details>

2. <!-- q: mcq id="df3e6c9f" -->
   Why does the ledger have no `balance` column?

   - [x] A stored balance can disagree with the entries, and their sum can't
   - [ ] PostgreSQL can't store negative numbers
   - [ ] Paystack sends the balance with every webhook
   - [ ] Adding up is faster than reading one number

   <details><summary>Answer</summary>

   If a bug changes one and not the other, you have two answers and don't know which is right. It does cost something: adding up many rows is slower than reading one.

   </details>

3. <!-- q: mcq id="8d5e9c40" -->
   The job marks a refund as `sending` and calls Paystack. After ten seconds there's still no answer. What does the job do?

   - [x] It leaves it in `sending` and doesn't send it again
   - [ ] It tries again at once, because Paystack surely never got it
   - [ ] It marks it as `failed`, so that somebody can ask for it again
   - [ ] It writes it into the books, because it probably worked

   <details><summary>Answer</summary>

   No answer means "we don't know". If the money is already on its way, sending again pays twice. Marking it as `failed` is just as dangerous, because then the staff may ask for it again.

   </details>

4. <!-- q: exact id="41639bdf" answer="288000" -->
   A payment of 400,000 kobo comes in, with a fee of 12,000. Then 100,000 go back. How many kobo of it does Mama have?

   <details><summary>Answer</summary>

   400,000 − 12,000 = 388,000 came in for her. 388,000 − 100,000 = **288,000**.

   </details>

5. <!-- q: exact id="bb32207c" answer="150000" -->
   A payment of 300,000 kobo has three refunds: `processed` 120,000, `pending` 30,000 and `failed` 90,000. How many kobo can still go back?

   <details><summary>Answer</summary>

   The failed one doesn't count. 300,000 − 120,000 − 30,000 = **150,000**. The one that's `pending` counts, although it isn't in the books yet.

   </details>

6. <!-- q: gap id="8057e65d" answers="processed" -->
   A refund goes into the ledger when its status becomes ___.

   <details><summary>Answer</summary>

   Processed. Before that, the money hasn't moved.

   </details>

7. <!-- q: open id="29428cad" -->
   Two cooks refund the whole payment at the same moment. What stops the second one, and where?

   <details><summary>Answer</summary>

   `findByReferenceForUpdate` in `request`. The first cook's transaction holds the row. The second one waits there. Then it adds up the refunds, sees the first one, and answers `refund-too-large`.

   </details>

## Practice
<!-- bite: 18b72658-404a-42e8-888f-fa187751f518 -->

1. Pay for one order in two tabs, and watch the money go back. Then make the fake `silent` and give ₦500 back. How long does the refund stay `pending`, and who finds it?
2. Send the customer an email when a refund is `processed`. In which transaction do you write the job down, so that the email comes once?
3. Tunde refunded the wrong payment, and the customer brought ₦500 back in cash. Which movement would you add? Do you need a new account?

**Done when** the double payment goes back without your help, a refund with a timeout goes out only once, and the question that should never find anything finds nothing.

## Before moving on
<!-- bite: 08483503-aeba-49ac-8a70-c90bf1454012 -->

Every kobo has a trail now: from the customer, to Mama and Paystack, and sometimes back.

But it's *our* trail. If Paystack counted something that we never heard of, all our sums are still zero.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/045-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]]. We put our books next to theirs.

## Related
<!-- bite: b72c2130-be80-4c1a-a1ea-af958c62e8c4 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Previous: Background Jobs 3]]
- [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]]: the lock that keeps two cooks apart

## About this lesson
<!-- bite: 776c2581-351d-4c37-b62a-91855657278d -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. The app, a worker and the fake Paystack ran as separate programs for "Trying it", with one refund that got no answer in time. The migration also ran on a database that already had a payment. The real Paystack was never called: the shape of its answers comes from its documentation. We broke it on purpose eleven times (no lock, failed refunds counted, sent twice, no answer taken for a no, a no taken for no answer, books too early, a double payment not in the books or not sent back, a movement that doesn't balance, books that can be changed, a refund matched without looking at the amount), and the tests noticed each one.
- **Level:** Advanced. Lesson 44, part 4 of 5 on payments, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers double entry, a ledger that only grows, refunds that never exceed the payment, sending at most once, and finding out what became of a refund.
