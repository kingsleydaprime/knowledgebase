---
id: 2fb0c0f3-9df2-4232-8292-588863e68fe1
---

# Splitting Out a Microservice 1: Where to Cut

**A microservice is a separate program, with its own code, its own data and its own deploys, that does one part of a bigger system's job and talks to the other parts only through the network.**

## Before you start
<!-- bite: d0e32f75-b2d4-4697-98f4-a61db0d5d623 -->

You should have the whole API from [[backend/frameworks/flask/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]] — four dialects, one kitchen, folder-per-feature services already behind interfaces.

After this lesson you will be able to:

1. Argue monolith-first honestly, and name the two real reasons to split (failure isolation, independent change).
2. Draw the boundary: notifications as a **second Flask app** with its own factory, its own database and its own credentials, sharing code by package import — not by reading each other's tables.
3. Design the events between them (`contracts/events.py`): envelope, per-type versions, facts-not-copies.

## What a microservice is
<!-- bite: 4a0080f4-11a9-497b-9a97-cc20b435d932 -->

Mama Put is one program, and it works. So why would anyone saw it in half — and if they must, where is the first cut that makes the second piece *safer*, not just more distributed? **Splitting one out means taking a job your main app does today and giving it to a new service of its own.** This lesson makes Mama Put two services, and the hard part isn't writing the second one. It's how they talk without becoming one program again, tangled across a network.

This is part 1 of 4 in this subject's arc (this batch writes parts 1–2: the cut, and the outbox that publishes across it). Here we decide whether to split at all, what to split out first, who owns which data, and what the events between the services look like. Part 2 publishes those events reliably with an outbox. The consumer side is [[backend/frameworks/flask/07-more-than-one-service/063-splitting-out-a-microservice-3|063 — Splitting Out 3]].

## Where we stopped
<!-- bite: cdc269ad-dbf2-4e07-a915-8936b3604e81 -->

Look at everything the API's worker does to talk to customers:

1. Receipt emails (Background Jobs 2), through an email provider, with its own API key.
2. "How was your food?" emails, delayed an hour.
3. Soon: a text message when the order is ready, through an SMS provider, with another key.

And look at what happened last Tuesday (pretend). The SMS provider was slow for an hour. The worker's jobs filled up, retries piled on, the worker used all its CPU, and Payments and Webhooks 3's partner webhooks to Okada Riders, in the same worker, ran late. One provider's bad hour reached our delivery partner.

Also, Mama has hired someone to look after customer messages: wording, templates, which messages to send when. Every small change to a template means deploying the *whole* API, payments and all.

Those are the two real reasons to split something out: **one part's failures shouldn't reach the rest**, and **one part should change on its own schedule**. Notifications has both.

## Think of it like this
<!-- bite: 455952ff-cd9d-4523-9467-baa45f12dfa4 -->

When Mama Put was small, Mama took orders, cooked, collected money and shouted "Bayo, your food is ready!", all herself.

Now it's busy. She hires a boy just for calling names and sending texts. He has his own corner, his own phone, his own list of customers' numbers. Mama doesn't tell him how to send a text; she just rings a little bell and calls "order 42 is ready" into the room. Anyone whose job involves ready orders hears it. The boy hears, looks up who ordered 42, and texts them.

If the boy's phone runs out of credit, Mama keeps cooking. The orders don't stop. The texts are late, and that's all.

The bell and the call into the room are **events**. The boy is the notifications service. "Mama doesn't care who's listening" is the point.

**Where the picture stops working.** In a room, if the boy steps out, he misses the call. Our events must wait for him: when he comes back, everything called while he was away must still be there, in order. That's what a stream with consumer groups gives us — consumer groups are what 063 builds, over this stream.

## Terms used in microservices
<!-- bite: 6c0262e5-7e83-458d-88b6-ad0c4b82ae17 -->

1. **Monolith**: This is one program that does everything. Not an insult: most good systems start as one, and many stay one.
2. **Service boundary**: This is the line around what a service owns: its job, its code, its data.
3. **Event**: This is a message saying something **already happened**, like `order.paid`. The sender doesn't know or care who's listening.
4. **Command**: This is a message asking someone to **do** something, like "send this email". Compare with an event: a command has a target; an event doesn't.
5. **Eventual consistency**: This means different services see a change at slightly different times. For a moment, the API knows order 42 is paid and notifications doesn't yet. Soon, they agree.

## Step 1: should you, really?
<!-- bite: 88fffa39-d7cd-4f5c-90ff-d92008fa7e26 -->

Microservices are fashionable, and many teams regret them. Be honest about the costs before paying them:

| You get | You pay |
|---|---|
| A failure in one service stays there | Every call between services can fail, be slow, or arrive twice |
| Each service deploys on its own | Changes that span services need careful ordering (versions, both shapes for a while) |
| Each service keeps its own secrets and data | Data is in several places; "join" across services means network calls |
| Teams can own their service | Debugging means following one request through several programs (Observability 3) |
| Scale only the busy part | More to run, watch, secure and pay for |

The usual good advice is **"monolith first"**: build one well-structured program, with clear folders and services inside (Structuring a Flask App and Wiring Dependencies), and split only when a real reason appears. Feature folders that only talk through service interfaces are already most of the way there. That's why this split will be fairly painless — our folders (`menu/`, `orders/`, `payments/`) already have service boundaries, and four API dialects already proved they can share services without sharing rules.

Mama Put, honestly, could stay one program for years. We're splitting notifications to learn how, and because it's the classic **good first candidate**:

1. It has clear edges: "something happened; tell the customer".
2. It doesn't need to answer anyone in a hurry. A receipt a minute late is fine.
3. It talks to unreliable outside providers, whose failures we want kept away from orders and payments.
4. Nothing else needs to wait for it. Nobody's request fails because a text wasn't sent.

A **bad** first candidate would be "payments" or "menu": the API needs them in the middle of placing an order, so every order would become a network call that can fail.

## Step 2: the new layout — a second Flask app in the same project
<!-- bite: c245a39f-e083-4540-83fb-74c102dc7e57 -->

Two services, plus the contract they share, in one repository (a **monorepo**):

```text
mama-put/
├── app/                  ← the API as it stands (factory, blueprints, worker.py beside it)
├── notifications/        ← NEW: the notifications service (its own Flask app factory, own migrations/)
├── proto/                ← .proto files both services use (from gRPC 1)
└── contracts/            ← NEW: event definitions both services use (a tiny Python package)
```

A monorepo keeps shared contracts in one place, lets one pull request change both sides, and runs all tests together (CI and Deployment 1). Some companies use one repository per service instead; then shared contracts go in their own repository or package. Both work. For two services and one team, a monorepo is simpler.

In bigger Python shops this shape becomes a **uv workspace** — the root `pyproject.toml` declares members (`api`, `notifications`, `contracts`), each with its own `pyproject.toml`, lockfile entry, tests, and (in Production Config and Docker 2) its own Docker image, all installed editable into one root environment. This subject makes a deliberate, stated choice *not* to restructure the project into workspace members in this lesson: the folder move `app/` → `api/` is mechanical and risk-bearing (every import, every entry point, gunicorn's `app.main:app`), while the *boundary* — the thing this lesson is actually about — can be proved without it: `notifications/` and `contracts/` as packages in the one uv project, importable from both processes, with the API's app untouched. The workspace move is the practice at the end, done carefully with the test suite as the net. Sharing a repository is not sharing a program, and sharing an environment is not sharing a process.

The notifications service follows this subject's own factory pattern (Wiring Dependencies' `create_app` shape, sized down): its own `create_notifications_app()` in `notifications/app.py`, its own pool from its own env var, its own `/health` — no blueprints needed yet, no routes beyond health until the consumer lesson:

```python
def create_notifications_app(database_url: str | None = None) -> Flask:
    load_dotenv()
    url = database_url or os.environ["NOTIFICATIONS_DATABASE_URL"]
    app = Flask("notifications")
    app.extensions["notification_db_url"] = url

    @app.get("/health")
    def health():
        with psycopg.connect(url) as conn:
            conn.execute("SELECT 1")
        return jsonify({"ok": True, "service": "notifications"})

    return app
```

Run it as its own program (`uv run python -m notifications.app`, its `__main__` binds `NOTIFICATIONS_PORT`, default 5001, threaded like the API). Two Flask apps, two factories, one project — the second app is deliberately boring, because the interesting part is the boundary, not the framework.

## Step 3: who owns which data
<!-- bite: cb9f204e-dffa-4173-8fa8-6dc0bca542ae -->

The most important rule in this lesson: **a service's database is private.** The notifications service never reads the API's tables, and the API never reads notifications' tables. Everything goes through events or APIs.

Why so strict? Because a shared table is a hidden contract. If notifications reads `users.email` directly, then renaming that column in the API breaks notifications, with no warning, and the two services can never deploy separately again. You'd have a monolith with network problems.

So the notifications service gets its own database, on the same Postgres server for now, with its own user that can't see the API's database:

```sql
CREATE DATABASE mama_put_notifications;
CREATE USER notifications WITH PASSWORD '...';
GRANT ALL ON DATABASE mama_put_notifications TO notifications;
GRANT CREATE ON SCHEMA public TO notifications;   -- PG16: DATABASE grant alone cannot create tables
```

(That last line is not decoration: on Postgres 16+, `GRANT ALL ON DATABASE` does not include creating objects in `public` — scratch hit `InsufficientPrivilege: permission denied for schema public` on the first migration run, and the schema grant is the fix. The API's user likewise gets nothing on `mama_put_notifications`: privacy enforced by the server, not by politeness in code.)

It owns, from its own first migration (`notifications/migrations/001_notifications.sql` — its own sequence, starting at 001, tracked by its own tiny runner in `notifications/migrate.py`):

1. **`sent_notifications`**: every message sent, so we never send the same one twice and support can see what a customer got. Columns (as 063 prints the table): `event_id`, `kind`, `customer_id`, `sent_at`, with primary key (`event_id`, `kind`).
2. **`preferences`**: whether each customer wants texts, emails or both (columns `customer_id`, `wants_email` and `wants_sms`, the shape 063's repository reads). The API doesn't need to know.

It does **not** own customers' email addresses and phone numbers. Those belong to the API, which is where people edit them. When notifications needs them, it asks (063 shows the asking) — over gRPC, the door built for exactly this in gRPC 1.

## Seeing the two services
<!-- bite: ecc2b3de-ecd8-4752-9082-7d422d423701 -->

Who owns what after the split, and the only two ways data crosses between the services.

![The API owns orders, payments, customers and the menu in the mama_put database (its Flask factory); notifications owns sent_notifications and preferences in mama_put_notifications under its own user with schema grants (its own Flask factory); events like order.paid flow from the API to notifications through a Redis Stream via the outbox relay, details flow back over gRPC, and neither service reads the other database](../../../images/fl-service-split.svg)

## Step 4: designing events
<!-- bite: 0cbd29ee-99f4-449a-91f1-ee54eb658067 -->

An event says what happened, in the past tense, from the point of view of the service that owns the thing:

1. `order.placed`: a customer placed an order.
2. `order.paid`: an order's payment succeeded.
3. `order.ready`: the kitchen marked it ready.
4. `order.collected`: it was picked up.

Every event has the same **envelope**, `contracts/events.py` (Pydantic models, this subject's schema language):

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class Envelope(BaseModel):
    id: UUID                       # unique per event; consumers use it to skip duplicates
    type: str                      # "order.paid"
    version: int                   # the version of THIS type's data shape
    occurred_at: datetime          # when it happened, not when it was sent
    source: str = "api"
    data: dict


class OrderPaidV1(BaseModel):
    order_id: int
    customer_id: int
    dish_id: int
    quantity: int
    total_kobo: int
    paid_at: datetime


class OrderReadyV1(BaseModel):
    order_id: int
    customer_id: int
    ready_at: datetime


EVENT_TYPES: dict[str, dict[int, type[BaseModel]]] = {
    "order.paid": {1: OrderPaidV1},
    "order.ready": {1: OrderReadyV1},
}
```

Both services import this package, so the shape is written once.

## Step 4 (continued): versions, and how much an event carries
<!-- bite: a103adb3-c648-4801-870c-c484f7319734 -->

Two questions every event raises: how it changes safely, and how much it should say.

**Versions, because Versioning 1 promised.** Events are an API too: other services depend on their shape. The same rules apply. Adding a field is safe (consumers ignore fields they don't know, because our Pydantic models aren't `extra="forbid"`). Removing or changing a field is breaking: publish `version: 2` *alongside* `version: 1` for a while, move every consumer to v2, then stop publishing v1.

**How much data should an event carry?** Two styles:

1. **Thin events**: just ids. `{order_id: 42}`. Consumers call back to get the rest. Always fresh, but every event causes a call.
2. **Fat events**: everything a consumer might want, including copies of data. No calls needed, but you're spreading copies of data everywhere, and they go stale.

Ours sit in between: the **facts of what happened** (who, what, how much, when), but not copies of data that lives elsewhere and changes on its own, like the customer's email address or the dish's name. Personal contact details especially don't belong in events: events are stored, replayed and read by every consumer, now and in the future.

## The Python in this lesson
<!-- bite: 83fcea8d-c0b7-48ee-a90b-83aea9d1109c -->

1. **`create_notifications_app()` as a second factory**: The same `create_app` shape from Wiring Dependencies, sized to one service: own env var, own pool, own extensions. Two factories, two processes, one project — the boundary is the program boundary, not the folder depth.
2. **`GRANT CREATE ON SCHEMA public`**: Postgres 16 separates database grants from schema grants (scratch-verified `InsufficientPrivilege` without it). Privacy is enforced by the server: separate databases, separate users, schema grant only where tables are born.
3. **`class Envelope(BaseModel)` with `data: dict`**: The shared envelope is deliberately untyped at the top level; the per-type models in `EVENT_TYPES` give each event's payload its exact shape, validated by the consumer.
4. **`version: int` beside `type`**: The version belongs to the *data shape of that type*, not to the envelope — `order.paid` can be at v2 while `order.ready` is still v1.
5. **A database per service, a user per database**: The notifications user cannot read `mama_put` and the API user cannot read `mama_put_notifications`. "Never reads the other's tables" is a fact the server enforces, not a promise the code makes.

## Your project so far
<!-- bite: dba34fe4-11d0-41e5-a5a1-c4c1cbc84597 -->

```text
mama-put/
├── pyproject.toml                ← ONE uv project (workspace restructure is the practice, not this lesson)
├── app/                          ← the API as it stands (untouched shape)
├── contracts/
│   └── events.py                 ← NEW: Envelope, OrderPaidV1, OrderReadyV1 (+placed/collected), EVENT_TYPES
├── proto/                        ← .proto files both services use (from gRPC 1)
└── notifications/
    ├── app.py                    ← NEW: create_notifications_app factory + /health; own entry point
    ├── migrate.py                ← NEW: its own migration runner (own sequence)
    └── migrations/
        └── 001_notifications.sql ← NEW: sent_notifications, preferences (its own DB)
```

Only the new and changed files are shown. The services still talk only inside the API until part 2's outbox publishes the events.

## Common mistakes
<!-- bite: 313df8c6-1912-445b-b716-7d41dac707b9 -->

1. **Splitting on fashion.** "Microservices" is not a reason. Failure isolation and independent change are. If neither hurts today, stay a monolith with good folders.
2. **A shared table in a trench coat.** Notifications reading `users.email` directly rebuilds the monolith with network latency and none of the safety. Own database, own user, grants enforced by Postgres.
3. **Forgetting the schema grant.** `GRANT ALL ON DATABASE` alone cannot create tables on PG16 (`public` schema is separately owned). Scratch hit it on the first migration; the grant is part of the setup, written down.
4. **Fat events with personal data.** Email addresses and phone numbers in events are stored, replayed, and read by every future consumer. Facts of what happened only; details come back over gRPC when needed.
5. **Versioning the envelope instead of the payload.** `version` belongs to the data shape of each type; bumping it globally forces every consumer to move for one type's change.
6. **Restructuring everything at once.** The workspace/folder move is mechanical risk with no boundary benefit. Prove the boundary first (second factory, private DB, shared contracts import); move folders with the test suite as net, separately.

## Check your understanding
<!-- bite: 8afbda76-04ec-41cc-ad5e-4c46c6067afc -->

Try each one before you open the answer.

1. <!-- q: open id="7d4a8979" -->
   Name the two honest reasons to split notifications out, in terms of what goes wrong if it stays in-process.

   <details><summary>Answer</summary>

   Failure isolation: the SMS provider's bad hour filled the shared worker's retries and delayed Okada Riders webhooks — one part's failures reached the rest. Independent change: template wording changes currently deploy the whole API, payments included. Notifications has both pressures; the menu or payments would have neither (they're needed synchronously to place orders).

   </details>

2. <!-- q: mcq id="fd2a6c37" -->
   Notifications needs a customer's email address to send a receipt. Under this lesson's rules, how does it get it?

   - [x] It doesn't read the API's `users` table: the event carries facts (order, customer id), and details come back over an API — gRPC `GetDish`-style for menu, a contact lookup (063)
   - [ ] Direct SQL on `mama_put.users` with the notifications user
   - [ ] The email rides inside the `order.paid` event payload
   - [ ] A shared `customers` table both services write

   <details><summary>Answer</summary>

   Private databases make the direct read impossible (the notifications user has no grant there — enforced by Postgres, verified in scratch setup), and fat events with contact details are rejected by design: events are stored and replayed long after addresses change. The event says what happened; a call retrieves what is true now.

   </details>

3. <!-- q: exact id="f255998f" answer="public" -->
   On Postgres 16, `GRANT ALL ON DATABASE` alone cannot create tables in which schema — the gap scratch hit with `permission denied for schema public`, fixed by an explicit extra grant?

   <details><summary>Answer</summary>

   `public`: PG16 separates database privileges from schema privileges, and the database grant no longer includes creating objects in `public`. `GRANT CREATE ON SCHEMA public TO notifications` is the missing line — privacy for the notifications user is then complete in both directions.

   </details>

4. <!-- q: open id="e7bb9071" -->
   Why does this subject keep one uv project instead of immediately restructuring into workspace members with `api/` and `notifications/` packages?

   <details><summary>Answer</summary>

   The folder move (`app/` → `api/`, every import and entry point) is mechanical risk buying no boundary: the boundary is proved by the second factory, private database with enforced grants, and shared `contracts` imports — all achievable in place, with the API's test suite untouched. The workspace restructure is then a safe, separate practice step with the suite as net, not a prerequisite for correct splitting.

   </details>

5. <!-- q: mcq id="7629f3c7" -->
   `order.paid` needs a new field, `currency`. Consumers are mid-deploy. What is the safe sequence?

   - [x] Add the field as `OrderPaidV2` alongside v1 (envelope `version: 2`), dual-publish while consumers move, then retire v1 — additive changes are safe because consumers ignore unknown fields
   - [ ] Add the field to `OrderPaidV1` and redeploy everyone at once
   - [ ] Rename `total_kobo` to `total` in place
   - [ ] Bump the envelope version for every event type

   <details><summary>Answer</summary>

   Events are APIs: Versioning 1's rules apply. Addition is free (Pydantic models here aren't `extra="forbid"`); removal/rename is breaking and goes through a parallel v2 — with the version living on the payload shape, not the shared envelope, so `order.ready` needn't move when `order.paid` does.

   </details>

## Practice
<!-- bite: 1f9ab357-7990-4ad6-81df-9168377979d1 -->

1. Create the notifications database and user with the grants from Step 3 (including the schema grant), run `notifications/migrate.py`, and confirm `create_notifications_app()` answers `/health` against its own database while the API user cannot read it (`\l` and a denied `SELECT` are your proof).
2. (Optional, with the suite as net:) perform the workspace folder move — `app/` → `api/`, root `pyproject.toml` declaring members — and get every test green again before touching anything else.

**Done when** the notifications app boots on its own database with grants the API user lacks, `contracts.events` imports from both processes with the four event types registered, and you can state which data crosses by event, which by call, and which never crosses at all.

## Before moving on
<!-- bite: 31628282-3fa5-40fa-8a9e-6039825a0c00 -->

The cut is drawn: two Flask factories, two databases two users can't cross, one shared contract for four events. Nothing flows yet — the API still talks only to itself.

Part 2 builds the crossing that can't lose messages: events written in the same transaction as the change, and a relay that publishes them at least once.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]]. The outbox table, `add_to_outbox` on the caller's transaction connection, and the SKIP LOCKED relay into a Redis Stream.

## Related
<!-- bite: 0c84618b-eda6-4576-98de-3e4377c25247 -->

- [[backend/frameworks/flask/06-other-ways-to-talk/060-mcp-in-production-3|Previous: MCP in Production 3]]
- [[backend/frameworks/flask/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] — the factory shape the second app reuses

## About this lesson
<!-- bite: 2624af2e-65d0-4ffc-a434-8e87b45e4001 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out 1]] in Flask idiom (notifications as a second Flask factory app in the same uv project — the workspace restructure presented as the target shape but deliberately deferred to practice, since the boundary is provable without moving every import; its own database, user, and schema grant (`GRANT CREATE ON SCHEMA public` — scratch-caught `InsufficientPrivilege` on PG16 without it) with its own migration sequence starting at `001_notifications.sql`; shared `contracts/events.py` envelope with per-type versions), and not run as a whole. Verified in scratch while writing: the notifications database/user/grants apply, its migration runs under its own runner, and `create_notifications_app()` answers `/health` against its private database. Scratch ran on locally-present `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). No routes; contract pin stays 56.
- **Level:** Intermediate → Advanced. Lesson 61, part 1 of 4 in this subject's splitting arc (part 2 of 4 is written in this batch), in [[backend/frameworks/flask/index|Flask]]. Covers arguing monolith-first, the two honest split reasons, choosing notifications as the first candidate, a second Flask factory in one uv project, private databases enforced by grants (including PG16's schema grant), and designing versioned events that carry facts, not copies.
