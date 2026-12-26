---
id: 3c3705e1-517a-415b-8d39-634135e01a08
---

# Message Brokers 3: Kafka, Order and Choosing

**Keeping order means that everybody hears the events of one order in the same order in which they happened: first `ready`, then `collected`.**

## Before you start
<!-- bite: a5c230d5-47cd-5435-a3de-7428164cbb2d -->

You should have the buses from [[backend/frameworks/spring-boot/07-more-than-one-service/067-message-brokers-1|Message Brokers 1]] and [[backend/frameworks/spring-boot/07-more-than-one-service/067a-message-brokers-2|part 2]].

If you've never seen Kafka, read [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] first.

After this lesson you will be able to:

1. Say when the order of events matters, and what breaks it.
2. Keep the events of one order in order with Kafka.
3. Say what this costs when one event fails.
4. Choose what carries the events of a real system, and write down why.

## What keeping order means
<!-- bite: 530a0b40-7e2b-5c59-9276-2dff3dacc9fb -->

Part 2 ended with a problem. Bayo's `order.ready` fails, and it waits in RabbitMQ's waiting room. In the meantime, he gets his food and eats it. Then the event comes back, and he gets the text "your food is ready".

You don't even need a failure for this. Two copies of `notifications` read from one queue. The first one takes `order.ready`, and is slow. The second one takes `order.collected`, and is fast.

Can a broker keep everything in order? Only if one thread does all the work, one event after the other. So we ask for less: **the events of one order stay in order, and different orders don't wait for each other.** That's what Kafka gives us.

![Two ways after a failed event. With a waiting room, ready waits, collected overtakes it, and Bayo gets the text after he has eaten. In a partition, collected waits behind ready, and so does the order of somebody else](../../../images/sb11-overtaken.svg)

## Think of it like this
<!-- bite: 0c9916d2-7173-55a7-a836-2537a5a4ec43 -->

Think of a bank hall in Lagos with six counters.

There's a rule: your account number decides your counter. Bayo always goes to counter 3. So whatever he brings is done in the order in which he brought it. And six people are served at the same time.

But what if the man in front of Bayo has a problem with his papers? Then everybody behind him at counter 3 waits. The other five counters go on.

**Where the picture stops working.** In a bank, you leave when you're done. Kafka removes nobody. It only remembers how far each counter has come, so you can go back and read everything again.

## Terms used in this lesson
<!-- bite: fd83361d-6b8d-5be8-ba8a-d5a7de4445a7 -->

1. **Topic**: Kafka's name for a stream of events. Ours is `mama-put.orders`.
2. **Partition**: One line inside a topic. A topic has several, and each one keeps its own order.
3. **Key**: The word that decides the partition. The same key always goes to the same partition. Our key is the id of the order.
4. **Offset**: The place of an event in its partition: 0, 1, 2 and so on.
5. **Consumer group**: Programs that share the work. Kafka remembers one offset for each partition and group.

## Step 1: install Kafka
<!-- bite: fb6fe7d0-3897-53c2-9fe3-d5bd70170427 -->

Get Kafka from [kafka.apache.org](https://kafka.apache.org/downloads), and check the file with its SHA-512. It only needs Java:

```bash
mkdir -p ~/.local/share && tar -xzf kafka_2.13-4.4.0.tgz -C ~/.local/share
mv ~/.local/share/kafka_2.13-4.4.0 ~/.local/share/kafka-4.4.0
```

Don't start it with its own settings! They keep all events in `/tmp`, which is empty after a restart. And they let everybody in your network in, without a password. Write your own `~/.local/share/kafka-data/server.properties` instead:

```properties
process.roles=broker,controller
node.id=1
controller.quorum.voters=1@127.0.0.1:9093
listeners=PLAINTEXT://127.0.0.1:9092,CONTROLLER://127.0.0.1:9093
controller.listener.names=CONTROLLER
log.dirs=/home/you/.local/share/kafka-data/events
offsets.topic.replication.factor=1
transaction.state.log.replication.factor=1
transaction.state.log.min.isr=1
```

`127.0.0.1` means that only this computer can connect. The three lines at the end say that there's only one server. Now make the folder ready, once, and start it:

```bash
cd ~/.local/share/kafka-4.4.0
bin/kafka-storage.sh format -t $(bin/kafka-storage.sh random-uuid) -c ../kafka-data/server.properties
bin/kafka-server-start.sh ../kafka-data/server.properties
```

Both our programs need one more starter in their `pom.xml`:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-kafka</artifactId>
</dependency>
```

## Step 2: send with a key
<!-- bite: 33e7119d-9c8d-5be9-9bea-c780a01dac7b -->

The relay and the outbox stay as they are. We only write a third `Bus`:

```java
/** Writes events into a topic in Kafka. All events of one order go into the same partition. */
@Configuration
@Profile("worker")
@ConditionalOnProperty(name = "mama.put.event-bus", havingValue = "kafka")
public class KafkaBus {

    private final String topic;

    KafkaBus(@Value("${mama.put.topics}") String ours) {
        this.topic = ours + ".orders";
    }

    @Bean
    NewTopic orders() {
        return TopicBuilder.name(topic).partitions(6).replicas(1)   // with three servers: replicas(3)
                .config(TopicConfig.RETENTION_MS_CONFIG, "" + Duration.ofDays(7).toMillis()).build();
    }

    @Bean
    Bus bus(KafkaTemplate<String, String> kafka, KafkaAdmin admin, JsonMapper json) {
        return new Bus() {

            private boolean topicIsThere;

            @Override
            public void carry(List<String> events) {
                if (!topicIsThere && !admin.initialize()) {   // Kafka would make one itself, with one partition
                    throw new IllegalStateException("Kafka is away");
                }
                topicIsThere = true;
                List<? extends CompletableFuture<?>> answers = events.stream().map(event -> kafka.send(topic,
                        json.readTree(event).at("/data/orderId").asString(), event)).toList();   // the key is the order
                answers.forEach(CompletableFuture::join);   // until now, they may still be here, in our own memory
            }
        };
    }
```

1. **Six partitions.** So at most six threads can work at the same time. You can add more later, but then order 42 moves to another partition, and for a short time its order is broken. Take a few more than you need today.
2. **The key is the id of the order.** Without a key, Kafka spreads the events as it likes, and we would win nothing.
3. **`join()` waits for Kafka's answer.** `send` only puts the event into our own memory. If we don't wait, the outbox says "passed on" for something that is lost. A test is there for exactly this.
4. **`admin.initialize()` makes the topic.** If the topic is missing, a new Kafka makes one by itself, with only one partition.
5. **Kafka keeps events for seven days**, also the ones that everybody has read.

![One topic with six partitions. All events of order 42 go into the same partition, one behind the other. With two copies of notifications, each copy reads three partitions](../../../images/sb11-partitions.svg)

The settings of the app:

```properties
mama.put.topics=${TOPICS:mama-put}
spring.kafka.bootstrap-servers=${KAFKA_SERVERS:localhost:9092}
spring.kafka.admin.properties.request.timeout.ms=2000
spring.kafka.admin.properties.default.api.timeout.ms=3000
spring.kafka.admin.properties.metadata.recovery.strategy=none
spring.kafka.producer.properties.max.block.ms=2000
spring.kafka.producer.properties.request.timeout.ms=3000
spring.kafka.producer.properties.delivery.timeout.ms=5000
```

Most of these lines are about time. When Kafka is away, our relay should say so after a few seconds, and try again later. The normal values are up to two minutes.

And `metadata.recovery.strategy=none`? We found this one the hard way. We stopped Kafka, and the admin client wrote about 5,000 lines each second into our log. It was 45 MB before we noticed.

## Step 3: listen, one partition at a time
<!-- bite: 0b116a0f-982b-5be4-a623-a0caa94a7a4b -->

```java
/** The same work as the other two. Each partition is read by one thread, one event after the other. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "kafka")
public class TopicListener {

    private final EventReader reader;
    private final OrderMessages messages;

    public TopicListener(EventReader reader, OrderMessages messages) {
        this.reader = reader;
        this.messages = messages;
    }

    /** An exception goes to the error handler in Topics. */
    @KafkaListener(topics = "${notifications.topics}.orders", groupId = "notifications", concurrency = "6")
    public void take(String event) {
        messages.hear(reader.read(event));
    }
```

`concurrency = "6"` starts six threads. Kafka gives each partition to **one** of them. If you start a second copy of the program, Kafka shares the six partitions again: three for each copy.

There's no ack in our code. When `take` returns without an exception, Spring tells Kafka the new offset. If the program dies before that, the event comes again. We know this already: `messages` has one row for each receipt, so the second time changes nothing.

```properties
notifications.topics=${TOPICS:mama-put}
notifications.first-pause=${FIRST_PAUSE:1s}
spring.kafka.bootstrap-servers=${KAFKA_SERVERS:localhost:9092}
spring.kafka.admin.properties.request.timeout.ms=2000
spring.kafka.admin.properties.default.api.timeout.ms=3000
spring.kafka.admin.properties.metadata.recovery.strategy=none
spring.kafka.consumer.auto-offset-reset=earliest
spring.kafka.consumer.properties.allow.auto.create.topics=false
spring.kafka.consumer.properties.metadata.max.age.ms=10000
```

`earliest` is important. A new group has no offset yet. Where should it start? The normal answer is `latest`: only what comes from now on. Then we would lose everything that was sent before our first start. In part 2, this was a real pitfall with RabbitMQ. Kafka cures it, but only with this line.

## Step 4: when an event fails
<!-- bite: 8f93bcca-fe07-584b-81d5-80136a611179 -->

Now the difficult part. `order.ready` of order 42 fails. What do we do?

1. **Try again at once, and let the others wait.** The order is kept. But everything behind it in this partition stands still: about a sixth of all orders!
2. **Put it into a waiting room, and go on.** Nobody waits. But now `order.collected` overtakes it. That's what we wanted to stop.

You can't have both. So we do the first one, but only for a short time:

```java
/** What we do with an event that failed. All that is behind it in its partition waits, so we can't take a day. */
@Configuration
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "kafka")
public class Topics {

    private static final Logger LOG = LoggerFactory.getLogger(Topics.class);

    private final String dead;
    private final Duration firstPause;

    Topics(@Value("${notifications.topics}") String ours, @Value("${notifications.first-pause}") Duration firstPause) {
        this.dead = ours + ".notifications-dead";
        this.firstPause = firstPause;
    }

    /** For a person. Nothing in it gets too old. */
    @Bean
    NewTopic forAPerson() {
        return TopicBuilder.name(dead).partitions(1).replicas(1).config(TopicConfig.RETENTION_MS_CONFIG, "-1").build();
    }

    @Bean
    DefaultErrorHandler whatFailed(KafkaTemplate<String, String> kafka, KafkaAdmin admin) {
        DefaultErrorHandler handler = new DefaultErrorHandler(
                (event, ex) -> putAside(kafka, admin, event, ex), pauses(4));   // 1, 2, 4 and 8 s
        handler.addNotRetryableExceptions(JacksonException.class);   // tomorrow we can't read it, either
        // Our database is away? Then no other event can go on, either, so we wait as long as it takes.
        handler.setBackOffFunction((event, ex) -> ourDatabaseIsAway(ex) ? pauses(Integer.MAX_VALUE) : null);
        handler.setRetryListeners((event, ex, tries) -> LOG.warn("order {}, try {} didn't work: {}", event.key(), tries, why(ex)));
        return handler;
    }

    /** Before a transaction, it's the first one. In the middle of one, it's the second. */
    private static boolean ourDatabaseIsAway(Exception ex) {
        return ex instanceof NestedRuntimeException all
                && (all.contains(CannotCreateTransactionException.class) || all.contains(DataAccessResourceFailureException.class));
    }

    BackOff pauses(int most) {
        ExponentialBackOff pauses = new ExponentialBackOff(firstPause.toMillis(), 2);
        pauses.setMaxInterval(10 * firstPause.toMillis());
        pauses.setMaxAttempts(most);
        return pauses;
    }
```

The method `putAside` sends the event to the second topic, and waits until Kafka has it. If that fails, it throws, and we try all of it again.

1. **A bug in our own code**: five tries, with 1, 2, 4 and 8 seconds between them. After about 15 seconds it goes to `mama-put.notifications-dead`, and the others go on. Bayo waits a little, but not all day.
2. **An event that we can't read** goes there at once. The second try would see the same broken text.
3. **Our database is away.** Then the next event would fail, too. If we gave up after 15 seconds, we would throw away one good event after the other. So here we wait, as long as it takes.

Spring also has `@RetryableTopic`, which makes waiting rooms for you. It's easy to use, but it's way number 2. Don't use it where order matters.

A person can look at the dead events like this:

```bash
bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic mama-put.notifications-dead --from-beginning
```

## Step 5: check the order ourselves
<!-- bite: 9adcc490-f3eb-5c53-9756-b181f8cce29a -->

Is our bug gone now? With Kafka, nearly. But an event that was put aside can come back tomorrow, by hand. And with Redis or RabbitMQ, nothing has changed.

There's a way that works with all of them. Each event says when it happened. So we remember the newest time for each order:

```sql
-- When the last thing happened to an order, as far as we have heard. What is older comes too late.
CREATE TABLE latest_news (
  order_id    bigint PRIMARY KEY,
  happened_at timestamptz NOT NULL
);
```

```java
    public boolean isLatest(long orderId, Instant happenedAt) {
        return jdbc.update("""
                INSERT INTO latest_news (order_id, happened_at) VALUES (?, ?)
                ON CONFLICT (order_id) DO UPDATE SET happened_at = excluded.happened_at
                WHERE latest_news.happened_at <= excluded.happened_at""", orderId, Timestamp.from(happenedAt)) == 1;
    }
```

It answers `false` if we already know something newer. And this is how we ask, in `OrderMessages`:

```java
    private void change(Event event, Kind notTrueAnyMore, Kind now, Duration wait) {
        OrderNews order = reader.dataOf(event, OrderNews.class);
        if (order.customerId() != null && messages.isLatest(order.orderId(), event.occurredAt())) {
            String about = "" + order.orderId();
            messages.stop(order.customerId(), notTrueAnyMore, about);
            messages.tell(order.customerId(), now, about, Map.of("order", about), wait);
        }
    }
```

`order.ready` comes back late? We already know about `order.collected`, so we do nothing. Bayo gets no text.

1. **`<=` and not `<`.** The same event may come twice, and it's still the latest.
2. **All of it is in one transaction** (`@Transactional` on `hear`). Say that two copies get `ready` and `collected` at the same moment. The first one locks the row in `latest_news`, and keeps it until its message is saved. So the second one waits, and then it sees all of it.

This doesn't put things in order. It only throws away what's too late. For us, that's enough, because only the last news counts. Would it be enough for a bank account? No! There, every event counts, and you need the real order.

## Step 6: read it all again
<!-- bite: bd208ab6-fc06-5157-b384-c2dc87a38747 -->

Kafka keeps events after we've read them. So we can go back! Say that a bug was in our program since 10 o'clock. We fix it, stop `notifications`, and turn the group back:

```bash
bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group notifications \
  --topic mama-put.orders --reset-offsets --to-datetime 2026-12-26T10:00:00.000 --execute
```

When it starts again, it reads everything since 10 o'clock once more. Nobody gets a receipt twice, because `messages` knows them all. RabbitMQ can't do this. After the ack, the event is gone.

## Step 7: choose
<!-- bite: 82fb35a8-fbe7-507f-b9dc-270c4d308d50 -->

Many companies in Nigeria work with Microsoft's cloud. There, you'd meet **Azure Service Bus**. Microsoft runs it, and you pay for what you use. You know its ideas already: a **session** is a key, so all messages of order 42 go to one reader, in order. **Peek-lock** is an ack with a time limit. And the dead letters are built in. ([[backend/10-messaging-and-async/07-azure-service-bus/index|More about it]].)

| | Redis Streams | RabbitMQ | Kafka | Azure Service Bus |
|---|---|---|---|---|
| Keeps read events | until we cut the stream | no | days, or for ever | no |
| Order for each key | with one reader | no, if you retry | yes, in a partition | yes, in a session |
| Who gets what | each group reads all | rules and patterns | each group reads all | rules |
| Pause before a retry | we built it | waiting rooms | the others wait, or you lose the order | when the lock ends |
| Dead letters | we built it | a queue | we built it | built in |
| Who looks after it | we do, already | we would | we would | Microsoft |

So what should Mama Put use? She has one program that listens, and a few events per minute. Redis is already there. The two things that we need for safety are in our own database: the outbox, and now `latest_news`.

**We stay with Redis Streams.** Each other program must be watched, updated and saved, and Mama gets nothing for it.

A decision without its reason is worth little. In a year, somebody asks "why no Kafka?", and nobody knows. So we write it into a new file, `DECISIONS.md`:

```markdown
# Decisions

Why Mama Put is built the way it is. Newest first. Don't delete an old one, write a new one that replaces it.

## What carries our events: Redis Streams

**Decided:** we stay on Redis Streams (`EVENT_BUS=redis`). RabbitMQ and Kafka also work, and one setting changes it.

**Why**

- Redis is already there, and we already look after it.
- We have one program that listens, and a few events per minute.
- What we need for safety is in our own database: the outbox on one side, `messages` and `latest_news` on the other.

**What we give up**

- No pattern rules like "only `order.*`". Each group reads everything.
- History is short. The long one is our `outbox` table.
- Redis can lose about the last second in a power cut.

**We look at this again when**

- several programs want different events, or need many different queues: RabbitMQ.
- there are hundreds of events each second, or several teams want to read old events again: Kafka.
- everything moves to Azure: Azure Service Bus.
```

The last part is the most useful one. It says when we were wrong.

## Step 8: the tests
<!-- bite: 8870a8ec-1220-5746-ac30-b8ec10777ffe -->

Like in part 1, each test run gets its own small Kafka. This test sends three events of one order and looks where they went. The interesting one is this: Kafka says no, and nobody may believe that the event is safe.

```java
    /** This topic takes nothing longer than ten bytes. Whoever doesn't wait for the answer never hears that. */
    @Test
    void aNoFromKafkaMeansTheyWait() throws Exception {
        say(new OrderReady(1, 7L));
        try (var admin = AdminClient.create(Map.of("bootstrap.servers", SERVERS))) {
            admin.createTopics(List.of(new NewTopic(ours + ".orders", 6, (short) 1)
                    .configs(Map.of("max.message.bytes", "10")))).all().get();
            withBus(SERVERS, bus -> {
                assertThrows(RuntimeException.class, () -> new Relay(outbox, bus, transactions).passOnSome());
                assertEquals(1, waiting());
            });
            admin.deleteTopics(Set.of(ours + ".orders")).all().get();
        }
    }

    /** Like when Kafka starts after us. It would make the topic itself, but with one partition. */
    @Test
    void theTopicIsMadeBeforeTheFirstEvent() throws Exception {
        say(new OrderReady(1, 7L));
        try (var admin = AdminClient.create(Map.of("bootstrap.servers", SERVERS))) {
            withBus(SERVERS, bus -> {
                try {
                    new Relay(outbox, bus, transactions).passOn();
                    assertEquals(0, waiting());
                    assertEquals(6, admin.describeTopics(Set.of(ours + ".orders")).allTopicNames().get().get(ours + ".orders").partitions().size());
                    admin.deleteTopics(Set.of(ours + ".orders")).all().get();
                } catch (InterruptedException | ExecutionException ex) {
                    throw new AssertionError(ex);
                }
            }, "spring.kafka.admin.auto-create=false");   // so nobody has made it at the start
        }
    }
```

On the other side, we test the two copies that work at the same time:

```java
    /** A copy is in the middle of the older news when another copy gets the newer news. */
    @Test
    void theNewerNewsWaitsForTheOlderOne() throws Exception {
        Event ready = news("order.ready");
        now = now.plusSeconds(60);
        Event collected = news("order.collected");
        try (ExecutorService pool = Executors.newFixedThreadPool(2)) {
            List<Future<?>> copies = transaction.execute(status -> {
                messages.tell(7, Kind.READY, "42", Map.of("order", "42"), Duration.ZERO);   // it isn't saved yet, so the first copy gets stuck at this row
                Future<?> first = pool.submit(() -> orders.hear(ready));
                assertThrows(TimeoutException.class, () -> first.get(500, TimeUnit.MILLISECONDS));
                Future<?> second = pool.submit(() -> orders.hear(collected));
                assertThrows(TimeoutException.class, () -> second.get(500, TimeUnit.MILLISECONDS));
                return List.of(first, second);
            });
            for (Future<?> copy : copies) {
                copy.get(10, TimeUnit.SECONDS);
            }
        }
        assertEquals("stopped null", state(Kind.READY));
        assertEquals("waiting null", state(Kind.REVIEW));
    }
```

I broke 18 rules on purpose, to see if a test notices. Five slipped through at first. The worst one was: "don't wait for Kafka's answer". Everything was green, and events could be lost! The two tests above are from that day.

## Trying it
<!-- bite: 0f9b65c3-83ad-518c-825e-8af7e705262e -->

Start Kafka, and then both programs with it:

```bash
EVENT_BUS=kafka java -jar target/mama-put-0.0.1-SNAPSHOT.jar --spring.profiles.active=postgres,worker
```

```bash
EVENT_BUS=kafka java -jar notifications/target/notifications-0.0.1-SNAPSHOT.jar
```

Pay for an order, and look at the group:

```bash
bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group notifications
```

You see six lines, one for each partition. `LAG` is the most important number: how many events are waiting there. If it grows and grows, somebody is stuck.

I tried this with two copies of `notifications`:

1. **They share the work.** Each of the six partitions had its own thread, and 3,000 events went through both copies in 14 seconds.
2. **One copy is killed in the middle.** Nothing was lost, but its partitions stood still for 47 seconds. Kafka waits 45 seconds before it believes that somebody is dead. If you stop a copy normally, it says goodbye, and this doesn't happen.
3. **One broken event among 60 orders.** 50 orders noticed nothing. 9 others were behind it in the same partition, and they waited 16 seconds. That's what order costs!

## Your project so far
<!-- bite: 917ac20b-0bd3-5478-a4db-f34cfd363de7 -->

```text
mama-put/
├── DECISIONS.md                              ← new: Redis stays, and why
├── src/main/java/…/events/KafkaBus.java      ← new: the key is the order
└── notifications/src/main/
    ├── java/…/events/TopicListener.java      ← new: six threads, one per partition
    ├── java/…/events/Topics.java             ← new: five tries, then put aside
    ├── java/…/messages/Messages.java         ← isLatest
    ├── java/…/messages/OrderMessages.java    ← too old? Do nothing. All in one transaction
    └── resources/db/migration/V004__latest_news.sql
```

## Common pitfalls
<!-- bite: 26c5dbd4-852a-5ad7-9e2a-8ba3487fb926 -->

1. **No key.** Everything works, all tests on your laptop are green, and the order is gone as soon as there are two partitions.
2. **One word as the key for everybody.** Then all events are in one partition, and five threads sleep.
3. **More threads than partitions.** The seventh thread gets nothing to do.
4. **Trying again for ever.** One broken event, and a sixth of your customers hears nothing any more.
5. **"We use Kafka, because the big ones use it."** They have thousands of events each second, and people who look after it at night.

## Check your understanding
<!-- bite: 3ab39ed9-af24-5df4-b42d-175bb28f2505 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e2b29093" -->
   Our topic has six partitions. We start four copies of `notifications`, and each has six threads. How many threads have work?

   - [ ] 4
   - [x] 6
   - [ ] 18
   - [ ] 24

   <details><summary>Answer</summary>

   A partition is read by only one thread of a group. So six threads work, and 18 wait.

   </details>

2. <!-- q: open id="c444a46e" -->
   `order.paid` of order 42 fails for 15 seconds. Order 48 is in the same partition, and order 51 is in another one. What does each customer notice?

   <details><summary>Answer</summary>

   Order 48 waits up to 15 seconds, although nothing is wrong with it. Order 51 notices nothing. Order 42 gets its receipt late, or it lands in the dead topic, where a person must look.

   </details>

3. <!-- q: mcq id="f9e4f24a" -->
   We take away `earliest`. Mama starts Kafka and the app in the morning, and `notifications` for the first time ever at noon. What happens to the receipts of the morning?

   - [ ] They come at noon
   - [ ] They come twice
   - [ ] Kafka says that there's an error
   - [x] They never come, and nobody tells us

   <details><summary>Answer</summary>

   A new group starts at `latest`. The events are still in Kafka, but nobody reads them.

   </details>

4. <!-- q: exact id="e92cb989" answer="15" -->
   An event fails each time. We try at once, and then after 1, 2, 4 and 8 more seconds. How many seconds after the first try is the last one? Write only the number.

   <details><summary>Answer</summary>

   1 + 2 + 4 + 8 = 15.

   </details>

## Practice
<!-- bite: 09278faa-db37-51d3-92aa-6bf3b16fade2 -->

1. Change the key to `customerId`. What is better now, and what is worse, if one school orders 300 plates for its pupils?
2. Stop Kafka while the app runs. Pay for an order, wait a minute, and start Kafka again. Where was the event?
3. Write a decision of your own into `DECISIONS.md`: why does Mama Put have two programs, and when would that be wrong?

**Done when** all events of an order are in one partition, a late `order.ready` brings no text with any of the three buses, and `DECISIONS.md` says why we use Redis.

## Before moving on
<!-- bite: 0c4230b7-15de-5f7b-a071-fe7570db50df -->

Three brokers, and at the end we stay where we were. Was it for nothing? No! We found a real bug on the way, and we fixed it in our own code, where it helps with every bus. And now we know when to change our mind.

All of this was about news that may come later. But some questions need an answer now, like "what's Bayo's phone number?". `notifications` asks the app for it. And what if the app doesn't answer?

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/069-calling-services-safely-1|Calling Other Services Safely 1]]. How long do we wait, and how often do we ask again?

## Related
<!-- bite: 0a7b8cfa-945f-5c31-808c-e75b59547ee4 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/067a-message-brokers-2|Previous: Message Brokers 2]]
- [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]
- [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|The same lesson in Express]]

## About this lesson
<!-- bite: 6f8c98d8-40a9-4388-aafd-d3b88b2761c4 -->

- **Run:** 2026-12-26, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6, Valkey and Kafka 4.4.0. 362 tests in the app and 68 in `notifications` pass, and the checks against the running programs too. Tried with real pauses: 3,000 events through two copies, one copy killed, one broken event. Not tried: several Kafka servers, `--reset-offsets`, and Azure Service Bus.
- **Level:** Advanced. Lesson 68, part 3 of 3 on message brokers, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers topics, partitions and keys, what order costs, late events, Azure Service Bus compared, and writing down a decision.
