---
id: e4feafe0-14f1-4a91-8c50-87baa5bc1abe
---

# From a Backend 2: The Client, Idempotency and Streams, Worked

**The client, idempotent writes and the stream consumer are the three pieces that connect a Node.js backend to DynamoDB.**

## Before you start
<!-- bite: fdf5b262-ffa0-4e0b-a9f4-d06e1334445a -->

You should have read [[databases/engines/dynamodb/16-from-a-backend-1|16 — From a Backend 1: The Client, Idempotency and Streams]], which covered the client, idempotent writes, the transactional checkout from code, and the stream consumer. This lesson carries straight on from it.

## What the backend pieces do
<!-- bite: c6a5ad48-09de-4f8b-9a48-06add16b4d45 -->

From a Backend 1 gave you the client, idempotent writes and the stream consumer. What does each one do when it runs?

## Worked example 1: one dish through GetCommand
<!-- bite: c1796bec-f638-4d2a-914e-27b55ca8172c -->

**Formula.** Items returned by the modelled command $=$ items stored under the exact key `DISH#1` and `DISH#1`.

**Knowns:** [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]]'s model stores one Jollof rice item, price $1500$, under that pair. The SDK shape sends the same pair as a plain object key.

**Want:** items returned $= ?$

## Worked example 1 continued: one dish through GetCommand
<!-- bite: dffb8342-3256-4553-aff9-517a387f9339 -->

**Put in the values:**

$$\begin{aligned}
\text{stored under key} &= 1 &&\text{one modelled dish item} \\
\text{returned} &= 1 &&\text{Jollof rice at 1500}
\end{aligned}$$

The modelled answer is $\mathbf{1}$ item. The document client changed the spelling from typed attributes to a plain object and changed nothing else: same exact key, same one item, same missing-key $0$ branch [[databases/engines/dynamodb/04-querying-1|lesson 04]] taught. No SDK call was executed for this subject; the shape is written-not-run and queued live below.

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

**Knowns:** [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]'s clip, rebuilt as the SDK's transactional command shape. Portions modelled at $12$, take $2$, guard passes in this trace.

**Want:** writes in the clip, and the backend's success answer source $= ?$

## Worked example 3 continued: checkout as one TransactWriteCommand
<!-- bite: 95b15422-f114-42d7-a562-27a58caf5144 -->

**Put in the values:**

$$\begin{aligned}
\text{clip writes} &= 1 + 1 + 1 &&\text{add the three entries} \\
&= 3 &&\text{result}
\end{aligned}$$

The modelled clip carries $\mathbf{3}$ writes, landing together in the service shape with portions $12 - 2 = \mathbf{10}$, and the backend answers success from the clip it built because together-or-not-at-all is the request's own promise, [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]. On cancellation the same code path re-reads the named item instead, section 3. Written-not-run: the SDK spelling, the cancellation reason shapes and Local's transactional fidelity are all first-live-run confirmations listed below.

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

There are $\mathbf{2}$ branches, and real credentials must never cross into the Local branch's code path nor dummy values into the service branch's. The fork is deliberately boring: one environment switch, dummy hard-coded only inside the Local side where a reviewer sees it, `undefined` addressing on the service side so the SDK's own chain supplies real credentials. [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|Lesson 01]]'s terminal trap and this code branch are the same accident wearing two coats, and both are prevented the same way, by making the safe branch the only easy one.

![Endpoint configuration table separating Local dummy branch from AWS service branch.](images/dy-10-endpoint-config.svg)

## Common pitfalls
<!-- bite: 59d15047-e009-4c0c-a449-ffac0dd514f7 -->

1. **Reading SDK confidence as service promises.** Marshalling and method names change spellings, never contracts. A `QueryCommand` on a GSI is still eventually consistent; a document client still cannot invent an index path.
2. **Retrying business refusals as transport failures.** Cancellation reasons and condition refusals are decisions to re-read and re-decide. Blind SDK-level retry of a cancelled clip loops against the same empty dish.
3. **Omitting the index attributes in backend puts.** [[databases/engines/dynamodb/06-indexes-1|Lesson 06]]'s sparsity cuts both ways: an order put without `GSI1PK` is invisible to the board by construction. Stamp index keys in the item builder, testably.
4. **Checkpointing before handling.** The stream worker advances only after effects land. Checkpoint-first turns a crash into silent loss, the exact failure replay-after-crash exists to prevent.
5. **Mixing endpoint branches through shared env.** Dummy credentials beside a service endpoint fail noisily; real credentials beside a forgotten local endpoint succeed expensively. Keep the fork as in section 1 and review it like a credential.
6. **Claiming the snippets ran.** They did not. No SDK line was executed for this subject, and every spelling awaits the first live run's confirmation, listed without exception below.

## Limits: where this backend story bends
<!-- bite: 6ea75694-4a04-4851-8585-ad53ec68cd34 -->

- **Written-not-run, completely.** @aws-sdk/client-dynamodb and @aws-sdk/lib-dynamodb command spellings, document-client marshalling of numbers such as $1500$, cancellation reason shapes, stream operation spellings and Local's acceptance of transactional requests are all queued for the first live run. No version number is claimed for the SDK line, because none was installed.
- **Local fidelity is the open question.** Transactional writes, GSI consistency and streams in DynamoDB Local are flagged verify-on-first-live-run wherever this subject claims them. The service shapes taught are the production target regardless of Local's answers.
- **No connection pool to budget.** HTTPS request management is the SDK's; the relational pool arithmetic of other subjects does not transfer. copies times outstanding requests is a load question for [[databases/engines/dynamodb/14-operating-it-1|lesson 14]]'s panel, not a socket ceiling.
- **Migrations remain application work.** Changing key shapes means new items, dual reads or a new table with a counted backfill, [[databases/engines/dynamodb/13-backups-and-recovery|lesson 13]]'s restore discipline's neighbour. The SDK offers no schema migration verb, because there is no schema to migrate.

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

   Model answer: a `QueryCommand` on table `mama-put` with `IndexName` naming `ByCustomerStatus`, key condition partition `CUSTOMER#1` with the alternate sort key beginning at the ready prefix, [[databases/engines/dynamodb/06-indexes-1|lesson 06]] worked example 4; strongly consistent reads are available on this local path, unlike the GSIs. Spelling written-not-run, section 1.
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

**Recap:** the SDK marshals and sends; the service promises or refuses exactly as [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] to [[databases/engines/dynamodb/15-operating-it-2|lesson 15]] taught. Conditions make writes idempotent, clips make checkouts atomic, checkpoints make stream work replayable, and the Local branch stays dummy and localhost. Everything here is written-not-run and queued for the first live run on your installed SDK line.

**Previous:** [[databases/engines/dynamodb/16-from-a-backend-1|16 — From a Backend 1: The Client, Idempotency and Streams]].

**Next:** none in this subject; the DynamoDB subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the same Mama Put data layer in other engines, compare [[databases/engines/postgresql/index|PostgreSQL]] and [[databases/engines/redis/index|Redis]].

## Related
<!-- bite: 705b472a-c41e-4dcc-b013-7ea9d0d62160 -->
- Previous: [[databases/engines/dynamodb/16-from-a-backend-1|16 — From a Backend 1: The Client, Idempotency and Streams]] — the client, idempotent writes, the transactional checkout from code, and the stream consumer.

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Transaction and condition contracts: [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: ca959663-c7aa-4be8-bb40-64e1a0b48f85 -->

**Level:** Intermediate. Part of the DynamoDB subject, part 2 of 2 on using it from a backend, closing it. Covers AWS SDK for JavaScript v3 shapes in the vault's JavaScript idiom, DynamoDBDocumentClient spelling for `GetCommand`, `PutCommand`, `QueryCommand` and `TransactWriteCommand`, idempotent writes through create-only conditions, the three-write checkout clip from code, a stream consumer checkpointing after handling, and Local-against-service endpoint configuration. The key-lookup framing folded from the former NoSQL reference §2.2 and the eventual-is-fine slice of §8.4 are credited in plain text rather than linked because that file is deleted at merge; both are corrected in-lesson where they age, since document-client objects and transactional writes are not a giant hash map's get-set, and eventual reads are choices and index limits, never the backend's fate. Written-not-run throughout, without exception: no SDK package was installed, no `amazon/dynamodb-local` image was present locally, nothing was pulled, no AWS endpoint was called, SDK v3 spellings, marshalling, cancellation shapes, stream operations and Local's transactional and GSI behaviour are all queued for the first live run, and every count is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
