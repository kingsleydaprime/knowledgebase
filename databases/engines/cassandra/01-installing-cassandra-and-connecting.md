---
id: 905fc23a-7ecf-43c4-8780-bbb2f8b8bd4d
---

# Installing Cassandra and Connecting

**Cassandra is a wide-column database that runs as a cluster of equal nodes: every node can accept writes, partitions are placed on nodes by a hash token, and copies are kept on several nodes so one machine can die without the data dying with it.**

## Before you start
<!-- bite: 16b77ff2-5a97-4794-a73e-1b900876bba1 -->

You need:

- a terminal you can type commands into;
- Docker, so Cassandra can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the wide-column idea as a model. This subject teaches what Cassandra does with that idea in CQL, the Cassandra Query Language, and links back instead of repeating the theory.

You do not need a programming language for this lesson.

**After this lesson you will be able to:**
1. start Cassandra 5.0 in a container with a persistent data volume;
2. connect with `cqlsh`, the terminal client, and prove which node and keyspace you are talking to;
3. use the handful of `cqlsh` and `nodetool` commands you will use in every later lesson;
4. say honestly what is modelled, on which version line, and what has not been run yet.

**How to study it:** type every command yourself. Before each result, predict what it will show, then check. This lesson opens the subject: everything later stands on this connection working, and on the honesty about how it was checked.

## What Cassandra is
<!-- bite: cb88d2d7-66c0-4a48-97a0-3354a67beec0 -->

Cassandra is a cluster program pretending to be one database, so how do you start one laptop node, prove which server answered, and know what you did not run? On your laptop it usually runs as one container holding one node, so starting, stopping and deleting it never touches the rest of your system. The namespace it keeps data in is called a keyspace, and the project keyspace in this subject is `mama_put`, holding the Mama Put menu, customers, orders and the reports the owner reads each evening, remodelled query-first in [[databases/engines/cassandra/02-modelling-the-data|lesson 02]].

This subject teaches the ideas of the [[databases/index|databases subject]] from Cassandra's side. The theory stays there; here you learn the commands, the type names, the traps and the exact words Cassandra uses back at you.

## Think of it like this
<!-- bite: d0a67ded-4fbd-4702-a9b2-6f91636c19f1 -->

Think of one node as one branch kitchen with its own notebooks. A real Mama Put branches system has several kitchens sharing the order pad by phone, each holding copies of the pages it is responsible for. Your laptop container is the rehearsal: one kitchen, pretending to be a branch, with the phone line for later branches already installed.

**Where the picture stops working.** A rehearsal kitchen that closes for the night keeps its notebooks in a drawer. A container keeps its data only if the lesson command puts a named volume under the data directory. Which of those happened is your choice, and [[databases/engines/cassandra/08-backups-and-recovery|lesson 08]] is where you learn to make sure the data survives the choices you did not intend.

## Terms used in this lesson
<!-- bite: a7cc9d73-a469-4552-8c94-5e3a271e4d5d -->

1. **Node**: This is one running Cassandra server process. A cluster is several nodes that gossip about each other and share the token ring.
2. **Cluster**: This is the set of nodes acting as one database. Every node is equal; there is no primary node to elect.
3. **Keyspace**: This is Cassandra's namespace, roughly a database inside a server: it holds tables and one replication setting. This lesson creates `mama_put`.
4. **Token**: This is a number on a ring that decides which node owns a partition. [[databases/engines/cassandra/02-modelling-the-data|Lesson 02]] models the ring; this lesson only needs to know the ring exists.
5. **Native protocol port**: This is port 9042, the port `cqlsh` and drivers use to send CQL to a node. Internode traffic uses other ports, named in the worked examples.

## 1. Start the server
<!-- bite: c8e97284-cf8f-49a6-ae5b-10968694c000 -->

Run this once:

```sh
docker run --name mama-put-cassandra -d \
  -p 9042:9042 \
  -v mama-put-cassandra-data:/var/lib/cassandra \
  cassandra:5.0
```

Read it piece by piece. `--name mama-put-cassandra` gives the container a name you can say. `-d` runs it in the background. `-p 9042:9042` publishes the container's native protocol port 9042 as port 9042 on your machine, so `cqlsh` on the host can reach it. The volume `mama-put-cassandra-data` keeps the data directory outside the container, so stopping the container does not throw the database away. `cassandra:5.0` is the pinned image for this subject: the 5.0 line is the current major line at the time of writing, and pinning the major line, not the floating latest tag, is the conservative choice. That pin, and every output shape below, is **unverified until the live run queued for this subject**: no Cassandra image was present on the author's machine, so nothing in this lesson is quoted from an observed `cqlsh` session.

Cassandra is a Java program and wants memory. Give the laptop container room; a container killed seconds after starting is most often a memory limit, not a data problem, and later lessons name the log to read when that happens.

## 2. Connect and prove who answered
<!-- bite: 2148b83b-c889-476f-b421-f568e3750a55 -->

Connect from inside the container while learning, which also keeps the Java management port local:

```sh
docker exec -it mama-put-cassandra cqlsh
```

Then prove the connection in four questions. Predict each answer first:

```cql
DESCRIBE KEYSPACES;
SELECT release_version FROM system.local;
USE mama_put;
DESCRIBE KEYSPACES;
```

The shapes to expect, labelled modelled because they were not observed: before the `USE`, no keyspace is selected in your session; `release_version` from `system.local` begins `5.0.` on the pinned line; after `CREATE KEYSPACE mama_put` in [[databases/engines/cassandra/02-modelling-the-data|lesson 02]], `DESCRIBE KEYSPACES` lists `mama_put` among the system keyspaces. Two `cqlsh` commands you will live in: `DESCRIBE TABLES;` lists the tables in the selected keyspace, and `CONSISTENCY;` shows the consistency level this session will ask for. Consistency levels are [[databases/engines/cassandra/05-transactions-and-concurrency|lesson 05]]; this lesson only proves the session is talking to the node you started.

A version trap hides here exactly as it did in the PostgreSQL subject. The tag chooses the image; `release_version` answers from whatever actually accepted the connection. If it does not begin `5.0.`, you connected to a different node than the one the command started.

## 3. Stop, restart, and the volume
<!-- bite: 9f734ab1-904b-4ad7-8af4-15d681af5d52 -->

When you finish for the day, stop it:

```sh
docker stop mama-put-cassandra
```

The next time you want to study, start it again and check that it's up:

```sh
docker start mama-put-cassandra
docker exec -it mama-put-cassandra nodetool status
```

If the second command gives an error, wait a minute and try it again. Cassandra takes some time to start.

`nodetool` is Cassandra's administration tool, reached through the Java management port inside the container. Its `status` output names each node, its datacentre and rack, its state and its share of the ring. On the modelled one-node laptop ring, that share is the whole ring. To remove the container entirely: `docker rm mama-put-cassandra`, and only then, when you mean it, `docker volume rm mama-put-cassandra-data`.

## Worked example 1: what a fresh node holds
<!-- bite: 53948ab2-be45-4d70-9f0d-7c49531d37a4 -->

**Formula.** A fresh one-node container holds no user keyspace and the whole modelled ring: user keyspaces $= 0$ before creation, ring share $= \text{node tokens} \div \text{ring tokens}$.

**Knowns:** one node whose modelled tokens span the 0 to 999 ring. No `CREATE KEYSPACE` has run yet.

**Want:** user keyspace count, and the node ring share $= ?$

## Worked example 1 continued: what a fresh node holds
<!-- bite: 9727c84c-abf8-41e9-9b17-ef1f8b52fe62 -->

**Put in the values:**

```text
1000 modelled ring tokens owned by the one node
/ 1000 modelled ring tokens in total
= 1, the whole ring
```

User keyspaces: $\mathbf{0}$. After [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] creates `mama_put`, that count becomes $\mathbf{1}$. This is a modelled count from the diagram script, not a quoted `DESCRIBE KEYSPACES` listing; the system keyspaces Cassandra ships with are listed by your own session when you run the commands.

![A fresh modelled node holds no user keyspace and the whole ring until lesson two creates mama_put.](images/cass-01-fresh-node.svg)

## Worked example 2: the version trap, caught with one query
<!-- bite: b97feb0b-fa24-455f-a8e5-8558d59af89e -->

**Formula.** The pin is a string in the command, and `release_version` is the node's own answer; trust the second one.

**Knowns:** the lesson command pins `cassandra:5.0`. The proof statement is `SELECT release_version FROM system.local;`.

**Want:** the first characters of the version answer $= ?$

## Worked example 2 continued: the version trap, caught with one query
<!-- bite: 250e2d06-d754-49a6-bd1b-4a52ce2a2d3e -->

**Put in the values:** on the pinned line your answer should begin `5.0.`. If it begins `4.1.`, the command that started the container behind your connection named the wrong image, or you connected to a different node than the one you started. Stop, fix the container, and reconnect before doing lesson work. This subject was written with no local Cassandra image, so this expectation is labelled unverified and the first job of the queued live run is to confirm the exact printed shape on 5.0.

![The modelled path runs from docker run through cqlsh to a first CQL answer that proves the server version.](images/cass-01-connect-path.svg)

## Worked example 3: where am I, in two questions
<!-- bite: d938d232-a7a5-4520-ac5e-1245f44ac764 -->

**Formula.** Identity is two independent answers: which keyspace the session selected, and which port the node answered on.

**Knowns:** you connected to localhost port 9042. You have not yet run `USE`.

**Want:** the selected keyspace, and the answering port $= ?$

## Worked example 3 continued: where am I, in two questions
<!-- bite: 6156f19f-5b08-4310-8c72-48c8f0252a27 -->

**Put in the values:** first answer, none selected, by the substitution "no `USE` has run in this session". Second answer $\mathbf{9042}$, the native protocol port from the lesson command. After `USE mama_put;` the first answer becomes `mama_put`. Run this pair whenever a result surprises you: half of all beginner mysteries in this subject turn out to be a perfectly good query answered in a different keyspace than the one on the screen, or not selected at all.

![The two identity answers side by side: no keyspace selected at first, then mama_put, always on port 9042.](images/cass-01-where-am-i.svg)

## Worked example 4: which ports does the laptop publish?
<!-- bite: cdc4a073-3e3b-48f1-b026-e670650ba03e -->

**Formula.** Published ports $=$ the mappings written in the lesson command. Ports the lessons name inside the container may be more.

**Knowns:** the command publishes only `9042:9042`. The ports this subject names are 9042 for the native protocol, 7000 and 7001 between nodes, and 7199 for Java management.

**Want:** published count, and named count $= ?$

## Worked example 4 continued: which ports does the laptop publish?
<!-- bite: 1bff759f-6942-43e6-886a-f4ba905feed2 -->

**Put in the values:**

```text
1 published mapping (9042 to 9042)
of 4 named container ports (9042, 7000, 7001, 7199)
```

So the laptop door count is $\mathbf{1}$ and the named count is $\mathbf{4}$. Internode ports matter only once [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] builds a multi-node ring, and the Java management port is reached with `docker exec`, never published to the host network in this subject: an unauthenticated management port on a laptop is a small thing, on a server it is an incident.

![Four named container ports against the single port the lesson command publishes to the host.](images/cass-01-port-map.svg)

## Common pitfalls
<!-- bite: d6960d61-78c3-46f3-a450-4b045f5231be -->

1. **Connecting to the wrong node.** A leftover container answers first on the same port. Check `release_version` and the selected keyspace before trusting any result.
2. **Forgetting the volume, then deleting the container.** Without `-v`, the database lives and dies with the container. The lesson command mounts a named volume on purpose.
3. **Running `nodetool` from the host against a container.** `nodetool` talks to the Java management port inside the node. Use `docker exec`; the lesson publishes only the native protocol port.
4. **Assuming the image tag you typed is the version that answered.** Only `release_version` tells you, and this subject's 5.0 shapes are unverified until the live run confirms them.
5. **Giving the container too little memory, then debugging the data.** Cassandra is a Java program; an early kill is usually a memory limit. Read the container log before changing anything else.
6. **Publishing management and internode ports to a network.** On a laptop container the lesson publishes one port. Real nodes belong on private networks between themselves, which [[databases/engines/cassandra/09-operating-it|lesson 09]] returns to.

## Limits: where this setup bends
<!-- bite: 90fef1a4-5dca-4766-8b37-c9a35e83e36d -->

- **A laptop container is not a cluster.** One node owns the whole ring, so nothing here proves placement, replication or repair. [[databases/engines/cassandra/02-modelling-the-data|Lesson 02]] and [[databases/engines/cassandra/07-replication-and-scaling|lesson 07]] model those, and the live run proves them on a real ring.
- **The volume keeps data, and keeps mistakes.** Stopping the container preserves everything, including a keyspace you dropped by accident. Backups are [[databases/engines/cassandra/08-backups-and-recovery|lesson 08]], not the volume.
- **Version honesty has a cost.** Statements here are written for the 5.0 line and labelled unverified; output wording may differ from the shapes described until the live run records them.
- **One published host port means one node at a time on that port.** Use a different host port per scratch node, exactly as the worked example counts.

## Check your understanding
<!-- bite: e2cfb705-4d8c-4230-a5e3-644b62a86cfc -->

Try each one before you open the answer.

1. <!-- q: mcq id="ee2a9c10" -->
   You run the lesson command with `cassandra:5.0`, connect, and `release_version` begins `4.1.`. What is the likeliest story?

   - [ ] Cassandra 5.0 reports itself as 4.1 for compatibility
   - [x] You connected to a different, older node than the one the command started
   - [ ] `cqlsh` lowers the version number by one
   - [ ] The image tag is only a suggestion the node ignores

   <details><summary>Answer</summary>

   The connection reached an older node. The tag chooses the image; `release_version` answers from whatever actually accepted the connection. Fix the container and reconnect before trusting results.
   </details>

2. <!-- q: open id="9e485777" -->
   Why does the lesson command publish host port 9042 instead of the Java management port 7199?

   <details><summary>Answer</summary>

   Model answer: because `cqlsh` and drivers speak the native protocol on 9042, while `nodetool` administration is reached inside the container with `docker exec`. Publishing a management port is an exposure the lesson never needs.
   </details>

3. <!-- q: exact id="4e1b815e" answer="0" -->
   A fresh container from the lesson command has how many user keyspaces before [[databases/engines/cassandra/02-modelling-the-data|lesson 02]] runs?

   <details><summary>Answer</summary>

   0 in the model: no user keyspace exists until `CREATE KEYSPACE mama_put` runs, as in worked example 1. System keyspaces are separate.
   </details>

4. <!-- q: mcq id="056a146d" -->
   Which command is handled by `cqlsh` session state rather than stored in the keyspace?

   - [ ] `CREATE KEYSPACE mama_put ...`
   - [ ] `DESCRIBE KEYSPACES;`
   - [x] `USE mama_put;` selecting the keyspace for this session
   - [ ] `INSERT INTO ...`

   <details><summary>Answer</summary>

   `USE` selects the keyspace for this session only. A new session starts with none selected, which is why worked example 3 asks the question twice.
   </details>

5. <!-- q: open id="7e9cf075" -->
   You stop the container with `docker stop mama-put-cassandra` and start it a week later. What happens to the data, and why?

   <details><summary>Answer</summary>

   Model answer: it is still there, because the lesson command stored the data directory in the named volume `mama-put-cassandra-data`, which survives the container stopping and even being removed. Stopping only stops the program.
   </details>

## Check your understanding: worked problems
<!-- bite: 34ee7dd8-9d2f-4c83-9b39-0532b51bdebd -->

Fresh clusters, same methods as the worked examples. All answers are modelled until the live run.

1. <!-- q: exact id="67795ed0" answer="1" -->
   The lesson command writes one `-p` mapping. How many host ports does it publish?

   <details><summary>Answer</summary>

   1: the native protocol mapping 9042 to 9042, as in worked example 4.
   </details>

2. <!-- q: exact id="63644a80" answer="9042" -->
   Your command publishes `-p 9042:9042`. Which port does the node listen on inside the container?

   <details><summary>Answer</summary>

   9042. The left number is the host door, the right number is the node's own listening port.
   </details>

3. <!-- q: open id="5dbcc830" -->
   Write the two checks that prove which server and which keyspace your session is using.

   <details><summary>Answer</summary>

   Model answer: `SELECT release_version FROM system.local;` for the server, beginning `5.0.` on the pinned line, and the session keyspace shown after `USE mama_put;`, as in worked examples 2 and 3.
   </details>

4. <!-- q: open id="059fe4a2" -->
   A later lesson quotes a `nodetool status` shape. What do you compare, and what do you not expect to match byte for byte?

   <details><summary>Answer</summary>

   Model answer: compare the modelled meaning, node state and ring share. Do not expect the exact column layout or load numbers to match until the live run records them on 5.0; this subject labels modelled shapes as modelled.
   </details>

## Practice: prove your own connection
<!-- bite: 493aaec4-d524-4374-957d-ff7d9763e0af -->

1. Start the container with the lesson command, using `cassandra:5.0`. If the image is not present locally, that is the first live-run step, not a reason to improvise a different major line silently.
2. Connect with `cqlsh`. Run `DESCRIBE KEYSPACES;`, `SELECT release_version FROM system.local;` and `CONSISTENCY;`, predicting each answer first.
3. Run `docker exec mama-put-cassandra nodetool status` and find your node's ring share.
4. Stop the container, start it again, reconnect, and confirm the same version answer.

**Done when** your version answer begins `5.0.`, your session can select a keyspace, `nodetool status` shows one node up, and the restarted connection still finds the same node. Until you have run it, mark the exercise modelled, exactly as this lesson does.

## Before moving on
<!-- bite: 5b913da7-1e9a-4d6a-88e3-ddba20d202ee -->

You are ready for the next note when you can, without looking:

- start the pinned container and reconnect to it;
- prove node version and selected keyspace in two statements;
- explain why the volume matters more than the container.

**Recap:** Cassandra runs as equal nodes in a cluster, rehearsed here as one container pinned to `cassandra:5.0`. `cqlsh` connects on port 9042, `nodetool` administers from inside, the keyspace is the namespace, and `release_version` plus the session keyspace tell you the truth about who answered. This lesson was written with no local Cassandra image, so its shapes are modelled and queued for a live run, and it says so wherever that matters.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]].

**Next:** [[databases/engines/cassandra/02-modelling-the-data|02 — Modelling the Data]]. The empty keyspace gets tables designed backwards from Mama Put's questions, with partitions placed on a modelled token ring.

## Related
<!-- bite: 91156180-3e83-4523-a86c-d7ec26434ea1 -->

- Theory counterpart: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- Subject home: [[databases/engines/cassandra/index|Cassandra]].
- Comparison: [[databases/engines/postgresql/01-installing-postgresql-and-connecting|PostgreSQL 01 Installing and Connecting]] builds the same first connection in a relational dialect.

## About this lesson
<!-- bite: 08677ba9-a629-4a59-8cb4-affea4547b07 -->

**Level:** Beginner. Part of the Cassandra subject, after [[databases/00-what-a-database-is-1|What a Database Is]] in the databases subject. Covers starting the pinned `cassandra:5.0` container with a persistent volume, connecting with `cqlsh` on port 9042, reaching `nodetool` by `docker exec`, and proving version and keyspace. **Written, not run:** no Cassandra image existed on the author's machine at writing time (docker inventory quoted in the subject report), so no `cqlsh` or `nodetool` output is observed here; every shape is a Python model asserted in `scripts/diagrams/db_engines_cassandra.py` and labelled modelled, and the first real runs are queued in the subject's live-run list.
