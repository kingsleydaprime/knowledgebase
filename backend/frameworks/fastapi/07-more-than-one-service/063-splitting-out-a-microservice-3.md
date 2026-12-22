---
id: b463bf79-7da9-43d8-a026-f467612edff3
---

# Splitting Out a Microservice 3: Consumers and the Notifications Service

**A consumer group is a named group of readers sharing one stream.**

## Before you start
<!-- bite: a1925947-57af-4e49-8a5c-5b7c92f5282b -->

You should have the outbox and the relay publishing to `events:orders` from [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]], and the gRPC client with deadlines from [[backend/frameworks/fastapi/06-other-ways-to-talk/055-grpc-2|gRPC 2]].

After this lesson you will be able to:

1. Consume events with Redis Streams consumer groups, acking only after the work is done.
2. Recover messages a crashed copy was holding, and set aside ones that can never work.
3. Build the notifications service: handlers that ignore unknown events, skip repeats, and fetch fresh details from the API over gRPC.
4. Test each piece, and the contract between the services.

## What a consumer group is
<!-- bite: 4726185a-3987-4142-9fef-002e87ef251d -->

Part 2 got every event into a stream, at least once. Now someone has to read them: two copies sharing the work, a copy that crashes halfway, the same event twice. So how does a service listen without losing a receipt or sending two? **Each message goes to one member of the group, and the group remembers how far it has read, so a reader that was away picks up where it left off.** That's the "events must wait for him" from part 1's picture of the boy who calls names.

This is part 3 of 4. We read the stream with a consumer group, build the notifications service on top of it, see what leaves the API, and test it all.

## Where we stopped
<!-- bite: 5e249a6f-39ca-483d-9b45-f7a2f8e99c61 -->

Part 2 made the API publish every change as an event in `events:orders`, at least once, through the outbox and the relay. The `notifications/` folder is still empty, and receipts still come from the API's own worker.

## Terms used in this lesson
<!-- bite: c8b6f76d-7d4f-4042-a5ab-172655ba5e39 -->

1. **Consumer group**: This is a named group of readers sharing one stream. Each message goes to one member of the group, and the group remembers how far it has read.
2. **Acknowledge (ack)**: This is a consumer telling the stream "I've finished this message", so it isn't given out again.
3. **Pending**: This is a message given to a consumer that hasn't acked it yet. If that consumer crashes, the message stays pending until another one claims it.

## Step 1: consuming with consumer groups
<!-- bite: 80e7e40b-b1d6-4f53-b04b-90a80fbed0ab -->

A Redis Stream keeps its messages after they're read. A **consumer group** is a named reader with a bookmark: "group `notifications` has read up to message X". Several copies of the notifications service can join the same group; each message goes to **one** of them, and the group's bookmark moves on. A different group (the API's `partner-webhooks`) has its own bookmark and gets *every* message too.

On redis-py's async API, `xgroup_create`, `xreadgroup`, `xack` and `xautoclaim` are coroutines on the same client style as the cache and bus from earlier lessons:

```python
import json
import socket

import redis.asyncio as redis
from contracts.events import Envelope


class Consumer:
    def __init__(self, client: redis.Redis, group: str, handle, log=print):
        self._redis = client
        self._group = group
        self._name = socket.gethostname()          # this copy's consumer name
        self._handle = handle
        self._log = log

    async def ensure_group(self) -> None:
        try:
            await self._redis.xgroup_create("events:orders", self._group, id="$", mkstream=True)
        except redis.ResponseError as err:
            if "BUSYGROUP" not in str(err):
                raise                                # already exists: fine

    async def process(self, entries) -> None:
        for message_id, fields in entries:
            try:
                event = Envelope.model_validate_json(fields[b"event"].decode())
            except Exception:
                self._log(f"bad event, skipping {message_id}")
                await self._redis.xack("events:orders", self._group, message_id)
                continue
            try:
                await self._handle(event)
                await self._redis.xack("events:orders", self._group, message_id)
            except Exception as err:
                self._log(f"event handling failed, will retry {message_id} {event.type}: {err}")
                # not acked: it stays pending and is picked up again below

    async def loop(self, stop: asyncio.Event) -> None:
        await self.ensure_group()
        while not stop.is_set():
            # 1. Messages another copy took and never finished (it crashed): claim them after 60 s.
            _cursor, stuck, _deleted = await self._redis.xautoclaim(
                "events:orders", self._group, self._name, min_idle_time=60_000, start_id="0-0", count=10
            )
            if stuck:
                await self.process(stuck)
            # 2. New messages, waiting up to 5 s for some to arrive.
            result = await self._redis.xreadgroup(
                self._group, self._name,
                {"events:orders": ">"}, count=10, block=5000,
            )
            if result:
                await self.process(result[0][1])
```

What each command does, briefly:

1. **`XGROUP CREATE ... $ MKSTREAM`** creates the group once, starting from "now" (`$`), and creates the stream if it doesn't exist yet. Running it again gives a `BUSYGROUP` error, which just means "already there".
2. **`XREADGROUP ... STREAMS events:orders >`**: `>` means "messages nobody in my group has been given yet". `BLOCK 5000` waits up to 5 seconds for new ones instead of asking in a tight loop.
3. **`XACK` only after handling succeeded.** Until then the message is *pending*: given to this copy, not finished.
4. **`XAUTOCLAIM`**: if a copy crashed while holding messages, they stay pending forever. Every loop, we claim pending messages older than 60 seconds and handle them ourselves. That's Background Jobs 1's "stalled job", done by hand. A message that keeps failing would come back forever, so the practice below counts deliveries (`XPENDING` tells you the delivery count) and moves a message that's failed many times to a "dead letters" stream (`events:dead`) for a person to look at — the honest hand-made version of what Message Brokers 1 will buy from RabbitMQ.
5. **A bad message is acked and logged**, not retried. It will never become valid.
6. **One consumer reads in order**, but with two copies, messages are processed side by side, so order across copies isn't guaranteed. Our handlers don't depend on order (Step 2 checks what was already sent rather than trusting the order of events). If you ever need strict order per order, partition by order id. That's where systems like Kafka shine (Message Brokers 2).

Redis Streams are a good fit for Mama Put: already running, simple, fast. Bigger systems use Kafka, NATS JetStream or RabbitMQ for the same idea with more guarantees, more tools, and more to run. The patterns here (outbox, envelopes, groups, acks, idempotent handlers) carry over unchanged.

## Seeing two groups on one stream
<!-- bite: 31e61ccb-54b6-4590-b015-11715c9ebc63 -->

One stream, two groups, each with its own bookmark — and where a message goes when things go wrong.

![The stream events:orders feeds two consumer groups: in the group notifications, copy 1 and copy 2 share the messages so each event is handled once; the group partner-webhooks in the API worker gets every event too, with its own bookmark; a handed-out message stays pending until acked, a crashed copy's messages are reclaimed by XAUTOCLAIM after 60 seconds, and one that keeps failing goes to the dead stream for a person](../../../images/fa-consumer-groups.svg)

## Step 2: the notifications service
<!-- bite: 20226be4-09e9-45e8-9f4a-959c475163b1 -->

`notifications/` is a new uv package in the workspace, with its own FastAPI app — a second uvicorn entry point beside the API's, with its own lifespan and pools, the same composition-root habit as the API:

```text
notifications/
├── pyproject.toml
├── migrations/          (its own sequence, its own database)
│   ├── 001_sent_notifications.sql
│   └── 002_preferences.sql
└── app/
    ├── main.py          ← composition root: pool, redis, grpc clients, providers, consumer loop
    ├── consumer.py      ← the consumer group loop from Step 1
    ├── handlers.py      ← one function per event type
    ├── sent.py          ← sent_notifications: was_sent, record
    ├── clients/         ← gRPC clients for the API: menu, customers (batch 9's grpc.aio client)
    ├── providers/       ← mailer.py, sms.py (console versions for development)
    └── health.py        ← GET /health
```

`notifications/migrations/001_sent_notifications.sql`:

```sql
CREATE TABLE sent_notifications (
  event_id     uuid        NOT NULL,
  kind         text        NOT NULL,     -- 'receipt-email', 'ready-sms', ...
  customer_id  bigint      NOT NULL,
  sent_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (event_id, kind)
);
```

## Step 2 (continued): the handlers
<!-- bite: 219801fe-f44d-48d7-b6e7-e965eae24998 -->

One function per event type, and a rule for everything else:

```python
async def on_order_paid(event: Envelope) -> None:
    data = OrderPaidV1.model_validate(event.data)
    if await sent.was_sent(event.id, "receipt-email"):
        return
    customer, dish = await asyncio.gather(
        customers.get_contact(data.customer_id),       # gRPC, deadline-bound (batch 9 client)
        menu.get_dish(data.dish_id),
    )
    if not customer.email or not await preferences.wants_email(data.customer_id):
        return
    await mailer.send(
        to=customer.email,
        subject=f"Mama Put receipt for order {data.order_id}",
        text=f"Thank you, {customer.first_name}! {data.quantity} × {dish.name}, ₦{data.total_kobo // 100:,}.",
    )
    await sent.record(event.id, "receipt-email", data.customer_id)


async def handle(event: Envelope) -> None:
    if event.type == "order.paid" and event.version == 1:
        await on_order_paid(event)
    elif event.type == "order.ready" and event.version == 1:
        await on_order_ready(event)
    # Anything else: not for us. Returning normally acks it.
```

1. **Unknown types and versions are ignored**, not errors. The API will publish events notifications doesn't care about (`order.placed`), and new versions before notifications has learned them. Ignoring them is what lets the API change without asking notifications first.
2. **`was_sent` then send then `record`**: Background Jobs 1's receipt choice, kept deliberately. If the service crashes after sending but before recording, the message is redelivered and sent again. A duplicate receipt is better than none. The primary key `(event_id, kind)` stops normal repeats.
3. **Contact details come from the API**, fresh, at the moment of sending, via gRPC: a new `CustomersService.GetContact` in `proto/mamaput/customers/v1/customers.proto`, served by the API next to `MenuService` — one more servicer on the API's `grpc.aio` server from gRPC 1. It returns first name, email and phone, and nothing else.
4. **If a gRPC call fails, the handler throws**, the message isn't acked, and it's retried. The customer gets the receipt a little late. That's the whole point of the split: the API being briefly unreachable delays texts; it never loses them, and texts being slow never delays orders.

One warning before it runs: `GetContact` returns personal data to another service. Right now, anything that can reach port 50051 could call it. That's not acceptable for long, and it's the first thing Calling Other Services Safely 3 fixes, with service-to-service authentication. Until then, the port must stay on the internal network only.

Run it in a third terminal (`uv run --project notifications uvicorn app.main:app` from its folder, or the workspace equivalent):

Pay for an order (or send yourself a signed test webhook, Payments and Webhooks 2), and watch: the API commits the payment and the outbox row together; the relay publishes it; the notifications service reads it, calls the API over gRPC for the contact and dish name, and the console mailer prints the receipt.

## Step 3: what changes in the API
<!-- bite: c4a754d9-4df4-42aa-ac0e-6e8e8c213848 -->

1. **Deleted**: the `send_receipt` job's sending role, the `Mailer` sending path, the receipts part of the sweeper, the email provider's key. The API no longer sends any email at all. (The receipt job kind stays in the queue enum until the migration that drops it; notifications owns receipts now.)
2. **Added**: the outbox, the relay (in the worker), `add_to_outbox` in `mark_succeeded`, `update_status` and `place`, and `CustomersService` on the gRPC server.
3. **Changed**: partner webhooks now come from the API's own consumer group, `partner-webhooks`, reading `order.ready`, instead of from inside `update_status`.

Count what the notifications team can now do without touching the API: change any message's wording, add a WhatsApp channel, switch email providers, add quiet hours. And what the API team can do without touching notifications: everything, as long as the events keep their shape.

## Step 4: testing across services
<!-- bite: f09f3d46-eae4-455f-84b2-44c234f2caa6 -->

1. **Handlers, alone**: fake `customers`, `menu`, `mailer`, `sent`. Feed an `order.paid` envelope; check one email. Feed it again; check still one. Feed an unknown type; check nothing happens and nothing throws.
2. **The outbox, against Postgres** (Testing 2's integration tests): `mark_succeeded` leaves exactly one `order.paid` row; a second call leaves still one; a failed transaction leaves none.
3. **The relay**: after one relay pass, rows have `published_at` and the stream has the events. Point it at a test Redis database.
4. **The consumer**: put three events in a test stream; run one loop pass; check they're acked. Make the handler throw once; check the message is still pending, then gets handled after `XAUTOCLAIM` (with the min-idle shortened in the test double).
5. **The contract**: both sides import `contracts/events.py`, so a test in the API that builds every event it publishes and parses it with the contract models catches drift before it ships. Raising the workspace tests together on every change is the real payoff of the monorepo.

Notifications is a separate app with its own OpenAPI document; the API's contract pin is untouched by it (stays **118**).

## The Python in this lesson
<!-- bite: cf542788-84bb-481b-b851-e74aaabcb037 -->

1. **`xreadgroup(group, name, {stream: ">"}, count=10, block=5000)`**: `>` = undelivered to the group; `block` makes Redis wait server-side instead of the client busy-looping. Returns `[(stream, [(id, {field: value})])]` or `None` on timeout.
2. **`xautoclaim(stream, group, name, min_idle_time=60_000, start_id="0-0", count=10)`**: Claims pending entries idle at least 60 s by *this* consumer and returns them plus the next cursor. The three-part reply (cursor, claimed, deleted) is unpacked in order.
3. **`redis.ResponseError` with "BUSYGROUP"**: Group creation races are normal (every copy runs it); the error string is the "already exists" signal, checked the same way `ON CONFLICT` would be in SQL.
4. **`Envelope.model_validate_json(fields[b"event"].decode())`**: Stream field values arrive as bytes; decoding then validating with the shared contracts model is the consumer-side drift guard.
5. **`asyncio.gather` for contact + dish**: Two independent gRPC calls in flight at once on one loop — the consumer's per-message concurrency, bounded by `count=10` reads handled one message at a time per copy.

## Your project so far
<!-- bite: 686634b4-1ea3-4e39-bffe-bd4ec1ec3b12 -->

```text
mama-put/
├── api/                          ← relay, outbox writes, CustomersService (gRPC); mailer sending deleted
├── notifications/                ← NEW package: own app, lifespan, pools, consumer group, handlers
│   ├── migrations/001_sent_notifications.sql · 002_preferences.sql
│   └── app/  (main, consumer, handlers, sent, clients/, providers/, health)
└── proto/mamaput/customers/v1/customers.proto   ← NEW: GetContact (first name, email, phone)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a3bb7d59-8f94-4ae3-b912-a06260035cbf -->

1. **Acking before handling.** The ack is the promise "done". Ack after the work, or a crash loses the receipt.
2. **Retrying poison forever.** A message that can never parse (or whose customer doesn't exist) needs the dead stream and a person, not an infinite loop. Count deliveries with `XPENDING`.
3. **Assuming event order across copies.** Two copies process in parallel; handlers must be order-independent (check `was_sent`, don't trust sequence).
4. **Erroring on unknown event types.** Ignoring the unknown is what lets the API evolve ahead of consumers.
5. **Reading another service's tables for contact details.** Ask over gRPC, fresh, at send time — that's the boundary part 1 drew.

## Check your understanding
<!-- bite: 2055ef66-2bf7-46af-87a2-2d340efa7193 -->

Try each one before you open the answer.

1. <!-- q: open id="6cd41cbf" -->
   Copy 1 reads `order.paid` #7, then crashes before acking. Copy 2 is running. Walk #7's life from here.

   <details><summary>Answer</summary>

   #7 stays pending (delivered, unacked). Copy 2's loop runs `XAUTOCLAIM` with a 60-second minimum idle: once #7 has been idle that long, copy 2 claims and handles it, then acks. Nothing is resent by the API; the stream itself held the message.

   </details>

2. <!-- q: mcq id="4b316741" -->
   The API publishes `order.placed`, which notifications doesn't handle. What should its consumer do?

   - [x] Ignore it and ack: unknown types are not errors
   - [ ] Leave it pending so a future handler picks it up
   - [ ] Crash the loop so an operator notices
   - [ ] Dead-letter it as poison

   <details><summary>Answer</summary>

   Ack and move on. The API publishes events notifications doesn't care about, and future versions before notifications learns them; ignoring both is what lets the API change without asking notifications first.

   </details>

3. <!-- q: exact id="588eaf3c" answer="60" -->
   A crashed copy held message #9. After how many seconds idle does another copy's `XAUTOCLAIM` pick it up in this lesson's loop?

   <details><summary>Answer</summary>

   60 seconds (`min_idle_time=60_000` ms). Until then it may belong to a live-but-slow copy; after it, the claim assumes the owner died.

   </details>

4. <!-- q: open id="98f0a674" -->
   The receipt handler sends the email, then crashes before `record`. The event is redelivered. What does Bayo get, and why was that trade chosen?

   <details><summary>Answer</summary>

   Potentially two receipts: `was_sent` found nothing (record never happened), so it sends again. Send-then-record was chosen because a duplicate receipt is better than a missing one — the same call Background Jobs 1 made for the API's own receipt job.

   </details>

5. <!-- q: gap id="6dd571aa" answers="pending" -->
   A message handed to a consumer that hasn't acked it is called ___.

   <details><summary>Answer</summary>

   **Pending**. It stays assigned to that consumer until acked or claimed by another after the idle threshold.

   </details>

## Practice
<!-- bite: c37d65e1-a1c8-46f9-93bc-e2ae86c652c2 -->

1. Build the consumer and both handlers over fakes, with the dedupe and unknown-type tests.
2. Add the dead-letter practice from Step 1: count deliveries with `XPENDING`, and after 5 failed deliveries move the message to `events:dead` (an `XADD` plus `XACK` on the original), with a log line a person can find.

**Done when** a test payment prints exactly one receipt from the notifications process; killing that process mid-handler recovers the message on the other copy after the idle claim; an unknown event type is acked silently; and a permanently failing message (handler rigged to throw) lands in `events:dead` after 5 deliveries instead of looping forever.

## Before moving on
<!-- bite: 87a767ec-1822-436c-a588-e174d87147ea -->

Notifications is a real second service now: it reads events at-least-once, sends each message at most... well, nearly once, and asks the API for personal details over gRPC instead of sharing its tables.

But its two messages are still hard-coded strings in its handlers, sent the instant an event arrives, to everyone, whatever the hour. Funke, who owns customer messages now, wants words she can change, a WhatsApp channel, manners, and proof of arrival.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]]. Versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback.

## Related
<!-- bite: 5b51210e-2fa8-495d-88cb-21d9502c74d5 -->

- [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Previous: Splitting Out a Microservice 2]]
- [[backend/frameworks/fastapi/06-other-ways-to-talk/055-grpc-2|gRPC 2]] — the deadlines and errors notifications' client uses
- [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — the same at-least-once, ack-after-work shape, in Postgres form

## About this lesson
<!-- bite: 3582b0b2-3be4-4c98-b977-82066d3c8bad -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] in FastAPI/redis-py idiom, and not run. Adaptations pinned: the consumer is redis-py's async `xreadgroup`/`xack`/`xautoclaim` loop (60 s idle claim, `BUSYGROUP` tolerated, bad envelopes acked-and-logged, pending-until-acked) shared by copies in one group with per-group bookmarks; notifications is a second FastAPI package in the uv workspace with its own lifespan, pools and migrations (`001_sent_notifications`, `002_preferences` in its own database), calling back over batch 9's `grpc.aio` clients (deadline-bound, injected); handlers validate payloads with the shared contracts Pydantic models, ignore unknown types/versions by acking, and keep the send-then-record dedupe trade (duplicate receipt beats none). Stream field values arrive as bytes and are decoded before validation. The API's contract pin is unaffected (118). Live-check risks: redis-py async `xautoclaim` reply shape and `xreadgroup` block semantics in the installed version, `BUSYGROUP` error text, consumer-name uniqueness across copies (`socket.gethostname` collisions), and gRPC contact-call deadline behaviour under load.
- **Level:** Intermediate → Advanced. Lesson 63, part 3 of 4 on splitting out a microservice, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers Redis Streams consumer groups (read, ack-after-work, XAUTOCLAIM recovery, dead letters), building the notifications service as its own FastAPI app, idempotent handlers keyed on event id, fetching contact details over gRPC, and testing across services.
