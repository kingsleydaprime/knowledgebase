---
id: fe5cf4ff-df80-4a17-a28f-0607c39e0a2f
---

# Introduction to Neo4j

**Neo4j is a graph database where entities are nodes and the relationships between them are stored first-class, so questions about paths and connections are traversals instead of joins.**

## Before you start
<!-- bite: baa10808-3dca-4ca5-bcdc-3964ea912505 -->

Before [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]], you will need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so Neo4j can run in a container instead of being installed as a system service;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the graph model as an idea, including nodes and relationships. This subject teaches what Neo4j does with those ideas, and links back instead of repeating them.

You do not need a programming language for [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]].

By the end of this lesson you can:

1. say what Neo4j is for, in your own words;
2. name the route through [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]] to [[databases/engines/neo4j/10-from-a-backend|lesson 10]];
3. say what you will have built by the end of the subject;
4. know what to have ready before [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]].

## What Neo4j is
<!-- bite: aab3a3d1-9bef-4906-967b-6a774cda7051 -->

The databases subject showed how any database works underneath. But what if the connections between things matter more than the things themselves?

Neo4j exists for questions that are really about paths and connections: who is linked to whom, through what, and how far apart two things are. In this vault every engine subject builds the same project, the data layer for Mama Put, a food-ordering business with a menu, customers, orders, payments and evening reports, so Neo4j's job here is that business as a graph of nodes joined by relationships.

The [[databases/index|databases subject]] stays the theory that is true of every engine, and its model lessons own the graph idea. This subject is narrower: it teaches what Neo4j specifically does with that idea. Reach for a graph database when following relationships is the question itself, and storing each connection first-class saves rebuilding it every time. Reach for a relational engine instead when the main work is records in tables and joining them with SQL, which is the shape the relational subjects assume. This subject is written-not-run, so it claims no live server behaviour; its graphs are modelled shapes to verify when you run them.

## Think of it like this
<!-- bite: 01891628-a93d-4cbc-9757-e682422bf0e3 -->

Picture a wall map in the Mama Put office. Each customer, dish and order is a pin, and lengths of string join the pins that are connected: this customer placed that order, that order contains this dish. To answer who has ever ordered the jollof, or which customers are connected through a shared dish, you follow the string from pin to pin rather than hunting through separate notebooks for matching names.

**Where the analogy stops working:** string on a wall tangles, cannot be searched, and cannot be counted safely when two people edit it at once. Neo4j stores the connections themselves as data, so following them is a query the engine answers directly — and this subject teaches modelling those connections honestly, in lessons written without running a server.

## The key ideas, before you start
<!-- bite: 8e607f0a-5e87-4784-aee5-9005ae840a19 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Things are nodes, connections are relationships.** A customer and a dish are nodes, "ordered" is the relationship between them, and both can carry properties ([[databases/engines/neo4j/02-modelling-the-data|lesson 02]]).
2. **Relationships are stored, not worked out.** Each node points straight at its neighbours, so following a connection needs no join ([[databases/engines/neo4j/06-how-it-stores-data|lesson 06]]).
3. **You ask by describing a shape.** You describe the pattern you want, such as a customer who ordered a dish, and Neo4j finds every match ([[databases/engines/neo4j/03-querying|lesson 03]]).
4. **A path can be any length.** One question can follow connections two, five or any number of steps deep, such as friends of friends of friends ([[databases/engines/neo4j/03-querying|lesson 03]]).
5. **An index finds where to start.** An index finds the starting nodes quickly, and from there Neo4j walks the relationships ([[databases/engines/neo4j/04-indexes|lesson 04]]).

## What you'll learn in this subject
<!-- bite: b7af85e1-cd63-4bf7-b443-a0957c816e68 -->

By the end you will have built the Mama Put data layer as a Neo4j graph, growing from its first seeded nodes and relationships to a version used from a backend. The route is:

1. **Installing Neo4j and Connecting** — running it on your laptop and talking to it in its browser and shell for the first time.
2. **Modelling the Data** — nodes, labels and relationships with properties; Mama Put as a graph.
3. **Querying** — pattern questions, paths of any length, and counting what they match.
4. **Indexes** — property, composite and text indexes, and rules that stop duplicates.
5. **Transactions and Concurrency** — guarded writes, and keeping things unique when writers race.
6. **How It Stores Data** — the native graph store, direct links between neighbours, and the page cache.
7. **Replication and Scaling** — clustered copies and read replicas, taught as modelled shapes.
8. **Backups and Recovery** — dumping the graph and restoring it under a second name.
9. **Operating It** — reading query plans, finding slow questions and watching memory pressure.
10. **From a Backend** — the driver shapes, sessions and safe parameterised questions from application code.

## Check your understanding
<!-- bite: 2175585c-5dd0-4f66-8f39-e95d92dfaaf1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4db10e17" -->
   The question is which customers are connected through dishes they have both ordered, following links step by step. Which engine in this group is built around that shape?
   - [x] Neo4j, where relationships are stored first-class and followed as traversals
   - [ ] SQLite, a whole database in one file with no server
   - [ ] Redis, an in-memory store used beside a main database

   <details><summary>Answer</summary>

   Neo4j. Connections are data there, so a question about paths becomes a traversal instead of a chain of joins rebuilt by hand.

   </details>

2. <!-- q: open id="648c51b3" -->
   In your own words, what is the difference between the databases subject and this Neo4j subject?
   <details><summary>Answer</summary>

   Model answer: the databases subject is the theory that is true of every engine, and its model lessons own the graph idea of nodes and relationships. This subject is what Neo4j specifically does with that idea, lesson by lesson, on the Mama Put project.

   </details>

3. <!-- q: gap id="61184ff6" answers="relationships" -->
   In Neo4j, entities are nodes and the ___ between them are stored first-class.
   <details><summary>Answer</summary>

   Relationships. Storing the connections themselves, not just the things connected, is what makes Neo4j a graph database.

   </details>

## Before moving on
<!-- bite: 2350fc49-b1ca-4f45-a2d4-300bb806cdbf -->

Neo4j is the graph engine this subject uses to build Mama Put's data layer as nodes and relationships, from a first connection through modelling, querying patterns, indexes, guarded writes, storage, copies, recovery and operating it, to use from a backend.

Done when: you can summarise in your own words what Neo4j is for, name the route from [[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]] to [[databases/engines/neo4j/10-from-a-backend|lesson 10]], and say what you will have built.

**Next:** [[databases/engines/neo4j/01-installing-neo4j-and-connecting|01 — Installing Neo4j and Connecting]], where you start it on your laptop for the first time.

## Related
<!-- bite: 27cd5f61-4902-49a0-9a61-dbf1048eff3a -->

- [[databases/engines/index|database engines]]
- [[databases/engines/neo4j/01-installing-neo4j-and-connecting|01 — Installing Neo4j and Connecting]]

## About this lesson
<!-- bite: 2148abe4-dbbd-4bdf-b1df-192f88b71c38 -->

**Level:** Beginner. **Covers:** what Neo4j is, where it sits beside the databases core, and the route through this subject. Sources: this subject's index and lesson 01 of this subject.
