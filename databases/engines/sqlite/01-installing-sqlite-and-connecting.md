---
id: 6fb5cea7-5bbf-4b42-bd3f-446dd229b399
---

# Installing SQLite and Connecting

**Installing SQLite is mostly noticing there is nothing to install: SQLite is a library linked into your program, not a server process, so your program or Python carries the whole database engine with it.**

## Before you start
<!-- bite: 92675826-4fbb-451e-953a-f1af4554abf0 -->

You need:

- a terminal you can type commands into;
- Python 3 with its standard library, because this subject runs its scratch server through Python's built-in `sqlite3` module;
- the theory counterpart first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files. This subject teaches what SQLite does with that idea, and links back instead of repeating it.

You do not need a programming language beyond the small Python snippets shown here, and you do not need to install anything.

**After this lesson you will be able to:**
1. say honestly that there is nothing to install here, and which SQLite answered you;
2. open a file database and an in-memory database and prove where each one lives;
3. read the first pragma answers every later lesson relies on;
4. name which shell commands you ran and which you only read, because the `sqlite3` shell was absent on the author's machine.

**How to study it:** type every snippet yourself. Before each result, predict what it will show, then check. This lesson opens the subject: everything later stands on this connection being honest.

## What installing SQLite is
<!-- bite: 96c96cd6-9875-40b1-8d67-27c6ae598a58 -->

SQLite is a library inside your program rather than a server on a port, so how do you prove which version answered, and know whether your data went to a file or vanished with memory? There is no container to start, no port to publish and no password to set. The database itself is one ordinary file on disk, or a memory-only database that exists only while a connection is open. SQL here is structured query language, the same language every engine subject in this vault uses; what differs is where the engine lives.

This subject's scratch runs used Python's standard-library `sqlite3` module, present on every machine that has Python, linked against library version 3.51.2. The lessons pin the current 3.4x line honestly (say "the `sqlite3` in Python, current 3.4x line") rather than a marketing version nobody ran. The separate `sqlite3` command-line shell, the program a terminal user would normally chat with, was not installed on the machine where these lessons were checked. Shell-only commands below are labelled as such; their Python equivalents were run and their answers are what's quoted.

## Think of it like this
<!-- bite: 10352df5-8250-46d3-bc89-0dea7cd30a56 -->

Think of the database as a notebook that lives inside the counter drawer of the shop you are already standing in, rather than in a separate building you must visit. The notebook is complete: it holds the menu, the orders, and the rules for writing in it. Opening the drawer is connecting; the notebook does not exist anywhere else.

**Where the picture stops working.** A notebook is seen by whoever opens the drawer. A SQLite file can be opened by several programs at once, and SQLite coordinates them with file locks, which [[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]] teaches. And a notebook on paper starts blank every morning; the in-memory database really is blank on every new connection, while the file notebook keeps yesterday's writing.

## 1. Why this lesson exists
<!-- bite: 6d558b5a-dfda-43c4-b20a-22bbd0d0e190 -->

Every later lesson in this subject runs SQL against a real file. If the connection is quietly talking to memory instead of the file, every result after it is a guess that evaporates. There is also an honesty trap unique to this engine: the version that answered is the library linked into your program, so the same SQL can run on two different SQLite versions on one machine, one in Python and one in the shell. The proof statements in step 2 exist to catch exactly that.

## Terms used in this lesson
<!-- bite: 01583937-df75-4df4-8cc8-6072eb3843c3 -->

1. **Library**: This is the SQLite engine as code linked into a host program such as Python or your backend. It answers SQL without any network hop.
2. **Embedded**: This describes a database engine that runs inside the application process instead of as a separate server. SQLite is embedded.
3. **File database**: This is a database stored in one file on disk, named when the connection opens, for example `mama_put.db`. It persists across connections.
4. **In-memory database**: This is a database kept only in RAM, opened with the special name `:memory:`. It is empty on every new connection and disappears when the last connection closes.
5. **Pragma**: This is a SQLite setting or report read with `PRAGMA name`, such as `PRAGMA page_size`. Some pragmas are stored in the file, many are per-connection, and [[databases/engines/sqlite/09-operating-it|lesson 09]] separates the two kinds.
6. **Shell**: This is the separate `sqlite3` command-line program. Its dot-commands, such as `.tables`, are instructions to the shell itself, not SQL. It was absent on the author's machine, so this subject labels shell-only steps instead of pretending to run them.

## Step 1: there is nothing to start
<!-- bite: 44392c86-ef0b-4aff-9ba1-2e352592f3a7 -->

For the PostgreSQL subject you started a container. Here you start nothing:

```python
import sqlite3
con = sqlite3.connect("mama_put.db")
```

That opens the file database, creating it if absent. `:memory:` instead opens a throwaway:

```python
con = sqlite3.connect(":memory:")
```

On a machine that has the `sqlite3` shell installed, the terminal equivalent is `sqlite3 mama_put.db`, then `.quit` to leave. Treat that shell form as labelled-but-not-run in this subject: the author's machine had no such program (`which sqlite3` found nothing), so every shell-shaped teaching point below is paired with the Python equivalent that was actually run. The SQL answers are the same either way; only the dot-commands and display modes belong to the shell.

## Step 2: connect and prove who answered
<!-- bite: 6619f76f-14fb-497e-ad1b-71745efa3f91 -->

**Predict first:** you expect no error, a version answer in the 3.4x line, and a database list naming either a file path or nothing. Now prove it:

```python
con = sqlite3.connect("mama_put.db")
print(con.execute("SELECT sqlite_version()").fetchone())
print(con.execute("SELECT 1+1").fetchone())
print(con.execute("PRAGMA database_list").fetchall())
```

On the author's scratch run the library answered version 3.51.2, the sum answered 2, and `database_list` named the file that was opened. Those three answers are the habit to keep: version, a trivial known result, and where the main database actually lives. If the version line surprises you, the library linked into your program is a different one than you assumed, which is exactly the mismatch step 2 exists to catch before lesson work builds on it.

## Step 3: the pragmas and shell words you will live in
<!-- bite: e2e631d5-9549-459b-97f4-044062a6628d -->

Four pragma answers recur all subject:

- `PRAGMA journal_mode` answers `delete` on a fresh file (the rollback journal mode; [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]) and `memory` on an in-memory database;
- `PRAGMA page_size` answers 4096 on scratch: the bytes in one database page;
- `PRAGMA encoding` answers `UTF-8`;
- `PRAGMA foreign_keys` answers 0 on a fresh connection: foreign keys are off until you turn them on, [[databases/engines/sqlite/02-modelling-the-data|lesson 02]]'s favourite trap.

In the shell, the everyday words are `.tables` (list tables), `.schema dishes` (show one table's declaration), `.mode column` and `.headers on` (prettier display), and `.quit`. All four are shell-only: this subject was checked without the shell, so where a lesson quotes a shell command it says so, and the equivalent Python is the `sqlite_schema` table plus ordinary row printing. Meta-commands in the shell, like pragmas here, are never SQL sent to the engine.

## Worked example 1: the version that actually answered
<!-- bite: 3f08572b-081f-4178-a46e-0548d03ffc56 -->

**Formula.** The library reports itself: $\text{sqlite\_version}()$ returns the version string of the linked engine, and $1+1$ returns $2$ on every version.

**Knowns:** the scratch run used Python's standard-library module. Its `sqlite3.sqlite_version` attribute and the SQL function agreed.

**Want:** the version answer and the sum $= ?$

## Worked example 1 continued: the version that actually answered
<!-- bite: c43829e8-96ef-4dff-9452-24513aa21bb5 -->

**Put in the values:** the scratch answers were:

```text
SELECT sqlite_version()  ->  3.51.2
SELECT 1+1               ->  2
```

The sum line is $\mathbf{2}$ everywhere. The version line is $\mathbf{3.51.2}$ on the author's machine and your own 3.4x-line answer on yours; both can be correct at once. This split, portable answers versus machine-shaped versions, is why the subject pins "the `sqlite3` in Python, current 3.4x line" and labels every quoted output with the version that produced it. Version-specific pragma defaults are queued for live confirmation rather than guessed (see the subject's live-run list).

![The library answers its own version 3.51.2 on scratch while the sum returns 2 everywhere.](images/sq-01-version.svg)

## Worked example 2: three rows, two very different lifetimes
<!-- bite: 52a05c1a-f12b-4d3b-bf19-cb82c379c806 -->

**Formula.** Rows in a file persist across connections; rows in `:memory:` persist only inside the connection that made them: $\text{rows after reopen} = 3$ for the file and an error for memory.

**Knowns:** insert three rows into a scratch table `t` in each kind of database, then close and reopen.

**Want:** the row count each reopen reports $= ?$

## Worked example 2 continued: three rows, two very different lifetimes
<!-- bite: 234b76f8-1ce4-4917-a82e-62d1a5512907 -->

**Put in the values:** in memory, the count inside the connection is $3$, and a brand-new `:memory:` connection answers `no such table: t`, because nothing was ever written to disk. In the file, closing and reopening still counts $\mathbf{3}$, and `PRAGMA page_count` reads $2$, so the file occupies $2 \times 4096 = \mathbf{8192}$ bytes, exactly its size on disk. The lesson's Mama Put databases are files from here on; `:memory:` appears only where a throwaway probe is the point, as in [[databases/engines/sqlite/02-modelling-the-data|lesson 02]]'s affinity table.

![Three rows survive reopening in a file database but vanish with a fresh in-memory connection.](images/sq-01-memory-file.svg)

## Worked example 3: where does the main database live?
<!-- bite: b8de490c-1ecc-449d-89d5-f414beec5bb8 -->

**Formula.** `PRAGMA database_list` returns one row per attached database with its file name: the `main` row carries the path you opened, or an empty name for `:memory:`.

**Knowns:** scratch opened `:memory:` first, then a file whose path was printed in full.

**Want:** the `main` entry for each open $= ?$

## Worked example 3 continued: where does the main database live?
<!-- bite: 6252277f-8fe8-4ae1-9f56-708d326ec415 -->

**Put in the values:** the memory connection answered `(0, 'main', '')`: sequence 0, name `main`, empty file name. The file connection answered `(0, 'main', '/path/to/db.sqlite')` with the real path filled in. Run this pair whenever a result surprises you: a shadow database in memory while you believed you were reading the file is this engine's version of connecting to the wrong server, and `database_list` catches it in one statement.

![The database list names the file path for a file database and leaves it empty for an in-memory one.](images/sq-01-database-list.svg)

## Worked example 4: the first four pragma answers
<!-- bite: 5770ded1-dd66-4f84-91b0-db7f7f283745 -->

**Formula.** A fresh file opens with ledger defaults: journal mode, page size, encoding and the foreign-key switch are each one `PRAGMA` away.

**Knowns:** scratch opened a brand-new file database and read the four pragmas before changing anything.

**Want:** the four answers $= ?$

## Worked example 4 continued: the first four pragma answers
<!-- bite: e6310e0b-660d-45e7-8463-8172c4e90103 -->

**Put in the values:**

```text
PRAGMA journal_mode    ->  delete
PRAGMA page_size       ->  4096
PRAGMA encoding        ->  UTF-8
PRAGMA foreign_keys    ->  0
```

The last line matters most. Foreign keys being off by default is a per-connection choice SQLite makes, and [[databases/engines/sqlite/02-modelling-the-data|lesson 02]] shows a bad foreign key being accepted on a fresh connection and refused once the pragma is on. The other three answers are the file's factory shape: [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]] reads pages and journals against them, and [[databases/engines/sqlite/09-operating-it|lesson 09]] separates the pragmas stored in the file from the per-connection ones like this switch. Your own fresh file should reproduce all four; if `journal_mode` answers `wal`, someone already switched that file, which is [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]'s doing.

![A fresh file reports delete journal mode, 4096-byte pages, UTF-8 encoding, and foreign keys off.](images/sq-01-pragma-ledger.svg)

## Common pitfalls
<!-- bite: f13dd32e-15c6-4948-9247-2482c2b428ad -->

1. **Installing a server that does not exist.** There is no daemon, port or container to start. If you find yourself configuring networking, you are solving a PostgreSQL-shaped problem SQLite never asked for.
2. **Believing `:memory:` data survived.** A closed in-memory database is gone. Count 3 inside the connection, then `no such table` on the next one, taught in worked example 2.
3. **Quoting a marketing version you never ran.** State the version your library answered, here 3.51.2 on scratch inside the current 3.4x line; version-shaped defaults are queued live, not invented.
4. **Sending shell dot-commands to the engine.** `.tables` belongs to the `sqlite3` shell, which was absent here. In Python, read `sqlite_schema` instead; the SQL is portable, the dots are furniture.
5. **Forgetting that the version is the host program's.** Python's module and a shell binary on one machine can link different libraries. `sqlite_version()` tells you which one you are actually talking to.
6. **Assuming foreign keys police a fresh connection.** They answer 0 until turned on. [[databases/engines/sqlite/02-modelling-the-data|Lesson 02]] turns them on and shows the refusal.

## Limits: where this setup bends
<!-- bite: 4d2069d4-5121-4b80-825f-8f668c1c8023 -->

- **One file means one machine's disk.** A SQLite file is not shared over a network filesystem safely; [[databases/engines/sqlite/07-replication-and-scaling|lesson 07]] teaches the copying rules that replace replication here.
- **The shell is optional equipment.** Every lesson in this subject was checked through Python. If your machine has the shell, its dot-commands are a display convenience, never a different database.
- **Version honesty has a cost.** Statements checked on 3.51.2 might print differently on an older 3.4x library even when the meaning is identical. The subject quotes meanings and labels shapes.
- **No users, no passwords, no network.** File permissions are the only gate at this layer, which is why [[databases/engines/sqlite/09-operating-it|lesson 09]] treats the operating system account as part of the security story.

## Check your understanding
<!-- bite: e1473c1d-ffd3-46d3-894f-644aae313b3e -->

Try each one before you open the answer.

1. <!-- q: mcq id="03a1d1a7" -->
   You open a database with the special name `:memory:`, insert 3 rows, close the connection and reopen `:memory:`. What does counting the table give?

   - [ ] 3, because the file was updated in place
   - [x] An error: no such table, because nothing was written to disk
   - [ ] 0, with an empty table waiting for you
   - [ ] 3, because the library caches it

   <details><summary>Answer</summary>

   An error. The in-memory database lives only inside its connection; a fresh one starts completely empty, as worked example 2 showed.
   </details>

2. <!-- q: open id="0f23ca62" -->
   Why is there no container command, port or password in this lesson's setup?

   <details><summary>Answer</summary>

   Model answer: SQLite is a library embedded in the host program, not a server process. Connecting is a function call that opens a file (or memory), so there is nothing listening on a network to configure.
   </details>

3. <!-- q: exact id="fb449d74" answer="2" -->
   With any connection open, `SELECT 1+1` returns what value?

   <details><summary>Answer</summary>

   2. The result is portable across versions and machines; only the reported library version varies, as in worked example 1.
   </details>

4. <!-- q: mcq id="478cd2d5" -->
   Which of these is handled by the `sqlite3` shell itself and never reaches the engine?

   - [ ] `SELECT sqlite_version();`
   - [ ] `PRAGMA page_size;`
   - [x] `.tables`
   - [ ] `CREATE TABLE t(x);`

   <details><summary>Answer</summary>

   `.tables` is a shell dot-command. The authoring machine had no shell installed, so this subject runs the equivalent `sqlite_schema` queries in Python and labels dot-commands as shell-only wherever they are taught.
   </details>

5. <!-- q: open id="7fc3d4c5" -->
   `PRAGMA database_list` on your file connection shows an empty file name for `main`. What is the likeliest story?

   <details><summary>Answer</summary>

   Model answer: you opened `:memory:` (or never opened the file you intended), because the `main` row carries the opened path for a file database and an empty name for memory, as in worked example 3.
   </details>

## Check your understanding: worked problems
<!-- bite: 59f18d07-840d-4c89-b26f-9c85cf3c0917 -->

Fresh files, same methods as the worked examples.

1. <!-- q: exact id="a17d7071" answer="8192" accept="8,192" -->
   A fresh file database holds one small table. `PRAGMA page_count` reads 2 and `page_size` reads 4096. How many bytes should the file occupy?

   <details><summary>Answer</summary>

   8192, by $2 \times 4096$, the worked example 2 arithmetic. One page holds the schema root, the other the table root.
   </details>

2. <!-- q: exact id="49e47515" answer="3" -->
   The version string your library answers is split at its dots. How many numeric parts does it have, as in 3.51.2?

   <details><summary>Answer</summary>

   3: a major part, a minor part and a patch part. The scratch run's 51 is the middle part of its 3.51.2.
   </details>

3. <!-- q: open id="cac9314a" -->
   Write the Python that opens `mama_put.db` as a file database, and say what opening `:memory:` instead would change.

   <details><summary>Answer</summary>

   Model answer: `sqlite3.connect("mama_put.db")` opens the persistent file; `sqlite3.connect(":memory:")` opens a RAM-only database that starts empty on every connection and is gone when the connection closes.
   </details>

4. <!-- q: open id="3b5d5d10" -->
   Your shell is installed and `.tables` lists nothing, while Python on the same file counts 3 rows in a table. Name the two honest explanations to check first.

   <details><summary>Answer</summary>

   Model answer: the shell may be talking to a different file (check its path), or the table was created in a `:memory:` or otherwise different database than the file you think is open. `PRAGMA database_list` settles which file each connection actually opened.
   </details>

## Practice: prove your own connection
<!-- bite: 7bb344ff-e5c4-40f2-8302-c707d1564337 -->

1. Open `:memory:`, create table `t`, insert 3 rows, count them, close, reopen `:memory:` and count again.
2. Open a file database, repeat, close, reopen the file and confirm the count is still 3.
3. Run `SELECT sqlite_version();`, `SELECT 1+1;`, `PRAGMA database_list;` and the four ledger pragmas from step 3.
4. If your machine has the `sqlite3` shell, open the same file with it, run `.tables` and `.schema t`, and note anything the Python run did not show you.

**Done when** your memory count errors on reopen, your file count still reads 3, your version answers in the 3.4x line, and `database_list` names the file you intended.

## Before moving on
<!-- bite: 276634c3-72d3-4106-adb5-e601b276dd99 -->

You are ready for the next note when you can, without looking:

- explain why there is no server to start and where the file lives;
- prove version, known sum and database location in three statements;
- say which commands were the shell's and which were the engine's.

**Recap:** SQLite is a library in your program, version 3.51.2 on the author's scratch Python inside the current 3.4x line, with no server, port or container. A file database persists (2 pages, 8192 bytes for one small table on scratch); `:memory:` dies with its connection. `database_list` and the ledger pragmas tell you the truth about who answered, and shell dot-commands are labelled shell-only because the author's machine had no shell to run them on.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]].

**Next:** [[databases/engines/sqlite/02-modelling-the-data|02 — Modelling the Data]]. The empty file gets its tables, type affinities and `STRICT` refusals.

## Related
<!-- bite: bbaa56de-2de4-44ca-9018-7d049a35ebaf -->

- Theory counterpart: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]].
- Lookup: [[databases/sql-reference|SQL reference]] for statement shapes used all subject.

## About this lesson
<!-- bite: 3c2fd234-6ca7-4cc0-9ccb-2b2922a1c8d4 -->

**Level:** Beginner. Part of the SQLite subject, after [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] in the databases subject. Covers opening file and in-memory databases through Python's standard-library `sqlite3` module, proving the linked library version (3.51.2 on scratch), the first pragma ledger, and the shell-versus-Python honesty split. Every quoted answer was run on scratch: the version probe, the 3-row memory-versus-file lifetimes, the `database_list` entries, the 8192-byte two-page file, and the four fresh-file pragmas. The `sqlite3` command-line shell was not installed on the authoring machine (`which sqlite3` finds nothing), so dot-commands such as `.tables` are taught as labelled shell-only forms with Python equivalents run instead; shell display modes and version-specific pragma defaults on the current 3.4x line are queued for live confirmation.
