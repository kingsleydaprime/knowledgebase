---
id: 2614aea5-cec1-455e-a9ee-781df045ab6d
---

# Introduction to Architecture

**Software architecture is planning how the parts of a large system fit together, so it can serve many users, keep working when something breaks, and keep its data correct.**

## Before you start
<!-- bite: a630b4a9-88e6-4390-ae8a-23fd554e6129 -->

You should already know how a backend and a database work. [[backend/index|Backend]] teaches the backend side, and [[databases/index|Databases]] teaches the storage side. [[networking/index|Networking]] helps later, when the subject reaches systems spread across many machines.

By the end of this lesson you can:

- say in your own words what software architecture is for;
- name the route through this subject, from design fundamentals to case studies;
- say what you will have done by the end: plan a system, explain its trade-offs, and answer design questions;
- say what to have ready before [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index|lesson 01]]: nothing to install here, but paper and pencil for the sketches and rough estimates later lessons ask for.

## What software architecture is
<!-- bite: 49e5a5e1-bb0e-484b-9571-299c6b40c395 -->

A small app can run on one computer with one database. When millions of people use it, that stops working: one computer cannot handle the load, and if it fails, everything goes down. So big systems are spread across many machines, with pieces that share requests between servers, keep popular answers ready, and pass slow work along to be done later.

Architecture is choosing those pieces and how they connect, and understanding the trade-off each choice makes. There is no single best design. There is only a design that fits the needs written down first: how many users, how fast answers must be, how often the system may be down, and how fresh its data must be.

This subject has two halves. System design is the practical skill of planning a system for given numbers, and it is also a standard interview for senior roles. The theory half underneath it asks why getting many machines to agree is genuinely hard, and which methods make it work.

## Think of it like this
<!-- bite: fbc79e73-1290-475d-be7c-258d495c38ff -->

Think of planning a building before anyone picks up a tool. You would not start by choosing paint. You would ask who will use the building, how many people it must hold, where the doors and stairs go, and which parts must keep working if one part fails. Only then would you draw the plan and choose the materials.

That is the shape of architecture for software. The plan comes before the building, and every drawing decision is made knowing what it will cost later.

**Where the analogy stops working.** A building mostly stays as built. A running system changes while it is serving people: its numbers grow, its requirements shift, and parts break in the middle of the day. That is why this subject keeps coming back to estimates, assumptions, and what happens when things fail.

## What you'll learn in this subject
<!-- bite: 00d2e66e-35b1-4b7e-a674-5134bb36bb92 -->

The lessons, in order:

- **System design fundamentals:** **How to Approach System Design**; **Scalability & Performance**; **Availability & Reliability**; **CAP & Consistency**.
- **Building blocks:** **Load Balancing & Proxies**; **Caching**; **Databases at Scale**; **Messaging & Async**; **Communication**.
- **Architectural patterns:** **Monolith / Microservices / Serverless**; **Resilience Patterns**; **Data & Integration Patterns**; **Microservices Patterns**; **Transactional Outbox**.
- **Distributed systems theory:** **What Makes It Hard**; **Theoretical Limits**; **Time & Ordering**; **Consistency Models**; **Replication**; **CRDTs & Conflict Resolution**; **Consensus & Paxos**; **Raft in Depth**; **Coordination Services**; **Distributed Transactions**; **Modern Distributed Transactions**; **The Log & State Machines**; **Partitioning**; **Failure Detection & Membership**; **Testing Distributed Systems**.
- **Case studies:** **Designing Real Systems**, putting it all together on real examples.

By the end you will be able to plan a system step by step, choose between building blocks such as caches, queues and kinds of database, choose between one big app and many small services, explain why machines on a network struggle to agree, and answer system design interview questions.

Read the sections in order. The first half is practical system design. The later theory section is harder and more theoretical, and it makes more sense once the practical half is in place.

## Check your understanding
<!-- bite: a3b17291-967b-4f7d-970b-254f1c1922c2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d508f5b5" -->
   Which sentence best says what software architecture is?
   - [x] Planning how the parts of a large system fit together, with each trade-off understood
   - [ ] Writing the screens a person taps in an app
   - [ ] Choosing the colour and font of a website

   <details><summary>Answer</summary>

   The first one. Architecture is the plan for how the parts connect, serve many users, survive failures, and keep data correct.

   </details>

2. <!-- q: open id="bcc73c1f" -->
   Why does this subject say there is no best architecture, only one that fits?

   <details><summary>Answer</summary>

   Model answer: because every choice gives up something. A design gains speed, reliability, freshness or simplicity by costing another quality, so it can only be judged against the needs written down first.

   </details>

3. <!-- q: gap id="f1957d8d" answers="trade-off|tradeoff" -->
   Every design choice in architecture is a ___: something gained, and something given up.

   <details><summary>Answer</summary>

   A trade-off.

   </details>

## Before moving on
<!-- bite: 5e718642-b9ed-4c09-ab19-23902266db93 -->

**Done when** you can say, in your own words and without looking: what software architecture is for, what its two halves are, and the main groups on the route through this subject.

**Next:** [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index|01 — How to Approach System Design]]. It gives you the repeatable method the rest of the subject feeds into, and it is taught as a folder lesson with its own practice work beside it.

## Related
<!-- bite: 5fcc49a1-dbed-486e-b4be-47a478298c71 -->

- [[architecture/index|Architecture index]] — what the subject is, what you will be able to do, and where to start.
- [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index|01 — How to Approach System Design]] — the first lesson: a step-by-step method for designing a system.

## About this lesson
<!-- bite: 3f1ee2c9-e87a-4e24-a824-18642eccab24 -->

**Level:** Beginner. **Covers:** what software architecture is, what it is for, and the route through this subject. **Sources:** the architecture subject index and its first lesson, How to Approach System Design.
