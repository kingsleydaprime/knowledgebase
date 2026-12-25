---
id: bc94df7d-014d-4f22-926d-d0ee612a4e09
---

# Message Brokers 2: Retries and Dead Letters

**A retry is a second try after something failed, and a dead letter is a message that we've stopped trying.**

## Before you start
<!-- bite: 4e3cc039-beb8-537b-8241-d21f2a6bb864 -->

You should have `RabbitBus` and `Queues` from [[backend/frameworks/spring-boot/07-more-than-one-service/067-message-brokers-1|Message Brokers 1]], and a RabbitMQ that runs.

After this lesson you will be able to:

1. Try again after a pause that gets longer, without bothering anybody else.
2. Put aside what never works, look at it, and send it in again.
3. Move from Redis to RabbitMQ while people order, and lose nothing.

## When an event fails
<!-- bite: 9cc57c37-9ba3-5344-89a9-415c63fc9c00 -->

An event comes, and we can't do our work. What now?

1. **Try again at once?** If our database is away, it's still away a millisecond later. We'd ask it thousands of times.
2. **Forget it?** Then Bayo gets no receipt.
3. **Try again later, and wait a bit longer each time.** That's a **retry** with a growing pause.

And some events never work, however long we wait, because somebody sent us nonsense. We put them aside for a person. Those are the **dead letters**.

In part 1, we made a queue for each of these: `notifications`, three waiting rooms, and `notifications-dead`. Now we use them.

## Think of it like this
<!-- bite: f7db2a69-8911-555a-bb03-54717befe868 -->

You call Mama, and her line is busy. You don't press the button again a hundred times. You try after ten seconds, then after a minute, and then every ten minutes. And after a whole day, you go to her house and look what's wrong.

**Where the picture stops working.** You remember that you wanted to call. A program that dies remembers nothing. So the note "call Mama" must lie in a safe place before you do anything else.

## Terms used in this lesson
<!-- bite: 953c78e5-19c5-5417-80fc-66c1a5d89edd -->

1. **Retry**: Another try, after a pause.
2. **Waiting room**: Our word for a queue that nobody reads. After the pause, RabbitMQ carries its messages back.
3. **Dead letter**: A message that never worked. We put it aside for a person.
4. **Ack**: "I'm done with this message." Until then, RabbitMQ keeps it. If we die, it gives it to somebody else.

## Step 1: a copy that is safe
<!-- bite: 664ebef1-b717-5059-afee-42eb8c773c24 -->

When an event fails, we put a copy into a waiting room. And that must be as safe as in the app. `events/Post.java`:

```java
package com.mamaput.notifications.events;

import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import org.springframework.amqp.AmqpException;
import org.springframework.amqp.core.Message;
import org.springframework.amqp.core.MessageBuilder;
import org.springframework.amqp.rabbit.connection.CorrelationData;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

/** Puts a copy of a message into one of our own queues. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
class Post {

    static final String TRIES = "tries";
    static final String WHY = "why";

    private final RabbitTemplate rabbit;

    Post(RabbitTemplate rabbit) {
        this.rabbit = rabbit;
    }

    /** Comes back only when the copy is safe in the queue. An exception means: keep the old one. */
    void put(String queue, byte[] event, int tries, String why) {
        Message copy = MessageBuilder.withBody(event).setContentType("application/json")
                .setHeader(TRIES, tries).setHeader(WHY, why).build();
        CorrelationData answer = new CorrelationData();
        rabbit.send("", queue, copy, answer);   // "" goes straight to this queue, and to nobody else
        try {
            boolean safe = answer.getFuture().get(5, TimeUnit.SECONDS).ack();
            if (!safe || answer.getReturned() != null) {   // returned: there's no such queue
                throw new AmqpException("no place in " + queue);
            }
        } catch (ExecutionException | TimeoutException ex) {
            throw new AmqpException("no answer from " + queue, ex);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new AmqpException("we have to stop", ex);
        }
    }
}
```

There are two ways to lose a message here, and we look for both. RabbitMQ may say no, or nothing at all. Or there's no such queue! Then RabbitMQ throws the message away and still says "yes, I have it". Only `mandatory` makes it send such a message back to us. These are all the lines for RabbitMQ now:

```properties
notifications.event-bus=${EVENT_BUS:redis}
spring.rabbitmq.addresses=${RABBIT_URL:amqp://guest:guest@localhost:5672}
spring.rabbitmq.connection-timeout=1s
spring.rabbitmq.publisher-confirm-type=correlated
spring.rabbitmq.publisher-returns=true
spring.rabbitmq.template.mandatory=true
spring.rabbitmq.listener.simple.prefetch=10
notifications.pauses=${PAUSES:10s,1m,10m}
notifications.most-queue-tries=${MOST_QUEUE_TRIES:147}
```

`prefetch=10` means: give each copy ten events at a time, at most. Without it, one copy may take 250 at once, and the others have nothing to do.

## Step 2: listen
<!-- bite: 2c884651-5da6-5052-819c-dbcee7bd1ab4 -->

`events/QueueListener.java`:

```java
package com.mamaput.notifications.events;

import com.mamaput.notifications.messages.OrderMessages;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.core.Message;
import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;

/** The same work as the Listener for Redis. RabbitMQ gives each message to one copy of this program. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
public class QueueListener {

    private static final Logger LOG = LoggerFactory.getLogger(QueueListener.class);

    private final EventReader reader;
    private final OrderMessages messages;
    private final Post post;
    private final List<Duration> pauses;
    private final int mostTries;

    public QueueListener(EventReader reader, OrderMessages messages, Post post,
                         @Value("${notifications.pauses}") List<Duration> pauses,
                         @Value("${notifications.most-queue-tries}") int mostTries) {
        this.reader = reader;
        this.messages = messages;
        this.post = post;
        this.pauses = pauses;
        this.mostTries = mostTries;
    }

    /** When this method ends well, Spring sends the ack. After an exception, the message comes back at once. */
    @RabbitListener(queues = Queues.MAIN)
    public void take(Message message) {
        byte[] event = message.getBody();
        int tries = 1 + (int) message.getMessageProperties().getHeaders().getOrDefault(Post.TRIES, 0);
        try {
            messages.hear(reader.read(new String(event, StandardCharsets.UTF_8)));
        } catch (JacksonException ex) {
            putAside(event, tries, "we can't read it: " + ex.getOriginalMessage());   // tomorrow we can't, either
        } catch (RuntimeException ex) {
            if (tries >= mostTries) {
                putAside(event, tries, "given up: " + ex);
            } else {
                Duration pause = pauses.get(Math.min(tries, pauses.size()) - 1);   // the last one again and again
                LOG.warn("try {} didn't work, the next one is in {} s: {}", tries, pause.toSeconds(), ex.toString());
                post.put(Queues.waitingRoom(pause), event, tries, ex.toString());
            }
        }
    }

    private void putAside(byte[] event, int tries, String why) {
        LOG.error("an event goes to {}: {}", Queues.DEAD, why);
        post.put(Queues.DEAD, event, tries, why);
    }
}
```

`OrderMessages` didn't change at all. It doesn't know which bus brought the event.

First the copy, then the ack. If our program dies in between, the event is there twice, and that's harmless. The other way round, it would be gone.

`Listener`, the one for Redis, gets `@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "redis")`. So only one of the two is there.

## Step 2: how long do we try?
<!-- bite: d6f58f68-34cd-5d26-a271-cc332266df55 -->

![The tries of one event while our database is away. Try 1 fails at once, try 2 after 10 seconds, try 3 after 1 minute and 10 seconds, and try 4 comes 10 minutes later and works.](../../../images/sb11-tries-in-a-queue.svg)

A short trouble is over after ten seconds. A long one doesn't get better if we ask every second. So the pauses grow, and the last one repeats. 147 tries are a bit more than a day.

What can fail here? Not much! Since the last lesson, we only write a row into our own table. The slow and difficult work is done by `Sender`, and it has its own tries. So only two things are left: our database is away, or somebody sent us nonsense. For nonsense, we don't wait. It goes straight to `notifications-dead`.

## Step 3: a typo must hurt
<!-- bite: 5340f182-ee8d-5abd-a62c-e5024da232ad -->

Somebody writes `EVENT_BUS=rabbit`. What happens?

In the app, there's no `Bus`, so the worker doesn't start. Good. But in `notifications`, neither of the two listeners would be there. The program starts, `/health` says "ok", and it hears nothing for the rest of its life! So `events/EventBus.java` looks at the name:

```java
package com.mamaput.notifications.events;

import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** A wrong name must stop us at the start. Otherwise we would run, look well, and hear nothing. */
@Component
class EventBus {

    EventBus(@Value("${notifications.event-bus}") String name) {
        if (!Set.of("redis", "rabbitmq").contains(name)) {
            throw new IllegalStateException("EVENT_BUS must be redis or rabbitmq, and not " + name);
        }
    }
}
```

## Step 4: the messages that died
<!-- bite: 58921d6a-4604-5461-9de5-f46c71c82366 -->

A dead message needs a person who can look at it. The heart of `events/DeadLetters.java`:

```java
    /** RabbitMQ can't show a message without giving it to us. So we take them, and then we give them all back. */
    public List<DeadLetter> look() {
        return rabbit.execute(channel -> {
            List<GetResponse> all = take(channel);
            giveBack(channel, all);
            return all.stream().map(one -> new DeadLetter(new String(one.getBody(), StandardCharsets.UTF_8),
                    whyOf(one.getProps()))).toList();
        });
    }

    /** Back to the main queue, as if they were new. Returns how many. */
    public int sendAgain() {
        return rabbit.execute(channel -> {
            List<GetResponse> all = take(channel);   // first take, then send, or a broken one would go round for ever
            try {
                for (GetResponse one : all) {
                    post.put(Queues.MAIN, one.getBody(), 0, "sent again");
                    channel.basicAck(one.getEnvelope().getDeliveryTag(), false);   // first the copy, and then the ack
                }
            } catch (RuntimeException ex) {
                giveBack(channel, all);
                throw ex;
            }
            return all.size();
        });
    }

    private static List<GetResponse> take(Channel channel) throws IOException {
        List<GetResponse> all = new ArrayList<>();
        GetResponse one;
        while (all.size() < MOST && (one = channel.basicGet(Queues.DEAD, false)) != null) {
            all.add(one);
        }
        return all;
    }

    /** All that we still have in hand. */
    private static void giveBack(Channel channel, List<GetResponse> all) throws IOException {
        if (!all.isEmpty()) {
            channel.basicNack(all.getLast().getEnvelope().getDeliveryTag(), true, true);
        }
    }
```

`office/DeadLettersController.java` gives it two addresses, `GET /dead-letters` and `POST /dead-letters/send-again`.

**Looking can kill.** RabbitMQ counts how often a message was given back, and after 20 times it throws it away. For `notifications`, we want something like that: if an event crashes our program ten times, RabbitMQ puts it aside by itself. But in the dead queue, there's no next place. Without `deliveryLimit(-1)`, the message was gone when we looked for the 21st time.

## Step 5: the evening of the move
<!-- bite: 1ff54b23-08ff-51b5-8306-f282570100d9 -->

The exchange keeps nothing. So if the app speaks first, and there's no queue yet, the event is gone. And the app doesn't notice, because RabbitMQ says "yes" even then. We tried it: we started the worker with an empty RabbitMQ and put an `order.paid` into the outbox. The outbox was soon empty, and Bayo never got his receipt.

So the order matters:

1. Start one more copy of `notifications` with `EVENT_BUS=rabbitmq`. It makes the queues. The old copy still listens to Redis.
2. Restart the worker with `EVENT_BUS=rabbitmq`.
3. Wait until the old copy has nothing left in Redis, and stop it.

For a short time, both copies work side by side. That's fine, because they share one database, and there `UNIQUE (customer_id, kind, about)` makes sure that nobody hears a thing twice. The way back is the same, with the names changed.

## Step 6: the tests
<!-- bite: b8af743b-c61c-5537-b9f2-765849717cba -->

The tests in `QueueListenerTest` use a real RabbitMQ. One of them breaks our database three times, with short pauses:

```java
    @Test
    void whatFailedWaitsLongerEachTimeAndNobodyElseHearsItAgain() throws InterruptedException {
        failures = 3;
        say("order.paid");
        soon(() -> heardAt.size() == 4);
        long first = heardAt.get(1) - heardAt.get(0);
        long second = heardAt.get(2) - heardAt.get(1);
        long third = heardAt.get(3) - heardAt.get(2);
        assertTrue(first >= 190 && first < 590, "first pause " + first);
        assertTrue(second >= 590, "second pause " + second);
        assertTrue(third >= 590, "the last pause again " + third);
        soon(() -> in(SOMEBODY_ELSE) == 1);
        assertEquals(0, in(Queues.DEAD));
    }
```

`somebody-else` is another queue that also wants `order.*`. It got the event once, though we tried four times.

## Trying it
<!-- bite: 7f32698c-98ac-5fb4-b7b6-dac033669f35 -->

Start RabbitMQ, both programs and a worker, with `EVENT_BUS=rabbitmq` for `notifications` and the worker. Then pay for an order.

We did more than that, with real programs:

1. **The move.** We put 103 `order.paid` events into the outbox while we moved from Redis to RabbitMQ. All 103 receipts came, and none came twice.
2. **Two copies.** They shared 2,000 events almost equally. After 4 seconds, all of them were in our table.
3. **A crash.** With 3,000 events on their way, we killed one copy with `kill -9`. The other one had the rest 4 seconds later. Nothing was lost. One receipt came twice, because the copy died after it sent the email and before it could write that down. No broker can help with that. It's the reason why each message to a company has our own number on it.
4. **RabbitMQ itself.** We killed it, too, with three events in the queue. They were still there when it came back, and a fourth one waited in the outbox.

And when we shut our own database, `notifications` said this:

```text
try 1 didn't work, the next one is in 10 s: …CannotGetJdbcConnectionException: Failed to obtain JDBC Connection
```

## Your project so far
<!-- bite: f975b9b0-251c-5948-80d5-619aa9f294ee -->

```text
mama-put/notifications/src/main/java/com/mamaput/notifications/
├── events/
│   ├── Queues                    ← from part 1
│   ├── Post                      ← NEW: a copy that is safe
│   ├── QueueListener             ← NEW: what we do with an event
│   ├── DeadLetters               ← NEW: look, and send again
│   ├── EventBus                  ← NEW: a typo stops us at the start
│   └── Listener                  ← only with EVENT_BUS=redis
└── office/DeadLettersController  ← NEW
```

## Common pitfalls
<!-- bite: 313f2e2d-3236-569a-a593-e3eeda202c4d -->

1. **Trying again through the exchange.** Then all other queues get the event again, too.
2. **First the ack, then the copy.** If the program dies in between, the event is gone.
3. **The sender starts before the queue is there.** The events disappear without an error.
4. **A dead queue that nobody looks at.** It's full of customers who are waiting for something.

## Check your understanding
<!-- bite: 988f8c08-f87b-5f80-b628-9e4978c6d2fc -->

Try each one before you open the answer.

1. <!-- q: mcq id="76db8f23" -->
   An event fails at 12:00:00, and so do all its tries. When is try 3?

   - [ ] 12:00:10
   - [ ] 12:01:00
   - [x] 12:01:10
   - [ ] 12:11:10

   <details><summary>Answer</summary>

   10 seconds until try 2, and then one minute more.

   </details>

2. <!-- q: open id="6eb77260" -->
   `notifications` puts a copy into the waiting room, and dies before the ack. How many times is the event there now, and what does the customer notice?

   <details><summary>Answer</summary>

   Twice: the copy, and the old one, which comes back because nobody acked it. The customer notices nothing. The second one finds its row in `messages` already.

   </details>

3. <!-- q: mcq id="cfdbca70" -->
   The program dies each time it hears a certain event. Our own code can't count these tries, because it's dead. Who puts the event aside?

   - [ ] Nobody, it comes back for ever
   - [ ] `Sender`
   - [x] RabbitMQ
   - [ ] The app

   <details><summary>Answer</summary>

   `deliveryLimit(10)` on our main queue. After ten times, RabbitMQ carries it to `notifications-dead` by itself.

   </details>

4. <!-- q: exact id="27f1b86a" answer="7" -->
   The pauses are 10 seconds, 1 minute and 10 minutes, and the last one repeats. An event fails for exactly 32 minutes, from its first try on. Which try works? Write only the number.

   <details><summary>Answer</summary>

   Try 1 is at 0:00, try 2 at 0:10, try 3 at 1:10, try 4 at 11:10, try 5 at 21:10, try 6 at 31:10, and try 7 at 41:10. Number 6 is still too early.

   </details>

## Practice
<!-- bite: b31fda37-c6fe-5de9-8f49-81c1c89e8354 -->

1. Make a second queue on the website, `kitchen-board`, that wants only `order.paid`. Pay for an order, and let it fail in `notifications`. How many messages are in your queue?
2. Mama wants to know when something lies in `notifications-dead`. Who should look, how often, and how do you tell her only once?
3. Change a pause from 10 to 20 seconds. Which queue is new, and what must you do with the old one?

**Done when** an order that you pay brings one receipt with either bus, a broken event shows up at `GET /dead-letters` with a reason, and a stopped RabbitMQ loses nothing.

## Before moving on
<!-- bite: 3540e486-1e98-58a7-a956-b52f6104dbf9 -->

RabbitMQ took work from us: the stuck messages, the rules who gets what, and a place for the dead ones. And it gave us work: one more program to run, to watch and to keep safe.

And there's one thing that it can't do well. We tried this: we shut our database for a moment, just when Bayo's food was ready. So `order.ready` went into the waiting room. Bayo took his food, and `order.collected` came through at once. Some seconds later, `order.ready` came back, and Bayo read: "Your food is ready. Come while it is hot!" He had eaten it already. And because we believed that it was only ready now, we never asked him how it was.

Whoever waits loses their place in the line.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/068-message-brokers-3|Message Brokers 3]]. Kafka, which keeps things in order, and what Mama Put should really use.

## Related
<!-- bite: 5acb8ad3-1328-56c1-95a4-458c6bd9e85b -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/067-message-brokers-1|Previous: Message Brokers 1]]
- [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]]
- [[backend/frameworks/spring-boot/07-more-than-one-service/065-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]: the same work with Redis

## About this lesson
<!-- bite: ff3ffcc2-b5fa-40ad-afba-396b8cc5660e -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6, Valkey and RabbitMQ 4.2.9. All tests and the checks against the running programs pass. We broke 26 rules on purpose, and each one was noticed. We killed RabbitMQ and one of our copies in the middle of their work, and moved from Redis to RabbitMQ while events came in. Not tried: the website of RabbitMQ, the service that `systemctl` starts (our checks start their own RabbitMQ), several RabbitMQ servers together, and a whole day of tries.
- **Level:** Advanced. Lesson 67a, part 2 of 3 on message brokers, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers waiting rooms for retries, copies that are safe, dead letters, and moving from Redis to RabbitMQ and back.
