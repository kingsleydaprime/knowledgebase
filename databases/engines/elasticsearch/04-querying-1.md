---
id: 13b35a44-e21a-49e0-b520-9db54b9f22f6
---

# Querying 1: Match, Term, Bool and Aggregations

**When you ask Elasticsearch a question, it doesn't only say what matches, it also says how well.**

## Before you start
<!-- bite: 72fe72f5-625f-4904-8446-114c3a53445e -->

You need:

- the `dishes` index with six dishes, from [[databases/engines/elasticsearch/03-modelling-the-data-2|03 — Modelling the Data 2: Mappings, Text and Keyword, Worked]];
- the difference between `text` and `keyword`.

**After this lesson you will be able to:**

1. choose between `match` and `term`;
2. explain, in simple words, how a dish gets its score;
3. combine conditions with `bool`;
4. count and average without getting any dishes back.

## What querying is
<!-- bite: 7c860857-8f4d-4da4-a9eb-cd21697c6fd5 -->

The six dishes are in, and in the last lesson we used `match` and `term` without saying much about them. So what were we really doing?

We were sending a **query**, which is just a question. A customer types "fried rice", and Elasticsearch must answer two things: which dishes fit, and which one should come first.

In PostgreSQL, a row either fits your `WHERE` or it doesn't. There is no "it fits a little". Elasticsearch is different. A dish can fit a little or fit a lot, and it gets a number that says so. That number is called the **score**.

## What the standard definition says
<!-- bite: a248f0c4-700c-4307-8019-defba00b407e -->

> **A query is a JSON object, written in Elasticsearch's Query DSL, that selects documents from an index and can calculate a relevance score for each one.**

Ehn? Query D-S-what? Relax, there's nothing scary inside:

1. **JSON object**: This is the same `{ }` with names and values you've been writing.
2. **Query DSL**: DSL means *domain-specific language*, a small language made for one job. This one is only for asking Elasticsearch questions.
3. **Selects documents**: This means it picks the ones that fit.
4. **Relevance score**: This is the number that says how well a document fits. Bigger is better.

You send it to `/dishes/_search`, and each dish that comes back is called a **hit**.

## Think of it like this
<!-- bite: cd9efae8-32f2-468d-b292-006ea825e777 -->

You ask a friend, "Which of our classmates is tall and plays football?" Your friend doesn't only answer yes or no. They say, "Tobi for sure, he's both. Musa plays football, but he isn't tall." Tobi first, then Musa.

That's a scored search. Those who match more of what you said come first, but the others aren't thrown away.

**Where the picture stops working:** your friend uses feelings. Elasticsearch uses arithmetic, and it gives the same answer every time.

## Where we stopped
<!-- bite: 5ce1ec1b-b8d5-458a-a08d-0efd520217b2 -->

Mama Put's six dishes are in the `dishes` index, and we can find them by a word or by an exact name. Now we want what a real search box has: words, filters, sorting, and totals.

## Match: searching for words
<!-- bite: 12949eba-d1d9-40c4-844e-71669b7f4016 -->

`match` is for words that people type.

```sh
es GET /dishes/_search '{"query":{"match":{"name":"fried rice"}}}'
```

It breaks "fried rice" into `fried` and `rice`, then looks for dishes with **any** of them.

- Fried rice has both, so it comes first.
- Jollof rice has only `rice`, so it comes second.
- The others have neither, so they don't come at all.

Why "any" and not "all"? Because people make mistakes and forget names. It's better to show something close than an empty page. If you really want all the words, you add `"operator": "and"`.

## How the score is worked out
<!-- bite: 3a232fca-4f83-4117-a3b0-2e5a1f25812a -->

But who decided that Fried rice gets a bigger number? Three simple ideas:

1. **More matching words, bigger score.** Both words beat one word.
2. **Rare words count more.** Only one dish name has "fried", but two have "rice". So "fried" tells you more, and it's worth more.
3. **Short text counts more.** "Rice" in a two-word name matters more than "rice" in a long paragraph.

## The formula has a name: BM25
<!-- bite: a9ed3d55-e9d3-46f4-873e-752cb9cccad6 -->

The formula that puts these together is called **BM25**. The BM means "best matching", and 25 is simply the version that worked well.

For "fried rice", it gives Fried rice about 2.80 and Jollof rice about 1.12. Don't worry about the exact numbers. What matters is which one is bigger.

![Scores for the search fried rice: Fried rice 2.80, Jollof rice 1.12.](images/es-03-match-or.svg)

## Term: the exact value
<!-- bite: d5ff0590-41cd-4980-a25d-f68842802cf1 -->

`term` is for exact values. It doesn't break anything apart, and it doesn't change capital letters.

```sh
es GET /dishes/_search '{"query":{"term":{"tags":"rice"}}}'
```

This finds the dishes with the tag `rice`, which are 1 and 5. Use `term` on `keyword`, number and true-or-false fields.

An easy way to remember:

- Somebody **typed** it? Use `match`.
- Somebody **picked** it from a list, or ticked a box? Use `term`.

## Multi_match: looking in more than one field
<!-- bite: 76d56809-f856-42fe-a3c1-6f5af40e0cbe -->

What if the word isn't in the name, but in the description? "Beans and plantain" has the word "fried" only in its description.

`multi_match` looks in many fields at once:

```sh
es GET /dishes/_search '{"query":{"multi_match":{
  "query":"fried rice",
  "fields":["name^3","description"]}}}'
```

What's that `^3`? It means "a match in the name is worth three times as much." If the dish is *called* fried rice, that should beat a dish that only mentions frying somewhere. This is called a **boost**.

Each dish then keeps the score of its **best** field. The fields aren't added together.

## Bool: joining conditions together
<!-- bite: 6fef4c16-7b80-44d5-bd9a-b3463017e715 -->

Now a real customer: "Something with rice, available now, not above 2000, and nothing spicy. I like jollof." That's five things in one breath!

`bool` lets you put conditions together. It has four parts:

| Part | Meaning | Changes the score? |
|---|---|---|
| `must` | it has to match | yes |
| `filter` | it has to match | no |
| `must_not` | it must not match | no |
| `should` | a bonus if it matches | yes |

Why do we have both `must` and `filter`? Because some questions are only yes or no. Is it available? A dish can't be "very available", so it shouldn't get extra marks for that. Put yes-or-no conditions in `filter`.

## The customer's request as a query
<!-- bite: f9a8fde5-983e-484d-ba12-530862ba18d8 -->

```sh
es GET /dishes/_search '{
  "query": { "bool": {
    "must":     [ { "match": { "name": "rice" } } ],
    "filter":   [ { "term":  { "available": true } },
                  { "range": { "price": { "lte": 2000 } } } ],
    "must_not": [ { "term":  { "tags": "spicy" } } ],
    "should":   [ { "match": { "name": "jollof" } } ]
  } },
  "_source": ["name", "price"]
}'
```

Read it from top to bottom, and it's the customer talking. `lte` means "less than or equal to".

The `_source` line says which fields to send back. We need only the name and the price, so we leave the rest.

## Sorting
<!-- bite: 40ae7365-cff1-4d98-b7c2-7862be7867e2 -->

By default, the highest score comes first. But sometimes the customer says, "Show me the cheapest first." Then you say so:

```sh
es GET /dishes/_search '{
  "query": { "match": { "name": "fried rice" } },
  "sort": [ { "price": "asc" } ]
}'
```

`asc` means going up, and `desc` means going down. Now Jollof rice (1500) comes before Fried rice (1800), even though Fried rice matches better. You asked for price, so the score no longer decides.

## Aggregations: totals instead of dishes
<!-- bite: 2e23b928-7f2d-41a0-9c48-5922835f05f2 -->

In the evening, Mama Put doesn't want to search for food. She wants to know, "How many dishes do I have for each tag? What's my average price?"

That's an **aggregation**: it takes many documents and gives you a summary. If you know SQL, it's `GROUP BY` and `AVG`.

```sh
es GET /dishes/_search '{
  "size": 0,
  "aggs": {
    "by_tag":        { "terms": { "field": "tags" } },
    "average_price": { "avg":   { "field": "price" } }
  }
}'
```

`"size": 0` means "don't send me any dishes, only the totals." The names `by_tag` and `average_price` are ours. You can call them anything.

Each group is called a **bucket**, like sorting oranges into buckets and counting each one.

## Terms used in this lesson
<!-- bite: d0d1812f-20be-444d-92b6-9ca381736af3 -->

1. **Query**: This is a question you send to an index.
2. **Hit**: This is one document that matched.
3. **Score**: This is the number that says how well a hit matched.
4. **BM25**: This is the formula Elasticsearch uses for the score.
5. **Boost**: This is making one field or condition count more.
6. **Aggregation**: This is a summary of many documents, such as a count or an average.
7. **Bucket**: This is one group in an aggregation, with its count.

## Check your understanding
<!-- bite: 3130b44f-7c31-41cc-91c5-e1025677cf13 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f9116bc" -->
   Somebody searches a shop's `name` field with `match` for "red bag". A product called "Red shoes" comes back. Why?

   - [ ] The search is broken
   - [x] `match` needs only one of the words, and "Red shoes" has "red"
   - [ ] `match` ignores what you type
   - [ ] Shoes and bags have the same tag

   <details><summary>Answer</summary>

   By default, any one of the words is enough. A product called "Red bag" would still come first, because it matches both.

   </details>

2. <!-- q: mcq id="f0490332" -->
   A dish is saved as "Moi moi". You run a `term` search on `name.keyword` for "MOI MOI" and get nothing. What's the reason?

   - [ ] The index is empty
   - [x] `term` looks for the exact value, and capital letters matter
   - [ ] `term` doesn't work on `keyword` fields
   - [ ] The dish is not available

   <details><summary>Answer</summary>

   "MOI MOI" and "Moi moi" are different values to `term`. Use `match` on `name` if capital letters shouldn't matter.

   </details>

3. <!-- q: mcq id="5f41892e" -->
   In a `bool` query that already has a `must`, what does a `should` do?

   - [ ] It must match too
   - [x] It gives extra score to the documents that match it
   - [ ] It removes documents that match it
   - [ ] It hides the score

   <details><summary>Answer</summary>

   It's a bonus. Documents that don't match it still come back, only lower down.

   </details>

4. <!-- q: mcq id="91208012" -->
   A customer ticks "only show available dishes". Which part of `bool` should that go into?

   - [ ] `must`
   - [ ] `should`
   - [x] `filter`
   - [ ] `must_not`

   <details><summary>Answer</summary>

   It's a yes-or-no question, so it shouldn't change the score. `filter` picks the right dishes and leaves the score alone.

   </details>

5. <!-- q: mcq id="6fe6acd6" -->
   Mama Put wants the number of dishes per tag, and doesn't want to see the dishes. What do you send?

   - [ ] A `match` query, sorted by price
   - [x] A search with `"size": 0` and a `terms` aggregation on `tags`
   - [ ] One `term` query for each dish
   - [ ] A `bool` with only `must_not`

   <details><summary>Answer</summary>

   The aggregation counts the dishes for each tag, and `"size": 0` says not to send the dishes themselves.

   </details>

## Before moving on
<!-- bite: b95ca192-186d-4c01-857d-f64b0d5435ab -->

`match` is for words people type, and `term` is for exact values. `bool` joins conditions, with yes-or-no ones in `filter`. The score says how well each dish fits, and aggregations give you totals instead of dishes.

That's a lot of theory. Next, you'll run all of these and guess the answer before each one.

**Previous:** [[databases/engines/elasticsearch/03-modelling-the-data-2|03 — Modelling the Data 2: Mappings, Text and Keyword, Worked]].

**Next:** [[databases/engines/elasticsearch/05-querying-2|05 — Querying 2: Match, Term, Bool and Aggregations, Worked]].

## Related
<!-- bite: 7da880f2-1990-4595-aef6-5ecb57f7ac60 -->

- [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], on asking a database questions.
- [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]], the same dishes with SQL.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: d29aeb02-457b-4ee1-8a87-c0a5fe761d3a -->

**Level:** Beginner, part 1 of 2. **Covers:** `match`, `term`, `multi_match` with a boost, `bool`, sorting, choosing the returned fields, aggregations, and how BM25 scores. The scores are worked out with the BM25 formula in `scripts/diagrams/db_engines_elasticsearch.py`.
