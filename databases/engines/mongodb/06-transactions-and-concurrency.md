---
id: 64977d42-d651-40a7-b26a-483e3c60e02f
---

# Transactions and Concurrency

**Transactions in MongoDB are groups of operations, across one or more documents, that commit together or abort together when run inside a session on a replica set, while a single document always changes atomically by itself.**

## Before you start
<!-- bite: 8e3bf59d-5ddb-4b7f-ab5d-4f3940426e52 -->

You need:

- the compound index and modelling habits from [[databases/engines/mongodb/05-indexes|05 — Indexes]] and [[databases/engines/mongodb/02-modelling-the-data|02 — Modelling the Data]];
- the theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] for what together-or-not-at-all means, [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for snapshots, and the consistency discussion in [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] for copied facts changing one by one. This lesson teaches MongoDB's transaction shapes, and links back instead of repeating the theory.

**After this lesson you will be able to:**

1. take portions with one guarded single-document update, and say why no transaction is needed for it;
2. place an order across documents inside a session transaction, with rollback restoring every part;
3. choose a write concern by acknowledgement arithmetic;
4. explain, with modelled counts, how write skew survives snapshot isolation.

**How to study it:** predict portions, counts and totals before each example. No server and no local mongo image were available while writing, so transaction behaviour here is a Python model asserted in the diagram script, and every live shape is queued rather than quoted.

## What transactions and concurrency in MongoDB are
<!-- bite: 0019aa6d-852d-4378-9dab-5196e800a493 -->

One document changes atomically on its own, so how do several documents change together or not at all, and what still slips through a snapshot? The guarantee worth naming first is the oldest one: one document is never seen half-updated, because the server applies its change as one unit. The transaction machinery extends that promise across documents, at a price: it needs a replica set even for a single-node development server, and it reads from a snapshot, which closes some races and, as the last worked example shows, leaves others open for your code to guard.

## Think of it like this
<!-- bite: b75c5937-5e46-4b18-ba87-4975fda24aea -->

Think of placing an order as writing three slips at once: the dish card loses two portions, the order pad gains a slip, and the payment book gains its line. A transaction is Mama checking all three slips are written before any customer sees one of them; if the payment line cannot be written, the other two slips are crossed out together.

**Where the picture stops working.** Paper slips are written by one hand holding one pen. Concurrent transactions are many hands writing at snapshot copies of the same slips, and two hands can each obey a rule they read at the start yet break it between them. That gap is write skew, and no amount of careful penmanship closes it.

## Where we stopped
<!-- bite: 7dca728b-c317-4ccf-bab0-1bec939a2c02 -->

[[databases/engines/mongodb/05-indexes|Lesson 05]] ended with modelled receipts on a 50,000-order copy and a unique-index refusal. The seed portions stand at Jollof rice 12, Suya platter 11 and Fried rice 9, and the order and payment collections hold 8 and 7 documents. This lesson spends those exact numbers in its models: a guarded take from Suya, an atomic order placement against Jollof, and a kitchen that must never hold more than 30 plates.

## Terms used in this lesson
<!-- bite: f9ef27b0-195d-4ea9-ac2f-0762499643cd -->

1. **ACID**: This stands for atomicity, consistency, isolation and durability: all-or-nothing change, rules preserved, concurrent work kept apart, and committed work surviving failure.
2. **Atomic**: This means a change is applied as one indivisible unit, so no reader sees half of it. A single document update is atomic in MongoDB.
3. **Session**: This is the server-side conversation a transaction runs in, grouping its operations until commit or abort.
4. **Snapshot isolation**: This is reading from one consistent snapshot taken at transaction start, so a transaction does not see other transactions' later commits mid-flight.
5. **Write concern**: This is how many members must acknowledge a write, and whether it must reach the journal, before the writer is told it succeeded.

## More terms used in this lesson
<!-- bite: 3e905dfa-24a7-45f3-abbc-a9b5fbf8848f -->

6. **Read concern**: This is the consistency a read asks for, such as reading from a transaction's snapshot or from the latest committed state.
7. **Write skew**: This is two transactions each preserving a rule against their snapshot while together breaking it, because they wrote disjoint documents.

## 1. First reach for one document: the guarded take
<!-- bite: b98696f9-5796-4ba1-81c3-72187e844b37 -->

[[databases/engines/mongodb/02-modelling-the-data|Lesson 02]] deliberately put `portions_left` inside the dish document. That placement buys this whole section: the guard and the change are one atomic update, with no transaction and no read-then-write race:

```javascript
db.dishes.findOneAndUpdate(
  { _id: ObjectId("..."), portions_left: { $gte: 3 } },
  { $inc: { portions_left: -3 } },
  { returnDocument: "after" }
)
```

If portions are at least 3, the document matches and decreases in the same atomic step; if not, nothing matches and nothing changes. The returned document, or its absence, is the answer the backend turns into a total or a refusal. This is the document model's favourite transaction: the one you do not need because the aggregate was modelled with the guard beside the guarded fact. Reaching for a multi-document transaction before checking whether one document suffices is modelling debt, and [[databases/engines/mongodb/02-modelling-the-data|lesson 02]]'s embedding decisions exist to keep this case common.

## 2. Across documents: a session transaction
<!-- bite: a48340cc-2cf4-4558-b23c-0f791508fa05 -->

Placing an order touches three documents, so it earns the machinery. Multi-document transactions run on replica sets, including a single-node replica set for development, which [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]] builds; a standalone server refuses them. The shape, in application code, is a session whose callback either completes for commit or throws for abort:

```javascript
const session = client.startSession()
try {
  await session.withTransaction(async () => {
    const dish = await dishes.findOneAndUpdate(
      { _id: dishId, portions_left: { $gte: qty } },
      { $inc: { portions_left: -qty } },
      { session, returnDocument: "after" }
    )
    if (!dish) throw new Error("not-enough-portions")
    await orders.insertOne(orderDoc, { session })
    await payments.insertOne(paymentDoc, { session })
  })
} finally {
  await session.endSession()
}
```

Three obligations ride with this shape. The callback must be safe to run again, because retryable failures mean the whole callback reruns; anything outside the database, such as sending a message, does not belong inside it. Errors the server labels as transient transaction failures or unknown commit results are the retry signals to verify on a live run; unlabelled business refusals, such as not-enough-portions, are not retried into success. And every operation must pass the session, or it silently runs outside the transaction, the easiest way to believe in atomicity you do not have.

## 3. Write concerns: paying acknowledgements for durability
<!-- bite: 9389feac-aa12-4f00-8881-898999c1269d -->

A write concern states when a writer may hear success. A concern of `w: 1` waits for the primary's acknowledgement only. A concern of `w: "majority"` waits until a majority of voting members have the write, which on a three-member set is 2 members, and on five is 3. Adding journal durability asks that the write reach the journal on those members too, the on-disk log [[databases/engines/mongodb/07-how-it-stores-data|lesson 07]] studies. Majority-plus-journal is the expensive, honest setting for money records; `w: 1` is the fast setting that can lose a just-acknowledged write if the primary dies before replicating it. Read preference is the sibling knob on the read side, choosing primary or secondaries, with lag consequences [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]] counts.

Transactions carry their own sensible defaults to verify live: reads from the transaction's snapshot, and a majority write concern at commit. Whatever the defaults on your first run, state your concern in code for writes whose loss you cannot afford, because an unstated default is a decision nobody recorded.

## Worked example 1: the guarded take, counted
<!-- bite: 25db5f15-f3b0-4abc-8f45-60e8911819c8 -->

**Formula.** A guarded take succeeds when $\text{portions} \ge \text{quantity}$, leaving $\text{portions} - \text{quantity}$; at Suya's price, the amount is $\text{quantity} \times 2000$.

**Knowns:** Suya platter stands at 11 portions, price 2000. Attempts: take 3; then take 99.

**Want:** documents returned, amounts, and portions after $= ?$

## Worked example 1 continued: the guarded take, counted
<!-- bite: ec1cebab-28d5-42ff-900a-50f6f7b53950 -->

**Put in the values:** take 3 passes the guard, $11 \ge 3$, returning **1 document** at an amount of $3 \times 2000 = \mathbf{6000}$ naira and leaving $11 - 3 = \mathbf{8}$ portions. Take 99 fails the guard, returning **0 documents** and leaving 8 unchanged. The Python model behind this lesson asserts exactly those numbers over a dict store; the lesson code above is the server form of the same guard and decrement, to be confirmed on your first live run. One document, one atomic step, zero sessions: model first, machinery second.

![The guarded take on the modelled store: Suya from 11 portions, take 3 leaves 8, take 99 changes nothing.](images/mongo-05-guarded-take.svg)

## Worked example 2: commit together, roll back together
<!-- bite: 5fe49435-6145-42ea-a28d-763ad98922a0 -->

**Formula.** A committed transaction applies every write or none: portions, orders and payments move as one vector $(p, o, y)$, so commit maps old to new jointly and rollback maps new back to old jointly.

**Knowns:** before placing a Jollof order of 2, portions are 12, orders are 8 documents and payments are 7. The modelled payment validation can fail the whole placement.

**Want:** the vector after commit, and after rollback $= ?$

## Worked example 2 continued: commit together, roll back together
<!-- bite: 534353d8-c90f-4ada-b0c0-23440f25814a -->

**Put in the values:** commit gives portions $12 - 2 = \mathbf{10}$, orders $\mathbf{9}$, payments $\mathbf{8}$, together. Rollback gives portions $\mathbf{12}$, orders $\mathbf{8}$, payments $\mathbf{7}$, together, because the Python snapshot model restores the whole store at once; that restore is what the server's abort promises for the real collections. The lesson the model teaches is the shape of the promise, not its proof: no replica set was run while writing, transactions need one even for development, and the first live run must show a forced abort leaving all three counts untouched before this section graduates from model to observation.

![Commit against rollback in the modelled order placement: all three counts move together, or none move.](images/mongo-05-transaction-model.svg)

## Worked example 3: majority arithmetic
<!-- bite: 1b69a58c-254a-4763-85ca-925ba2f7ddce -->

**Formula.** Majority acknowledgements $= \lfloor n / 2 \rfloor + 1$ for $n$ voting members; `w: 1` waits for $1$.

**Knowns:** voting sets of 3 and of 5 members, plus the single-acknowledgement concern for comparison.

**Want:** acknowledgements waited for under each concern $= ?$

## Worked example 3 continued: majority arithmetic
<!-- bite: d995778f-7c00-4b07-bca5-d95d8c2e7ea9 -->

**Put in the values:** majority of 3 is $3 // 2 + 1 = \mathbf{2}$ acknowledgements. Majority of 5 is $5 // 2 + 1 = \mathbf{3}$. Against `w: 1` at **1 acknowledgement**, majority pays for a second member's copy before the writer hears success, which is precisely the copy that survives a primary loss. The arithmetic is the lesson; the cluster that would prove it waits for [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]]'s setup and a live run.

![Acknowledgements waited for: majority of three is two, of five is three, against one for a primary-only concern.](images/mongo-05-majority.svg)

## Worked example 4: write skew through a snapshot
<!-- bite: a762e916-b3ac-479a-8dd5-7a47480820a4 -->

**Formula.** Two transactions read the same snapshot total $28$ against a limit of $30$; each adds $2$ in a disjoint document and commits, so the merged total is $28 + 2 + 2$, and the excess over the limit is that total minus $30$.

**Knowns:** the kitchen limit is 30 plates. Both transactions read 28, and each writes a different document, so neither write conflicts with the other.

**Want:** each transaction's view, the merged total, and the excess $= ?$

## Worked example 4 continued: write skew through a snapshot
<!-- bite: bb68c027-f1d0-49fe-91d4-d7b7a1cd6a0c -->

**Put in the values:** each transaction sees $28 + 2 = \mathbf{30}$, exactly at the limit, and commits. Together they were writing disjoint documents, so snapshot isolation sees no conflict to arbitrate. The merged total is $28 + 2 + 2 = \mathbf{32}$, over the limit by $\mathbf{2}$. The relational subject met this exact shape under repeatable read, and needed serializable isolation to refuse the second commit. MongoDB transactions give snapshot isolation, not serializable isolation, so the cure here is modelling, not a level setting: put the plate count in one counter document and guard it with the conditional update from worked example 1's pattern, so the second writer finds the guard false in the document it must touch. Rules spanning documents are application duties; transactions do not read them for you.

![Write skew on the model: two transactions read 28 plates, both commit, and 32 breaks the limit of 30.](images/mongo-05-write-skew.svg)

## Common pitfalls
<!-- bite: 43b21f8e-b98d-43bd-958f-34720d54ab63 -->

1. **Running transactions against a standalone server.** They refuse. Development needs a single-node replica set; [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]] initiates one.
2. **Forgetting the session on one operation.** That operation runs outside the transaction, and the group is no longer all-or-nothing while looking exactly as if it were.
3. **Putting side effects inside the callback.** A retried callback sends the message twice. Keep the callback to database work that is safe to repeat.
4. **Retrying business refusals.** Not-enough-portions will still be true on the rerun. Retry only failures the server labels transient or of unknown commit outcome, once verified live.
5. **Assuming snapshot isolation means serializable.** Disjoint writes do not conflict, so cross-document rules need a guard document or an application lock, as worked example 4 counts.
6. **Leaving money writes on a primary-only concern.** `w: 1` can acknowledge a write that a primary loss then erases. State majority concerns where loss is unacceptable.

## Limits: where transactions bend
<!-- bite: 0b0547c9-d177-4e04-a3fd-1cbbb68d8e99 -->

- **Transactions are not free of conflict.** Two transactions writing the same document contend; one may be asked to retry, and ordering writes consistently reduces the collisions, as in the relational subject's deadlock cure.
- **Snapshot reads can be stale by design.** A transaction reads its start-of-transaction snapshot, so a long transaction decides on old facts. Keep transactions short.
- **Cross-document rules remain application code.** Write skew is the standing example: the server arbitrates document conflicts, not your kitchen limit.
- **Every shape here is modelled.** Guards, commits, rollbacks, concerns and skew are Python models on the seed, with replica-set requirements and error labels queued for the first live run on the pinned `mongo:7`.

## Check your understanding
<!-- bite: d770ca18-a8df-4f89-8b2e-81bf57f9dca2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7b25ceaa" -->
   Why does the guarded take of worked example 1 need no transaction?

   - [ ] Portions are stored in a special atomic collection
   - [x] The guard and the decrement are one atomic update on the dish document itself
   - [ ] Transactions are unavailable for dishes
   - [ ] The backend checks portions first and retries forever

   <details><summary>Answer</summary>

   The filter carries the guard (`portions_left` at least the quantity) and the update decrements in the same step. No second document is involved, so the single-document atomicity promise is the whole machinery required.
   </details>

2. <!-- q: exact id="e4c28731" answer="8" -->
   Suya stands at 11 portions. The guarded take of 3 leaves how many?

   <details><summary>Answer</summary>

   8. $11 - 3 = 8$, with 6000 naira charged at 2000 a portion, and a following take of 99 returning 0 documents.
   </details>

3. <!-- q: open id="fee9fced" -->
   An order placement decrements Jollof portions, inserts the order, then fails inserting the payment. In a session transaction, what is the final state of all three writes?

   <details><summary>Answer</summary>

   Model answer: none of them stands. Portions remain 12, orders 8 and payments 7, because abort rolls the whole group back. That is the model's rollback vector from worked example 2, queued for a forced-abort live run.
   </details>

4. <!-- q: exact id="5e317ac3" answer="3" -->
   A majority write concern on a 5-member voting set waits for how many acknowledgements?

   <details><summary>Answer</summary>

   3. Majority is $\lfloor 5 / 2 \rfloor + 1 = 3$, against 2 of 3 and 1 for a primary-only concern.
   </details>

5. <!-- q: mcq id="0844976e" -->
   Two transactions read 28 plates, each adds 2 in a separate document, and both commit for 32 against a limit of 30. What failed to arbitrate?

   - [ ] The write concern was too weak
   - [x] Snapshot isolation arbitrates document conflicts only; disjoint writes never conflict, so the shared limit was never enforced
   - [ ] The journal was not waited for
   - [ ] A unique index was missing

   <details><summary>Answer</summary>

   Write skew. Each transaction respected the limit against its snapshot, and together they broke it. The cure is modelling the count into one guarded document, not a stronger acknowledgement setting.
   </details>

## Check your understanding: worked problems
<!-- bite: e4fc960c-e044-4230-8bc4-6d4309488241 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="e290743f" answer="13" -->
   A modelled dish stands at 20 portions. A guarded take of 7 succeeds. How many portions remain?

   <details><summary>Answer</summary>

   13. $20 - 7 = 13$, the guarded-take subtraction of worked example 1 with fresh portions, asserted in the script's quiz checks.
   </details>

2. <!-- q: exact id="cccd6e3c" answer="3" -->
   A majority write concern is set on a freshly counted 5-member voting set. How many acknowledgements does it wait for?

   <details><summary>Answer</summary>

   3. $\lfloor 5 / 2 \rfloor + 1 = 3$, the same majority arithmetic as worked example 3.
   </details>

3. <!-- q: open id="ca8c2dfa" -->
   Write the guarded update that takes 2 portions of a dish only if at least 2 remain, and say what its empty result means to the backend.

   <details><summary>Answer</summary>

   Model answer: filter on the dish identifier with `portions_left: { $gte: 2 }`, update `{ $inc: { portions_left: -2 } }`, returning the document after. No returned document means the guard failed and nothing was taken; the shape is worked example 1's, its live reply queued.
   </details>

4. <!-- q: open id="3fcef720" -->
   A kitchen limit of 40 plates is enforced only by transactions reading a total and inserting their own plate documents. Two transactions read 38 and each adds 3 disjointly. What is the merged total, and what modelling change enforces the limit?

   <details><summary>Answer</summary>

   Model answer: merged $38 + 3 + 3 = 44$, four over, by write skew as worked example 4 counted at 28 and 30. Enforce it with one counter document guarded by a conditional increment, so both writers must touch the same document.
   </details>

## Practice: guarded first, transactional second
<!-- bite: accc3a9a-5a82-4568-9f6a-0b6ca8359684 -->

1. On a single-node replica set from [[databases/engines/mongodb/08-replication-and-scaling-1|lesson 08]]'s setup, run the guarded take of 3 from Suya's 11 and confirm 8 remain; then attempt 99 and confirm no change.
2. Run the three-write order placement in a session, forcing the payment insert to fail once, and confirm portions, orders and payments all stand unchanged.
3. Repeat the placement letting it commit, and confirm all three counts move together.
4. Set a majority write concern on the payment write and record what your server reports.

**Done when** the guarded take and its refusal behave as modelled, the forced abort leaves the store untouched, the commit moves all three counts, and you have recorded your server's actual retryable-error wording beside the lesson's shape names.

## Before moving on
<!-- bite: 86827f80-bd19-46e3-9f6e-10ecf77dcb30 -->

You are ready for the next note when you can, without looking:

- explain why the guarded take needs no session, and when a session earns its cost;
- narrate a commit and a rollback as one vector moving or standing;
- count majority acknowledgements and diagnose write skew on sight.

**Recap:** one document changes atomically, so guard beside the guarded fact; several documents commit or abort together inside a session on a replica set; write concerns buy durability with acknowledgements beyond the first; and snapshot isolation still lets disjoint writers break a shared rule, by 2 plates in the modelled kitchen. Every behaviour here is a Python model until your replica set runs it.

**Previous:** [[databases/engines/mongodb/05-indexes|05 — Indexes]].

**Next:** [[databases/engines/mongodb/07-how-it-stores-data|07 — How It Stores Data]]. Durability stops being a promise and becomes files: the storage engine, its journal, and what a checkpoint actually flushes.

## Related
<!-- bite: 14299a85-6ff2-4118-9aa6-884ffe106da5 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- Consistency as a modelling pressure: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- The same kitchen limit resisted a stronger isolation level in [[databases/engines/postgresql/05-transactions-and-concurrency|PostgreSQL 05 — Transactions and Concurrency]]; here the cure is a guard document instead.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: b7f6e247-6e55-40da-893c-66d8afd1083a -->

**Level:** Intermediate. Part of the MongoDB subject. Covers single-document atomic guarded updates, multi-document session transactions and their replica-set requirement, retry obligations, write and read concerns, and write skew under snapshot isolation. Folded from the former NoSQL reference section 3.8 on transactions and the write-concern passage of its section 3.9, adapted to a Mama Put order placement and credited here; the reference's account-transfer shape becomes portions, order and payment. Written, not run: guarded takes, commit and rollback vectors, majority counts and the 28-to-32 write skew are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`, transaction and error-label shapes are queued for a replica-set live run on the pinned `mongo:7`, and no server behaviour is claimed as observed.

