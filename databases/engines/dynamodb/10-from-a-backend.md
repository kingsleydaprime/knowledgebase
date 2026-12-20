---
id: e4feafe0-14f1-4a91-8c50-87baa5bc1abe
---

# From a Backend

**Using DynamoDB from a backend is sending the same API operations through the AWS SDK for JavaScript v3, with a document client translating plain JavaScript objects to the service's attribute shapes, while every promise stays exactly where the service put it.**

## Before you start
<!-- bite: fdf5b262-ffa0-4e0b-a9f4-d06e1334445a -->

You need:

- the whole subject behind you: keys, reads, indexes, transactions, units, streams and operating signals, lessons 01 to 09;
- the theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for connection and client discipline in the large. This closing lesson teaches the AWS SDK v3 shapes for DynamoDB from application code, in the vault's JavaScript idiom, and links back instead of repeating backend theory. Every code shape here is **written-not-run**: no SDK was installed, no Local container was started, and no AWS endpoint was called for this subject.

**After this lesson you will be able to:**

1. write the DocumentClient-style `GetCommand`, `PutCommand`, `QueryCommand` and `TransactWriteCommand` shapes for Mama Put's standing questions;
2. place an order idempotently with create-only conditions, counting first landing against replay refusal;
3. sketch a stream consumer with checkpoint-after-handling discipline, labelled against the service feed;
4. configure endpoint and credentials for Local against the AWS service without ever mixing the two branches by accident.

**How to study it:** read each snippet as a shape to verify on your first live run, not as executed code. Counts are Python-modelled; spellings are documented-shape and queued live in the subject's live-check list.

## What using DynamoDB from a backend is
<!-- bite: 8f3bc25b-3ad9-484e-8cc7-495a404e8f4c -->

The commands worked on paper against a modelled table, so what changes when application code, three copies deep, must place orders idempotently and react to every change? The SDK adds marshalling, signing, retries of transport failures and endpoint selection. It cannot add a query path lesson 02 did not design, a strong read a GSI does not offer, freshness a replica has not received, or atomicity beyond the transactional request lesson 05 clipped. The connection story is also flatter than a relational pool story: requests are HTTPS calls the SDK manages, there is no server-side session to pin, and the endpoint branch, Local at `http://localhost:8000` with dummy credentials or the AWS service with real ones, is the whole configuration hazard, lesson 01 restated in code.

## Think of it like this
<!-- bite: 6c81c051-4182-4bde-9f2e-e5af5d5813fe -->

Think of each backend copy as a waiter with a smart order pad. The pad translates speech into the kitchen's slip format automatically, the document client. The kitchen's rules are unchanged by the pad's manners: a slip for one dish is fetched by its exact label, a table's worth of slips is still a scan, and a clipped set of slips is stamped together or not at all by the kitchen, not by the pad. One waiter only ever rehearses in the practice room across town, Local; the other serves the real shop, and mixing up their pads is the expensive mistake.

**Where the picture stops working.** Smart pads retry, time out and shape errors in their own words, and those words are version-shaped. This lesson teaches the pad's shapes as written-not-run documentation forms, because no pad was run for this subject and inventing its decimal version or observed behaviour would be exactly the dishonesty lesson 01 forbade.

## Where we stopped
<!-- bite: bdb61004-aa19-4f52-b68f-a846e1bb98fd -->

Lesson 09 ended with a modelled panel and four cost levers. This closing lesson connects every prior shape to the code that has been knocking since lesson 01: commands, idempotence, transactions, a stream worker and endpoint discipline, all labelled written-not-run.

## Terms used in this lesson
<!-- bite: 0e19c3a2-0e05-483f-9ad6-e9267a735fa3 -->

1. **SDK**: This stands for software development kit. Here it is the AWS SDK for JavaScript v3 packages the backend imports to send DynamoDB requests.
2. **Document client**: This is the SDK's document translation layer, DynamoDBDocumentClient over lib-dynamodb, turning plain objects such as price $1500$ into the service's typed attribute shapes and back.
3. **Command**: This is one SDK operation object, such as `GetCommand`, constructed with a plain input object and sent through the client.
4. **Idempotent write**: This is a write whose replay is safe: the create-only condition refuses the second landing and the caller can answer from the first success.
5. **Stream consumer**: This is a worker reading change records from a stream shard with an iterator, handling each record, then checkpointing, lesson 07's feed at work.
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

Shapes only, written-not-run, spellings queued for the first live run on the reader's installed SDK line. The document client is the default teaching choice in this subject because Mama Put items are plain objects: `GetCommand({ TableName: "mama-put", Key: { PK: "DISH#1", SK: "DISH#1" } })` sends lesson 03's exact get without hand-writing typed attributes. `PutCommand` stores a whole item under its key, lesson 10's idempotence below. `QueryCommand` carries lesson 03's key condition for Ada's orders and, with `IndexName: "ByStatus"`, lesson 04's board read. `TransactWriteCommand` wraps lesson 05's clip item-for-item. What the document layer cannot do is improve any of those operations' contracts; it only changes how the request is spelled, and a reader who hand-writes the low-level typed shapes loses nothing but brevity.

## 2. Idempotent writes: conditions as the receipt
<!-- bite: fd36b1dc-41cd-462a-969f-ee8ad3467fa1 -->

```typescript
await client.send(new PutCommand({
  TableName: "mama-put",
  Item: { PK: "CUSTOMER#1", SK: "ORDER#9", GSI1PK: "STATUS#pending", GSI2PK: "DISH#1", total_naira: 3000 },
  ConditionExpression: "attribute_not_exists(PK)",
}));
```

Checkout retries are certain: networks drop after the service lands a write, clients time out holding a success they never read. The create-only condition turns the replay into a refusal, and the caller's discipline is to treat that specific refusal as already-placed, fetch the stored order by its key, and answer the customer from the record, worked example 2's $1$ landed and $0$ replayed in the model. The provider payment reference gets the same treatment in its own key space, so a retried webhook cannot double-enter a payment. Idempotence here is not a header convention borrowed from HTTP; it is lesson 05's condition language doing receipt duty inside the table, which is stronger, because the refusal and the record live in the same atomic item.

## 3. The transactional checkout from code
<!-- bite: 238b9f04-8943-4492-af53-5f131606bf62 -->

`TransactWriteCommand` carries lesson 05's three writes as three `TransactItems` entries: the order put and payment put under create-only conditions, the dish update under its portions guard. The backend's whole checkout discipline around it is three sentences. Build the clip from fresh reads where the decision needs them. On cancellation, read the named failed item, from the cancellation reasons, and re-decide before rebuilding, never blind-resending. On success, answer from the clip you built, because all $3$ writes landed together in the service shape. The SDK adds transport retry underneath, but a cancellation is a business answer, not a transport failure, and code that conflates the two either double-places orders or loops forever against an empty dish. Worked example 3 prices the shape at the standing $3$ writes, written-not-run.

## 4. The stream consumer: checkpoint after handling
<!-- bite: 2d7ebd68-e666-46ff-8f9b-063d008d48a4 -->

A stream worker in backend shape holds a shard iterator, reads a batch of records through the SDK's stream operations or a Lambda event-source mapping in the service deployment, handles each record into its own tables or notifications, and only then advances the checkpoint, lesson 07's feed discipline. Crash between handling and checkpointing replays the batch, so every handler is idempotent by construction: upsert the read model, stamp the processed record identity, never append blindly. The modelled trace handles $3$ records moving a checkpoint $0$ to $3$, worked example 4. In Local the feed itself may be absent or shaped differently, so the consumer is taught and modelled against records, and its first live run belongs to the service deployment, labelled so in every sentence that claims it.

## Worked example 1: one dish through GetCommand
<!-- bite: c1796bec-f638-4d2a-914e-27b55ca8172c -->

**Formula.** Items returned by the modelled command $=$ items stored under the exact key `DISH#1` and `DISH#1`.

**Knowns:** lesson 02's model stores one Jollof rice item, price $1500$, under that pair. The SDK shape sends the same pair as a plain object key.

**Want:** items returned $= ?$

## Worked example 1 continued: one dish through GetCommand
<!-- bite: dffb8342-3256-4553-aff9-517a387f9339 -->

**Put in the values:**

$$\begin{aligned}
\text{stored under key} &= 1 &&\text{one modelled dish item} \\
\text{returned} &= 1 &&\text{Jollof rice at 1500}
\end{aligned}$$

The modelled answer is $\mathbf{1}$ item. The document client changed the spelling from typed attributes to a plain object and changed nothing else: same exact key, same one item, same missing-key $0$ branch lesson 03 taught. No SDK call was executed for this subject; the shape is written-not-run and queued live below.

![SDK command shapes table mapping Get, Put, Query and TransactWrite to modelled Mama Put uses.](images/dy-10-sdk-commands.svg)

## Worked example 2: idempotent put, first lands, replay refused
<!-- bite: dd00aa7d-111d-440e-afca-1ce18b88d595 -->

**Formula.** Stored items after first put $= 1$. After a replay under the same create-only condition, stored items $=$ still $1$, landed again $= 0$.

**Knowns:** modelled key set starts empty for `ORDER#9`. First `PutCommand` carries condition attribute `PK` does not exist. The identical replay follows a modelled network timeout after the first landing.

**Want:** first landing, replay landing, and final stored count $= ?$

## Worked example 2 continued: idempotent put, first lands, replay refused
<!-- bite: b2c3c4df-9cf2-4843-bbf5-d3f5408cb612 -->

**Put in the values:**

$$\begin{aligned}
\text{first landing} &= 1 &&\text{condition passes on an absent key} \\
\text{replay landing} &= 0 &&\text{condition refuses the same key} \\
\text{final stored} &= 1 &&\text{one order item, answered from the record}
\end{aligned}$$

First lands $\mathbf{1}$, replay lands $\mathbf{0}$, final store $\mathbf{1}$ item. The customer whose client retried through a timeout receives the original order $9$, not a second one and not an error, because the refusal is read as receipt-lost rather than failure. That reading discipline is the lesson; the condition is only its mechanism.

![Idempotent conditional put landing once and refusing the replay in the model.](images/dy-10-idempotent-put.svg)

## Worked example 3: checkout as one TransactWriteCommand
<!-- bite: 2d9369f5-c490-4086-ae8d-efbf069db739 -->

**Formula.** Transactional writes $=$ order put $(1)$ $+$ payment put $(1)$ $+$ guarded dish update $(1)$.

**Knowns:** lesson 05's clip, rebuilt as the SDK's transactional command shape. Portions modelled at $12$, take $2$, guard passes in this trace.

**Want:** writes in the clip, and the backend's success answer source $= ?$

## Worked example 3 continued: checkout as one TransactWriteCommand
<!-- bite: 95b15422-f114-42d7-a562-27a58caf5144 -->

**Put in the values:**

$$\begin{aligned}
\text{clip writes} &= 1 + 1 + 1 &&\text{add the three entries} \\
&= 3 &&\text{result}
\end{aligned}$$

The modelled clip carries $\mathbf{3}$ writes, landing together in the service shape with portions $12 - 2 = \mathbf{10}$, and the backend answers success from the clip it built because together-or-not-at-all is the request's own promise, lesson 05. On cancellation the same code path re-reads the named item instead, section 3. Written-not-run: the SDK spelling, the cancellation reason shapes and Local's transactional fidelity are all first-live-run confirmations listed below.

![Backend checkout built as one TransactWriteCommand with three modelled writes.](images/dy-10-transaction-backend.svg)

## Worked example 4: stream consumer checkpoint
<!-- bite: 3b71da4c-7fa2-4f8d-b794-f99bf0986a52 -->

**Formula.** Checkpoint position after handling $r$ records from $0$, checkpointing after each $=$ $r$, in the modelled trace.

**Knowns:** modelled batch of $3$ stream records. Handler upserts each record's effect idempotently, then advances the shard iterator.

**Want:** checkpoint after the batch $= ?$

## Worked example 4 continued: stream consumer checkpoint
<!-- bite: c776f9b7-c005-4990-b655-90058c92113c -->

**Put in the values:**

$$\begin{aligned}
\text{start} &= 0 &&\text{initial modelled position} \\
\text{after record 1} &= 1 &&\text{handle, then checkpoint} \\
\text{after record 2} &= 2 &&\text{handle, then checkpoint} \\
\text{after record 3} &= 3 &&\text{result}
\end{aligned}$$

The checkpoint ends at $\mathbf{3}$ modelled positions. A crash after handling record $2$ but before its checkpoint replays from position $1$ in the model, and the idempotent handler absorbs the replay without double-applying, which is the entire consumer contract in one trace. The feed consumed here is modelled records; Local's stream presence is version-dependent and the consumer's first real run is service-side, section 4.

![Stream consumer checkpoint advancing from 0 to 3 across three handled records.](images/dy-10-stream-consumer.svg)

## Worked example 5: two endpoint branches, never mixed
<!-- bite: bafaaa56-2072-4dc1-a2e8-039ba066ef10 -->

**Formula.** Configuration branches $=$ Local branch $(1)$ $+$ AWS service branch $(1)$.

**Knowns:** section 1's shape forks on one environment value: Local selects endpoint `http://localhost:8000` with dummy credentials; the other branch selects SDK-default service addressing with real account credentials from the environment. The subject's lessons run only the Local branch, modelled.

**Want:** branch count, and the value that must never cross branches $= ?$

## Worked example 5 continued: two endpoint branches, never mixed
<!-- bite: fb094cab-2e18-45d0-9ff5-bfc0214252b2 -->

**Put in the values:**

$$\begin{aligned}
\text{branches} &= 1 + 1 &&\text{add the two configurations} \\
&= 2 &&\text{result}
\end{aligned}$$

There are $\mathbf{2}$ branches, and real credentials must never cross into the Local branch's code path nor dummy values into the service branch's. The fork is deliberately boring: one environment switch, dummy hard-coded only inside the Local side where a reviewer sees it, `undefined` addressing on the service side so the SDK's own chain supplies real credentials. Lesson 01's terminal trap and this code branch are the same accident wearing two coats, and both are prevented the same way, by making the safe branch the only easy one.

![Endpoint configuration table separating Local dummy branch from AWS service branch.](images/dy-10-endpoint-config.svg)

## Common pitfalls
<!-- bite: 59d15047-e009-4c0c-a449-ffac0dd514f7 -->

1. **Reading SDK confidence as service promises.** Marshalling and method names change spellings, never contracts. A `QueryCommand` on a GSI is still eventually consistent; a document client still cannot invent an index path.
2. **Retrying business refusals as transport failures.** Cancellation reasons and condition refusals are decisions to re-read and re-decide. Blind SDK-level retry of a cancelled clip loops against the same empty dish.
3. **Omitting the index attributes in backend puts.** Lesson 04's sparsity cuts both ways: an order put without `GSI1PK` is invisible to the board by construction. Stamp index keys in the item builder, testably.
4. **Checkpointing before handling.** The stream worker advances only after effects land. Checkpoint-first turns a crash into silent loss, the exact failure replay-after-crash exists to prevent.
5. **Mixing endpoint branches through shared env.** Dummy credentials beside a service endpoint fail noisily; real credentials beside a forgotten local endpoint succeed expensively. Keep the fork as in section 1 and review it like a credential.
6. **Claiming the snippets ran.** They did not. No SDK line was executed for this subject, and every spelling awaits the first live run's confirmation, listed without exception below.

## Limits: where this backend story bends
<!-- bite: 6ea75694-4a04-4851-8585-ad53ec68cd34 -->

- **Written-not-run, completely.** @aws-sdk/client-dynamodb and @aws-sdk/lib-dynamodb command spellings, document-client marshalling of numbers such as $1500$, cancellation reason shapes, stream operation spellings and Local's acceptance of transactional requests are all queued for the first live run. No version number is claimed for the SDK line, because none was installed.
- **Local fidelity is the open question.** Transactional writes, GSI consistency and streams in DynamoDB Local are flagged verify-on-first-live-run wherever this subject claims them. The service shapes taught are the production target regardless of Local's answers.
- **No connection pool to budget.** HTTPS request management is the SDK's; the relational pool arithmetic of other subjects does not transfer. copies times outstanding requests is a load question for lesson 09's panel, not a socket ceiling.
- **Migrations remain application work.** Changing key shapes means new items, dual reads or a new table with a counted backfill, lesson 08's restore discipline's neighbour. The SDK offers no schema migration verb, because there is no schema to migrate.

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

   Spelling only, section 1. Marshalling cannot move consistency or invent paths; lesson 04's GSI rules ride through every client unchanged.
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

   Re-read and re-decide, section 3. The cancellation reason is a business answer naming the failed guard, lesson 05, and blind resend either fails identically or oversells stale state.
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

## Check your understanding: worked problems
<!-- bite: 820652a8-d0a7-41fa-bc8e-400688519247 -->

Fresh keys, same backend arithmetic. All modelled; no SDK line was run.

1. <!-- q: exact id="4f1b20ea" answer="1" -->
   A modelled create-only put for order $9$ lands once, then the identical put replays after a timeout. How many times does it land in total?

   <details><summary>Answer</summary>

   1: first landing $1$, replay landing $0$, total $\mathbf{1}$, stored items $1$, worked example 2.
   </details>

2. <!-- q: exact id="761e6d60" answer="3" -->
   A stream consumer starts at checkpoint $0$, handles $3$ modelled records, checkpointing after each. Where does it end?

   <details><summary>Answer</summary>

   3: $0 \to 1 \to 2 \to \mathbf{3}$, worked example 4. A crash before a checkpoint replays that record into an idempotent handler.
   </details>

3. <!-- q: open id="3c6bcad8" -->
   Write, in words, the `QueryCommand` shape for Ada's ready orders through the local index, naming the index and the slice, and its consistency option.

   <details><summary>Answer</summary>

   Model answer: a `QueryCommand` on table `mama-put` with `IndexName` naming `ByCustomerStatus`, key condition partition `CUSTOMER#1` with the alternate sort key beginning at the ready prefix, lesson 04 worked example 4; strongly consistent reads are available on this local path, unlike the GSIs. Spelling written-not-run, section 1.
   </details>

4. <!-- q: open id="a7f8c4e5" -->
   A checkout clip is cancelled on the payment put's create-only condition, portions fine. State what landed, what the backend answers, and why no portions compensation is owed.

   <details><summary>Answer</summary>

   Model answer: nothing landed ($\mathbf{0}$ of $3$, all-or-none), the backend fetches the existing payment and order by key and answers the customer from that record, worked examples 2 and 3 combined. No compensation is owed because the dish update never landed either, the clip's atomicity protecting portions by refusing to move them.
   </details>

## Practice: shape the backend on paper
<!-- bite: 5c87e523-fc90-47e1-9217-fef25282504b -->

1. Write the four standing command shapes for this subject: one dish get, Ada's orders query, the board's pending query on `ByStatus`, and the three-write checkout clip. Mark every spelling written-not-run.
2. Trace an idempotent checkout through a modelled timeout: first landing, replay refusal, customer answer source.
3. Trace a stream batch of $3$ with a crash after the second handling: state replay position and handler property.
4. Audit your endpoint fork: name the switch, the Local values, the service values, and the one pair that must never cross.

**Done when** each command names its lesson-02-to-05 contract unchanged, the idempotent trace ends with answers-from-the-record, the stream trace replays without double-applying in the model, and your fork audit contains no shared credential values across branches.

## Before moving on
<!-- bite: 325b4a76-07ab-443e-96de-a1330cbd2ada -->

You are ready for the next note when you can, without looking:

- write the four command shapes with their contracts intact;
- explain a refused replay as a receipt, and a cancellation as a re-decision;
- recite the endpoint fork and what must never cross it.

**Recap:** the SDK marshals and sends; the service promises or refuses exactly as lessons 02 to 09 taught. Conditions make writes idempotent, clips make checkouts atomic, checkpoints make stream work replayable, and the Local branch stays dummy and localhost. Everything here is written-not-run and queued for the first live run on your installed SDK line.

**Previous:** [[databases/engines/dynamodb/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the DynamoDB subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the same Mama Put data layer in other engines, compare [[databases/engines/postgresql/index|PostgreSQL]] and [[databases/engines/redis/index|Redis]].

## Related
<!-- bite: 705b472a-c41e-4dcc-b013-7ea9d0d62160 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Transaction and condition contracts: [[databases/engines/dynamodb/05-transactions-and-concurrency|05 — Transactions and Concurrency]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: ca959663-c7aa-4be8-bb40-64e1a0b48f85 -->

**Level:** Intermediate. Lesson 10 of the DynamoDB subject, closing it. Covers AWS SDK for JavaScript v3 shapes in the vault's JavaScript idiom, DynamoDBDocumentClient spelling for `GetCommand`, `PutCommand`, `QueryCommand` and `TransactWriteCommand`, idempotent writes through create-only conditions, the three-write checkout clip from code, a stream consumer checkpointing after handling, and Local-against-service endpoint configuration. The key-lookup framing folded from the former NoSQL reference §2.2 and the eventual-is-fine slice of §8.4 are credited in plain text rather than linked because that file is deleted at merge; both are corrected in-lesson where they age, since document-client objects and transactional writes are not a giant hash map's get-set, and eventual reads are choices and index limits, never the backend's fate. Written-not-run throughout, without exception: no SDK package was installed, no `amazon/dynamodb-local` image was present locally, nothing was pulled, no AWS endpoint was called, SDK v3 spellings, marshalling, cancellation shapes, stream operations and Local's transactional and GSI behaviour are all queued for the first live run, and every count is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
