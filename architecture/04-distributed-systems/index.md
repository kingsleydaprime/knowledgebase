# Distributed Systems

**A distributed system is one that runs across several machines that talk over a network; this section is the theory of why that is hard and the algorithms that make it work.**

It is the hardest and most foundational material in Architecture, and exactly what the build-your-own Redis, database and Raft key-value store projects need. You will not fully grasp it without implementing it, especially [[architecture/04-distributed-systems/08-raft-in-depth|Raft]].

The lessons fall into five parts. Each opens with an everyday picture before going to full depth, and ends with a **Key insight**. Read A→C, then build a Raft key-value store, then D→E.

## What you'll be able to do

By the end of this section you will be able to:

- explain partial failure, the timing and clock models, and the limits set by FLP and CAP;
- order events with Lamport, vector and hybrid logical clocks;
- compare consistency models, replication schemes and CRDTs;
- explain Paxos and Raft in depth, and use leases and fencing tokens;
- reason about distributed transactions from 2PC to Spanner, and about logs, partitioning and failure detection;
- test a distributed system with Jepsen-style checks, simulation and TLA+.

## Part A — Foundations (the models & limits)
1. [[architecture/04-distributed-systems/01-what-makes-distributed-systems-hard|01 — What Makes It Hard]] — partial failure, the failure/timing/clock models, process pauses, why perfect failure detection is impossible, safety vs liveness, the 8 fallacies
2. [[architecture/04-distributed-systems/02-theoretical-limits|02 — Theoretical Limits]] — Two Generals, FLP, CAP → PACELC, the consistency/latency tradeoff, CALM
3. [[architecture/04-distributed-systems/03-time-and-ordering|03 — Time & Ordering]] — happens-before, Lamport & vector clocks (worked traces), Hybrid Logical Clocks, TrueTime

## Part B — Consistency & Replication
4. [[architecture/04-distributed-systems/04-consistency-models|04 — Consistency Models]] — linearizable → sequential → causal → eventual, session guarantees, the cost of strong consistency
5. [[architecture/04-distributed-systems/05-replication|05 — Replication]] — leader / multi-leader / leaderless, quorums, read-repair, anti-entropy, the Dynamo lineage
6. [[architecture/04-distributed-systems/06-crdts-and-conflict-resolution|06 — CRDTs & Conflict Resolution]] — LWW, state/op CRDTs, causal merge, version vectors, where it's used

## Part C — Consensus
7. [[architecture/04-distributed-systems/07-consensus-and-paxos|07 — Consensus & Paxos]] — why agreement is hard, Paxos & Multi-Paxos, quorums, where it's used (etcd, ZooKeeper)
8. [[architecture/04-distributed-systems/08-raft-in-depth|08 — Raft in Depth]] — RPCs field-by-field, log matching, the Figure-8 commitment rule, membership changes, snapshots, linearizable client sessions, ReadIndex
9. [[architecture/04-distributed-systems/09-coordination-services|09 — Coordination Services]] — ZooKeeper/etcd, leases, fencing tokens, VR/ZAB, BFT/PBFT

## Part D — Transactions & Storage
10. [[architecture/04-distributed-systems/10-distributed-transactions|10 — Distributed Transactions]] — 2PC/3PC, isolation levels, MVCC, the saga pattern, idempotency
11. [[architecture/04-distributed-systems/11-modern-distributed-transactions|11 — Modern Distributed Transactions]] — Spanner/TrueTime, Percolator, Calvin, CockroachDB
12. [[architecture/04-distributed-systems/12-the-log-and-state-machines|12 — The Log & State Machines]] — replicated state machines, Kafka, LSM-trees, CDC, event sourcing

## Part E — Partitioning & Operations
13. [[architecture/04-distributed-systems/13-partitioning|13 — Partitioning]] — sharding strategies, consistent hashing, rebalancing, hotspots
14. [[architecture/04-distributed-systems/14-failure-detection-and-membership|14 — Failure Detection & Membership]] — heartbeats, phi-accrual, gossip, SWIM, anti-entropy, split-brain
15. [[architecture/04-distributed-systems/15-testing-distributed-systems|15 — Testing Distributed Systems]] — Jepsen, deterministic simulation, chaos, TLA+

## How to actually learn this

Reading isn't enough here — distributed systems reward *implementation* more than any other topic. The path that sticks: read Part A–C, then **build a Raft KV-store** — the full build guide is [[build-your-own-shit/20-your-own-raft-kv-store|Your Own Raft Key-Value Store]], and the [[architecture/05-case-studies/index|Case Studies]] are the systems that did it for real. It forces every consensus edge case to become real. Then the transactions / storage / ops parts land, because you've felt why they're hard.

## Related
- [[databases/index|Databases]] — the single-node view: MVCC, WAL, and the operator's side of replication and sharding
- [[architecture/01-system-design-fundamentals/04-cap-and-consistency|04 — CAP & Consistency]] — the fundamentals-level view of what this section proves
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency (Java)]] — the single-machine version of many of these problems
- [[architecture/05-case-studies/index|Case Studies]] — the build-your-own projects that make this real
- [[build-your-own-shit/20-your-own-raft-kv-store|Your Own Raft Key-Value Store]] — **the build guide for this whole section**: election, replication, the commit rule, and deliberate partitions

## About this section

- **Level:** advanced.
- **Sources:** roadmap.sh has no distributed-systems roadmap, so this comes from the standard works: Kleppmann's *Designing Data-Intensive Applications*, MIT 6.824, and the primary papers (Lamport, FLP, CAP/Gilbert–Lynch, Raft, Spanner).
