---
id: c3efae7b-6f2e-47af-a4b4-9d35c04c6b02
---

# NoSQL Models 2: Key-Value, Graphs and Choosing

**A key-value store keeps each value under one key, often with a time to live; a graph database stores data as nodes joined by relationships.**

## Before you start
<!-- bite: 419ec751-aac2-4bdb-b8b7-3f72719fc9b4 -->

You should have read [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], which covered what NoSQL means, the four shapes side by side, and the document and wide-column models on Mama Put. This lesson carries straight on from it.

## What key-value and graph databases are
<!-- bite: 1468cd7e-e082-459f-bf76-156bbb372d87 -->

NoSQL Models 1 stored Mama Put as documents and wide-column partitions. What about plain keys with a time to live, and data that is really a web of links?

## The key-value model
<!-- bite: e8d5be94-0cbd-4050-a4d1-ac66c10aabea -->

In the key-value model there is exactly one move: give the exact key, get the value. There is no searching inside values, no joining and no asking by partial facts, so keys are named after the lookup path — `session:ada`, `cart:ada-42` — and the value holds whatever that one lookup needs. Two consequences shape the design. First, work too fine-grained for one key must be split into more keys, each still found directly. Second, a key can carry a TTL, so sessions and carts delete themselves when their time runs out.

## Worked example 3: a session and a cart with a time to live
<!-- bite: 70487d68-355d-47a7-8e89-aaec9d035a7c -->

**Formula.** $expiry = created + TTL$ and $remaining = expiry - now$, all in seconds from 10:00.

**Knowns:** `session:ada` created at 0 (10:00) with TTL 1800 (30 minutes); `cart:ada-42` created at 300 (10:05) with TTL 900 (15 minutes). Now is 1200 (10:20).

**Want:** each key's expiry, and its remaining life at 10:20 $= ?$

## Worked example 3 continued: a session and a cart with a time to live
<!-- bite: e42d0950-d16b-44eb-931b-7c121f247dea -->

**Put in the values:** the session expires at $0 + 1800 = \mathbf{1800}$ (10:30), leaving $1800 - 1200 = \mathbf{600}$ seconds at 10:20. The cart expires at $300 + 900 = \mathbf{1200}$ — exactly now — so its remaining life is **0** and it is already gone. That boundary is the lesson: at its expiry second a key has no life left, however recently it was used at 10:19.

![Two keys on one clock: session:ada lives from 10:00 with 600 seconds left at 10:20, while cart:ada-42 created at 10:05 reaches its expiry at 10:20 and is gone.](images/db15-keyvalue-ttl.svg)

## The graph model
<!-- bite: 3740d595-5f87-4236-8567-90e193f83efd -->

In the graph model, relationships are stored as edges between nodes, not rebuilt by joining keys at query time. One hop follows the edges out of a node to its neighbours; a traversal chains hops. This makes connected questions — customers of a vendor, dishes near a customer — a matter of walking neighbours, where depth two or three is ordinary. The price is the mirror of the document model's: questions that are not about connections, such as totals over everything, have no neighbours to walk to and fall back to scanning.

## Worked example 4: from a vendor to a customer in two hops
<!-- bite: 95b8b373-9efa-4d6f-bea4-f3ca2bd065fe -->

**Formula.** Hop 1 nodes $= |neighbours(start)|$; hop 2 edge walks $= \sum |neighbours(hop\ 1\ node)|$; distinct results $= |union|$, which need not equal the walks.

**Knowns:** 8 nodes — vendors Mama Put and Tunde Kitchen, dishes Jollof, Egusi and Suya, customers Ada, Bola and Chidi — joined by 8 edges: Mama Put serves Jollof and Egusi, Tunde Kitchen serves Suya; Jollof is ordered by Ada and Bola, Egusi by Ada and Chidi, Suya by Bola.

**Want:** customers within 2 hops of Mama Put, hops walked, and the distinct count $= ?$

## Worked example 4 continued: from a vendor to a customer in two hops
<!-- bite: df023ab4-ea34-4d4c-ba30-41ecbb2d67d5 -->

**Put in the values:** hop 1 reaches **2 dishes**, Jollof and Egusi. Hop 2 walks $2 + 2 = \mathbf{4}$ edges — Jollof to Ada and Bola, Egusi to Ada and Chidi — meeting Ada twice, so distinct customers are **3**: Ada, Bola and Chidi. Within 2 hops of the vendor sit 5 other nodes in all. Counting walks as people would claim 4 customers; Ada visited twice is still one customer.

![A graph of 2 vendors, 3 dishes and 3 customers: from Mama Put, hop 1 reaches Jollof and Egusi, and hop 2 follows 4 edges to Ada twice, Bola and Chidi, while Tunde Kitchen and Suya sit outside the walk.](images/db15-graph-hops.svg)

## How the queries differ
<!-- bite: 8e8ac3e3-79a3-4f1f-9d60-c1558a28c375 -->

Each model makes one question cheap and leaves the others to scans or to your code. The pattern to hold onto is where the join went: in every NoSQL model it left the database.

| Model | Easy | Expensive or impossible | Join lives in |
|---|---|---|---|
| document | one aggregate by id | searching inside copied data at scale | application, when referenced |
| wide-column | one partition, in order | any cross-partition question | a second table, written on purpose |
| key-value | exact key, get value | asking by a fact inside a value | nowhere — the key must already know |
| graph | neighbours at any depth | totals over the whole graph | the walk itself |

## Consistency where it changes the design: documents and wide-column
<!-- bite: a94fce53-e831-4608-84b6-4d0c79b26209 -->

For documents, design follows the copy count. Data inside one document changes as one unit, which is why embedding is safe where a fact belongs to one parent; a fact copied into many documents can be read half-old and half-new while the copies are updated one by one. When several documents must change together or not at all, that is the transaction problem of [[databases/23-transactions-and-acid-1/index|lesson 23]], and the usual fix is to put them in one document instead.

For wide-column data, partitions are spread across machines, so a fresh write may not be visible on every copy at the same instant — [[databases/32-replication-and-scaling-1|lesson 32]] covers copies and lag. Design therefore keeps each question inside one partition, where order is local and dependable, and never needs two partitions to agree in the same instant.

## Consistency where it changes the design: key-value and graph
<!-- bite: b55b8314-f3c1-4e45-b538-1cf31ac7902d -->

For key-value data, one key is read and written as one value, so there is no cross-copy disagreement inside that key; the design risks are instead expiry, as in worked example 3, and losing the value altogether if the store keeps it only in memory, which is [[databases/29-durability-and-recovery-1|lesson 29]]'s territory. Copies of related keys, such as a session and the profile it points to, still need the discipline of [[databases/23-transactions-and-acid-1/index|lesson 23]].

For graph data, a traversal meets nodes and edges written at different moments, so a long walk can mix a new edge with a node not yet updated. Readers who need one consistent view of the walk need the snapshot thinking of [[databases/26-mvcc-and-concurrency-control-1/index|lesson 26]]; most neighbour questions happily accept the graph as it stands while being walked.

## Worked example 5: choosing a model for three Mama Put cases
<!-- bite: dad42610-6b4a-4367-a914-ee7eeda4c04d -->

**Formula.** Ask, in order: what is the access pattern? Is it one aggregate read together? Must it spread across machines by partition? How deep is the traversal? The first question that decides, decides.

**Knowns:** three cases. (1) The menu page: a dish with its variants, read together on every visit, variants belonging to one dish. (2) Rush-hour events: append forever, newest first for one customer, no cross-customer question, writes spread over many machines. (3) Who ordered dishes from the same vendor as Ada?

**Want:** a model per case, with the deciding question named $= ?$

## Worked example 5 continued: choosing a model for three Mama Put cases
<!-- bite: 72ee1e19-ea87-482e-abd4-609e748d0c48 -->

**Put in the values:** case 1 is read as one aggregate whose parts belong to one parent, so it is a **document**, embedded as in worked example 1. Case 2 is one partition read in time order while writes spread across machines, so it is **wide-column**, partitioned by customer as in worked example 2; a cross-customer question would need a second table, not a join. Case 3 walks Ada to her dishes, to their vendor, to the vendor's other dishes and out to their customers — hop by hop to depth 4 — so it is a **graph**. Access pattern first, shape second, engine last.

![Three Mama Put cases classified by their deciding question: the menu page reads as one aggregate and is a document, rush-hour events need one partition in time order and are wide-column, and Ada's vendor's other customers need neighbour hops and are a graph.](images/db15-choosing.svg)

## From a model to an engine subject
<!-- bite: 0723cd97-0500-4328-a7d0-7c5f5f89c44e -->

Models are ideas; engines are products, and each model becomes concrete in its own subject under [[databases/engines/index|database engines]]. The document model is taught by [[databases/engines/mongodb/index|MongoDB]], the wide-column model by [[databases/engines/cassandra/index|Cassandra]] and the key-value model by [[databases/engines/redis/index|Redis]]; each of those subjects builds the same Mama Put data layer, so you can compare what each engine makes easy. The graph model has its home in [[databases/engines/neo4j/index|Neo4j]], key-value at cloud scale in [[databases/engines/dynamodb/index|DynamoDB]] and search in [[databases/engines/elasticsearch/index|Elasticsearch]]; with MongoDB, Cassandra and Redis that completes the nine subjects, each building the same Mama Put data layer so the comparison this lesson promises can be played in full.

## Common pitfalls
<!-- bite: 2af5cc30-2dad-469d-9d2d-978a86ca63da -->

1. **Choosing by fashion before access pattern.** NoSQL is four shapes, not one upgrade; the first question is always what the queries are.
2. **Embedding shared, changing facts.** A price copied into order documents goes stale in every copy; count the copies before embedding.
3. **Designing wide-column tables by entity.** A table per entity forces cross-partition scans; design one table per question instead.

## Common pitfalls continued: scans, copies and hops
<!-- bite: d3c4d86c-8a9f-46a2-958b-087c12c59be5 -->

4. **Asking a key-value store a question its keys cannot hear.** Finding by a fact inside a value means scanning; name keys by the lookup path.
5. **Assuming a traversal counts people.** Edge walks can meet the same node twice, as Ada was met twice in worked example 4; distinct results need the union.
6. **Expecting the database to join for you.** In these models the join moved — into a second table, a walk, or your application code — and somebody must write it.

## Limits: what these models do not give you
<!-- bite: 30ef68ff-078e-49a9-a999-4191022733e0 -->

- **No general-purpose optimiser.** The relational planner of [[databases/06-the-relational-model-1|lesson 06]] can answer unplanned questions by joining; these models answer the questions they were shaped for, and scan or refuse the rest.
- **Duplication is your problem.** Every copied fact is a promise your writers must keep in every place, forever.
- **Cross-unit atomicity is limited.** Changing several documents, partitions or keys together leans on application discipline, not one transaction spanning the model.
- **Wrong first shape, expensive fix.** A question list that changes after modelling can mean a new table, a re-keyed store or a moved join — the modelling decision is the expensive one.

## Check your understanding
<!-- bite: 8f18778f-e004-465f-b547-d8dde265c8b4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c4c0d18d" -->
   A login session is looked up by its exact id on every request and must vanish after 30 minutes. Which model fits?

   - [ ] graph
   - [x] key-value
   - [ ] wide-column
   - [ ] document collections searched by fields

   <details><summary>Answer</summary>

   Key-value. The lookup path is the whole key, and the TTL deletes it on schedule — worked example 3's session, with 600 seconds left at 10:20 of its 1800.

   </details>

2. <!-- q: exact id="61665fe6" answer="2" -->
   In worked example 4's graph, how many direct ordered-by neighbours does Jollof have — hop 1 only, no walk?

   <details><summary>Answer</summary>

   2. Ada and Bola ordered Jollof. Hop 1 counts neighbours reached by one edge; the walk to a vendor's customers is worked example 4's hop 2, which follows 4 edges to 3 distinct customers.

   </details>

## Check your understanding: worked problems
<!-- bite: 1fc843b4-7518-4370-8c74-523d824aa37b -->

Work each one out on paper first, then open the answer. Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="43dcd6da" answer="7" -->
   A vendor serves 3 dishes. Their customers number 2, 1 and 4 per dish, with Bola among all three dishes' customers. In hop 2, how many edges does the walk follow?

   <details><summary>Answer</summary>

   7. Edge walks $= 2 + 1 + 4 = \mathbf{7}$, worked example 4's sum with fresh counts. Distinct customers are only 5 — Ada, Bola, Chidi, Dara and Efe — because Bola is met three times.

   </details>

2. <!-- q: exact id="72c9966f" answer="1200" -->
   A session key is created at 10:15, that is 900 seconds from 10:00, with a TTL of 2700 seconds. At 10:40 (2400 seconds from 10:00), how many seconds of life remain?

   <details><summary>Answer</summary>

   1200. Expiry $= 900 + 2700 = 3600$ (11:00), so remaining $= 3600 - 2400 = \mathbf{1200}$ seconds — worked example 3's arithmetic with fresh times.

   </details>

3. <!-- q: open id="3e012515" -->
   Mama Put's tills append payment events forever. The only questions are "this store's events, newest first" and writes arrive from many machines at once; nothing ever asks across stores. Classify this case: which model, and which deciding question settled it?

   <details><summary>Answer</summary>

   Wide-column, settled by the access pattern and scale questions together: one partition per store, read in time order, writes spread across machines. No traversal depth and no aggregate read-together, so neither graph nor document decides it — worked example 5's second case, with stores in place of customers.

   </details>

## Before moving on
<!-- bite: ec96152f-575e-494e-b534-9f561a2075cf -->

You can name the four shapes, count reads against stale copies, partition rows and hops on small data, run $expiry = created + TTL$ by hand, and classify a case by its access pattern before naming any engine.

**Next:** [[databases/09-storage-and-page-layout-1|Storage and Page Layout]]. This lesson and the relational model described shapes of data as ideas; next you see what any of them becomes on disk, rows packed into fixed-size pages, because every later trick — indexes, joins, crash safety — works on those pages.

## Related
<!-- bite: 4af46c8f-36b0-4290-9697-f9c0d9a6192b -->

- Previous: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] — what NoSQL means, the four shapes side by side, and the document and wide-column models on Mama Put.
- Next in reading order: [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]] — what any model becomes on disk.
- [[databases/engines/index|Database engines]] — nine subjects (PostgreSQL, MySQL, SQLite, MongoDB, Cassandra, Redis, DynamoDB, Neo4j, Elasticsearch), one Mama Put data layer each.
- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — copies across machines, the wide-column lesson's backdrop.
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 233d6336-432c-4557-8a04-4dafa930185e -->

**Level:** Intermediate. **Covers:** The key-value and graph models, how the queries and consistency differ, and choosing a model for a case.
