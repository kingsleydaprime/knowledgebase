---
id: 34733676-30d1-4b43-9b6a-d907ec9ac22a
---

# Cloud Databases

**The machine under a database will die one day, and a good cloud database makes sure that nobody notices.**

## Before you start
<!-- bite: 9e64fd31-2b50-4986-a4fe-c7706fcbd1f6 -->

- You know what the cloud is, and what regions and availability zones are: [[devops/08-cloud/01-cloud-fundamentals|Cloud Fundamentals]].
- You know what a database does, and what a table and a key are: [[databases/00-what-a-database-is-1|What a Database Is 1]].

**After this lesson you will be able to:**

1. Say what the provider does for you in a managed database, and what is still your job.
2. Choose a kind of database for a job, with a reason.
3. Work out downtime, lost data and the number of read replicas.
4. Split data over several machines, and decide between paying by the hour and paying by the request.

## What a cloud database is
<!-- bite: 1a6d611f-7bd5-4d7f-8300-26160bba8739 -->

Halima runs PayFees, an app with which parents pay school fees. She rents a virtual machine, and installs PostgreSQL on it by herself. It works. Then one Sunday night the disk fills up, and on Monday morning 300 parents can't pay. The backup? She has been meaning to set that up.

Must every small company have somebody awake at 2 a.m. for the database? No. You can rent that person too.

> **A cloud database is a database that runs on a cloud provider's machines and is used over a network. When the provider also installs, patches, backs up and repairs it, it is called a managed database, or database as a service (DBaaS).**

Don't mind the long name. The important word is **managed**: you use the tables, and somebody else worries about the machine under them.

It is still the same PostgreSQL inside, and your SQL doesn't change. What changes is who gets the phone call.

## Think of it like this
<!-- bite: c619cf1f-2940-4f87-b659-c7bd37e206f8 -->

You can own a house, or you can rent a serviced flat. In your own house, when the pump dies on Sunday, you look for a plumber. In the serviced flat you call the front desk, and the water comes back. You pay more every month, and you can't knock down a wall.

But the caretaker doesn't choose your visitors. If you leave your door open and somebody carries your television away, that is your own problem.

Where it stops matching: a flat has one kitchen. A database can have many copies of itself, in different buildings, and all of them must agree on what is in the pot.

## Terms used for cloud databases
<!-- bite: 56c28568-adf0-44a8-b085-5ca7c86a533f -->

1. **Instance**: This is one running database machine.
2. **Replica**: This is a copy of the database on another machine, which is kept up to date.
3. **Primary**: This is the copy that takes the writes.
4. **Failover**: This is making a replica the new primary when the old one dies.
5. **Shard**: This is also called a **partition**. It is one slice of the data, on its own machine.
6. **RPO (recovery point objective)**: This is how much data, measured in time, you can bear to lose.
7. **RTO (recovery time objective)**: This is how long you can bear to be down.
8. **Latency**: This is the time between asking and getting the answer.

## Who does what?
<!-- bite: 694698e8-c0c8-4f1a-a8ac-d68b94c8d28c -->

| Job | On your own machine | Managed | Serverless |
| :-- | :-- | :-- | :-- |
| Hardware and power | provider | provider | provider |
| Installing and patching | **you** | provider | provider |
| Backups and failover | **you** | provider, if you switch it on | provider |
| Choosing the machine size | **you** | **you** | nobody |
| Tables, indexes and slow queries | **you** | **you** | **you** |
| Who may read what | **you** | **you** | **you** |

Read the last two rows again. No provider will ever fix a missing index, or a password that is written in the code. And look at "if you switch it on". Many people find out about that one on the day of the accident.

![Three towers of jobs, for your own machine, a managed database and a serverless one. The part that you do gets smaller each time, but the tables and the access are yours in all three.](../images/cd-who.svg)

## The families
<!-- bite: abaa0a28-9d1c-48f4-a3c7-bf9000546883 -->

| Family | It keeps | Good for | AWS, Azure, Google |
| :-- | :-- | :-- | :-- |
| **Relational** | tables with rules, joined with SQL | money, orders, anything that must add up | RDS and Aurora, Azure SQL Database, Cloud SQL |
| **Key-value** | one value for one key | sessions, carts, very many simple reads | DynamoDB, Cosmos DB, Bigtable |
| **Document** | a whole form in one piece | profiles and catalogues whose shape differs | DocumentDB, Cosmos DB, Firestore |
| **In-memory** | small things, in memory | a cache in front of a slower database | ElastiCache, Azure Managed Redis, Memorystore |
| **Warehouse** | years of history, stored by column | reports over millions of rows | Redshift, Microsoft Fabric, BigQuery |

You don't need to memorise the product names. They are the same five shelves in three shops. And one app often uses two or three of them: PayFees keeps its payments in a relational database and its login sessions in memory.

## Choosing one on one page
<!-- bite: 7296cc5d-9825-415f-85e5-4f79b6ed10e3 -->

1. **Does it have to add up?** Money, stock, marks: relational. Stop here, unless you have a strong reason.
2. **Do you always ask by one key, very many times a second?** Key-value.
3. **Does every record have a different shape?** Document.
4. **Do you add up millions of old rows?** Copy them to a warehouse. Don't run the yearly report on the database that takes the payments.
5. **Is the same thing read again and again?** Put a cache in front.

Then ask three more:

- How much can we lose (RPO), and how long can we be down (RTO)?
- Which country must the data stay in? Nigeria's data protection law has rules for sending personal data abroad.
- How hard is it to leave? PostgreSQL runs everywhere. DynamoDB runs at Amazon.

**Trap:** "we will be very big one day" is not a reason to begin with something complicated. One good relational machine carries most companies for years.

## When the machine dies: a standby
<!-- bite: 96b4fafc-6e3c-4d6b-a9ac-f992e2f3a313 -->

A managed database can keep a **standby**, a second copy in another availability zone. Each write goes to both before the app hears "saved". When the primary dies, the standby takes over in about a minute, and the address stays the same.

![The app writes to a primary database in zone A, and every write is copied to a standby in zone B. When zone A fails, the same address leads to zone B.](../images/cd-standby.svg)

How much does it help? **Availability**, $A$, is the part of the time in which it works. If two copies fail by separate accidents, you are only down when both are down at the same time:

$$A_{\text{pair}} = 1 - (1 - A)^2, \qquad \text{downtime} = (1 - A) \times \text{time}$$

- $1 - A$ is the part of the time in which one copy is down.
- A year has 8,760 hours.

## Worked example 1: one copy or two?
<!-- bite: e2dfa1cb-a25d-446a-b511-16af36832b6b -->

**What we know:** one machine works 99.5% of the time, so $A = 0.995$; one year is 8,760 h. **What we want:** downtime with one $= ?$, and with a pair $= ?$

$$\begin{aligned}
\text{downtime} &= (1 - A) \times \text{time} &&\text{put the values in} \\
\text{downtime} &= (1 - 0.995) \times 8760 &&\text{subtract} \\
\text{downtime} &= 0.005 \times 8760 &&\text{multiply} \\
\text{downtime} &= \mathbf{43.8 \text{ h}}
\end{aligned}$$

$$\begin{aligned}
A_{\text{pair}} &= 1 - (1 - A)^2 &&\text{put the value in} \\
A_{\text{pair}} &= 1 - (1 - 0.995)^2 &&\text{subtract in the bracket} \\
A_{\text{pair}} &= 1 - 0.005^2 &&\text{square} \\
A_{\text{pair}} &= 1 - 0.000025 &&\text{subtract} \\
A_{\text{pair}} &= \mathbf{0.999975}
\end{aligned}$$

$$\begin{aligned}
\text{downtime} &= (1 - A_{\text{pair}}) \times \text{time} &&\text{put the values in} \\
\text{downtime} &= (1 - 0.999975) \times 8760 &&\text{subtract} \\
\text{downtime} &= 0.000025 \times 8760 &&\text{multiply} \\
\text{downtime} &= \mathbf{0.219 \text{ h}}
\end{aligned}$$

From almost two days a year to 13 minutes. Real life is not as kind, because some accidents hit both copies: a wrong setting, a bad release, an unpaid bill. That is why providers promise less than this sum.

## A copy is not a backup
<!-- bite: 4ac66c6e-cdec-4b3c-a63e-a5fb086a29ab -->

An intern types `DELETE FROM payments` and forgets the `WHERE`. The primary obeys. And the standby? It copies everything faithfully, in a few milliseconds. Now you have two empty tables.

A standby protects you from a dead machine. Only a **backup** protects you from a living person. Managed databases give two kinds:

- a **snapshot**, a full copy at one moment, for example every night;
- **point-in-time recovery**, which also saves the log of changes every few minutes. You can go back to 14:32, one minute before the intern.

![A line of time. The last backup is on the left, the accident is in the middle, and the system works again on the right. The gap before the accident is the lost data, RPO, and the gap after it is the time that you are down, RTO.](../images/cd-rpo.svg)

A backup that you have never restored is only a hope. Practise the restore, and time it. That time is your real RTO.

## Worked example 2: what do we lose?
<!-- bite: 27407a2e-3387-4a2f-ab21-7af7dfbf51f6 -->

PayFees gets 200 payments an hour. The snapshot is taken at 02:00, and the accident happens at 17:00.

**What we know:** 200 payments an hour; the gap is 15 h with the snapshot alone, and at most 5 minutes with the log. **What we want:** lost payments $= ?$ for each

$$\begin{aligned}
\text{lost} &= \text{rate} \times \text{gap} &&\text{put the snapshot's gap in} \\
\text{lost} &= 200 \times 15 &&\text{multiply} \\
\text{lost} &= \mathbf{3000}
\end{aligned}$$

Five minutes is one twelfth of an hour:

$$\begin{aligned}
\text{lost} &= \text{rate} \times \text{gap} &&\text{put the log's gap in} \\
\text{lost} &= 200 \times \dfrac{1}{12} &&\text{multiply} \\
\text{lost} &= \dfrac{200}{12} &&\text{divide} \\
\text{lost} &= 16.7 &&\text{round to whole payments} \\
\text{lost} &= \mathbf{17}
\end{aligned}$$

3,000 angry parents, or 17 phone calls. If even 17 is too many, you need the standby that confirms each write, and an RPO of zero.

## Many readers: read replicas
<!-- bite: 214e6d72-790c-4f39-bd42-4a5df344fe37 -->

On the first day of term everybody opens the app to see what they owe. Those are **reads**, and reads are easy to share. Make more copies, let the primary take the writes, and send the reads to the copies:

$$n = \dfrac{\text{reads a second}}{\text{reads one copy may carry}}$$

Round $n$ **up**, and don't fill a machine to the top. We plan for about 70% of what it can do, because the last 30% is for the bad day.

The price is **lag**. The copy hears about a write a moment later. A parent pays, the page reloads from a copy, and it says "you owe ₦85,000". You can imagine the phone call. So let a person read their **own** new data from the primary, and everything else from the copies. Data that becomes right after a moment is called **eventually consistent**.

## Worked example 3: how many copies?
<!-- bite: 9a9f7206-b6a3-43eb-8b4f-50c64b229efb -->

**What we know:** 9,000 reads a second; one copy can do 2,500, and we use 70% of it. **What we want:** $n = ?$

$$\begin{aligned}
\text{load for one} &= \text{limit} \times \text{part used} &&\text{put the values in} \\
\text{load for one} &= 2500 \times 0.7 &&\text{multiply} \\
\text{load for one} &= \mathbf{1750}
\end{aligned}$$

$$\begin{aligned}
n &= \dfrac{\text{reads a second}}{\text{load for one}} &&\text{put the values in} \\
n &= \dfrac{9000}{1750} &&\text{divide} \\
n &= 5.14 &&\text{round up} \\
n &= \mathbf{6}
\end{aligned}$$

**Your turn.** After the first week it falls to 3,000 reads a second. How many are enough now?

<details><summary>Check</summary>

**What we know:** 3,000 reads a second, 1,750 for each copy. **What we want:** $n = ?$

$$\begin{aligned}
n &= \dfrac{\text{reads a second}}{\text{load for one}} &&\text{put the values in} \\
n &= \dfrac{3000}{1750} &&\text{divide} \\
n &= 1.71 &&\text{round up} \\
n &= \mathbf{2}
\end{aligned}$$

</details>

## Too many writes: sharding
<!-- bite: 147af862-c953-4a7a-8a82-a4165bc56984 -->

A copy doesn't help with writes, because every copy must do every write. When one machine can't keep up, **split** the data. Each machine keeps a part of the schools, and this is called sharding. The simplest rule uses the remainder of a division:

$$\text{shard} = \text{school number} \bmod n$$

- $\bmod$ means "the remainder after dividing by".
- $n$ is the number of shards.

School 1047 with 4 shards: $4 \times 261 = 1044$, and 3 is left. So it lives on shard 3.

![Four databases numbered 0 to 3. School 1047 leaves the remainder 3 and goes to shard 3, and school 1048 leaves 0 and goes to shard 0.](../images/cd-shards.svg)

**Choose the key carefully.** If you split by the date, today's shard gets all the work, and the others sleep. That is a **hot shard**. And a question that needs every school must now ask every shard. So sharding is the last step: first indexes, then a bigger machine, then replicas and a cache, and only then shards.

## Worked example 4: one more shard
<!-- bite: c4e1e794-ecb7-4535-9966-2d22435bfd55 -->

PayFees grows from 4 shards to 5. Where does school 1047 live now?

**What we know:** school 1047, $n = 5$. **What we want:** shard $= ?$

$$\begin{aligned}
\text{shard} &= \text{school number} \bmod n &&\text{put the values in} \\
\text{shard} &= 1047 \bmod 5 &&\text{take away 5 × 209, which is 1045} \\
\text{shard} &= \mathbf{2}
\end{aligned}$$

It has to move from shard 3 to shard 2. And it isn't alone. This small program counts all the schools that must move. Save it as `shards.py`, and run it with `python3 shards.py`:

```python
from hashlib import sha256

def by_remainder(key, n):
    return key % n

def by_score(key, n):                       # each shard gives the key a score; the best one wins
    return max(range(n), key=lambda s: sha256(f"{key}/{s}".encode()).hexdigest())

keys = range(10_000)
for name, place in (("remainder", by_remainder), ("best score", by_score)):
    moved = sum(place(k, 4) != place(k, 5) for k in keys)
    print(f"{name}: {100 * moved / len(keys):.0f}% of the schools must move")
```

It prints:

```text
remainder: 80% of the schools must move
best score: 20% of the schools must move
```

With the remainder, 4 schools of every 5 are in the wrong place. With the second rule only the new shard's own share moves, one in five. The idea is called **rendezvous hashing**, and its better-known cousin is **consistent hashing**. Managed key-value databases do something like this for you, and that is a big part of what you pay for.

## When the line between two copies is cut
<!-- bite: a835b5f5-1bfc-40da-8e6c-049b76a14938 -->

Two copies, one in Lagos and one in Abuja, and somebody digs through the cable. A parent in Abuja wants to pay. What should the Abuja copy do?

- **Refuse**, because it can't ask Lagos if the bill is already paid. The data stays right, and the app is down.
- **Accept**, and sort it out later. The app is up, and for a while the two copies disagree.

There is no third answer. This is the **CAP theorem**: when the network between the copies is cut, a database must choose between **consistency** (everybody sees the same data) and **availability** (everybody gets an answer).

So choose for each kind of data. Refuse a payment rather than take it twice. But the number of likes on a photo? Accept it, and nobody will ever know.

![Two databases with a cut cable between them. One path leads to refuse: right data, but down. The other leads to accept: up, but the copies disagree.](../images/cd-cap.svg)

## Worked example 5: pay by the hour, or by the request?
<!-- bite: 1de67c7f-00cd-4eea-ae65-dd5697f804c0 -->

An instance costs the same whether it works or sleeps. A serverless database charges for each request, and nothing for sleeping. They cost the same at

$$\text{requests} = \dfrac{\text{price of the instance for a month}}{\text{price of one request}}$$

Below that number, pay by the request. Above it, take the instance.

(The prices are made up, but of the right size.)

**What we know:** the instance costs \$120 a month; a million requests cost \$1. **What we want:** requests a month at which they are equal $= ?$

$$\begin{aligned}
\text{millions} &= \dfrac{\text{instance}}{\text{price of a million}} &&\text{put the values in} \\
\text{millions} &= \dfrac{120}{1} &&\text{divide} \\
\text{millions} &= \mathbf{120 \text{ million a month}}
\end{aligned}$$

A month has about 2.6 million seconds, so that is about 46 requests in every second, day and night. PayFees gets 15 million a month, and most of them come in three weeks of the year. Serverless would cost it \$15.

![Cost against requests. The instance is a level line at 120 dollars. The serverless line rises from zero and crosses it at 120 million requests a month.](../images/cd-cost.svg)

## Keeping it safe
<!-- bite: 0700fc4e-e3ba-4dc8-8e06-82b0f2697270 -->

1. **Not on the public internet.** Put it in a private network, where only your app can reach it.
2. **Encrypt** it on the disk and on the wire. It is usually one tick, so tick it.
3. **No shared admin password.** Give each program its own user with only the rights it needs, and keep the password in a [[devops/06-secret-management/index|secret manager]].
4. **A connection pool.** A database can only hold some hundreds of connections. A thousand small functions that each open their own will knock it down.
5. **Watch it.** Alarm on a filling disk, on slow queries, on lag, and on a backup that failed.

## Common pitfalls
<!-- bite: 7b60e31f-1cd2-4d7c-bbb5-868917613e97 -->

1. **Calling a replica a backup.** It copies your mistakes too.
2. **Never testing a restore.**
3. **Rounding the number of copies down.** 5.14 means 6.
4. **Sharding on the first day.** Most apps never need it.
5. **Reports on the live database.** One big question can make all the small ones wait.
6. **Believing that "managed" means "safe".** Who may read the data is still your job.

## Check your understanding
<!-- bite: 55ae4602-0514-449d-aef9-23f5a2b5494b -->

1. <!-- q: mcq id="4afcd4d6" -->
   In a managed database, which job is still yours?

   - [ ] Replacing a broken disk
   - [ ] Installing security patches
   - [x] Adding an index for a slow query

   <details><summary>Answer</summary>

   The index. The provider looks after the machine and the software, and you look after your tables, your queries and who may read them.

   </details>

2. <!-- q: gap id="c24e4e2c" answers="RPO|recovery point objective;RTO|recovery time objective" -->
   How much data you can bear to lose is the ___. How long you can bear to be down is the ___.

   <details><summary>Answer</summary>

   RPO (recovery point objective), and RTO (recovery time objective).

   </details>

3. <!-- q: mcq id="ebbf5e75" -->
   Somebody deletes a table by mistake at 14:33. What brings it back?

   - [ ] The standby in the other zone
   - [ ] A read replica
   - [x] Point-in-time recovery to 14:32

   <details><summary>Answer</summary>

   Point-in-time recovery. The standby and the replicas have already copied the deletion.

   </details>

4. <!-- q: mcq id="4c767f25" -->
   A shop wants a table of its customers' orders and payments, and the sums must always be right. Which family?

   - [x] Relational
   - [ ] In-memory
   - [ ] Warehouse

   <details><summary>Answer</summary>

   Relational. Its rules and transactions keep orders and payments in step.

   </details>

5. <!-- q: open id="f5f8888e" -->
   A bank and a photo app each have copies of their data in two cities, and the cable between them is cut. What should each app do with new writes, and why do they differ?

   <details><summary>Answer</summary>

   The bank should refuse them, or allow them only in one city. A wrong balance is worse than a short wait, so it chooses consistency. The photo app should accept them in both cities and join them later. A like that shows up a minute late hurts nobody, so it chooses availability. During a cut you can't have both.

   </details>

## Check your understanding: worked problems
<!-- bite: c437ff22-8eb0-48a3-a20a-e5def506a119 -->

1. <!-- q: exact id="a3352f9a" answer="8.76" -->
   A database works 99.9% of the time. How many hours a year is it down? A year has 8,760 hours.

   <details><summary>Answer</summary>

   **What we know:** $A = 0.999$, one year is 8,760 h. **What we want:** downtime $= ?$

   $$\begin{aligned}
   \text{downtime} &= (1 - A) \times \text{time} &&\text{put the values in} \\
   \text{downtime} &= (1 - 0.999) \times 8760 &&\text{subtract} \\
   \text{downtime} &= 0.001 \times 8760 &&\text{multiply} \\
   \text{downtime} &= \mathbf{8.76 \text{ h}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="1bc1b229" answer="4" -->
   An app has 5,000 reads a second. One replica can do 2,000, and you plan for 70% of that. How many replicas do you need?

   <details><summary>Answer</summary>

   **What we know:** 5,000 reads a second, limit 2,000, part used 0.7. **What we want:** $n = ?$

   $$\begin{aligned}
   \text{load for one} &= \text{limit} \times \text{part used} &&\text{put the values in} \\
   \text{load for one} &= 2000 \times 0.7 &&\text{multiply} \\
   \text{load for one} &= 1400
   \end{aligned}$$

   $$\begin{aligned}
   n &= \dfrac{\text{reads a second}}{\text{load for one}} &&\text{put the values in} \\
   n &= \dfrac{5000}{1400} &&\text{divide} \\
   n &= 3.57 &&\text{round up} \\
   n &= \mathbf{4}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="6a4ffbc1" answer="1200" -->
   A shop takes 100 orders an hour. Its only backup is at midnight, and the database is lost at noon. How many orders are gone?

   <details><summary>Answer</summary>

   **What we know:** 100 orders an hour, a gap of 12 h. **What we want:** lost $= ?$

   $$\begin{aligned}
   \text{lost} &= \text{rate} \times \text{gap} &&\text{put the values in} \\
   \text{lost} &= 100 \times 12 &&\text{multiply} \\
   \text{lost} &= \mathbf{1200}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="8c7a6948" answer="2" -->
   Customers are split over 6 shards by the remainder of their number. On which shard is customer 440?

   <details><summary>Answer</summary>

   **What we know:** customer 440, $n = 6$. **What we want:** shard $= ?$

   $$\begin{aligned}
   \text{shard} &= \text{number} \bmod n &&\text{put the values in} \\
   \text{shard} &= 440 \bmod 6 &&\text{take away 6 × 73, which is 438} \\
   \text{shard} &= \mathbf{2}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 6a6cc87a-4c2d-4a45-85ed-7360f039104b -->

1. <!-- card: id="a3da080a" --> What is a managed database?

   <details><summary>Answer</summary>

   A database that the provider installs, patches, backs up and repairs, while you look after the tables, the queries and the access.

   </details>

2. <!-- card: id="bed6e28c" --> What is the difference between a standby and a backup?

   <details><summary>Answer</summary>

   A standby takes over when a machine dies. A backup lets you go back in time after a mistake.

   </details>

3. <!-- card: id="ee492a14" --> When do read replicas help, and when don't they?

   <details><summary>Answer</summary>

   They share out reads. They don't help with writes, because every copy must do every write.

   </details>

4. <!-- card: id="1a06a55e" --> State the CAP choice in one sentence.

   <details><summary>Answer</summary>

   When the network between the copies is cut, a database must choose between consistency and availability.

   </details>

5. <!-- card: id="ef1eea7d" --> What is a hot shard?

   <details><summary>Answer</summary>

   One shard that gets most of the work because the key splits the load badly, such as a split by date.

   </details>

## Practice — independent task
<!-- bite: ae898128-6427-476c-99d9-285fffa2e12a -->

Plan the database for a small clinic with 3 doctors: patients, visits, and photos of X-rays. You don't need an account anywhere.

1. For each of the three kinds of data, choose a family, and write one reason. (One of them doesn't belong in a database at all.)
2. Write an RPO and an RTO that the doctors would accept, and what you must switch on to reach them.
3. The clinic has 60 visits a day. Work out how many visits are lost with a nightly backup, if the worst happens just before the next one.
4. List who may read what: the doctor, the cashier, and the app.

**Done when:** you have one page that a friend could use to set it up, with a number for the RPO, the RTO and the worst loss.

## Before moving on
<!-- bite: e11032d1-3d3e-4c85-9550-321f92846812 -->

You are done when you can, with the lesson closed:

- [ ] Say what is still your job in a managed database.
- [ ] Work out downtime for one copy and for a pair.
- [ ] Explain why a replica is not a backup.
- [ ] Find the number of read replicas, and the shard of a key.
- [ ] Say what a database must choose when the network is cut.

Halima likes all this. But her database is still on that one machine, with real parents using it every day. How do you move a shop while the customers are inside? **Next:** [[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud Migration, Management and Cost]].

## Related
<!-- bite: 90418504-13ec-4255-a4ea-2a31604ebf01 -->

- [[databases/32-replication-and-scaling-1|Replication and Scaling 1]]: how the copies are kept up to date
- [[databases/40-nosql-models-1|NoSQL Models 1]]: key-value and document databases from the inside
- [[devops/11-delivery-and-advanced/04-cloud-design-patterns|Cloud Design Patterns]]: what the app does while the database is changing over

## About this lesson
<!-- bite: eeb1b4fb-5e7f-4aff-9d53-67e34a1f3753 -->

**Level:** Beginner to intermediate. **Covers:** managed and serverless databases, the families, standby and failover, backups with RPO and RTO, read replicas, sharding, the CAP choice, and paying by the hour or by the request. Part of the LAG-SSG 559 (Cloud Computing) outline in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. The prices and the load numbers are made up for teaching; look up the real ones before you decide. Product names change often, so check those too. `shards.py` was run with Python 3, and its output is copied here. Every worked number is checked, and every picture drawn, by `scripts/diagrams/cloud_databases.py`.
