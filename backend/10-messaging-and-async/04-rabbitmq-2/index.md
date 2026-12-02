---
id: a46789e0-bf6a-4c01-99d7-f646662a2928
---

# RabbitMQ 2: Surviving a Restart, Confirms and Topics

**A message is only safe once the broker has written it to disk and said so; and a topic exchange lets each queue choose which messages it wants by their routing key.**

## What "safe" means for a message
<!-- bite: bb16c235-ccc4-4057-b1c3-29a4a00a652f -->

[[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]] made consumers safe: a consumer that dies gives its unacked messages back. The other two places a message can be lost are the broker and the publisher.

The **broker** can restart: a deploy, a crash, a machine reboot. Whether a queue and its messages come back depends on how they were declared and published. The **publisher** can't tell whether a message arrived: `publish` returning `true` only means the bytes left the program. RabbitMQ can still drop the message, for instance because the queue is full.

This lesson restarts a real broker to see what survives, turns on **publisher confirms** so the broker says which messages it stored, and adds a **topic exchange**, which routes messages by the words in their key.

## Before you start
<!-- bite: 1d4d1516-44c2-4f53-b6a8-b2d4c4eb94d2 -->

You should have finished [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]]: exchanges, queues, bindings, acks and prefetch.

After this lesson you will be able to:

1. Say which queues and messages survive a broker restart, and choose a quorum queue for work that matters.
2. Use publisher confirms to find out which messages the broker refused.
3. Route messages with a topic exchange, using `*` and `#` in bindings.

## Where we stopped
<!-- bite: 7abae51a-5e6f-45e6-932d-00ee6935056e -->

`jobs/rabbit.ts` publishes and consumes texts and copies orders with a fanout exchange. Today we add `reliable.ts`: declaring the `sms` queue two ways, publishing with confirms, and routing order events by topic. The lab restarts the RabbitMQ container in the middle of its checks.

## Think of it like this
<!-- bite: 5de97376-1194-4d6d-a11e-2a380d9b1943 -->

The post office keeps letters on a table. One night the lights go off and the cleaner clears the table. In the morning, only the letters that had been filed in the cabinet are still there. Filing takes longer, so the post office only files letters marked "keep".

The boy used to drop letters in the slot and walk away. Now he waits at the counter for a stamped receipt for each one. When the "Yaba" box is full, the clerk hands that letter back instead of stamping it, and the boy knows to try again later.

And the kitchen in Yaba doesn't want every order in Lagos. It asks for "anything ending in Yaba", and the post office sorts by the address.

**Where the picture stops working.** On a real cluster, "filed" means written to disk on several machines, so even losing one whole machine doesn't lose the letter.

## Terms used in this lesson
<!-- bite: 155eac04-99c5-4c63-854d-9bd11581e206 -->

1. **Durable queue**: This is a queue whose definition is saved, so it exists again after the broker restarts.
2. **Persistent message**: This is a message the publisher marked to be written to disk. A durable classic queue only keeps persistent messages through a restart.
3. **Quorum queue**: This is RabbitMQ's replicated queue type. Every message is written to disk, and on a cluster copied to a majority of nodes, before it counts as stored.
4. **Publisher confirm**: This is the broker's answer to one published message on a confirm channel: an ack once it has stored it, or a nack if it refused it.
5. **Topic exchange**: This is an exchange that routes by matching a message's routing key, words separated by dots, against each binding's pattern.

## Step 1: the code
<!-- bite: c4399e25-6752-4fca-8ef1-6306cfd3002e -->

Create `reliable.ts`:

```ts
import amqp from "amqplib";

export type Sms = { phone: string; text: string };

// Two ways to declare the sms queue, the second safer than the first.
//   classic:  a classic queue. It survives a restart (durable), but only messages published as persistent do.
//   quorum:   a quorum queue. Every message is written to disk, and on a cluster copied to other nodes,
//             before RabbitMQ confirms it. The recommended queue type for work that matters.
export async function declareSms(ch: amqp.Channel, kind: "classic" | "quorum") {
  const args = kind === "quorum" ? { "x-queue-type": "quorum" } : {};
  await ch.assertQueue("sms", { durable: true, arguments: args });
}

export function publish(ch: amqp.Channel, sms: Sms, persistent: boolean): boolean {
  return ch.sendToQueue("sms", Buffer.from(JSON.stringify(sms)), { persistent });
}

// Publisher confirms: on a confirm channel, RabbitMQ answers every message with an ack once it has stored it
// (on disk, for a persistent message in a durable queue), or a nack if it refused it.
// Here we count both, so the caller knows exactly which messages it must send again.
export async function publishConfirmed(ch: amqp.ConfirmChannel, queue: string, messages: Sms[]) {
  let acked = 0;
  const refused: Sms[] = [];
  await Promise.all(messages.map((m) => new Promise<void>((done) => {
    ch.sendToQueue(queue, Buffer.from(JSON.stringify(m)), { persistent: true }, (err) => {
      if (err) refused.push(m);
      else acked++;
      done();
    });
  })));
  return { acked, refused };
}

// A topic exchange routes by a key made of words separated by dots, here order.<event>.<area>.
// In a binding, * stands for exactly one word and # for zero or more.
export async function orderTopics(ch: amqp.Channel) {
  await ch.assertExchange("order-events", "topic");
  const bindings: [string, string][] = [
    ["sms", "order.placed.*"],          // text the customer when any order is placed
    ["audit", "order.#"],               // keep a record of every order event
    ["yaba-kitchen", "*.*.yaba"],       // the Yaba kitchen hears about every Yaba order event
  ];
  for (const [queue, pattern] of bindings) {
    await ch.assertQueue(queue, { durable: true });
    await ch.bindQueue(queue, "order-events", pattern);
  }
}
```

**Done when** `reliable.ts` exists.

## Step 2: restart the broker
<!-- bite: aa1910f7-1eb8-4a55-98b6-856844393a6f -->

Declare `sms` as a classic queue, publish 100 texts **without** `persistent`, close the connection, and restart the broker (`podman restart <container>`). Count what's in `sms`. Then do it again with `persistent: true`, and a third time with a quorum queue and `persistent: false`. Predict all three.

<details><summary>What you should see</summary>

The classic queue with plain messages should come back empty: the queue was durable, so it exists, but its messages only lived in memory. With `persistent: true`, all 100 should be there. The quorum queue should have all 100 even though the publisher didn't ask: a quorum queue writes every message to disk.

</details>

![100 messages after a broker restart: 0 in a classic queue without persistent, 100 with it, and 100 in a quorum queue](../../images/bq-restart.svg)

RabbitMQ's own advice since version 3.8 is to use quorum queues for data you care about. Classic queues remain for messages you can afford to lose, where they're a little faster. A non-durable queue goes entirely on restart, and RabbitMQ 4 is phasing those out for anything but a connection's own temporary queues.

**Done when** you've seen which of the three survive.

## Step 3: a full queue, without confirms
<!-- bite: e101266e-518a-4ad2-916c-ac8ee465800d -->

Declare `sms` with a limit of 10 messages that refuses new ones when full (`x-max-length: 10`, `x-overflow: reject-publish`). On a normal channel, publish 100 texts and look at what `publish` returned and what's in the queue.

<details><summary>What you should see</summary>

`publish` should return `true` all 100 times, and the queue should hold 10. RabbitMQ refused 90 and the publisher had no way to know. `true` only means "the client's send buffer had room".

</details>

**Done when** you've seen 100 "successes" and 10 messages.

## Step 4: the same, with confirms
<!-- bite: e551bf86-c8f8-42e8-bcae-3bbb37c7228c -->

Do it again on a confirm channel (`conn.createConfirmChannel()`), with `publishConfirmed`.

<details><summary>What you should see</summary>

10 acked and 90 refused, and the first refused text should be the 11th customer's. Now the publisher knows exactly which 90 to retry, slow down for, or report.

</details>

![Publishing 100 messages to a queue that holds 10: a plain channel reports 100 successes and 90 are lost; a confirm channel reports 10 acks and 90 nacks](../../images/bq-confirms.svg)

A confirm for a persistent message comes after it's on disk, so it costs time. Don't wait for each one before sending the next; send many and count their confirms as they come back, as `publishConfirmed` does. The publisher still has to keep a message until its confirm arrives, so it can send it again: that, plus manual acks on the consumer side, is how RabbitMQ gives at-least-once from end to end.

**Done when** you can tell acked from refused messages.

## Step 5: routing by topic
<!-- bite: 3b5ecba0-7c12-4d20-802d-ebb62ba29428 -->

Call `orderTopics`, then publish these 7 routing keys to `order-events`: `order.placed.yaba`, `order.placed.ikeja`, `order.placed.lekki`, `order.cancelled.yaba`, `order.cancelled.ikeja`, `order.refunded.yaba`, and `order.placed.yaba.express`. Before you count, predict how many messages land in `sms`, `audit` and `yaba-kitchen`.

<details><summary>What you should see</summary>

`sms` 3, `audit` 7, `yaba-kitchen` 3. `order.placed.*` matches the three placed orders with exactly three words, but not `order.placed.yaba.express`, which has four. `order.#` matches all 7. `*.*.yaba` matches the three Yaba events with three words, and again not the express one.

</details>

## Topic routing, drawn
<!-- bite: 232efda4-4348-43b3-a34d-6ecc2d70548d -->

![Seven order events through a topic exchange: order.placed.* gives sms 3, order.# gives audit 7, *.*.yaba gives the Yaba kitchen 3](../../images/bq-topic.svg)

Design the routing key before the bindings: put the most general word first, and give every event the same number of words, so `*` patterns don't silently miss some. A new service then subscribes by adding a binding, with no change to any publisher.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rabbitmq-2/typescript` starts a throwaway RabbitMQ in podman (or Docker), restarts it during the checks, and checks this page still shows the same code.

**Done when** your counts matched.

## Step 6: your turn
<!-- bite: 69448ea8-426d-4564-9179-0d80d0f36ee5 -->

On your own, without the lab: a message published with the `mandatory` flag and matching no queue is sent back to the publisher instead of being dropped. Listen with `ch.on("return", …)`, publish to `order-events` with the routing key `menu.updated` and `{ mandatory: true }`, and see what comes back.

<details><summary>What you should see</summary>

A `return` event with `replyText` `NO_ROUTE` and your message in it. On a confirm channel the confirm still arrives, as an ack: RabbitMQ did its job, which was to tell you no queue wanted the message. So use `mandatory` to catch routing mistakes, and confirms to catch storage failures; they answer different questions.

</details>

**Done when** you've caught a returned message.

## Check your understanding
<!-- bite: 1f4bcee6-1ac4-4f27-9e6f-e9c36e715754 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4dead4d7" -->
   A classic durable queue holds 500 messages, published without `persistent`. The broker restarts. How many are left?

   - [ ] 500
   - [ ] 250
   - [x] 0, though the queue itself still exists
   - [ ] the queue is gone too

   <details><summary>Answer</summary>

   Durable makes the queue's definition survive. Each message survives only if it was published as persistent. With neither on disk, the queue comes back empty.

   </details>

2. <!-- q: exact id="c2cfe8f1" answer="2" -->
   A topic exchange has one binding, `payment.*.ng`. These keys are published: `payment.failed.ng`, `payment.ok.ng`, `payment.ok.gh`, `payment.ok.ng.retry`, `refund.ok.ng`. How many reach the queue?

   <details><summary>Answer</summary>

   2: `payment.failed.ng` and `payment.ok.ng`. `payment.ok.gh` ends in the wrong word, `payment.ok.ng.retry` has four words where `*` allows exactly three, and `refund.ok.ng` starts with the wrong word.

   </details>

3. <!-- q: mcq id="4cf7ca3e" -->
   What does a publisher confirm tell the publisher that `publish` returning `true` doesn't?

   - [ ] that a consumer has handled the message
   - [x] that the broker has stored the message, or refused it
   - [ ] that the message was routed to every queue
   - [ ] that the message is encrypted

   <details><summary>Answer</summary>

   A confirm is the broker saying "stored" (ack) or "refused" (nack). It says nothing about consumers: whether anyone has handled the message is the consumer's ack, a separate thing.

   </details>

4. <!-- q: mcq id="efc17c22" -->
   Which queue should hold payment requests that must not be lost if a broker node dies?

   - [ ] a non-durable classic queue
   - [ ] a durable classic queue with non-persistent messages
   - [x] a quorum queue
   - [ ] any queue, as long as consumers use auto ack

   <details><summary>Answer</summary>

   A quorum queue writes each message to disk on a majority of the cluster's nodes before confirming it, so one node dying loses nothing. Pair it with publisher confirms and manual consumer acks.

   </details>

5. <!-- q: open id="317e50b6" -->
   A service publishes 2,000 order events a second and waits for each message's confirm before sending the next. It can only manage about 300 a second. Explain why, and how to fix it without losing the guarantee.

   <details><summary>Answer</summary>

   Each confirm for a persistent message arrives only after the broker has written it to disk, a few milliseconds. Waiting for each one before sending the next makes every message pay a full round trip plus a disk write, so the publisher is idle most of the time. Instead, publish many messages without waiting, keep each one until its confirm arrives, and handle confirms as they come back. Resend any that are nacked or never confirmed. The broker can then write many messages per disk flush, and the guarantee is the same: no message is forgotten until it's confirmed.

   </details>

## Before moving on
<!-- bite: b2e6b7c0-6f92-4dba-aee9-3599f210ec4f -->

RabbitMQ deletes a message once it's acked: a queue is work waiting to be done. Sometimes you want the opposite, a record that stays, which several services read at their own pace and can read again from the start. That's Kafka. In [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] we write Mama Put's order events to a Kafka topic and see what it keeps, and how it keeps each customer's events in order.

## Related
<!-- bite: cbb49251-5d61-4f6a-a4bd-0d4f3be05226 -->

- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]]: exchanges, acks and prefetch.
- [[backend/05-database-internals/07-transactions-1/index|Transactions 1]]: what "written to disk before saying yes" means in PostgreSQL.

## About this lesson
<!-- bite: 8073224c-bea1-4d9c-98ac-3a3ab6e3827f -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on RabbitMQ, backend section 10.
- **Checked (once run):** the lab runs against a throwaway RabbitMQ 4 (`rabbitmq:4-alpine`) with `amqplib` 2.4.3 and asserts: after restarting the container, a classic durable queue has 0 of 100 non-persistent messages and 100 of 100 persistent ones, and a quorum queue 100 of 100 non-persistent ones; with `x-max-length` 10 and `reject-publish`, a plain channel's `publish` returns `true` 100 times and the queue holds 10, and a confirm channel gets 10 acks and 90 nacks, the first nacked being the 11th message; 7 topic keys reach `sms` 3 times, `audit` 7 and `yaba-kitchen` 3. Step 6 is the learner's own and isn't in the lab.
