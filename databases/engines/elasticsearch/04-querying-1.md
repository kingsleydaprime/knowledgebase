---
id: 13b35a44-e21a-49e0-b520-9db54b9f22f6
---

# Querying 1: Match, Term, Bool and Aggregations

**Querying in Elasticsearch is sending a JSON query object in a search request and receiving ranked hits: each hit carries a document id, the fields `_source` allows through, and a relevance `_score` unless the sort asks for something else.**

## Before you start
<!-- bite: 72fe72f5-625f-4904-8446-114c3a53445e -->

You need:

- the declared `dishes` mapping and six indexed dishes from [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]];
- the theory counterpart first: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] owns asking questions of stored data as an idea — predicates in, matching rows out. This lesson teaches Elasticsearch's query shapes for the same idea: analysed match, exact term, boosted multi-field search, bool composition, and aggregations with no documents returned. It links back instead of re-teaching predicates.

**After this lesson you will be able to:**

1. run an analysed `match` (OR by default) and an exact `term` on a keyword sub-field, predicting hits for each;
2. compose `bool` queries — `must`, `filter`, `must_not`, `should` — with `_source` filtering and a chosen sort;
3. aggregate with `terms` buckets and an `avg`, reading counts and averages off the six canonical dishes;
4. say which scores in this lesson are a Python ordering model and which fields a live `_score` would still need your node to confirm.

**How to study it:** predict every hit list before reading the modelled answer. Scores below come from the tiny inverted-index model in `scripts/diagrams/db_engines_elasticsearch.py` (boost times idf times term frequency, best field for multi-field search): they assert ordering and counts, never an observed Elasticsearch `_score`, because no server was run for this subject.

## What querying in Elasticsearch is
<!-- bite: 7c860857-8f4d-4da4-a9eb-cd21697c6fd5 -->

A customer types two words, a menu filter tick-boxes a tag, and the owner asks the average price, so which query shape answers each question without scanning every dish by hand? Unlike SQL, where a predicate either keeps a row or drops it, a `match` query scores partial agreement: documents matching one query token still hit, ranked below documents matching both. That single difference — ranking partial matches instead of filtering exactly — is the engine's reason to exist, and every shape in this lesson is a variation on scoring, filtering, or both at once.

The running question is Mama Put's search box: a customer types words, tick-boxes refine by tag, availability and price, and the result list is relevance-ordered unless the page explicitly sorts by price.

## Think of it like this
<!-- bite: cd9efae8-32f2-468d-b292-006ea825e777 -->

Think of the cookery book's back-of-book index again, now with page piles. Searching for "fried rice" pulls the entry pile for fried and the pile for rice, lays both piles on the counter, and puts dishes appearing in both piles on top of dishes appearing in one. Tick-box filters then carry the top pile out of the room without looking at the order: only available, only under two thousand naira. Aggregations count the piles without carrying any dish out at all.

**Where the picture stops working.** Real piles have weights: a word in a dish name outweighs the same word buried in a long description, and a word appearing in half the menu carries less information than a rare word. The model in this lesson prices exactly that with boosts and idf, and its numbers are asserted in code — but they remain a toy's ordering, and a live cluster's `_score` values are a queued check, named as such wherever quoted.

## Where we stopped
<!-- bite: 5ce1ec1b-b8d5-458a-a08d-0efd520217b2 -->

Lesson 02 ended with the declared dishes mapping, six indexed canonical dishes and the customers second shape. Nothing has been searched yet beyond the lesson 02 counts. This lesson asks the search box's real questions of the same six documents.

## Terms used in this lesson
<!-- bite: d0d1812f-20be-444d-92b6-9ca381736af3 -->

1. **Query (search request)**: This is the JSON object sent to the search endpoint naming the clause that matches and scores documents. The default endpoint shape here is `GET /dishes/_search` with the query in the body.
2. **Match query**: This is an analysed text query. The query text walks the field's analyser into tokens, and by default (operator or) a document matching any token is a hit, scored by how much it matches.
3. **Term query**: This is an exact query comparing one whole stored value, with no analysis. Term on `name.keyword` or on a keyword field such as `tags` is how filters ask exact questions.
4. **Bool query**: This is the composition clause combining `must` (required, scored), `filter` (required, unscored), `must_not` (forbidden) and `should` (optional boost when a required clause exists).
5. **Hit and _score**: This is one matched document in the reply and its modelled relevance number. Hits return newest-copy document fields through `_source`, which can restrict which fields come back.
6. **Aggregation**: This is an analytics block (`aggs`) computing buckets or metrics over matching documents, often with `"size": 0` so no documents return at all.

## 1. Match: analysed, OR by default
<!-- bite: 12949eba-d1d9-40c4-844e-71669b7f4016 -->

A `match` query analyses both sides with the field's analyser, so case and punctuation fold away before comparing tokens. Its default operator is or: any query token in the document makes a hit, and documents matching more tokens score higher. Fried rice against `name` therefore ranks Fried rice (both tokens) above Jollof rice (rice alone), while Beans and plantain, carrying neither token in its name, is no hit on `name` at all — its description mentions fried, which is a different field's business, priced in worked example 3. Operators can be tightened to `and` when every token is required; the search box default here stays or, because partial matches are the point of relevance ranking.

```json
GET /dishes/_search
{ "query": { "match": { "name": "fried rice" } } }
```

## 2. Term: exact, on keyword fields and sub-fields
<!-- bite: d5ff0590-41cd-4980-a25d-f68842802cf1 -->

A `term` query performs no analysis: the value you send must equal one stored whole value. On `name.keyword`, Jollof rice matches dish $1$ and the lowercased jollof rice matches nothing. On the keyword `tags`, the term rice matches dishes $1$ and $5$ as whole labels. On `available`, the term `true` matches the $5$ available dishes and `false` matches Pounded yam and egusi alone. Range forms (greater-than-or-equal and friends on `price`) ride in the same exact family and appear as bool filters in section 4. Exact questions, exact field, no token surprises.

## 3. Multi_match: one query text, several fields, one boosted
<!-- bite: 76d56809-f856-42fe-a3c1-6f5af40e0cbe -->

`multi_match` runs one analysed query text across several fields at once. With fields `name^3` and `description`, a name hit weighs three times a description hit through the boost suffix `^3`. The type `best_fields` (the default, named explicitly here as written shape) scores a document by its best single field, never by summing fields the way a naive reader might expect: Fried rice wins fried rice on its boosted name alone, even though its description also matches. Sorting answers a different question entirely — sort by `price` ascending and the same top two swap to Jollof rice $1500$ before Fried rice $1800$, relevance set aside on purpose.

```json
GET /dishes/_search
{
  "query": { "multi_match": {
    "query": "fried rice", "fields": ["name^3", "description"], "type": "best_fields" } },
  "sort": [ { "_score": "desc" } ]
}
```

## 4. Bool: scoring clauses, filtering clauses, and what comes back
<!-- bite: 6fef4c16-7b80-44d5-bd9a-b3463017e715 -->

The `bool` query sorts its clauses by job. `must` clauses are required and scored. `filter` clauses are required but contribute no score — availability, tag and price-range conditions live here, because yes-or-no conditions should not distort relevance. `must_not` clauses forbid matches outright. `should` clauses, when a `must` or `filter` already requires documents, add score without requiring anything: the jollof name clause in worked example 4 promotes Jollof rice without excluding Fried rice. Two reply controls ride along: `_source` lists the only fields returned per hit (name and price in the example, description left behind), and `sort` chooses relevance (`_score` desc) or a field order (price asc). Highlighting, for result pages that mark the matched words, is a reply-side block naming fields and fragment settings — a written shape only here:

```json
"highlight": { "fields": { "description": { "fragment_size": 150 } },
               "pre_tags": ["<em>"], "post_tags": ["</em>"] }
```

## 5. Aggregations: counting piles, returning no dishes
<!-- bite: 2e23b928-7f2d-41a0-9c48-5922835f05f2 -->

Aggregations answer owner questions over the whole matching set. A `terms` aggregation on the keyword `tags` buckets documents per tag value; an `avg` aggregation on the integer `price` averages the numeric field. With `"size": 0` the reply carries buckets and metrics and no hits at all — the night-report shape: rice $2$, vegan $2$, every other tag $1$, average price over six dishes $1650$ naira (worked example 5). Terms aggregations demand keyword fields (or numeric, date, boolean) by design: bucketing an analysed text field would bucket tokens, not values, which is why lesson 02 put exact labels on keyword fields in the first place.

```json
GET /dishes/_search
{
  "size": 0,
  "aggs": {
    "tags": { "terms": { "field": "tags", "size": 10 } },
    "avg_price": { "avg": { "field": "price" } }
  }
}
```

## Check your understanding
<!-- bite: 3130b44f-7c31-41cc-91c5-e1025677cf13 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f9116bc" -->
   A `match` query for fried rice on `name` (default operator) returns Jollof rice as a hit. Why?

   - [ ] Jollof rice contains the token fried in its name
   - [x] Default operator or needs only one token, and Jollof rice carries rice
   - [ ] Match queries ignore the query text
   - [ ] Every dish always hits every match

   <details><summary>Answer</summary>

   Or semantics: one shared token (rice) is enough to hit, ranked below Fried rice which carries both — worked example 1.
   </details>

2. <!-- q: mcq id="f0490332" -->
   A term query on `name.keyword` with value `MOI MOI` returns nothing on the canonical dishes. Correct diagnosis?

   - [ ] The dishes index is empty
   - [x] Keyword terms are exact and case-sensitive, and the stored value is Moi moi
   - [ ] Term queries require analysed input
   - [ ] Moi moi is unavailable to search

   <details><summary>Answer</summary>

   The stored whole value is Moi moi; MOI MOI is a different string and term performs no analysis to fold it — worked example 2's mechanism on a fresh dish.
   </details>

3. <!-- q: mcq id="5f41892e" -->
   In a bool query with a `must` clause present, what does a `should` clause do?

   - [ ] It is required, like `must`
   - [x] It adds score to matching documents without changing the hit set
   - [ ] It forbids matching documents
   - [ ] It suppresses `_score` from the reply

   <details><summary>Answer</summary>

   Optional boost: worked example 4's jollof clause promotes dish $1$ inside an unchanged two-hit set. Required-but-unscored is `filter`; forbidden is `must_not`.
   </details>

4. <!-- q: mcq id="91208012" -->
   Which clause in a bool query is required but contributes no score, making it the home for availability and price-ceiling conditions?

   - [ ] `must`
   - [ ] `should`
   - [x] `filter`
   - [ ] `must_not`

   <details><summary>Answer</summary>

   `filter`: required, unscored (worked example 4). Yes-or-no conditions there cannot distort the relevance order the `must` clause computes.
   </details>

5. <!-- q: mcq id="6fe6acd6" -->
   An owner report needs tag counts and average price but no dish documents. Which request shape answers it?

   - [ ] A match query sorted by price
   - [x] A search with `"size": 0` carrying a terms aggregation on `tags` and an avg aggregation on `price`
   - [ ] Six term queries, one per dish
   - [ ] A bool query with only `must_not` clauses

   <details><summary>Answer</summary>

   Size zero plus aggregations: buckets and metrics return, hits do not — worked example 5, the night-report shape.
   </details>

## Before moving on
<!-- bite: b95ca192-186d-4c01-857d-f64b0d5435ab -->

You can choose between `match`, `term`, `multi_match` and `bool`, and write an aggregation. **Next:** [[databases/engines/elasticsearch/05-querying-2|05 — Querying 2: Match, Term, Bool and Aggregations, Worked]], which runs each query and shows the hits, their order and the buckets.

## Related
<!-- bite: 7da880f2-1990-4595-aef6-5ecb57f7ac60 -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], predicates as the idea this lesson ranks instead of filters.
- The same six dishes as tables and B-tree questions: [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: d29aeb02-457b-4ee1-8a87-c0a5fe761d3a -->

**Level:** Beginner. Lesson 04 of the Elasticsearch subject, part 1 of 2 on querying. Covers analysed match with or semantics, exact term on keyword sub-fields, multi_match best-fields with the name boost, bool must/filter/must_not/should composition, `_source` filtering, `_score` against price sorting, highlighting as a named written shape, and size-zero terms-plus-avg aggregations over the canonical six dishes. Folded from the former NoSQL reference §7.3 query shapes (match, term, multi_match, bool, sort, `_source`, aggregations, highlighting), adapted to Mama Put dish search and credited here rather than copied; ageing payload details are corrected rather than carried — the reference's post-shaped examples, its date-range and date-histogram aggregations, and its draft-status must_not example are replaced by the dish fields and clauses above, and highlighting is taught as a written shape, not a run. **WRITTEN-NOT-RUN throughout:** no server was run, hit sets are modelled counts and scores are the diagram script's ordering toy (`scripts/diagrams/db_engines_elasticsearch.py`), never observed `_score` output.
