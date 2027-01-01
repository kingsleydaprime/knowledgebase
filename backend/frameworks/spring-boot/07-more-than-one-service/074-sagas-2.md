---
id: 3a7df726-5b11-4cdd-9aa7-1e0cadd01553
---

# Sagas 2: When No Rider Comes

**A compensation is a new step that makes an earlier step good again, because the earlier one can't be made to disappear.**

## Before you start
<!-- bite: 378a5278-6a44-522e-810a-49d047c57bc4 -->

You should have the delivery from [[backend/frameworks/spring-boot/07-more-than-one-service/073-sagas-1|part 1]].

You should also know how we give money back, from [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Payments and Webhooks 4]].

After this lesson you will be able to:

1. Give each step that waits a deadline.
2. Undo a saga, the last step first.
3. Deal with a "yes" that comes when nobody needs it any more.
4. Say from which step on there's no way back.
5. Test a plan with 100,000 made-up days.

## What a compensation is
<!-- bite: 1f1bffd1-572d-5f83-b6b5-f001a83434ce -->

It's raining. Ada has paid ₦3,000, and two plates are reserved for her. We ask for a rider. "Nobody is free." We ask again. Silence.

What now? The payment has really happened, and we can't make it not happen. But we can send the same money back.

> **A compensating transaction is a new transaction that undoes the effect of an earlier one that is already committed.**

"Committed" means saved for good. "The effect" is what has changed for people: Ada had less money, and now she has it again. On her bank statement, she sees both.

Mama's rule is: two attempts, ten minutes each. Then we give up, and everything goes back.

![A bad day. Paid, and first attempt: nobody is free. Second attempt: no answer for ten minutes. Then everything is undone, the last thing first: the booking is cancelled, the plates go back, the money goes back, and Ada hears why](../../../images/sb12-bad-day.svg)

## Think of it like this
<!-- bite: 2751a024-188c-5af5-99a3-9d57bcb77a9a -->

It's the wedding again. The band can't come, and there's no other one. So you take your notebook and read it backwards: cancel the cook, cancel the hall, call the guests.

You don't stop halfway, because you're tired. If the owner of the hall doesn't pick up the phone, you call again tomorrow. Otherwise you pay for a hall in which nobody dances.

**Where the picture stops working.** The band could call an hour later: "We can come after all!" You'd remember that it's over. A program remembers only what you've told it to.

## Terms used in this lesson
<!-- bite: 4632b316-49ca-5baa-adc5-096e277fc1c6 -->

1. **Deadline**: The time until which we wait for an answer.
2. **Attempt**: One try to get a rider. We have two.
3. **Late news**: An answer to a question that nobody asks any more.
4. **Pivot**: The step after which there's no way back.
5. **Simulation**: A test that makes up many days by itself, and looks whether some rules are always true.

## Step 1: silence is news, too
<!-- bite: a89c998a-dfc6-5949-95df-2b4eb62fd150 -->

If they say "nobody is free", that's easy. But if they say nothing? Then nothing happens in our program either. No error, no line in the log. Ada just waits.

So somebody has to look at the clock. We write down a second job together with each attempt, for ten minutes later:

```java
            case Step.BookRider(int attempt) -> {
                String reference = Delivery.reference(order.id(), attempt);
                jobs.add(JobKind.BOOK_RIDER, reference, Duration.ZERO);
                jobs.add(JobKind.STOP_WAITING, reference, PATIENCE);
            }
```

After ten minutes, it says `NoAnswer` with its attempt:

```java
    @Override
    public void run(String reference) {
        String[] parts = reference.split(":");
        service.hear(Long.parseLong(parts[0]), new News.NoAnswer(Integer.parseInt(parts[1])));
    }
```

And if a rider came long ago? Then this news doesn't fit, and it changes nothing. That's much simpler than stopping the clock.

## Step 2: three new things can happen
<!-- bite: 38458fee-7841-5f08-b27b-4c141fb07fb0 -->

```java
    /** They say that nobody is free. */
    record NoRider(int attempt) implements News { }

    /** They say nothing, and we've waited long enough for this attempt. */
    record NoAnswer(int attempt) implements News { }

    /** The customer has changed their mind. */
    record NotWanted() implements News { }
```

This is the whole plan now:

```java
    static Decision decide(Delivery now, News news) {
        return switch (news) {
            // A rider that we don't need (any more) must not come, wherever we are now.
            case Accepted(int attempt, String id) when !isOurs(now, attempt, id) -> stay(now, new CancelBooking(id));
            case RiderFound(int attempt, String id) when !isOurs(now, attempt, id) -> stay(now, new CancelBooking(id));

            case Paid() when now.state() == State.WANTED ->
                    new Decision(State.LOOKING, 1, null, List.of(new SetOrder("awaiting_rider"), new BookRider(1)));
            case Accepted(int attempt, String id) when now.state() == State.LOOKING ->
                    new Decision(State.LOOKING, attempt, id, List.of());
            case RiderFound(int attempt, String id) when now.state() == State.LOOKING ->
                    new Decision(State.COMING, attempt, id, List.of(new SetOrder("pending")));
            case PickedUp(String id) when now.state() == State.COMING && id.equals(now.bookingId()) ->
                    new Decision(State.ON_THE_WAY, now.attempt(), id, List.of(new SetOrder("collected")));
            case Arrived(String id) when now.state() == State.ON_THE_WAY && id.equals(now.bookingId()) ->
                    new Decision(State.DELIVERED, now.attempt(), id, List.of());

            case NoRider(int attempt) when now.state() == State.LOOKING && attempt == now.attempt() -> onceMore(now);
            case NoAnswer(int attempt) when now.state() == State.LOOKING && attempt == now.attempt() -> onceMore(now);
            case NotWanted() when now.state() == State.LOOKING -> undo(now, "customer-cancelled");
            default -> stay(now);   // too late, twice, or about something else
        };
    }

    private static boolean isOurs(Delivery now, int attempt, String bookingId) {
        return now.state() != State.CANCELLED && attempt == now.attempt()
                && (now.bookingId() == null || now.bookingId().equals(bookingId));
    }

    private static Decision onceMore(Delivery now) {
        if (now.attempt() == MOST_ATTEMPTS) {
            return undo(now, "no-rider");
        }
        List<Step> steps = letGo(now);
        steps.add(new BookRider(now.attempt() + 1));
        return new Decision(State.LOOKING, now.attempt() + 1, null, steps);
    }

    /** Backwards: the last thing that we did is the first one that we undo. */
    private static Decision undo(Delivery now, String reason) {
        List<Step> steps = letGo(now);
        steps.add(new GiveBack(reason));
        return new Decision(State.CANCELLED, now.attempt(), now.bookingId(), steps);
    }

    /** They may still find a rider for this booking tomorrow. So we don't only forget it, we cancel it. */
    private static List<Step> letGo(Delivery now) {
        return now.bookingId() == null ? new ArrayList<>() : new ArrayList<>(List.of(new CancelBooking(now.bookingId())));
    }
```

1. **`onceMore`** tries again, or gives up after the second attempt.
2. **`undo`** goes backwards. The booking was the last step, so it's the first one to go.
3. **`letGo`** cancels a booking that we don't wait for any more. This is easy to forget! They may still find a rider for it in half an hour.

## Step 3: give everything back
<!-- bite: 5133d228-253d-5691-981f-6b3c2cfe7226 -->

`GiveBack` is one step, because everything in it is in our own house. So it's one transaction:

```java
            case Step.GiveBack(String reason) -> {
                orders.updateStatus(order.id(), "cancelled");
                orders.adjustPortions(order.dishId(), -order.quantity());
                refunds.giveAllBack(order.id(), reason);   // our own note, and a job that tells Paystack
                outbox.say(new OrderCancelled(order.id(), order.customerId(), reason));
                news.publishEvent(new OrderChanged(order.id()));
            }
```

If one line fails, none of them has happened, and the job comes again. There's never a cancelled order whose money stays with us.

The money itself goes back the way it has since lesson 44: we write the refund down, and a job tells Paystack. This is the method:

```java
    /** We couldn't do what was paid for. Whatever the staff has given back already isn't given back twice. */
    public void giveAllBack(long orderId, String reason) {
        for (Payment payment : payments.succeededForUpdate(orderId)) {
            int given = refunds.ofPayment(payment.id()).stream()
                    .filter(refund -> !refund.status().equals("failed")).mapToInt(Refund::amountKobo).sum();
            if (given < payment.amountKobo()) {
                writeDown(payment, payment.amountKobo() - given, reason, null);
            }
        }
    }
```

Why does it add up what was given back before? Maybe Mama's helper has already given ₦500 back because Ada had to wait. If we now send the full price, we've paid twice.

## Step 4: undoing must not give up
<!-- bite: 6c217d7f-a0a1-5e6e-99a7-a62712338066 -->

A normal job gives up after a few tries. Cancelling a booking may not. So it has 1,000 tries, and the pauses between them grow up to six hours.

```java
    BOOK_RIDER("book-rider", 5, 8),
    STOP_WAITING("stop-waiting", 5, 100),
    CANCEL_BOOKING("cancel-booking", 5, 1000),   // undoing must work in the end
```

Then it must be harmless to do it again and again. It is, if you think about what we really want:

```java
    /** We want that there's no rider. If they don't know this booking (any more), there's none, and that's fine. */
    public void cancel(String bookingId) {
        try {
            okada.delete().uri("/bookings/{id}", bookingId).retrieve().toBodilessEntity();
        } catch (HttpClientErrorException.NotFound ex) {
            // nothing to do
        }
    }
```

We don't want "a successful DELETE". We want that no rider comes. If they say 404, "I don't know this booking", then no rider comes. Done!

## Step 5: a "yes" that comes too late
<!-- bite: 69455c93-c2d4-5c40-8452-89edc03e1b26 -->

At 12:13, we give up. At 12:15, Okada Riders calls: "I have a rider for you!" Without a rule for this, a man now drives through the rain for food that nobody has cooked, and he wants his money.

These are the first two lines of the plan:

```java
// A rider that we don't need (any more) must not come, wherever we are now.
case Accepted(int attempt, String id) when !isOurs(now, attempt, id) -> stay(now, new CancelBooking(id));
case RiderFound(int attempt, String id) when !isOurs(now, attempt, id) -> stay(now, new CancelBooking(id));
```

```java
    private static boolean isOurs(Delivery now, int attempt, String bookingId) {
        return now.state() != State.CANCELLED && attempt == now.attempt()
                && (now.bookingId() == null || now.bookingId().equals(bookingId));
    }
```

**They're at the top on purpose, and not only for `CANCELLED`.** Think of this: the first attempt takes too long. The second one finds a rider, and the kitchen cooks. Now the first one says yes, too. Without this rule, two riders come for one plate of rice.

## Step 6: no way back
<!-- bite: d9bd9a02-c78c-55ad-b190-1bc42bfe2ada -->

![Until when can we go back? While we look for a rider, everything can be undone. When a rider is found, the kitchen cooks, and only a person decides. When the rider has the food, there is only forward](../../../images/sb12-no-way-back.svg)

Can Ada change her mind? This is a question for Mama, not for a programmer. Our answer:

1. **While we're looking**: yes, and all her money comes back.
2. **When a rider is coming**: no. The rice is already in the pot. "Please call Mama." Then a person decides.
3. **When the rider has the food**: no. You can't put rice back into the pot. This step is the **pivot**. From here on, the saga only goes forward.

```java
    /** "I've changed my mind." Only as long as nobody cooks for it. */
    public Delivery cancel(AuthUser actor, long orderId) {
        mine(actor, orderId, orders.findById(orderId));
        hear(orderId, new News.NotWanted());
        return deliveries.find(orderId).filter(now -> now.state() == State.CANCELLED)
                .orElseThrow(TooLateToCancelException::new);
    }
```

First we tell the plan that she doesn't want it. Then we look at what became of it. We don't ask before, "may she?", because a rider could be found in the moment between our question and our answer.

## Step 7: tell Ada
<!-- bite: 0eb683ce-ee9f-56c4-9029-2d98302d596a -->

`order.cancelled` is a new event. It has an example in `contracts/`, and both programs test against it:

```json
{
  "id": "0b0f6d0e-5c1e-4c86-9d43-6f0a4f0c2b11",
  "type": "order.cancelled",
  "version": 1,
  "occurredAt": "2026-12-25T11:40:03Z",
  "data": {"orderId": 42, "customerId": 7, "reason": "no-rider"}
}
```

`notifications` makes a message out of it:

```java
    private void cancelled(OrderCancelled order) {
        String about = "" + order.orderId();
        String why = order.reason().equals("no-rider") ? "we found no rider" : "you asked us to";
        messages.tell(order.customerId(), Kind.CANCELLED, about, Map.of("order", about, "why", why), Duration.ZERO);
    }
```

And Ada reads: "Hello Ada, order 42 is cancelled, because we found no rider. Your money is on its way back." She hears it last, because only then it's true.

## Step 8: 100,000 days
<!-- bite: 54b2d7b6-9c6d-5054-813f-59fb92787e65 -->

For the plan, we have a list of cases: this state, this news, that answer. But you only write down the cases that you think of. The bad ones are those you don't think of.

So let the computer make up days, with news in any order, twice, or too late:

```java
    @Test
    void whateverHappensNobodyIsCheated() {
        int[] ends = new int[State.values().length];
        for (int seed = 0; seed < 100_000; seed++) {
            Random dice = new Random(seed);
            Delivery now = new Delivery(42, "3 Akoka Road", State.WANTED, 1, null);
            List<News> day = new ArrayList<>(List.of(new News.Paid()));
            for (int i = dice.nextInt(14); i > 0; i--) {
                day.add(any(dice));
            }
            List<Step> steps = new ArrayList<>();
            for (News news : day) {
                Decision decision = Plan.decide(now, news);
                steps.addAll(decision.steps());
                now = new Delivery(42, now.address(), decision.state(), decision.attempt(), decision.bookingId());
            }
            ends[now.state().ordinal()]++;
            String what = "day " + seed + ": " + day + " -> " + now + " " + steps;
            long moneyBack = steps.stream().filter(GiveBack.class::isInstance).count();
            assertEquals(now.state() == State.CANCELLED ? 1 : 0, moneyBack, what);
            assertTrue(moneyBack == 0 || !steps.contains(new SetOrder("pending")), () -> "cooked and paid back, " + what);
            assertTrue(steps.stream().filter(BookRider.class::isInstance).count() <= 2, what);
            for (News news : day) {   // each rider who said yes is the one who comes, or was sent away
                if (news instanceof News.RiderFound(int attempt, String id)) {
                    boolean comes = now.state() != State.CANCELLED && id.equals(now.bookingId());
                    assertTrue(comes || steps.contains(new CancelBooking(id)), () -> "a rider too many, " + what);
                }
            }
        }
        for (State state : List.of(State.LOOKING, State.COMING, State.ON_THE_WAY, State.DELIVERED, State.CANCELLED)) {
            assertTrue(ends[state.ordinal()] > 100, "we've hardly ever seen " + state);   // or this test would say little
        }
    }
```

After each day, some things must be true, whatever happened:

1. Whoever is cancelled gets their money back once. Nobody else gets any.
2. We never cook **and** pay back.
3. Each rider who said yes is the one who comes, or was sent away.

If one of them isn't true, the test prints the whole day. `new Random(seed)` always makes up the same day for the same number, so you can look at it again and again.

And look at the end: it counts how often each state was reached. A simulation in which nobody ever finds a rider would be green, too, and say nothing.

## Trying it
<!-- bite: 7c1b3979-9741-5523-86fa-e6758de5c6c4 -->

Our fake Okada Riders has moods. Make them say no, and then place an order for a delivery and pay:

```bash
curl -X POST localhost:9091/mood/no-riders
```

Then look into the diary, with the token of somebody from the staff:

```bash
curl localhost:8080/orders/42/delivery/diary -H "Authorization: Bearer $STAFF"
```

```json
{"data": [
  "Paid[]: WANTED -> LOOKING",
  "NoRider[attempt=1]: LOOKING -> LOOKING",
  "NoRider[attempt=2]: LOOKING -> CANCELLED"
]}
```

Depending on who's faster, you also see `Accepted` in between.

I tried all of these with the real programs:

| What Okada Riders does | What happened |
|---|---|
| says no twice | cancelled, plates back, one refund, sent to Paystack |
| says nothing twice | the same after the second deadline, and the bookings are cancelled |
| says yes for the first attempt, during the second | nothing changes |
| says yes after we gave up | still cancelled, still one refund |
| is broken for a while | the job waits and tries again, then a rider comes |

If you don't want to wait for ten minutes: `UPDATE jobs SET run_at = now() WHERE kind = 'stop-waiting'`.

## Your project so far
<!-- bite: a9659870-0826-5aa2-89cb-fdd616008622 -->

```text
mama-put/
├── contracts/order.cancelled.v1.json           ← new
├── src/main/java/…/mamaput/
│   ├── delivery/
│   │   ├── Plan.java                           ← onceMore, undo, letGo
│   │   ├── StopWaitingJob.java                 ← new: the clock
│   │   ├── CancelBookingJob.java               ← new
│   │   └── DeliveriesController.java           ← cancel, and the diary
│   └── payments/RefundsService.java            ← giveAllBack
├── src/test/java/…/delivery/ManyDaysTest.java  ← new
└── notifications/                              ← a new message: CANCELLED
```

## Common pitfalls
<!-- bite: 65d30a12-ba41-5a9c-9063-a6fcad07c9c4 -->

1. **Waiting without an end.** Every step that waits for somebody needs a deadline.
2. **A deadline that doesn't say for which attempt.** Then the clock of the first one stops the second one.
3. **Forgetting the booking, instead of cancelling it.** They haven't forgotten it.
4. **Giving up while undoing.** "Cancelled" is in our database, and Ada's money is still with us.
5. **Undoing after the pivot.** The food is on its way. Now only a person can help.

## Check your understanding
<!-- bite: 8299b8c0-943c-5572-8f29-bf2b77d0a76d -->

Try each one before you open the answer.

1. <!-- q: mcq id="df5a2a57" -->
   We're at the second attempt. The clock of the first one rings. What happens?

   - [ ] The order is cancelled
   - [ ] A third attempt
   - [ ] The second booking is cancelled
   - [x] Nothing

   <details><summary>Answer</summary>

   `NoAnswer(1)` doesn't fit to attempt 2.

   </details>

2. <!-- q: mcq id="b0432d5b" -->
   Okada Riders answers our `DELETE /bookings/ok-7` with 404. What does our job do?

   - [x] It's done
   - [ ] It tries again
   - [ ] It books again
   - [ ] It gives the money back

   <details><summary>Answer</summary>

   We want that no rider comes, and none does.

   </details>

3. <!-- q: open id="334f4fab" -->
   Why are the lines about a rider that isn't ours at the top of the plan, for all states?

   <details><summary>Answer</summary>

   Such a yes can come at any time: while we're looking a second time, while another rider is coming, or after we gave up. In each case, a rider would come for nothing.

   </details>

4. <!-- q: open id="e24f2b5f" -->
   Ada pressed "cancel" in the same second in which a rider was found. What can happen, and why is it always right?

   <details><summary>Answer</summary>

   Both have to lock the order, so one of them is first. If it's Ada, the order is cancelled, and the rider that comes after is sent away. If it's the rider, Ada hears that it's too late.

   </details>

5. <!-- q: exact id="bcc3415f" answer="2500" -->
   Ada paid ₦3,000. Mama's helper gave her ₦500 back. Then the delivery is cancelled. How many naira do we send back now? Write only the number.

   <details><summary>Answer</summary>

   3,000 less 500.

   </details>

## Practice
<!-- bite: a46d32ff-d33a-59fe-8e36-c14fa36a1757 -->

1. Mama wants three attempts now. What do you have to change? Which tests complain, and are they right?
2. Take the two lines from step 5 out of the plan and run `ManyDaysTest`. Read the day that it prints, and explain it.
3. Write an SQL query that finds deliveries that have been `LOOKING` for more than half an hour. What would that mean?

**Done when** no rider comes, and after it, the plates, the money and the bookings are as if nothing had been ordered.

## Before moving on
<!-- bite: cdcb4b5d-308c-5e9e-9f0c-60390e533171 -->

Our delivery is now safe against rain, silence and late calls. The trick was always the same: one plan, news with a number, and undoing that never gives up.

Meanwhile, the kitchen has a new problem. The cooks have a big screen. It wants to know: how many plates of each dish, for whom, since when, and is a rider coming? For this, the database has to look into five tables, every few seconds.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/075-cqrs-1|CQRS 1: A Board Shaped for the Kitchen]].

## Related
<!-- bite: 6bc50263-eaa5-5f5d-adf9-9025c0867ce1 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/073-sagas-1|Previous: Sagas 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Payments and Webhooks 4]]: refunds
- [[backend/frameworks/express/07-more-than-one-service/072-sagas-2|The same lesson in Express]]. There, a saga has a state "compensating" while it undoes things. Ours does all of its own part in one transaction, so it doesn't need one

## About this lesson
<!-- bite: 6d838163-8dea-4ca8-a8c2-0dc8d85089b6 -->

- **Run:** 2026-12-31, on Spring Boot 4.2.1, Java 21, PostgreSQL 18 and Valkey, with a fake Okada Riders and a fake Paystack. 414 tests in the app and 99 in `notifications` pass, and the checks against the running programs too. Not tried: a real delivery company, and a booking that can't be cancelled for days.
- **Level:** Advanced. Lesson 74, part 2 of 2 on sagas, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers deadlines as jobs, a second attempt, compensations, late news, the pivot, and testing a plan with random days.
