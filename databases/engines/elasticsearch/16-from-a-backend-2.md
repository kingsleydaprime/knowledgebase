---
id: 909b61d3-d2a7-4685-ba3a-dbd46aa4053e
---

# From a Backend 2: Dual Write, CDC and Reconciling, Worked

**Dual write, change data capture (CDC) and reconciling are three ways of keeping an Elasticsearch copy in step with the main database, each with its own staleness.**

## Before you start
<!-- bite: 51df1907-e406-4464-be13-044506aadd0d -->

You should have read [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]], which covered dual write, outbox events and CDC, reconciling by count, and calling it from code. This lesson carries straight on from it.

## What keeps the search copy in step
<!-- bite: ed7ce875-0d15-4fcc-a838-5e385b93aef6 -->

From a Backend 1 gave you dual write, CDC and the backstop. How stale can the copy get with each?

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

**Formula.** Mismatch $=$ record count $-$ copy count. Repair $=$ rebuild the drifted documents from PostgreSQL (lesson 12 drill), then recount to $\mathbf{0}$ mismatch.

**Knowns:** modelled reconciliation — PostgreSQL counts $6$ dishes; the search index counts $5$ after a missed dual write; drifted document identified by id comparison.

**Want:** mismatch, and the post-repair counts $= ?$

## Worked example 4 continued: the backstop catches what the patterns missed
<!-- bite: d70e43c8-1b11-4e1f-9763-b9f7dbc08241 -->

**Put in the values:** mismatch $= 6 - 5 = \mathbf{1}$ dish document missing from search (one subtraction, everything else copied). The rebuild job reindexes that document from its PostgreSQL row under the same id; recount reads PostgreSQL $\mathbf{6}$, search $\mathbf{6}$, mismatch $6 - 6 = \mathbf{0}$. This is lesson 12's drill running as a standing job rather than a disaster ritual, and it is what licenses worked example 1's cheap pattern: the window dual write opens, reconciliation is scheduled to close. A mismatch that survives repair attempts is an alarm with counts attached, not a silent drift.

![Reconciliation comparing PostgreSQL against the search index: a mismatch of one, repaired by rebuild to full agreement.](images/es-10-reconcile.svg)

## Worked example 5: six dishes, one trip — and the client decision priced
<!-- bite: 9d8649ba-f260-4801-845f-47bc955fdaf9 -->

**Formula.** Requests saved by bulk $=$ single-write requests $-$ bulk requests, for the same $n$ documents. Client choice changes the spelling of the trip, never its count, visibility or conflict rules (lessons 04 and 08).

**Knowns:** $6$ dish documents to index; shapes — six single PUTs, or one `_bulk` request with $6$ actions. Vault grep result (section 4): no client pin exists to inherit.

**Want:** request counts both ways, saving, and the taught transport $= ?$

## Worked example 5 continued: six dishes, one trip — and the client decision priced
<!-- bite: e7db3e3b-d3cf-4209-9620-f9bc6770b852 -->

**Put in the values:** singles $= \mathbf{6}$ requests; bulk $= \mathbf{1}$ request; saving $= 6 - 1 = \mathbf{5}$ trips per sync or rebuild pass, asserted in the model. The taught transport is REST through the vault fetch idiom (section 4's written shape), chosen aloud precisely because the grep found no pin to honour: the official client is named as the alternative to version-pin on a first live run, its helpers trading a dependency for bulk and error ergonomics. Neither transport was run for this subject; per-item bulk results, conflicts and refresh behaviour underneath are lessons 04–09's modelled contract either way.

![Indexing six dishes as six single requests against one bulk request: the sync job's trip arithmetic, modelled.](images/es-10-rest-requests.svg)

## Common pitfalls
<!-- bite: 14f20eae-941f-496a-8b1c-9dcef648bfbb -->

1. **Indexing before committing the record.** Search-first dual write advertises unrecorded facts in its failure window (section 1). Record first always; lag is survivable, invention is not.
2. **Assuming the outbox gives exactly-once.** It gives at-least-once plus idempotent upserts (worked example 2). Consumers that append instead of upserting by id duplicate on redelivery.
3. **Quoting CDC lag as a pattern promise.** Lag is produced-minus-consumed under real rates and outages (worked example 3). Monitor the subtraction; staff the machinery you actually run.
4. **Skipping the backstop because the pattern feels safe.** Dual write, outbox and CDC all drift eventually (section 3); reconciliation by count is the licence to run any of them. A pattern without its recount is a hope.
5. **Inventing a client pin the vault does not have.** Section 4's grep found none; teaching an unpinned pseudocode client as if installed repeats the folded reference's ageing shape. REST shapes now, official client pinned by a live run later.
6. **Hand-patching drifted documents in search.** Repairs come from PostgreSQL rows under known ids (worked example 4), the lesson 12 discipline at job scale. Hand patches vanish at the next rebuild and hide the sync bug that caused the drift.

## Limits: where this backend story bends
<!-- bite: c7711811-36c1-41c5-b782-98daed7a71b6 -->

- **No client and no server were run.** Every fetch shape, bulk payload and pseudocode line is WRITTEN-NOT-RUN; the official client's spellings, version behaviour and error objects, and all REST replies on the pinned 8 line, are queued live checks. Section 4's grep verdict (no pin in the vault) is itself re-checkable by the same search.
- **Pattern costs are modelled counts.** Stale-by-one, two deliveries, zero caught-up lag and mismatch-one are Python-modelled arithmetic over the canonical six; production rates, lag distributions and redelivery frequencies are measured on a live stack, not asserted here.
- **CDC prerequisites are named, not configured.** Logical WAL decoding on PostgreSQL, broker topics, connector schema care and consumer scaling are the machinery list; this lesson prices choosing it, and does not teach operating it.
- **The record never moves.** Every pattern, backstop and client choice in this lesson converges a search copy toward PostgreSQL. Anything that must survive audit, money movement or atomic pairing stays in PostgreSQL transactions, lessons 12 of the core subject owning that contract.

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
4. Build the reconciliation pass: count PostgreSQL, count search, compute mismatch, and script the rebuild of exactly the drifted ids — batches of your choice, lessons 08 and 12 shapes.

**Done when** the dual-write window reads stale-by-$1$ in the safe direction, the redelivery walk ends at $6$ documents, the lag arithmetic closes by subtraction, and the reconciliation pass repairs a mismatch of $1$ back to counts agreeing at $6$.

## Before moving on
<!-- bite: 5cca5b8e-3eda-4d93-bdb7-ad0025b70e2c -->

You are ready for the next note when you can, without looking:

- order dual write record-first and price its stale window;
- walk outbox redelivery into idempotent upserts and CDC lag as a subtraction;
- run reconciliation by count with rebuild repair, and recite the client decision with its grep evidence.

**Recap:** from a backend, Elasticsearch is a search copy converged toward PostgreSQL by owned, retrievable steps — PostgreSQL first, then idempotent index writes, outbox or CDC machinery bought knowingly when delivery must outlive crashes — with bulk trips, refresh honesty and conflict rules unchanged underneath, the rebuild job recounting everything on schedule, and every shape here written-not-run until a live pinned run confirms it. The subject closes here: mappings declared, queries ranked, indexes opened, visibility and conflicts made honest, storage and scaling counted, recovery drilled both roads, operations signalled, and sync patterns priced — beside a PostgreSQL record that never moved.

**Previous:** [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]].

**Next:** none in this subject; the Elasticsearch subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the record this copy serves, continue in [[databases/engines/postgresql/index|PostgreSQL]].

## Related
<!-- bite: 69da5e5d-6245-4333-81b4-e03a8e573fa1 -->
- Previous: [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]] — dual write, outbox events and CDC, reconciling by count, and calling it from code.

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], copy-keeping discipline spent on sync patterns here.
- The rebuild drill this lesson schedules: [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]].
- System of record: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: fd990895-965d-4a20-a5b0-f8d7c85f0184 -->

**Level:** Intermediate. Lesson 16 of the Elasticsearch subject, part 2 of 2 on using it from a backend, closing it. Covers keeping the search copy in sync — dual write in safe order (PostgreSQL first, then index) with its stale-by-one window priced, the outbox-adjacent pattern with at-least-once delivery into idempotent upserts, CDC/Debezium named with lag as a measured subtraction rather than a promise, the reconciliation rebuild as backstop, and bulk trip arithmetic — with the client choice decided aloud: REST shapes via the vault fetch idiom taught here, the official client named as the alternative, because a vault grep found no Elasticsearch client pin anywhere (only the former reference's unpinned pseudocode client and a compose image pin for a logging stack). Folded from the former NoSQL reference §7.5 (sync patterns: update-on-write and CDC options), §9.3 (dual write, event-driven sync, CDC) and §8 search slices, adapted to Mama Put and credited here rather than copied; ageing shapes are corrected rather than carried — the reference's bare await-without-retry dual write gains its idempotent-retry and reconciliation honesty, its sub-second CDC lag phrasing is replaced by the modelled subtraction, and its unpinned client pseudocode is named as such instead of taught as installed. **WRITTEN-NOT-RUN throughout:** no client was installed and no server run for this subject; every REST, fetch and pseudocode shape is labelled written-not-run, and every count (stale $1$, deliveries $2$, lag $0$ caught up, mismatch $1$, bulk saving $5$) is modelled in `scripts/diagrams/db_engines_elasticsearch.py`. Live verification — pinned 8 replies, official client version choice, WAL connector configuration — is queued in the build list (item 163).
