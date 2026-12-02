---
id: d79df5ad-a76f-4bd4-b3cc-5fdc1be45528
---

# Kafka 1: A Log Split Into Partitions

**Kafka stores messages as a log that is only ever added to, split into partitions; reading a message doesn't remove it, and messages with the same key always land in the same partition, in order.**

## What Kafka is
<!-- bite: c7a9d51b-c324-479f-ba69-3a48783fa51a -->

RabbitMQ is a post office: a message waits in a queue until one consumer takes it, and then it's gone. **Kafka** is a record book. Every message is written at the end of a **log** and stays there for as long as the topic keeps data (7 days by default), whoever has read it.

That changes what it's good for. Many services can read the same messages, each at its own pace, keeping its own place in the log. A new service can start from the beginning and catch up on last week. And because the log is just appended to and read in order, Kafka handles very high volumes: hundreds of thousands of messages a second on modest machines.

To spread that load, a **topic** is split into **partitions**, separate logs that can live on different machines. This lesson writes Mama Put's order events to a topic with three partitions and looks at where each event lands, why one customer's events stay in order, and what "reading" means when nothing is removed.

## Before you start
<!-- bite: 21084318-37ec-42da-b782-bb7bfca2bb08 -->

You should have finished [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]]. The [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]] lesson in Architecture explains the partitioned log in general; here we use a real one.

After this lesson you will be able to:

1. Describe a topic, a partition and an offset.
2. Explain how a message's key picks its partition, and why that keeps one customer's events in order.
3. Say what happens to ordering without a key.
4. Explain why two consumer groups can both read every message.

## Where we stopped
<!-- bite: 09a89f27-840c-4738-99ab-9f8b1d6e8a12 -->

`jobs/` talks to RabbitMQ through `rabbit.ts` and `reliable.ts`. Today we add `events.ts`, which publishes order events to Kafka and reads them back. The lab starts a throwaway single-node Kafka 4.1 in a container (`labs/shared/with-kafka.sh`).

## Think of it like this
<!-- bite: b50f5501-98fd-4bcc-822a-4930a08243ba -->

Mama Put keeps three exercise books for orders, because one would fill too fast and only one person could write in it at a time. Every order for Ada goes in the same book, always, so Ada's orders read in the order she made them.

Nobody tears pages out. The kitchen reads the books with a bookmark in each, and the accountant reads the same books with her own bookmarks, at the end of the day. Neither one's reading affects the other.

**Where the picture stops working.** Mama Put decides which book by looking at the name. Kafka works it out from a hash of the key, so which book Ada lands in is fixed but not chosen, and the books can end up unevenly full.

## Terms used in this lesson
<!-- bite: 963d9c9d-1d85-4a94-9563-8405e578a320 -->

1. **Topic**: This is a named stream of messages, such as `orders`. Producers write to it and consumers read from it.
2. **Partition**: This is one of the separate logs a topic is split into. Each message goes into exactly one partition.
3. **Offset**: This is a message's position in its partition: 0, 1, 2 and so on, never reused. A consumer's place in a partition is just an offset.
4. **Key**: This is an optional value sent with a message, here the customer's phone. Messages with the same key go to the same partition.
5. **Consumer group**: This is a name shared by consumers reading a topic together. Each group keeps its own offsets, so groups don't affect each other.
6. **Producer**: This is Kafka's word for a publisher.

## Step 1: the code
<!-- bite: 039409a6-10aa-4b96-9139-3162d0f0c03d -->

In `jobs/`, install the client with `npm install kafkajs@2.2.4`, and create `events.ts`:

```ts
import { Kafka, Partitioners, logLevel, type Producer } from "kafkajs";

export type OrderEvent = { phone: string; seq: number; type: string; kobo: number };
export type Read = { partition: number; offset: number; event: OrderEvent };

export const connect = (brokers: string[]) =>
  new Kafka({ clientId: "mama-put", brokers, logLevel: logLevel.NOTHING });

// The producer uses Kafka's standard partitioner, the same as Java's: a message's key is hashed (murmur2), and
// the hash modulo the number of partitions picks the partition. A message with no key goes to the next partition
// in turn instead.
export async function producer(kafka: Kafka): Promise<Producer> {
  const p = kafka.producer({ createPartitioner: Partitioners.DefaultPartitioner });
  await p.connect();
  return p;
}

// Keyed by phone, every event of one customer goes to the same partition, in the order it was sent.
export async function publish(p: Producer, topic: string, events: OrderEvent[], keyed: boolean) {
  await p.send({
    topic,
    messages: events.map((e) => ({ key: keyed ? e.phone : null, value: JSON.stringify(e) })),
  });
}

// Read the whole topic from the start, as a new consumer group, until `count` events have arrived.
// Reading doesn't remove anything: another group, or this one again, can read the same events.
export async function readAll(kafka: Kafka, topic: string, groupId: string, count: number): Promise<Read[]> {
  const consumer = kafka.consumer({ groupId });
  await consumer.connect();
  await consumer.subscribe({ topic, fromBeginning: true });
  const got: Read[] = [];
  await new Promise<void>((done) => {
    consumer.run({
      eachMessage: async ({ partition, message }) => {
        got.push({ partition, offset: Number(message.offset), event: JSON.parse(message.value!.toString()) });
        if (got.length === count) done();
      },
    });
  });
  await consumer.disconnect();
  return got;
}
```

kafkajs is written in plain JavaScript, so it installs without compiling anything. It's no longer maintained; Confluent's `@confluentinc/kafka-javascript` offers a near-identical API on top of the C library, and is the one to choose for production.

**Done when** `events.ts` exists.

## Step 2: 300 events, keyed by phone
<!-- bite: 3d60afad-3b93-4114-b5f1-af39092f9d74 -->

Create a topic `orders` with 3 partitions (`admin.createTopics`). Make 25 customers' events, 12 each (seq 1 to 12), in the order they'd happen: everyone's first event, then everyone's second, and so on. Publish all 300 keyed by phone, then read them back with `readAll`. For each customer, check which partitions their events are in and whether the seqs come out 1 to 12. Count the events per partition.

<details><summary>What you should see</summary>

Every customer's 12 events should be in one partition, with seqs 1 to 12 in offset order. The partitions should hold 120, 120 and 60 events: murmur2 puts 10 of the 25 phones in partition 0, 10 in partition 1 and only 5 in partition 2.

</details>

## Keys and partitions, drawn
<!-- bite: 8f9a79a9-3391-4d3b-8249-d395dba5bec1 -->

![25 phones hashed with murmur2 into 3 partitions: 10, 10 and 5 customers, so 120, 120 and 60 events](../../images/bq-partitions.svg)

The split is uneven because a hash spreads keys evenly only on average, and 25 keys is few. With thousands of customers it evens out, unless one key is huge: a corporate account with a tenth of all orders makes its partition a tenth of the topic whatever you do, the same hot-key problem as [[backend/06-data-modelling/09-sharding-1/index|sharding]].

**Done when** each customer is in exactly one partition, in order.

## Step 3: no key
<!-- bite: e9ee88fd-159f-4297-93c5-12cd4aed8d57 -->

Make a new topic, publish the same 300 events with `keyed: false`, and read them back. How many customers have events in all 3 partitions?

<details><summary>What you should see</summary>

All 25, and exactly 100 events per partition. With no key, the producer sends each message to the next partition in turn. That balances perfectly, but a customer's events are now in three logs. Three consumers reading the three partitions could handle Ada's "cancelled" before her "placed".

</details>

![With a key, each customer's events are in one partition; without one, every customer's events are spread over all three](../../images/bq-nokey.svg)

Use a key whenever the order of related messages matters, and choose the key so that "related" means "same key": the customer, the order or the account. Ordering only holds within a partition. Kafka gives no order across a topic.

**Done when** you've seen 25 customers spread over 3 partitions.

## Step 4: reading removes nothing
<!-- bite: bd3f5e72-e17b-42a5-984c-7ebe88682b60 -->

Publish 300 keyed events to a new topic. Read them with one group, then with a second group. Then ask for each partition's end offset (`admin.fetchTopicOffsets`).

<details><summary>What you should see</summary>

Both groups should read all 300. The end offsets add up to 300, and within each partition the offsets run 0, 1, 2 … with no gaps. Nothing was deleted by reading; each group just has its own bookmark in each partition.

</details>

## The log, drawn
<!-- bite: fcd50d5d-caab-4ee5-82b5-87396e060850 -->

![One partition as a row of offsets 0 to 119: the kitchen group's position at 120, the reports group's at 45, and new events added at the end](../../images/bq-log.svg)

That's the difference from RabbitMQ in one picture. A RabbitMQ queue with two kinds of reader needs two queues and a fanout exchange, and each message is deleted once each queue's consumer acks it. A Kafka topic is one log with any number of groups reading it, and messages are deleted only when they're older than the topic's retention time.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py kafka-1/typescript` starts a throwaway Kafka in podman (or Docker), runs the checks, and checks this page still shows the same code.

**Done when** two groups each read all 300.

## Step 5: your turn
<!-- bite: 3c638c6b-bdfd-43f5-9e52-b268f6960d37 -->

On your own, without the lab: with the topic from Step 2, add partitions with `admin.createPartitions({ topicPartitions: [{ topic: "orders", count: 4 }] })`, then publish one more event for each customer and see which partition each new event lands in.

<details><summary>What you should see</summary>

Many customers' new events land in a different partition from their old ones, because the partition is the hash modulo the partition count, and that count changed from 3 to 4. Their history and their new events are now in two logs, and a consumer can read them out of order. Kafka can add partitions but never remove them, and adding them breaks key ordering for existing keys. So choose the partition count up front, with room to grow, the same lesson as `% 4` becoming `% 5` in [[backend/06-data-modelling/10-sharding-2/index|Sharding 2]].

</details>

**Done when** you've found customers whose events moved partition.

## Check your understanding
<!-- bite: 32527f36-b62e-42b3-be74-a6593219cab0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="39ea33c8" -->
   A topic has 6 partitions and every event is keyed by order id. Which is guaranteed?

   - [ ] all events in the topic are read in the order they were written
   - [x] all events for one order are in one partition, in the order they were written
   - [ ] each partition holds the same number of events
   - [ ] events for different orders are never in the same partition

   <details><summary>Answer</summary>

   Same key, same partition, and a partition is read in order. Nothing is promised across partitions, partitions can be uneven, and many orders share each partition.

   </details>

2. <!-- q: exact id="90cebcba" answer="3" -->
   A RabbitMQ queue's message is read and acked by a consumer, then 3 more services each start reading a Kafka topic holding the same message from the beginning, each with its own group. How many of those 3 services see the message in Kafka?

   <details><summary>Answer</summary>

   3. In Kafka, reading doesn't remove the message; each group has its own offsets. The RabbitMQ copy, once acked, is gone.

   </details>

3. <!-- q: mcq id="95fb7fa8" -->
   Events are published with no key to a topic with 3 partitions. Three consumers each read one partition. What can go wrong for one customer?

   - [ ] nothing
   - [ ] their events are lost
   - [x] their events are handled out of order, because they're in different partitions read by different consumers
   - [ ] their events are all handled by one consumer

   <details><summary>Answer</summary>

   Without a key, each event goes to the next partition in turn, so one customer's events are spread across all three. The three consumers run independently, so "cancelled" can be handled before "placed".

   </details>

4. <!-- q: mcq id="cff27a93" -->
   What is an offset?

   - [ ] the time a message was written
   - [x] a message's position in its partition, counting from 0
   - [ ] the number of consumers that have read the message
   - [ ] the size of the message in bytes

   <details><summary>Answer</summary>

   An offset numbers the messages in one partition, 0, 1, 2 …, and is never reused. A consumer group's progress is stored as one offset per partition: the next one to read.

   </details>

5. <!-- q: open id="ab7618a1" -->
   A payments team needs (a) each payment's events in order, (b) a fraud service and a ledger service both reading every event, and (c) a new reconciliation service, added next month, to process the last 30 days. Explain whether RabbitMQ or Kafka fits better, and how you'd set it up.

   <details><summary>Answer</summary>

   Kafka fits better. Key every event by payment id, so each payment's events are in one partition, in order (a). Give the fraud service and the ledger their own consumer groups, so each reads every event at its own pace (b). Set the topic's retention to at least 30 days, and start the reconciliation service with a new group reading from the beginning (c). With RabbitMQ, (b) needs a fanout to two queues, and (c) is impossible: acked messages are gone, so the history would have to be kept somewhere else.

   </details>

## Before moving on
<!-- bite: a3b4affa-7140-48ce-bcf5-a7adbd679764 -->

So far one consumer read everything. Real services run several consumers in a group to share the work, and a group must remember how far it got, or a restart rereads everything. In [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] we run consumer groups, see partitions handed between consumers, commit offsets before and after the work and see what each loses, and replay a topic to rebuild a report.

## Related
<!-- bite: 5579a546-8ec3-4a63-95dd-ee3b2bc17226 -->

- [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]]: the partitioned log, in general.
- [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]]: the same hash-and-modulo idea for databases.
- [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]]: the queue-based alternative.

## About this lesson
<!-- bite: f86bf615-ea75-4d59-8b4e-a46e170d4530 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on Kafka, backend section 10.
- **Checked (once run):** the lab runs against a throwaway single-node Kafka 4.1.1 (`apache/kafka-native`) with `kafkajs` 2.2.4 and asserts: 300 events keyed by phone put each of 25 customers in one partition with seqs 1 to 12 in offset order, and the partitions hold 120, 120 and 60; without keys, all 25 customers are in all 3 partitions and each holds 100; two groups each read all 300 and the end offsets add up to 300; offsets in each partition run from 0 with no gaps. The 10, 10 and 5 customers per partition come from murmur2 (Kafka's partitioner, seed `0x9747b28c`), recomputed in `scripts/diagrams/backend_messaging.py`, which also checks it against Kafka's own test value (murmur2 of "21" is −973,932,308). kafkajs's last release was in 2023; whether it works with Kafka 4.1 is one of the things the first run checks. Step 5 is the learner's own and isn't in the lab.
