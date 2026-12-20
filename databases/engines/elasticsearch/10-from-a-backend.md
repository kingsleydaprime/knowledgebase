---
id: 0ad12586-dc35-4511-a9ae-b16706f7bcad
---

# From a Backend

**Using Elasticsearch from a backend is keeping a rebuildable search copy converging on the PostgreSQL record through writes the application owns: the record commits first, the copy follows by retrievable, idempotent steps, and a scheduled rebuild recounts and repairs whatever the steps missed.**

## Before you start
<!-- bite: e48927d4-ad1f-4da4-8159-67ca7da6e859 -->

You need:

- the operated index of [[databases/engines/elasticsearch/09-operating-it|09 — Operating It]], the rebuild drill of lesson 08, and the bulk and conditional shapes of lessons 05 and 03;
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for keeping copies honest in the large. This lesson is the Elasticsearch-facing side of backend work: the sync patterns that keep the search copy converging on the PostgreSQL record — dual write, outbox-adjacent events, change-data-capture (CDC) — with the rebuild job as backstop, and REST shapes decided aloud. It links back instead of re-teaching polyglot persistence theory.

**After this lesson you will be able to:**

1. run dual write in the safe order (PostgreSQL first, then index) and price its stale-by-one failure window;
2. run the outbox-adjacent pattern with at-least-once delivery into idempotent upserts, and name CDC/Debezium machinery with its honest complexity label;
3. keep the rebuild-and-reconcile job as the backstop that makes either pattern safe, with mismatch counts;
4. choose the client story aloud: vault fetch idiom REST shapes taught here, the official client named as the unpinned alternative, every shape written-not-run.

**How to study it:** every REST and code shape below is WRITTEN-NOT-RUN — no client was installed and no server run for this subject. Counts are modelled in Python and asserted in `scripts/diagrams/db_engines_elasticsearch.py`; grep first, verdict second, is the working order of section 4.

## What using Elasticsearch from a backend is
<!-- bite: d37df2f1-f8e2-47a8-a8d6-c3e2c5a43032 -->

The search box works in the terminal, so what changes when application code must keep six dish documents forever in step with PostgreSQL — including at 3 a.m. when a write fails halfway? No pattern in this lesson creates a transaction across PostgreSQL and Elasticsearch — lesson 05 stated that absence plainly — so every pattern is a convergence mechanism with a priced failure window, not an atomicity promise. Dual write prices its window at one stale document per mid-sequence crash. The outbox-adjacent pattern moves the follow-up work into a relay reading committed outbox rows, trading a duplicate delivery for never losing the follow-up. CDC/Debezium reads the PostgreSQL write-ahead log (WAL) itself and publishes changes downstream, trading application simplicity for streaming infrastructure.

The pattern stack this subject teaches, in order of operational weight: dual write with retry for a first search box, outbox-relay when the follow-up must not be lost, CDC when many consumers need the change stream — and under all three, lesson 08's rebuild as the backstop that recounts $6$ against $6$ and repairs drift. PostgreSQL remains the system of record in every sentence of this lesson.

## Think of it like this
<!-- bite: 6be6ce1f-75b7-48c7-8903-37c86034cc4b -->

Think of the kitchen order book (PostgreSQL) and the waiter's menu board (the search copy). Dual write is the waiter chalking the board right after the book entry: fast, and exactly as reliable as the waiter's arm not being called away mid-chalk. The outbox is leaving a ticket clipped to the pass rail in the same breath as the book entry: a runner carries tickets to the board, and a ticket dropped and re-carried just chalks the same line twice — harmless because the board line is rewritten, not appended. CDC is a clerk who reads the order book's every page as it is written and calls changes to the board himself: nothing depends on the waiters remembering, and the clerk, the phone line and the call log are now yours to run.

**Where the picture stops working.** Boards are overwritten in place; real upserts race refresh windows (lesson 05), pressure rejections (lesson 09) and stale seq_no pairs, and a clerk (Debezium consumer) lags behind the book by however much change the line carries. The worked examples price each break in documents, deliveries and requests; the picture only orders them.

## Where we stopped
<!-- bite: 41a7d07c-e7b5-4ae0-8fa1-5371e40ab70f -->

Lesson 09 ended with the panel read: health counted, refusals named, slow tail thresholded, pressure weathered. The index is operated. This closing lesson connects it to the code that has been knocking since lesson 01 — the sync writes that keep the copy honest while nobody is watching.

## Terms used in this lesson
<!-- bite: 5f915cbf-625c-43be-a8c6-4e5bd445e490 -->

1. **Dual write**: This is the application writing the record first, then the search copy, in that order, per change. Its failure window is stale-in-search between the two writes.
2. **Outbox (pattern)**: This is a table in PostgreSQL where the row change and an event entry commit in one transaction; a relay later publishes entries and marks them sent, giving at-least-once delivery to consumers.
3. **CDC (change data capture)**: This is reading the database's own WAL to publish every insert, update and delete downstream without application changes, here via Debezium-style connectors into a broker and consumers.
4. **Idempotent upsert**: This is indexing a document by its known id so replaying the same write converges to the same copy instead of duplicating it, the guard that makes redelivery safe.
5. **Reconciliation (rebuild job)**: This is the scheduled comparison of record counts against copy counts with repair by reindex from PostgreSQL, lesson 08's drill as a standing backstop.
6. **Bulk request**: This is one HTTP trip carrying many index actions (lesson 05), the sync job's vehicle: $6$ dishes in $1$ request against $6$ single PUTs.

## 1. Dual write: record first, copy second, window priced
<!-- bite: 39a40bac-90bd-4dcd-be37-afc8c574b53b -->

The order is the whole safety story and it comes from the folded reference's first sync option, corrected here with its retry honesty made explicit: commit the dish change in PostgreSQL, then index the document copy, retrying the index step idempotently under the same id on failure. Reversing the order (index first) would leave search advertising dishes the record refuses — the dangerous direction. In the safe order a crash between the writes leaves search stale by exactly the documents in flight — modelled as $1$ of $6$ in worked example 1 — never serving unrecorded facts. The stale copy is then repaired by the retry finishing, or by the reconciliation rebuild (section 4) noticing the mismatch on its next pass. Dual write is therefore correct here only because the copy is rebuildable and staleness is survivable; a search box that must never lag its record by even one write needs the next pattern's guarantee-shaped delivery, priced honestly below.

```typescript
// shape only — WRITTEN-NOT-RUN (see section 4 for the client decision)
await db.dishes.updatePrice(1, 1600);                    // PostgreSQL first: the record
await es.indexDocument('dishes', 1, dishDocument(1));      // then the copy, idempotent retry
```

## 2. Outbox-adjacent events, then CDC: buying delivery with machinery
<!-- bite: a07eb99d-268f-45a0-9fe7-2de4bb5f1ce1 -->

The outbox-adjacent pattern removes the crash window from dual write by changing what "the second write" is. The application commits the dish row and an outbox entry (dish id, change kind, payload) in one PostgreSQL transaction — atomicity the record genuinely offers. A relay process polls unpublished entries, pushes them onward (a queue, a broker, or a direct consumer call), and marks each published only after delivery. Crash after delivery but before marking, and the entry is redelivered: the consumer upserts by document id, so the second delivery rewrites the same copy to the same state — $2$ deliveries, still $6$ documents (worked example 2). That is at-least-once delivery plus idempotence, stated without exactly-once theatre.

CDC goes one step further and removes the application from the loop entirely: a Debezium-style connector tails the PostgreSQL WAL (requiring logical decoding configured on the record, a named prerequisite) and publishes every row change to a broker, where a consumer indexes documents. The folded reference names the shape WAL $\rightarrow$ broker $\rightarrow$ consumer with sub-second lag "typically"; this subject corrects that to a modelled lag (events produced minus consumed, worked example 3) because lag under outage is exactly produced-minus-consumed growing, not a fixed promise. The machinery — connector, broker, consumer, schema care, lag monitoring — is honestly heavier than dual write plus outbox, and is labelled as such: chosen when change volume or consumer count outgrows application-level events, never as a default for six dishes.

## 3. The backstop: reconcile by count, repair by rebuild
<!-- bite: 0714bc20-ca5f-47da-87cd-b89f0f658f71 -->

Whichever pattern runs, the rebuild job stands behind it. On a schedule (and on demand after any incident), the job counts dishes in PostgreSQL, counts documents in the search index, and compares — mismatch $1$ in worked example 4 ($6$ against $5$) triggers lesson 08's drill for the drifted documents, or a full reindex when drift is wide. Price sums and availability splits (worked example 3 of lesson 08) verify content, not just counts. This backstop is what licenses the cheaper patterns above: dual write may occasionally stale one document because reconciliation is guaranteed to find and repair it; the outbox may redeliver because upserts are idempotent; CDC may lag because lag is measured against the record and drained by the same repair. No pattern is trusted not to drift; every pattern is trusted to converge.

## 4. From code: REST first, official client named, grep before verdict
<!-- bite: bcea10ea-a7cb-4b33-8e3d-1af14f84906e -->

Decided aloud, because this subject pins no client. Grep of the vault before writing found no Elasticsearch client pin anywhere: the folded reference shows an unpinned pseudocode client (`elasticsearchClient.index({...})` with no import, version or package named), a DevOps compose example pins an image (`elasticsearch:8.12.0`) for a logging stack, and backend lessons use Elasticsearch only as prose for log search. There is therefore no vault client version to inherit, and inventing one would be a false pin. The teaching shapes below are REST via the vault's fetch idiom (a `fetch` call with method, JSON body and awaited reply handling), every one WRITTEN-NOT-RUN, with the official client named as the alternative to pin on a first live run (typed helpers, bulk helpers and error objects in exchange for a versioned dependency and its upgrade treadmill — a real trade, stated, not settled here without a run).

```typescript
// REST shape via the vault fetch idiom — shape only, WRITTEN-NOT-RUN
const res = await fetch(`${ES_URL}/dishes/_doc/1`, {
  method: 'PUT',
  headers: { 'content-type': 'application/json' },
  body: JSON.stringify(dishDocument(1)),
});
const reply = await res.json();   // { _id: '1', result: 'created', _version: 1 } modelled
```

Bulk is the sync job's shape under either client: $6$ dish documents as $6$ single PUTs cost $6$ requests; one `_bulk` request carrying $6$ actions costs $1$, saving $5$ trips per rebuild or sync pass (worked example 5), with per-item results read exactly as lesson 05 taught. Search reads from code reuse lesson 03's request bodies verbatim over the same fetch-or-client transport; the transport changes nothing about refresh visibility, conflicts or scores, and this lesson claims no run for either.

## Worked example 1: the dual-write window, priced at one stale dish
<!-- bite: 87d23874-cf05-4b74-9960-4a9bf777e8d8 -->

**Formula.** Stale-in-search documents after a mid-sequence crash $=$ copies whose record write landed but whose index write never ran. Order PostgreSQL-first bounds the damage class to staleness, never to unrecorded facts served.

**Knowns:** modelled change — dish $1$ price $1500 \rightarrow 1600$; record commit lands; the process crashes before the index write; search copy still holds $1500$.

**Want:** stale document count, and the served-versus-recorded direction $= ?$

## Worked example 1 continued: the dual-write window, priced at one stale dish
<!-- bite: 8e1b9295-ed40-4965-92b4-478436deedf4 -->

**Put in the values:** stale $= \mathbf{1}$ of $6$ dish documents — search shows the old $1500$ while PostgreSQL holds $\mathbf{1600}$, subtraction $6$ total documents minus $5$ converged being the one-operation count. Direction check: no search result ever advertised the $1600$ before the record held it, because the order was record-first (section 1); the failure is lag, not invention. The retry of the index step (same id, idempotent upsert) or the section 3 reconciliation closes the window; until one of them runs, the count $1$ stands as the priced cost of the simplest pattern.

![Dual write in safe order: PostgreSQL commits first, a crash before indexing leaves exactly one stale dish, modelled.](images/es-10-dual-write.svg)

## Worked example 2: redelivery without duplication
<!-- bite: d23bbba7-a690-43da-8856-f3513e4c8ac9 -->

**Formula.** Deliveries $=$ publishes attempted $+$ redeliveries after a marking crash. Documents after redelivery $=$ documents before, because the consumer upserts by known id (idempotent).

**Knowns:** modelled sequence — dish row and outbox entry commit together; relay delivers and indexes; relay crashes before marking published; the entry is delivered again.

**Want:** delivery count, and document count after the replay $= ?$

## Worked example 2 continued: redelivery without duplication
<!-- bite: 778ad4b5-1041-43bd-880f-8c39f375bce0 -->

**Put in the values:** deliveries $= 1$ first $+ 1$ redelivery $= \mathbf{2}$. Documents $= \mathbf{6}$ before the replay and $\mathbf{6}$ after it, the second upsert rewriting dish $1$'s copy to the same state under the same id — asserted in the diagram model. The pattern traded dual write's stale-by-one window for a duplicate delivery the consumer is built to absorb. Exactly-once delivery is not claimed, here or anywhere in this subject; at-least-once plus idempotent upserts is the whole guard, and it is enough because the upsert's convergence is checkable by count.

![Outbox relay crashing after delivery but before marking: the event redelivers and the idempotent upsert still counts six.](images/es-10-outbox.svg)

## Worked example 3: CDC lag is a subtraction, not a promise
<!-- bite: 5111972b-4ce3-4539-84af-d0a62fc00823 -->

**Formula.** Lag (events) $=$ events produced to the broker $-$ events consumed and indexed. Zero when caught up; growing by the production rate while the consumer is down.

**Knowns:** modelled counts — $3$ change events produced from the WAL (say dish price, dish availability, dish tag changes); consumer caught up at measurement time. Fresh-number cousin for the quiz: $4$ events a minute for $90$ minutes is $360$ events produced.

**Want:** lag at caught-up measurement, in events $= ?$

## Worked example 3 continued: CDC lag is a subtraction, not a promise
<!-- bite: 38df39f7-535d-4a51-bb09-c8db5046c15c -->

**Put in the values:** lag $= 3 - 3 = \mathbf{0}$ events when the consumer has indexed everything produced — the caught-up snapshot. Take the consumer down and the subtraction does the talking: production continues at whatever rate the record changes, consumed stays frozen, and lag grows event by produced event until the consumer drains it. This replaces the folded reference's sub-second-typical phrasing with the modelled subtraction this subject asserts: lag is measured, monitored and alarmed, never promised by pattern name. Debezium, its broker and its consumer remain the honestly-heavy machinery of section 2, chosen when that measurement discipline is staffed.

![Change events produced against consumed by a Debezium-style consumer: lag as the modelled difference between the bars.](images/es-10-cdc-lag.svg)

## Worked example 4: the backstop catches what the patterns missed
<!-- bite: ee152cd9-b792-4ade-b8c9-05eb74096d4d -->

**Formula.** Mismatch $=$ record count $-$ copy count. Repair $=$ rebuild the drifted documents from PostgreSQL (lesson 08 drill), then recount to $\mathbf{0}$ mismatch.

**Knowns:** modelled reconciliation — PostgreSQL counts $6$ dishes; the search index counts $5$ after a missed dual write; drifted document identified by id comparison.

**Want:** mismatch, and the post-repair counts $= ?$

## Worked example 4 continued: the backstop catches what the patterns missed
<!-- bite: d70e43c8-1b11-4e1f-9763-b9f7dbc08241 -->

**Put in the values:** mismatch $= 6 - 5 = \mathbf{1}$ dish document missing from search (one subtraction, everything else copied). The rebuild job reindexes that document from its PostgreSQL row under the same id; recount reads PostgreSQL $\mathbf{6}$, search $\mathbf{6}$, mismatch $6 - 6 = \mathbf{0}$. This is lesson 08's drill running as a standing job rather than a disaster ritual, and it is what licenses worked example 1's cheap pattern: the window dual write opens, reconciliation is scheduled to close. A mismatch that survives repair attempts is an alarm with counts attached, not a silent drift.

![Reconciliation comparing PostgreSQL against the search index: a mismatch of one, repaired by rebuild to full agreement.](images/es-10-reconcile.svg)

## Worked example 5: six dishes, one trip — and the client decision priced
<!-- bite: 9d8649ba-f260-4801-845f-47bc955fdaf9 -->

**Formula.** Requests saved by bulk $=$ single-write requests $-$ bulk requests, for the same $n$ documents. Client choice changes the spelling of the trip, never its count, visibility or conflict rules (lessons 03 and 05).

**Knowns:** $6$ dish documents to index; shapes — six single PUTs, or one `_bulk` request with $6$ actions. Vault grep result (section 4): no client pin exists to inherit.

**Want:** request counts both ways, saving, and the taught transport $= ?$

## Worked example 5 continued: six dishes, one trip — and the client decision priced
<!-- bite: e7db3e3b-d3cf-4209-9620-f9bc6770b852 -->

**Put in the values:** singles $= \mathbf{6}$ requests; bulk $= \mathbf{1}$ request; saving $= 6 - 1 = \mathbf{5}$ trips per sync or rebuild pass, asserted in the model. The taught transport is REST through the vault fetch idiom (section 4's written shape), chosen aloud precisely because the grep found no pin to honour: the official client is named as the alternative to version-pin on a first live run, its helpers trading a dependency for bulk and error ergonomics. Neither transport was run for this subject; per-item bulk results, conflicts and refresh behaviour underneath are lessons 03–05's modelled contract either way.

![Indexing six dishes as six single requests against one bulk request: the sync job's trip arithmetic, modelled.](images/es-10-rest-requests.svg)

## Common pitfalls
<!-- bite: 14f20eae-941f-496a-8b1c-9dcef648bfbb -->

1. **Indexing before committing the record.** Search-first dual write advertises unrecorded facts in its failure window (section 1). Record first always; lag is survivable, invention is not.
2. **Assuming the outbox gives exactly-once.** It gives at-least-once plus idempotent upserts (worked example 2). Consumers that append instead of upserting by id duplicate on redelivery.
3. **Quoting CDC lag as a pattern promise.** Lag is produced-minus-consumed under real rates and outages (worked example 3). Monitor the subtraction; staff the machinery you actually run.
4. **Skipping the backstop because the pattern feels safe.** Dual write, outbox and CDC all drift eventually (section 3); reconciliation by count is the licence to run any of them. A pattern without its recount is a hope.
5. **Inventing a client pin the vault does not have.** Section 4's grep found none; teaching an unpinned pseudocode client as if installed repeats the folded reference's ageing shape. REST shapes now, official client pinned by a live run later.
6. **Hand-patching drifted documents in search.** Repairs come from PostgreSQL rows under known ids (worked example 4), the lesson 08 discipline at job scale. Hand patches vanish at the next rebuild and hide the sync bug that caused the drift.

## Limits: where this backend story bends
<!-- bite: c7711811-36c1-41c5-b782-98daed7a71b6 -->

- **No client and no server were run.** Every fetch shape, bulk payload and pseudocode line is WRITTEN-NOT-RUN; the official client's spellings, version behaviour and error objects, and all REST replies on the pinned 8 line, are queued live checks. Section 4's grep verdict (no pin in the vault) is itself re-checkable by the same search.
- **Pattern costs are modelled counts.** Stale-by-one, two deliveries, zero caught-up lag and mismatch-one are Python-modelled arithmetic over the canonical six; production rates, lag distributions and redelivery frequencies are measured on a live stack, not asserted here.
- **CDC prerequisites are named, not configured.** Logical WAL decoding on PostgreSQL, broker topics, connector schema care and consumer scaling are the machinery list; this lesson prices choosing it, and does not teach operating it.
- **The record never moves.** Every pattern, backstop and client choice in this lesson converges a search copy toward PostgreSQL. Anything that must survive audit, money movement or atomic pairing stays in PostgreSQL transactions, lessons 08 of the core subject owning that contract.

## Check your understanding
<!-- bite: 272a11c3-873f-4f5e-bb94-06d05385491e -->

Try each one before you open the answer.

1. <!-- q: mcq id="82bb70ff" -->
   A dual-write crash lands after the PostgreSQL commit and before the index write for dish $1$'s new price. What does search serve until repair?

   - [ ] The new price, because the record committed
   - [x] The old price — staleness bounded by record-first order, exactly $1$ stale document in the modelled count
   - [ ] An error on every search
   - [ ] Both prices, as duplicates

   <details><summary>Answer</summary>

   Record-first bounds the window to lag (worked example 1): the copy still holds $1500$ while PostgreSQL holds $1600$, repaired by idempotent retry or reconciliation.
   </details>

2. <!-- q: mcq id="e802538c" -->
   An outbox relay delivers an event, indexes it, then crashes before marking published. The event redelivers. Document count afterwards?

   - [ ] $7$ dishes, the redelivery duplicated one
   - [x] $6$ dishes — the consumer upserts by known id, so replay converges to the same copy
   - [ ] $5$ dishes, the crash deleted one
   - [ ] $0$; the index rolls back

   <details><summary>Answer</summary>

   At-least-once plus idempotent upsert (worked example 2): $2$ deliveries, still $6$ documents. Append-style consumers would duplicate; upsert-by-id consumers converge.
   </details>

3. <!-- q: mcq id="74a42813" -->
   CDC lag is best described as which subtraction?

   - [ ] Heap size minus translog size
   - [x] Events produced from the WAL minus events consumed and indexed — $0$ caught up, growing while the consumer is down
   - [ ] Replicas minus primaries
   - [ ] Refresh interval minus slow threshold

   <details><summary>Answer</summary>

   Worked example 3's lag $=$ produced $-$ consumed, modelled $3 - 3 = 0$ at catch-up. Pattern names promise no lag value; the subtraction is measured.
   </details>

4. <!-- q: mcq id="f9df1268" -->
   Reconciliation counts PostgreSQL $6$, search $5$. What is the mismatch and the repair?

   - [ ] $11$, repaired by deleting search
   - [x] $1$, repaired by rebuilding the drifted document from its PostgreSQL row and recounting to $0$
   - [ ] $0$, counts differ by rounding
   - [ ] $6$, repaired by raising replicas

   <details><summary>Answer</summary>

   Mismatch $= 6 - 5 = 1$ (worked example 4). Lesson 08's drill at job scale: reindex from the record under the same id, verify to agreement.
   </details>

5. <!-- q: mcq id="0f66ade1" -->
   Why does this lesson teach REST fetch shapes instead of a named client package?

   - [ ] Clients are forbidden in backends generally
   - [x] Grep found no client pin anywhere in the vault, so no version exists to inherit; REST shapes are taught now and the official client is named to pin on a first live run
   - [ ] Elasticsearch has no official client
   - [ ] Fetch is faster than any client by rule

   <details><summary>Answer</summary>

   Section 4's decision: an unpinned pseudocode client would repeat the folded reference's ageing shape as if installed. Written REST now, versioned client after a live run pins it — stated aloud either way.
   </details>

## Check your understanding: worked problems
<!-- bite: 2bf819a3-54ea-4ffa-b7e7-0d8a634e4315 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="ae2bca11" answer="1" -->
   PostgreSQL counts $6$ dishes and the search index counts $5$ at reconciliation. What is the mismatch?

   <details><summary>Answer</summary>

   1. $6 - 5 = \mathbf{1}$ — worked example 4's subtraction, the backstop's trigger count.
   </details>

2. <!-- q: exact id="387d5362" answer="360" -->
   A CDC source produces $4$ change events per minute for $90$ minutes while its consumer is down. How many events were produced in the outage?

   <details><summary>Answer</summary>

   360. $4 \times 90 = \mathbf{360}$ events produced, all of them lag by worked example 3's subtraction when consumption is frozen at $0$.
   </details>

3. <!-- q: open id="518592fe" -->
   A team proposes reversing dual write (index first, then PostgreSQL) so customers see new prices "instantly". Refuse it in this subject's terms, naming the failure direction.

   <details><summary>Answer</summary>

   Model answer: reversed order makes the failure window serve unrecorded facts — search advertises a price the record may refuse or lose on crash (section 1). Record-first bounds every failure to staleness in a rebuildable copy, repaired by retry and reconciliation (worked examples 1 and 4); "instantly" buys the dangerous direction for a cosmetic gain.
   </details>

4. <!-- q: open id="8688d5c1" -->
   An outbox consumer appends a new document per delivery instead of upserting by id, and the relay redelivers once. State the document-count consequence and the one-line fix.

   <details><summary>Answer</summary>

   Model answer: deliveries $2$ (worked example 2) become documents $7$ for six dishes — the replay duplicated instead of converging. Fix: upsert under the dish's known document id so redelivery rewrites the same copy, restoring the $6$-document invariant the reconciliation count then verifies.
   </details>

## Practice: keep the copy honest, on paper first
<!-- bite: 6140a097-e155-4632-91bc-16eb4aeedf03 -->

1. Price your own dual-write window: for one price change, write the record commit, the crash point, and the stale count in search before any repair runs.
2. Walk the outbox sequence (commit together, deliver, crash, redeliver, upsert) and confirm deliveries $2$ with documents still $6$ under idempotent upserts.
3. Compute CDC lag by hand for a modelled outage (your rate $\times$ your minutes), then state what monitoring number you would alarm on.
4. Build the reconciliation pass: count PostgreSQL, count search, compute mismatch, and script the rebuild of exactly the drifted ids — batches of your choice, lessons 05 and 08 shapes.

**Done when** the dual-write window reads stale-by-$1$ in the safe direction, the redelivery walk ends at $6$ documents, the lag arithmetic closes by subtraction, and the reconciliation pass repairs a mismatch of $1$ back to counts agreeing at $6$.

## Before moving on
<!-- bite: 2210d0e4-41f4-4bc0-b786-fde9c12c4528 -->

You are ready for the next note when you can, without looking:

- order dual write record-first and price its stale window;
- walk outbox redelivery into idempotent upserts and CDC lag as a subtraction;
- run reconciliation by count with rebuild repair, and recite the client decision with its grep evidence.

**Recap:** from a backend, Elasticsearch is a search copy converged toward PostgreSQL by owned, retrievable steps — PostgreSQL first, then idempotent index writes, outbox or CDC machinery bought knowingly when delivery must outlive crashes — with bulk trips, refresh honesty and conflict rules unchanged underneath, the rebuild job recounting everything on schedule, and every shape here written-not-run until a live pinned run confirms it. The subject closes here: mappings declared, queries ranked, indexes opened, visibility and conflicts made honest, storage and scaling counted, recovery drilled both roads, operations signalled, and sync patterns priced — beside a PostgreSQL record that never moved.

**Previous:** [[databases/engines/elasticsearch/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the Elasticsearch subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the record this copy serves, continue in [[databases/engines/postgresql/index|PostgreSQL]].

## Related
<!-- bite: 7b45f178-e11b-4f06-9b37-877dc396291e -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], copy-keeping discipline spent on sync patterns here.
- The rebuild drill this lesson schedules: [[databases/engines/elasticsearch/08-backups-and-recovery|08 — Backups and Recovery]].
- System of record: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 0fd4d743-b518-475c-8577-8302251a8dbd -->

**Level:** Intermediate. Lesson 10 of the Elasticsearch subject, closing it. Covers keeping the search copy in sync — dual write in safe order (PostgreSQL first, then index) with its stale-by-one window priced, the outbox-adjacent pattern with at-least-once delivery into idempotent upserts, CDC/Debezium named with lag as a measured subtraction rather than a promise, the reconciliation rebuild as backstop, and bulk trip arithmetic — with the client choice decided aloud: REST shapes via the vault fetch idiom taught here, the official client named as the alternative, because a vault grep found no Elasticsearch client pin anywhere (only the former reference's unpinned pseudocode client and a compose image pin for a logging stack). Folded from the former NoSQL reference §7.5 (sync patterns: update-on-write and CDC options), §9.3 (dual write, event-driven sync, CDC) and §8 search slices, adapted to Mama Put and credited here rather than copied; ageing shapes are corrected rather than carried — the reference's bare await-without-retry dual write gains its idempotent-retry and reconciliation honesty, its sub-second CDC lag phrasing is replaced by the modelled subtraction, and its unpinned client pseudocode is named as such instead of taught as installed. **WRITTEN-NOT-RUN throughout:** no client was installed and no server run for this subject; every REST, fetch and pseudocode shape is labelled written-not-run, and every count (stale $1$, deliveries $2$, lag $0$ caught up, mismatch $1$, bulk saving $5$) is modelled in `scripts/diagrams/db_engines_elasticsearch.py`. Live verification — pinned 8 replies, official client version choice, WAL connector configuration — is queued in the build list (item 163).
