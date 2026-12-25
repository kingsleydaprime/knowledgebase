---
id: 682689d5-29f9-457a-9721-01a7a7cbc059
---

# RabbitMQ 1: Exchanges, Queues and Acknowledgements

**RabbitMQ is a message broker: a separate server that holds queues of messages and pushes each one to a consumer, which tells it when the message has been handled.**

## What RabbitMQ is
<!-- bite: 82e49443-6c4d-4e0c-b68e-0e7f17f6535c -->

In [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]] the queue was a table, and workers kept asking it "anything for me?". A **message broker** turns that around. It's a server whose whole job is holding messages: programs **publish** messages to it, and it **pushes** them to the programs **consuming** them, as soon as they arrive.

RabbitMQ is the most widely used open-source broker of this kind. It speaks AMQP 0-9-1, a protocol made for messaging, and has client libraries for every language. This lesson moves Mama Put's texts from the job table into a RabbitMQ queue, and looks at the three choices every consumer makes: when to say a message is done, how many to take at once, and who else should get a copy.

## Before you start
<!-- bite: 67ea37e1-e9a4-48b2-ae9b-82e6f8ebf439 -->

You should have finished [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: leases, retries and at-least-once delivery come back here under other names.

After this lesson you will be able to:

1. Publish to a queue and consume from it with `amqplib`.
2. Explain what an acknowledgement is, and what auto-ack loses when a consumer dies.
3. Use prefetch to share work fairly between fast and slow consumers.
4. Send one message to several queues through a fanout exchange.

## Where we stopped
<!-- bite: cc7e6e32-950b-4421-b7b3-883993c3f27f -->

`jobs/` has the job table, `queue.ts` and `worker.ts`. Today it gets `rabbit.ts`, which does the same work through RabbitMQ: publishing a text, consuming texts, and copying an order to two queues. The lab starts a throwaway RabbitMQ 4 in a container (`labs/shared/with-rabbitmq.sh`).

## Think of it like this
<!-- bite: 0514b73f-761d-413f-ba8b-68b9531f35d3 -->

Instead of a notebook on a nail, Mama Put now uses a post office. The boy drops a letter in the right box and walks away. The post office hands letters to the cousins, one at a time, and each cousin says "done" when the text has gone.

If a cousin faints holding a letter he never said "done" about, the post office takes it back and gives it to another cousin. But some cousins say "done" the moment they're handed a letter, before reading it, and their letters are lost when they faint.

And for an order, the boy doesn't need to know who cares about it. He drops it in the "orders" slot, and the post office makes a copy for the kitchen and one for the texting cousins.

**Where the picture stops working.** A post office can see a cousin faint. RabbitMQ only sees a connection close or stop answering, so a consumer that's alive but stuck holds its messages until its connection goes.

## Terms used in this lesson
<!-- bite: 87da4c83-8f6e-4ec8-9b8f-cda5174eeff8 -->

1. **Broker**: This is a server that receives messages from publishers, keeps them, and delivers them to consumers.
2. **Queue**: This is a named list of messages in the broker, waiting to be delivered.
3. **Exchange**: This is where publishers send messages in RabbitMQ. It doesn't store them; it decides which queues get a copy, using **bindings**.
4. **Binding**: This is a rule linking an exchange to a queue: "send this queue the messages that match".
5. **Acknowledgement (ack)**: This is the consumer telling the broker "I've handled this message, delete it". A message delivered but not yet acked is **unacked**.
6. **Prefetch**: This is the most unacked messages the broker may push to one consumer's channel at a time.
7. **AMQP (Advanced Message Queuing Protocol)**: This is the protocol RabbitMQ speaks. The letters say what it is: an open standard for passing messages between programs and brokers.

## How a message travels
<!-- bite: bc25197e-4eaf-4d2d-9b00-24f33822a82d -->

![A publisher sends to an exchange; bindings copy each message into queues; RabbitMQ pushes from each queue to its consumers, which ack](../../images/bq-rabbit-model.svg)

Publishers never write to a queue directly. Even `sendToQueue` goes through an exchange: the **default exchange**, which every queue is bound to under its own name. So "send to the `sms` queue" really means "send to the default exchange with the routing key `sms`".

A queue delivers each message to one of its consumers. Several consumers on one queue share the work, like [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s workers sharing the job table, but with no polling and no `SKIP LOCKED`: the broker hands each message to one consumer.

## Step 1: the code
<!-- bite: 17240811-cb33-46c5-90ce-6204c200b99b -->

In `jobs/`, install the client with `npm install amqplib@2.4.3`, and create `rabbit.ts`:

```ts
import amqp from "amqplib";

export type Sms = { phone: string; text: string };
export type Channel = amqp.Channel;
type Handle = (sms: Sms) => Promise<void>;

// One TCP connection to the broker, and one channel inside it. A channel is a light session:
// a program usually keeps one connection and opens a channel for each thing it does.
export async function open(url: string) {
  const conn = await amqp.connect(url);
  const ch = await conn.createChannel();
  return { conn, ch };
}

// Publishing to a queue by name goes through the default exchange, which delivers to the queue with that name.
export function publishSms(ch: Channel, queue: string, sms: Sms): void {
  ch.sendToQueue(queue, Buffer.from(JSON.stringify(sms)));
}

// A consumer. RabbitMQ pushes messages to it; it handles them one at a time, in the order they arrive.
//   ack "manual": tell RabbitMQ a message is done only after handle() returns. Until then it's "unacked",
//                 and if this consumer's connection closes, RabbitMQ puts it back in the queue.
//   ack "auto":   RabbitMQ counts a message as done the moment it sends it. If we die, it's gone.
//   prefetch:     how many unacked messages RabbitMQ may push to this channel at once (0 means no limit).
export async function consume(ch: Channel, queue: string, handle: Handle,
                              o: { ack: "manual" | "auto"; prefetch: number }) {
  if (o.prefetch > 0) await ch.prefetch(o.prefetch);
  const noAck = o.ack === "auto";
  let line = Promise.resolve();
  await ch.consume(queue, (msg) => {
    if (!msg) return;                        // the queue was deleted
    line = line.then(async () => {
      await handle(JSON.parse(msg.content.toString()));
      if (!noAck) ch.ack(msg);
    }).catch(() => {});                      // a message we couldn't ack goes back to the queue anyway
  }, { noAck });
}

// The kitchen and the SMS sender both need to hear about every order. A fanout exchange copies each message
// it gets to every queue bound to it; the publisher only knows the exchange's name.
export async function orderFanout(ch: Channel) {
  await ch.assertExchange("orders", "fanout");
  for (const q of ["sms", "kitchen"]) {
    await ch.assertQueue(q);
    await ch.bindQueue(q, "orders", "");
  }
}
```

## Step 1: what each part does
<!-- bite: a9be9308-bbb8-406b-a4a1-d77a5903d809 -->

1. **`open`** makes one connection and one channel. Opening a connection is slow (a TCP and AMQP handshake); channels are cheap, so real programs keep the connection for their whole life.
2. **`publishSms`** turns the text into bytes and sends it. RabbitMQ only sees bytes; JSON is our choice.
3. **`consume`** registers a function RabbitMQ calls for each message pushed to us. The `line` promise makes them run one after another, like one worker. With manual acks, `ch.ack(msg)` comes only after the handler has finished.
4. **`assertQueue` and `assertExchange`** create the queue or exchange if it doesn't exist and do nothing if it does, so every program can declare what it needs when it starts.

**Done when** `rabbit.ts` exists.

## Step 2: 100 texts through RabbitMQ
<!-- bite: 3eec79d6-86ae-4dad-b020-a425b97899a1 -->

Publish 100 texts to the `sms` queue, then start one consumer with manual acks and a prefetch of 1, using [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s `FakeSms`. Wait for 100 texts and check how many messages are still in the queue (`ch.checkQueue("sms")` returns `messageCount`).

<details><summary>What you should see</summary>

100 texts, one per customer, and 0 messages left. Unlike the job table, nothing remains to tidy up: an acked message is deleted.

</details>

**Done when** 100 texts went and the queue is empty.

## Step 3: a consumer dies
<!-- bite: b179a0ef-f65a-4d1c-9307-e5807e3b8f75 -->

Publish 100 again. Start a consumer with **auto** ack and no prefetch limit, with a 20 ms provider. After 200 ms, make it "die": stop its handler from sending, and close its connection. Count the texts and what's left in the queue. Then repeat with **manual** ack and a prefetch of 10. Predict both.

<details><summary>What you should see</summary>

Auto ack: about 10 texts (200 ms ÷ 20 ms), and 0 left in the queue. The other 90 were pushed to the consumer straight away and counted as done the moment they left, so they're gone. Manual ack: about 10 texts, and about 90 back in the queue for the next consumer. The two numbers should add up to 100, or 101 if a text went out just before the connection closed and its ack never arrived, which is at-least-once again.

</details>

![A consumer dies after 200 ms with 100 messages: auto ack loses about 90, manual ack puts about 90 back in the queue](../../images/bq-ack-lost.svg)

Auto ack is only for messages you can afford to lose, such as a live score that's replaced a second later. For work, ack by hand, after the work.

**Done when** you've seen messages lost with auto ack and returned with manual ack.

## Step 4: a slow and a fast consumer
<!-- bite: 41f5f459-5e91-4579-9392-cfb76dfd364b -->

Start two consumers on `sms`, one with a 100 ms provider and one with a 10 ms one, both with manual ack and **no** prefetch limit, then publish 100 texts. Count each one's texts and the total time. Then do it again with **prefetch 1**.

<details><summary>What you should see</summary>

No limit: 50 each, about 5,000 ms. RabbitMQ pushed every other message to each consumer the moment it arrived, so the slow one has 50 queued up inside it while the fast one finishes in half a second and sits idle. Prefetch 1: the fast one should do about 90 and the slow one about 10, and the whole lot should take under 1 second. Each gets a new message only when it acks the last.

</details>

![A slow and a fast consumer: with no prefetch limit they get 50 each and take about 5,000 ms; with prefetch 1, about 90 and 10, in about 900 ms](../../images/bq-prefetch.svg)

Prefetch 1 is the fairest but adds a round trip per message. With fast handlers, a prefetch of 10 to 50 keeps a consumer busy while its acks travel. What matters is that there is a limit.

**Done when** prefetch 1 finished several times faster.

## Step 5: one order, two queues
<!-- bite: ea51cec0-3984-4010-9708-a21c476bc0de -->

Call `orderFanout`, publish 3 orders to the `orders` exchange (`ch.publish("orders", "", …)`), and check both queues. Then make a new fanout exchange, `menu-updates`, publish 5 messages to it, and only then bind a queue to it.

<details><summary>What you should see</summary>

`sms` and `kitchen` should hold 3 messages each: the exchange copied every order to both. For `menu-updates`, `publish` returned `true` five times, but the queue bound afterwards holds 0. An exchange keeps nothing: a message that matches no queue is dropped without an error.

</details>

So declare and bind the queues before anything is published, usually when the consumer starts. [[backend/10-messaging-and-async/04-rabbitmq-2/index|Lesson 04]] shows how a publisher can find out that a message went nowhere.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rabbitmq-1/typescript` starts a throwaway RabbitMQ in podman (or Docker), runs the checks, and checks this page still shows the same code.

**Done when** both queues got every order.

## Step 6: your turn
<!-- bite: d661c555-a24b-4ce6-8d97-cc69c71a015f -->

On your own, without the lab: put RabbitMQ behind the order request. Change [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s `placeOrder` to publish to `orders` after `COMMIT` instead of inserting a job, and run a consumer on `sms`. Then stop RabbitMQ (`podman stop`) and place an order.

<details><summary>What you should see</summary>

The order commits and the publish fails, or, if the connection hasn't noticed yet, it "succeeds" into a dead socket. Either way the customer's order exists with no text, because PostgreSQL's transaction and RabbitMQ's publish can't be made one step. Publishing before `COMMIT` is worse: a rolled-back order still gets texted. The job table didn't have this problem. Section 12's outbox lesson fixes it by writing the message to a table in the transaction and publishing it from there.

</details>

**Done when** you've seen an order saved without its message.

## Check your understanding
<!-- bite: 482cf6e2-b791-4672-94a2-4991fc293fae -->

Try each one before you open the answer.

1. <!-- q: mcq id="22e38505" -->
   A consumer with manual acks has 5 unacked messages when its server loses power. What happens to them?

   - [ ] they're lost
   - [x] RabbitMQ sees the connection close and puts them back in the queue for another consumer
   - [ ] they stay unacked for ever
   - [ ] RabbitMQ marks them as done

   <details><summary>Answer</summary>

   Unacked messages belong to the connection. When it closes, or its heartbeats stop, RabbitMQ requeues them with the `redelivered` flag set. Any of them that had already been handled will be handled again.

   </details>

2. <!-- q: exact id="429976ce" answer="300" -->
   3 slow consumers with no prefetch limit are on a queue, and 900 messages are published. Each consumer takes 1 second a message. How many messages does each consumer get?

   <details><summary>Answer</summary>

   300. Without a limit, RabbitMQ pushes the messages round-robin as they arrive: 300 to each, queued inside each consumer, whatever its speed.

   </details>

3. <!-- q: mcq id="690c46b3" -->
   What does an exchange do with a message when no queue is bound to it?

   - [ ] keeps it until a queue is bound
   - [ ] returns an error to the publisher
   - [x] drops it
   - [ ] sends it to the default queue

   <details><summary>Answer</summary>

   It drops it, and by default the publisher isn't told. Exchanges route; only queues store. That's why consumers declare and bind their queues at start-up, before messages are published.

   </details>

4. <!-- q: mcq id="2556ee91" -->
   When is auto ack a reasonable choice?

   - [ ] for payment requests
   - [ ] for order confirmations
   - [x] for frequent updates where a lost one is replaced by the next, such as a delivery rider's position every second
   - [ ] never

   <details><summary>Answer</summary>

   When losing a message costs nothing because a newer one is coming. It saves the ack round trip. For anything that must happen once, ack by hand after the work.

   </details>

5. <!-- q: open id="e88aba4d" -->
   A team's image-resizing consumers each handle about 20 images a second, but one of the four machines is much older and does 2. Users complain that some uploads take minutes to process while most take seconds. Explain what's happening, and the fix.

   <details><summary>Answer</summary>

   The consumers probably have no prefetch limit, or a large one, so RabbitMQ pushes each machine about a quarter of the images as they arrive. The old machine builds up a long line of images it holds but can't get to, while the fast ones sit idle. Those images wait minutes even though there's spare capacity. Setting a small prefetch (1, or a few) means each consumer only holds what it's working on, so the fast ones take most of the work and nothing waits behind the slow one.

   </details>

## Before moving on
<!-- bite: aa4d52e3-4987-4ba9-be17-218a703bb40c -->

Everything here was lost if RabbitMQ itself restarted: queues and messages lived in its memory and on a disk we never asked it to use. And `publish` returning `true` only meant the message left our program. In [[backend/10-messaging-and-async/04-rabbitmq-2/index|RabbitMQ 2]] we make queues and messages survive a restart, get the broker to confirm each message it has really stored, and route by topic.

## Related
<!-- bite: 79fa72a8-45b6-4c27-bbab-8c494e192676 -->

- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: leases and at-least-once in the job table, the same ideas as unacked messages.
- [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]]: queues, topics and back-pressure, in general.

## About this lesson
<!-- bite: be43c23f-d5fd-47cb-a3dd-b1d01591316c -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on RabbitMQ, backend section 10.
- **Checked (once run):** the lab runs against a throwaway RabbitMQ 4 (`rabbitmq:4-alpine`) with `amqplib` 2.4.3 and asserts: 100 messages with manual ack and prefetch 1 give 100 texts and an empty queue; a consumer that dies after 200 ms with a 20 ms provider sends 5 to 15 texts, leaving 0 in the queue with auto ack and 99 to 101 texted plus requeued with manual ack and prefetch 10; a 100 ms and a 10 ms consumer get 50 each and take at least 5,000 ms without a prefetch limit, and with prefetch 1 the fast one does at least 80 in under 2,000 ms; a fanout exchange puts 3 orders in each of 2 queues; 5 messages published to an exchange with no bound queue are accepted and lost. The "about 90 and 10, about 900 ms" is worked out, not measured: the fast consumer does 10 texts in the time the slow one does 1. Step 6 is the learner's own and isn't in the lab.
