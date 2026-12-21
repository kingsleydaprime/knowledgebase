---
id: 2e7ea40e-1bee-43d5-8607-58ca6301d364
---

# Messaging with RabbitMQ

**RabbitMQ is a message broker that decouples producers from consumers through queues, so each side runs at its own pace and unacknowledged work survives a crash.**

## Before you start
<!-- bite: 8c833717-1be0-452c-9514-e5be55400209 -->

You need [[languages/01-java/02-jvm-and-concurrency/02-concurrency|02 — Concurrency]] for the threads underneath: `basicConsume` callbacks, the scheduler that flushes partial batches, and why a non-blocking consume can let the JVM exit underneath live work. You need [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|01 — JDBC & Data Modeling]] for what the consumer writes to. The delivery mechanics below are modelled twice — in the diagram script and in a fake broker written in plain Java and run with `javac` — because the toolchain verdict is: no `rabbitmq-server` binary on PATH, no RabbitMQ client jar in the local Gradle cache, so no Java AMQP flow could run (the broker image present locally is dealt with honestly in Where we stopped).

After this lesson you will be able to:

1. Trace a message through publish, unacked delivery, ack, nack-to-DLQ, and crash redelivery — counts from the fake-broker run, labelled modelled.
2. Choose ack, nack-without-requeue, or nack-with-requeue correctly, and say why requeueing a permanently bad message is a poison-pill loop.
3. Size prefetch (`basicQos`) and double buffering from batch arithmetic, and scale consumers until the database, not the broker, is the limit.

Study route: core concepts and the fragments, DLQs and ack semantics, the fake-broker run (Worked example 1) and its picture, then backpressure and competing consumers.

## What a message broker is
<!-- bite: 5dcf96ce-8cb3-441a-92e2-3eb433ad0a10 -->

Why put something between the part that makes work and the part that does it? Because they run at different speeds. A broker holds the work in a queue, so a fast producer never waits on a slow consumer, and each message stays in the queue until a consumer says it's done.

## Core concepts
<!-- bite: dafadd15-7153-4a5a-86cf-30cac9ccfeec -->

The last lesson refused the ORM for bulk work and wrote SQL by hand. But even hand-written SQL has a pacing problem: a producer streaming a huge file at full speed and a consumer writing to a database at its own speed are two different tempos in one process. What decouples them? RabbitMQ is a **message broker** — it decouples producers from consumers so each can run at its own pace:

```text
[File] → [Producer] → [Queue] → [Consumer] → [MySQL]
```

The producer never waits on the database; the consumer never waits on the file. If the consumer crashes, unacked messages stay in the queue — nothing is lost.

## Think of it like this
<!-- bite: ffc8e753-9891-4c96-90e4-88175cd17419 -->

Think of the broker as a post room between two offices that keep different hours. Your office (the producer) drops sealed envelopes in the pigeonholes whenever work appears — it does not wait for the other office to open its envelopes. Their office (the consumer) works through its pigeonhole at its own pace, and only signs the receipt once an envelope's contents are safely filed. If their office burns down mid-shift, the unsigned envelopes are still in the pigeonholes in the morning.

**Where the analogy stops working.** Signatures here are not courtesy: an unacked message is *redelivered*, possibly to a different consumer, possibly twice — delivery is at-least-once, never exactly-once. And a misfiled envelope (bad data) does not get quietly shelved: nack it wrong and it either vanishes (acked-and-discarded) or returns to the front of the queue forever (requeue), blocking everyone behind it.

## Where we stopped
<!-- bite: 8e11ae5c-40ea-4c40-9864-8fc9f0d54ad5 -->

**Source:** `record-id-generator-java/learning/05-rabbitmq-messaging.md` (condensed — the full version includes a real production debugging narrative worth reading in the original for the diagnostic process itself). This lesson is project-grounded: the DLQ wiring, the prefetch sizing and the competing-consumers shape below are the record-id-generator pipeline's own, preserved. No project tree appears, because the lesson prints broker fragments and runs a scratch fake broker (`FakeBrokerCheck`), not project files — the spine is the pipeline the Source line names, carried in the text. Run status, with one correction to the brief this conversion was given: the brief expected no broker at all, but the check found `rabbitmq:4-alpine` **present** in the local image store, and a labelled scratch container from it (`docker run -d --rm --name javab5-rmq -e RABBITMQ_DEFAULT_USER=demo -e RABBITMQ_DEFAULT_PASS=demo -p 127.0.0.1:55672:5672 rabbitmq:4-alpine`) answered `rabbitmq-diagnostics ping` with "Ping succeeded" before being removed. A running broker image is not a Java AMQP flow: `which rabbitmq-server` finds no server binary and the bounded cache search found no `com.rabbitmq` client jar, so the producer/consumer spellings are labelled fragments, the mechanics are modelled in Python and in the plain-Java fake broker, and **no DLQ, redelivery or backpressure behaviour is claimed observed from a broker** anywhere below.

## Terms used in messaging
<!-- bite: ae794d02-80c0-422a-b78d-ef58f82af9ae -->

1. **Broker**: The server (RabbitMQ here) that holds queues and moves messages between producers and consumers that never talk to each other directly.
2. **Producer / consumer**: The side that publishes messages to a queue, and the side that receives and processes them. Either can run, stop and restart independently.
3. **Ack / nack**: The consumer's receipt. **Ack** confirms processing and deletes the message. **Nack** rejects it — with requeue false it goes to the dead-letter exchange (or vanishes), with requeue true it returns to the front of the queue for redelivery.
4. **Redelivery**: A message whose consumer died (or nacked with requeue) being delivered again, possibly to a different consumer. Redelivery is why delivery is **at-least-once**: the same message can arrive twice, never zero times after a crash mid-flight.
5. **Dead Letter Queue (DLQ)**: A second queue that failed messages route to instead of being discarded, so they can be inspected and replayed after the cause is fixed.

## Terms used in messaging: continued
<!-- bite: bd8126c3-08cc-40ea-a13e-cd996577419d -->

6. **Prefetch (`basicQos`)**: The maximum number of unacked messages the broker will deliver to a consumer at once. It is the consumer's intake valve — its backpressure lever.
7. **Competing consumers**: Several consumers attached to one queue, with the broker round-robining each message to exactly one of them. Scaling out is adding consumers, not coordinating them.
8. **Poison pill**: A message that can never succeed (bad data, a broken parser) nacked with `requeue=true` forever — redelivered at full speed, blocking every message behind it.

**Done when** each term can be pointed at in the fake-broker trace below — ack, DLQ and redelivery are all printed there, over fakes.

## Core concepts: the producer and consumer, as fragments
<!-- bite: 512a9cc5-bb16-4076-ae2d-ef084f90d1cf -->

Labelled fragments (no AMQP client jar on this machine — see Where we stopped):

```java
// Producer
channel.queueDeclare("record.queue", true, false, false, null);   // durable=true survives a broker restart
channel.basicPublish("", "record.queue", null, message.getBytes());

// Consumer
channel.basicConsume("record.queue", false, (tag, delivery) -> {
    // process...
    channel.basicAck(delivery.getEnvelope().getDeliveryTag(), false);
}, tag -> {});
```

`basicConsume` is **non-blocking** — it registers the callback and returns immediately; the callback fires later on RabbitMQ's own internal thread pool. See [[languages/01-java/02-jvm-and-concurrency/02-concurrency]] for why this matters for JVM shutdown behavior: a `main` thread that returns right after registering a callback can exit the JVM underneath consumers whose executors have not spawned a non-daemon thread yet.

## Dead Letter Queues
<!-- bite: 955574d0-a6c7-47d2-9beb-d28142f2d429 -->

Acking a message on failure (`basicAck` inside a `catch` block) permanently discards it from the queue — it may still be logged to a database, but it can never be replayed from RabbitMQ. A **Dead Letter Queue (DLQ)** is a second queue that failed messages route to instead. Wire it at declare time (labelled fragment):

```java
Map<String, Object> args = new HashMap<>();
args.put("x-dead-letter-exchange", "");
args.put("x-dead-letter-routing-key", "record.queue.dlq");
channel.queueDeclare("record.queue", true, false, false, args);
```

```java
} catch (Exception e) {
    logError(e, line);
    channel.basicNack(delivery.getEnvelope().getDeliveryTag(), false, false);  // false, false → DLQ, not requeue
}
```

| | `basicAck` | `basicNack(..., false)` | `basicNack(..., true)` |
|---|---|---|---|
| Fate | Deleted from queue | Sent to DLQ | Put back at front of queue |
| Use when | Processed successfully | Failed, don't retry | Failed, retry immediately |

## Dead Letter Queues: the poison pill
<!-- bite: e49fe4bc-f529-4e64-98f4-dd2e391e64d6 -->

**`requeue=true` is dangerous for permanent failures** — a message that always fails (bad data, a broken parser) requeues forever at full speed, blocking every other message behind it (a "poison pill" loop). Reserve `requeue=true` for genuinely transient failures (a momentarily unreachable DB); use the DLQ for anything that will never succeed by retrying alone. Once fixed, RabbitMQ's **Shovel plugin** can move messages from the DLQ back to the main queue for replay. Worked example 1's fake broker demonstrates the loop shape directly: the same message, delivered again and again, never advancing the queue.

## Worked example 1: a fake broker, run with javac
<!-- bite: 5d9079e0-a3a8-4ef9-b281-9ac4a6a634d6 -->

**Step 1** — save as `FakeBrokerCheck.java` and run it. This is a fake broker in plain Java modelling the *mechanics* — queue, unacked holding, ack, nack-to-DLQ, crash redelivery, poison loop — not AMQP and not a real broker. Four messages published; ack the first; nack the bad one without requeue; crash a consumer holding the third; then loop the requeue-true mistake on purpose, capped, and count deliveries. Predict the queue sizes at each line.

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;

public class FakeBrokerCheck {
    record Message(long tag, String body) {}

    static class FakeBroker {
        private final Deque<Message> queue = new ArrayDeque<>();
        private final List<Message> dlq = new ArrayList<>();
        private final List<Message> unacked = new ArrayList<>();
        private long nextTag = 1;

        void publish(String body) {
            queue.addLast(new Message(nextTag++, body));
        }

        Message poll() {
            Message m = queue.pollFirst();
            if (m != null) unacked.add(m);
            return m;
        }

        void ack(Message m) { unacked.remove(m); }

        void nack(Message m, boolean requeue) {
            unacked.remove(m);
            if (requeue) queue.addFirst(m);
            else dlq.add(m);
        }

        void consumerCrash() {
            for (Message m : unacked) queue.addFirst(m);
            unacked.clear();
        }

        int queueSize() { return queue.size(); }
        int dlqSize() { return dlq.size(); }
        int unackedSize() { return unacked.size(); }
        List<Message> dlq() { return List.copyOf(dlq); }
    }

    public static void main(String[] args) {
        FakeBroker broker = new FakeBroker();
        broker.publish("row-1");
        broker.publish("bad-row");
        broker.publish("row-2");
        broker.publish("row-3");
        System.out.println("published 4, queue=" + broker.queueSize());

        Message m1 = broker.poll();
        broker.ack(m1);
        System.out.println("acked " + m1.body() + ", queue=" + broker.queueSize() + " unacked=" + broker.unackedSize());

        Message bad = broker.poll();
        broker.nack(bad, false);
        System.out.println("nacked " + bad.body() + " requeue=false, queue=" + broker.queueSize() + " dlq=" + broker.dlqSize() + " " + broker.dlq());

        Message m4 = broker.poll();
        broker.consumerCrash();
        System.out.println("consumer crashed holding " + m4.body() + ", redelivered: queue=" + broker.queueSize() + " unacked=" + broker.unackedSize());
        Message again = broker.poll();
        System.out.println("next consumer got " + again.body() + " (tag " + again.tag() + ", redelivery)");
        broker.ack(again);

        int deliveries = 0;
        Message m;
        while ((m = broker.poll()) != null) {
            deliveries++;
            broker.nack(m, true);
            Message retry = broker.poll();
            deliveries++;
            broker.nack(retry, true);
            break;
        }
        System.out.println("poison loop demo: same message delivered " + deliveries + " times in a row when requeue=true and it can never succeed");
    }
}
```

## Worked example 1: what it printed
<!-- bite: ae4ef319-7955-4faf-86f2-406f1edbe891 -->

It printed `published 4, queue=4`; `acked row-1, queue=3 unacked=0` — the ack deleted the message and emptied the unacked holding. `nacked bad-row requeue=false, queue=2 dlq=1 [Message[tag=2, body=bad-row]]` — the bad row survived as a DLQ entry instead of vanishing, still replayable. `consumer crashed holding row-2, redelivered: queue=2 unacked=0` then `next consumer got row-2 (tag 3, redelivery)` — the crash returned the unacked message, unacked count dropped to $0$, and the next poll got the *same* message with its original tag: at-least-once delivery, printed. Finally `poison loop demo: same message delivered 2 times in a row when requeue=true and it can never succeed` — capped by the demo's `break`; uncapped, that loop never advances past the poison message.

**Done when** your run shows queue counts $4 \to 3 \to 2$, DLQ size $1$ holding `bad-row`, the redelivered `row-2`, and the capped poison count $2$.

## Seeing the queue lifecycle
<!-- bite: 2b09a3f2-9b8e-4c10-a83c-12ab26e0e8fc -->

The lifecycle modelled in one picture. The Python model in the diagram script asserts the same counts the Java fake printed; the broker spellings stay fragments.

![Queue lifecycle modelled from the fake broker run: publishing four messages fills the queue, acking row-1 deletes it leaving unacked at 0, nacking bad-row without requeue puts one message in the dead letter queue, a crashed consumer holding row-2 has that same message redelivered to the next consumer, and nacking with requeue true loops a message that can never succeed](images/java-queue-lifecycle.svg)

## Backpressure, prefetch, and flushing
<!-- bite: f07b16a2-f954-4846-9772-2d1df898c47a -->

**Backpressure** stops a fast producer from overwhelming a slow consumer. `basicQos(n)` is the primary consumer-side lever — "deliver at most n unacked messages to me at once":

```java
channel.basicQos(500);
```

Once the consumer's 500 unacked messages are all acked, RabbitMQ delivers the next batch — the consumer controls its own intake regardless of how fast the producer publishes. (Note: Java's AMQP client blocks internally inside `basicPublish()` when the broker applies its own backpressure — unlike some other-language clients, there's no separate "drain" event to listen for; the block *is* the backpressure signal.)

**The partial-batch problem**: if a batch only flushes at exactly `BATCH_SIZE`, a file whose row count isn't a clean multiple of the batch size leaves a tail sitting unacked in memory forever, since it will never reach the threshold again. The fix is a timed flush on a separate `ScheduledExecutorService`, flushing whatever's buffered on an interval regardless of size — which is exactly the two-thread-touching-one-list scenario `synchronized` protects in [[languages/01-java/02-jvm-and-concurrency/02-concurrency]].

## Backpressure: double buffering
<!-- bite: 80d35d38-9918-4d58-a7be-38f08f6485ea -->

**Double buffering** — setting prefetch to `2 × BATCH_SIZE` instead of `1 × BATCH_SIZE` lets the consumer receive the *next* batch while the *current* batch's DB flush is still running, eliminating the idle gap where the consumer sits waiting for an insert to finish before it's allowed to receive more messages. The tradeoff is more messages held unacked in memory at once (negligible for small messages), and more re-delivery on a crash if the consumer dies mid-flight. The arithmetic is modelled, asserted in the script: a batch size of $500$ at prefetch $500$ admits $500$ unacked; doubled prefetch admits $2 \times 500 = 1000$, so the next batch can arrive while the current flush runs — and a crash then redelivers up to $1000$ messages instead of $500$, the stated price.

## Competing consumers — horizontal scaling
<!-- bite: 8a96ddba-6bfb-4cfc-a076-40b8a8813a9c -->

RabbitMQ round-robins messages across every active consumer on a queue automatically, with no coordination required between them — this is the **Competing Consumers** pattern:

```java
private static final int NUM_CONSUMERS = 4;   // rule of thumb: CPU core count, minus headroom for other threads
for (int i = 0; i < NUM_CONSUMERS; i++) {
    Thread t = new Thread(() -> new FileConsumer().consume());
    t.start();
}
```

The protocol guarantees a message goes to exactly one consumer, stays unacked until acked, and is redelivered to a *different* consumer if the original crashes mid-batch — this is **at-least-once delivery**, which is why idempotent writes (see [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency]]) matter for any consumer that might see the same message twice. Modelled split, asserted in the script: $8$ messages over $2$ consumers round-robin give $4$ each; the guarantee is the broker's protocol shape from the projects, not an observation from a broker here.

## Competing consumers: what eventually limits scaling
<!-- bite: 182741a2-f913-4c22-9e76-3fd355063c93 -->

**What eventually limits scaling**: not RabbitMQ itself (a single node handles millions of msgs/sec) but the downstream database's concurrent-write capacity — lock contention on shared index pages typically caps useful gains around 4-8 concurrent batch writers against a single MySQL instance; past that, added consumers buy diminishing returns.

## Competing consumers: one connection each
<!-- bite: 77272dd8-85d2-485b-902f-bd251226bcd1 -->

**One connection per consumer, not a shared one**: a RabbitMQ `Connection` has a single reader thread that demultiplexes all AMQP frames for every channel on that connection. Sharing one connection across many consumers funnels all their message delivery through that one reader thread — under load, it becomes the bottleneck. Giving each consumer its own `Connection` (and therefore its own reader thread) lets delivery to all consumers proceed in parallel.

## Seen in the wild
<!-- bite: 3fc7dbc8-124d-460f-8842-13c69bbc214b -->
- record-id-generator — RabbitMQ in production: DLQs, prefetch, consumer scaling
- socioboom — queues and deployment, the same problems on a different stack

## The Java in this lesson
<!-- bite: 9a571e13-c19b-4240-b8b6-da10f13f5bb6 -->

1. **Fake broker, run**: `FakeBrokerCheck` compiled warning-free and printed queue $4 \to 3 \to 2$, ack deleting `row-1` (unacked $0$), nack-to-DLQ holding `bad-row` (DLQ $1$, tag $2$), crash redelivery of `row-2` (tag $3$) to the next consumer, and the capped poison loop delivering twice. Mechanics modelled and run over fakes — not AMQP, not a broker.
2. **Broker image present, client absent**: a scratch `rabbitmq:4-alpine` container answered `rabbitmq-diagnostics ping` ("Ping succeeded") and was removed; `which rabbitmq-server` found nothing and no `com.rabbitmq` jar exists in the cache, so every `channel.*` spelling is a labelled fragment and no broker behaviour is claimed observed.
3. **Counts, modelled**: prefetch $500$, double-buffered $1000$ ($2 \times 500$), competing-consumer split $8$ messages over $2$ consumers as $4$ each — asserted in `scripts/diagrams/java_course.py`.

## Common pitfalls and traps
<!-- bite: 893fadcc-d551-4517-985d-9e21a19baff2 -->

1. **Acking inside the catch block.** The failure is logged and the message is gone forever — no DLQ, no replay. Nack without requeue if you want the corpse kept.
2. **`requeue=true` on permanent failures.** The poison loop: full-speed redelivery of a message that can never succeed, starving everything behind it. Requeue is for transient failures only.
3. **No timed flush.** A tail below `BATCH_SIZE` sits unacked in memory forever; the scheduler flush is not optional decoration.
4. **Prefetch sized at exactly one batch.** The consumer idles through every DB flush waiting for the next delivery window; double buffering buys the overlap at a doubled crash-redelivery bill.

## Common pitfalls and traps: continued
<!-- bite: dcbe77b9-0321-4b92-9c18-1cb3e411999a -->

5. **One shared connection for many consumers.** A single reader thread demultiplexes every channel's frames; under load the connection becomes the bottleneck no consumer count can fix.
6. **Assuming exactly-once.** Delivery is at-least-once by protocol: a crash after processing but before ack redelivers. Consumers need idempotent writes — the next lesson.

## Check your understanding
<!-- bite: 0ed6050f-8298-4c07-805d-755eb1642037 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cea0cb20" -->
   A consumer catches an exception, logs it, and calls `basicAck`. What is the message's fate, in this lesson's terms?

   - [ ] It goes to the DLQ because the catch block ran
   - [x] It is permanently discarded — ack on failure can never be replayed from RabbitMQ
   - [ ] It is redelivered to another consumer

   <details><summary>Answer</summary>

   Permanently discarded. Ack means "processed successfully" and deletes the message; doing it in a catch block throws the evidence away. The DLQ route is `basicNack(..., false)`, which the fake broker modelled holding `bad-row` at DLQ size $1$.

   </details>

2. <!-- q: gap id="6b39f145" answers="dead letter|DLQ" -->
   A failed message nacked with `requeue=false` routes to the ___ queue, where it can be inspected and replayed after the fix.

   <details><summary>Answer</summary>

   Dead letter (DLQ). Wired at declare time with `x-dead-letter-exchange` and `x-dead-letter-routing-key`; once the cause is fixed, the Shovel plugin can move messages back to the main queue for replay.

   </details>

3. <!-- q: exact id="f5398bef" answer="1" -->
   In the fake-broker run, after nacking `bad-row` with requeue false, type the DLQ size printed.

   <details><summary>Answer</summary>

   $1$. One step at a time: four published, one acked and deleted, the bad row nacked to the DLQ — DLQ holds exactly that one message, $\mathbf{1}$, printed as `dlq=1 [Message[tag=2, body=bad-row]]`.

   </details>

4. <!-- q: open id="fc116dc0" -->
   A message with malformed data fails every parse attempt. A colleague nacks it with `requeue=true` "so it gets another chance". Explain what actually happens and what the correct disposition is.

   <details><summary>Answer</summary>

   Model answer: it loops forever at full speed — the poison pill. Each redelivery fails identically, returns to the front of the queue, and blocks every message behind it, while burning a consumer doing nothing. Requeue is reserved for genuinely transient failures (a momentarily unreachable DB). Permanent failures go to the DLQ via `basicNack(..., false)`, to be replayed after the parser or data is fixed.

   </details>

5. <!-- q: mcq id="7c47bfa0" -->
   Why does sharing one RabbitMQ `Connection` across many consumers hurt under load?

   - [ ] Connections are limited to one consumer by the protocol
   - [x] One reader thread demultiplexes all AMQP frames for every channel on that connection, funnelling delivery through a single thread
   - [ ] Each consumer needs its own queue

   <details><summary>Answer</summary>

   The single reader thread is the funnel. One connection, many consumers: all delivery serialises through that demultiplexing thread. One connection per consumer gives each its own reader thread and parallel delivery.

   </details>

6. <!-- q: open id="bc6567c6" -->
   A consumer processes a message, writes it to the database, then crashes before acking. State the delivery guarantee this creates and the consumer-side requirement it imposes.

   <details><summary>Answer</summary>

   Model answer: at-least-once delivery. The unacked message is redelivered — possibly to a different consumer — so the same work happens twice. The requirement: the write path must be idempotent, so the second delivery is a no-op duplicate rather than a double-apply. That design is the next lesson, [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]].

   </details>

## Check your understanding: worked problems
<!-- bite: 855d37c3-6146-4283-afee-ec68c6977688 -->

1. <!-- q: exact id="5291ea7c" answer="1000" -->
   `BATCH_SIZE` is $500$ and prefetch is set for double buffering. Type the prefetch value.

   <details><summary>Answer</summary>

   $1000$. One step at a time: double buffering sets prefetch to $2 \times$ `BATCH_SIZE`; $2 \times 500 = \mathbf{1000}$ unacked admitted at once, so the next batch can arrive while the current flush runs.

   </details>

2. <!-- q: exact id="bf9bcb41" answer="4" -->
   $12$ messages are round-robined across $3$ competing consumers. Type how many messages each consumer receives (modelled split).

   <details><summary>Answer</summary>

   $4$. One step at a time: round-robin deals messages one at a time in rotation; $12 / 3 = \mathbf{4}$ each — the same arithmetic as the modelled $8$ over $2$ giving $4$ each.

   </details>

3. <!-- q: mcq id="d55cee57" -->
   A file has $10{,}050$ rows and batches flush only at exactly $500$. What happens to the last $50$ rows without a timed flush?

   - [ ] They flush early because the broker forces it
   - [x] They sit buffered and unacked forever, never reaching the threshold again
   - [ ] They are acked automatically at end of file

   <details><summary>Answer</summary>

   They sit unacked forever. $10050 = 20 \times 500 + 50$: twenty full batches flush, the $50$-row tail can never trigger another size-based flush. The scheduled timed flush exists precisely for this remainder.

   </details>

4. <!-- q: open id="3250ad39" -->
   Scaling from $4$ to $16$ consumers against one MySQL instance gains almost nothing in the original pipeline. State the modelled limit and the mechanism, from this lesson.

   <details><summary>Answer</summary>

   Model answer: the database's concurrent-write capacity, typically capping useful gains around $4$–$8$ concurrent batch writers. Lock contention on shared index pages serialises the writers downstream, so added consumers queue on the database instead of processing faster — the broker (millions of messages per second on a single node, as the original notes put it) is not the limit.

   </details>

## Practice, not just theory
<!-- bite: bf1da4aa-549f-43d7-adc6-82afc504fdc6 -->

1. Extend `FakeBrokerCheck` into `FakeBrokerV2Check`: publish $10$ messages, ack $6$, nack $1$ to the DLQ, crash holding $2$, and print the final queue, unacked and DLQ sizes with your predicted numbers stated in a comment first.
2. Model the prefetch window: with batch size $250$ at single and double buffering, print both unacked ceilings and the crash-redelivery exposure of each.
3. Write the timed-flush tail as a plain-Java sketch over fakes: a $1{,}050$-row stream, batches of $500$ by size, then a timer flush of the remainder — print flushed batch sizes $500, 500, 50$.

**Done when** your v2 trace matches your predicted sizes, both prefetch ceilings are printed ($250$ and $500$), and the tail flush shows the $50$-row remainder leaving the buffer.

## Tradeoffs, limits and extensions
<!-- bite: 6d469f9a-101e-4336-9e74-727fa1dbfa43 -->

Run over fakes: publish/ack/nack/DLQ/crash-redelivery/poison-loop counts from `FakeBrokerCheck`, and the identical Python model asserted in the diagram script. Observed from a real container: only that the `rabbitmq:4-alpine` image starts and answers `rabbitmq-diagnostics ping` — no AMQP message ever flowed, because no client jar or server binary was available (verdicts in Where we stopped and About). Labelled fragments: every `channel.*` spelling, the DLQ declare arguments, `basicQos`, and the competing-consumer thread loop. Modelled arithmetic: prefetch ceilings, double-buffering exposure, round-robin splits. The originals' claims kept as claims: a single node handling millions of messages per second, and the $4$–$8$ concurrent-writer database cap. The tradeoffs are the originals': higher prefetch buys overlap at the price of crash redelivery; DLQ keeps failures replayable at the price of a second queue to operate; more consumers buy throughput until the database's index locks say stop.

## Before moving on
<!-- bite: 059c99c9-fbe1-4573-ab62-cf7dab089dd4 -->

Messages now flow, fail into a DLQ, redeliver after crashes, and scale across consumers — which means the same message, and the same source record, can absolutely be processed twice. The broker's at-least-once promise is only half a contract; the consumer's half is making the second processing harmless.

**Next:** [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|02 — ID Generation & Idempotency]] (section 06 — Applied Systems).

## Related
<!-- bite: 4af4d7a9-16f7-4f35-a9e9-6497b94d244c -->
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — the threading model underneath consumer scaling
- [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]] — why at-least-once delivery needs an idempotent write path
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — what happens on the database side once messages are flowing

## About this lesson
<!-- bite: 39024117-3950-4e01-a1a8-298a13bff41e -->

- **Source:** `record-id-generator-java/learning/05-rabbitmq-messaging.md` (condensed — the full version includes a real production debugging narrative worth reading in the original for the diagnostic process itself).
- **Run-verified:** `FakeBrokerCheck` compiled with `javac -Xlint:all -d out` and run (queue $4 \to 3 \to 2$; ack deletes `row-1`; DLQ $= 1$ holding `bad-row`; crash redelivers `row-2` tag $3$; capped poison loop $= 2$ deliveries) — a fake broker modelling the mechanics, labelled as such. Broker check: one scratch `rabbitmq:4-alpine` container (`docker run -d --rm --name javab5-rmq -e RABBITMQ_DEFAULT_USER=demo -e RABBITMQ_DEFAULT_PASS=demo -p 127.0.0.1:55672:5672 rabbitmq:4-alpine`, removed after) answered `rabbitmq-diagnostics ping` → "Ping succeeded"; that verifies the image starts, nothing about AMQP flows. The picture's counts are asserted by `scripts/diagrams/java_course.py` from the model.
- **Modelled, not observed:** prefetch ceilings ($500$, doubled $1000$), round-robin splits ($8$ over $2$ as $4$ each), double-buffering exposure. Toolchain verdicts, searched boundedly in `~/.gradle/caches/modules-2/files-2.1/`: no `com.rabbitmq` client jar; `which rabbitmq-server` finds no server binary (only `spring-amqp-bom` POMs among the AMQP artefacts). This corrects the batch brief's expectation of "no rabbitmq image": `rabbitmq:4-alpine` **is** present locally and the daemon answers — the missing half is the Java client, so the flows stay modelled.
- **Fragments, not run:** `queueDeclare`, `basicPublish`, `basicConsume`, DLQ declare arguments, `basicNack`, `basicQos`, the consumer-spawning loop. Original-project claims kept labelled: millions of messages/sec per single node; the $4$–$8$ concurrent batch-writer cap against one MySQL instance.
- **Level:** Advanced (project-grounded production shapes). **Covers:** broker decoupling, durable queues, ack/nack/requeue semantics with the poison-pill failure, DLQ wiring and replay, prefetch backpressure with the partial-batch tail and double buffering, competing consumers with one-connection-each scaling and the database-side limit — mechanics modelled and run over fakes, spellings as labelled fragments.
