---
id: e038d50b-bd0d-4487-a682-fe09cc480976
---

# Transactions and Concurrency

**A Neo4j transaction is a unit of Cypher statements that commits together or not at all: implicitly one statement at a time by default, or explicitly from `BEGIN` to `COMMIT` when the caller gathers several statements into one promise.**

## Before you start
<!-- bite: a675f4cc-444b-49cd-a6fc-b1d96870dc5c -->

You need:

- the indexes and unique constraint of [[databases/engines/neo4j/04-indexes|04 — Indexes]], whose concurrency job this lesson cashes in;
- the theory counterparts first: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] for together-or-not-at-all, and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for snapshots. This lesson teaches Neo4j's transaction shapes — implicit per-statement, explicit `BEGIN`…`COMMIT`, and `MERGE` — and links back instead of repeating ACID theory.

**After this lesson you will be able to:**

1. state the implicit transaction (every statement commits alone) and drive an explicit one in cypher-shell with `BEGIN`, `COMMIT` and `ROLLBACK`;
2. explain `MERGE` find-then-create semantics, including its duplicate-under-concurrency trap without a unique constraint;
3. write a guarded pattern (MATCH plus a required condition) so a portions take and its order pattern land together or not at all;
4. say what Neo4j's optimistic locking promises a losing transaction: a refusal to retry, not a silent overwrite.

**How to study it:** predict each landing count before reading it. Every transaction trace here — two-connection races included — is written-not-run and modelled in Python; the landing counts are the model's assertions, never quoted server replies.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What transactions in Neo4j are
<!-- bite: a0aec44d-6ec6-4941-934f-253a94cedff5 -->

Two tills place the same order at once, or one transaction creates an order and then thinks better of it — what does Neo4j undo, what does it refuse, and where does MERGE quietly duplicate? A rollback discards everything the transaction wrote, uncommitted work is invisible to other transactions, and conflicting concurrent writes to the same node surface as a locking refusal the caller retries — the optimistic shape: proceed assuming no rival, be refused honestly if one interfered. This is the ACID promise the host subject defines, kept by a graph engine whose conflicts are per-node rather than per-version-chain.

Two graph-native tools carry the lesson. **`MERGE`** is find-then-create fused into one clause: match the pattern if it exists, create it if not, with `ON CREATE` and `ON MATCH` hooks — an upsert whose race window (two transactions both finding nothing) [[databases/engines/neo4j/04-indexes|lesson 04]]'s unique constraint exists to close. And the **guarded write**: one statement whose `MATCH` and `WHERE` require the world to be a certain way (the dish still holds enough portions) before any `SET` or `CREATE` fires, making check-and-act a single pattern rather than a hopeful sequence.

## Think of it like this
<!-- bite: e5244b2e-78dc-4387-8226-97b1427699e9 -->

Think of an explicit transaction as filling in Mama Put's order form on a carbon-copy pad: several lines written while the pad is open, and nothing reaches the kitchen until the sheet is torn off whole at `COMMIT`. Tear it up instead (`ROLLBACK`) and the kitchen never saw any line. `MERGE` is the form's "find this customer's card or start a new one" box: handy, until two clerks both start a new card for the same new customer in the same minute — which is why the phone-number rule from [[databases/engines/neo4j/04-indexes|lesson 04]] is painted on that box.

**Where the picture stops working.** Paper corners do not lock each other. Neo4j transactions that touch the same node's properties conflict at commit and one is refused with a retryable error (written-not-run wording, queued live), rather than queuing politely behind the other. And a single statement's implicit transaction commits on its own success: a second statement's failure cannot recall the first, carbon pad or no. The worked examples count landings under exactly those rules.

## Where we stopped
<!-- bite: c22ccd96-76ec-4f19-b367-e2dfa34f869a -->

[[databases/engines/neo4j/04-indexes|Lesson 04]] ended with arrival structures declared and a unique constraint painted on `(Customer, phone)`. The seeded graph still holds 26 nodes and 23 relationships, untouched by writes. This lesson performs the subject's first real writes — an order placed, rolled back, raced and guarded — on that graph.

## Terms used in this lesson
<!-- bite: 1ece9bcd-19a3-46e7-b140-13f31bdec5ad -->

1. **Implicit transaction**: This is the one-statement transaction every lone Cypher statement runs in by default. It commits when the statement succeeds and rolls back when it fails.
2. **Explicit transaction**: This is a caller-bracketed transaction, `BEGIN` … statements … `COMMIT` (or `ROLLBACK`), grouping several statements into one all-or-nothing unit.
3. **MERGE**: This is the find-then-create clause: match the pattern if present, create it if absent, with `ON CREATE` and `ON MATCH` actions.
4. **Guarded write**: This is a single statement whose MATCH and WHERE require a condition before any SET or CREATE fires, such as portionsLeft covering a take.
5. **Optimistic locking**: This is proceeding without asking, then being refused at commit if a rival changed the same data meanwhile, and retrying from fresh reads.

## 1. Implicit transactions: one statement, one promise
<!-- bite: f3e9e885-4129-41c0-9a95-83996b9f8397 -->

Every standalone Cypher statement in the Browser or cypher-shell runs in its own transaction: succeed and it commits, fail and it rolls back its own partial writes. Two consecutive statements are two promises, not one — the second failing leaves the first landed. That is the right default for [[databases/engines/neo4j/03-querying|lesson 03]]'s reads and single writes, and the wrong tool the moment several writes must stand or fall together, which is the next section's whole reason for existing.

```cypher
CREATE (:Order {id: 9, status: 'pending', totalNaira: 4000})
```

One statement, one implicit commit: Order 9 exists afterward. Nothing here yet guards the customer, the dish line or the payment that should accompany it — each would be its own implicit promise, each separately fallible.

## 2. Explicit transactions in cypher-shell: BEGIN to COMMIT
<!-- bite: 6fb48591-b133-484f-b8d9-a2a54f9e927b -->

Bracket the statements and they become one promise. In cypher-shell the verbs are `BEGIN`, `COMMIT` and `ROLLBACK`, ended with semicolons like statements (written-not-run spellings for the 5.x shell, queued live):

```cypher
BEGIN
CREATE (:Order {id: 9, status: 'pending', totalNaira: 4000})
ROLLBACK
```

Between `BEGIN` and the closing verb, the transaction's writes are its own private draft: other connections see the seeded $8$ orders, not the draft $9$th. `ROLLBACK` tears the sheet up — Order count returns to $8$, nothing landed. Replace `ROLLBACK` with `COMMIT` and $9$ stands, with its accompanying writes if they were drafted inside the same bracket. Drivers expose the same bracket as `executeWrite`/`executeRead` work units ([[databases/engines/neo4j/10-from-a-backend|lesson 10]]); the shell's verbs are the same promise spelled for hands.

## 3. MERGE: find-then-create, and the race it opens
<!-- bite: 354376a9-9143-4555-9dbe-677ab009edae -->

`MERGE` fuses lookup and creation. `ON CREATE` fires only when a node was made; `ON MATCH` only when one was found:

```cypher
MERGE (c:Customer {phone: '08030000001'})
ON CREATE SET c.name = 'New customer'
ON MATCH SET c.lastSeen = datetime()
RETURN c
```

Single-threaded, this is a clean upsert: Ada's phone matches her seed node and the Customer count stays $5$. Concurrently, it is two-phase by nature: transaction A looks up, finds nothing, prepares to create; transaction B does the same against the same uncommitted nothing; both create. Two nodes, one phone — unless [[databases/engines/neo4j/04-indexes|lesson 04]]'s unique constraint stands on `(Customer, phone)`, in which case the second commit refuses and the loser retries into a match. The pattern is the lesson: `MERGE` is safe to trust exactly when a constraint owns its find key.

## 4. Guarded writes: the condition rides the pattern
<!-- bite: f1fae361-370d-4e2a-85ba-8dcb352ed11f -->

For the portions take, no multi-trip read-decide-write: one statement requires the dish to hold enough portions in its `MATCH`/`WHERE`, and only then decrements and creates the order pattern:

```cypher
MATCH (d:Dish {id: 4})
WHERE d.portionsLeft >= 3
SET d.portionsLeft = d.portionsLeft - 3
CREATE (c:Customer {id: 1})-[:PLACED]->(o:Order {id: 9, status: 'pending'})
CREATE (o)-[:CONTAINS {quantity: 3, priceNaira: 2000}]->(d)
RETURN o.id, d.portionsLeft
```

Suya platter starts at $11$ portions in the seed. The guard $11 \ge 3$ holds, so the decrement and both relationships land in one implicit transaction: portions $8$, order $9$ exists. Ask for $99$ portions and the `WHERE` matches no row: $0$ writes, portions still $11$ — check and act fused, no rival-till window between them. Two transactions racing the guard on the last portions meet optimistic locking at commit: one lands, the other is refused and retries against fresh portions.

## Worked example 1: the rolled-back order
<!-- bite: 2bb6a6ee-3420-4c62-ab43-ce896d2e8049 -->

**Formula.** Explicit draft then `ROLLBACK` lands $0$ of its writes: Order count after $=$ before $= 8$.

**Knowns:** seeded orders $8$. Inside `BEGIN`…`ROLLBACK`, one `CREATE (:Order {id: 9})` drafts a ninth order, invisible to others until commit.

**Want:** Order count after the rollback $= ?$

## Worked example 1 continued: the rolled-back order
<!-- bite: 6985e2a5-c9e6-4efc-9a29-85f6aaa3b6b0 -->

**Put in the values:** Draft inside the bracket: $8 + 1 = 9$ orders privately. `ROLLBACK` discards the draft whole — not "delete order 9 later", but never-committed:

$$\text{orders after} = \mathbf{8}$$

Nothing landed, no payment stub, no orphan relationship: rollback is the transaction's eraser, unlike [[databases/engines/neo4j/03-querying|lesson 03]]'s deletes which are new writes. Swap `ROLLBACK` for `COMMIT` and the same draft lands at $9$ — the bracket, not the statements, decides.

![A timeline shows BEGIN drafting order nine, rollback discarding it, and the order count staying at eight.](images/neo-05-explicit-transaction.svg)

## Worked example 2: two MERGEs, one new phone, no constraint
<!-- bite: d0369fdc-8c45-4ae4-bd9d-45a7dd90401b -->

**Formula.** Concurrent find-nothing-then-create twice $=$ two creations. Customer count $5 + 2 = 7$ in the model, where a constrained world lands $5 + 1 = 6$.

**Knowns:** a brand-new phone appears in two simultaneous transactions, each `MERGE (c:Customer {phone: …})`. No unique constraint in this branch of the model.

**Want:** landed Customer count without the constraint, and with it $= ?$

## Worked example 2 continued: two MERGEs, one new phone, no constraint
<!-- bite: 7aae9638-2854-40d0-97ee-4c3c1f2c97e8 -->

**Put in the values:** Both lookups run against the pre-commit graph: each finds $0$ nodes for the phone. Each therefore creates:

$$5 + 1 + 1 = \mathbf{7 \text{ Customers}}$$

Two nodes now answer to one phone, and every later phone lookup is ambiguous. With [[databases/engines/neo4j/04-indexes|lesson 04]]'s constraint live, the second commit refuses and its retry `MERGE`s into the first node:

$$5 + 1 = \mathbf{6}$$

One flow must first be made safe by the structure of [[databases/engines/neo4j/04-indexes|lesson 04]]; `MERGE` alone, however tidy its spelling, does not close its own race.

![Boxes show two concurrent MERGE transactions both creating a customer for one phone, modelled as seven customers without a constraint.](images/neo-05-merge-race.svg)

## Worked example 3: the guarded take, twice
<!-- bite: 9992bfc3-36c8-4416-9f91-7cc4292518b4 -->

**Formula.** Take lands iff $\text{portionsLeft} \ge \text{quantity}$ in the same statement. Suya: $11 \ge 3$ lands $11 - 3 = 8$; $11 \ge 99$ false lands $0$ writes.

**Knowns:** Suya platter `portionsLeft` $11$ in the seed. Attempt one takes $3$; attempt two (fresh seed state) takes $99$.

**Want:** portions after each attempt $= ?$

## Worked example 3 continued: the guarded take, twice
<!-- bite: f3836b53-8263-4339-86c7-4305f2ecc37e -->

**Put in the values:** Attempt one: guard $11 \ge 3$ holds. Decrement, create the order pattern, commit as one implicit transaction:

$$11 - 3 = \mathbf{8 \text{ portions left, order 9 landed}}$$

Attempt two from $11$: $11 \ge 99$ is false, the `MATCH` yields no row, and every following clause fires zero times:

$$\text{portions} = \mathbf{11}, \quad \text{writes} = \mathbf{0}$$

No oversell, no half-written order, no rival window — the guard and the deed are one pattern, which is the whole craft of this section.

![A table shows the guarded Suya take of three from eleven leaving eight portions while a take of ninety-nine is refused.](images/neo-05-guarded-take.svg)

## Worked example 4: MERGE finds Ada
<!-- bite: f6845add-67dc-4768-a1b9-880de78cbed0 -->

**Formula.** `MERGE` on an existing key $=$ match only: Customer count stays $5$, `ON MATCH` actions run, `ON CREATE` do not.

**Knowns:** Ada's seed phone `08030000001` exists. A `MERGE (c:Customer {phone: '08030000001'})` with both hooks attached runs.

**Want:** Customer count afterwards, and which hook ran $= ?$

## Worked example 4 continued: MERGE finds Ada
<!-- bite: 1243ac9a-6bcc-4dc3-9105-baa777827f3e -->

**Put in the values:** The lookup finds Ada's node: creation branch skipped, match branch taken.

$$\text{Customers} = \mathbf{5 \text{ (unchanged)}}$$

`ON MATCH SET` runs (her `lastSeen` refreshes in the shape of section 3); `ON CREATE SET` does not. Run the same `MERGE` tomorrow and the count is still $5$ — idempotence bought by the find, load-bearing only while the phone key stays unique, which is worked example 2's moral arriving from the friendly side.

![A table shows MERGE on Ada existing phone running the on-match branch with the customer count staying at five.](images/neo-05-merge-existing.svg)

## Common pitfalls
<!-- bite: 309bf62b-c8b8-4534-aa1c-28baeab06883 -->

1. **Expecting two statements to commit as one by default.** Implicit means per-statement. An order created in statement one and its payment in a failing statement two leave a landed order with no payment. Bracket with an explicit transaction ([[databases/engines/neo4j/10-from-a-backend|lesson 10]]'s `executeWrite`) when the writes must stand together.
2. **Trusting MERGE without owning its key.** Find-then-create races duplicate under concurrency (worked example 2). `MERGE` by phone is a promise only with [[databases/engines/neo4j/04-indexes|lesson 04]]'s unique constraint underneath it.
3. **Reading then writing across trips for portions.** Two tills read $5$, both pass a client-side check for $3$, portions land at $-1$. Guard inside one statement (worked example 3) or let optimistic refusal retry you.
4. **Treating a commit refusal as corruption.** A refused loser under optimistic locking is the design working: nothing partial landed. Retry from fresh reads; do not resend the stale write blindly.
5. **Using ROLLBACK as a delete strategy.** Rollback erases only uncommitted drafts. Against committed history it does nothing; [[databases/engines/neo4j/03-querying|lesson 03]]'s counted deletes are the tool there.
6. **Writing BEGIN in the Browser and panicking at its shape.** Explicit-transaction verbs in interactive tools are spelled per tool and queued live here; the promise (draft invisible, commit lands whole, rollback discards whole) is the portable part.

## Limits: where this lesson bends
<!-- bite: f19e99af-bb39-4710-a59e-5ac925b7a3ee -->

- **Conflicts refuse; they do not queue.** Optimistic locking means a losing transaction retries application-side. Hot-node contention (the last Suya portions at lunch rush) is a retry loop by design, not a lock queue.
- **MERGE is only as unique as its key.** Without a constraint, `MERGE` patterns on non-owned properties are duplication machines under concurrency. The model's $5$-to-$7$ duplication is the labelled warning.
- **Implicit transactions commit statement by statement.** Multi-statement atomicity must be asked for explicitly, in shell verbs or driver work units. The default is convenient precisely because it promises less.
- **No snapshots are quoted live here.** Isolation wording and conflict error names for the 5.x line are written-not-run and queued; the landing counts modelled here do not depend on their exact spelling.

## Check your understanding
<!-- bite: d92cc2a2-534b-45fa-b373-d4f3d343c9b3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1d29b565" -->
   A transaction drafts Order 9 between BEGIN and ROLLBACK. Afterwards the Order count models as…

   - [ ] 9, rollback only undoes payments
   - [x] 8, nothing landed
   - [ ] 10, the rollback adds a tombstone order
   - [ ] An error state needing repair

   <details><summary>Answer</summary>

   $\mathbf{8}$. Rollback discards the whole draft; committed counts never moved — worked example 1.
   </details>

2. <!-- q: mcq id="cb38644d" -->
   Two concurrent MERGEs create a customer for one new phone, with NO unique constraint. Customer count models as…

   - [ ] 6, MERGE deduplicates races
   - [x] 7, both creations land
   - [ ] 5, both roll back
   - [ ] 8, each MERGE also matches itself

   <details><summary>Answer</summary>

   $\mathbf{7}$: both find nothing pre-commit and both create. The constraint from [[databases/engines/neo4j/04-indexes|lesson 04]] is what lands $6$ instead — worked example 2.
   </details>

3. <!-- q: mcq id="43a7b742" -->
   Suya holds 11 portions. The guarded take of 3 models as…

   - [ ] Refused: guards only refuse
   - [x] Landing at 8 portions with the order pattern written
   - [ ] Landing at 11 with an order anyway
   - [ ] Landing at 14: guards add back

   <details><summary>Answer</summary>

   $11 - 3 = \mathbf{8}$, decrement and order pattern in one statement — worked example 3.
   </details>

4. <!-- q: mcq id="35d9a683" -->
   MERGE by Ada's existing phone runs which hook?

   - [ ] ON CREATE, every MERGE creates
   - [x] ON MATCH, and the Customer count stays 5
   - [ ] Both hooks at once
   - [ ] Neither: MERGE only reads

   <details><summary>Answer</summary>

   `ON MATCH` only; count stays $\mathbf{5}$ — worked example 4. Creation is the absent-pattern branch.
   </details>

5. <!-- q: mcq id="6d81c0e3" -->
   A losing transaction under optimistic locking is told, in effect…

   - [ ] Your writes were merged silently
   - [x] Retry from fresh reads; nothing of yours landed
   - [ ] Wait forever for the winner
   - [ ] Restart the whole server

   <details><summary>Answer</summary>

   Refused and retryable: nothing partial landed. Re-read, re-decide, re-run — section 4.
   </details>

## Check your understanding: worked problems
<!-- bite: abf89f5e-91f4-4b5d-af45-f9110f079e81 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="a4dbfc26" answer="13" -->
   A dish holds 17 portions. A guarded take of 4 (portionsLeft >= 4 required) runs. How many portions remain?

   <details><summary>Answer</summary>

   13. $17 \ge 4$ holds, so $17 - 4 = \mathbf{13}$ remains — worked example 3 with fresh numbers.
   </details>

2. <!-- q: exact id="55369656" answer="0" -->
   The same dish holds 17 portions. A guarded take requiring portionsLeft >= 30 runs. How many writes land?

   <details><summary>Answer</summary>

   0. $17 < 30$, the guard matches no row, and $\mathbf{0}$ writes fire, portions still $17$ — worked example 3's refusal branch.
   </details>

3. <!-- q: open id="9e184218" -->
   A team MERGEs customers by email with no unique constraint and reports duplicate customer nodes after a launch day. Explain the mechanism and name the [[databases/engines/neo4j/04-indexes|lesson 04]] fix.

   <details><summary>Answer</summary>

   Model answer: concurrent transactions each found no email node and each created one ($5 \to 7$ shape, worked example 2). Fix: declare the unique constraint on `(Customer, phone)`-style key (here email) so the second commit refuses and retries into a match — [[databases/engines/neo4j/04-indexes|lesson 04]] section 3.
   </details>

4. <!-- q: open id="d0fce9b4" -->
   An explicit transaction creates an order and a payment, then rolls back. State the order and payment counts afterwards from the seeded 8 and 7.

   <details><summary>Answer</summary>

   Model answer: orders $\mathbf{8}$, payments $\mathbf{7}$ — rollback discards the whole draft, worked example 1. (Committing would have landed $9$ and $8$.)
   </details>

## Practice: draft, race, guard
<!-- bite: 0ec9fd00-0aa9-4143-aec2-00c94ea67367 -->

1. In cypher-shell, `BEGIN`, draft Order 9, `ROLLBACK`; confirm the Order count models back at $8$.
2. Walk the MERGE race on paper for a new phone: both find nothing, both create ($5 \to 7$ modelled), then repeat with the constraint telling the loser's story ($5 \to 6$).
3. Run the guarded Suya take for $3$ (model: $11 \to 8$ portions, order pattern landed) and for $99$ (model: $0$ writes, $11$ kept).
4. `MERGE` Ada by phone with both hooks attached; confirm the Customer count stays $5$ and only the match branch fired.

**Done when** the rollback leaves 8 orders, the unconstrained race duplicates to 7 customers in the model while the constrained story lands 6, the guarded take moves Suya from 11 to 8 and refuses 99 with zero writes, and MERGE on Ada leaves 5 customers untouched.

## Before moving on
<!-- bite: 1d26178b-862e-42ed-aa2a-a8b516e32696 -->

You are ready for the next note when you can, without looking:

- bracket a multi-statement write and say what rollback erases;
- recite MERGE's race and the constraint that closes it;
- fuse a check and its deed into one guarded statement.

**Recap:** One statement is one implicit promise; `BEGIN`…`COMMIT`/`ROLLBACK` gathers several into one (Order 9 drafted and discarded leaves $8$). `MERGE` upserts single-threaded and duplicates under concurrency without a unique key ($5 \to 7$ modelled, $5 \to 6$ constrained). Guarded writes fuse the check into the pattern: Suya $11$, take $3$ lands at $8$, take $99$ lands nothing.

**Previous:** [[databases/engines/neo4j/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/neo4j/06-how-it-stores-data|06 — How It Stores Data]]. Correctness in hand, the graph's own storage: native records, chained adjacency and the page cache that fronts them.

## Related
<!-- bite: 644be406-b6cc-4192-932c-2fee3a3b3460 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- Guarded writes in SQL dress: [[databases/engines/postgresql/05-transactions-and-concurrency|PostgreSQL 05 — Transactions and Concurrency]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: 9905ce68-0baa-4b50-9604-b88ef22ca6ed -->

**Level:** Intermediate. Part of the Neo4j subject. Covers implicit per-statement transactions, explicit `BEGIN`…`COMMIT`/`ROLLBACK` in cypher-shell, `MERGE` semantics with `ON CREATE`/`ON MATCH` and its duplicate-under-concurrency trap (modelled $5 \to 7$ customers without [[databases/engines/neo4j/04-indexes|lesson 04]]'s unique constraint, $5 \to 6$ with it), optimistic-locking refusals, and guarded writes for the portions take in graph terms (Suya $11$, take $3$ to $8$, take $99$ refused). Folded from the former NoSQL reference §6.3 `MERGE` patterns, adapted to Mama Put's portions problem and credited here in plain text rather than copied. **Written-not-run:** no `neo4j:5` image was present locally and nothing was pulled, so shell verbs, conflict wording and both traces are written shapes; landing counts are asserted by the Python model in `scripts/diagrams/db_engines_neo4j.py` and queued for the first live two-connection run.
