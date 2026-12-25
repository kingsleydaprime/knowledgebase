---
id: 93348bb4-e21c-4d21-8243-dd91bf260c60
---

# Dead-Letter Queues 2: Dead-Letter Topics, Inspecting and Redriving

**Kafka has no dead-letter queue of its own, so a consumer copies a message it can't handle to a dead-letter topic and moves on; once the cause is found and fixed, the messages are sent back, or "redriven".**

## What a dead-letter topic is
<!-- bite: 5e137e48-27e5-4b2a-89e6-9a3af4dda2bf -->

In [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]], RabbitMQ moved a failing message aside by itself, because a queue can hand out its messages in any order. A Kafka partition can't: it's read in order, and the group's committed offset says "everything before this is done". If the message at offset 5 can't be handled, the consumer can't commit past it, and offsets 6 onwards wait, possibly for ever.

So the consumer does the moving itself. After a few tries, it copies the message to a separate **dead-letter topic** (DLT), with headers saying why it failed and where it came from, and carries on as if it had been handled. The partition keeps flowing.

Setting messages aside is half the job. The other half is **inspecting** them, finding the cause, and **redriving** them: sending them back to be handled once the cause is fixed. This lesson does all three on Mama Put's order topic.

## Before you start
<!-- bite: 587132d2-30ba-48e4-8d12-7006ac7108bd -->

You should have finished [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]] and [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]] (committed offsets and lag).

After this lesson you will be able to:

1. Explain how one bad message blocks a Kafka partition.
2. Send failed messages to a dead-letter topic with their reason and origin.
3. Group dead letters by error to find the cause.
4. Redrive only the messages a fix covers, and say what redriving does to ordering.

## Where we stopped
<!-- bite: e18a90aa-ecd1-4895-8104-179c8214f12a -->

`jobs/deadletter.ts` dead-letters texts in RabbitMQ. Today we add `dlt.ts` for Kafka: a consumer with a dead-letter topic, a reader for dead letters, a count by error, and a redrive. The lab's 20 orders have three problems: offsets 5 and 12 have phones written `+234…`, which the handler doesn't accept yet, and offset 17 is for ofada stew, which isn't on the menu.

## Think of it like this
<!-- bite: 3b47e6ba-9183-4a40-b879-8836299efec9 -->

The three order books from Kafka 1 are read one line at a time, with a bookmark. On line 5, an order's phone number is written the international way and the cook can't read it. She won't move the bookmark past a line she hasn't done, so she stares at line 5 all evening while the rest of the book waits.

The new rule: try a line three times, then copy it onto a "problem" sheet with a note ("can't read the number, book 1, line 5") and carry on. At closing, Mama Put reads the sheet: two lines with international numbers and one for ofada stew. She teaches the cook to read international numbers and copies those two lines into the back of the book. Ofada stew stays on the sheet until she decides whether to cook it.

**Where the picture stops working.** The copied lines go to the back of the book, after newer orders. If a customer's later order was already cooked, their earlier one is now cooked after it.

## Terms used in this lesson
<!-- bite: d8fcb75d-2bb5-424f-b389-d1a5f8782aa9 -->

1. **Dead-letter topic (DLT)**: This is a Kafka topic, here `orders.dlt`, that holds copies of messages a consumer gave up on, with headers saying why.
2. **Headers**: These are key-value pairs sent with a Kafka message, beside its key and value. Here they carry the error and the original topic, partition and offset.
3. **Lag**: This is how far a consumer group is behind: the end offset minus the committed offset, per partition.
4. **Redrive**: This is sending dead letters back to their original topic or queue to be handled again, after the cause is fixed.
5. **Blocked partition**: This is a partition whose consumer can't get past one message, so its lag grows.

## Step 1: the code
<!-- bite: 10d96194-0e88-42c9-95f4-35363f1c2e33 -->

Create `dlt.ts`:

```ts
import type { Kafka, Producer } from "kafkajs";

export type Order = { id: number; phone: string; dish: string };
export type DeadLetter = { order: Order; error: string; from: string };

// Read `topic` and handle each order. A failure is retried `tries` times on the spot; if it still fails, the
// message is copied to `<topic>.dlt` with headers saying why it failed and where it came from, and the consumer
// moves on. Kafka reads a partition in order, so without this one bad message would stop the whole partition.
export async function consumeWithDlt(kafka: Kafka, producer: Producer, groupId: string, topic: string,
                                     handle: (o: Order) => Promise<void>, tries: number) {
  const consumer = kafka.consumer({ groupId });
  await consumer.connect();
  await consumer.subscribe({ topic, fromBeginning: true });
  await consumer.run({
    eachMessage: async ({ partition, message }) => {
      let error = "";
      for (let t = 1; t <= tries; t++) {
        try {
          await handle(JSON.parse(message.value!.toString()));
          return;
        } catch (e) {
          error = (e as Error).message;
        }
      }
      await producer.send({
        topic: `${topic}.dlt`,
        messages: [{
          key: message.key,
          value: message.value,
          headers: { error, "original-topic": topic, "original-partition": String(partition),
                     "original-offset": message.offset },
        }],
      });
    },
  });
  return consumer;
}

// Read the first `count` dead letters of `topic`, with a throwaway group, so reading them changes nothing.
export async function deadLetters(kafka: Kafka, topic: string, count: number): Promise<DeadLetter[]> {
  const consumer = kafka.consumer({ groupId: `inspect-${Date.now()}` });
  await consumer.connect();
  await consumer.subscribe({ topic: `${topic}.dlt`, fromBeginning: true });
  const got: DeadLetter[] = [];
  await new Promise<void>((done) => {
    consumer.run({
      eachMessage: async ({ message }) => {
        const h = message.headers!;
        got.push({ order: JSON.parse(message.value!.toString()), error: String(h.error),
                   from: `${h["original-topic"]}/${h["original-partition"]}@${h["original-offset"]}` });
        if (got.length === count) done();
      },
    });
  });
  await consumer.disconnect();
  return got;
}

// How many dead letters there are of each error: the first thing to look at.
export function byError(letters: DeadLetter[]): Record<string, number> {
  const counts: Record<string, number> = {};
  for (const l of letters) counts[l.error] = (counts[l.error] ?? 0) + 1;
  return counts;
}

// Once the cause is fixed, send back the dead letters the fix covers, to the end of the original topic.
// The rest stay in the dead-letter topic. Returns how many were sent back.
export async function redrive(producer: Producer, topic: string, letters: DeadLetter[],
                              fixed: (l: DeadLetter) => boolean): Promise<number> {
  const back = letters.filter(fixed);
  if (back.length > 0) {
    await producer.send({
      topic,
      messages: back.map((l) => ({ key: l.order.phone, value: JSON.stringify(l.order),
                                   headers: { "redriven-from": l.from } })),
    });
  }
  return back.length;
}
```

**Done when** `dlt.ts` exists.

## Step 2: a blocked partition
<!-- bite: b7a40650-1528-413e-9c76-64b2f78fdb5b -->

Make a topic `orders` with 1 partition and publish the 20 orders. Write a handler that throws `invalid phone number` unless the phone is 11 digits starting with 0, and `unknown dish: …` for a dish not on the menu. Run it with a plain kafkajs consumer, no dead-letter topic, for 8 seconds, then look at which orders were handled and the group's committed offset (`admin.fetchOffsets`).

<details><summary>What you should see</summary>

Orders 0 to 4, and a committed offset of 5 at most. When the handler throws, kafkajs retries the message, then restarts the consumer, which starts again at the committed offset: order 5, which fails again. Lag should sit at 15 and grow with every new order. In production this looks like "the SMS service stopped" with no error rate to speak of: one error, repeated.

</details>

![One partition of 20 orders: the consumer handles 0 to 4, fails on offset 5 for ever, and the committed offset stays at 5 while offsets 6 to 19 wait](../../images/bq-stuck.svg)

**Done when** you've seen the partition stop at offset 5.

## Step 3: with a dead-letter topic
<!-- bite: bd7e8445-cdfb-4a81-b545-786e09081b3b -->

Make `orders` and `orders.dlt`, publish the 20 orders again, and run `consumeWithDlt` with 3 tries. Wait for it, then read the committed offset and the dead letters.

<details><summary>What you should see</summary>

17 orders handled, a committed offset of 20, so no lag, and 3 dead letters from `orders/0@5`, `orders/0@12` and `orders/0@17`, each with its error.

</details>

![The consumer tries each order up to 3 times; a failure is copied to orders.dlt with its error and original offset, and the consumer carries on](../../images/bq-dlt.svg)

The 3 tries are for temporary failures, such as a provider timing out for a moment. Keep them few and quick: while the consumer retries, the partition waits. For longer waits, send the message to a retry topic (`orders.retry.1m`) whose consumer handles it after a delay, the Kafka version of Dead-Letter Queues 1's wait queue. As in Dead-Letter Queues 1, an error you know is permanent should go straight to the DLT without retrying.

**Done when** the consumer reached offset 20 with 3 dead letters.

## Step 4: what's in there
<!-- bite: f5445fff-aa34-4b83-8a37-a65fea9aec40 -->

Call `byError` on the dead letters.

<details><summary>What you should see</summary>

`invalid phone number: 2`, `unknown dish: ofada stew: 1`.

</details>

That count is the whole investigation in most cases. 4,000 dead letters with one error almost always means one cause: a bug, a bad deploy, a partner who changed their format. Here, two customers wrote their numbers as `+234…`, which is a perfectly good phone number; the handler is wrong, not the data. The ofada stew order is a different kind of problem: the menu changed, and someone has to decide what happens to that order.

**Done when** you have the count by error.

## Step 5: fix, then redrive
<!-- bite: 0eaf8733-575c-4e92-b31f-34ee15637a3e -->

Change the handler to turn `+234…` into `0…` before checking. Start the consumer again in the same group (it carries on from offset 20), and redrive the dead letters whose error is `invalid phone number`. Which orders are handled, and where did they go?

<details><summary>What you should see</summary>

`redrive` returns 2, and orders 5 and 12 are handled. The topic's end offset is now 22: the redriven orders are new messages at offsets 20 and 21. The ofada stew order stays in `orders.dlt`.

</details>

![Redrive: after the fix, the two phone-number dead letters are sent back to the end of orders as offsets 20 and 21 and handled; the ofada stew one stays](../../images/bq-redrive.svg)

Three rules for redriving. **Fix first**: redriving before the fix just fills the DLT again. **Redrive what the fix covers**, filtered by error, not everything. **Mind the order**: redriven messages go to the end, after newer ones. If customer 5 had cancelled that order at offset 15, the redriven "placed" now arrives after the "cancelled", so handlers must check current state (is this order still open?) rather than trust arrival order. The DLT itself is never edited: redriven messages stay there, and a `redriven-from` header on the copy links them.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py dead-letter-queues-2/typescript` starts a throwaway Kafka in podman (or Docker), runs the checks, and checks this page still shows the same code.

**Done when** orders 5 and 12 were handled after the fix.

## Step 6: your turn
<!-- bite: 9c728df0-50cc-4b10-8aee-89b140f47e9f -->

On your own, without the lab: the job table from [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]] has its own dead letters: jobs with status `failed`. Write the two queries an operator needs: a count of failed jobs by `last_error`, and a redrive that sets jobs with one given error back to `queued`, with `attempts = 0` and `run_at = now()`.

<details><summary>What you should see</summary>

`SELECT last_error, count(*) FROM jobs WHERE status = 'failed' GROUP BY last_error ORDER BY count(*) DESC;` and `UPDATE jobs SET status = 'queued', attempts = 0, run_at = now() WHERE status = 'failed' AND last_error = $1;`. In a table, redriving is one `UPDATE`, and the jobs keep their place by id. Every system in this section has the same two operations: count by reason, and send back by reason. Whatever broker you use, build both before you need them, along with an alert when the dead letters stop being zero.

</details>

**Done when** both queries work on [[backend/10-messaging-and-async/02-queues-and-workers-2/index|lesson 02]]'s table.

## Check your understanding
<!-- bite: e1597a3e-a133-4078-9067-d26a3746fbf8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e4d782c9" -->
   A Kafka consumer's handler throws on one message every time, and there's no dead-letter topic. What happens to the partition?

   - [ ] Kafka skips the message after a few tries
   - [x] the consumer can't commit past it, so the messages after it in that partition wait, and lag grows
   - [ ] the message moves to the end of the partition
   - [ ] the other partitions stop too

   <details><summary>Answer</summary>

   Kafka has no per-message "give up": the group's committed offset is one number per partition. The consumer keeps failing on the same offset and never gets past it. Other partitions, read by the same or other members, carry on.

   </details>

2. <!-- q: exact id="5a75280f" answer="500" -->
   A topic's partition has end offset 500, and after a redrive of 2 dead letters to it, the end offset is 502. At which offset is the first redriven message?

   <details><summary>Answer</summary>

   Offset 500. Redriven messages are new messages appended to the end: 500 and 501.

   </details>

3. <!-- q: mcq id="e5cb14c7" -->
   A DLT has 3,000 messages with the error `invalid phone number`, all from the last 2 hours. What's the most likely cause?

   - [ ] 3,000 customers mistyped their phone numbers at once
   - [x] a change, such as a deploy or a partner's new format, made a valid number look invalid
   - [ ] Kafka corrupted the messages
   - [ ] the DLT is full

   <details><summary>Answer</summary>

   Many dead letters with one error in a short time almost always share one cause. Look at what changed 2 hours ago. The fix is usually in the code, after which all 3,000 can be redriven.

   </details>

4. <!-- q: mcq id="ffbe0967" -->
   Why should a redrive send back only the dead letters the fix covers?

   - [ ] Kafka limits how many messages can be redriven
   - [x] the others will just fail again and land back in the DLT, adding noise and repeated work
   - [ ] redriven messages can't be redriven again
   - [ ] to keep the DLT empty

   <details><summary>Answer</summary>

   A message whose cause isn't fixed fails the same way, gets retried, and returns to the DLT as a new copy, so the DLT grows and the next inspection is harder. Filter by error, and leave the rest for their own fix or decision.

   </details>

5. <!-- q: open id="d37b459e" -->
   Mama Put's "order placed" for customer 5 is dead-lettered on Monday. On Tuesday the customer places another order, which is handled. On Wednesday the bug is fixed and Monday's order is redriven. Explain what could go wrong, and how the handler should guard against it.

   <details><summary>Answer</summary>

   The redriven Monday order arrives after Tuesday's, so anything that assumes events arrive in order can go wrong: a "latest order" field set to Monday's, a reminder sent for an order the customer has already received, or a text that reads as if they'd just ordered again. The handler should check current state rather than trust arrival order: compare the order's own timestamp or version with what's stored and don't overwrite newer data with older, skip orders that are already closed, and use the order id as an idempotency key so nothing is done twice. For a stale enough order, it may be better to record it without notifying anyone, which is a product decision, and a reason to look at dead letters within hours, not days.

   </details>

## Before moving on
<!-- bite: f3d269fe-3d56-470e-b1e3-e065f38fa19e -->

That completes the section: jobs in a table, RabbitMQ, Kafka and Service Bus, and what to do with the messages none of them could deliver. One gap was left open on purpose. A service that saves an order in PostgreSQL and then publishes an event to a broker can do one without the other, as [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]]'s last step showed. The outbox pattern, in section 12 (Microservices), closes it. Next in the course is section 11, System Design.

## Related
<!-- bite: eefe4930-6601-4dd2-9f35-818b61934901 -->

- [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]]: dead letters in RabbitMQ, and sorting temporary from permanent failures.
- [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]: committed offsets, lag and replay.
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: the job table's `failed` status.

## About this lesson
<!-- bite: 999e8c84-7e10-4470-b05a-d73354bd7f89 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on dead-letter queues, backend section 10.
- **Checked (once run):** the lab runs against a throwaway single-node Kafka 4.1.1 with `kafkajs` 2.2.4, on one partition of 20 orders with bad phones at offsets 5 and 12 and an unknown dish at 17, and asserts: with no dead-letter topic, only orders 0 to 4 are handled in 8 seconds and the committed offset is at most 5; with `consumeWithDlt` and 3 tries, 17 are handled, the committed offset is 20, and `orders.dlt` holds 3 letters from offsets 5, 12 and 17, counting 2 `invalid phone number` and 1 `unknown dish: ofada stew`; after normalising `+234` numbers and redriving that error, 2 are sent back, orders 5 and 12 are handled, and the topic's end offset is 22. Step 6 is the learner's own and isn't in the lab.
