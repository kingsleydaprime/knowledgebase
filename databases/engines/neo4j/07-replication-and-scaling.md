---
id: bc527564-d8bc-4f7c-94f0-888061095d0a
---

# Replication and Scaling

**Replication in Neo4j's causal cluster is a set of servers where core members agree on every write through Raft, and read replicas follow the agreed log read-only, with clients routed to the member that can honestly answer.**

## Before you start
<!-- bite: da3345e2-e24e-4501-be04-0411a29cee43 -->

You need:

- the storage picture of [[databases/engines/neo4j/06-how-it-stores-data|06 — How It Stores Data]];
- the theory counterpart first: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] owns replicas, leaders and lag as ideas. This lesson teaches Neo4j's causal cluster — core members, read replicas, Raft-backed agreement and routing — labelled Enterprise throughout, and links back instead of repeating replication theory.

**After this lesson you will be able to:**

1. describe a causal cluster's anatomy: core members deciding by Raft majority, read replicas following read-only;
2. compute majorities and tolerated failures for $3$- and $5$-core clusters;
3. explain routing and causal consistency with bookmarks, and price a lagging replica read in transactions;
4. state plainly, every time: causal clustering is an Enterprise feature — Community single-server behaviour is [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]] to [[databases/engines/neo4j/06-how-it-stores-data|lesson 06]] and [[databases/engines/neo4j/08-backups-and-recovery|lesson 08]]'s dump drill.

**How to study it:** every number here is a model over stated memberships ($3$ cores, $2$ replicas, transaction positions $100$ against $97$). Nothing was clustered, elected or routed while writing; the Enterprise label is part of each claim, not a footnote.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What replication in Neo4j is
<!-- bite: ff1d18e4-aeee-45d2-97a4-6b769d5877af -->

One server's graph fits a laptop — what changes when the graph must survive a machine dying, and why is that story told here under an Enterprise label? A write commits only when a majority of cores has it, so the cluster survives minority failure without choosing two truths. A client that has written then reads is given a **bookmark** — a causal token naming how far it has seen — and routing sends its later reads to a member at least that far along, which is what *causal* buys over plain eventual: your own writes are read-your-writes visible, even when the read lands on a follower.

The honesty label leads, because the subject's pins are Community-shaped otherwise: **causal clustering is an Enterprise feature.** [[databases/engines/neo4j/01-installing-neo4j-and-connecting|Lesson 01]] to [[databases/engines/neo4j/06-how-it-stores-data|lesson 06]] run one `neo4j:5` container; this lesson's three cores and two replicas are a modelled Enterprise topology, its majorities are arithmetic, and its lag is transaction-position subtraction. Discovery and routing spellings (`neo4j://` addresses, routing procedure names) are written shapes queued for a first live Enterprise cluster, which this laptop subject has not run.

## Think of it like this
<!-- bite: cd41dc41-77b1-49ad-868e-fcbd3461ed11 -->

Think of the cores as Mama Put's three managers keeping one order book in a shared safe: a new entry counts only when at least two managers have initialled it, so any one manager can be away, ill or wrong about the door code and the book still agrees. Read replicas are photocopiers down the corridor: they copy every initialled page eventually, and a waiter sent to copy number three might read yesterday's last page. The bookmark is the waiter's note — "I have seen page 100; only send me to a copier at page 100 or beyond" — which is how the shop promises your own order back to you.

**Where the picture stops working.** Paper majorities are counted by people in the room. Raft majorities are counted over heartbeats and log positions across machines, elections take real time, and a copier three pages behind is a timing fact that routing must respect per read, per client. The worked examples count initials ($2$ of $3$, $3$ of $5$) and stale pages ($100 - 97 = 3$ transactions) — the arithmetic survives the metaphor, the timings do not, and none was measured here.

## Where we stopped
<!-- bite: 8ddb737f-f252-493e-bb51-e3054b9e1e53 -->

[[databases/engines/neo4j/06-how-it-stores-data|Lesson 06]] ended with one server's store files and a warm page cache: 26 nodes, 23 relationships, one member. This lesson multiplies that member into a modelled Enterprise cluster of five servers and asks what agreement, routing and lag do to the same graph's answers.

## Terms used in this lesson
<!-- bite: f9278ca6-f1ad-4448-9944-10f21874904e -->

1. **Causal cluster**: This is Neo4j's clustered deployment: core members agreeing on writes, read replicas following, clients routed with causal bookmarks. An Enterprise feature in this subject.
2. **Core member**: This is a voting cluster server participating in Raft agreement with a replica of the full graph and a copy of the transaction log.
3. **Read replica**: This is a non-voting cluster server following committed transactions read-only, serving reads that its applied position allows.
4. **Bookmark**: This is a causal token a client carries naming how far it has seen, so later reads route to a member at least that advanced.
5. **Routing**: This is discovery: a client asks any member where the leader and replicas are, then reads and writes at the routed addresses.

## 1. Anatomy: cores agree, replicas follow
<!-- bite: 28657547-39cf-4c50-84cb-e9f1469c5202 -->

A causal cluster splits its servers by job. **Core members** hold the graph, vote, and stand for election: writes are appended to their shared transaction log only under Raft majority agreement, which is the machinery that picks one leader and refuses split truths. **Read replicas** hold the graph too, apply the committed log as it arrives, and serve reads — but they cast no votes and can still be present when cores cannot agree. In the modelled topology used throughout: $3$ cores and $2$ read replicas, $5$ servers in all, $3$ of them voters.

Discovery answers "who exists and who leads" before any query: a client connecting with a `neo4j://` routing address (written shape) asks one member for the routing table, then dials the leader for writes and a replica — or a core — for reads its bookmark permits. The anatomy sentence to keep: agreement lives in the cores; capacity lives in the replicas; routing respects causality between them.

## 2. Majorities: the arithmetic that tolerates failure
<!-- bite: f863724b-e38a-445d-ad46-d7cb2ee74055 -->

Raft decides by strict majority of the voting cores: $\lfloor n/2 \rfloor + 1$ of $n$. Three cores need $2$ agreeing initials and tolerate $1$ failed core. Five cores need $3$ and tolerate $2$. An even count buys nothing extra — $4$ cores also need $3$ and tolerate only $1$ — which is why production topologies favour odd core counts, a fact of arithmetic, not of Neo4j.

```text
3 cores: majority 2, tolerated failures 1
5 cores: majority 3, tolerated failures 2
```

Replicas never enter the count: a replica's vote does not exist to be missed. When majority is lost, the cluster refuses new writes rather than diverging — availability is traded for the single agreed history, the host subject's replication lesson in cluster uniform.

## 3. Routing and bookmarks: reading your own writes
<!-- bite: 8f951175-7c5f-4b4a-94fb-b43983fad150 -->

A plain read replica may lag: modelled leader at transaction $100$, replica B applied $97$ — a read routed there for "the order I just wrote" would answer from the past. The bookmark closes exactly that hole. Every write response carries a causal token; the client (or its driver session, [[databases/engines/neo4j/10-from-a-backend|lesson 10]]) presents the latest token with later reads, and routing requires a member whose applied position covers it. Reads with no bookmark constraint may use any sufficiently caught-up member; reads after your own write wait — briefly, at a replica — for coverage, or route to a core.

The driver's side is the same promise spelled for code: sessions carry bookmarks between requests so causal consistency survives process boundaries only if the application threads the token through, which [[databases/engines/neo4j/10-from-a-backend|lesson 10]] prices into its session shapes. Forgetting the bookmark re-opens the $3$-transaction stale window of section 2's model.

## 4. What Community does instead, stated plainly
<!-- bite: 2b275a81-c143-43fe-9736-c8b2f321d058 -->

Everything above is Enterprise. A Community Neo4j server — the `neo4j:5` container of [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]] — is one member: no cores to elect, no replicas to route to, no bookmarks to thread. Its scaling answers are a bigger machine, a warmer page cache ([[databases/engines/neo4j/06-how-it-stores-data|lesson 06]] and [[databases/engines/neo4j/09-operating-it|lesson 09]]), and [[databases/engines/neo4j/08-backups-and-recovery|lesson 08]]'s dump-and-restore discipline. Presenting cluster behaviour as Community default would be this subject's one unforgivablelabel error, so the label rides on every section: **modelled, Enterprise-only, queued live.** When the subject's live list is worked by whoever next runs an Enterprise trial, majority timings, election behaviour and routing spellings are the first things to replace with observations.

## Worked example 1: majorities for three and five cores
<!-- bite: 75b81a24-a1ed-4e4d-b252-436e58bcbfcc -->

**Formula.** Majority $= \lfloor n/2 \rfloor + 1$; tolerated failures $= n - \text{majority}$.

**Knowns:** modelled core counts $n = 3$ and $n = 5$. Read replicas ($2$) cast no votes.

**Want:** both majorities and both tolerances $= ?$

## Worked example 1 continued: majorities for three and five cores
<!-- bite: edd45617-f3c9-497d-8ce5-bd54f0702cf7 -->

**Put in the values:** Three cores: $\lfloor 3/2 \rfloor + 1 = 1 + 1 = \mathbf{2}$ initials to commit; failures tolerated $3 - 2 = \mathbf{1}$.

Five cores: $\lfloor 5/2 \rfloor + 1 = 2 + 1 = \mathbf{3}$; tolerated $5 - 3 = \mathbf{2}$.

$$\text{ tolerated failures grow only with odd cores: } (3 \to 1),\ (5 \to 2)$$

One core can die under a $3$-core cluster and writes still commit, true later from any up-to-date member. Two simultaneous core deaths under the same topology and the book locks its safe rather than diverging — majority arithmetic, not mood.

![A table shows three cores needing a majority of two and tolerating one failure while five cores need three and tolerate two.](images/neo-07-majority.svg)

## Worked example 2: membership, voters against followers
<!-- bite: 555e3e9d-ad69-461a-88cb-12fe8cbfa533 -->

**Formula.** Servers $=$ cores $+$ read replicas $= 3 + 2 = 5$; voters $= 3$; writers' agreement pool $=$ cores only.

**Knowns:** the modelled topology of section 1. Jobs: cores vote and elect; replicas follow read-only.

**Want:** total servers, voters, and who writes $= ?$

## Worked example 2 continued: membership, voters against followers
<!-- bite: 392d7169-4ffb-465d-ac07-db922c572134 -->

**Put in the values:** Total servers:

$$3 + 2 = \mathbf{5}$$

Voters: the $3$ cores. Read replicas in the model: $2$, following the committed log, answering bookmark-permitted reads.

Writes enter through the leader core only, then replicate by Raft agreement to core majorities and onward to replicas. Losing a replica costs read capacity; losing cores beyond tolerance costs write progress — two different failures with two different prices, both Enterprise-modelled here.

![A table shows the modelled cluster as three core members and two read replicas totalling five servers.](images/neo-07-members.svg)

## Worked example 3: the three-transaction stale window
<!-- bite: b3502344-3755-4234-b56d-7fd3a6a400bf -->

**Formula.** Replica staleness $=$ leader position $-$ replica position $= 100 - 97$.

**Knowns:** modelled applied positions: leader $100$, replica A $100$, replica B $97$. A client bookmarked at $100$ asks for a read.

**Want:** replica B's staleness, and where the bookmarked read may go $= ?$

## Worked example 3 continued: the three-transaction stale window
<!-- bite: e83f3f46-ac0f-4e70-8e80-083a02bed64b -->

**Put in the values:** Substitute:

$$100 - 97 = \mathbf{3 \text{ transactions stale}}$$

Replica B is $3$ transactions behind: a read needing transaction $100$ cannot honestly land there. With the client's bookmark at $100$, routing sends it to replica A ($100$, covered), to a core, or waits for B to apply the missing $3$. Without the bookmark, the same read may answer $3$-stale from B — correct bytes, wrong moment. Causality is a routing constraint, priced in transactions.

![Bars show modelled applied transactions with the leader and one replica at 100 and the lagging replica at 97.](images/neo-07-lag.svg)

## Worked example 4: routing endpoints, counted
<!-- bite: 9584fffd-e5b9-4812-ac5a-2b81f9f31ed3 -->

**Formula.** Routing table entries $=$ cluster members $= 5$; write endpoints $=$ leader core $= 1$ at a time; bookmark-permitted read endpoints vary with applied positions.

**Knowns:** the five modelled servers of worked example 2; positions of worked example 3.

**Want:** table size, and the write endpoint count $= ?$

## Worked example 4 continued: routing endpoints, counted
<!-- bite: 21160a65-842d-4103-8f63-a135c30974a2 -->

**Put in the values:** The routing table the client caches lists every member it may need:

$$\text{endpoints} = 3 \text{ cores} + 2 \text{ replicas} = \mathbf{5}$$

Of those, exactly $\mathbf{1}$ leads at any moment and takes the writes; the others' read eligibility is per-position arithmetic (worked example 3). When leadership changes, the table updates through discovery — voters elect, routing relearns, bookmarks still guard causality across the change. Endpoint counting is trivial; endpoint truth is the Enterprise live run this lesson queues.

![A flow shows a client learning the routing table, writing to the leader core and reading under its bookmark.](images/neo-07-routing.svg)

## Common pitfalls
<!-- bite: 7af19708-4303-4712-9aa9-accb5212b9ca -->

1. **Teaching cluster behaviour as Community behaviour.** Causal clustering and online backup are Enterprise features. Every claim in this lesson is labelled modelled-Enterprise; a Community container will never elect a leader no matter how the lesson is skimmed.
2. **Counting replicas as votes.** Replicas follow; they do not initial. A $3$-core plus $2$-replica cluster tolerates $1$ core failure, not $2$ "server failures" (worked example 2).
3. **Choosing even core counts for the extra server.** $4$ cores need $3$ and tolerate $1$ — the same tolerance as $3$ cores for more cost. Odd counts are arithmetic's favourite shape.
4. **Dropping the bookmark between requests.** Causality survives only if the application threads the token. A bookmarkless read after your own write can land $3$ transactions stale in the model (worked example 3).
5. **Confusing routing answers with election timing.** The routing table says who leads now; Raft's heartbeat and election costs are live timings this subject queues, not numbers to quote from the model.
6. **Promising fresh reads from every replica.** Replicas are position-bound. Freshness is per-member arithmetic: covered members answer, lagging members wait or are skipped.

## Limits: where this lesson bends
<!-- bite: 9159cbca-6d37-4b19-b1a4-d97ac25bfe7d -->

- **All cluster behaviour is modelled.** Majorities are arithmetic and positions are stated model numbers; no election, heartbeat or routing exchange was observed. Enterprise trial spellings (`neo4j://`, routing procedures) are written shapes queued live.
- **Community has no cluster to misconfigure.** The subject's runnable world stays one server until [[databases/engines/neo4j/08-backups-and-recovery|lesson 08]]'s restores. Anyone needing voting replication is buying the Enterprise edition's feature set, licence included.
- **Majority loss trades availability for agreement.** Below quorum the modelled cluster refuses writes. That refusal is the design's honesty, not a bug to tune away with replica optimism.
- **Lag is a distribution, not a constant.** $3$ transactions stale is a worked moment, not an SLA. Live lag histograms belong to the first real cluster's monitoring ([[databases/engines/neo4j/09-operating-it|lesson 09]]'s panel shapes).

## Check your understanding
<!-- bite: 35b4941e-3656-41db-a722-33b3f4f9326d -->

Try each one before you open the answer.

1. <!-- q: mcq id="36c11efa" -->
   In the modelled causal cluster, who casts Raft votes?

   - [ ] All five servers equally
   - [x] The three core members only
   - [ ] The two read replicas only
   - [ ] Whichever server the client dials

   <details><summary>Answer</summary>

   Cores only: $3$ voters, $2$ read-only followers. Replicas' votes do not exist to be counted — worked example 2.
   </details>

2. <!-- q: mcq id="645c7c8b" -->
   Three cores tolerate how many simultaneous core failures for new writes, in the model?

   - [ ] 0
   - [x] 1, since majority is 2
   - [ ] 2, since replicas add votes
   - [ ] 3, the cluster is self-healing

   <details><summary>Answer</summary>

   $\mathbf{1}$: majority $2$ of $3$ commits. Tolerated $= 3 - 2 = 1$ — worked example 1.
   </details>

3. <!-- q: mcq id="120e3882" -->
   Leader at transaction 100, replica B at 97. Replica B is how stale?

   - [ ] 0: replicas are always current
   - [x] 3 transactions
   - [ ] 100 transactions
   - [ ] Stale until restarted

   <details><summary>Answer</summary>

   $100 - 97 = \mathbf{3}$ transactions stale in the model — worked example 3.
   </details>

4. <!-- q: mcq id="e7d3376e" -->
   What does a client bookmark guarantee in the routing story?

   - [ ] A faster connection
   - [x] Reads route to a member at least as far along as the token
   - [ ] Writes skip majority agreement
   - [ ] The leader's password

   <details><summary>Answer</summary>

   Causal coverage: a bookmarked-at-$100$ read cannot land on the $97$ replica — section 3.
   </details>

5. <!-- q: mcq id="ebf5f30f" -->
   Causal clustering is available in the Community container of [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]].

   - [ ] True: neo4j:5 includes it
   - [ ] True with a flag
   - [x] False: it is an Enterprise feature, modelled here only
   - [ ] True on Tuesdays

   <details><summary>Answer</summary>

   **False.** Enterprise-only, labelled on every section of this lesson; Community scaling is a bigger single server plus [[databases/engines/neo4j/06-how-it-stores-data|lesson 06]] to [[databases/engines/neo4j/09-operating-it|lesson 09]].
   </details>

## Check your understanding: worked problems
<!-- bite: a0b69e54-d118-4610-9218-febc37099d7a -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="37c8f4be" answer="6" -->
   A leader has applied 120 transactions and a replica has applied 114. How many transactions stale is the replica, in the model's arithmetic?

   <details><summary>Answer</summary>

   6. $120 - 114 = \mathbf{6}$ — worked example 3 with fresh positions.
   </details>

2. <!-- q: open id="7a00008c" -->
   State the majority and tolerated failures for a hypothetical 5-core cluster, and why 5 is preferred to 4.

   <details><summary>Answer</summary>

   Model answer: majority $\lfloor 5/2 \rfloor + 1 = \mathbf{3}$, tolerated $5 - 3 = \mathbf{2}$ failures (worked example 1). Four cores also tolerate only $1$, so the fifth core's cost buys no tolerance — odd counts win arithmetic.
   </details>

3. <!-- q: open id="0a59d120" -->
   A client wrote through the leader, holds a bookmark at transaction 100, and its next read routes to a replica applied at 97. What must routing do, and why?

   <details><summary>Answer</summary>

   Model answer: refuse that endpoint for this read — route to a covered member (replica at $100$, a core), or wait for the replica to apply the missing $3$. The bookmark is a causal floor, worked example 3.
   </details>

4. <!-- q: open id="05618e79" -->
   A colleague plans to "just add read replicas" to the Community container for fault-tolerant writes. Correct the plan in this lesson's terms.

   <details><summary>Answer</summary>

   Model answer: read replicas are Enterprise causal-cluster members that follow committed writes read-only — they add read capacity, never write tolerance, and they do not exist in Community. Write fault tolerance needs an Enterprise cluster's core majority (worked examples 1–2); Community answers with one well-run server.
   </details>

## Practice: rehearse the cluster on paper
<!-- bite: e9da1b2d-d06a-497d-a9f9-0a52f39458d3 -->

1. Compute majorities and tolerances for $3$ and $5$ cores from the formula; check the even-$4$ case buys nothing.
2. Take the modelled positions ($100$, $100$, $97$) and route three reads: bookmarkless, bookmarked at $100$, bookmarked at $97$ — say which members each may use.
3. Write the Enterprise label beside every claim you copied into your notes; delete any sentence that reads as Community behaviour.
4. List the live-run checks an Enterprise trial would replace: discovery address spelling, election timing, lag distribution.

**Done when** majorities read 2-of-3 tolerating 1 and 3-of-5 tolerating 2, the stale window computes to 3 transactions with correct routing for a bookmarked read, and every copied claim carries its Enterprise-modelled label.

## Before moving on
<!-- bite: 822380de-d336-4587-88ff-50ee5da66787 -->

You are ready for the next note when you can, without looking:

- separate voters from followers and count each;
- compute majority tolerance from core count alone;
- route a bookmarked read by applied positions, and recite the Enterprise label without prompting.

**Recap:** Causal clusters agree in the cores by Raft majority ($2$ of $3$, $3$ of $5$), follow read-only in replicas, and keep read-your-writes honest with bookmarks against transaction positions ($100$ against $97$: $3$ stale). All of it is **Enterprise, modelled** — Community remains the single `neo4j:5` server this subject runs.

**Previous:** [[databases/engines/neo4j/06-how-it-stores-data|06 — How It Stores Data]].

**Next:** [[databases/engines/neo4j/08-backups-and-recovery|08 — Backups and Recovery]]. Clusters aside, keeping the one graph safe: dump, load under a second name, verify counts — and the backup shape Enterprise adds.

## Related
<!-- bite: 8eaad843-ff53-40b7-8344-7126118ebec1 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]], whose leaders and lag this lesson clusters.
- The streaming cousin: [[databases/engines/postgresql/07-replication-and-scaling|PostgreSQL 07 — Replication and Scaling]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: ec86aa1b-038b-49ab-910a-8ef05a1f30a4 -->

**Level:** Intermediate to advanced. Part of the Neo4j subject. Covers causal-cluster anatomy (core members and read replicas), Raft-backed agreement and discovery named as shapes, majority arithmetic ($2$ of $3$ tolerating $1$; $3$ of $5$ tolerating $2$), routing with causal bookmarks, and replica lag modelled in transaction positions ($100$ against $97$). Folded from the former NoSQL reference §2.4 graph framing and §8 graph-decision slices, adapted to Mama Put's membership arithmetic and credited here in plain text rather than copied; the reference's scale-out optimism is corrected by the Enterprise label the task demands. **Written-not-run, Enterprise-modelled:** no `neo4j:5` image was present locally (let alone an Enterprise cluster), nothing was pulled, and causal clustering is an Enterprise feature — majority, election and routing behaviour here is modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, never presented as Community behaviour.
