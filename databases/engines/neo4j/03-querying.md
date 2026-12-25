---
id: da60f13d-ce07-475d-8abe-a2dc1b35e40e
---

# Querying

**Querying in Neo4j is drawing the shape you want in brackets and letting `MATCH` find every place that shape occurs in the graph.**

## Before you start
<!-- bite: aab10f0c-0227-427c-bf91-07ef9e3930b1 -->

You need:

- the seeded graph from [[databases/engines/neo4j/02-modelling-the-data|02 — Modelling the Data]];
- the theory counterpart first: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] owns asking questions of stored data generally, and the relational joins behind it. This lesson teaches Cypher's pattern answering on the same Mama Put questions, and contrasts the two only where the graph shape changes the work.

**After this lesson you will be able to:**

1. write `MATCH` patterns with labels, properties, direction and `WHERE` filters;
2. walk variable-length paths with `*1..3`, and measure with `shortestPath` and `allShortestPaths`;
3. aggregate with `count`, `sum`, `avg` and `collect` over the canonical seed and check totals against $21900$;
4. delete safely: plain `DELETE` refused on connected nodes, `DETACH DELETE` only with its blast radius counted.

**How to study it:** predict each count before reading its answer. Every Cypher statement and result here is written-not-run; the numbers come from the Python graph model in the diagram script, which computes the same traversals and aggregations in code.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What querying in Neo4j is
<!-- bite: 4d7f1c33-1fcc-469d-a3fe-06b1af468f5e -->

Ada ordered Jollof, Suya and Moi moi — who else ordered a dish she ordered, and how far is Chioma from Ada along the graph? What does Cypher make of that walk? A round-bracket node pattern names a label and property values, a square-bracket relationship pattern names a type, direction and its own property filters, and the connected drawing is one pattern: `(ada:Customer)-[:PLACED]->(o:Order)-[:CONTAINS]->(d:Dish)`. Each occurrence becomes a row of bound variables, which `WHERE` trims, `RETURN` projects, and aggregations such as `count` reduce. This is the graph's answer to the relational join: the connection is walked, not reassembled from foreign keys.

The home question of this lesson is the reference material's friends-of-friends, adapted to Mama Put: from Ada, through the dishes she ordered, to the other customers who ordered any of them. In SQL that walk is a chain of joins (customer to order to dish-link back to order to customer); in Cypher it is one pattern read left to right, with the walk itself — its length, its shortest route — available as a first-class result.

## Think of it like this
<!-- bite: 929f1b36-3ec2-4eb3-8bbe-ab3567b8da19 -->

Think of `MATCH` as laying a transparent stencil of the pattern over the shop wall from [[databases/engines/neo4j/02-modelling-the-data|lesson 02]]. Wherever the stencil's holes line up with pinned photographs and strings, the wall reports a match. Variable-length `*1..3` widens the stencil's string slot from "exactly one string" to "a chain of one to three strings", and `shortestPath` asks only for the quickest route between two pinned photographs.

**Where the picture stops working.** A stencil has no opinions about which matches matter. Cypher matches cancelled orders with the same cheerfulness as live ones unless the pattern or a `WHERE` says otherwise — the distinction between the modelled $21900$ and $23400$ is one filter's width. And a stencil cannot count: aggregations are the wall's arithmetic done after the pointing stops, which is why the worked examples keep the count and the sum as separate, checkable steps.

## Where we stopped
<!-- bite: da850731-2c41-4a40-b286-62317e6a2c13 -->

[[databases/engines/neo4j/02-modelling-the-data|Lesson 02]] ended with the seeded graph: 26 nodes, 23 relationships, zero queries asked of it. This lesson asks the evening's questions of that same graph — Ada's dishes, her fellow customers, takings by dish and customer — and every answer is checked against the canonical numbers the other subjects established: 21900 live.

## Terms used in this lesson
<!-- bite: 8515c97e-2429-45c6-80cc-3267f9cba518 -->

1. **Pattern**: This is a connected drawing in brackets naming nodes, relationships, labels, directions and property values to find, such as `(c:Customer)-[:PLACED]->(o:Order)`.
2. **Variable-length path**: This is a relationship pattern allowing a chain of relationships, written `[*1..3]` for one to three hops. The bound result is a path.
3. **Traversal**: This is the walk from a matched node along relationships to the nodes beyond, the graph name for following connections step by step.
4. **Aggregation**: This is reducing many matched rows to fewer by grouping, with `count`, `sum`, `avg` and `collect` collecting values per group.
5. **Detach delete**: This is deleting a node together with every relationship touching it, written `DETACH DELETE`. The blast radius is counted before it runs.

## 1. MATCH: patterns with labels, properties and direction
<!-- bite: e389ec9a-c551-422d-b38e-c625f922470e -->

A pattern is read as a sentence. Round brackets hold a node: a variable name, a colon label, and optional property values in braces. Square brackets hold a relationship: dashes and arrowheads for direction, an optional variable, a colon type and optional properties. Undirected `-[:CONTAINS]-` matches either way; [[databases/engines/neo4j/06-how-it-stores-data|lesson 06]] explains why the store makes all three readings cheap.

```cypher
MATCH (ada:Customer {name: 'Ada Okafor'})-[:PLACED]->(o:Order)-[:CONTAINS]->(d:Dish)
RETURN o.id, d.name
```

`WHERE` trims rows after matching, on node properties, relationship properties, or the existence of a further pattern with `NOT` and `EXISTS`. Filtering to live orders is the lesson's constant companion, because one seeded order is cancelled:

```cypher
MATCH (c:Customer)-[:PLACED]->(o:Order)
WHERE o.status <> 'cancelled'
RETURN c.name, count(o) AS liveOrders
ORDER BY liveOrders DESC
```

Updates ride the same patterns (`SET` a property, add or `REMOVE` a label), and deletion is lesson 03's last section: a node with relationships refuses plain `DELETE`, which is not stubbornness but the graph protecting its strings.

## 2. Variable-length paths and shortest paths
<!-- bite: bc853df9-74fc-4e8a-a6c7-85c4e7712b3a -->

A plain relationship pattern demands exactly one hop. `*1..3` between dashes relaxes the count: a chain of one to three relationships of any type, or with a type before the asterisk for one kind. `shortestPath` wraps a pattern and binds only the quickest route (or nothing, when none exists); `allShortestPaths` binds every route of that minimal length:

```cypher
MATCH path = (ada:Customer {name: 'Ada Okafor'})-[*1..3]-(n)
RETURN n, length(path) AS hops
```

The `length` of a path is its relationship count, so Ada to Chioma via Ada's order 2, the Suya dish, and Chioma's order 7 is length $4$ — two `PLACED` and two `CONTAINS` hops, the second pair walked backwards. Written-not-run syntax warning, carried openly: the exact commas and bounds inside `shortestPath(...)` for the 5.x line are queued for the first live run; the path lengths quoted here are computed in the Python model, which runs the same breadth-first search.

## 3. Aggregation: counting and summing along the walk
<!-- bite: ea79aac6-89ee-4edf-a6a8-84997abb467b -->

`RETURN` groups by whatever non-aggregated expressions it lists, and each group collects its rows. `count(x)` counts bindings, `sum` adds a numeric expression, `avg` divides the sum by the count, and `collect(x)` gathers values into a list — the graph spelling of the report the other subjects built with `GROUP BY`:

```cypher
MATCH (o:Order)-[r:CONTAINS]->(d:Dish)
WHERE o.status <> 'cancelled'
RETURN d.name, sum(r.quantity * r.priceNaira) AS takings
ORDER BY takings DESC
```

Notice the money reads off the relationship's snapshot `priceNaira`, per [[databases/engines/neo4j/02-modelling-the-data|lesson 02]]'s design, and the cancelled filter sits in `WHERE` where every reader can see it. Per-customer reports need `OPTIONAL MATCH` to keep customers with no live orders visible at zero — Ngozi, who placed none, and Musa, whose only order was cancelled — the same left-join lesson the PostgreSQL subject taught, in pattern clothing.

## 4. The friends-of-friends walk, and deleting without tears
<!-- bite: 8206b9c1-fd9f-427a-91a0-1002f417773e -->

The reference walk, adapted: customers who ordered a dish Ada also ordered, excluding Ada herself. One pattern, read left to right — out of Ada to her orders, out to the dishes, back along other orders, in to their customers:

```cypher
MATCH (ada:Customer {name: 'Ada Okafor'})-[:PLACED]->(o1:Order)-[:CONTAINS]->(d:Dish)
      <-[:CONTAINS]-(o2:Order)<-[:PLACED]-(other:Customer)
WHERE other <> ada AND o1.status <> 'cancelled' AND o2.status <> 'cancelled'
RETURN other.name, collect(DISTINCT d.name) AS sharedDishes
```

The SQL cousin needs customer–order–dishlink–order–customer joins with the same live filter threaded through two of them; the Cypher pattern states the walk once. Deletion closes the lesson with its danger counted: `DELETE` a node that still has relationships and the statement refuses; `DETACH DELETE` removes the node and every touching relationship in one motion. Deleting Order 1 that way would take $26$ nodes to $25$ and $23$ relationships to $20$ — and silently rewrite the evening's history, which is why this subject counts before it detaches.

## Worked example 1: Ada's dishes through her orders
<!-- bite: a142adc9-d1d2-4b59-aa60-11a29bb89205 -->

**Formula.** $\text{dishes} = \text{live orders by Ada}$, because each seeded order holds exactly one `CONTAINS` line.

**Knowns:** Ada placed orders 1 (Jollof), 2 (Suya) and 8 (Moi moi), all live. The pattern is `(ada)-[:PLACED]->(o)-[:CONTAINS]->(d)` with `o.status` not cancelled.

**Want:** Ada's live dish count and names $= ?$

## Worked example 1 continued: Ada's dishes through her orders
<!-- bite: d1b383e3-7bb6-4ea1-8cc7-a20302282fe8 -->

**Put in the values:** Walk Ada's three `PLACED` relationships, then each order's one `CONTAINS`:

$$1 \text{ (Jollof)} + 1 \text{ (Suya)} + 1 \text{ (Moi moi)} = \mathbf{3}$$

**3 dishes: Jollof rice, Moi moi and Suya platter** (shown in walk order in the picture). Three hops of pattern — customer, order, dish — replace the two joins a relational asking would need for the same walk, and the row count is the order count, checkable at a glance.

![A table lists Ada three live orders reaching Jollof rice, Suya platter and Moi moi through order nodes.](images/neo-03-ada-dishes.svg)

## Worked example 2: hop counts and the shortest path to Chioma
<!-- bite: 1f61c630-7e19-4457-aa69-3050b3ea75cb -->

**Formula.** Path length $=$ relationship count along the walk. Within $1..3$ hops of Ada (counting every seeded order) the model reaches $9$ distinct other nodes; Ada to Chioma shortest live path $= 4$.

**Knowns:** Undirected adjacency over all eight orders for the hop count; live orders only for the shortest path. Ada–Order 2–Suya–Order 7–Chioma is the candidate route.

**Want:** distinct nodes within 3 hops, and the Ada-to-Chioma shortest length $= ?$

## Worked example 2 continued: hop counts and the shortest path to Chioma
<!-- bite: b47413a0-5058-4b13-a284-52267f870145 -->

**Put in the values:** Hop 1 from Ada: her $3$ orders. Hop 2: each order's $1$ dish — Jollof, Suya, Moi moi ($3$ more). Hop 3: other orders touching those dishes — orders 3 and 6 via Jollof, order 7 via Suya ($3$ more).

$$3 + 3 + 3 = \mathbf{9}$$

Nine distinct nodes, and note order 6 sits among them: hop counting over *every* order includes Musa's cancelled order, which the next count excludes. For the shortest live path, walk the candidate: Ada to Order 2 ($1$), to Suya ($2$), back to Order 7 ($3$), in to Chioma ($4$).

$$\text{length} = \mathbf{4}$$

Ada to Tunde is also $4$ (via Jollof and order 3); Ada to Musa has **no live path** — his only order is the cancelled one — though the all-orders walk reaches him in $4$. Filtering is meaning, stated once more.

![A flow shows the shortest live path from Ada through order 2 and Suya platter and order 7 to Chioma in four hops.](images/neo-03-shortest-path.svg)

## Worked example 3: takings by dish and the live average
<!-- bite: 28b28b1d-da24-4045-835b-a4fe8d76ff42 -->

**Formula.** Takings by dish $= \sum \text{quantity} \times \text{priceNaira}$ over live `CONTAINS` lines grouped by dish; average order value $= \text{live takings} \div \text{live orders}$.

**Knowns:** seven live orders, canonical live total $21900$. Per-dish live sums from the model: Jollof $7500$, Suya $6000$, Fried rice $3600$, Moi moi $3600$, Beans $1200$; Pounded yam has no orders.

**Want:** the per-dish sums check, and the live average $= ?$

## Worked example 3 continued: takings by dish and the live average
<!-- bite: 417e7127-9b45-43db-912b-54c4c98bddc7 -->

**Put in the values:** Add the dish sums back as the cross-check:

$$7500 + 6000 = 13500$$
$$13500 + 3600 = 17100$$
$$17100 + 3600 = 20700$$
$$20700 + 1200 = \mathbf{21900}$$

The five groups rebuild the canonical total — two roads, one number, as in the PostgreSQL subject. The average divides:

$$\text{average} = 21900 \div 7 = \mathbf{3128.57}$$

(naira, modelled to two places; Cypher's `avg` returns the float the model computed). And `collect(d.name)` over Ada's live walk gathers her three dish names into one list per customer — aggregation's list-shaped cousin, lesson 03 section 3.

![Bars show live takings by dish with Jollof rice at 7500 ahead of Suya at 6000 and the rest below.](images/neo-03-aggregates.svg)

## Worked example 4: who else ordered Ada's dishes, and the delete that must count first
<!-- bite: 63f18304-b43d-4cd9-b286-572f8178be60 -->

**Formula.** Shared-dish customers $=$ distinct other customers on a live `CONTAINS` to any dish Ada live-ordered. Order 1 touches $3$ relationships, so plain `DELETE` refuses and `DETACH DELETE` removes $3$ with it.

**Knowns:** Ada's live dishes: Jollof, Suya, Moi moi. Live orders on those dishes by others: Tunde (Jollof, order 3), Chioma (Suya, order 7). Musa's Jollof order 6 is cancelled.

**Want:** the shared-dish customer count, and both delete effects $= ?$

## Worked example 4 continued: who else ordered Ada's dishes, and the delete that must count first
<!-- bite: 5f942dc9-1d82-4b1c-baa7-d4b6ad457534 -->

**Put in the values:** Live walkers to Ada's dishes, excluding Ada: **Tunde Bakare and Chioma Eze — $\mathbf{2}$ customers**. Count the cancelled order 6 carelessly and Musa joins them ($3$), which is exactly the error the `WHERE` in section 4 exists to prevent. The SQL cousin of this walk joins customer to order to dish-link to order to customer ($4$ joins); the pattern states it once.

For the delete: Order 1 is touched by $1$ `PLACED` (in), $1$ `CONTAINS` (out) and $1$ `HAS_PAYMENT` (out):

$$1 + 1 + 1 = \mathbf{3 \text{ relationships}}$$

Plain `DELETE` on the Order node is refused while those $3$ stand. `DETACH DELETE` would land: nodes $26 - 1 = \mathbf{25}$, relationships $23 - 3 = \mathbf{20}$ — and the evening's first order, its payment and Ada's first `PLACED` would vanish with it. Count first; detach never on autopilot.

![A table shows plain delete refused by three relationships on order one while detach delete would drop counts to 25 nodes and 20 relationships.](images/neo-03-delete-danger.svg)

## Common pitfalls
<!-- bite: 6531799e-d159-4c3b-8fce-f539607f5a2d -->

1. **Forgetting the cancelled filter.** Patterns match order 6 cheerfully. Every takings answer in this lesson differs by $1500$ between the careless and the live reading; say `o.status <> 'cancelled'` out loud in every report query.
2. **Matching undirected when direction was the question.** `-[:CONTAINS]-` finds both directions; amounts and walks that assume a direction silently double-count. Choose the arrow that matches the English sentence.
3. **Letting variable-length paths explode.** `[*1..3]` over a dense graph is a combinatorial guest list. Bound the hops, name the relationship type, and count the modelled reach first — [[databases/engines/neo4j/09-operating-it|lesson 09]] profiles what unbounded optimism costs.
4. **Using DETACH DELETE as a shortcut.** It removes the node and every relationship touching it, history included (worked example 4). Delete relationships deliberately, or archive the node, before detaching anything you still report on.
5. **Aggregating before filtering.** `sum` over all orders then subtracting the cancelled order in your head is how $23400$ slips into a live report. Filter rows in `WHERE`, then aggregate the survivors.
6. **Expecting shortestPath to respect your live rule by itself.** A shortest path over every order happily routes through cancelled order 6. Live-only shortest routes need the pattern constrained; the model's no-live-path to Musa is the warning label.

## Limits: where this lesson bends
<!-- bite: 9874e850-acaa-464a-bfe2-bc6873e2bc40 -->

- **Pattern matching sees what you draw, nothing more.** A stencil with no `Order` status condition matches cancelled history. Cypher's honesty is literal: the pattern is the contract.
- **Variable-length bounds are your brake pedal.** Unbounded `[*]` walks can return enormous path sets on dense graphs. This subject's walks stay within $6$ hops and type-named.
- **`collect` preserves walk order the model sorted.** Real result order without `ORDER BY` is unspecified; the modelled lists here are shown sorted and say so.
- **Deletes are graph surgery, not row removal.** Relationships are records with properties; detaching a hub node removes evidence from every neighbour. Count the degree ([[databases/engines/neo4j/06-how-it-stores-data|lesson 06]]) before cutting.

## Check your understanding
<!-- bite: 302d9368-ae1a-4649-87e5-cb117e402eab -->

Try each one before you open the answer.

1. <!-- q: mcq id="97b0b120" -->
   In `(ada:Customer)-[:PLACED]->(o:Order)-[:CONTAINS]->(d:Dish)`, what does each match produce?

   - [ ] One dish name per customer in the graph
   - [x] One row per Ada order-to-dish walk
   - [ ] A count of all relationships
   - [ ] Only Ada's first order

   <details><summary>Answer</summary>

   One row per walk: Ada bound once, each of her orders and its dish a row — $3$ rows live, worked example 1.
   </details>

2. <!-- q: mcq id="aa86251c" -->
   The Ada-to-Chioma shortest live path has length?

   - [ ] 2 relationships
   - [ ] 3 relationships
   - [x] 4 relationships
   - [ ] No path exists

   <details><summary>Answer</summary>

   4: Ada–Order 2–Suya–Order 7–Chioma, two `PLACED` and two `CONTAINS` hops worked backwards — worked example 2.
   </details>

3. <!-- q: mcq id="12281878" -->
   Ada's live shortest path to Musa Bello exists?

   - [ ] Yes, length 2 through Jollof
   - [ ] Yes, length 4 through cancelled order 6
   - [x] No live path: his only order is cancelled
   - [ ] Yes, length 1 by PLACED

   <details><summary>Answer</summary>

   No live path. All-orders walks reach him in $4$, but filtering to live orders leaves Musa unreachable from Ada — the filter-is-meaning example.
   </details>

4. <!-- q: mcq id="47d3609a" -->
   `avg` over the seven live orders models as which value (naira, to two places)?

   - [ ] 21900.00
   - [x] 3128.57
   - [ ] 23400.00
   - [ ] 1500.00

   <details><summary>Answer</summary>

   $21900 \div 7 = \mathbf{3128.57}$, worked example 3. The $23400$ reading is the unfiltered total trap.
   </details>

5. <!-- q: mcq id="75720317" -->
   Plain `DELETE` on Order 1 in the seeded graph…

   - [ ] Deletes the node and leaves dangling relationships
   - [x] Is refused: 3 relationships still touch it
   - [ ] Deletes only its CONTAINS
   - [ ] Succeeds and renumbers orders

   <details><summary>Answer</summary>

   Refused. Order 1 touches $1 + 1 + 1 = 3$ relationships; `DETACH DELETE` would remove node and strings together, nodes $26$ to $25$ — worked example 4.
   </details>

## Check your understanding: worked problems
<!-- bite: 8c7c71e6-5c7e-4aa8-b9c6-509979dd4d91 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="4de1d5cb" answer="7200" -->
   A live order contains Fried rice with quantity 4 and snapshot priceNaira 1800. What is that CONTAINS line value?

   <details><summary>Answer</summary>

   7200. $4 \times 1800 = \mathbf{7200}$, worked example 2's line arithmetic with fresh numbers.
   </details>

2. <!-- q: exact id="d683afef" answer="8400" -->
   Live takings come from two lines: one of 5 portions at 1500, one of 1 portion at 900. What is their sum?

   <details><summary>Answer</summary>

   8400. $5 \times 1500 = 7500$, then $7500 + 900 = \mathbf{8400}$, worked example 3's add-groups-back check.
   </details>

3. <!-- q: open id="bd14b7ae" -->
   Write the pattern-shaped question: names of customers (other than Ada) who live-ordered any dish Ada live-ordered, with the live rule stated.

   <details><summary>Answer</summary>

   Model answer: `MATCH (ada:Customer {name:'Ada Okafor'})-[:PLACED]->(o:Order)-[:CONTAINS]->(d:Dish) <-[:CONTAINS]-(o2:Order) <-[:PLACED]-(other:Customer) WHERE o.status <> 'cancelled' AND o2.status <> 'cancelled' AND other <> ada RETURN other.name` — modelled answer Tunde Bakare and Chioma Eze (2), worked example 4.
   </details>

4. <!-- q: open id="e63eb140" -->
   An order node touches 2 PLACED, 3 CONTAINS and 1 HAS_PAYMENT relationships. State the plain DELETE outcome and the DETACH DELETE landing counts from a 26-node, 23-relationship graph if this were the node.

   <details><summary>Answer</summary>

   Model answer: plain `DELETE` refuses ($2 + 3 + 1 = 6$ touching relationships). `DETACH DELETE` would land at $26 - 1 = 25$ nodes and $23 - 6 = 17$ relationships — worked example 4's counting with fresh degrees.
   </details>

## Practice: ask the evening's questions
<!-- bite: 9c7c667a-adb8-4060-ab1b-a229a98bab36 -->

1. Match Ada's live dishes through `PLACED` and `CONTAINS`; confirm $3$ rows: Jollof rice, Suya platter, Moi moi.
2. Count distinct nodes within `[*1..3]` of Ada over all orders (model: $9$) and the shortest live path Ada to Chioma (model: length $4$).
3. Aggregate live takings by dish and by customer; check both roads rebuild $21900$, and keep Musa and Ngozi visible at $0$ with `OPTIONAL MATCH`.
4. Run the shared-dish walk for Ada; confirm $2$ live fellow customers. Then attempt plain `DELETE` on Order 1 and predict the refusal before detaching anything, anywhere.

**Done when** Ada's walk returns her 3 dishes, the hop count reads 9 with the cancelled order visible in it, live takings rebuild 21900 by both groupings, the shared-dish answer is Tunde Bakare and Chioma Eze, and Order 1's delete refusal is predicted before it is seen.

## Before moving on
<!-- bite: 2a56669c-8c2c-4675-8f62-a7413a421e34 -->

You are ready for the next note when you can, without looking:

- draw a pattern and read its rows back as English;
- bound a walk, measure a shortest path, and state which orders the walk may use;
- count a delete's blast radius before running it.

**Recap:** `MATCH` binds rows by pattern shape; `WHERE` carries the live rule; variable-length and `shortestPath` make the walk itself a result (Ada to Chioma: $4$ live hops); aggregations rebuild the canonical $21900$; and deletion refuses until its $3$-relationship blast radius is faced deliberately.

**Previous:** [[databases/engines/neo4j/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/neo4j/04-indexes|04 — Indexes]]. Walking is fast from a known start; finding the start by a property value is what indexes and constraints are for.

## Related
<!-- bite: 8cda4a5b-af46-4170-a00f-1ccb068c47b3 -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], whose join questions this lesson re-asks as walks.
- The same takings as SQL windows: [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: dd047d0e-9426-4d9c-9ea6-f035f4ab360e -->

**Level:** Beginner to intermediate. Part of the Neo4j subject. Covers `MATCH` patterns with `WHERE`, variable-length paths `*1..3`, `shortestPath` and `allShortestPaths` shapes, `count`/`sum`/`avg`/`collect` aggregations over the canonical seed (live takings 21900, average 3128.57), the friends-of-friends traversal adapted from the reference (other customers sharing Ada's dishes: Tunde Bakare and Chioma Eze live), and `DELETE` versus `DETACH DELETE` with counted blast radius. Folded from the former NoSQL reference §6.1 traversal contrast, §6.3 Cypher patterns (MATCH, traversals, aggregation, update, delete) and §8's graph-decision framing, adapted to Mama Put and credited here in plain text rather than copied. **Written-not-run:** no `neo4j:5` image was present locally and nothing was pulled, so every Cypher statement (including `shortestPath` bounds spelling) is written-not-run; path lengths, hop counts and aggregates are computed by the Python model in `scripts/diagrams/db_engines_neo4j.py` (breadth-first search over the seeded adjacency) and asserted there.
