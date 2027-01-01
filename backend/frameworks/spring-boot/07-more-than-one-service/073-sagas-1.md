---
id: 452484a2-292d-4738-9459-66c3ff2f6fe4
---

# Sagas 1: Booking a Rider, Step by Step

**A saga is one long piece of work, cut into small steps, where each step is saved for itself and each one can be undone.**

## Before you start
<!-- bite: 27882c36-d2ff-56e8-96bc-889e9592cafa -->

You should know what a transaction is, from [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions]], and how our jobs work, from [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]].

You should also know what a webhook is, from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]].

After this lesson you will be able to:

1. Say why one transaction isn't enough when another company takes part.
2. Write the whole plan of a long piece of work as one small function.
3. Save where you are, so that a crash loses nothing.
4. Deal with news that comes twice, too early or too late.

## What a saga is
<!-- bite: 693b9fd3-d337-5e3f-ab9a-10a6d33491a1 -->

Mama wants to bring food to people. Ada pays, and then we need a rider from Okada Riders. The kitchen only cooks when a rider is coming. Nobody likes rice that has been waiting for 40 minutes.

So there are three systems: our database, Paystack and Okada Riders. In our own database, a transaction makes sure that all of it happens, or nothing. But Okada Riders doesn't take part in our transaction. You can't say `ROLLBACK` to a man on a motorbike.

> **A saga is a sequence of local transactions. If a later step fails, the steps that are already done are undone by other steps, called compensations.**

A **local transaction** is a normal one, inside of one database. A **compensation** doesn't make a step disappear. It does something new that makes it good again, like giving the money back.

In this lesson, everything goes well. In the next one, everything goes wrong.

## Think of it like this
<!-- bite: 775fec02-806e-531b-a7f5-35aa12862e07 -->

You plan a wedding. You book the hall. Then you book the cook. Then the band.

You can't book all three in the same second. And what if the band can't come? Then you call the cook and the hall, and cancel them. The hall keeps some of your money. But in the end, everything is in order.

And you have a notebook. In it is what's booked and what isn't. If you fall ill, your sister takes the notebook and goes on.

**Where the picture stops working.** You know when you've fallen ill. A program can stop between any two lines, and it doesn't know that it did. So our notebook must be right after every single step.

## Terms used in this lesson
<!-- bite: da107917-9659-5a3f-be33-e9b33f4727d4 -->

1. **Step**: One small thing to do, like "book a rider".
2. **Compensation**: A step that makes an earlier one good again.
3. **State**: Where we are now, like "looking for a rider".
4. **State machine**: A list of states, and which news leads from one to the next.
5. **Pure function**: A function that only looks at what you give it. No database, no clock. The same question always gets the same answer.

## Step 1: with a boss, or without?
<!-- bite: 77d56dcf-e6fb-5842-8417-20b01713b0d9 -->

There are two ways to run a saga:

![Two ways to run a saga. Without a boss, each program hears the news of the others and does its own step, and nobody knows the whole plan. With a boss, one place knows where we are, and tells everybody what to do next](../../../images/sb12-two-ways.svg)

1. **Without a boss** (choreography). Each program listens to events and does its part. For two steps, this is nice and simple. But where's the rule "after two attempts, give the money back"? In five programs, and in none of them.
2. **With a boss** (orchestration). One place knows the plan. "Where's order 42?" is one line in one table.

We take the boss. We have another company, deadlines, and things to undo. The boss lives in our app, because the app already has the orders and the money.

## Step 2: the notebook
<!-- bite: 50a36fa4-03a7-5919-8fb1-0934b0937797 -->

```sql
ALTER TABLE orders DROP CONSTRAINT orders_status_check;
ALTER TABLE orders ADD CONSTRAINT orders_status_check
  CHECK (status IN ('awaiting_rider', 'pending', 'ready', 'collected', 'cancelled'));

-- Where we are: one line for each order that somebody wants at home.
CREATE TABLE deliveries (
  order_id   bigint      PRIMARY KEY REFERENCES orders (id),
  address    text        NOT NULL,
  state      text        NOT NULL DEFAULT 'WANTED'
             CHECK (state IN ('WANTED', 'LOOKING', 'COMING', 'ON_THE_WAY', 'DELIVERED', 'CANCELLED')),
  attempt    integer     NOT NULL DEFAULT 1,
  booking_id text,
  changed_at timestamptz NOT NULL DEFAULT now()
);

-- How we got there: everything that we heard, even what changed nothing.
CREATE TABLE delivery_diary (
  id         bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id   bigint      NOT NULL REFERENCES deliveries (order_id),
  heard_at   timestamptz NOT NULL DEFAULT now(),
  news       text        NOT NULL,
  from_state text        NOT NULL,
  to_state   text        NOT NULL
);
CREATE INDEX delivery_diary_order_idx ON delivery_diary (order_id, id);
```

1. **`deliveries`** says where we are. The order's number is the primary key, so there can never be two deliveries for one order.
2. **`delivery_diary`** says how we got there. When Ada calls and asks "where's my food?", you read it to her.
3. **`awaiting_rider`** is a new state of the order: paid, but don't cook yet. Its plates still count for the kitchen's limit of 30.

## Step 3: what can happen, and what we do
<!-- bite: 80d0c7ff-54cd-5fad-bc1f-2efc12d21a45 -->

Everything that can happen gets a name:

```java
/** Everything that can happen to a delivery. */
public sealed interface News {

    record Paid() implements News { }

    /** They have our wish. That's not a rider yet. */
    record Accepted(int attempt, String bookingId) implements News { }

    record RiderFound(int attempt, String bookingId) implements News { }

    record PickedUp(String bookingId) implements News { }

    record Arrived(String bookingId) implements News { }
}
```

And so does everything that we can do:

```java
/** Something that has to be done now. */
public sealed interface Step {

    /** Inside of our own house. */
    record SetOrder(String status) implements Step { }

    /** Somebody else has to do this, so it becomes a job. */
    record BookRider(int attempt) implements Step { }
}
```

`sealed` means: these are all of them. If we add a step one day and forget to say how it's done, Java doesn't even compile.

Why does the news say the attempt? Say our first try takes too long, and we ask a second time. Then an answer comes. Is it for the first or the second? Without a number, you'd never know.

## Step 4: the whole plan in one function
<!-- bite: 91bfac68-7c18-56c0-8f01-e143c4604763 -->

![A good day. The delivery goes from wanted to looking, then coming, on the way, and delivered. On each arrow is the news that moves it. Below is what the order is meanwhile: awaiting rider, pending, collected](../../../images/sb12-good-day.svg)

This picture is also the code:

```java
    static Decision decide(Delivery now, News news) {
        return switch (news) {
            case Paid() when now.state() == State.WANTED ->
                    new Decision(State.LOOKING, 1, null, List.of(new SetOrder("awaiting_rider"), new BookRider(1)));
            case Accepted(int attempt, String id) when now.state() == State.LOOKING && attempt == now.attempt() ->
                    new Decision(State.LOOKING, attempt, id, List.of());
            case RiderFound(int attempt, String id) when now.state() == State.LOOKING && attempt == now.attempt() ->
                    new Decision(State.COMING, attempt, id, List.of(new SetOrder("pending")));
            case PickedUp(String id) when now.state() == State.COMING && id.equals(now.bookingId()) ->
                    new Decision(State.ON_THE_WAY, now.attempt(), id, List.of(new SetOrder("collected")));
            case Arrived(String id) when now.state() == State.ON_THE_WAY && id.equals(now.bookingId()) ->
                    new Decision(State.DELIVERED, now.attempt(), id, List.of());
            default -> stay(now);   // too late, twice, or about something else
        };
    }
```

Read one line aloud: "If a rider is found **when** we're looking, and it's for this attempt, **then** we're at COMING, and the order goes to `pending`." And `pending` means for the kitchen: cook!

The last line is the most important one. News that doesn't fit changes nothing. Okada Riders says something twice? Nothing. "Arrived", before it was picked up? Nothing.

This function knows no database, no network and no clock. So you can test the whole plan in a few milliseconds.

## Step 5: hear, decide, save
<!-- bite: 685dab1f-53b5-53a2-b9c4-4232e8cc4a3a -->

This is the only place that changes a delivery:

```java
    /** Something happened. An order that nobody wants at home isn't our business. */
    public void hear(long orderId, News what) {
        transactions.inTransaction(() -> {
            Order order = orders.findByIdForUpdate(orderId).orElseThrow();   // one after the other, for each order
            Delivery now = deliveries.find(orderId).orElse(null);
            if (now == null) {
                return null;
            }
            Decision decision = Plan.decide(now, what);
            deliveries.writeDown(orderId, what, now.state(), decision.state());
            deliveries.save(orderId, decision);
            decision.steps().forEach(step -> take(step, order));
            LOG.info("delivery {}: {}, so {} -> {}", orderId, what, now.state(), decision.state());
            return null;
        });
    }
```

1. **`findByIdForUpdate`** locks the order. If two pieces of news come at the same moment, the second one waits. Then it sees what the first one has changed.
2. **Decide**, with the pure function.
3. **Write it down and do the steps**, all in one transaction.

But how can we book a rider inside of a transaction? We don't! Look at the last part:

```java
    /** All of this is in the same transaction. What somebody else has to do is only written down here. */
    private void take(Step step, Order order) {
        switch (step) {
            case Step.SetOrder(String status) -> {
                orders.updateStatus(order.id(), status);
                if (status.equals("collected")) {
                    outbox.say(new OrderCollected(order.id(), order.customerId()));
                }
                news.publishEvent(new OrderChanged(order.id()));
            }
            case Step.BookRider(int attempt) ->
                    jobs.add(JobKind.BOOK_RIDER, Delivery.reference(order.id(), attempt), Duration.ZERO);
        }
    }
```

**What's in our own house, we do at once. What somebody else has to do becomes a job.** The job is a line in our database, so it's saved together with the new state, or not at all. This is the trick from [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|the outbox]] once more.

## Step 6: paid, and looking
<!-- bite: 1b52d895-8118-5aa1-ae2c-3ee74c233e00 -->

The saga starts in the same transaction in which the money is counted. In `OrdersService.markPaid`:

```java
    /** Not for a route: only a payment that we checked may call this. */
    public boolean markPaid(long orderId, int paidNaira) {
        return transactions.inTransaction(() -> {
            if (!ordersRepository.markPaid(orderId, paidNaira)) {
                return false;
            }
            Order order = ordersRepository.findById(orderId).orElseThrow();
            outbox.say(new OrderPaid(orderId, order.customerId(), order.dishId(), order.quantity(), paidNaira));
            deliveries.hear(orderId, new News.Paid());   // in this same transaction: paid, and we're looking for a rider
            news.publishEvent(new OrderChanged(orderId));
            return true;
        });
    }
```

If the lights go out in the middle, Ada hasn't paid yet, and Paystack tells us again. There's no moment in which she has paid and nobody looks for a rider. A test makes sure of it:

```java
    /** Paid and "look for a rider" are one thing. Never one without the other. */
    @Test
    void ifTheJobCannotBeWrittenDownNothingIsPaid() {
        doThrow(new IllegalStateException("the lights went out")).when(jobs).add(any(), anyString(), any());
        assertThrows(IllegalStateException.class, () -> orders.markPaid(order, 2_000));
        assertEquals("pending", status());
        assertEquals(State.WANTED, state());
        assertEquals(null, ordersRepository.findById(order).orElseThrow().paidAt());
    }
```

## Step 7: book the rider, once
<!-- bite: 059c0402-e308-5854-abbb-d4ec4e689f3b -->

Our worker takes the job:

```java
    @Override
    public void run(String reference) {
        long orderId = Long.parseLong(reference.split(":")[0]);
        int attempt = Integer.parseInt(reference.split(":")[1]);
        Delivery now = deliveries.find(orderId).orElseThrow();
        if (now.state() != State.LOOKING || now.attempt() != attempt) {
            return;   // this was so slow that nobody needs it any more
        }
        String bookingId = okada.book(reference, now.address());
        service.hear(orderId, new News.Accepted(attempt, bookingId));
    }
```

And this is the call:

```java
    /** With the same reference, they give us the same booking again. So a second try doesn't bring a second rider. */
    public String book(String reference, String address) {
        Booking booking = okada.post().uri("/bookings").contentType(MediaType.APPLICATION_JSON)
                .header("Idempotency-Key", reference)
                .body(Map.of("reference", reference, "address", address))
                .retrieve().body(Booking.class);
        if (booking == null || booking.bookingId() == null) {
            throw new IllegalStateException("Okada Riders gave no number for " + reference);
        }
        return booking.bookingId();
    }
```

A job may run twice. Maybe Okada Riders got our wish, but their answer was lost on the way. So we send an `Idempotency-Key`, and it's always the same for this attempt: `42:1`. They see it and say: "I know this one. It's booking ok-7." One rider, and not two.

You know this from [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency]]. There, phones did this to us. Now we do it to somebody else.

## Step 8: they call us
<!-- bite: 56556a60-f0e9-5d26-bb61-af86e3dd34cb -->

Finding a rider takes minutes. So Okada Riders doesn't let us wait, but calls back, at `/webhooks/okada`. Their call has a signature, like Paystack's. This is what we do with it:

```java
        int attempt = Integer.parseInt(reference.group(2));
        News news = switch (String.valueOf(said.event())) {
            case "rider.found" -> new News.RiderFound(attempt, said.bookingId());
            case "food.picked-up" -> new News.PickedUp(said.bookingId());
            case "food.arrived" -> new News.Arrived(said.bookingId());
            default -> null;   // other news that we don't need
        };
        if (news != null) {
            service.hear(Long.parseLong(reference.group(1)), news);   // only then we say 200, or they'd never tell us again
        }
    }
```

Two things are easy to get wrong:

1. **Say 200 only when it's saved.** If you say it before, and then the database fails, they'll never tell you again.
2. **Take a secret of its own.** We also send webhooks to them, with `OKADA_WEBHOOK_SECRET`. If both used the same one, somebody could catch our own webhook and send it back to us.

Sometimes "rider found" comes before we've heard the booking number from our own call. That happened to me on the first try! It's fine, because the news brings the attempt and the number with it.

## Trying it
<!-- bite: 4376a39a-7e4f-5612-b7dd-85afa88cf536 -->

Start the fake Okada Riders, the app and the worker, each in its own window:

```bash
java tools/FakeOkada.java
```

```bash
OKADA_API_KEY=demo-okada-key java -jar target/mama-put-0.0.1-SNAPSHOT.jar --spring.profiles.active=postgres
```

```bash
OKADA_API_KEY=demo-okada-key java -jar target/mama-put-0.0.1-SNAPSHOT.jar --spring.profiles.active=postgres,worker
```

Place an order, say where you live, and pay:

```bash
curl -X PUT localhost:8080/orders/42/delivery -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"address": "3 Akoka Road"}'
```

A rider is found at once. Then you play the rider:

```bash
curl -X POST localhost:9091/say/food.picked-up/42:1
curl -X POST localhost:9091/say/food.arrived/42:1
curl localhost:8080/orders/42/delivery -H "Authorization: Bearer $TOKEN"
```

Now stop the worker, pay for another order, and wait. The order says `awaiting_rider`. Start the worker again, and a moment later, a rider comes. Nothing was lost.

## Your project so far
<!-- bite: b8737cde-af23-564e-abcc-ff450e7e48e2 -->

```text
mama-put/
├── tools/FakeOkada.java                        ← takes bookings now, and calls us back
└── src/main/
    ├── resources/db/migration/V025__deliveries.sql   ← new
    └── java/…/mamaput/
        ├── delivery/                           ← new
        │   ├── State.java · News.java · Step.java · Decision.java
        │   ├── Plan.java                       ← the whole plan
        │   ├── DeliveriesService.java          ← hear, decide, save
        │   ├── BookRiderJob.java · OkadaClient.java
        │   ├── OkadaWebhookController.java     ← they call us
        │   └── DeliveriesController.java       ← for customers
        └── orders/OrdersService.java           ← markPaid starts it
```

## Common pitfalls
<!-- bite: 59c80d06-9b5e-5477-987b-3df8b5fd0e1f -->

1. **Calling another company inside a transaction.** It holds your locks while you wait. And after a rollback, the rider still comes.
2. **The state in one transaction, the job in the next.** A crash in between, and Ada waits forever.
3. **Trusting the order of the news.** It comes twice, late, and in the wrong order.
4. **Rules all over the place.** If you find `if (state == …)` in five classes, you no longer have a plan.
5. **The wrong text.** Our message says "Your food is ready. Come while it is hot!" That's wrong for a delivery, so we don't send it there. Think of such things when you add a new way.

## Check your understanding
<!-- bite: d879919b-bd44-5462-9480-00aa6735fa34 -->

Try each one before you open the answer.

1. <!-- q: mcq id="162129d4" -->
   Why can't one transaction cover the payment and the rider?

   - [ ] It would be too slow for PostgreSQL
   - [ ] Transactions can only have three steps
   - [x] Okada Riders doesn't take part in our transaction
   - [ ] Paystack forbids it

   <details><summary>Answer</summary>

   A transaction ends where our database ends.

   </details>

2. <!-- q: mcq id="0960ae85" -->
   The delivery is at `COMING`. The same `RiderFound` comes a second time. What happens?

   - [x] Nothing changes, and it's in the diary
   - [ ] A second rider is booked
   - [ ] The order is cancelled
   - [ ] An exception, and they send it again

   <details><summary>Answer</summary>

   It doesn't fit to `COMING`, so the last line of the plan is used.

   </details>

3. <!-- q: open id="0045a3fb" -->
   Why is "book a rider" a job, but "set the order to `pending`" isn't?

   <details><summary>Answer</summary>

   The order is in our own database, so it can be in the same transaction. Okada Riders is outside. So we only write down that it has to be done.

   </details>

4. <!-- q: open id="63c71064" -->
   We ask for a rider. They book one, but the answer gets lost. The job runs again. Why do we not get two riders?

   <details><summary>Answer</summary>

   Both calls carry the same `Idempotency-Key`, `42:1`. So they know that it's the same wish, and give us the same booking.

   </details>

5. <!-- q: exact id="40ffb958" answer="3" -->
   Ada orders 2 plates, and a rider is being looked for. 25 other plates are waiting in the kitchen. The limit is 30. How many more plates can be ordered now?

   <details><summary>Answer</summary>

   25 and her 2 are 27. `awaiting_rider` counts, too.

   </details>

## Practice
<!-- bite: bd6a4df5-20c0-5c79-b105-d8732e734c0e -->

1. Add a new state `AT_THE_KITCHEN`: the rider has arrived, but has no food yet. Which news leads there? Change only `Plan`, `State`, `News`, the webhook and the migration.
2. Write a test: `PickedUp` comes for a booking that isn't ours. What should happen?
3. Stop the app (not the worker) while Okada Riders finds a rider. What does their call get? What would a real company do then?

**Done when** a paid order waits for its rider, the kitchen only sees it after that, and the diary tells the whole story.

## Before moving on
<!-- bite: c0ac4849-a7e3-5711-8028-13f326c19c4b -->

On a good day, our saga works. It's saved after each step, and it isn't confused by news that comes twice.

But today, it rains in Lagos. Nobody is free. Or worse: they don't even answer. Ada's money is with us, two plates are reserved, and nobody cooks. How long do we wait? And how do we undo everything?

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/074-sagas-2|Sagas 2: When No Rider Comes]].

## Related
<!-- bite: 0696b219-96df-5e9b-a309-c5531a44cbb1 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/072-api-gateway|Previous: API Gateway]]
- [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]: the outbox, the same trick for events
- [[backend/frameworks/express/07-more-than-one-service/071-sagas-1|The same lesson in Express]]. There, the steps have a table of their own. We already have one, our jobs

## About this lesson
<!-- bite: 5a5546bf-87f8-4f1b-bd19-f6a66c8c56c8 -->

- **Run:** 2026-12-31, on Spring Boot 4.2.1, Java 21 and PostgreSQL 18, with a fake Okada Riders. 400 tests in the app and 97 in `notifications` pass, and the checks against the running programs too.
- **Level:** Advanced. Lesson 73, part 1 of 2 on sagas, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers sagas, choreography and orchestration, a state machine as a pure function with sealed interfaces, steps as jobs in the same transaction, and signed webhooks from a partner. Okada Riders isn't a real company with this API: ours is made up.
