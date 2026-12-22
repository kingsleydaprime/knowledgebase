---
id: 08147c59-b715-45d2-810e-b215a951c486
---

# Operating It 1: Health, Allocation, Slow Log and ILM

**Elasticsearch will tell you what's wrong with it, if you know which question to ask.**

## Before you start
<!-- bite: e4fc3717-9bec-4774-a7d3-b4623e402986 -->

You need:

- to know what primary and replica shards are, from [[databases/engines/elasticsearch/11-replication-and-scaling|11 — Replication and Scaling]].

**After this lesson you will be able to:**

1. read the three health colours;
2. ask why a shard has no home;
3. find slow searches;
4. say what a rejected request means;
5. let old data clean itself up.

## What operating it means
<!-- bite: 2082b652-04f7-40f9-946e-b933a5ce143a -->

So far you've built, searched and rescued an index. But who watches it at night when people are ordering food?

Keeping a system running well, day after day, is called **operating** it. It's a real job, and the person who does it must notice small problems before customers do.

The good news is that you don't have to guess. Elasticsearch gives you signs, and this lesson is about five of them:

| Sign | What it answers |
|---|---|
| Health | Is all my data in place? |
| Allocation explain | Why does this shard have no home? |
| Slow log | Which searches take too long? |
| Rejections | Am I sending too much at once? |
| Index lifecycle | What should happen to old data? |

## Think of it like this
<!-- bite: 43521d29-d867-4683-9db0-d779a27dd0f4 -->

Look at the dashboard of a car. There's a light for fuel, one for the engine, and one for the battery. A good driver doesn't open the engine every morning. They look at the lights. When one comes on, they ask, "Which one?" before they touch anything.

A bad driver hears a noise and starts changing parts.

**Where the picture stops working:** a car has only a light, and you still need a mechanic to tell you why. Elasticsearch can explain the reason in a sentence, if you ask.

## Where we stopped
<!-- bite: ffa21003-b4d8-499c-a64f-1e95b6978470 -->

We can bring the index back from a disaster. Now we learn to see trouble early.

## Health: three colours
<!-- bite: a4c31fc3-bc2f-4ce2-8192-c2256f05ae55 -->

You've seen green and yellow already. Here are all three:

- **Green**: every primary and every replica has a home.
- **Yellow**: all primaries are fine, but at least one replica has no home. All your data works. You just have less protection.
- **Red**: at least one *primary* has no home. Some data can't be reached right now.

![Green: everything is in place. Yellow: a replica is waiting. Red: a primary is missing.](images/es-09-health-colours.svg)

## How worried should you be?
<!-- bite: d9ac49b9-1971-4cf1-b4b1-862489b6ea03 -->

So yellow means "fix this soon", and red means "leave your food and come".

On your laptop, yellow with one node and one replica is normal. On a real server with three nodes, yellow means something has happened.

## Allocation explain: ask why
<!-- bite: 7dced931-334b-471a-a7f5-b20e58682d5a -->

The health is yellow. But *why* doesn't the replica have a home? Deciding which node gets which shard is called **allocation**, and you can ask for the reason:

```sh
es GET /_cluster/allocation/explain '{"index":"dishes","shard":0,"primary":false}'
```

In plain words: "Look at dishes, piece number 0, the replica. Why isn't it placed?"

## Two reasons you will meet often
<!-- bite: 02c18ce0-e76c-418f-ba05-484936fd991a -->

You'll usually meet one of these two reasons:

1. **`same_shard`**: this node already holds a copy of the same shard. The fix is to add a node, or ask for fewer replicas.
2. **`disk_threshold`**: this node's disk is too full. The fix is to free some space or add a disk.

![Two common reasons for no home: the node already has a copy, or its disk is too full.](images/es-09-allocation-explain.svg)

Read the reason first, then act. Adding a node won't clean a full disk.

## When the disk fills up
<!-- bite: ef058d61-7491-4843-b9ac-afdb137f4d6e -->

A full disk is one of the most common troubles, so Elasticsearch starts protecting itself early. It has three lines, called **watermarks**, like the marks on a wall that show how high a flood came:

| Disk used | What Elasticsearch does |
|---|---|
| 85% | stops putting new copies on that node |
| 90% | tries to move shards away from it |
| 95% | makes the indexes on it read-only |

These are the normal settings, and they can be changed. At 95%, your app suddenly can't save anything, even though search still works. If saving stops but searching doesn't, check the disk first.

## Slow log: which searches take too long?
<!-- bite: 90d38a8c-ddf3-4d55-8bc6-cfeb0c21522b -->

A customer says, "The search is slow." Which search? There were ten thousand today.

The **slow log** writes down only the searches that took longer than a limit you choose. You set it on the index:

```sh
es PUT /dishes/_settings '{"index.search.slowlog.threshold.query.warn":"100ms"}'
```

Now any search that takes 100 milliseconds or more gets a line in the log. (There are 1000 milliseconds in a second.) It's off until you set it.

![Of eight searches, two took 100 ms or more, so only those two are written down.](images/es-09-slow-log.svg)

## Which slow search do you fix first?
<!-- bite: 8f234adb-0e9e-4e0c-ac3c-49701b535f64 -->

Not always the slowest! Look at these two:

- Search A takes 900 ms, and runs 3 times a day: $900 \times 3 = 2700$ ms.
- Search B takes 150 ms, and runs 10,000 times a day: $150 \times 10000 = 1500000$ ms.

Search B uses 1500 seconds a day, and Search A uses less than 3. Fix B first. Multiply the time by how often it happens, and the biggest total wins.

## Rejections: too much at once
<!-- bite: 61554763-6b33-4c1d-92e4-3559e6a297a5 -->

You send bulk request after bulk request, as fast as you can. After some time, one comes back with error **429**, "too many requests". Did you lose data?

No. Elasticsearch has said, "My hands are full. Bring this one again." It refuses early, on purpose, so that it doesn't fall over with everybody's work in its hands. The name for this protection is **indexing pressure**.

## What your program should do
<!-- bite: 2b08b8e9-2460-48f9-877b-4456722e6525 -->

What should your program do?

1. Wait a little, and send the same request again.
2. If it's refused again, wait longer each time. This is called **backoff**.
3. If it keeps happening, send smaller batches.

![Ten bulk requests arrive together. Eight are accepted, and two are told to come back.](images/es-09-indexing-pressure.svg)

The real mistake is a program that ignores the 429. That's how data gets lost.

## Index lifecycle: what to do with old data
<!-- bite: 08defd13-c41a-4a10-8d64-d424b777502f -->

Some data gets old and useless. Think of an app's **logs**, which are the notes it writes about everything it does. Today's logs matter a lot. Last week's matter a little. Last year's? Nobody will ever open them, but they fill the disk.

**Index lifecycle management**, or **ILM**, does the cleaning for you. You write the plan once, using these phases:

1. **Hot**: new data. It's written and searched a lot.
2. **Warm**: no longer written, but still searched.
3. **Cold**: hardly searched. It can sit on slow, cheap disks.
4. **Frozen**: almost never searched.
5. **Delete**: gone.

## Not every index needs a lifecycle
<!-- bite: 9fb9172a-bac9-43f6-9049-463822c8f87e -->

You don't have to use them all. Many teams use only hot and delete.

![The life of a log index: written while hot, kept cheaply while warm and cold, then deleted.](images/es-09-ilm-phases.svg)

And Mama Put's dishes? No! A dish isn't useless because it's old. Jollof rice is older than all of us. ILM is for data that loses value with time.

## Terms used in this lesson
<!-- bite: c1cc97a8-c925-43cd-af39-58bffcc24016 -->

1. **Operating**: This is looking after a running system every day.
2. **Allocation**: This is deciding which node holds which shard.
3. **Watermark**: This is a limit on how full a disk may get before Elasticsearch reacts.
4. **Slow log**: This is a record of searches that took longer than your limit.
5. **Indexing pressure**: This is the protection that refuses new work when a node is too busy.
6. **Backoff**: This is waiting a little longer after each refusal.
7. **ILM**: This is index lifecycle management, a plan that moves and deletes old data by itself.

## Check your understanding
<!-- bite: 247632c3-996b-462a-be0a-efe405a6fdcf -->

Try each one before you open the answer.

1. <!-- q: mcq id="e3dc2803" -->
   A cluster with three nodes has always been green. This morning it's yellow. What does that mean?

   - [ ] Some data is lost
   - [x] All the data still works, but at least one replica has no home
   - [ ] A primary is missing
   - [ ] Nothing, yellow is always normal

   <details><summary>Answer</summary>

   On a laptop with one node, yellow can be normal. On three nodes that were green yesterday, something changed. Maybe one node is down.

   </details>

2. <!-- q: mcq id="d19e7280" -->
   Allocation explain says `disk_threshold` for a node. What's the right fix?

   - [ ] Ask for more replicas
   - [x] Free some disk space, or add more
   - [ ] Restart Elasticsearch
   - [ ] Change the mapping

   <details><summary>Answer</summary>

   The reason is a disk that's too full. Another replica would need even more space.

   </details>

3. <!-- q: mcq id="a168397d" -->
   The slow log limit is 200 ms. Five searches take 180, 200, 90, 450 and 199 ms. How many are written in the log?

   - [ ] 1
   - [x] 2
   - [ ] 3
   - [ ] 5

   <details><summary>Answer</summary>

   Only 200 and 450 are at the limit or above it.

   </details>

4. <!-- q: mcq id="51520e49" -->
   Your program sends a bulk request and gets error 429. What should it do?

   - [ ] Report that the data is lost
   - [ ] Ignore it and send the next one
   - [x] Wait a little, then send the same request again
   - [ ] Send it at once, ten more times

   <details><summary>Answer</summary>

   The node is busy and refused politely. If you ignore it, those documents are never saved. If you hammer it, you make things worse.

   </details>

5. <!-- q: mcq id="7588928e" -->
   Which of these is the best one for ILM?

   - [ ] The dishes on a menu
   - [ ] The customers of a shop
   - [x] The records of every request to a website
   - [ ] The list of states in Nigeria

   <details><summary>Answer</summary>

   Website records pile up every day and lose their value with time. The others don't become useless with age.

   </details>

## Before moving on
<!-- bite: 930f2739-dd0e-41b0-af17-b57d78a248f4 -->

Green, yellow and red tell you if your data has a home, and allocation explain tells you why not. The slow log finds slow searches, a 429 means "come again", and ILM cleans up data that gets old.

In the next lesson, you'll turn on each of these lights yourself, then turn them off again.

**Previous:** [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]].

**Next:** [[databases/engines/elasticsearch/14-operating-it-2|14 — Operating It 2: Health, Allocation, Slow Log and ILM, Worked]].

## Related
<!-- bite: 3c4b96b3-5dbc-4fdf-bbaf-abcee0ac455f -->

- [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], looking after any database.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: c173cb47-b967-4568-8325-a8b8f7671d98 -->

**Level:** Beginner, part 1 of 2. **Covers:** health colours, allocation explain, disk watermarks, the slow log, rejected requests, and index lifecycle management. On a real server, the password and secure connection from [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|lesson 01]] stay on. The counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
