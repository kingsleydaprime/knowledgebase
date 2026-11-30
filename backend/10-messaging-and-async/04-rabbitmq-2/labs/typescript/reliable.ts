import amqp from "amqplib";

export type Sms = { phone: string; text: string };

// Two ways to declare the sms queue, the second safer than the first.
//   classic:  a classic queue. It survives a restart (durable), but only messages published as persistent do.
//   quorum:   a quorum queue. Every message is written to disk, and on a cluster copied to other nodes,
//             before RabbitMQ confirms it. The recommended queue type for work that matters.
export async function declareSms(ch: amqp.Channel, kind: "classic" | "quorum") {
  const args = kind === "quorum" ? { "x-queue-type": "quorum" } : {};
  await ch.assertQueue("sms", { durable: true, arguments: args });
}

export function publish(ch: amqp.Channel, sms: Sms, persistent: boolean): boolean {
  return ch.sendToQueue("sms", Buffer.from(JSON.stringify(sms)), { persistent });
}

// Publisher confirms: on a confirm channel, RabbitMQ answers every message with an ack once it has stored it
// (on disk, for a persistent message in a durable queue), or a nack if it refused it.
// Here we count both, so the caller knows exactly which messages it must send again.
export async function publishConfirmed(ch: amqp.ConfirmChannel, queue: string, messages: Sms[]) {
  let acked = 0;
  const refused: Sms[] = [];
  await Promise.all(messages.map((m) => new Promise<void>((done) => {
    ch.sendToQueue(queue, Buffer.from(JSON.stringify(m)), { persistent: true }, (err) => {
      if (err) refused.push(m);
      else acked++;
      done();
    });
  })));
  return { acked, refused };
}

// A topic exchange routes by a key made of words separated by dots, here order.<event>.<area>.
// In a binding, * stands for exactly one word and # for zero or more.
export async function orderTopics(ch: amqp.Channel) {
  await ch.assertExchange("order-events", "topic");
  const bindings: [string, string][] = [
    ["sms", "order.placed.*"],          // text the customer when any order is placed
    ["audit", "order.#"],               // keep a record of every order event
    ["yaba-kitchen", "*.*.yaba"],       // the Yaba kitchen hears about every Yaba order event
  ];
  for (const [queue, pattern] of bindings) {
    await ch.assertQueue(queue, { durable: true });
    await ch.bindQueue(queue, "order-events", pattern);
  }
}
