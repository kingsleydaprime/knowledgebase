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
