---
id: 31f81a0c-84ae-4710-a0f8-37acd5347f2e
---

# How It Stores Data

**Storing data in Neo4j is keeping fixed-size records for nodes, relationships, properties and labels in separate store files, with each node record chained directly to its relationship records — the layout the engine calls index-free adjacency.**

## Before you start
<!-- bite: 56febfc6-ad4b-4c97-82bf-04629d8f8732 -->

You need:

- the transaction shapes of [[databases/engines/neo4j/05-transactions-and-concurrency|05 — Transactions and Concurrency]];
- the theory counterpart first: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] owns pages, records and caches as ideas. This lesson teaches Neo4j's native graph store — record families, chained relationships and the page cache — and links back instead of repeating page theory.

**After this lesson you will be able to:**

1. explain index-free adjacency honestly: relationship records chained from the node record, no join reassembly;
2. count records a traversal touches (Ada to her dishes: $6$) against scanning every relationship ($23$);
3. name the store-file family by record kind as documented shapes, and the page cache's hit/miss arithmetic;
4. say where the storage story bends: degrees, groups and property chains, not magic.

**How to study it:** predict every touched count before reading it. The record layout and file names here are documented shapes, written-not-run; touched counts and cache arithmetic are modelled in Python over the seeded graph.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What storing data in Neo4j is
<!-- bite: b87e1107-b414-4237-9b8e-28746ca0e5b6 -->

Ada's three orders are found without scanning the graph — what records on disk does a traversal actually follow, and what memory stands in front of them? A node record names its first relationship; each relationship record names its two endpoint nodes and the next relationship in each endpoint's chain. Walking from Ada therefore reads Ada, her first `PLACED` record, that order, its `CONTAINS` record, the dish — never a search across the relationship store. A memory-resident **page cache** stands in front of the files, so the records a workload keeps touching answer from memory and only cold pages reach disk.

This is the physical answer under [[databases/engines/neo4j/03-querying|lesson 03]] and [[databases/engines/neo4j/04-indexes|lesson 04]]'s speed claims, stated at the honesty level this subject keeps: the chaining and the store-file family are the documented Neo4j shapes (written-not-run listings, queued live), while every count below — out-degree $3$, records touched $6$, relationships scanned avoided $23$ — is computed from the seeded graph in the diagram script's model. Index-free adjacency is a layout, not a benchmark promise; high-degree nodes and property chains bend it, and the limits section says how.

## Think of it like this
<!-- bite: 8be58173-46a8-4414-9c3a-2450040f8c12 -->

Think of each node record as a bead with a string threaded through it: Ada's bead holds the end of a string whose links are her `PLACED` records, each link tied to an order bead, whose own string leads by `CONTAINS` links to dish beads. Following Ada's string to Jollof touches exactly the beads and links on that route. Nobody lists every string in the shop to find one route; the thread from the starting bead is the index, built into the furniture by the first write.

**Where the picture stops working.** Real strings are followed by eyes, at one speed, with no memory limit. Neo4j's chains are disk records fetched through the page cache — fast when cached, disk-bound when not — and a bead with a thousand strings (a hub customer, a popular dish) makes following one route touch correspondingly more links. The worked examples count links touched and cache behaviour separately, because conflating "no scan" with "no cost" is the misunderstanding this lesson retires.

## Where we stopped
<!-- bite: b5887083-4566-4f48-9e04-d3f6bcbdba40 -->

[[databases/engines/neo4j/05-transactions-and-concurrency|Lesson 05]] ended with writes landing correctly: guarded takes, rolled-back drafts, raced MERGEs — all logical. This lesson goes under the graph the seeded 26 nodes and 23 relationships sit on, and counts what a traversal physically follows there.

## Terms used in this lesson
<!-- bite: e6762351-6b32-413c-a90c-f6000adc5ecd -->

1. **Record store**: This is one store file family member holding one kind of fixed-size record, such as the node store or the relationship store, named in section 2.
2. **Index-free adjacency**: This is the chaining layout: node records point to their relationship records, which point onward, so neighbours are reached without scanning or joining.
3. **Relationship chain**: This is the linked sequence of relationship records hanging from one node — Ada's three PLACED records are a chain of length three.
4. **Page cache**: This is main memory holding recently used store pages, so repeated record access answers without disk reads. Misses load pages; hits do not.
5. **Degree**: This is a node's relationship count in a stated direction or type, such as Ada's PLACED out-degree of three.

## 1. Index-free adjacency, stated without the marketing
<!-- bite: 666d87a0-0ccb-49e5-acf2-5908790bbd02 -->

Relational storage keeps the connection as a value inside a row (a foreign key) and reassembles neighbours by matching values at query time. Neo4j's native store instead writes the connection as its own record and threads it: the endpoint node records each carry a pointer to their end of the chain, and each relationship record carries pointers to the next relationship for both endpoints. Property records chain off node and relationship records the same way, and labels likewise — small linked lists behind every record kind.

The consequence for traversals is exact and countable: reaching Ada's neighbours touches Ada's chain links and nothing else. [[databases/engines/neo4j/03-querying|Lesson 03]]'s walks were pattern-shaped; this section is their physical shadow. The claim is deliberately narrow — *neighbours are found by following records, not by scanning a table* — because degree still governs cost: a node with $1000$ relationships asks $1000$ link-follows for a full neighbour listing, bounded and honest.

## 2. The store files: one family per record kind
<!-- bite: 12439d9d-f0ea-4db3-85bf-7c223b586791 -->

Documented shapes (written-not-run listings; your first live `ls` of the data directory will confirm spellings) name a `.db` store per record kind beside the native index stores:

```text
neostore.nodestore.db                 node records
neostore.relationshipstore.db         relationship records, chained
neostore.propertystore.db             property records
neostore.labelstore.db                label records
neostore.relationshiptypestore.db     relationship type names
neostore.relationshipgroupstore.db    high-degree grouping records
```

Fixed-size records are the point: a record's address is arithmetic, so fetching record $k$ is a seek, not a search — the host subject's page layout wearing graph clothes. Variable content (long strings, many properties) overflows into chained extra records, which is why property-heavy nodes cost more link-follows than the bare chain suggests. Indexes from [[databases/engines/neo4j/04-indexes|lesson 04]] live in their own native index stores, maintained beside these record stores on every write.

## 3. The page cache: memory in front of the files
<!-- bite: b875f90e-06d9-4920-8703-427938b0a3a0 -->

Between traversals and store files sits the page cache: a bounded region of main memory holding whole store pages, governed by the server's page-cache memory setting (concrete configuration spelling written-not-run here, queued live). A record access that finds its page resident is a **hit**; a miss loads the page from disk and evicts something colder. Traversal cost is therefore two numbers, not one: records touched (logic, [[databases/engines/neo4j/03-querying|lesson 03]]) and pages loaded (physics, this section) — a walk over hot records can touch many records and load $0$ pages, while a cold walk over the same graph pays disk for its first pages and memory thereafter.

The operational reading, forward to [[databases/engines/neo4j/09-operating-it|lesson 09]]: watch the hit rate, not a vibe. A cache that holds the working graph answers traversals at memory speed; one squeezed below the working set turns every walk into a sequence of disk reads, and the remedy is memory for the cache, not cleverer patterns.

## 4. Degree, groups and where chains bend
<!-- bite: 09157ef7-0ba4-488a-b999-9ee06a1fce7d -->

Chains have a known weak end: very high-degree nodes. A dish ordered by millions would chain millions of `CONTAINS` records, and even typed filtering walks the chain. Neo4j's documented answer is the relationship group store (section 2's last file): for dense nodes, relationships are grouped by type and direction into group records the chain consults first, so a `PLACED`-only question does not wade through every other kind. Jollof rice in the seed hints at the shape at teaching scale: in-degree $3$ `CONTAINS` records from orders 1, 3 and the cancelled $6$ — traversals to its orderers follow exactly those $3$, group or no group. Degree is destiny for walk cost; the model counts it before the store's grouping machinery is even needed.

## Worked example 1: degrees from the chains
<!-- bite: 0acc75f7-a365-4a1e-8008-404bd19d5f3f -->

**Formula.** Out-degree $=$ chain length leaving the node. Ada `PLACED` out-degree $= 3$; Jollof `CONTAINS` in-degree $= 3$ (orders 1, 3, cancelled 6).

**Knowns:** seeded chains: Ada's PLACED links to orders 1, 2, 8; Jollof's incoming CONTAINS links from orders 1, 3, 6.

**Want:** both degrees $= ?$

## Worked example 1 continued: degrees from the chains
<!-- bite: 3f5aa04c-0bb4-47c5-9d50-f3a37d48c092 -->

**Put in the values:** Follow Ada's outgoing chain link by link: order 1, order 2, order 8 — then the chain ends.

$$\text{Ada PLACED out-degree} = \mathbf{3}$$

Follow Jollof's incoming `CONTAINS` links backwards: order 1, order 3, order 6 (the cancelled one — chains store history without judging it, [[databases/engines/neo4j/03-querying|lesson 03]]'s filter still applies at query time).

$$\text{Jollof CONTAINS in-degree} = \mathbf{3}$$

Degree is read off the chain, not computed by scanning: the record Ada's chain visits are her answers, which is index-free adjacency in its plainest countable form.

![A diagram chains Ada node through three PLACED records and three CONTAINS records to Jollof rice, Suya platter and Moi moi.](images/neo-06-adjacency.svg)

## Worked example 2: records touched against records scanned
<!-- bite: 38ef7a4c-805c-4afa-803f-a3988bd07dbd -->

**Formula.** Record-touched walk $= \text{PLACED links} + \text{CONTAINS links} = 3 + 3 = 6$; the scan it replaces $= 23$ seeded relationships.

**Knowns:** Ada to her three dishes. Full seeded relationship count $23$. No indexes involved — arrival at Ada is given, the walk is what is counted.

**Want:** touched count, scanned count, and the difference $= ?$

## Worked example 2 continued: records touched against records scanned
<!-- bite: 74bd6b16-8a74-4ca1-9155-32fc12fa1b57 -->

**Put in the values:** Touched, following chains: Ada's $3$ `PLACED` records, then each order's $1$ `CONTAINS` record:

$$3 + 3 = \mathbf{6 \text{ relationship records}}$$

Scanned, the relational habit of checking every relationship for relevance: $\mathbf{23}$.

$$23 - 6 = \mathbf{17 \text{ records never visited}}$$

The $17$ untouched records are not a benchmark; they are what "the chain replaces the scan" means in integers on this seed. At larger degree the touched count grows with the answer's neighbourhood, never with the whole graph — the honest, bounded claim.

![Bars compare six relationship records touched following Ada chain against twenty-three scanned in the whole seeded graph.](images/neo-06-hops-touched.svg)

## Worked example 3: page-cache arithmetic on stated model numbers
<!-- bite: f864822e-273f-4d4d-97ab-a428b05815db -->

**Formula.** Hits $=$ accesses $-$ misses; hit rate $= \text{hits} \div \text{accesses}$. Stated model: $120$ accesses, $20$ misses.

**Knowns:** teaching numbers, declared as a model and not a measurement: a workload touching the seeded graph repeatedly.

**Want:** hits and hit rate $= ?$

## Worked example 3 continued: page-cache arithmetic on stated model numbers
<!-- bite: 814f0a7a-e2b9-4bca-9461-ff16c8bc52df -->

**Put in the values:** Substitute once:

$$\text{hits} = 120 - 20 = \mathbf{100}$$

$$\text{hit rate} = 100 \div 120 = \mathbf{0.83}$$

$100$ of $120$ accesses answered from memory; $20$ pages loaded from the store files. The numbers are the stated model's, asserted in the diagram script as arithmetic — your live server's counters ([[databases/engines/neo4j/09-operating-it|lesson 09]]) replace them with observations. The habit transfers whole: report accesses, misses and the rate, and size memory against the working set, not against hope.

![Boxes show the page cache model with 120 accesses splitting into 20 page loads and 100 cache hits.](images/neo-06-page-cache.svg)

## Worked example 4: the store family, counted by kind
<!-- bite: 5a29182d-40a0-4110-aab5-7584ad362ce8 -->

**Formula.** Record kinds named $=$ node, relationship, property, label, relationship type, relationship group $= 6$ documented `.db` stores, plus native index stores.

**Knowns:** documented Neo4j store shapes (section 2), written-not-run. Seeded content: $26$ nodes, $23$ relationships, with properties and labels chained off their records.

**Want:** the named store count and what the largest seeded chain needs $= ?$

## Worked example 4 continued: the store family, counted by kind
<!-- bite: 8690afc6-4d22-44e6-8b87-957982e415f4 -->

**Put in the values:** Count the kinds in section 2's listing:

$$\text{stores named} = \mathbf{6}$$

node, relationship, property, label, relationship type and relationship group — beside the native index stores [[databases/engines/neo4j/04-indexes|lesson 04]]'s structures live in. The seeded graph's largest chain need is trivial at this scale: Jollof's $3$ incoming `CONTAINS` links follow the plain relationship chain with no grouping required. Group records earn their keep only when a hub's degree makes typed filtering expensive — documented shape, modelled need, live confirmation queued.

![A table names four documented store files for nodes, relationships, properties and labels with the relationship store highlighted.](images/neo-06-store-files.svg)

## Common pitfalls
<!-- bite: 6f35b820-d613-41ba-964c-9a3c6f189b51 -->

1. **Calling index-free adjacency free.** Following Ada's chain touches $6$ records (worked example 2); following a hub's chain touches its degree. No scan is not no cost — count the links.
2. **Confusing records touched with pages loaded.** A warm cache answers $100$ of $120$ modelled accesses from memory (worked example 3). Traversal logic and cache physics are separate counts, both reported in [[databases/engines/neo4j/09-operating-it|lesson 09]].
3. **Expecting the store to judge history.** Jollof's chain includes cancelled order 6 cheerfully. The store keeps records; query filters ([[databases/engines/neo4j/03-querying|lesson 03]]) supply judgement.
4. **Listing store files from memory as verified.** File names here are documented shapes, written-not-run. The first live directory listing is a check, not a formality — spellings get corrected there if wrong.
5. **Sizing the page cache by the graph's file size alone.** What matters is the working set actually walked. A cache holding hot chains beats one sized to total bytes it never touches.
6. **Ignoring property chains on fat nodes.** Many or long properties overflow into extra records behind the node record. Bare-chain arithmetic understates fat-node walks; [[databases/engines/neo4j/09-operating-it|lesson 09]] profiles the real thing.

## Limits: where this lesson bends
<!-- bite: fe48afdd-47ec-4179-8fb1-11fd33bbfd2a -->

- **Layout claims are documented shapes.** Chaining, record stores and grouping are taught as the engine's documented design; no file was listed and no record was hex-dumped while writing. Live listing is queued in the subject's live list.
- **Cache numbers are a stated model.** $120$ accesses and $20$ misses teach hit arithmetic; they measure nothing. [[databases/engines/neo4j/09-operating-it|Lesson 09]] replaces them with the shape of live counters.
- **Hub degrees bend the simple story.** Relationship groups mitigate dense nodes; they do not repeal degree. Any walk's cost still starts from "how many links leave this node".
- **Indexes are stores too.** [[databases/engines/neo4j/04-indexes|Lesson 04]]'s structures occupy native index stores maintained on write. The graph store is a family, and every member charges its keeper.

## Check your understanding
<!-- bite: bc76dd60-220e-4f36-b2e1-7761bb221788 -->

Try each one before you open the answer.

1. <!-- q: mcq id="543e86b7" -->
   Index-free adjacency means neighbours are found by…

   - [ ] Scanning the relationship store for matches
   - [x] Following relationship records chained from the node record
   - [ ] Indexing every property value
   - [ ] Reassembling foreign keys at query time

   <details><summary>Answer</summary>

   Chained records: Ada's node points at her $3$ `PLACED` links, each onward to its order — no scan, no join reassembly.
   </details>

2. <!-- q: mcq id="80014a0a" -->
   Ada to her three dishes touches how many relationship records in the model?

   - [ ] 23, the whole graph
   - [x] 6: three PLACED plus three CONTAINS
   - [ ] 3: PLACED only
   - [ ] 9: three per dish

   <details><summary>Answer</summary>

   $3 + 3 = \mathbf{6}$ records followed, against $23$ scanned — worked example 2.
   </details>

3. <!-- q: mcq id="20dd531c" -->
   Jollof rice's CONTAINS in-degree in the seed is…

   - [ ] 2: orders 1 and 3 only
   - [x] 3: orders 1, 3 and cancelled 6
   - [ ] 6: one per dish
   - [ ] 0: dishes hold no chains

   <details><summary>Answer</summary>

   $\mathbf{3}$, cancelled order 6 included — chains keep history; filters judge it (worked example 1).
   </details>

4. <!-- q: mcq id="e5c715b9" -->
   In the stated page-cache model (120 accesses, 20 misses), hits are…

   - [ ] 120
   - [x] 100
   - [ ] 20
   - [ ] 140

   <details><summary>Answer</summary>

   $120 - 20 = \mathbf{100}$ hits, rate $0.83$ — worked example 3's arithmetic.
   </details>

5. <!-- q: mcq id="3b9d100a" -->
   Which file name is a documented relationship record store shape?

   - [ ] neostore.nodestore.db
   - [ ] neostore.labelstore.db
   - [x] neostore.relationshipstore.db
   - [ ] neostore.index.db

   <details><summary>Answer</summary>

   `neostore.relationshipstore.db` — the chained relationship records' home in the documented family (written-not-run listing).
   </details>

## Check your understanding: worked problems
<!-- bite: 6154b521-d2ed-4ad6-9199-7ed45cdcff83 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="ba9502dd" answer="5" -->
   A node's relationship chain holds 9 links. Four of those relationships are deleted (with their chains off this node). What degree remains?

   <details><summary>Answer</summary>

   5. $9 - 4 = \mathbf{5}$ links remain in the chain — worked example 1's degree counting with fresh numbers.
   </details>

2. <!-- q: open id="00c74108" -->
   State, in records, what a walk from Ada to Moi moi follows, and what a full relationship scan would touch instead.

   <details><summary>Answer</summary>

   Model answer: Ada's `PLACED` link to Order 8, then Order 8's `CONTAINS` link to Moi moi — the walk reads its chain, not the store. A scan touches all $23$ seeded relationships; the chain route touches the links on Ada's route (worked example 2: $6$ for all three dishes).
   </details>

3. <!-- q: open id="70d9955b" -->
   A workload models 200 page accesses with 50 misses. State hits and hit rate by worked example 3's formulas.

   <details><summary>Answer</summary>

   Model answer: hits $= 200 - 50 = \mathbf{150}$; hit rate $= 150 \div 200 = \mathbf{0.75}$ — same subtraction and division, fresh numbers.
   </details>

4. <!-- q: open id="820969cc" -->
   Why does a hub dish with a huge CONTAINS in-degree not simply refute index-free adjacency?

   <details><summary>Answer</summary>

   Model answer: adjacency claims neighbours are found by following the chain, never by scanning the graph; cost still grows with degree. Relationship groups (documented shape) let typed questions skip other kinds' links on dense nodes — section 4, worked example 4.
   </details>

## Practice: count the chains
<!-- bite: 5695bbad-ece9-4eaf-b0f0-45cab664f657 -->

1. From the seeded graph, count Ada's `PLACED` out-degree ($3$) and Jollof's `CONTAINS` in-degree ($3$) by following chains on paper.
2. Price Ada-to-dishes both ways: $6$ records followed against $23$ scanned, and say which orders the $17$ saving skips.
3. Redo worked example 3's cache arithmetic, then write what your own server's hit/miss counters would replace in that model.
4. List the six documented store kinds from memory and mark each as written-not-run to be confirmed by your first live listing.

**Done when** Ada reads degree 3 and Jollof degree 3, the walk models at 6 records touched against 23 scanned, the cache model reports 100 hits in 120 accesses, and the six store kinds are named with their written-not-run label intact.

## Before moving on
<!-- bite: 56f5c454-32ca-4d41-9c01-8db88ac755ae -->

You are ready for the next note when you can, without looking:

- explain adjacency as chains, with degree as the cost;
- separate records touched from pages loaded, and compute both;
- name the documented store family without claiming to have listed it.

**Recap:** Nodes chain to their relationship records (Ada $3$ `PLACED` out; Jollof $3$ `CONTAINS` in); walks touch chain links ($6$ modelled) instead of scanning $23$; six documented `.db` record stores plus native indexes hold it all; and the page cache turns repeated walks into hits ($100$ of $120$ in the stated model), which [[databases/engines/neo4j/09-operating-it|lesson 09]] will read live.

**Previous:** [[databases/engines/neo4j/05-transactions-and-concurrency|05 — Transactions and Concurrency]].

**Next:** [[databases/engines/neo4j/07-replication-and-scaling|07 — Replication and Scaling]]. One server's records become a cluster's problem: causal clusters, core and read replicas — Enterprise shapes, modelled honestly.

## Related
<!-- bite: 77dc2ddf-adfb-4d9b-81ec-bb1929e2833e -->

- Theory counterpart: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], whose pages and records this lesson graphs.
- The same cache pressure in pages: [[databases/engines/postgresql/06-how-it-stores-data|PostgreSQL 06 — How It Stores Data]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: f2580e48-e526-49d7-8b29-93fd240ccd5b -->

**Level:** Intermediate. Part of the Neo4j subject. Covers the native graph store, index-free adjacency as chained relationship records (Ada degree 3, Jollof in-degree 3), records-touched arithmetic (6 followed against 23 scanned), the page cache with stated-model hit arithmetic (100 of 120), and the documented store-file family. Folded from the former NoSQL reference §6.1's traversal framing and §2.4's first-class-relationships picture, adapted to Mama Put counts and credited here in plain text rather than copied. **Written-not-run:** no `neo4j:5` image was present locally and nothing was pulled, so store-file names, chaining internals and cache counters are documented shapes; touched counts and degrees are asserted by the Python model in `scripts/diagrams/db_engines_neo4j.py`.
