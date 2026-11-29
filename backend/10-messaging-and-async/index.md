# 10. Messaging and Async

**This section is about work that happens after the request has been answered: jobs handed to workers, and messages passed between services through a broker, with what happens when they fail, run twice or never arrive.**

## Lessons

Each lesson grows `jobs/`, beside `store/` and `cache/` from earlier sections. Its lab runs against a throwaway PostgreSQL and, from lesson 03, a real broker in a container (RabbitMQ or Kafka), so every duplicate, retry and lost message in a lesson is measured.

### Queues and workers

1. [[backend/10-messaging-and-async/01-queues-and-workers-1/index|01 — Queues and Workers 1: A Job Table and Workers That Share It]]: the text that took 1,130 ms inside 50 requests taking 260 ms as jobs, 4 naive workers turning 100 jobs into 397 texts, and `SKIP LOCKED` making it exactly 100 in about a quarter of the time.
2. [[backend/10-messaging-and-async/02-queues-and-workers-2/index|02 — Queues and Workers 2: Crashes, Retries and Shutting Down]]: leases that hand a dead worker's job to another, a slow job texting twice without a heartbeat, retries after 100, 200 and 400 ms, giving up after 5 attempts, and stopping on `SIGTERM`.

### Still to write

These are planned, in this order:

3. **RabbitMQ 1**: exchanges, queues and bindings, acknowledgements, and prefetch spreading work over consumers.
4. **RabbitMQ 2**: durable queues and persistent messages surviving a broker restart, publisher confirms, and routing by topic.
5. **Kafka 1**: a topic as a log split into partitions, keys keeping one customer's events in order, and offsets.
6. **Kafka 2**: consumer groups and rebalancing, committing offsets before or after the work, and replaying old events.
7. **Azure Service Bus**: peek-lock, sessions, topics with subscriptions, duplicate detection and scheduled messages, against the Service Bus emulator.
8. **Dead-Letter Queues 1**: poison messages, a maximum delivery count, and RabbitMQ's dead-letter exchange.
9. **Dead-Letter Queues 2**: dead-letter topics in Kafka, looking at what failed, and sending it back for another try.

## Go deeper elsewhere

- [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]] in the Architecture subject: queues, topics, logs, at-least-once delivery and back-pressure, with a broker built from scratch.
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: row locks and `FOR UPDATE`, which the job table's claim is built on.

## Related
- [[backend/index|Backend course]]
