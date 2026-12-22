---
id: 6ec09060-945b-4b42-9974-ef50f715ea30
---

# Introduction to Elasticsearch

**Elasticsearch is a search engine for your own data: you type a few words, and it brings back the best matches first.**

## Before you start
<!-- bite: 631f048b-cec4-4c93-adbb-d7e840e62bff -->

You need:

- a terminal you can type commands into, with Docker and curl installed;
- to know what a database is and why we use one: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]];
- to have met databases that store documents: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].

You don't need a programming language yet.

By the end of this lesson you can:

1. say what Elasticsearch is for, in your own words;
2. explain what an inverted index is;
3. say why Mama Put still needs PostgreSQL;
4. say what you will build in this subject.

## What Elasticsearch is
<!-- bite: c58df166-1776-42a7-a3e9-8120f5b2c47c -->

You already know a database can find order number 52 for you. But what if a customer types "spicy rice"? No dish has exactly that name. The customer still expects to see Jollof Rice, and they expect the closest match at the top.

That is the job Elasticsearch does. It looks at the words the person typed, finds the dishes that contain them, and gives each dish a score. The dish with the highest score comes first.

You have used this kind of search many times. When you type something into the search box of an online shop, the best matches come up first. A program like Elasticsearch is often doing the work behind that box.

## What the big definition means
<!-- bite: 45b6430c-0f35-4074-b6b0-3723b1fe4856 -->

Search for Elasticsearch online and you will meet something like this:

> **Elasticsearch is a distributed search and analytics engine, built on Lucene, that stores JSON documents in inverted indexes.**

Wait, don't arrest me! It's not as complicated as it looks. Let's take it one piece at a time.

1. **Distributed**: This means it can share the work between many computers. On your laptop, it will use only one.
2. **Search and analytics engine**: This means it finds things, and it can also count and add them up, like "how many dishes are in each category?"
3. **Lucene**: This is a free search tool that other programs can use inside them. Elasticsearch uses it to do the actual searching. You won't touch it yourself.
4. **JSON document**: This is one record written as names and values, like `{"name": "Jollof Rice", "price": 1500}`.
5. **Inverted index**: This is a list of words, and beside each word, the records that contain it.

The last one is the secret behind the whole thing, so let's look at it properly.

## What an inverted index is
<!-- bite: 52621c3b-8719-40bc-8187-7b12075e2586 -->

Why is it called "inverted"? Because it turns things the other way round. Normally you start with a dish and read its words. Here you start with a word and get its dishes.

Say Mama Put has three dishes:

| Dish | Name |
|---|---|
| 1 | Jollof Rice |
| 2 | Fried Rice |
| 3 | Fried Plantain |

Turn it round, and you get this:

| Word | Found in dishes |
|---|---|
| fried | 2, 3 |
| jollof | 1 |
| plantain | 3 |
| rice | 1, 2 |

## How it answers a search
<!-- bite: 44990d71-5ff9-4e77-a554-4fc8fc143a4b -->

Now a customer types "rice". Elasticsearch goes straight to the word "rice" and sees 1 and 2. It never had to read all the dishes. With three dishes that saves nothing, but with a million dishes it saves a lot of time.

## Think of it like this
<!-- bite: 334ba4b8-3fc1-4a97-ac61-637488d314aa -->

Think of the back of a big cookbook. There is a list of words there, and beside each word are the pages where you'll find it. You want plantain? You check "plantain" at the back, see page 14 and page 60, and open them. You don't read the whole book.

**Where the picture stops working:** the list at the back of a book never changes after printing, and it doesn't tell you which page is best. Elasticsearch updates its list when the menu changes, and it puts the best match first.

## Why Mama Put still needs PostgreSQL
<!-- bite: 32369803-e9da-474d-addc-9c01a16b5bee -->

So if Elasticsearch is this good at finding things, why not keep everything in it?

Because finding a dish and looking after money are different jobs. When a customer pays, the order and the payment must be saved together, or not at all. PostgreSQL can promise that. Elasticsearch can't.

So Mama Put uses both. PostgreSQL keeps the real menu, orders and payments. Elasticsearch keeps a **copy** of the parts people search. If the copy ever gets lost or damaged, we just build it again from PostgreSQL.

## The key ideas, before you start
<!-- bite: d672d06c-f747-494c-8717-6d5de390711e -->

Five ideas carry the whole subject. You don't need to remember them now. Each one gets its own lesson.

1. **It holds a copy, not the real records.** The real ones stay in PostgreSQL ([[databases/engines/elasticsearch/02-modelling-the-data-1|lesson 02]], [[databases/engines/elasticsearch/12-backups-and-recovery|lesson 12]] and [[databases/engines/elasticsearch/15-from-a-backend-1|lesson 15]]).
2. **It looks up words, not dishes.** That is the inverted index you just saw ([[databases/engines/elasticsearch/06-indexes-1|lesson 06]]).
3. **The best match comes first.** Every result gets a score ([[databases/engines/elasticsearch/04-querying-1|lesson 04]]).
4. **A new dish takes about a second to show up in search.** It is saved at once, but search sees it a moment later ([[databases/engines/elasticsearch/08-transactions-and-concurrency-1|lesson 08]] and [[databases/engines/elasticsearch/10-how-it-stores-data|lesson 10]]).
5. **Big data can be cut into pieces.** Each piece is called a shard. Shards can sit on different computers, with spare copies in case one computer fails ([[databases/engines/elasticsearch/11-replication-and-scaling|lesson 11]]).

## What you'll learn in this subject
<!-- bite: f0170616-97e4-4481-8e83-c555b60723d8 -->

You will build the search for Mama Put's menu, one step at a time:

1. **Installing it**: get Elasticsearch running on your laptop.
2. **Modelling the data**: decide what a dish looks like in it.
3. **Querying**: ask it questions and get the best dishes first.
4. **Indexes**: see how it breaks text into words.
5. **Many changes at once**: what happens when two people edit the same dish.
6. **How it stores data**: what it writes on the disk.
7. **Growing**: use more than one computer.
8. **Backups**: get everything back after a disaster.
9. **Looking after it**: spot problems and slow searches.
10. **Using it from a backend**: keep the copy up to date from your own code.

## Check your understanding
<!-- bite: da32e0bb-aef0-4cbb-aebe-3a30d8a75220 -->

Try each one before you open the answer.

1. <!-- q: mcq id="145923c1" -->
   A customer types a few words and wants the best-matching dishes first. Which of these databases is made for that?
   - [x] Elasticsearch, which puts the best text match first
   - [ ] SQLite, a whole database in one file with no server
   - [ ] Cassandra, a wide-column database with no single leader

   <details><summary>Answer</summary>

   Elasticsearch. It looks up the words the customer typed, scores each dish that contains them, and puts the highest score first.

   </details>

2. <!-- q: open id="655865c8" -->
   In your own words, why does Mama Put keep the real orders in PostgreSQL and only a copy of the menu in Elasticsearch?
   <details><summary>Answer</summary>

   Model answer: An order and its payment must be saved together or not at all. PostgreSQL can promise that and Elasticsearch can't. Elasticsearch is only there for searching, so a copy is enough, and we can build it again from PostgreSQL if it gets lost.

   </details>

3. <!-- q: gap id="f18cf89d" answers="inverted" -->
   A list of words, with the records that contain each word beside it, is called an ___ index.
   <details><summary>Answer</summary>

   Inverted. It goes from a word to its records, instead of from a record to its words.

   </details>

## Before moving on
<!-- bite: 46888fcc-9478-4023-bcb1-cf8324b1a9ac -->

Elasticsearch finds things by their words and puts the best match first. It is fast because of the inverted index, which goes from a word to the dishes that contain it. For Mama Put it holds a copy, and the real records stay in PostgreSQL.

**Done when** you can explain to a friend what Elasticsearch does, what an inverted index is, and why PostgreSQL is still there.

**Next:** [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]], where you get it running on your laptop.

## Related
<!-- bite: 83e4f3a5-270a-4f8e-94f7-7c2f986022b2 -->

- [[databases/engines/index|database engines]]
- [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]]

## About this lesson
<!-- bite: f9d636b9-84fe-4085-82be-bda5a788b60c -->

**Level:** Beginner. **Covers:** what Elasticsearch is, the inverted index, why it sits beside PostgreSQL, and the route through this subject.
