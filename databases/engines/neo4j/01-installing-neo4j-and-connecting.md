---
id: c257ce4b-4cb3-4a35-b2b9-91021af84cc8
---

# Installing Neo4j and Connecting

**Neo4j is a graph database whose stored units are nodes, labelled nodes and typed relationships between nodes, queried with a pattern language called Cypher.**

## Before you start
<!-- bite: a029864c-0a3a-49b6-8e6e-af86ed5ade97 -->

You need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so Neo4j can run in a container instead of being installed as a system service;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the graph model as an idea, including nodes and relationships. This subject teaches what Neo4j does with those ideas, and links back instead of repeating them.

**After this lesson you will be able to:**

1. start Neo4j 5 in a container with auth set and ports 7474 and 7687 published, data kept in a volume;
2. connect through the Neo4j Browser and through `cypher-shell`, and prove database, door and version in three probes;
3. use the handful of shell probes you will use in every later lesson;
4. say honestly what you ran, on which version, and what you did not run.

**How to study it:** type every command yourself against your own container. Before each result, predict what it will show, then check. This lesson opens the subject: everything later stands on this connection working, and every reply quoted here is a model because no server was run while writing.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What Neo4j is
<!-- bite: ed689b60-dd87-4adb-8f2a-c5a8fb44bf63 -->

Neo4j stores the connections between things as data itself, so how do you start it, prove which server answered, and talk to it in its browser and its shell without guessing? A customer is a node, a dish is a node, and an order placed by that customer for that dish becomes two relationships joining three nodes, with properties such as the quantity carried on the relationship itself. On your laptop it usually runs inside a container, which is a sealed box with its own files and settings, so starting, stopping and deleting it never touches the rest of your system. The project it will hold is the Mama Put data layer as a graph: the same five customers, six dishes, eight orders and seven payments used by the other engine subjects, now joined by `PLACED` and `CONTAINS` relationships.

Two doors face the learner in this lesson. The **Browser** is a web page on port 7474 where a pattern returns as a picture of nodes and arrows. **cypher-shell** is a terminal client that speaks **Bolt**, the binary wire protocol drivers also use, on port 7687. This subject teaches the ideas of the [[databases/index|databases subject]] from Neo4j's side: the theory stays there, and here you learn the doors, the spellings, the traps and the exact shapes Neo4j's commands take.

## Think of it like this
<!-- bite: d600dd54-bd43-4d7a-9784-613a31541882 -->

Think of the container as Mama Put's shop with a glass counter in front. Behind the counter sit all the people and dishes as numbered tickets, and every ticket has strings tied to the tickets it is connected with. The Browser is standing at the glass and pointing: "show me this ticket and everything tied to it." cypher-shell is the same counter worked from the back room with a list instead of pointing.

**Where the picture stops working.** Paper strings are visible at a glance. Neo4j's strings are relationship records stored on disk ([[databases/engines/neo4j/06-how-it-stores-data|lesson 06]]), and the counter only exists while a server answers on its two ports. Confusing the glass (7474) with the back-room door (7687) reaches a wrong program entirely, which is why this lesson proves the door before trusting any picture.

## Terms used in this lesson
<!-- bite: ad52c823-2a68-4c16-b830-b69550dbb0bb -->

1. **Server**: This is the running Neo4j program. It accepts connections on its doors, runs Cypher statements and keeps the graph, mostly on disk with a memory cache in front of it.
2. **Container**: This is a sealed running copy of the server image, with its own writable files. Deleting the container deletes its data unless the data directory lives in a named volume; [[databases/engines/neo4j/08-backups-and-recovery|lesson 08]] covers keeping data safe.
3. **Browser**: This is the web interface served on port 7474, where Cypher results draw as node-and-arrow pictures and where this subject's first probes are typed.
4. **Bolt**: This is the binary protocol on port 7687 that cypher-shell and every driver speak to the server. Browsers use HTTP on 7474; programs use Bolt on 7687.
5. **Cypher**: This is Neo4j's query language: patterns in round and square brackets, such as `(c:Customer)-[:PLACED]->(o:Order)`, matched, filtered and returned.

## Step 1: start the server
<!-- bite: a9879bf8-3ec1-42e0-8aa1-f293faff6623 -->

Run this once, with a teaching password you will change or replace in any real deployment:

```sh
docker run --name mama-put-neo4j -d \
  -p 7474:7474 \
  -p 7687:7687 \
  -v mama-put-neo4j-data:/data \
  -e NEO4J_AUTH=neo4j/mamaputpass123 \
  neo4j:5
```

Read it piece by piece. `--name mama-put-neo4j` gives the container a name you can say. `-d` runs it in the background. `-p 7474:7474` publishes the Browser door and `-p 7687:7687` publishes the Bolt door, unchanged, because lessons and drivers in this subject all speak of 7474 and 7687 by name. The volume `mama-put-neo4j-data` keeps the data directory at `/data` outside the container, so stopping the container does not throw the graph away. `NEO4J_AUTH=neo4j/mamaputpass123` sets the initial user and password for this laptop container (written-not-run spelling; a first Browser login may ask you to change it, and any real server sets its own secret properly). `neo4j:5` is the pinned image for this subject.

On Windows, macOS and Linux the command is the same, because Docker absorbs the operating system differences. If you would rather install Neo4j natively, the same two doors and the same cypher-shell checks below apply against ports 7474 and 7687; the command lessons do not care which way the server arrived.

## Step 2: connect in the Browser and prove who answered
<!-- bite: 4bdb61a2-fadb-49a3-8f06-b95b700579fe -->

Open `http://localhost:7474` in your browser, connect as user `neo4j` with the password from step 1 (written-not-run flow), and run the first two probes. The Browser frames every result as a drawing, so predictions are visual: on a fresh database you expect a picture containing nothing at all.

```cypher
MATCH (n) RETURN count(n);
RETURN 1 + 1;
```

The modelled answers are $0$ nodes and $2$. A picture of zero nodes is still a result: it proves the door, the database and the language in one stroke. [[databases/engines/neo4j/02-modelling-the-data|Lesson 02]] fills this empty graph, and every later lesson starts by re-proving who answered, because a leftover server on 7687 is the beginner mystery this subject trains you to kill first.

## Step 3: connect in cypher-shell and take the portable probes
<!-- bite: 5cfbbd55-5351-45cb-9d8b-4eeeeb8acf53 -->

From your own terminal, cypher-shell dials Bolt. Inside the container it is always present; on the host it comes with a Neo4j install or the desktop tools:

```sh
docker exec -it mama-put-neo4j cypher-shell -u neo4j -p mamaputpass123
```

Three questions cover most of this subject. `SHOW DATABASES;` lists databases and shows which is current. `CALL dbms.components() YIELD name, versions, edition;` is the version probe taught here (written-not-run spelling for the 5.x line, queued for the first live check — the meaning to carry is "ask the server itself, never trust the image tag you typed"). `MATCH (n) RETURN count(n);` counts every node in the current database.

```text
SHOW DATABASES
CALL dbms.components() YIELD name, versions, edition
MATCH (n) RETURN count(n)
```

`QUIT` or Ctrl-D leaves cypher-shell. To stop the server without deleting anything: `docker stop mama-put-neo4j`. To start it again: `docker start mama-put-neo4j`. Only when you mean it: `docker rm mama-put-neo4j`, and separately `docker volume rm mama-put-neo4j-data`.

## Worked example 1: what a fresh server holds
<!-- bite: 2d3e13ac-1586-4b7c-b2a2-0759f84ebc7a -->

**Formula.** A fresh container holds no nodes in its default database, so the node count of the database you opened on is a checkable zero, and a bare `RETURN 1` proves the language answers at all.

**Knowns:** the lesson command starts `neo4j:5` with no seed data. The Python model holds $0$ nodes before [[databases/engines/neo4j/02-modelling-the-data|lesson 02]] writes any.

**Want:** `count(n)` $= ?$ and the `RETURN 1 + 1` answer $= ?$

## Worked example 1 continued: what a fresh server holds
<!-- bite: ca42710d-b6b2-4773-b5ee-4a49c3001e36 -->

**Put in the values:** ```text
MATCH (n) RETURN count(n)   = 0
RETURN 1 + 1                = 2
```

So a fresh database answers **0 nodes** and **2**, both modelled, neither observed on a server. The default database is named `neo4j` on a single server (modelled answer, lesson 01's where-am-i picture). Lesson 02 fills it to the canonical 26 nodes. If your first count is not 0, you connected to a database that already holds a graph — stop and find out whose before writing anything.

![A fresh database probe table shows zero nodes and a RETURN probe answering two, both modelled and not run.](images/neo-01-fresh-server.svg)

## Worked example 2: the version trap, caught with one command
<!-- bite: e394f999-689b-4dea-9c86-33152bbe6c63 -->

**Formula.** The pin is a string in the command, and the components probe is the server's own answer; trust the second one. The version that answered must begin with the pinned major number $5$.

**Knowns:** the lesson commands pin `neo4j:5`. No server was run while writing, so there is no scratch version string to quote — the probe shape is written-not-run throughout this subject.

**Want:** the first character of the version answer $= ?$

## Worked example 2 continued: the version trap, caught with one command
<!-- bite: d72c852e-0da2-4866-a554-1a3f7a03d8ef -->

**Put in the values:** Your own answer from the components probe should begin `5.`. If yours begins with a different major version, the command that started the container behind your connection named the wrong image, or you connected to a different server than the one you started. Stop, fix the container, and reconnect before doing lesson work; shapes later in this subject are labelled waited-not-run for exactly this reason — a spelling learned from a tag rather than from a reply is how silent version drift starts. The door arithmetic is checkable without a server: Browser 7474 to Bolt 7687 differ by $7687 - 7474 = 213$, two different programs on two different ports.

![The path from docker run to a first answer goes through ports 7474 and 7687 to a Cypher probe.](images/neo-01-connect-path.svg)

## Worked example 3: where am I, in two questions
<!-- bite: d205dabc-7eb2-41ac-99e6-a48284c4b3a4 -->

**Formula.** Identity is two independent answers: which database the connection opened, and which door accepted it. `SHOW DATABASES` speaks for the database; the port you dialled speaks for the door.

**Knowns:** you connected with no database chosen, so the connection opened the default. The single-server model answer is database `neo4j`, Bolt inside the container on $7687$, Browser on $7474$.

**Want:** the default database $= ?$, the Bolt port $= ?$, and the Browser port $= ?$

## Worked example 3 continued: where am I, in two questions
<!-- bite: 6eeeb856-d727-4ca0-91b1-efebe2c3a862 -->

**Put in the values:** Default database **`neo4j`**, Bolt port $\mathbf{7687}$, Browser port $\mathbf{7474}$. Run this pair whenever a result surprises you: half of all beginner mysteries in this subject turn out to be a perfectly good query answered by a different database or a different door than the one on the screen, or by a scratch server left running on a neighbour port. Drivers in lesson 10 dial Bolt with a `neo4j://` or `bolt://` address; the Browser never substitutes for that door.

![The two identity answers side by side show the default database neo4j with Bolt on 7687 and Browser on 7474.](images/neo-01-where-am-i.svg)

## Worked example 4: the timing probe
<!-- bite: f2cdb353-a7e1-4764-8f0f-2ac6c6dafa46 -->

**Formula.** A probe statement's result value is portable and its measured time is a property of your machine. Results are counted; milliseconds are observed, never promised.

**Knowns:** the probe is `RETURN 1 + 1`. The Python model answers $2$. No timing was observed while writing, because no server ran.

**Want:** the result $= ?$, and whether any elapsed time must match $= ?$

## Worked example 4 continued: the timing probe
<!-- bite: 4715e298-0857-4a1d-957b-425188eecef9 -->

**Put in the values:** ```text
RETURN 1 + 1
= 2
```

The result is $\mathbf{2}$ on every 5.x server, every machine. Any time cypher-shell prints beside it belongs to that machine and that moment; both a fast laptop and a loaded one can be correct at once. This split — portable answers versus machine-shaped timings — returns in [[databases/engines/neo4j/09-operating-it|lesson 09]], where `PROFILE` hit counts are quoted as model facts and elapsed times as examples, never promises.

![The timing probe table shows RETURN 1 plus 1 answering two everywhere while the time belongs to the machine.](images/neo-01-timing-probe.svg)

## Common pitfalls
<!-- bite: e8ea6968-b306-4f9d-b993-937f07adcfc2 -->

1. **Connecting to the wrong server.** A leftover container or a system install on port 7687 answers first. Check the components probe and the node count before trusting any result.
2. **Forgetting the volume, then deleting the container.** Without `-v`, the graph files live and die with the container. The lesson command mounts a named volume on purpose.
3. **Opening the Browser door in driver code.** 7474 serves web pages; programs speak Bolt on 7687. A driver pointed at 7474 gets HTML-shaped failure, not a graph answer.
4. **Trusting the image tag as the version.** Only the server's own components answer tells you. This subject labels every version-shaped claim written-not-run because the tag alone proves nothing.
5. **Publishing the Bolt port to the whole internet.** A teaching password on a public address is an open door with your graph behind it. On a laptop container it binds through Docker publishing; keep real servers behind private networks, which [[databases/engines/neo4j/09-operating-it|lesson 09]] returns to.
6. **Treating a zero-node picture as a failure.** An empty drawing is the correct fresh-server answer. It proves the connection before [[databases/engines/neo4j/02-modelling-the-data|lesson 02]] writes a single node.

## Limits: where this lesson bends
<!-- bite: da5aa6c8-ec8c-4300-8cc4-e905841b4894 -->

- **A laptop container is not a production setup.** Teaching password, no TLS between client and server, no automated backups, one member only. [[databases/engines/neo4j/07-replication-and-scaling|Lesson 07]] to [[databases/engines/neo4j/09-operating-it|lesson 09]] name what production adds.
- **One published port pair means one server at a time on those host ports.** Use a different host port per scratch server when several must coexist.
- **The volume keeps data, and keeps mistakes.** Stopping the container preserves everything, including a node you created by accident. Backups are [[databases/engines/neo4j/08-backups-and-recovery|lesson 08]], not the volume.
- **Version honesty has a cost.** Every spelling here is written-not-run for the 5.x line. Your first live run may print differently even when the meaning is identical, and the live list carries those checks.

## Check your understanding
<!-- bite: 9b6dbe9e-ffbc-4048-93bf-3f0ba51536f1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="22e852de" -->
   You run the lesson command with `neo4j:5`, connect, and the components answer begins with version 4. What is the likeliest story?

   - [ ] Neo4j 5 reports itself as 4 for compatibility
   - [x] You connected to a different, older server than the one the command started
   - [ ] cypher-shell lowers the version number by one mid-session
   - [ ] The image tag is only a suggestion the server ignores

   <details><summary>Answer</summary>

   The connection reached an older server. The tag chooses the image; the components probe answers from whatever actually accepted the connection. Fix the container and reconnect before trusting results.
   </details>

2. <!-- q: mcq id="69dc7490" -->
   Which door does a driver or cypher-shell dial?

   - [ ] Port 7474, the Browser door
   - [x] Port 7687, the Bolt door
   - [ ] Port 7474 for reads and 7687 for writes
   - [ ] Either door, they are interchangeable

   <details><summary>Answer</summary>

   Bolt on 7687. The Browser on 7474 serves web pages to humans; programs and cypher-shell speak Bolt, lesson 01 step 3.
   </details>

3. <!-- q: mcq id="2408e212" -->
   On a fresh container, `MATCH (n) RETURN count(n)` models as which answer?

   - [ ] 1, the database node itself
   - [ ] 26, the full Mama Put seed
   - [x] 0, nothing has been seeded yet
   - [ ] An error, empty databases refuse counts

   <details><summary>Answer</summary>

   0. [[databases/engines/neo4j/02-modelling-the-data|Lesson 02]] creates the 26 seeded nodes; a fresh count of zero proves you opened the empty database you meant to fill, worked example 1.
   </details>

4. <!-- q: mcq id="244b5bd6" -->
   Why does the lesson command mount a named volume at `/data`?

   - [ ] To make the container start faster
   - [x] So the graph files outlive stopping or removing the container
   - [ ] Because Neo4j refuses to boot without one
   - [ ] To publish the Browser door

   <details><summary>Answer</summary>

   So data outlives the container. Without the volume, deleting the container deletes the graph files with it; with it, stop and start keep the same graph.
   </details>

5. <!-- q: mcq id="977a9173" -->
   `RETURN 1 + 1` answers 2 on your machine but a friend's machine reports a different elapsed time. What does that teach?

   - [ ] One of the two servers is broken
   - [x] Results are portable; timings belong to the machine
   - [ ] Cypher arithmetic depends on the operating system
   - [ ] The faster answer is the wrong one

   <details><summary>Answer</summary>

   Results are portable ($\mathbf{2}$ everywhere); elapsed time is machine-shaped. Worked example 4 draws exactly that split, and [[databases/engines/neo4j/09-operating-it|lesson 09]] keeps it.
   </details>

## Check your understanding: worked problems
<!-- bite: 3cb3074b-44e5-498e-a7f0-82ce273f64bd -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="10a04f08" answer="3" -->
   Your command publishes Bolt as host port 7690 while the container still listens on 7687. By how much does the host port differ from the container port?

   <details><summary>Answer</summary>

   3. $7690 - 7687 = \mathbf{3}$, worked example 3's port arithmetic with the quiz numbers.
   </details>

2. <!-- q: exact id="9e6dcbb9" answer="3" -->
   You issue three separate `RETURN 1;` probes against a fresh database. What is the sum of the three modelled answers?

   <details><summary>Answer</summary>

   3. Each answers $1$, and $1 + 1 + 1 = \mathbf{3}$ — the written-not-run model of worked example 1's probe.
   </details>

3. <!-- q: open id="bae57d8f" -->
   Write the two probes that prove which process answered and how many nodes your current database holds.

   <details><summary>Answer</summary>

   Model answer: `CALL dbms.components()` for the process (and its versions line) and `MATCH (n) RETURN count(n)` for the node count of the current database, as in worked example 3.
   </details>

4. <!-- q: open id="330a91b0" -->
   A friend's `neo4j:5` container answers a version beginning `5.` but every later Cypher spelling in this subject is labelled written-not-run. What do you compare on your own run, and what do you not expect to match?

   <details><summary>Answer</summary>

   Model answer: compare the meanings and result values, which carry across the 5.x line. Do not expect elapsed times, Browser drawing layouts, or exact error wording to match; those belong to a live run this subject queues, worked example 4.
   </details>

## Practice: prove your own connection
<!-- bite: 0e783225-aa3e-44df-9f67-321715353a4c -->

1. Start the container with the lesson command, using `neo4j:5`.
2. Open the Browser on 7474 and run `MATCH (n) RETURN count(n);` and `RETURN 1 + 1;`, predicting $0$ and $2$ first.
3. Connect with cypher-shell over Bolt, run `SHOW DATABASES`, count nodes again, then leave and reconnect to confirm the same answers.
4. Stop the container, start it again, and confirm the count is still $0$ on your fresh database.

**Done when** your version answer begins `5.`, your Browser draws zero nodes, cypher-shell counts zero nodes on database `neo4j`, and the restarted server still answers on ports 7474 and 7687.

## Before moving on
<!-- bite: c68e6a3b-1f87-4b15-ad05-031f4eb154e5 -->

You are ready for the next note when you can, without looking:

- start the pinned container and reconnect to it through both doors;
- prove server, database and node count in three probes;
- explain why the volume matters more than the container.

**Recap:** Neo4j runs as a server, pinned to `neo4j:5` in the commands, with a Browser door on 7474 and a Bolt door on 7687. cypher-shell and drivers speak Bolt; the components probe plus the node count tell you the truth about who answered, and this subject quotes no server output it did not run.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].

**Next:** [[databases/engines/neo4j/02-modelling-the-data|02 — Modelling the Data]]. The empty database gets its nodes, labels and relationships: five customers, six dishes, eight orders and seven payments as a graph.

## Related
<!-- bite: 68f8f812-7f35-4338-bd9e-61cdc21aa627 -->

- Theory counterparts: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose graph model this subject teaches from Neo4j's side.
- The same project as tables: [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: 2dc4883d-418d-4c68-ba78-0e9a4453051c -->

**Level:** Beginner. Part of the Neo4j subject, after [[databases/00-what-a-database-is-1|What a Database Is]] and [[databases/40-nosql-models-1|NoSQL Models]] in the databases subject. Covers starting the pinned `neo4j:5` container with auth and a persistent volume, connecting through the Browser on 7474 and cypher-shell over Bolt on 7687, and the probes used throughout. Folded from the former NoSQL reference §6 concepts and §2.4 graph framing, adapted to Mama Put and credited here in plain text rather than copied; §2.4's nodes-and-edges picture is the framing, §6's Cypher patterns arrive in [[databases/engines/neo4j/02-modelling-the-data|lesson 02]] and [[databases/engines/neo4j/03-querying|lesson 03]]. **Written-not-run:** no `neo4j:5` image was present in local `docker images` when this subject was written and nothing was pulled, so every reply, version string shape and Browser flow here is written-not-run and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`; your own first live run is the check that replaces the model.
