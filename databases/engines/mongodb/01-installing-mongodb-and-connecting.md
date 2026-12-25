---
id: 480bb45d-1d59-40fe-83e5-c869d073910c
---

# Installing MongoDB and Connecting

**MongoDB is a document database that runs as a server program: your terminal, and later your backend app, connect to it over a network connection and send it documents and queries.**

## Before you start
<!-- bite: 0dd5f4eb-e3b3-4abb-883c-0dd51adb564a -->

You need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so MongoDB can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files. This subject teaches what MongoDB does with that idea, and links back instead of repeating it.

You do not need a programming language for this lesson.

**After this lesson you will be able to:**

1. start MongoDB 7 in a container with a project database ready;
2. connect with `mongosh` and prove which server and database you are talking to;
3. say honestly what you ran, on which version, and what you did not run;
4. stop and restart the server without losing the database.

**How to study it:** type every command yourself. Before each result, predict what it will show, then check. This lesson opens the subject: everything later stands on this connection working. One honesty rule governs the whole subject, stated here once: this lesson was written without a MongoDB server available, with no mongo image present locally and nothing pulled or installed while writing. Every count in the worked examples is a Python model asserted in the diagram script, labelled modelled, and the first real runs are queued to check them. Where this lesson shows a shape, it means the shape to expect and verify, not output that was observed.

## What MongoDB is
<!-- bite: cce7c6e6-5774-4c16-9283-d9e746ae71fb -->

MongoDB runs as a separate server you connect to, so how do you start it, prove it is the version you asked for, and talk to it without breaking anything? A document is one self-contained record with named fields, such as one dish with its variants inside it. Documents live in collections, and collections live in a database. On your laptop it usually runs inside a container, which is a sealed box with its own files and settings, so starting, stopping and deleting it never touches the rest of your system. The database it keeps is called `mama_put` in this subject, and the project it will hold is the Mama Put data layer: menu, customers, orders, payments and evening reports, built the same way the PostgreSQL subject built it, so the two subjects can be compared lesson by lesson.

This subject teaches the ideas of the [[databases/index|databases subject]] from MongoDB's side. The theory stays there; here you learn the commands, the type names, the traps and the exact words MongoDB uses back at you.

## Think of it like this
<!-- bite: 1196ed1e-fbae-4c16-a3fc-663241fcd96d -->

Think of the container as a kitchen Mama Put rents by the hour. The stove, the pots and the notebook all arrive with the kitchen. You do not install a stove on your own dining table; you walk into the kitchen, and the notebook is already open at the right page.

**Where the picture stops working.** A rented kitchen stops existing when the hour ends. A container can be stopped and started again with its data intact, and it can be deleted on purpose. Which of those happened is your choice, and [[databases/engines/mongodb/10-backups-and-recovery|lesson 10]] is where you learn to make sure the data survives the choices you did not intend. Paper also never shows you which kitchen you are standing in; a database connection can happily answer from the wrong server, which is why the next section proves identity first.

## 1. Why this lesson exists
<!-- bite: 7c17096f-5cd5-4702-8fcd-852bb7ac3a46 -->

Every later lesson in this subject runs queries against a real server. If the connection is wrong, every result after it is a guess. There is also a version trap hiding here. This vault pins `mongo:7`, so the commands in these lessons say `mongo:7`. That pin is conservative: the reference material behind this subject names behaviours by the server line that introduced them, such as multi-document transactions arriving in the 4.0 line for replica sets, and says nothing that settles a current minor line. Nothing in this subject was run against any MongoDB server while writing, because no local mongo image exists. So this subject does something the PostgreSQL subject did not need to do: it labels its numbers as modelled expectations with the arithmetic asserted in Python, and queues every first run. Your container will be on the 7 line if the pin holds, and `db.version()` is the proof, not the tag you typed.

## Terms used in this lesson
<!-- bite: 809a5efa-9680-4775-a24c-8f03abbfee58 -->

1. **Server**: This is the running MongoDB program, called `mongod` when you name the binary. It accepts connections, runs queries and keeps the data. One server can hold many databases.
2. **Container**: This is a sealed running copy of the server image, with its own writable files. Deleting the container deletes its database unless the data lives in a named volume or a dump; [[databases/engines/mongodb/10-backups-and-recovery|lesson 10]] covers keeping data safe.
3. **Client**: This is a program that connects to the server and asks it questions. `mongosh` is the terminal client in this subject, a MongoDB shell for documents.
4. **Connection**: This is one open conversation between a client and the server. It names a host, a port, a database and a user, for example host `localhost`, port `27018` on the host side, database `mama_put`, user `mamaput_admin`.
5. **Document**: This is one self-contained record with named fields, written in a JSON-like shape and stored in binary form. [[databases/engines/mongodb/02-modelling-the-data|Lesson 02]] defines the storage format in full; here it is simply the unit `mongosh` sends and receives.

## Step 1: start the server
<!-- bite: 2ffe1f3b-33b0-4efe-8237-56b930a0e788 -->

Run this once:

```sh
docker run --name mama-put-mongo -d \
  -e MONGO_INITDB_ROOT_USERNAME=mamaput_admin \
  -e MONGO_INITDB_ROOT_PASSWORD=mamaput \
  -e MONGO_INITDB_DATABASE=mama_put \
  -p 27018:27017 \
  -v mama-put-mongo-data:/data/db \
  mongo:7
```

Read it piece by piece. `--name mama-put-mongo` gives the container a name you can say. `-d` runs it in the background. `MONGO_INITDB_ROOT_USERNAME` and `MONGO_INITDB_ROOT_PASSWORD` set the root user for your laptop container; the password is a throwaway for a local box, not a secret you reuse anywhere real. `MONGO_INITDB_DATABASE=mama_put` tells the image to create one extra database called `mama_put` on first start. `-p 27018:27017` publishes the container's port 27017 as port 27018 on your machine, so a system MongoDB already on 27017 never collides with it. The volume `mama-put-mongo-data` keeps the data files outside the container, so stopping the container does not throw the database away. `mongo:7` is the pinned image for this subject.

On Windows, macOS and Linux the command is the same, because Docker absorbs the operating system differences. If you would rather install MongoDB natively, use your operating system's package manager and then run the same `mongosh` checks below against port 27017; the query lessons do not care which way the server arrived.

## Step 2: connect and prove who answered
<!-- bite: c1b01a55-d36d-4d28-90e3-77ce579c4069 -->

Connect through the published port from your own terminal, or from inside the container while learning:

```sh
docker exec -it mama-put-mongo mongosh -u mamaput_admin -p mamaput --authenticationDatabase admin mama_put
```

**Predict first:** you expect a prompt on the `mama_put` database, no error, and no collections yet. Now prove it with three questions:

```javascript
db.getName()
db.version()
db.runCommand({ ping: 1 })
```

The modelled answers, asserted as expectations in the diagram script and queued for a first live run, are: the database name `mama_put`, a version string beginning `7.`, and a ping reply carrying the value `1` for its ok field. A version beginning with any other number means you are talking to a different server than the one you started, which is exactly the kind of quiet mismatch the next worked example teaches you to catch. No output in this lesson is quoted as observed; that distinction is the subject's honesty rule, and lesson 01 is where it starts.

## Step 3: the commands you will live in
<!-- bite: 9585fa9c-e605-4fe6-925d-22425b547bb6 -->

Five shell commands cover most of this subject:

- `show dbs` lists the databases on this server;
- `show collections` lists the collections in the current database;
- `db.collection.countDocuments()` and `db.collection.find()` ask the questions [[databases/engines/mongodb/02-modelling-the-data|lesson 02]] and [[databases/engines/mongodb/03-querying-1|lesson 03]] build on;
- `use mama_put` switches the current database for this shell session;
- `exit` leaves `mongosh`.

A database in MongoDB is created lazily in spirit: naming one and writing to a collection is what makes it real, which is why the fresh list in the next example counts the project database the image creates for you rather than one you typed into being. To stop the server without deleting anything: `docker stop mama-put-mongo`. To start it again: `docker start mama-put-mongo`. To remove it entirely, including thinking about the volume: `docker rm mama-put-mongo`, and only then, when you mean it, `docker volume rm mama-put-mongo-data`.

## Worked example 1: what a fresh server lists
<!-- bite: c6290157-1bb1-4223-b724-afd6da13cc2c -->

**Formula.** A fresh container holds the server's own databases plus the project database the image creates, so the list count is a checkable sum: system databases, and the one named by the environment.

**Knowns:** the server always keeps `admin` for logins and administration, `config` for cluster metadata, and `local` for data local to this node. The image also creates `mama_put` because `MONGO_INITDB_DATABASE` names it.

**Want:** the row count of `show dbs` on a fresh container $= ?$

## Worked example 1 continued: what a fresh server lists
<!-- bite: bfefeaa9-65c6-4154-8eec-484bea68bcb1 -->

**Put in the values:**

```text
3 system databases (admin, config, local)
+ 1 project database (mama_put)
= 4 databases listed
```

So `show dbs` on a fresh container is **modelled to show 4 rows**. That word matters. The count $3 + 1 = 4$ is asserted in Python in the diagram script, and the shape is what to verify on your first live run; if your list differs, record what you saw and treat the list, not this lesson, as right about your server. The PostgreSQL subject's fresh container also listed 4 names, but for entirely different reasons: templates there, system databases here.

![A fresh modelled server lists four databases: admin, config, local, and the project database mama_put.](images/mongo-01-fresh-databases.svg)

## Worked example 2: the version trap, caught with one query
<!-- bite: ab43bb11-aedf-4af7-b734-cc5d8b661ea2 -->

**Formula.** The pin is a string in the command, and `db.version()` is the server's own answer; trust the second one.

**Knowns:** the lesson commands pin `mongo:7`. No scratch server was run while writing, so there is no borrowed version string to quote; the check is entirely yours to make.

**Want:** the first characters of the version answer $= ?$

## Worked example 2 continued: the version trap, caught with one query
<!-- bite: 9762c81c-34f6-40ea-8f82-69943c3faf87 -->

**Put in the values:** your answer from the lesson command should begin `7.`. If it begins with another number, the command that started the container behind your connection named a different image, or you connected to a different server than the one you started. Stop, fix the container, and reconnect before doing lesson work. Everything in this subject that depends on a server line, such as transactions needing a replica set in [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]], is labelled with the behaviour it needs rather than a version promise, for exactly this reason.

![The path from docker run to a first answer: start the container, connect with mongosh, and get a reply.](images/mongo-01-connect-path.svg)

## Worked example 3: where am I, in two questions
<!-- bite: ed22d06b-b4c9-403a-85ff-b9a8e277cb9a -->

**Formula.** Identity is two independent answers: which database the connection opened, and which server version answered.

**Knowns:** you connected to database `mama_put` as user `mamaput_admin`. The modelled answers are `mama_put` and a version beginning `7.`.

**Want:** `db.getName()` $= ?$ and the start of `db.version()` $= ?$

## Worked example 3 continued: where am I, in two questions
<!-- bite: a653bf42-7d4e-44ef-8378-440510ed847c -->

**Put in the values:** first answer `mama_put`, by the substitution "the connection named `mama_put`". Second answer `7.` at the start, by the same substitution for the pinned image, to be confirmed by your own run. Run this pair whenever a result surprises you: half of all beginner mysteries in this subject turn out to be a perfectly good query answered by a different database than the one on the screen.

![The two identity answers side by side: database mama_put and a version beginning 7, both to prove on your own connection.](images/mongo-01-where-am-i.svg)

## Worked example 4: the ping probe
<!-- bite: 3215ecbc-d876-4365-809b-e1fc6766d04c -->

**Formula.** `db.runCommand({ ping: 1 })` wraps the question and the server in one reply; the ok value is portable and any printed time beside it is a property of your machine.

**Knowns:** the probe is the ping command. The modelled reply carries ok $1$.

**Want:** the ok value, and whether a time beside it must match $= ?$

## Worked example 4 continued: the ping probe
<!-- bite: a144f55d-5504-4078-a5a2-45fe18d49790 -->

**Put in the values:** the ok value is $\mathbf{1}$ on the modelled expectation, and nothing else in the reply needs to match across machines. This split, portable answers versus machine-shaped timings, returns in [[databases/engines/mongodb/05-indexes|lesson 05]], where plan shapes are taught with their field names and no execution time is ever quoted as a promise. When your first live run lands, the ping line is the first shape to check against this lesson, before any count in later lessons is trusted.

![The ping probe and its portable ok value, labelled as a modelled expectation rather than an observed reply.](images/mongo-01-ping-probe.svg)

## Common pitfalls
<!-- bite: 21f51f93-68c2-4ff9-af75-bcf249d30da7 -->

1. **Connecting to the wrong server.** A leftover container or a system install on the default port answers first. Check `db.getName()` and `db.version()` before trusting any result.
2. **Forgetting the volume, then deleting the container.** Without `-v`, the database lives and dies with the container. The lesson command mounts a named volume on purpose.
3. **Committing the container password as if it were a real secret pattern.** `.env` files for real apps never enter version control; change a leaked password rather than deleting the file from history and hoping.
4. **Quoting modelled output as observed output.** This subject was written with no server run. Counts are Python models to verify, and the lessons say so wherever a shape appears.
5. **Assuming the image tag you typed is the version that answered.** Only `db.version()` tells you. The pin `mongo:7` is labelled unverified here for this reason.
6. **Publishing the database port to the whole internet.** Port publishing on a production host exposes the database to everyone who can reach it. On a laptop container it binds locally through Docker's publishing; keep real servers behind private networks, which the later lessons return to.

## Limits: where this setup bends
<!-- bite: e8c00a4f-8dd0-4ffd-afe4-b0a9ceb13994 -->

- **A laptop container is not a production setup.** No replica set, no automated backups, no encryption between client and server. [[databases/engines/mongodb/08-replication-and-scaling-1|Lesson 08]] to [[databases/engines/mongodb/11-operating-it|lesson 11]] name what production adds.
- **One published host port means one server at a time on that port.** Use a different host port per scratch server.
- **The volume keeps data, and keeps mistakes.** Stopping the container preserves everything, including a collection you emptied by accident. Backups are [[databases/engines/mongodb/10-backups-and-recovery|lesson 10]], not the volume.
- **Modelled honesty has a cost.** Statements here are checked by Python arithmetic, not by a server. The subject quotes meanings and labels shapes, and queues the first runs rather than pretending they happened.

## Check your understanding
<!-- bite: c559493a-d93a-4c29-b553-a0f16daba8ac -->

Try each one before you open the answer.

1. <!-- q: mcq id="2b7e40c4" -->
   You run the lesson command with `mongo:7`, connect, and `db.version()` begins `6.` or `8.`. What is the likeliest story?

   - [ ] MongoDB 7 reports itself as another number for compatibility
   - [x] You connected to a different server than the one the command started
   - [ ] `mongosh` adjusts the version number by one
   - [ ] The image tag is only a suggestion the server ignores

   <details><summary>Answer</summary>

   The connection reached a different server. The tag chooses the image; `db.version()` answers from whatever actually accepted the connection. Fix the container and reconnect before trusting results.
   </details>

2. <!-- q: open id="ade676c8" -->
   Why does the lesson command publish host port 27018 instead of 27017?

   <details><summary>Answer</summary>

   Model answer: so this server can coexist with anything else already using 27017 on the laptop, such as a system install or an older container. The server still listens on 27017 inside the container; only the host-side door changes.
   </details>

3. <!-- q: exact id="0e940785" answer="1" -->
   The modelled ping reply carries what value in its ok field?

   <details><summary>Answer</summary>

   1. The ok value is the portable part of the reply; any time printed beside it belongs to your machine.
   </details>

4. <!-- q: mcq id="5f77cfe5" -->
   Which of these proves which database a connection opened?

   - [ ] The container name alone
   - [x] `db.getName()` answering `mama_put`
   - [ ] The image tag in the run command
   - [ ] The colour of the prompt

   <details><summary>Answer</summary>

   `db.getName()` is answered by the connection itself. The container name and the image tag describe what you meant to start, which may not be what answered.
   </details>

5. <!-- q: open id="f4a3632f" -->
   You stop the container with `docker stop mama-put-mongo` and start it a week later. What happens to the `mama_put` data, and why?

   <details><summary>Answer</summary>

   Model answer: it is still there, because the lesson command stored the data directory in the named volume `mama-put-mongo-data`, which survives the container stopping and even being removed. Stopping only stops the program.
   </details>

## Check your understanding: worked problems
<!-- bite: d384e3e7-2865-46ab-9147-fed1bcee964d -->

Fresh numbers, same methods as the worked examples. The first answer is asserted in the diagram script's quiz checks.

1. <!-- q: exact id="dd07bb67" answer="4" -->
   On the modelled fresh server, `show dbs` lists its system databases plus `mama_put`. How many databases does that list?

   <details><summary>Answer</summary>

   4: three system databases (`admin`, `config`, `local`) plus the project database, as in worked example 1. This is a modelled expectation to verify on your first run.
   </details>

2. <!-- q: exact id="7cb62a2f" answer="27017" -->
   Your command publishes `-p 27018:27017`. Which port does the server listen on inside the container?

   <details><summary>Answer</summary>

   27017. The left number is the host door, the right number is the container's own listening port, the two differing by 1.
   </details>

3. <!-- q: open id="87007f7d" -->
   Write the two shell questions that prove which database and which version a connection belongs to.

   <details><summary>Answer</summary>

   Model answer: `db.getName()` and `db.version()`. On the lesson setup the answers should be `mama_put` and a string beginning `7.`, as in worked example 3.
   </details>

4. <!-- q: open id="9df7e17d" -->
   A later lesson quotes a plan shape in terms of field names, with no timing. What do you compare on your own run, and what do you not expect to match?

   <details><summary>Answer</summary>

   Model answer: compare the field names and the document counts, which carry the meaning. Do not expect any execution time to match anything, because no time is quoted in this subject and times belong to the machine that ran them.
   </details>

## Practice: prove your own connection
<!-- bite: cfbf5c62-dd76-4057-82a3-2163760b5ac6 -->

1. Start the container with the lesson command, using `mongo:7`.
2. Connect and run `db.getName()`, `db.version()`, `db.runCommand({ ping: 1 })`, `show dbs` and `show collections`.
3. Run the ping twice, predict the second ok value before running it, then `exit`.
4. Stop the container, start it again, reconnect, and confirm `mama_put` still exists in `show dbs`.

**Done when** your version line begins `7.`, your database answer is `mama_put`, your first `show dbs` matches the modelled list or you have written down how it differs, and the restarted connection still finds `mama_put`. That is also the first live check this subject owes: until it runs, every shape here stays labelled modelled.

## Before moving on
<!-- bite: 12fac087-160d-45f0-b024-ea2638e46c70 -->

You are ready for the next note when you can, without looking:

- start the pinned container and reconnect to it;
- prove database and version in two statements;
- explain why the volume matters more than the container;
- say, honestly, which parts of this lesson you ran and which you verified only as models.

**Recap:** MongoDB runs as a server, here in a container pinned to `mongo:7` and labelled unverified because no server was available while writing. `mongosh` connects as a client, `db.getName()` plus `db.version()` tell you the truth about who answered, and the ping ok value is the portable reply. Scratch honesty in this subject is stronger than usual: numbers are Python models, and the first real run is queued in every lesson that quotes a shape.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]].

**Next:** [[databases/engines/mongodb/02-modelling-the-data|02 — Modelling the Data]]. The empty database gets its collections and documents, and the embed-or-reference decision the whole subject rests on.

## Related
<!-- bite: 4a144648-1007-4fca-932c-f6a987569dac -->

- Theory counterpart: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]].
- The same project in the relational engine: [[databases/engines/postgresql/01-installing-postgresql-and-connecting|PostgreSQL 01 — Installing PostgreSQL and Connecting]], where a scratch server could be run and says so.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: 5edec92c-5f0e-4058-b575-6ce0be5580de -->

**Level:** Beginner. Part of the MongoDB subject, after [[databases/00-what-a-database-is-1|What a Database Is]] in the databases subject. Covers starting the pinned `mongo:7` container with a persistent volume, connecting with `mongosh`, and proving database and version. Written, not run: no mongo image exists locally (docker image inventory checked while writing, none pulled, nothing installed), so the fresh database list, the version start and the ping value are modelled expectations asserted in `scripts/diagrams/db_engines_mongodb.py`, with the first real runs queued in the live-check list. Material on containers, volumes and connection proof follows the PostgreSQL subject's lesson 01 shape; the MongoDB-specific connection names, ports and system databases are this subject's own, to be confirmed on the `mongo:7` line.
