---
id: 64ce6f21-5fd0-4b43-8576-d5ed2951238e
---

# Transactions and Concurrency

**A DynamoDB transaction is a set of writes the service applies together or not at all, each write optionally guarded by a condition expression evaluated against the item it touches.**

## Before you start
<!-- bite: ed29c50c-4f44-4beb-86aa-4118e12d3c18 -->

You need:

- the guarded portions problem and its counts from [[databases/engines/dynamodb/02-modelling-the-data|02 — Modelling the Data]] and lesson 04's write costs;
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

Lessons 02 to 04 placed and indexed the seed, and counted an order write as $3$ modelled item writes across base and indexes. None of that kept the three checkout writes consistent with each other. This lesson supplies the tools: one transactional request for the clip, conditions for the guards, and a version attribute for the rival tills.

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

Read the clip as written here, a documented shape queued for the first live run, including whether your Local build accepts it. The order put carries index attributes from birth, lesson 04's sparsity duty. Both puts are create-only, so a replayed checkout is refused rather than duplicated, lesson 10's idempotence in embryo. The dish update decrements only under its guard. If portions stand at $12$ and the take is $2$, all three land; if the take were $99$, the guard fails, the service cancels, and the order and payment puts are rolled into the same nothing. Cancellation returns reasons per item, and the checkout's correct response is to re-read portions and decide again, never to resend the clip blind.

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

The transactional write scope is the request: up to the documented $100$ items, one or more tables, put, update and delete mixed, conditions per item. Outside that scope there is no spanning transaction in this subject's shapes, so a checkout that also writes a notification table in another system is two systems agreeing by retry and audit, lesson 10's honesty. Transactional reads group exact-key gets, useful when a confirmation must see its own three items consistently, never a neighbourhood read. Pricing follows the documented doubling shape: transactional writes at twice the plain write units, transactional reads at twice the read units. Worked example 5 puts that on one modelled $2$ KB item, and lesson 06 owns the unit rules it borrows.

## Worked example 1: the happy clip lands three writes
<!-- bite: 0ff8f602-b116-4831-8a5b-112faf612db2 -->

**Formula.** Applied writes $=$ requested writes when every condition passes; $0$ when any condition fails.

**Knowns:** the clip requests $3$ writes: order put, payment put, dish portions $12$ take $2$ under guard portions cover $2$. Modelled portions after a pass: $12 - 2$.

**Want:** applied writes, and portions afterwards $= ?$

## Worked example 1 continued: the happy clip lands three writes
<!-- bite: 7b89394b-ec95-4ddf-b1ab-cd48ef18b137 -->

**Put in the values:**

$$\begin{aligned}
\text{portions after} &= 12 - 2 &&\text{subtract the take} \\
&= 10 &&\text{result} \\
\text{applied writes} &= 3 &&\text{order, payment, dish update}
\end{aligned}$$

The modelled clip applies $\mathbf{3}$ writes and leaves portions at $\mathbf{10}$, with the order and payment items placed and, lesson 04's maintenance included, their index entries filed. Together-or-not-at-all is satisfied in the together direction. Local's acceptance of this exact request shape is verify-on-first-live-run, labelled everywhere this subject claims it.

![TransactWriteItems clip placing order, payment and guarded dish update together in the model.](images/dy-05-transaction-atomic.svg)

## Worked example 2: the guard refuses the whole clip
<!-- bite: e0edea38-0e49-4653-b79b-9260182cd0ce -->

**Formula.** Applied writes $= 0$ if any condition in the request fails, regardless of how many passed.

**Knowns:** portions now stand at $10$ in the model. A new clip attempts the same $3$ writes with a take of $99$ under guard portions cover the take.

**Want:** guard verdict, and applied writes $= ?$

## Worked example 2 continued: the guard refuses the whole clip
<!-- bite: 2f359edb-1cde-41c5-adb6-b20bd88b2fce -->

**Put in the values:**

$$\begin{aligned}
\text{guard test} &: 10 \ge 99 &&\text{false} \\
\text{applied writes} &= 0 &&\text{whole request cancelled}
\end{aligned}$$

The guard fails, $\mathbf{0}$ of $3$ writes apply, and no order or payment item appears for the refused checkout. The cancellation reason names the dish's condition, the checkout re-reads portions at $\mathbf{10}$, and the customer is told two portions exist, not three slips deep into a partial order. Contrast the Redis subject's partial-apply blocks: here the service's promise really is all-or-none, because the transaction is the request and the request is the unit.

![A failed portions guard cancelling the whole three-write transaction in the model.](images/dy-05-tx-cancel.svg)

## Worked example 3: rival tills and the version attribute
<!-- bite: f431df11-c2de-41af-973a-d9daf82ce80d -->

**Formula.** A guarded writer lands iff stored version $=$ version it read. Each landing bumps stored version by $1$.

**Knowns:** `DISH#1` modelled at version $11$, portions $12$. Two tills read version $11$. The rival writes first, then yours is attempted against $11$.

**Want:** rival's new version, your verdict, and portions if your retry at the fresh version then lands $= ?$

## Worked example 3 continued: rival tills and the version attribute
<!-- bite: 90f1cc24-a986-4f10-ad28-16d49534e5fb -->

**Put in the values:**

$$\begin{aligned}
\text{after rival} &= 11 + 1 &&\text{rival lands and bumps} \\
&= 12 &&\text{result} \\
\text{your test} &: 12 = 11 &&\text{false, refused, nothing applied} \\
\text{after your retry} &= 12 + 1 &&\text{fresh read, re-decide, land} \\
&= 13 &&\text{result}
\end{aligned}$$

The rival lands version $\mathbf{12}$, your stale write testing $11$ is refused with nothing applied, and your retry against fresh version $12$ lands at $\mathbf{13}$. Optimism costs the loser one re-read; it never costs an oversold portion, because the condition, not the clock, decided. Portions arithmetic rides along: the rival's take and yours each decrement only inside a landed write, so the stored count is always the sum of landed takes subtracted from $12$.

![Optimistic locking trace where a rival bump refutes a stale writer and the retry lands.](images/dy-05-optimistic-lock.svg)

## Worked example 4: one conditional update, no clip needed
<!-- bite: ca7a52fa-5146-428b-975f-a194f430bfe1 -->

**Formula.** Single-item guard: decrement iff stored portions cover the take, examined and written as one operation.

**Knowns:** portions stand at $12$ in a fresh trace. One `UpdateItem` attempts a take of $2$ with condition portions greater than or equal to $2$.

**Want:** verdict and portions afterwards $= ?$

## Worked example 4 continued: one conditional update, no clip needed
<!-- bite: f5844e7f-4c19-43ca-ac32-d0078b7758a3 -->

**Put in the values:**

$$\begin{aligned}
\text{guard test} &: 12 \ge 2 &&\text{true} \\
\text{portions after} &= 12 - 2 &&\text{subtract inside the write} \\
&= 10 &&\text{result}
\end{aligned}$$

The single conditional update lands and leaves $\mathbf{10}$, with no transaction, no version attribute and no retry loop, because the decision was made against the stored value inside the one write. This is the right tool whenever the requirement truly is one item, and the transaction of worked example 1 exists only because checkout's requirement spans three.

![Guarded portions take moving 12 to 10 inside one conditional update in the model.](images/dy-05-condition-guard.svg)

## Worked example 5: the double price of together
<!-- bite: e03ff40e-aa28-42fc-bce6-04ed414f7d01 -->

**Formula.** Plain write units for a stated $2$ KB item $=$ ceil$(2 \div 1) = 2$ WCU, lesson 06's rule. Transactional units $=$ plain $\times 2$ under the documented doubling shape.

**Knowns:** one modelled item write at a stated $2$ KB. The doubling factor is the documented transactional shape taught here and queued live.

**Want:** plain units, transactional units $= ?$

## Worked example 5 continued: the double price of together
<!-- bite: 78db6c48-1e3c-449a-b55c-d25289fcb196 -->

**Put in the values:**

$$\begin{aligned}
\text{plain} &= 2 &&\text{two started 1 KB blocks} \\
\text{transactional} &= 2 \times 2 &&\text{apply the doubling} \\
&= 4 &&\text{result}
\end{aligned}$$

The modelled item costs $\mathbf{2}$ WCU plain and $\mathbf{4}$ WCU transactional, the $\mathbf{2}$ times togetherness premium. At checkout frequency that premium buys the all-or-none guarantee of worked examples 1 and 2; at till-refresh frequency it would buy nothing anyone asked for. Price follows requirement, per request, which is the sentence to keep.

![Plain and transactional write units for one stated 2 KB item under the doubling shape.](images/dy-05-tx-pricing.svg)

## Common pitfalls
<!-- bite: f4373a22-df4d-478d-af16-e20d4113687f -->

1. **Expecting rollback outside the request.** The transaction is the clip. Three separate conditional writes are three separate promises, and a failure on the third leaves two landed slips to compensate by hand.
2. **Resending a cancelled clip blind.** A cancellation names the failed condition. Re-read that item, re-decide, then rebuild the clip; blind resend either fails identically or, worse, succeeds against state nobody re-examined.
3. **Forgetting the create-only condition on puts.** Without `attribute_not_exists`, a retried checkout overwrites the first order and payment instead of being refused by them, lesson 10's idempotence undone.
4. **Bumping a version you do not test, or testing one nobody bumps.** Optimistic locking is the pair, test and bump in the same conditional write. Half the pair is decoration.
5. **Buying transactions for one-item jobs.** Worked example 4's conditional update guards portions alone at plain price. Double units should purchase a cross-item requirement, not a habit.
6. **Claiming Local proved transactional behaviour.** Transaction support in Local is verify-on-first-live-run in this subject. The all-or-none traces here are the service shape, modelled in Python.

## Limits: where these tools bend
<!-- bite: dc28afda-ee31-4897-bffa-502d4a16e320 -->

- **The request is the whole scope.** $100$ documented items per transactional write request, conditions per item, nothing spanning requests. Larger atomic units are application design with audit, not a bigger verb.
- **No isolation menu, no snapshots.** Compared with [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]], this engine offers request atomicity and per-item conditions, and steady-picture reading is a transactional get of named keys or nothing.
- **Version contention starves the unlucky.** A hot dish under many version-guarded writers retries often; the portions-guard form decides on the value itself and contends less. Choose per hotness, lesson 09 monitors.
- **Conditions fail as data, not drama.** A refused write is a normal answer with a reason. Code that treats it as a crash loses the retry decision the reason exists to inform.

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

## Check your understanding: worked problems
<!-- bite: ba8862d3-13c8-401a-b524-88ee8c77736d -->

Fresh portions counts, same guard arithmetic. Exact answers are modelled.

1. <!-- q: exact id="d6b0faaa" answer="13" -->
   Portions stand at $20$ and a guarded take of $7$ lands inside its clip. How many portions remain?

   <details><summary>Answer</summary>

   13: $20 - 7 = \mathbf{13}$, worked example 4's subtraction at the quiz's numbers, guard $20 \ge 7$ true.
   </details>

2. <!-- q: exact id="f988f010" answer="0" -->
   Portions stand at $20$ and a clip attempts a guarded take of $25$ alongside its order and payment puts. How many of the clip's $3$ writes apply?

   <details><summary>Answer</summary>

   0: $20 < 25$ fails the guard, so the whole request cancels and $\mathbf{0}$ writes apply, worked example 2 at fresh numbers.
   </details>

3. <!-- q: open id="fc0b9b75" -->
   A dish item carries version $7$. A rival lands a guarded update, then your stale write tests $7$. State the stored version, your verdict, and your next two steps.

   <details><summary>Answer</summary>

   Model answer: stored version $7 + 1 = \mathbf{8}$; your write is refused applying nothing. Next: re-read the item at version $8$, re-decide on its current portions, then write testing $8$, worked example 3.
   </details>

4. <!-- q: open id="f67e726a" -->
   Price one modelled $3$ KB item write plain and transactional, using lesson 06 plain rule $1$ WCU per started $1$ KB and the doubling shape.

   <details><summary>Answer</summary>

   Model answer: plain ceil$(3 \div 1) = \mathbf{3}$ WCU; transactional $3 \times 2 = \mathbf{6}$ WCU, worked example 5 with the item one block larger.
   </details>

## Practice: clip, refuse, retry
<!-- bite: f335b407-d9bf-4aba-9724-cd0788eed706 -->

1. On paper, build the three-write clip for a fresh Jollof order of $2$, naming each write's condition.
2. Trace the same clip with portions at $1$: predict applied writes and the checkout's spoken answer to the customer.
3. Trace two tills on version $11$ in writing, with portions before and after each landed write.
4. Mark which of your three checkout writes, if any, could honestly move to a lone conditional update without losing a requirement.

**Done when** every trace states $3$ or $0$ applied before its explanation, the version trace shows $11$, $12$, refusal, $13$ in order, and each moved write carries a one-item justification.

## Before moving on
<!-- bite: 0b9efe3f-1779-470d-8403-da84e037cd07 -->

You are ready for the next note when you can, without looking:

- recite the clip's scope, its documented $100$ item ceiling and its all-or-none verdict;
- run a guarded take and a version-guarded retry from memory;
- state the transactional doubling price and when it is worth paying.

**Recap:** conditions guard single items atomically; transactional requests clip cross-item writes into all-or-none; a carried version attribute stretches the same optimism across a read-decide-write sequence. Together-or-not-at-all is purchasable here, per request, at double units.

**Previous:** [[databases/engines/dynamodb/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/dynamodb/06-how-it-stores-data|06 — How It Stores Data]]. The units all these lessons borrowed go under the knife: item sizes, RCU and WCU arithmetic, partitions under the hood, and provisioned against on-demand argued on numbers.

## Related
<!-- bite: e22a20c9-bdc7-489c-b11b-7904f7761aa5 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- Guarded shapes from the other side: [[databases/engines/redis/05-transactions-and-concurrency|Redis 05 — Transactions and Concurrency]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: b6e78ef9-7baf-4328-8774-8b64d7ff7f17 -->

**Level:** Intermediate. Lesson 05 of the DynamoDB subject, after [[databases/engines/dynamodb/04-indexes|04 — Indexes]] and [[databases/23-transactions-and-acid-1/index|Transactions and ACID]] in the databases subject. Covers `TransactWriteItems` scope and its documented $100$ item shape, condition-expression guards on every write kind, optimistic locking with a carried version attribute on the guarded portions take, transactional read grouping, and the documented doubling price for transactional units. The eventual-consistency framing folded from the former NoSQL reference §8.4 is corrected in-lesson in plain text, credited here rather than linked because that file is deleted at merge: transactional writes and conditional writes are strong guarantees on named items, so eventual describes GSI reads and default reads, not the engine's ceiling. Written-not-run throughout: no Local image was present locally, nothing was pulled, transaction support and condition behaviour in DynamoDB Local are flagged verify-on-first-live-run wherever claimed, and every trace is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
