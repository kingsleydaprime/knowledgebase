---
id: 64ce6f21-5fd0-4b43-8576-d5ed2951238e
---

# Transactions and Concurrency 2: Transactions, Conditions and Versions, Worked

**A DynamoDB transaction or conditional write either lands whole or is rejected, and a version number tells a writer whether someone changed the item first.**

## Before you start
<!-- bite: ed29c50c-4f44-4beb-86aa-4118e12d3c18 -->

You should have read [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]], which covered the three-write checkout transaction, conditions, optimistic locking and their limits. This lesson carries straight on from it.

## What happens when a guard fails
<!-- bite: d9054d05-cf50-48ba-844b-6a875124d995 -->

Transactions and Concurrency 1 gave you transactions, conditions and versions. What happens when the guard fails or two tills race?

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

The modelled clip applies $\mathbf{3}$ writes and leaves portions at $\mathbf{10}$, with the order and payment items placed and, [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s maintenance included, their index entries filed. Together-or-not-at-all is satisfied in the together direction. Local's acceptance of this exact request shape is verify-on-first-live-run, labelled everywhere this subject claims it.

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

**Formula.** Plain write units for a stated $2$ KB item $=$ ceil$(2 \div 1) = 2$ WCU, [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]]'s rule. Transactional units $=$ plain $\times 2$ under the documented doubling shape.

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
3. **Forgetting the create-only condition on puts.** Without `attribute_not_exists`, a retried checkout overwrites the first order and payment instead of being refused by them, [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]'s idempotence undone.
4. **Bumping a version you do not test, or testing one nobody bumps.** Optimistic locking is the pair, test and bump in the same conditional write. Half the pair is decoration.
5. **Buying transactions for one-item jobs.** Worked example 4's conditional update guards portions alone at plain price. Double units should purchase a cross-item requirement, not a habit.
6. **Claiming Local proved transactional behaviour.** Transaction support in Local is verify-on-first-live-run in this subject. The all-or-none traces here are the service shape, modelled in Python.

## Limits: where these tools bend
<!-- bite: dc28afda-ee31-4897-bffa-502d4a16e320 -->

- **The request is the whole scope.** $100$ documented items per transactional write request, conditions per item, nothing spanning requests. Larger atomic units are application design with audit, not a bigger verb.
- **No isolation menu, no snapshots.** Compared with [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]], this engine offers request atomicity and per-item conditions, and steady-picture reading is a transactional get of named keys or nothing.
- **Version contention starves the unlucky.** A hot dish under many version-guarded writers retries often; the portions-guard form decides on the value itself and contends less. Choose per hotness, [[databases/engines/dynamodb/14-operating-it-1|lesson 14]] monitors.
- **Conditions fail as data, not drama.** A refused write is a normal answer with a reason. Code that treats it as a crash loses the retry decision the reason exists to inform.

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
   Price one modelled $3$ KB item write plain and transactional, using [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] plain rule $1$ WCU per started $1$ KB and the doubling shape.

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

**Previous:** [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]].

**Next:** [[databases/engines/dynamodb/10-how-it-stores-data-1|10 — How It Stores Data 1: Capacity Units and Partitions]]. The units all these lessons borrowed go under the knife: item sizes, RCU and WCU arithmetic, partitions under the hood, and provisioned against on-demand argued on numbers.

## Related
<!-- bite: e22a20c9-bdc7-489c-b11b-7904f7761aa5 -->
- Previous: [[databases/engines/dynamodb/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Transactions, Conditions and Versions]] — the three-write checkout transaction, conditions, optimistic locking and their limits.

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]].
- Guarded shapes from the other side: [[databases/engines/redis/08-transactions-and-concurrency-1|Redis 08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: b6e78ef9-7baf-4328-8774-8b64d7ff7f17 -->

**Level:** Intermediate. Part of the DynamoDB subject, part 2 of 2 on transactions and concurrency, after [[databases/engines/dynamodb/06-indexes-1|06 — Indexes 1: Global, Local and Sparse Indexes]] and [[databases/23-transactions-and-acid-1/index|Transactions and ACID]] in the databases subject. Covers `TransactWriteItems` scope and its documented $100$ item shape, condition-expression guards on every write kind, optimistic locking with a carried version attribute on the guarded portions take, transactional read grouping, and the documented doubling price for transactional units. The eventual-consistency framing folded from the former NoSQL reference §8.4 is corrected in-lesson in plain text, credited here rather than linked because that file is deleted at merge: transactional writes and conditional writes are strong guarantees on named items, so eventual describes GSI reads and default reads, not the engine's ceiling. Written-not-run throughout: no Local image was present locally, nothing was pulled, transaction support and condition behaviour in DynamoDB Local are flagged verify-on-first-live-run wherever claimed, and every trace is Python-modelled in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing.
