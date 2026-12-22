---
id: 63c8720a-fda5-4612-a590-988c0500de5f
---

# Operating It 2: Health, Allocation, Slow Log and ILM, Worked

**Practise reading the warning lights on a quiet day, so that you're calm on a bad one.**

## Before you start
<!-- bite: fd1fda06-48a3-45b5-b5e3-fcb1155d2d26 -->

You need:

- [[databases/engines/elasticsearch/13-operating-it-1|13 — Operating It 1: Health, Allocation, Slow Log and ILM]];
- Elasticsearch running with the six dishes, and the `es` shortcut from [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]].

**After this lesson you will be able to:**

1. turn a cluster yellow, find the reason, and fix it;
2. catch a search in the slow log;
3. decide which slow search to fix first;
4. write a plan that deletes old data.

**Not run yet:** these commands haven't been tried on a live server, so your replies may look slightly different.

## What we are doing
<!-- bite: f84a4c82-79d8-48ab-92a9-9e18398869c0 -->

You've learnt what the warning lights mean. But would you recognise one at two in the morning, with your phone ringing?

Let's cause each problem ourselves, look at it closely, then fix it. We'll always go in the same order: **see the sign, ask why, fix, check again.**

## Think of it like this
<!-- bite: b549c37c-d798-4d0c-84a1-1872b0ea9d68 -->

In school they do fire drills. The bell rings, everybody walks out, and there's no fire at all. It feels silly. But the day there's a real fire, nobody stands there asking where the door is.

**Where the picture stops working:** in a fire drill nothing burns. Here we really do break something small, and really fix it.

## Step 1: check that all is well
<!-- bite: d4799944-2126-49e3-bc9d-930f5743d7cf -->

```sh
es GET /_cluster/health
es GET '/_cat/indices?v'
```

The second one lists your indexes, one on each line, with the health of each. If you see yellow already, look at which index it is. It's probably one that you made without setting `number_of_replicas` to 0.

## Step 2: turn it yellow
<!-- bite: fa37d895-c283-48cf-817c-476bca888858 -->

Ask for a spare copy that has nowhere to go:

```sh
es PUT /dishes/_settings '{"number_of_replicas":1}'
es GET /_cluster/health
```

**Your guess:** can you still search the dishes?

**The answer:** yes. It's yellow, not red. The primary is fine, so every search works.

![Green: everything is in place. Yellow: a replica is waiting. Red: a primary is missing.](images/es-09-health-colours.svg)

## Step 3: ask why
<!-- bite: 8108c89f-3f03-4d12-802c-47b7aa377377 -->

Pretend you don't know the reason. Ask:

```sh
es GET /_cluster/allocation/explain '{"index":"dishes","shard":0,"primary":false}'
```

The reply is long. Look for these two:

- `can_allocate`: it says `no`.
- `deciders`: this is the list of rules that said no. Look at the `decider` name and the `explanation` beside it.

## Reading the reason
<!-- bite: c240b57f-cb53-4005-a5c7-4b44f42028ee -->

You should find `same_shard`, with an explanation saying that a copy of this shard is already on this node.

Now you know the fix. There are two choices: add a node, or stop asking for a spare. On a laptop, we do the second:

```sh
es PUT /dishes/_settings '{"number_of_replicas":0}'
es GET /_cluster/health
```

Did it turn green? Then you've finished the full round: sign, reason, fix, check.

![Two common reasons for no home: the node already has a copy, or its disk is too full.](images/es-09-allocation-explain.svg)

## Step 4: catch a slow search
<!-- bite: 627df41b-03f8-4f3b-befe-b147ebc02aed -->

Your searches are fast, because there are only six dishes. So we set the limit to 0, which means "write down everything":

```sh
es PUT /dishes/_settings '{"index.search.slowlog.threshold.query.warn":"0ms"}'
es GET /dishes/_search '{"query":{"match":{"name":"rice"}}}'
docker logs --tail 5 mama-put-es
```

Look for a line that mentions `slowlog`. It has the time it took, and the search itself.

Now turn it off again. `null` means "go back to normal":

```sh
es PUT /dishes/_settings '{"index.search.slowlog.threshold.query.warn":null}'
```

## Work through a real list
<!-- bite: 5a0292ea-93bf-4fbc-bc5b-0919dfd513c9 -->

Eight searches took these times, in milliseconds: 12, 45, 8, 130, 22, 250, 31, 60. The limit is 100 ms.

- Which ones are written down? 130 and 250. That's **2**.
- How much time did those two take together? $130 + 250 = \mathbf{380}$ ms.
- What if the limit were 50? Then 60 joins them, and you'd have 3.

![Of eight searches, two took 100 ms or more, so only those two are written down.](images/es-09-slow-log.svg)

Choose the limit before there's trouble. If it's too low, the log is full of noise. If it's too high, you miss the problem.

## Which one first?
<!-- bite: 6c33529b-5375-4df0-9a19-63d3c07fbccd -->

Three searches from one day:

| Search | Time each | Times a day | Total |
|---|---|---|---|
| Menu page | 40 ms | 50,000 | 2,000,000 ms |
| Evening report | 5,000 ms | 1 | 5,000 ms |
| Name search | 300 ms | 2,000 | 600,000 ms |

The report looks terrible, 5 whole seconds! But it runs once, and Mama Put can wait 5 seconds in the evening. The menu page is the one working your server hardest, even though it would never reach a 100 ms slow log.

So the slow log is a good start, but it isn't the full story. Ask how often, too.

## Step 5: when you're told to wait
<!-- bite: d8854a93-5768-40a7-842c-8023cffd4f4a -->

You send 10 bulk requests at once. 8 are accepted and 2 come back with 429. What do you have?

$$8 + 2 = 10$$

Nothing is missing. You know exactly which 2 to send again. If your dishes keep the same ids, sending one twice does no harm either.

![Ten bulk requests arrive together. Eight are accepted, and two are told to come back.](images/es-09-indexing-pressure.svg)

## How long to wait
<!-- bite: c8b6c550-94ac-4662-a0b9-ceabe50c7192 -->

A common way is to double the waiting time after each refusal:

| Try | Wait before it |
|---|---|
| 1 | none |
| 2 | 1 second |
| 3 | 2 seconds |
| 4 | 4 seconds |
| 5 | 8 seconds |

By the fifth try, you've waited $1 + 2 + 4 + 8 = 15$ seconds in total. Why double it? If the node is really struggling, asking every second only makes it worse. Give it room to breathe.

## Step 6: a plan for old logs
<!-- bite: 601d712b-8f18-4bb0-8c9d-39f7ef2a5437 -->

This plan starts a new index each day, or when a shard reaches 30 GB. It deletes an index 30 days after it stops being the newest:

```sh
es PUT /_ilm/policy/app_logs '{
  "policy": { "phases": {
    "hot": { "actions": {
      "rollover": { "max_age": "1d", "max_primary_shard_size": "30gb" } } },
    "delete": { "min_age": "30d", "actions": { "delete": {} } }
  } }
}'
es GET /_ilm/policy/app_logs
```

Starting a new index when the old one is big or old enough is called **rollover**. It's like starting a new notebook each term.

## Why cut logs into days?
<!-- bite: ba6d2446-1c6b-4949-b608-b06c112e1265 -->

Why not keep all the logs in one big index, and delete the old lines?

Think back to [[databases/engines/elasticsearch/10-how-it-stores-data|lesson 10]]. Deleting documents only *marks* them, and the space comes back later, after a lot of merging. But deleting a whole index just removes its files. It's quick, and the space is free at once.

So one index for each day, and you throw away the full day.

![The life of a log index: written while hot, kept cheaply while warm and cold, then deleted.](images/es-09-ilm-phases.svg)

This policy isn't attached to anything yet, so it won't touch your dishes. Remove it with `es DELETE /_ilm/policy/app_logs`.

## Common pitfalls
<!-- bite: 8723899a-a68b-4d65-a357-1f0133132351 -->

1. **Fixing before asking why.** Read the reason first. The wrong fix wastes your night.
2. **Setting the slow log to 0 and forgetting it.** On a busy server it writes a line for every search and fills the disk.
3. **Fixing the slowest search first.** Multiply by how often it runs.
4. **Trying again at once after a 429.** Wait, and wait longer each time.
5. **Putting ILM on data you need.** A delete phase really deletes. Never put it on your dishes.

## Things this lesson leaves out
<!-- bite: 354f7a23-725c-49a9-8e44-fd3c2a035a64 -->

A real server needs more care than this. You'd also want:

- passwords and a secure connection, which we turned off in [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|lesson 01]];
- a tool that watches the health and sends you a message, so that you don't have to look;
- enough memory, chosen by measuring your own searches.

Each of these is a big topic. For now, you know the signs and where to find them.

## Check your understanding: worked problems
<!-- bite: a8b6825b-7e35-43e5-ac9d-f8eb033979de -->

1. <!-- q: exact id="50b505cc" answer="3" -->
   The slow log limit is 80 ms. Six searches take 79, 80, 15, 210, 95 and 60 ms. How many are written in the log?

   <details><summary>Answer</summary>

   3. That's 80, 210 and 95. The one that took 79 is just under the limit.

   </details>

2. <!-- q: exact id="26db6d05" answer="7" -->
   You send 25 bulk requests. The first time, 18 are accepted and the rest get a 429. How many must you send again?

   <details><summary>Answer</summary>

   7, because 25 − 18 = 7. The other 18 are done.

   </details>

3. <!-- q: open id="9a458106" -->
   At night you get a message that the cluster is red. Write down the first three things you would do, in order.

   <details><summary>Answer</summary>

   Model answer: First, look at `/_cat/indices` to see which index is red, so I know what customers can't reach. Second, use allocation explain on its primary shard, to read the reason. Third, fix that reason, for example by bringing back a dead node. If the primary can't come back, I restore a snapshot or rebuild from PostgreSQL.

   </details>

4. <!-- q: open id="c94ef6cd" -->
   Search works, but nobody can save anything. The health is green. What do you check first, and why?

   <details><summary>Answer</summary>

   Model answer: The disk. When it's 95% full, Elasticsearch makes the indexes read-only, so searching works and saving fails. I'd free some space or add more, then check that saving works again.

   </details>

## Practice: be on duty
<!-- bite: f08a992b-358a-4616-9a40-ebf6216a960a -->

1. Ask a friend to break your cluster while you look away. They may change the replicas of either index.
2. Find which index it is, and why, using only the commands in this lesson.
3. Fix it, and check that it's green.
4. Write a short note about what happened: the sign, the reason, the fix.

**Done when** the cluster is green and your note would make sense to somebody who wasn't there.

## Before moving on
<!-- bite: f0e4b6c7-ae70-4d4f-b3a5-d4bcb7274b25 -->

You turned the light on, read the reason, and turned it off. You caught a search in the slow log, and you wrote a plan that throws away old logs by itself.

One thing is still missing. All this time, *you* have been putting the dishes into Elasticsearch by hand. In a real shop, the program must do that, every time the menu changes. How?

**Previous:** [[databases/engines/elasticsearch/13-operating-it-1|13 — Operating It 1: Health, Allocation, Slow Log and ILM]].

**Next:** [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]].

## Related
<!-- bite: 94b9171b-c835-4602-b7f8-13191ae6a081 -->

- [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], looking after any database.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 59fc0172-bb82-4e7d-befe-1c0af0421690 -->

**Level:** Beginner, part 2 of 2. **Covers:** causing and fixing a yellow cluster, allocation explain, the slow log, choosing what to fix, backing off after a 429, and an ILM policy. The commands haven't been run on a live server yet. The counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
