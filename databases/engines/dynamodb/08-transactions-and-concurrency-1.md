---
id: fbef24c5-e827-4e1e-8e66-3ce0b6c05f13
---

# Transactions and Concurrency 1: Transactions, Conditions and Versions

**A DynamoDB transaction is a set of writes the service applies together or not at all, each write optionally guarded by a condition expression evaluated against the item it touches.**

## Before you start
<!-- bite: 10a0ec09-2ba7-48e4-af0a-a85f02c431e8 -->

You need:

- the guarded portions problem and its counts from [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]] and [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s write costs;
- the theory counterparts first: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] for together-or-not-at-all, and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for optimistic against pessimistic control. This lesson teaches DynamoDB's narrower tools, transactional writes with conditions and a hand-held version attribute, and links back instead of repeating ACID theory.

**After this lesson you will be able to:**

1. build a `TransactWriteItems` request placing an order, its payment and a guarded portions decrement, and state its all-or-none scope and documented $100$ item limit;
2. guard any single write with a condition expression, including create-only-if-absent idempotence;
3. run optimistic locking with a version attribute you carry and check yourself, including the rival-till trace;
4. price transactional writes against plain writes under the documented doubling shape, labelled modelled.

**How to study it:** predict each transaction's applied count, $3$ or $0$, before reading the trace. Every trace is modelled in Python over the canonical seed; transaction support in DynamoDB Local is flagged verify-on-first-live-run wherever claimed, because the stand-in's fidelity here is exactly what a first live run must confirm.

## What transactions in DynamoDB are
<!-- bite: d581a3d5-4aff-493f-8832-f4c4897e012a -->

Placing an order writes the order, its payment and the portions take together, so what makes those three writes land as one, and what refuses them as one? `TransactWriteItems` accepts up to the documented $100$ items across tables in one request, including puts, updates and deletes, and either every condition passes and every write lands, or the request is cancelled and nothing lands. Reads have their own transactional form, `TransactGetItems`, grouping exact-key gets under transactional consistency, priced at double read units in the documented shape. What this is not: there are no isolation levels to choose, no rollback verb for a half-finished sequence outside the request, and no snapshot machinery of the MVCC kind. The transaction is the request; the boundary is exactly the boundary this lesson draws.

Concurrency outside an explicit transaction is handled the older DynamoDB way: one conditional write at a time, with the condition carrying the guard. `UpdateItem` with a condition that portions cover the take is atomic on its one item. Optimistic locking with a version attribute is the same idea stretched across a read-decide-write sequence: read the version, write only if the version still matches, and let the loser re-read and re-decide.

## Think of it like this
<!-- bite: bf1fe1c0-4977-408b-b140-8750a8790257 -->

Think of the till again. A lone conditional update is one slip stamped only if the stock card still covers it. A transaction is handing the clerk three slips clipped together with the rule written across them: stamp all three, or stamp none and hand the clip back. The version attribute is a photocopied stock card: if a rival inked a new number over yours, your clip comes back unstamped and you copy the card again.

**Where the picture stops working.** Paper clips do not price themselves, and paper stamps do not double-charge. Transactional writes cost double the plain write units in the documented shape, worked example 5, so the clip is bought only where together-or-not-at-all is the actual requirement, here order plus payment plus portions.

## Where we stopped
<!-- bite: c3d06349-a7fa-40eb-900f-2cdb37ee7e0c -->

[[databases/engines/dynamodb/02-modelling-the-data-1|Lesson 02]] to [[databases/engines/dynamodb/07-indexes-2|lesson 07]] placed and indexed the seed, and counted an order write as $3$ modelled item writes across base and indexes. None of that kept the three checkout writes consistent with each other. This lesson supplies the tools: one transactional request for the clip, conditions for the guards, and a version attribute for the rival tills.

## Terms used in this lesson
<!-- bite: f9edeb74-eb87-4dc9-a86d-93e53b5c723d -->

1. **TransactWriteItems**: This is the transactional write request. Up to $100$ items, all conditions evaluated, all writes applied or the whole request cancelled.
2. **Condition expression**: This is a test attached to one write, such as portions greater than or equal to $2$, evaluated against the stored item before that write may land.
3. **Cancellation reason**: This is the per-item verdict the service returns when a transaction is cancelled, naming which condition failed, so the caller decides what to retry.
4. **Optimistic locking**: This is read-decide-write guarded by a version attribute: proceed on a match, retry on a mismatch, never hold a lock.
5. **Version attribute**: This is a number attribute on the item, bumped by every successful guarded writer, such as dish `DISH#1` carrying version $11$ in the traces.
6. **TransactGetItems**: This is the grouped exact-key read under transactional consistency, priced at double read units in the documented shape.

## 1. The three-write checkout clip
<!-- bite: 570bf44d-25a0-40cf-9704-a4f6a5d033d6 -->

```json
{
  "TransactItems": [
    {"Put": {"TableName": "mama-put", "Item": {"PK": {"S": "CUSTOMER#1"}, "SK": {"S": "ORDER#9"}, "total_naira": {"N": "3000"}, "GSI1PK": {"S": "STATUS#pending"}, "GSI2PK": {"S": "DISH#1"}},
             "ConditionExpression": "attribute_not_exists(PK)"}},
    {"Put": {"TableName": "mama-put", "Item": {"PK": {"S": "ORDER#9"}, "SK": {"S": "PAYMENT#9"}, "amount_naira": {"N": "3000"}},
             "ConditionExpression": "attribute_not_exists(PK)"}},
    {"Update": {"TableName": "mama-put", "Key": {"PK": {"S": "DISH#1"}, "SK": {"S": "DISH#1"}},
                "UpdateExpression": "SET portions_left = portions_left - :qty",
                "ConditionExpression": "portions_left >= :qty",
                "ExpressionAttributeValues": {":qty": {"N": "2"}}}}
  ]
}
```

Read the clip as written here, a documented shape queued for the first live run, including whether your Local build accepts it. The order put carries index attributes from birth, [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s sparsity duty. Both puts are create-only, so a replayed checkout is refused rather than duplicated, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s idempotence in embryo. The dish update decrements only under its guard. If portions stand at $12$ and the take is $2$, all three land; if the take were $99$, the guard fails, the service cancels, and the order and payment puts are rolled into the same nothing. Cancellation returns reasons per item, and the checkout's correct response is to re-read portions and decide again, never to resend the clip blind.

## 2. Conditions without a transaction
<!-- bite: b6c5328b-5f04-4d70-90f1-a6c39c11758f -->

Every single-item operation can carry the same guard language: `PutItem` with `attribute_not_exists` for create-once records, `UpdateItem` with an arithmetic or status test, `DeleteItem` with a version test. This is the atomic unit the service actually sells, one item, checked and written together with no interleaving window. Most Mama Put guards live happily here: portions decrement alone, status advance alone, payment marked paid alone, each a single conditional write against its own item. The transaction earns its double price only when the requirement spans items, order and payment and portions being this subject's standing example.

## 3. Optimistic locking with a carried version
<!-- bite: 7355f634-40d4-43c3-856e-f74feb5f7603 -->

```text
read DISH#1: portions_left 12, version 11
rival update: SET portions_left = 10, version = 12   where version = 11
your update attempt: where version = 11              refused, still 12
your retry: re-read, version 12, decide, write       lands, version 13
```

Nothing in the service maintains this version for you; your writers bump it inside the same conditional update that tests it, which is why the pattern is a discipline and not a setting. Two tills holding version $11$ both decide; the first conditional write lands and stamps $12$; the second arrives testing $11$ against a stored $12$, fails its condition, applies nothing, and retries against fresh state. That refusal is the lock doing its whole job: the loser loses time, never correctness, and under low contention the retry usually lands at once. Under a hot dish with many tills, the guarded decrement of section 1, deciding on the stored portions themselves, beats version churn, which is why both tools are taught and each is used where it fits.

## 4. Scope, limits and price, stated plainly
<!-- bite: 33844931-e2ca-43cb-818d-02b492da7fae -->

The transactional write scope is the request: up to the documented $100$ items, one or more tables, put, update and delete mixed, conditions per item. Outside that scope there is no spanning transaction in this subject's shapes, so a checkout that also writes a notification table in another system is two systems agreeing by retry and audit, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s honesty. Transactional reads group exact-key gets, useful when a confirmation must see its own three items consistently, never a neighbourhood read. Pricing follows the documented doubling shape: transactional writes at twice the plain write units, transactional reads at twice the read units. Worked example 5 puts that on one modelled $2$ KB item, and [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] owns the unit rules it borrows.

## Check your understanding
<!-- bite: 1743671a-9172-4131-9dac-7468592c2a3c -->

Try each one before you open the answer.

1. <!-- q: mcq id="000cd614" -->
   In a three-write clip, the portions guard fails. How many writes land?

   - [ ] $2$, the two puts already passed
   - [ ] $1$, the order put lands for the kitchen
   - [x] $0$, the whole request is cancelled
   - [ ] $3$, and the guard is reported afterwards

   <details><summary>Answer</summary>

   None. Transactional writes are all-or-none per request, worked example 2. This is the exact point where DynamoDB parts company with partial-apply block shapes.
   </details>

2. <!-- q: mcq id="5b7189b8" -->
   What should a caller do with a cancellation reason naming the dish condition?

   - [ ] Resend the identical clip immediately
   - [x] Re-read the dish item, re-decide portions, then rebuild the request
   - [ ] Delete the order item that was never written
   - [ ] Switch all reads to strongly consistent and resend

   <details><summary>Answer</summary>

   Re-read and re-decide. The reason exists to inform a fresh decision against current portions, worked example 2, not to decorate a blind retry.
   </details>

3. <!-- q: mcq id="ae2cc26c" -->
   Two tills read version $11$ on `DISH#1`. The rival lands first. Your conditional write testing version $11$ then does what?

   - [ ] Lands anyway; last writer wins
   - [ ] Lands at version $11$ again, overwriting the rival bump
   - [x] Is refused and applies nothing; retry against fresh version $12$
   - [ ] Waits until the rival's lock expires

   <details><summary>Answer</summary>

   Refused, nothing applied, worked example 3. There is no held lock to expire under optimistic control; the condition is the whole mechanism.
   </details>

4. <!-- q: mcq id="609716b3" -->
   When is a lone conditional `UpdateItem` the right tool, with no transaction?

   - [ ] Whenever checkout writes order, payment and portions
   - [x] Whenever the guard and the change concern one item only
   - [ ] Whenever portions are below the take
   - [ ] Never; conditions need a transaction to work

   <details><summary>Answer</summary>

   One item, one conditional write, plain price, worked example 4. The transaction's double units buy cross-item atomicity, not single-item safety.
   </details>

5. <!-- q: mcq id="0f5902ab" -->
   What is the documented item-count ceiling of one transactional write request in this subject's shapes?

   - [ ] $3$ items
   - [ ] $26$ items
   - [x] $100$ items
   - [ ] Unlimited items

   <details><summary>Answer</summary>

   $100$ items per `TransactWriteItems` request, section 4. The Mama Put clip uses $3$ of them, $97$ slots to spare in the modelled count.
   </details>

## Before moving on
<!-- bite: 617bec49-9506-4214-be7d-a2ec9fb6d8ef -->

You can write a transaction, a condition and a version check, and state their limits. **Next:** [[databases/engines/dynamodb/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Transactions, Conditions and Versions, Worked]], which runs the checkout, a refused guard, two racing tills and the double price.

## Related
<!-- bite: 302cf87b-7df7-48cc-ae68-4b5b4d485729 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- Guarded shapes from the other side: [[databases/engines/redis/08-transactions-and-concurrency-1|Redis 08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: b4c98589-0a26-426f-8f5c-f5f83c6082b2 -->

**Level:** Intermediate. Part of the DynamoDB subject, part 1 of 2 on transactions and concurrency, after [[databases/engines/dynamodb/06-indexes-1|06 — Indexes 1: Global, Local and Sparse Indexes]] and [[databases/23-transactions-and-acid-1/index|Transactions and ACID]] in the databases subject. Covers `TransactWriteItems` scope and its documented $100$ item shape, condition-expression guards on every write kind, optimistic locking with a carried version attribute on the guarded portions take, transactional read grouping, and the documented doubling price for transactional units. The eventual-consistency framing folded from the former NoSQL reference §8.4 is corrected in-lesson in plain text, credited here rather than linked because that file is deleted at merge: transactional writes and conditional writes are strong guarantees on named items, so eventual describes GSI reads and default reads, not the engine's ceiling. Written-not-run throughout: no Local image was present locally, nothing was pulled, transaction support and condition behaviour in DynamoDB Local are flagged verify-on-first-live-run wherever claimed, and every trace is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
