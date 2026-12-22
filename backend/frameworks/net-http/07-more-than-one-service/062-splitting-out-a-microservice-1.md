---
id: 0de9b60a-62c5-4d12-add1-e236f4069eda
---

# Splitting Out a Microservice 1: Where to Cut

**A microservice is a small program that does one job for the system, owns its own data, and talks to the other programs only through messages and APIs, never by reaching into their code or their database.**

## Before you start
<!-- bite: 8049de46-0807-4284-9504-e4d474f77d48 -->

You should have:

1. The whole of Parts 1 to 5, up to [[backend/frameworks/net-http/06-other-ways-to-talk/061-mcp-in-production-3|MCP in Production 3]].
2. [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' `Settle` and its guarded transaction — the change this lesson's events will ride on.
3. [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]' jobs that are safe to run twice, and their sweeper.
4. [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' contract — the shape the new service will call back through.

After this lesson you will be able to:

1. Decide honestly whether something should be its own service, and pick a good first candidate — and say why payments is a bad one.
2. Lay out several programs in one Go module (`cmd/api`, `cmd/worker`, a new `cmd/notifications`), and *prove* with a boundary test that one doesn't import the other.
3. Give the new service its own database and its own user, and say what it owns and what it must ask the API for.

## What splitting out a microservice is
<!-- bite: 9d9375b4-2624-4af3-9832-b1e92f79e55b -->

Last Tuesday (pretend) the SMS provider was slow for an hour. The API's worker — receipts, delayed emails and partner webhooks to Okada Riders all in one program — filled with retries until the partner webhooks ran late. One provider's bad hour reached our delivery partner. What should be its own program, what should stay, and how do two programs keep from silently disagreeing about what happened? **Splitting one out means moving a job out of the main program into a service of its own, so its failures and its changes stay its own.** The hard part isn't writing the second program. It's making sure the two can never silently disagree about what happened.

This is part 1 of 4. Here we decide whether to split at all, lay out the programs, and prove the boundary. [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] designs the events and the outbox, [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] consumes them in JetStream, and [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]] builds the notifications service itself.

## What to install
<!-- bite: 17d48ef7-0890-454a-a667-9606c8bd5eb0 -->

**NATS**, the message server, run in Docker like Postgres and Redis:

```bash
docker run -d --name mamaput-nats -p 4222:4222 -p 8222:8222 nats:2-alpine -js -m 8222
```

1. **`-js`** switches on **JetStream**, NATS's storage layer: without it, NATS passes messages on and forgets them; with it, messages are kept in streams until every consumer has handled them.
2. **`-m 8222`** opens a small monitoring page at `http://localhost:8222`, handy for seeing streams and consumers.

[[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]] moves it into Docker Compose with everything else.

And the Go client, in the `mama-put` folder:

```bash
go get github.com/nats-io/nats.go@latest
```

It includes the `jetstream` package we'll use. Optionally, the **`nats` command-line tool** lets you look inside streams by hand. It's a Go program, so it installs like grpcurl did in [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]]:

```bash
go install github.com/nats-io/natscli/nats@latest
```

## Where we stopped
<!-- bite: 758a3df5-412d-45ed-8099-0ee6ebe7b619 -->

Look at everything the API's worker does to talk to customers:

1. Receipt emails ([[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]), through an email provider, with its own API key.
2. "How was your food?" emails, delayed an hour.
3. Soon: a text message when the order is ready, through an SMS provider, with another key.

And look at what happened last Tuesday (pretend). The SMS provider was slow for an hour. The worker's `emails` queue filled up, retries piled on, the worker used all its CPU, and [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' partner webhooks to Okada Riders, in the same worker, ran late. One provider's bad hour reached our delivery partner.

Also, Mama has hired someone to look after customer messages: wording, templates, which messages to send when. Every small change to a template means deploying the *whole* API, payments and all.

Those are the two real reasons to split something out: **one part's failures shouldn't reach the rest**, and **one part should change on its own schedule**. Notifications has both.

## Think of it like this
<!-- bite: 31dba463-bbd2-457d-b78e-1f5cc30bab93 -->

When Mama Put was small, Mama took orders, cooked, collected money and shouted "Bayo, your food is ready!", all herself.

Now it's busy. She hires a boy just for calling names and sending texts. He has his own corner, his own phone, his own notebook. Mama doesn't tell him how to send a text; she just writes "order 42 is ready" on a slate by the door. Anyone whose job involves ready orders reads the slate. The boy reads it, looks up who ordered 42, and texts them.

If the boy's phone runs out of credit, Mama keeps cooking. The orders don't stop. The texts are late, and that's all.

The slate is the **event stream**. The boy is the notifications service. "Mama doesn't care who reads the slate" is the point.

**Where the picture stops working.** A slate gets wiped. Our stream keeps every message until each reader has said "done", so when the boy comes back from his break, everything written while he was away is still there, in order.

## Terms used in this lesson
<!-- bite: 91efc8f6-a443-4246-adc3-a3dd3b303795 -->

1. **Monolith**: This is one program that does everything. Not an insult: most good systems start as one, and many stay one.
2. **Service boundary**: This is the line around what a service owns: its job, its code, its data.
3. **Event**: This is a message saying something **already happened**, like `order.paid`. The sender doesn't know or care who's listening.
4. **Command**: This is a message asking someone to **do** something, like "send this email". A command has a target; an event doesn't.
5. **Outbox**: This is a table where a service writes the events it wants to publish, in the same database transaction as the change itself. A separate loop then publishes them.
6. **Stream**: This is an ordered log of messages that stay there after being read. In JetStream, a stream collects every message sent to the subjects it's listening to.
7. **Subject**: This is NATS's name for where a message is sent, like `orders.paid`. Subjects have parts separated by dots, and `orders.>` means "anything under `orders.`".
8. **Durable consumer**: This is a named reader of a stream that the server remembers. It keeps track of which messages its readers have finished, even when every reader is offline.
9. **Acknowledge (ack)**: This is a reader telling the server "I've finished this message", so it isn't given out again.
10. **Eventual consistency**: This means different services see a change at slightly different times. For a moment the API knows order 42 is paid and notifications doesn't yet. Soon they agree.

## Step 1: should you, really?
<!-- bite: 70a47cdd-4374-4961-8599-0c70ee4bb9ce -->

Microservices are fashionable, and many teams regret them. Be honest about the costs before paying them:

| You get | You pay |
|---|---|
| A failure in one service stays there | Every call between services can fail, be slow, or arrive twice |
| Each service deploys on its own | Changes that span services need careful ordering (versions, both shapes for a while) |
| Each service keeps its own secrets and data | Data is in several places; a "join" across services means network calls |
| Teams can own their service | Debugging means following one request through several programs ([[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]]) |
| Scale only the busy part | More to run, watch, secure and pay for |

The usual good advice is **"monolith first"**: build one well-structured program, with feature packages that only talk through interfaces ([[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]]), and split only when a real reason appears. Our packages already declare what they need from each other as small interfaces, so most of the cutting is done.

Mama Put, honestly, could stay one program for years. We're splitting notifications to learn how, and because it's the classic **good first candidate**:

1. It has clear edges: "something happened; tell the customer".
2. It doesn't need to answer anyone in a hurry. A receipt a minute late is fine.
3. It talks to unreliable outside providers, whose failures we want kept away from orders and payments.
4. Nothing else waits for it. Nobody's request fails because a text wasn't sent.

A **bad** first candidate would be "payments" or "menu": the API needs them in the middle of placing an order, so every order would become a network call that can fail.

## Seeing the candidates
<!-- bite: 9b36e236-d2dc-4b5a-8e11-ac608d2d65cf -->

![Choosing the first service to cut out: notifications has clear edges, nothing waits for it (a receipt a minute late is fine) and it talks to unreliable outside providers whose failures we want kept away; payments and menu fail the nothing-waits test, because placing an order needs them in the middle of the request](../../../images/nh-split-candidate.svg)

## Step 2: the new layout
<!-- bite: 2120af0a-5ae2-4153-82c6-5dfe3ef99158 -->

In Node, a second service means a second project with its own `package.json`. In Go, the simplest good shape is **one module, several programs**: each `cmd/` folder is its own `main` package, built into its own binary, run as its own process, shipped in its own Docker image ([[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]]).

```text
mama-put/
├── go.mod                     ← one module, mamaput
├── proto/                     ← the gRPC contracts both services use
├── cmd/
│   ├── api/                   ← the API, since [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]
│   ├── worker/                ← the API's background worker ([[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]])
│   ├── migrate/               ← the API's migrations ([[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]])
│   └── notifications/         ← NEW: the notifications service
└── internal/
    ├── contracts/events/      ← NEW: event names and shapes, shared
    ├── gen/                   ← generated gRPC code, shared
    ├── db/                    ← [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]' migration runner: knows nothing about dishes, shared
    ├── notifications/         ← NEW: everything the notifications service is
    └── app/ menu/ orders/ payments/ auth/ ...   ← the API, as before
```

One repository with several services is a **monorepo**. It keeps the shared contracts in one place, lets one pull request change both sides of a contract, and runs every test together ([[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1]]). One module means one `go.mod` and one set of dependency versions, which for one small team is a gift.

(The alternative is one module per service, tied together with a `go.work` file for local development. It gives each service its own dependency versions, at the cost of more files and more ways for versions to drift. Teams usually move to it when different teams own different services.)

### Proving the boundary

Here's the catch with one module. Nothing *stops* `internal/notifications` from importing `mamaput/internal/orders`: it's all the same module, and Go's `internal/` rule only keeps code out of *other* modules. One quick import "just to reuse the `Order` type", and the two services are tied together again: change `orders`, and notifications changes too, without anyone noticing.

So we make the boundary a test. `internal/notifications/boundary_test.go`:

```go
package notifications

import (
	"os/exec"
	"strings"
	"testing"
)

// The notifications service may use the shared contracts, the generated gRPC code,
// the migration runner, and its own packages. Anything else from mamaput/ belongs to the API.
var allowed = []string{
	"mamaput/cmd/notifications",
	"mamaput/internal/notifications",
	"mamaput/internal/contracts/",
	"mamaput/internal/gen/",
	"mamaput/internal/db",
}

func TestNotificationsDoesNotImportTheAPI(t *testing.T) {
	out, err := exec.Command("go", "list", "-deps", "-f", "{{.ImportPath}}", "mamaput/cmd/notifications").Output()
	if err != nil {
		t.Fatalf("go list: %v", err)
	}
	for _, pkg := range strings.Fields(string(out)) {
		if !strings.HasPrefix(pkg, "mamaput/") {
			continue // the standard library and other modules
		}
		ok := false
		for _, prefix := range allowed {
			ok = ok || strings.HasPrefix(pkg, prefix)
		}
		if !ok {
			t.Errorf("the notifications service imports %s, which belongs to the API", pkg)
		}
	}
}
```

`go list -deps` prints every package a program needs, **including the ones it needs indirectly**. I tried it by adding one innocent import of `orders` to the notifications `main.go`:

```text
--- FAIL: TestNotificationsDoesNotImportTheAPI (0.03s)
    boundary_test.go:33: the notifications service imports mamaput/internal/apperr, which belongs to the API
    boundary_test.go:33: the notifications service imports mamaput/internal/money, which belongs to the API
    boundary_test.go:33: the notifications service imports mamaput/internal/orders, which belongs to the API
FAIL
```

One import of `orders` brought `apperr` and `money` along with it. The test sees all three, and [[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1]]' pipeline will refuse to merge it. That's the one-way import rule from [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]], written down where the computer checks it.

## Seeing the boundary
<!-- bite: 44de6438-416d-49a4-9719-21aa456c4e83 -->

![One Go module, several programs: internal/ stops other modules, not this one, so internal/notifications could import internal/orders and drag apperr and money along; the boundary test runs go list -deps and fails on any mamaput/ package outside the allow-list](../../../images/nh-boundary-imports.svg)

### Who owns which data

The most important rule in this lesson: **a service's database is private.** The notifications service never reads the API's tables, and the API never reads notifications' tables. Everything goes through events or APIs.

Why so strict? Because a shared table is a hidden contract. If notifications reads `users.email` directly, then renaming that column in the API breaks notifications, with no warning, and the two services can never deploy separately again. You'd have a monolith with network problems.

So the notifications service gets its own database, on the same Postgres server for now, with its own user who can't even connect to the API's:

```sql
CREATE DATABASE mamaput_notifications;
CREATE USER notifications WITH PASSWORD 'change-me';
GRANT ALL ON DATABASE mamaput_notifications TO notifications;
REVOKE CONNECT ON DATABASE mamaput FROM PUBLIC;
GRANT CONNECT ON DATABASE mamaput TO mamaput;
```

(Postgres lets every user connect to every database unless you take that away from `PUBLIC`; the last two lines do. [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]] puts these in a setup script.)

It owns:

1. **`sent_notifications`**: every message sent, so we never send the same one twice and support can see what a customer got.
2. **`preferences`**: whether each customer wants texts, emails or both. The API doesn't need to know.

It does **not** own customers' email addresses and phone numbers. Those belong to the API, which is where people edit them. When notifications needs them, it asks (step 6).

## The Go in this lesson
<!-- bite: 849eef9c-8e55-4709-ad51-f1447c9c581e -->

1. **Several `main` packages in one module**: each `cmd/<name>` builds its own program — `go build ./cmd/notifications` — with one `go.mod` and one set of dependency versions.
2. **`go list -deps -f '{{.ImportPath}}'`**: every package a program needs, directly or not. Run from a test with `os/exec`, it turns an architecture rule into a failing test.
3. **`internal/`**: keeps packages out of *other* modules only. Inside one module it stops nothing, which is why the boundary is a test, not a hope.

## Your project so far
<!-- bite: 66c7597a-4b30-4e2d-b329-075354f3d651 -->

```text
mama-put/
├── go.mod                     ← one module, mamaput (+ github.com/nats-io/nats.go)
├── cmd/
│   ├── api/                   ← the API, as before
│   ├── worker/                ← the API's background worker
│   ├── migrate/               ← the API's migrations
│   └── notifications/         ← NEW: the notifications service (an empty main for now)
└── internal/
    ├── notifications/         ← NEW: boundary_test.go passes
    └── app/ menu/ orders/ payments/ auth/ ...   ← the API, as before
```

Plus, outside the module: a `mamaput_notifications` database with its own `notifications` user, who cannot connect to the API's database, and NATS running in Docker with JetStream on.

## Common mistakes
<!-- bite: 2f68fc50-8c62-4da3-8531-3af1e0b5036c -->

1. **Splitting too early, or splitting the wrong thing.** Something the main flow waits on becomes a network call that can fail. Split what can be late.
2. **Sharing a database "for now".** It becomes the hidden contract that stops either side changing. Each service owns its data.
3. **Importing the other service's packages** because it's the same module. Write the boundary test on day one.

## Check your understanding
<!-- bite: c2b4712f-cfbf-4bf8-a18d-dd9b4661629e -->

Try each one before you open the answer.

1. <!-- q: open id="2b116b06-a061-4ebd-8d56-8d23fe3deef8" -->
   Why is notifications a good first service to split out, and payments a bad one?

   <details><summary>Answer</summary>

   Nothing waits for notifications: a receipt a minute late is fine, it has clear edges ("something happened; tell the customer"), and its outside providers (email, SMS) fail in ways we want kept away from orders. Payments is needed in the middle of placing and paying for an order, so splitting it would turn the main flow into network calls that can fail on every order.

   </details>

2. <!-- q: mcq id="87e2c5b1-76ae-486e-b2f4-cec0ca2c5603" -->
   Everything is one Go module. What stops `internal/notifications` importing `internal/orders`?

   - [ ] Go's `internal/` rule refuses it at build time
   - [x] Nothing in Go itself — a boundary test listing `go list -deps` does
   - [ ] The two `main` packages are built separately, so imports fail
   - [ ] A `go.work` file forbids it

   <details><summary>Answer</summary>

   Nothing in Go itself: `internal/` only protects against *other* modules, and notifications is in the same one. The boundary test does it — `go list -deps` lists every package `cmd/notifications` needs, directly or indirectly, and any `mamaput/` package outside the allow-list fails the build. Without it, one import of `orders` (bringing `apperr` and `money` along) would tie the two services together and they could never change separately again.

   </details>

3. <!-- q: open id="1ed413ea-3771-4bd6-9e74-2e630f7465c0" -->
   Notifications needs a customer's email address to send a receipt. Why not just read `users.email` from the API's database?

   <details><summary>Answer</summary>

   Because a shared table is a hidden contract. If notifications reads `users.email` directly, then renaming or restructuring that column in the API breaks notifications with no warning, and the two services can never deploy separately again — a monolith with network problems. Notifications owns its own tables; contact details come through an API (that is step 6, in part 4), fresh at the moment of sending.

   </details>

4. <!-- q: exact id="e832c8dc-815d-4533-8882-bb27067da0d6" answer="3" accept="three" -->
   You add one import of `mamaput/internal/orders` to the notifications service. The boundary test output names three offending packages. Name the other two, besides `orders`.

   <details><summary>Answer</summary>

   `mamaput/internal/apperr` and `mamaput/internal/money` — `orders` imports them, and `go list -deps` lists transitive imports too, which is exactly why the test catches what a look at the import block would miss.

   </details>

5. <!-- q: mcq id="f1b3388e-1cff-4e46-89c8-a0c888f42a52" -->
   Which is the honest reason to split notifications out first?

   - [x] Its failures and its changes happened to be slowing and deploying the rest — an SMS provider's bad hour reached partner webhooks, and template wording waited on whole-API deploys
   - [ ] Microservices are the modern default, so systems should split early
   - [ ] It makes the API faster by moving code out
   - [ ] NATS is already installed

   <details><summary>Answer</summary>

   The first one. "Monolith first": split when a real reason appears — here, one part's failures reaching the rest (the slow SMS provider delaying Okada Riders' webhooks) and one part needing its own change schedule (Funke's templates shouldn't deploy payments). Fashion isn't a reason; the costs table in step 1 is the other side of the bargain.

   </details>

## Practice
<!-- bite: 55040bf5-530d-4bdb-b4ef-d9bdc945c91f -->

1. Add `cmd/notifications` with an empty `main`, and `internal/notifications/boundary_test.go`. Watch it pass, then add an import of `internal/orders` to the notifications `main.go` and watch it fail naming three packages. Remove the import.
2. Create the `mamaput_notifications` database and `notifications` user from step 2, and check the user cannot read the API's tables.
3. Start NATS (`docker run -d --name mamaput-nats -p 4222:4222 -p 8222:8222 nats:2-alpine -js -m 8222`) and open the monitoring page at `http://localhost:8222`.

**Done when** `go test ./internal/notifications/` passes with the boundary test, fails on purpose when `orders` is imported, `psql` as the `notifications` user is refused by the API's database, and JetStream answers on port 4222.

## Before moving on
<!-- bite: 2954fc11-9225-43aa-aa5b-b3afb8b9ef76 -->

You have a second program that does nothing yet, a test that keeps it from quietly becoming part of the first, and a database only it may touch. What it still needs is its reason to exist: hearing that an order was paid. But "tell everyone it's paid" has a trap — a crash between saving the payment and sending the message loses one of them. [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] designs the events, and closes that trap with the outbox.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]].

## Related
<!-- bite: 01284790-c1bc-4f70-a04f-61adc750e08e -->

- [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Next: Splitting Out a Microservice 2: The Outbox and the Relay]]
- [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]] — `Settle`, the change the outbox will join
- [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]] — jobs safe to run twice, and the sweeper the outbox replaces
- [[backend/frameworks/express/07-more-than-one-service/061-splitting-out-a-microservice-1|The same lesson in Express]] — npm workspaces instead of one Go module

## About this lesson
<!-- bite: b8af4c2d-b682-4b82-8fe1-179bc6deb0ed -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 62, part 1 of 4 on splitting out a microservice, in [[backend/frameworks/net-http/index|net/http]]. Covers when to split and a good first candidate, several programs in one module, an import-boundary test with `go list -deps`, a private database per service, and its install (NATS with JetStream).
- **History:** part 1 of the old lesson *Splitting Out a Microservice*, split on 2026-12-10 without re-checking the content; brought to the standard on 2026-12-12. Its old whole-topic outcomes, Go list and quiz were split across parts 1–4.
