---
id: 0ad12586-dc35-4511-a9ae-b16706f7bcad
---

# From a Backend 1: Dual Write, CDC and Reconciling

**Always save to PostgreSQL first, then to Elasticsearch, and never the other way round.**

## Before you start
<!-- bite: e48927d4-ad1f-4da4-8159-67ca7da6e859 -->

You need:

- to know that Elasticsearch has no transaction across documents, from [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]];
- to be able to rebuild the index, from [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]];
- to be able to read a little JavaScript.

**After this lesson you will be able to:**

1. say why the search copy can become wrong;
2. explain three ways of keeping it up to date;
3. choose one of them for a project;
4. explain why you need a regular check, whichever one you choose.

## What using it from a backend means
<!-- bite: d37df2f1-f8e2-47a8-a8d6-c3e2c5a43032 -->

Until now, you've typed every command yourself. But when Mama Put changes a price in her app at 7 a.m., you're still asleep. Who updates the search?

The **backend** does. That's the program behind the app, the part that customers never see. It talks to PostgreSQL, and now it must talk to Elasticsearch as well.

It sounds easy: save the price in both places. But there's a trap in it, and the whole lesson is about that trap.

## The trap
<!-- bite: dae23db6-0ab9-4c31-a465-c433df31ca69 -->

Saving in two places is two steps. And anything can happen between two steps. The power can go off. The network can break.

1. PostgreSQL: Jollof rice is now 1600. Saved.
2. *Crash.*
3. Elasticsearch: still says 1500.

The customer searches, sees 1500, and gets to the counter. "Madam, it's 1600." Now there's a quarrel, and Mama Put did nothing wrong.

We can't put both in one transaction, because they are two different systems. So we need ways to make sure that Elasticsearch **catches up**. Getting there after a short time is called **eventual consistency**.

## Think of it like this
<!-- bite: 6be6ce1f-75b7-48c7-8903-37c86034cc4b -->

A school keeps its real results in a big book in the office. There's also a copy on the notice board, for students to read.

When a mark is corrected in the book, somebody must correct the notice board too. If they forget, students see the wrong mark until somebody notices.

Nobody would correct the notice board *first* and the book later. If the principal then refused the correction, the board would be showing a mark that never existed.

**Where the picture stops working:** a school corrects a few marks in a term. An app may change thousands of things in an hour, so "somebody will remember" isn't a plan.

## Where we stopped
<!-- bite: 41a7d07c-e7b5-4ae0-8fa1-5371e40ab70f -->

The index is built, protected, backed up and watched. Everything works, as long as you're there to feed it. Today we connect it to the program.

## Way 1: dual write
<!-- bite: 39a40bac-90bd-4dcd-be37-afc8c574b53b -->

The simplest way is to have your code save in one place, then the other. This is called **dual write**, because "dual" means two.

```js
await savePriceInPostgres(1, 1600);     // the real record first
await saveDishInElasticsearch(1);       // then the copy
```

## Why PostgreSQL comes first
<!-- bite: 5d2fad4a-af94-49e3-8868-54f30733489f -->

Why this order? Think about what a crash in the middle leaves behind:

- **PostgreSQL first:** search shows an *old* price. It's late, but it was true once.
- **Elasticsearch first:** search shows a price that was *never saved*. It's a lie.

Late is better than false.

![PostgreSQL is saved first. A crash before the second save leaves one old dish in search, until it's repaired.](images/es-10-dual-write.svg)

**Good:** it's easy, and it's a fine place to start. **Bad:** if the program crashes in the middle, it forgets that there was a second step.

## Way 2: the outbox
<!-- bite: a07eb99d-268f-45a0-9fe7-2de4bb5f1ce1 -->

How can the program remember the second step, even after a crash? By writing it down.

You make a small table in PostgreSQL called `outbox`. When you change a dish, you also add a line to the outbox, **in the same transaction**:

```sql
BEGIN;
UPDATE dishes SET price = 1600 WHERE id = 1;
INSERT INTO outbox (dish_id) VALUES (1);
COMMIT;
```

Both happen, or neither does. PostgreSQL can promise that, because both tables belong to it.

Then a small helper program, called a **relay**, goes round and round: read the next line, update Elasticsearch, mark the line as done.

## What if the relay crashes?
<!-- bite: 18b403b4-4513-4d75-b58e-96a457fbb57e -->

Say it updates Elasticsearch, and crashes just before it marks the line as done. When it wakes up, it sees the line and does it **again**.

Is that a problem? No. It saves dish 1 with the same id and the same price, so nothing changes. There are still six dishes.

## Doing it twice is better than forgetting
<!-- bite: d3888604-4c08-4c35-9ff3-1b5986bf3fb8 -->

You met this idea in [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|lesson 09]]: an action you can safely repeat is **idempotent**. And a system that may do a thing twice, but never forgets it, is called **at-least-once delivery**.

![The change and the note are saved together. The relay crashes, does the same work again, and there are still six dishes.](images/es-10-outbox.svg)

**Good:** a crash can't make it forget. **Bad:** there's one more table and one more program to look after.

## Way 3: change data capture
<!-- bite: e686d4c2-4013-4239-ab07-90b48c458f23 -->

What if you don't want to touch the app's code at all?

Remember the translog, where Elasticsearch writes down every change first? PostgreSQL has one too. It's called the **write-ahead log**, or **WAL**. Every change to every table is already in there.

So a tool can read that log and pass each change on. This is called **change data capture**, or **CDC**. A well-known tool for it is **Debezium**.

> **Change data capture is a technique that reads the changes made to a database, usually from its log, and delivers them to other systems.**

In the school, it's like a clerk who sits beside the big book and copies each correction to the board as it's written. The teachers don't have to remember anything.

**Good:** nothing is missed, whichever program made the change. **Bad:** it's several more systems to run. For six dishes, that's using a trailer to carry one loaf of bread.

## Lag: how far behind is the copy?
<!-- bite: 88df1746-d030-42d2-9eb6-b50904c812cd -->

With an outbox or CDC, the copy is always a little behind. How far behind is called the **lag**:

$$\text{lag} = \text{changes made} - \text{changes copied}$$

If 500 changes were made and 480 were copied, the lag is 20.

A lag of 20 isn't bad by itself. What matters is the direction. If it's going down, you're catching up. If it keeps growing, the copier is too slow or dead, and somebody should be told.

![Changes made against changes copied. When the two are equal, the copy has caught up.](images/es-10-cdc-lag.svg)

## Which way should you choose?
<!-- bite: 80161111-a4e2-46be-83fb-16da097b2cba -->

| | Dual write | Outbox | CDC |
|---|---|---|---|
| Extra things to run | none | a table and a relay | several systems |
| Forgets after a crash? | yes | no | no |
| Changes to your code | a little | some | none |
| Good for | a first version | most real apps | many systems that need the same changes |

If you're not sure, start with dual write plus the check in the next part. Move to an outbox when a missed change starts to hurt.

## The check that catches everything
<!-- bite: 0714bc20-ca5f-47da-87cd-b89f0f658f71 -->

Whichever way you choose, mistakes will slip in. Somebody edits a price by hand, or a bug skips a dish. So at a quiet hour, a small program compares the two:

1. Read all the dishes from PostgreSQL.
2. Read all the dishes from Elasticsearch.
3. Find what's missing, what's different, and what shouldn't be there.
4. Repair those, always from PostgreSQL.

This is called **reconciling**, the same word accountants use when they compare the cash book with the bank statement.

## Why counting isn't enough
<!-- bite: 8ee12445-c069-4371-8d44-7d80bd894270 -->

One warning. **Don't only count.** If Jollof rice has the old price, both sides still have six dishes, and the count looks perfect. You must compare what's *inside*.

![Search is compared with PostgreSQL. One dish is missing, one has an old price, and both are repaired.](images/es-10-reconcile.svg)

## Talking to it from code
<!-- bite: bcea10ea-a7cb-4b33-8e3d-1af14f84906e -->

What does `saveDishInElasticsearch` look like inside? It's the same request you've been sending with `curl`, only in JavaScript:

```js
await fetch('http://localhost:19200/dishes/_doc/1', {
  method: 'PUT',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: 'Jollof rice', price: 1600 }),
});
```

You see? There's no magic. Elastic, the company behind Elasticsearch, also has ready-made libraries for JavaScript, Python, Java and others. They save you some typing. But underneath, they send these same requests.

A real app must also check the reply. `fetch` doesn't complain when the server answers with an error, so you have to look. You'll do that in the next lesson.

## Terms used in this lesson
<!-- bite: 5f915cbf-625c-43be-a8c6-4e5bd445e490 -->

1. **Backend**: This is the program behind an app, which customers don't see.
2. **Dual write**: This is saving the same change in two places, one after the other.
3. **Outbox**: This is a table of changes that still have to be copied.
4. **Relay**: This is the program that reads the outbox and does the copying.
5. **At-least-once delivery**: This is a promise that a change is never forgotten, though it may arrive twice.
6. **CDC**: This is change data capture, which reads changes from the database's own log.
7. **Lag**: This is how many changes the copy is behind.
8. **Reconciling**: This is comparing two sets of records and repairing the differences.
9. **Eventual consistency**: This means the copy will agree with the record after some time, not at once.

## Check your understanding
<!-- bite: 272a11c3-873f-4f5e-bb94-06d05385491e -->

Try each one before you open the answer.

1. <!-- q: mcq id="82bb70ff" -->
   Your code saves to PostgreSQL, then to Elasticsearch. It crashes between the two. What do customers see in search?

   - [ ] The new price
   - [x] The old price
   - [ ] No dishes at all
   - [ ] Both prices

   <details><summary>Answer</summary>

   The copy was never updated, so it still has the old price. It stays that way until something repairs it.

   </details>

2. <!-- q: mcq id="e802538c" -->
   A relay copies a change to Elasticsearch, then crashes before marking it as done. When it starts again, it copies the same change again. How many copies of the dish are there now?

   - [ ] 0
   - [x] 1
   - [ ] 2
   - [ ] It depends on the refresh

   <details><summary>Answer</summary>

   The dish is saved under the same id, so the second save just replaces the first with the same thing.

   </details>

3. <!-- q: mcq id="74a42813" -->
   3000 changes were made in PostgreSQL today, and 2950 have been copied. An hour ago the lag was 10. What does this tell you?

   - [ ] The copy is catching up
   - [x] The lag is now 50 and growing, so the copier may be too slow or stuck
   - [ ] 50 changes are lost forever
   - [ ] Everything is normal, because there's always some lag

   <details><summary>Answer</summary>

   The lag is 3000 − 2950 = 50, up from 10. Nothing is lost yet, but you should find out why it's falling behind.

   </details>

4. <!-- q: mcq id="f9df1268" -->
   Every night, a program checks that PostgreSQL and Elasticsearch have the same *number* of products. It says all is well, but a customer finds a wrong price. How?

   - [ ] The customer is mistaken
   - [x] A wrong price doesn't change the number of products, so counting can't find it
   - [ ] The program ran too early
   - [ ] Elasticsearch changed the price by itself

   <details><summary>Answer</summary>

   Counting finds missing or extra products. To find wrong ones, you have to compare what's inside.

   </details>

5. <!-- q: mcq id="0f66ade1" -->
   You add a table called `outbox`. Why must you write to it in the *same transaction* as the price change?

   - [ ] It's faster
   - [x] So that you never have a price change without its note, or a note without its change
   - [ ] Because Elasticsearch needs it
   - [ ] So that the relay can sleep

   <details><summary>Answer</summary>

   If they were separate, a crash between them would bring back the same trap we're trying to escape.

   </details>

## Before moving on
<!-- bite: 2210d0e4-41f4-4bc0-b786-fde9c12c4528 -->

The search copy can fall behind, because saving in two places is two steps. Save to PostgreSQL first. Dual write is simple but forgetful, an outbox remembers, and CDC reads the database's own log. And a regular check catches whatever they miss.

In the last lesson of this subject, you'll write a small program that does this. Then you'll crash it, and watch it repair itself.

**Previous:** [[databases/engines/elasticsearch/14-operating-it-2|14 — Operating It 2: Health, Allocation, Slow Log and ILM, Worked]].

**Next:** [[databases/engines/elasticsearch/16-from-a-backend-2|16 — From a Backend 2: Dual Write, CDC and Reconciling, Worked]].

## Related
<!-- bite: 7b45f178-e11b-4f06-9b37-877dc396291e -->

- [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], on the write-ahead log.
- [[databases/engines/postgresql/index|PostgreSQL]], where the real records live.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 0fd4d743-b518-475c-8577-8302251a8dbd -->

**Level:** Beginner, part 1 of 2. **Covers:** why a search copy falls behind, dual write, the outbox, change data capture, lag, reconciling, and sending requests from JavaScript. The counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
