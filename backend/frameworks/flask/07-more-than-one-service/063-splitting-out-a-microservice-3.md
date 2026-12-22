---
id: 17f464fc-a9cf-4330-95b5-96d5f6117852
---

# Splitting Out a Microservice 3: Consumers and the Notifications Service

**A consumer group is a named group of readers sharing one stream.**

## Before you start
<!-- bite: 9e18c46a-64ea-4de2-b56d-502c0615eeb2 -->

You should have the outbox and the relay publishing to `events:orders` from [[backend/frameworks/flask/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]], and the sync gRPC client with deadlines from [[backend/frameworks/flask/06-other-ways-to-talk/055-grpc-2|gRPC 2: Errors, Deadlines, Streams and Safe Changes]].

After this lesson you will be able to:

1. Consume events with Redis Streams consumer groups on the sync redis-py client, acking only after the work is done.
2. Recover messages a crashed copy was holding with `XAUTOCLAIM`, and set aside ones that can never work.
3. Build the notifications service on its second Flask factory: handlers that ignore unknown events, skip repeats, and fetch fresh details from the API over gRPC.

## What a consumer group is
<!-- bite: 4d57ce42-6946-4a00-af86-e88f42b13aef -->

Part 2 got every event into a stream, at least once. Now someone has to read them: two copies sharing the work, a copy that crashes halfway, the same event twice. So how does a service listen without losing a receipt or sending two? **Each message goes to one member of the group, and the group remembers how far it has read, so a reader that was away picks up where it left off.** That's the "events must wait for him" from part 1's picture of the boy who calls names.

This is part 3 of 4. We read the stream with a consumer group, build the notifications service on top of it, see what leaves the API, and test it all.

## Where we stopped
<!-- bite: 49b87248-7b84-41a2-84b8-42f4ad247958 -->

Part 2 made the API publish every change as an event in `events:orders`, at least once, through the outbox and the relay. The `notifications/` folder has a factory and `/health` only, and receipts still come from the API's own worker.

## Terms used in this lesson
<!-- bite: 2b7d2509-281b-4df0-94ea-dfc8dff640f3 -->

1. **Consumer group**: This is a named group of readers sharing one stream. Each message goes to one member of the group, and the group remembers how far it has read.
2. **Acknowledge (ack)**: This is a consumer telling the stream "I've finished this message", so it isn't given out again.
3. **Pending**: This is a message given to a consumer that hasn't acked it yet. If that consumer crashes, the message stays pending until another one claims it.

## Step 1: consuming with consumer groups, in threads
<!-- bite: 3ddec6bd-6ec5-4a16-8187-4beb66ebc926 -->

A Redis Stream keeps its messages after they're read. A **consumer group** is a named reader with a bookmark: "group `notifications` has read up to message X". Several copies of the notifications service can join the same group; each message goes to **one** of them, and the group's bookmark moves on. A different group (the API's `partner-webhooks`) has its own bookmark and gets *every* message too.

This subject's consumer is a **thread**, not a task: redis-py sync, one blocking loop on its own worker thread beside the Flask app. That is 038's sender-thread shape again, started by the notifications factory's real-services path and stopped by the same `threading.Event` the API worker uses. A second decision follows from it, and it is taught now because getting it wrong looks like random crashes: the consumer gets its **own** redis-py client with no short socket timeout. Caching with Redis 2 set `socket_timeout=0.2` on its clients so a sick cache fails open fast — but a consumer whose whole job is `BLOCK`ing for 5 seconds would time its own socket out every idle loop. Blocking is the point here, so this client waits (`socket_timeout=None`, `socket_connect_timeout=2`).

`notifications/consumer.py`:

```python
import json
import redis

STREAM = "events:orders"


def make_consumer_client(redis_url: str) -> redis.Redis:
    return redis.Redis.from_url(
        redis_url, decode_responses=True,
        socket_timeout=None, socket_connect_timeout=2,
    )


def create_consumer(client, group: str, name: str, handle, log=print):
    """handle(envelope: dict) -> None; raise to leave the message pending."""

    def ensure_group() -> None:
        try:
            client.xgroup_create(STREAM, group, id="$", mkstream=True)
        except redis.ResponseError as err:
            if "BUSYGROUP" not in str(err):      # already exists: fine
                raise

    def process(entries) -> None:
        for message_id, fields in entries:
            try:
                envelope = json.loads(fields["event"])
            except (KeyError, json.JSONDecodeError) as err:
                log(f"bad event, acking and skipping: {message_id} ({err})")
                client.xack(STREAM, group, message_id)
                continue
            try:
                handle(envelope)
            except Exception as err:             # noqa: BLE001 - logged, left pending on purpose
                log(f"event {message_id} ({envelope.get('type')}) failed, will retry: {err}")
                continue                         # not acked: it stays pending
            client.xack(STREAM, group, message_id)

    def run_once() -> None:
        # 1. Messages another copy took and never finished: claim after 60 s idle.
        claimed = client.xautoclaim(STREAM, group, name, min_idle_time=60_000,
                                    start_id="0-0", count=10)
        process(claimed[1])                      # [next_cursor, entries, ...]: shape varies by server
        # 2. New messages, waiting up to 5 s for some to arrive.
        result = client.xreadgroup(group, name, {STREAM: ">"}, count=10, block=5000)
        if result:
            process(result[0][1])

    def run(stop) -> None:
        ensure_group()
        while not stop.is_set():
            try:
                run_once()
            except redis.RedisError as err:
                log(f"consumer read failed, retrying: {err}")
                stop.wait(0.5)

    return run_once, run
```

Three sync-client facts are doing quiet work there, all verified against a real Redis while this lesson was written. `xreadgroup` returns a list of `(stream, [(message_id, {field: value}), ...])` pairs — with `decode_responses=True` the values are already `str`, so no field-list indexing arithmetic. On a blocking read that times out idle it returns `[]`, not `None`, so the loop shape is "empty list, ask again". And `xautoclaim` returns `[cursor, entries, deleted]` on current servers but `[cursor, entries]` on older ones, which is why the code takes `claimed[1]` and never unpacks the whole reply.

## Seeing two groups on one stream
<!-- bite: 7da2936f-fea2-48b7-b64b-7d92812c6edb -->

One stream, two groups, each with its own bookmark.

![The stream events:orders feeds two Redis Streams consumer groups: in the group notifications, copy 1 and copy 2 share the messages so each event is handed to one of them; the group partner-webhooks in the API worker has its own bookmark and gets every event too.](../../../images/fl10-consumer-groups.svg)

## Step 1 (continued): what each command does
<!-- bite: faf8d2cd-0a16-405e-8601-3ee444b13b22 -->

1. **`xgroup_create(..., id="$", mkstream=True)`** creates the group once, starting from "now" (`$`), and creates the stream if it doesn't exist yet. Running it again errors with a busy-group message, which just means "already there".
2. **`xreadgroup(group, name, {STREAM: ">"}, count=10, block=5000)`**: `">"` means "messages nobody in my group has been given yet". `block=5000` waits up to 5 seconds for new ones instead of asking in a tight loop.
3. **`xack` only after handling succeeded.** Until then the message is *pending*: given to this copy, not finished.
4. **`xautoclaim`**: if a copy crashed while holding messages, they stay pending forever. Every loop, we claim pending messages idle for over 60 seconds and handle them ourselves. That's Background Jobs 1's "stalled job", done by hand. A message that keeps failing would come back forever, so the loop also checks delivery counts: `xpending_range` reports `times_delivered` per message, and after 5 deliveries the consumer copies it to an `events:dead` stream (with the last error in a field) and acks it, so a person can look. Step 4 wires that check in.
5. **A bad message is acked and logged**, not retried. It will never become valid.
6. **One consumer reads in order**, but with two copies, messages are processed side by side on different threads and processes, so order across copies isn't guaranteed. Our handlers don't depend on order (Step 2 checks what was already sent rather than trusting the order of events). If you ever need strict order per order, partition by order id. That's Message Brokers 2.

Redis Streams are a good fit for Mama Put: already running, simple, fast. Bigger systems use Kafka, NATS JetStream or RabbitMQ for the same idea with more guarantees, more tools, and more to run. The patterns here (outbox, envelopes, groups, acks, idempotent handlers) carry over unchanged.

## Seeing a message's life
<!-- bite: cfd19dea-6323-49e8-b447-699e0573fdf3 -->

Where a message goes after `xreadgroup` hands it out, including when things go wrong.

![A message handed out by XREADGROUP is pending until it is acked: if the handler succeeds it is acked; if the handler throws it stays pending; if the copy crashes, after 60 seconds another copy claims it with XAUTOCLAIM and handles it; a message that cannot parse is acked and logged; one that keeps failing is copied to events:dead for a person.](../../../images/fl10-pending-life.svg)

## Step 2: the notifications service
<!-- bite: 429813d2-86bd-4189-820c-a085c1857b31 -->

Part 1 already built the factory (`create_notifications_app()`), its own pool from `NOTIFICATIONS_DATABASE_URL`, and migration `001_notifications.sql` with `sent_notifications` and `preferences`. This lesson adds the consumer thread to that factory's real-services path — started only when the factory is told to run real services, exactly as 038 started its sender thread, so tests build the app without a thread loose in the process:

```python
# notifications/app.py (factory additions; the /health route is unchanged)
def create_notifications_app(database_url: str | None = None,
                             start_consumer: bool = False,
                             components=None) -> Flask:
    ...
    app.extensions["consumer_stop"] = threading.Event()
    if start_consumer:
        host = socket.gethostname()
        handle = create_handlers(components)
        run_once, run = create_consumer(consumer_client, "notifications", host, handle)
        def _loop():
            run(app.extensions["consumer_stop"])
        thread = threading.Thread(target=_loop, name="notifications-consumer", daemon=True)
        thread.start()
        # ...
    return app
```

`sent_notifications` is the dedupe memory — every (event, kind) already sent, so a redelivered event never sends twice:

```sql
CREATE TABLE sent_notifications (
  event_id     uuid        NOT NULL,
  kind         text        NOT NULL,     -- 'receipt-email', 'ready-sms'
  customer_id  text        NOT NULL,
  sent_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (event_id, kind)
);
```

(That is migration 001's table, as part 1 created it; this lesson does not re-create it.)

## Step 2 (continued): the handlers
<!-- bite: 04eed68d-a8e0-40d1-8a67-ad4d5bf157de -->

One function per event type, and a rule for everything else. The handlers are plain sync functions over injected collaborators — this subject's fake mechanism from Wiring Dependencies and Testing 1 — so a handler test needs no thread, no Redis and no gRPC server:

```python
# notifications/handlers.py
from contracts.events import EVENT_TYPES

def create_handlers(deps):
    def on_order_paid(envelope):
        data = EVENT_TYPES["order.paid"][1].model_validate(envelope["data"])
        if deps.sent.was_sent(envelope["id"], "receipt-email"):
            return
        customer = deps.customers.get_contact(data.customer_id)   # gRPC; may raise
        dish = deps.menu.get_dish(data.dish_id)                    # gRPC; may raise
        if not customer.email or not deps.preferences.wants_email(data.customer_id):
            return
        deps.mailer.send(to=customer.email,
                         subject=f"Mama Put receipt for order {data.order_id}",
                         text=f"Thank you, {customer.first_name}! "
                              f"{data.quantity} x {dish.name}, "
                              f"NGN {data.total_kobo / 100:,.0f}.")
        deps.sent.record(envelope["id"], "receipt-email", data.customer_id)

    def on_order_ready(envelope):
        data = EVENT_TYPES["order.ready"][1].model_validate(envelope["data"])
        if deps.sent.was_sent(envelope["id"], "ready-sms"):
            return
        customer = deps.customers.get_contact(data.customer_id)
        if not customer.phone or not deps.preferences.wants_sms(data.customer_id):
            return
        deps.sms.send(customer.phone,
                      f"Mama Put: order {data.order_id} is ready. Come and enjoy!")
        deps.sent.record(envelope["id"], "ready-sms", data.customer_id)

    def handle(envelope):
        if envelope.get("type") == "order.paid" and envelope.get("version") == 1:
            on_order_paid(envelope)
        elif envelope.get("type") == "order.ready" and envelope.get("version") == 1:
            on_order_ready(envelope)
        # Anything else: not for us. Returning normally acks it.

    return handle
```

1. **Unknown types and versions are ignored**, not errors. The API will publish events notifications doesn't care about (`order.placed`), and new versions before notifications has learned them. Ignoring them is what lets the API change without asking notifications first.
2. **`was_sent` then send then `record`**: Background Jobs 2's choice. If the service crashes after sending but before recording, the message is redelivered and sent again. A duplicate receipt is better than none. The primary key `(event_id, kind)` stops normal repeats.
3. **Contact details come from the API**, fresh, at the moment of sending, over gRPC: a new `CustomersService.GetContact` in `proto/mamaput/customers/v1/customers.proto`, served by the API next to `MenuService` (regenerate with the same `grpc_tools.protoc` command from gRPC 1, same one-import fix). It returns first name, email and phone, and nothing else. The dish name comes over the `MenuService` client notifications now builds the same way `MenuClient` was built in gRPC 2 — sequential blocking calls on the consumer thread, a `timeout=` on each. Calling Other Services Safely 1 tightens those deadlines next.
4. **If a gRPC call fails, the handler throws**, the message isn't acked, and it's retried. The customer gets the receipt a little late. That's the whole point of the split: the API being briefly unreachable delays texts; it never loses them, and texts being slow never delays orders.

## Step 2 (continued): running it
<!-- bite: 224c5dc6-b384-4f16-9573-11e93ff97d06 -->

One warning before it runs. `GetContact` returns personal data to another service. Right now, anything that can reach port 50051 could call it — the shared-secret interceptor from gRPC 2 is checked in this lesson's walk below. That's not acceptable for long, and it's the first thing [[backend/frameworks/flask/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]] fixes properly, with per-service short-lived tokens. Until then, the port must stay on the internal network only.

Run the three programs: the API (`gunicorn 'app.main:create_app()'`), its worker (`uv run python worker.py`, relay included), and the notifications service:

```bash
uv run python -m notifications.app        # factory with start_consumer=True in its __main__
```

Pay for an order, and watch: the API commits the payment and the outbox row together; the relay publishes it; the notifications service reads it, calls the API over gRPC for the contact and dish name, and the console mailer prints the receipt.

## Step 3: what changes in the API
<!-- bite: c95e1bc9-626e-4359-a125-d98c63d22ddc -->

1. **Deleted**: the `send-receipt` job and processor, the `emails` queue, the `Mailer`, the receipts part of the sweeper, the email provider's key. The API no longer sends any email at all. (The jobs queue itself stays — Background Jobs 1's other kinds still run there.)
2. **Added**: `CustomersService` on the gRPC server, and the `partner-webhooks` consumer as a thread in `worker.py` beside the relay: it consumes group `partner-webhooks` with the same consumer loop, and on `order.ready` it enqueues the delivery row the existing sender thread already knows how to send — closing Payments and Webhooks 3's honest gap (status change and webhook enqueue as two writes) instead of enqueueing inside `update_status`.
3. **Kept**: the outbox, the relay, and every event write from part 2.

Count what the notifications team can now do without touching the API: change any message's wording, add a WhatsApp channel, switch email providers, add quiet hours. And what the API team can do without touching notifications: everything, as long as the events keep their shape.

## Step 4: testing across services
<!-- bite: b7ef7f43-0d93-46fb-8aed-38da69a519d6 -->

1. **Handlers, alone**: fake `customers`, `menu`, `mailer`, `sent`, `preferences`. Feed an `order.paid` envelope; check one email. Feed it again; check still one. Feed an unknown type; check nothing happens and nothing raises.
2. **The consumer, against a test Redis**: create the group, XADD three envelopes, run `run_once()`; check they're acked (`xpending` empty). Read one message with a handler that raises; check it stays pending with `times_delivered` counting up in `xpending_range`; let 60 seconds of idle pass (or claim with `min_idle_time=0` in the test) and check a second `run_once()` handles it.
3. **Dead letters**: a handler that always raises gets its message copied to `events:dead` on the fifth delivery check, then acked — never retried forever.
4. **The contract**: both sides import `contracts.events`, so a test in the API that builds every event it publishes and parses it with the contract model catches drift before it ships. CI and Deployment 1 runs the tests of both services on every change, which is the real payoff of the monorepo.

## The Python in this lesson
<!-- bite: c5f8ff17-983d-440f-adf6-e8449fc4fffb -->

1. **`redis.Redis.from_url(..., socket_timeout=None)`**: The consumer blocks by design. A short socket timeout (right for caches) would raise timeout errors on every idle `BLOCK` read; the consumer client is a different client with a different job.
2. **`client.xreadgroup(group, name, {STREAM: ">"}, count=10, block=5000)`**: redis-py's spelling of `XREADGROUP GROUP g c COUNT 10 BLOCK 5000 STREAMS events:orders >`. The `">"` id is the dict value, which is why a consumer's own redelivery can't use this call — that's `XAUTOCLAIM`'s job.
3. **`claimed[1]` and never a full unpack**: `xautoclaim`'s reply grew a third element (`deleted`) between server versions. Indexing the one element every version agrees on keeps the code working across the `redis:7` line this subject pins.
4. **`except Exception` around `handle` only**: The consumer catches handler failures to leave the message pending, but envelope-parse failures take their own ack-and-log path. Two failure kinds, two different fates, written as two branches rather than one catch-all.
5. **The consumer loop as a factory-started daemon thread**: the 038 sender precedent, sized for a service. `create_consumer` returns the loop; *whether a thread runs it* is the factory's decision, so tests call `run_once()` with no thread at all.

## Your project so far
<!-- bite: 58b76d59-ec87-4790-afba-5c212317e2d9 -->

```text
mama-put/
├── proto/mamaput/
│   ├── menu/v1/menu.proto
│   └── customers/v1/customers.proto      ← NEW: CustomersService.GetContact
├── contracts/events.py                   ← unchanged: Envelope, EVENT_TYPES
├── app/
│   ├── grpc/customers_server.py          ← NEW: GetContact servicer (thin over users)
│   ├── jobs/partner_webhooks.py          ← NEW: partner-webhooks consumer; enqueues deliveries
│   └── worker.py                         ← relay thread + partner-webhooks thread; no emails
└── notifications/
    ├── app.py                            ← start_consumer=True starts the consumer thread
    ├── consumer.py                       ← NEW: create_consumer (groups, ack-after-handle, XAUTOCLAIM)
    ├── handlers.py                       ← NEW: order.paid -> receipt, order.ready -> text
    ├── sent.py · preferences.py          ← NEW: sync psycopg repositories over 001's tables
    ├── clients/menu.py · clients/customers.py  ← NEW: sync gRPC clients, timeout= on every call
    ├── providers/mailer.py · providers/sms.py  ← NEW: console versions for development
    └── migrations/001_notifications.sql  ← from part 1: sent_notifications, preferences
```

Only the new and changed files are shown. The API's mailer, `emails` queue and receipt job are gone.

## Common mistakes
<!-- bite: 5faf9be0-9920-4573-b9c5-4e361beb3b99 -->

1. **Acking before handling.** A crash loses the message. Ack after.
2. **Treating unknown event types as errors.** Then every new event the API adds breaks every consumer.
3. **No plan for messages that always fail.** They come back forever. Count deliveries and move them aside.
4. **A short socket timeout on the consumer client.** Idle `BLOCK` reads error out instead of waiting. The consumer's client blocks on purpose.
5. **Expecting order between two copies.** Each copy handles its own messages correctly; together they can overtake. Handlers check `was_sent`, not sequence.

## Limits and tradeoffs
<!-- bite: 82f85a80-d117-4168-aa02-f45cff8bcd52 -->

1. **Retry pauses are one fixed interval.** A message whose handler fails comes back after the 60-second claim window, every time, however often it has failed. Message Brokers 1 replaces the hand-made pauses with a broker's retry queues — and says honestly why Mama Put still doesn't run one.
2. **History is bounded.** The relay trims the stream at roughly 100,000 events (part 2). A consumer group away longer than that starts from the history that survived; the outbox in Postgres is the durable truth behind it (CQRS 2 leans on exactly that).
3. **Order across copies is not kept.** If a future handler keeps state per order, it must check versions (CQRS 1) or the events must be partitioned by key (Message Brokers 2) — not assumed from this consumer.

## Check your understanding
<!-- bite: 0be7416a-45a7-4a84-9ff7-15b2f3d8dc74 -->

Try each one before you open the answer.

1. <!-- q: open id="c2ec5b24" -->
   Two copies of notifications are in the same consumer group. Does each send a receipt for order 42's `order.paid`?

   <details><summary>Answer</summary>

   No. A consumer group gives each message to one member. They share the work; each event is handled once by the group (or occasionally twice after a crash, which the event id and `sent_notifications` handle).

   </details>

2. <!-- q: open id="1934c359" -->
   The API starts publishing `order.placed`, which notifications has never heard of. What does notifications do?

   <details><summary>Answer</summary>

   Ignores it. The handler only acts on the types and versions it knows; anything else returns normally and is acked. That's what lets the API add events without coordinating with every consumer.

   </details>

3. <!-- q: mcq id="0530034b" -->
   When should a consumer ack a message?

   - [x] After the handler has finished successfully
   - [ ] As soon as `XREADGROUP` returns it
   - [ ] Before calling the API over gRPC
   - [ ] Never: `MAXLEN` trims it anyway

   <details><summary>Answer</summary>

   After handling succeeded. Ack earlier, and a crash in the middle loses the message, because the stream thinks it's done.

   </details>

4. <!-- q: mcq id="9c3d33e6" -->
   A copy of notifications crashes while holding three messages, idle for 70 seconds. What happens to them?

   - [x] They stay pending, and the other copy's next loop claims them with `XAUTOCLAIM` (idle over 60 s)
   - [ ] They are lost
   - [ ] They go to the `partner-webhooks` group instead
   - [ ] Redis gives them to every group again

   <details><summary>Answer</summary>

   They stay pending, given to a copy that's gone. Every loop, the other copies run `XAUTOCLAIM` with `min_idle_time=60_000`, take pending messages idle longer than 60 seconds, and handle them.

   </details>

5. <!-- q: gap id="8b88dd5d" answers="5|five" -->
   `xreadgroup(..., count=10, block=5000)` waits up to ___ seconds for new messages, instead of asking in a tight loop.

   <details><summary>Answer</summary>

   5 seconds (5000 milliseconds).

   </details>

6. <!-- q: open id="64e34530" -->
   The API is restarting when notifications handles an `order.paid`, so `GetContact` fails. What happens to that customer's receipt?

   <details><summary>Answer</summary>

   The handler raises, so the message isn't acked. It stays pending and is handled again later, so the receipt arrives a little late but is never lost. And no order waited for notifications at any point: that's the whole point of the split.

   </details>

7. <!-- q: mcq id="bbd939d1" -->
   The consumer's redis-py client is built with the cache client's `socket_timeout=0.2`. The API goes quiet for a minute. What happens on every idle loop?

   - [x] The blocking read errors out after 0.2 s, logs a failure, rests 0.5 s, and errors again — busy error spam instead of one patient wait
   - [ ] Nothing: `BLOCK 5000` overrides the socket timeout
   - [ ] Redis raises only on connect, never on a read
   - [ ] The consumer exits cleanly

   <details><summary>Answer</summary>

   The socket timeout wins over the server-side block: the read fails at 0.2 s, the loop logs and retries. The consumer needs its own client with `socket_timeout=None` — blocking is its job, unlike the cache client that must fail open fast.

   </details>

8. <!-- q: exact id="4048644d" answer="5|five" -->
   A message's handler always raises. After how many deliveries does this lesson's consumer copy it to `events:dead` and ack it?

   <details><summary>Answer</summary>

   5 deliveries, counted with `xpending_range`'s `times_delivered`. After that it stops coming back forever and a person looks at `events:dead`.

   </details>

9. <!-- q: open id="9022ce7c" -->
   The notifications thread crashes after sending the receipt email but before `record` runs. The event is redelivered. What does the customer see, and why was that the chosen direction?

   <details><summary>Answer</summary>

   A second receipt email. `was_sent` was never recorded, so the handler sends again; the primary key only stops repeats that were recorded. A duplicate receipt is better than a lost one — the same send-then-record choice Background Jobs 2 made.

   </details>

10. <!-- q: mcq id="ef183152" -->
    Copy 1 handles order 42's `order.paid` slowly (a 300 ms contact lookup); copy 2 handles its `order.ready` at once. What can Ada receive first, and what in this lesson bounds the damage?

    - [x] "Ready" before the receipt — nothing in the consumer orders across copies; the handlers' `was_sent` checks keep each message single, not sequenced
    - [ ] The receipt always first: consumer groups deliver in publish order to the group
    - [ ] Nothing out of order: `XAUTOCLAIM` replays in stream order
    - [ ] Both messages are held until copy 1 finishes

    <details><summary>Answer</summary>

    Ready first is possible: two copies run side by side, and the fast one wins. For notifications that's embarrassing, not wrong — each message is still sent once. Anything that keeps state per order must check versions instead (CQRS 1).

    </details>

## Practice
<!-- bite: 57675982-28cb-42d8-a69c-6004d1f1b758 -->

1. Write `customers.proto` and `CustomersService.GetContact` in the API, returning only first name, email and phone.
2. Write the API's `partner-webhooks` consumer thread, and delete the delivery enqueue from `update_status`.
3. Wire the dead-letter check: `xpending_range` deliveries of 5 or more are copied to `events:dead` with the last error, then acked.
4. Move the "how was your food?" email to notifications: on `order.collected`, plan a delivery one hour later (a `send_at` column and the sender loop from Splitting Out 4's shape, or a delayed job in notifications' own tables).
5. Write the tests from Step 4.

**Done when** paying for an order sends one receipt from the notifications service while the API has no email code left; stopping the notifications service, paying for three orders, and starting it again sends all three receipts; and killing the API's worker mid-relay and starting it again still gives no customer two receipts.

## Before moving on
<!-- bite: 920593ea-93bd-48a3-b9e7-5bd9b6188ed0 -->

Mama Put is now two services: the API, which owns orders, payments and customers, and notifications, which owns how and when customers hear from us. They share no tables. The API says what happened, reliably, through the outbox and a stream; notifications listens, at its own pace, and asks the API for details over gRPC.

But look at what notifications actually does: two messages, worded inside `handlers.py`, sent by whichever channel the code picked. Mama's new helper wants to change the wording herself, add WhatsApp, stop texts at midnight, cap the lunch specials, and know whether a text really arrived. Each of those is a job the handler shouldn't be doing in code.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]]. Versioned templates, channels per customer, quiet hours, limits, and delivery receipts.

## Related
<!-- bite: c45536e9-506c-477c-bb0a-7ac640415b94 -->

- [[backend/frameworks/flask/06-other-ways-to-talk/055-grpc-2|Previous: gRPC 2]] — the sync client and interceptor notifications builds on
- [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — at-least-once delivery, the first time
- [[backend/frameworks/flask/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out 2]] — the relay that fills this stream

## About this lesson
<!-- bite: 5e6345b6-c1fd-4c23-be0d-dfce3ce0d7cc -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out 3]] in Flask idiom (sync redis-py consumer groups on a dedicated blocking client — `socket_timeout=None`, because a cache-style 0.2 s timeout errors out every idle `BLOCK` read; the consumer as a factory-started daemon thread beside the notifications Flask app, `run_once()` callable in tests with no thread; `XAUTOCLAIM` claimed by index `[1]` because the reply grew a third element between server versions, verified on the installed client; handlers as sync functions over injected fakes calling the API's new `CustomersService.GetContact` and the menu client sequentially on the consumer thread), and not run as a whole. Verified in scratch while writing against real Redis (locally-present `redis:7-alpine`): group creation and the busy-group error, `xreadgroup`'s pair-list shape and `[]` on idle timeout, pending entries in `xpending`/`xpending_range` with `times_delivered`, `xautoclaim` handing a crashed copy's messages to another copy, and ack clearing pending. The notifications factory starts the thread only on its real-services path; the full two-service walk (pay → relay → consume → receipt with no API email code left) is queued in LIVE-RUNS. Lessons pin `redis:7`; contract pin stays 56 (no API HTTP routes added).
- **Level:** Advanced. Lesson 63, part 3 of 4 in this subject's splitting arc, in [[backend/frameworks/flask/index|Flask]]. Covers Redis Streams consumer groups with `xgroup_create`, `xreadgroup`, `xack` and `xautoclaim` on the sync client, pending messages and hand-made dead letters by delivery count, ignoring unknown events, idempotent handlers over `sent_notifications`, the notifications service fetching fresh details over gRPC, what moved out of the API (including the `partner-webhooks` consumer closing Payments and Webhooks 3's gap), and testing handlers, the consumer and the shared contract.
