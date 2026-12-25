---
id: 99aecddb-ae1d-46a8-ad41-7a744edc8f80
---

# Installing MySQL and Connecting

**MySQL is a free relational database that runs as a server program: your terminal, and later your backend app, connect to it over a network connection and send it SQL.**

## Before you start
<!-- bite: 0c647083-9d9c-4751-997b-762b0e619850 -->

You need:

- a terminal you can type commands into;
- Docker (or Podman, written `podman` where Docker appears below), so MySQL can run in a container instead of being installed as a system service;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files, and [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] teaches the SQL itself. This subject teaches what MySQL does with those ideas, and links back instead of repeating them.

You do not need a programming language for this lesson.

**After this lesson you will be able to:**
1. start MySQL 8 in a container with a project database ready;
2. connect with the `mysql` client and prove which server, database and user you are talking to;
3. use the `SHOW` commands you will reach for in every later lesson;
4. create a least-privilege app user and say honestly what you ran, on which version, and what you did not run.

**How to study it:** type every command yourself. Before each result, predict what it will show, then check. This lesson opens the subject: everything later stands on this connection working.

## What MySQL is
<!-- bite: 43b5533c-4605-454a-a168-686c9ce5aa6d -->

MySQL is a separate program running on your machine, so how do you start it, prove it is the version you asked for, and talk to it without breaking anything? On your laptop it usually runs inside a container, which is a sealed box with its own files and settings, so starting, stopping and deleting it never touches the rest of your system. The database it keeps is called `mama_put` in this subject, and the project it will hold is the Mama Put data layer: menu, customers, orders, payments and evening reports.

This subject teaches the ideas of the [[databases/index|databases subject]] from MySQL's side. The theory stays there; here you learn the commands, the type names, the traps and the exact words MySQL uses back at you.

## Think of it like this
<!-- bite: 459f08cc-de52-47ad-979b-2a07a293c2ce -->

Think of the container as a kitchen Mama Put rents by the hour. The stove, the pots and the notebook all arrive with the kitchen. You do not install a stove on your own dining table; you walk into the kitchen, and the notebook is already open at the right page.

**Where the picture stops working.** A rented kitchen stops existing when the hour ends. A container can be stopped and started again with its data intact, and it can be deleted on purpose. Which of those happened is your choice, and [[databases/engines/mysql/08-backups-and-recovery|lesson 08]] is where you learn to make sure the data survives the choices you did not intend.

## 1. Why this lesson exists
<!-- bite: fe7e8a77-0287-4aa4-a2cb-a52a16bb2cb5 -->

Every later lesson in this subject runs SQL against a real server. If the connection is wrong, every result after it is a guess. There is also an honesty trap hiding here, and it shapes every lesson in this subject: the commands pin `mysql:8`, and no MySQL or MariaDB image was present on the author's machine when these lessons were written. Nothing here was run against a real server. Numbers in the worked examples are modelled in Python from the dataset, pictures and all, and anything only a real server can settle — the exact wording of a plan, an error or a readiness message — is labelled queued for the first live run. Your container will be the real test, and lesson 01 is where you learn to prove what actually answered.

## Terms used in this lesson
<!-- bite: ef333373-84d6-4fba-b0f5-062b977e8831 -->

1. **Server**: This is the running MySQL program. It accepts connections, runs SQL and keeps the data. One server can hold many databases.
2. **Container**: This is a sealed running copy of the server image, with its own writable files. Deleting the container deletes its database unless the data lives in a named volume or a dump; [[databases/engines/mysql/08-backups-and-recovery|lesson 08]] covers keeping data safe.
3. **Client**: This is a program that connects to the server and asks it questions. The `mysql` command-line client is the terminal client in this subject.
4. **Connection**: This is one open conversation between a client and the server. It names a host, a port, a database and a user, for example host `localhost`, port `3307` on the host side, database `mama_put`, user `root`.
5. **Account**: This is a MySQL user together with the host it may connect from, written `'user'@'host'`. The host part is part of the identity, and [[databases/engines/mysql/09-operating-it|lesson 09]] returns to it.

## Step 1: start the server
<!-- bite: 5e6907e7-b0c8-41de-9407-f8f004325f0a -->

Run this once:

```sh
docker run --name mama-put-mysql -d \
  -e MYSQL_ROOT_PASSWORD=mamaput \
  -e MYSQL_DATABASE=mama_put \
  -p 3307:3306 \
  -v mama-put-mysql-data:/var/lib/mysql \
  mysql:8
```

Read it piece by piece. `--name mama-put-mysql` gives the container a name you can say. `-d` runs it in the background. `MYSQL_ROOT_PASSWORD` sets the password for the superuser named `root`; it is a password for your laptop container, not a secret you reuse anywhere real, and the image only applies it on the first start against an empty data directory — changing the flag later does not change a password already stored in the volume. `MYSQL_DATABASE=mama_put` tells the image to create one extra database called `mama_put` on first start. `-p 3307:3306` publishes the container's port 3306 as port 3307 on your machine, so a scratch server on the same laptop never collides with it. The volume `mama-put-mysql-data` keeps the data files outside the container, so stopping the container does not throw the database away. `mysql:8` is the pinned image for this subject, labelled unverified until the first live run.

On Windows, macOS and Linux the command is the same, because Docker absorbs the operating system differences. If you would rather install MySQL natively, use your operating system's package manager and then run the same proof queries below against port 3306; the SQL lessons do not care which way the server arrived. The reference's native recipe is one line each: install the server package, enable the service, and run `mysql_secure_installation` to set a root password and remove test setup. A native install talks over a local socket as well as a port, which is why its first login is often just `sudo mysql` with no password prompt at all.

Give a fresh container a few seconds: it initialises its data directory before it accepts connections, and a connection attempted in that window fails for a boring reason. Wait until the server answers a ping from inside the container, then connect:

```sh
docker exec mama-put-mysql mysqladmin -u root -p ping
docker exec -it mama-put-mysql mysql -u root -p mama_put
```

The exact readiness wording is machine-shaped and queued for the live run; the discipline is not: do not debug SQL against a server that has not finished starting.

## Step 2: connect and prove who answered
<!-- bite: 017f652c-7292-4cce-9ee1-f2431f0ce2f1 -->

**Predict first:** you expect a `mysql>` prompt, no error, and an empty database. Now prove it with three questions:

```sql
SELECT VERSION();
SELECT DATABASE(), CURRENT_USER();
SHOW DATABASES;
```

`VERSION()` is the server's own answer and the only version statement worth trusting: the lesson should begin with the 8 line the pin names. `DATABASE()` answers the database the connection opened, `mama_put` here. `CURRENT_USER()` answers the authenticated account in `'user'@'host'` form; what you must be able to read off it is the user part, `root` on the lesson container, because the host part depends on whether you arrived by socket or by port and is not asserted in this subject. `SHOW DATABASES` lists what the server holds, project database first to check by eye.

If `VERSION()` does not begin with 8, you are talking to a different server than the one the command started, which is exactly the quiet mismatch worked example 2 teaches you to catch.

## Step 3: look around with the client
<!-- bite: 9d3c7786-cbf5-422e-aff4-55aed3a21400 -->

Five statements cover most of this subject's exploring. `SHOW DATABASES` lists databases; `SHOW TABLES` lists tables in the current database; `DESCRIBE dishes` describes one table — columns, types, keys and defaults; `SHOW CREATE TABLE dishes` prints the full definition the server stored, which matters in [[databases/engines/mysql/02-modelling-the-data|lesson 02]] when you check what was actually created; and `SHOW PROCESSLIST` lists who is connected and what they are running, which [[databases/engines/mysql/09-operating-it|lesson 09]] lives in.

One client habit to learn now: end a wide query with `\G` instead of a semicolon and the `mysql` client prints one column per line, which saves your neck on long rows. It is the client formatting the reply, not SQL reaching the server. Sending a query to a file instead is the same client with flags: `-e` runs one statement and exits, `--vertical` forces the one-column-per-line shape, and input redirection feeds a whole script file to a named database. To stop the server without deleting anything: `docker stop mama-put-mysql`. To start it again: `docker start mama-put-mysql`. To remove it entirely, including thinking about the volume: `docker rm mama-put-mysql`, and only then, when you mean it, `docker volume rm mama-put-mysql-data`.

## Step 4: make the app user
<!-- bite: dc1f3353-c9f9-4e54-bcae-232eb2a6ebd7 -->

Root is for setup. The backend app in [[databases/engines/mysql/10-from-a-backend-1|lesson 10]] will connect as its own account holding only the privileges the app needs, and the evening reporter a read-only one. Create both now, in SQL, on the lesson server:

```sql
CREATE USER 'mama_app'@'%' IDENTIFIED BY 'apppassword';
GRANT SELECT, INSERT, UPDATE, DELETE ON mama_put.* TO 'mama_app'@'%';
CREATE USER 'reporter'@'%' IDENTIFIED BY 'apppassword';
GRANT SELECT ON mama_put.* TO 'reporter'@'%';
SHOW GRANTS FOR 'mama_app'@'%';
```

Three habits hide in those lines. The host part `'%'` means any host; on this laptop container that is the simple choice, and on a real network you narrow it to the subnet or host the app actually connects from, because `'user'@'host'` is the identity the server authenticates. The grant names a database pattern, `mama_put.*`, rather than the whole server, so the app user cannot touch any other database the server might one day hold. And `SHOW GRANTS` is the proof: never trust that a grant landed, read it back. The passwords here are laptop-container stand-ins; real ones live in the environment, never in code, which [[databases/engines/mysql/10-from-a-backend-1|lesson 10]] spells out.

## Worked example 1: what a fresh server lists
<!-- bite: 80a6bdb6-142b-4f09-9413-fda942637da9 -->

**Formula.** A fresh container created with a project database holds the project database plus the system databases the server always creates, so the modelled list count is a checkable sum: system databases plus the one project database.

**Knowns:** the model expects four system databases — the metadata schema, the account database, the instrumentation schema and the convenience views schema — plus `mama_put`.

**Want:** the modelled row count of `SHOW DATABASES` $= ?$

## Worked example 1 continued: what a fresh server lists
<!-- bite: d7d1b116-a23a-47a6-9142-1e9b52bfb2ee -->

**Put in the values:**

```text
4 system databases in the model
+ 1 project database (mama_put)
= 5 rows listed in the model
```

The model expects **5 names**: `information_schema`, `mama_put`, `mysql`, `performance_schema` and `sys`. This is a count asserted in the diagram script from the modelled list, not output observed from a server; your first live `SHOW DATABASES` is the check, and a stock server that adds or renames a system schema changes the count without changing the lesson. If `mama_put` is missing from your list, the container did not initialise the way the command intended, and no later lesson will work until it does.

![A fresh server lists five databases in the model: one project database and four system databases.](images/my-01-fresh-databases.svg)

## Worked example 2: the port door, read in the right direction
<!-- bite: b0cd813b-1081-4c80-a045-643c04147520 -->

**Formula.** The publish pair reads host port first, container port second: `-p` publishes the container's listening port on the host. The container always listens on 3306 in this subject.

**Knowns:** the lesson command publishes host port 3307 to container port 3306.

**Want:** the port inside the container, and the host-minus-container difference $= ?$

## Worked example 2 continued: the port door, read in the right direction
<!-- bite: 9a29bfff-f18f-426f-9de8-0eb320a70177 -->

**Put in the values:** inside the container the server listens on $\mathbf{3306}$. On your machine you dial $\mathbf{3307}$, and the difference is $3307 - 3306 = \mathbf{1}$. Read a pair backwards and every connection test fails for a reason that looks like a server problem but is arithmetic: you dialled the container's port on the host, where nothing is listening. The path from `docker run` to a first answer is the picture: start, listen on 3306 inside, forward from 3307 outside, connect, answer.

![The path from docker run to a first answer: start the container, connect with the mysql client, and get a reply.](images/my-01-connect-path.svg)

## Worked example 3: where am I, in three questions
<!-- bite: fb61c461-617f-4bf2-b3f0-3b04d47cece6 -->

**Formula.** Identity is three independent answers: which server version answered, which database the connection opened, and which user it authenticated as.

**Knowns:** you connected with database `mama_put` as user `root` on the pinned `mysql:8` image. The model expects `mama_put`, user part `root`, and a version beginning with the 8 line.

**Want:** `DATABASE()` $= ?$, the `CURRENT_USER()` user part $= ?$, and the `VERSION()` shape $= ?$

## Worked example 3 continued: where am I, in three questions
<!-- bite: 241d5560-7c31-4bab-b841-e37ac8895e61 -->

**Put in the values:** first answer $\mathbf{mama\_put}$, by the substitution that the connection named `mama_put`. Second answer the user part $\mathbf{root}$, by the same substitution for the user you connected as; the host part follows how you arrived and is not asserted. Third, `VERSION()` should begin with $\mathbf{8.}$, the pinned line. Run this trio whenever a result surprises you: half of all beginner mysteries in this subject turn out to be a perfectly good query answered by a different database, user or server version than the one on the screen. These three answers are modelled expectations, and your live run either matches them or teaches you something real about your setup.

![The three identity answers side by side: database mama_put, user part root, and a version beginning with 8.](images/my-01-where-am-i.svg)

## Worked example 4: the least-privilege count
<!-- bite: 8c899414-0c8f-4642-a2ab-efbd163f2eea -->

**Formula.** A grant's cost is its privilege list: count the privileges named for the database pattern, and compare against the read-only shape.

**Knowns:** the app user is granted SELECT, INSERT, UPDATE and DELETE on `mama_put.*`. The reporter is granted SELECT only on the same pattern.

**Want:** the app user's privilege count, and the reporter's $= ?$

## Worked example 4 continued: the least-privilege count
<!-- bite: 95de17e8-7a24-455a-ac42-7283a64a6be0 -->

**Put in the values:**

- App user privileges: $\mathbf{4}$, namely SELECT, INSERT, UPDATE, DELETE.
- Reporter privileges: $\mathbf{1}$, namely SELECT.
- Root, by contrast, holds the server-wide set and is kept for setup only.

The count is the discipline: the app can do its four everyday jobs on one project database and nothing else, so a leaked app password cannot drop another database or create accounts. `SHOW GRANTS FOR` reading back exactly those four is the modelled expectation your live run must confirm.

![Three users and their privilege shapes: root for setup, the app user with four privileges, and the reporter with one.](images/my-01-least-privilege.svg)

## Common pitfalls
<!-- bite: 39e4110f-ed49-4dc2-add0-0c192a56450e -->

1. **Connecting to the wrong server.** A leftover container or a system install on the default port answers first. Check `DATABASE()`, `CURRENT_USER()` and `VERSION()` before trusting any result.
2. **Retyping the root password flag and expecting a change.** The image applies the environment password only when it initialises an empty data directory. A volume that already holds a database keeps its old credentials.
3. **Forgetting the volume, then deleting the container.** Without `-v`, the database lives and dies with the container. The lesson command mounts a named volume on purpose.
4. **Debugging SQL against a server that is still starting.** A fresh container initialises before it serves. Wait for the ping, then connect.
5. **Assuming the image tag you typed is the version that answered.** Only `VERSION()` tells you. This subject labels every unverified shape for exactly that reason.
6. **Running the app as root.** Root-shaped credentials in application code turn any app bug into a server-wide one. The app user of step 4 is the pattern [[databases/engines/mysql/10-from-a-backend-1|lesson 10]] uses.

## Limits: where this setup bends
<!-- bite: cabb01ff-3f8b-48a7-a5de-497a4f32f9ce -->

- **A laptop container is not a production setup.** No high availability, no automated backups, no encryption between client and server. [[databases/engines/mysql/07-replication-and-scaling|Lesson 07]] to [[databases/engines/mysql/09-operating-it|lesson 09]] name what production adds.
- **One published host port means one server at a time on that port.** Use a different host port per scratch server.
- **The volume keeps data, and keeps mistakes.** Stopping the container preserves everything, including a table you dropped by accident. Backups are [[databases/engines/mysql/08-backups-and-recovery|lesson 08]], not the volume.
- **Everything here is written-not-run.** The counts in the worked examples are asserted models; the words your server actually prints are queued for the first live run on `mysql:8`.

## Check your understanding
<!-- bite: 32a7a81c-ec89-423c-aad6-4fde0d35939c -->

Try each one before you open the answer.

1. <!-- q: mcq id="a331e3b1" -->
   You run the lesson command with `mysql:8`, connect, and `VERSION()` begins with a 5 line. What is the likeliest story?

   - [ ] MySQL 8 reports itself as 5 for compatibility
   - [x] You connected to a different, older server than the one the command started
   - [ ] The client lowers the version number by three
   - [ ] The image tag is only a suggestion the server ignores

   <details><summary>Answer</summary>

   The connection reached an older server. The tag chooses the image; `VERSION()` answers from whatever accepted the connection. Fix the container and reconnect before trusting results.
   </details>

2. <!-- q: open id="07d3df2d" -->
   Why does the lesson command publish host port 3307 instead of 3306?

   <details><summary>Answer</summary>

   Model answer: so this server can coexist with anything else already using 3306 on the laptop, such as a system install or an older scratch container. The container still listens on 3306 inside; only the host-side door changes.
   </details>

3. <!-- q: mcq id="42a6c88c" -->
   Which statement is handled by the `mysql` client itself and never reaches the server as SQL?

   - [ ] `SELECT DATABASE();`
   - [ ] `SHOW TABLES;`
   - [x] A query ended with `\G` for vertical display
   - [ ] `CREATE USER 'reporter'@'%';`

   <details><summary>Answer</summary>

   The `\G` ending is the client reformatting the reply one column per line. The other three are statements sent to the server.
   </details>

4. <!-- q: open id="893c4e7c" -->
   You stop the container with `docker stop mama-put-mysql` and start it a week later, with the lesson command's volume. What happens to the `mama_put` data, and why?

   <details><summary>Answer</summary>

   Model answer: it is still there, because the lesson command stored the data directory in the named volume, which survives the container stopping and even being removed. Stopping only stops the program.
   </details>

5. <!-- q: mcq id="1068eb4c" -->
   Which user should the backend app connect as in this subject?

   - [ ] `root`, because it always works
   - [ ] The reporter, because read-only is safest for writes too
   - [x] `mama_app`, holding SELECT, INSERT, UPDATE and DELETE on `mama_put.*` only
   - [ ] Whoever happens to be logged in at the terminal

   <details><summary>Answer</summary>

   The app user. Its four privileges on one database pattern are the whole job, and a leak there cannot reach other databases or account tables.
   </details>

## Check your understanding: worked problems
<!-- bite: b52837ba-fbf4-40a3-9d45-aae2d2eb7ad3 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="c467d98d" answer="5" -->
   In the model, a fresh server lists four system databases plus the project database. How many names does `SHOW DATABASES` list?

   <details><summary>Answer</summary>

   5 names, as in worked example 1. One extra database created by hand would make the live list one longer, 6 in that case.
   </details>

2. <!-- q: exact id="3fbe4c44" answer="3306" -->
   Your command publishes `-p 3307:3306`. Which port does the server listen on inside the container?

   <details><summary>Answer</summary>

   3306. The left number is the host door, the right number is the container's own listening port.
   </details>

3. <!-- q: exact id="86635451" answer="1" -->
   The reporter account holds SELECT only. How many privileges does `SHOW GRANTS` list for it in the model?

   <details><summary>Answer</summary>

   1 privilege, SELECT on the project pattern, as in worked example 4.
   </details>

4. <!-- q: open id="e57affaa" -->
   Write the two statements that prove which database and user a connection belongs to, and the version shape the lesson expects.

   <details><summary>Answer</summary>

   Model answer: `SELECT DATABASE(), CURRENT_USER();` for database and user, and `SELECT VERSION();` which should begin with the 8 line of the pinned image, as in worked example 3.
   </details>

## Practice: prove your own connection
<!-- bite: f116aa8b-0d38-43ee-bd65-5aea0540bc88 -->

1. Start the container with the lesson command, using `mysql:8`, and wait for the ping to answer.
2. Connect and run `SELECT VERSION();`, `SELECT DATABASE(), CURRENT_USER();`, `SHOW DATABASES;` and `SHOW TABLES;`.
3. Run the step 4 account statements and read both back with `SHOW GRANTS`.
4. Stop the container, start it again, reconnect, and confirm `mama_put` still exists in `SHOW DATABASES` and the app user still exists.

**Done when** your version line begins with the 8 line, your database answer is `mama_put`, your first `SHOW DATABASES` lists the project database among the system ones, and the restarted connection still finds `mama_put`.

## Before moving on
<!-- bite: 31fcb39f-2613-42ca-8ac5-c8659731eab2 -->

You are ready for the next note when you can, without looking:

- start the pinned container and reconnect to it;
- prove database, user and version in three statements;
- explain why the volume matters more than the container.

**Recap:** MySQL runs as a server, usually in a container here, pinned to `mysql:8` in the commands. The `mysql` client connects, `\G` vertical display is the client's own, and `VERSION()` plus the identity pair tell you the truth about who answered. This subject is written-not-run: no MySQL image was available locally, so every quoted shape is a labelled model awaiting its first live run.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]].

**Next:** [[databases/engines/mysql/02-modelling-the-data|02 — Modelling the Data]]. The empty database gets its tables, types, and the rules the server itself will enforce.

## Related
<!-- bite: 2a53ab33-996c-4d48-83c3-ba75afa4b35a -->

- Theory counterpart: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]].
- The PostgreSQL counterpart [[databases/engines/postgresql/01-installing-postgresql-and-connecting|01 — Installing PostgreSQL and Connecting]] starts the same project database on the other engine.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: 396fa8fa-0670-4691-acb0-7ef110ae0bc7 -->

**Level:** Beginner. Part of the MySQL subject, after [[databases/03-your-first-sql-1|Your First SQL Queries]] in the databases subject. Covers starting the pinned `mysql:8` container with a persistent volume, connecting with the `mysql` client, proving database, user and version, and creating least-privilege accounts. Written-not-run throughout: no MySQL or MariaDB image existed locally and none was pulled, so the fresh database list (5 in the model), the identity answers and the grant counts are asserted models from `scripts/diagrams/db_engines_mysql.py`, and the readiness wording and exact client output on your `mysql:8` container are yours to confirm with the same proof statements. Folds sections 2 and 3 of the former MySQL reference page into lesson form, with the account pattern from its sections 13.1 and 13.5.
