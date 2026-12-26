---
id: bd8b248e-feb9-43e2-abd2-e93c757d6df9
---

# Calling Other Services Safely 2: Circuit Breakers and Fallbacks

**A circuit breaker stops asking a program that doesn't answer, and looks again after a rest. A fallback is what we do in the meantime.**

## Before you start
<!-- bite: 649ba09b-f46d-5326-92b0-7474588af356 -->

You should have the deadlines and retries from [[backend/frameworks/spring-boot/07-more-than-one-service/069-calling-services-safely-1|part 1]].

After this lesson you will be able to:

1. Build a circuit breaker with its three states.
2. Say which failures count, and which are simply a clear answer.
3. Choose a good fallback, and know when there is none.
4. Keep one slow partner from using up everything.

## What a circuit breaker is
<!-- bite: d36ce59f-de3b-58a6-9645-b127e54ea7e0 -->

In part 1, the app was frozen, and each message waited half a second for nothing. After five failures in a row, we know enough.

You have a breaker at home, too. If there's too much current, it switches off, and your house doesn't burn. In a program, it switches off the calls. Then each call fails at once, without asking. This helps both sides: we don't wait, and the other program gets a rest.

![The three states of a breaker. Closed: all calls go through. After five failures in a row it opens, and every call fails at once. After 15 seconds, one call may try. If it works, the breaker closes. If not, it stays open for another 15 seconds](../../../images/sb11-breaker.svg)

Be careful with the words: **closed is good**. It's like a switch, where a closed one lets the current through.

## Think of it like this
<!-- bite: 9acde18c-f04a-586b-a0c1-dda0dfd1074c -->

The tomato seller wasn't there this morning, and at noon he wasn't there, either. After the fifth time, Mama says: "He's closed today. Take the tins!"

After a while, she sends one boy to look. Only one! If the seller is back, all the boys may go again.

The tins are the fallback. The stew isn't as good, but the customers eat.

**Where the picture stops working.** Tins work for tomatoes. But if there's no money in the till, you can't write "your change, more or less" on a piece of paper. Not everything has a fallback.

## Terms used in this lesson
<!-- bite: 97c6ac66-e895-525b-95d1-8e58610928ac -->

1. **Circuit breaker**: Counts the failures, and stops the calls for a while.
2. **Closed, open, half open**: All may ask, nobody may ask, one may try.
3. **Fallback**: A worse answer that is still useful: an old one, or a general one.
4. **Bulkhead**: A wall inside a ship. Water in one room doesn't sink the ship. For us: a limit on how many calls may wait for the same partner.

## Step 1: the breaker
<!-- bite: b0dbc3fa-a184-51c8-ad98-ac6b8c0e38a3 -->

There are libraries for this, like Resilience4j. But it's a small class, and if you've written it once, you understand all of them:

```java
/** Stops asking somebody who doesn't answer, and tries again after a rest. Many threads may use it at once. */
public class Breaker {

    /** We didn't even ask. */
    public static class OpenException extends RuntimeException {

        OpenException(String name) {
            super(name + " doesn't answer, so we don't ask for a while");
        }
    }

    private static final Logger LOG = LoggerFactory.getLogger(Breaker.class);
    private static final int MOST = 5;

    private final String name;
    private final Duration rest;
    private final Clock clock;
    private final Predicate<RuntimeException> isIll;

    private int inARow;          // failures, one after the other
    private Instant openUntil;   // null: closed, everybody may ask
    private boolean trying;      // the rest is over, and one of us is asking

    /** isIll says which exceptions mean that they are in trouble. "There's no such customer" is a good answer. */
    public Breaker(String name, Duration rest, Clock clock, Predicate<RuntimeException> isIll) {
        this.name = name;
        this.rest = rest;
        this.clock = clock;
        this.isIll = isIll;
    }

    public <A> A ask(Supplier<A> question) {
        boolean itsTheTry = mayI();
        boolean well = false;
        try {
            A answer = question.get();   // outside of our lock, because this may take long
            well = true;
            return answer;
        } catch (RuntimeException ex) {
            well = !isIll.test(ex);
            throw ex;
        } finally {
            heard(well, itsTheTry);
        }
    }

    /** True if this call is the one that finds out whether they're back. */
    private synchronized boolean mayI() {
        if (openUntil == null) {
            return false;
        }
        if (trying || clock.instant().isBefore(openUntil)) {
            throw new OpenException(name);
        }
        trying = true;
        return true;
    }

    private synchronized void heard(boolean well, boolean itsTheTry) {
        if (itsTheTry) {
            trying = false;
        } else if (openUntil != null) {
            return;   // an old call that ends now. Only the try decides
        }
        if (well) {
            if (openUntil != null) {
                LOG.info("{} is back", name);
            }
            inARow = 0;
            openUntil = null;
        } else if (itsTheTry || ++inARow == MOST) {
            openUntil = clock.instant().plus(rest);
            LOG.warn("{} doesn't answer. We ask again in {} s", name, rest.toSeconds());
        }
    }
```

1. **`synchronized` is only around the counting**, and never around the question. Otherwise all calls would wait for each other, and we'd be slower than before.
2. **One good answer sets the counter back to zero.** So it's five *in a row*. Four failures, one success, four failures: still closed.
3. **Only one call may try.** If 200 calls are waiting when the rest is over, 199 of them still hear "no".
4. **Old calls decide nothing.** A call may start before the breaker opens and end after it. If it had the last word, it would close the breaker, although nobody has tried.

## Step 2: what is a failure?
<!-- bite: 66d0bad4-00b5-5708-b338-d7413b213af4 -->

"There's no customer 7" is an exception in our code. But is the app ill? No! It's there, and it gave a clear answer. If such answers counted, five deleted customers would switch off the messages for everybody.

```java
    static boolean isIll(RuntimeException ex) {
        return !(ex instanceof StatusRuntimeException status) || switch (status.getStatus().getCode()) {
            case UNAVAILABLE, DEADLINE_EXCEEDED, INTERNAL, UNKNOWN, RESOURCE_EXHAUSTED -> true;
            default -> false;
        };
    }
```

And where does the breaker go, inside or outside of the retries?

```java
            ContactMessage found = breaker.ask(() -> calls.ask(app,   // the breaker is outside: three tries are one failure
                    stub -> stub.getContact(GetContactRequest.newBuilder().setId(id).build())));
```

Outside. Three quick tries are one question for us, and so they count as one failure. And when the breaker is open, we don't try three times to hear "no".

## Step 3: no fallback for an address
<!-- bite: 933f3bdf-658c-5e95-92b5-26d634803871 -->

The breaker is open, and Bayo's receipt is next. We don't know his address. Is there a fallback? An old address? He may have changed it, and then somebody else reads his receipt. No, there isn't one. We must wait.

But how do we wait? Until now, a failed message lost one of its tries. That isn't fair any more, because nobody even asked. So `Sender` has a new case:

```java
        Due message = next.get();
        try {
            send(message, now);
        } catch (DataAccessException ex) {
            throw ex;   // our own database is in trouble, so we can't write anything down
        } catch (Breaker.OpenException ex) {
            return false;   // nobody can get a message now. We leave them all as they are, and look again soon
        } catch (RuntimeException ex) {
            tryLater(message, now, ex);
        }
        return true;
```

`return false` means "nothing to do right now". All messages stay as they are, with all their tries. A second later we look again, and that costs nothing.

## Step 4: a fallback for a name
<!-- bite: 131c7491-f298-51b9-8642-89ee95713647 -->

Mama wants nicer texts: "Bayo, your Jollof rice is ready!" But `notifications` only knows the number of the dish. The app knows the name, and we can ask with `GetDish`.

First, the event needs the number. `order.ready` gets a new field, `dishId`. Old readers don't know it and ignore it, so it stays version 1. The file `menu.proto` moves into the folder `contracts/`, because both programs need it now.

And if the app doesn't answer? "Your food is ready" is also fine! So here we have two fallbacks, one after the other:

```java
    public String nameOf(long id) {
        Instant now = clock.instant();
        Known old = known.get(id);
        if (old != null && now.isBefore(old.until())) {
            return old.name();
        }
        try {
            String name = breaker.ask(() -> calls.ask(app, stub -> stub.getDish(GetDishRequest.newBuilder().setId(id).build()))).getName();
            known.put(id, new Known(name, now.plus(GOOD_FOR)));
            return name;
        } catch (StatusRuntimeException | Breaker.OpenException ex) {
            return old == null ? NO_NAME : old.name();   // an old name is better than none
        }
    }
```

1. **Do we know the name, and is it younger than ten minutes?** Then we don't ask. The best call is the one that you don't make.
2. **Otherwise we ask**, with breaker, retries and deadline.
3. **No answer? Then the old name**, even if it's from yesterday. A dish rarely changes its name.
4. **No old name, either? Then "your food".**

![One question for the name of a dish, from the outside to the inside. First our own memory, then the breaker, then up to three tries, and each try has half a second. If all of it fails, we write your food](../../../images/sb11-layers-of-a-call.svg)

`Dishes` has its own breaker. The menu may be ill while the customers are fine.

Who changes the text? Mama, with the route from [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|lesson 66]]. She writes `{{dish}}` into it, and we ask for the name only if it's there. We don't need a new version of the program for this.

## Step 5: the same for Paystack
<!-- bite: 9b544fe3-6348-5816-aa6f-9254cf7f6ba7 -->

The app calls somebody, too: Paystack. There, the deadline is ten seconds, because banks are slow. What if Paystack hangs at lunchtime, and 200 customers tap "Pay"? Then 200 calls wait for ten seconds.

So Paystack gets a breaker, and also a **bulkhead**, with 20 seats:

```java
    private <T> T ask(Supplier<T> question) {
        if (!seats.tryAcquire()) {   // 20 are waiting already. One more would only wait, too
            LOG.warn("too many calls to Paystack at once");
            throw new PaymentCompanyException();
        }
        try {
            return breaker.ask(question);
        } catch (RestClientException | Breaker.OpenException ex) {
            LOG.warn("Paystack call failed: {}", ex.getClass().getSimpleName());   // not their text, and never the key
            throw new PaymentCompanyException();
        } finally {
            seats.release();
        }
    }

    /** For the breaker. A 4xx is our mistake, or simply a no: they're there, and they understood us. */
    static boolean isIll(RuntimeException ex) {
        return ex instanceof RestClientException && !(ex instanceof HttpClientErrorException);
```

1. `tryAcquire()` takes a seat, or says "no" at once. It doesn't wait. A queue in front of a queue helps nobody.
2. The seat comes back in `finally`, also after an exception. If you forget this, then after 20 failures nobody can ever pay again!
3. For the breaker, a 4xx isn't a failure. Paystack is there, it only didn't like our question.

And the fallback? There is none. "We think that you've paid" isn't good enough. Bayo gets our error `payment-company-problem`, but after a few milliseconds and not after ten seconds. His order stays, and he can pay later. That's better than a wheel that turns and turns.

## Step 6: the tests
<!-- bite: 6d67d6fc-24bf-5c32-873c-594e603dbc7f -->

A breaker is all about time. But a test that sleeps for 15 seconds is a bad test. So the breaker gets a `Clock`, and the test turns it by hand:

```java
    @Test
    void fiveInARowAndThenARestOf15Seconds() {
        ill(4);
        assertEquals("yes", good());
        ill(4);
        assertEquals("yes", good());   // four, and four, but never five in a row
        ill(5);
        closedDoor();
        now = now.plusMillis(14_999);
        closedDoor();
        now = now.plusMillis(1);
        assertEquals("yes", good());
        ill(4);
        assertEquals("yes", good());   // it counts from zero again
    }

    @Test
    void oneFailedTryAndItRestsAgain() {
        ill(5);
        now = now.plusSeconds(15);
        ill(1);
        closedDoor();
        now = now.plusSeconds(15);
        assertEquals("yes", good());
        assertEquals("yes", good());
    }

    @Test
    void aNoIsAGoodAnswer() {
        ill(4);
        bad(new IllegalArgumentException("no such customer"));
        ill(4);
        assertEquals("yes", good());
        ill(5);
        now = now.plusSeconds(15);
        bad(new IllegalArgumentException("no such customer"));   // they're back
        assertEquals("yes", good());
    }
```

I broke 16 rules on purpose, and two of them slipped through at first. One was "nobody gives the seats back". In our test, the breaker was already open, so nobody needed a seat. Now a test makes 30 calls with 20 seats.

## Trying it
<!-- bite: e098c6b9-7eee-5951-9dad-9a51a4a91bf6 -->

Freeze the app again with `kill -STOP`, and put some orders on "ready". This time, the log of `notifications` says:

```text
the app doesn't answer. We ask again in 15 s
```

Then it's quiet. Wake the app up with `kill -CONT`, and you see `the app is back`.

I did the same trial as in part 1, with 40 receipts and an app that was frozen for 45 seconds:

| | Part 1, without a breaker | With the breaker |
|---|---|---|
| Useless calls | 40 | 7 |
| Messages that lost a try | 40 | 7 |
| First receipt after it was back | 16 seconds | 5 seconds |

Seven calls: five until it opened, and then one after 15 and one after 30 seconds. In both cases, all 40 receipts came in the end.

## Your project so far
<!-- bite: 16b62217-0946-50c3-a5d4-9f83573b61bb -->

```text
mama-put/
├── contracts/menu.proto                      ← both programs need it now
├── contracts/order.ready.v1.json             ← with dishId
├── src/main/java/…/
│   ├── shared/Breaker.java                   ← new
│   └── payments/PaystackClient.java          ← a breaker and 20 seats
└── notifications/src/main/java/…/messages/
    ├── Breaker.java                          ← new: the same class
    ├── Customers.java                        ← asks through the breaker
    ├── Dishes.java                           ← new: names, with two fallbacks
    └── Sender.java                           ← breaker open? Leave all messages as they are
```

The class `Breaker` is there twice. Isn't that bad? A shared library would tie the two programs together: a change for one is a change for both. For 80 lines, a copy is cheaper.

## Common pitfalls
<!-- bite: aaf9900b-9fd1-5c1e-8c72-ca3bb30cdc34 -->

1. **"Not found" counts as a failure.** Five deleted customers, and nobody gets a message.
2. **One breaker for everything.** Then Paystack's trouble stops the menu, too.
3. **A fallback that lies.** "Your payment worked" isn't a fallback. An empty list instead of an error isn't one, either: "you have no orders" makes Bayo very nervous.
4. **Nobody hears that it's open.** With good fallbacks, everything looks fine for days. Write it into the log, and look there.
5. **A fallback that nobody tests.** You find out that it's broken on the day when you need it.

## Check your understanding
<!-- bite: a5523a26-ce54-55a4-93e1-4775297ebf2f -->

Try each one before you open the answer.

1. <!-- q: mcq id="cd2c03e0" -->
   Four calls fail, one works, three fail. In which state is our breaker?

   - [x] Closed
   - [ ] Open
   - [ ] Half open
   - [ ] It depends on the time

   <details><summary>Answer</summary>

   The good answer set the counter to zero. Now it's at three.

   </details>

2. <!-- q: exact id="5119a2a1" answer="45" -->
   The breaker opens at 12:00:00, and the rest is 15 seconds. The app stays down for exactly 40 seconds, and we have a new question each second. At which second after 12:00:00 does the first good answer come? Write only the number.

   <details><summary>Answer</summary>

   The tries are at 15, 30 and 45. At 45, the app is back.

   </details>

3. <!-- q: mcq id="c53d3a11" -->
   The rest is over, and 50 calls come at the same moment. How many of them reach the app?

   - [ ] None
   - [x] 1
   - [ ] 5
   - [ ] 50

   <details><summary>Answer</summary>

   Only the first one may try. The others hear "no" until it's back with an answer.

   </details>

4. <!-- q: open id="4e6addde" -->
   For the name of the dish we have a fallback, and for the address we don't. Why?

   <details><summary>Answer</summary>

   A wrong or missing name only makes the text less nice. A wrong address sends Bayo's order to a stranger. Then it's better to wait.

   </details>

## Practice
<!-- bite: 24b6ebbd-93dc-5d23-9cab-f57a72c2fff9 -->

1. Set `BREAKER_REST=2s` and freeze the app for 10 seconds. How many times does `notifications` ask?
2. Look at `GET /menu` in the app. What would be a good fallback if the database is away? And for `POST /orders`?
3. Take the `finally` out of `PaystackClient` and give back the seat only after a good answer. Which test fails?

**Done when** a frozen app gets one question every 15 seconds and no more, all messages go out after it wakes up, and a dish without a name is called "your food".

## Before moving on
<!-- bite: 063245fc-7063-51ea-80f8-f1067724dee5 -->

Now we call carefully: a deadline, a few tries, a breaker, and a plan for bad days.

But we've only looked at one side. Anybody who reaches the port of the app can call `GetContact`, and get the address and phone number of each customer. The app doesn't even ask who's there!

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/071-calling-services-safely-3|Calling Other Services Safely 3]]. Who's calling, and may they do that?

## Related
<!-- bite: 890133c2-8711-5072-8d22-8eb935eda52e -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/069-calling-services-safely-1|Previous: Calling Other Services Safely 1]]
- [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]: Mama writes her own texts
- [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-2|The same lesson in Express]]

## About this lesson
<!-- bite: ec22eabe-c7d9-40b7-8e10-b05aad95b4fa -->

- **Run:** 2026-12-26, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey. 371 tests in the app and 94 in `notifications` pass, and the checks against the running programs too. Tried with real pauses: the same 45 seconds as in part 1, and a fake Paystack that is slow. Not tried: an app that is away for an hour. gRPC itself then waits longer and longer before it connects again, up to two minutes, so the first messages may come a bit later.
- **Level:** Advanced. Lesson 70, part 2 of 3 on calling other services safely, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a breaker with three states, what counts as a failure, fallbacks, and bulkheads.
