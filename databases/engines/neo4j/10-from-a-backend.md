---
id: 67c5f3d0-6f79-4751-8ab4-e10401bf2da2
---

# From a Backend

**Using Neo4j from a backend is sending the same Cypher through the official driver's sessions — pooled Bolt connections, read and write work units, parameters travelling beside the text — while every correctness property stays exactly where [[databases/engines/neo4j/03-querying|lesson 03]] to [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]] put it.**

## Before you start
<!-- bite: 8632bacf-fa9f-4c19-aa52-659d2a80d460 -->

You need:

- the operating panel of [[databases/engines/neo4j/09-operating-it|09 — Operating It]];
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for connection discipline in the large. This lesson is the Neo4j-facing side of backend work: the driver's session shapes, `executeRead` and `executeWrite`, parameterised Cypher and record mapping — with the reference material's older driver spelling corrected in-lesson.

**After this lesson you will be able to:**

1. open a driver, take a session, and run reads with `executeRead` and writes with `executeWrite` (current shapes, labelled);
2. adapt the reference `followUser` write into a Mama Put `PLACED`/`CONTAINS` order write, parameterised throughout;
3. map result records to plain values, keeping zero rows (Musa, Ngozi) visible where the business needs them;
4. budget pools from the backend side against [[databases/engines/neo4j/09-operating-it|lesson 09]]'s server ceiling, copies multiplied, workers and sessions counted.

**How to study it:** driver spellings below follow the current `neo4j-driver` JavaScript shapes and are labelled written-not-run, queued live. Every count underneath them (orders $8 \to 9$, five customer records summing to $21900$, $250$ connections claimed) is asserted by the Python model, not by a driver run.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What using Neo4j from a backend is
<!-- bite: 1c6599f0-517b-42aa-89e1-e47541cb64bd -->

The shell commands were honest, so what changes when application code — pooled sessions, parameterised Cypher and retries — is the thing knocking on Bolt? The driver adds courtesy, not guarantees: a pool so connections are reused, `executeRead` for read work units and `executeWrite` for transactional writes with caller-visible retries on conflict, and result records you map by alias. It cannot make a scan a seek ([[databases/engines/neo4j/04-indexes|lesson 04]]'s index does), cannot make an unguarded `MERGE` race-safe (the unique constraint does), and cannot invent the cancelled filter you forgot in `WHERE`.

**Reference correction, stated in-lesson as required:** the folded reference's Node section teaches `session.writeTransaction(tx => tx.run(...))`. That is the older driver shape. Current `neo4j-driver` teaches **`session.executeWrite(...)`** (and `executeRead(...)` for reads), where the work function receives a transaction and must return its promise of results — the shape this lesson writes, with the older spelling named once as superseded and queued live. (Python's driver spells the same pair snake-case, `execute_write`/`execute_read`; modelled, likewise queued.)

## Think of it like this
<!-- bite: 9e64c53d-8ff3-4f29-b337-95473ad005f0 -->

Think of each application copy as a waiter with a small tray of order pads (its session pool). The kitchen (Neo4j) serves pads over the Bolt hatch, one pad at a time per waiter. `executeWrite` is handing over one pad with the whole order-cluster written on it — customer, order slip, dish line — to be stamped together or not at all; `executeRead` is a pad for questions only, no stamps allowed. Parameters are the values written in the pad's blank boxes rather than sung from memory, so a customer's name can never be misheard as an instruction to the kitchen.

**Where the picture stops working.** Trays do not change kitchen rules. A pad with five figures glued into its sentences can still shout a wrong order (string-built Cypher, worked example 4), a rushed pad still reads yesterday's board if routing says so ([[databases/engines/neo4j/07-replication-and-scaling|lesson 07]], Enterprise), and no tray size creates the index the kitchen never kept. The worked examples price the courtesy — trips, records, claimed connections — and leave the rules where the server put them.

## Where we stopped
<!-- bite: 278314a8-7e97-4d28-b4ef-5f169caadfde -->

[[databases/engines/neo4j/09-operating-it|Lesson 09]] ended with the server panel read in model: plans at $6$-against-$1$, cache at $750$ of $1000$, $250$ connections claimed of a stated $1000$. This closing lesson connects that panel to the code that has been knocking since [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]], driver spellings named and queued, counts modelled.

## Terms used in this lesson
<!-- bite: 80bb9713-c2e1-4cdc-853f-f0e0dde36648 -->

1. **Driver**: This is the official client library speaking Bolt for your code, such as the JavaScript `neo4j-driver` package used for this lesson's shapes.
2. **Session**: This is one logical conversation borrowed from the driver's pool, carrying causal bookmarks between its queries, closed when returned to the pool.
3. **executeRead**: This is the read work-unit shape: a function receiving a read transaction, returning its results promise. Current spelling, labelled written-not-run.
4. **executeWrite**: This is the write work-unit shape: a function receiving a write transaction whose statements commit together. It replaces the older writeTransaction spelling.
5. **Parameter**: This is a named value travelling beside the Cypher text, written `$dishId` in the query and supplied in the parameters object, never glued into the text.

## 1. The driver and its sessions: courtesy, not guarantees
<!-- bite: 24eaf096-5d3a-4d40-b0db-7c2ff525b9de -->

Create one driver per process, borrow sessions per unit of work, close every session (shapes written-not-run, JavaScript `neo4j-driver`):

```typescript
import neo4j from 'neo4j-driver';

const driver = neo4j.driver(
  'bolt://localhost:7687',
  neo4j.auth.basic('neo4j', process.env.NEO4J_PASSWORD),
  { maxConnectionPoolSize: 50 }
);

const session = driver.session({ database: 'neo4j' });
try {
  const dishes = await session.executeRead(async (tx) => {
    const result = await tx.run(
      'MATCH (d:Dish) RETURN d.name AS name ORDER BY d.name',
      {}
    );
    return result.records.map((r) => r.get('name'));
  });
} finally {
  await session.close();
}
```

The pool is per process: copies multiply it against [[databases/engines/neo4j/09-operating-it|lesson 09]]'s ceiling, which section 4 budgets. `executeRead`'s transaction cannot write; the server side of that promise is the driver's routing courtesy, the honesty underneath unchanged from cypher-shell.

## 2. executeWrite: the followUser pattern, adapted and corrected
<!-- bite: 2ee9e70f-4ef3-4b20-8246-8750f2a913f9 -->

The reference moves a relationship write into one transaction: match both ends by id, `MERGE` the relationship, stamp its creation time on the create branch. Adapted to Mama Put, the people become a customer and a dish, and the followed relationship becomes a placed, contained order — one new Order node with its two relationships, all parameters, in the current `executeWrite` spelling (the reference's `session.writeTransaction` is the older shape this corrects):

```typescript
await session.executeWrite(async (tx) => {
  await tx.run(
    `MATCH (c:Customer {id: $customerId}), (d:Dish {id: $dishId})
     CREATE (o:Order {id: $orderId, status: 'pending', totalNaira: $totalNaira})
     CREATE (c)-[:PLACED {placedAt: datetime()}]->(o)
             -[:CONTAINS {quantity: $quantity, priceNaira: $priceNaira}]->(d)
     RETURN o.id AS orderId`,
    { customerId: 1, dishId: 1, orderId: 9, quantity: 2, priceNaira: 1500, totalNaira: 3000 }
  );
});
```

Modelled landing: Order nodes $8 \to 9$, `PLACED` $8 \to 9$, `CONTAINS` $8 \to 9$ — one pad, stamped together or, on conflict or error, not at all ([[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s promise, driver-clothed). Guarded portions ([[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]) compose inside the same work unit: match the dish with its `WHERE portionsLeft >= $quantity` before creating.

## 3. Records in, values out: mapping without losing zeros
<!-- bite: c6550408-cb59-43bd-9fdf-3c848aee8d0b -->

A result is records; each record answers by the alias you `RETURN`ed. Mapping is spelling the columns once and letting rows become plain objects:

```typescript
const rows = await session.executeRead(async (tx) => {
  const result = await tx.run(
    `MATCH (c:Customer)
     OPTIONAL MATCH (c)-[:PLACED]->(o:Order)
     WHERE o.status <> 'cancelled'
     RETURN c.name AS customer,
            sum(o.totalNaira) AS takings
     ORDER BY takings DESC`
  );
  return result.records.map((r) => ({
    customer: r.get('customer'),
    takings: r.get('takings'),
  }));
});
```

`OPTIONAL MATCH` keeps Musa (cancelled only) and Ngozi (no orders) as $0$-takings rows — five records whose values sum to the canonical $21900$, worked example 3. Record mapping is where backends quietly lose zeros by reaching for inner patterns; the alias list is the contract, checked against the model's five rows.

## 4. Pools against the ceiling, from the code side
<!-- bite: a1087573-cb0d-4620-ad6a-35ad180f5770 -->

[[databases/engines/neo4j/09-operating-it|Lesson 09]] budgeted the server side; the backend side names the claimants the same way: copies times their driver pool size, plus workers with pools of their own, against the stated ceiling. The modelled shape shared with worked example 1: $4$ copies at pool $50$ plus a worker at $50$ claim $250$ of a stated $1000$.

Two code-side disciplines keep the sum honest. Sessions are borrowed and always closed (`finally`, section 1) — a leaked session is a leaked connection the ceiling still counts. And `executeWrite` retries on transaction conflicts are the caller's business ([[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]): the driver's work unit makes retrying *possible* cleanly; deciding what a fresh read should change remains application logic, written where the portions guard lives.

## Worked example 1: the backend's connection claim
<!-- bite: b228d069-b7c9-4e3c-a413-239fbf3d63d5 -->

**Formula.** Claimed $=$ copies $\times$ pool $+$ worker pool $= 4 \times 50 + 50$; headroom $=$ stated ceiling $-$ claimed.

**Knowns:** stated server ceiling $1000$ ([[databases/engines/neo4j/09-operating-it|lesson 09]]). Modelled backend: $4$ copies pooling $50$, $1$ worker pooling $50$. Driver shapes written-not-run.

**Want:** claimed and headroom $= ?$

## Worked example 1 continued: the backend's connection claim
<!-- bite: 6f412d9c-0c0b-46a8-8993-47d783263ecc -->

**Put in the values:** Claimed:

$$4 \times 50 + 50 = 200 + 50 = \mathbf{250}$$

Headroom:

$$1000 - 250 = \mathbf{750}$$

$250$ connections claimed, $750$ spare — against the *stated* ceiling, with the live queue carrying real pool behaviour (checkout waits, bookmark routing counts) on the installed driver. The discipline priced here is [[databases/engines/neo4j/09-operating-it|lesson 09]]'s sum from the code's side: pools are per process and multiply per copy, so the budget is written before the copies are, sessions closed in `finally` without exception.

![Bars show a modelled backend claiming 250 connections against a stated limit of 1000 with 750 headroom.](images/neo-10-pool-budget.svg)

## Worked example 2: one order, written whole
<!-- bite: fbb9ef0e-f929-47a4-9697-3462eed8c3bb -->

**Formula.** One `executeWrite` (section 2) lands: Order $+1$, `PLACED` $+1$, `CONTAINS` $+1$. From seed counts $8, 8, 8$ to $9, 9, 9$.

**Knowns:** the adapted followUser shape: MATCH customer 1 and dish 1 by `$customerId`/`$dishId`, CREATE order $9$ (quantity $2$ at $1500$, total $3000$) with both relationships. Modelled, not run.

**Want:** the three landing counts $= ?$

## Worked example 2 continued: one order, written whole
<!-- bite: 50ff84a5-626f-4227-8d0d-6b76316d7f9a -->

**Put in the values:** Count each kind before and after the single work unit:

$$\text{Orders: } 8 \to \mathbf{9}, \qquad \text{PLACED: } 8 \to \mathbf{9}, \qquad \text{CONTAINS: } 8 \to \mathbf{9}$$

All three moves happen inside one `executeWrite`: if the dish guard or a rival's commit refuses the transaction, the pad lands $0$ of the three ([[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]). That atomic landing — not the tally — is what the backend buys over [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]]'s statement-at-a-time shell. The older `writeTransaction` spelling would have promised the same landing in its day; this subject writes the current `executeWrite` and labels the correction, per section 2.

![A flow shows a parameterised executeWrite matching customer and dish then creating order nine with PLACED and CONTAINS links.](images/neo-10-write-pattern.svg)

## Worked example 3: five records, zeros kept
<!-- bite: 1e1cf3e7-6aeb-417f-93de-9f2ecc2616a1 -->

**Formula.** Per-customer live takings (OPTIONAL MATCH): Chioma $8800$, Ada $8600$, Tunde $4500$, Musa $0$, Ngozi $0$; sum rebuilds $21900$.

**Knowns:** seeded live orders grouped by customer in section 3's shape; cancelled order excluded by its `WHERE`. Modelled mapping of five records.

**Want:** the five values and their sum $= ?$

## Worked example 3 continued: five records, zeros kept
<!-- bite: 767865f9-9f3e-4ec9-9d6d-024389a72c34 -->

**Put in the values:** Map each record by its aliases (`customer`, `takings`) and add the column:

$$8800 + 8600 = 17400$$
$$17400 + 4500 = 21900$$
$$21900 + 0 + 0 = \mathbf{21900}$$

Five rows, two of them $\mathbf{0}$ — Musa, whose only order was cancelled, and Ngozi, who placed none. An inner `MATCH` would have returned $3$ rows and a sum that still read $21900$, hiding exactly the customers the evening report must show. Zero-keeping is a mapping decision, taken in the pattern, visible in the records.

![A table maps five per-customer records with takings 8800, 8600, 4500 and two zeros summing to 21900.](images/neo-10-record-mapping.svg)

## Worked example 4: parameters beside the text, never inside it
<!-- bite: da745ac3-ab58-4a6e-a341-e179f3ba0fdc -->

**Formula.** Parameterised query carries its values in the parameters object: $2$ named values (`$customerId`, `$dishId`) travel beside one fixed Cypher text; a string-built twin carries $0$ parameters and glued values.

**Knowns:** section 2's write shape against its string-built cousin, which splices the same two ids into the text by concatenation. Both modelled; neither run.

**Want:** the parameter counts, and the reuse verdict $= ?$

## Worked example 4 continued: parameters beside the text, never inside it
<!-- bite: 0daf29a6-0200-44a3-82a1-855290289f82 -->

**Put in the values:** Parameterised: text contains `$customerId` and `$dishId`; the object carries $\{1, 1\}$.

$$\text{parameters} = \mathbf{2}, \quad \text{text reusable for every id pair}$$

String-built: the two values are inside the text itself.

$$\text{parameters} = \mathbf{0}, \quad \text{new text per call, injection-shaped risk}$$

The count difference is the safety difference: fixed text is cacheable, reviewable and incapable of turning a name like a' string into syntax. Every value in this subject's backend shapes travels as a parameter — the sentence lesson 10 exists to leave behind.

![Boxes contrast a string-built query with zero parameters against a parameterised query carrying values beside fixed text.](images/neo-10-parameterised.svg)

## Common pitfalls
<!-- bite: cae90ff4-e6bc-4d3b-ac1a-1df08b03456f -->

1. **Carrying the older writeTransaction spelling into new code.** The reference's `session.writeTransaction` is superseded by `executeWrite`/`executeRead` in current drivers (section 2's correction). Both may be found in old code; new backend work writes the current pair and labels the difference.
2. **Building Cypher by string concatenation.** Glued values carry $0$ parameters and every call is new, unsafe text (worked example 4). Parameters beside fixed text, always.
3. **Leaking sessions on the error path.** A session not closed in `finally` keeps its pooled connection claimed against [[databases/engines/neo4j/09-operating-it|lesson 09]]'s ceiling. The pool sum assumes disciplined borrowing.
4. **Sizing pools by copy, forgetting copies.** One copy's pool of $50$ is innocent; twelve copies claim $600$ before workers (worked example 1's multiplication at scale). Budget the product.
5. **Losing zero rows in record mapping.** Inner patterns drop Musa and Ngozi silently (worked example 3). Where the business needs zeros, `OPTIONAL MATCH` and check the record count is $5$.
6. **Expecting executeWrite to decide for you.** The work unit makes conflicts retryable, not decided. Re-read portions, re-apply the guard ([[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]), then retry — the logic is yours, the landing is atomic.

## Limits: where this lesson bends
<!-- bite: 05a8085a-8508-403f-ad60-64c0e54d8b53 -->

- **No driver was run for this subject.** Session, `executeRead`/`executeWrite` and record shapes follow the current `neo4j-driver` JavaScript spellings (Python snake-case noted), labelled written-not-run and queued for the first live backend run: pool waiting behaviour, exact retry counts and bookmark threading are that run's to confirm.
- **The reference's driver example is corrected, not carried.** §6.5's `writeTransaction` and its `followUser` transaction are taught as adapted history; the `PLACED`/`CONTAINS` write here uses `executeWrite` with the correction stated in-lesson.
- **Connection ceilings are stated models.** $1000$ here is the teaching ceiling priced against in [[databases/engines/neo4j/09-operating-it|lesson 09]]–[[databases/engines/neo4j/10-from-a-backend|lesson 10]], not a driver default claimed from observation. Read your server's limit and your driver's pool defaults live.
- **Enterprise routing is bookmark-shaped honesty.** Causal bookmarks ([[databases/engines/neo4j/07-replication-and-scaling|lesson 07]]) thread through sessions only if application code carries them between requests. Single-server Community runs need no threading; cluster backends must not drop the token.

## Check your understanding
<!-- bite: 6c52bd04-ec40-4950-9464-422479564a5c -->

Try each one before you open the answer.

1. <!-- q: mcq id="cdcafab3" -->
   The current driver spelling this lesson teaches for a transactional write work unit is…

   - [ ] session.writeTransaction (the reference spelling)
   - [x] session.executeWrite
   - [ ] tx.commitWrite
   - [ ] driver.write(Cypher)

   <details><summary>Answer</summary>

   `executeWrite`, correcting the reference's older `writeTransaction` in-lesson (section 2). Reads take `executeRead`.
   </details>

2. <!-- q: mcq id="eb7c0707" -->
   The modelled backend claim (4 copies pooling 50 + worker 50) against a stated 1000 ceiling is…

   - [ ] 200 claimed, 800 spare
   - [x] 250 claimed, 750 spare
   - [ ] 450 claimed, 550 spare
   - [ ] 1000 claimed, 0 spare

   <details><summary>Answer</summary>

   $4 \times 50 + 50 = \mathbf{250}$; headroom $\mathbf{750}$ — worked example 1.
   </details>

3. <!-- q: mcq id="5d64e201" -->
   One parameterised executeWrite creating Order 9 lands, in the model…

   - [ ] Orders 9, PLACED 8, CONTAINS 9
   - [x] Orders, PLACED and CONTAINS each 8 to 9
   - [ ] Only the relationships, nodes are implicit
   - [ ] Nothing until a second statement commits it

   <details><summary>Answer</summary>

   Each kind $8 \to \mathbf{9}$ in the one work unit — worked example 2. Atomic landing is the purchase.
   </details>

4. <!-- q: mcq id="086acd50" -->
   The per-customer record mapping (OPTIONAL MATCH) returns how many rows, summing to…

   - [ ] 3 rows summing to 23400
   - [ ] 3 rows summing to 21900
   - [x] 5 rows summing to 21900, two zeros kept
   - [ ] 5 rows summing to 23400

   <details><summary>Answer</summary>

   $\mathbf{5}$ rows (Chioma $8800$, Ada $8600$, Tunde $4500$, Musa $0$, Ngozi $0$) summing to $\mathbf{21900}$ — worked example 3.
   </details>

5. <!-- q: mcq id="04032dd1" -->
   A string-built query carrying two ids glued into its text has how many parameters?

   - [ ] 2, the glued ids count
   - [x] 0: values inside the text are not parameters
   - [ ] 1, the query itself
   - [ ] As many as the text is long

   <details><summary>Answer</summary>

   $\mathbf{0}$ parameters — the safety gap worked example 4 counts. Parameters travel beside fixed text.
   </details>

## Check your understanding: worked problems
<!-- bite: 3f505cc2-1b85-4629-a8b4-9edfb74df9a6 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="b0c9ee0a" answer="175" -->
   Six app copies pool 25 connections each and one worker pools 25. Against a stated ceiling of 1000, how many connections do they claim?

   <details><summary>Answer</summary>

   175. $6 \times 25 + 25 = 150 + 25 = \mathbf{175}$; headroom $1000 - 175 = 825$ — worked example 1 at fresh sizes.
   </details>

2. <!-- q: exact id="d198c078" answer="2" -->
   A parameterised order write names $customerId and $dishId in its Cypher text. How many named parameters does the query carry?

   <details><summary>Answer</summary>

   2. The two $-named values travel in the parameters object beside fixed text — worked example 4.
   </details>

3. <!-- q: open id="7ab5d78b" -->
   Adapt the reference followUser pattern to Mama Put in words: what is matched, what is created, and in which driver shape?

   <details><summary>Answer</summary>

   Model answer: match the Customer and Dish by `$customerId`/`$dishId`, create the Order node with `PLACED` and `CONTAINS` relationships carrying their properties, all inside `session.executeWrite` (correcting `writeTransaction`) — landing orders/PLACED/CONTAINS $8 \to 9$ each, worked example 2.
   </details>

4. <!-- q: open id="1dc1411d" -->
   A backend report built with an inner MATCH shows three customers and a correct-looking 21900 total. What is wrong, and what pattern fixes it?

   <details><summary>Answer</summary>

   Model answer: the inner pattern dropped Musa (cancelled only) and Ngozi (no orders) — $3$ rows instead of $5$, worked example 3. Fix: `OPTIONAL MATCH` the placing pattern so both survive at $0$, and assert the record count is $5$.
   </details>

## Practice: write the backend shapes on paper
<!-- bite: 1d037e43-305c-47a4-84e7-a66c6bd1d540 -->

1. Write the driver-and-session skeleton with `executeRead` for the six-dish read, every session closed in `finally`.
2. Write the `executeWrite` order pattern with parameters only; count its named parameters and predict the $8 \to 9$ triple landing.
3. Map the five per-customer records by alias and add the column back to $21900$ before trusting any screen.
4. Budget your own copies, pools and workers against your stated ceiling; write the sum where a scaling change will see it.

**Done when** the session skeleton closes what it borrows, the parameterised write lands orders, PLACED and CONTAINS at nine each in the model, five records map with two zeros summing to 21900, and the pool claim totals 250 against the stated 1000.

## Before moving on
<!-- bite: 643acd2a-e8c0-4259-a0eb-234b684c7423 -->

You are ready for the next note when you can, without looking:

- borrow, use and close a session without leaking the pool;
- write a transaction with `executeWrite` and parameters, correcting the older spelling unprompted;
- map records keeping zero rows, and budget pools per copy.

**Recap:** The driver pools Bolt sessions; `executeRead` asks and `executeWrite` lands work units whole (Order $9$ with its `PLACED` and `CONTAINS`, $8 \to 9$ each); parameters travel beside fixed text never inside it; records map by alias with zeros kept ($5$ rows, $21900$); and pools multiply per copy against one ceiling ($250$ claimed, $750$ spare, modelled). Server rules unchanged — the backend simply knocks politely, in the current spelling.

**Previous:** [[databases/engines/neo4j/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the Neo4j subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the same data layer in rows, continue in [[databases/engines/postgresql/index|PostgreSQL]].

## Related
<!-- bite: 2f85fdaf-49bc-4bca-8806-658dbca2a1a9 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], spent from the client side here.
- Clusters these sessions would route through: [[databases/engines/neo4j/07-replication-and-scaling|07 — Replication and Scaling]] (Enterprise, modelled).
- System of the same record in tables: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: 061441e2-4bf2-42f4-aac3-961c434ca818 -->

**Level:** Intermediate. Part of the Neo4j subject, closing it. Covers `neo4j-driver` session shapes with `executeRead`/`executeWrite`, parameterised Cypher throughout, result-record mapping with zero rows kept (five records summing to 21900), and backend pool budgeting against the stated server ceiling (250 claimed of 1000). Folded from the former NoSQL reference §6.5 (Node driver session and the `followUser` write pattern), adapted to a Mama Put `PLACED`/`CONTAINS` order write and credited here in plain text rather than copied — **with the ageing-shape correction stated in-lesson:** §6.5's `session.writeTransaction` is the older driver shape; current `neo4j-driver` teaches `executeWrite`/`executeRead`, which this lesson writes. **Written-not-run:** no `neo4j:5` image was present locally and nothing was pulled or installed, so every driver shape is written-not-run and queued live; landing counts, record sums and pool arithmetic are asserted by the Python model in `scripts/diagrams/db_engines_neo4j.py`.
