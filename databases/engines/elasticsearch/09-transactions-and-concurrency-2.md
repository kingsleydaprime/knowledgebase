---
id: a6981fa6-a141-46b1-b6d0-ca7a32b024cb
---

# Transactions and Concurrency 2: Refresh, Versions and Bulk, Worked

**A version conflict is good news: it means somebody's work was about to be lost, and wasn't.**

## Before you start
<!-- bite: f62228c3-964b-41bd-846c-a0955c13ca38 -->

You need:

- [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]];
- Elasticsearch running, and the `es` shortcut from [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]];
- a fresh `dishes` index, so that your numbers match the ones here. Delete it, then run Step 2 and Step 3 of [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]] again.

**After this lesson you will be able to:**

1. show that a saved dish can be invisible to search;
2. cause a version conflict and get out of it;
3. read a bulk reply that has a failure in it.

**Not run yet:** these commands haven't been tried on a live server, so your replies may look slightly different.

## What we are doing
<!-- bite: 1f3fdc18-511d-4dd8-9082-8c911e91b886 -->

You know the story of Tunde and Ngozi. But have you ever seen a version conflict with your own eyes?

In this lesson you'll play both people. You'll hide a dish from search, make two people fight over one price, and break a bulk request, all on purpose. It's better to meet these things here than at work on a Friday evening.

## Think of it like this
<!-- bite: c4a1ec84-611d-475d-bc91-2949117b8f30 -->

When you learn to drive, the instructor takes you to an empty field and says, "Brake hard." The car jerks and you get a fright. But the next time it happens on the road, your foot already knows what to do.

This lesson is the empty field.

**Where the picture stops working:** a car can still hurt you in a field. Nothing here can hurt Mama Put. The real records are in PostgreSQL.

## Step 1: hide a dish from search
<!-- bite: 4dc98829-1f25-47b1-8a6b-10686e70df82 -->

A refresh normally comes every second, which is too fast to watch. So let's make a small index where it never comes by itself. That's what `-1` means:

```sh
es PUT /test '{"settings":{
  "number_of_replicas":0,
  "refresh_interval":"-1"}}'
es PUT /test/_doc/1 '{"name":"Akara"}'
```

Now look for it in two ways:

```sh
es GET /test/_doc/1
es GET /test/_search '{"query":{"match":{"name":"akara"}}}'
```

**Your guess:** which one finds it?

## Make it appear
<!-- bite: 86c6ad85-5cce-4cff-9122-eb20463867fd -->

The first one finds it, because reading by id doesn't wait. The search finds 0.

Now call the refresh yourself, and search again:

```sh
es POST /test/_refresh
es GET /test/_search '{"query":{"match":{"name":"akara"}}}'
```

This time you get 1. The dish was safe all along. Search just hadn't been told.

![You save a dish, a search misses it, then the refresh happens and the search finds it.](images/es-05-refresh.svg)

## Step 2: both people read the price
<!-- bite: 81d4c077-73dd-44e2-b89e-58d9f1896e16 -->

You are Tunde. Read dish 1:

```sh
es GET /dishes/_doc/1
```

Find `_seq_no` and `_primary_term`. On a fresh index they should be 0 and 1. If yours are different, use yours from here on. Write them down. That's what Tunde has in his head.

Now you are Ngozi. She read the same thing, and she's faster:

```sh
es POST '/dishes/_update/1?if_seq_no=0&if_primary_term=1' '{"doc":{"price":1600}}'
```

It works, and the reply shows a new `_seq_no` of 6. Why 6 and not 1? The numbers are shared by all the dishes in this index. The six dishes took 0 to 5, so the next change is 6.

## Step 3: Tunde is too late
<!-- bite: 0d49f8ba-4342-452a-bae6-4b1812692244 -->

You're Tunde again, still holding the old number:

```sh
es POST '/dishes/_update/1?if_seq_no=0&if_primary_term=1' '{"doc":{"price":1700}}'
```

**The answer:** error 409, `version_conflict_engine_exception`. What a name! It only means, "Somebody changed this before you."

## Tunde does the right thing
<!-- bite: 769e6939-c3af-4022-b2e8-78a5c6c23498 -->

So Tunde does the right thing. He reads the dish again and sees 1600 and number 6. He still thinks it should be 1700, so he sends the new number:

```sh
es POST '/dishes/_update/1?if_seq_no=6&if_primary_term=1' '{"doc":{"price":1700}}'
```

It works, and the number is now 7. The price is the same as if he had just forced it. The difference is that this time he *saw* Ngozi's change before he decided.

![Both read number 0. Ngozi saves first, so the number moves to 6. Tunde's save is refused.](images/es-05-seq-conflict.svg)

## Step 4: one field, or the whole dish
<!-- bite: addbae80-057a-47f8-902d-c7d51a04a5b8 -->

First the safe way. Put the price back and look at the dish:

```sh
es POST /dishes/_update/1 '{"doc":{"price":1500}}'
es GET /dishes/_doc/1
```

All six fields are there, and only the price moved.

![Only the price changes. The other five fields stay the same.](images/es-05-partial-update.svg)

## The dangerous way
<!-- bite: 39b29324-1548-4385-9307-95f9ea79fb88 -->

Do this one on the `test` index, not on `dishes`:

```sh
es PUT /test/_doc/2 '{"name":"Akara","price":100,"tags":["beans"]}'
es PUT /test/_doc/2 '{"price":150}'
es GET /test/_doc/2
```

**Your guess:** what's left?

**The answer:** only `{"price": 150}`. The name and the tags are gone, because `PUT` replaced the whole thing.

Many people have learnt this one the hard way. Now you've learnt it on a plate of akara.

## Step 5: a bulk request with a failure
<!-- bite: 1ce37033-8cd0-4eeb-9b7e-ab061dd6d8df -->

Three changes in one trip. The last one carries the old number 0 on purpose:

```sh
es POST /dishes/_bulk '{"update":{"_id":"6"}}
{"doc":{"price":950}}
{"update":{"_id":"2"}}
{"doc":{"price":1250}}
{"update":{"_id":"1","if_seq_no":0,"if_primary_term":1}}
{"doc":{"price":9999}}
'
```

**Your guess:** how many of the three work?

## Reading the bulk reply
<!-- bite: 1168d58e-2a97-492f-9523-5cd15ef77074 -->

Near the top you'll see `"errors": true`. Don't panic, and don't send it all again. Look at the `items`:

| Item | Dish | `status` | Meaning |
|---|---|---|---|
| 1 | 6 | 200 | saved |
| 2 | 2 | 200 | saved |
| 3 | 1 | 409 | version conflict |

Two worked and one was refused. Check dish 1 and you'll see it isn't 9999.

## Why checking for success is not enough
<!-- bite: 68aadcc8-3bec-4cde-85b8-da21f963410f -->

Notice that the whole request still "succeeded". If your program checks only that, it'll miss the failure. It must check `errors` too.

![Three changes in one bulk request: two work, and one is refused by itself.](images/es-05-bulk-items.svg)

## Step 6: a crash in the middle
<!-- bite: 33a52327-4229-4068-b323-8bb699274330 -->

Rice is now more expensive, so Jollof rice and Fried rice must both go up by 100. Your program does this:

```sh
es POST /dishes/_update/1 '{"doc":{"price":1600}}'
```

Run that one. Then the power goes off, so the program never gets to send this one. **Don't run it yet:**

```sh
es POST /dishes/_update/5 '{"doc":{"price":1900}}'
```

## Who cleans up?
<!-- bite: d22b4907-f725-495d-a0cc-a61db9c8bfc2 -->

Read both dishes. Jollof rice says 1600, and Fried rice still says 1800. One is new and one is old. Wait one minute, or one year, and it'll be the same. Nobody is coming to finish the job.

![A crash between two saves: the first document is new, and the second stays old.](images/es-05-no-multidoc.svg)

## Run it again, safely
<!-- bite: f845b475-d17c-44f4-b8b4-710e61e8b33c -->

So your program has to do it. Run **both** commands from Step 6, starting from the first. Jollof rice becomes 1600 again, which harms nothing, and Fried rice becomes 1900.

An action that you can safely repeat like this is called **idempotent**. "Set the price to 1600" is idempotent. "Add 100 to the price" is not, because if you repeat it you get 1700.

Clean up when you finish: `es DELETE /test`, then rebuild `dishes`.

## Common pitfalls
<!-- bite: 020b2e5a-90bd-443c-b904-d21cfbb9b62d -->

1. **Searching straight after saving, in a test.** Add `?refresh=true` to the save, or read by id.
2. **Forgetting `if_seq_no` when you read, think, then save.** That's exactly how updates get lost.
3. **Sending the same request again after a conflict.** It'll fail again with the old number. Read first.
4. **Using `PUT` for a small change.** It deletes every field you didn't send. Use `_update`.
5. **Checking only that the bulk request succeeded.** Check `errors` too.

## When not to worry about conflicts
<!-- bite: 4f5fe1ae-e540-44fe-a89d-61ae3ce867d9 -->

You don't need `if_seq_no` everywhere. Ask yourself, "Am I deciding based on something I read earlier?"

- **Yes**, like raising a price after looking at the old one. Send the numbers.
- **No**, like copying the full dish from PostgreSQL. Just save it. PostgreSQL has already decided.

If many people keep fighting over one document, conflicts will come all day, and each one means reading and trying again. That's a sign that the decision belongs in PostgreSQL.

## Check your understanding: worked problems
<!-- bite: 4c4ac32f-54f1-4bbc-9ec7-f3ef32d112b4 -->

1. <!-- q: exact id="cc9bcb01" answer="31" -->
   A book is at `_seq_no` 31. You send an update with `if_seq_no=28`. What is the book's `_seq_no` afterwards?

   <details><summary>Answer</summary>

   31. Your number is old, so the update is refused, and a refused update changes nothing.

   </details>

2. <!-- q: exact id="7d00cb6c" answer="4" -->
   In an index with `refresh_interval` set to `-1`, you save 4 songs, call `_refresh`, then save 3 more. How many songs can a search see now?

   <details><summary>Answer</summary>

   4. The refresh showed the first 4 to search. The other 3 are saved, but they must wait for the next refresh.

   </details>

3. <!-- q: open id="9bd649bc" -->
   Two shop attendants both read that a shirt costs 5000. One saves 5500. Ten seconds later, the other saves 5200, without `if_seq_no`. What was lost? What would have happened with `if_seq_no`?

   <details><summary>Answer</summary>

   Model answer: The 5500 was lost, and nobody was told. With `if_seq_no`, the second save would have been refused with a version conflict. That attendant would read the shirt again, see 5500, and decide what to do.

   </details>

4. <!-- q: open id="1e49be06" -->
   A program must mark three dishes as "not available". It crashes after the first one. How many are wrong now? Is it safe to run the whole program again?

   <details><summary>Answer</summary>

   Model answer: Two are wrong, because they still say they're available. It's safe to run again. Setting the first dish to "not available" a second time changes nothing, so the action is idempotent.

   </details>

## Practice: cause trouble
<!-- bite: bd58f835-4e20-41cc-984b-ecad4f9db83c -->

1. Make a `test` index with no automatic refresh. Save two dishes, and show that a search finds 0, then 2.
2. Open two terminals. In each one, read the same dish. Save from both with `if_seq_no`, and see who loses.
3. Fix the loser properly.
4. Send a bulk request with four changes, and make one of them fail. Point to the failure in the reply.

**Done when** you've seen a 409 twice, once alone and once inside a bulk reply.

## Before moving on
<!-- bite: bd719cfc-da09-4340-a175-041438339334 -->

You've now caused every problem from the last lesson and fixed each one. A conflict means "look again". `PUT` replaces, `_update` changes, and a repeatable action is your best friend after a crash.

But one thing should be bothering you. If a new dish isn't in the search lists yet, where *is* it? And what if the power goes off at that very second?

**Previous:** [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]].

**Next:** [[databases/engines/elasticsearch/10-how-it-stores-data|10 — How It Stores Data]].

## Related
<!-- bite: f2c76a06-7a56-49fb-80ae-ec15e25b93fc -->

- [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]], what a full transaction gives you.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: babdafb7-cc8c-4b5f-8b38-7bc618255217 -->

**Level:** Beginner, part 2 of 2. **Covers:** refresh by hand, causing and fixing a version conflict, `_update` against `PUT`, reading bulk failures, and repeating safely after a crash. The commands haven't been run on a live server yet. The numbers are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
