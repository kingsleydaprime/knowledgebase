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
