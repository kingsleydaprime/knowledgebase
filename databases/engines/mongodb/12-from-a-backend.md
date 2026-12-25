---
id: cab224d5-01d1-4f01-a01d-aa32e02e66ab
---

# From a Backend

**Using MongoDB from a backend is holding a pooled connection to the server in each process, sending it typed parameters and guarded operations, and changing document shapes by expand-contract migrations recorded in a collection.**

## Before you start
<!-- bite: 3aacea3d-11a6-4961-a759-d91007bdf7a1 -->

You need:

- the operating budgets from [[databases/engines/mongodb/11-operating-it|11 — Operating It]], whose stated 500-connection cap this lesson spends from the client side;
- the theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for connection discipline in the large. This lesson teaches MongoDB driver shapes, guarded updates in code, input typing, and document migrations, and links back instead of repeating the theory.

**After this lesson you will be able to:**

1. state a pool budget per process and multiply it by copies against a stated cap;
2. write the guarded take as one backend update and read its empty result correctly;
3. refuse operator-shaped user input by validating types before values reach a query;
4. run an expand-contract migration over documents in batches, idempotently.

**How to study it:** predict claims, portions, matches and batches before each example. No driver, server or application ran while writing: code is taught as shapes to verify, and every count is a Python model asserted in the diagram script, with driver behaviour queued for its first live run.

## What using MongoDB from a backend is
<!-- bite: 733a9846-6c73-4dbd-b3ae-30e757719a75 -->

The server-side budgets meet the client that spends them, so how does application code pool connections, guard its updates, refuse shaped attacks, and migrate documents safely? The driver maintains the pool; your code decides its size, its timeouts and its retry behaviour, and those decisions multiply by process copies into the server budget [[databases/engines/mongodb/11-operating-it|lesson 11]] counted. Documents reaching the server should already be the right types and the right shape: the server's validator from [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] is the backstop, never the plan, and a value of the wrong type is refused in your code, where the refusal can say why.

## Think of it like this
<!-- bite: 0c8c06ae-858b-4bb8-90ef-b02023c64e03 -->

Think of each backend copy as a counter clerk with a bundle of order pads — the connection pool — shared among the customers that clerk serves. One clerk with twenty-five pads serves a queue; ten clerks each assuming twenty-five pads promise the kitchen two hundred and fifty pads it may not have. The guarded take is the clerk checking the portions board and crossing portions off in the same motion, never reading the board, walking away, and crossing later.

**Where the picture stops working.** Paper pads cannot be tricked into handing over every order by a customer who phrases the request as an object instead of a phone number, and paper forms cannot be backfilled in batches while the shop trades. Typed parameters and staged migrations are machinery beyond the counter picture, and each has a failure count in the worked examples.

## Where we stopped
<!-- bite: 18b6cd1a-1358-4771-a7ca-aff84479a9f9 -->

[[databases/engines/mongodb/11-operating-it|Lesson 11]] ended with modelled server budgets: a stated cap of 500 claimed at 200 by three copies, profiler rankings, and index counters whose zeros demand investigation. This lesson is the other side of that budget. The seed stands at Fried rice 9 portions for the guarded take in code, five customers with patterned teaching phones for the injection model, and six dishes awaiting the migration backfill.

## Terms used in this lesson
<!-- bite: 6454dc35-8485-44bc-9f76-08c2ea5413ae -->

1. **Driver**: This is the client library in the application, here the Node.js MongoDB driver shape, maintaining pools and sending operations.
2. **Pool**: This is a process-local bundle of reusable connections, sized by a maximum such as `maxPoolSize`.
3. **Parameter**: This is a value sent separately from the operation shape, so data can never be read as instructions.
4. **Expand-contract**: This is migrating by first widening the shape both versions tolerate, backfilling, switching reads, and only then narrowing.
5. **Migration record**: This is a document in a `migrations` collection naming an applied change, making reruns apply nothing new.

## 1. Connection strings, pools and the multiplied budget
<!-- bite: 64c6f9c5-4bf4-4e42-8e02-bcd01c326c77 -->

The connection shape, in native driver idiom as a written form to verify live:

```javascript
import { MongoClient } from "mongodb"

const client = new MongoClient(process.env.MONGODB_URI, {
  maxPoolSize: 25,
  serverSelectionTimeoutMS: 5000,
  retryWrites: true
})
await client.connect()
const db = client.db("mama_put")
```

The URI lives in the environment, never in code committed to version control, and names host, port, database and credentials the way [[databases/engines/mongodb/01-installing-mongodb-and-connecting|lesson 01]]'s connection did. `maxPoolSize` caps this process's bundle; a request beyond it waits for a returned connection or times out by the stated rules, rather than opening unbounded conversations. Selection timeout bounds how long the driver searches for a reachable server before failing honestly. Retryable writes, where the server supports them, retry single operations whose outcome is ambiguous — a behaviour to verify on your driver version, and never a substitute for the transaction retries of [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]].

The object-relational mapper's document cousin is also common in Node backends: a schema-shaped model layer over this same driver, with populations that resolve references in code. The reference material teaches that layer's schema, virtual and population shapes; this subject names it as an option and builds its backend contract on the native shapes, because the guarded update, the typed parameter and the batch migration are clearer unhidden. Whichever layer a team chooses, the pool arithmetic is identical: pools are per process, copies multiply.

## 2. Parameters, guards, and refusing shaped input
<!-- bite: 2abdc103-d7c6-4a0b-a8a7-849d0fdb16b5 -->

The guarded take from [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]], as the backend writes it:

```javascript
const dish = await db.collection("dishes").findOneAndUpdate(
  { _id: dishId, portions_left: { $gte: qty } },
  { $inc: { portions_left: -qty } },
  { returnDocument: "after" }
)
if (!dish) {
  // the guard failed: no document matched, nothing was taken
}
```

Values travel as parameters in the operation document — `dishId` and `qty` are data with types, not text spliced into a query string — so a crafted value stays a value. The empty result is a first-class answer: the backend maps it to its not-enough-portions refusal, with no second read and therefore no race for a rival clerk to win between check and change.

The standing danger in document backends is shaped input: user-supplied JSON arriving where a scalar belongs, so a phone lookup receives an operator object instead of a number string and matches far more than its caller. The defence is type validation before the query is built: the phone parameter must be a string of the expected shape, the quantity a bounded integer, the identifier a valid identifier value. Worked example 3 counts the modelled difference between letting the object through and refusing it by type. A schema layer helps, and the server validator backstops it, but the refusal belongs in boundary code where error messages are yours to write.

## 3. Migrations for documents: expand, backfill, contract
<!-- bite: 4cdff687-0ab1-4a93-b6b4-38b29576f6b2 -->

Documents tolerate shape change more loosely than tables, and loose is not the same as safe: old and new backend copies run side by side during a deploy, and each must read documents the other wrote. The expand-contract sequence keeps every intermediate state readable:

1. **Expand.** Widen what is tolerated: new code writes the new field, such as a dish `description`, while still writing everything the old shape required, and readers accept both shapes.
2. **Backfill in batches.** Fill the new field on existing documents in small id-ordered batches — two dishes at a time in the worked model — recording the migration in the `migrations` collection so a rerun finds it applied and does nothing.
3. **Switch reads.** Once every copy reads the new field when present, deploy the switch; documents not yet backfilled stay readable through the old field.
4. **Contract.** Only after backfill covers all documents and every running copy reads the new shape, tighten the validator to require the field, via a collection-modification documenting the new rule, and stop writing the old one.

Validators from [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] tighten at the contract step, not before: requiring a field that old documents lack would refuse unrelated writes across the fleet. Batch size is a budget decision — each batch is a few writes against the rush-hour server — and idempotence is the property that makes an interrupted backfill resume instead of restart. Polyglot questions, where a second store mirrors these documents, multiply every step by a synchronisation duty; the reference material's caution about that cost is adopted here as a limit, stated in the closing section.

## Worked example 1: spend the pool budget from the app side
<!-- bite: 13022f37-9a3a-40a4-8cf7-f0a80137d93c -->

**Formula.** Claimed $=$ copies $\times$ `maxPoolSize`, plus other processes; headroom $=$ stated cap $-$ claimed.

**Knowns:** the stated modelling cap from [[databases/engines/mongodb/11-operating-it|lesson 11]] is 500 connections. Four app copies pool 25 each; one worker pools 25.

**Want:** total claimed and headroom $= ?$

## Worked example 1 continued: spend the pool budget from the app side
<!-- bite: 88de620a-ee52-4554-82da-ab8fec7399a6 -->

**Put in the values:** app copies claim $4 \times 25 = 100$, the worker adds 25, for $\mathbf{125}$ claimed and $500 - 125 = \mathbf{375}$ headroom against the stated cap. The same arithmetic read from the server side in [[databases/engines/mongodb/11-operating-it|lesson 11]] claimed 200 at larger pools; both readings are true of their stated configurations, and neither cap nor pool is a measured default. No driver ran behind these counts: they are the budget the code in section 1 must be configured to obey, verified when a live pool reports its own size.

![A backend connection budget against a stated cap of 500: four copies of 25 plus a worker of 25 claim 125, modelled config.](images/mongo-10-pool-budget.svg)

## Worked example 2: the guarded take in code
<!-- bite: 3811f8e7-2b22-40cb-9b2c-203cec026014 -->

**Formula.** One guarded update: match when portions $\ge$ quantity, decrement in the same step, charge $\text{quantity} \times \text{price}$; no match returns no document and charges nothing.

**Knowns:** Fried rice stands at 9 portions in the seed, price 1,800. Attempts modelled in code order: take 2; then take 99.

**Want:** documents returned, charge, and portions after $= ?$

## Worked example 2 continued: the guarded take in code
<!-- bite: ca5272e4-b6ce-42e4-99ab-c9b2618c566a -->

**Put in the values:** take 2 matches the guard in the modelled store and returns **1 document**, charging $2 \times 1800 = \mathbf{3600}$ naira and leaving $9 - 2 = \mathbf{7}$ portions, which is exactly the document the backend then totals the order from. Take 99 afterwards matches nothing, returns **0 documents**, and leaves 7 portions and any uncharged order untouched. No driver ran behind this model; section 2's update is its server form, and its empty-result mapping to a refusal is the backend contract to verify first on a live run, before any concurrency claim is layered on it.

![The guarded take from application code on the modelled store: Fried rice from 9 portions, take 2 leaves 7, take 99 returns nothing.](images/mongo-10-guarded-take.svg)

## Worked example 3: the shaped-input refusal, counted
<!-- bite: dc82c747-9637-4e54-bfee-c3f5ac62bbdd -->

**Formula.** Matches under an object filter $=$ customers satisfying the operator; matches under a typed string $=$ customers whose phone equals it. Boundary validation keeps only the second row of that table reachable.

**Knowns:** five modelled customers with the seed phones. A lookup receives, in one case, Ada's exact phone string; in the other, a user-shaped object asking for phone not-equal to null.

**Want:** matches under each supplied filter $= ?$

## Worked example 3 continued: the shaped-input refusal, counted
<!-- bite: e018a66e-d4c1-4e7e-abbd-9a47c03ec119 -->

**Put in the values:** the exact string matches **1** customer. The object filter matches **5 of 5**, every customer whose phone is present — in a login-shaped lookup, the first of those matches is the account an attacker is handed. The Python model counts those matches over the seed phones; no server was queried. The fix counted here is procedural, not arithmetic: validate that the parameter is a string of phone shape before building any filter, refuse the object at the boundary with your own message, and the second row of the table becomes unreachable rather than merely unwise.

![What reaches the filter decides the matches: an exact phone string matches one customer, an operator object matches five, modelled matching.](images/mongo-10-injection.svg)

## Worked example 4: backfill six dishes in three batches
<!-- bite: 45cfda08-4fd1-4779-8cf3-ecb606d97b61 -->

**Formula.** Batches $=$ documents divided by batch size, rounded up; a recorded migration makes a rerun apply $0$ new migrations.

**Knowns:** 6 seed dishes need the expanded `description` field backfilled, in batches of 2 documents in id order. The migration is recorded once in the `migrations` collection.

**Want:** batch sizes, batch count, and applications on rerun $= ?$

## Worked example 4 continued: backfill six dishes in three batches
<!-- bite: 78c9e04f-045a-4281-a6d5-65797558f694 -->

**Put in the values:** batches are $[2, 2, 2]$ — **3 batches** covering $2 + 2 + 2 = \mathbf{6}$ dishes, each batch writing the new field while the old shape still reads. On rerun, the migration record is found, so new applications are $\mathbf{0}$ and no document is rewritten. Only after this backfill and a read switch do contract steps tighten the validator. Batch counts are the Python model; the live habits to verify are batch interruption amid a deploy and rerun idempotence against the record, both queued in the practice.

![Backfilling six dishes two at a time under expand-contract: three batches of two, rerun applies none, modelled batches.](images/mongo-10-backfill-batches.svg)

## Common pitfalls
<!-- bite: c6818d3a-2a59-474c-88eb-601e7fc2caf0 -->

1. **Sizing pools per process and forgetting copies.** Four copies at 25 claim 100 before the worker. Pools are multiplied by deployment shape, exactly as worked example 1 counts.
2. **Reading, deciding, then writing in backend code.** Between the read and the write a rival takes the last portions. Guard inside the update's own filter, as worked example 2 does.
3. **Letting request JSON build filters.** An operator object where a phone string belongs matched 5 modelled customers against 1. Validate types at the boundary, always.
4. **Tightening a validator before backfill.** Requiring a field old documents lack refuses innocent writes fleet-wide. Contract only after expand and backfill cover every document.
5. **Treating retryable writes as transactions.** Single-operation retries do not make three writes atomic; multi-document work keeps [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]]'s session discipline.
6. **Committing connection strings.** URIs carry credentials. They live in the environment, and a leaked one is rotated, not merely deleted from history.

## Limits: where the backend contract bends
<!-- bite: ba222d5d-98e9-494f-80b8-165d7e9e8b2c -->

- **Driver shapes are unverified here.** Option names, pool waiting behaviour and retry semantics are written forms for the pinned line's driver, queued for a first live application run; no client connected while writing.
- **A schema layer hides and helps in equal measure.** Modelled populations and hooks can obscure which operations actually run; whichever layer is chosen, the guarded-update and typed-parameter contracts remain yours to test.
- **Migrations multiply across stores.** If another database mirrors these documents, every expand-contract step owes a synchronisation twin, and cross-store consistency becomes application duty — the polyglot cost the reference material warns about, adopted here as a limit rather than a design.
- **Validators backstop, they do not befriend.** Boundary validation gives errors users can act on; server refusal wording is a log line, not a user message.

## Check your understanding
<!-- bite: fea47a6b-8cb6-4cfb-aa38-b5fa67267e27 -->

Try each one before you open the answer.

1. <!-- q: exact id="c5bac3e7" answer="125" -->
   Against a stated cap of 500, four app copies pooling 25 plus a worker pooling 25 claim how many connections?

   <details><summary>Answer</summary>

   125. $4 \times 25 + 25 = 125$, leaving 375 headroom on the modelled budget of worked example 1.
   </details>

2. <!-- q: mcq id="041735be" -->
   The guarded take returns no document. What should the backend conclude?

   - [ ] The dish does not exist, certainly
   - [x] The guard failed, nothing was taken, and the refusal path applies
   - [ ] Retry the same update until it matches
   - [ ] Read portions and write them back manually

   <details><summary>Answer</summary>

   An empty guarded result means the filter, identifier and portions condition together, matched nothing. Absence of the dish and failure of the guard share that shape, and neither licenses a manual read-write race as the fix.
   </details>

3. <!-- q: open id="9842bcda" -->
   A login lookup receives its phone value as a JSON object rather than a string. Using worked example 3's model, state the risk and the boundary act that removes it.

   <details><summary>Answer</summary>

   Model answer: the object filter matched 5 of 5 modelled customers against 1 for a string, handing an attacker somebody's account. Validate the type and shape at the boundary and refuse non-strings before any filter is built.
   </details>

4. <!-- q: exact id="9c46a606" answer="3" -->
   Backfilling 6 dishes in batches of 2 takes how many batches?

   <details><summary>Answer</summary>

   3. Batches $[2, 2, 2]$ sum to 6, and a rerun against the migration record applies 0 new migrations.
   </details>

5. <!-- q: mcq id="3d11e12a" -->
   When may a validator be tightened to require the new `description` field?

   - [ ] As soon as the expand step deploys
   - [x] After backfill covers every document and every running copy reads the new shape
   - [ ] Before any backfill, to force writers forward
   - [ ] Never; validators cannot change

   <details><summary>Answer</summary>

   Contract is last in expand-contract. Tightening earlier refuses writes against documents that legitimately lack the field yet, turning a migration into an outage.
   </details>

## Check your understanding: worked problems
<!-- bite: 1ae0ca3c-c789-4237-a217-c243ab383cae -->

Fresh deployments, same contracts. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="1f6e6070" answer="60" -->
   Six app copies each pool 10 connections. Ignoring workers, how many connections do the copies claim against a stated cap?

   <details><summary>Answer</summary>

   60. $6 \times 10 = 60$ claimed, the pool multiplication of worked example 1 at a smaller pool.
   </details>

2. <!-- q: exact id="0b21174c" answer="4" -->
   A backfill covers 10 documents in batches of 3. How many batches run, and what are their sizes?

   <details><summary>Answer</summary>

   4 batches: $[3, 3, 3, 1]$. The final short batch is the remainder of 10 divided by 3, as the script's quiz check asserts.
   </details>

3. <!-- q: open id="f8d45685" -->
   Write, in prose, the backend sequence for taking 2 portions of a named dish, naming the empty-result branch.

   <details><summary>Answer</summary>

   Model answer: validate the identifier and quantity types, run one update matching the dish with portions at least 2 and decrementing by 2, return the updated document when present and charge from it, and map an absent result to the not-enough-portions refusal with nothing charged, as worked example 2 modelled.
   </details>

4. <!-- q: open id="ff9ae201" -->
   A migration rerun after interruption must resume, not restart. Name the two mechanisms that together give that property.

   <details><summary>Answer</summary>

   Model answer: batches in stable id order, so completed ranges are recognisable, and a migration record in the `migrations` collection, so applied work is neither repeated nor rewritten. Worked example 4's rerun applies 0.
   </details>

## Practice: the backend contract, in code shapes
<!-- bite: 4950164b-e298-4fa6-af8b-06a09efbe7c5 -->

1. Configure a client with a stated pool size, multiply it by your planned copies and a worker, and write the claim beside worked example 1's 125 against the stated cap.
2. Run the guarded take of 2 from Fried rice's 9 portions through your driver and confirm the returned document, then attempt 99 and confirm the empty branch.
3. Feed the phone lookup your boundary validator an object-shaped value and confirm it is refused before any query, against worked example 3's 5-against-1 model.
4. Expand a `description` field on the dishes, backfill in batches of 2 recording the migration, rerun it, and only then tighten the validator.

**Done when** your pool claim is written against a stated cap, your guarded update returns one document then none, your boundary refuses the shaped object by type, and your rerun applies zero migrations.

## Before moving on
<!-- bite: d5687844-c164-4b40-9125-94c539f417fb -->

You are ready to close the subject when you can, without looking:

- multiply pools by copies against a stated cap, from either side of the connection;
- write the guarded update once and honour its empty branch;
- refuse shaped input by type before it reaches a filter;
- sequence expand, backfill, switch and contract over documents.

**Recap:** the backend holds one pool per process and spends the server's budget by copies — 125 claimed in the modelled deployment against a stated 500. Guards belong inside the update filter, parameters travel as typed data, boundary validation refuses operator-shaped input that modelled 5 matches against a string's 1, and migrations expand, backfill in batches of 2 across 6 dishes, then contract behind a record that makes reruns apply nothing. This lesson closes the MongoDB subject: every driver shape and count in it is a labelled model awaiting its first live run, the same honesty [[databases/engines/mongodb/01-installing-mongodb-and-connecting|lesson 01]] taught and lesson 12 keeps.

**Previous:** [[databases/engines/mongodb/11-operating-it|11 — Operating It]].

**Next:** none in this subject; the MongoDB subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the same Mama Put data layer in rows, compare [[databases/engines/postgresql/index|PostgreSQL]], or spread across many machines with [[databases/engines/cassandra/index|Cassandra]].

## Related
<!-- bite: 597bbb15-4ef3-4d82-aa9b-128b0b6483e8 -->

- Operating counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], spent from the client side here.
- The reference layer this lesson builds natively: the former NoSQL reference section 3.11, credited in the About note.
- The same backend contract in the relational engine: [[databases/engines/postgresql/10-from-a-backend|PostgreSQL 10 — From a Backend]], where pool budgets, prepared parameters and expand-contract backfills were exercised on scratch runs.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: 57854e3f-ac71-4049-8455-df50419013dc -->

**Level:** Intermediate. Part of the MongoDB subject. Covers connection strings and per-process pools, native driver shapes with a schema-model layer named as an option, guarded updates with empty-result semantics, typed boundary validation against operator-shaped input, and expand-contract document migrations recorded in a `migrations` collection. Folded from the former NoSQL reference section 3.11 on Node.js with Mongoose, adapted conservatively: its connection, schema, virtual, hook and population shapes inform section 1's named option, while its middleware signature shape is not carried over as taught code, and sections 8 and 9 contribute the relational-default caution and polyglot synchronisation cost stated as limits. Written, not run: a modelled pool claim of 125 against a stated 500 cap, a guarded Fried-rice take modelled from 9 to 7 portions charging 3,600 naira, an injection model contrasting 5 object matches with 1 string match, and backfill batches $[2, 2, 2]$ with a zero-applying rerun are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`; driver options, pool behaviour, retry semantics and migration tooling are queued live checks on the pinned `mongo:7`, closing a subject written without a server and honest about it on every page.

