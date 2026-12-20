---
id: ac1ced38-a0ff-4bb8-9f3f-3890541eef08
---

# Querying

**Querying in Elasticsearch is sending a JSON query object in a search request and receiving ranked hits: each hit carries a document id, the fields `_source` allows through, and a relevance `_score` unless the sort asks for something else.**

## Before you start
<!-- bite: 26ec8bc6-613e-4608-892c-48e8faa74bbb -->

You need:

- the declared `dishes` mapping and six indexed dishes from [[databases/engines/elasticsearch/02-modelling-the-data|02 — Modelling the Data]];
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

## Worked example 1: match OR ranks the two-token dish first
<!-- bite: f5d25457-0573-489c-bf16-37ece12fa43b -->

**Formula.** Match hits $=$ documents carrying at least one query token in the field (operator or). Modelled score $=$ sum over matched tokens of idf $\times$ term frequency, with rarer tokens weighing more; ordering, not the toy's decimals, is the lesson.

**Knowns:** query fried rice analyses to tokens fried and rice. Field `name`. Scores modelled in Python: Fried rice $\mathbf{2.57}$, Jollof rice $\mathbf{1.03}$.

**Want:** the hit list in order $= ?$

## Worked example 1 continued: match OR ranks the two-token dish first
<!-- bite: 2a5d99f9-7814-4d15-840b-c5a88102be8b -->

**Put in the values:** Fried rice carries both tokens in `name`, so it hits and tops the list at model score $\mathbf{2.57}$. Jollof rice carries rice alone, hits under or, and follows at $\mathbf{1.03}$. The other four dish names carry neither token in `name` and stay out — $\mathbf{2}$ hits of $6$, exactly the pile picture from the everyday section. A live cluster's `_score` numbers will differ from the toy's; the order and the count are the claims this subject makes.

![Match or on name: Fried rice carrying both tokens outranks Jollof rice carrying rice alone, modelled scores.](images/es-03-match-or.svg)

## Worked example 2: term exact, match analysed, same words
<!-- bite: bf8e6c1f-6e60-4010-9573-8042fe53e3ce -->

**Formula.** Term hits $=$ documents storing the exact whole value. Match hits $=$ documents whose analysed tokens contain a query token, query side analysed too.

**Knowns:** stored `name.keyword` value Jollof rice on dish $1$; query forms Jollof rice exact, jollof rice lowercased, and match JOLLOF on the text field.

**Want:** hits for the three forms $= ?$

## Worked example 2 continued: term exact, match analysed, same words
<!-- bite: 8a3665fd-559d-4091-a807-df7f0c50f1b1 -->

**Put in the values:** term exact case names $\mathbf{1}$ dish, dish $1$. Term lowercased names $\mathbf{0}$, because the stored keyword keeps its capital and term performs no analysis to fold the query. Match JOLLOF names $\mathbf{1}$ dish, because the analyser lowercases the query token and finds jollof in dish $1$'s name tokens. Three forms, two mechanisms, and the field choice — not the words — decides which mechanism you asked for.

![Exact keyword terms against analysed match: case decides the term forms and not the match form, modelled counts.](images/es-03-term-keyword.svg)

## Worked example 3: the name boost decides a three-way race
<!-- bite: c147b3d4-e684-4359-a7a2-0f10020b8e28 -->

**Formula.** Multi-match best-fields score $=$ the document's best field score, with field score $=$ boost $\times$ sum of idf $\times$ term frequency over matched tokens in that field. Name boost $= 3$, description boost $= 1$.

**Knowns:** query fried rice over `name^3` and `description`. Modelled best-field scores: Fried rice $\mathbf{7.71}$ (name), Jollof rice $\mathbf{3.09}$ (name), Beans and plantain $\mathbf{1.03}$ (description).

**Want:** the hit order, and the order under a price sort $= ?$

## Worked example 3 continued: the name boost decides a three-way race
<!-- bite: 7fa58157-7cf7-426b-8299-d623c2783242 -->

**Put in the values:** Fried rice tops the list at $\mathbf{7.71}$ because its best field is the trebled name carrying both tokens; its description match adds nothing under best-fields, which is the shape's honesty, not a bug. Jollof rice follows at $\mathbf{3.09}$ on trebled name-rice alone. Beans and plantain trails at $\mathbf{1.03}$ on the single word fried inside its description ("sweet fried plantain") — $\mathbf{3}$ hits, the third arriving only because two fields were searched. Sort the same hits by `price` ascending instead and the top two swap: Jollof rice $1500$ before Fried rice $1800$, relevance deliberately overruled.

![Multi-match with the name field boosted threefold: model scores put Fried rice first, Jollof rice second, Beans third.](images/es-03-multi-boost.svg)

## Worked example 4: bool clauses each doing their own job
<!-- bite: 248da150-6f64-4990-b910-f503ccb3879e -->

**Formula.** Bool hits $=$ documents passing every `must` and `filter` clause and no `must_not` clause; `should` clauses only add score when required clauses already constrain the hit set. Reply fields $=$ the `_source` list.

**Knowns:** `must` multi-match rice over name and description; `filter` available true and price at most $2000$; `must_not` term tags spicy; `should` match name jollof. `_source` names name and price only.

**Want:** hits after each clause group, the final order, and the returned fields $= ?$

## Worked example 4 continued: bool clauses each doing their own job
<!-- bite: aaf73864-765f-4da0-85d5-5cb5f6b8d9bd -->

**Put in the values:** the `must` clause alone names dishes $1$ and $5$, the rice dishes. Both pass `available` true and price at most $2000$ ($1500$ and $1800$), so the filters keep $\mathbf{2}$ and change no score. Neither carries the spicy tag, so `must_not` removes $\mathbf{0}$ of the two. The `should` clause matches jollof in dish $1$'s name only, adding score there and putting **Jollof rice first, Fried rice second** — same hit set, promoted leader. Each hit returns only `name` and `price` through `_source`; the descriptions stay in the index and out of the reply.

![Bool composition on the rice search: must and filters fix the set, should promotes Jollof rice to first.](images/es-03-bool-query.svg)

## Worked example 5: buckets and an average, with no documents returned
<!-- bite: 9ed98d74-9480-421b-a345-200c645fba3c -->

**Formula.** Terms buckets $=$ document counts per whole keyword value. Average price $=$ sum of prices $\div$ documents averaged, here over all $6$ dishes with `"size": 0$ suppressing hits.

**Knowns:** the six price and tag sets: $1500, 1200, 2500, 2000, 1800, 900$; tags rice on $2$, vegan on $2$, six further tags on $1$ each.

**Want:** the top buckets, and the average price $= ?$

## Worked example 5 continued: buckets and an average, with no documents returned
<!-- bite: a80bc175-d004-4dce-b325-d53cdf1bdda3 -->

**Put in the values:** sum the prices one addition at a time: $1500 + 1200 = 2700$; $2700 + 2500 = 5200$; $5200 + 2000 = 7200$; $7200 + 1800 = 9000$; $9000 + 900 = \mathbf{9900}$. Average $= 9900 \div 6 = \mathbf{1650}$ naira. Buckets: tags rice $\mathbf{2}$ dishes and tags vegan $\mathbf{2}$ dishes lead, then party, protein, swallow, grill, spicy and steam at $1$ each — $10$ tag assignments over $6$ documents. The reply carries those numbers and $\mathbf{0}$ hits, because size $0$ asked for analytics, not documents.

![Terms buckets on tags and the average price over all six dishes, returned with no hits at size zero.](images/es-03-aggregations.svg)

## Common pitfalls
<!-- bite: d55b87f8-9ee6-47fb-bf45-252493850826 -->

1. **Expecting match to require every word.** Default operator or means one token is enough to hit; Fried rice outranks Jollof rice, but Jollof rice still appears (worked example 1). Tighten to and only when every word is truly required.
2. **Sending analysed expectations to a term query.** Term on `name.keyword` with lowercased text matches nothing (worked example 2). Case is part of the value.
3. **Summing field scores in your head for multi_match.** Best-fields takes the best field only; Fried rice's description match adds nothing once its boosted name wins (worked example 3). Read the type before predicting scores.
4. **Putting must conditions in filter and blaming the ranking.** Filter clauses are unscored by design (worked example 4); a condition that should influence order belongs in `must` or `should`.
5. **Forgetting _source and returning whole documents.** Replies carry every stored field by default; `_source` restricts the reply without touching the index (worked example 4).
6. **Aggregating a text field for exact buckets.** Terms on analysed text buckets tokens and is the wrong tool; keyword fields exist for buckets (section 5).

## Limits: where this querying bends
<!-- bite: eec2ffd4-4fc9-4be7-9bf5-14de03766552 -->

- **Scores are modelled, orderings are the claim.** No server ran for this subject, so every `_score`-shaped number is the Python toy's boost-times-idf arithmetic, asserted in the diagram script. Live BM25-flavoured scores, field-length norms and tie behaviour are queued checks; counts, hit sets and clause semantics are what the lessons assert.
- **Match is not safe for every text.** Analysed match over codes, ids or phone-shaped strings tokenises them into pieces you did not intend; exact identifiers belong on keyword fields with term queries.
- **Bool should needs a required clause to boost against.** With no `must` or `filter`, should-only queries behave as optional-or semantics; the promotion trick of worked example 4 depends on the required set existing.
- **Deep paging and highlighting carry costs lesson 04 prices.** The `from`/`size` window and fragment generation are named here and priced there; neither is free at depth.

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

## Check your understanding: worked problems
<!-- bite: 1c726953-11ca-4c23-9bab-b1779a1baef9 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="5aed98cf" answer="1480" -->
   Over the five available canonical dishes (prices $1500, 1200, 2000, 1800, 900$), what is the average price to the nearest naira?

   <details><summary>Answer</summary>

   1480. Sum $= 1500 + 1200 + 2000 + 1800 + 900 = 7400$; $7400 \div 5 = \mathbf{1480}$ naira, worked example 5's averaging over the available subset.
   </details>

2. <!-- q: exact id="67389a93" answer="1" -->
   A modelled `match` on `description` for the single token vegan runs over the six canonical dish descriptions. How many documents hit?

   <details><summary>Answer</summary>

   1. Only dish $6$'s description ("Steamed bean cake, a light vegan dish") carries the token: $\mathbf{1}$ hit. Dish $2$ is vegan by tag, not by description word — the field decides the hit set, as in worked example 1.
   </details>

3. <!-- q: open id="f89819b6" -->
   A bool query has must rice, filter available true, and should match name suya. Which dishes hit, and does the should clause change the hit set or only the order?

   <details><summary>Answer</summary>

   Model answer: the must clause names dishes $1$ and $5$ and both pass the availability filter, so the hit set is those two rice dishes. The should clause matches neither name (suya is dish $4$, outside the must set), so it changes neither the set nor the order here; with jollof instead it would only promote dish $1$ — worked example 4's mechanism.
   </details>

4. <!-- q: open id="e10e4e6d" -->
   The same fried-rice multi_match hits are re-sorted by `price` ascending instead of `_score`. State the top two in the new order and the prices that decide it.

   <details><summary>Answer</summary>

   Model answer: Jollof rice first at $1500$, then Fried rice at $1800$ — the relevance order of worked example 3 deliberately overruled by the field sort, exactly the swap section 3 names.
   </details>

## Practice: ask the search box's questions
<!-- bite: 8058b978-9284-4f8b-ad61-52ccc89f3190 -->

1. Run worked example 1's match and worked example 2's three forms; predict each hit list, then compare (your `_score` values will differ from the toy's; orders should not).
2. Run the multi_match of section 3 in both sorts: `_score` desc, then `price` asc. Confirm the top-two swap.
3. Compose worked example 4's bool query with `_source` limited to name and price; toggle should between jollof and suya and watch set against order.
4. Run the size-zero aggregation request and read the tag buckets plus average without any hits.

**Done when** match names $2$ on `name`, the boosted multi-match names $3$ with Fried rice first by score and Jollof rice first by price, the bool set holds $2$ with Jollof rice promoted, and the aggregations return $1650$ with zero hits.

## Before moving on
<!-- bite: 4a19634d-7b81-4e82-9446-f3243041d949 -->

You are ready for the next note when you can, without looking:

- separate analysed match, exact term, boosted multi-field search and bool clauses by the job each does;
- predict hit sets and orders for the six canonical dishes before running them;
- read a size-zero aggregation reply as buckets plus a metric, with no documents attached.

**Recap:** match ranks partial word agreement, term demands exact whole values, multi_match boosts the name field through best-fields, bool splits scoring clauses from filtering clauses, `_source` and sort shape the reply, and aggregations count the menu without returning it — all scores here a named Python model, never an observed `_score`.

**Previous:** [[databases/engines/elasticsearch/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/elasticsearch/04-indexes|04 — Indexes]]. The postings under every query get opened up: the inverted index itself, analysers step by step, keyword sub-fields, and what deep pagination really costs.

## Related
<!-- bite: 45d47cde-3da6-40f7-8b75-53b0d395dff4 -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], predicates as the idea this lesson ranks instead of filters.
- The same six dishes as tables and B-tree questions: [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: c20679a4-8c7f-4cbe-826d-fb96af0e5221 -->

**Level:** Beginner. Lesson 03 of the Elasticsearch subject. Covers analysed match with or semantics, exact term on keyword sub-fields, multi_match best-fields with the name boost, bool must/filter/must_not/should composition, `_source` filtering, `_score` against price sorting, highlighting as a named written shape, and size-zero terms-plus-avg aggregations over the canonical six dishes. Folded from the former NoSQL reference §7.3 query shapes (match, term, multi_match, bool, sort, `_source`, aggregations, highlighting), adapted to Mama Put dish search and credited here rather than copied; ageing payload details are corrected rather than carried — the reference's post-shaped examples, its date-range and date-histogram aggregations, and its draft-status must_not example are replaced by the dish fields and clauses above, and highlighting is taught as a written shape, not a run. **WRITTEN-NOT-RUN throughout:** no server was run, hit sets are modelled counts and scores are the diagram script's ordering toy (`scripts/diagrams/db_engines_elasticsearch.py`), never observed `_score` output.
