---
id: eec41c98-09db-4b8f-b249-b0c953e3521e
---

# Replication and Scaling

**If your data lives on only one computer, one bad day is enough to lose it.**

## Before you start
<!-- bite: 9b9e35d3-2502-44fe-ae10-90def8fcc96a -->

You need:

- to know what a segment and a translog are, from [[databases/engines/elasticsearch/10-how-it-stores-data|10 — How It Stores Data]];
- Elasticsearch running with the six dishes, and the `es` shortcut from [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]].

**After this lesson you will be able to:**

1. tell a shard from a replica;
2. explain why your laptop goes yellow when you ask for a spare copy;
3. work out how many shards an index needs;
4. say how many computers must agree before a decision is made.

**Not run yet:** these commands haven't been tried on a live server, so your replies may look slightly different.

## What replication and scaling are
<!-- bite: 5d577bad-22ca-4ee0-b291-7edfa43b0f7e -->

In the last lesson, the translog saved us from a crash. But the translog is on the disk. What if the disk itself dies?

Then you need another copy, on another computer. Making and keeping such copies is **replication**.

And there's a second problem. What if Mama Put grows so big that one computer can't hold all the data? Then you cut the data into pieces and share them between many computers. Growing like this is **scaling**.

So copies are for *safety*, and pieces are for *size*. Keep those two apart in your head, and this whole lesson becomes easy.

## The proper names
<!-- bite: 27d95348-84b7-417a-a1ac-367fffb5b6a8 -->

> **An index is split into primary shards, and each primary shard can have replica shards, which are full copies kept on other nodes.**

Not too bad this time, is it? Three words to unpack:

1. **Primary shard**: This is one piece of the index. Each document lives in exactly one of them.
2. **Replica shard**: This is a full copy of one primary shard.
3. **Node**: You know this one. It's one running copy of Elasticsearch, usually on its own computer.

Each shard, whether primary or replica, is a complete little search engine, with its own segments and its own translog.

## Think of it like this
<!-- bite: 2aef66bc-45ec-4acf-a4ab-7fd55f2d49ac -->

You have a very thick textbook, and it's too heavy for your bag. So you tear it into three parts and share them among three friends. Those parts are the primary shards. Together they make the whole book.

Now, what if one friend loses his part? The book is incomplete. So you photocopy each part, and give each photocopy to a *different* friend. Those are the replicas.

Why a different friend? If Musa holds both Part 1 and the photocopy of Part 1, and he loses his bag, both are gone.

**Where the picture stops working:** a photocopy doesn't change when the book changes. A replica does. Every change to the primary is sent to its replicas too.

## Where we stopped
<!-- bite: 830dc0af-9ffc-4569-8018-b7bf0a4d9cae -->

Mama Put's index is one primary shard with no replica, on one node. If your laptop's disk dies, it's gone. That's okay for learning, and because PostgreSQL has the real menu.

## Why a replica never sits beside its primary
<!-- bite: 3d5c8581-6977-447f-beb8-4bce660a051b -->

Elasticsearch will never put a replica on the same node as its primary. If that node dies, both would die, so the copy would be useless.

- **One node:** the replica has nowhere to go. It waits, and the health is yellow.
- **Two nodes:** the primary is on one and the replica is on the other. If either one dies, you still have a full copy.

If the node with the primary dies, the replica is promoted: it becomes the new primary, and work goes on.

![On one node the replica has no home, so the health is yellow. On two nodes, one can die and the data survives.](images/es-07-allocation.svg)

## Step 1: ask for a replica you can't have
<!-- bite: 8db2fae5-47f3-416f-8568-5fa1fcadf5fd -->

Tell the dishes index that you want one spare copy:

```sh
es PUT /dishes/_settings '{"number_of_replicas":1}'
es GET '/_cat/shards/dishes?v'
```

**Your guess:** you have one node. What will the second row say?

## Reading the shard list
<!-- bite: 465a4875-6708-49e8-a856-f2ef5da59447 -->

There are two rows now. Look at `prirep`, where `p` means primary and `r` means replica:

- the `p` row says `STARTED`;
- the `r` row says `UNASSIGNED`.

Check `es GET /_cluster/health` and you'll see yellow. Your dishes still work, because the primary is fine. Only the spare is homeless.

Put it back, and it turns green again:

```sh
es PUT /dishes/_settings '{"number_of_replicas":0}'
```

You can change the number of replicas at any time, like this.

## Counting the copies
<!-- bite: 9152dc27-7a03-4a42-81a6-8b44a9ce8f1e -->

How many shards does an index have in total?

$$\text{total shards} = \text{primaries} \times (1 + \text{replicas})$$

**Example 1.** Mama Put on a real server has 1 primary and 1 replica: $1 \times (1 + 1) = 2$ shards. Six dishes, held twice, make 12 documents on disk.

## Two more to try
<!-- bite: af15c46d-11da-49cd-80a0-45c0d4ce0baf -->

**Example 2.** 3 primaries and 1 replica each: $3 \times (1 + 1) = 6$ shards.

**Example 3.** 5 primaries and 2 replicas each: $5 \times (1 + 2) = 15$ shards.

![One primary and one replica make 2 shards, and six dishes become 12 documents on disk.](images/es-07-shard-copies.svg)

In Example 3, how many nodes can die without losing data? Each piece exists 3 times on 3 different nodes, so any 2 can die.

## You can't change the number of pieces
<!-- bite: 89a702ce-9aeb-4e42-bc2f-55b6b92b2f53 -->

Replicas can change at any time. But the number of **primary** shards is fixed on the day you create the index. Why?

Because Elasticsearch uses that number to decide where each document lives. It turns the document's id into a big number, divides it by the number of shards, and takes the remainder:

$$\text{shard} = \text{hash(id)} \bmod \text{number of primary shards}$$

Say an id turns into 17. With 3 shards, $17 \bmod 3 = 2$, so it lives in shard 2. If you suddenly had 5 shards, $17 \bmod 5 = 2$ is still fine, but an id of 18 would move from shard 0 to shard 3. Elasticsearch would look in the wrong place.

(**Hash** just means a fixed way to turn text into a number. **Mod** means the remainder after dividing.)

So if you chose badly, you make a new index with the right number and fill it again.

## How many shards do you need?
<!-- bite: f7189caf-6a5f-4d38-a30a-844f836fa538 -->

There's a simple rule that people start with: keep each shard between about 10 GB and 50 GB. We'll use 30 GB, the middle.

$$\text{primary shards} = \left\lceil \frac{\text{expected size}}{30} \right\rceil$$

Those strange brackets $\lceil\ \rceil$ mean "round up". You can't have half a shard.

## Working out the number of shards
<!-- bite: c3da9a6d-0d9a-40e5-9d25-bf983f34047f -->

**Example 1.** You expect 90 GB: $90 \div 30 = 3$. You need **3**.

**Example 2.** You expect 100 GB: $100 \div 30 = 3.33$. Round up, so you need **4**.

## And Mama Put?
<!-- bite: cc7cd72a-d4a9-407b-98e2-6af8f77816e4 -->

**Example 3.** Mama Put has six dishes. That's a few kilobytes, so $\text{almost } 0 \div 30$ rounds up to **1**.

![Mama Put needs 1 primary shard, 90 GB needs 3, and 100 GB needs 4.](images/es-07-shard-sizing.svg)

Many beginners choose 5 or 10 shards "for the future". Don't. Every shard uses memory, even when it's nearly empty. Start with 1, and measure as you grow.

## The jobs that nodes do
<!-- bite: 287fa16e-ab58-482f-b14c-4337a240486f -->

In a big cluster, nodes share the work. Each job is called a **role**:

- **Data node**: keeps the shards and searches them.
- **Master node**: makes decisions for the cluster, such as which node gets which shard.
- **Coordinating node**: takes your search, sends it to the right shards, and joins the answers.
- **Ingest node**: cleans or changes documents before they are saved.

Your laptop does all four by itself. What a hard worker!

![The four jobs of nodes: deciding, storing, joining answers, and preparing documents.](images/es-07-node-roles.svg)

## How many must agree?
<!-- bite: deffcb4b-772d-4904-9a10-649cbb59ca3a -->

Only one node leads at a time. But suppose the network breaks, and the nodes can't see each other. Could two groups each choose their own leader?

That would be a disaster, with two leaders giving different orders. It's called **split brain**. To stop it, a leader needs **more than half** of the votes:

$$\text{votes needed} = \left\lfloor \frac{n}{2} \right\rfloor + 1$$

The brackets $\lfloor\ \rfloor$ mean "round down".

## Counting votes
<!-- bite: e3c75ee8-dc7c-4fcc-b3d0-c8ee56d5b8cd -->

- **3 nodes:** $3 \div 2 = 1.5$, round down to 1, add 1. You need **2** votes. One node can die.
- **5 nodes:** $5 \div 2 = 2.5$, round down to 2, add 1. You need **3** votes. Two can die.
- **2 nodes:** $2 \div 2 = 1$, add 1. You need **2** votes. None can die!

That's why people run 3 nodes that can become leader, not 2. And two groups can never *both* have more than half.

## Common pitfalls
<!-- bite: 20b8969b-14e0-459b-a54a-2a3a56fcb13e -->

1. **Panicking at yellow on a laptop.** It means a spare copy has no home. Set replicas to 0.
2. **Calling a replica a backup.** If you delete a dish, it's deleted from the replica too, at once. Backups come in the next lesson.
3. **Making many shards for a small index.** They waste memory. Start with 1.
4. **Expecting to change the number of primaries later.** Plan before you create the index.
5. **Running two master nodes.** If one dies, the other can't make a majority. Use three.

## Check your understanding
<!-- bite: 1a70e1d6-050a-4127-8bbc-c8ac1fb40c11 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fe5bb706" -->
   An index has 1 primary shard. It has grown, and now you want 3. What do you do?

   - [ ] Change `number_of_shards` in the settings
   - [x] Create a new index with 3 primaries, and fill it again
   - [ ] Set the replicas to 3
   - [ ] Restart Elasticsearch

   <details><summary>Answer</summary>

   The number of primaries decides where each document lives, so it can't just be changed. Replicas can.

   </details>

2. <!-- q: mcq id="1fb46833" -->
   You have three nodes, and each index has 1 replica. One node burns. What happens to your data?

   - [ ] Half of it is lost
   - [x] Nothing is lost. The copies on the other nodes take over
   - [ ] Search works, but you can't read by id
   - [ ] It comes back only when the node is repaired

   <details><summary>Answer</summary>

   A replica never sits with its primary, so each piece still has a copy on another node. The replica becomes the new primary.

   </details>

3. <!-- q: mcq id="d0d5109c" -->
   Your app must hold more data than one computer's disk can take. What helps?

   - [ ] More replicas
   - [x] More primary shards, on more nodes
   - [ ] A faster refresh
   - [ ] More master nodes

   <details><summary>Answer</summary>

   Replicas are full copies, so they need *more* space. Shards cut the data into pieces, and each computer holds only some of them.

   </details>

4. <!-- q: mcq id="ea5223e0" -->
   There are 7 nodes that can become leader. How many votes does a leader need?

   - [ ] 3
   - [x] 4
   - [ ] 6
   - [ ] 7

   <details><summary>Answer</summary>

   7 ÷ 2 = 3.5. Round down to 3 and add 1, which gives 4. Up to 3 of them can die.

   </details>

5. <!-- q: mcq id="c8d7d2a7" -->
   Somebody deletes the `dishes` index by mistake. You have 2 replicas. Are you safe?

   - [ ] Yes, the replicas still have it
   - [x] No, the replicas are deleted too
   - [ ] Yes, but only for one second
   - [ ] Yes, if the health was green

   <details><summary>Answer</summary>

   A replica copies every change, and that includes a delete. Replicas protect you from broken computers, not from mistakes.

   </details>

## Check your understanding: worked problems
<!-- bite: e96daf5d-45f9-4e6f-a542-2efe54f0547d -->

1. <!-- q: exact id="fb5376e3" answer="5" -->
   You expect an index to reach 140 GB. With 30 GB for each shard, how many primary shards do you need?

   <details><summary>Answer</summary>

   5. 140 ÷ 30 = 4.67, and you round up.

   </details>

2. <!-- q: exact id="13868b8f" answer="12" -->
   An index has 4 primary shards and 2 replicas. How many shards are there in total?

   <details><summary>Answer</summary>

   12. That's 4 × (1 + 2) = 4 × 3 = 12.

   </details>

3. <!-- q: open id="7c110d46" -->
   Explain to a classmate the difference between a primary shard and a replica shard, using the textbook example or one of your own.

   <details><summary>Answer</summary>

   Model answer: Primary shards are the parts you get when you tear one book into pieces, so that no one person carries it all. Replicas are photocopies of those parts, kept by different people, so that nothing is lost if one person loses his bag. Pieces are for size, copies are for safety.

   </details>

4. <!-- q: open id="627f6448" -->
   A company runs 2 master nodes "so that if one dies, the other continues". What's wrong with that plan?

   <details><summary>Answer</summary>

   Model answer: With 2 nodes, a leader needs 2 votes. If one dies, only 1 vote is left, so no leader can be chosen and the cluster stops making decisions. With 3 nodes you still need 2 votes, so one can die.

   </details>

## Practice: plan a cluster
<!-- bite: 99eaadb8-ce5c-4703-ab5e-64342f0feaa8 -->

A music app expects 200 GB of songs' details. It wants to survive the loss of any one node.

1. How many primary shards does it need, at 30 GB each?
2. How many replicas?
3. How many shards is that in total?
4. How many GB will all the copies take?
5. How many master nodes, and how many votes?

**Done when** you have 7 primaries, 1 replica, 14 shards, 400 GB, and 3 master nodes with 2 votes.

## Before moving on
<!-- bite: f0014d82-fc3b-41a2-b5e9-8f3153cbe086 -->

Shards are pieces, for size. Replicas are copies, for safety. A replica never sits with its primary. You choose the number of primaries once, and a leader needs more than half the votes.

But you saw the hole in the plan. If somebody types `DELETE` by mistake, every replica obeys. Who will save us then?

**Previous:** [[databases/engines/elasticsearch/10-how-it-stores-data|10 — How It Stores Data]].

**Next:** [[databases/engines/elasticsearch/12-backups-and-recovery|12 — Backups and Recovery]].

## Related
<!-- bite: 40d56d5a-f0d3-4391-ad51-3c4b4c285639 -->

- [[databases/32-replication-and-scaling-1|32 — Replication and Scaling 1: Replication and Read Replicas]], the same ideas for any database.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 7888d2a9-5e3b-4c17-9a31-8a3d84701592 -->

**Level:** Beginner. **Covers:** primary and replica shards, where copies may live, why the number of primaries is fixed, sizing shards, node roles, and majority votes. The commands haven't been run on a live server yet, and nothing here was tried with more than one node. The arithmetic is checked in `scripts/diagrams/db_engines_elasticsearch.py`.
