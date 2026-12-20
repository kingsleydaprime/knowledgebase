---
id: a6981fa6-a141-46b1-b6d0-ca7a32b024cb
---

# Transactions and Concurrency

**Elasticsearch concurrency is per-document and optimistic: each document carries a sequence number (`seq_no`) and a primary term that advance on every landed write to it, and a writer may condition its write on the values it read, receiving a version conflict instead of silently overwriting a rival.**

## Before you start
<!-- bite: f62228c3-964b-41bd-846c-a0955c13ca38 -->

You need:

- the indexed dishes and query shapes of lessons 02 to 04;
- the theory counterparts first: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] owns atomicity as an idea, and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] owns versioned reads under concurrent writers. This lesson teaches Elasticsearch's own answers — near-real-time visibility, per-document optimistic concurrency, bulk shape — and states the missing multi-document transaction plainly, with application-level guards priced instead of implied promises.

**After this lesson you will be able to:**

1. demonstrate refresh visibility: indexed-but-unrefreshed documents missing from search, then appearing after refresh;
2. run an optimistic price update guarded by `if_seq_no` and `if_primary_term`, and read a version conflict correctly;
3. send bulk actions and read per-item results without expecting all-or-nothing behaviour;
4. name the application guards (idempotent retry, conditional writes, reconciliation rebuild) that replace multi-document transactions.

**How to study it:** every trace below is a Python model asserted in `scripts/diagrams/db_engines_elasticsearch.py` — the refresh sequence, the seq_no race, the bulk items — because no server was run for this subject. Shapes are WRITTEN-NOT-RUN; the state transitions are the lesson.

## What concurrency in Elasticsearch is
<!-- bite: 50ea2307-9870-4452-bcd2-588e8204a043 -->

A dish is indexed and instantly searched for, two tills update one price, and a crash lands between two writes, so what does Elasticsearch actually promise here — and what does it plainly not offer? Visibility is near-real-time on top of that: writes land in the transaction log at once (lesson 06), but search sees them only when a refresh cuts a new searchable segment, by default every $1$ second; reads by document id are real-time and see landed writes immediately. There is no multi-document transaction: a bulk request is many independent single-document operations in one trip, each answering its own per-item result.

That is the honest contract. This lesson makes each clause visible with numbers, then prices the guards applications run in the space where a relational transaction would have stood.

## Think of it like this
<!-- bite: 702ff62d-9d61-48d0-b865-066498189881 -->

Think of each dish card in the shop's recipe box with a stamp number printed on it. Indexing a new card puts it in the clerk's in-tray: visible to anyone holding the card by its number, invisible to the catalogue search until the clerk files the tray at the next refresh, one second later. Two tills editing one card both read the stamp first; the first editor's new stamp invalidates the second editor's copy, whose write is refused with the stamp mismatch showing, to be retried against the fresh card.

**Where the picture stops working.** Paper stamps never race a filing clerk mid-refresh, and no real clerk files one card while refusing another editor's whole stack of card edits at once. The bulk and crash examples below are where the picture ends: each item lands or conflicts on its own, and a crash between two cards leaves exactly one edited, with no undo stack anywhere in the shop.

## Where we stopped
<!-- bite: 203183f7-11d9-4f12-b779-1df25bb66817 -->

Lesson 04 ended with posting lists and pagination priced over a settled six-dish index. Nothing in that index has raced, conflicted or half-landed yet. This lesson writes to it under contention, visibility delay and failure.

## Terms used in this lesson
<!-- bite: 8d1449d3-4862-45d3-91ac-c8a50395c743 -->

1. **Refresh**: This is the operation that cuts buffered writes into a new searchable segment. Default interval $1$ second per index; an explicit refresh request forces one. Refresh is visibility, not durability (lesson 06).
2. **Near-real-time (NRT)**: This is the search visibility promise: landed writes become searchable at the next refresh, while get-by-id reads see them at once.
3. **seq_no**: This is the per-shard sequence number stamped on each operation, and the per-document value advances with every landed write to that document. Conditional writes carry it back as `if_seq_no`.
4. **Primary term**: This is the shard's leadership generation number, paired with `seq_no` as `if_primary_term` so a stale conditional write cannot land across a failover that renumbered operations.
5. **Version conflict**: This is the refusal reply (HTTP $409$ in the written shape) when a conditional write's `if_seq_no`/`if_primary_term` no longer match: somebody else wrote first, and the document keeps their value.
6. **Bulk API**: This is the NDJSON (newline-delimited JSON) batch endpoint carrying many index, update and delete actions in one HTTP request, one result per action, no all-or-nothing promise.

## 1. Refresh: indexed is not yet searchable
<!-- bite: 95791827-194c-4425-aea6-c74ff5a75dde -->

Index dish $1$ and immediately search `name` for rice: the modelled search names $0$ dishes, because the write sits buffered ahead of the next segment cut. Issue a refresh (or wait out the $1$-second default interval) and the same search names $\mathbf{1}$: Jollof rice's segment is searchable now. A `GET /dishes/_doc/1` in between answers immediately in both states, because document reads are real-time against landed writes; only search waits for segments. Refresh frequency is therefore a visibility-versus-segment-churn dial (lesson 06 prices the segments): refresh-on-every-write makes a teaching lab predictable and a busy index churny, and explicit refreshes in tests are the honest way to make modelled traces above reproducible on a live node.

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

`POST /dishes/_update/1` with `{"doc": {...}}` merges the named fields into the stored document: price moves, every unnamed field keeps its value, and `seq_no` advances by one per landed write. A full `PUT /dishes/_doc/1` replaces the whole document, so omitted fields vanish — the replacement shape is correct for sync jobs writing complete copies from PostgreSQL (lesson 10) and dangerous for hand edits, because forgetting `tags` deletes them. Scripted updates exist beyond this lesson's entry path; the doc-merge form above is the partial-update shape every worked example here uses.

## 4. Bulk: many operations, one trip, per-item honesty
<!-- bite: a307ed4e-2c16-4340-91f5-cada3c83d44c -->

The bulk endpoint accepts NDJSON lines in one request to the index: action lines naming index, update or delete with document ids, each followed by its document or partial-update body where the action needs one, every line newline-terminated including the last. The reply carries one item result per action, in order, with a per-item outcome, where a conflicted item reports its $409$ while its neighbours report success, and the request as a whole does not roll back. Bulk is a trip-saving and throughput shape — lesson 10 prices six single PUTs against one bulk request — never a transaction boundary.

```ndjson
POST /dishes/_bulk
{ "index": { "_id": "6" } }
{ "name": "Moi moi", "price": 900 }
{ "update": { "_id": "1" } }
{ "doc": { "price": 1600 } }
```

## 5. The missing transaction, stated plainly
<!-- bite: e7af06da-4fc1-49cd-bab7-8b2a29fbb958 -->

Elasticsearch offers no multi-document transaction: no atomic commit spanning a dish document and a customer document, no rollback of a bulk request that half-lands, no isolation level to dial. A crash between the price copy write and the availability copy write leaves exactly one of the two stale, permanently, until something repairs it. The application-level guards are therefore part of the contract, not optional hygiene: retry idempotently under the same document ids (a replayed upsert converges to the same copy), condition each write on its `seq_no` pair so stale writers lose loudly, and run a reconciliation rebuild from PostgreSQL (lessons 08 and 10) that recounts and repairs drift on a schedule. Systems needing atomic money movement keep those facts in PostgreSQL, whose transactions lesson 08 of the core subject owns; Elasticsearch here guards search copies, and only ever search copies.

## Worked example 1: indexed, invisible, then searchable
<!-- bite: 4dc98829-1f25-47b1-8a6b-10686e70df82 -->

**Formula.** Search hits before refresh $= 0$ for a buffered write; after refresh $=$ documents in the cut segment. Get-by-id hits $= 1$ in both states (real-time read).

**Knowns:** one dish document indexed into the model; a rice search over name and description; get-by-id alongside.

**Want:** search hits before refresh, after refresh, and get-by-id in between $= ?$

## Worked example 1 continued: indexed, invisible, then searchable
<!-- bite: 86c6ad85-5cce-4cff-9122-eb20463867fd -->

**Put in the values:** search before refresh names $\mathbf{0}$ dishes; the `GET /dishes/_doc/1` in between still reads the document back, $\mathbf{1}$ hit real-time. After `POST /dishes/_refresh` the same search names $\mathbf{1}$ dish, Jollof rice, segment live. Modelled in Python (`MiniIndex` in the diagram script) and asserted there: the sequence $0 \rightarrow 1$ is the claim, and on a live node your refresh timing is the queued check.

![Index then search misses, refresh then search hits: near-real-time visibility modelled as a three-step sequence.](images/es-05-refresh.svg)

## Worked example 2: the stale seq_no loses to the rival
<!-- bite: 81d4c077-73dd-44e2-b89e-58d9f1896e16 -->

**Formula.** A conditional write lands iff its `if_seq_no` and `if_primary_term` equal the document's current pair; a landed write advances `seq_no` by $1$. Otherwise: version conflict, no change.

**Knowns:** modelled state — dish $1$ read at `seq_no` $12$, `primary_term` $1$, price $1500$. A rival updates price to $1600$ against the same pair. Then my update at the stale pair $12$ tries price $1700$.

**Want:** the rival outcome, my outcome, the standing price, and the retry outcome $= ?$

## Worked example 2 continued: the stale seq_no loses to the rival
<!-- bite: 0d49f8ba-4342-452a-bae6-4b1812692244 -->

**Put in the values:** the rival lands: price $\mathbf{1600}$, `seq_no` $\mathbf{13}$. My write, still carrying `if_seq_no` $12$, is refused as a version conflict and changes nothing — standing price stays $\mathbf{1600}$, not silently overwritten to $1700$. Retrying against the fresh pair (`if_seq_no` $13$) lands and advances to `seq_no` $\mathbf{14}$. Modelled state transitions, asserted in the diagram script's conditional-update function; the $409$ reply field names are the written shape your live run confirms.

![Two writers read seq_no 12: the rival lands at 13, the stale conditional write is refused, modelled race.](images/es-05-seq-conflict.svg)

## Worked example 3: a partial update touches one field
<!-- bite: addbae80-057a-47f8-902d-c7d51a04a5b8 -->

**Formula.** Partial update $=$ stored document with the named fields replaced; unnamed fields unchanged; `seq_no` advances by $1$ per landed write.

**Knowns:** Jollof rice at price $1500$; a doc-merge update naming only `price`, to $1600$ (the rival write of worked example 2, read here as a partial update).

**Want:** price after, fields changed, and the rename-free repair rule $= ?$

## Worked example 3 continued: a partial update touches one field
<!-- bite: 39b29324-1548-4385-9307-95f9ea79fb88 -->

**Put in the values:** price moves $1500 + 100 = \mathbf{1600}$ naira by the one named field. Name, description, tags, category and available keep their values untouched — $\mathbf{1}$ field changed of $6$. Had the same edit been sent as a full PUT replacement naming only price, the other five fields would have been deleted with the replacement, which is why sync jobs that replace whole documents must resend complete copies from PostgreSQL (lesson 10) and hand edits must use the doc-merge form.

![A partial update naming price alone: 1500 becomes 1600 and the other five fields stand unchanged, modelled.](images/es-05-partial-update.svg)

## Worked example 4: three bulk actions, two landings, one conflict
<!-- bite: 1ce37033-8cd0-4eeb-9b7e-ab061dd6d8df -->

**Formula.** Bulk items $=$ request actions; landed $=$ items answering success; neighbours of a conflicted item are unaffected. One HTTP request, per-item honesty, no rollback.

**Knowns:** modelled bulk of $3$ actions: index dish $6$, partial-update dish $1$, and a stale conditional index action against current seq state.

**Want:** item count, landed count, and the conflicted item's effect on neighbours $= ?$

## Worked example 4 continued: three bulk actions, two landings, one conflict
<!-- bite: 1168d58e-2a97-492f-9523-5cd15ef77074 -->

**Put in the values:** items answer in order, $\mathbf{3}$ results for $3$ actions in $\mathbf{1}$ request. Landed: $\mathbf{2}$ (index dish $6$ created, update dish $1$ applied). The third item returns its own version conflict and changes nothing, while its neighbours stay landed — bulk is not a transaction, and the reply says so item by item. The client reads `errors` and the item statuses, retries the conflicted action idempotently against fresh state (lesson 10), and never assumes the batch was atomic just because it travelled together.

![One bulk request answering per item: two actions land and one returns its own version conflict, modelled.](images/es-05-bulk-items.svg)

## Worked example 5: a crash between two writes leaves one stale
<!-- bite: 33a52327-4229-4068-b323-8bb699274330 -->

**Formula.** Stale documents after a mid-sequence crash $=$ writes not yet sent, with no rollback of writes already landed. Documents total $=$ landed $+$ stale.

**Knowns:** a price change must reach two search documents (the dish copy and a customer-facing copy) by two separate writes. The crash lands after the first.

**Want:** landed count, stale count, and the repair $= ?$

## Worked example 5 continued: a crash between two writes leaves one stale
<!-- bite: d22b4907-f725-495d-a0cc-a61db9c8bfc2 -->

**Put in the values:** landed $= \mathbf{1}$ of $2$ documents if the first write is the one counted, and stale $= 2 - 1 = \mathbf{1}$ document holding the old price in search, indefinitely, because no transaction will ever roll the pair back or finish it. The repair is the application guard set of section 5: replay the second write idempotently under its known id (converging the copy), or let the scheduled reconciliation rebuild from PostgreSQL recount and repair both. Either way the guard is code the application owns; the engine offers no commit to hide behind, and this lesson's plain statement is the contract the guards are written against.

![Two separate writes with a crash between them: one document lands, one stays stale, no rollback follows.](images/es-05-no-multidoc.svg)

## Common pitfalls
<!-- bite: 020b2e5a-90bd-443c-b904-d21cfbb9b62d -->

1. **Searching instantly after indexing in tests.** Buffered writes are invisible to search until refresh (worked example 1). Refresh explicitly in tests, or assert on get-by-id, and never confuse the two reads.
2. **Writing without the seq_no condition.** Unconditional updates silently overwrite rivals (worked example 2). Any read-modify-write carries its `if_seq_no` and `if_primary_term` back, or it races blind.
3. **Treating a version conflict as a catastrophe to ignore.** A conflict means a rival landed first and your decision was based on stale state. Re-read, re-decide, then retry — blindly resending the same values re-creates the overwrite the conflict prevented.
4. **Replacing whole documents with partial intentions.** A full PUT naming one field deletes the rest (worked example 3). Hand edits use doc-merge partial updates; whole replacements resend complete copies.
5. **Assuming bulk is atomic because it is one request.** Per-item results, neighbours unaffected, no rollback (worked example 4). Read the item statuses.
6. **Designing flows that need multi-document atomicity in search.** Price-plus-availability copies, dish-plus-customer pairs: the engine will not commit them together (worked example 5). Idempotent retries and reconciliation rebuilds are the design, or the fact belongs in PostgreSQL.

## Limits: where this contract bends
<!-- bite: 4f5fe1ae-e540-44fe-a89d-61ae3ce867d9 -->

- **Optimistic means contention pays in retries.** Rare conflicts are cheap; a hot document fought over by many writers retries often. There is no lock queue to wait in — the retry loop is the mechanism.
- **Refresh is a dial, not a free good.** Forcing refresh per write buys predictable visibility with segment churn (lesson 06); the $1$-second default buys calm segments with near-real-time lag. Pick per index, on purpose.
- **Per-document honesty only.** A conditional write guards one document's pair; nothing extends the guard across the documents a workflow touches together. Worked example 5 is the standing consequence.
- **All traces are modelled.** No server executed these races for this subject. The Python model asserts the state transitions (refresh $0 \rightarrow 1$, conflict at stale seq_no, $2$ of $3$ bulk items landing, $1$ of $2$ stale after a crash); the HTTP $409$ spelling and reply fields are written shapes queued for a live run.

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

## Check your understanding: worked problems
<!-- bite: 4c4ac32f-54f1-4bbc-9ec7-f3ef32d112b4 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="cc9bcb01" answer="20" -->
   A document stands at `seq_no` $20$. A conditional write arrives carrying `if_seq_no` $19$ (same primary term). What `seq_no` does the document still carry afterwards?

   <details><summary>Answer</summary>

   20. The stale pair mismatches, so the write is a version conflict and changes nothing: `seq_no` stays $\mathbf{20}$ — worked example 2's refusal at the quiz's numbers.
   </details>

2. <!-- q: exact id="7d00cb6c" answer="3" -->
   Three documents are indexed and then a refresh runs. How many does a search over their shared token now name?

   <details><summary>Answer</summary>

   3. Refresh cuts the buffered writes into a searchable segment, so the search names all $\mathbf{3}$ — worked example 1's $0 \rightarrow$ visible transition at three documents.
   </details>

3. <!-- q: open id="9bd649bc" -->
   Two tills both read portions-facing price state at seq_no $5$ and both send unconditional price updates $10$ seconds apart. What does the second writer lose, and which spelling would have saved the decision?

   <details><summary>Answer</summary>

   Model answer: the second write silently overwrites the first till's price, because nothing conditioned it on the pair either till read (worked example 2). Carrying `if_seq_no=5&if_primary_term=` its read value would have answered version conflict instead, forcing a re-read and re-decision.
   </details>

4. <!-- q: open id="1e49be06" -->
   A sync job crashes after writing the dish copy but before the customer copy of one price change. State the stale count and the two named repairs.

   <details><summary>Answer</summary>

   Model answer: $1$ of the $2$ copies is stale, with no rollback coming (worked example 5). Repairs: replay the missing write idempotently under its known document id until the copies converge, or let the reconciliation rebuild from PostgreSQL recount and repair both (lessons 08 and 10).
   </details>

## Practice: race it yourself
<!-- bite: bd58f835-4e20-41cc-984b-ecad4f9db83c -->

1. Index a fresh dish id into a throwaway index, search it immediately (predict $0$), refresh, and search again (predict the hit). Confirm get-by-id answered throughout.
2. Read dish $1$'s current pair, update it from a second terminal, then send your conditional update at the stale pair and copy the conflict reply into your notes.
3. Partial-update one field with the doc-merge form; confirm five fields stand. Then, on the throwaway index only, full-PUT one field and watch the rest vanish.
4. Send a $3$-action bulk with one deliberately stale conditional item; read the per-item results and retry that item against fresh state.

**Done when** the refresh trace reads miss-then-hit, the stale conditional answers conflict with the rival value standing, the partial update changes $1$ of $6$ fields, and the bulk lands $2$ of $3$ with the conflicted item named.

## Before moving on
<!-- bite: bd719cfc-da09-4340-a175-041438339334 -->

You are ready for the next note when you can, without looking:

- trace refresh visibility and the real-time get-by-id split;
- run the seq_no race end to end, conflict and retry included;
- state the missing multi-document transaction and its three application guards.

**Recap:** writes land at once in the log but become searchable at refresh, conditional writes by `seq_no` and primary term make rivals lose loudly per document, bulk travels together without committing together, and atomic multi-document change is PostgreSQL's job — guarded in search by idempotent retry, conditional writes and reconciliation.

**Previous:** [[databases/engines/elasticsearch/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/elasticsearch/06-how-it-stores-data|06 — How It Stores Data]]. The log and segments behind those promises: Lucene segments, the translog's durability bridge, background merges, and what a shard's disk actually holds.

## Related
<!-- bite: f2c76a06-7a56-49fb-80ae-ec15e25b93fc -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] — atomicity and versioned reads as ideas, per-document optimism as this engine's answer.
- The segment machinery under refresh: [[databases/engines/elasticsearch/06-how-it-stores-data|06 — How It Stores Data]], next.
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: babdafb7-cc8c-4b5f-8b38-7bc618255217 -->

**Level:** Intermediate. Lesson 05 of the Elasticsearch subject. Covers near-real-time refresh visibility against real-time get-by-id, optimistic concurrency by `seq_no` with `primary_term` (the `if_seq_no`/`if_primary_term` request spellings and version-conflict refusal), partial doc-merge updates against whole-document replacement, the bulk API's per-item results, and the plain statement that no multi-document transaction exists — with idempotent retry, conditional writes and reconciliation rebuild as the priced application guards. Folded from the former NoSQL reference §7 query shapes and §9.3 sync honesty adapted to Mama Put dish copies, and credited here rather than copied; no transaction is implied anywhere the reference's dual-write sketch might suggest one. **WRITTEN-NOT-RUN throughout:** the refresh sequence, conflict race, bulk items and crash-stale counts are modelled state transitions in `scripts/diagrams/db_engines_elasticsearch.py`, asserted there; HTTP $409$ and reply-field spellings are written shapes queued for a live run.
