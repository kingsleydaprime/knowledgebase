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
