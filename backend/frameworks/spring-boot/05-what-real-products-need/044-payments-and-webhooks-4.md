---
id: abe9717e-aa20-4581-85b2-af3e7716486d
---

# Payments and Webhooks 4: Refunds and a Ledger That Balances

**A ledger is a list of every movement of money, written once and never changed.**

## Before you start
<!-- bite: bfeb978e-b7e2-4209-91f7-1f6e08a581d1 -->

You should have `settle`, `markSucceeded` and Paystack's webhook from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]], the job queue and its sweeper from [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs and Queues 2]], and `SELECT ... FOR UPDATE` from [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Record every movement of money as entries that add up to zero, in a ledger nobody edits.
2. Record Paystack's fee on each payment, so the books show what Mama really kept.
3. Refund all or part of a payment, without ever refunding more than was paid, and without sending a refund twice.

## What a ledger is
<!-- bite: c2f833cf-408d-4a90-bd6d-9660b44ae878 -->

Ada paid twice for one order. The cold suya needs ₦500 back. And Mama's accountant wants to know how much money Mama Put really kept last week, after Paystack's fees and every refund. Where in our database is that written down? Each movement is two or more entries, one per account it touches, and the entries of a movement always add up to zero: money leaving an account is negative, money arriving is positive. An account's balance isn't stored anywhere; it's the sum of its entries. That rule is called **double-entry**, and it's how accountants have kept books for 500 years, because a mistake that loses or invents money shows up as a sum that isn't zero.

This is part 4 of the payments lessons. Payments and Webhooks 1–3 took money and told our partner. This part records where the money goes and sends some of it back. Part 5 checks our books against Paystack's every morning.

## Where we stopped
<!-- bite: 8c9ada3e-74ea-4a60-b89a-85cd29392380 -->

Payments and Webhooks 2 left two loose ends, both written as log lines:

1. **Paid twice.** When Ada pays in two tabs, `markSucceeded` logs "order paid twice, refund needed", and a person is meant to refund it from Paystack's dashboard.
2. **No fees.** Paystack keeps a fee from every payment. Our `payments` table records ₦3,000 paid, but only ₦2,855 reaches Mama.

And now staff need to give money back: the wrong dish, food that came cold, a customer who waited an hour. Our `payments` table can say "paid". It can't say "paid ₦3,000, Paystack kept ₦145, then ₦500 went back".

## Think of it like this
<!-- bite: d81458fc-7bf9-4791-9550-1d4edf045009 -->

Mama keeps her money in three tins: one for the day's sales, one for what she owes the market association, one for change. When a customer pays ₦3,000, she doesn't just write "₦3,000". She writes where every naira went: ₦2,855 into sales, ₦145 to the association. If she gives ₦500 back for cold suya, she writes that too: ₦500 out of sales, back to the customer.

At the end of the day she adds every line. Money that went in has to equal money that came from somewhere. If her lines don't add up, she knows a line is wrong before she even counts the tins.

**Where the picture stops working.** Mama can cross out a wrong line. We never do: a mistake gets a new line that undoes it, so the history of what happened, mistakes included, is never lost.

## Terms used in this lesson
<!-- bite: 5132705d-cb8e-4899-b6ad-46a9d495f6af -->

1. **Account**: This is one place money can be, such as `customers` (money customers have paid us), `mama_put` (money that is Mama's, held at Paystack until it's paid out to her bank), or `paystack_fees`.
2. **Movement**: This is one event that moves money, such as a capture or a refund. It's made of entries that add up to zero.
3. **Entry**: This is one line of a movement: an account and an amount in kobo, negative for money leaving, positive for money arriving.
4. **Capture**: This is the moment a payment's money really arrives. For Paystack, that's a successful charge.
5. **Refund**: This is money sent back to the customer's card or bank, for all or part of a payment.
6. **Append-only**: This means rows are only ever added, never changed or deleted.

## Step 1: the tables
<!-- bite: 047ea1ad-0fad-49b7-857d-ef80c9e885c7 -->

Flyway continues this subject's sequence: V011 payments, V012 received events, V013 deliveries, V014 jobs, V015 scheduled runs. The next number is **V016** — `src/main/resources/db/migration/V016__ledger_and_refunds.sql`:

```sql
CREATE TABLE ledger_movements (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  reference  text NOT NULL UNIQUE,        -- 'capture:mp-42-...', 'refund:7': posting twice is impossible
  kind       text NOT NULL CHECK (kind IN ('capture', 'refund', 'correction')),
  order_id   bigint REFERENCES orders (id),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE ledger_entries (
  movement_id bigint NOT NULL REFERENCES ledger_movements (id),
  account     text   NOT NULL CHECK (account IN ('customers', 'mama_put', 'paystack_fees')),
  amount_kobo bigint NOT NULL CHECK (amount_kobo <> 0),
  PRIMARY KEY (movement_id, account)
);

ALTER TABLE payments ADD COLUMN fees_kobo integer;

CREATE TABLE refunds (
  id                 bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  payment_id         bigint  NOT NULL REFERENCES payments (id),
  amount_kobo        integer NOT NULL CHECK (amount_kobo > 0),
  reason             text    NOT NULL CHECK (reason IN ('paid-twice', 'staff')),
  status             text    NOT NULL DEFAULT 'requested'
                     CHECK (status IN ('requested', 'sending', 'pending', 'processed', 'failed')),
  provider_refund_id text UNIQUE,
  requested_by       bigint REFERENCES users (id),
  last_error         text,
  created_at         timestamptz NOT NULL DEFAULT now()
);

-- One automatic refund per double payment, however often it's noticed.
CREATE UNIQUE INDEX refunds_paid_twice_idx ON refunds (payment_id) WHERE reason = 'paid-twice';
```

Notice what isn't there: no `balance` column anywhere. A stored balance can drift from the entries (a bug updates one and not the other), and then which do you believe? A balance worked out from the entries can't disagree with them.

The ledger is append-only. When the production lessons give the app its own database user, revoke `UPDATE` and `DELETE` on both ledger tables from it, so even a bug can't rewrite history.

## Step 2: posting a movement
<!-- bite: 7027f785-a2a1-4f73-a171-9c959918fd9b -->

Every movement goes through one door, which refuses anything that doesn't add up. `payments/Ledger.java` carries the accounts as an enum with the table's wire strings, the same no-second-vocabulary habit as `PaymentStatus`:

```java
package com.mamaput.mamaput.payments;

import java.util.List;

public interface Ledger {

    enum Account {
        CUSTOMERS("customers"), MAMA_PUT("mama_put"), PAYSTACK_FEES("paystack_fees");

        private final String wire;

        Account(String wire) {
            this.wire = wire;
        }

        public String wire() {
            return wire;
        }

        public static Account of(String wire) {
            for (Account account : values()) {
                if (account.wire.equals(wire)) {
                    return account;
                }
            }
            throw new IllegalArgumentException("unknown account: " + wire);
        }
    }

    enum Kind {
        CAPTURE("capture"), REFUND("refund"), CORRECTION("correction");

        private final String wire;

        Kind(String wire) {
            this.wire = wire;
        }

        public String wire() {
            return wire;
        }

        public static Kind of(String wire) {
            for (Kind kind : values()) {
                if (kind.wire.equals(wire)) {
                    return kind;
                }
            }
            throw new IllegalArgumentException("unknown movement kind: " + wire);
        }
    }

    record Entry(Account account, long amountKobo) {
    }

    record Movement(String reference, Kind kind, Long orderId, List<Entry> entries) {
    }

    /** "posted", or "already-posted" when this reference is already in the books. */
    String post(Movement movement);

    /** Movements whose entries do not add up to zero. Should always be empty. */
    List<Long> unbalancedMovements();

    /** References of succeeded payments with no capture movement. Should always be empty. */
    List<String> succeededWithoutCapture();
}
```

and `payments/PgLedger.java` behind it:

```java
package com.mamaput.mamaput.payments;

import java.util.HashMap;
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
    public String post(Movement movement) {
        long sum = movement.entries().stream().mapToLong(Entry::amountKobo).sum();
        if (sum != 0) {
            throw new IllegalStateException(
                    "unbalanced movement " + movement.reference() + ": adds up to " + sum);
        }
        Map<String, Object> params = new HashMap<>();   // a HashMap: orderId may be null
        params.put("reference", movement.reference());
        params.put("kind", movement.kind().wire());
        params.put("orderId", movement.orderId());
        List<Long> inserted = jdbc.query(
                "INSERT INTO ledger_movements (reference, kind, order_id) "
                        + "VALUES (:reference, :kind, :orderId) "
                        + "ON CONFLICT (reference) DO NOTHING RETURNING id",
                params, Long.class);
        if (inserted.isEmpty()) {
            return "already-posted";
        }
        for (Entry entry : movement.entries()) {
            jdbc.update(
                    "INSERT INTO ledger_entries (movement_id, account, amount_kobo) "
                            + "VALUES (:movementId, :account, :amountKobo)",
                    Map.of("movementId", inserted.get(0), "account", entry.account().wire(),
                            "amountKobo", entry.amountKobo()));
        }
        return "posted";
    }

    @Override
    public List<Long> unbalancedMovements() {
        return jdbc.query(
                "SELECT movement_id FROM ledger_entries "
                        + "GROUP BY movement_id HAVING sum(amount_kobo) <> 0",
                Map.of(), Long.class);
    }

    @Override
    public List<String> succeededWithoutCapture() {
        return jdbc.query(
                "SELECT p.reference FROM payments p "
                        + "LEFT JOIN ledger_movements m ON m.reference = 'capture:' || p.reference "
                        + "WHERE p.status = 'succeeded' AND m.id IS NULL",
                Map.of(), String.class);
    }
}
```

Three Spring spellings to see honestly, each pinned against the siblings' hand-passed connection:

1. **`post` takes no transaction handle.** It must run inside the caller's transaction, so the money is recorded together with the change that moved it, or not at all. Express passes a `pg` client into `post(tx, ...)` by hand. Here the same `NamedParameterJdbcTemplate` joins the thread-bound transaction automatically (the receipt enqueue in Background Jobs 1 already spends this), so `post` just uses the template and the caller's `transactions.execute` boundary decides. Fewer parameters, same atomicity — but the rule is now invisible in the signature, so it is stated in prose and kept by construction: the only callers are `PgPaymentsRepository` and `PgRefundsRepository`, both inside their transactions.
2. **The unique `reference` makes posting twice do nothing** — `ON CONFLICT (reference) DO NOTHING` returns no row, and `post` answers `"already-posted"`. The same idea as an idempotency key, arbitrated at the primary key like the slot claim in Background Jobs 3.
3. **The in-memory twin** (`@Profile("!postgres")`, synchronized) mirrors the sum refusal and the reference set, and answers the two book checks from its maps. It is not printed: it cannot catch a SQL mistake, and Printing both twins for every repository is how lessons double in length. The twin's job is Testing 1's HTTP tests, not the ledger's.

## Step 3: posting the capture
<!-- bite: 1d530c97-d268-4a3e-b115-75ea43cf7a93 -->

Paystack tells us its fee in the webhook and in the verify answer, as `data.fees`, in kobo. `SeenPayment` already carries `feesKobo` since Payments and Webhooks 1 — it was plumbed and unused. Now it is spent. Use the fee Paystack reports, not one you work out yourself: their prices change, and the reported fee is the one they really took.

`Payment` gains the column, and every construction of it (the row mapper, the twin, the fakes) grows the component in the same change — the interface growing breaks its fakes loudly, Testing 1's compile gate doing honest work:

```java
public record Payment(long id, long orderId, String reference, int amountKobo,
                      PaymentStatus status, OffsetDateTime settledAt, Integer feesKobo) {
}
```

(`Integer`, not `int`: a `started` payment has no fee yet, and null is the honest spelling of that. The mapper gains one term, `rs.getObject("fees_kobo", Integer.class)`.)

Now `markSucceeded` records the money in the same transaction that marks the payment. Its signature gains the fee — `String markSucceeded(String reference, int feesKobo)`, the String verdicts unchanged — and `PgPaymentsRepository`'s constructor gains the `Ledger` door:

```java
    @Override
    public String markSucceeded(String reference, int feesKobo) {
        return transactions.execute(status -> {
            List<Payment> paid = jdbc.query(
                    "UPDATE payments SET status = 'succeeded', settled_at = now(), "
                            + "fees_kobo = :feesKobo "
                            + "WHERE reference = :reference AND status = 'started' RETURNING *",
                    Map.of("reference", reference, "feesKobo", feesKobo), ROW_MAPPER);
            if (paid.isEmpty()) {
                return "already-settled";
            }
            Payment payment = paid.get(0);

            List<Ledger.Entry> entries = new java.util.ArrayList<>(List.of(
                    new Ledger.Entry(Ledger.Account.CUSTOMERS, -payment.amountKobo()),
                    new Ledger.Entry(Ledger.Account.MAMA_PUT, payment.amountKobo() - feesKobo)));
            if (feesKobo > 0) {
                entries.add(new Ledger.Entry(Ledger.Account.PAYSTACK_FEES, feesKobo));
            }
            ledger.post(new Ledger.Movement("capture:" + reference, Ledger.Kind.CAPTURE,
                    payment.orderId(), entries));

            int orders = jdbc.update(
                    "UPDATE orders SET paid_at = now() WHERE id = :orderId AND paid_at IS NULL",
                    Map.of("orderId", payment.orderId()));
            if (orders == 1) {
                jobsStore.enqueue("send_receipt",
                        "{\"payment_id\":" + payment.id() + "}",
                        "receipt-" + payment.id(), 0);
                return "paid";
            }

            // Paid twice: the refund is decided in this same transaction, job included.
            List<Long> refundIds = jdbc.query(
                    "INSERT INTO refunds (payment_id, amount_kobo, reason) "
                            + "VALUES (:paymentId, :amountKobo, 'paid-twice') "
                            + "ON CONFLICT DO NOTHING RETURNING id",
                    Map.of("paymentId", payment.id(), "amountKobo", payment.amountKobo()),
                    Long.class);
            if (!refundIds.isEmpty()) {
                jobsStore.enqueue("request_refund",
                        "{\"refund_id\":" + refundIds.get(0) + "}",
                        "refund-" + refundIds.get(0), 0);
            }
            return "order-was-already-paid";
        });
    }
```

(The fee entry is added only when the fee is positive: `ledger_entries` refuses zero amounts, and a zero fee would otherwise roll back a real payment over a bookkeeping technicality. The conditional receipt enqueue inside the `orders == 1` branch is Background Jobs 1's, moved as-is.)

Two things changed from Payments and Webhooks 2, and both matter:

1. **The second payment is captured too.** Ada's money really did arrive twice, so both captures go in the ledger. Pretending the second didn't happen would make our books disagree with Paystack's.
2. **The refund is decided in the same transaction.** The old log line becomes a `refunds` row, with its job enqueued on the same transaction — the receipt pattern from Background Jobs 1, spent again. Express queues the paid-twice refund after `markSucceeded` returns and needs its sweeper to cover the crash gap; here the gap never opens, because repository, ledger and job store are all in the one database on the one transaction. `settle` therefore needs no new return type: it still returns `"paid"`, `"already-settled"` or `"order-was-already-paid"`, and still passes the reported fee across:

```java
        int feesKobo = seen.feesKobo() == null ? 0 : seen.feesKobo();
        String result = payments.markSucceeded(reference, feesKobo);
```

The null guard is labelled honestly: both doors (verify, and the webhook after Step 6's `Charge` gains its `fees` component) report a fee on a success, so null should never arrive. If it somehow does, we settle with a zero fee and tomorrow's reconciliation — which compares fees — is the net that catches it. Silently is the sibling behaviour too; loudly would mean refusing a real payment over our own plumbing.

## Worked example 1: order 42, captured and refunded in full
<!-- bite: d60006a8-c61a-491b-a096-7b1208796909 -->

Order 42 for ₦3,000 (300,000 kobo) is paid. Paystack reports a fee of ₦145 (14,500 kobo — 1.5% plus ₦100, its local-card price when this was written; check yours against your own statement, fee rules differ by country and method).

The capture movement, one operation per line:

$$\begin{aligned}
\text{customers} &= -300000 &&\text{where the money came from} \\
\text{mama\_put} &= 300000 - 14500 &&\text{put the fee in} \\
&= 285500 &&\text{subtract} \\
\text{paystack\_fees} &= 14500 &&\text{where the rest went} \\
\text{sum} &= -300000 + 285500 &&\text{add the first two} \\
&= -14500 &&\text{subtract} \\
&= -14500 + 14500 &&\text{add the fee} \\
&= 0 &&\text{add}
\end{aligned}$$

The movement adds up to zero, so `post` accepts it. Later the order is refunded in full, and the refund movement is `customers +300000`, `mama_put -300000`, which also adds up to zero. Mama Put's account for this order then stands at:

$$\begin{aligned}
285500 - 300000 &= -14500 &&\text{subtract}
\end{aligned}$$

Look at where `mama_put` ends: −14,500 kobo. Paystack keeps its fee when you refund, so a refunded order costs Mama ₦145. The ledger shows that without anyone having to remember it.

## Seeing the ledger
<!-- bite: b1f0fe60-5627-4fa7-901c-d63666907251 -->

Order 42, paid then refunded, in the ledger.

![Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300000 kobo from customers, +285500 to mama_put and +14500 to paystack_fees; the refund moves +300000 back to customers and -300000 from mama_put; each movement adds up to zero, and mama_put ends at -14500, the fee the refund cost Mama.](../../../images/sb8-ledger.svg)

## Step 4: asking for a refund
<!-- bite: b303364d-0293-419c-baf3-8f4397f285e8 -->

Staff refund with a new route, `POST /payments/{reference}/refunds`, body `{ "amountKobo": 50000 }`, behind a new policy action, `payments:refund`, for staff. This subject's orders and payments were never versioned (Payments and Webhooks 1 pinned that), so the route is unversioned where Express mounts its `/v2` — one mount, here as everywhere in this subject. The rule that matters: **never refund more than was paid**, counting every earlier refund that hasn't failed.

Two staff refunding the same payment at the same moment is the lost-update race again. So the repository locks the payment row first. `payments/RefundsRepository.java` and its PostgreSQL twin:

```java
package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Optional;

public interface RefundsRepository {

    /** kind: "requested", "not-found", "not-paid" or "too-much" (leftKobo then says what is left). */
    record RequestResult(String kind, Long refundId, int leftKobo) {
    }

    /** kind: "processed", "already-processed" or "unknown" (no such provider refund id yet). */
    record SendingRefund(long refundId, String paymentReference, int amountKobo) {
    }

    RequestResult request(String reference, int amountKobo, long staffId);

    /** requested -> sending, claimed by this call alone. Empty when someone else got there first. */
    Optional<SendingRefund> startSending(long refundId);

    boolean markPending(long refundId, String providerRefundId);

    String markProcessed(String providerRefundId);

    /** "failed", "already-failed" or "unknown", by the provider's refund id. */
    String markFailedByProviderId(String providerRefundId, String error);

    boolean markFailedById(long refundId, String error);

    List<Refund> requestedOlderThan(int minutes);
}
```

```java
package com.mamaput.mamaput.payments;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
@Profile("postgres")
public class PgRefundsRepository implements RefundsRepository {

    private record PaymentRow(long id, int amountKobo, String status) {
    }

    private record ProcessedRow(long refundId, int amountKobo, long orderId) {
    }

    private static final RowMapper<Refund> ROW_MAPPER = (rs, rowNum) -> new Refund(
            rs.getLong("id"),
            rs.getLong("payment_id"),
            rs.getInt("amount_kobo"),
            RefundReason.of(rs.getString("reason")),
            RefundStatus.of(rs.getString("status")),
            rs.getString("provider_refund_id"),
            rs.getObject("requested_by", Long.class),
            rs.getString("last_error"),
            rs.getObject("created_at", OffsetDateTime.class));

    private final NamedParameterJdbcTemplate jdbc;
    private final TransactionTemplate transactions;
    private final Ledger ledger;

    public PgRefundsRepository(NamedParameterJdbcTemplate jdbc,
                               TransactionTemplate transactions, Ledger ledger) {
        this.jdbc = jdbc;
        this.transactions = transactions;
        this.ledger = ledger;
    }

    @Override
    public RequestResult request(String reference, int amountKobo, long staffId) {
        return transactions.execute(status -> {
            List<PaymentRow> found = jdbc.query(
                    "SELECT id, amount_kobo, status FROM payments "
                            + "WHERE reference = :reference FOR UPDATE",
                    Map.of("reference", reference),
                    (rs, rowNum) -> new PaymentRow(rs.getLong("id"),
                            rs.getInt("amount_kobo"), rs.getString("status")));
            if (found.isEmpty()) {
                return new RequestResult("not-found", null, 0);
            }
            PaymentRow payment = found.get(0);
            if (!"succeeded".equals(payment.status())) {
                return new RequestResult("not-paid", null, 0);
            }
            Long taken = jdbc.queryForObject(
                    "SELECT coalesce(sum(amount_kobo), 0) FROM refunds "
                            + "WHERE payment_id = :paymentId AND status <> 'failed'",
                    Map.of("paymentId", payment.id()), Long.class);
            int leftKobo = payment.amountKobo() - taken.intValue();
            if (amountKobo > leftKobo) {
                return new RequestResult("too-much", null, leftKobo);
            }
            Long refundId = jdbc.queryForObject(
                    "INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by) "
                            + "VALUES (:paymentId, :amountKobo, 'staff', :staffId) RETURNING id",
                    Map.of("paymentId", payment.id(), "amountKobo", amountKobo,
                            "staffId", staffId), Long.class);
            return new RequestResult("requested", refundId, leftKobo);
        });
    }

    @Override
    public Optional<SendingRefund> startSending(long refundId) {
        List<SendingRefund> claimed = jdbc.query(
                "UPDATE refunds r SET status = 'sending' FROM payments p "
                        + "WHERE p.id = r.payment_id AND r.id = :refundId "
                        + "AND r.status = 'requested' "
                        + "RETURNING r.id, r.amount_kobo, p.reference",
                Map.of("refundId", refundId),
                (rs, rowNum) -> new SendingRefund(rs.getLong("id"),
                        rs.getString("reference"), rs.getInt("amount_kobo")));
        return claimed.isEmpty() ? Optional.empty() : Optional.of(claimed.get(0));
    }

    @Override
    public boolean markPending(long refundId, String providerRefundId) {
        return jdbc.update(
                "UPDATE refunds SET status = 'pending', provider_refund_id = :providerId "
                        + "WHERE id = :refundId AND status = 'sending'",
                Map.of("refundId", refundId, "providerId", providerRefundId)) == 1;
    }

    @Override
    public String markProcessed(String providerRefundId) {
        return transactions.execute(status -> {
            List<ProcessedRow> updated = jdbc.query(
                    "UPDATE refunds r SET status = 'processed' FROM payments p "
                            + "WHERE r.provider_refund_id = :providerId "
                            + "AND r.status IN ('sending', 'pending') AND p.id = r.payment_id "
                            + "RETURNING r.id, r.amount_kobo, p.order_id",
                    Map.of("providerId", providerRefundId),
                    (rs, rowNum) -> new ProcessedRow(rs.getLong("id"),
                            rs.getInt("amount_kobo"), rs.getLong("order_id")));
            if (updated.isEmpty()) {
                Long known = jdbc.queryForObject(
                        "SELECT count(*) FROM refunds WHERE provider_refund_id = :providerId",
                        Map.of("providerId", providerRefundId), Long.class);
                return known > 0 ? "already-processed" : "unknown";
            }
            ProcessedRow refund = updated.get(0);
            ledger.post(new Ledger.Movement("refund:" + refund.refundId(), Ledger.Kind.REFUND,
                    refund.orderId(),
                    List.of(new Ledger.Entry(Ledger.Account.CUSTOMERS, refund.amountKobo()),
                            new Ledger.Entry(Ledger.Account.MAMA_PUT, -refund.amountKobo()))));
            return "processed";
        });
    }

    @Override
    public String markFailedByProviderId(String providerRefundId, String error) {
        List<Long> updated = jdbc.query(
                "UPDATE refunds SET status = 'failed', last_error = :error "
                        + "WHERE provider_refund_id = :providerId "
                        + "AND status IN ('sending', 'pending') RETURNING id",
                Map.of("providerId", providerRefundId, "error", error), Long.class);
        if (!updated.isEmpty()) {
            return "failed";
        }
        Long known = jdbc.queryForObject(
                "SELECT count(*) FROM refunds WHERE provider_refund_id = :providerId",
                Map.of("providerId", providerRefundId), Long.class);
        return known > 0 ? "already-failed" : "unknown";
    }

    @Override
    public boolean markFailedById(long refundId, String error) {
        return jdbc.update(
                "UPDATE refunds SET status = 'failed', last_error = :error "
                        + "WHERE id = :refundId AND status IN ('requested', 'sending', 'pending')",
                Map.of("refundId", refundId, "error", error)) == 1;
    }

    @Override
    public List<Refund> requestedOlderThan(int minutes) {
        return jdbc.query(
                "SELECT * FROM refunds WHERE status = 'requested' "
                        + "AND created_at < now() - make_interval(mins => :minutes)",
                Map.of("minutes", minutes), ROW_MAPPER);
    }
}
```

with `Refund`, `RefundReason` and `RefundStatus` following `Payment`'s shape (`RefundReason.of` and `RefundStatus.of` by wire string, the twin mirroring the same lock-and-sum dance in synchronized code — the `FOR UPDATE` in SQL and a monitor in the twin are the same promise in this subject's two dialects).

The rows are locked, but look at what is **not** locked against: `request` refuses only what the refunds table already knows, and the job in Step 5 marks before sending. Two different payments' refunds proceed in parallel happily; only one payment's total is guarded, which is the only total that can be overspent.

`PaymentsService` gains the `RefundsRepository` and the `Jobs` door, and one method:

```java
    public record RefundRequested(long refundId) {
    }

    public RefundRequested requestRefund(AuthUser actor, String reference, int amountKobo) {
        var result = refunds.request(reference, amountKobo, actor.id());
        return switch (result.kind()) {
            case "not-found" -> throw new PaymentNotFoundException(reference);
            case "not-paid" -> throw new PaymentNotSucceededException(reference);
            case "too-much" -> throw new RefundTooLargeException(result.leftKobo());
            default -> {
                jobs.requestRefund(result.refundId());
                yield new RefundRequested(result.refundId());
            }
        };
    }
```

with its two refusals in the established shape — `PaymentNotSucceededException` in `payments/` (kind `CONFLICT`, code `payment-not-succeeded`, "Only a succeeded payment can be refunded.") and `RefundTooLargeException` (kind `RULE_BROKEN`, code `refund-too-large`, "Only " + leftKobo + " kobo is left to refund on this payment.") — and `PaymentNotFoundException` reused from Payments and Webhooks 2.

The policy grows honestly. `Action` gains `PAYMENTS_REFUND("payments:refund")`, the exhaustive switch gains its staff case in the same edit (the compiler refuses the enum without the case, Authorization 1's habit), and the policy cells grow from 24 to 27 (3 roles × 9 actions):

```java
    PAYMENTS_REFUND("payments:refund");
```

```java
            case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL, JOBS_READ, PAYMENTS_REFUND -> isStaff(actor);
```

The route, in `PaymentsController`, behind the permission and inside Idempotency 2's filter — a double tap on "Refund" makes one refund:

```java
    public record RefundRequest(@jakarta.validation.constraints.Positive int amountKobo) {
    }

    @PostMapping("/payments/{reference}/refunds")
    @RequiresPermission(Action.PAYMENTS_REFUND)
    public ResponseEntity<Envelope<PaymentsService.RefundRequested>> requestRefund(
            AuthUser currentUser, @PathVariable String reference,
            @jakarta.validation.Valid @RequestBody RefundRequest body) {
        var requested = paymentsService.requestRefund(currentUser, reference, body.amountKobo());
        return ResponseEntity.status(202)
                .header("Location", "/payments/" + reference + "/refunds/" + requested.refundId())
                .body(new Envelope<>(requested, null));
    }
```

On `requested` the answer is `202 Accepted`: the refund is on its way, not done. And the idempotency filter's scope widens by one pattern, in the same change, as the checkout route widened it in Payments and Webhooks 1:

```java
        if (!"POST".equals(request.getMethod())
                || !("/orders".equals(request.getRequestURI())
                        || request.getRequestURI().matches("/orders/\\d+/payments")
                        || request.getRequestURI().matches("/payments/[^/]+/refunds"))) {
            chain.doFilter(request, response);
            return;
        }
```

The pin moves with the route table, derived in the open: **44 + 1 (the refund operation) = 45**, permission set 23 → 24 — 14 public + 7 login + 24 permission now. (Flask counted the same route 43 → 44 against its own smaller base, and FastAPI three times over its three mounts; the arithmetic is this subject's, the route is everyone's.) The contract test's count moves in the same change:

```java
        assertEquals(45, countOperations(document));   // 44 (Background Jobs 3) + 1 refund operation
```

## Step 5: sending a refund to Paystack
<!-- bite: f3ce6124-4aff-4f4d-a11b-c9fc51856f51 -->

`PaymentProvider` gains one method, and the client gets its body. The interesting part is not the call; it is telling "Paystack said no" apart from "something went wrong on the way", because the two want opposite handling. Payments and Webhooks 1's client translates every failure into `UpstreamException` (502) — right for a customer's checkout, wrong here: a 4xx refusal is a *decision we must record*, not a failure to show Ada. So the client gains a second, internal signal, `ProviderRefusedException`, a plain `RuntimeException` in `payments/` that never reaches the advice — the job catches it where the decision is recorded:

```java
    /** Paystack answered 4xx: it refused this refund. A decision, not a transport failure. */
public class ProviderRefusedException extends RuntimeException {

    public ProviderRefusedException(String message) {
        super(message);
    }
}
```

```java
    record RefundData(long id) {
    }

    record RefundResponse(boolean status, RefundData data) {
    }

    @Override
    public String refund(String reference, int amountKobo) {
        try {
            RefundResponse body = restClient.post()
                    .uri("/refund")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(Map.of("transaction", reference, "amount", amountKobo))
                    .retrieve()
                    .body(RefundResponse.class);
            if (body == null || body.data() == null) {
                throw new UpstreamException("payment-provider-bad-response");
            }
            return String.valueOf(body.data().id());
        } catch (ProviderRefusedException | UpstreamException ex) {
            throw ex;
        } catch (RestClientResponseException ex) {
            if (ex.getStatusCode().is4xxClientError()) {
                throw new ProviderRefusedException("payment-provider-refused");
            }
            throw new UpstreamException("payment-provider-error");
        } catch (ResourceAccessException ex) {
            throw new UpstreamException("payment-provider-error");
        }
    }
```

(The siblings throw this as an `AppError` carrying a code, because their error dialects are exceptions all the way down. Here a refusal is never an answer to a customer — it becomes a `failed` row and a return value — so it stays a plain exception type, and the only way it could leak to a user is a bug, which the advice answers 500 like every other surprise rather than with a borrowed problem shape.)

The job door gains its method (`Jobs.requestRefund(long refundId)`, enqueuing kind `request_refund` with dedupe key `refund-<id>` — the same key `markSucceeded` writes inline for a paid-twice refund, so the door and the transaction can never queue it twice), and the processor goes into `Processors`, which gains the `RefundsRepository` by constructor injection appended after its existing arguments:

```java
    public String requestRefund(Job job) throws Exception {
        long refundId = objectMapper.readTree(job.payloadJson()).get("refund_id").asLong();
        var found = refunds.startSending(refundId);   // requested -> sending, or empty
        if (found.isEmpty()) {
            return "skipped";
        }
        RefundsRepository.SendingRefund sending = found.get();
        try {
            String providerRefundId = provider.refund(
                    sending.paymentReference(), sending.amountKobo());
            refunds.markPending(refundId, providerRefundId);
            return "pending";
        } catch (ProviderRefusedException ex) {
            refunds.markFailedById(refundId, "Paystack refused the refund");
            return "refused";
        } catch (UpstreamException ex) {
            // No answer: Paystack may or may not have the refund. Don't guess, and don't retry.
            LOGGER.log(Level.WARNING, "refund {0} outcome unknown, left in sending", refundId);
            return "unknown";
        }
    }
```

`startSending` is a conditional `UPDATE ... SET status = 'sending' WHERE status = 'requested'`, so only one run ever gets past it.

**Which way to be wrong.** Background Jobs 1 asked of every job: *what if it runs twice?* For receipts, we chose "send, then mark", because two receipts are better than none. For refunds, the answer flips, argued aloud:

1. **Mark, then send** (what we do): a crash or a timeout in between leaves the refund in `sending`. Ada gets her money a little late, after a person checks Paystack's dashboard and either marks it `pending` or puts it back to `requested`.
2. **Send, then mark**: a crash in between means a retry sends it again. For a partial refund Paystack would happily accept the second one. Mama pays twice.

Late money is a phone call. Money sent twice may never come back. So a refund is marked *before* it's sent, and a run with no answer isn't retried. Note the processor **returns** `"unknown"` instead of throwing: throwing would hand the refund to the worker's retry machinery (20, 40, 80 seconds…), and a retry of a money send is exactly the second send we are refusing. This processor handles its own failure deliberately, the `deliverWebhook` precedent from Background Jobs 1 — the refund row *is* the retry state, and its only retry is a person. Part 5's reconciliation lists every refund stuck in `sending`, so none is forgotten.

The worker's kind table gains `"request_refund"` at concurrency 1 (refunds are rare, and a serial money-send keeps the call rate trivially low and the ordering obvious), and `runOne`'s switch gains its case. Finally, the sweeper from Background Jobs 2 already promised this shape in plain words; it now collects: `sweepLost` gains, after the receipts and deliveries,

```java
        var lostRefunds = refunds.requestedOlderThan(10);
        lostRefunds.forEach(refund -> jobs.requestRefund(refund.id()));
```

for the crash between a decision and its enqueue anywhere the enqueue is not in the same transaction (the staff route enqueues after `request` commits, so its gap is real; the paid-twice path has no gap). The return string gains `,refunds=<n>`.

## Step 6: Paystack's answer
<!-- bite: 9ba0dd4f-5546-430a-834e-cf49946146b5 -->

A refund takes time: Paystack accepts it as `pending`, and later sends a webhook, `refund.processed` (or `refund.failed`). The handler from Payments and Webhooks 2 grows a dispatch, and the dispatch has to come **before** the charge parsing, for a reason worth stating: a refund payload has no `reference` or `amount`, so `treeToValue(data, Charge.class)` on it has nothing honest to bind. Event first, then parse the shape that event carries:

```java
    record Charge(long id, String reference, int amount, String currency, String status, Integer fees) {
    }

    record RefundEventData(long id) {
    }
```

(`Charge` also gains the `fees` component Step 3 needed; its one construction in the handler passes `charge.fees()` to `settle` where `null` stood before. The handler's constructor gains the `RefundsRepository` — one more argument, hand-built tests updated in the same change.)

```java
        // 3. Refund events carry a different shape: dispatch before parsing any charge.
        if ("refund.processed".equals(event) || "refund.failed".equals(event)) {
            long providerRefundId;
            try {
                providerRefundId = objectMapper.treeToValue(data, RefundEventData.class).id();
            } catch (JsonProcessingException ex) {
                throw new BadWebhookBodyException();
            }
            String refundKey = event + ":" + providerRefundId;
            if (receivedEvents.has("paystack", refundKey)) {
                return ResponseEntity.ok().build();
            }
            String outcome = "refund.processed".equals(event)
                    ? refunds.markProcessed(String.valueOf(providerRefundId))
                    : refunds.markFailedByProviderId(
                            String.valueOf(providerRefundId), "Paystack could not complete the refund");
            if ("unknown".equals(outcome)) {
                // Our job hasn't saved the provider id yet: ask Paystack to send this again later.
                return ResponseEntity.status(503).build();
            }
            receivedEvents.record("paystack", refundKey);
            return ResponseEntity.ok().build();
        }
```

with the charge path below it unchanged — including its step order, now numbered 4 and 5 in the handler's comments: events we don't handle still ack 200 fast, and the received-events shortcut still sits above the work.

The 503 handles a real race: Paystack can finish a refund and send the webhook before our job has stored `provider_refund_id`. Answering 503 tells Paystack to try again later, the same way a slow handler would — and because the event is recorded only after the work (work first, record second, Payments and Webhooks 2's order), the retry is not skipped as seen. No new error kind is declared for this: the 503 is a bare `ResponseEntity` status in the handler, because its audience is Paystack's retry logic, not a customer reading a problem.

The money is posted when the refund is **processed**, not when it's asked for. Until Paystack says it's done, the money hasn't moved.

## Worked example 2: what is left to refund
<!-- bite: ee9d180a-df6e-484f-b073-f594776af0af -->

A payment of 300,000 kobo is succeeded. Its refunds so far: one processed for 100,000, one failed for 50,000. A member of staff asks for 250,000. Walk `request`:

| Step | Working | Result |
|---|---|---|
| Lock | `SELECT ... FOR UPDATE` on the payment row | this transaction owns the total until it commits |
| Taken | 100,000 processed + 50,000 failed | failed doesn't count, so taken is **100,000** |
| Left | 300,000 − 100,000 | **200,000** |
| Asked | 250,000 > 200,000 | refuse: `"too-much"`, left 200,000 |

The service answers `422 refund-too-large` saying only 200,000 kobo is left. Had the staff member asked for exactly 200,000, it would have been accepted — the check is `amountKobo > leftKobo`, so the exact remainder is allowed and the next kobo is refused. Two staff asking at the same moment cannot both pass: the second waits on the payment row lock, then re-reads `taken` including the first one's refund.

## Seeing a refund's life
<!-- bite: 2e4a37c0-8e28-4d6f-b411-559b9c4867d7 -->

Every state a refund can be in, and what moves it on.

![A refund's life: requested in the same transaction as the decision; a job moves it to sending before calling Paystack; Paystack accepts as pending or refuses as failed; a timeout leaves it in sending for a person and is never retried; refund.processed marks it processed and posts the ledger movement.](../../../images/sb8-refund-states.svg)

## Step 7: reading the books
<!-- bite: 8bf142be-0ba8-4e71-914a-3eeaeab4f76d -->

Now the accountant's questions are queries. Balances, worked out from the entries:

```sql
SELECT account, sum(amount_kobo) AS balance_kobo FROM ledger_entries GROUP BY account;
```

What Mama kept on one Lagos day, after fees and refunds (the Lagos-day range spelling from Background Jobs 3's `summarizeDay`, one day pinned here in SQL):

```sql
SELECT coalesce(sum(e.amount_kobo), 0) AS kept_kobo
  FROM ledger_entries e JOIN ledger_movements m ON m.id = e.movement_id
 WHERE e.account = 'mama_put'
   AND m.created_at >= CAST(:day AS date)::timestamp AT TIME ZONE 'Africa/Lagos'
   AND m.created_at <  (CAST(:day AS date) + 1)::timestamp AT TIME ZONE 'Africa/Lagos';
```

And the check that should always find nothing, because every movement adds up to zero — now a method on the `Ledger` door (`unbalancedMovements`, Step 2), run every morning by part 5:

```sql
SELECT movement_id, sum(amount_kobo) FROM ledger_entries GROUP BY movement_id HAVING sum(amount_kobo) <> 0;
```

If that ever returns a row, money was created or lost by a bug. Stop and look.

## The Java in this lesson
<!-- bite: cc87fee6-a589-4d8e-96b8-2653961385b4 -->

1. **`ON CONFLICT (reference) DO NOTHING RETURNING id`**: One statement arbitrating "posted" against "already-posted" at the unique reference. The returned list's emptiness is the answer, the slot-claim habit from Background Jobs 3 pointed at money.
2. **Thread-bound transaction participation**: `PgLedger.post` and the refund enqueue take no connection parameter because `NamedParameterJdbcTemplate` joins the caller's `transactions.execute` freely — Express's hand-passed client, made invisible by Spring, with the visibility restored in prose.
3. **`SELECT ... FOR UPDATE` before the sum**: The payment row lock is what makes "taken + asked > paid" a fact rather than a race snapshot. Two staff, one lock, one winner.
4. **`ex.getStatusCode().is4xxClientError()`**: The synchronous client's refusal carries its status, and the 4xx/else split is the whole "refused" versus "unknown" decision — a method call on the exception Spring's `RestClient` threw, no enum of our own to maintain.
5. **`switch` over the result kind with arrow cases**: `"too-much"` throws with its `leftKobo`; the default branch is the only one allowed to enqueue. A fifth kind tomorrow is a compile-time question in this switch, not a silent fall-through.
6. **`ResponseEntity.status(503).build()` in the webhook**: A bare status for a machine audience. Not every non-200 in this app is a problem a customer reads, and pretending otherwise would mint an error kind for Paystack's retry logic.

## Your project so far
<!-- bite: 056bb1c2-3adf-4a66-8413-488a161a3203 -->

```text
mama-put/
├── src/main/resources/db/migration/
│   └── V016__ledger_and_refunds.sql   ← NEW: ledger_movements, ledger_entries, refunds, payments.fees_kobo
└── src/main/java/com/mamaput/mamaput/
    ├── auth/
    │   ├── Action.java                ← + PAYMENTS_REFUND("payments:refund")
    │   └── Policy.java                ← staff branch gains it (cells 24 → 27)
    ├── payments/
    │   ├── Ledger.java                ← NEW: Account/Kind enums, Entry, Movement, post + book checks
    │   ├── PgLedger.java              ← NEW @Profile("postgres"): refuses unbalanced, posts once per reference
    │   ├── Payment.java               ← + feesKobo component
    │   ├── PaymentsRepository.java    ← markSucceeded(reference, feesKobo)
    │   ├── PgPaymentsRepository.java  ← capture posts in the settle tx; paid twice inserts refund + job
    │   ├── PaymentsService.java       ← settle passes the reported fee; + requestRefund
    │   ├── RefundsRepository.java     ← NEW: request (FOR UPDATE), sending, pending, processed, failed
    │   ├── PgRefundsRepository.java   ← NEW @Profile("postgres")
    │   ├── Refund.java                ← NEW (+ RefundReason, RefundStatus)
    │   ├── PaymentProvider.java       ← + refund(reference, amountKobo)
    │   ├── PaystackClient.java        ← + POST /refund; 4xx = ProviderRefusedException, never a problem
    │   ├── ProviderRefusedException.java ← NEW: the internal refusal signal
    │   ├── PaymentsController.java    ← + POST /payments/{reference}/refunds (pin 45)
    │   └── PaystackWebhookController.java ← refund.processed / refund.failed; Charge gains fees
    ├── jobs/
    │   ├── Jobs.java                  ← + requestRefund(refundId)
    │   ├── PgJobs.java                ← kind request_refund, dedupe refund-<id>
    │   ├── Processors.java            ← + requestRefund: mark sending first, no answer = no retry
    │   ├── WorkerLoop.java            ← kind table gains "request_refund" (concurrency 1)
    │   └── maintenance (in Processors) ← sweepLost also requeues requested refunds
    └── shared/
        └── IdempotencyFilter.java     ← scope widens to /payments/{reference}/refunds
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 3abbfa69-2958-46d5-8438-5a7fb547e0d0 -->

1. **Storing balances.** They drift from the entries. Work them out with `sum`.
2. **Editing or deleting ledger rows to fix a mistake.** Post a correcting movement instead, so the history stays true.
3. **Working out the fee yourself.** Prices change. Record the fee the provider reports.
4. **Retrying a refund that got no answer.** It may already be on its way. Mark it before sending, and let a person check.
5. **Posting a refund when it's asked for.** The money hasn't moved yet. Post when the provider says it's processed.
6. **Throwing the unknown-outcome refund into the worker's retry.** The processor returns `"unknown"`; a thrown exception would schedule the second send this lesson exists to prevent.

## Check your understanding
<!-- bite: 03bfcf73-65e0-4706-bfc2-e1432ca4c61c -->

Try each one before you open the answer.

1. <!-- q: open id="87d5788f" -->
   A payment of 250,000 kobo is captured, and Paystack reports a fee of 7,500 kobo. Write the capture movement's entries, and check they add up to zero.

   <details><summary>Answer</summary>

   `customers` −250,000, `mama_put` +242,500, `paystack_fees` +7,500. Then −250,000 + 242,500 = −7,500, and −7,500 + 7,500 = 0.

   </details>

2. <!-- q: mcq id="df3e6c9f" -->
   Why does the ledger have no `balance` column?

   - [x] A stored balance can drift from the entries; a sum of the entries can't
   - [ ] Postgres can't store negative numbers in a balance
   - [ ] Balances are kept in Redis instead
   - [ ] Paystack sends the balance in every webhook

   <details><summary>Answer</summary>

   If a bug updates one and not the other, a stored balance disagrees with the entries and you can't tell which is right. Working the balance out from the entries means it can never disagree with them.

   </details>

3. <!-- q: mcq id="8d5e9c40" -->
   The refund job marks a refund `sending`, calls Paystack, and the call times out. What does the job do?

   - [x] Leaves it in `sending` and doesn't retry, so a person checks Paystack
   - [ ] Retries at once, since a timeout means Paystack never got it
   - [ ] Marks it `failed` and asks staff to try again
   - [ ] Posts the refund to the ledger, since it probably worked

   <details><summary>Answer</summary>

   A timeout says nothing about whether Paystack accepted it. A retry could send the money twice, and a partial refund would be accepted again. So the processor returns `"unknown"`, the refund stays in `sending`, and it is never thrown into the worker's retry machinery.

   </details>

4. <!-- q: open id="4f5fe529" -->
   A payment of 200,000 kobo with a reported fee of 5,000 kobo is later refunded in full. What is the `mama_put` account's total for this payment, in kobo, and what does it mean?

   <details><summary>Answer</summary>

   Capture: +195,000 to `mama_put`. Refund: −200,000. Total 195,000 − 200,000 = −5,000 kobo: Paystack kept its 5,000 kobo fee when the money went back, so the refunded payment cost Mama ₦50.

   </details>

5. <!-- q: gap id="8057e65d" answers="processed" -->
   A refund's money is posted to the ledger when Paystack says the refund is ___, not when staff ask for it.

   <details><summary>Answer</summary>

   Processed. Until the `refund.processed` webhook arrives, the money hasn't moved, so the ledger doesn't say it has.

   </details>

6. <!-- q: open id="29428cad" -->
   Two staff members refund the same succeeded payment at the same moment, each asking for the whole remaining amount. What stops the second one, and where exactly?

   <details><summary>Answer</summary>

   `PgRefundsRepository.request` locks the payment row with `SELECT ... FOR UPDATE` before summing earlier refunds. The first transaction commits its refund row; the second then wakes, re-reads `taken` including that refund, finds nothing left, and answers `too-much` — the lock serialises the check, it doesn't just speed it up.

   </details>

## Check your understanding: worked problems
<!-- bite: 1a19a74d-2074-4d21-bdd1-2df6de67b630 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="bb32207c" answer="150000" -->
   A payment of 300,000 kobo has three refunds that haven't failed: processed 120,000 and pending 30,000. A fourth refund failed for 90,000. How many kobo are left to refund?

   <details><summary>Answer</summary>

   Taken counts everything except failed: 120,000 + 30,000 = 150,000. Left is 300,000 − 150,000 = **150,000**. The failed 90,000 is ignored — it never moved money.

   </details>

2. <!-- q: exact id="41639bdf" answer="288000" -->
   A payment of 400,000 kobo, reported fee 12,000 kobo, is captured. A processed refund of 100,000 kobo follows. What is the `mama_put` balance contribution of this payment, in kobo?

   <details><summary>Answer</summary>

   Capture puts 400,000 − 12,000 = 388,000 into `mama_put`. The refund takes 100,000 out: 388,000 − 100,000 = **288,000**.

   </details>

3. <!-- q: exact id="a2997dfb" answer="175500" -->
   A capture movement for 180,000 kobo with a reported fee of 4,500 kobo: what is the `mama_put` entry?

   <details><summary>Answer</summary>

   180,000 − 4,500 = **175,500** kobo — the fee Paystack reported, subtracted once, at capture.

   </details>

4. <!-- q: mcq id="d6b6384d" -->
   Where does the fee on a capture come from, in this subject?

   - [x] The fee Paystack reports in the verify answer and the webhook — never a fee we calculate
   - [ ] Our own percentage, written in `application.properties`
   - [ ] The amount the customer was charged on top
   - [ ] A monthly invoice, divided by the month's payments

   <details><summary>Answer</summary>

   Both doors carry `fees` in the provider's answer (`SeenPayment.feesKobo`), recorded on the payment and posted to `paystack_fees` in the settle transaction. Provider prices change; a calculated fee would quietly disagree with the statement reconciliation compares against.

   </details>

## Practice
<!-- bite: 18b72658-404a-42e8-888f-fa187751f518 -->

1. Add the migration, `Ledger`/`PgLedger`, the fee through `settle` and the capture in `markSucceeded` (twin and fakes grown in the same change), and run the balance queries.
2. Add the refunds repository, route, permission and idempotency scope, the provider refund, the job, the sweeper lines and the two refund webhooks.
3. With Paystack's test keys, pay for an order, refund ₦500 of it, then try to refund more than is left.

**Done when** the balance query shows the fee in `paystack_fees`; the ₦500 refund is `processed` with a matching ledger movement; the too-large refund gets `422 refund-too-large` naming what is left; paying one order twice creates exactly one `paid-twice` refund with its job in the settle transaction; a forced timeout leaves one refund in `sending` and sends nothing twice; and the "should find nothing" query finds nothing.

## Tradeoffs and limits
<!-- bite: 991f59dd-1005-46f7-ada4-187344bc2a00 -->

- **A refund in `sending` needs a person, forever, until they look.** That is the price of never sending twice, and part 5 lists them every morning so the price is paid on time. A dashboard button to re-drive one would need the same check-then-act discipline as the job, not a raw status rewrite.
- **The ledger trusts the fee Paystack reports.** If they misreport, our books are wrong in their direction — which is detectable tomorrow (part 5 compares fees), not preventable today.
- **No correcting-movement UI.** `correction` exists in the kind vocabulary, but nothing posts one yet: a correction is a staff-and-accountant decision, and inventing its interface here would spend the lesson on the wrong surface.
- **`RefundRequested` carries only the id.** The route's answer is a receipt for a decision, not the refund's state; the state lives in the refunds table and arrives by webhook.

## Before moving on
<!-- bite: 08483503-aeba-49ac-8a70-c90bf1454012 -->

Every naira now has a trail: in from the customer, out to Paystack's fees, back to the customer when something went wrong. The books balance by construction, and a refund can't go out twice.

But it's all *our* side of the story. What if a webhook never arrived and a customer paid without us knowing? What if Paystack collected a different amount from the one we asked for? Our ledger would balance perfectly and still be wrong.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/045-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]]. Comparing our books with Paystack's, one Lagos day at a time.

## Related
<!-- bite: b72c2130-be80-4c1a-a1ea-af958c62e8c4 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Previous: Background Jobs and Queues 3]] — the slot claim this arc's morning job will ride
- [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]] — the `FOR UPDATE` that keeps two refunds from overspending a payment
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]] — conditional updates arbitrating at a key, again

## About this lesson
<!-- bite: 776c2581-351d-4c37-b62a-91855657278d -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4: Refunds and a Ledger That Balances]]. Written from that lesson in Spring idiom (the ledger `post` joining the caller's thread-bound transaction through the one `NamedParameterJdbcTemplate` instead of the siblings' hand-passed connection; the paid-twice refund and its job decided inside `markSucceeded`'s transaction on Background Jobs 1's receipt pattern, so `settle`'s String verdicts survive unchanged; `ProviderRefusedException` kept internal and plain beside `ErrorKind.UPSTREAM`, with the processor returning `"unknown"` rather than throwing into the worker's retry; the webhook dispatching on event before parsing, because a refund payload has no charge shape; `Action.PAYMENTS_REFUND` forcing its policy case at compile time; the route unversioned on this subject's one mount), against the post-Background-Jobs-3 state (pin 44 → 45 = 14 public + 7 login + 24 permission, policy cells 24 → 27), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the capture and refund sums (285,500 in, −14,500 after a full refund), the left-to-refund arithmetic (200,000 left of 300,000 with a failed refund ignored) and the pin and migration derivations were modelled in the batch diagram script (`scripts/diagrams/spring_batch8.py`, asserted before drawing) — but no Maven resolution, no `RestClient` refund call, no webhook delivery, no `FOR UPDATE` contention and no HTTP answer was observed, there being no Spring jars locally and no network installs; `is4xxClientError` on the thrown response exception, `treeToValue` on the refund payload shape, the partial-index `ON CONFLICT DO NOTHING` inference and the `Charge` record's new component head this batch's live-check list. Lessons pin `postgres:17`; the `V016` ledger, refunds and paid-twice SQL was exercised verbatim on a labelled scratch `postgres:16-alpine`.
- **Level:** Advanced. Lesson 44, part 4 of 5 on payments (the numbering continues the payments arc across the jobs lessons), in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers double-entry ledgers (movements, entries, append-only), recording Paystack's reported fee, refunds locked against over-refunding, an automatic refund for a double payment decided in the settle transaction, mark-before-send for money with no retry on an unknown outcome, and refund webhooks posting only when processed.
