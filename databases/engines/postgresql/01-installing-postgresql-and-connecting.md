---
id: 5d839733-f0b8-4b33-b2c0-ceff73781544
---

# Installing PostgreSQL and Connecting

**PostgreSQL is a free relational database that runs as a server program: your terminal, and later your backend app, connect to it over a network connection and send it SQL.**

## Before you start
<!-- bite: 0c90cf06-778b-46d1-9612-b9b8e77b0be3 -->

You need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so PostgreSQL can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] teaches the SQL itself. This subject teaches what PostgreSQL does with those ideas, and links back instead of repeating them.

You do not need a programming language for this lesson.

**After this lesson you will be able to:**
1. start PostgreSQL 17 in a container with a project database ready;
2. connect with `psql` and prove which server, database and user you are talking to;
3. use the handful of `psql` meta-commands you will use in every later lesson;
4. say honestly what you ran, on which version, and what you did not run.

**How to study it:** type every command yourself. Before each result, predict what it will show, then check. This lesson opens the subject: everything later stands on this connection working.

## What PostgreSQL is
<!-- bite: 5ce4a424-d83e-4167-8b5b-499088e7334a -->

PostgreSQL is a separate program running on your machine, so how do you start it, prove it is the version you asked for, and talk to it without breaking anything? On your laptop it usually runs inside a container, which is a sealed box with its own files and settings, so starting, stopping and deleting it never touches the rest of your system. The database it keeps is called `mama_put` in this subject, and the project it will hold is the Mama Put data layer: menu, customers, orders, payments and evening reports.

This subject teaches the ideas of the [[databases/index|databases subject]] from PostgreSQL's side. The theory stays there; here you learn the commands, the type names, the traps and the exact words PostgreSQL uses back at you.

## Think of it like this
<!-- bite: 2de323f3-2993-4633-b606-a1576fa176a5 -->

Think of the container as a kitchen Mama Put rents by the hour. The stove, the pots and the notebook all arrive with the kitchen. You do not install a stove on your own dining table; you walk into the kitchen, and the notebook is already open at the right page.

**Where the picture stops working.** A rented kitchen stops existing when the hour ends. A container can be stopped and started again with its data intact, and it can be deleted on purpose. Which of those happened is your choice, and [[databases/engines/postgresql/08-backups-and-recovery|lesson 08]] is where you learn to make sure the data survives the choices you did not intend.

## 1. Why this lesson exists
<!-- bite: 2b304663-7967-4806-b111-0c9922abf2ab -->

Every later lesson in this subject runs SQL against a real server. If the connection is wrong, every result after it is a guess. There is also a version trap hiding here: this vault pins `postgres:17`, so the commands in these lessons say `postgres:17`. The author checked the SQL in this subject on scratch containers running PostgreSQL 16.14 (`postgres:16-alpine`, already present locally) and labels those runs as scratch wherever they are quoted. Your container will be 17, and anything version-shaped is called out where it matters.

## Terms used in this lesson
<!-- bite: 68b39142-03f6-46be-a1a7-a4e13ed9a99c -->

1. **Server**: This is the running PostgreSQL program. It accepts connections, runs SQL and keeps the data. One server can hold many databases.
2. **Container**: This is a sealed running copy of the server image, with its own writable files. Deleting the container deletes its database unless the data lives in a named volume or a dump; [[databases/engines/postgresql/08-backups-and-recovery|lesson 08]] covers keeping data safe.
3. **Client**: This is a program that connects to the server and asks it questions. `psql` is the terminal client in this subject.
4. **Connection**: This is one open conversation between a client and the server. It names a host, a port, a database and a user, for example host `localhost`, port `5433` on the host side, database `mama_put`, user `postgres`.
5. **Meta-command**: This is a `psql` command starting with a backslash, such as `\l`. It is instructions to `psql` itself, not SQL sent to the database.

## Step 1: start the server
<!-- bite: d9f78cec-d35a-43f4-9a90-22d9ca0bc1df -->

Run this once:

```sh
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput \
  -e POSTGRES_DB=mama_put \
  -p 5433:5432 \
  -v mama-put-data:/var/lib/postgresql/data \
  postgres:17
```

Read it piece by piece. `--name mama-put-db` gives the container a name you can say. `-d` runs it in the background. `POSTGRES_PASSWORD` sets the password for the superuser named `postgres`; it is a password for your laptop container, not a secret you reuse anywhere real. `POSTGRES_DB=mama_put` tells the image to create one extra database called `mama_put` on first start. `-p 5433:5432` publishes the container's port 5432 as port 5433 on your machine, so a scratch server on the same laptop never collides with it. The volume `mama-put-data` keeps the data files outside the container, so stopping the container does not throw the database away. `postgres:17` is the pinned image for this subject.

On Windows, macOS and Linux the command is the same, because Docker absorbs the operating system differences. If you would rather install PostgreSQL natively, use your operating system's package manager and then run the same `psql` checks below against port 5432; the SQL lessons do not care which way the server arrived.

## Step 2: connect and prove who answered
<!-- bite: 6879b44e-3469-47ae-b021-df419889a8c9 -->

Connect through the published port from your own terminal, or from inside the container while learning:

```sh
docker exec -it mama-put-db psql -U postgres -d mama_put
```

**Predict first:** you expect a prompt like `mama_put=#` or `mama_put->`, no error, and an empty database. Now prove it with three questions:

```sql
\conninfo
SELECT version();
SELECT current_database(), current_user;
```

On the author's scratch run (PostgreSQL 16.14, labelled scratch because the lesson pins 17) the answers were:

```text
You are connected to database "mama_put" as user "postgres" via socket in "/var/run/postgresql" at port "5432".
 PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0), 64-bit
(1 row)

 mama_put | postgres
(1 row)
```

Your `version()` line should say PostgreSQL 17.x. If it says 16.x, you are talking to an older container, which is exactly the kind of quiet mismatch the next worked example teaches you to catch.

## Step 3: the meta-commands you will live in
<!-- bite: 96a7714b-88ce-4f0c-a1d5-4f132879a2ba -->

Five backslash commands cover most of this subject:

- `\l` lists the databases on this server;
- `\dt` lists the tables in the current database;
- `\d dishes` describes one table: columns, types, constraints, indexes;
- `\x` toggles wide rows onto one line each, which helps when a row is long;
- `\timing on` prints how long each statement took, and `\timing off` stops it.

`\q` leaves `psql`. Meta-commands are not SQL: they never reach the server, and they do not need a semicolon.

To stop the server without deleting anything: `docker stop mama-put-db`. To start it again: `docker start mama-put-db`. To remove it entirely, including thinking about the volume: `docker rm mama-put-db`, and only then, when you mean it, `docker volume rm mama-put-data`.

## Worked example 1: what a fresh server lists
<!-- bite: 6be4074c-73c7-4e30-a59d-850510ae31ed -->

**Formula.** A fresh container created with `POSTGRES_DB=mama_put` holds the new database plus the defaults the image always creates, so the list count is a checkable sum: project database, admin database, and the two templates.

**Knowns:** the image creates `mama_put` because `POSTGRES_DB` names it, always creates `postgres` for administration, and ships `template0` and `template1`.

**Want:** the row count of `\l` $= ?$

## Worked example 1 continued: what a fresh server lists
<!-- bite: 149d0fdf-0af7-4580-a62c-14c359a917f5 -->

**Put in the values:**

```text
1 project database (mama_put)
+ 1 admin database (postgres)
= 2
```

```text
2
+ 2 templates (template0, template1)
= 4 rows listed
```

So `\l` on a fresh container shows **4 rows**. The scratch run showed exactly those four names once an extra test database created later in checking is ignored; the lesson writes the fresh state, not the author's accumulated scratch state.

![A fresh container lists four databases: mama_put, postgres, and the two templates.](images/pg-01-fresh-databases.svg)

## Worked example 2: the version trap, caught with one query
<!-- bite: c5b4ee41-215a-41a1-9a18-c33f2b8938c5 -->

**Formula.** The pin is a string in the command, and `version()` is the server's own answer; trust the second one.

**Knowns:** the lesson commands pin `postgres:17`. The author's scratch containers ran `postgres:16-alpine` and answered `PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0), 64-bit`.

**Want:** the first characters of the version answer $= ?$

## Worked example 2 continued: the version trap, caught with one query
<!-- bite: fe0ed7eb-61c5-4521-8da7-836d46b6ac14 -->

**Put in the values:** the scratch answer begins `PostgreSQL 16.14`. Your answer from the lesson command should begin `PostgreSQL 17.`. If yours begins 16, the command that started the container behind your connection named the wrong image, or you connected to a different server than the one you started. Stop, fix the container, and reconnect before doing lesson work; timings and plan shapes later in this subject are labelled with the version they were observed on for exactly this reason.

![The path from docker run to a first answer: start the container, connect with psql, and get a reply.](images/pg-01-connect-path.svg)

## Worked example 3: where am I, in two questions
<!-- bite: 770e662d-e1bf-4e6b-8a36-2fb677e585d1 -->

**Formula.** Identity is two independent answers: which database the connection opened, and which user it authenticated as.

**Knowns:** you connected with `-d mama_put` and `-U postgres`. The scratch answers were `mama_put` and `postgres`.

**Want:** `current_database()` $= ?$ and `current_user` $= ?$

## Worked example 3 continued: where am I, in two questions
<!-- bite: ea7e6ef7-2a2a-4940-857d-cdca7d8a9206 -->

**Put in the values:** first answer `mama_put`, by the substitution "the `-d` flag named `mama_put`". Second answer `postgres`, by the same substitution for `-U postgres`. Run this pair whenever a result surprises you: half of all beginner mysteries in this subject turn out to be a perfectly good query answered by a different database than the one on the screen.

![The two identity answers, current database mama_put and current user postgres, side by side.](images/pg-01-where-am-i.svg)

## Worked example 4: the timing probe
<!-- bite: 3727b764-4b69-4209-8c57-1ce1f85879ac -->

**Formula.** `\timing on` wraps each statement with a stopwatch; the result value is portable and the printed time is a property of your machine.

**Knowns:** the probe statement is `SELECT 1+1;`. On scratch it returned `2` with `Time: 0.269 ms`.

**Want:** the result, and whether the time must match $= ?$

## Worked example 4 continued: the timing probe
<!-- bite: 2fdbafb3-df93-4830-907d-f28965b6a9f9 -->

**Put in the values:**

```text
1 + 1
= 2
```

The result line is $\mathbf{2}$ on every version, every machine. The time line is $\mathbf{0.269\ ms}$ on the author's scratch container and something else on yours; both can be correct at once. This split, portable answers versus machine-shaped timings, returns in [[databases/engines/postgresql/04-indexes|lesson 04]], where plan shapes are quoted and execution times are treated as examples, never promises.

![The timing probe returns 2 everywhere; the scratch time of 0.269 milliseconds belongs to that machine.](images/pg-01-timing-probe.svg)

## Common pitfalls
<!-- bite: 64d4c350-b213-4736-967d-d3a320f5a593 -->

1. **Connecting to the wrong server.** A leftover container on the default port answers first. Check `current_database()`, `current_user` and `version()` before trusting any result.
2. **Forgetting the volume, then deleting the container.** Without `-v`, the database lives and dies with the container. The lesson command mounts a named volume on purpose.
3. **Committing the container password as if it were a real secret pattern.** `.env` files for real apps never enter version control; change a leaked password rather than deleting the file from history and hoping.
4. **Running `psql` meta-commands in a GUI or app driver.** `\l` and `\d` belong to `psql`. Sending them to the server as SQL fails, because they were never SQL.
5. **Assuming the image tag you typed is the version that answered.** Only `version()` tells you. Scratch work in this subject is labelled 16.14 for this reason.
6. **Publishing the database port to the whole internet.** Port publishing on a production host exposes the database to everyone who can reach it. On a laptop container it binds locally through Docker's publishing; keep real servers behind private networks, which the later lessons return to.

## Limits: where this setup bends
<!-- bite: c22743ee-3b6f-4d51-9c9b-69becaf405c6 -->

- **A laptop container is not a production setup.** No high availability, no automated backups, no TLS between client and server. [[databases/engines/postgresql/07-replication-and-scaling|Lesson 07]] to [[databases/engines/postgresql/09-operating-it|lesson 09]] name what production adds.
- **One published host port means one server at a time on that port.** Use a different host port per scratch server, as the author's checks did.
- **The volume keeps data, and keeps mistakes.** Stopping the container preserves everything, including a table you dropped by accident. Backups are [[databases/engines/postgresql/08-backups-and-recovery|lesson 08]], not the volume.
- **Version honesty has a cost.** Statements checked on scratch 16.14 might print differently on 17 even when the meaning is identical. The subject quotes meanings and labels shapes.

## Check your understanding
<!-- bite: 28f1f131-b07a-43de-8826-768211c9aa76 -->

Try each one before you open the answer.

1. <!-- q: mcq id="49e8c727" -->
   You run the lesson command with `postgres:17`, connect, and `version()` begins `PostgreSQL 16.`. What is the likeliest story?

   - [ ] PostgreSQL 17 reports itself as 16 for compatibility
   - [x] You connected to a different, older server than the one the command started
   - [ ] `psql` lowers the version number by one
   - [ ] The image tag is only a suggestion the server ignores

   <details><summary>Answer</summary>

   The connection reached an older server. The tag chooses the image; `version()` answers from whatever actually accepted the connection. Fix the container and reconnect before trusting results.
   </details>

2. <!-- q: open id="053d66ff" -->
   Why does the lesson command publish host port 5433 instead of 5432?

   <details><summary>Answer</summary>

   Model answer: so this server can coexist with anything else already using 5432 on the laptop, such as a system install or an older scratch container. The container still listens on 5432 inside; only the host-side door changes.
   </details>

3. <!-- q: exact id="88588752" answer="2" -->
   With `\timing on`, `SELECT 1+1;` returns what result value?

   <details><summary>Answer</summary>

   2. The result is portable across versions and machines; only the printed time varies.
   </details>

4. <!-- q: mcq id="5e464866" -->
   Which command is handled by `psql` itself and never reaches the server?

   - [ ] `SELECT current_database();`
   - [ ] `CREATE TABLE dishes (id bigint);`
   - [x] `\dt`
   - [ ] `SHOW max_connections;`

   <details><summary>Answer</summary>

   `\dt` is a meta-command. It lists relations using information `psql` fetches for you; the other three are SQL statements sent to the server.
   </details>

5. <!-- q: open id="eea9ff6b" -->
   You stop the container with `docker stop mama-put-db` and start it a week later. What happens to the `mama_put` data, and why?

   <details><summary>Answer</summary>

   Model answer: it is still there, because the lesson command stored the data directory in the named volume `mama-put-data`, which survives the container stopping and even being removed. Stopping only stops the program.
   </details>

## Check your understanding: worked problems
<!-- bite: 3673d67a-c606-4a44-a470-fd812d01d236 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="61684945" answer="4" -->
   A fresh container made with `POSTGRES_DB=mama_put` shows how many databases in `\l`, counting templates?

   <details><summary>Answer</summary>

   4: the project database, the `postgres` admin database, and `template0` plus `template1`, as in worked example 1.
   </details>

2. <!-- q: exact id="4fa685cb" answer="5432" -->
   Your command publishes `-p 5433:5432`. Which port does the server listen on inside the container?

   <details><summary>Answer</summary>

   5432. The left number is the host door, the right number is the container's own listening port.
   </details>

3. <!-- q: open id="f8ed36b2" -->
   Write the two SQL statements that prove which database and user a connection belongs to.

   <details><summary>Answer</summary>

   Model answer: `SELECT current_database(), current_user;` in one statement, which on the lesson setup answers `mama_put | postgres`, as in worked example 3.
   </details>

4. <!-- q: open id="931c5eda" -->
   `version()` on your machine begins `PostgreSQL 17.5`. A later lesson quotes a plan observed on scratch 16.14. What do you compare, and what do you not expect to match?

   <details><summary>Answer</summary>

   Model answer: compare the shape of the plan and the row counts, which carry the meaning. Do not expect the execution time in milliseconds to match; it belongs to the scratch machine, as in worked example 4.
   </details>

## Practice: prove your own connection
<!-- bite: b112cc8e-886c-497d-b832-ffeb17c1ad0a -->

1. Start the container with the lesson command, using `postgres:17`.
2. Connect and run `\conninfo`, `SELECT version();`, `SELECT current_database(), current_user;`, `\l` and `\dt`.
3. Turn `\timing on`, run `SELECT 1+1;` twice, predict the second result before running it, then `\timing off` and `\q`.
4. Stop the container, start it again, reconnect, and confirm `mama_put` still exists in `\l`.

**Done when** your version line begins `PostgreSQL 17.`, your identity answers are `mama_put` and `postgres`, your first `\l` lists 4 databases, and the restarted connection still finds `mama_put`.

## Before moving on
<!-- bite: 924878c1-e0f9-4fe2-9dd6-0ac57c77a6a7 -->

You are ready for the next note when you can, without looking:

- start the pinned container and reconnect to it;
- prove database, user and version in three statements;
- explain why the volume matters more than the container.

**Recap:** PostgreSQL runs as a server, usually in a container here, pinned to `postgres:17` in the commands. `psql` connects as a client, `\` meta-commands are `psql`'s own, and `version()` plus the identity pair tell you the truth about who answered. Scratch checking for this subject ran 16.14 and says so wherever its outputs are quoted.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]].

**Next:** [[databases/engines/postgresql/02-modelling-the-data|02 — Modelling the Data]]. The empty database gets its tables, types, and the rules the server itself will enforce.

## Related
<!-- bite: 5211b18d-9a8b-4471-a76e-8c239fc66a4e -->

- Theory counterpart: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]].
- [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]: the same container start inside the Express backend subject, where the app joins in lesson 10 of this subject.
- Subject home: [[databases/engines/postgresql/index|PostgreSQL]].

## About this lesson
<!-- bite: 8845d251-5dd0-4289-a6c0-2ca0bb92ee4c -->

**Level:** Beginner. Part of the PostgreSQL subject, after [[databases/03-your-first-sql-1|Your First SQL Queries]] in the databases subject. Covers starting the pinned `postgres:17` container with a persistent volume, connecting with `psql`, and the meta-commands used throughout. Checked on scratch PostgreSQL 16.14 (`postgres:16-alpine`): version string shape, identity answers, fresh database list and the timing probe result were reproduced there and are labelled scratch; execution times are machine-shaped examples, and any 17-specific output on your machine is yours to confirm with the same three proof statements.
