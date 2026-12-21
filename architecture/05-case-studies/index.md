# Case Studies & Practice

**Case studies are where the theory becomes skill: designing real systems with the framework, and building your own versions of the systems themselves.**

## What you'll be able to do

By the end of this section you will be able to:

- design a URL shortener, a news feed, a rate limiter and a chat system with the framework;
- pick a build-your-own project that turns a section of this subject into working code.

## Lessons

1. [[architecture/05-case-studies/01-designing-real-systems|01 — Designing Real Systems]] — the classic design problems (URL shortener, a news feed, a rate limiter, a chat system) worked through the [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index|How to Approach System Design]], and how to reason about each

## Build it to learn it

Reading distributed-systems theory without implementing it is famously ineffective — the reps are in the building. The flagship systems projects (in [[project-ideas|Project Ideas]]):

- **Your own Redis** — in-memory data structures + a network protocol + persistence
- **Your own database** — a storage engine (B-tree/LSM), indexing, transactions
- **Your own git** — content-addressable storage, DAGs, the object model
- **A Raft key-value store** — [[architecture/04-distributed-systems/07-consensus-and-paxos|Consensus & Paxos]] made concrete: leader election, log replication, fault tolerance

Each one turns a section of this subject from words into something you understand in your bones.

## Related
- [[architecture/index|Architecture]] — the whole subject
- [[project-ideas|Project Ideas]] — the build-your-own-X projects
- [[architecture/system-design-reference|System Design — Comprehensive Reference Guide]] — the cheat-sheet for the interview

## About this section

- **Level:** advanced.
- **Sources:** checked against the [roadmap.sh system design roadmap](https://roadmap.sh/system-design).
