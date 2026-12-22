---
id: 3f2dcf7d-1c2f-4a5b-a6af-ec115425a85b
---

# How It Stores Data

**Elasticsearch never edits a file it has finished writing. It writes a new one, and cleans up later.**

## Before you start
<!-- bite: 730b3f31-0569-48af-822a-e8207f248feb -->

You need:

- to know what a refresh is, from [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]];
- Elasticsearch running, and the `es` shortcut from [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]].

**After this lesson you will be able to:**

1. say what happens to a dish from the moment you save it;
2. explain why a crash doesn't lose it;
3. explain why deleting things doesn't free space at once;
4. watch all of this on your own laptop.

**Not run yet:** these commands haven't been tried on a live server, so your replies may look slightly different.

## What happens when you save a dish
<!-- bite: 4595802a-f071-478a-aa23-9ad0921b0b3c -->

Last time, a dish was saved but search couldn't see it. So where was it?

It was in two places. One was the computer's memory, waiting for the next refresh. The other was a notebook on the disk, in case the power goes off.

After the refresh, the dish becomes part of a small file made for searching. As time goes on, small files are joined into bigger ones. That's the whole journey:

1. Write it in the notebook, and keep it in memory.
2. At the refresh, put it in a small search file.
3. Later, join the small files together.

## The proper names
<!-- bite: d09c056e-b785-485a-ae9b-28d09ae352f3 -->

Each of those things has a name, and exams and job interviews will use them:

> **Elasticsearch writes each operation to a transaction log (translog) and an in-memory buffer; a refresh turns the buffer into an immutable Lucene segment, and segments are merged in the background.**

If your eyes jumped over half of that, mine would too. Here it is, piece by piece:

1. **Transaction log**, or **translog**: This is the notebook. Every change is written there first.
2. **In-memory buffer**: This is the waiting area in the computer's memory. It's fast, but it's lost if the power goes off.
3. **Immutable**: This means it can never be changed after it's made.
4. **Segment**: This is one small search file, with its own inverted index inside.
5. **Merged in the background**: This means that small files are joined into bigger ones while you carry on working.

## Think of it like this
<!-- bite: e0e6ba02-3f14-4b17-8341-29525cfbfa74 -->

Think of how Mama Put writes down her sales. As each customer pays, she quickly writes a line in a small notebook. That's the translog: quick, and safe if anything happens.

Later, she copies those lines neatly onto a fresh page and puts the page in a file. The page is easy to read and search. That's a segment.

She never cleans or rewrites a page she has filed. If something changes, she writes it on a new page. At the end of the month there are too many pages, so she copies the ones that still matter onto one clean page and throws the old ones away. That's a merge.

**Where the picture stops working:** she does this once a day or once a month. Elasticsearch makes a new page about every second, if there is something new.

## Where we stopped
<!-- bite: 0ab81b8c-df3c-4fab-99af-2a78c8e6506e -->

We made a dish invisible to search with `refresh_interval: -1`, then called `_refresh` to show it. Now we want to see the files behind that.

## Segments: small files that never change
<!-- bite: a331c215-2cdf-414f-b4f1-50fd09207fb9 -->

Each refresh makes one new segment, if there's anything new to put in it. A search looks inside all the segments and joins the answers.

But if a segment can never change, how do you change a price? Elasticsearch does two things:

1. It writes the new version of the dish in a *new* segment.
2. It marks the old version as deleted.

The old version is still on the disk. Searches just skip it.

Why go through all that trouble? Because a file that never changes is safe to read. A thousand people can search it at the same time, and nobody has to wait for anybody.

## The translog: safe before searchable
<!-- bite: 33819160-d723-4a44-94f8-7eabc80dac60 -->

Memory is fast, but it forgets everything when the power goes off. So before Elasticsearch tells you "saved", it writes the change in the translog, on the disk.

After a crash, it opens the translog and does those changes again. That's called a **replay**.

So these are two different questions, and people mix them up all the time:

| Question | Who answers it |
|---|---|
| Will it survive a crash? | the translog, at once |
| Can search see it? | the refresh, about a second later |

From time to time, Elasticsearch makes sure that the segments are safely on the disk, then starts a clean translog. That's called a **flush**.

## Merges: joining and throwing away
<!-- bite: 0423f426-b355-465d-a3b8-78c6000b2731 -->

One segment a second means a lot of files. Search has to look in every one, so it gets slower.

In the background, Elasticsearch takes a few small segments and writes one bigger segment. While copying, it leaves out everything that was marked as deleted. Then it removes the small ones.

This is the moment your disk space really comes back. If you delete a million documents and the disk is still full, don't worry. The space returns after the merges.

## Step 1: make two segments
<!-- bite: 7919ecc5-3cb3-498a-bcb9-71d5affef3b4 -->

Make a test index where refreshes don't happen by themselves:

```sh
es PUT /test '{"settings":{
  "number_of_shards":1,
  "number_of_replicas":0,
  "refresh_interval":"-1"}}'
es POST /test/_bulk '{"index":{"_id":"1"}}
{"name":"Akara"}
{"index":{"_id":"2"}}
{"name":"Boli"}
'
es POST /test/_refresh
es PUT /test/_doc/3 '{"name":"Puff puff"}'
es POST /test/_refresh
```

Now look at the files:

```sh
es GET '/_cat/segments/test?v'
```

**Your guess:** how many segments are there, and how many dishes in each?

## Step 2: join them
<!-- bite: c19876a2-d785-4805-a45d-d9b9acb57d52 -->

There are two rows. Under `docs.count`, one says 2 and the other says 1. Two refreshes, two segments.

Now ask for a merge. You normally leave this to Elasticsearch, but we want to watch:

```sh
es POST '/test/_forcemerge?max_num_segments=1'
es GET '/_cat/segments/test?v'
```

One row, with 3 dishes: 2 + 1 = 3. If you still see the old rows too, call `_refresh` and look again.

![Two refreshes make a segment of 2 dishes and a segment of 1. A merge joins them into one segment of 3.](images/es-06-segments.svg)

## Step 3: save three dishes and pull the plug
<!-- bite: 10eb71b8-2cba-4373-a0fd-db3947561395 -->

Save three more, and don't refresh:

```sh
es POST /test/_bulk '{"index":{"_id":"4"}}
{"name":"Suya"}
{"index":{"_id":"5"}}
{"name":"Kilishi"}
{"index":{"_id":"6"}}
{"name":"Asun"}
'
es GET /test/_count
```

The count says 3, not 6, because the new ones aren't visible yet. Now crash it. `docker kill` stops it at once, with no time to say goodbye:

```sh
docker kill mama-put-es
docker start mama-put-es
```

Wait about a minute.

**Your guess:** what will the count be now?

## What came back
<!-- bite: 09d314be-65da-4ebf-9ddb-f8d031f1b7cc -->

```sh
es GET /test/_count
```

It says 6. The three dishes were never in a segment, and the memory was wiped. But they were in the translog, so Elasticsearch replayed them when it woke up.

And why can search see them now, when we never refreshed? Because starting up puts the replayed dishes into a segment.

![Three dishes are saved but can't be searched. After a crash, they come back from the translog.](images/es-06-translog.svg)

Clean up with `es DELETE /test`.

## The one-second wait, in slow motion
<!-- bite: 319452b1-f692-4f08-8186-79dbe6ff21ae -->

Say a refresh happens at exactly 1.0 second. Three dishes are saved at 0.2, 0.5 and 0.8 seconds.

- You search at **0.9**. How many do you find?
- You search again at **1.1**. How many now?

## Why the two searches disagree
<!-- bite: ba6e0cb2-e596-4ddf-90d9-1dd1fb01dcc1 -->

At 0.9 you find **0**. All three are saved and safe, but no refresh has happened yet.

At 1.1 you find **3**, because the refresh at 1.0 showed all of them at once.

Only 0.2 seconds passed between the two searches. Neither one was wrong.

![A search at 0.9 seconds finds nothing. The refresh comes at 1.0, and a search at 1.1 finds three dishes.](images/es-06-refresh-timing.svg)

## How many copies are on the disk?
<!-- bite: ce988cbf-a16d-45c6-814e-648ec2f59a62 -->

In real life you'll keep spare copies on other nodes, in case one computer dies. A spare copy is called a **replica**. It takes as much space as the original:

$$\text{copies on disk} = \text{documents} \times (1 + \text{replicas})$$

- Six dishes, no replica: $6 \times (1 + 0) = 6$.
- Six dishes, 1 replica: $6 \times (1 + 1) = 12$.
- Six dishes, 2 replicas: $6 \times (1 + 2) = 18$.

Each copy has its own segments and its own translog, on its own computer.

![Six dishes with no replica make 6 copies on disk. With one replica they make 12.](images/es-06-disk-copies.svg)

## Common pitfalls
<!-- bite: 3ffe58a3-8d7a-4d2a-8cb6-7c7f53a957d6 -->

1. **Thinking a refresh keeps your data safe.** It only makes it searchable. The translog is what keeps it safe.
2. **Refreshing after every save "to be sure".** You get thousands of tiny segments and a slow index, and no extra safety.
3. **Expecting space back right after deleting.** It comes back after a merge.
4. **Running `_forcemerge` on an index that is still changing.** It's heavy work, and you'd have to do it again. Leave merging to Elasticsearch.

## Check your understanding
<!-- bite: 5f0b4511-e332-4311-bade-4809de51f740 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3a42f7e5" -->
   You save a dish and Elasticsearch says it's saved. Half a second later, before any refresh, the power goes off. What happens to the dish?

   - [ ] It's lost, because it wasn't in a segment
   - [x] It comes back when Elasticsearch starts, from the translog
   - [ ] It comes back only if there was a replica
   - [ ] Half of it is saved

   <details><summary>Answer</summary>

   The change was written in the translog before you were told "saved". On startup, it's replayed.

   </details>

2. <!-- q: mcq id="b78e878f" -->
   Why does Elasticsearch merge segments?

   - [ ] To make saved dishes appear in search
   - [x] To have fewer files to search, and to really remove deleted documents
   - [ ] To protect data from a crash
   - [ ] To change the type of a field

   <details><summary>Answer</summary>

   Fewer files means less to look through. And only a merge leaves the deleted versions behind.

   </details>

3. <!-- q: mcq id="c9ac0e32" -->
   You delete 1 million old messages. The disk is still just as full. What's the most likely reason?

   - [ ] The delete failed
   - [x] They're only marked as deleted. The space comes back after a merge
   - [ ] Elasticsearch never frees space
   - [ ] The translog must be deleted by hand

   <details><summary>Answer</summary>

   Segments can't be changed, so a delete is only a mark. When the segments are merged, the marked documents are left out.

   </details>

4. <!-- q: mcq id="0e0fd259" -->
   Which of these can lose its contents when the power goes off?

   - [ ] A segment that has been flushed
   - [ ] The translog
   - [x] The in-memory buffer
   - [ ] A snapshot

   <details><summary>Answer</summary>

   Memory forgets when there's no power. That's the reason the translog exists.

   </details>

5. <!-- q: mcq id="f28317c6" -->
   How does Elasticsearch change the price of a dish that's already in a segment?

   - [ ] It opens the segment and edits the number
   - [x] It writes a new version in a new segment, and marks the old one as deleted
   - [ ] It deletes the whole segment
   - [ ] It can't, and gives an error

   <details><summary>Answer</summary>

   A finished segment never changes. The same idea is used in other databases, in what's called an LSM tree.

   </details>

## Check your understanding: worked problems
<!-- bite: 23906d9a-af72-4252-b7fb-9ea9961b53d7 -->

1. <!-- q: exact id="94af44ed" answer="13" -->
   Three segments have 8, 5 and 2 documents. Two of those documents are marked as deleted. All three are merged into one. How many documents does the new segment have?

   <details><summary>Answer</summary>

   13. There are 8 + 5 + 2 = 15 in total, and the 2 deleted ones are left out: 15 − 2 = 13.

   </details>

2. <!-- q: exact id="0b8a6889" answer="1200" -->
   An index has 400 documents and 2 replicas. How many document copies are on disk in total?

   <details><summary>Answer</summary>

   1200. That's 400 × (1 + 2) = 400 × 3 = 1200.

   </details>

3. <!-- q: open id="e447a20c" -->
   Your teammate calls `_refresh` after every save, "so that we don't lose data in a crash". What do you tell them?

   <details><summary>Answer</summary>

   Model answer: The refresh doesn't protect the data. The translog already does that, before Elasticsearch says "saved". Refreshing each time only makes lots of tiny segments, which slows everything down. If you just need to see the new document at once, read it by its id.

   </details>

4. <!-- q: open id="3a607f1e" -->
   Explain to a friend who doesn't write code why Elasticsearch writes a new page instead of correcting the old one.

   <details><summary>Answer</summary>

   Model answer: If you correct a page while people are reading it, they may see half of the old and half of the new. If you write a new page and tell people to ignore the old one, nobody is disturbed. Later, when it's quiet, you throw the old pages away.

   </details>

## Practice: follow one dish
<!-- bite: d01e6b92-2021-4122-84e3-2cba725da0bb -->

1. Make a `test` index with no automatic refresh.
2. Save two dishes and refresh. Then change the name of one, and refresh again.
3. Look at `_cat/segments`, at `docs.count` and `docs.deleted`. Where is the old version?
4. Force a merge and look again. Where is it now?
5. Draw the journey of the dish you changed on paper: notebook, memory, segment, merge.

**Done when** you've seen `docs.deleted` go from 1 to 0, and you can explain your drawing to somebody.

## Before moving on
<!-- bite: 095f9a26-dd93-4c5d-960c-24663fbbc37b -->

A save goes to the translog and to memory. A refresh turns the memory into a segment that search can read. Segments never change, and merges join them and throw away what's deleted. The translog keeps you safe, and the refresh makes you visible.

All of that is on one computer. What if that computer dies completely, disk and all?

**Previous:** [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: Refresh, Versions and Bulk, Worked]].

**Next:** [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]].

## Related
<!-- bite: f806a70f-2927-4a74-94d9-5231cb649075 -->

- [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]], the same idea in other databases.
- [[databases/09-storage-and-page-layout-1|09 — Storage and Page Layout 1: Pages and What Fits in Them]], how a database lays out its files.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 71fd9e21-6202-4494-b7f7-4855254a4a6e -->

**Level:** Beginner. **Covers:** the translog, the in-memory buffer, refresh, flush, segments, merges, a crash drill, and copies on disk. The commands haven't been run on a live server yet. The counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
