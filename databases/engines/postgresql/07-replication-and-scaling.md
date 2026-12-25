---
id: f4d11ef2-57ec-4658-a4e2-8d183f1b9dd0
---

# Replication and Scaling

**Replication in PostgreSQL is keeping other servers' copies current by shipping change records from a primary: streaming replication ships WAL bytes to a standby that replays them into an identical, read-only copy, while logical replication ships parsed row changes for chosen tables to a subscriber that applies them to its own schema.**

## Before you start
<!-- bite: 21c061c3-aacc-4bc6-a1ed-470bd38cfc3b -->

You need:

- two or three containers on one Docker network, and the seeded schema from [[databases/engines/postgresql/06-how-it-stores-data|06 — How It Stores Data]] loaded on the primary;
- the theory counterpart [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for lag, quorums and why a replica is not a backup. This lesson is PostgreSQL's two mechanisms and their exact settings, roles and state queries.

**After this lesson you will be able to:**
1. bootstrap a streaming standby with `pg_basebackup` and prove it read-only and caught up;
2. measure replication slots and retained WAL, and explain what a silent standby costs;
3. set up logical replication for two tables with a publication, a subscription and the `srsubstate` check;
4. name three things logical replication does not carry: DDL, sequences, and other tables.

## What replication in PostgreSQL is
<!-- bite: 01e28f97-25d4-4aef-a8df-e33ffb0c0273 -->

PostgreSQL ships its WAL to other machines in two different ways, so when do you stream bytes to a standby, and when do you publish rows to a subscriber? Streaming needs `wal_level` at `replica` or higher; logical needs `wal_level` at `logical`, which costs more WAL bookkeeping. On scratch, `SHOW synchronous_standby_names` answered empty (asynchronous) and `SHOW synchronous_commit` answered `on`; those two settings decide whether a commit waits for a standby's acknowledgement.

## Think of it like this
<!-- bite: e2f4cf1f-b54a-4f00-af52-9ab5760038a6 -->

Streaming is photocopying the order pad page by page as Mama writes: the standby's notebook ends up identical, page for page, and nobody may write in the copy. Logical replication is a messenger reading selected orders aloud to a second kitchen, which writes them in its own notebook, in its own layout, skipping anything not asked about.

**Where the picture stops working.** A photocopy cannot lag behind selectively; it is a prefix of the pad. A messenger can fall behind per table, can be asked for only lunch orders, and delivers changes, not pages. The two failure shapes are different because the mechanisms are.

## Where we stopped
<!-- bite: d5df5a95-ac71-48c7-af78-af5a41dc4701 -->

[[databases/engines/postgresql/06-how-it-stores-data|Lesson 06]] ended with the WAL measured at 224 bytes per small insert and settings read from `pg_settings`. This lesson spends that WAL: one primary, one streaming standby bootstrapped from a base backup, and a logical subscriber for `orders` and `payments`, all verified on scratch containers with names `pgkb-primary`, `pgkb-replica`, `pgkb-pub2` and `pgkb-sub2` (scratch names; yours will differ).

## Terms used in this lesson
<!-- bite: 89a091fe-5e85-44a4-ab8a-e6c0832725d5 -->

1. **Primary**: This is the server accepting writes. Standbys and subscribers copy from it; it is the only source of truth in each setup here.
2. **Standby**: This is a streaming replica replaying WAL from the primary into an identical read-only copy. Writes there are refused.
3. **Replication slot**: This is a named bookmark on the primary recording how far a consumer has confirmed replay, so WAL the consumer still needs is retained. A slot whose consumer dies pins WAL growth.
4. **Publication**: This is the primary-side declaration of which tables' row changes logical replication sends. `CREATE PUBLICATION orders_pub FOR TABLE orders, payments` is the lesson's.
5. **Subscription**: This is the subscriber-side object holding the connection and slot, created with `CREATE SUBSCRIPTION ... CONNECTION ... PUBLICATION ...`.
6. **Lag**: This is how far a replica is behind the primary, in bytes or in time. Zero byte difference means caught up at that instant, not forever.

## 1. Streaming: a base backup, then WAL forever
<!-- bite: 1da3d425-9796-4b6b-91c8-92c3748d58ce -->

The primary needs a replication-capable role and a `pg_hba.conf` line permitting replication connections; on scratch the appended lines were pattern-scoped to the replication user and the Docker network. The standby starts from a base backup taken as that role, with the slot created for it:

```sh
PGPASSWORD=replpw pg_basebackup -h pgkb-primary -p 5432 -U repl \
  -D /var/lib/postgresql/data -R -X stream -C -S replica_1 -v
```

`-R` writes the connection info and slot name for you. `-X stream` asks for WAL during the backup to be streamed too. `-C -S replica_1` creates and uses the slot `replica_1`; creating the slot by hand first and then also passing `-C` fails, as scratch showed with `replication slot "replica_1" already exists`, so pick one way.

Starting the copied data directory puts it in recovery. Scratch proof, in order: `pg_is_in_recovery()` answered `t`; the orders count answered 8; a new order inserted on the primary (id 9) appeared on the standby within a second; a write attempted on the standby was refused with:

```text
ERROR:  cannot execute INSERT in a read-only transaction
```

The primary-side view, `pg_stat_replication`, showed the standby `streaming` and `async`, with replay lag 0 bytes when caught up:

```sql
SELECT state, sync_state,
       pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS replay_lag_bytes
FROM pg_stat_replication;
```

And the slot view said `replica_1` active with 0 bytes retained while caught up. Stop the standby, keep writing on the primary, and that retained figure is the WAL the slot pins for its return.

One honest naming note: scratch's standby presented `application_name` as `walreceiver`, because the connection info written by `-R` did not set a prettier name. Set `application_name` in the primary connection info if you want the row in `pg_stat_replication` to say `replica_1`; the mechanism does not care.

## 2. Scaling reads, and the stale window
<!-- bite: 41374804-1cea-4e5a-bf1b-99531c221bae -->

A standby serves reads the primary should not carry: reports, dashboards, evening summaries. The cost is the stale window measured in [[databases/engines/postgresql/06-how-it-stores-data|lesson 06]]'s units: if the standby is 4000 records behind and replays 2000 a second, it needs $4000 / 2000 = 2$ seconds to catch up, so a read one second after the write is stale and a read after two seconds sees it. The caught-up test on the standby is:

```sql
SELECT pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn() AS caught_up,
       pg_wal_lsn_diff(pg_last_wal_receive_lsn(), pg_last_wal_replay_lsn()) AS receive_replay_diff;
```

Scratch answered `t` and `0` at rest, meaning received and replayed positions agreed. Routing reads to replicas therefore wants a freshness rule per question: "the just-placed order" reads from the primary, "today's takings so far" tolerates seconds.

Synchronous standbys change the durability bargain. `synchronous_standby_names` on scratch stands empty, which means commits do not wait for any standby. Set it to form the quorum doctrine from the theory counterpart: `FIRST 1 (replica_1, replica_2, replica_3)` lets a commit proceed with any one of the three acknowledging, and blocks only when all three are down. The price is commit latency and an availability cliff when the named set is unreachable; the gain is that a committed order survives losing the primary machine. Scratch verified the setting's name and its empty default; the quorum arithmetic in the worked example is the model, and first live quorum behaviour on PostgreSQL 17 is queued in the subject's live-run list.

## 3. Logical: publish rows, subscribe elsewhere
<!-- bite: 5bfe02b2-8bf0-48d3-a384-8cabbfd5c4e2 -->

Logical replication starts on the primary with `wal_level = logical`, a publication, and a role allowed to connect for replication and read the published tables. Scratch order matters and cost an hour to learn: grant `SELECT` on the tables **after** they exist on the primary. Granting against an empty schema silently granted nothing, and the subscriber's initial copy failed with `permission denied for table orders` until the grant was repeated.

```sql
-- On the publisher
CREATE PUBLICATION orders_pub FOR TABLE orders, payments;

-- On the subscriber, whose tables already exist (DDL only, no seed data)
CREATE SUBSCRIPTION orders_sub
  CONNECTION 'host=pgkb-primary port=5432 dbname=mama_put user=repl password=replpw'
  PUBLICATION orders_pub
  WITH (copy_data = true, create_slot = true, enabled = true, slot_name = 'orders_sub');
```

Check the state the correct way. The column is `srsubstate` on `pg_subscription_rel`, not a guessed `srstate`:

```sql
SELECT c.relname, sr.srsubstate
FROM pg_subscription_rel sr
JOIN pg_class c ON c.oid = sr.srrelid
ORDER BY 1;
```

Scratch reached `r` (ready) for both tables, with 8 orders and 7 payments copied. Then changes flowed: an update setting order 3 to `ready` and a payment status change both appeared on the subscriber within seconds.

Three things logical replication does **not** carry, each verified on scratch:

- **DDL.** A table created on the publisher (`ddl_probe`) stayed absent on the subscriber: `to_regclass('public.ddl_probe')` answered empty there. Schema is your job on both sides.
- **Sequences.** The subscriber's `orders_id_seq` still stood at start value 1 with no last value called, even after copying rows with ids up to 8. A local insert there would try id 1 and collide. Advance sequences deliberately on the subscriber.
- **Unpublished tables.** Only `orders` and `payments` were in the publication, so the subscriber's `dishes` and `customers` stayed empty. That selectivity is the feature: send the kitchen only the orders it asked for.

## Worked example 1: bootstrap a standby and prove it
<!-- bite: 37dcbffc-3ff4-4139-b4f0-cf89c835bade -->

**Formula.** A streaming standby is a base backup plus a recovery signal: after `pg_basebackup -R -X stream`, starting the copy enters recovery, so `pg_is_in_recovery()` $= \text{true}$ and the row counts equal the primary's.

**Knowns:** the primary holds the seeded 8 orders. The backup command creates slot `replica_1` and writes `standby.signal` plus auto-configuration.

**Want:** standby orders count and recovery flag $= ?$

## Worked example 1 continued: bootstrap a standby and prove it
<!-- bite: 48f14a30-409d-4a21-a3eb-cd8ab9298a35 -->

**Put in the values:** scratch started the copied directory and asked:

- `SELECT pg_is_in_recovery()` $\rightarrow$ $\mathbf{t}$.
- `SELECT count(*) FROM orders` $\rightarrow$ $\mathbf{8}$, the seeded count.
- `pg_stat_replication` on the primary: state `streaming`, sync_state `async`, replay lag $\mathbf{0}$ bytes at rest.
- A write on the standby: refused, `cannot execute INSERT in a read-only transaction`.

Four answers, one conclusion: the copy is a replaying prefix of the primary, read-only by construction. Insert order id 9 on the primary and the standby showed it about a second later, which is the stream doing its job between measurements.

![One primary streaming WAL bytes to a standby, and separately publishing row changes to a logical subscriber.](images/pg-07-topology.svg)

## Worked example 2: the stale window, in seconds
<!-- bite: d2e5ec5b-05f2-4a83-a731-e704ee0fe538 -->

**Formula.** Catch-up time $=$ records behind $\div$ replay rate: $t = \text{behind} / \text{rate}$.

**Knowns:** a standby is 4000 records behind and replays 2000 records a second. A customer reads their just-placed order from the standby 1 second after writing it.

**Want:** catch-up time, and whether that read is fresh $= ?$

## Worked example 2 continued: the stale window, in seconds
<!-- bite: 416fb2fb-2087-4d10-a8c4-289e8a96f7d4 -->

**Put in the values:**

- Catch-up: $4000 / 2000 = \mathbf{2}$ seconds.
- At 1 second, replay has covered $1 \times 2000 = 2000$ of the 4000 records, so the read is **stale** by construction.
- At 2 seconds: $2 \times 2000 = 4000$, fully caught up, and the read sees the write.

Scratch's at-rest version of the same idea answered receive-minus-replay $= 0$ when idle. The arithmetic version is what you use when it is not idle: name the tolerable staleness per question, then route.

![A write is invisible on the replica until replay catches up: stale at one second, fresh at two.](images/pg-07-lag-window.svg)

## Worked example 3: synchronous quorum arithmetic
<!-- bite: 4ef54c9c-a3bb-4457-b5fa-b4c63b8f4aa0 -->

**Formula.** With `ANY 1` semantics over three named standbys, writes proceed while at least one named standby acknowledges a commit, and block at zero.

**Knowns:** scratch `synchronous_standby_names` stands empty (asynchronous). The modelled setting names three standbys with any-one acknowledgement.

**Want:** writes proceed or block at 3, 2, 1 and 0 standbys up $= ?$

## Worked example 3 continued: synchronous quorum arithmetic
<!-- bite: 03670ba4-87b1-4beb-94d8-9e1e80543b48 -->

**Put in the values:** the requirement is "at least 1 acknowledgement".

- 3 up: $3 \ge 1$, proceed.
- 2 up: $2 \ge 1$, proceed.
- 1 up: $1 \ge 1$, proceed.
- 0 up: $0 \ge 1$ is false, **block**.

A single named standby instead blocks whenever that one is down, which is the stricter bargain. Scratch verified the setting name and empty default; the proceed/block table is the arithmetic that setting implements, and live quorum behaviour on the pinned version is queued for the live-run list rather than claimed here.

![Synchronous settings compared: the empty scratch default never blocks, while ANY 1 of three blocks only at zero up.](images/pg-07-quorum.svg)

## Worked example 4: logical copy state, and its two absences
<!-- bite: f4ea8da9-1d13-4dd6-81cb-fd11622d357b -->

**Formula.** Initial copy completeness $=$ subscriber row counts against publisher counts for published tables; absences are checked directly: DDL probe existence and sequence last value.

**Knowns:** publisher holds 8 orders and 7 payments. The subscription publishes exactly those two tables with `copy_data = true`.

**Want:** subscriber counts and states, DDL probe presence, sequence position $= ?$

## Worked example 4 continued: logical copy state, and its two absences
<!-- bite: aba79b4f-ffa2-45ce-81b1-800954e2583f -->

**Put in the values:**

- `pg_subscription_rel` after sync: orders `r` ready, payments `r` ready.
- Subscriber counts: orders $\mathbf{8}$, payments $\mathbf{7}$, matching the publisher for the published set.
- DDL probe created on the publisher afterwards: subscriber `to_regclass` answered empty, so **absent** (0 tables).
- Subscriber sequences: `last_value` empty and start value 1 for all four identity sequences, so the next local id would be **1**, colliding with copied rows. Sequences are not replicated; advance them yourself.

Scratch showed all four, including the permission-denied detour when the `SELECT` grant preceded table creation. The grant-order trap is worth the hour it cost: logical replication fails honestly in the subscriber log, and the log, not the subscription row, carries the reason.

![Logical replication arrival: 8 orders and 7 payments copied to the subscriber, both tables in ready state.](images/pg-07-logical-states.svg)

## Common pitfalls
<!-- bite: ec63a74a-1504-41e1-afaf-39104a3eefdb -->

1. **Treating a replica as a backup.** A dropped table on the primary streams to the standby within the second. [[databases/engines/postgresql/08-backups-and-recovery|Lesson 08]]'s dumps and PITR exist because copies propagate mistakes too.
2. **Letting a slot outlive its consumer.** A dead standby with a live slot pins WAL on the primary forever; disk fills while everything looks healthy. Watch `pg_replication_slots` retained bytes.
3. **Granting logical read privileges before the tables exist.** The grant covers nothing, and the initial copy fails with permission denied in the subscriber log. Grant after creation, or re-grant.
4. **Expecting DDL and sequences to follow.** They do not. Create schema on the subscriber, and set sequence values after the initial copy.
5. **Reading your just-written row from a standby without a freshness rule.** The stale window is arithmetic (example 2), not bad luck.
6. **Setting `wal_level` after the fact and wondering why a slot will not create.** Logical slots need `wal_level = logical`, set before the server restart that enables it; scratch verified the setting must read `logical` first.

## Limits: where replication bends
<!-- bite: 5004b37d-3da8-4a49-a9c5-10a5a10e8e65 -->

- **Streaming is all-or-nothing bytes.** It cannot skip a noisy table; logical exists for selective needs, at the price of per-table application work.
- **Logical needs a replica identity for updates and deletes.** The lesson's tables have primary keys, so the default suffices; keyless tables need `REPLICA IDENTITY FULL` thinking, with its WAL cost.
- **Synchronous commits trade availability for durability.** ANY 1 of 3 blocks only at zero up, but every commit waits for the slowest acknowledgement among the fast path; measure before promising.
- **Two mechanisms, two debugging surfaces.** Streaming shows in `pg_stat_replication` and slots; logical shows in `srsubstate`, subscriber logs and slot `plugin` output (`pgoutput` on scratch). Read the surface that matches the mechanism.

## Check your understanding
<!-- bite: c53725d9-269a-4fae-8954-ecc541131808 -->

Try each one before you open the answer.

1. <!-- q: exact id="03fecf04" answer="t" accept="true" -->
   On a freshly started streaming standby, what does `SELECT pg_is_in_recovery()` answer?

   <details><summary>Answer</summary>

   t (true). The copied directory starts in recovery and replays the stream, as in worked example 1.
   </details>

2. <!-- q: exact id="956808b8" answer="2" -->
   A standby is 4000 records behind and replays 2000 a second. How many seconds to catch up?

   <details><summary>Answer</summary>

   2 seconds, by $4000 / 2000$, as in worked example 2.
   </details>

3. <!-- q: mcq id="4590f49f" -->
   Which statement about logical replication sequences is correct on the scratch subscriber?

   - [ ] Sequences are copied with the initial data
   - [x] They still start at 1, so local inserts can collide with copied ids until advanced
   - [ ] The subscriber has no sequences
   - [ ] Logical replication refuses tables with identity columns

   <details><summary>Answer</summary>

   Sequences are local objects the stream does not carry. Scratch showed empty last values with start 1 after copying ids up to 8.
   </details>

4. <!-- q: open id="2a1761d4" -->
   A replication slot exists for a standby that died last week. What grows on the primary, and where do you watch it?

   <details><summary>Answer</summary>

   Model answer: WAL the dead consumer still needs is retained on the primary, visible as rising retained size per slot in `pg_replication_slots` (its restart LSN falling behind `pg_current_wal_lsn()`). Drop the slot when the consumer is truly gone.
   </details>

5. <!-- q: mcq id="1c2ebab8" -->
   Which `wal_level` does logical replication require?

   - [ ] `minimal`
   - [ ] `replica` is enough for logical slots
   - [x] `logical`
   - [ ] `archive`

   <details><summary>Answer</summary>

   `logical`. Streaming accepts `replica`; logical decoding needs the extra catalog information that only `logical` records.
   </details>

## Check your understanding: worked problems
<!-- bite: d4984d6a-786d-4661-8d9a-f0d4f3ed4d0d -->

Fresh replicas, same arithmetic and checks.

1. <!-- q: exact id="72160122" answer="3" -->
   A standby is 9000 records behind at 3000 a second. How many seconds to catch up?

   <details><summary>Answer</summary>

   3 seconds: $9000 / 3000 = 3$.
   </details>

2. <!-- q: mcq id="1fb038f9" -->
   `synchronous_standby_names` is empty on your primary. What does a commit wait for?

   - [x] Nothing; commits are asynchronous with respect to standbys
   - [ ] The first standby by name
   - [ ] All standbys
   - [ ] A majority vote

   <details><summary>Answer</summary>

   Nothing. Empty means no synchronous acknowledgement is required, which is the scratch default verified in section 2.
   </details>

3. <!-- q: open id="ac8fe7c8" -->
   Write the query that shows each published table's logical sync state on the subscriber.

   <details><summary>Answer</summary>

   Model answer: `SELECT c.relname, sr.srsubstate FROM pg_subscription_rel sr JOIN pg_class c ON c.oid = sr.srrelid ORDER BY 1;`, answering `r` for ready, as in worked example 4.
   </details>

4. <!-- q: exact id="6057be0f" answer="1" -->
   With ANY 1 of three named standbys, how many standbys must be up at minimum for a commit to proceed?

   <details><summary>Answer</summary>

   1. At least one acknowledgement is required: at 1, 2 or 3 up writes proceed, and at 0 up they block, as in worked example 3.
   </details>

## Practice: two mechanisms, two proofs
<!-- bite: 4ef18b57-f95c-4aea-95db-891c680d1706 -->

1. On a Docker network, start a primary with `wal_level=replica`, the seeded schema, a replication role with a network-scoped HBA line, and take a base backup into a standby volume with `-R -X stream -C -S replica_1`. Start the standby and prove recovery flag, order count, and a refused write.
2. Insert a new order on the primary; on the standby, run the caught-up query until receive equals replay.
3. Restart a second primary with `wal_level=logical`, publish `orders`, create the subscriber schema without seed data, grant after creation, and subscribe with copy. Confirm both tables reach `r` and counts match.
4. Create a probe table on the publisher, confirm its absence on the subscriber, and check a subscriber sequence's last value. Advance it deliberately and note the command you used.

**Done when** your notes show a streaming standby at lag 0 answering `t` for recovery, a subscriber at `r` for both published tables with matching counts, and the two absences (DDL, sequences) demonstrated rather than asserted.

## Before moving on
<!-- bite: 7bf55f3e-d24d-4066-b2d1-35c87716775b -->

You are ready for the next note when you can, without looking:

- bootstrap a standby and read its slot and lag;
- convert records-behind into seconds of staleness;
- publish, subscribe, and read `srsubstate`, knowing DDL and sequences stay home.

**Recap:** streaming copies WAL bytes into an identical read-only standby, proven by recovery flag, zero lag at rest, and refused writes. Logical replication publishes chosen tables' row changes to a subscriber reaching state `r`, while DDL and sequence values pointedly stay behind. Scratch verified both mechanisms end to end on PostgreSQL 16.14.

**Previous:** [[databases/engines/postgresql/06-how-it-stores-data|06 — How It Stores Data]].

**Next:** [[databases/engines/postgresql/08-backups-and-recovery|08 — Backups and Recovery]]. Copies propagate mistakes instantly; dumps and point-in-time recovery are how you go back in time instead.

## Related
<!-- bite: 57b652b7-a002-4587-8452-de3ff790b721 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- Durability background: [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], exercised next lesson.
- Previous lesson: [[databases/engines/postgresql/06-how-it-stores-data|06 — How It Stores Data]].

## About this lesson
<!-- bite: 1d20b0be-a40d-435b-b64c-10ad877b0f8a -->

**Level:** Intermediate to advanced. Part of the PostgreSQL subject. Covers streaming replication bootstrapped with `pg_basebackup -R -X stream -C -S`, slot and lag queries, read-only refusal on the standby, synchronous settings (`synchronous_standby_names` empty and `synchronous_commit` on, verified by `SHOW` on scratch), and logical replication with publication, subscription, `srsubstate` states, and the DDL and sequence absences. All mechanism behaviour was reproduced on scratch PostgreSQL 16.14 containers (standby serving 8 orders then showing id 9, lag 0 at rest; subscriber reaching `r` with 8 orders and 7 payments). The synchronous quorum table is arithmetic over the verified setting, and live quorum behaviour on the pinned `postgres:17` is queued in the subject's live-run list rather than claimed.
