---
id: 081f4a78-699a-49b0-8414-a253cdb1b341
---

# From a Backend 1: The Client, Idempotency and Streams

**Using DynamoDB from a backend is sending the same API operations through the AWS SDK for JavaScript v3, with a document client translating plain JavaScript objects to the service's attribute shapes, while every promise stays exactly where the service put it.**

## Before you start
<!-- bite: ae61f0fa-e245-42ea-8382-f5a17d4b3484 -->

You need:

- the whole subject behind you: keys, reads, indexes, transactions, units, streams and operating signals, [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]] to [[databases/engines/dynamodb/15-operating-it-2|lesson 15]];
- the theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for connection and client discipline in the large. This closing lesson teaches the AWS SDK v3 shapes for DynamoDB from application code, in the vault's JavaScript idiom, and links back instead of repeating backend theory. Every code shape here is **written-not-run**: no SDK was installed, no Local container was started, and no AWS endpoint was called for this subject.

**After this lesson you will be able to:**

1. write the DocumentClient-style `GetCommand`, `PutCommand`, `QueryCommand` and `TransactWriteCommand` shapes for Mama Put's standing questions;
2. place an order idempotently with create-only conditions, counting first landing against replay refusal;
3. sketch a stream consumer with checkpoint-after-handling discipline, labelled against the service feed;
4. configure endpoint and credentials for Local against the AWS service without ever mixing the two branches by accident.

**How to study it:** read each snippet as a shape to verify on your first live run, not as executed code. Counts are Python-modelled; spellings are documented-shape and queued live in the subject's live-check list.

## What using DynamoDB from a backend is
<!-- bite: 8f3bc25b-3ad9-484e-8cc7-495a404e8f4c -->

The commands worked on paper against a modelled table, so what changes when application code, three copies deep, must place orders idempotently and react to every change? The SDK adds marshalling, signing, retries of transport failures and endpoint selection. It cannot add a query path [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] did not design, a strong read a GSI does not offer, freshness a replica has not received, or atomicity beyond the transactional request [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]] clipped. The connection story is also flatter than a relational pool story: requests are HTTPS calls the SDK manages, there is no server-side session to pin, and the endpoint branch, Local at `http://localhost:8000` with dummy credentials or the AWS service with real ones, is the whole configuration hazard, [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]] restated in code.

## Think of it like this
<!-- bite: 6c81c051-4182-4bde-9f2e-e5af5d5813fe -->

Think of each backend copy as a waiter with a smart order pad. The pad translates speech into the kitchen's slip format automatically, the document client. The kitchen's rules are unchanged by the pad's manners: a slip for one dish is fetched by its exact label, a table's worth of slips is still a scan, and a clipped set of slips is stamped together or not at all by the kitchen, not by the pad. One waiter only ever rehearses in the practice room across town, Local; the other serves the real shop, and mixing up their pads is the expensive mistake.

**Where the picture stops working.** Smart pads retry, time out and shape errors in their own words, and those words are version-shaped. This lesson teaches the pad's shapes as written-not-run documentation forms, because no pad was run for this subject and inventing its decimal version or observed behaviour would be exactly the dishonesty [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]] forbade.

## Where we stopped
<!-- bite: bdb61004-aa19-4f52-b68f-a846e1bb98fd -->

[[databases/engines/dynamodb/14-operating-it-1|Lesson 14]] ended with a modelled panel and four cost levers. This closing lesson connects every prior shape to the code that has been knocking since [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]]: commands, idempotence, transactions, a stream worker and endpoint discipline, all labelled written-not-run.

## Terms used in this lesson
<!-- bite: 0e19c3a2-0e05-483f-9ad6-e9267a735fa3 -->

1. **SDK**: This stands for software development kit. Here it is the AWS SDK for JavaScript v3 packages the backend imports to send DynamoDB requests.
2. **Document client**: This is the SDK's document translation layer, DynamoDBDocumentClient over lib-dynamodb, turning plain objects such as price $1500$ into the service's typed attribute shapes and back.
3. **Command**: This is one SDK operation object, such as `GetCommand`, constructed with a plain input object and sent through the client.
4. **Idempotent write**: This is a write whose replay is safe: the create-only condition refuses the second landing and the caller can answer from the first success.
5. **Stream consumer**: This is a worker reading change records from a stream shard with an iterator, handling each record, then checkpointing, [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]]'s feed at work.
6. **Endpoint branch**: This is the configuration fork between Local, `http://localhost:8000` with dummy credentials, and the AWS service endpoint with real credentials. The branches must never share values by accident.

## 1. The client and its four standing commands
<!-- bite: 84da61b1-2785-46ca-af7e-99dc66f77461 -->

```typescript
import { DynamoDBClient } from "@aws-sdk/client-dynamodb";
import {
  DynamoDBDocumentClient, GetCommand, PutCommand,
  QueryCommand, TransactWriteCommand,
} from "@aws-sdk/lib-dynamodb";

const local = process.env.DYNAMODB_ENDPOINT === "local";
const client = DynamoDBDocumentClient.from(new DynamoDBClient({
  endpoint: local ? "http://localhost:8000" : undefined,
  region: process.env.AWS_REGION ?? "eu-west-1",
  credentials: local
    ? { accessKeyId: "dummy", secretAccessKey: "dummy" }
    : undefined,
}));
```

Shapes only, written-not-run, spellings queued for the first live run on the reader's installed SDK line. The document client is the default teaching choice in this subject because Mama Put items are plain objects: `GetCommand({ TableName: "mama-put", Key: { PK: "DISH#1", SK: "DISH#1" } })` sends [[databases/engines/dynamodb/04-querying-1|lesson 04]]'s exact get without hand-writing typed attributes. `PutCommand` stores a whole item under its key, lesson 16's idempotence below. `QueryCommand` carries [[databases/engines/dynamodb/04-querying-1|lesson 04]]'s key condition for Ada's orders and, with `IndexName: "ByStatus"`, [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s board read. `TransactWriteCommand` wraps [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]'s clip item-for-item. What the document layer cannot do is improve any of those operations' contracts; it only changes how the request is spelled, and a reader who hand-writes the low-level typed shapes loses nothing but brevity.

## 2. Idempotent writes: conditions as the receipt
<!-- bite: fd36b1dc-41cd-462a-969f-ee8ad3467fa1 -->

```typescript
await client.send(new PutCommand({
  TableName: "mama-put",
  Item: { PK: "CUSTOMER#1", SK: "ORDER#9", GSI1PK: "STATUS#pending", GSI2PK: "DISH#1", total_naira: 3000 },
  ConditionExpression: "attribute_not_exists(PK)",
}));
```

Checkout retries are certain: networks drop after the service lands a write, clients time out holding a success they never read. The create-only condition turns the replay into a refusal, and the caller's discipline is to treat that specific refusal as already-placed, fetch the stored order by its key, and answer the customer from the record, worked example 2's $1$ landed and $0$ replayed in the model. The provider payment reference gets the same treatment in its own key space, so a retried webhook cannot double-enter a payment. Idempotence here is not a header convention borrowed from HTTP; it is [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]'s condition language doing receipt duty inside the table, which is stronger, because the refusal and the record live in the same atomic item.

## 3. The transactional checkout from code
<!-- bite: 238b9f04-8943-4492-af53-5f131606bf62 -->

`TransactWriteCommand` carries [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]'s three writes as three `TransactItems` entries: the order put and payment put under create-only conditions, the dish update under its portions guard. The backend's whole checkout discipline around it is three sentences. Build the clip from fresh reads where the decision needs them. On cancellation, read the named failed item, from the cancellation reasons, and re-decide before rebuilding, never blind-resending. On success, answer from the clip you built, because all $3$ writes landed together in the service shape. The SDK adds transport retry underneath, but a cancellation is a business answer, not a transport failure, and code that conflates the two either double-places orders or loops forever against an empty dish. Worked example 3 prices the shape at the standing $3$ writes, written-not-run.

## 4. The stream consumer: checkpoint after handling
<!-- bite: 2d7ebd68-e666-46ff-8f9b-063d008d48a4 -->

A stream worker in backend shape holds a shard iterator, reads a batch of records through the SDK's stream operations or a Lambda event-source mapping in the service deployment, handles each record into its own tables or notifications, and only then advances the checkpoint, [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]]'s feed discipline. Crash between handling and checkpointing replays the batch, so every handler is idempotent by construction: upsert the read model, stamp the processed record identity, never append blindly. The modelled trace handles $3$ records moving a checkpoint $0$ to $3$, worked example 4. In Local the feed itself may be absent or shaped differently, so the consumer is taught and modelled against records, and its first live run belongs to the service deployment, labelled so in every sentence that claims it.

## Check your understanding
<!-- bite: 3a771de1-33ec-4151-954a-dc870d3cfe60 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9146ae2b" -->
   A `PutCommand` replay is refused by its create-only condition after a client timeout. The correct backend answer is?

   - [ ] Report failure; the order was not placed
   - [x] Treat the refusal as already-placed, fetch the stored order, and answer from it
   - [ ] Remove the condition and put again unconditionally
   - [ ] Scan for a similar order and merge the two

   <details><summary>Answer</summary>

   Already-placed, worked example 2. The condition's refusal on a timed-out first landing is the receipt working, and the stored item is the customer's answer.
   </details>

2. <!-- q: mcq id="f5694221" -->
   What does the document client change about a `QueryCommand` against `ByStatus`?

   - [ ] It makes the read strongly consistent
   - [ ] It adds a designed path the table lacks
   - [x] Only the spelling: plain objects instead of typed attributes, same eventual GSI contract
   - [ ] It joins the results with the base table automatically

   <details><summary>Answer</summary>

   Spelling only, section 1. Marshalling cannot move consistency or invent paths; [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s GSI rules ride through every client unchanged.
   </details>

3. <!-- q: mcq id="80b6e031" -->
   A stream handler crashes after applying record $2$ of $3$, before checkpointing it. On resume, the worker must expect?

   - [ ] Only record $3$, $2$ is safely past
   - [x] Replay from beyond the last checkpoint, absorbed by idempotent handling
   - [ ] A fresh shard from position $0$ of the whole table
   - [ ] Automatic rollback of record $2$'s effects

   <details><summary>Answer</summary>

   Replay with idempotent absorption, worked example 4. Checkpoint-after-handling means the unfinished record is re-offered by design, and handlers are built to survive it.
   </details>

4. <!-- q: mcq id="afb30f10" -->
   Your `TransactWriteCommand` checkout is cancelled naming the dish portions condition. The next backend step is?

   - [ ] Resend the identical clip through SDK retry settings
   - [x] Re-read the dish item, re-decide on current portions, then rebuild the clip
   - [ ] Place the order anyway without the portions update
   - [ ] Switch the dish read to a scan and resend

   <details><summary>Answer</summary>

   Re-read and re-decide, section 3. The cancellation reason is a business answer naming the failed guard, [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]], and blind resend either fails identically or oversells stale state.
   </details>

5. <!-- q: mcq id="24b76f1e" -->
   Which configuration is the lesson-safe Local branch in section 1's fork?

   - [ ] Service endpoint with dummy credentials hard-coded
   - [ ] Local endpoint with real credentials from the environment
   - [x] Local endpoint `http://localhost:8000` with dummy credentials visible in the Local side only
   - [ ] No endpoint at all, trusting last terminal's flags

   <details><summary>Answer</summary>

   The third, worked example 5. Endpoint and credentials must cross branches together or never, and the dummy values stay readable as dummies on the Local side.
   </details>

## Before moving on
<!-- bite: 553f87ec-33de-4b08-8333-04e79431e86f -->

You can call DynamoDB from code idempotently, run the checkout and consume a stream. **Next:** [[databases/engines/dynamodb/17-from-a-backend-2|17 — From a Backend 2: The Client, Idempotency and Streams, Worked]], which runs each one: a read, a replayed put, the checkout, a stream checkpoint and two endpoints.

## Related
<!-- bite: e1f0e47e-7a6f-48ed-82f6-f9d48dca592c -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Transaction and condition contracts: [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 1cf33c74-a233-4b51-a066-07c95b252266 -->

**Level:** Intermediate. Part of the DynamoDB subject, part 1 of 2 on using it from a backend. Covers AWS SDK for JavaScript v3 shapes in the vault's JavaScript idiom, DynamoDBDocumentClient spelling for `GetCommand`, `PutCommand`, `QueryCommand` and `TransactWriteCommand`, idempotent writes through create-only conditions, the three-write checkout clip from code, a stream consumer checkpointing after handling, and Local-against-service endpoint configuration. The key-lookup framing folded from the former NoSQL reference §2.2 and the eventual-is-fine slice of §8.4 are credited in plain text rather than linked because that file is deleted at merge; both are corrected in-lesson where they age, since document-client objects and transactional writes are not a giant hash map's get-set, and eventual reads are choices and index limits, never the backend's fate. Written-not-run throughout, without exception: no SDK package was installed, no `amazon/dynamodb-local` image was present locally, nothing was pulled, no AWS endpoint was called, SDK v3 spellings, marshalling, cancellation shapes, stream operations and Local's transactional and GSI behaviour are all queued for the first live run, and every count is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
