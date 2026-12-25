---
id: 3698327c-d8a6-4cc2-bf88-b96257db99d0
---

# Operating It

**Operating MySQL is keeping four budgets — connections, memory, locks and time — inside limits you chose while the server is quiet, instead of discovering the limits it kept for you.**

## Before you start
<!-- bite: 13cda006-f719-4f92-89b2-6e36af248557 -->

You need:

- the replicated, recoverable server from [[databases/engines/mysql/08-backups-and-recovery|08 — Backups and Recovery]], with its binary log chain understood;
- the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for operating as a discipline rather than a rescue habit. This lesson teaches MySQL's own instruments: variables, process lists, the performance schema and the slow log.

**After this lesson you will be able to:**
1. read the settings that budget connections, memory and waits, and say which scope a change belongs to;
2. spend a connection budget copy by copy before the server spends it for you;
3. name a lock holder from one processlist reading instead of guessing;
4. rank queries by total time served, not by their worst single run.

**How to study it:** read each instrument before trusting its lesson. This subject was written without a MySQL server, so every figure below is a stated model — textbook defaults, stated rates, a modelled blocker — and the instruments' live readings on your server are queued for the first run.

## What operating MySQL is
<!-- bite: 4a6fc396-e150-4952-a7e7-d879359d7816 -->

A MySQL server fails in budgets and queues long before it fails in code, so how do you read its settings ledger, blame a blocker, and rank queries by the time they actually cost? The instruments are the variables ledger (`SHOW VARIABLES`, the `@@` spelling inside SQL), the session list (`SHOW PROCESSLIST` and its performance-schema counterpart), the engine status sections, and two ranked histories: the slow query log for individual slow runs and the performance schema's digest table for aggregate cost. Every later decision in this subject — pool sizes in [[databases/engines/mysql/10-from-a-backend-1|lesson 10]], retention in [[databases/engines/mysql/08-backups-and-recovery|lesson 08]], buffer sizing here — is spent from one of these four budgets.

## Think of it like this
<!-- bite: a9e35bbe-44bd-4bc2-83e0-476dca16d39a -->

Think of the server as Mama's kitchen on a Friday rush. Connections are seats at the counter: a fixed number, and a queue forms the moment they fill. Memory is counter space: the buffer pool is where tonight's dishes live within reach. Locks are hands on plates. Time is the queue of tickets still cooking. Operating is walking the room reading all four at once, not staring at whichever customer is shouting loudest.

**Where the picture stops working.** Seats in a kitchen do not hold transactions hostage, and counter space does not flush its order book to disk each commit. In MySQL a single idle pooled connection can hold a snapshot hostage for hours, and a settings change in the wrong scope — session instead of global — quietly applies to nobody who needed it.

## Where we stopped
<!-- bite: 50a98d44-baf1-4f57-a73f-da3cdf6c51a4 -->

[[databases/engines/mysql/08-backups-and-recovery|Lesson 08]] ended with recovery shapes proven countable: dumps, physical copies, a replay stopped a minute early. Recovery promises rest on operating facts — the retention horizon, the connection budget that lets a restore drill connect at all, the slow queries nobody ranked. This lesson reads those facts off the instruments.

## Terms used in this lesson
<!-- bite: b4c04a19-0bc6-4584-b4b0-68ccf80fad19 -->

1. **Variable**: This is a server setting with a scope: session variables govern one connection, global variables govern new connections server-wide. `SET SESSION` and `SET GLOBAL` are different decisions, and confusing them is a rite of passage.
2. **Processlist**: This is the session list: who is connected, to which database, running what, for how long, in which state. `SHOW PROCESSLIST` and the performance schema's processlist table serve the same interrogation.
3. **Blocker**: This is the session holding a lock that other sessions are waiting on. Blame belongs to the holder, and Wednesday's incident is usually one long session, not many.
4. **Slow query log**: This is the log of individual statements exceeding `long_query_time`, the long_query threshold in seconds. It answers "what ran slowly just now", complementing the digest table's aggregate answer.
5. **Digest**: This is the performance schema's normalised statement shape, grouped so total time across all its executions can be ranked. Ranking by total, not mean, is worked example 4's whole point.

## 1. The settings ledger, in honest scopes
<!-- bite: 2cafe76c-0093-46e7-adc9-d70ad083100d -->

Read the ledger the way you will change it: `SHOW VARIABLES LIKE 'max_connections'` for the server view, `SELECT @@SESSION.sql_mode` inside SQL for yours, `SHOW GLOBAL VARIABLES` and `SHOW SESSION VARIABLES` when the scope itself is the question. The values this lesson models are the textbook 8-line defaults — `max_connections` at 151, the lock-wait timeout at 50 seconds, `wait_timeout` at 28800 seconds of idle before the server closes a connection — each queued for your `SHOW VARIABLES` to confirm, because a vendor distribution or a configuration file rewrites defaults without asking. The reference's configuration file lays the same ledger out as `[mysqld]` lines: buffer pool size, flush setting, packet ceiling, slow-log file and threshold, binary-log retention. Persistent configuration belongs in that file and a restart or reload discipline; runtime `SET GLOBAL` belongs to incidents and experiments, and vanishes on restart unless the file agrees.

Memory deserves the guideline labelled as one. On a dedicated database host the reference sizes `innodb_buffer_pool_size` at seventy to eighty percent of memory, leaving the rest to the operating system and connection overhead; worked example 4 turns that posture into whole gigabytes for a stated machine. It is a starting posture to verify against your working set and the pool statistics, never a measured optimum for your tables.

## 2. The connection budget, before it budgets you
<!-- bite: d83378f3-7076-40a9-ad2d-963abdd69902 -->

Every pooled connection is a server session with its own thread and buffers, so app copies multiply against `max_connections` whether anyone counts or not. The modelled arithmetic of worked example 2 — three app copies pooling ten, a worker ten, four admin sessions — uses 44 of the textbook 151, leaving 107 of headroom for migrations, restore drills and the next copy you swear you will not add. The discipline is to write the budget down with named spenders, keep headroom for the operator's own sessions, and treat pool wait in the application as a budget signal. [[databases/engines/mysql/10-from-a-backend-1|Lesson 10]] spends the same budget from the application's side and meets the idle-connection closing behaviour `wait_timeout` implies.

## 3. Blockers: blame the holder, in one reading
<!-- bite: 4215b9ee-e443-4cb5-9586-6f03536575d0 -->

`SHOW PROCESSLIST` lists sessions with their states; a session waiting on a lock says so, and the holder is the session whose transaction owns it. The performance schema's processlist and events tables answer the same question with more structure, and `SHOW ENGINE INNODB STATUS` prints the engine's own current-transaction and lock-wait sections — the exact section wording is queued live, the interrogation is not. The modelled reading in worked example 3 is the shape to recognise: one holder, one or more waiters, blame travelling opposite the queue.

Ending a session has two grades the reference distinguishes and operators must too: `KILL QUERY` stops the running statement but keeps the connection, while `KILL` ends the connection and its transaction. Killing the waiter frees the queue's tail; killing the holder frees everyone and destroys its unit of work. That choice is an incident decision with data consequences, taken deliberately, never by reflex on the loudest session id.

Table maintenance also lives in this section's instruments, briefly: `ANALYZE TABLE` refreshes planner statistics after bulk loads ([[databases/engines/mysql/04-indexes|lesson 04]]), `CHECK TABLE` verifies a table's on-disk health, and `OPTIMIZE TABLE` rebuilds to reclaim space ([[databases/engines/mysql/06-how-it-stores-data|lesson 06]]) at copy cost. None of them is a reflex; each is scheduled against a measurement.

## 4. Total time: the slow log and the digest table
<!-- bite: 596c7a2e-7152-4493-97f0-69498f14e683 -->

Two histories rank statement cost. The slow query log records individual executions past `long_query_time`, settable globally at runtime and in the configuration file, with the not-using-indexes logging option the reference enables while hunting missing indexes. Its summariser, `mysqldumpslow`, groups the log by shape and can sort by total time, count or average. The performance schema's digest table, `events_statements_summary_by_digest`, aggregates continuously: normalised text, execution count, and summed timer waits in picoseconds that the reference converts to seconds by dividing by a trillion.

Ranking discipline is worked example 4: a query running a hundred times at a fifth of a second costs the server more than a query running three times at two seconds, although the second looks scarier in any single slow-log line. Capacity and tuning money follow total time; worst-case lines follow for latency promises. Know which question you are answering before you sort.

Accounts complete the operating picture, folded from the reference's role material: MySQL 8 roles bundle privilege sets — an app-read role, an app-write role — granted to users and activated by default role or per session. The operator's habit mirrors [[databases/engines/mysql/01-installing-mysql-and-connecting|lesson 01]]'s: named least-privilege accounts for app, reporter and administrator, read back with `SHOW GRANTS`, diverged from root wherever a human or a pool connects.

## Worked example 1: the ledger, read at modelled defaults
<!-- bite: 816d264c-bcf4-4c3f-9233-4f800411744f -->

**Formula.** The modelled ledger values are stated textbook defaults to be confirmed by `SHOW VARIABLES`, not observations: connections 151, lock-wait give-up at 50 seconds, idle close at 28800 seconds.

**Knowns:** a dedicated lesson server on the 8 line, nothing else configured yet.

**Want:** the three modelled defaults and what each one governs $= ?$

## Worked example 1 continued: the ledger, read at modelled defaults
<!-- bite: 867dd16a-2386-4691-a90a-1f11c492a39c -->

**Put in the values:**

- `max_connections`: $\mathbf{151}$ modelled — the connection budget's ceiling, spent in worked example 2.
- `innodb_lock_wait_timeout`: $\mathbf{50}$ modelled seconds — how long a lock waiter waits before the engine rolls it back, [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]]'s bound.
- `wait_timeout`: $\mathbf{28800}$ modelled seconds — idle before the server closes a pooled connection, [[databases/engines/mysql/10-from-a-backend-1|lesson 10]]'s gone-away trap.

The script asserts the three constants as the model's stated defaults and the picture labels every one textbook-default. Your live readings are the first check this lesson queues: vendor packaging and configuration files routinely move these numbers, and a budget built on someone else's default is how Friday rushes happen.

![Modelled settings ledger values for the lesson server: three textbook defaults and the budget each one governs.](images/my-09-settings-ledger.svg)

## Worked example 2: the connection budget at three copies
<!-- bite: 39300992-e4d6-46ba-9963-934df624d7ca -->

**Formula.** Used connections equal the sum over spenders of copies times pool size, plus named fixed sessions. Headroom equals the budget ceiling minus used.

**Knowns:** ceiling 151 modelled. Three app copies pool 10 each. One worker pools 10. Four admin sessions are reserved by hand.

**Want:** used connections and headroom $= ?$

## Worked example 2 continued: the connection budget at three copies
<!-- bite: b1972a3e-a8cb-4a54-b7ff-90ec9604dc69 -->

**Put in the values:**

- App copies: $3 \times 10 = \mathbf{30}$.
- Worker pool: $\mathbf{10}$.
- Admin reserve: $\mathbf{4}$.
- Used: $30 + 10 + 4 = \mathbf{44}$. Headroom: $151 - 44 = \mathbf{107}$.

The 107 is not waste, it is the operating margin: restore drills, a migration run, one more app copy during a rollout, and the operator's own terminal at 3 a.m. all spend from it. The script asserts the sum and the headroom; [[databases/engines/mysql/10-from-a-backend-1|lesson 10]] recomputes the same budget without the admin reserve, 40 used of 151, because the application owns only its pools.

![Modelled connections used against the 151 budget: 44 used by copies, worker and admin reserve, 107 of headroom left.](images/my-09-connection-budget.svg)

## Worked example 3: who blocks whom
<!-- bite: 41f4029d-669a-4bed-a83e-06cacd3e81a1 -->

**Formula.** A blocking reading is a chain of sessions: each waiter names one holder, and blame edges equal chain sessions minus the final holder.

**Knowns:** in the modelled processlist, session 57 waits on a lock. Session 41 holds it and is itself unblocked in this model.

**Want:** the chain, its length and its blame edges $= ?$

## Worked example 3 continued: who blocks whom
<!-- bite: 13b88d34-2cb0-4983-880f-585aab4b68f7 -->

**Put in the values:**

- Chain: session $\mathbf{57}$ blocked by session $\mathbf{41}$ — $\mathbf{2}$ sessions.
- Blame edges: $2 - 1 = \mathbf{1}$ edge, pointing at the holder.
- The cure addresses session 41's transaction: commit it, roll it back, or — deliberately, knowingly — kill it. Killing 57 alone only removes one waiter.

The model asserts the chain of two and its single edge. Live readings add the statement each session is running and how long it has waited, from the processlist's time and state columns, and innocent-looking holders are usually long transactions from [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]] doing exactly what they were told. The engine status sections, queued for wording, corroborate the same edge from InnoDB's own view.

![Modelled processlist blocking: session 57 waits on a lock held by session 41, one blame edge in the chain.](images/my-09-blocking.svg)

## Worked example 4: rank by total time, not by mean
<!-- bite: 14c08eb6-849c-4884-848e-40ac23d609d4 -->

**Formula.** Total time served equals execution count times mean time per execution. Rank digests by that product for capacity questions.

**Knowns:** in the model, a primary-key select runs 100 times averaging 0.2 seconds. The evening report runs 3 times averaging 2 seconds.

**Want:** both totals, and the ranking $= ?$

## Worked example 4 continued: rank by total time, not by mean
<!-- bite: 59efc0da-d080-4e22-b018-8d8f9de718a2 -->

**Put in the values:**

- Primary-key select: $100 \times 0.2 = \mathbf{20.0}$ seconds total.
- Evening report: $3 \times 2 = \mathbf{6.0}$ seconds total.
- Ranking by total: the frequent select first, $\mathbf{20.0}$ against $\mathbf{6.0}$, although its mean is ten times smaller.

The script asserts both products from the stated counts and means. Optimising the evening report's single slow runs feels productive; the digest table's arithmetic says the frequent small query owns three times the server's time and the tuning hour belongs there — or to the application issuing it a hundred times. Speeding the mean and cutting the count are different projects, and total time is how you choose between them honestly.

![Modelled total seconds rank the frequent query first: 20 seconds total outranks 6 seconds total.](images/my-09-slow-ranking.svg)

## Common pitfalls
<!-- bite: bd52c7e3-590d-4a4a-a42e-45e7dbd407fc -->

1. **Raising max_connections to fix saturation.** Each connection is a thread with buffers; a higher ceiling turns refused connections into memory pressure and slower everything. Fix the pool count, the query cost or the copy count first.
2. **Setting a variable in the wrong scope.** `SET SESSION` governs your connection only; the pool's connections never see it. `SET GLOBAL` governs new connections and dies at restart unless the configuration file agrees.
3. **Killing the loudest session.** The waiter complains; the holder causes. Kill by blame edge, with the transaction's fate decided first, and prefer `KILL QUERY` when only the statement must stop.
4. **Leaving the general log on in production.** Logging every statement is a reference-flagged disk and latency cost for debugging windows only. The slow log is the production instrument.
5. **Treating the buffer-pool guideline as a measurement.** Seventy percent of memory is a starting posture for a dedicated host. The pool statistics on your working set are the evidence; the guideline is not.
6. **Optimising by worst single run.** One dramatic slow line is a latency story; the digest total is the capacity story. Spend tuning hours by total time unless the promise being broken is a per-query one.

## Limits: where operating bends
<!-- bite: dd7b8414-fe53-40a6-b5c2-9b7f6d08120e -->

- **Every default here is queued.** Textbook values anchor the model; distributions and configuration files move them. The first live `SHOW VARIABLES` reading replaces this lesson's constants with your server's, and budgets must be recomputed then.
- **Processlists are instants.** A five-second lock chain and a five-hour one look alike in one reading. Wait time and statement age are the columns that separate incidents from weather.
- **Digest timers need conversion discipline.** Summed waits arrive in picoseconds; ranking survives the unit, reporting in seconds needs the division the reference spells out.
- **Instruments have overhead.** The performance schema and slow log are budgeted members of the server too, sized by the same honesty as everything else in the ledger.

## Check your understanding
<!-- bite: 722dae6b-57e7-4e47-be7f-0e66d5a4467f -->

Try each one before you open the answer.

1. <!-- q: mcq id="f78033e9" -->
   You run `SET SESSION sql_mode` on your terminal and the application still behaves loosely. What went wrong?

   - [ ] The mode name is misspelled
   - [x] Session scope governs your connection only; the app's pooled connections need the global setting and the configuration file behind it
   - [ ] The server ignores all SET statements
   - [ ] Strict modes apply only on Tuesdays

   <details><summary>Answer</summary>

   Wrong scope. Session settings die with the connection that made them, which is why the lesson reads and sets scopes deliberately.
   </details>

2. <!-- q: exact id="40a010f0" answer="107" -->
   Against the modelled ceiling of 151, three copies pool 10 each, a worker pools 10 and 4 admin sessions are reserved. How much headroom remains?

   <details><summary>Answer</summary>

   107 connections: 44 used of 151, as in worked example 2.
   </details>

3. <!-- q: open id="79271a4c" -->
   Session 57 waits on session 41 in a processlist reading. Whose transaction do you resolve first, and what are the two kill grades available?

   <details><summary>Answer</summary>

   Model answer: the holder, session 41, since every waiter's blame edge points at it. `KILL QUERY` stops its running statement and keeps the connection; `KILL` ends the connection and rolls its transaction back — a data decision, taken on purpose.
   </details>

4. <!-- q: mcq id="31aeefdd" -->
   Which ranking spends a tuning hour on the server's biggest time sink?

   - [ ] Slowest single execution in the slow log
   - [ ] Highest mean time per execution
   - [x] Highest total time across all executions in the digest table
   - [ ] Alphabetically first normalised statement

   <details><summary>Answer</summary>

   Total time, count times mean, is the capacity truth worked example 4 computes. The other rankings answer latency or curiosity questions instead.
   </details>

5. <!-- q: open id="93f4ed32" -->
   Why is leaving the general query log on in production a pitfall the reference flags?

   <details><summary>Answer</summary>

   Model answer: it writes every statement to disk continuously, costing the latency and space it is meant to diagnose, which is why production keeps the slow log and reserves the general log for short debugging windows.
   </details>

## Check your understanding: worked problems
<!-- bite: 4e084f59-4ffd-43ab-9744-f67020cf8ba2 -->

Fresh budgets and rankings, same methods as the worked examples.

1. <!-- q: exact id="bf376f79" answer="87" -->
   The modelled budget gains two more app copies pooling 10 each, on top of worked example 2's spend. How much headroom remains of 151?

   <details><summary>Answer</summary>

   87 connections: the used side rises by 20 to 64, and 151 minus 64 is 87.
   </details>

2. <!-- q: exact id="b205f9f3" answer="2" -->
   A blocking chain runs through three sessions, the last of them unblocked. How many blame edges does it carry?

   <details><summary>Answer</summary>

   2 edges, chain sessions minus the final holder, by worked example 3. Each waiter blames the next session up the chain.
   </details>

3. <!-- q: open id="c6102af5" -->
   A digest shows 50 executions averaging 0.4 seconds against another's 5 executions averaging 3 seconds. Which owns more total time, and by how much?

   <details><summary>Answer</summary>

   Model answer: the frequent one, 20.0 seconds against 15.0 — fifty times 0.4 beats five times 3, so the tuning hour goes to the frequent shape by worked example 4's rule.
   </details>

4. <!-- q: open id="30b68722" -->
   A stated machine has 32 GB and the lesson's guideline posture is 70 percent for the buffer pool. What whole-gigabyte size does the guideline suggest, and what is its status?

   <details><summary>Answer</summary>

   Model answer: 22 whole gigabytes by the seventy-percent multiplication, and its status is a starting guideline for a dedicated host to verify against pool statistics — not a measured optimum for this workload.
   </details>

## Practice: run the instruments
<!-- bite: 05fffd63-bafc-4480-bc01-5b1c7311f1d7 -->

1. Read the ledger: connections ceiling, lock-wait timeout, idle timeout, buffer pool size, flush setting, slow-log state and threshold, on your server's real values.
2. Write your topology's connection budget with named spenders and compare it against the ceiling.
3. Hold a lock from one terminal and read the blocker — and the blocker's holder — from a second; record the chain.
4. Enable the slow log at a short threshold, run one cookbook-heavy report, and rank your digest table by total time.

**Done when** your four budgets are written numbers from your own server, your blocker chain names a holder you resolved on purpose, and your tuning target is chosen by total time with the arithmetic shown.

## Before moving on
<!-- bite: 20d16785-8826-4797-9dde-9bc6c01ddca3 -->

You are ready for the next note when you can, without looking:

- read the ledger in its scopes and recompute a budget from named spenders;
- trace a blame edge to its holder and choose the kill grade deliberately;
- rank by total time and say why the mean misleads.

**Recap:** operating MySQL is four budgets read off four instruments: variables, processlists, engine status and ranked histories. The constants here are labelled models — 151 connections, 44 spent, one blame edge, 20 seconds of frequent time — and your server's readings replace them at the first live run.

**Previous:** [[databases/engines/mysql/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/mysql/10-from-a-backend-1|10 — From a Backend 1: Pools, Parameters and Migrations]]. Pools, parameters and migrations that respect implicit commits: spending every budget from application code.

## Related
<!-- bite: fcd33b4b-a6ba-4be2-b0aa-ed8a86744590 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- The PostgreSQL counterpart [[databases/engines/postgresql/09-operating-it|09 — Operating It]] reads its ledger in megabytes and blames blockers by pid; compare the instruments.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: 30e51569-6704-497f-83d9-920eed17b205 -->

**Level:** Intermediate. Part of the MySQL subject. Covers the variables ledger in session and global scopes with configuration-file persistence named, the connection budget against a textbook ceiling, processlist and engine-status blocker readings with the `KILL QUERY` against `KILL` distinction, table maintenance instruments, slow-log thresholds and summarising, performance-schema digest ranking by total time, role-based accounts, and the buffer-pool sizing guideline labelled as a guideline. Written-not-run throughout: the defaults (151, 50 seconds, 28800 seconds), the 44-of-151 budget, the two-session blocker chain, the ranking products and the 70-percent guideline arithmetic are asserted models from `scripts/diagrams/db_engines_mysql.py`; every live instrument reading on the pinned `mysql:8` line is queued for the first run. Folds sections 13.4, 14 and 15.3 to 15.5, and 16 of the former MySQL reference page.
