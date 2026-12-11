---
id: 0de9b60a-62c5-4d12-add1-e236f4069eda
---

# Splitting Out a Microservice 1: Where to Cut

**A microservice is a small program that does one job for the system, owns its own data, and talks to the other programs only through messages and APIs, never by reaching into their code or their database. Splitting one out means moving a job out of the main program into a service of its own, so its failures and its changes stay its own.** The hard part isn't writing the second program. It's making sure the two can never silently disagree about what happened.

## Before you start
<!-- bite: 8049de46-0807-4284-9504-e4d474f77d48 -->

You should have the whole of Parts 1 to 5, up to [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-in-production-1|lesson 24]]. This lesson leans hardest on lesson 17 (`Settle` and its guarded transaction), lesson 18 (jobs that are safe to run twice), and lesson 22 (the gRPC contract), and it closes a gap each of them admitted.

After this lesson you will be able to:

1. Decide honestly whether something should be its own service, and pick a good first candidate.
2. Lay out several programs in one Go module, and *prove* with a test that one doesn't import the other.
3. Give each service its own database, and design events as a versioned contract.
4. Use the outbox pattern so "the order is paid" and "tell everyone it's paid" can never come apart.
5. Publish events to NATS JetStream, and consume them with a durable consumer: acks, retries with backoff, and messages that can never succeed.
6. Build the notifications service, which reacts to events and asks the API for what it needs over gRPC.

## What to install
<!-- bite: 17d48ef7-0890-454a-a667-9606c8bd5eb0 -->

**NATS**, the message server, run in Docker like Postgres and Redis:

```bash
docker run -d --name mamaput-nats -p 4222:4222 -p 8222:8222 nats:2-alpine -js -m 8222
```

1. **`-js`** switches on **JetStream**, NATS's storage layer: without it, NATS passes messages on and forgets them; with it, messages are kept in streams until every consumer has handled them.
2. **`-m 8222`** opens a small monitoring page at `http://localhost:8222`, handy for seeing streams and consumers.

Lesson 28 moves it into Docker Compose with everything else.

And the Go client, in the `mama-put` folder:

```bash
go get github.com/nats-io/nats.go@latest
```

It includes the `jetstream` package we'll use. Optionally, the **`nats` command-line tool** lets you look inside streams by hand. It's a Go program, so it installs like grpcurl did in lesson 22:

```bash
go install github.com/nats-io/natscli/nats@latest
```

## Where we stopped
<!-- bite: 758a3df5-412d-45ed-8099-0ee6ebe7b619 -->

Look at everything the API's worker does to talk to customers:

1. Receipt emails (lesson 18), through an email provider, with its own API key.
2. "How was your food?" emails, delayed an hour.
3. Soon: a text message when the order is ready, through an SMS provider, with another key.

And look at what happened last Tuesday (pretend). The SMS provider was slow for an hour. The worker's `emails` queue filled up, retries piled on, the worker used all its CPU, and lesson 17's partner webhooks to Okada Riders, in the same worker, ran late. One provider's bad hour reached our delivery partner.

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
| Teams can own their service | Debugging means following one request through several programs (lesson 27) |
| Scale only the busy part | More to run, watch, secure and pay for |

The usual good advice is **"monolith first"**: build one well-structured program, with feature packages that only talk through interfaces (lessons 4 and 5), and split only when a real reason appears. Our packages already declare what they need from each other as small interfaces, so most of the cutting is done.

Mama Put, honestly, could stay one program for years. We're splitting notifications to learn how, and because it's the classic **good first candidate**:

1. It has clear edges: "something happened; tell the customer".
2. It doesn't need to answer anyone in a hurry. A receipt a minute late is fine.
3. It talks to unreliable outside providers, whose failures we want kept away from orders and payments.
4. Nothing else waits for it. Nobody's request fails because a text wasn't sent.

A **bad** first candidate would be "payments" or "menu": the API needs them in the middle of placing an order, so every order would become a network call that can fail.

## Step 2: the new layout
<!-- bite: 2120af0a-5ae2-4153-82c6-5dfe3ef99158 -->

In Node, a second service means a second project with its own `package.json`. In Go, the simplest good shape is **one module, several programs**: each `cmd/` folder is its own `main` package, built into its own binary, run as its own process, shipped in its own Docker image (lesson 28).

```text
mama-put/
├── go.mod                     ← one module, mamaput
├── proto/                     ← the gRPC contracts both services use
├── cmd/
│   ├── api/                   ← the API (since lesson 1)
│   ├── worker/                ← the API's background worker (lesson 18)
│   ├── migrate/               ← the API's migrations (lesson 8)
│   └── notifications/         ← NEW: the notifications service
└── internal/
    ├── contracts/events/      ← NEW: event names and shapes, shared
    ├── gen/                   ← generated gRPC code, shared
    ├── db/                    ← lesson 8's migration runner: knows nothing about dishes, shared
    ├── notifications/         ← NEW: everything the notifications service is
    └── app/ menu/ orders/ payments/ auth/ ...   ← the API, as before
```

One repository with several services is a **monorepo**. It keeps the shared contracts in one place, lets one pull request change both sides of a contract, and runs every test together (lesson 29). One module means one `go.mod` and one set of dependency versions, which for one small team is a gift.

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

One import of `orders` brought `apperr` and `money` along with it. The test sees all three, and lesson 29's pipeline will refuse to merge it. That's the one-way import rule from lesson 4, written down where the computer checks it.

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

(Postgres lets every user connect to every database unless you take that away from `PUBLIC`; the last two lines do. Lesson 28 puts these in a setup script.)

It owns:

1. **`sent_notifications`**: every message sent, so we never send the same one twice and support can see what a customer got.
2. **`preferences`**: whether each customer wants texts, emails or both. The API doesn't need to know.

It does **not** own customers' email addresses and phone numbers. Those belong to the API, which is where people edit them. When notifications needs them, it asks (step 6).

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2: The Outbox and the Relay]].

## About this lesson
<!-- bite: b8af4c2d-b682-4b82-8fe1-179bc6deb0ed -->

Part 1 of 4 of the old lesson *Splitting Out a Microservice*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4: A Notification Platform]] until it is brought to the standard.
