---
id: 2b9f05bb-bbb1-4e82-8aa2-4aec4ffd6564
---

# Replication and Scaling

**Replication in MySQL is the primary server writing its committed changes to a binary log, with replicas reading that log and replaying the changes asynchronously, plus an optional group mode where a majority of members certifies transactions before they commit.**

## Before you start
<!-- bite: 19c8ca49-c7a1-4bff-ab0c-b1012e76832e -->

You need:

- the operated single server from [[databases/engines/mysql/06-how-it-stores-data|06 — How It Stores Data]], with its storage and durability posture settled;
- the theory counterpart [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]] for the stale-window and quorum ideas in engine-independent form. This lesson teaches MySQL's binary log replication and group replication spellings, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. walk the asynchronous primary-to-replica setup: binary log coordinates, replica registration, lag reading;
2. compute a replica's backlog drain time from stated write and apply rates;
3. use global transaction identifiers as set arithmetic instead of file coordinates;
4. state what a group majority tolerates at three and at five members, and what it does not promise.

**How to study it:** keep the modelled labels visible. Positions, rates and identifier sets below are asserted arithmetic; the multi-server traces, status field names and flag spellings on your `mysql:8` line are queued for the first live run, and the lesson flags every name whose spelling changed across the 8 line.

## What replication in MySQL is
<!-- bite: 61a2dfe1-1679-4848-a735-9b058ea7a42a -->

MySQL ships every committed change to replica servers in a binary log, so how far behind is a replica really, where does a global transaction identifier help, and what does a group majority actually guarantee? The binary log is row-based by default in the 8 line: committed row changes travel, not the statements that produced them, so replicas apply the same effects without re-deciding nondeterministic functions. Each transaction can carry a global transaction identifier — a server-and-sequence stamp unique across the topology — so a replica can be pointed at the set it is missing instead of at one file name and byte offset.

## Think of it like this
<!-- bite: ceb9fab6-50c2-4db8-9ac6-4a9a8c9ad4d0 -->

Think of the binary log as Mama's order book being photocopied to a second kitchen in real time. The first kitchen writes, the copy travels, the second kitchen replays each ticket in order. Most evenings the copy is seconds stale and nobody minds; on the night the copy boy falls behind, the second kitchen serves last night's menu and swears it is current.

**Where the picture stops working.** Photocopies fall behind by a measurable queue, which is honest, but the second kitchen in the picture can also improvise its own tickets. A replica that accepts local writes diverges from the photocopy stream in ways a stale-but-faithful copy never does. Making replicas read-only, and knowing exactly who may promote one, is most of the operational lesson.

## Where we stopped
<!-- bite: 039699ff-7918-4527-b1a9-a37524a968d0 -->

[[databases/engines/mysql/06-how-it-stores-data|Lesson 06]] ended with one server's pages, pool and redo understood. Its redo log rebuilds that server after a crash and no other. This lesson adds the second log that leaves the building: the binary log, its replica readers, and the group that replaces one primary with a majority.

## Terms used in this lesson
<!-- bite: 2081475c-9e97-40b0-872f-ee4367dca3f7 -->

1. **Binary log**: This is the append-only record of committed changes the primary ships to replicas and [[databases/engines/mysql/08-backups-and-recovery|lesson 08]] replays for recovery. Position in the log is a file name plus a byte offset.
2. **Replica**: This is a server that reads a primary's binary log and applies the changes, serving reads while staying behind by the lag the queue measures. The same server's older name in the documentation is slave, and names shifted across the 8 line.
3. **Lag**: This is the replica's behindness, read from its status as seconds behind the primary in the usual teaching model. A stopped reader makes the reading meaningless rather than zero, a trap section 3 itemises.
4. **Global transaction identifier**: This is a transaction stamp made of the originating server's identity and a sequence number, unique across the topology. Given the sets a primary and replica have executed, the missing transactions are a set difference, worked example 4.
5. **Quorum**: This is the majority a group needs online to make progress. A group of three needs two members, a group of five needs three, and the tolerated loss is the group size minus the majority.

## 1. Streaming changes: one primary, many readers
<!-- bite: 7c45838e-146b-4d10-abc2-9ca15cb7375a -->

The asynchronous setup has four moving parts, and the reference's recipe still reads correctly once its renamed verbs are translated. On the primary, binary logging is enabled with row format, the server carries a unique server id, and a replication account exists holding only the privilege to read the log stream. The primary's current binary log coordinate — file and position — is read from its status statement; the statement's name changed across the 8 line, from the master form in early releases to the binary-log form in later ones, and both spellings are queued for your version's live check. On the replica, a consistent dump of the primary taken with its coordinates recorded seeds the data, and the replica is then told where to resume streaming from that coordinate.

The modern replica-side verbs, with their early-8-line ancestors in parentheses, are: register the source with `CHANGE REPLICATION SOURCE TO` naming host, account and starting coordinate (the `CHANGE MASTER TO` spelling), then `START REPLICA` (the `START SLAVE` spelling), then verify with the replica status statement. Two status readings matter every morning: whether the reading and applying threads are both running, and the lag field, in the usual teaching model a seconds-behind-source figure. Set the replica read-only — the super-read-only form also blocks its own replication threads' writes outside the apply path — so application accidents cannot write divergent data onto it.

Prefer global transaction identifiers from the first day: enable the mode and its consistency enforcement on every server before data accumulates, and a replica registers with automatic positioning instead of a file and offset. Enabling the mode late, after tables and transactions already exist outside it, is the migration nobody enjoys; the lesson's rule is to start with it and never file-coordinate a fresh topology.

## 2. Scaling reads, and the stale window
<!-- bite: 5c8a6100-ecb4-43e2-84b1-e5e5e5c7e4ba -->

A replica's use is read scaling with a stale window attached: reporting queries, menu browsing and other reads that can tolerate being seconds behind go to replicas, while anything that must see its own just-committed write stays on the primary. The window is not a mood, it is a queue with rates on both sides — the primary's write rate feeding it and the replica's apply rate draining it — and worked example 2 turns that sentence into a drain time you can compute before you promise an owner a freshness number.

One durability-flavoured variant deserves its name: semi-synchronous replication waits for at least one replica to acknowledge receipt of each commit's log before the primary reports success. It narrows the loss window on primary failure at a latency price per commit. This lesson names it as the textbook middle option between fully asynchronous and group replication; its configuration and timeout behaviour are queued live.

## 3. Group replication: a majority certifies
<!-- bite: b60385b2-2db9-4044-a86d-48d64a51307f -->

Group replication replaces the single primary's unilateral commit with a group protocol: members propose transactions, the group certifies them against conflicts with recently committed work, and under the usual single-primary mode one member takes primary writes while the others apply the group's stream. The guarantee that matters operationally is the quorum arithmetic of worked example 3: the group makes progress only while a majority of its configured members are online, so a three-member group survives one loss and a five-member group survives two.

The failure disciplines follow from the arithmetic. Promoting a replica outside the group while the old primary might still live creates two primaries with divergent identifiers — split brain — which is why promotion decisions belong to the majority, not to whichever operator is awake. And a replica applying the group stream is still not a backup, the pitfall [[databases/engines/mysql/08-backups-and-recovery|lesson 08]] opens with: deletions replicate faithfully to every copy.

## Worked example 1: binlog position arithmetic
<!-- bite: a188f1ab-69e9-4ffc-af90-18ebb4ff3df0 -->

**Formula.** A replica's end position advances by the sizes of the events it applies: end position equals start position plus the sum of event sizes, within one binary log file.

**Knowns:** the model starts a replica at position 157 in its current binary log file. Three modelled events follow, sized 248, 412 and 190 bytes.

**Want:** the position after the third event, and the total advance $= ?$

## Worked example 1 continued: binlog position arithmetic
<!-- bite: 45ac2333-e69a-4c20-a19c-aca1650c363f -->

**Put in the values:**

- Event sizes: $248 + 412 + 190 = \mathbf{850}$ bytes advanced.
- End position: $157 + 850 = \mathbf{1007}$.

So the modelled replica has applied through byte $\mathbf{1007}$ of its file, and the next event it is owed starts there. The script asserts the sum and the end position; no server's status output is quoted, because file coordinates are exactly what global transaction identifiers exist to replace in daily operations. Read the position arithmetic as the mechanism under the identifiers: a lagging replica is a position behind, made countable.

![Modelled binlog positions across three events: start 157, advance 850 bytes, end at position 1007.](images/my-07-binlog-positions.svg)

## Worked example 2: draining a backlog, in seconds
<!-- bite: 0a7f0971-2711-4066-9c4f-4b1fba90b004 -->

**Formula.** A backlog drains at the excess of apply rate over write rate: drain time equals backlog divided by apply rate minus write rate, per second, while both rates hold.

**Knowns:** the model backlog is 1000 events. The primary writes 100 events per second. The replica applies 150 events per second.

**Want:** the excess rate and the drain time $= ?$

## Worked example 2 continued: draining a backlog, in seconds
<!-- bite: f2a2efa8-de31-43a2-b410-2dd574920ded -->

**Put in the values:**

- Excess rate: $150 - 100 = \mathbf{50}$ events per second net drained.
- Drain time: $1000 / 50 = \mathbf{20}$ seconds.

The formula carries its failure case inside it: were the apply rate at or below the write rate, the excess would be zero or negative and the backlog would never drain — the replica would fall behind forever while looking merely busy. That is the stale window measured honestly: report freshness as a queue with two rates, and alert on the queue, not on the replica's optimism. The script asserts both numbers from the stated rates; live rates are your servers' to measure.

![Modelled backlog drain: 1000 queued events at an excess of 50 per second clear in 20 seconds.](images/my-07-lag-drain.svg)

## Worked example 3: quorum arithmetic for two group sizes
<!-- bite: 936502c5-ab5b-4ed2-bddb-f8275cf7bc4b -->

**Formula.** A majority of $n$ members is the smallest whole number above half of $n$: majority $= \lfloor n/2 \rfloor + 1$. Tolerated losses equal $n$ minus majority.

**Knowns:** group sizes 3 and 5, the two sizes this lesson models.

**Want:** majority and tolerated losses for each $= ?$

## Worked example 3 continued: quorum arithmetic for two group sizes
<!-- bite: 11c348b0-6dce-471f-ac01-00ae41f8c444 -->

**Put in the values:**

- Three members: majority $= \mathbf{2}$, tolerated losses $= 3 - 2 = \mathbf{1}$.
- Five members: majority $= \mathbf{3}$, tolerated losses $= 5 - 3 = \mathbf{2}$.

Each added pair of members buys exactly one more tolerated loss, at the price of two more servers to run. And the complementary reading matters as much: a three-member group with two members down has no majority and makes no progress, however healthy the survivor is — availability is a property of the count, not of the best remaining machine.

![Group sizes and survivable losses in the quorum model: three members tolerate one loss, five tolerate two.](images/my-07-quorum.svg)

## Worked example 4: missing transactions as a set difference
<!-- bite: abfdf660-019b-4fc6-a13c-8bd20458f173 -->

**Formula.** With global transaction identifiers, a replica's debt is the primary's executed set minus the replica's executed set.

**Knowns:** in the model, the primary has executed sequence numbers 1 through 120 from its originating server, and the replica has executed 1 through 118.

**Want:** the missing identifiers and their count $= ?$

## Worked example 4 continued: missing transactions as a set difference
<!-- bite: c2d5a8d7-72f4-472e-bb74-a387900ff42c -->

**Put in the values:**

- Primary executed set: 1 to $\mathbf{120}$.
- Replica executed set: 1 to $\mathbf{118}$.
- Missing: $\mathbf{119}$ and $\mathbf{120}$ — a set difference of $\mathbf{2}$ transactions.

No file name was consulted and none was needed: automatic positioning asks the replica for exactly that difference. The script asserts the difference over Python sets built from the same ranges. Live, the equivalent reading is the executed-set variable on each server, whose exact display shape is queued for the first run; the arithmetic that makes it useful is this example's.

![Modelled executed sets: the replica is missing transactions 119 and 120, a difference of two.](images/my-07-gtid-sets.svg)

## Common pitfalls
<!-- bite: 1f4e79ed-bb13-40e5-925b-312b62a5fa0f -->

1. **Treating a replica as a backup.** Replicas faithfully apply deletions, bad migrations and errant fixes, at replication speed. A replica is a copy for reading and availability; backups are [[databases/engines/mysql/08-backups-and-recovery|lesson 08]]'s separate discipline.
2. **Trusting a lag reading of zero.** If the reading thread has stopped, some versions report no lag value at all, and a stale zero from before the stop looks identical on a dashboard. Alert on thread health first, lag second.
3. **Promoting a replica while the old primary may live.** Two writers with divergent identifier histories are split brain. Promotion belongs to whoever holds the majority or the fencing decision, never to hope.
4. **Enabling global transaction identifiers late.** Switching the mode on a topology already full of unlabelled transactions is the painful migration. Decide on day one, on every server.
5. **Logging statements when rows were the point.** Row-based logging is the 8-line default precisely because nondeterministic statements would replay differently on replicas. Statement-format adventures are legacy code to retire, queued live if you inherit any.
6. **Reading your own write from a replica.** The stale window means a just-committed row may not exist on the replica yet. Fresh-after-write reads stay on the primary; that routing rule is the whole scaling bargain.

## Limits: where replication bends
<!-- bite: 526151c4-ce3c-4ef9-aeac-48466a013402 -->

- **Asynchronous means loss on primary death.** Commits not yet shipped are gone with the primary, however fast the replicas usually are. Semi-synchronous and group modes narrow that window at stated prices; none of the three is free.
- **Verb spellings moved across the 8 line.** Master-and-slave era names and their replacements coexist in documentation and older scripts. This lesson teaches the concepts with both spellings flagged, and your version's status statements settle which the live run accepts.
- **Identifier arithmetic assumes the mode was on.** Sets only exist for transactions stamped under it. The debt calculation is exact inside its assumption and meaningless outside it.
- **Retention can break the chain.** Binary logs purged before a replica fetches them leave it unable to resume from its position. Retention settings — whose names also shifted across releases, queued live — must outlive the slowest replica's worst outage.

## Check your understanding
<!-- bite: 985a43b8-3162-4e13-86af-2e9d9dda12f8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c52e52bf" -->
   Why does the 8 line default to row-based binary logging?

   - [ ] Rows are smaller than statements
   - [x] Replicas apply the same committed effects without re-deciding nondeterministic statements
   - [ ] Statements cannot be written to a log file
   - [ ] Row logging disables global transaction identifiers

   <details><summary>Answer</summary>

   Row effects travel, so a function that returned different values on each server cannot diverge between primary and replica. Statement logging is the legacy mode this default replaced.
   </details>

2. <!-- q: open id="09487d2b" -->
   A dashboard shows lag zero, but the replica's menu is an hour stale. What do you check first, and why?

   <details><summary>Answer</summary>

   Model answer: whether the replica's reading and applying threads are actually running. A stopped reader can leave a meaningless or frozen lag figure, so thread health outranks the number.
   </details>

3. <!-- q: exact id="ecfdfc52" answer="1007" -->
   A replica starts applying at position 157. Events of 248, 412 and 190 bytes follow. Where does applying stop?

   <details><summary>Answer</summary>

   1007, the start plus 850 bytes of modelled events, as in worked example 1.
   </details>

4. <!-- q: mcq id="bfd38bc6" -->
   A three-member group loses two members. What can the survivor do?

   - [ ] Continue as a single-member primary
   - [x] Nothing committed: no majority, no progress
   - [ ] Continue with degraded quorum automatically
   - [ ] Elect the lowest-numbered survivor

   <details><summary>Answer</summary>

   Nothing. A majority of three is two, and one surviving member cannot certify transactions alone, however healthy it is.
   </details>

5. <!-- q: open id="0dde65f4" -->
   Why does the lesson enable global transaction identifiers from day one on every server?

   <details><summary>Answer</summary>

   Model answer: automatic positioning and set-difference debt need every transaction labelled from the start. Enabling the mode on a mature topology with unlabelled history is the painful migration the day-one rule avoids.
   </details>

## Check your understanding: worked problems
<!-- bite: 674eae36-ab03-4ae4-9acc-634f19f9a2d4 -->

Fresh rates and sets, same methods as the worked examples.

1. <!-- q: exact id="e4a338db" answer="1000" -->
   A replica resumes at position 500 and applies events of 200 and 300 bytes. What is its new position?

   <details><summary>Answer</summary>

   1000, the start plus 500 bytes of events, by worked example 1's addition.
   </details>

2. <!-- q: exact id="5960fbe4" answer="10" -->
   A backlog of 600 events drains while writes run at 100 per second and applies at 160 per second. How many seconds to drain?

   <details><summary>Answer</summary>

   10 seconds: the excess is 60 per second, and 600 divided by 60 is 10, by worked example 2.
   </details>

3. <!-- q: exact id="c8596616" answer="1" -->
   A four-member group needs a majority of three. How many members may it lose and still progress?

   <details><summary>Answer</summary>

   1 member, the size minus the majority, by worked example 3. Even group sizes buy less fault tolerance than the odd sizes either side of them.
   </details>

4. <!-- q: exact id="4cac8d6a" answer="5" -->
   Executed sets run 1 to 50 on the primary and 1 to 45 on the replica. How many transactions is the replica missing?

   <details><summary>Answer</summary>

   5 transactions, numbers 46 to 50, by the set difference in worked example 4.
   </details>

## Practice: measure a stale window
<!-- bite: 85d806cd-1d09-4874-b996-5d32822931e8 -->

1. Enable binary logging and the identifier mode on two scratch servers, with distinct server ids, and register the replica with automatic positioning.
2. Seed from a consistent dump taken with coordinates recorded, start replication, and read both thread states and the lag figure.
3. Pause the replica's applying side, write a measured burst on the primary, and record the backlog; resume and time the drain against worked example 2's formula.
4. Read the executed sets on both servers and verify the difference equals the queue you just timed.

**Done when** your replica's lag figure, thread states and identifier difference all tell the same story, and your measured drain matches the rate formula within the honesty of a scratch burst.

## Before moving on
<!-- bite: ac81dca6-475e-426f-8120-d18a5e8d6321 -->

You are ready for the next note when you can, without looking:

- recite the asynchronous setup in its four moving parts;
- compute a drain time and a quorum tolerance from stated numbers;
- explain why a replica is not a backup in one sentence.

**Recap:** the binary log ships committed row changes to replicas that replay them behind by a measurable queue, global transaction identifiers turn the debt into a set difference, and group replication trades single-primary speed for majority-certified commits. Every number here is asserted arithmetic; the multi-server traces are queued live.

**Previous:** [[databases/engines/mysql/06-how-it-stores-data|06 — How It Stores Data]].

**Next:** [[databases/engines/mysql/08-backups-and-recovery|08 — Backups and Recovery]]. Dumps, physical copies and replaying the binary log to the minute before the mistake.

## Related
<!-- bite: 21fc7608-beab-4e4c-8b11-f11e858e7a00 -->

- Theory counterpart: [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]].
- The PostgreSQL counterpart [[databases/engines/postgresql/07-replication-and-scaling|07 — Replication and Scaling]] streams write-ahead log and publishes logical rows; compare what each log carries.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: 70d5b762-9603-4da6-817f-ee439dee2601 -->

**Level:** Intermediate. Part of the MySQL subject. Covers asynchronous binary-log replication with row format as the 8-line default, replication accounts, seeding from a consistent dump with recorded coordinates, replica registration and status verbs with their cross-release renamings flagged, read-only replicas and the stale-window routing rule, semi-synchronous replication named, global transaction identifiers with automatic positioning and day-one enablement, and group replication with majority quorum and single-primary certification in modelled form. Written-not-run throughout: position arithmetic (157 to 1007), the 20-second drain, quorum tolerances and the identifier set difference are asserted models from `scripts/diagrams/db_engines_mysql.py`; status field names, flag spellings and multi-server behaviour on the pinned `mysql:8` line are queued for the first live run. Folds section 18 of the former MySQL reference page, translating its master-era verbs into the modern source-and-replica spellings with both flagged, and its binary-log administration from section 14.4.
