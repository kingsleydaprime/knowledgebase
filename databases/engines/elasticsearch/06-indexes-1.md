---
id: d81eb1bb-8718-4c7b-a4e2-7a5a066a85b4
---

# Indexes 1: Postings, Analysers and Paging

**Elasticsearch does the hard work when you save a dish, so that finding it later is quick.**

## Before you start
<!-- bite: e6178979-8cd9-4eeb-a1ac-80ceb3e06ed6 -->

You need:

- to have searched the dishes, from [[databases/engines/elasticsearch/05-querying-2|05 — Querying 2: Match, Term, Bool and Aggregations, Worked]];
- the idea of an inverted index, from [[databases/engines/elasticsearch/00-introduction|00 — Introduction to Elasticsearch]].

**After this lesson you will be able to:**

1. read a posting list;
2. say what an analyser does to your words;
3. explain why "JOLLOF" finds "Jollof rice";
4. explain why page 900 of a search is slow.

## What the inverted index is
<!-- bite: 72078a15-1bb1-4968-9e14-607262bca4fc -->

You've searched for "rice" many times now, and the answer came back at once. But what did Elasticsearch look at? It didn't read the six dishes.

It looked at the list of words it made when you *saved* them. We met that list in [[databases/engines/elasticsearch/00-introduction|lesson 00]]: each word, and beside it the dishes that have it. That's the inverted index, and in this lesson we open it up.

## What the standard definition says
<!-- bite: 7325ff6c-3fe4-4e14-a93a-8aea7195e7bd -->

> **An inverted index is a data structure that maps each term to the list of documents that contain it.**

Too many big words in one sentence? Let's break it.

1. **Data structure**: This is a way of arranging information so that a computer can use it well.
2. **Term**: This is one word, after it has been cleaned up.
3. **Maps**: This means it leads you from one thing to another. Here, it leads you from a word to some documents.

It's the cleaned-up list at the back of the book. That's all.

## Think of it like this
<!-- bite: 81a1ea1e-03f2-4e2c-b7c3-af3a14fc4a91 -->

Your phone has your contacts. If somebody asks, "Who do I have in Kano?", you'd have to open every contact and look. That's slow.

Now imagine that each time you saved a contact, you also wrote their name on a page for their city. To answer the question, you'd just open the page called "Kano".

You did a little extra work each time you saved, and every search after that became quick. That's the deal Elasticsearch makes.

**Where the picture stops working:** you might forget to write on the city page. Elasticsearch never forgets, because it does it for every document you save.

## Where we stopped
<!-- bite: 737f0ff5-6ab7-4224-ab27-6cb5a7f5371a -->

We can search, filter, sort and count the six dishes. We know *what* comes back. Now we want to know *how* it's found.

## Postings: the list beside each word
<!-- bite: 73a4d76b-9655-49f7-936c-7eeed29dd239 -->

Here is a part of the list for the dish names:

| Word | Dishes |
|---|---|
| fried | 5 |
| jollof | 1 |
| rice | 1, 5 |

The list of dishes beside a word is called its **posting list**. Each dish number in it is one **posting**. So the posting list for "rice" is 1, 5.

## Each field has its own list
<!-- bite: 890c0a8c-343a-4421-9c70-cc5139702886 -->

Every `text` field has its own list. The one for descriptions is different:

| Word | Dishes |
|---|---|
| fried | 2, 5 |
| rice | 1, 5 |

Dish 2 is Beans and plantain, "with sweet **fried** plantain". That's why a search on the name misses it, and a search on the description finds it.

![The word rice leads to dishes 1 and 5, in the name, in the description, and as a tag.](images/es-04-postings-rice.svg)

## How it uses the lists
<!-- bite: bb4d13d2-7855-42c2-9a14-21030434f345 -->

What happens when you search for two words? It takes two lists and joins them.

Say you want dishes with the tag `rice` **or** `vegan`:

- `rice`: 1, 5
- `vegan`: 2, 6
- Put them together: 1, 2, 5, 6

## When you want both words
<!-- bite: b56e4809-216b-4bd2-b4d0-368497ee8144 -->

Now say you want `rice` **and** `vegan`. Which numbers are in *both* lists? None. So nothing comes back, and that's a correct answer. Mama Put has no dish with both tags.

In mathematics, "or" is the **union** of two sets, and "and" is their **intersection**.

![Two tags with two dishes each: together they name four dishes, and no dish is in both.](images/es-04-set-ops.svg)

## Analysers: cleaning up the words
<!-- bite: 5c888978-6609-4641-bdb3-1d0e614e8da4 -->

But wait. The dish is called "Jollof rice", with a capital J. Why does our list have `jollof`, with a small j?

Because every word is cleaned up before it goes into the list. The thing that does the cleaning has a name:

> **An analyser is a chain of steps that turns text into the terms stored in the index.**

## What the standard analyser does
<!-- bite: 1edb4a69-12e9-4e65-b9bf-16c52eb1d2da -->

The one you get by default is the **standard analyser**. It does two things, in this order:

1. **It cuts the text into words.** "Jollof Rice!" becomes `Jollof` and `Rice`. The exclamation mark is thrown away.
2. **It changes them to small letters.** Now they are `jollof` and `rice`.

A word that has been cut out like this is called a **token**.

![Jollof Rice with an exclamation mark is cut into two words, then changed to small letters. The same is done to what you search for.](images/es-04-analyser-chain.svg)

## Why capital letters don't matter to match
<!-- bite: fa1bd5d7-1cdb-4aa7-a4fd-c9b0a1504911 -->

When you use `match`, your search words go through **the same cleaning**. You type "JOLLOF", it becomes `jollof`, and `jollof` is in the list. Found!

When you use `term`, nothing is cleaned. It looks for exactly "JOLLOF", and that isn't in any list. Not found.

So the rule is simple: the words you save and the words you search must be cleaned in the same way. `match` takes care of that for you.

## What the standard analyser doesn't do
<!-- bite: a70e5d90-b42d-46a6-8f0f-67613b4f9663 -->

It doesn't know English. To it, "night" and "nights" are two different words, and so are "fry" and "fried". It also keeps small words like "and" and "with".

If you want "nights" to find "night", there's an analyser called `english`. It cuts off common endings, which is called **stemming**. You choose it in the mapping:

```json
"description": { "type": "text", "analyzer": "english" }
```

We won't use it for Mama Put. It knows the endings of English words, but it knows nothing about "egusi" or "moi moi".

## Keyword fields skip the cleaning
<!-- bite: 38c76ed6-26e0-47b5-817f-3247380d0b79 -->

A `keyword` field has a list too, but nothing is cut and nothing is changed. The whole value goes in as one piece: `Jollof rice`.

That's why `name.keyword` can do three things that `name` can't:

- find an exact name;
- sort the menu from A to Z;
- count how many dishes share one value.

## Why you can't sort by the name itself
<!-- bite: 60d6ab5b-9f7f-4ee7-ab0a-fac3ad4bd9ce -->

You can't sort by `name`, because it was cut into pieces. Should "Jollof rice" be under J or under R? Elasticsearch won't guess, so it gives you an error.

![Exact names, sorting and counting all use the keyword version of a field.](images/es-04-keyword-subfield.svg)

## Paging: why page 900 is slow
<!-- bite: d7a25c55-51b7-482f-8793-561636782a8f -->

A search page shows 10 results at a time. For the next page, you skip the first 10. You do this with two numbers:

- `from`: how many to skip;
- `size`: how many to show.

Page 1 is `from: 0, size: 10`. Page 2 is `from: 10, size: 10`. Easy.

## What page 901 costs
<!-- bite: 09691f7c-99b1-4277-91b2-8681d3b13c5f -->

Now somebody opens page 901, which is `from: 9000, size: 10`. How many results must Elasticsearch find? You'd think 10. But how will it know which ones are number 9001 to 9010, unless it first ranks everything above them?

$$\text{results it must rank} = \text{from} + \text{size} = 9000 + 10 = 9010$$

It ranks 9010 results and throws 9000 away. That's 901 times the work of page 1.

![To show ten results: page 1 ranks 10, and page 901 ranks 9010.](images/es-04-pagination.svg)

## Going deep without counting from the top
<!-- bite: 91861b6e-9430-4581-884d-e6ace38fee8a -->

Elasticsearch refuses when `from` + `size` goes above 10,000. So how do you go deep?

You leave a bookmark. When you stop reading a novel at page 300, you don't count from page 1 the next day. You open it at the bookmark.

The bookmark here is called `search_after`. You tell Elasticsearch, "The last dish I saw cost 1200. Give me the ones after it." It doesn't rank and throw away thousands of results. You'll do it in the next lesson.

The only thing you lose is jumping. You can go to the *next* page, but not straight to page 50.

## Terms used in this lesson
<!-- bite: 4dc3bd0d-5dbd-47d7-85d3-58f668dfd241 -->

1. **Term**: This is one cleaned word in the index.
2. **Token**: This is a word cut out of a text by the analyser. It becomes a term when it goes into the index.
3. **Posting list**: This is the list of documents that contain a term. Each entry in it is a posting.
4. **Analyser**: This is the chain of steps that cuts and cleans text.
5. **Stemming**: This is cutting off word endings, so that "nights" becomes "night".
6. **Union**: This is everything that is in one list or the other.
7. **Intersection**: This is only what is in both lists.

## Check your understanding
<!-- bite: 65b3c6ea-53c7-49f1-a07d-fc55d3bf4c62 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bc2b5b83" -->
   What is a posting list?

   - [ ] All the dishes, in the order they were saved
   - [x] The documents that contain one word
   - [ ] The words inside one document
   - [ ] The fields of an index

   <details><summary>Answer</summary>

   It goes from a word to the documents. For the names, the posting list for "rice" is 1, 5.

   </details>

2. <!-- q: mcq id="8b5e6ea7" -->
   A dish is called "Moi moi". Searching `name` with `match` for "MOI" finds it. Searching `name.keyword` with `term` for "MOI" doesn't. Why?

   - [ ] `match` tries every spelling
   - [x] `match` cleans your word the same way the name was cleaned, and `term` doesn't clean anything
   - [ ] `term` works only on numbers
   - [ ] The keyword version was never saved

   <details><summary>Answer</summary>

   `match` turns "MOI" into `moi`, which is in the list. `term` looks for exactly "MOI", but the keyword field holds "Moi moi".

   </details>

3. <!-- q: mcq id="588e3570" -->
   You want the menu from A to Z. Which field do you sort by?

   - [ ] `name`
   - [x] `name.keyword`
   - [ ] `description`
   - [ ] `tags`

   <details><summary>Answer</summary>

   Sorting needs the whole name in one piece. `name` was cut into words, so sorting by it gives an error.

   </details>

4. <!-- q: mcq id="b38e471c" -->
   A search asks for `from: 500, size: 20`. How many results must be ranked?

   - [ ] 20
   - [ ] 500
   - [x] 520
   - [ ] 480

   <details><summary>Answer</summary>

   It must rank the 500 you skip and the 20 you see: 500 + 20 = 520.

   </details>

5. <!-- q: mcq id="09209272" -->
   In a clothes shop, the tag `red` has items 3, 7 and 9, and the tag `cotton` has items 7, 8 and 9. Which items are red **and** cotton?

   - [ ] 3, 7, 8, 9
   - [x] 7, 9
   - [ ] 3, 8
   - [ ] None

   <details><summary>Answer</summary>

   "And" means in both lists, which is the intersection. Only 7 and 9 are in both.

   </details>

## Before moving on
<!-- bite: 16828594-e036-4842-966d-b1a2984fe535 -->

When you save a dish, an analyser cuts and cleans its words, and each word gets a posting list. A search only has to read those lists. `match` cleans your words too, and `term` doesn't. Deep pages are slow because everything before them must be ranked first.

You've been told all this. Next, you'll ask Elasticsearch to show you its words, so that you can see it for yourself.

**Previous:** [[databases/engines/elasticsearch/05-querying-2|05 — Querying 2: Match, Term, Bool and Aggregations, Worked]].

**Next:** [[databases/engines/elasticsearch/07-indexes-2|07 — Indexes 2: Postings, Analysers and Paging, Worked]].

## Related
<!-- bite: a165a667-c860-4827-bec8-825bd994067a -->

- [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], the kind of index PostgreSQL uses.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: d5b4a5bf-af16-4eaf-841f-caaa6ed62f74 -->

**Level:** Beginner, part 1 of 2. **Covers:** posting lists, the standard analyser, stemming, keyword fields, and the cost of deep pages. The lists and counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
