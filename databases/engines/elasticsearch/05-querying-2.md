---
id: ac1ced38-a0ff-4bb8-9f3f-3890541eef08
---

# Querying 2: Match, Term, Bool and Aggregations, Worked

**Match, term and bool queries decide which documents an Elasticsearch search returns and in what order; aggregations count and group them.**

## Before you start
<!-- bite: 26ec8bc6-613e-4608-892c-48e8faa74bbb -->

You should have read [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]], which covered `match`, `term`, `multi_match`, `bool` and aggregations. This lesson carries straight on from it.

## What the queries return
<!-- bite: d7283f8d-2634-45ac-ae2a-6577bfac51e1 -->

Querying 1 gave you the query types and aggregations. What do they return, and in what order?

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
- **Deep paging and highlighting carry costs lesson 06 prices.** The `from`/`size` window and fragment generation are named here and priced there; neither is free at depth.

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

**Previous:** [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]].

**Next:** [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]]. The postings under every query get opened up: the inverted index itself, analysers step by step, keyword sub-fields, and what deep pagination really costs.

## Related
<!-- bite: 45d47cde-3da6-40f7-8b75-53b0d395dff4 -->
- Previous: [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]] — `match`, `term`, `multi_match`, `bool` and aggregations.

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], predicates as the idea this lesson ranks instead of filters.
- The same six dishes as tables and B-tree questions: [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: c20679a4-8c7f-4cbe-826d-fb96af0e5221 -->

**Level:** Beginner. Lesson 05 of the Elasticsearch subject, part 2 of 2 on querying. Covers analysed match with or semantics, exact term on keyword sub-fields, multi_match best-fields with the name boost, bool must/filter/must_not/should composition, `_source` filtering, `_score` against price sorting, highlighting as a named written shape, and size-zero terms-plus-avg aggregations over the canonical six dishes. Folded from the former NoSQL reference §7.3 query shapes (match, term, multi_match, bool, sort, `_source`, aggregations, highlighting), adapted to Mama Put dish search and credited here rather than copied; ageing payload details are corrected rather than carried — the reference's post-shaped examples, its date-range and date-histogram aggregations, and its draft-status must_not example are replaced by the dish fields and clauses above, and highlighting is taught as a written shape, not a run. **WRITTEN-NOT-RUN throughout:** no server was run, hit sets are modelled counts and scores are the diagram script's ordering toy (`scripts/diagrams/db_engines_elasticsearch.py`), never observed `_score` output.
