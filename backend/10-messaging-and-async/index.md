# 10. Messaging and Async

**This section is about work that happens after the request has been answered: jobs handed to workers, and messages passed between services through a broker, with what happens when they fail, run twice or never arrive.**

## Lessons

Each lesson grows `jobs/`, beside `store/` and `cache/` from earlier sections. Its lab runs against a throwaway PostgreSQL and, from lesson 03, a real broker in a container (RabbitMQ, Kafka or the Service Bus emulator), so every duplicate, retry and lost message in a lesson is measured. Lessons 03 to 09 are written but their labs haven't been run yet; each says so at the end.

### Queues and workers

1. [[backend/10-messaging-and-async/01-queues-and-workers-1/index|01 — Queues and Workers 1: A Job Table and Workers That Share It]]: the text that took 1,130 ms inside 50 requests taking 260 ms as jobs, 4 naive workers turning 100 jobs into 397 texts, and `SKIP LOCKED` making it exactly 100 in about a quarter of the time.
2. [[backend/10-messaging-and-async/02-queues-and-workers-2/index|02 — Queues and Workers 2: Crashes, Retries and Shutting Down]]: leases that hand a dead worker's job to another, a slow job texting twice without a heartbeat, retries after 100, 200 and 400 ms, giving up after 5 attempts, and stopping on `SIGTERM`.

### RabbitMQ

3. [[backend/10-messaging-and-async/03-rabbitmq-1/index|03 — RabbitMQ 1: Exchanges, Queues and Acknowledgements]]: an exchange copying each order into two queues, a consumer that dies after 200 ms losing about 90 messages with auto ack and handing them back with manual ack, and prefetch 1 turning a 5,000 ms run into about 900 ms.
4. [[backend/10-messaging-and-async/04-rabbitmq-2/index|04 — RabbitMQ 2: Surviving a Restart, Confirms and Topics]]: 0 of 100 messages left after a restart without `persistent` and 100 with it, publisher confirms catching 90 messages a plain channel lost silently, and a topic exchange routing 7 events as 3, 7 and 3.

### Kafka

5. [[backend/10-messaging-and-async/05-kafka-1/index|05 — Kafka 1: A Log Split Into Partitions]]: 300 events in 3 partitions as 120, 120 and 60, a key keeping each customer in one partition, and two groups reading the same log with their own bookmarks.
6. [[backend/10-messaging-and-async/06-kafka-2/index|06 — Kafka 2: Consumer Groups, Commits and Replay]]: partitions shared out as members join, a crash at offset 60 repeating 10 messages when committing after the work and losing 15 when committing before, and a report rebuilt from the start to the same ₦748,500.

### Azure Service Bus

7. [[backend/10-messaging-and-async/07-azure-service-bus/index|07 — Azure Service Bus: A Managed Broker With Sessions and Schedules]]: locked messages and delivery counts, sessions keeping one customer in order, a filtered subscription, scheduled messages and duplicate detection, against the emulator.

### Dead-letter queues

8. [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|08 — Dead-Letter Queues 1: Poison Messages in RabbitMQ]]: one bad text blocking a queue for ever, RabbitMQ 4 silently deleting it after 21 tries, and a delivery limit of 3 with a dead-letter exchange keeping it in `sms.dead` with its reason.
9. [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|09 — Dead-Letter Queues 2: Dead-Letter Topics, Inspecting and Redriving]]: a Kafka partition stuck at offset 5, a dead-letter topic letting 17 of 20 orders through, a count by error, and a redrive of the 2 the fix covers.

## By the end you'll be able to

By the end of this section you will be able to:

- move slow work into a job table with workers, leases and retries;
- use RabbitMQ exchanges, queues, acknowledgements, confirms and topics;
- use Kafka partitions, consumer groups, commits and replay;
- use Azure Service Bus sessions and schedules;
- catch poison messages in dead-letter queues and redrive them.

## Go deeper elsewhere

- [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]] in the Architecture subject: queues, topics, logs, at-least-once delivery and back-pressure, with a broker built from scratch.
- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: row locks and `FOR UPDATE`, which the job table's claim is built on.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** 7 of the 9 lessons' labs have not been run yet; each says so at the end.
