---
id: ed84c30e-a7fe-4523-9367-359b8ac794d4
---

# Transactions and Concurrency 1: Refresh, Versions and Bulk

**If two people change the same dish at the same time, one of them can wipe out the other's work without knowing.**

## Before you start
<!-- bite: cb4f5331-252d-47b9-9b1e-dd804614c748 -->

You need:

- to be able to save, read and search dishes, from [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|lesson 01]] to [[databases/engines/elasticsearch/07-indexes-2|lesson 07]];
- to have heard of a transaction: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]].

**After this lesson you will be able to:**

1. say why a new dish doesn't show up in search at once;
2. stop two people from overwriting each other;
3. change one field without touching the others;
4. say what Elasticsearch doesn't promise.

## What concurrency is
<!-- bite: 50ea2307-9870-4452-bcd2-588e8204a043 -->

Until now, you've been alone with your dishes. But Mama Put has two staff, Tunde and Ngozi, and both can change prices. What if they press "Save" on the same dish at the same moment?

When two or more things happen at the same time like this, it's called **concurrency**. It's like two people talking at once. Sometimes it's fine, and sometimes a message gets lost.

Elasticsearch has its own way of dealing with it, and it also has some things it openly doesn't do. You need to know both.

## What the standard definition says
<!-- bite: b06f330d-fdd6-44a5-81e7-d58346525d42 -->

> **Elasticsearch uses optimistic concurrency control: each write to a document gets a sequence number, and a write can be made to succeed only if that number hasn't changed since the document was read.**

Hmm, "optimistic"? Is the database happy? In a way, yes. Let's see:

1. **Optimistic**: This means it assumes there will be no fight. It doesn't lock the dish while you're thinking. It only checks at the end.
2. **Concurrency control**: This is a way of stopping people who work at the same time from spoiling each other's work.
3. **Sequence number**: This is a number given to each change. The first change in an index is 0, the next is 1, and so on.

So it says, "Work freely. When you save, I'll check whether somebody else got there before you."

## Think of it like this
<!-- bite: 702ff62d-9d61-48d0-b865-066498189881 -->

You and your brother share one shopping list on the fridge. You take a photo of it and go to your room to think. While you're there, he adds "bread".

You come back and stick up a new list, made from your photo. The bread is gone! You didn't mean to remove it. You never even saw it.

Now suppose the list had a number at the top that goes up with each change. Your photo says 4, but the fridge says 5. You'd stop and say, "Wait, something changed. Let me look again."

**Where the picture stops working:** on a fridge, you must remember to check the number. Elasticsearch checks it for you, but only if you send the number along with your change.

## Where we stopped
<!-- bite: 203183f7-11d9-4f12-b779-1df25bb66817 -->

We know how dishes are found. Everything so far was done by one person, one step after another. Now more hands join in.

## Refresh: saved, but not searchable yet
<!-- bite: 95791827-194c-4425-aea6-c74ff5a75dde -->

You save a dish and search for it at once. It isn't there! Did the save fail?

No. The dish is safe. But search works from lists, and the new words haven't been added to them yet. Elasticsearch adds them in small batches, normally about once every second. That moment is called a **refresh**.

Why not add each one immediately? Because small batches are much cheaper, the same way you don't go to the market for one pepper at a time.

## Reading by id doesn't wait
<!-- bite: ed4d076c-e9c4-4347-b882-f6db15418049 -->

There's one exception. If you ask for the dish **by its id**, you get it at once, refresh or no refresh.

| How you look for it | Do you see it at once? |
|---|---|
| `GET /dishes/_doc/1` | yes |
| a search | after the next refresh |

Because of that small wait, people say that search here is **near real time**.

![You save a dish, a search misses it, then the refresh happens and the search finds it.](images/es-05-refresh.svg)

## The lost update
<!-- bite: 627a2df7-2bed-4398-a25e-cdf32f2f6658 -->

Now Tunde and Ngozi. Jollof rice costs 1500.

1. Both of them open it and see 1500.
2. Ngozi saves 1600, because rice has gone up.
3. Tunde saves 1700, still thinking it was 1500.

The price is now 1700. Ngozi's change is gone, and nobody got a warning. Tunde never knew she was there. This is called a **lost update**.

## The number that saves you
<!-- bite: 54820553-2619-4fac-ad97-77a331fe1cd8 -->

Every time you read a dish, the reply has two numbers in it:

- `_seq_no`: the number of the last change to this dish;
- `_primary_term`: a number that goes up when another copy of the data takes over, for example after a crash. Most of the time you just copy it.

Send them back when you save:

```sh
es POST '/dishes/_update/1?if_seq_no=0&if_primary_term=1' '{"doc":{"price":1700}}'
```

In plain words: "Change the price to 1700, but **only if** the last change was still number 0."

## Now Tunde is stopped
<!-- bite: 649c8141-5668-4a22-a86a-4842cfa8a6e3 -->

Ngozi saved first, so the number has moved. Tunde's save is refused with error 409, a **version conflict**. Nothing is lost. He reads the dish again, sees 1600, and decides again.

![Both read number 0. Ngozi saves first, so the number moves to 6. Tunde's save is refused.](images/es-05-seq-conflict.svg)

Elasticsearch doesn't do this check unless you send the numbers. That's the part people forget.

## Changing one field
<!-- bite: d7d46b43-fae4-4f82-ba82-3752e8cac3d2 -->

There are two ways to change a dish, and mixing them up hurts.

**`_update` changes only what you name.** Everything else stays.

```sh
es POST /dishes/_update/1 '{"doc":{"price":1600}}'
```

## PUT replaces the whole dish
<!-- bite: 3640ef4f-ef01-4077-85f0-166113fbee51 -->

**`PUT` replaces the whole dish.** Whatever you don't send is gone.

```sh
es PUT /dishes/_doc/1 '{"price":1600}'
```

After that `PUT`, dish 1 has a price and nothing else. No name, no description, no tags!

So use `_update` for a small change. Use `PUT` only when you're sending the full dish.

![Only the price changes, from 1500 to 1600. The other five fields stay the same.](images/es-05-partial-update.svg)

## Bulk: many changes in one trip
<!-- bite: a307ed4e-2c16-4340-91f5-cada3c83d44c -->

You used `_bulk` in [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]] to save six dishes at once. It saves time, because it's one trip instead of six.

But here's something important: the changes in a bulk request **don't depend on each other**. If the third one fails, the first two stay, and the fourth still goes ahead.

It's like sending your cousin to the market with a list of five things. If there's no egusi, he still brings the other four.

## Always read the bulk reply
<!-- bite: d2aa4bf9-0f50-498b-af6b-b6c627dc0547 -->

So always look at the reply. `"errors": true` means at least one of them failed, and the list below it tells you which one.

![Three changes in one bulk request: two work, and one is refused by itself.](images/es-05-bulk-items.svg)

## What Elasticsearch doesn't promise
<!-- bite: e7af06da-4fc1-49cd-bab7-8b2a29fbb958 -->

In PostgreSQL, you can say, "Do these two things together, or don't do any of them." That's a transaction. If the power goes off in the middle, it goes back to how it was.

**Elasticsearch has no transaction across many documents.** Suppose one change must reach two documents, and your program crashes after the first. One is new, one is old, and nobody will fix it for you.

![A crash between two saves: the first document is new, and the second stays old.](images/es-05-no-multidoc.svg)

## What we do about it
<!-- bite: cf796d3e-e88e-4a0e-88e4-df8482dfe61f -->

So what do we do?

1. **Keep what must agree in PostgreSQL.** Orders and payments live there.
2. **Make it safe to try again.** If each dish keeps the same id, saving it twice does no harm.
3. **Rebuild from time to time.** A fresh copy from PostgreSQL clears up any mistakes.

## Terms used in this lesson
<!-- bite: 8d1449d3-4862-45d3-91ac-c8a50395c743 -->

1. **Concurrency**: This is when many things happen at the same time.
2. **Refresh**: This is when newly saved documents become visible to search.
3. **Near real time**: This means "after a very short wait", about a second here.
4. **Lost update**: This is when one person's change is wiped out by another's, and nobody notices.
5. **Sequence number**: This is the number given to each change, written `_seq_no`.
6. **Version conflict**: This is the refusal you get (error 409) when somebody changed the document before you.
7. **Transaction**: This is a group of changes that all happen, or none of them do.

## Check your understanding
<!-- bite: ed30b5ee-5fed-43a6-9eb8-a91b584d9a75 -->

Try each one before you open the answer.

1. <!-- q: mcq id="acbf9944" -->
   You save a new dish. A search doesn't find it, but two seconds later the same search does. What happened?

   - [ ] The first search had a mistake in it
   - [x] The dish was saved at once, but search saw it only after a refresh
   - [ ] The dish was saved twice
   - [ ] Elasticsearch was restarting

   <details><summary>Answer</summary>

   Search works from lists that are updated about once a second. The dish was safe the whole time.

   </details>

2. <!-- q: mcq id="30022085" -->
   You save a price with `if_seq_no`, and you get a version conflict. What should you do?

   - [ ] Send the same request until it works
   - [x] Read the dish again, look at the new price, then decide and save with the new number
   - [ ] Delete the dish and save it again
   - [ ] Save it without `if_seq_no`

   <details><summary>Answer</summary>

   Somebody changed it after you read it. Look at what they did first. Saving without the number would wipe out their change, which is what we're trying to avoid.

   </details>

3. <!-- q: mcq id="33a85028" -->
   Which request sees a dish that was saved a moment ago, before any refresh?

   - [ ] A search for its name
   - [x] `GET /dishes/_doc/7`, using its id
   - [ ] An average of all the prices
   - [ ] A search sorted by price

   <details><summary>Answer</summary>

   Reading by id doesn't use the search lists, so it doesn't have to wait. All the others are searches.

   </details>

4. <!-- q: mcq id="a8da0444" -->
   You send a bulk request with 5 changes. One of them gets a version conflict. What happens to the other 4?

   - [ ] They are undone
   - [ ] They wait until the fifth is fixed
   - [x] They are saved
   - [ ] They are saved, but can't be searched

   <details><summary>Answer</summary>

   Each change stands alone. Read the reply to see which one failed, and fix only that one.

   </details>

5. <!-- q: mcq id="e2d32a28" -->
   A customer pays for an order. The payment and the order must be saved together, or not at all. Where do you do that?

   - [ ] In Elasticsearch, with one bulk request
   - [ ] In Elasticsearch, with `if_seq_no`
   - [x] In PostgreSQL, with a transaction
   - [ ] In both, one after the other

   <details><summary>Answer</summary>

   Only a transaction gives you "all or nothing" across many records, and Elasticsearch doesn't have one.

   </details>

## Before moving on
<!-- bite: 4e26dd20-3ba1-4000-a70b-04ade12a071c -->

A saved dish is safe at once, but search sees it after a refresh. Sending `_seq_no` back stops you from wiping out somebody's work. `_update` changes one field, and `PUT` replaces everything. And Elasticsearch has no transaction across documents.

Next, you'll be Tunde *and* Ngozi, and you'll cause the conflict yourself.

**Previous:** [[databases/engines/elasticsearch/07-indexes-2|07 — Indexes 2: Postings, Analysers and Paging, Worked]].

**Next:** [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Refresh, Versions and Bulk, Worked]].

## Related
<!-- bite: ffc9dd24-ce1a-485c-8108-d9b87570dcc9 -->

- [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]], what a full transaction gives you.
- [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]], how PostgreSQL handles many people at once.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 85697750-8f90-46f0-a505-8c93f56892b4 -->

**Level:** Beginner, part 1 of 2. **Covers:** refresh, lost updates, `_seq_no` and `_primary_term`, partial updates, bulk replies, and the missing multi-document transaction. The conflict is checked in `scripts/diagrams/db_engines_elasticsearch.py`.
