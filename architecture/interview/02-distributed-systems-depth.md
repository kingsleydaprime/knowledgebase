---
id: 82ac214b-c2d9-4abf-a017-a457afc371ed
kind: interview-bank
---

# Architecture Interview Questions: Distributed Systems Depth

**This round checks whether you understand distributed systems or only remember the patterns.**

Infrastructure, platform and senior backend jobs use this round. Expect to be asked why exactly-once is impossible, how consensus works, why clocks lie, and how you'd test any of it.

## Messages and ordering

### Exactly-once delivery
<!-- q: interview id="dac7d7f3" level="advanced" hot="2" -->

Why is exactly-once delivery impossible, and what do you build instead?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The sender can't tell "my message was lost" from "the reply was lost".
- If it retries, the receiver may process the message twice; if it doesn't, the message may be lost.
- No protocol fixes this, because the doubt is in the failure model, not the implementation.
- Build at-least-once delivery plus an idempotent receiver ("effectively once"): deduplicate on a message ID, or make the operation naturally idempotent, such as `SET x = 5` instead of `INCREMENT x`.

**Follow-up:** Kafka advertises "exactly-once semantics". Is that a contradiction?

**Detail worth adding:** No, but it's narrow: exactly once *within Kafka*, through idempotent producers and transactional writes to Kafka topics. The moment a consumer writes to an outside database, you're back to needing idempotency there. Vendors blur this; knowing where the boundary sits shows you've read the design, not the marketing.

**Revise:** [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]], [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]].

</details>

### Ordering with timestamps
<!-- q: interview id="5598be15" level="advanced" hot="2" -->

Why can't you use timestamps to order events across machines?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Clock skew: physical clocks drift, NTP corrects them in jumps (so time can go backwards), and VM pauses or garbage collection can freeze a process for seconds.
- Two events microseconds apart on different machines can carry timestamps in the wrong order.
- So last-write-wins with wall clocks silently loses data.
- Use logical clocks: Lamport clocks give an order consistent with cause and effect; vector clocks can tell "happened before" from "concurrent", which lets you *detect* a conflict instead of overwriting it.

**Follow-up:** How does Google Spanner get usable timestamps anyway?

**Detail worth adding:** TrueTime: GPS receivers and atomic clocks keep the uncertainty small and *known*, and Spanner waits out that uncertainty before committing, so timestamps are guaranteed to be in order. It buys its way out of the clock problem with hardware. Without that hardware, Hybrid Logical Clocks combine a physical clock with a logical counter to keep both causality and a rough wall-clock meaning.

**Revise:** [[architecture/04-distributed-systems/03-time-and-ordering|Time and Ordering]].

</details>

### The log as an abstraction
<!-- q: interview id="08614c9a" level="advanced" hot="1" -->

Why is "the log" such a fundamental abstraction in distributed systems?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A log is an append-only, totally ordered sequence of records.
- Any two replicas that apply the same log in order reach the same state: the replicated state machine idea.
- That's how consensus systems, database replication and Kafka all work.
- The same idea appears as write-ahead logs, replication streams, Kafka partitions, event sourcing, CDC pipelines and Raft's log.

**Follow-up:** What does it mean to say the log turns state into a derivative of history?

**Detail worth adding:** Instead of storing "what the value is", you store "what happened, in order", and the current state is a view you compute from it. You can rebuild that view, replay it to fix a bug, or compute a different view for a new use. That's why event sourcing, CDC and stream processing are the same idea in different clothes.

**Revise:** [[architecture/04-distributed-systems/12-the-log-and-state-machines|The Log and State Machines]].

</details>

## Agreement and consistency

### Consensus, Raft and Paxos
<!-- q: interview id="5cba3d34" level="advanced" hot="2" -->

Explain consensus. Why is Raft easier to understand than Paxos?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Consensus is getting N nodes to agree on a value despite failures, with safety (never disagree) and liveness (eventually decide).
- FLP proves you can't guarantee both in a fully asynchronous system with even one faulty node, so real systems use timeouts and give up guaranteed liveness.
- Paxos describes independent proposals reaching agreement, and leaves the practical version (Multi-Paxos) largely as an exercise; it's famously hard to implement.
- Raft splits the problem into leader election, log replication and safety, and adds a strong leader: entries only flow from leader to followers, which removes huge amounts of case analysis.
- Raft was designed for understandability as a stated goal, which is unusual.

**Follow-up:** What stops Raft losing an entry that was already committed?

**Detail worth adding:** A candidate wins an election only if its log is at least as up to date as each voter's, so a node missing a committed entry can't become leader. And the subtle "Figure 8" rule: a leader may not commit an entry from an earlier term just by counting replicas; it must first commit an entry from its own term. Naming that rule shows you read the paper; implementing Raft yourself is the strongest answer of all.

**Revise:** [[architecture/04-distributed-systems/07-consensus-and-paxos|Consensus and Paxos]], [[architecture/04-distributed-systems/08-raft-in-depth|Raft in Depth]].

</details>

### Consistency models
<!-- q: interview id="01ee6821" level="advanced" hot="1" -->

Walk me through the consistency models, from strongest to weakest.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Linearizable: behaves like a single copy; every read sees the latest write; needs coordination, costs latency, and can't survive a partition.
- Sequential: every node sees operations in the same order, though not necessarily real-time order.
- Causal: operations related by cause and effect are ordered everywhere, concurrent ones may differ; the strongest model possible without coordination.
- Eventual: replicas agree once writes stop, with no promise about when or what you see meanwhile.
- They're a cost spectrum, not a quality ranking: choose per operation (a "like" count can be eventual, an account balance can't).

**Follow-up:** Which guarantees do users actually notice?

**Detail worth adding:** The session guarantees. Read-your-writes: you see your own comment after posting (the classic bug when reads go to a lagging replica). Monotonic reads: you never see time go backwards between two refreshes. Consistent prefix: you never see a reply before the message it answers.

**Revise:** [[architecture/04-distributed-systems/04-consistency-models|Consistency Models]].

</details>

### CRDTs
<!-- q: interview id="dcb60c71" level="advanced" hot="1" -->

What are CRDTs, and when would you use one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Data structures whose merge is commutative, associative and idempotent, so replicas converge whatever order updates arrive in, even if they arrive twice.
- Convergence needs no coordination: no consensus, no leader, no locks; just merge on reconnect.
- Examples: counters that only grow or that add and subtract, add-wins sets, and sequence CRDTs (Yjs, Automerge) behind collaborative editors.
- Use them for offline-first and collaborative apps: shared documents, local-first apps, carts that must never lose an item.

**Follow-up:** What can't a CRDT do?

**Detail worth adding:** It guarantees convergence, not that the result is what users wanted: an add-wins set brings back an item someone deleted while another device added it. And it can't enforce a global rule like "the balance must never go negative", because that needs coordination by definition. Volunteering the limits is what makes the answer strong.

**Revise:** [[architecture/04-distributed-systems/06-crdts-and-conflict-resolution|CRDTs and Conflict Resolution]].

</details>

### Two-phase commit or saga
<!-- q: interview id="c2a9cb8f" level="advanced" hot="2" -->

Two-phase commit or a saga: when do you use each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Two-phase commit: a coordinator asks everyone to prepare, then commits if all agree; it gives atomicity.
- But it blocks: if the coordinator dies after "prepare", participants hold their locks with no way to decide, so it's bad for availability and doesn't scale past a few tightly coupled parties.
- A saga is a sequence of local transactions, each with a compensating transaction that undoes it: non-blocking and scalable.
- But a saga has no isolation: others can see half-finished states.
- Use 2PC inside one system that truly needs atomicity (a distributed database's internals); use sagas across services, which is nearly always the case in applications.

**Follow-up:** Is a compensating transaction just a rollback?

**Detail worth adding:** No. You can't unsend an email or unship a package; you send an apology or process a return. Designing the compensation is a *business* decision, not a technical one, and it's the hardest part of adopting sagas.

**Revise:** [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]], [[backend/12-microservices/06-sagas-1/index|Sagas 1]].

</details>

## Failure and testing

### Detecting a failed node
<!-- q: interview id="f673d26e" level="advanced" hot="1" -->

How does a system detect that a node has failed?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Fundamentally it can't: a crashed node, a slow node and a cut-off node look the same.
- Every failure detector is a timeout guess, trading detection speed against false alarms.
- Heartbeats with a fixed timeout are crude; phi-accrual detectors output a suspicion level from the pattern of past heartbeats, so the app picks its own threshold.
- Gossip spreads membership news scalably, each node telling a few random peers; SWIM adds indirect probing, asking other nodes to check before declaring one dead.

**Follow-up:** What is split-brain, and what stops a revived old leader from doing damage?

**Detail worth adding:** Split-brain is when both sides of a partition think the other is dead and each elects a leader. A quorum prevents two leaders acting, because there can only be one majority. Fencing tokens handle the old leader that wakes up: each new leader gets a higher number, and the storage layer rejects writes carrying an older one. Fencing tokens are the mechanism most people miss.

**Revise:** [[architecture/04-distributed-systems/14-failure-detection-and-membership|Failure Detection and Membership]].

</details>

### Testing a distributed system
<!-- q: interview id="344f2fd5" level="advanced" hot="1" -->

How do you test a distributed system?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Normal tests miss these bugs, because they live in interleavings and partial failures that the happy path never produces.
- Jepsen: run operations on a real cluster while injecting partitions and clock skew, then check the history for consistency violations; it has found serious bugs in most commercial distributed databases.
- Deterministic simulation (FoundationDB's approach): run the whole system in a simulated, single-threaded world with controlled clocks and messages, so every bug reproduces from a seed.
- Chaos engineering in production, with a hypothesis and a limited blast radius.
- TLA+ to check the protocol's design before writing code, as AWS does for S3 and DynamoDB.

**Follow-up:** What's the mindset shift behind all of these?

**Detail worth adding:** You're not testing that it works; you're testing that it doesn't break in ways you can't imagine. So you *generate* interleavings and failures instead of writing them by hand, because the bug is in the case nobody thought to write.

**Revise:** [[architecture/04-distributed-systems/15-testing-distributed-systems|Testing Distributed Systems]].

</details>

### The hardest thing
<!-- q: interview id="fe60ff7e" level="advanced" hot="2" -->

What's the hardest thing about distributed systems?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Partial failure.
- In one process, things work or crash; across a network, a call can succeed, fail, or hang forever with no way to tell "dead" from "slow".
- Almost every hard problem follows from that: consensus needs timeouts, exactly-once is impossible, split-brain happens, and idempotency exists to survive it.
- Tie it to something you've actually hit: a duplicate message, an idempotency bug, replication lag.

**Follow-up:** Why does the interviewer want a story from you, not just the abstraction?

**Detail worth adding:** Because it's an open question about how you think, and a concrete story shows you've met the problem rather than read about it. The best answer has both: the elegant reason (partial failure) and the time it cost you a weekend.

**Revise:** [[architecture/04-distributed-systems/01-what-makes-distributed-systems-hard|What Makes Distributed Systems Hard]].

</details>
