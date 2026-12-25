---
id: 66fa639f-d7d8-4fdf-be8d-8309550bc15c
---

# Dead-Letter Queues 1: Poison Messages in RabbitMQ

**A dead-letter queue is where a broker puts messages it has given up on, so that one message that can never succeed doesn't block the rest or vanish without trace.**

## What a dead-letter queue is
<!-- bite: 28db0c4c-4a3f-4bc3-9d68-6721b692c1b6 -->

Some messages will never succeed however often they're tried: a text to the phone number `not a phone`, an order for a customer who was deleted, an event the code has a bug for. These are **poison messages**. Retrying one is pointless, and in a queue it's worse than pointless: it comes back to the front, fails again, and holds up the messages behind it.

A **dead-letter queue** (DLQ) is the way out. After a message has failed too often, or failed in a way retrying can't fix, the broker moves it to a separate queue. The main queue keeps flowing, and the dead letter waits there, with a note of why it died, for a person to look at.

[[backend/10-messaging-and-async/02-queues-and-workers-2/index|Lesson 02]] had one as a `failed` status, and Service Bus gives every queue one. In RabbitMQ you set it up yourself. This lesson does that, after first watching what happens without one.

## Before you start
<!-- bite: 898f1676-d019-433a-b0c6-5cb87783f53e -->

You should have finished [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] (quorum queues) and [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] (delivery counts and dead-letter sub-queues).

After this lesson you will be able to:

1. Explain how a poison message blocks a queue.
2. Set a delivery limit and a dead-letter exchange on a quorum queue.
3. Sort failures into temporary ones, worth retrying, and permanent ones, sent straight to the DLQ.
4. Read why a message was dead-lettered from its `x-death` header.

## Where we stopped
<!-- bite: 56cf2e9c-4cdf-44c4-a26f-045faff4b796 -->

`jobs/` uses RabbitMQ through `rabbit.ts` and `reliable.ts`. Today we add `deadletter.ts`: a queue set up with dead letters, a consumer that sorts its failures, and a way to read why a message died. The lab publishes one bad text in front of nine good ones, every time.

## Think of it like this
<!-- bite: 1117b6c8-7c16-4a58-a169-8a0c7228da0a -->

A letter addressed to "not a phone" reaches the texting cousin. He can't send it, so he puts it back on top of the pile. He picks up the top letter: it's the same one. He puts it back. The other nine letters sit underneath all afternoon.

So Mama Put makes two rules. Any letter that has come back three times goes in a tray marked "problems", and the cousin moves on. And a letter that's obviously wrong, with no phone number at all, goes straight in the tray the first time. Each evening Mama Put looks through the tray.

**Where the picture stops working.** The cousin can see at a glance whether a letter is hopeless. Code often can't: "the provider timed out" might be temporary or might be the number's fault, and the first guess decides which tray a message lands in.

## Terms used in this lesson
<!-- bite: ebbbd1b4-e4c1-491c-9e3c-a8ae09644ed4 -->

1. **Poison message**: This is a message that fails every time it's handled, whatever the timing.
2. **Dead-letter queue (DLQ)**: This is a queue that holds messages taken out of normal processing, to be looked at later.
3. **Dead-letter exchange (DLX)**: This is the exchange RabbitMQ sends a queue's dead letters to. Bind a queue to it, and that queue is the DLQ.
4. **Delivery limit**: This is a quorum queue setting: how many times a message may fail and be returned before it's dead-lettered. Rejecting it with requeue counts, and so does a consumer that crashes while holding it. A `nack` with requeue doesn't, since RabbitMQ 4.3.
5. **Temporary failure**: This is a failure that might go away on another try, such as a timeout or a provider that's down.
6. **Permanent failure**: This is a failure no retry will fix, such as invalid data or a missing record.

## Step 1: the code
<!-- bite: 8fac0490-3fd5-4fa9-8e1f-fa55f827e0c3 -->

Create `deadletter.ts`:

```ts
import amqp from "amqplib";

export type Sms = { phone: string; text: string };

// An error retrying can't fix: bad data, a missing customer, a bug. Throw this to send a message straight
// to the dead letters instead of trying it again.
export class Permanent extends Error {}

// The sms queue, set up so a message it gives up on moves to sms.dead instead of vanishing:
//   x-queue-type quorum:       a quorum queue counts each message's deliveries
//   x-delivery-limit:          after this many failed deliveries, the message is dead-lettered instead of delivered again
//   x-dead-letter-exchange:    where dead-lettered messages go; sms.dead is bound to it
export async function declareWithDeadLetters(ch: amqp.Channel, limit: number) {
  await ch.assertExchange("sms.dlx", "fanout");
  await ch.assertQueue("sms.dead", { durable: true, arguments: { "x-queue-type": "quorum" } });
  await ch.bindQueue("sms.dead", "sms.dlx", "");
  await ch.assertQueue("sms", {
    durable: true,
    arguments: { "x-queue-type": "quorum", "x-delivery-limit": limit, "x-dead-letter-exchange": "sms.dlx" },
  });
}

// A consumer that sorts failures. A temporary failure is rejected with requeue, so it's tried again (and the queue's
// delivery limit stops it trying for ever). A Permanent one is rejected without requeue, which sends it to the
// dead-letter exchange at once. It has to be reject, not nack: since RabbitMQ 4.3 a nack with requeue doesn't count
// towards the delivery limit, so a message that always fails would come back for ever.
export async function consumeSorting(ch: amqp.Channel, queue: string, handle: (sms: Sms) => Promise<void>) {
  await ch.prefetch(1);
  await ch.consume(queue, async (msg) => {
    if (!msg) return;
    try {
      await handle(JSON.parse(msg.content.toString()));
      ch.ack(msg);
    } catch (e) {
      ch.reject(msg, !(e instanceof Permanent));
    }
  });
}

// Why a message was dead-lettered, from the x-death header RabbitMQ adds:
// "rejected" (rejected without requeue), "delivery_limit", "expired" (its TTL ran out) or "maxlen" (queue full).
export function deathReason(msg: amqp.Message): string | undefined {
  const deaths = msg.properties.headers?.["x-death"] as { reason: string }[] | undefined;
  return deaths?.[0]?.reason;
}
```

`ch.reject(msg, requeue)` is the opposite of `ack`: "I couldn't handle this". The second argument decides between "try it again" and "give up on it".

**Watch out for `ch.nack`.** It looks like the same thing, and up to RabbitMQ 4.2 it was. Since 4.3, a `nack` with requeue means "I'm giving this back", not "this failed", so it doesn't count towards the delivery limit. Plenty of code and tutorials still use it. With a limit of 3 and `nack` in place of `reject`, our bad text was tried more than 160 times in 1 second and never reached `sms.dead`.

**Done when** `deadletter.ts` exists.

## Step 2: a poison message in a plain queue
<!-- bite: 9caf16a4-bd81-4bae-8fd1-1bcff3edbd94 -->

Declare `sms` as a plain classic queue. Publish the bad text (`not a phone`) and then 9 good ones. Start `consumeSorting` with a handler that throws a plain `Error` for any phone that isn't 11 digits, counting calls per phone. After 1 second, stop and count.

<details><summary>What you should see</summary>

The bad text should have been tried more than a thousand times (about 1,300 to 1,400 in our runs), and no good texts sent. Each reject with requeue puts the message back where it was, at the front, and with prefetch 1 it's the next one delivered. The consumer spins on one message at full speed, and the queue behind it stops.

</details>

**Done when** you've seen the redelivery loop.

## Step 3: RabbitMQ 4's safety net
<!-- bite: 451ac1ba-e218-4692-8729-e706a227c800 -->

Now declare `sms` as a quorum queue with no other settings, and run the same thing for 2 seconds.

<details><summary>What you should see</summary>

The bad text should be tried 21 times, then disappear, and all 9 good texts should go. RabbitMQ 4 gives quorum queues a default delivery limit of 20: after 20 failed returns, the message is dropped. With no dead-letter exchange set, "dropped" means deleted, and the server log says nothing about it. All it has is a line from when the queue was declared: `delivery_limit not set, defaulting to 20`. The queue is unblocked, but the customer never gets a text and nobody knows.

</details>

## Step 4: a delivery limit and a dead-letter exchange
<!-- bite: eadf51e8-46d5-4f3e-936d-83914e8d9612 -->

Run it once more, this time declaring the queue with `declareWithDeadLetters(ch, 3)`. After 1.5 seconds, read one message from `sms.dead` with `ch.get` and look at `deathReason`.

<details><summary>What you should see</summary>

The bad text should be tried 4 times (the first delivery and 3 returns), then appear in `sms.dead` with reason `delivery_limit`. All 9 good texts should go.

</details>

![Tries of one poison message: over a thousand a second in a classic queue with requeue, 21 then silently dropped in a quorum queue with RabbitMQ 4's default, 4 then kept in sms.dead with a limit of 3 and a dead-letter exchange](../../images/bq-poison.svg)

## Where dead letters go, drawn
<!-- bite: b6faa942-5f83-43cd-a24d-f05924f57628 -->

![The sms quorum queue with a delivery limit of 3: a message that keeps failing is sent to the sms.dlx exchange and kept in sms.dead, with an x-death header saying why](../../images/bq-dlx.svg)

RabbitMQ adds an `x-death` header to every dead-lettered message: the queue it died in, the reason, how many times, and when. That's what you'll read when you come to fix it, so log nothing else about it; the message carries its own history.

**Done when** the bad text is in `sms.dead` with reason `delivery_limit`.

## Step 5: don't retry what can't succeed
<!-- bite: 95889fe9-65ef-472d-a83f-537ef4217578 -->

The bad phone number will never work, so trying it 4 times only wastes 3 tries and delays the queue. Run Step 4 again with a handler that throws `Permanent` for an invalid phone.

<details><summary>What you should see</summary>

1 try, then straight to `sms.dead` with reason `rejected`, and 9 good texts.

</details>

![Sorting failures: a timeout or a provider that's down is temporary and retried; invalid data, a missing record or a bug is permanent and dead-lettered at once](../../images/bq-error-kinds.svg)

Sort by what failed, not by how often. Validation errors, "not found" and anything your own code rejects are permanent. Network errors, timeouts, 429s and 5xx answers from a provider are temporary. When unsure, call it temporary: the delivery limit catches it anyway, a few tries later.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py dead-letter-queues-1/typescript` starts a throwaway RabbitMQ in podman (or Docker), runs the checks, and checks this page still shows the same code.

**Done when** the bad text was rejected after 1 try.

## Step 6: your turn
<!-- bite: 902cfb3c-0e65-415d-9cb2-00ee7748d343 -->

On your own, without the lab: retries in a quorum queue are immediate, like Service Bus's. Add a delay. Make a queue `sms.wait` with `x-message-ttl: 5000` and `x-dead-letter-exchange` set to the default exchange (`""`) with `x-dead-letter-routing-key: "sms"`. In the consumer, on a temporary failure, publish a copy to `sms.wait` and ack the original.

<details><summary>What you should see</summary>

The failed text sits in `sms.wait` for 5 seconds, expires, and is dead-lettered back to `sms`, where it's tried again. That's a 5-second backoff built from two queues and no timers. Count retries yourself in a header (`retries: n`), since the copy is a new message, and send it to `sms.dead` once `n` reaches your limit. For growing waits, use several wait queues (5 s, 30 s, 5 min).

</details>

**Done when** a failed text is retried about 5 seconds later.

## Check your understanding
<!-- bite: 7fff2bb3-6990-4b28-b95f-a607a3b1a354 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3755856d" -->
   A consumer with prefetch 1 reads from a classic queue, and rejects a message with requeue every time it fails. One message always fails. What happens to the queue?

   - [ ] the bad message is skipped and the others are handled
   - [x] the bad message is redelivered again and again, and messages behind it wait
   - [ ] RabbitMQ deletes the bad message after one try
   - [ ] the consumer crashes

   <details><summary>Answer</summary>

   A requeued message goes back to its place at the front, and with prefetch 1 it's delivered straight back. The consumer spends all its time on it, a redelivery loop, and the messages behind it don't move.

   </details>

2. <!-- q: exact id="4fc3710f" answer="6" -->
   A quorum queue has `x-delivery-limit: 5` and a dead-letter exchange. A message always fails and is rejected with requeue. How many times is it delivered before it's dead-lettered?

   <details><summary>Answer</summary>

   6: the first delivery plus 5 returns. The lab's limit of 3 gave 4 tries. With `nack` instead of `reject`, RabbitMQ 4.3 and later would never stop.

   </details>

3. <!-- q: mcq id="1ce2d71f" -->
   A handler fails because the customer it's texting was deleted from the database. What should it do?

   - [ ] reject it with requeue, so it's tried again
   - [x] reject it without requeue, so it's dead-lettered at once
   - [ ] ack it, so it's forgotten
   - [ ] wait a minute and try again

   <details><summary>Answer</summary>

   It's permanent: retrying won't bring the customer back. Reject it so it's dead-lettered with reason `rejected`, where someone can see it. Acking would hide the problem.

   </details>

4. <!-- q: mcq id="b3d9b28d" -->
   In RabbitMQ 4, a quorum queue has no `x-delivery-limit` and no dead-letter exchange. What happens to a message that keeps failing and is rejected with requeue?

   - [ ] it's retried for ever
   - [ ] it's moved to a default dead-letter queue
   - [x] after 20 returns it's dropped, with nothing in the server log to say so
   - [ ] the queue stops accepting messages

   <details><summary>Answer</summary>

   The default delivery limit of 20 stops the loop, but with nowhere to send it, the message is deleted. Always set a dead-letter exchange on a quorum queue, so the limit moves messages somewhere instead of losing them.

   </details>

5. <!-- q: open id="f16b9905" -->
   A team's DLQ has had 40,000 messages in it for three weeks and nobody noticed. Explain why that's as bad as having no DLQ, and what they should set up.

   <details><summary>Answer</summary>

   A DLQ only moves the failure somewhere quieter. 40,000 customers didn't get what the messages were for, and the cause, probably one bug or one bad deploy, has been there for three weeks. They need an alert on the DLQ's depth (anything above zero, or above a small number, pages someone or opens a ticket), a way to see what's in it grouped by reason or error, an owner who checks it, and a way to send messages back once the cause is fixed. Messages in a DLQ also need a retention limit, so a queue nobody looks at can't fill the broker's disk. The next lesson builds the inspecting and sending back.

   </details>

## Before moving on
<!-- bite: 641650b6-ae87-4cab-ad7a-e9f69e2cc2be -->

The dead letters are now kept, with their reason. Two jobs remain: finding out what's in the DLQ, and sending messages back once the cause is fixed. Kafka also needs its own approach, because a partition is read in order and has no "move this one aside". In [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|Dead-Letter Queues 2]] we build a dead-letter topic in Kafka, look inside it, and redrive what we've fixed.

## Related
<!-- bite: 8e643752-f1b9-46cb-9187-f81e61da7373 -->

- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: a `failed` status after 5 attempts, the same idea in a table.
- [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]]: a dead-letter sub-queue on every queue.
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: telling kinds of failure apart.

## About this lesson
<!-- bite: 8f0e5aa4-63b6-43cf-8cae-97b798916148 -->

- **Level:** intermediate. Part 1 of 2 on dead-letter queues, backend section 10.
- **Checked:** the lab runs against a throwaway RabbitMQ 4 with `amqplib` 2.4.3, publishing 1 bad text before 9 good ones, and asserts: in a classic queue with requeue, the bad text is tried more than 100 times in 1 second and fewer than 9 good texts go; in a quorum queue with no settings, it's tried 21 times, all 9 go, and the queue ends empty; with `declareWithDeadLetters(ch, 3)`, it's tried 4 times, all 9 go, and it's in `sms.dead` with `x-death` reason `delivery_limit`; with the same limit but `nack` with requeue, it's tried more than 20 times in 1 second and `sms.dead` stays empty; thrown as `Permanent`, it's tried once and dead-lettered with reason `rejected`. Run on RabbitMQ 4.4.1. The first run used `nack`, and the limit never triggered: [RabbitMQ's quorum queue docs](https://www.rabbitmq.com/docs/quorum-queues) say that since 4.3 only failures count (`reject`, or a lost connection or channel), not `nack` with requeue. The default limit of 20 dates from RabbitMQ 4.0. Step 6 is the learner's own and isn't in the lab.
