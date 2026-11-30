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
