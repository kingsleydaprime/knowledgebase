---
id: 483fd573-6ded-44fb-8152-56eb464d8f16
---

# Modelling the Data

**Modelling data in Neo4j is choosing which things become nodes, which connections become typed relationships, and which facts belong on the relationship itself.**

## Before you start
<!-- bite: 7375e973-b463-4976-a154-640314611af1 -->

You need:

- the running container and connection from [[databases/engines/neo4j/01-installing-neo4j-and-connecting|01 — Installing Neo4j and Connecting]];
- the home-subject theory first: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the graph model as an idea — entities as nodes, connections as first-class relationships with their own properties. This lesson teaches Neo4j's concrete shapes for that same idea on the Mama Put graph, and never re-teaches the survey.

**After this lesson you will be able to:**

1. name who is a node in Mama Put (Customer, Dish, Order, Payment) and what properties each node carries;
2. create the seeded graph with `CREATE` and relationship properties `quantity`, `priceNaira` and `placedAt`;
3. read a multi-label node by either label and count nodes by label against the model;
4. say which facts belong on a relationship rather than on its endpoints.

**How to study it:** read each shape slowly, predict the counts in the worked examples before reading the answers, and keep the relational tables from the PostgreSQL subject beside you. Every count here is a Python model over the canonical seed, and every Cypher statement is written-not-run.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What modelling data in Neo4j is
<!-- bite: 2b2150a4-3e8e-4482-a6e5-0629b140df53 -->

A customer, a dish and the fact that the first ordered the second — which parts become nodes, which become relationships, and what facts ride on the arrows instead? There is no table to declare first: a node carries labels (its kinds) and properties (its facts), a relationship carries a type, a direction and — the graph model's whole point — its own properties. The home lesson's picture survives: entities are points, connections are arrows. Neo4j adds the working detail that an arrow headed from an order to a dish can remember how many portions and at what price, because that fact belongs to this ordering, not to the dish in general and not to the order in general.

This is the Mama Put data layer taking its graph shape: five `Customer` nodes, six `Dish` nodes, eight `Order` nodes and seven `Payment` nodes, joined by eight `PLACED` relationships from customer to order, eight `CONTAINS` relationships from order to dish, and seven `HAS_PAYMENT` relationships from order to payment — 26 nodes and 23 relationships in the canonical model. In this subject the graph is the system being taught, not a side cache: unlike the Redis subject's fast lane, these nodes are the project's data layer itself, built the same way every engine subject builds it.

## Think of it like this
<!-- bite: 4d851c23-c486-42b2-99d4-561c8780b338 -->

Think of the graph as the shop wall with photographs pinned up: people (customers), dishes (menu cards) and paper slips (orders and payments). Between the photographs hang labelled strings — "Ada placed slip 1", "slip 1 contains two Jollof". A question about the shop becomes a walk along strings instead of a hunt through filing cabinets, and a fact about one string, such as the quantity on it, is written on a tag tied to that string.

**Where the picture stops working.** Photograph walls have no types and no memory limits, and a string's tag cannot be checked by the wall. Neo4j relationships are typed records with their own properties, labels are quiet tags the server can index, and — [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s warning — nothing stops two identical photographs being pinned up unless a constraint or a careful `MERGE` prevents it. The worked examples count the photographs and strings before choosing where each fact lives.

## Where we stopped
<!-- bite: 0bd5f891-bb09-4513-a348-186fbb2eb0cf -->

[[databases/engines/neo4j/01-installing-neo4j-and-connecting|Lesson 01]] ended with an empty database and a proven connection: the model count was $0$ nodes. This lesson creates every node and relationship later lessons in this subject query: the five customers, six dishes, eight orders, seven payments, and the 23 relationships between them.

## Terms used in this lesson
<!-- bite: 3a9f46e4-bcf0-42ea-b5d1-498fd712ed88 -->

1. **Node**: This is one stored entity, such as a customer. A node carries zero or more labels and a set of properties.
2. **Label**: This is a tag marking a kind of node, such as `:Customer` or `:Dish`. One node can carry several labels at once.
3. **Property**: This is a named key-value fact on a node or a relationship, such as `name` on a dish or `quantity` on a `CONTAINS` relationship.
4. **Relationship**: This is a typed, directed connection between two nodes, written `-[ :PLACED ]->` in Cypher patterns without the spaces. It carries its own properties.
5. **Path**: This is a sequence of nodes and relationships, the unit a traversal walks, such as customer to order to dish.

## 1. Who is a node: the four kinds in Mama Put
<!-- bite: 469dc688-c010-4e50-8ca4-af77f9dd27a9 -->

A thing becomes a node when other facts need to hang off it, or when questions will start from it. Customers are asked about by name and city, dishes by name and price, orders by status and time, payments by amount and status — so all four become nodes, matching the four tables of the PostgreSQL subject one for one. The seed keeps the canonical names and prices: Ada Okafor, Tunde Bakare, Chioma Eze, Musa Bello and Ngozi Obi (phones `08030000001` to `08030000005`, the patterned teaching phones of the other subjects); Jollof rice 1500, Beans and plantain 1200, Pounded yam and egusi 2500 (unavailable, zero portions), Suya platter 2000, Fried rice 1800 and Moi moi 900, all in whole naira.

```cypher
CREATE (:Customer {id: 1, name: 'Ada Okafor', phone: '08030000001', city: 'Lagos'})
CREATE (:Dish {id: 1, name: 'Jollof rice', priceNaira: 1500, portionsLeft: 12})
CREATE (:Order {id: 1, status: 'ready', fulfilment: 'delivery', totalNaira: 3000})
CREATE (:Payment {id: 1, amountNaira: 3000, status: 'paid'})
```

The one-line-per-kind statements above are fragments of the full seed. The full seed script lives in the diagram script's model (`scripts/diagrams/db_engines_neo4j.py`), and [[databases/engines/neo4j/03-querying|lesson 03]]'s practice asks you to type the whole thing. Money stays whole naira, the same discipline as every other engine subject, so totals add exactly: the eight seeded orders sum to 23400, and the seven live (non-cancelled) orders sum to the canonical $\mathbf{21900}$.

## 2. Relationships with properties: where the order line lives
<!-- bite: 19296fe5-92e8-4fef-86d7-f96b04999204 -->

Two facts in Mama Put belong to a connection, not to either end. **When** a customer placed an order belongs to the placing, so `PLACED` carries `placedAt`. **How many** portions of a dish an order contained, and **at what price** that day, belong to the containing, so `CONTAINS` carries `quantity` and the `priceNaira` at the time — a snapshot, because a dish whose price rises next week must not rewrite last week's orders:

```cypher
MATCH (c:Customer {id: 1}), (o:Order {id: 3})
CREATE (c)-[:PLACED {placedAt: datetime('2026-12-10T11:05:00Z')}]->(o)
MATCH (o:Order {id: 3}), (d:Dish {id: 1})
CREATE (o)-[:CONTAINS {quantity: 3, priceNaira: 1500}]->(d)
```

Read the direction as a sentence: customer *placed* order, order *contains* dish. The arrow is part of the meaning — [[databases/engines/neo4j/03-querying|lesson 03]] matches it forwards, backwards and undirected, and each reading answers a different English question. A payment hangs off its order with `HAS_PAYMENT`, carrying no properties in this teaching graph because the payment node itself holds amount and status. Relationship properties are the modelling decision this subject exists to teach: put a fact on the relationship exactly when the fact is about the connection.

## 3. Labels with multiplicity: tags, not copies
<!-- bite: 44afb7a3-1078-432e-a3ef-e7c57d7891a8 -->

A label is a quiet tag on a node. Most seeded nodes carry exactly one — every customer is `:Customer`, every dish `:Dish` — but the mechanism allows several, and the reference material's example is a user who is also an admin and a VIP. Mama Put's honest use is the same shape: a customer the owner marks as a regular could gain a second label without being copied:

```cypher
MATCH (c:Customer {name: 'Ada Okafor'})
SET c:VIP
```

After that modelled write, `(c:Customer)` still counts $5$ and `(c:Customer:VIP)` counts $1$: one node, two ways to find it. Labels are how Cypher's `MATCH (c:Customer)` finds its starting points cheaply ([[databases/engines/neo4j/04-indexes|lesson 04]] indexes the properties inside a label), and the `SET` above is the first write verb of [[databases/engines/neo4j/03-querying|lesson 03]]'s update patterns. The sentence to keep: labels classify, properties describe, relationships connect — three different jobs that beginners merge into one and then cannot separate when a query surprises them.

## Worked example 1: counting the seeded graph by label
<!-- bite: bdd578be-7fc5-4af4-84a7-15c59d3baa43 -->

**Formula.** Nodes by label are counted label by label, then summed: $\text{total} = \sum \text{count per label}$ over Customer, Dish, Order and Payment.

**Knowns:** the canonical seed: 5 customers, 6 dishes, 8 orders, 7 payments. The diagram script asserts these before drawing.

**Want:** the four label counts and the total $= ?$

## Worked example 1 continued: counting the seeded graph by label
<!-- bite: 1deca5d3-b210-4e14-9b0f-0ba2d1f1018d -->

**Put in the values:** Customer $5$, Dish $6$, Order $8$, Payment $7$.

$$5 + 6 = 11$$
$$11 + 8 = 19$$
$$19 + 7 = \mathbf{26}$$

**26 nodes** in the model. The relationships count the same way by type: `PLACED` $8$ plus `CONTAINS` $8$ plus `HAS_PAYMENT` $7$ equals $\mathbf{23}$. These two numbers, $26$ and $23$, are this subject's regression test: every later lesson's backup, restore and delete arithmetic is checked against them, exactly as the other engine subjects check their row counts.

![A table counts the seeded nodes by label: five customers, six dishes, eight orders and seven payments totalling 26.](images/neo-02-node-counts.svg)

## Worked example 2: one CONTAINS line, read off the relationship
<!-- bite: 8d94fe27-cbf1-4a5d-8891-a0cd12f56e07 -->

**Formula.** A `CONTAINS` line value $= \text{quantity} \times \text{priceNaira}$, both read from the relationship's own properties. $\text{line} = q \times p$.

**Knowns:** Order 3 contains Jollof rice with quantity $3$ and priceNaira $1500$ on its `CONTAINS` relationship. Order 8 contains Moi moi, quantity $4$, priceNaira $900$.

**Want:** the two line values $= ?$

## Worked example 2 continued: one CONTAINS line, read off the relationship
<!-- bite: 295bcc73-7edb-425e-b8b2-5cc65c787616 -->

**Put in the values:** Order 3: substitute the values.

$$\text{line} = 3 \times 1500$$

$$\text{line} = \mathbf{4500}$$

Order 8 the same way: $4 \times 900 = \mathbf{3600}$. Each equals its order's `totalNaira` in the seed — the diagram script asserts quantity times price equals total for all eight orders — because each seeded order has exactly one dish line. The modelling point survives the arithmetic: the $3$ and the $1500$ live on the relationship, so one dish at many prices over time needs no copied dish nodes.

![A table shows two CONTAINS relationships carrying quantity and priceNaira to line values 4500 and 3600.](images/neo-02-contains-property.svg)

## Worked example 3: Ada's out-degree, counted on PLACED
<!-- bite: 413ab0f4-f3f9-4340-8f81-50581d061e2c -->

**Formula.** Out-degree by relationship type $=$ relationships of that type leaving the node. Ada's `PLACED` out-degree $=$ her order count $= 3$.

**Knowns:** Ada Okafor placed orders 1, 2 and 8 in the seed. Every `PLACED` in the model carries a `placedAt` property.

**Want:** Ada's `PLACED` out-degree $= ?$

## Worked example 3 continued: Ada's out-degree, counted on PLACED
<!-- bite: b847c6d6-649e-4fd7-abd3-aa38ca6247cb -->

**Put in the values:** Walk Ada's outgoing `PLACED` relationships one by one: order 1, order 2, order 8.

$$\text{out-degree} = 1 + 1 + 1 = \mathbf{3}$$

Three `PLACED` records leave Ada. The same count read backwards is [[databases/engines/neo4j/06-how-it-stores-data|lesson 06]]'s index-free adjacency in miniature: the store chains these three records from Ada's node record, so finding them never scans the other $23 - 3 = 20$ relationships. Degree is a stored fact of the graph's shape, not a computed guess.

![The full modelled graph draws five customers, eight orders, six dishes and seven payments joined by labelled relationships.](images/neo-02-mama-put-graph.svg)

## Worked example 4: a second label on one node
<!-- bite: 0ac34eef-9684-4330-b2ea-5d58a039e12d -->

**Formula.** Adding a label $\text{SET c:VIP}$ marks a node; it creates and copies nothing. $\text{count(Customer:VIP)} = 1$ after marking Ada, $\text{count(Customer)} = 5$ throughout.

**Knowns:** the seed has $0$ multi-label nodes. The modelled write marks Ada Okafor, a `:Customer`, with `:VIP` as well.

**Want:** the Customer count and the Customer:VIP count afterwards $= ?$

## Worked example 4 continued: a second label on one node
<!-- bite: b3dea425-b0bd-44f7-b4b4-15fc57b52457 -->

**Put in the values:** Before: Customer $5$, Customer:VIP $0$.

Mark Ada, then recount. Customer is still $\mathbf{5}$ — the same five nodes, one now also tagged. Customer:VIP is $\mathbf{1}$ — Ada alone. A label is a tag on the node record, not a second node and not a copy of its properties; [[databases/engines/neo4j/03-querying|lesson 03]]'s `REMOVE c:VIP` undoes the tag while the customer sails on untouched.

![Three boxes show Ada keeping her single Customer label, gaining a second VIP label, then matching under either label.](images/neo-02-multi-label.svg)

## Common pitfalls
<!-- bite: c9bfcb09-2de4-44ea-968f-d0de7000b762 -->

1. **Putting the quantity on the dish node.** The dish does not know how many portions one order took; that fact belongs to the `CONTAINS` relationship. Dish properties describe the dish; relationship properties describe this ordering of it.
2. **Copying the current price into history by reference.** `CONTAINS` snapshots `priceNaira` at order time. Reading today's dish price backwards rewrites yesterday's takings when the menu price changes.
3. **Making a node per fact too eagerly.** A node per tag, per city or per status explodes the graph with bookkeeping entities. Nodes are for things questions start from or hang facts on; labels and properties cover the rest.
4. **Assuming one label per node.** Labels multiply quietly. A query matching `(n)` without a label sees every kind at once, VIPs included; say which label you meant.
5. **Forgetting direction is meaning.** `(c)-[:PLACED]->(o)` and `(o)-[:PLACED]->(c)` are different claims. [[databases/engines/neo4j/03-querying|Lesson 03]] matches directions deliberately; modelling them carelessly makes every later pattern a lie.
6. **Storing money anywhere but whole naira.** The same discipline as the relational subject: integer naira on dish, order, payment and the `CONTAINS` snapshot, so line values add exactly to the canonical 21900.

## Limits: where this lesson bends
<!-- bite: bd7f4016-066f-4bdf-a32d-3382d505b011 -->

- **No schema declares the graph.** Neo4j happily stores a dish missing `priceNaira` until a query trips over its absence. The seed script is the contract; [[databases/engines/neo4j/04-indexes|lesson 04]]'s constraints enforce only the uniqueness this subject declares.
- **One dish line per seeded order is a teaching simplification.** Real orders contain several dishes; the model extends to several `CONTAINS` relationships per order with no shape change, and [[databases/engines/neo4j/03-querying|lesson 03]]'s aggregations are written to survive it.
- **Payment linkage is one payment per live order here.** Failed attempts and retries would be further payment nodes or further relationships; the count 7 is the seed's, not a law of the model.
- **Flexibility is the trap as well as the gift.** §2.4's graph framing promises first-class relationships; it does not promise that two writers will spell `PLACED` the same way. Naming discipline is application code's job.

## Check your understanding
<!-- bite: 329ee859-3aed-4545-8771-d201da1b0e4d -->

Try each one before you open the answer.

1. <!-- q: mcq id="d7ba4042" -->
   The quantity of Jollof in order 3 (3 portions at 1500) lives, in this subject's model, on which element?

   - [ ] The Jollof rice Dish node
   - [ ] The Order 3 node
   - [x] The CONTAINS relationship from Order 3 to Jollof rice
   - [ ] The PLACED relationship from Tunde Bakare

   <details><summary>Answer</summary>

   On the `CONTAINS` relationship. Quantity and the price that day are facts about this ordering, so they ride on the arrow — worked example 2.
   </details>

2. <!-- q: mcq id="aed4f1c7" -->
   After `SET c:VIP` on Ada, which statement is true in the model?

   - [ ] Customer count becomes 6
   - [ ] Ada is copied into a second node
   - [x] Customer still counts 5 and Customer:VIP counts 1
   - [ ] Her properties move to the VIP node

   <details><summary>Answer</summary>

   One node, two labels. Labels are tags, not copies: Customer stays $\mathbf{5}$, Customer:VIP is $\mathbf{1}$ — worked example 4.
   </details>

3. <!-- q: mcq id="40c3529b" -->
   Which element carries `placedAt` in the seeded graph?

   - [x] Every PLACED relationship
   - [ ] The Customer node
   - [ ] Every CONTAINS relationship
   - [ ] The Dish node

   <details><summary>Answer</summary>

   Every `PLACED` relationship. When the placing happened belongs to the placing, exactly as quantity belongs to the containing — section 2.
   </details>

4. <!-- q: mcq id="35629ca4" -->
   How many relationships join the seeded graph in the canonical model?

   - [ ] 19
   - [x] 23
   - [ ] 26
   - [ ] 8

   <details><summary>Answer</summary>

   23: `PLACED` 8 plus `CONTAINS` 8 plus `HAS_PAYMENT` 7. The node total is 26 — relationships are counted by type, worked example 1.
   </details>

5. <!-- q: mcq id="acd0fc4a" -->
   Why does `CONTAINS` snapshot `priceNaira` instead of reading the dish's current price?

   - [ ] Neo4j cannot read node properties from relationships
   - [x] So a later menu price change does not rewrite past order totals
   - [ ] Because relationships cannot reference dishes
   - [ ] To save one node

   <details><summary>Answer</summary>

   History must not move when the menu does. The relationship remembers the price at order time; the dish node holds today's price — section 2.
   </details>

## Check your understanding: worked problems
<!-- bite: 4544e6a8-fe5c-44bd-9827-f2f3f30f55f5 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="c7aca47e" answer="4000" -->
   An order contains Suya platter twice at a snapshot priceNaira of 2000 on its CONTAINS relationship. What is the line value?

   <details><summary>Answer</summary>

   4000. $\text{line} = 2 \times 2000 = \mathbf{4000}$, worked example 2 with fresh numbers.
   </details>

2. <!-- q: exact id="85963fd0" answer="4500" -->
   A CONTAINS relationship carries quantity 5 and priceNaira 900. What is its line value?

   <details><summary>Answer</summary>

   4500. $5 \times 900 = \mathbf{4500}$, the same one-operation multiplication.
   </details>

3. <!-- q: open id="1cb4a218" -->
   A fact reads "Chioma paid 8800 across her live orders". Which elements of the graph are involved in answering it, by kind?

   <details><summary>Answer</summary>

   Model answer: Chioma's Customer node, her `PLACED` relationships to her live Order nodes, and each order's `CONTAINS` line (quantity times snapshot priceNaira) summed — section 1, and [[databases/engines/neo4j/03-querying|lesson 03]]'s aggregation pattern.
   </details>

4. <!-- q: open id="b765aa01" -->
   Ngozi Obi placed no orders in the seed. In graph terms, what is her Customer node's PLACED out-degree, and is a label scan for her still meaningful?

   <details><summary>Answer</summary>

   Model answer: out-degree $0$ — she is a Customer node with no outgoing `PLACED` relationships, worked example 3's counting read at zero. A label scan still finds her node; only traversals from her come back empty, which [[databases/engines/neo4j/03-querying|lesson 03]]'s OPTIONAL MATCH handles.
   </details>

## Practice: build the seeded graph
<!-- bite: d36498ba-d288-46d1-92f0-c78e6f054e75 -->

1. Create the five Customer, six Dish, eight Order and seven Payment nodes with the properties of section 1.
2. Create the eight `PLACED` relationships with `placedAt`, the eight `CONTAINS` relationships with `quantity` and `priceNaira`, and the seven `HAS_PAYMENT` relationships.
3. Count nodes by label and relationships by type; compare with $26$ and $23$ before reading on.
4. Mark Ada with `SET c:VIP`, recount both labels, then `REMOVE c:VIP` and recount again.

**Done when** label counts read Customer 5, Dish 6, Order 8, Payment 7; relationship counts read PLACED 8, CONTAINS 8, HAS_PAYMENT 7; and the VIP tag comes and goes without moving the Customer count off 5.

## Before moving on
<!-- bite: 317be19f-2f0a-494d-8a52-3fa779e882e8 -->

You are ready for the next note when you can, without looking:

- say, per kind, which properties live on the node and which on the relationship, and why;
- recite the $26$ nodes and $23$ relationships and how each is counted;
- explain a multi-label node without reaching for the word copy.

**Recap:** Nodes carry kinds (labels) and facts (properties); relationships carry types, direction and their own facts — `placedAt` on `PLACED`, `quantity` and snapshot `priceNaira` on `CONTAINS`. The seeded Mama Put graph is 26 nodes and 23 relationships, every count modelled and asserted before it is drawn.

**Previous:** [[databases/engines/neo4j/01-installing-neo4j-and-connecting|01 — Installing Neo4j and Connecting]].

**Next:** [[databases/engines/neo4j/03-querying|03 — Querying]]. The seeded graph gets its questions: patterns, variable-length paths, aggregations, and the friends-of-friends walk SQL makes painful.

## Related
<!-- bite: aba0b09d-0f42-4a58-bb4a-ed7ba25d6379 -->

- Home subject for the graph model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose nodes-and-relationships survey this lesson turns into Cypher.
- The same four kinds as tables: [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: cc16ecce-1a07-41b0-ac97-b122de293dbe -->

**Level:** Beginner. Part of the Neo4j subject. Covers nodes, labels and properties, relationships carrying `placedAt`, `quantity` and snapshot `priceNaira`, the four-kind Mama Put graph design (26 nodes, 23 relationships), and multi-label nodes. Folded from the former NoSQL reference §6.2 concepts and §6.3 creation patterns, plus §2.4's graph framing (nodes as entities, edges as first-class citizens with properties), adapted to the canonical Mama Put seed and credited here in plain text rather than copied. **Written-not-run:** no `neo4j:5` image was present in local `docker images` when this subject was written and nothing was pulled, so every `CREATE` above is a written shape and every count (26 nodes, 23 relationships, 21900 live takings) is modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts quantity-times-price equals total for all eight orders before drawing.
