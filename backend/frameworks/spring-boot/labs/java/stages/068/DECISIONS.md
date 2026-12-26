# Decisions

Why Mama Put is built the way it is. Newest first. Don't delete an old one, write a new one that replaces it.

## What carries our events: Redis Streams

**Decided:** we stay on Redis Streams (`EVENT_BUS=redis`). RabbitMQ and Kafka also work, and one setting changes it.

**Why**

- Redis is already there, and we already look after it.
- We have one program that listens, and a few events per minute.
- What we need for safety is in our own database: the outbox on one side, `messages` and `latest_news` on the other.

**What we give up**

- No pattern rules like "only `order.*`". Each group reads everything.
- History is short. The long one is our `outbox` table.
- Redis can lose about the last second in a power cut.

**We look at this again when**

- several programs want different events, or need many different queues: RabbitMQ.
- there are hundreds of events each second, or several teams want to read old events again: Kafka.
- everything moves to Azure: Azure Service Bus.
