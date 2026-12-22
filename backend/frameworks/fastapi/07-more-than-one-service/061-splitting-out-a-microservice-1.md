---
id: 64df2efc-c566-47d1-a866-d43a82108255
---

# Splitting Out a Microservice 1: Where to Cut

**A microservice is a separate program, with its own code, its own data and its own deploys, that does one part of a bigger system's job and talks to the other parts only through the network.**

## Before you start
<!-- bite: b40574f1-f1c8-4da0-bc25-f41d8f278e72 -->

You should have everything up to [[backend/frameworks/fastapi/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3]], and especially the jobs from [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] and the gRPC server from [[backend/frameworks/fastapi/06-other-ways-to-talk/054-grpc-1|gRPC 1]].

After this lesson you will be able to:

1. Say honestly when splitting a service is worth it, and what it costs.
2. Choose a good first service to split out, and decide which data it owns.
3. Design events: names, a shared envelope, versions, and how much data they carry.

## What a microservice is
<!-- bite: d7498c42-c05b-4cfb-8b6a-18454a58752e -->

So far Mama Put has been one program, plus its worker. But one SMS provider's bad hour just made our delivery partner's webhooks late, and changing a receipt's wording means deploying payments too. So when should a job become a program of its own, and where do we draw the line? **Splitting one out means taking a job your main app does today and giving it to a new service of its own.** This lesson makes Mama Put two services, and the hard part isn't writing the second one. It's how they talk without becoming one program again, tangled across a network.

This is part 1 of 4. Here we decide whether to split at all, what to split out first, who owns which data, and what the events between the services look like. Part 2 publishes those events reliably with an outbox. Part 3 builds the notifications service that reads them, and part 4 grows it into a platform for every message.

## Where we stopped
<!-- bite: 79f93eb5-5d48-4107-a640-1392acc58db1 -->

Look at everything the API's worker does to talk to customers:

1. Receipt emails (Background Jobs 2), through an email provider, with its own API key.
2. "How was your food?" emails, delayed an hour.
3. Soon: a text message when the order is ready, through an SMS provider, with another key.

And look at what happened last Tuesday (pretend). The SMS provider was slow for an hour. The worker's jobs filled up, retries piled on, the worker used all its CPU, and Payments and Webhooks 3's partner webhooks to Okada Riders, in the same worker, ran late. One provider's bad hour reached our delivery partner.

Also, Mama has hired someone to look after customer messages: wording, templates, which messages to send when. Every small change to a template means deploying the *whole* API, payments and all.

Those are the two real reasons to split something out: **one part's failures shouldn't reach the rest**, and **one part should change on its own schedule**. Notifications has both.

## Think of it like this
<!-- bite: 12a17c33-87bb-4b79-9950-92f5d3be3abe -->

When Mama Put was small, Mama took orders, cooked, collected money and shouted "Bayo, your food is ready!", all herself.

Now it's busy. She hires a boy just for calling names and sending texts. He has his own corner, his own phone, his own list of customers' numbers. Mama doesn't tell him how to send a text; she just rings a little bell and calls "order 42 is ready" into the room. Anyone whose job involves ready orders hears it. The boy hears, looks up who ordered 42, and texts them.

If the boy's phone runs out of credit, Mama keeps cooking. The orders don't stop. The texts are late, and that's all.

The bell and the call into the room are **events**. The boy is the notifications service. "Mama doesn't care who's listening" is the point.

**Where the picture stops working.** In a room, if the boy steps out, he misses the call. Our events must wait for him: when he comes back, everything called while he was away must still be there, in order. That's what a stream with consumer groups gives us (part 3).

## Terms used in microservices
<!-- bite: 9499e6a1-ef90-4b8b-b466-6dd9a410848c -->

1. **Monolith**: This is one program that does everything. Not an insult: most good systems start as one, and many stay one.
2. **Service boundary**: This is the line around what a service owns: its job, its code, its data.
3. **Event**: This is a message saying something **already happened**, like `order.paid`. The sender doesn't know or care who's listening.
4. **Command**: This is a message asking someone to **do** something, like "send this email". Compare with an event: a command has a target; an event doesn't.
5. **Eventual consistency**: This means different services see a change at slightly different times. For a moment, the API knows order 42 is paid and notifications doesn't yet. Soon, they agree.

## Step 1: should you, really?
<!-- bite: 6481f6f2-4c4d-4b04-90f3-be7fe78f2554 -->

Microservices are fashionable, and many teams regret them. Be honest about the costs before paying them:

| You get | You pay |
|---|---|
| A failure in one service stays there | Every call between services can fail, be slow, or arrive twice |
| Each service deploys on its own | Changes that span services need careful ordering (versions, both shapes for a while) |
| Each service keeps its own secrets and data | Data is in several places; "join" across services means network calls |
| Teams can own their service | Debugging means following one request through several programs (Observability 3) |
| Scale only the busy part | More to run, watch, secure and pay for |

The usual good advice is **"monolith first"**: build one well-structured program, with clear folders and services inside (Structuring a FastAPI App and Wiring Dependencies), and split only when a real reason appears. Feature folders that only talk through service interfaces are already most of the way there. That's why this split will be fairly painless — our folders (`menu/`, `orders/`, `payments/`) already have service boundaries.

Mama Put, honestly, could stay one program for years. We're splitting notifications to learn how, and because it's the classic **good first candidate**:

1. It has clear edges: "something happened; tell the customer".
2. It doesn't need to answer anyone in a hurry. A receipt a minute late is fine.
3. It talks to unreliable outside providers, whose failures we want kept away from orders and payments.
4. Nothing else needs to wait for it. Nobody's request fails because a text wasn't sent.

A **bad** first candidate would be "payments" or "menu": the API needs them in the middle of placing an order, so every order would become a network call that can fail.

## Step 2: the new layout — a uv workspace monorepo
<!-- bite: 08db7e8a-b42f-4b60-9e1b-33a4c4727fb1 -->

Two services, plus things they share, in one repository (a **monorepo**):

```text
mama-put/
├── api/              ← the current app, moved down one folder (app/, migrations/, worker.py)
├── notifications/    ← NEW: the notifications service (its own FastAPI app, its own pyproject)
├── proto/            ← moved up from api/: .proto files both services use
└── contracts/        ← NEW: event definitions both services use (a tiny Python package)
```

A monorepo keeps shared contracts in one place, lets one pull request change both sides, and runs all tests together (CI and Deployment 1). Some companies use one repository per service instead; then shared contracts go in their own repository or package. Both work. For two services and one team, a monorepo is simpler.

In Python the workspace mechanism is **uv workspaces**: the root `pyproject.toml` declares the members, and each service stays its own package with its own dependencies, lockfile entry, tests, and (in Production Config and Docker 2) its own Docker image:

```toml
[tool.uv.workspace]
members = ["api", "notifications", "contracts"]
```

Each member is a normal package (`api/pyproject.toml`, `notifications/pyproject.toml`, `contracts/pyproject.toml` listing `pydantic`); the workspace installs them into one environment at the root, editable, so `contracts` is importable from both services. (This lesson designs the split; the folder move itself is the practice at the end, done carefully with the test suite as the net. Sharing a repository is not sharing a program, and sharing an environment is not sharing a process.)

## Step 3: who owns which data
<!-- bite: 091afa59-659a-4c6f-b625-6d0a01f3d5b2 -->

The most important rule in this lesson: **a service's database is private.** The notifications service never reads the API's tables, and the API never reads notifications' tables. Everything goes through events or APIs.

Why so strict? Because a shared table is a hidden contract. If notifications reads `users.email` directly, then renaming that column in the API breaks notifications, with no warning, and the two services can never deploy separately again. You'd have a monolith with network problems.

So the notifications service gets its own database, on the same Postgres server for now, with its own user that can't see the API's database:

```sql
CREATE DATABASE mama_put_notifications;
CREATE USER notifications WITH PASSWORD '...';
GRANT ALL ON DATABASE mama_put_notifications TO notifications;
```

It owns:

1. **`sent_notifications`**: every message sent, so we never send the same one twice and support can see what a customer got.
2. **`preferences`**: whether each customer wants texts, emails or both. The API doesn't need to know.

It does **not** own customers' email addresses and phone numbers. Those belong to the API, which is where people edit them. When notifications needs them, it asks (part 3) — over gRPC, the door built for exactly this in gRPC 1.

## Seeing the two services
<!-- bite: 1d4be060-b3a0-4a05-bf10-358ef9a14100 -->

Who owns what after the split, and the only two ways data crosses between the services.

![The API owns orders, payments, customers and the menu in the mama_put database; notifications owns sent_notifications and preferences in mama_put_notifications; events like order.paid flow from the API to notifications through a stream, details flow back over gRPC, and neither service reads the other's database](../../../images/fa-service-split.svg)

## Step 4: designing events
<!-- bite: 7ef8ba4d-8af1-403d-a712-33f8c30e944c -->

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
<!-- bite: ed71d32c-8b98-4534-ad50-254c96cc52a9 -->

Two questions every event raises: how it changes safely, and how much it should say.

**Versions, because Versioning 1 promised.** Events are an API too: other services depend on their shape. The same rules apply. Adding a field is safe (consumers ignore fields they don't know, because our Pydantic models aren't `extra="forbid"`). Removing or changing a field is breaking: publish `version: 2` *alongside* `version: 1` for a while, move every consumer to v2, then stop publishing v1.

**How much data should an event carry?** Two styles:

1. **Thin events**: just ids. `{order_id: 42}`. Consumers call back to get the rest. Always fresh, but every event causes a call.
2. **Fat events**: everything a consumer might want, including copies of data. No calls needed, but you're spreading copies of data everywhere, and they go stale.

Ours sit in between: the **facts of what happened** (who, what, how much, when), but not copies of data that lives elsewhere and changes on its own, like the customer's email address or the dish's name. Personal contact details especially don't belong in events: events are stored, replayed and read by every consumer, now and in the future.

## The Python in this lesson
<!-- bite: d40d7998-9cb7-474f-a14b-887564e364c0 -->

1. **`[tool.uv.workspace] members = [...]`**: uv's workspace declaration. One root environment, several packages; each service keeps its own `pyproject.toml` and dependencies, installed editable from the root.
2. **`class Envelope(BaseModel)` with `data: dict`**: The shared envelope is deliberately untyped at the top level; the per-type models in `EVENT_TYPES` give each event's payload its exact shape, validated by the consumer.
3. **`version: int` beside `type`**: The version belongs to the *data shape of that type*, not to the envelope — `order.paid` can be at v2 while `order.ready` is still v1.
4. **A database per service, a user per database**: `GRANT` on the notifications database to its own user is what makes "never reads the API's tables" a fact the server enforces, not a promise the code makes.

## Your project so far
<!-- bite: 7d439bfc-ab49-4b18-8c09-4301734f5b67 -->

```text
mama-put/
├── pyproject.toml                ← uv workspace: api, notifications, contracts
├── api/                          ← the current app (move is the practice; tests are the net)
├── notifications/                ← NEW (scaffold): its own app and pyproject next lesson
├── proto/                        ← .proto files both services build from
└── contracts/
    └── events.py                 ← NEW: Envelope, OrderPaidV1, OrderReadyV1, EVENT_TYPES
```

Only the new and changed files are shown. The services still talk only inside the API until part 2's outbox publishes the events.

## Common mistakes
<!-- bite: 36c6d9f9-580d-4e3d-9946-9d75cd18851e -->

1. **Splitting payments or menu first.** They're needed mid-request; every order becomes a network call that can fail. Notifications first: clear edges, no urgency.
2. **A shared database.** A hidden contract with no warning when it changes. Private databases, enforced by grants.
3. **Copies of personal data in events.** Events are stored and replayed forever. Facts of what happened, ids — not email addresses.
4. **Commands dressed as events.** "Send this email" names a target; `order.paid` doesn't. If you must name who should act, it's a command — be honest about which you built.

## Check your understanding
<!-- bite: 7fb2b551-57c6-4f56-a3c6-e739f53047f8 -->

Try each one before you open the answer.

1. <!-- q: open id="582281d0" -->
   Give the two real reasons to split notifications out, in Mama Put's terms.

   <details><summary>Answer</summary>

   Failure isolation (an SMS provider's bad hour filled the worker and made Okada Riders' webhooks late — in its own service it only delays texts) and independent change (template wording changes shouldn't redeploy payments).

   </details>

2. <!-- q: mcq id="6e026bc1" -->
   Why is "payments" a bad first service to split out?

   - [x] Placing an order needs it mid-request, so every order becomes a network call that can fail
   - [ ] Payments is too small to matter
   - [ ] It has no data of its own
   - [ ] gRPC can't serve it

   <details><summary>Answer</summary>

   The API needs payments *inside* the order flow. Splitting it puts a fallible network hop in the middle of every checkout. Good first candidates have clear edges and nobody waiting urgently on them.

   </details>

3. <!-- q: open id="383c9fe3" -->
   Notifications needs a customer's email to send a receipt. Why can't it just read `users.email`, and what does it do instead?

   <details><summary>Answer</summary>

   A shared table is a hidden contract: renaming the column breaks notifications with no warning, and they can never deploy separately again. Instead it asks the API — over gRPC (part 3) — when it needs details. The API owns contact data; notifications owns what it sent and preferences.

   </details>

4. <!-- q: exact id="dee296be" answer="1" -->
   `order.paid` needs a new field in its payload, safely. What `version` does the new event carry?

   <details><summary>Answer</summary>

   Still `1`: adding a field is safe (consumers ignore unknown fields, models aren't `extra="forbid"`). Only a remove/rename/change bumps to `version: 2`, published alongside v1 until consumers move.

   </details>

5. <!-- q: gap id="cd1d3f89" answers="event|command" -->
   "Something already happened" is an ___, and it names no receiver; "please do this" naming a target is a ___.

   <details><summary>Answer</summary>

   An **event** vs a **command**. `order.paid` is an event (anyone may listen); "send this email" is a command (it has a target). Naming the target is how you know you've built a command.

   </details>

## Practice
<!-- bite: 7a32af44-4695-44c4-9bbb-81154597c876 -->

1. Create the notifications database and user, the `contracts` package, and the uv workspace members; move the app under `api/` with the full test suite green after the move.
2. Write the `OrderPlacedV1` and `OrderCollectedV1` payload models beside the two given, and a round-trip test (model → JSON → envelope → model).

**Done when** both services' test suites run from the workspace root, the notifications database user cannot read the API database (`SELECT` on `mama_put.orders` as that user is refused), and the contracts package is imported by both sides with one definition.

## Before moving on
<!-- bite: bebf173b-b568-40e8-8ae7-52de41c3a020 -->

Mama Put is now two services on paper with private data, shared contracts, and events designed to carry facts without personal data. Notifications exists as a database and a promise.

Part 2 makes the promise real — and hits the problem this whole part exists to solve: publishing an event from the same breath as the change that caused it, with no transaction spanning both.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]]. Events written in the same transaction as the change, and a relay that publishes them at least once.

## Related
<!-- bite: 3105b473-76d8-4878-b130-76a8d248480a -->

- [[backend/frameworks/fastapi/06-other-ways-to-talk/060-mcp-in-production-3|Previous: MCP in Production 3]]
- [[backend/frameworks/fastapi/06-other-ways-to-talk/054-grpc-1|gRPC 1]] — the door notifications uses to ask for details
- [[backend/frameworks/fastapi/03-designing-the-api-properly/021-versioning-1|Versioning 1]] — add, don't change, applied to events

## About this lesson
<!-- bite: 4dc2a477-0de5-4044-b055-16dcbaf0dee1 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]] in FastAPI/uv idiom, and not run. Adaptations pinned: the monorepo is a **uv workspace** (root `pyproject.toml` with `api`/`notifications`/`contracts` members, each service its own package and image-to-be) rather than npm workspaces; shared contracts are Pydantic models (`Envelope` + per-type payloads in `EVENT_TYPES`) imported by both services; private databases are enforced by Postgres grants (separate database + user for notifications), with contact details fetched back over gRPC rather than copied into events. The folder move itself is sequenced as the practice, with the existing test suite as the safety net, and no routes change — contract pin stays 118. Live-check risks: uv workspace member layout and editable installs in the installed uv, grant boundaries between the two databases on one server, and Pydantic's default extra-field handling for forward-compatible event payloads.
- **Level:** Intermediate → Advanced. Lesson 61, part 1 of 4 on splitting out a microservice, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers when splitting is worth it and what it costs, choosing notifications as the first service, a uv-workspace monorepo layout, private databases and data ownership, and designing versioned events (envelope, thin-vs-fat payloads).
