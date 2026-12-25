---
id: ffec2157-690b-471a-8aff-a62af0bf25ff
---

# Indexes

**An index in Neo4j is a lookup structure, kept per label and property, that maps a property value straight to the nodes carrying it — so a lookup by value starts at the answer instead of scanning the label.**

## Before you start
<!-- bite: b36793cf-49ba-484c-becb-31870835f455 -->

You need:

- the querying fluency of [[databases/engines/neo4j/03-querying|03 — Querying]];
- the theory counterpart first: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] owns what an index is and the prefix rule for composite keys. This lesson teaches Neo4j's property indexes, composite indexes, full-text index and unique constraints, and links back instead of repeating B-tree theory.

**After this lesson you will be able to:**

1. create a property index with `CREATE INDEX … FOR (n:Label) ON (n.prop)` and read `SHOW INDEXES` shapes;
2. use a composite index under the prefix rule: leading columns usable, later columns only with their leaders;
3. declare a unique constraint and state its second job: making [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s `MERGE` races refuse;
4. query a full-text index with `db.index.fulltext.queryNodes` and read its scored rows.

**How to study it:** predict touched-entry counts before reading them. Every index statement, constraint refusal and full-text score here is written-not-run; the entry counts are modelled in Python over the seeded labels.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What indexes in Neo4j are
<!-- bite: 0782a6ba-71a4-41c3-bf95-0f262374fbe0 -->

Walking from Ada is instant, but finding Jollof rice by name means checking every dish — what does Neo4j keep so property lookups start directly, and what rule does a composite index impose? Traversal ([[databases/engines/neo4j/03-querying|lesson 03]]) is already fast once you hold a node; indexes serve the other half of querying, arriving at the first node. `CREATE INDEX dish_name FOR (d:Dish) ON (d.name)` declares that every dish name is findable directly, and the server then maintains that map on every write to dishes, the same bargain every engine subject strikes: faster reads, paid for at write time and in storage.

Three further shapes complete the lesson. A **composite index** orders several properties together — `(city, name)` on customers — and serves lookups on a *prefix* of that order, the host subject's rule in Neo4j dress. A **unique constraint** is an index with a refusal attached: no two customers may share a phone, which [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]] needs before `MERGE` can be trusted under concurrency. A **full-text index** tokenises text properties so name searches match by word and return scores, the `queryNodes` shape lesson 04's last section writes.

## Think of it like this
<!-- bite: 514d929b-ab8b-4959-8d25-48dafc452cef -->

Think of each index as the shop's card box by the counter. For every dish, a card filed under its name points to the dish's hook: "Jollof rice" on the card, the hook behind it. Finding Jollof is one card-pull instead of trying every hook on the wall. A composite card box files by city first and name second, like a phone book by surname then first name — you can find the Lagos page without a name, but a first name alone sends you through the whole book. The unique constraint is the clerk's rule painted on the box: no two customer cards carry the same phone number, whatever either customer claims.

**Where the picture stops working.** Card boxes do not maintain themselves, and the painter's rule is only as strong as the moment the card is filed. Neo4j maintains every declared index on every write, at write-time cost the model counts in entries touched; and a unique constraint refuses at commit, so two simultaneous filings can both look clean until one lands — which is precisely [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s race, arriving on schedule.

## Where we stopped
<!-- bite: 29b4df65-dc48-4fd0-8db3-fbed5547f64e -->

[[databases/engines/neo4j/03-querying|Lesson 03]] ended with walks that all started from a node already in hand (Ada by name was matched, not looked up). This lesson builds the arrival structures: one property index, one composite, one unique constraint and one full-text index over the same seeded graph, 26 nodes and 23 relationships.

## Terms used in this lesson
<!-- bite: fde8fea7-2f9b-457d-afd2-b0c61a7b2418 -->

1. **Property index**: This is a lookup from a property value on a labelled node to the nodes carrying it, declared `FOR (n:Label) ON (n.prop)` and maintained on every write.
2. **Composite index**: This is one index over several properties in a declared order, such as `(city, name)`. It serves lookups on a prefix of the order.
3. **Prefix rule**: This is the composite-index law: leading properties are directly usable; a later property is usable only with all its leaders present in the lookup.
4. **Unique constraint**: This is a declared rule that no two nodes of a label share a property value. It also creates an index and refuses violating commits.
5. **Full-text index**: This is a tokenising index over text properties returning scored matches, queried with `db.index.fulltext.queryNodes`.

## 1. Property indexes: arrive by value
<!-- bite: 8d19af4f-e636-41dc-9198-ea256644426f -->

Declare the index per label and property; Neo4j words it as a `FOR … ON …` sentence naming exactly which map to keep:

```cypher
CREATE INDEX dish_name FOR (d:Dish) ON (d.name)
CREATE INDEX customer_phone_lookup FOR (c:Customer) ON (c.phone)
SHOW INDEXES
```

`SHOW INDEXES` lists what exists with its kind and state (written-not-run output shape). With the name index live, a lookup for Jollof rice seeks its $1$ entry; without it, the same question label-scans all $6$ dishes. Neither is wrong — the index is a price choice: this subject's seed is tiny, so the modelled difference $6 - 1 = 5$ entries touched is a teaching number, and the habit (look up by indexed property in hot paths, scan in cold ones) is the lesson. [[databases/engines/neo4j/09-operating-it|Lesson 09]]'s `PROFILE` reads the difference back as operator shapes.

## 2. Composite indexes and the prefix rule
<!-- bite: 5699de51-2c76-4a05-a8fb-150f1b4cd41a -->

Order matters because the index's entries are sorted by the whole declared sequence. `(city, name)` on customers sorts Enugu before Ibadan before Kano before Lagos, and within Lagos, Ada before Chioma. A lookup giving only `city = 'Lagos'` lands on the contiguous Lagos block of $2$ entries. A lookup giving only `name = 'Ada Okafor'` has no leading value to land on: it models as inspecting all $5$ entries and filtering — the host subject's prefix rule, unchanged by the engine wearing it.

```cypher
CREATE INDEX customer_city_name FOR (c:Customer) ON (c.city, c.name)
MATCH (c:Customer {city: 'Lagos'}) RETURN c.name
MATCH (c:Customer {name: 'Ada Okafor'}) RETURN c.city
```

The first match is the prefix block; the second is the full-book search. Composite indexes are therefore designed from the left: the property your queries most often give becomes the leader, whatever a tidy alphabetical instinct prefers.

## 3. Unique constraints: an index with a refusal
<!-- bite: b7db1255-5e88-4ee1-83f4-51f4f539021b -->

A unique constraint declares a value owned by at most one node of its label. It creates its index and turns writes that would duplicate the value into refusals:

```cypher
CREATE CONSTRAINT customer_phone_unique
FOR (c:Customer) REQUIRE c.phone IS UNIQUE
```

Five seeded phones are distinct, so the constraint lands clean on the model. Its second job is the reason this section stands before transactions: [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s `MERGE` find-then-create races are harmless exactly when a unique constraint on the find key makes the loser's create refuse at commit. Write-time cost is real — every customer write now maintains the phone index and checks it — and that is the bargain stated plainly: uniqueness you can act on, paid per write.

## 4. Full-text indexes: matching by token, scored
<!-- bite: e861c4fe-a75c-499e-a694-37ba2544c09b -->

Name lookups by exact value serve `name = 'Jollof rice'`; word questions ("dishes mentioning rice") want tokens. A full-text index tokenises the listed text properties and answers with scores:

```cypher
CREATE FULLTEXT INDEX dish_name_search
FOR (d:Dish) ON EACH [d.name]
CALL db.index.fulltext.queryNodes('dish_name_search', 'rice')
YIELD node, score
RETURN node.name, score ORDER BY score DESC
```

On the model, the token `rice` matches $2$ dish names — Jollof rice and Fried rice — and returns them with scores whose ordering this subject does not invent beyond the shape: written-not-run, first live run to compare. Full-text answers "aboutness by word", property indexes answer "exactly this value"; choosing between them is choosing which English question you are asking.

## Worked example 1: one lookup: scan six, seek one
<!-- bite: 219fd931-ef4b-4c26-a2ce-e403a2901ddb -->

**Formula.** Entries touched by value $= 6$ under a label scan over Dish, $1$ under a name-index seek. Saving $= 6 - 1$.

**Knowns:** six seeded dishes, one name asked for (Jollof rice). Index declared `FOR (d:Dish) ON (d.name)`.

**Want:** both touched counts and the saving $= ?$

## Worked example 1 continued: one lookup: scan six, seek one
<!-- bite: 1aac02af-fc0c-4d0e-b42e-600e480a1db7 -->

**Put in the values:** Scan: check Jollof? no. Beans? no. Pounded yam? no. Suya? no. Fried rice? no. Moi moi? no — until the right hook, $6$ entries inspected in the worst ordering, $\mathbf{6}$ modelled.

Seek: pull the `Jollof rice` card, follow to its hook: $\mathbf{1}$ entry.

$$6 - 1 = \mathbf{5}$$

Five entries not touched, on a six-dish teaching graph. At menu scale the same subtraction is the whole point of lesson 04 in every engine subject, and `PROFILE` in [[databases/engines/neo4j/09-operating-it|lesson 09]] shows the two operator shapes that produce these counts.

![A table compares a label scan touching six dish entries against an index seek touching one entry for Jollof rice.](images/neo-04-index-seek.svg)

## Worked example 2: the composite prefix, Lagos found and name-only not
<!-- bite: 0b401b76-f8ef-4e60-bbe4-705e51523861 -->

**Formula.** Prefix block $=$ entries whose leading property equals the asked city. Lagos $= 2$ contiguous entries of $5$; name-only usable prefix $=$ none, modelled scan $= 5$.

**Knowns:** composite `(city, name)` sorted: Enugu/Ngozi, Ibadan/Tunde, Kano/Musa, Lagos/Ada, Lagos/Chioma.

**Want:** prefix hits for Lagos, and entries inspected for name-only $= ?$

## Worked example 2 continued: the composite prefix, Lagos found and name-only not
<!-- bite: c64ac982-e7bc-4241-97f0-349d618f8270 -->

**Put in the values:** City prefix: land on the Lagos block and read its $\mathbf{2}$ entries — Ada Okafor, Chioma Eze — in order, stopping where Lagos stops.

Name-only: no city value, no landing point. Inspect every entry and filter: $\mathbf{5}$ inspected, $1$ kept.

$$2 + 3 \text{ other entries} = \mathbf{5}$$

for the name-only scan's total inspection. The asymmetry is the prefix rule made countable: leaders open doors, followers only refine rooms behind them.

![A table lists composite index entries sorted by city then name with the two Lagos entries highlighted as the prefix block.](images/neo-04-composite-prefix.svg)

## Worked example 3: the second phone refused
<!-- bite: d5bb7a7e-7831-43ea-8c86-5e2a6b3bf852 -->

**Formula.** A unique constraint on `(Customer, phone)` admits $1$ node per phone value. Seed phones distinct $= 5$; a duplicate create lands $0$ new nodes.

**Knowns:** Ada holds phone `08030000001`. A second create attempts the same phone under a different name.

**Want:** new nodes landed by the duplicate attempt $= ?$

## Worked example 3 continued: the second phone refused
<!-- bite: f4a393cf-407f-4d90-85b7-d8e53c591037 -->

**Put in the values:** The attempt reaches commit carrying a phone already owned. The constraint fires:

$$\text{landed} = \mathbf{0}$$

Zero new nodes, the original Ada untouched. Without the constraint the same attempt lands $1$ — a second "Ada" by phone, found by every later phone `MERGE` as an ambiguity [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]] must then clean up. The index underneath makes the check a seek; the constraint on top makes it a law.

![Boxes show a second customer node with Ada phone refused by the unique constraint so zero new nodes land.](images/neo-04-unique-phone.svg)

## Worked example 4: token rice in dish names
<!-- bite: 5e087f7b-25c9-463b-829c-bbd55c163f57 -->

**Formula.** Full-text matches $=$ dishes whose indexed name contains the token. Names containing rice $= 2$ of $6$.

**Knowns:** full-text index over `Dish.name` tokens. Query token: `rice`. Dish names: Jollof rice, Beans and plantain, Pounded yam and egusi, Suya platter, Fried rice, Moi moi.

**Want:** the matching dishes and their count $= ?$

## Worked example 4 continued: token rice in dish names
<!-- bite: c5ce9d3f-f245-449a-a407-6c519f766e9d -->

**Put in the values:** Tokenise each name and test for `rice`: Jollof **rice** yes; Beans and plantain no; Pounded yam and egusi no; Suya platter no; Fried rice **yes**; Moi moi no.

$$\text{matches} = \mathbf{2}$$

**Jollof rice and Fried rice**, returned by the `queryNodes` shape with scores (written-not-run; the model asserts the match set, never a score value). Exact-value questions belong to the property index of worked example 1; word questions belong here. Same graph, two arrival doors, chosen by the English asked.

![A table shows the full-text token rice matching Jollof rice and Fried rice among the six dish names.](images/neo-04-fulltext-rice.svg)

## Common pitfalls
<!-- bite: a15d7cb4-ca5f-4041-a0f4-e5678ebabf8a -->

1. **Indexing without a query to serve.** Every index charges every write. The modelled $5$-entry saving is earned only by lookups that actually ask; speculative indexes are rent with no tenant.
2. **Designing a composite right-to-left.** `(name, city)` cannot serve city-only lookups by prefix. Order columns by what queries give first, not by what looks tidy — worked example 2.
3. **Treating a unique constraint as validation polish.** Its load-bearing job is concurrency: it is what makes [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s `MERGE` losers refuse instead of duplicate. Skipping it reopens the race.
4. **Expecting full-text scores to be portable numbers.** Scores order matches; their scale is engine-and-configuration shaped. This subject asserts match sets ($2$ for rice), never score values.
5. **Forgetting indexes cover one label.** `FOR (d:Dish) ON (d.name)` says nothing about orders. A property that migrates between labels needs its index thought per label.
6. **Reading SHOW INDEXES shapes as guarantees.** The listing proves declarations exist. Whether the planner used the seek for your query is `PROFILE`'s answer ([[databases/engines/neo4j/09-operating-it|lesson 09]]), not the listing's.

## Limits: where this lesson bends
<!-- bite: 57a71bbd-fbe1-44db-b8a3-a1563efc4f01 -->

- **Seed-scale savings are teaching numbers.** Six dishes make $6$-against-$1$ a visible lesson, not a production measurement. The subtraction shape, not its size, is what transfers.
- **Constraints enforce only what is declared.** Neo4j otherwise stores a dish without `priceNaira` happily. This subject declares phone uniqueness; property presence and formats remain application discipline, queued for later subjects.
- **Full-text tokenisation is configuration-shaped.** Stemming, stop words and scoring differ by settings this subject does not tune. Match sets on the seed are modelled; live token behaviour is queued.
- **Every arrival structure is write-maintained.** Property, composite, unique-backed and full-text indexes all charge writes. [[databases/engines/neo4j/09-operating-it|Lesson 09]] monitors that bill as latency under pressure.

## Check your understanding
<!-- bite: 2a5bbe1b-3e71-4893-9c98-a9a3b1d52b85 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b137ccc5" -->
   A name lookup for Jollof rice models as touching how many entries with the dish_name property index, against 6 for a scan?

   - [ ] 6 with the index, 1 without
   - [x] 1 with the index, 6 without
   - [ ] 3 either way
   - [ ] 0 with the index: it caches the dish

   <details><summary>Answer</summary>

   1 with the seek, 6 under the scan — saving $\mathbf{5}$ entries, worked example 1.
   </details>

2. <!-- q: mcq id="591c7a0f" -->
   On the `(city, name)` composite index, a lookup giving only `name`…

   - [ ] Uses the index fully, name is in it
   - [x] Has no usable prefix and models as scanning all 5 entries
   - [ ] Is refused by the server
   - [ ] Uses it backwards from the name end

   <details><summary>Answer</summary>

   No usable prefix: $\mathbf{5}$ entries inspected and filtered. Leaders open doors; followers alone do not — worked example 2.
   </details>

3. <!-- q: mcq id="9b470d55" -->
   The lesson's unique constraint is declared on which pair?

   - [ ] (Dish, name)
   - [ ] (Order, id)
   - [x] (Customer, phone)
   - [ ] (Payment, amountNaira)

   <details><summary>Answer</summary>

   `(Customer, phone)`. Five distinct seed phones land clean, and duplicates land $\mathbf{0}$ new nodes — worked example 3.
   </details>

4. <!-- q: mcq id="8f0fdf85" -->
   Why does lesson 04 place the unique constraint before [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]]'s transactions?

   - [ ] Constraints expire after transactions
   - [x] MERGE races need a constraint to make the loser refuse instead of duplicate
   - [ ] Indexes stop working inside transactions
   - [ ] Transaction logs require constraints

   <details><summary>Answer</summary>

   The constraint is the race-closer: with it, concurrent `MERGE` losers refuse at commit; without it, both create — section 3, [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]].
   </details>

5. <!-- q: mcq id="53c61742" -->
   The full-text query for token `rice` over dish names models as matching…

   - [ ] All six dishes
   - [ ] Jollof rice only
   - [x] Jollof rice and Fried rice (2)
   - [ ] No dishes: names are not text

   <details><summary>Answer</summary>

   $\mathbf{2}$ matches: Jollof rice and Fried rice, worked example 4. Scores order them live; the model asserts only the match set.
   </details>

## Check your understanding: worked problems
<!-- bite: 5f8596b5-3405-42ba-b1f7-6fbf7b6ea0a9 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="c17375d3" answer="5" -->
   A composite (city, name) index query gives name only, modelled as inspecting every entry. The Lagos prefix block holds 2 entries. How many entries does the name-only scan inspect in total on the 5-customer seed?

   <details><summary>Answer</summary>

   5. Name-only has no prefix, so all entries are inspected: $2$ Lagos entries plus the other $3$ equal $\mathbf{5}$ — worked example 2.
   </details>

2. <!-- q: open id="3bc9f890" -->
   State the index declaration that serves "find a dish by exact name" and the touched-entry model for Jollof rice against a scan.

   <details><summary>Answer</summary>

   Model answer: `CREATE INDEX dish_name FOR (d:Dish) ON (d.name)`; the seek touches $1$ entry against $6$ scanned, saving $5$ — worked example 1.
   </details>

3. <!-- q: open id="05daaa4e" -->
   A second Customer node is created with phone 08030000001, which Ada already holds, under the lesson's unique constraint. State the landed count and the clause that fired.

   <details><summary>Answer</summary>

   Model answer: $\mathbf{0}$ new nodes land. The unique constraint `(Customer, phone)` refuses at commit — worked example 3.
   </details>

4. <!-- q: open id="b412a350" -->
   Which queries belong to the full-text index rather than the name property index, answered with the rice example?

   <details><summary>Answer</summary>

   Model answer: word questions — "dishes whose name mentions rice" (`queryNodes` token `rice`, $2$ modelled matches) — rather than exact-value questions (`name = 'Jollof rice'`, one seek). Worked example 4 versus worked example 1.
   </details>

## Practice: declare the arrival structures
<!-- bite: 8e27c8b6-009b-4245-997f-9e868d1edfa1 -->

1. Create the `dish_name` property index and the `(city, name)` composite index; predict Lagos prefix hits ($2$) and name-only inspections ($5$) before running anything.
2. Declare the customer phone unique constraint on the seeded phones; attempt a duplicate phone and predict $0$ landed nodes.
3. Create the full-text index over dish names and run the `queryNodes` shape for `rice`; compare match sets with the model ($2$ dishes), scores aside.
4. List indexes with `SHOW INDEXES` and match each listing row to a declaration you wrote.

**Done when** the seek models at 1 entry against 6 scanned, the Lagos block reads 2 contiguous prefix hits with name-only inspecting all 5, the duplicate phone lands 0 nodes, and token rice matches exactly Jollof rice and Fried rice.

## Before moving on
<!-- bite: 76f3206d-fd06-401e-a60e-62a822429aa3 -->

You are ready for the next note when you can, without looking:

- declare a property index in `FOR … ON …` words;
- apply the prefix rule to a composite lookup and count both entries touched;
- explain what a unique constraint buys [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]] beyond a fast lookup.

**Recap:** Property indexes turn value lookups into seeks ($6$ scanned against $1$ sought); composites serve prefixes (Lagos $= 2$ contiguous of $5$); unique constraints both index and refuse — the refusal [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]] leans on; full-text indexes answer by token with scores (rice $= 2$ dishes). Every structure charges writes, modelled here before any server bill arrives.

**Previous:** [[databases/engines/neo4j/03-querying|03 — Querying]].

**Next:** [[databases/engines/neo4j/05-transactions-and-concurrency|05 — Transactions and Concurrency]]. Arrival is solved; now two writers at once — implicit and explicit transactions, `MERGE` and its race, guarded writes.

## Related
<!-- bite: 8b6fd65c-8a06-4db8-b5b6-90c13263518d -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], whose prefix rule this lesson wears.
- The same arrival problem with B-trees: [[databases/engines/postgresql/04-indexes|PostgreSQL 04 — Indexes]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: f3989099-3169-42cc-9836-fc6579b6d71c -->

**Level:** Intermediate. Part of the Neo4j subject. Covers property indexes (`CREATE INDEX … FOR (n:Label) ON (n.prop)`), composite multi-property indexes with the prefix rule modelled on seeded city/name entries (Lagos block 2 of 5), unique constraints as index-plus-refusal (Customer phone, the concurrency reason [[databases/engines/neo4j/05-transactions-and-concurrency|lesson 05]] needs), and the full-text index with `db.index.fulltext.queryNodes` shape (token rice, 2 modelled matches). Folded from the former NoSQL reference §6.4 (property indexes, composite index, full-text index, unique constraints, `SHOW INDEXES`), adapted to the canonical seed and credited here in plain text rather than copied. **Written-not-run:** no `neo4j:5` image was present locally and nothing was pulled, so declarations, refusals and scores are written shapes; touched-entry counts and match sets are asserted by the Python model in `scripts/diagrams/db_engines_neo4j.py` (5.x spellings including `ON EACH` are queued for the first live run).
