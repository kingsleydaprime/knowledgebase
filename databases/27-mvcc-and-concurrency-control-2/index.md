---
id: 0750fea9-3077-48ef-9eef-ec3fb7bec8c8
---

# MVCC and Concurrency Control 2: Old Versions, VACUUM and Wraparound

**VACUUM is PostgreSQL's clean-up job: it removes row versions no transaction can see any more, and freezes old rows before transaction IDs wrap around.**

## Before you start
<!-- bite: f5cbd0fb-dbca-4e3f-bd5b-0ab6f49528d4 -->

You should have read [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]], which covered locking against keeping versions, and how MVCC lets each transaction read its own snapshot. This lesson carries straight on from it.

## What VACUUM is
<!-- bite: 445a4dc6-a448-4858-9d35-b7f85f71e8e3 -->

MVCC and Concurrency Control 1 showed readers and writers working from snapshots. Where do all the old versions go, and what has to clean them up?

## 1. PostgreSQL and InnoDB
<!-- bite: 0a229a73-fe74-45e6-aa03-11046e8576d1 -->

**Both use MVCC. They store the old versions in completely different places, and every operational difference follows from that.**

| | **PostgreSQL** | **InnoDB** |
|---|---|---|
| Old versions live | **in the table itself** | **in the undo log** (separate) |
| An update writes | **a whole new row version** | the new row in place + an undo record |
| Reading an old version | it's just another tuple | **rebuild it by applying undo** |
| Clean-up | **`VACUUM`** | the purge thread |
| Indexes on update | **every index gets a new entry** (unless HOT) | **only the affected indexes** |

## The consequences of where old versions live
<!-- bite: 4d6e5919-9f70-4461-87cc-b717912bd48b -->

PostgreSQL keeps old versions in the table; InnoDB keeps them in an undo log. Every operational difference in the list below follows from that one placement decision.

**The consequences:**

- **PostgreSQL updates can be expensive.** A new row version has a new address, so **every index needs an entry pointing to it**, even indexes on columns that didn't change. **HOT updates avoid this** when no indexed column changed *and* the new version fits on the same page, which is why a lower fill factor (leaving free space in each page) helps update-heavy tables → [[databases/09-storage-and-page-layout-1|fill factor]].
- **PostgreSQL tables bloat.** Dead versions take up space until they're cleaned up.
- **InnoDB's long-running transactions bloat the undo log instead**, and reading very old versions gets slower as more undo records must be applied.

**Neither is strictly better.** They're different trades, and knowing which engine you're on tells you which operational problem to expect.

## Predict: index entries after a HOT and a non-HOT update
<!-- bite: 11bf9a93-04ae-4046-af83-2f83ea7a11ef -->

Row 1 is updated twice — first a non-indexed column, then the indexed email column. Predict the primary-key entry count after each; the details block is the lab's answer.

**Predict before reading on.** A table has a primary key on `id` and an index on `email`, and was created with `fillfactor = 90`. Row 1 is updated twice: first its `balance` (not indexed), then its `email`. How many entries for row 1 does the *primary key* index hold after each update?

<details>
<summary>After your prediction</summary>

After the `balance` update: still **1**. It was a HOT update: no indexed column changed and the new version fit on the page, so no index was touched, and PostgreSQL follows a chain from the old version to the new one. After the `email` update: **2**. Changing an indexed column means a non-HOT update, and then *every* index gets an entry for the new version, including the primary key, whose value didn't change. The lab counts the entries with `pageinspect`'s `bt_page_items`.

</details>

## Worked example 2: counting index entries through two updates
<!-- bite: e7062324-9e85-4293-b2e4-975a5eddac03 -->

**Formula.** A HOT update (no indexed column changed, room on the same page) adds no index entries; a non-HOT update adds one entry to every index, including indexes whose columns did not change.

**Knowns:** row 1 starts with 1 primary-key entry under a table with indexes on id and email. Update 1 changes balance only (HOT). Update 2 changes email. Update 3 changes email again.

**Want:** primary-key entries after each update $= ?$

## Worked example 2 continued: counting index entries through two updates
<!-- bite: 87d9e28d-261e-40b2-b8df-8fcf1104e2f0 -->

**Put in the values:** start **1**. After the HOT balance update: still **1** — the new version chains from the old one on the same page, so the existing entry still reaches it. After the email update (non-HOT, new physical address): **2**. After the second email update: **3**. The entries grow by one per non-HOT update, which is why updating an indexed column on a hot row is expensive even when the index it touches seems unrelated.

![A table counting primary-key index entries for row 1: 1 at the start, 1 after a HOT balance update, 2 after an email update, and 3 after a second email update, because each non-HOT update adds an entry to every index.](../images/db-09-index-entries.svg)

## 2. `VACUUM`, and what stops it
<!-- bite: 7f1e2fc7-6e55-4f61-9740-0e8f89612c22 -->

**PostgreSQL-specific, and the source of most PostgreSQL operational pain.** What it does:

1. **Reclaims dead tuples**, marking their space reusable. It doesn't return space to the operating system; that needs `VACUUM FULL`, which locks the table exclusively.
2. **Updates the visibility map**, which is what makes **index-only scans** possible → [[databases/12-b-trees-and-indexes-1/index|index-only scans]].
3. **Updates statistics**, with `ANALYZE`.
4. **Freezes old transaction IDs**, and this one is critical (section 6).

## Pruning: the opportunistic half of clean-up
<!-- bite: 7114e390-546d-4761-bc8a-c31a2998b727 -->

`VACUUM` is the guarantee, but a page being read or written may shed dead versions nobody can see on the spot. It is opportunistic, and only `VACUUM` promises it.

Dead versions can also disappear sooner: when a page is nearly full, an ordinary read or write of it may **prune** dead versions that no snapshot can see. It's opportunistic, and only `VACUUM` guarantees it.

## Predict: what one idle snapshot does to `VACUUM`
<!-- bite: 7e0b34e1-70a7-479d-a834-eef5cc7d8491 -->

Session A has touched no table at all. Session B updates 1,000 rows and vacuums. Predict the dead count that survives; the details block follows.

**Predict before reading on.** Session A opens a Repeatable Read transaction and runs `SELECT 1`, touching no table at all. Session B updates all 1,000 rows of `accounts`, then runs `VACUUM accounts`. How many dead versions does `VACUUM` leave?

<details>
<summary>After your prediction</summary>

**All 1,000.** A's snapshot was taken at its first statement and covers the whole database, not just the tables it reads. PostgreSQL can't know A won't read `accounts` next, so every old version stays. `pgstattuple` reports a `dead_tuple_count` of 1,000 after the vacuum. Once A commits and B vacuums again, it's 0. **That's why one forgotten `BEGIN` in an idle session blocks clean-up across the entire database.**

</details>

## What blocks vacuum
<!-- bite: 4e066a21-9107-4247-ad73-b83f2e6994b4 -->

Any open snapshot blocks it, whatever that snapshot has read. The list below is the cast of usual suspects, from long transactions to abandoned replication slots.

**What blocks vacuum:**

- **A long-running transaction**, whatever it reads.
- **Idle-in-transaction sessions**, hence `idle_in_transaction_session_timeout`.
- **Abandoned replication slots**: a disconnected replica whose slot still exists holds back both the write-ahead log and vacuum.
- **Long queries on replicas** with `hot_standby_feedback = on`.

**Autovacuum** runs vacuum automatically, triggered by the fraction of rows changed. **The defaults are conservative for large tables**: 20% of a billion-row table is 200 million dead rows before it starts. **Tune `autovacuum_vacuum_scale_factor` down for big tables**, or set per-table thresholds. **Monitor** `pg_stat_user_tables` for `n_dead_tup` and `last_autovacuum`, and `pg_stat_activity` for long transactions.

## Worked example 3: 250 dead versions, kept and then freed
<!-- bite: 286c9ad4-3bc4-410d-9d50-41960766ea7c -->

**Formula.** Dead versions kept = versions no open snapshot can still need are removable; all others stay. Count = rows updated while the snapshot was open.

**Knowns:** a snapshot opens (and reads nothing). Another session updates 250 rows. `VACUUM` runs. Then the snapshot commits and `VACUUM` runs again.

**Want:** dead versions after each vacuum $= ?$

## Worked example 3 continued: 250 dead versions, kept and then freed
<!-- bite: c16b951d-99c0-4aed-8bcd-3eb5f0b73d05 -->

**Put in the values:** after the first `VACUUM`, **250 dead versions remain** — the open snapshot might still read any of them, so PostgreSQL keeps every one, in every table, not just this one. After the snapshot ends and `VACUUM` runs again: **0**. The count is the whole database's problem, not the table's, which is why one forgotten `BEGIN` is the classic bloat story.

![A bar chart of dead versions after updating 250 rows: 250 dead versions remain while a snapshot is still open, and 0 remain after the snapshot commits and vacuum runs.](../images/db-09-vacuum-block.svg)

## 3. Transaction ID wraparound
<!-- bite: 8b38b1ba-9086-4dbe-a786-2f1fe0933da8 -->

> **PostgreSQL's transaction IDs are 32-bit.** IDs are compared within a window of about 2 billion either side, so **rows must be "frozen" (marked as older than everything) before their ID falls out of that window, or they'd suddenly seem to come from the future and become invisible**: silent data loss.
>
> **PostgreSQL protects against this by refusing new writes** as wraparound approaches:
> ```
> ERROR: database is not accepting commands that assign new transaction IDs to avoid wraparound data loss
> ```
> **This has taken down production systems**, famously Sentry in 2015 and Mailchimp's Mandrill in 2019. **It happens when autovacuum can't keep up or has been disabled.** **Monitor `age(datfrozenxid)`.** Modern versions handle it far better and the risk is lower, but the failure mode is worth knowing.

## Worked example 4: how fast do transaction IDs wrap?
<!-- bite: 73c9635f-f247-47b6-8273-95bc6d71a838 -->

**Formula.** Wrap time $= 2^{32} / \text{transactions per second}$; IDs are compared inside a window of about $2^{31}$ either side, so rows must be frozen before their ID leaves that window.

**Knowns:** 32-bit transaction IDs, so $2^{32} = 4{,}294{,}967{,}296$ IDs in total. The system commits 10,000 transactions per second.

**Want:** time to exhaust the ID space $= ?$

## Worked example 4 continued: how fast do transaction IDs wrap?
<!-- bite: b652c39c-1551-445f-849d-2b2f8f61168f -->

**Put in the values:** $4{,}294{,}967{,}296 / 10{,}000 = 429{,}497$ seconds $\approx \mathbf{119.3}$ **hours** — about 5 days of continuous committing. PostgreSQL refuses new writes as the window closes rather than let old rows turn invisible, which is why a healthy autovacuum (freezing before the window matters) is an availability requirement, not housekeeping.

![A table of transaction ID wraparound quantities: 4,294,967,296 total 32-bit IDs, a comparison window of about 2,147,483,648, and a wrap time of 119.3 hours at 10,000 transactions per second.](../images/db-09-wraparound.svg)

## Check your understanding
<!-- bite: d79157c9-65dc-45c2-9af7-2bacb1178869 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="730d635d" -->
   A PostgreSQL update changes only the indexed `email` column. Why does it still add an entry to the primary-key index?

   <details><summary>Answer</summary>

   A non-HOT update puts the new version at a new physical address (`ctid`), and PostgreSQL's indexes point at physical addresses. So every index needs an entry for the new address, whether or not its own column changed.

   </details>

2. <!-- q: open id="0a703bb1" -->
   A session ran `BEGIN; SELECT 1;` an hour ago and is idle. Why can't vacuum clean up tables it never touched?

   <details><summary>Answer</summary>

   Its snapshot was taken at its first statement and applies to the whole database. PostgreSQL can't know which tables it will read next, so it must keep every version that snapshot might need, everywhere.

   </details>

3. <!-- q: gap id="913a2f51" answers="indexed|index;page" -->
   A HOT update creates a new row version without new index entries. It needs two things: no ___ column changed, and room for the new version on the same ___.

   <details><summary>Answer</summary>

   No indexed column changed, and room on the same page. The new version is then linked from the old one on that page, so the existing index entries still lead to it.

   </details>

## Check your understanding: worked problems
<!-- bite: 7b11ae87-f1a9-458e-a7e0-6cdb4a5cd3a7 -->

Work each one on paper first, then open the answer. Fresh numbers, same rules.

1. <!-- q: exact id="60534cf6" answer="239" sigfigs="3" -->
   A system commits 5,000 transactions per second. After how many hours does it exhaust the $2^{32}$ transaction ID space? Give hours to three significant figures.

   <details><summary>Answer</summary>

   239 hours. $2^{32} = 4{,}294{,}967{,}296$ IDs at 5,000 per second is $858{,}993$ seconds, and $858{,}993 / 3600 \approx \mathbf{239}$ hours — worked example 4's division at half the rate.

   </details>

2. <!-- q: exact id="a220a1f3" answer="3" -->
   Row 1 starts with 1 entry in its primary-key index. Update 1 changes a non-indexed column (a HOT update). Updates 2 and 3 each change the indexed email column. How many primary-key entries does row 1 have after update 3?

   <details><summary>Answer</summary>

   3. The HOT update adds none (still 1); each non-HOT update adds one entry to every index — **2**, then **3** — exactly worked example 2's count.

   </details>

## Before moving on
<!-- bite: 89f82e64-6042-46d1-a419-7a80e4b07a57 -->

You can say what blocks `VACUUM`, count index entries through HOT updates, and time a wraparound. **Next:** [[databases/28-mvcc-and-concurrency-control-3/index|28 — MVCC and Concurrency Control 3: Locks, Deadlocks and the Lab]], which covers locks, the migration that queues everything, and deadlocks.

## Related
<!-- bite: c376403b-21f2-481f-a571-cf6bf8acdfeb -->

- Previous: [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] — locking against keeping versions, and how MVCC lets each transaction read its own snapshot.

- [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: the guarantees this implements
- [[databases/29-durability-and-recovery-1|Durability and recovery]]: the log underneath
- [[databases/35-operating-a-database-1|Operating a database]]: vacuum, bloat and monitoring in production
- [[os/06-concurrency-primitives|Concurrency primitives]]: locks one layer down
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 94b0ac09-bdb6-4972-ae72-602d8e885b67 -->

**Level:** Advanced. **Covers:** Where PostgreSQL and InnoDB keep old versions, HOT updates, `VACUUM` and what blocks it, and transaction ID wraparound.
