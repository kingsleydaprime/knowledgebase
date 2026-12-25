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
