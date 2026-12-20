---
id: 0ad12586-dc35-4511-a9ae-b16706f7bcad
---

# From a Backend 1: Dual Write, CDC and Reconciling

**Using Elasticsearch from a backend is keeping a rebuildable search copy converging on the PostgreSQL record through writes the application owns: the record commits first, the copy follows by retrievable, idempotent steps, and a scheduled rebuild recounts and repairs whatever the steps missed.**

## Before you start
<!-- bite: e48927d4-ad1f-4da4-8159-67ca7da6e859 -->

You need:

- the operated index of [[databases/engines/elasticsearch/13-operating-it-1|13 — Operating It 1: Health, Allocation, Slow Log and ILM]], the rebuild drill of lesson 12, and the bulk and conditional shapes of lessons 08 and 04;
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for keeping copies honest in the large. This lesson is the Elasticsearch-facing side of backend work: the sync patterns that keep the search copy converging on the PostgreSQL record — dual write, outbox-adjacent events, change-data-capture (CDC) — with the rebuild job as backstop, and REST shapes decided aloud. It links back instead of re-teaching polyglot persistence theory.

**After this lesson you will be able to:**

1. run dual write in the safe order (PostgreSQL first, then index) and price its stale-by-one failure window;
2. run the outbox-adjacent pattern with at-least-once delivery into idempotent upserts, and name CDC/Debezium machinery with its honest complexity label;
3. keep the rebuild-and-reconcile job as the backstop that makes either pattern safe, with mismatch counts;
4. choose the client story aloud: vault fetch idiom REST shapes taught here, the official client named as the unpinned alternative, every shape written-not-run.

**How to study it:** every REST and code shape below is WRITTEN-NOT-RUN — no client was installed and no server run for this subject. Counts are modelled in Python and asserted in `scripts/diagrams/db_engines_elasticsearch.py`; grep first, verdict second, is the working order of section 4.

## What using Elasticsearch from a backend is
<!-- bite: d37df2f1-f8e2-47a8-a8d6-c3e2c5a43032 -->

The search box works in the terminal, so what changes when application code must keep six dish documents forever in step with PostgreSQL — including at 3 a.m. when a write fails halfway? No pattern in this lesson creates a transaction across PostgreSQL and Elasticsearch — lesson 08 stated that absence plainly — so every pattern is a convergence mechanism with a priced failure window, not an atomicity promise. Dual write prices its window at one stale document per mid-sequence crash. The outbox-adjacent pattern moves the follow-up work into a relay reading committed outbox rows, trading a duplicate delivery for never losing the follow-up. CDC/Debezium reads the PostgreSQL write-ahead log (WAL) itself and publishes changes downstream, trading application simplicity for streaming infrastructure.

The pattern stack this subject teaches, in order of operational weight: dual write with retry for a first search box, outbox-relay when the follow-up must not be lost, CDC when many consumers need the change stream — and under all three, lesson 12's rebuild as the backstop that recounts $6$ against $6$ and repairs drift. PostgreSQL remains the system of record in every sentence of this lesson.

## Think of it like this
<!-- bite: 6be6ce1f-75b7-48c7-8903-37c86034cc4b -->

Think of the kitchen order book (PostgreSQL) and the waiter's menu board (the search copy). Dual write is the waiter chalking the board right after the book entry: fast, and exactly as reliable as the waiter's arm not being called away mid-chalk. The outbox is leaving a ticket clipped to the pass rail in the same breath as the book entry: a runner carries tickets to the board, and a ticket dropped and re-carried just chalks the same line twice — harmless because the board line is rewritten, not appended. CDC is a clerk who reads the order book's every page as it is written and calls changes to the board himself: nothing depends on the waiters remembering, and the clerk, the phone line and the call log are now yours to run.

**Where the picture stops working.** Boards are overwritten in place; real upserts race refresh windows (lesson 08), pressure rejections (lesson 13) and stale seq_no pairs, and a clerk (Debezium consumer) lags behind the book by however much change the line carries. The worked examples price each break in documents, deliveries and requests; the picture only orders them.

## Where we stopped
<!-- bite: 41a7d07c-e7b5-4ae0-8fa1-5371e40ab70f -->

Lesson 13 ended with the panel read: health counted, refusals named, slow tail thresholded, pressure weathered. The index is operated. This closing lesson connects it to the code that has been knocking since lesson 01 — the sync writes that keep the copy honest while nobody is watching.

## Terms used in this lesson
<!-- bite: 5f915cbf-625c-43be-a8c6-4e5bd445e490 -->

1. **Dual write**: This is the application writing the record first, then the search copy, in that order, per change. Its failure window is stale-in-search between the two writes.
2. **Outbox (pattern)**: This is a table in PostgreSQL where the row change and an event entry commit in one transaction; a relay later publishes entries and marks them sent, giving at-least-once delivery to consumers.
3. **CDC (change data capture)**: This is reading the database's own WAL to publish every insert, update and delete downstream without application changes, here via Debezium-style connectors into a broker and consumers.
4. **Idempotent upsert**: This is indexing a document by its known id so replaying the same write converges to the same copy instead of duplicating it, the guard that makes redelivery safe.
5. **Reconciliation (rebuild job)**: This is the scheduled comparison of record counts against copy counts with repair by reindex from PostgreSQL, lesson 12's drill as a standing backstop.
6. **Bulk request**: This is one HTTP trip carrying many index actions (lesson 08), the sync job's vehicle: $6$ dishes in $1$ request against $6$ single PUTs.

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

Whichever pattern runs, the rebuild job stands behind it. On a schedule (and on demand after any incident), the job counts dishes in PostgreSQL, counts documents in the search index, and compares — mismatch $1$ in worked example 4 ($6$ against $5$) triggers lesson 12's drill for the drifted documents, or a full reindex when drift is wide. Price sums and availability splits (worked example 3 of lesson 12) verify content, not just counts. This backstop is what licenses the cheaper patterns above: dual write may occasionally stale one document because reconciliation is guaranteed to find and repair it; the outbox may redeliver because upserts are idempotent; CDC may lag because lag is measured against the record and drained by the same repair. No pattern is trusted not to drift; every pattern is trusted to converge.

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

Bulk is the sync job's shape under either client: $6$ dish documents as $6$ single PUTs cost $6$ requests; one `_bulk` request carrying $6$ actions costs $1$, saving $5$ trips per rebuild or sync pass (worked example 5), with per-item results read exactly as lesson 08 taught. Search reads from code reuse lesson 04's request bodies verbatim over the same fetch-or-client transport; the transport changes nothing about refresh visibility, conflicts or scores, and this lesson claims no run for either.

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

   Mismatch $= 6 - 5 = 1$ (worked example 4). Lesson 12's drill at job scale: reindex from the record under the same id, verify to agreement.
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

## Before moving on
<!-- bite: 2210d0e4-41f4-4bc0-b786-fde9c12c4528 -->

You can keep the copy in step by dual write, events or CDC and reconcile it. **Next:** [[databases/engines/elasticsearch/16-from-a-backend-2|16 — From a Backend 2: Dual Write, CDC and Reconciling, Worked]], which prices the stale window for each and shows the backstop catching what they miss.

## Related
<!-- bite: 7b45f178-e11b-4f06-9b37-877dc396291e -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], copy-keeping discipline spent on sync patterns here.
- The rebuild drill this lesson schedules: [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]].
- System of record: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 0fd4d743-b518-475c-8577-8302251a8dbd -->

**Level:** Intermediate. Lesson 15 of the Elasticsearch subject, part 1 of 2 on using it from a backend. Covers keeping the search copy in sync — dual write in safe order (PostgreSQL first, then index) with its stale-by-one window priced, the outbox-adjacent pattern with at-least-once delivery into idempotent upserts, CDC/Debezium named with lag as a measured subtraction rather than a promise, the reconciliation rebuild as backstop, and bulk trip arithmetic — with the client choice decided aloud: REST shapes via the vault fetch idiom taught here, the official client named as the alternative, because a vault grep found no Elasticsearch client pin anywhere (only the former reference's unpinned pseudocode client and a compose image pin for a logging stack). Folded from the former NoSQL reference §7.5 (sync patterns: update-on-write and CDC options), §9.3 (dual write, event-driven sync, CDC) and §8 search slices, adapted to Mama Put and credited here rather than copied; ageing shapes are corrected rather than carried — the reference's bare await-without-retry dual write gains its idempotent-retry and reconciliation honesty, its sub-second CDC lag phrasing is replaced by the modelled subtraction, and its unpinned client pseudocode is named as such instead of taught as installed. **WRITTEN-NOT-RUN throughout:** no client was installed and no server run for this subject; every REST, fetch and pseudocode shape is labelled written-not-run, and every count (stale $1$, deliveries $2$, lag $0$ caught up, mismatch $1$, bulk saving $5$) is modelled in `scripts/diagrams/db_engines_elasticsearch.py`. Live verification — pinned 8 replies, official client version choice, WAL connector configuration — is queued in the build list (item 163).
