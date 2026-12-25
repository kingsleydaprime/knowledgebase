---
id: 3afb9af3-b6d4-53d4-b4ba-a24bc6546545
---

# Message Brokers 1: RabbitMQ and Safe Sending

**A message broker is a program that takes messages from one program, keeps them safe, and gives them to the programs that want them.**

## Before you start
<!-- bite: 9f61eaae-041a-527a-a26b-027098defca0 -->

You should have the outbox from [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|Splitting Out a Microservice 2]], and the program `notifications` from [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|part 4]].

This lesson uses RabbitMQ in a real project. If you've never seen it, read [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] first.

After this lesson you will be able to:

1. Change what carries our events with one setting.
2. Send events to RabbitMQ, and know that they arrived there.
3. Make queues that lose nothing, not even in a power cut.

## What a message broker is
<!-- bite: 9f920e96-e730-5841-80c2-f86ea029da9b -->

Our events go through a stream in Redis. It works, but look at what we wrote ourselves in `Listener`: we make the group, we look for stuck messages, we count the tries, and we put broken ones aside.

A **message broker** is a program that does nothing else but this. RabbitMQ is a well-known one. It has been doing it since 2007.

Do we need it? Maybe not! We decide that in part 3. First we build it, so that we can decide with open eyes. In this part, we send. In part 2, we listen. And one setting takes us back to Redis.

## Think of it like this
<!-- bite: 0cf202a5-d59e-5750-a61f-77b4e80c16fc -->

Think of a motor park in Ibadan.

You come with a parcel for Lagos. You don't look for a driver. You give it to the man at the gate, and he knows which buses go there. If two buses want such parcels, each one gets a copy.

A bus breaks down? Its parcels wait in a room next to that bus, first a short time, then longer. They don't go back to the man at the gate, or the other bus would get them twice. And a parcel that nobody can deliver goes to the office, where a person looks at it.

**Where the picture stops working.** The man at the gate keeps nothing. If no bus wants your parcel, he throws it away, and he doesn't tell you!

## Terms used in this lesson
<!-- bite: faee61e2-ed11-5a54-972d-3dc82dd066c6 -->

1. **Exchange**: The man at the gate. Programs send messages to him, and he keeps none.
2. **Queue**: Here, messages wait until somebody takes them.
3. **Binding**: The rule "this queue wants these messages".
4. **Routing key**: The word on a message that the rules look at. For us, it's the type of the event, like `order.paid`.
5. **Publisher confirm**: RabbitMQ's answer "I have it, and it's safe".

## Step 1: install it
<!-- bite: 261d78e2-2b1d-596a-9b7a-b5e704bf47a4 -->

On Fedora:

```bash
sudo dnf install rabbitmq-server
sudo systemctl start rabbitmq-server
sudo rabbitmq-plugins enable rabbitmq_management
```

For other systems, see the page "Installing RabbitMQ" at rabbitmq.com. The last line gives you a website at `http://localhost:15672`, where you can watch your queues. The user is `guest`, and so is the password. It works only from your own computer.

Our tests get a corner of their own, a **virtual host**, so they never touch your real queues:

```bash
sudo rabbitmqctl add_vhost test
sudo rabbitmqctl set_permissions -p test guest ".*" ".*" ".*"
```

And both `pom.xml` files get this:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-rabbitmq</artifactId>
</dependency>
```

**Careful:** older tutorials say `spring-boot-starter-amqp`. In Spring Boot 4.2, that name belongs to something else, and you get no `RabbitTemplate` from it.

## Step 2: our queues
<!-- bite: 0f306a9c-c6d0-5733-b05f-0bceb025c32e -->

![Our queues in RabbitMQ. The app gives each event to the exchange mama-put. It puts a copy into each queue that wants it. What fails goes to a waiting room, and after its pause it comes back to our queue, and to no other. What can not be read is put aside.](../../../images/sb11-rabbit-queues.svg)

The app knows only the exchange. The queues belong to `notifications`, because only it knows what it wants. If a third program comes one day, it brings its own queue, and nobody has to change the app.

RabbitMQ has no button "again in ten seconds". So we use a trick: a queue that nobody reads. Its messages may stay for ten seconds. Then they're too old, and RabbitMQ carries them to the next queue. And we say that the next queue is our own. That's a **waiting room**.

## Step 3: one door for all buses
<!-- bite: e3b9f6b6-d5ce-5ee7-afbe-ac269e069123 -->

First, the app. `Relay` shouldn't know who carries the events. `events/Bus.java`:

```java
package com.mamaput.mamaput.events;

import java.util.List;

/** What carries our events to other programs. EVENT_BUS says which one we use. */
public interface Bus {

    /** Comes back only when all of them are safe over there. An exception means: maybe some are, maybe none. */
    void carry(List<String> events);
}
```

What `Relay` did with Redis moves to `RedisBus`, as it was. In `Relay`, one line is left of it:

```java
            bus.carry(events.stream().map(Waiting::event).toList());
```

It also catches each `RuntimeException` now, and not only those of Spring's data classes. Each bus has its own exceptions, and with all of them, the events just wait in the outbox.

One setting in `application.properties` says which bus we take:

```properties
mama.put.event-bus=${EVENT_BUS:redis}
```

## Step 3: the bus with RabbitMQ
<!-- bite: d386f1e6-5a4e-5f2a-8b2a-f3ee372573fa -->

`events/RabbitBus.java`:

```java
package com.mamaput.mamaput.events;

import java.nio.charset.StandardCharsets;
import java.util.List;
import org.springframework.amqp.core.MessageBuilder;
import org.springframework.amqp.core.TopicExchange;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import tools.jackson.databind.json.JsonMapper;

/** Gives events to RabbitMQ. We don't know who gets them there. */
@Configuration
@Profile("worker")
@ConditionalOnProperty(name = "mama.put.event-bus", havingValue = "rabbitmq")
public class RabbitBus {

    public static final String EXCHANGE = "mama-put";

    /** Spring makes it when we connect. If it's there already, nothing happens. */
    @Bean
    TopicExchange mamaPut() {
        return new TopicExchange(EXCHANGE);
    }

    @Bean
    Bus bus(RabbitTemplate rabbit, JsonMapper json) {
        return events -> rabbit.invoke(channel -> {   // all on one channel, so they stay in order
            for (String event : events) {
                String type = json.readTree(event).get("type").asString();   // like order.paid
                channel.send(EXCHANGE, type, MessageBuilder.withBody(event.getBytes(StandardCharsets.UTF_8))
                        .setContentType("application/json").build());
            }
            channel.waitForConfirmsOrDie(5_000);   // until now, they may still be here, in our own memory
            return null;
        });
    }
}
```

The most important line is `waitForConfirmsOrDie`. When `send` returns, the message may still be in the memory of our own program! If the connection breaks now, it's gone. So we wait until RabbitMQ says "I have them all". Only then does `Relay` write down that they're out.

We ask once for 100 events, not after each one. If something goes wrong in between, all 100 go out again. Some come twice, but none is lost, and `notifications` doesn't mind the same event twice.

It needs these settings:

```properties
spring.rabbitmq.addresses=${RABBIT_URL:amqp://guest:guest@localhost:5672}
spring.rabbitmq.connection-timeout=1s
spring.rabbitmq.publisher-confirm-type=simple
```

## Step 4: make the queues
<!-- bite: 893da427-25c4-5841-b977-6e155eba4fd5 -->

Now `notifications`. `events/Queues.java`:

```java
package com.mamaput.notifications.events;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import org.springframework.amqp.core.BindingBuilder;
import org.springframework.amqp.core.Declarable;
import org.springframework.amqp.core.Declarables;
import org.springframework.amqp.core.Queue;
import org.springframework.amqp.core.QueueBuilder;
import org.springframework.amqp.core.TopicExchange;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Our queues in RabbitMQ. Spring makes them when we connect. If they're there already, nothing happens. */
@Configuration
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
public class Queues {

    static final String EXCHANGE = "mama-put";
    static final String MAIN = "notifications";
    static final String DEAD = "notifications-dead";

    @Bean
    Declarables layout(@Value("${notifications.pauses}") List<Duration> pauses) {
        TopicExchange exchange = new TopicExchange(EXCHANGE);
        // If a message kills our program ten times, RabbitMQ itself puts it aside.
        Queue main = goesOnTo(DEAD, QueueBuilder.durable(MAIN).quorum().deliveryLimit(10));
        // For a person. They may look as often as they like, so there's no limit.
        Queue dead = QueueBuilder.durable(DEAD).quorum().deliveryLimit(-1).build();

        List<Declarable> all = new ArrayList<>(List.of(exchange, main, dead,
                BindingBuilder.bind(main).to(exchange).with("order.*")));
        for (Duration pause : pauses) {
            all.add(goesOnTo(MAIN, QueueBuilder.durable(waitingRoom(pause)).quorum().ttl((int) pause.toMillis())));
        }
        return new Declarables(all);
    }

    /** Nobody reads it. After the pause, RabbitMQ carries the message back. Like notifications-wait-10s. */
    static String waitingRoom(Duration pause) {
        return MAIN + "-wait-" + pause.toString().substring(2).toLowerCase();
    }

    /** What has to leave this queue goes to the next one, and it's only gone here when it's safe there. */
    private static Queue goesOnTo(String next, QueueBuilder queue) {
        return queue.deadLetterExchange("").deadLetterRoutingKey(next)
                .withArgument("x-dead-letter-strategy", "at-least-once")
                .overflow(QueueBuilder.Overflow.rejectPublish)   // at-least-once needs this
                .build();
    }
}
```

The names and pauses come from `application.properties`:

```properties
notifications.event-bus=${EVENT_BUS:redis}
spring.rabbitmq.addresses=${RABBIT_URL:amqp://guest:guest@localhost:5672}
spring.rabbitmq.connection-timeout=1s
notifications.pauses=${PAUSES:10s,1m,10m}
```

Spring makes all of this when it connects. The words `quorum` and `at-least-once` are about safety:

1. A **quorum queue** writes each message to the disk before RabbitMQ says "I have it". So a power cut can't take it.
2. When RabbitMQ carries a message from one queue to the next, it normally doesn't check that it got there. We tried it: we deleted our main queue while an event was in the waiting room, and the event was lost. With `at-least-once`, it was still there when the queue came back.

A queue can't change its settings later. That's why the pause is part of the name: a new pause makes a new waiting room.

## Step 4: nobody listens yet
<!-- bite: 432d4553-7718-5616-9cd4-bc42f263d4bf -->

Start `notifications` with `EVENT_BUS=rabbitmq` now, and you won't find a single queue! Spring makes them when it connects, and it connects only when somebody wants something. `Listener` still talks to Redis, and nobody else is there.

So leave `EVENT_BUS` at `redis` for now. If the worker sends to RabbitMQ today, the exchange has no queue to put the events into, and they're gone. In part 2, we write the one who listens.

## Step 5: test the sending
<!-- bite: 6d400983-4010-5474-9aae-3424d55c6682 -->

The sending works already, and the tests show it. `RabbitBusTest` in the app uses a real RabbitMQ. In this test, its queue has room for one message, and we send three:

```java
    @Test
    void aNoFromRabbitMqMeansTheyWait() {
        queue(Map.of("x-max-length", 1, "x-overflow", "reject-publish"));   // room for one
        for (int i = 1; i <= 3; i++) {
            say(new OrderReady(i, 7L));
        }
        assertThrows(AmqpException.class, () -> relay(rabbit).passOnSome());
        assertEquals(3, waiting());
        queue(Map.of());
        relay(rabbit).passOn();
        assertEquals(List.of(1L, 2L, 3L), arrived());
    }
```

RabbitMQ says no, `waitForConfirmsOrDie` throws an exception, and all three events wait in the outbox. Then there's room again, and they arrive in the right order.

Without that one line, the test fails: `Relay` thinks that all three are safe, and two of them are gone.

## Your project so far
<!-- bite: bdc0b41c-5cea-51c4-b39e-cc28c51cf72c -->

```text
mama-put/
├── pom.xml                                       ← spring-boot-starter-rabbitmq
├── src/main/java/com/mamaput/mamaput/events/
│   ├── Bus, RedisBus, RabbitBus                  ← NEW: who carries the events
│   └── Relay                                     ← doesn't know Redis any more
└── notifications/
    ├── pom.xml                                   ← spring-boot-starter-rabbitmq
    └── src/main/java/com/mamaput/notifications/
        └── events/Queues                         ← NEW: our queues
```

## Common pitfalls
<!-- bite: 11b84bce-8fa9-5f8e-9353-d319f8a85c8d -->

1. **"Sent" taken for "safe".** Without a confirm, the message may still be in your own memory.
2. **The sender knows the queues.** Then each new program means a change in the app. The app should know only the exchange.
3. **The starter from an old tutorial.** `spring-boot-starter-amqp` isn't the one for RabbitMQ any more.
4. **A new setting for an old queue.** RabbitMQ refuses it. Give the queue a new name.

## Check your understanding
<!-- bite: 711cd36f-4026-5160-bf60-944ba441922b -->

Try each one before you open the answer.

1. <!-- q: mcq id="8135ccc8" -->
   The exchange gets `order.paid`, but no queue wants it. What happens?

   - [ ] It waits in the exchange
   - [ ] The app gets an error
   - [ ] It goes to the dead queue
   - [x] It's gone, and nobody says so

   <details><summary>Answer</summary>

   An exchange keeps nothing. If you want to know about it, you must ask for it with `mandatory`.

   </details>

2. <!-- q: open id="5ec49737" -->
   Why do we wait for the confirm before we write into the outbox that the events are out?

   <details><summary>Answer</summary>

   If the connection breaks before RabbitMQ has them, they still wait in the outbox, and go out again. If we wrote it down first, they'd be lost.

   </details>

3. <!-- q: mcq id="defe9fcb" -->
   A third program wants to hear `order.ready`. What do we change in the app?

   - [x] Nothing
   - [ ] We add its name to `Bus`
   - [ ] We send the event twice
   - [ ] We make its queue in `RabbitBus`

   <details><summary>Answer</summary>

   It makes its own queue and its own rule. The app speaks to the exchange, and doesn't know who listens.

   </details>

4. <!-- q: mcq id="a648f65a" -->
   RabbitMQ carries a message from the waiting room to our main queue, but somebody has just deleted that queue. What happens with `at-least-once`?

   - [ ] It's gone
   - [x] It stays in the waiting room
   - [ ] It goes back to the app
   - [ ] RabbitMQ makes the queue again

   <details><summary>Answer</summary>

   It leaves the waiting room only when it's safe in the next queue. Without that setting, it would be gone.

   </details>

## Practice
<!-- bite: 209daa74-e266-5325-85bb-917cd51f31e1 -->

1. In `RabbitBus`, take away `waitForConfirmsOrDie`. Which test fails, and why?
2. Write `EVENT_BUS=rabbit` for the worker. What does it say, and why is that good?
3. The events of one order must stay in order. Which line in `RabbitBus` takes care of that?

**Done when** the app's tests pass with your RabbitMQ, and everything still works with `EVENT_BUS=redis`.

## Before moving on
<!-- bite: cfc1ed81-154f-5999-be05-bb91162e559a -->

The app can give its events to RabbitMQ now, and it knows when they're safe there. The queues are planned, too, with their waiting rooms.

But nobody takes anything out of them. And that's the harder half: what do we do with an event when our own database is away?

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/067a-message-brokers-2|Message Brokers 2]]. We listen, we try again, and we put aside what never works.

## Related
<!-- bite: 0848471b-794a-5158-af82-3cdeb8fa40d7 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|Previous: Splitting Out a Microservice 4]]
- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] and [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]]: the same without a framework
- [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]: the outbox

## About this lesson
<!-- bite: 76b80237-fb2e-58f4-94c7-00ba0672abfa -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6, Valkey and RabbitMQ 4.2.9. All tests pass. We also built the project as it is after this part, and started it: it's well, and there are no queues. For the sending and the queues, we broke 11 rules on purpose, and each one was noticed. Not tried: the website of RabbitMQ, and the service that `systemctl` starts (our checks start their own RabbitMQ).
- **Level:** Advanced. Lesson 67, part 1 of 3 on message brokers, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers one interface for the bus, exchanges and queues, publisher confirms, and quorum queues.
