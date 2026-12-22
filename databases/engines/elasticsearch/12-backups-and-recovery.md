---
id: 9b5b365c-df27-4f61-9461-f0c365448173
---

# Backups and Recovery

**A backup you have never restored is only a hope.**

## Before you start
<!-- bite: 0d252701-1712-494e-9407-2b29fa5d3887 -->

You need:

- to know why a replica isn't a backup, from [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]];
- Docker, and the `es` shortcut from [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]].

**After this lesson you will be able to:**

1. take a backup of an index and bring it back;
2. rebuild an index with no backup at all;
3. check that what came back is really correct;
4. choose the right way when something goes wrong.

**Not run yet:** these commands haven't been tried on a live server, so your replies may look slightly different.

## What backup and recovery are
<!-- bite: ed03f2fb-8a37-428b-910f-382a60678de7 -->

In the last lesson, one wrong `DELETE` reached every replica. Everything gone in one second! So how do we get it back?

There are two ways:

1. **Restore**: bring back a copy that you saved earlier, somewhere else.
2. **Rebuild**: make the index again from the real records in PostgreSQL.

Getting your data back like this is called **recovery**. And since Mama Put's index is only a copy of the menu, she always has the second way.

## The word Elasticsearch uses
<!-- bite: 088de39f-5d67-4ddb-afa1-009b36f0f312 -->

Elasticsearch doesn't say "backup". It says **snapshot**:

> **A snapshot is a backup of a running cluster's indices, taken at a point in time and stored in a snapshot repository.**

Let's calm that sentence down:

1. **Running cluster**: This means you don't have to stop Elasticsearch to do it.
2. **Indices**: This is just the plural of index.
3. **At a point in time**: This means it holds the data as it was at that moment. Anything you add later isn't in it.
4. **Snapshot repository**: This is the place where snapshots are kept, such as a folder or online storage.

## Think of it like this
<!-- bite: caa3b58d-b788-44fd-9ac7-835b90f12753 -->

You're writing your project report on your laptop. Every evening you send a copy to your email.

One day the laptop falls into water. You open your email and download last night's copy. You lose only what you wrote today.

The email is the repository, and each copy you sent is a snapshot. And notice that you didn't keep the copy on the same laptop. It would have drowned too!

**Where the picture stops working:** each email holds the full report again. Elasticsearch is smarter. A new snapshot saves only the files that changed since the last one.

## Where we stopped
<!-- bite: 738030da-2abb-454a-b8c7-aa5e1877a0ca -->

We know how to survive a broken computer. Today we survive a mistake. We'll delete the dishes on purpose, twice, and bring them back in two different ways.

## Step 1: make a place for snapshots
<!-- bite: 5030243f-4229-4d0e-8b15-397b7f933e10 -->

Elasticsearch refuses to write to any folder that you didn't allow. So we start the container again with one more folder and one more setting. Your dishes are in the other volume, so they are safe:

```sh
docker rm -f mama-put-es
docker run --name mama-put-es -d \
  -p 19200:9200 \
  -v mama-put-es-data:/usr/share/elasticsearch/data \
  -v mama-put-es-backups:/backups \
  -e path.repo=/backups \
  -e discovery.type=single-node \
  -e xpack.security.enabled=false \
  -e ES_JAVA_OPTS="-Xms512m -Xmx512m" \
  docker.elastic.co/elasticsearch/elasticsearch:8.19.27
docker exec -u root mama-put-es chown elasticsearch /backups
```

`path.repo` means "you may write snapshots here." The last line makes Elasticsearch the owner of that folder. Without it, you get a "permission denied" error.

## Step 2: tell Elasticsearch about it
<!-- bite: 7cb139b6-aa2f-472c-9ae0-ae13ea22b13d -->

Wait about a minute, then give the place a name:

```sh
es PUT /_snapshot/my_backup '{"type":"fs","settings":{"location":"/backups"}}'
```

`fs` means file system, which is a normal folder. You should see `"acknowledged": true`.

In real life, you wouldn't keep it on the same computer. Remember the drowned laptop. Companies usually use online storage, such as Amazon S3.

## Step 3: take the snapshot
<!-- bite: b9d7a324-8ea0-4fbc-aad2-13559fe9cf4e -->

First count the dishes, so that you know what to expect later:

```sh
es GET /dishes/_count
```

Now take the snapshot:

```sh
es PUT '/_snapshot/my_backup/monday?wait_for_completion=true' '{"indices":"dishes"}'
```

We called it `monday`. Look for `"state": "SUCCESS"`.

## Step 4: bring it back under another name
<!-- bite: 6f804d72-a6c6-49e7-b793-95af2df01bcd -->

Don't delete anything yet! First check that the snapshot works. Restore it beside the original, with a different name:

```sh
es POST '/_snapshot/my_backup/monday/_restore?wait_for_completion=true' '{
  "indices":"dishes",
  "rename_pattern":"dishes",
  "rename_replacement":"dishes_restored"}'
es GET /dishes_restored/_count
```

**Your guess:** what will the count be?

## Now lose the original
<!-- bite: 0d8e418c-bdcc-483a-a7c7-990251ab5386 -->

It should be 6, the same as before. Only now do we trust the snapshot. So let's have our accident:

```sh
es DELETE /dishes_restored
es DELETE /dishes
```

Now bring back the real one:

```sh
es POST '/_snapshot/my_backup/monday/_restore?wait_for_completion=true' '{"indices":"dishes"}'
es GET /dishes/_count
```

Six dishes, back from the dead.

![A snapshot holds six dishes. The index is deleted, then restored, and the count is six again.](images/es-08-snapshot-restore.svg)

## Step 5: recover with no snapshot
<!-- bite: 7290a1b8-1ec8-4b15-86a8-077e60a428ec -->

Now a worse day. The index is gone, *and* the backups are gone too.

```sh
es DELETE /dishes
```

What do you still have? PostgreSQL, with the real menu. So you rebuild:

1. Create the index again, with its mapping (Step 2 of [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]]).
2. Read the dishes from PostgreSQL.
3. Put them in with a bulk request (Step 3 of [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]]).
4. Check the result.

Do it now.

## How big should each bulk request be?
<!-- bite: d74a6180-afd9-49fe-a9aa-6901bf103be7 -->

With six dishes, one request is enough. With a million, one request would be too heavy, so you send them in groups called **batches**:

$$\text{batches} = \left\lceil \frac{\text{documents}}{\text{batch size}} \right\rceil$$

The brackets mean "round up", because the last few still need a trip of their own.

## Counting batches
<!-- bite: e8c90ee7-76a4-43c3-a8b4-44324cb21391 -->

- 6 dishes, 2 at a time: $6 \div 2 = 3$ batches.
- 1000 products, 300 at a time: $1000 \div 300 = 3.33$, so 4 batches. The last one has only 100.
- 1,000,000 songs, 5000 at a time: $1000000 \div 5000 = 200$ batches.

![Six dishes put back in three batches of two.](images/es-08-rebuild-batches.svg)

## Step 6: check what came back
<!-- bite: 72428a2d-0da9-457f-a9b3-3d5a6d3ea42f -->

The count says 6. Are we done? Not yet. Six *wrong* dishes also count as 6.

So ask for more than the count:

```sh
es GET /dishes/_search '{
  "size":0,
  "aggs":{
    "available":{"terms":{"field":"available"}},
    "total_price":{"sum":{"field":"price"}}}}'
```

## What the numbers should be
<!-- bite: ae0051e5-79a6-4b40-a198-9950753f4675 -->

| Check | Should be |
|---|---|
| number of dishes | 6 |
| available | 5 |
| not available | 1 |
| all prices added up | 9900 |

![The four checks after a rebuild: 6 dishes, 5 available, 1 not available, and prices adding up to 9900.](images/es-08-verify-counts.svg)

Where do the right numbers come from? From PostgreSQL. You ask it the same questions and compare.

If one number is wrong, don't correct that one dish by hand. Something went wrong in the rebuild, so find it, fix it, and rebuild again.

## Restore or rebuild?
<!-- bite: 4c09ffd8-d179-4035-8083-e0773f3b772c -->

Both work. So which one do you choose?

| | Restore | Rebuild |
|---|---|---|
| Needs | a good snapshot | PostgreSQL |
| Speed | usually faster | slower when there's a lot of data |
| How fresh | as old as the snapshot | as fresh as PostgreSQL is now |
| If the mapping was wrong | brings the wrong mapping back | lets you fix it |

## Two situations to think about
<!-- bite: 14391314-b322-45b6-a332-f5fa36711f92 -->

**Situation 1.** A disk died this morning. The index has 500 GB, and you have last night's snapshot. What do you do?

**Situation 2.** You found out that `price` was guessed as `text` from the first day. What do you do?

## What I would do
<!-- bite: 8f35680f-7f8b-48c3-9edf-28cbb2d32498 -->

**Situation 1:** restore. Rebuilding 500 GB could take many hours. After that, copy today's changes from PostgreSQL.

**Situation 2:** rebuild. Every snapshot you have contains the same mistake, so restoring only brings it back.

![If there is a good snapshot, restoring is quick. If there isn't, PostgreSQL can always rebuild the index.](images/es-08-restore-vs-rebuild.svg)

## Common pitfalls
<!-- bite: 5439d0dc-9917-499f-aaae-eaf75a4437ad -->

1. **Never testing a restore.** Many people discover that their backup is broken on the day they need it. Test it on a quiet day.
2. **Keeping the backup on the same computer.** One accident takes both.
3. **Copying Elasticsearch's data folder by hand.** The files change while you copy, so you may get a broken copy. Use snapshots.
4. **Checking only the count.** Check a total or two as well.
5. **Deleting the old index before the new one is ready.** On a live site, build the new one beside it, check it, and only then switch.

## Check your understanding
<!-- bite: 7dcf1bc3-a2be-416e-8232-d8cc17222aee -->

Try each one before you open the answer.

1. <!-- q: mcq id="44c8567e" -->
   You took a snapshot on Monday. On Tuesday you added 2 dishes. On Wednesday you restored Monday's snapshot. What about the 2 dishes?

   - [ ] They are in the restored index
   - [x] They are missing, because the snapshot is from Monday
   - [ ] They are in the translog
   - [ ] The restore fails

   <details><summary>Answer</summary>

   A snapshot holds the data as it was at that moment. You must add the 2 dishes again, from PostgreSQL.

   </details>

2. <!-- q: mcq id="e8787059" -->
   The index is deleted, and the folder with all the snapshots is lost too. Can Mama Put get her search back?

   - [ ] No, it's gone forever
   - [x] Yes, by rebuilding it from PostgreSQL
   - [ ] Yes, from the replicas
   - [ ] Yes, by restarting Elasticsearch

   <details><summary>Answer</summary>

   The index was only a copy. As long as PostgreSQL has the menu, it can always be made again.

   </details>

3. <!-- q: mcq id="d919ebf2" -->
   After a rebuild the count is right, but the prices add up to 9600 and not 9900. What does that tell you?

   - [ ] Everything is fine, the count is what matters
   - [x] At least one price is wrong, so look for the cause and rebuild
   - [ ] One dish is missing
   - [ ] Elasticsearch needs a refresh

   <details><summary>Answer</summary>

   The number of dishes is right, but their contents aren't. That's why we check more than the count.

   </details>

4. <!-- q: mcq id="207e4a58" -->
   Where is the best place to keep snapshots of a real server?

   - [ ] In the same folder as the data
   - [ ] On another disk in the same computer
   - [x] In storage somewhere else, such as online storage
   - [ ] In the translog

   <details><summary>Answer</summary>

   If the whole computer is stolen or burns, both of its disks go with it.

   </details>

5. <!-- q: mcq id="f1f8544a" -->
   Every price in the index was saved as `text` by mistake. You have snapshots from every day. What should you do?

   - [ ] Restore the oldest snapshot
   - [ ] Restore the newest snapshot
   - [x] Create a new index with the right mapping, and rebuild from PostgreSQL
   - [ ] Add a replica

   <details><summary>Answer</summary>

   All the snapshots have the same wrong mapping. Only a rebuild lets you change it.

   </details>

## Check your understanding: worked problems
<!-- bite: 303da517-cf12-4d7d-b552-4bf54abf5cda -->

1. <!-- q: exact id="f506f2d1" answer="9" -->
   You must put 4200 products back, 500 at a time. How many batches is that?

   <details><summary>Answer</summary>

   9. 4200 ÷ 500 = 8.4, and you round up. The last batch has 200 products.

   </details>

2. <!-- q: exact id="0a2f5f23" answer="7600" -->
   PostgreSQL has four shoes at 1500, 2100, 1800 and 2200 naira. After a rebuild, what should a `sum` aggregation on `price` return?

   <details><summary>Answer</summary>

   7600. That's 1500 + 2100 + 1800 + 2200.

   </details>

3. <!-- q: open id="3a531a7e" -->
   Your friend says, "I don't need snapshots. I have 2 replicas." Explain the problem to them.

   <details><summary>Answer</summary>

   Model answer: Replicas save you when a computer breaks. But they copy every change, so if you delete something by mistake, it's deleted from the replicas too. A snapshot stays as it was, so you can go back to it.

   </details>

4. <!-- q: open id="1ff97bd2" -->
   You have a snapshot from last night, but the index was corrupted by a wrong program three days ago. Should you restore it? What will you do?

   <details><summary>Answer</summary>

   Model answer: No. Last night's snapshot already contains the bad data. I'd either restore a snapshot from before the wrong program ran and then add the changes since, or rebuild the index from PostgreSQL.

   </details>

## Practice: your own fire drill
<!-- bite: 3b9cf508-8d72-4553-b380-5e3688c5b5b7 -->

1. Take a snapshot called `drill` of `dishes` and `customers` together. (`"indices":"dishes,customers"`)
2. Delete both.
3. Start a timer. Restore them, then check both counts.
4. Stop the timer and write down how long it took.
5. Delete `dishes` once more, and rebuild it without the snapshot. Which was faster?

**Done when** you have 6 dishes and 5 customers, and two times written in your notebook.

## Before moving on
<!-- bite: e131bf78-7fb0-496e-a31e-598058df9367 -->

There are two ways back: restore a snapshot, or rebuild from the real records. Keep snapshots somewhere else, test them, and check more than the count.

You can now fix a disaster. But wouldn't it be nicer to see trouble coming *before* it becomes one?

**Previous:** [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]].

**Next:** [[databases/engines/elasticsearch/13-operating-it-1|13 — Operating It 1: Health, Allocation, Slow Log and ILM]].

## Related
<!-- bite: 2a5f406a-a819-42eb-b097-5b3fc8fc6439 -->

- [[databases/29-durability-and-recovery-1|29 — Durability and Recovery 1: Write-Ahead Logging and Checkpoints]], recovery in any database.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 5bc404a0-949a-460b-ab25-cda9f627b8e3 -->

**Level:** Beginner. **Covers:** snapshot repositories, taking and restoring a snapshot, rebuilding from PostgreSQL in batches, checking the result, and choosing between the two. The commands haven't been run on a live server yet. The counts and totals are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
