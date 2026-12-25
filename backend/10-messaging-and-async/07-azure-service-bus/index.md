---
id: c75471a2-5564-4a7b-a84e-bb9424f1914b
---

# Azure Service Bus: A Managed Broker With Sessions and Schedules

**Azure Service Bus is Microsoft's managed message broker: queues and topics you create in Azure instead of running a server, with message locks, per-customer ordering, scheduled delivery and duplicate detection built in.**

## What Azure Service Bus is
<!-- bite: c8dc62f3-0898-42e3-bad3-2b515f59a507 -->

RabbitMQ and Kafka are programs you install, upgrade, back up and watch. **Azure Service Bus** is the same kind of thing run for you: you create a **namespace** in Azure, add queues and topics, and pay per operation. There is no server to look after.

Its model is close to RabbitMQ's. A **queue** hands each message to one receiver. A **topic** copies each message to its **subscriptions**, and each subscription works like its own queue, with an optional filter. What Service Bus adds is a set of features that you'd otherwise build yourself: a lock on each received message (much like [[backend/10-messaging-and-async/02-queues-and-workers-2/index|lesson 02]]'s lease), a dead-letter queue on every queue, **sessions** that keep one customer's messages in order, messages scheduled for later, and duplicate detection.

Microsoft publishes an emulator that runs in a container, so the lab needs no Azure account. This lesson uses each of those features once, on Mama Put's texts, orders, reminders and payments.

## Before you start
<!-- bite: fef02a94-cd79-481b-8904-f7aa23184c58 -->

You should have finished [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] and [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]. You don't need an Azure account.

After this lesson you will be able to:

1. Receive with peek-lock, and complete or abandon a message.
2. Explain delivery count and where a message goes after too many deliveries.
3. Use sessions to process one customer's messages in order.
4. Filter a topic's subscriptions, schedule a message, and stop a duplicate.
5. Say when a managed broker is worth its cost.

## Where we stopped
<!-- bite: f29ff2f3-57a6-476c-b8d7-a226a5630420 -->

`jobs/` can talk to a job table, RabbitMQ and Kafka. Today we add `servicebus.ts`, written with `@azure/service-bus`, the same library you'd use against a real namespace. The lab runs the Service Bus emulator and the SQL Server it keeps its data in (`labs/shared/with-servicebus.sh`), with the queues and topic listed in `labs/shared/servicebus-config.json`.

## Think of it like this
<!-- bite: 423f51ee-2fc5-410d-80ed-51df27a9b9e2 -->

Mama Put stops running her own post office and pays the big one in town. Its clerks hand a letter out for 5 minutes at a time: bring it back marked "done" and it's thrown away; bring it back "couldn't" and it goes out again. After three "couldn't"s it goes to a box at the back for Mama Put to look at.

For each regular customer, the post office keeps a pigeonhole, and only one cousin at a time may empty it, so Ada's orders are always read in order. Mama Put can post a letter today marked "deliver at 6 pm". And if she posts the same payment slip twice by mistake, the clerk recognises its number and throws the second away.

**Where the picture stops working.** The town post office is somewhere else: every message crosses the internet to Azure, so each one takes milliseconds, and you pay for each one.

## Terms used in this lesson
<!-- bite: 17a0a1ec-1570-4dc6-822a-b6902dd7c6e3 -->

1. **Namespace**: This is your own Service Bus in Azure, with its own address. Queues and topics live inside it.
2. **Peek-lock**: This is receiving a message by locking it, not deleting it, until you complete or abandon it, or the lock runs out.
3. **Delivery count**: This is how Service Bus counts a message's deliveries. Once the queue's maximum number of deliveries have failed, the message is dead-lettered. The JavaScript SDK shows the deliveries before this one, so it starts at 0.
4. **Dead-letter sub-queue**: This is the second queue every Service Bus queue and subscription has, holding messages that couldn't be delivered, with the reason why.
5. **Session**: This is a group of messages with the same session id. One receiver at a time holds a session and gets its messages in order.
6. **Subscription**: This is a topic's named copy of its messages, read like a queue, optionally with a filter.

## Step 1: the code
<!-- bite: 2e7c3940-1166-4cf4-8067-ef68aadaed34 -->

In `jobs/`, install the client with `npm install @azure/service-bus@7.10.0`, and create `servicebus.ts`:

```ts
import { ServiceBusClient, type ServiceBusReceiver } from "@azure/service-bus";

export const connect = (connectionString: string) => new ServiceBusClient(connectionString);

// Peek-lock, Service Bus's default way of receiving: a received message is locked to this receiver for the
// queue's lock duration (5 seconds here) instead of being deleted. completeMessage deletes it; abandonMessage
// unlocks it at once for another try. In this SDK deliveryCount is how many times the message was delivered before
// now, so it's 0 on the first try. After MaxDeliveryCount failed deliveries (3 here), the message is moved to the
// queue's dead-letter sub-queue.
export async function handleOne(receiver: ServiceBusReceiver, handle: (body: any) => Promise<void>) {
  const [msg] = await receiver.receiveMessages(1, { maxWaitTimeInMs: 1000 });
  if (!msg) return { result: "nothing" as const };
  try {
    await handle(msg.body);
    await receiver.completeMessage(msg);
    return { result: "done" as const, deliveryCount: msg.deliveryCount };
  } catch {
    await receiver.abandonMessage(msg);
    return { result: "abandoned" as const, deliveryCount: msg.deliveryCount };
  }
}

// Sessions: on a queue that requires them, every message carries a sessionId, here the customer's phone.
// acceptNextSession locks one whole session to this receiver, and its messages come in the order they were sent.
// Another receiver gets a different session, so one customer's events are never handled in parallel.
export async function readSession(client: ServiceBusClient, queue: string, count: number) {
  const receiver = await client.acceptNextSession(queue);
  const got = await receiver.receiveMessages(count, { maxWaitTimeInMs: 2000 });
  for (const m of got) await receiver.completeMessage(m);
  await receiver.close();
  return { sessionId: receiver.sessionId, bodies: got.map((m) => m.body) };
}

// Scheduled messages: Service Bus keeps the message hidden until `at`, then delivers it like any other.
// Good for "remind the customer in 10 minutes" without a job table or a timer of our own.
export async function remindAt(client: ServiceBusClient, queue: string, body: object, at: Date) {
  const sender = client.createSender(queue);
  const [sequenceNumber] = await sender.scheduleMessages({ body }, at);
  await sender.close();
  return sequenceNumber;                     // keep it to cancel the reminder: sender.cancelScheduledMessages()
}
```

Against real Azure, the connection string comes from the namespace's "Shared access policies" page, or better, you sign in with `DefaultAzureCredential` from `@azure/identity` and keep no key at all. The emulator only accepts its fixed development key.

**Done when** `servicebus.ts` exists.

## Step 2: complete, abandon, dead-letter
<!-- bite: f1377a41-16c1-4d88-a10b-d4d7adc7bb8e -->

Send one text to `sms` and handle it with a handler that succeeds; then try to receive again. Next, send a text with the phone `not a phone`, and call `handleOne` four times with a handler that always throws. Write down the delivery counts, then read the dead-letter sub-queue (`createReceiver("sms", { subQueueType: "deadLetter" })`).

<details><summary>What you should see</summary>

The good text should be `done`, and the queue then empty. The bad one should be abandoned three times, with delivery counts 0, 1 and 2, and the fourth call should find nothing: Service Bus moved it to the dead-letter sub-queue, where it waits with `deadLetterReason` `MaxDeliveryCountExceeded`.

The count starts at 0 because Service Bus sends the number of earlier deliveries, and the JavaScript SDK passes it on unchanged. The .NET SDK adds 1, so the same three tries read 1, 2 and 3 there. If your code compares the count with a limit, check which one your SDK gives you.

</details>

![Peek-lock: a received message is locked; complete deletes it, abandon or an expired lock returns it with one more delivery, and past MaxDeliveryCount it moves to the dead-letter sub-queue](../../images/bq-peek-lock.svg)

That's [[backend/10-messaging-and-async/02-queues-and-workers-2/index|lesson 02]]'s lease and [[backend/10-messaging-and-async/02-queues-and-workers-2/index|lesson 02]]'s `failed` status, built in. The difference from [[backend/10-messaging-and-async/02-queues-and-workers-2/index|lesson 02]] is that there's no backoff: an abandoned message is available again at once, so three failures can happen within a second. For a provider that's down, wait before abandoning, or schedule a fresh copy for later and complete the original.

**Done when** the bad text is in the dead-letter sub-queue.

## Step 3: a lock that runs out
<!-- bite: 6eb697dd-da3b-48bf-9d09-8cd8e5a6f776 -->

Send a text. Create receiver A with `createReceiver("sms", { maxAutoLockRenewalDurationInMs: 0 })`, receive the text with it, and do nothing more. Receiver B tries at once, then again after 5.5 seconds. Then do it all again with a plain `createReceiver("sms")` for A.

<details><summary>What you should see</summary>

B's first try should get nothing: the message is locked to A. After the 5-second lock, B should get it with a delivery count of 1: one delivery before this one.

With a plain receiver, B should get nothing the second time either. The SDK renews A's lock in the background, for up to 5 minutes by default. That's [[backend/10-messaging-and-async/02-queues-and-workers-2/index|lesson 02]]'s heartbeat, done for you, so a slow handler keeps its message. The catch is a handler that's stuck: its process is alive, so the lock keeps being renewed, and nobody else gets the message until the 5 minutes are up. If A's process dies or disconnects, the renewing stops, and B gets the message when the lock runs out: about 5.1 seconds in our runs.

</details>

**Done when** B received A's message with renewal off, and didn't with it on.

## Step 4: sessions keep a customer in order
<!-- bite: 865027e2-f06c-43b1-9515-09f316a09e07 -->

The `orders` queue requires sessions. Send 4 events each for 3 customers, mixed together, with each customer's phone as the `sessionId`. Call `readSession` twice.

<details><summary>What you should see</summary>

The first call should return one customer's events with seqs 1, 2, 3, 4, and the second a different customer. While a receiver holds a session, no other receiver can take that customer's messages.

</details>

![Messages for three customers on a session queue: each receiver locks one customer's session and gets that customer's events in order](../../images/bq-sessions.svg)

Sessions give what Kafka's keys gave in [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]], one customer in order, without fixing a partition count: any number of receivers share any number of sessions.

**Done when** one session returned seqs 1 to 4.

## Step 5: a topic, a filter, a reminder and a duplicate
<!-- bite: 5e6845ae-ddc4-4fd4-aef3-dac1c401b1c8 -->

Three more features, one check each:

1. **Filtered subscription.** Send 6 order events to the topic `order-events`, each with `applicationProperties: { area }`, 3 of them in Yaba. Count what the `sms` and `yaba-kitchen` subscriptions receive. The second has the SQL filter `area = 'yaba'`.
2. **Scheduled message.** Call `remindAt` for 3 seconds from now on `reminders`. Try to receive at once, then again after 2.5 seconds.
3. **Duplicate detection.** The `payments` queue has duplicate detection on. Send the same payment twice with `messageId: "pay-order-42"`, as a retry would, and count what arrives.

<details><summary>What you should see</summary>

`sms` should get 6 and `yaba-kitchen` 3. The reminder should be invisible at first and delivered after 3 seconds. The payment should arrive once: Service Bus remembers message ids for the queue's detection window (1 minute here) and drops a repeat.

</details>

![A topic with two subscriptions: sms takes all 6 order events, yaba-kitchen's filter area = 'yaba' passes 3](../../images/bq-sb-topic.svg)

Duplicate detection only catches repeats with the same `messageId` inside the window, so choose ids from the business (`pay-order-42`), not random ones, which make every retry look new. It saves you an idempotency table for the common case of a publisher retrying straight away; it doesn't replace idempotent consumers, which can still receive a message twice through a lock that ran out.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py azure-service-bus/typescript` starts the emulator and SQL Server in a podman pod (about 2 GB of images, and about 2 GB of RAM while running), runs the checks, and checks this page still shows the same code.

**Done when** all three behaved as predicted.

## Choosing a managed broker
<!-- bite: ea490256-f40d-45ec-aa03-ec185c305d50 -->

Use Service Bus when the system already runs on Azure, the volume is moderate, and you'd rather pay per message than keep a broker running, patched and backed up. Sessions, schedules and duplicate detection come free, and Azure handles replication across machines.

Keep RabbitMQ or Kafka when the volume is high enough that per-operation pricing costs more than servers, when you need to read history again (Service Bus deletes completed messages, like RabbitMQ), or when you can't depend on one cloud. AWS's nearest equivalents are SQS and SNS; Google's is Pub/Sub. The ideas in this lesson carry over to each, under other names.

## Step 6: your turn
<!-- bite: fc33030f-e16d-435f-984b-5a743758320b -->

On your own, without the lab: rewrite `handleOne` with the SDK's `receiver.subscribe({ processMessage, processError }, { autoCompleteMessages: false, maxConcurrentCalls: 4 })`, and send 20 texts with a 500 ms handler.

<details><summary>What you should see</summary>

About 2.5 seconds for 20 texts: 4 at a time, each 500 ms. `subscribe` keeps receiving, renews locks while handlers run, and calls `processError` for connection problems, so you don't write the loop yourself. `maxConcurrentCalls` does the job RabbitMQ's prefetch did. Keep `autoCompleteMessages: false` and complete each message yourself after the work, the same "ack after" rule as everywhere else.

</details>

**Done when** 20 texts take about 2.5 seconds with 4 at a time.

## Check your understanding
<!-- bite: b06c70f9-0753-4552-b2b6-d7378000c389 -->

Try each one before you open the answer.

1. <!-- q: exact id="7a58a60d" answer="5" -->
   A queue has MaxDeliveryCount 5. A handler throws on one message every time and abandons it. How many times is the message delivered before it's dead-lettered?

   <details><summary>Answer</summary>

   5. MaxDeliveryCount is the number of tries. When the fifth one is abandoned, Service Bus moves it to the dead-letter sub-queue instead of delivering it a sixth time.

   </details>

2. <!-- q: mcq id="f6077f80" -->
   Events for each delivery rider must be handled in order, and there are 200 riders and 10 receivers. What should the queue use?

   - [ ] duplicate detection, with the rider's id as messageId
   - [x] sessions, with the rider's id as the session id
   - [ ] a topic with one subscription per rider
   - [ ] scheduled messages

   <details><summary>Answer</summary>

   Sessions. Each rider's messages are delivered in order to whichever receiver holds that rider's session, and the 10 receivers share the 200 sessions between them.

   </details>

3. <!-- q: mcq id="c36b9402" -->
   A publisher times out sending a payment and sends it again. Duplicate detection is on, but both copies arrive. What's the most likely cause?

   - [ ] the queue doesn't support duplicate detection
   - [x] the publisher gave each attempt a new random messageId
   - [ ] the two messages were in different sessions
   - [ ] duplicate detection only works on topics

   <details><summary>Answer</summary>

   Duplicate detection compares `messageId`s. If every send generates a fresh id, the retry looks like a new message. Set the id from the business, such as `pay-order-42`, so a retry has the same id.

   </details>

4. <!-- q: mcq id="d8761f3b" -->
   What does peek-lock give that receiving and deleting at once doesn't?

   - [ ] faster delivery
   - [x] a message that's handed out but not finished comes back if the receiver dies or abandons it
   - [ ] messages in order
   - [ ] lower cost

   <details><summary>Answer</summary>

   With receive-and-delete, a receiver that dies mid-work loses the message, like RabbitMQ's auto ack. Peek-lock keeps it until it's completed, and returns it when the lock runs out or it's abandoned.

   </details>

5. <!-- q: open id="ed0467b8" -->
   Mama Put wants to text each customer 10 minutes after they order: "how was your food?". Describe how you'd do it with Service Bus, and what happens if the customer cancels within the 10 minutes.

   <details><summary>Answer</summary>

   When the order is placed, schedule a message on a `feedback` queue for 10 minutes later and store its sequence number with the order. A receiver sends the text when the message becomes visible. If the order is cancelled first, cancel the scheduled message with `cancelScheduledMessages(sequenceNumber)`. To be safe in case cancelling fails or races with delivery, the receiver should also check the order's status and skip cancelled orders. The schedule saves you a timer or a polling job; the check keeps it correct.

   </details>

## Before moving on
<!-- bite: b227bd57-374c-4407-8852-c864932498be -->

Every broker so far has had some way of setting failed messages aside: [[backend/10-messaging-and-async/02-queues-and-workers-2/index|lesson 02]]'s `failed` status, Service Bus's dead-letter sub-queue. RabbitMQ and Kafka make you set it up, and setting it aside is only half the job: someone has to see the dead letters, work out why they failed, and send them back once the cause is fixed. In [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] we build that in RabbitMQ.

## Related
<!-- bite: cac0b4c3-e2c1-4257-9020-adce8457fc5f -->

- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: leases, delivery counts and a `failed` status, built by hand.
- [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]]: topics and confirms in RabbitMQ.
- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]]: ordering by key, Kafka's answer to sessions.

## About this lesson
<!-- bite: ac3ef1a9-48d7-4cc7-8a51-5925abfb085a -->

- **Level:** intermediate. One lesson on Azure Service Bus, backend section 10.
- **Checked:** the lab runs against the Service Bus emulator with `@azure/service-bus` 7.10.0 and asserts: a completed message leaves the queue empty; a message that always fails is delivered with counts 0, 1 and 2, not a fourth time, and is in the dead-letter sub-queue with `MaxDeliveryCountExceeded`; a message held with lock renewal off is invisible to another receiver, then delivered again with count 1 after 5.5 seconds; with the default settings it's still locked after 7 seconds; a session receiver gets one customer's seqs 1 to 4 and the next a different customer; a topic delivers 6 events to `sms` and 3 to the `area = 'yaba'` subscription; a message scheduled 3 seconds ahead is invisible at once and delivered after; two sends with one `messageId` deliver once. The emulator supports every feature used here (SQL filters, duplicate detection, sessions, scheduling); none of it was run against real Azure. That a disconnected receiver's message comes back after about 5.1 seconds was measured in a separate script, not the lab. The 5-minute renewal limit is the SDK's default, not measured. That .NET adds 1 to the count is from its source (`AmqpMessageConverter.cs`), not run. Step 6 is the learner's own and isn't in the lab.
