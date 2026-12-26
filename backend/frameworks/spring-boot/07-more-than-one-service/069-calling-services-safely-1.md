---
id: 8bf8532e-c94b-47ac-ab46-ead7e890bb16
---

# Calling Other Services Safely 1: Deadlines and Retries

**A deadline is the moment when we stop waiting for an answer. A retry is asking the same thing again.**

## Before you start
<!-- bite: 3d8066dc-de5c-5009-9857-baa3df52defb -->

You should have the program `notifications`, which asks the app for `GetContact` over gRPC, from [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|Splitting Out a Microservice 4]].

After this lesson you will be able to:

1. Say why a slow program is worse than one that is down.
2. Give each call a deadline, and know that it travels on to the next program.
3. Say which failed calls you may repeat, how often, and after which pause.

## What a safe call is
<!-- bite: 1fe6dfec-015f-5db1-b3a3-82b7ba4bab9a -->

For each message, `notifications` asks the app: "what's the address of customer 7?" Normally, the answer is there after a few milliseconds.

One Friday at lunch, the app's database is slow, and the answer takes four seconds. Nothing is broken! But now each call waits. New ones come, and they wait, too. Somebody loses patience and asks again, so the app has even more work, and gets even slower. In the end, Bayo can't order any more, only because of some text messages.

One small problem, and everything falls down behind it, like dominoes. This is called a **cascading failure**. In this lesson, we stop the first domino.

## Think of it like this
<!-- bite: ee8eed74-100c-527b-a1a3-9865632ff4bb -->

Mama sends a boy to the market for tomatoes. She says: "Be back in 30 minutes, whatever happens!" That's a deadline.

There was nobody at the stall? He may walk around once, and look again. That's a retry.

There's a long queue in front of the stall? Then it doesn't help if Mama sends three more boys. They only make the queue longer!

**Where the picture stops working.** The boy sees the queue. Our program sees nothing. It only knows how long it has waited, and which error came back.

## Terms used in this lesson
<!-- bite: 8b70618f-adb9-5ac7-90c4-e582357b71f6 -->

1. **Deadline**: The moment when we stop waiting. A **timeout** is the same as a length of time: "half a second".
2. **Retry**: Asking the same thing again after a failure.
3. **Backoff**: Each pause before a retry is longer than the one before.
4. **Jitter**: A bit of chance in the pause, so that not everybody comes back at the same moment.
5. **Retry storm**: Many programs ask again at once, and so the ill program can't get well.

## Step 1: why slow is worse than down
<!-- bite: 6ba3d414-8722-5621-8110-74254e818336 -->

A program that's down says so at once: "connection refused". That costs you nothing.

A slow one holds you. Each open call needs memory, and often a thread or a database connection. How many are open at the same time? You can work it out: **calls per second × seconds per call**.

![A hundred calls each second. If the answer takes 5 ms, half a call is open at any moment. If it takes 4 seconds, 400 calls are open, and each one holds a place](../../../images/sb11-waiting-calls.svg)

The number of customers is the same. But we need 800 times as much of everything.

## Step 2: how long do we wait?
<!-- bite: 54d526fa-24b5-5ac9-a6bc-1a4e0f5eca23 -->

Until now, our deadline was two seconds. I had chosen it without much thought. A better way: look at how long it takes normally, and then add some room. A few milliseconds are normal here, so half a second is a lot of room.

```properties
notifications.app-deadline=${APP_DEADLINE:500ms}
```

From now on, all calls to the app go through one class. So nobody can forget the deadline:

```java
/** Each call to the app goes through here, so none of them can wait for ever. Only for calls that change nothing. */
@Component
public class AppCalls {

    private final Duration deadline;
    private final RetryTemplate retry = new RetryTemplate(RetryPolicy.builder()
            .maxRetries(2).delay(Duration.ofMillis(50)).multiplier(2).jitter(Duration.ofMillis(25))
            .predicate(AppCalls::maySoonBeOver).build());

    public AppCalls(@Value("${notifications.app-deadline}") Duration deadline) {
        this.deadline = deadline;
    }

    /** Like ask(stub, app -> app.getContact(request)). Each try gets a new deadline. */
    public <S extends AbstractStub<S>, A> A ask(S stub, Function<S, A> question) {
        return retry.invoke(() -> question.apply(stub.withDeadlineAfter(deadline)));
    }

    /** Not DEADLINE_EXCEEDED: it's slow, and more calls would make it slower. */
    private static boolean maySoonBeOver(Throwable ex) {
        return ex instanceof StatusRuntimeException status && status.getStatus().getCode() == Status.Code.UNAVAILABLE;
    }
```

In `Customers`, only the call itself changes:

```java
            ContactMessage found = calls.ask(app,
                    stub -> stub.getContact(GetContactRequest.newBuilder().setId(id).build()));
```

1. **`withDeadlineAfter` is inside.** Each try gets its own half second. If you write it once outside, the clock starts when you make the stub, and the second try gets nothing.
2. **`S extends AbstractStub<S>`** looks difficult. It only means "any gRPC stub, and give me the same kind back". So this class works for `CustomerLookup` and for `MenuLookup`.

## Step 3: say hello first
<!-- bite: 5100cc1e-19c6-57d9-b802-eb6a525f17ff -->

With only the short deadline, something went wrong when I tried it with the real programs. After each start, the first receipt took **61 seconds**!

Why? The first call has more to do. It makes the connection, and in both programs, Java still has to load a lot of classes. That took more than half a second. So the message went back, and waited for a minute.

Should we make the deadline longer? No, only for this one call. We do it at the start, when nobody is waiting:

```java
    /** The first call makes the connection and warms up both programs. That takes longer than our deadline, so we do it before there's work. */
    @PostConstruct
    void sayHello() {
        try {
            app.withDeadlineAfter(Duration.ofSeconds(5)).getContact(GetContactRequest.newBuilder().setId(0).build());
        } catch (StatusRuntimeException ex) {
            LOG.info("hello to the app: {}", ex.getStatus().getCode());   // NOT_FOUND is fine. If it's away, we start all the same
        }
    }
```

`@PostConstruct` runs once, when Spring has made the object. There's no customer 0, so the answer is `NOT_FOUND`, and that's fine. And if the app is away, `notifications` starts all the same.

## Step 4: the time travels on
<!-- bite: f7b5fe46-c97f-5953-b03a-5343c9ea4e81 -->

Say that the app has to ask a third program before it can answer. We gave the app 200 ms. It has already used 150. How long should it wait for the third program?

Not longer than 50 ms! After that, nobody is listening any more. But how does the app know?

gRPC does it for you. The time that's left goes along with each call. If the app makes a call of its own while it answers, that call can't live longer than ours. Our test shows it. The app wants to give the third program five seconds, and it gets less than 200 ms:

```java
        CustomerLookupBlockingStub app = serverThat(new CustomerLookupImplBase() {
            @Override
            public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
                if (request.getId() < 0) {
                    answer.onError(Status.NOT_FOUND.asException());
                    return;
                }
                answer.onNext(third.withDeadlineAfter(Duration.ofSeconds(5)).getContact(request));
                answer.onCompleted();
            }
        });
        assertEquals("Bayo", ask(app).getName());
        assertTrue(left.getFirst() <= 200, "left: " + left);
```

With plain HTTP, nobody does this for you. There, you'd send the time in a header yourself.

## Step 5: which calls may we repeat?
<!-- bite: c32b430d-435b-55d7-af66-9d3635e13cb4 -->

Two questions. First: **can it be better in a moment?**

| Answer | What it means | Ask again? |
|---|---|---|
| `UNAVAILABLE` | nobody is there right now | yes |
| `DEADLINE_EXCEEDED` | too slow | not at once |
| `NOT_FOUND`, `INVALID_ARGUMENT` | a clear answer | no, it stays the same |
| `PERMISSION_DENIED`, `UNAUTHENTICATED` | we may not | no |
| `INTERNAL` | a bug over there | no |

`DEADLINE_EXCEEDED` is the interesting one. Many people repeat it at once. But the app is slow because it has too much work. If we ask three times, it has three times as much.

Second: **what if it worked, and only the answer was lost?** `GetContact` only reads, so it may run a hundred times. But what about Paystack?

1. `verify` asks how a payment is. You may repeat it.
2. `refund` gives money back. Paystack may have done it already! That's why our `PaystackClient` never repeats by itself. We look first what happened, like in the lessons about payments.

So: if a call changes something, don't repeat it blindly. [[backend/10-messaging-and-async/index|You need a key]] that shows the other side that it's the same call again.

## Step 6: how often, and when?
<!-- bite: 34871b53-070f-5922-817f-1843d8245283 -->

Look at our policy again: `maxRetries(2)`, so three tries in all. Then `delay(50 ms)`, `multiplier(2)` and `jitter(25 ms)`.

1. The first pause is 50 ms, and the second one is 100 ms. A restart behind a load balancer is often over by then.
2. **Jitter** makes it 25 to 75 ms the first time. Think of 100 programs that lose the app at the same moment. Without jitter, all 100 come back at exactly the same moment, too.
3. Three tries, and then we stop. But we don't lose the message! `Sender` puts it back and tries again a minute later, for a whole day. So there are two layers: a quick one for a hiccup, and a slow one for a real problem.

Be careful with layers. If each one tries three times, they multiply:

![Three programs in a row, and each one tries three times. One request at the top becomes 27 calls at the bottom](../../../images/sb11-tries-multiply.svg)

So only one layer should try quickly. For us, it's the one directly at the call.

You need no library for this. `RetryTemplate` and `RetryPolicy` are part of Spring itself since version 7. There's also `@Retryable`, which you write above a method. We use the template, because then you see in the code that the deadline is inside of the retry.

## Step 7: the tests
<!-- bite: 1c8a97a2-f00f-5390-bf0f-be0c18673f2f -->

The tests start a small gRPC server that fails as often as we want. No Spring, so it's quick:

```java
    @Test
    void aShortTroubleIsOverAtTheThirdTry() throws IOException {
        assertEquals("Bayo", ask(serverThatFails(2, Status.UNAVAILABLE)).getName());
        assertEquals(3, askedAt.size());
        long first = askedAt.get(1) - askedAt.get(0);
        long second = askedAt.get(2) - askedAt.get(1);
        assertTrue(first >= 24 && first < 200, "50 ms, and up to 25 more or less: " + first);
        assertTrue(second >= 49 && second < 300, "100 ms, and a bit more or less: " + second);
    }

    @Test
    void threeTriesAndNoMore() throws IOException {
        CustomerLookupBlockingStub stub = serverThatFails(100, Status.UNAVAILABLE);
        assertEquals(Status.Code.UNAVAILABLE, assertThrows(StatusRuntimeException.class, () -> ask(stub)).getStatus().getCode());
        assertEquals(3, askedAt.size());
    }

    @ParameterizedTest
    @EnumSource(value = Status.Code.class, names = {"NOT_FOUND", "INVALID_ARGUMENT", "PERMISSION_DENIED", "UNAUTHENTICATED",
        "INTERNAL", "DEADLINE_EXCEEDED"})
    void whatWillNotGetBetterIsAskedOnce(Status.Code code) throws IOException {
        CustomerLookupBlockingStub stub = serverThatFails(100, code.toStatus());
        assertEquals(code, assertThrows(StatusRuntimeException.class, () -> ask(stub)).getStatus().getCode());
        assertEquals(1, askedAt.size());
    }

    @Test
    void weHangUpAtTheDeadlineAndDoNotAskAgain() throws IOException {
        CustomerLookupBlockingStub stub = serverThat(new CustomerLookupImplBase() {
            @Override
            public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
                if (request.getId() < 0) {
                    answer.onError(Status.NOT_FOUND.asException());
                }
                askedAt.add(0L);   // and it never says a word
            }
        });
        askedAt.clear();
        long start = System.nanoTime();
        assertEquals(Status.Code.DEADLINE_EXCEEDED, assertThrows(StatusRuntimeException.class, () -> ask(stub)).getStatus().getCode());
        long took = (System.nanoTime() - start) / 1_000_000;
        assertTrue(took >= 190 && took < 450, "took " + took);
        assertEquals(1, askedAt.size());
    }
```

We don't only count the tries. We also look at the pauses, and at how long it took. Otherwise nobody would notice if the deadline were 30 seconds.

I broke 6 rules on purpose, like "ask three times when it's too slow" or "no deadline". The tests noticed all of them.

## Trying it
<!-- bite: 45ee5939-d5cd-5eaa-9e65-348b7e7b6db3 -->

Start both programs, and pay for an order. Then freeze the app. It's still there, and it still takes calls, but it never answers:

```bash
kill -STOP <process id of the app>
```

You find the id with `pgrep -f mama-put`. In the log of `notifications`, you see `DEADLINE_EXCEEDED`. Now wake it up:

```bash
kill -CONT <process id of the app>
```

And the third trial: stop the app completely. This time you see `UNAVAILABLE`.

I put 40 receipts into the queue, and then I did both:

| | The app is frozen | The app is killed |
|---|---|---|
| What we hear | `DEADLINE_EXCEEDED` | `UNAVAILABLE` |
| Time for each message | 0.5 seconds | about 0.2 seconds, with three tries |
| Failed messages in 45 seconds | 40 | 40 |
| Lost messages | none | none |

After the app was back, all 40 went out within a minute. That's `Sender` with its pause of a minute.

## Your project so far
<!-- bite: 816efc88-49cc-5c86-8191-f34028017aab -->

```text
mama-put/notifications/src/main/
├── java/…/messages/AppCalls.java     ← new: half a second, and three tries at most
├── java/…/messages/Customers.java    ← asks through AppCalls, and says hello at the start
└── resources/application.properties   ← notifications.app-deadline
```

## Common pitfalls
<!-- bite: 12f52350-758d-5d18-83e8-bbcb15b412ca -->

1. **No deadline.** gRPC has none by itself. The call waits for ever.
2. **A deadline of 30 seconds, "to be safe".** It keeps you safe from nothing. Your customer went away after five.
3. **Repeating everything.** "Customer not found" is the same after three tries, only later.
4. **Repeating a refund.** The money may be gone twice.
5. **The first call has the same deadline as all others.** After each start, somebody waits for nothing.
6. **A retry in each layer.** Three times three times three is 27.

## Check your understanding
<!-- bite: 22f2b490-e2b6-57c0-93ad-a063eda0555c -->

Try each one before you open the answer.

1. <!-- q: exact id="5f851011" answer="600" -->
   The app gets 200 calls each second, and each one takes 3 seconds. How many calls are open at the same time? Write only the number.

   <details><summary>Answer</summary>

   200 × 3 = 600.

   </details>

2. <!-- q: mcq id="3be5bcf2" -->
   The app is slow today. `GetContact` runs into our deadline of half a second. What does `AppCalls` do?

   - [ ] It tries twice more
   - [x] It gives up, and Sender tries again a minute later
   - [ ] It waits without a deadline
   - [ ] It deletes the message

   <details><summary>Answer</summary>

   `DEADLINE_EXCEEDED` isn't repeated at once. `Sender` writes the try down and comes back in a minute.

   </details>

3. <!-- q: open id="a513fb02" -->
   `refund` at Paystack ends with a timeout. Why may we not simply repeat it? What do we do?

   <details><summary>Answer</summary>

   We don't know whether they did it. Maybe only the answer was lost, and a second call would give the money back twice. So we first ask which refunds there are for this payment, and only then we decide.

   </details>

4. <!-- q: mcq id="20cbb422" -->
   A hundred copies of a program lose the server at the same moment. All of them wait exactly 50 ms before they try again. What's missing?

   - [ ] A deadline
   - [ ] More tries
   - [x] Jitter
   - [ ] A second server

   <details><summary>Answer</summary>

   Without a bit of chance, all hundred come back at the same moment, and again after the next pause.

   </details>

## Practice
<!-- bite: ab7bc0c9-21e6-55ab-b78f-fe1f1262cadf -->

1. Set `APP_DEADLINE=1ms` and pay for an order. What do you see in the log, and what does Bayo notice?
2. Write down all places where Mama Put calls another program: Paystack, webhooks, Redis, and so on. What is the deadline of each one, and may you repeat the call?
3. Give `DEADLINE_EXCEEDED` a retry, too. Which test fails, and why is it right?

**Done when** a frozen app holds nobody longer than half a second, a short trouble is over after a retry, and "not found" is asked only once.

## Before moving on
<!-- bite: 7f26367f-3f21-5b59-a8b0-02c48cfe443d -->

No call waits for ever now, and a hiccup doesn't hurt.

But look at the log of the frozen app once more. Each message waits half a second, and then the next one waits half a second, and so on. After ten failures, we should know that there's nobody at home. Why do we still ring the bell?

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/070-calling-services-safely-2|Calling Other Services Safely 2]]. A switch that opens after five failures, and what we do in the meantime.

## Related
<!-- bite: 26e70a16-e5ad-546d-ae63-84d7c7b46ed3 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/068-message-brokers-3|Previous: Message Brokers 3]]
- [[backend/frameworks/spring-boot/07-more-than-one-service/065-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]: where `Sender` learned to try for a day
- [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|The same lesson in Express]]

## About this lesson
<!-- bite: 9a03a944-a3e2-4fca-bbd0-8cb6882a50f2 -->

- **Run:** 2026-12-26, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey. 362 tests in the app and 80 in `notifications` pass, and the checks against the running programs too. Tried with real pauses: an app that was frozen for 45 seconds, and one that was killed for 45 seconds.
- **Level:** Advanced. Lesson 69, part 1 of 3 on calling other services safely, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers deadlines, how they travel on, which calls may be repeated, backoff and jitter.
