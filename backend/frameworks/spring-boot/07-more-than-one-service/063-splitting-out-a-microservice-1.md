---
id: f2affdec-9d9f-4556-b8a7-da4ba3518c4b
---

# Splitting Out a Microservice 1: Where to Cut

**A microservice is a program of its own that does one part of the work, has its own data, and talks to the other programs only over the network.**

## Before you start
<!-- bite: 9d9d11f8-81d9-504d-b2bd-49b1889fcc80 -->

You should have the worker and its jobs from [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]]. Everything up to [[backend/frameworks/spring-boot/06-other-ways-to-talk/062-mcp-in-production-3|MCP in Production 3]] is in the project, and it stays there.

After this lesson you will be able to:

1. Say when a second program is worth it, and what it costs.
2. Choose the part that can leave.
3. Give each program its own data, with a locked door in between.
4. Write down what the programs tell each other, so that nobody can break it by accident.

## What a microservice is
<!-- bite: b1149794-e0b0-55c0-928c-7431c5453e76 -->

Mama Put is one program, and a worker made from the same code. It sends a receipt after a payment, and an hour after the meal it asks "How was your food?".

Now Mama has hired somebody for the messages. They want to change the words every week. And each time, we must release the whole app again: orders, payments, everything. For one word in an email!

So we take the messages out and put them into a program of their own. That's a **microservice**.

The new program is the easy part. The hard part is the space in between. Two programs can't call each other's methods, and they can't share a transaction. That's what this lesson and the next three are about.

## Think of it like this
<!-- bite: 8b65eafe-459d-5e76-916e-dabd3fd5d39a -->

When Mama started, she did everything: cook, take the money, and shout "Bayo, your food is ready!"

Now it's full every day. So she hires a boy who only calls people. He has his own corner, his own phone and his own notebook. Mama rings a bell and says: "Order 42 is ready." She doesn't tell him how to call, and she doesn't wait for him.

His phone is empty? Then Bayo hears it a little later. But Mama goes on cooking.

**Where the picture stops working.** If the boy is at the toilet when the bell rings, he misses it. Our programs mustn't miss anything. That's the work of the next lesson.

## Terms used in this lesson
<!-- bite: 78d4340d-07d9-5798-a846-d976a4550ef3 -->

1. **Monolith**: One program that does everything. That's not a bad word. Most good systems begin like this, and many stay like this.
2. **Event**: "This has happened", such as `order.paid`. The sender doesn't know who listens.
3. **Command**: "Do this", such as `send-receipt`. It's meant for somebody.
4. **Contract**: What both programs agreed on. Here: how an event looks.

## Step 1: do we need this at all?
<!-- bite: 2a135869-52c5-52de-8517-0b2c81dc8a04 -->

Let's be honest. You get something, and you pay for it:

| You get | You pay |
|---|---|
| Each program is released by itself | Two programs to release, watch and repair |
| A crash in one doesn't stop the other | Every call between them can fail, be slow, or come twice |
| Each knows only its own secrets | Data is in two places, and no `JOIN` reaches across |
| Two teams don't stand in each other's way | You look for one mistake in two logs |

Does Mama Put need it? **No.** Our worker already gives each kind of job its own places. So slow emails don't block Okada's news today. One person can look after this app for years.

We do it to learn it, because many companies work like this. In real life, begin with one program with clean folders. Split it when something really hurts. The two good reasons are: one part breaks the others again and again, or two teams wait for each other.

## Step 2: where to cut
<!-- bite: 5298ce9c-3092-596e-9ff7-3bb8a6bcc1ee -->

![Where to cut. Payments and the menu must answer while somebody orders, so they stay together. Nobody waits for an email, so the emails can leave.](../../../images/sb11-where-to-cut.svg)

Ask one question about each part: **does somebody wait for it while they order?**

1. **The menu**: yes. Is there rice left? If the menu were another program, each order would need a call over the network. When that call fails, nobody can order.
2. **Payments**: yes. And the payment and the order change in one transaction. Two programs can't do that.
3. **Emails**: no. A receipt can come a minute later, and Bayo doesn't even notice.

So the messages to customers leave. Two of our emails stay: the daily summary and the report about the payments. They go to Mama, and they're part of the app's own work.

## Step 3: one folder, two programs
<!-- bite: 71391c5e-55dc-5eed-9b87-51415432c295 -->

We leave the old app where it is. The new one gets a folder inside it, with its own `pom.xml`. So it has its own libraries, its own tests and its own jar.

```text
mama-put/
├── pom.xml, src/          ← the app, as before
├── contracts/             ← NEW: what both agreed on
└── notifications/         ← NEW: the second program
    ├── pom.xml, setup.sql
    └── src/
```

Both live in one Git repository. That's called a **monorepo**. One commit can change both sides, and the contract lies next to them. But one repository isn't one program: each one is built, tested and started by itself.

`notifications/pom.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>4.2.1</version>
        <relativePath/>
    </parent>
    <groupId>com.mamaput</groupId>
    <artifactId>notifications</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <properties>
        <java.version>21</java.version>
    </properties>
    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-webmvc</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-jdbc</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-flyway</artifactId>
        </dependency>
        <dependency>
            <groupId>org.flywaydb</groupId>
            <artifactId>flyway-database-postgresql</artifactId>
        </dependency>
        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <scope>runtime</scope>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-webmvc-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>
    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
```

The program itself, `NotificationsApplication.java` in `notifications/src/main/java/com/mamaput/notifications/`:

```java
package com.mamaput.notifications;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Tells customers what happened to their orders. It knows about orders only what the events say. */
@SpringBootApplication
public class NotificationsApplication {

    public static void main(String[] args) {
        SpringApplication.run(NotificationsApplication.class, args);
    }
}
```

## Step 4: its own data
<!-- bite: 5b669b50-f20a-5e27-947e-e192ab60dd44 -->

![Two programs, two databases. The app owns orders, payments, the menu and the customers. Notifications owns the list of sent messages. The app tells it what happened. Neither of them reads the database of the other.](../../../images/sb11-who-owns-what.svg)

Notifications will need Bayo's email address. It's in our table `users`. Why not just read it there?

Because then nobody can change that table any more. You rename `email`, all tests of the app pass, and at night the other program breaks. So here is the most important rule: **no program reads the database of another one.** If it wants to know something, it asks the program.

A rule that you only talk about gets broken. So we lock the door. `notifications/setup.sql`:

```sql
-- Once, as the user postgres. It gives notifications its own database, and shuts the door between the two.
CREATE ROLE notifications LOGIN PASSWORD 'only-on-your-computer';
CREATE DATABASE mama_put_notifications OWNER notifications;
REVOKE CONNECT ON DATABASE mama_put FROM PUBLIC;
REVOKE CONNECT ON DATABASE mama_put_notifications FROM PUBLIC;
```

Run it once, as the user `postgres`:

```bash
psql -h localhost -U postgres -f notifications/setup.sql
```

**Why the two lines with `REVOKE`?** In PostgreSQL, every user may open every database. They can't read our tables there, but they're in the house. After `REVOKE`, only the owner and `postgres` come in.

Our old app still logs in as `postgres`, who may do everything. In real life, it gets its own user, too.

## Step 4: the table of the new program
<!-- bite: ae38f49d-df2a-50a0-bcab-0575d25a65bf -->

`notifications/src/main/resources/application.properties`:

```properties
spring.application.name=notifications
server.port=${NOTIFICATIONS_PORT:8082}
server.address=${NOTIFICATIONS_ADDRESS:127.0.0.1}
spring.threads.virtual.enabled=true
spring.datasource.url=${NOTIFICATIONS_DATABASE_URL:jdbc:postgresql://localhost:5432/mama_put_notifications}
spring.datasource.username=notifications
spring.datasource.password=${NOTIFICATIONS_DATABASE_PASSWORD:only-on-your-computer}
spring.datasource.hikari.connection-timeout=2000
```

And its first table, `db/migration/V001__sent_messages.sql` in the same folder. It counts from 1 again, because it's another database:

```sql
-- What we sent, and because of which event. The key makes sure that one event never sends the same message twice.
CREATE TABLE sent_messages (
  event_id    uuid NOT NULL,
  kind        text NOT NULL,
  customer_id bigint NOT NULL,
  sent_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (event_id, kind)
);
```

`customer_id` has no `REFERENCES users`. There's no `users` here! The number is all that we know about Bayo.

So that we can see if it's well, `HealthController.java`:

```java
package com.mamaput.notifications;

import java.util.Map;
import org.springframework.dao.DataAccessException;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Is this program well? It looks at its own database only. Whether the other app is well isn't its business. */
@RestController
public class HealthController {

    private final JdbcTemplate jdbc;

    public HealthController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping("/health")
    public ResponseEntity<Map<String, String>> health() {
        try {
            jdbc.queryForObject("SELECT 1", Integer.class);
            return ResponseEntity.ok(Map.of("status", "ok"));
        } catch (DataAccessException ex) {
            return ResponseEntity.status(503).body(Map.of("status", "no database"));
        }
    }
}
```

It doesn't ask if the other app is well. Otherwise one sick program would make both look sick.

## Step 5: what an event says
<!-- bite: f961246a-67e3-59a0-9095-7c8a0d5cfd9c -->

An event says what has happened, in the past: `order.paid`, `order.ready`, `order.collected`. Not `send-receipt`! If the app says "send a receipt", it still decides about the messages, and we've won nothing. It says "order 42 is paid", and notifications decides what to do with that.

In the app, in a new package `events`, `Event.java`:

```java
package com.mamaput.mamaput.events;

import java.time.Instant;
import java.util.UUID;

/** Something that happened. Whoever wants to know about it listens. We don't know who that is. */
public record Event(UUID id, String type, int version, Instant occurredAt, EventData data) { }
```

`EventData.java`:

```java
package com.mamaput.mamaput.events;

/** What an event says. Other programs read this. So: add a field if you like, but never rename or remove one. */
public sealed interface EventData {

    String type();

    int version();

    record OrderPaid(long orderId, Long customerId, long dishId, int plates, int totalNaira) implements EventData {

        @Override
        public String type() {
            return "order.paid";
        }

        @Override
        public int version() {
            return 1;
        }
    }

    record OrderReady(long orderId, Long customerId) implements EventData {

        @Override
        public String type() {
            return "order.ready";
        }

        @Override
        public int version() {
            return 1;
        }
    }

    record OrderCollected(long orderId, Long customerId) implements EventData {

        @Override
        public String type() {
            return "order.collected";
        }

        @Override
        public int version() {
            return 1;
        }
    }
}
```

1. **`id`**: Each event has its own. If it comes twice, the reader sees that.
2. **`version`**: Like `/v1` and `/v2` of our menu, but for events.
3. **`Long customerId`**, not `long`: there are old orders without a customer.
4. **No email address, and no name.** Events are kept, and many programs may read them. Then Bayo's address would lie around everywhere, and it would be the old one when he changes it. Notifications asks for it when it needs it.

## Step 6: the contract
<!-- bite: ed95cfa8-06f7-50f0-ad7d-ddf01caf4ad9 -->

Both programs must have the same picture of `order.paid`. A shared library with the class `Event` would be easy. But then both need the same version of it, and we'd have to release both together again.

So we share only an example. `contracts/order.paid.v1.json`:

```json
{
  "id": "0b0f6d0e-5c1e-4c86-9d43-6f0a4f0c2b11",
  "type": "order.paid",
  "version": 1,
  "occurredAt": "2026-12-25T11:40:03Z",
  "data": {"orderId": 42, "customerId": 7, "dishId": 1, "plates": 2, "totalNaira": 3000}
}
```

`order.ready.v1.json` and `order.collected.v1.json` look the same, with `"type"` changed, and with only `orderId` and `customerId` in `data`.

A test in the app says: this is what we send. `src/test/java/com/mamaput/mamaput/events/ContractsTest.java`:

```java
package com.mamaput.mamaput.events;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.events.EventData.OrderCollected;
import com.mamaput.mamaput.events.EventData.OrderPaid;
import com.mamaput.mamaput.events.EventData.OrderReady;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

/** Notifications has a test that reads the same files. If this one fails, don't change the file: write a version 2. */
class ContractsTest {

    private final JsonMapper json = new JsonMapper();

    @Test
    void weSayWhatWePromised() throws IOException {
        for (EventData data : List.of(new OrderPaid(42, 7L, 1, 2, 3_000),
                new OrderReady(42, 7L), new OrderCollected(42, 7L))) {
            Event event = new Event(UUID.fromString("0b0f6d0e-5c1e-4c86-9d43-6f0a4f0c2b11"),
                    data.type(), data.version(), Instant.parse("2026-12-25T11:40:03Z"), data);
            Path example = Path.of("contracts", data.type() + ".v" + data.version() + ".json");
            assertEquals(json.readTree(Files.readString(example)), json.readTree(json.writeValueAsString(event)));
        }
    }
}
```

Rename `totalNaira` in the app, and this test fails at once. Before anybody else notices.

## Step 7: the other side reads it
<!-- bite: 51ee80c1-ff21-5639-91da-9017ca5ca25d -->

Notifications has its own classes, in `notifications/src/main/java/com/mamaput/notifications/events/`. They hold only what it needs. `Event.java`:

```java
package com.mamaput.notifications.events;

import java.time.Instant;
import java.util.UUID;
import tools.jackson.databind.JsonNode;

/** An event from another program. The data stays as it is until we know that we understand it. */
public record Event(UUID id, String type, int version, Instant occurredAt, JsonNode data) {

    public boolean is(String type, int version) {
        return this.type.equals(type) && this.version == version;
    }
}
```

`OrderPaid.java` and `OrderNews.java`:

```java
package com.mamaput.notifications.events;

/** The part of order.paid that a receipt needs. The event says more, and we don't look at that. */
public record OrderPaid(long orderId, Long customerId, int totalNaira) { }
```

```java
package com.mamaput.notifications.events;

/** The part of order.ready and order.collected that we need. */
public record OrderNews(long orderId, Long customerId) { }
```

`EventReader.java`:

```java
package com.mamaput.notifications.events;

import org.springframework.stereotype.Component;
import tools.jackson.databind.DeserializationFeature;
import tools.jackson.databind.ObjectReader;
import tools.jackson.databind.json.JsonMapper;

/** Reads events. A field that we don't know is fine. A field that we need and that isn't there is an error. */
@Component
public class EventReader {

    private final ObjectReader reader;

    public EventReader(JsonMapper json) {
        this.reader = json.reader()
                .without(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                .with(DeserializationFeature.FAIL_ON_MISSING_CREATOR_PROPERTIES);
    }

    public Event read(String text) {
        return reader.forType(Event.class).readValue(text);
    }

    public <T> T dataOf(Event event, Class<T> type) {
        return reader.forType(type).readValue(event.data());
    }
}
```

1. **A field that we don't know** doesn't disturb us. So the app may add fields whenever it likes.
2. **A field that we need and that isn't there** is an error. For a number, Jackson says so by itself. But `customerId` may be empty, so without our second line Jackson would just put `null` there. For us, that means "an old order without a customer". Then nobody would get a receipt any more, and no log would say why.

`ContractsTest.java`, now in `notifications/src/test/java/com/mamaput/notifications/events/`, reads the same files:

```java
package com.mamaput.notifications.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.json.JsonMapper;

/** The app that sends these events has a test for the same files. */
class ContractsTest {

    private final EventReader events = new EventReader(new JsonMapper());

    private static String example(String name) throws IOException {
        return Files.readString(Path.of("..", "contracts", name + ".v1.json"));
    }

    @Test
    void weUnderstandWhatWeNeed() throws IOException {
        Event paid = events.read(example("order.paid"));
        assertTrue(paid.is("order.paid", 1));
        assertFalse(paid.is("order.paid", 2));
        assertEquals(new OrderPaid(42, 7L, 3_000), events.dataOf(paid, OrderPaid.class));
        for (String type : new String[] {"order.ready", "order.collected"}) {
            Event event = events.read(example(type));
            assertTrue(event.is(type, 1));
            assertEquals(new OrderNews(42, 7L), events.dataOf(event, OrderNews.class));
        }
    }

    @Test
    void aNewFieldDoesNotDisturbUs() throws IOException {
        String more = example("order.paid").replace("\"plates\"", "\"tipNaira\": 200, \"plates\"")
                .replace("\"version\"", "\"sentBy\": \"app\", \"version\"");
        assertEquals(new OrderPaid(42, 7L, 3_000), events.dataOf(events.read(more), OrderPaid.class));
    }

    /** Otherwise customerId would be null, as for an old order without a customer. Then nobody gets a receipt. */
    @Test
    void aFieldThatIsGoneIsAnError() throws IOException {
        for (String field : new String[] {"totalNaira", "customerId"}) {
            Event renamed = events.read(example("order.paid").replace(field, "somethingElse"));
            assertThrows(JacksonException.class, () -> events.dataOf(renamed, OrderPaid.class), field);
        }
    }
}
```

**And if we really must rename a field?** Then we send version 2 beside version 1 for a while. Notifications learns version 2. And when nobody reads version 1 any more, we stop sending it.

## Trying it: two programs
<!-- bite: 67cfed81-625a-5efe-a6be-b4d8335ef915 -->

Leave the app running. In a second window:

```bash
cd notifications
../mvnw spring-boot:run
```

And in a third one, ask if it's well:

```bash
curl -s http://localhost:8082/health
```

```json
{"status":"ok"}
```

Now try the locked door. The password is the one from `setup.sql`:

```bash
psql -h localhost -U notifications -d mama_put
```

```text
FATAL:  permission denied for database "mama_put"
```

Now stop notifications with Ctrl+C, and order something in the app. It works, because the app doesn't even know that somebody left.

**We found a mistake only here.** All tests passed, but the program didn't start: we had written `2s` for `connection-timeout`, and that setting wants thousandths of a second, `2000`. No test starts the whole program. So start it yourself, always.

## Your project so far
<!-- bite: 6f8c396b-098a-5a07-952f-1f3e50362551 -->

```text
mama-put/
├── contracts/
│   ├── order.paid.v1.json                        ← NEW
│   ├── order.ready.v1.json                       ← NEW
│   └── order.collected.v1.json                   ← NEW
├── notifications/                                ← NEW: the second program
│   ├── pom.xml, setup.sql
│   └── src/
│       ├── main/java/com/mamaput/notifications/
│       │   ├── NotificationsApplication.java
│       │   ├── HealthController.java
│       │   └── events/Event.java, EventReader.java, OrderPaid.java, OrderNews.java
│       ├── main/resources/application.properties
│       ├── main/resources/db/migration/V001__sent_messages.sql
│       └── test/java/com/mamaput/notifications/
│           ├── HealthControllerTest.java
│           └── events/ContractsTest.java
└── src/
    ├── main/java/com/mamaput/mamaput/events/
    │   └── Event.java, EventData.java            ← NEW
    └── test/java/com/mamaput/mamaput/events/
        └── ContractsTest.java                    ← NEW
```

## Common pitfalls
<!-- bite: d455a039-7fa8-52e4-9c3d-42fa8db3c819 -->

1. **Splitting because everybody does it.** You pay every day, and you get nothing for it.
2. **Cutting out a part that everybody waits for.** Then every order needs two programs that work.
3. **One database for both.** That's still one program, only with more ways to break.
4. **Commands that are called events.** `send-receipt` isn't something that has happened.
5. **Email addresses in events.** You never get them all back.
6. **Believing that a missing field is noticed by itself.** Test it.

## Check your understanding
<!-- bite: 250b937d-39ff-52d4-9e4f-3764ba43d0b3 -->

Try each one before you open the answer.

1. <!-- q: open id="6e06db54" -->
   Why can the emails leave, but not the payments?

   <details><summary>Answer</summary>

   Nobody waits for an email while they order. A payment and its order change in one transaction, and two programs can't share one. If payments were another program, each order would need a call that can fail.

   </details>

2. <!-- q: mcq id="dc6140a5" -->
   Notifications needs Bayo's email address. How does it get it?

   - [ ] It reads `users` in `mama_put`
   - [ ] It's in every event
   - [x] It asks the app over the network
   - [ ] Both programs have a copy of `users`

   <details><summary>Answer</summary>

   Its own database doesn't have it, and the app's database is closed for it. The app is the owner, so it asks the app.

   </details>

3. <!-- q: mcq id="e7547cfa" -->
   Which of these is an event?

   - [ ] `send-receipt`
   - [x] `order.paid`
   - [ ] `cook-rice`
   - [ ] `call-bayo`

   <details><summary>Answer</summary>

   It has happened, and it isn't meant for anybody. The others tell somebody to do something.

   </details>

4. <!-- q: open id="026d96ce" -->
   The app wants to add `tipNaira` to `order.paid`. Must notifications be changed first?

   <details><summary>Answer</summary>

   No. It doesn't know the field, so it skips it. Adding is always safe.

   </details>

5. <!-- q: open id="82da0ac5" -->
   The app wants to rename `totalNaira` to `amountNaira`. What's the right way?

   <details><summary>Answer</summary>

   Send version 2 beside version 1. Teach notifications to read version 2. When nobody reads version 1 any more, stop sending it.

   </details>

6. <!-- q: mcq id="4f46c418" -->
   What happens without the line `REVOKE CONNECT ON DATABASE mama_put FROM PUBLIC`?

   - [x] The user `notifications` can open the app's database, but can't read our tables
   - [ ] The user `notifications` can read all our tables
   - [ ] Nothing at all, it's only a comment
   - [ ] The app can't log in any more

   <details><summary>Answer</summary>

   By default, every user may open every database. They still can't read our tables, but the door is open.

   </details>

7. <!-- q: open id="18d061d5" -->
   Notifications has stopped. Can Bayo still order and pay?

   <details><summary>Answer</summary>

   Yes. The app doesn't call it, and it doesn't wait for it. Only his receipt comes later.

   </details>

8. <!-- q: mcq id="831133f4" -->
   Why don't both programs use one shared class `Event`?

   - [ ] Java can't do that
   - [ ] It would be too slow
   - [ ] The class would be too big
   - [x] Then we'd have to release both together again

   <details><summary>Answer</summary>

   With one shared library, a change in it means a new release of both programs, at the same moment.

   </details>

9. <!-- q: exact id="1fde6011" answer="001" -->
   The database of notifications gets its first migration. The app is at `V022`. Which number does the file get? Write it with three digits, like `022`.

   <details><summary>Answer</summary>

   It's another database, so it counts from the beginning.

   </details>

## Practice
<!-- bite: df559b58-6aea-5ff2-b3aa-46f34aeb327a -->

1. Rename `totalNaira` in the app's `OrderPaid`, and run its tests. Then put it back and rename it in `contracts/order.paid.v1.json`. Which tests fail now, and in which program?
2. Give the old app its own user, `mama_put_app`, instead of `postgres`. What does it need to be allowed for the migrations?
3. Write the contract for `order.cancelled`. Which fields does somebody need who wants to write to Bayo about it?
4. Go through the folders of the app: `menu`, `links`, `chat`, `kitchen`. Which one could leave, too? Ask the question from step 2 about each.

**Done when** both programs start by themselves, the user `notifications` can't open `mama_put`, and the tests of both read the same three files.

## Before moving on
<!-- bite: 51730057-7f95-5f28-bc67-a0d69f06532e -->

Now there are two programs, and they agree on what they'll say to each other. But nobody says anything yet.

"Then let's just send it after the payment!" That's what everybody tries first. We save the payment, and then we send the event. And right between the two, somebody pulls the plug. Bayo has paid, and nobody will ever send him a receipt.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]. How a payment and its event are saved together, and how the event gets out of the house.

## Related
<!-- bite: be375f22-e226-5629-b568-b9706c1b4b1c -->

- [[backend/frameworks/spring-boot/06-other-ways-to-talk/062-mcp-in-production-3|Previous: MCP in Production 3]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]]: the worker that sends the emails today
- [[backend/04-structuring-a-backend/index|Structuring a Backend]]: one program with clean folders

## About this lesson
<!-- bite: c73f37a4-c1b7-4fb3-ac14-76b39b6c9548 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests of both programs pass. We broke 6 rules on purpose. One slipped through at first, because Jackson already refuses a missing number by itself, so the test now also takes `customerId` away. We ran `setup.sql` as it's printed here, saw the locked door, and took the database away from the running program: `/health` said 503. Not tried: two separate computers.
- **Level:** Advanced. Lesson 63, part 1 of 4 on splitting out a microservice, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers when to split, where to cut, a database for each service, events and commands, and contracts that both sides test.
