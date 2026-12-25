---
id: d5d55d08-e698-4166-a7ba-aa648198cdb9
---

# Installing Redis and Connecting

**Redis is an in-memory data-structure store: a server program that keeps every key in memory and answers commands over a network connection.**

## Before you start
<!-- bite: 1616fa38-986a-43b3-bfd8-192bd9788677 -->

You need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so Redis can run in a container instead of being installed as a system service;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the key-value model as an idea, including the session key with a lifetime counted in seconds. This subject teaches what Redis does with those ideas, and links back instead of repeating them.

You do not need a programming language for this lesson.

**After this lesson you will be able to:**

1. start Redis 7 in a container with its data directory kept in a volume;
2. connect with `redis-cli` and prove which server, port and logical database you are talking to;
3. use the handful of `redis-cli` and `INFO` probes you will use in every later lesson;
4. say honestly what you ran, on which version, and what you did not run.

**How to study it:** type every command yourself. Before each result, predict what it will show, then check. This lesson opens the subject: everything later stands on this connection working.

## What Redis is
<!-- bite: 5b2ccbf9-f8e0-4faf-bc16-cc1b840cf068 -->

Redis keeps its data in memory and answers in microseconds, so how do you start it, prove it is the version you asked for, and talk to it without breaking anything? Your terminal, and later your backend app, send it commands in RESP (REmote Serialisation Protocol), the text-and-length wire format every client speaks. On your laptop it usually runs inside a container, which is a sealed box with its own files and settings, so starting, stopping and deleting it never touches the rest of your system. The project it will hold beside the main database is the Mama Put fast lane: the menu cache, login sessions, rate-limit counters, the dish leaderboard and the order-events stream. The orders themselves stay in PostgreSQL, the system of record this vault's [[databases/engines/postgresql/index|PostgreSQL subject]] owns; [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] says plainly where Redis helps Mama Put and where it must not pretend to be that record.

This subject teaches the ideas of the [[databases/index|databases subject]] from Redis's side. The theory stays there; here you learn the commands, the type names, the traps and the exact words Redis uses back at you.

## Think of it like this
<!-- bite: a2d77024-b466-4234-bc51-612018120604 -->

Think of the container as the front counter of Mama Put's shop. The counter is always open, the order pad is in the clerk's hand rather than in a back-room filing cabinet, and anything shouted across the counter gets an answer at once. The filing cabinet still exists — that is PostgreSQL — but the hundred small questions a busy day asks ("how many portions left?", "has this phone already asked ten times?") are answered at the counter.

**Where the picture stops working.** A clerk's pad is rewritten from memory when the shop closes. Redis data lives in memory first, and only the snapshot and log files of [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]] and [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]] carry it across a restart. Which of those happened is your choice, and this subject teaches you to make it on purpose.

## 1. Why this lesson exists
<!-- bite: 98b78236-8ca2-448e-9579-e9433e3f835e -->

Every later lesson in this subject runs commands against a real server. If the connection is wrong, every result after it is a guess. There is also a version trap hiding here: this vault pins `redis:7`, so the commands in these lessons say `redis:7`. The author checked the commands in this subject on scratch containers running `redis:7-alpine` (Redis 7.4.9, already present locally, nothing pulled) and labels those runs scratch wherever they are quoted. Your container will be on the 7 line too, and anything version-shaped is called out where it matters.

## Terms used in this lesson
<!-- bite: 88ef33e2-94fa-4307-92a1-bf2e57ed9eb9 -->

1. **Server**: This is the running Redis program. It accepts connections, runs commands one at a time and keeps the data, mostly in memory. One server can hold 16 logical databases numbered 0 to 15.
2. **Container**: This is a sealed running copy of the server image, with its own writable files. Deleting the container deletes its data unless the data directory lives in a named volume or a saved file; [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]] covers keeping data safe.
3. **Client**: This is a program that connects to the server and asks it questions. `redis-cli` is the terminal client in this subject.
4. **Logical database**: This is one of the 16 independent key spaces a single server offers, chosen with `SELECT`. They share one memory budget and one eviction policy; they are not separate servers.
5. **Round trip**: This is one command sent and its reply read back. Counting round trips, not just commands, is how [[databases/engines/redis/04-querying-1|lesson 04]] prices every query shape.

## Step 1: start the server
<!-- bite: fe7675e1-4b88-465b-b1af-e8f5db2195d6 -->

Run this once:

```sh
docker run --name mama-put-redis -d \
  -p 6380:6379 \
  -v mama-put-redis-data:/data \
  redis:7
```

Read it piece by piece. `--name mama-put-redis` gives the container a name you can say. `-d` runs it in the background. `-p 6380:6379` publishes the container's port 6379 as port 6380 on your machine, so a scratch server on the same laptop never collides with it. The volume `mama-put-redis-data` keeps the data directory at `/data` outside the container, so stopping the container does not throw the saved files away. `redis:7` is the pinned image for this subject. There is no password environment variable to set for a laptop container; a production server gets one through its configuration file, which [[databases/engines/redis/16-operating-it-1|lesson 16]] returns to.

On Windows, macOS and Linux the command is the same, because Docker absorbs the operating system differences. If you would rather install Redis natively, use your operating system's package manager and then run the same `redis-cli` checks below against port 6379; the command lessons do not care which way the server arrived.

## Step 2: connect and prove who answered
<!-- bite: b495f0de-b460-4467-ab4e-5b2a2da99295 -->

Connect through the published port from your own terminal, or from inside the container while learning:

```sh
docker exec -it mama-put-redis redis-cli
```

**Predict first:** you expect a prompt like `127.0.0.1:6379>` with no error, and an empty database. Now prove it with three questions:

```text
PING
INFO server
DBSIZE
```

On the author's scratch run (Redis 7.4.9 on `redis:7-alpine`, labelled scratch because the lesson pins `redis:7`) the answers included:

```text
PONG
redis_version:7.4.9
redis_mode:standalone
tcp_port:6379
DBSIZE
(integer) 0
```

Your `redis_version` line should begin `7.`. If it begins with another major version, you are talking to a different server than the one you started, which is exactly the kind of quiet mismatch the next worked example teaches you to catch.

## Step 3: the probes you will live in
<!-- bite: d64d2600-9f0a-4372-adf3-2606205d3b15 -->

Five checks cover most of this subject:

- `PING` answers `PONG` when the server is alive and answering;
- `INFO server` reports the version, mode, port and uptime of the process that answered;
- `INFO clients` reports how many clients are connected right now;
- `DBSIZE` counts the keys in the currently selected logical database;
- `SELECT n` switches this connection to logical database $n$, from 0 to 15.

`QUIT` leaves `redis-cli`. To stop the server without deleting anything: `docker stop mama-put-redis`. To start it again: `docker start mama-put-redis`. To remove it entirely, including thinking about the volume: `docker rm mama-put-redis`, and only then, when you mean it, `docker volume rm mama-put-redis-data`.

## Worked example 1: what a fresh server holds
<!-- bite: 4d2d1549-896d-42ce-aa80-bf0ea99c5e10 -->

**Formula.** A fresh container holds no keys in any of its 16 logical databases, so the key count of the database you opened on is a checkable zero, and the server answers `PONG` to prove it is the program you think it is.

**Knowns:** the lesson command starts `redis:7` with no seed data. The scratch run on `redis:7-alpine` answered `PONG` and `DBSIZE` $0$.

**Want:** `PING` $= ?$ and the fresh `DBSIZE` $= ?$

## Worked example 1 continued: what a fresh server holds
<!-- bite: 6f3620a7-8395-47c2-afc3-bab13cc34041 -->

**Put in the values:**

```text
PING
= PONG
```

```text
DBSIZE
= 0
```

So a fresh server answers **PONG** and holds **0 keys** in database 0. The 16 logical databases (0 to 15) are all empty at this point; [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] fills database 0 and leaves the rest alone, because one shared server with numbered rooms is the whole trick here. If your first `DBSIZE` is not 0, you connected to a server that already holds data — stop and find out whose before writing anything.

![A fresh scratch server answers PONG and holds zero keys in database 0.](images/rd-01-fresh-server.svg)

## Worked example 2: the version trap, caught with one command
<!-- bite: dcc1d538-a300-4cea-844e-175852feb62e -->

**Formula.** The pin is a string in the command, and `INFO server` is the server's own answer; trust the second one. The version that answered must begin with the pinned major number.

**Knowns:** the lesson commands pin `redis:7`. The author's scratch containers ran `redis:7-alpine` and answered `redis_version:7.4.9`.

**Want:** the first characters of the version answer $= ?$

## Worked example 2 continued: the version trap, caught with one command
<!-- bite: e7130da3-b401-45e7-ad32-47a6f963043f -->

**Put in the values:** the scratch answer begins `7.4.9`. Your answer from the lesson command should begin `7.`. If yours begins with a different major version, the command that started the container behind your connection named the wrong image, or you connected to a different server than the one you started. Stop, fix the container, and reconnect before doing lesson work; shapes later in this subject are labelled with the version they were observed on for exactly this reason.

![The path from docker run to a first answer: start the container, connect with redis-cli, and get a reply.](images/rd-01-connect-path.svg)

## Worked example 3: where am I, in two questions
<!-- bite: b0944243-d87c-4a0f-b3dd-24df06c80629 -->

**Formula.** Identity is two independent answers: which logical database the connection opened, and which process accepted it. `DBSIZE` speaks for the database; `INFO server` speaks for the process.

**Knowns:** you connected with no `SELECT`, so the connection opened database 0. The scratch answers were `tcp_port:6379` and `redis_mode:standalone`, with `DBSIZE` answering 0.

**Want:** the port in `INFO server` $= ?$ and the fresh key count $= ?$

## Worked example 3 continued: where am I, in two questions
<!-- bite: 00398589-ca25-4fa6-bfc8-f5dcf63b0ebf -->

**Put in the values:** port answer `6379`, by the substitution "the container listens on 6379 whatever host port published it". Key count answer $0$, because database 0 was opened empty and nothing has been written yet. Run this pair whenever a result surprises you: half of all beginner mysteries in this subject turn out to be a perfectly good command answered by a different database than the one on the screen, or by a scratch server left running on a neighbour port.

![The two identity answers, port 6379 and an empty database 0, side by side.](images/rd-01-where-am-i.svg)

## Worked example 4: the timing probe
<!-- bite: a086acbc-9c22-43d2-a4b8-bfee12aaef36 -->

**Formula.** A probe command's result value is portable and its measured time is a property of your machine. Round trips are counted; milliseconds are observed.

**Knowns:** the probe sends 100 `INCR` commands pipelined in one trip. On scratch it returned last value $100$ after $0.7$ ms on that machine.

**Want:** the last counter value $= ?$, and whether the time must match $= ?$

## Worked example 4 continued: the timing probe
<!-- bite: 1d702ec6-29f6-46e0-bbfa-9ada73b77117 -->

**Put in the values:**

```text
100 pipelined increments from 0
= 100
```

The result line is $\mathbf{100}$ on every 7.x server, every machine. The time line is $\mathbf{0.7\ ms}$ on the author's scratch container and something else on yours; both can be correct at once. This split, portable answers versus machine-shaped timings, returns in [[databases/engines/redis/04-querying-1|lesson 04]], where trip counts are quoted as facts and elapsed times as examples, never promises.

![The timing probe returns 100 everywhere; the scratch time of 0.7 milliseconds belongs to that machine.](images/rd-01-timing-probe.svg)

## Common pitfalls
<!-- bite: 0e4a1e48-4c9b-4bcb-8952-7d1d88f82750 -->

1. **Connecting to the wrong server.** A leftover container or a system install on port 6379 answers first. Check `INFO server` and `DBSIZE` before trusting any result.
2. **Forgetting the volume, then deleting the container.** Without `-v`, the saved files live and die with the container. The lesson command mounts a named volume on purpose.
3. **Treating the 16 logical databases as isolation.** They share one memory budget, one eviction policy and one `FLUSHDB` away from each other per database. [[databases/engines/redis/18-from-a-backend-1|Lesson 18]] shows why a shared production server gets one database per job, not sixteen tenants.
4. **Running the probe from memory of another engine.** `redis-cli` has no backslash meta-commands to learn here; `INFO`, `DBSIZE` and `SELECT` are real commands sent to the server.
5. **Assuming the image tag you typed is the version that answered.** Only `INFO server` tells you. Scratch work in this subject is labelled 7.4.9 on `redis:7-alpine` for this reason.
6. **Publishing the Redis port to the whole internet.** A passwordless Redis on a public address is an open door with your data behind it. On a laptop container it binds through Docker publishing; keep real servers behind private networks, which [[databases/engines/redis/16-operating-it-1|lesson 16]] returns to.

## Limits: where this setup bends
<!-- bite: 05a39a3c-454a-48d0-b682-62313043a2dc -->

- **A laptop container is not a production setup.** No password, no TLS between client and server, no automated backups. [[databases/engines/redis/10-how-it-stores-data-1|Lesson 10]] to [[databases/engines/redis/17-operating-it-2|lesson 17]] name what production adds.
- **One published host port means one server at a time on that port.** Use a different host port per scratch server, as the author's checks did.
- **The volume keeps data, and keeps mistakes.** Stopping the container preserves everything, including a key you wrote by accident. Backups are [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]], not the volume.
- **Version honesty has a cost.** Statements checked on scratch 7.4.9 might print differently on your 7.x even when the meaning is identical. The subject quotes meanings and labels shapes.

## Check your understanding
<!-- bite: 1a6f0357-a082-4f34-bb21-f34d1f300251 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f8a5a823" -->
   You run the lesson command with `redis:7`, connect, and `INFO server` begins `redis_version:6.`. What is the likeliest story?

   - [ ] Redis 7 reports itself as 6 for compatibility
   - [x] You connected to a different, older server than the one the command started
   - [ ] `redis-cli` lowers the version number by one
   - [ ] The image tag is only a suggestion the server ignores

   <details><summary>Answer</summary>

   The connection reached an older server. The tag chooses the image; `INFO server` answers from whatever actually accepted the connection. Fix the container and reconnect before trusting results.
   </details>

2. <!-- q: open id="1965c498" -->
   Why does the lesson command publish host port 6380 instead of 6379?

   <details><summary>Answer</summary>

   Model answer: so this server can coexist with anything else already using 6379 on the laptop, such as a system install or an older scratch container. The container still listens on 6379 inside; only the host-side door changes, by $6380 - 6379 = \mathbf{1}$.
   </details>

3. <!-- q: exact id="24f47db8" answer="100" -->
   One hundred `INCR` commands are pipelined against a counter starting at 0. What is the last value returned?

   <details><summary>Answer</summary>

   100. The increments run in order on the server, so the hundredth reply carries the value $\mathbf{100}$; only the elapsed time is machine-shaped.
   </details>

4. <!-- q: mcq id="da02779e" -->
   Which command is handled by the server itself and reports its own version?

   - [ ] `DBSIZE`
   - [ ] `PING`
   - [x] `INFO server`
   - [ ] `SELECT 3`

   <details><summary>Answer</summary>

   `INFO server` is a server command whose reply includes `redis_version`. `DBSIZE` counts keys in one logical database, and `SELECT` only switches this connection's database.
   </details>

5. <!-- q: open id="179fc182" -->
   You stop the container with `docker stop mama-put-redis` and start it a week later. What happens to keys saved to disk, and why?

   <details><summary>Answer</summary>

   Model answer: saved files in the named volume `mama-put-redis-data` survive, because the data directory at `/data` lives in the volume, which outlives the container stopping and even being removed. Keys never written to a snapshot or the append-only file are gone; [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]] and [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]] draw that line.
   </details>

## Check your understanding: worked problems
<!-- bite: 824f7b34-59fd-40f0-a1aa-7e0cc62f8c40 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="917188fb" answer="1" -->
   Your command publishes `-p 6380:6379`. By how much does the host port differ from the container port?

   <details><summary>Answer</summary>

   1: $6380 - 6379 = \mathbf{1}$, worked example 3's port arithmetic with the lesson numbers.
   </details>

2. <!-- q: exact id="254c688e" answer="3" -->
   A counter starts at 0 and you issue three separate `INCR` commands. What is the last reply?

   <details><summary>Answer</summary>

   3. The replies are 1, 2 and $\mathbf{3}$ in order; pipelining the same three commands still ends at 3, in one round trip instead of three.
   </details>

3. <!-- q: open id="a7574316" -->
   Write the two probes that prove which process answered and how many keys your current logical database holds.

   <details><summary>Answer</summary>

   Model answer: `INFO server` for the process (and its `redis_version` and `tcp_port` lines) and `DBSIZE` for the key count of the selected database, as in worked example 3.
   </details>

4. <!-- q: open id="f40f7bc9" -->
   `INFO server` on your machine begins `redis_version:7.2`. A later lesson quotes a reply observed on scratch 7.4.9. What do you compare, and what do you not expect to match?

   <details><summary>Answer</summary>

   Model answer: compare the reply values and shapes, which carry the meaning across the 7 line. Do not expect any elapsed time in milliseconds to match; it belongs to the scratch machine, as in worked example 4.
   </details>

## Practice: prove your own connection
<!-- bite: ac270ac8-dfed-4028-9c58-c3a6d773a1f2 -->

1. Start the container with the lesson command, using `redis:7`.
2. Connect and run `PING`, `INFO server` and `DBSIZE`.
3. Run `SELECT 3`, then `DBSIZE` again, predict both answers before running them, then `SELECT 0`.
4. Stop the container, start it again, reconnect, and confirm `INFO server` still begins with your 7.x version.

**Done when** your version line begins `7.`, your port reads 6379, your first `DBSIZE` reads 0 on both database 0 and database 3, and the restarted connection still finds the same server.

## Before moving on
<!-- bite: dcd86970-6d44-4e26-9e7a-a73439bc6e20 -->

You are ready for the next note when you can, without looking:

- start the pinned container and reconnect to it;
- prove server, port and key count in three commands;
- explain why the volume matters more than the container.

**Recap:** Redis runs as a server, usually in a container here, pinned to `redis:7` in the commands. `redis-cli` connects as a client speaking RESP, `INFO server` plus `DBSIZE` tell you the truth about who answered, and scratch checking for this subject ran 7.4.9 on `redis:7-alpine` and says so wherever its outputs are quoted.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].

**Next:** [[databases/engines/redis/02-modelling-the-data-1|02 — Modelling the Data 1: Keys and the Six Structures]]. The empty database gets its keys and data structures: strings with lifetimes, hashes, lists, sets, sorted sets and the order-events stream.

## Related
<!-- bite: 408c5eda-2c7a-46c3-9607-b99868335bf3 -->

- Theory counterparts: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- [[backend/09-caching/01-redis-1/index|Redis 1]]: the same server met from the backend side, where the vault's backend work first uses it.
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: a6ed58fc-4e1f-4d0d-adb3-53d74d284439 -->

**Level:** Beginner. Part of the Redis subject, after [[databases/00-what-a-database-is-1|What a Database Is]] and [[databases/40-nosql-models-1|NoSQL Models]] in the databases subject. Covers starting the pinned `redis:7` container with a persistent volume, connecting with `redis-cli`, and the probes used throughout. Checked on scratch Redis 7.4.9 (`redis:7-alpine`, present locally, nothing pulled): the `PONG` and `DBSIZE` answers, the version string shape, the identity lines and the 100-increment probe result were reproduced there and are labelled scratch; elapsed times are machine-shaped examples, and any output on your machine is yours to confirm with the same three proof commands. The in-memory, single-threaded framing folds section 4.1 of the former NoSQL reference, adapted to Mama Put and credited here rather than copied.
