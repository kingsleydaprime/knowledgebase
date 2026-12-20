---
id: ed84c30e-a7fe-4523-9367-359b8ac794d4
---

# Transactions and Concurrency 1: Refresh, Versions and Bulk

**Elasticsearch concurrency is per-document and optimistic: each document carries a sequence number (`seq_no`) and a primary term that advance on every landed write to it, and a writer may condition its write on the values it read, receiving a version conflict instead of silently overwriting a rival.**

## Before you start
<!-- bite: cb4f5331-252d-47b9-9b1e-dd804614c748 -->

You need:

- the indexed dishes and query shapes of lessons 02 to 07;
- the theory counterparts first: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] owns atomicity as an idea, and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] owns versioned reads under concurrent writers. This lesson teaches Elasticsearch's own answers — near-real-time visibility, per-document optimistic concurrency, bulk shape — and states the missing multi-document transaction plainly, with application-level guards priced instead of implied promises.

**After this lesson you will be able to:**

1. demonstrate refresh visibility: indexed-but-unrefreshed documents missing from search, then appearing after refresh;
2. run an optimistic price update guarded by `if_seq_no` and `if_primary_term`, and read a version conflict correctly;
3. send bulk actions and read per-item results without expecting all-or-nothing behaviour;
4. name the application guards (idempotent retry, conditional writes, reconciliation rebuild) that replace multi-document transactions.

**How to study it:** every trace below is a Python model asserted in `scripts/diagrams/db_engines_elasticsearch.py` — the refresh sequence, the seq_no race, the bulk items — because no server was run for this subject. Shapes are WRITTEN-NOT-RUN; the state transitions are the lesson.

## What concurrency in Elasticsearch is
<!-- bite: 50ea2307-9870-4452-bcd2-588e8204a043 -->

A dish is indexed and instantly searched for, two tills update one price, and a crash lands between two writes, so what does Elasticsearch actually promise here — and what does it plainly not offer? Visibility is near-real-time on top of that: writes land in the transaction log at once (lesson 10), but search sees them only when a refresh cuts a new searchable segment, by default every $1$ second; reads by document id are real-time and see landed writes immediately. There is no multi-document transaction: a bulk request is many independent single-document operations in one trip, each answering its own per-item result.

That is the honest contract. This lesson makes each clause visible with numbers, then prices the guards applications run in the space where a relational transaction would have stood.

## Think of it like this
<!-- bite: 702ff62d-9d61-48d0-b865-066498189881 -->

Think of each dish card in the shop's recipe box with a stamp number printed on it. Indexing a new card puts it in the clerk's in-tray: visible to anyone holding the card by its number, invisible to the catalogue search until the clerk files the tray at the next refresh, one second later. Two tills editing one card both read the stamp first; the first editor's new stamp invalidates the second editor's copy, whose write is refused with the stamp mismatch showing, to be retried against the fresh card.

**Where the picture stops working.** Paper stamps never race a filing clerk mid-refresh, and no real clerk files one card while refusing another editor's whole stack of card edits at once. The bulk and crash examples below are where the picture ends: each item lands or conflicts on its own, and a crash between two cards leaves exactly one edited, with no undo stack anywhere in the shop.

## Where we stopped
<!-- bite: 203183f7-11d9-4f12-b779-1df25bb66817 -->

Lesson 06 ended with posting lists and pagination priced over a settled six-dish index. Nothing in that index has raced, conflicted or half-landed yet. This lesson writes to it under contention, visibility delay and failure.

## Terms used in this lesson
<!-- bite: 8d1449d3-4862-45d3-91ac-c8a50395c743 -->

1. **Refresh**: This is the operation that cuts buffered writes into a new searchable segment. Default interval $1$ second per index; an explicit refresh request forces one. Refresh is visibility, not durability (lesson 10).
2. **Near-real-time (NRT)**: This is the search visibility promise: landed writes become searchable at the next refresh, while get-by-id reads see them at once.
3. **seq_no**: This is the per-shard sequence number stamped on each operation, and the per-document value advances with every landed write to that document. Conditional writes carry it back as `if_seq_no`.
4. **Primary term**: This is the shard's leadership generation number, paired with `seq_no` as `if_primary_term` so a stale conditional write cannot land across a failover that renumbered operations.
5. **Version conflict**: This is the refusal reply (HTTP $409$ in the written shape) when a conditional write's `if_seq_no`/`if_primary_term` no longer match: somebody else wrote first, and the document keeps their value.
6. **Bulk API**: This is the NDJSON (newline-delimited JSON) batch endpoint carrying many index, update and delete actions in one HTTP request, one result per action, no all-or-nothing promise.

## 1. Refresh: indexed is not yet searchable
<!-- bite: 95791827-194c-4425-aea6-c74ff5a75dde -->

Index dish $1$ and immediately search `name` for rice: the modelled search names $0$ dishes, because the write sits buffered ahead of the next segment cut. Issue a refresh (or wait out the $1$-second default interval) and the same search names $\mathbf{1}$: Jollof rice's segment is searchable now. A `GET /dishes/_doc/1` in between answers immediately in both states, because document reads are real-time against landed writes; only search waits for segments. Refresh frequency is therefore a visibility-versus-segment-churn dial (lesson 10 prices the segments): refresh-on-every-write makes a teaching lab predictable and a busy index churny, and explicit refreshes in tests are the honest way to make modelled traces above reproducible on a live node.

```sh
POST /dishes/_refresh
GET /dishes/_doc/1
```

## 2. Optimistic concurrency: seq_no and primary_term
<!-- bite: 627a2df7-2bed-4398-a25e-cdf32f2f6658 -->

Every landed write to a document advances its `seq_no`; the shard's `primary_term` changes when primary leadership changes, so the pair (`if_seq_no`, `if_primary_term`) identifies the exact read state a writer based its decision on. A price update carries the pair it read as query parameters on the update request:

```sh
POST /dishes/_update/1?if_seq_no=12&if_primary_term=1
{ "doc": { "price": 1700 } }
```

If a rival landed first, the stored pair has moved and the request answers version conflict without touching the document — the modelled trace in worked example 2 is the whole mechanism, including the retry against the fresh pair. Without the condition, the same update would silently overwrite the rival's price: optimistic concurrency is opt-in per write, exactly like a watched key in other engine subjects, and exactly as easy to forget.

## 3. Partial updates and whole-document writes
<!-- bite: d7d46b43-fae4-4f82-ba82-3752e8cac3d2 -->

`POST /dishes/_update/1` with `{"doc": {...}}` merges the named fields into the stored document: price moves, every unnamed field keeps its value, and `seq_no` advances by one per landed write. A full `PUT /dishes/_doc/1` replaces the whole document, so omitted fields vanish — the replacement shape is correct for sync jobs writing complete copies from PostgreSQL (lesson 15) and dangerous for hand edits, because forgetting `tags` deletes them. Scripted updates exist beyond this lesson's entry path; the doc-merge form above is the partial-update shape every worked example here uses.

## 4. Bulk: many operations, one trip, per-item honesty
<!-- bite: a307ed4e-2c16-4340-91f5-cada3c83d44c -->

The bulk endpoint accepts NDJSON lines in one request to the index: action lines naming index, update or delete with document ids, each followed by its document or partial-update body where the action needs one, every line newline-terminated including the last. The reply carries one item result per action, in order, with a per-item outcome, where a conflicted item reports its $409$ while its neighbours report success, and the request as a whole does not roll back. Bulk is a trip-saving and throughput shape — lesson 15 prices six single PUTs against one bulk request — never a transaction boundary.

```ndjson
POST /dishes/_bulk
{ "index": { "_id": "6" } }
{ "name": "Moi moi", "price": 900 }
{ "update": { "_id": "1" } }
{ "doc": { "price": 1600 } }
```

## 5. The missing transaction, stated plainly
<!-- bite: e7af06da-4fc1-49cd-bab7-8b2a29fbb958 -->

Elasticsearch offers no multi-document transaction: no atomic commit spanning a dish document and a customer document, no rollback of a bulk request that half-lands, no isolation level to dial. A crash between the price copy write and the availability copy write leaves exactly one of the two stale, permanently, until something repairs it. The application-level guards are therefore part of the contract, not optional hygiene: retry idempotently under the same document ids (a replayed upsert converges to the same copy), condition each write on its `seq_no` pair so stale writers lose loudly, and run a reconciliation rebuild from PostgreSQL (lessons 12 and 15) that recounts and repairs drift on a schedule. Systems needing atomic money movement keep those facts in PostgreSQL, whose transactions lesson 12 of the core subject owns; Elasticsearch here guards search copies, and only ever search copies.

## Check your understanding
<!-- bite: ed30b5ee-5fed-43a6-9eb8-a91b584d9a75 -->

Try each one before you open the answer.

1. <!-- q: mcq id="acbf9944" -->
   You index dish $1$, immediately search for rice, and miss. The next second the same search hits. What happened?

   - [ ] The first search was malformed
   - [x] Near-real-time visibility: the write became searchable at the refresh that cut its segment
   - [ ] Search indexes documents only once a day
   - [ ] The mapping was created late

   <details><summary>Answer</summary>

   Buffered writes wait for the refresh boundary (default $1$ second) while get-by-id reads see them at once — worked example 1's modelled $0 \rightarrow 1$.
   </details>

2. <!-- q: mcq id="30022085" -->
   Your conditional update answers version conflict. What is the correct next move?

   - [ ] Resend the identical request until it lands
   - [x] Re-read the document's fresh seq_no pair, re-decide against the new state, then retry conditionally
   - [ ] Delete the document and recreate it empty
   - [ ] Disable optimistic concurrency cluster-wide

   <details><summary>Answer</summary>

   A rival landed first (worked example 2); the decision behind your write used stale state. Re-read and re-decide — blind resends recreate the silent overwrite the conflict prevented.
   </details>

3. <!-- q: mcq id="33a85028" -->
   Which read sees a just-landed write before any refresh?

   - [ ] Search over `name`
   - [x] Get-by-id (`GET /dishes/_doc/1`)
   - [ ] A terms aggregation over tags
   - [ ] None; all reads wait for refresh

   <details><summary>Answer</summary>

   Document reads are real-time against landed writes; search and aggregations read segments and wait for refresh. Worked example 1 separates the two reads explicitly.
   </details>

4. <!-- q: mcq id="a8da0444" -->
   A bulk request of $5$ actions returns one item with a version conflict. What happened to the other $4$?

   - [ ] All rolled back with it
   - [ ] The whole request failed and nothing landed
   - [x] They landed; bulk answers per item with no rollback across items
   - [ ] They were queued for the next refresh only

   <details><summary>Answer</summary>

   Each item lands or conflicts on its own and the reply reports item by item — worked example 4's $2$ of $3$ at the quiz's sizes. Bulk is one trip, not one transaction.
   </details>

5. <!-- q: mcq id="e2d32a28" -->
   A workflow must update a dish copy and a customer copy atomically or not at all. Where does that guarantee live in this subject's design?

   - [ ] In a bulk request to the dishes index
   - [x] Not in Elasticsearch at all: atomic facts stay in PostgreSQL, and search copies converge by idempotent retry plus reconciliation rebuild
   - [ ] In the refresh interval setting
   - [ ] In `if_primary_term` alone

   <details><summary>Answer</summary>

   The engine offers no multi-document transaction (section 5, worked example 5). Atomic pairs belong to PostgreSQL's transactions; search copies are repaired by the named guards.
   </details>

## Before moving on
<!-- bite: 4e26dd20-3ba1-4000-a70b-04ade12a071c -->

You can explain refresh, guard a write with `seq_no`, use bulk and say what is missing without transactions. **Next:** [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Refresh, Versions and Bulk, Worked]], which runs a refresh, a losing write, a partial update, a bulk conflict and a crash between two writes.

## Related
<!-- bite: ffc9dd24-ce1a-485c-8108-d9b87570dcc9 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] — atomicity and versioned reads as ideas, per-document optimism as this engine's answer.
- The segment machinery under refresh: [[databases/engines/elasticsearch/10-how-it-stores-data|10 — How It Stores Data]], next.
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 85697750-8f90-46f0-a505-8c93f56892b4 -->

**Level:** Intermediate. Lesson 08 of the Elasticsearch subject, part 1 of 2 on transactions and concurrency. Covers near-real-time refresh visibility against real-time get-by-id, optimistic concurrency by `seq_no` with `primary_term` (the `if_seq_no`/`if_primary_term` request spellings and version-conflict refusal), partial doc-merge updates against whole-document replacement, the bulk API's per-item results, and the plain statement that no multi-document transaction exists — with idempotent retry, conditional writes and reconciliation rebuild as the priced application guards. Folded from the former NoSQL reference §7 query shapes and §9.3 sync honesty adapted to Mama Put dish copies, and credited here rather than copied; no transaction is implied anywhere the reference's dual-write sketch might suggest one. **WRITTEN-NOT-RUN throughout:** the refresh sequence, conflict race, bulk items and crash-stale counts are modelled state transitions in `scripts/diagrams/db_engines_elasticsearch.py`, asserted there; HTTP $409$ and reply-field spellings are written shapes queued for a live run.
