---
id: f229755f-63f4-46d5-9796-ed153e2feaf2
---

# Kafka 2: Consumer Groups, Commits and Replay

**A consumer group shares a topic's partitions among its members and remembers how far it got by committing offsets; when you commit, before or after the work, decides whether a crash repeats work or loses it.**

## What a consumer group does
<!-- bite: 977b08eb-48f1-46c0-a3a7-f154d017193f -->

In [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]] one consumer read a whole topic. To share the work, you start several consumers with the same **group id**. Kafka gives each partition to exactly one member of the group, so the members read different parts of the topic at the same time, and each partition is still read in order.

The group also has to remember where it got to. Kafka doesn't track which messages were handled; the group **commits** an offset per partition, "the next message to read is number 50", and after a restart it carries on from there. When that commit happens, before or after the work, decides what a crash costs.

This lesson watches partitions move between members as they join, crashes a consumer between its work and its commit both ways round, and uses the fact that Kafka keeps everything to rebuild a report from scratch.

## Before you start
<!-- bite: 8b26fc35-0724-45fa-938e-11c2e2c423bb -->

You should have finished [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]]: topics, partitions, keys and offsets.

After this lesson you will be able to:

1. Explain how a group shares partitions, and why members beyond the partition count sit idle.
2. Say what a rebalance is and when it happens.
3. Choose between committing before and after the work, knowing what each loses.
4. Replay a topic by resetting a group's offsets.

## Where we stopped
<!-- bite: 19a6b3b8-3f59-4c9b-b880-04692d471000 -->

`jobs/events.ts` publishes keyed order events and reads them back. Today we add `groups.ts`: a group member that reports which partitions it holds, and a reader that commits offsets by hand. The lab uses the same throwaway Kafka.

## Think of it like this
<!-- bite: 903eca9d-43df-44f9-8db9-712c846013f7 -->

The three order books from Kafka 1 are shared by whoever is cooking. With one cook, she reads all three books. When a second cook arrives, Mama Put takes one book from the first cook and hands it to the second. A third cook gets a book too. A fourth cook stands around: there are only three books, and two cooks can't share one without muddling its order.

Each cook moves a bookmark as she goes. A careful cook moves it after cooking a page's orders: if she faints, the next cook redoes that page, and a few plates are cooked twice. A hasty cook moves it before cooking: if she faints, the next cook starts after the bookmark, and those orders are never cooked.

**Where the picture stops working.** Handing books around isn't instant: while Kafka moves partitions between members (a rebalance), nobody in the group reads for a moment.

## Terms used in this lesson
<!-- bite: ef5928ed-8bb6-4eac-bfa8-b4cf59052e63 -->

1. **Group member**: This is one consumer in a consumer group. Each member is given some of the topic's partitions.
2. **Rebalance**: This is Kafka sharing the partitions out again because a member joined, left or stopped responding.
3. **Committed offset**: This is the offset a group has saved for a partition: the next message it will read there after a restart.
4. **At-least-once**: This is committing after the work, so a crash repeats some work but never skips any.
5. **At-most-once**: This is committing before the work, so a crash skips some work but never repeats any.
6. **Replay**: This is reading messages again from an earlier offset, possibly the start, for example to rebuild a report.

## Step 1: the code
<!-- bite: ff2b1813-de45-4cd2-9c7d-d23c7938a0c5 -->

Create `groups.ts`:

```ts
import { Kafka, type Consumer } from "kafkajs";

export type Event = { phone: string; seq: number; kobo: number };
type Handle = (e: Event, offset: number) => Promise<void>;

// Join `groupId` and read `topic`. Kafka shares the topic's partitions out among the group's members, and
// `assigned` always holds this member's current share, updated after every rebalance.
export async function member(kafka: Kafka, groupId: string, topic: string, handle: Handle) {
  const consumer = kafka.consumer({ groupId });
  const me = { consumer, assigned: [] as number[] };
  consumer.on(consumer.events.GROUP_JOIN, (e) => { me.assigned = e.payload.memberAssignment[topic] ?? []; });
  await consumer.connect();
  await consumer.subscribe({ topic, fromBeginning: true });
  await consumer.run({ eachMessage: async ({ message }) => handle(JSON.parse(message.value!.toString()), Number(message.offset)) });
  return me;
}

// Read with offsets committed by hand, never automatically, so we choose what a crash costs.
//   "after":  handle a batch, then commit. A crash between the two means the batch is handled again.
//   "before": commit, then handle. A crash between the two means the rest of the batch is never handled.
// `crashAt` makes the consumer stop dead, without committing, when it reaches that offset.
export async function reader(kafka: Kafka, groupId: string, topic: string, handle: Handle,
                             o: { commit: "after" | "before"; every: number; crashAt?: number }): Promise<Consumer> {
  const consumer = kafka.consumer({ groupId });
  await consumer.connect();
  await consumer.subscribe({ topic, fromBeginning: true });
  let dead = false;
  const commit = (offset: number) =>
    consumer.commitOffsets([{ topic, partition: 0, offset: String(offset) }]); // the next offset to read
  await consumer.run({
    autoCommit: false,
    eachMessage: async ({ message }) => {
      const offset = Number(message.offset);
      if (dead) return;
      if (offset === o.crashAt) { dead = true; return; }        // the process dies here
      const event = JSON.parse(message.value!.toString());
      const batchEnd = Math.floor(offset / o.every) * o.every + o.every;
      if (o.commit === "before" && offset % o.every === 0) await commit(batchEnd);
      await handle(event, offset);
      if (o.commit === "after" && (offset + 1) % o.every === 0) await commit(offset + 1);
    },
  });
  return consumer;
}
```

## Step 1: what each part does
<!-- bite: 94163adf-3cb2-4391-a046-6aa448fdbe39 -->

1. **`member`** joins a group and listens for `GROUP_JOIN`, which kafkajs fires after every rebalance with this member's partitions.
2. **`reader`** turns off kafkajs's automatic commits (`autoCommit: false`), so offsets are saved only when the code says so. A committed offset means "the next one to read", hence `offset + 1`.
3. **"after"** commits once every 25 messages have been handled. **"before"** commits the end of each batch of 25 as the batch starts.
4. **`crashAt`** stands in for the process dying: from that offset on, nothing is handled and nothing is committed.

**Done when** `groups.ts` exists.

## Step 2: members join one by one
<!-- bite: e50676fa-a340-4a6e-9eea-0c0729a8abaf -->

Make a topic with 3 partitions. Start one `member` in group `kitchen`, wait for its share, then a second, a third and a fourth, writing down each member's number of partitions after every join.

<details><summary>What you should see</summary>

3; then 2 and 1; then 1, 1 and 1; then 1, 1, 1 and 0. The fourth member gets nothing: a partition goes to one member at a time, so a group can't use more members than the topic has partitions. Each join paused the group for a moment while the partitions were shared out again.

</details>

![Three partitions shared as members join: 3; 2 and 1; 1, 1 and 1; and with a fourth member, 1, 1, 1 and 0](../../images/bq-groups.svg)

So the partition count is the most consumers a group can ever use. That's another reason, besides keys, to choose it with room to grow.

**Done when** you've seen the fourth member idle.

## Step 3: commit after the work
<!-- bite: 48971c21-aa52-4c0b-b38f-fefe8c1a076d -->

Make a topic with 1 partition and 100 events. Run `reader` with `commit: "after"`, `every: 25` and `crashAt: 60`, counting how many times each offset is handled. Once it stops, start a second `reader` in the same group with no crash, and let it finish. Predict how many offsets are handled twice and how many never.

<details><summary>What you should see</summary>

10 twice, 0 never. The first reader handled 0 to 59 but had only committed 50 (after offset 49). The second started at 50, so 50 to 59 were handled again.

</details>

## Step 4: commit before the work
<!-- bite: 156d4ee8-da5e-4363-956e-e900734d1c15 -->

Do the same with `commit: "before"`.

<details><summary>What you should see</summary>

0 twice, 15 never. When the first reader reached offset 50, it committed 75 before handling the batch. It handled 50 to 59 and died at 60, so the second reader started at 75, and 60 to 74 were never handled.

</details>

![A crash at offset 60, committing every 25: committing after the work handles 50 to 59 twice; committing before it never handles 60 to 74](../../images/bq-commit.svg)

Commit after the work, and make the work safe to repeat, almost always. Repeated work can be made harmless with an idempotency key or an upsert; skipped work is just gone. Committing more often shrinks the repeat, at the cost of more commits. kafkajs's automatic commits only save offsets of messages whose handler has returned, so they're at-least-once too.

**Done when** you've seen 10 repeated and 15 lost.

## Step 5: replay
<!-- bite: aeae3aea-9e5f-4ed4-acff-de2ee5105e35 -->

Make a topic with 3 partitions and 300 events, each with an amount. Run a `member` in group `takings` that adds up the amounts. Disconnect it, reset the group to the start (`admin.resetOffsets({ groupId: "takings", topic, earliest: true })`), set the total back to 0, and run it again.

<details><summary>What you should see</summary>

₦748,500 both times. The events were all still there, so the report could be rebuilt from nothing.

</details>

![Replay: the takings group reads 300 events, its offsets are reset to the start, and it reads all 300 again to rebuild the same ₦748,500](../../images/bq-replay.svg)

This is how you fix a report with a bug: fix the code, empty the report, reset the group, and let it read everything again. It only works if the report is rebuilt from nothing. Replaying into a total that still holds the old numbers counts everything twice. And it only reaches as far back as the topic's retention.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py kafka-2/typescript` starts a throwaway Kafka in podman (or Docker), runs the checks, and checks this page still shows the same code.

**Done when** the replay gave the same total.

## Step 6: your turn
<!-- bite: 0d4bb3af-804b-4e0c-8ae5-5e364dfc0763 -->

On your own, without the lab: with the `kitchen` group from Step 2 reading a busy topic, stop one member with `kill -9` instead of `disconnect()`, and time how long its partitions go unread.

<details><summary>What you should see</summary>

About 30 seconds with kafkajs's defaults (`sessionTimeout: 30000`). A member that disconnects cleanly tells the group at once; one that dies just stops sending heartbeats, and Kafka waits out the session timeout before giving its partitions to the others. A shorter timeout notices faster, but a member that's only slow, say in a long garbage collection, gets thrown out and causes a rebalance it didn't need. Shutting down cleanly on `SIGTERM`, as in [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]], avoids the wait on every deploy.

</details>

**Done when** you've timed the gap.

## Check your understanding
<!-- bite: 392d77e8-8cc0-4f40-bca8-7d238514e353 -->

Try each one before you open the answer.

1. <!-- q: exact id="9999ce31" answer="4" -->
   A topic has 8 partitions. A group has 12 members. How many members get no partitions?

   <details><summary>Answer</summary>

   4. Each partition goes to one member, so 8 members get one each and the other 4 wait, ready to take over if one leaves.

   </details>

2. <!-- q: mcq id="9ba12900" -->
   A consumer commits after every 100 messages, after handling them. It crashes after handling message 250. Which messages are handled twice after the restart?

   - [ ] none
   - [ ] 0 to 250
   - [x] 200 to 250
   - [ ] 251 onwards

   <details><summary>Answer</summary>

   The last commit was 200, after message 199. The restart reads from 200, so 200 to 250, which were handled before the crash, are handled again.

   </details>

3. <!-- q: mcq id="be996b2d" -->
   Which commit order suits sending payment receipts by text?

   - [x] after the work, with the text provider given an idempotency key so a repeat isn't sent twice
   - [ ] before the work, so no customer ever gets two texts
   - [ ] it doesn't matter
   - [ ] never commit

   <details><summary>Answer</summary>

   After the work, so a crash repeats rather than skips: a customer missing their receipt is worse than a second one. The idempotency key then stops the repeat reaching the customer at all.

   </details>

4. <!-- q: mcq id="039ea277" -->
   A report total is wrong because of a bug. You fix the bug and reset the group to the start, but leave the stored total as it was. What happens?

   - [ ] the total is fixed
   - [x] every event is counted again on top of the old total, so it's roughly doubled
   - [ ] Kafka refuses to reset the offsets
   - [ ] nothing: the events were already read

   <details><summary>Answer</summary>

   Replay reads every event again, and the code adds each one to whatever is stored. Rebuild into an empty report, or make each update set rather than add.

   </details>

5. <!-- q: open id="90cd7062" -->
   A team runs 6 consumers on a topic with 6 partitions. During each deploy, which restarts the consumers one at a time, the lag (messages waiting) jumps for several minutes. Explain why, and two things that would help.

   <details><summary>Answer</summary>

   Each restart is a member leaving and another joining, so each causes rebalances, and with the default protocol the whole group stops reading while partitions are reassigned. Six restarts mean a dozen pauses. If the members are killed rather than shut down cleanly, each also waits out the session timeout before its partitions move. Help: shut down cleanly on `SIGTERM`, so a member leaves at once instead of after 30 seconds; use static group membership (`groupInstanceId`), so a member that comes back within the session timeout gets its own partitions back without a rebalance; and newer Kafka clients support cooperative rebalancing, which only moves the partitions that must move instead of stopping everyone.

   </details>

## Before moving on
<!-- bite: 0324e281-40f3-4769-abd0-e23a05150048 -->

RabbitMQ and Kafka run on servers you look after. On Azure, the managed broker is Azure Service Bus: queues and topics like RabbitMQ's, with ordering, scheduling and duplicate detection built in, and nothing to run. In [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]] we use it through its local emulator.

## Related
<!-- bite: 5dea732b-0322-46d9-93ef-08fb83f11380 -->

- [[backend/10-messaging-and-async/05-kafka-1/index|Kafka 1]]: topics, partitions, keys and offsets.
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]]: making repeated work harmless.
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: at-least-once and clean shutdown in a job table.

## About this lesson
<!-- bite: 45fc3dff-f46c-4ca3-974f-c90fb60939ad -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on Kafka, backend section 10.
- **Checked (once run):** the lab runs against a throwaway single-node Kafka 4.1.1 with `kafkajs` 2.2.4 and asserts: as 4 members join a group on a 3-partition topic, the shares are 3, 2+1, 1+1+1 and 1+1+1+0; on a 1-partition topic of 100, committing every 25 after the work and crashing at offset 60 handles 10 offsets twice and loses none, and committing before the work loses 15 and repeats none; replaying 300 events after resetting the group to the start gives the same total, ₦748,500, which is 300 × ₦1,000 plus ₦500 × the sum of `i mod 7` for i from 0 to 299 (₦448,500). kafkajs's 30-second session timeout is its documented default. Step 6 is the learner's own and isn't in the lab.
