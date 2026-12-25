---
id: 239da091-7ac8-4640-8a9e-ebaf1253eb3f
---

# Splitting Out a Microservice 3: Consumers and the Notifications Service

**A consumer group is a team of readers that shares one stream, so each message goes to one of them.**

## Before you start
<!-- bite: 0d06e043-1e65-5b1c-805f-e2e77ae4d426 -->

You should have the outbox and the relay from [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|Splitting Out a Microservice 2]], and you should know deadlines from [[backend/frameworks/spring-boot/06-other-ways-to-talk/057-grpc-2|gRPC 2]].

After this lesson you will be able to:

1. Read a stream with several copies of a program, and lose nothing when one of them dies.
2. Send one email for each event, even if the event comes twice.
3. Move work from one program to another, so that nobody gets two emails and nobody gets none.

## What a consumer group is
<!-- bite: 3475b615-ccf3-5f46-804f-d2a02fa2a8be -->

The app says `order.paid` into the stream. Now notifications must listen.

One copy of it is easy. But we want two, so that one can go down. Then who takes which message? If both take everything, Bayo gets two receipts. And if one copy dies with a message in its hand, he gets none.

Redis can sort this out for us. We give the readers a name for their team: `notifications`. That's a **consumer group**. Redis gives each message to one member of the group. It remembers how far the group has read. And it remembers who hasn't finished yet.

## Think of it like this
<!-- bite: 1cf4fa9d-cc10-56d1-bbc2-8a8d0ad8de00 -->

Mama's notes lie in a box. Two boys carry them to the customers.

Each boy takes the next note, so no note goes out twice. On a board, Mama writes: "Note 41: Tunde has it." When Tunde comes back and says "done", she wipes it off.

Tunde doesn't come back? After a while, the other boy looks at the board, and takes note 41 over.

**Where the picture stops working.** Maybe Tunde had already told Bayo, and fell asleep on the way back. Then the second boy tells him again. A boy can't know that. A program can, if it writes down what it sent.

## Terms used in this lesson
<!-- bite: ef060fca-0a0c-55d7-8fec-fbc11ad74db0 -->

1. **Consumer group**: A team of readers that shares one stream.
2. **Ack**: "I'm done with this message." It's short for *acknowledge*.
3. **Pending**: A message that somebody took and hasn't acked yet.
4. **Claim**: To take over a pending message from somebody else.
5. **Dead letter**: A message that never worked. We put it aside for a person.

## Step 1: the life of a message
<!-- bite: 774a45f3-ae68-5402-8a7d-6bb8e3277704 -->

![One stream, and two copies of notifications in one group. Each message goes to one of them. Redis remembers how far the group has read.](../../../images/sb11-one-group.svg)

And this is what can happen to one message:

![The life of a message. A copy takes it, and now it's in hand. If the work is done, the copy says so. If the copy crashes or fails, the message stays in hand, and after a minute somebody takes it again. What nobody can read, or what failed for a day, is put aside for a person.](../../../images/sb11-life-of-a-message.svg)

The most important rule: **ack only after the work.** If you ack first and then die, the message is gone, and nobody sends the receipt.

So a message can come twice, but it can't get lost. That's "at least once" again, as with our relay.

## Step 2: the app tells an address
<!-- bite: 6c85f085-8ce3-5b7d-8317-a863b5c8f993 -->

There's no address in the event. Notifications has to ask the app for it. We take gRPC, and a very small question. Both programs need the same form, so it lies in `contracts/`.

`contracts/customers.proto`:

```proto
syntax = "proto3";

package mamaput.customers.v1;

option java_package = "com.mamaput.contracts.customers.v1";
option java_multiple_files = true;

// The customers, for Mama's own programs.
service CustomerLookup {
  // How to write to one customer, as it is now. NOT_FOUND if there's no such customer.
  rpc GetContact(GetContactRequest) returns (ContactMessage);
}

message GetContactRequest {
  int64 id = 1;
}

// Not more than a message needs. No password, no role, no orders.
message ContactMessage {
  string name = 1;
  string email = 2;
}
```

In the app, Maven must look into that folder, too. In `pom.xml`, the plugin gets a `<configuration>`:

```xml
<plugin>
    <groupId>io.github.ascopes</groupId>
    <artifactId>protobuf-maven-plugin</artifactId>
    <configuration>
        <sourceDirectories>
            <sourceDirectory>src/main/protobuf</sourceDirectory>
            <sourceDirectory>contracts</sourceDirectory>
        </sourceDirectories>
    </configuration>
</plugin>
```

`grpc/CustomersGrpc.java`:

```java
package com.mamaput.mamaput.grpc;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import com.mamaput.mamaput.admin.UserNotFoundException;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import io.grpc.stub.StreamObserver;
import org.springframework.stereotype.Service;

/** Tells notifications how to write to a customer. These are private, so nobody else may reach this port. */
@Service
public class CustomersGrpc extends CustomerLookupGrpc.CustomerLookupImplBase {

    private final UsersRepository users;

    public CustomersGrpc(UsersRepository users) {
        this.users = users;
    }

    @Override
    public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
        User user = users.findById(request.getId())
                .orElseThrow(() -> new UserNotFoundException(request.getId()));
        answer.onNext(ContactMessage.newBuilder().setName(user.name()).setEmail(user.email()).build());
        answer.onCompleted();
    }
}
```

**This is private data.** Whoever reaches port 50051 can now ask for the email address of every customer! Today only programs on the same computer can reach it. It must stay like that until [[backend/frameworks/spring-boot/07-more-than-one-service/071-calling-services-safely-3|Calling Other Services Safely 3]], where programs get a login, too.

## Step 3: notifications asks the app
<!-- bite: 5a8ad5e9-ea86-5b15-ae3a-76847772746f -->

![The way of a receipt. First, the app says that order 42 is paid. Second, notifications hears it. Third, it asks the app for the address of customer 7. Fourth, the app answers. Fifth, notifications sends the email.](../../../images/sb11-way-of-a-receipt.svg)

`notifications/pom.xml` gets two new starters: `spring-boot-starter-data-redis` for the stream, and this one for the calls:

```xml
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-grpc-client</artifactId>
        </dependency>
```

And inside `<plugins>`, the same plugin as in the app. This time, there's only one `<sourceDirectory>`: `../contracts`.

At the end of its `application.properties`:

```properties
spring.data.redis.url=${LIMITS_REDIS_URL:redis://localhost:6381}
spring.data.redis.connect-timeout=1s
spring.data.redis.timeout=1s
spring.grpc.client.channel.app.target=${APP_GRPC:static://127.0.0.1:50051}
notifications.copy=${HOSTNAME:one}
notifications.listen-pause=${LISTEN_PAUSE:500ms}
notifications.stuck-after=${STUCK_AFTER:1m}
notifications.most-tries=${MOST_TRIES:1440}
notifications.review-pause=${REVIEW_PAUSE:1m}
```

It's the Redis on 6381, where the relay puts the events.

`messages/Contact.java` is one line: `public record Contact(String name, String email) { }`. And `messages/Customers.java`:

```java
package com.mamaput.notifications.messages;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc.CustomerLookupBlockingStub;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import java.util.Optional;
import java.util.concurrent.TimeUnit;
import org.springframework.grpc.client.GrpcChannelFactory;
import org.springframework.stereotype.Component;

/** Asks the app about its customers. */
@Component
public class Customers {

    private final CustomerLookupBlockingStub app;

    public Customers(GrpcChannelFactory channels) {
        this.app = CustomerLookupGrpc.newBlockingStub(channels.createChannel("app"));
    }

    /** Empty if there's no such customer any more. If the app doesn't answer, that's an exception. */
    public Optional<Contact> find(long id) {
        try {
            ContactMessage found = app.withDeadlineAfter(2, TimeUnit.SECONDS)
                    .getContact(GetContactRequest.newBuilder().setId(id).build());
            return Optional.of(new Contact(found.getName(), found.getEmail()));
        } catch (StatusRuntimeException ex) {
            if (ex.getStatus().getCode() == Status.Code.NOT_FOUND) {
                return Optional.empty();
            }
            throw ex;
        }
    }
}
```

1. **`createChannel("app")`** finds the address in the line `spring.grpc.client.channel.app.target`.
2. **Two seconds** is our deadline. If the app hangs, we don't hang with it.
3. **"There's no such customer" and "the app doesn't answer" aren't the same.** In the first case, there's nobody to write to, so we're done. In the second, we must try again. If you mix them up, one restart of the app costs a lot of receipts.

## Step 4: send it once
<!-- bite: ddc9b076-9617-51ae-ab4d-4ac652008eea -->

`Mailer` and `ConsoleMailer` are the same as in the app. Copy them into the package `messages`.

`messages/Sender.java`:

```java
package com.mamaput.notifications.messages;

import java.util.UUID;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/** Sends a message once for each event, even if the event comes twice. */
@Component
public class Sender {

    private final JdbcTemplate jdbc;
    private final Mailer mailer;

    public Sender(JdbcTemplate jdbc, Mailer mailer) {
        this.jdbc = jdbc;
        this.mailer = mailer;
    }

    /** If the mail doesn't go out, the row disappears, too, and the next try may send it. */
    @Transactional
    public void sendOnce(UUID eventId, String kind, long customerId, String to, String subject, String text) {
        int rows = jdbc.update("""
                INSERT INTO sent_messages (event_id, kind, customer_id) VALUES (?, ?, ?)
                ON CONFLICT DO NOTHING""", eventId, kind, customerId);
        if (rows == 1) {
            mailer.send(to, subject, text);
        }
    }
}
```

Look at the order. First the row, then the email, and all in one transaction.

1. **The event comes again.** The row is there, `ON CONFLICT DO NOTHING` gives 0 rows, and nothing is sent.
2. **Two copies do it at the same moment.** The second `INSERT` waits until the first transaction ends. Then it finds the row.
3. **The email fails.** The transaction is rolled back, the row disappears, and the next try is free.
4. **We die after the email, but before the commit.** Then the row is gone, and Bayo gets a second receipt. That's the small gap which always stays. Two receipts are better than none.

## Step 5: what do we do with an event?
<!-- bite: c47b92a7-388d-5b1e-bd17-5a3960c57959 -->

`messages/OrderMessages.java`:

```java
package com.mamaput.notifications.messages;

import com.mamaput.notifications.events.Event;
import com.mamaput.notifications.events.EventReader;
import com.mamaput.notifications.events.OrderNews;
import com.mamaput.notifications.events.OrderPaid;
import java.time.Duration;
import org.springframework.stereotype.Component;

/** What we do when we hear something about an order. */
@Component
public class OrderMessages {

    private final EventReader reader;
    private final Customers customers;
    private final Sender sender;
    private final Reviews reviews;

    public OrderMessages(EventReader reader, Customers customers, Sender sender, Reviews reviews) {
        this.reader = reader;
        this.customers = customers;
        this.sender = sender;
        this.reviews = reviews;
    }

    /** An exception means: not done, give it to me again later. An event that we don't know is simply done. */
    public void hear(Event event) {
        if (event.is("order.paid", 1)) {
            sendReceipt(event, reader.dataOf(event, OrderPaid.class));
        } else if (event.is("order.ready", 1)) {
            reviews.dontAsk(reader.dataOf(event, OrderNews.class).orderId());
        } else if (event.is("order.collected", 1)) {
            OrderNews order = reader.dataOf(event, OrderNews.class);
            if (order.customerId() != null) {
                reviews.askLater(order.orderId(), event.id(), order.customerId(), Duration.ofHours(1));
            }
        }
    }

    private void sendReceipt(Event event, OrderPaid order) {
        if (order.customerId() == null) {
            return;   // an old order, from before there were accounts
        }
        customers.find(order.customerId()).ifPresent(contact -> sender.sendOnce(event.id(), "receipt",
                order.customerId(), contact.email(), "Your receipt for order " + order.orderId(),
                "Thank you, " + contact.name() + "! We got ₦" + "%,d".formatted(order.totalNaira()) + "."));
    }
}
```

1. **It just comes back**: we're done, and the message gets its ack.
2. **It throws**: we're not done. The message stays pending.
3. **An event that we don't know** is done, too. Tomorrow the app may say `order.cancelled`, and we mustn't fall over. And if a version 2 of `order.paid` comes, version 1 comes beside it, as we decided in part 1.

## Step 5: a question an hour later
<!-- bite: 2a76564a-cff1-5496-99f9-d729e2e8ea94 -->

"How was your food?" must wait for an hour. We can't keep a message in our hand for that long. So we write it down.

`notifications/src/main/resources/db/migration/V002__reviews.sql`:

```sql
-- Whom we ask "How was your food?", and when. One question for each order.
CREATE TABLE reviews (
  order_id    bigint PRIMARY KEY,
  event_id    uuid NOT NULL,
  customer_id bigint NOT NULL,
  ask_at      timestamptz NOT NULL,
  asked_at    timestamptz
);
CREATE INDEX reviews_due ON reviews (ask_at) WHERE asked_at IS NULL;
```

`messages/Reviews.java`:

```java
package com.mamaput.notifications.messages;

import java.time.Duration;
import java.util.List;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** "How was your food?", an hour after the customer took it. */
@Component
public class Reviews {

    record Due(long orderId, UUID eventId, long customerId) { }

    private static final Logger LOG = LoggerFactory.getLogger(Reviews.class);

    private final JdbcTemplate jdbc;
    private final Customers customers;
    private final Sender sender;

    public Reviews(JdbcTemplate jdbc, Customers customers, Sender sender) {
        this.jdbc = jdbc;
        this.customers = customers;
        this.sender = sender;
    }

    public void askLater(long orderId, UUID eventId, long customerId, Duration wait) {
        jdbc.update("""
                INSERT INTO reviews (order_id, event_id, customer_id, ask_at)
                VALUES (?, ?, ?, now() + ? * interval '1 second') ON CONFLICT DO NOTHING""",
                orderId, eventId, customerId, wait.toSeconds());
    }

    /** The cook tapped the wrong order, and changed it back. */
    public void dontAsk(long orderId) {
        jdbc.update("DELETE FROM reviews WHERE order_id = ? AND asked_at IS NULL", orderId);
    }

    @Scheduled(fixedDelayString = "${notifications.review-pause}")
    public void askNow() {
        List<Due> due = jdbc.query("""
                SELECT order_id, event_id, customer_id FROM reviews
                WHERE asked_at IS NULL AND ask_at <= now() ORDER BY ask_at LIMIT 100""",
                (rs, rowNum) -> new Due(rs.getLong("order_id"), rs.getObject("event_id", UUID.class),
                        rs.getLong("customer_id")));
        for (Due one : due) {
            try {
                ask(one);
                jdbc.update("UPDATE reviews SET asked_at = now() WHERE order_id = ?", one.orderId());
            } catch (RuntimeException ex) {
                LOG.warn("order {}: we ask again in five minutes, {}", one.orderId(), ex.toString());
                jdbc.update("UPDATE reviews SET ask_at = now() + interval '5 minutes' WHERE order_id = ?", one.orderId());
            }
        }
    }

    private void ask(Due one) {
        customers.find(one.customerId()).ifPresent(contact -> sender.sendOnce(one.eventId(), "review",
                one.customerId(), contact.email(), "How was your food?",
                "Hello " + contact.name() + ", tell Mama how order " + one.orderId() + " was."));
    }
}
```

In the app, this job looked at the order again after the hour. Maybe the cook had tapped the wrong one, and changed it back. Notifications can't look at orders. But it hears `order.ready` a second time, and then `dontAsk` takes the question away.

Two copies may find the same row. That's fine, because `sendOnce` lets only one of them through.

## Step 6: read new messages
<!-- bite: 22e2145d-0ba6-5380-96cc-0984d2cb806c -->

Now the part that listens. `events/Listener.java` begins like this:

```java
package com.mamaput.notifications.events;

import com.mamaput.notifications.messages.OrderMessages;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataAccessException;
import org.springframework.data.domain.Range;
import org.springframework.data.redis.connection.stream.Consumer;
import org.springframework.data.redis.connection.stream.MapRecord;
import org.springframework.data.redis.connection.stream.PendingMessage;
import org.springframework.data.redis.connection.stream.ReadOffset;
import org.springframework.data.redis.connection.stream.StreamOffset;
import org.springframework.data.redis.connection.stream.StreamReadOptions;
import org.springframework.data.redis.core.StreamOperations;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;

/** Reads the stream together with all other copies of this program. Each message goes to one of us. */
@Component
public class Listener {

    static final String STREAM = "orders";
    static final String GROUP = "notifications";
    static final String DEAD = "orders-dead";

    private static final Logger LOG = LoggerFactory.getLogger(Listener.class);
    private static final int AT_ONCE = 10;

    private final StreamOperations<String, String, String> stream;
    private final EventReader reader;
    private final OrderMessages messages;
    private final Consumer me;
    private final Duration stuckAfter;
    private final int mostTries;
    private ReadOffset start = ReadOffset.latest();   // the first time, only what comes from now on
    private boolean groupIsThere;

    public Listener(StringRedisTemplate redis, EventReader reader, OrderMessages messages,
                    @Value("${notifications.copy}") String copy,
                    @Value("${notifications.stuck-after}") Duration stuckAfter,
                    @Value("${notifications.most-tries}") int mostTries) {
        this.stream = redis.opsForStream();
        this.reader = reader;
        this.messages = messages;
        this.me = Consumer.from(GROUP, copy);
        this.stuckAfter = stuckAfter;
        this.mostTries = mostTries;
    }

    @Scheduled(fixedDelayString = "${notifications.listen-pause}")
    public void listen() {
        try {
            while (takeStuck() + takeNew() > 0) { }   // there may be more, so no pause now
        } catch (DataAccessException ex) {
            groupIsThere = false;   // maybe Redis came back empty
            LOG.warn("we can't hear anything: {}. We try again soon.", ex.getClass().getSimpleName());
        }
    }
```

`listen` runs twice a second. First it takes what's stuck, and then what's new. Here is `takeNew`:

```java
    int takeNew() {
        makeGroup();
        List<MapRecord<String, String, String>> fresh = stream.read(me, StreamReadOptions.empty().count(AT_ONCE),
                StreamOffset.create(STREAM, ReadOffset.lastConsumed()));
        fresh.forEach(this::handle);
        return fresh.size();
    }
```

`lastConsumed()` means: give me what nobody in my group has got yet. In Redis, that's the sign `>`.

And at the end of the class, the group itself:

```java
    private void makeGroup() {
        if (groupIsThere) {
            return;
        }
        try {
            stream.createGroup(STREAM, start, GROUP);
        } catch (DataAccessException ex) {
            if (!String.valueOf(ex.getMostSpecificCause().getMessage()).startsWith("BUSYGROUP")) {
                throw ex;
            }
        }
        groupIsThere = true;   // we made it, or it was there already
        start = ReadOffset.from("0");   // if it ever disappears, we want everything that's in the stream
    }
}
```

1. **`latest()`**: the first time ever, we only want what comes from now on. Why? In the stream there are old payments, and our app has already sent their receipts!
2. **`BUSYGROUP`** means that the group is there already. So a restart changes nothing, and the group goes on where it stopped.
3. **Redis comes back empty?** Then the group is gone, too. We make it again, and this time from the beginning, because everything in the new stream is new for us.

Last, `NotificationsApplication` needs `@EnableScheduling`, or `listen` never runs.

## Step 6: do the work, then ack
<!-- bite: 48412d93-6ac0-5421-b3d8-dcf3b978f16b -->

Still in `Listener`:

```java
    private void handle(MapRecord<String, String, String> message) {
        try {
            messages.hear(reader.read(message.getValue().get("event")));
            stream.acknowledge(GROUP, message);   // only now
        } catch (JacksonException ex) {
            putAside(message, "we can't read it: " + ex.getOriginalMessage());   // tomorrow we can't, either
        } catch (RuntimeException ex) {
            LOG.warn("{} isn't done, we try again in {} s: {}", message.getId(), stuckAfter.toSeconds(), ex.toString());
        }
    }

    /** For a person to look at. First the copy, and then the ack, so it can't get lost in between. */
    private void putAside(MapRecord<String, String, String> message, String why) {
        LOG.error("{} goes to {}: {}", message.getId(), DEAD, why);
        stream.add(DEAD, Map.of("event", String.valueOf(message.getValue().get("event")), "why", why));
        stream.acknowledge(GROUP, message);
    }
```

Two kinds of trouble, and they need two answers:

1. **We can't read it.** Tomorrow we can't, either. So it goes into a second stream, `orders-dead`, at once.
2. **Something else went wrong**: the app is away, or the mail, or our database. That's not the message's fault. So we do nothing! No ack, and it stays pending.

`putAside` writes the copy first, and acks after that. If we die in between, the message is there twice, and not zero times.

## Step 6: take what's stuck
<!-- bite: 07092655-5e40-5aa3-8b4f-702903a7eb1b -->

And who comes back to the pending ones?

```java
    /** Messages that somebody took and never finished: it crashed, or it failed. */
    int takeStuck() {
        makeGroup();
        int taken = 0;
        for (PendingMessage old : stream.pending(STREAM, GROUP, Range.unbounded(), AT_ONCE, stuckAfter)) {
            // Empty if another copy was faster: for Redis, the message isn't old any more.
            for (var message : stream.claim(STREAM, GROUP, me.getName(), stuckAfter, old.getId())) {
                taken++;
                if (old.getTotalDeliveryCount() >= mostTries) {
                    putAside(message, "given up after " + old.getTotalDeliveryCount() + " tries");
                } else {
                    handle(message);
                }
            }
        }
        return taken;
    }
```

1. **`pending`** asks Redis: what has been in somebody's hand for more than a minute? Redis also counts how often each one was taken.
2. **`claim`** takes it over. If two copies try, only one gets it, because after the first claim the minute starts again.
3. **Its own messages come back like this, too.** So "I failed" and "my friend died" are the same case, and we need no extra code.
4. **1,440 tries** are one try a minute for a day. Then it goes to `orders-dead`.

Why so many? With five tries, a break of six minutes in the app would put all receipts aside, and a person would have to bring each one back. A message that waits doesn't cost much, and the others go past it.

## Step 7: take the emails out of the app
<!-- bite: f6ebb70a-cc00-57f6-809f-15d592d7e559 -->

Now both programs send receipts. Bayo would get two! So we delete, in the app:

1. `payments/ReceiptJob.java` and `orders/ReviewJob.java`.
2. In `JobKind`: `SEND_RECEIPT` and `ASK_FOR_REVIEW`.
3. In `PaymentsService.settle` and in `OrdersService.changeStatus`: the line with `jobs.add(…)`. Then neither of them needs `JobsStore` any more, so it leaves the constructors, too.
4. `markReceiptSent` in `PaymentsRepository` and its two classes, and `receiptSent` in `Payment`.

The tests of the queue used `SEND_RECEIPT` as their example. They take `SEND_WEBHOOK` or `SEND_REFUND` now, with other numbers: `SEND_WEBHOOK` runs ten at once and has fifteen tries.

**The app keeps its `Mailer`.** The daily summary and the report about the payments go to Mama, not to customers.

**The column `receipt_sent_at` stays in the table.** While you deploy, old copies of the app still run, and they read it. Delete it in the next release, when no old copy is left.

## Step 7: the evening of the move
<!-- bite: 45156f32-bfd8-5814-9b78-51006d02488f -->

In your own project, you just restart everything. With real customers, the order matters. Each payment needs exactly one receipt: from the old program or from the new one.

1. Wait until the kitchen is closed, and nobody pays.
2. Look at `GET /admin/queues`. No `send-receipt` and no `ask-for-review` may be `waiting`. The new worker doesn't know these jobs, so they'd lie there for ever.
3. Start notifications. It makes its group, "from now on".
4. Stop the old app and the old worker, and start the new ones.

What if you start the new app first? Then somebody pays, and the event is in the stream before the group exists. "From now on" begins after it. No receipt.

## Step 8: the tests
<!-- bite: e86c649c-7119-5e38-9e11-e979798349c4 -->

The tests delete rows. So they need their own database, as in [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|Testing 2]]. Add this line to `notifications/setup.sql`, and run it once by hand:

```sql
CREATE DATABASE mama_put_notifications_test OWNER notifications;
```

`notifications/src/test/resources/config/application.properties`:

```properties
spring.datasource.url=${TEST_NOTIFICATIONS_DATABASE_URL:jdbc:postgresql://localhost:5432/mama_put_notifications_test}
spring.data.redis.url=redis://localhost:1
spring.grpc.client.channel.app.target=static://127.0.0.1:1
notifications.listen-pause=1h
notifications.review-pause=1h
```

Port 1 is a port where nobody listens. So no test can read your real stream by mistake.

`events/ListenerTest.java` needs the Redis on 6381. Two listeners play two copies, and "a minute" is 200 milliseconds long:

```java
    private Listener copy(String name) {
        return new Listener(redis, new EventReader(new JsonMapper()), messages, name, STUCK, 3);
    }
```

`3` is the number of tries. The most important test plays a broken app:

```java
    @Test
    void whatFailedIsTriedAgainLater() throws InterruptedException {
        one.takeNew();
        say(1);
        doThrow(new IllegalStateException("the app is away")).when(messages).hear(any());
        one.listen();
        assertEquals(1, inHand());
        assertEquals(0, two.takeStuck());   // not yet
        doNothing().when(messages).hear(any());
        Thread.sleep(STUCK.toMillis() + 50);
        assertEquals(1, two.takeStuck());   // another copy may do it
        verifyHeard(2);
        assertEquals(0, inHand());
        assertEquals(List.of(), dead());
    }
```

And this one plays the first day:

```java
    @Test
    void theFirstTimeWeDontWantOldNews() {
        say(3);
        one.listen();
        verifyHeard(0);
        say(1);
        one.listen();
        verifyHeard(1);
    }
```

Five more are in the project: two copies share 15 messages; what comes while we're away waits for us; what never works is put aside after three tries; what we can't read is put aside at once; and Redis comes back empty.

`messages/OrderMessagesTest.java` has the real database. Mockito plays the app and the mail. The hardest case is two copies at the same moment:

```java
    /** The first copy is in the middle of sending when the second one starts. */
    @Test
    void twoCopiesAtTheSameMomentAreOneReceipt() throws Exception {
        CountDownLatch sending = new CountDownLatch(1);
        CountDownLatch goOn = new CountDownLatch(1);
        doAnswer(call -> {
            sending.countDown();
            assertTrue(goOn.await(10, TimeUnit.SECONDS));
            return null;
        }).when(mailer).send(any(), any(), any());
        Event paid = paid();
        try (ExecutorService pool = Executors.newFixedThreadPool(2)) {
            Future<?> first = pool.submit(() -> messages.hear(paid));
            assertTrue(sending.await(10, TimeUnit.SECONDS));
            Future<?> second = pool.submit(() -> messages.hear(paid));
            Thread.sleep(300);   // so that the second one gets to the row and waits there
            goOn.countDown();
            first.get(10, TimeUnit.SECONDS);
            second.get(10, TimeUnit.SECONDS);
        }
        verifyMails(1);
    }
```

The first copy stands still in the middle of its email. The second one starts, and has to wait at the row. Then only one email goes out.

The other tests are in the project: the same event twice, the mail is down, the app is away, an unknown event, and the question after an hour. `CustomersTest` starts a small gRPC server that sometimes never answers. In the app, `CustomersGrpcTest` compares the whole answer, so nobody can add a private field without noticing. And `PaidEventTest` takes the place of `ReceiptTest`: three webhooks say `order.paid` once.

## Trying it: the whole way
<!-- bite: 755a9822-353a-5b2c-9b52-7bdd989e4cd5 -->

You need PostgreSQL, the Redis on 6381, the app, the worker, and in one more terminal:

```bash
cd notifications && ../mvnw spring-boot:run
```

Pay for an order. A second later, the *other* program prints:

```text
EMAIL to bayo@example.com | Your receipt for order 1 | Thank you, Bayo! We got ₦3,000.
```

Now stop notifications, pay for three orders, and start it again. All three receipts come at once.

Next, stop the app after somebody has paid, and before notifications can ask. This is what we saw:

```text
1798211468560-0 isn't done, we try again in 60 s: io.grpc.StatusRuntimeException: UNAVAILABLE: io exception
```

Less than a minute after the app was back, the receipt went out.

Then we did something mean again. Two copies had 2,000 receipts to send, and in the middle we killed one of them with `kill -9`. The other went on with its own work. Ten receipts were missing, the ten that the dead copy had in its hand. A minute later, the second copy took them over, and all 2,000 were out. In our run, none came twice. That's luck, so don't count on it.

To see what's pending, and what was put aside:

```bash
redis-cli -p 6381 xpending orders notifications
redis-cli -p 6381 xrange orders-dead - +
```

## Your project so far
<!-- bite: fb45a6d6-2d74-5fab-9392-03657b76435a -->

```text
mama-put/
├── contracts/customers.proto                 ← NEW: both programs build from it
├── pom.xml                                   ← looks into contracts/, too
├── src/main/java/com/mamaput/mamaput/
│   ├── grpc/CustomersGrpc.java               ← NEW: name and email of one customer
│   ├── jobs/JobKind.java                     ← two kinds less
│   ├── orders/, payments/                    ← ReviewJob and ReceiptJob are gone
└── notifications/
    ├── pom.xml                               ← Redis and the gRPC client
    ├── setup.sql                             ← a database for the tests
    └── src/
        ├── main/java/com/mamaput/notifications/
        │   ├── events/Listener.java          ← NEW: reads the stream
        │   └── messages/                     ← NEW: Contact, Customers, Mailer, ConsoleMailer,
        │                                       Sender, Reviews, OrderMessages
        ├── main/resources/db/migration/V002__reviews.sql   ← NEW
        └── test/                             ← ListenerTest, OrderMessagesTest, CustomersTest
```

## Common pitfalls
<!-- bite: 11c1da05-68cb-568c-9308-a8104b21074f -->

1. **Ack first, then work.** A crash in between, and the message is lost.
2. **An error for each unknown event.** Then every new event of the app breaks notifications.
3. **Giving up after a few tries.** A short break of the app, and hundreds of messages are put aside.
4. **Never giving up.** One broken message comes back every minute, for years.
5. **"No answer" taken for "no such customer".** The receipt is gone, and there's no error.
6. **Reading the stream from the beginning on the first day.** Everybody gets their old receipts again.

## Check your understanding
<!-- bite: 57b271f3-e62b-5eb0-b320-0c2b2237cc2e -->

Try each one before you open the answer.

1. <!-- q: open id="afe597b4" -->
   Two copies of notifications run in the same group. Does Bayo get two receipts?

   <details><summary>Answer</summary>

   No. Redis gives each message to one of them.

   </details>

2. <!-- q: mcq id="8ce316d4" -->
   When does a copy ack a message?

   - [ ] As soon as it has taken it
   - [ ] Before it asks the app for the address
   - [x] When the work is done
   - [ ] Never, because the stream forgets old messages by itself

   <details><summary>Answer</summary>

   If it acks before that and dies, the message is lost.

   </details>

3. <!-- q: mcq id="f93dad86" -->
   A copy dies with three messages in its hand. What happens to them?

   - [ ] They're lost
   - [x] Another copy takes them over after a minute
   - [ ] Redis sends them back to the app
   - [ ] They go to `orders-dead` at once

   <details><summary>Answer</summary>

   They stay pending. After a minute, `takeStuck` in another copy finds them and claims them.

   </details>

4. <!-- q: open id="8862f1b8" -->
   The app is away for ten minutes. What happens to a receipt that should go out now?

   <details><summary>Answer</summary>

   `Customers` throws, so there's no ack. Every minute, somebody tries again. When the app is back, the receipt goes out, a little late.

   </details>

## Check your understanding: repeats and new things
<!-- bite: 14bc2db3-5a24-5532-be8e-22def42ebe6a -->

Four more.

5. <!-- q: open id="f9141dc7" -->
   The same `order.paid` comes twice, and two copies work on it at the same moment. Why is only one email sent?

   <details><summary>Answer</summary>

   Both want to insert the same key into `sent_messages`. The second one has to wait for the first. Then it gets 0 rows, and sends nothing.

   </details>

6. <!-- q: mcq id="97700e84" -->
   The app says `order.eaten`, and notifications has never heard of it. What does it do?

   - [x] Nothing, and it acks the message
   - [ ] It puts it aside for a person
   - [ ] It tries again every minute
   - [ ] It stops

   <details><summary>Answer</summary>

   It isn't for us, so we're done. That's why the app may say new things without asking us.

   </details>

7. <!-- q: exact id="0ce14e0e" answer="24" -->
   A message is tried once a minute. How many hours is it until 1,440 tries are used up?

   <details><summary>Answer</summary>

   1,440 minutes are 24 hours.

   </details>

8. <!-- q: open id="e021b448" -->
   Why does the group start with "from now on" on the first day, and not at the beginning of the stream?

   <details><summary>Answer</summary>

   For the old payments in the stream, the app has already sent the receipts. Everybody would get a second one.

   </details>

## Practice
<!-- bite: 9b21fc1c-82da-5f2a-a962-678156151d24 -->

1. In `Listener.handle`, move the ack before `hear`. Which tests fail?
2. Write a small program or a script that puts everything from `orders-dead` back into `orders`. Is it a problem if somebody runs it twice?
3. `sent_messages` grows for ever. How old must a row be before you may delete it? Think about how long the outbox keeps its events.
4. Send "Your food is ready" for `order.ready`. Careful: the cook may tap "ready" a second time after a mistake.
5. Every minute, a stuck message writes a warning. Let `/health` say how many messages are pending. Should it answer 503 when there are many?

**Done when** a paid order brings one receipt, from notifications; three orders that were paid while it was off bring three; and the app writes to nobody but Mama.

## Before moving on
<!-- bite: 53a608f0-474c-54ea-b4ff-68c7a0fc90e3 -->

Mama Put is two programs now. The app says what happened. Notifications listens, in its own time, and asks when it needs an address. If one of them is down, the other goes on.

But the words are still in the Java code. Mama's new helper wants to change them every week. Some customers want no emails at all. And nobody wants "How was your food?" at midnight.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]. Texts with versions, channels for each customer, and quiet hours.

## Related
<!-- bite: 796d4964-bd57-50a7-a438-42b91419b1a3 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|Previous: Splitting Out a Microservice 2]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]]: the same thoughts about sending and writing down, inside one program
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/057-grpc-2|gRPC 2]]: deadlines
- [[backend/frameworks/spring-boot/07-more-than-one-service/067-message-brokers-1|Message Brokers 1]]: programs that do nothing but pass on messages

## About this lesson
<!-- bite: fc173c9b-d895-411e-bf54-4b99e627eecd -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey. All tests and the checks against the running programs pass. We broke 22 rules on purpose. One slipped through at first (a second question for the same order), and without the deadline, one test hung instead of failing. We made both tests stricter, and now each broken rule is noticed. We killed a real copy in the middle of its work, and stopped the app while a receipt was waiting. Not tried: a real mail company, a whole day until a message is given up, and the move with real customers.
- **Level:** Advanced. Lesson 65, part 3 of 4 on splitting out a microservice, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers consumer groups in Redis Streams, acks, claims and dead letters, sending once for each event, a gRPC client, and moving work from one program to another.
