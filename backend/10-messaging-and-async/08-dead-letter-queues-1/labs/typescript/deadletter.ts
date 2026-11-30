import amqp from "amqplib";

export type Sms = { phone: string; text: string };

// An error retrying can't fix: bad data, a missing customer, a bug. Throw this to send a message straight
// to the dead letters instead of trying it again.
export class Permanent extends Error {}

// The sms queue, set up so a message it gives up on moves to sms.dead instead of vanishing:
//   x-queue-type quorum:       a quorum queue counts each message's deliveries
//   x-delivery-limit:          after this many returns, the message is dead-lettered instead of delivered again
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

// A consumer that sorts failures. A temporary failure is nacked with requeue, so it's tried again (and the queue's
// delivery limit stops it trying for ever). A Permanent one is nacked without requeue: rejected for good, which
// sends it to the dead-letter exchange at once.
export async function consumeSorting(ch: amqp.Channel, queue: string, handle: (sms: Sms) => Promise<void>) {
  await ch.prefetch(1);
  await ch.consume(queue, async (msg) => {
    if (!msg) return;
    try {
      await handle(JSON.parse(msg.content.toString()));
      ch.ack(msg);
    } catch (e) {
      ch.nack(msg, false, !(e instanceof Permanent));
    }
  });
}

// Why a message was dead-lettered, from the x-death header RabbitMQ adds:
// "rejected" (nacked without requeue), "delivery_limit", "expired" (its TTL ran out) or "maxlen" (queue full).
export function deathReason(msg: amqp.Message): string | undefined {
  const deaths = msg.properties.headers?.["x-death"] as { reason: string }[] | undefined;
  return deaths?.[0]?.reason;
}
