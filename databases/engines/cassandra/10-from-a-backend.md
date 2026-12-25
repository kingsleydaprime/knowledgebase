---
id: dc370cbd-e8e3-4b5d-8f4a-e7348e13b333
---

# From a Backend

**Using Cassandra from a backend is an application process holding a driver pool of connections to every host it knows, sending prepared CQL statements whose values travel bound rather than interpolated, choosing a consistency level per statement, and evolving the schema through numbered, recorded, one-at-a-time migrations the application must choreograph itself.**

## Before you start
<!-- bite: 6d67f592-3072-4da4-bbad-434a002bddcd -->

You need:

- the operated ring from [[databases/engines/cassandra/09-operating-it|09 — Operating It]], with its instruments and watch list;
- the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] and the migrations reference linked in Related. This lesson is the Cassandra-facing side of backend work, taught straight about migrations: possible, necessary, and the acknowledged awkward corner of this engine.

**After this lesson you will be able to:**
1. budget driver connections as pool per host times hosts times copies;
2. use prepared statements with bound values for every repeated query, counting parses saved;
3. run an expand-backfill-switch-contract migration for a remodelled table in batches;
4. claim a migration version exactly once across racing runners, and say why Cassandra gives you no transactional DDL to lean on.

**How to study it:** every driver shape here is written-not-run: no client library was executed against a server while writing, and that label sits in the About section where it belongs. Counts are modelled and asserted.

## What using Cassandra from a backend is
<!-- bite: 84d380f8-f508-4f8f-a7c2-c4c248945b6d -->

An app pools, prepares and migrates against Cassandra, so how do driver connections, bound statements and awkward schema changes keep the database yours? There is no pooler in front to multiplex you out of arithmetic, as there was a relational option in the PostgreSQL subject; each process × each host × pool size is connections the cluster must hold. And there is no migration framework contract this subject can promise you from the reference material alone: schema change in CQL is a set of statements, mostly non-transactional across tables, so the expand-contract discipline and a version record are yours to build honestly.

## Think of it like this
<!-- bite: 8c4b3ad9-5b3f-4379-8f04-1381274bfbbd -->

Think of the driver pool as Mama's phone lines to each branch kitchen: four lines per kitchen per counter attendant, held open all service. Prepared statements are the printed order forms: fill in the customer and dish blanks by hand, the form itself never reprinted. A migration is repainting the kitchen between services: new shelves first, move the plates in batches, switch the cooks over, only then take the old shelves down, with a note in the day book saying who repainted and when.

**Where the picture stops working.** Phone lines and order forms are cheap to multiply in the picture. Driver connections are sockets, buffers and node-side threads, multiplied by copies you scaled for other reasons. And a repaint in the picture is one room; a Cassandra remodel is a new table backfilled while the old one still serves, with dual writes keeping both honest until the switch. The day book, a schema version record, has no lockman: two attendants repainting at once is a race application code must settle.

## Where we stopped
<!-- bite: 7de74cf2-f7e5-4427-99d4-6e988ea5e4cd -->

[[databases/engines/cassandra/09-operating-it|Lesson 09]] ended with the ring instrumented: hot partitions watched, scans ranked by total work, compaction backlog subtracted. This lesson spends that operating knowledge from the application's side and changes the schema the safe way: driver budgets first, prepared statements second, then a remodel migration backfilled in batches, claimed exactly once.

## Terms used in this lesson
<!-- bite: f63c6a67-6ac8-4ab1-bcd3-4f5de52f8f58 -->

1. **Driver pool**: This is the set of connections a client process maintains per host, lent to units of work. Total connections $=$ pool per host $\times$ hosts $\times$ processes.
2. **Prepared statement**: This is a CQL statement parsed once by the node, then executed many times with bound values in placeholders. Parsing cost is paid once per statement per node.
3. **Bound parameter**: This is a value sent separately from the statement text, in a placeholder such as `?`. The node treats it as data, never as new CQL.
4. **Migration**: This is a numbered CQL file changing the schema, applied exactly once per keyspace and recorded in a version table. Editing an applied migration is forbidden; write the next number.
5. **Expand-contract**: This is the safe choreography for live schema change: add the new shape, dual-write and backfill during the transition, switch reads, then contract by dropping the old shape in a later deploy.
6. **Backfill**: This is copying existing rows into the new shape in small batches while dual writes keep the new shape current for new rows.

## 1. Driver pools: count hosts, not just copies
<!-- bite: 81cbd008-010c-415c-b45c-ce2f1e80f742 -->

A Cassandra driver maintains connections to each host in the cluster, token-aware by default posture so requests route toward partition owners. The budget therefore multiplies three ways where a single-server pool multiplied two. Modelled here: pool 4 per host across 3 hosts is $4 \times 3 = 12$ connections per app copy. Three api copies plus one worker claim $3 \times 12 + 12 = 48$ modelled driver connections. Ask what the cluster holds from every process you run, including migration runners and admin shells, before scaling copies for an unrelated reason and finding the nodes holding sockets for processes that forgot they existed. Connection string discipline is unchanged from every backend subject: contact points, datacentre name, credentials and keyspace arrive from the environment, never from code, and a placeholder twin lives in the example env file.

## 2. Prepared statements and per-statement consistency
<!-- bite: 427d2da8-5013-4d1f-a9a6-edd378a8e774 -->

```python
stmt = session.prepare(
    "SELECT dish_name, portions_left FROM menu_by_vendor "
    "WHERE vendor_id = ? AND dish_id = ?")
session.execute(stmt, ["tunde_kitchen", "suya-platter"],
                consistency_level=ConsistencyLevel.LOCAL_QUORUM)
```

Read the shape, not the language: drivers differ by ecosystem, Node, Java and Python included, and this subject runs none of them against a server, so the snippet is labelled written-not-run and consistency constant spellings are queued for the live run. The contract beneath the syntax has three parts. Prepare once per statement shape, reuse everywhere: three executions parse once instead of three times, counted in worked example 2. Bind every value through placeholders, so an injection-shaped dish name is data the node compares, returning no row, while the real name returns its dish. Set the consistency level per statement, [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]]'s price list applied at the call site: payment reads strong, menu browses local and light.

## 3. Migrations honestly: numbered CQL, no transactional net
<!-- bite: c007781f-59fb-43ae-add8-ab3ce4feb821 -->

Here is the awkwardness, taught straight. Cassandra schema change is `ALTER TABLE` for adding and dropping columns, `CREATE TABLE` and `CREATE INDEX` for new shapes, with primary keys immutable once declared, types convertible only along narrow documented paths, and no multi-statement DDL transaction spanning tables. A migration runner records applied numbers in a version table inside the keyspace, runs files in order, and must be the only process applying them at a time. Two runners racing is a real failure mode with no database lock to hand you, so the claim itself uses the tools [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]] built: a conditional insert into the version table, one winner, applied true, the loser stands down, modelled in worked example 4. Backfills run as application batches against data, not as DDL, and dual writes bridge the window, worked example 3. Frameworks exist in ecosystems, Flyway among them for some stacks, and their exact Cassandra support and dialect are version-shaped claims this subject does not make from memory: verify on your pinned stack during the live run, and keep the numbered-files-plus-version-table discipline underneath whatever runner you adopt.

## 4. The remodel migration, worked end to end
<!-- bite: 37ec5971-865b-4116-b27a-67a4071142df -->

The concrete change: Mama now wants the vendor menu sorted by dish name for the printed menu, but `menu_by_vendor` clusters by dish identifier. No index created later re-sorts a partition, [[databases/engines/cassandra/04-indexes|lesson 04]]. So the migration is a remodel: expand with `menu_by_vendor_by_name` clustered by name, backfill the 6 modelled dishes in batches of 2 over 3 batches while writers dual-write both tables, switch reads to the new table, then contract by dropping the old table in a later deploy after the rollback window closes. Rollback during expand is dropping the new table; rollback after contract is a restore, which is why contract waits. Every step is deployable with old code still serving, which is the entire point.

## Worked example 1: the driver connection budget
<!-- bite: fa1a266d-a862-4886-9319-fb968f81fde4 -->

**Formula.** Connections per copy $=$ pool per host $\times$ hosts. Total $=$ connections per copy $\times$ copies, summed over process kinds.

**Knowns:** modelled pool 4 per host, modelled 3 hosts, 3 api copies and 1 worker.

**Want:** per-copy connections, and the modelled total $= ?$

## Worked example 1 continued: the driver connection budget
<!-- bite: b6a6eca5-4d52-44a2-8aed-41383f521b21 -->

**Put in the values:** per copy $4 \times 3 = \mathbf{12}$ connections. Api copies claim $3 \times 12 = 36$; the worker claims $\mathbf{12}$ more. Total modelled driver connections: $36 + 12 = \mathbf{48}$. The multiplication by hosts is the Cassandra difference from the PostgreSQL subject's two-way budget: scale to two datacentres with pool 4 across 6 hosts and the same four processes claim $4 \times 6 \times 4 = 96$ before anyone attended to why.

![A modelled driver budget multiplies pool per host by hosts by process copies to 48 connections.](images/cass-10-pool-budget.svg)

## Worked example 2: prepared statements parse once
<!-- bite: ab07e584-c216-445a-8f08-3a611cd1f0c0 -->

**Formula.** Parses unprepared $=$ executions. Parses prepared $=$ 1, paid once per statement shape per node, executions then binding values only.

**Knowns:** the same menu lookup runs 3 times with different bound dish identifiers.

**Want:** parse counts in both forms $= ?$

## Worked example 2 continued: prepared statements parse once
<!-- bite: 597475d2-7c5f-4d71-b7ba-e97dde47b180 -->

**Put in the values:** unprepared, $\mathbf{3}$ executions parse $\mathbf{3}$ times. Prepared, the statement parses $\mathbf{1}$ time and executes 3 times with bound values travelling separately each run. The saving is parse work per repeated shape, and the safety is structural: a bound value naming a dish that does not exist returns no row, and a value shaped like CQL is compared as data. Driver-level confirmation of both halves is queued live; the modelled counts are the diagram script's assertions.

![Modelled parse counts for three repeated executions fall from three unprepared parses to one prepared parse.](images/cass-10-prepared.svg)

## Worked example 3: backfilling the remodel in batches
<!-- bite: c9df0066-bafc-4568-95a7-851955d94a8d -->

**Formula.** Batches $= \lceil \text{rows} / \text{batch size} \rceil$. Dual-written rows during the window $=$ rows backfilled plus new writes landing in both tables.

**Knowns:** 6 modelled dishes to copy into `menu_by_vendor_by_name`, batch size 2, writers dual-writing from the expand step.

**Want:** batch count, and backfilled rows dual-written $= ?$

## Worked example 3 continued: backfilling the remodel in batches
<!-- bite: ab79f91d-6945-49e3-b5c8-0e95bc8269ff -->

**Put in the values:** batches $= \lceil 6 / 2 \rceil = \mathbf{3}$ batches of 2 dishes. Rows dual-written through the window: $\mathbf{6}$, one copy in each table per dish, so the read switch is a pointer change, not a data move. New dishes arriving mid-window land in both tables by the dual-write rule, keeping the counts equal without a second catch-up pass. Contract, dropping the old table, waits for the later deploy named in section 4.

![Modelled backfill copies six dishes two at a time across three batches into the remodelled table.](images/cass-10-backfill.svg)

## Worked example 4: claiming a migration exactly once
<!-- bite: 10a904f8-625d-49ce-8eda-955a7c14a1ee -->

**Formula.** Winner $=$ the runner whose conditional insert into the version table returns applied true. With one version row and `IF NOT EXISTS`, winners among racing runners $= \mathbf{1}$.

**Knowns:** two migration runners start together against an empty version 003 row. Each attempts the conditional claim from section 3, then applies its CQL file only if it won.

**Want:** applied flags, runners applying the migration, and total applications $= ?$

## Worked example 4 continued: claiming a migration exactly once
<!-- bite: 641f6b17-b75a-4fde-969a-4c155cc859a4 -->

**Put in the values:** runner A claims version 003, applied $\mathbf{true}$, and applies the file once. Runner B's conditional claim returns applied $\mathbf{false}$, because the row now exists, and B stands down without running DDL. Runners applying the migration: $\mathbf{1}$. Total applications: $\mathbf{1}$. Modelled, per the diagram script: the live run must prove the claim shape and the version table design on 5.0, because this race is exactly where handwritten migration discipline earns its keep, there being no transactional DDL beneath it.

![A modelled migration claim race lets one runner apply version 003 while the other stands down.](images/cass-10-migration-claim.svg)

## Common pitfalls
<!-- bite: 38af4f5a-ea4e-4efb-ac17-9672a19ee63b -->

1. **Budgeting pools by copies alone.** Driver connections multiply by hosts too, worked example 1. Scale the cluster and the socket count scales with it.
2. **Interpolating values into CQL strings.** Bind placeholders instead. Interpolation is both an injection door and a prepared-statement defeat, section 2.
3. **Editing an applied migration.** Write the next number. Two keyspaces that ran different texts under one number have diverged silently.
4. **Contracting before the rollback window closes.** Dropping the old table turns a remodel rollback into a restore, section 4. Wait for the later deploy.
5. **Letting two runners migrate at once without a claim.** Section 3's conditional claim is the seatbelt; skip naming it and the race in worked example 4 runs your DDL twice.
6. **Assuming a migration framework's Cassandra support from habit.** Verify the runner, dialect and version handling on your pinned stack live; this subject claims the discipline, not a specific tool's behaviour.

## Limits: where backend work bends
<!-- bite: 07b428a5-9c85-424a-84d3-70234a11ab65 -->

- **No transactional DDL net.** Schema changes apply statement by statement; a file that dies midway leaves a half-migrated keyspace to finish or unwind by the next number.
- **Primary keys are forever per table.** Remodelling a key means a new table and a backfill, [[databases/engines/cassandra/02-modelling-the-data|lesson 02]]'s design rule returning as migration cost.
- **Driver behaviour is stack-shaped.** Pool defaults, routing policies and consistency constant names differ across client libraries and are queued live, not promised here.
- **Version records are your design.** The conditional-claim table is modelled in this lesson; its partition placement and retention are decisions to review at production scale, [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]]'s hot-partition law applied to your own bookkeeping.

## Check your understanding
<!-- bite: 3069d9ac-c91d-4586-a271-6aff482d61fd -->

Try each one before you open the answer.

1. <!-- q: mcq id="3f99e088" -->
   Three api copies pool 4 per host across 3 modelled hosts, plus one worker the same. Total driver connections?

   - [ ] 12
   - [ ] 36
   - [x] 48
   - [ ] 144

   <details><summary>Answer</summary>

   48: $4 \times 3 = 12$ per copy, times 4 processes, worked example 1.
   </details>

2. <!-- q: open id="9069deca" -->
   Why does this subject refuse to name a migration framework's Cassandra behaviour as settled?

   <details><summary>Answer</summary>

   Model answer: because runner support, dialect details and version handling are stack- and version-shaped, and no driver or framework was run while writing. The numbered-files discipline and conditional claim are taught; tool behaviour is queued live, section 3.
   </details>

3. <!-- q: exact id="6e0b46fe" answer="1" -->
   Three repeated executions of one prepared statement parse how many times?

   <details><summary>Answer</summary>

   1 parse, then 3 executions with bound values, worked example 2.
   </details>

4. <!-- q: mcq id="3b2118e7" -->
   During a remodel backfill window, a new dish is created. What keeps the new table complete?

   - [ ] The old table's index rebuilding itself
   - [x] Dual writes landing the dish in both tables
   - [ ] A second backfill pass after every insert
   - [ ] Repair copying between tables

   <details><summary>Answer</summary>

   Dual writes, section 4. Backfill handles the past, dual-write handles the present, and reads switch when counts agree.
   </details>

5. <!-- q: open id="ddd3071f" -->
   Runner B loses the version 003 claim with applied false. What must B do, and what happens if it applies DDL anyway?

   <details><summary>Answer</summary>

   Model answer: B stands down; exactly one runner applies. Applying anyway risks double DDL against a schema A already changed, worked example 4.
   </details>

## Check your understanding: worked problems
<!-- bite: 83b95315-af31-440e-b3ef-6a4cf5bdbdcd -->

Fresh budgets and batches, same multiplications.

1. <!-- q: exact id="d53736a5" answer="96" -->
   Pool 4 per host across 6 modelled hosts, 4 processes. How many driver connections in total?

   <details><summary>Answer</summary>

   96: $4 \times 6 \times 4 = 96$, worked example 1 with the two-datacentre host count.
   </details>

2. <!-- q: open id="765fedb8" -->
   Write the prepared form of the Suya lookup with two bound values, and name the consistency choice mechanism at the call site.

   <details><summary>Answer</summary>

   Model answer: prepare `SELECT ... WHERE vendor_id = ? AND dish_id = ?` once, execute with the two values bound, and pass the consistency level per execution, section 2. The injection-shaped value returns no row as data.
   </details>

3. <!-- q: exact id="0fcde703" answer="3" -->
   Six dishes backfilled at 2 per batch need how many batches?

   <details><summary>Answer</summary>

   3 batches: $\lceil 6 / 2 \rceil = 3$, worked example 3.
   </details>

4. <!-- q: open id="381274d9" -->
   A remodel's contract step is proposed in the same deploy as its expand. Judge the proposal in two sentences.

   <details><summary>Answer</summary>

   Model answer: refuse it. Contract waits for a later deploy after the rollback window, because dropping the old table in the expand deploy turns rollback into a restore, section 4.
   </details>

## Practice: budget, prepare, migrate once
<!-- bite: 8b7bcc97-9f25-408e-8423-f30635dbdaa7 -->

1. Write your deployment's driver budget: pool per host, hosts per datacentre, processes by kind, total connections, and the datacentre growth line.
2. Prepare the menu lookup and execute it three times with bound values: a real dish, a missing dish, and an injection-shaped string. Predict rows 1, 0 and 0 first; record actuals only from a live run.
3. On paper or live, run the claim race: two runners, one conditional version insert, exactly one application of a harmless numbered migration.
4. Plan the by-name remodel migration as numbered files: expand, backfill batches of 2, dual-write window, read switch, contract in a later deploy. Date the contract step separately.

**Done when** your sheet shows a three-way connection budget, parse counts 3 against 1, a claim race ending one-applied-true, and a migration plan whose contract step is not in the expand deploy.

## Before moving on
<!-- bite: db4e933f-2156-4428-8c9d-a43c00340e22 -->

You are ready to close the subject when you can, without looking:

- budget driver connections across hosts and copies;
- prepare once, bind always, choose consistency per statement;
- expand, backfill in batches, switch, and contract later, claiming each version once.

**Recap:** the backend spends [[databases/engines/cassandra/09-operating-it|lesson 09]]'s operating knowledge through driver pools counted at 48 modelled connections, prepared statements parsing once against three executions, and migrations choreographed honestly: 6 dishes backfilled in 3 batches of 2 under dual writes, one conditional claim winning version 003 among racing runners, and no transactional DDL promised where none exists. Your project so far is the complete Mama Put data layer, remodelled query-first: events, menu, orders and customers partitioned for their questions, queried, indexed, made consistent, stored, replicated, backed up, operated, and now driven from a backend's side of the wire.

**Previous:** [[databases/engines/cassandra/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the Cassandra subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for another engine where you design the table around the query, continue in [[databases/engines/dynamodb/index|DynamoDB]], or keep hot data in memory with [[databases/engines/redis/index|Redis]].

## Related
<!-- bite: ae971fd7-9182-4633-b50c-85652f8904ab -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Migrations discipline: [[databases/migrations-reference|Migrations reference]].
- Engines index: [[databases/engines/index|Database Engines]].

## About this lesson
<!-- bite: 2f4b2cf3-e037-4bc4-88ef-c42bd6cae101 -->

**Level:** Intermediate to advanced. Part of the Cassandra subject, closing it. Covers three-way driver connection budgets at 48 modelled connections, prepared statements with bound parameters and per-statement consistency, numbered migrations with a conditional version claim modelled at exactly one winner, and an expand-backfill-switch-contract remodel backfilling 6 dishes in 3 batches of 2. Folded in part from the former NoSQL reference section 5.7's client material, credited here; its ageing driver examples are not carried as current, and no client library, framework runner or `cqlsh` session was executed while writing. Every driver shape, consistency constant spelling and migration-tool claim is queued in the subject live-run list for confirmation on the pinned 5.0 stack, and every count is a Python model asserted in the diagram script. The subject's queries, consistency counts and storage accounting were modelled throughout and labelled as such; your live server is the final authority, checked with [[databases/engines/cassandra/01-installing-cassandra-and-connecting|lesson 01]]'s version and keyspace proof statements.
