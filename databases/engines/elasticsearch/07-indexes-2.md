---
id: 6334dd2f-9d49-4fd6-bbb7-f259b4752c1f
---

# Indexes 2: Postings, Analysers and Paging, Worked

**A posting is one entry in the inverted index, a document that contains a token; an analyser decides what the tokens are.**

## Before you start
<!-- bite: 39938843-3154-4640-86b9-f3389aa8c717 -->

You should have read [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]], which covered posting lists, analysers, keyword sub-fields and paging cost. This lesson carries straight on from it.

## What postings and analysers are
<!-- bite: e309fcfb-7d55-4daa-975f-0f9eb9264e22 -->

Indexes 1 gave you postings, analysers and paging. What do they look like on real tokens and real pages?

## Worked example 1: one token, two posting lists
<!-- bite: 6f908f74-0572-4ae7-947e-b05dbd444d52 -->

**Formula.** Posting list for token $t$ in field $f$ $=$ documents whose analysed $f$-tokens contain $t$, in document order. Search reads lists; it does not scan documents.

**Knowns:** token rice; fields `name` and `description`; six canonical documents modelled in Python.

**Want:** the rice posting list in each text field $= ?$

## Worked example 1 continued: one token, two posting lists
<!-- bite: 255420c5-e525-4270-acf6-44f462629c49 -->

**Put in the values:** `name` tokens containing rice sit in dishes $\mathbf{[1, 5]}$. `description` tokens containing rice also sit in dishes $\mathbf{[1, 5]}$ — Jollof rice's description says rice, Fried rice's description begins with it. The keyword `tags` entry for the whole label rice likewise points at $\{1, 5\}$, by exact-value machinery rather than tokens. Three structures, one answer set, and a search for rice reads two short lists instead of six documents: that reads-lists-not-documents property is the inverted index earning its write-time bill.

![Token rice posting to dishes 1 and 5 in name, in description, and as a whole keyword tag, modelled lists.](images/es-04-postings-rice.svg)

## Worked example 2: the analyser chain, both sides
<!-- bite: 936eb9be-81b7-4207-94ba-c7ccf51cbead -->

**Formula.** Tokens out $=$ lowercase filter applied to tokeniser output, in that order, at index time and again at match-query time. Term queries skip the chain entirely.

**Knowns:** document text Jollof Rice! with capital letters and an exclamation mark; query text JOLLOF.

**Want:** the indexed tokens, and the query token $= ?$

## Worked example 2 continued: the analyser chain, both sides
<!-- bite: 80760971-add6-4ce6-a043-c45c71a18874 -->

**Put in the values:** the standard tokeniser splits Jollof Rice! into Jollof and Rice — the exclamation mark is a separator, not a token. The lowercase filter folds both: $\mathbf{jollof}$ and $\mathbf{rice}$ are the indexed tokens, in that order. The query JOLLOF walks the same chain and arrives as $\mathbf{jollof}$, so the match finds dish $1$'s posting list. A term query sending JOLLOF would compare the raw string against stored whole values and miss, because term never runs the chain — worked example 2 of lesson 05, now with its machinery showing.

![The standard analyser chain: tokenise Jollof Rice, lowercase both tokens, and run the same chain on the query.](images/es-04-analyser-chain.svg)

## Worked example 3: union names four, intersection names none
<!-- bite: d16a4157-6a2d-4eb8-9bc6-b0d7bd1ccb30 -->

**Formula.** Or hits $=$ union of posting sets. And hits $=$ intersection. Cost driver $=$ sizes of the lists read (whole-value sets here for the keyword tags).

**Knowns:** tags rice $= \{1, 5\}$; tags vegan $= \{2, 6\}$ over the six dishes.

**Want:** union size, intersection size, and the members $= ?$

## Worked example 3 continued: union names four, intersection names none
<!-- bite: 52e3b78a-0936-4fe2-a121-e81e6b4ad4bd -->

**Put in the values:** union $= \{1, 5\} \cup \{2, 6\} = \mathbf{\{1, 2, 5, 6\}}$, $\mathbf{4}$ dishes — every dish tagged rice or vegan. Intersection $= \{1, 5\} \cap \{2, 6\} = \mathbf{\varnothing}$, $\mathbf{0}$ dishes, because no canonical dish carries both labels. The empty intersection is a correct answer, not a failure: the lists were read, priced by their sizes $2$ and $2$, and the merge proved disjointness without touching the other $2$ dishes' documents at all.

![Tag posting sets sized two each: their union names four dishes and their intersection names none, modelled.](images/es-04-set-ops.svg)

## Worked example 4: exact machinery for whole-name questions
<!-- bite: 56934e72-983e-4d6e-ad7b-323d4d07025b -->

**Formula.** Exact whole-value hits, sorts and buckets $=$ reads over the keyword sub-field's stored strings, one whole value per document. Text-token lists answer none of these without the fielddata escape hatch.

**Knowns:** six dish names stored whole under `name.keyword`; the exact term Fried rice; alphabetical whole-name order.

**Want:** exact-term hits, and the first name in whole-value order $= ?$

## Worked example 4 continued: exact machinery for whole-name questions
<!-- bite: 658199d3-abad-4c05-b88f-55bf5c5b6e2e -->

**Put in the values:** term on `name.keyword` for Fried rice names $\mathbf{1}$ dish, dish $5$, whole string compared whole. Sorting the six stored names as whole values puts Beans and plantain first alphabetically — one of $\mathbf{6}$ names ordered without reading a single token list. Ask either question of the analysed `name` field and you are asking tokens to behave as whole strings; the sub-field exists so you never have to.

![Whole-value questions routed to the keyword sub-field: exact terms, sorts and tag buckets all read stored strings.](images/es-04-keyword-subfield.svg)

## Worked example 5: deep paging examines nine hundred times more
<!-- bite: 49d1685e-aea1-458c-8912-b55dc7f94f0b -->

**Formula.** Positions examined $=$ from $+$ size. The returned page is always `size` documents; the examined window grows with depth.

**Knowns:** two modelled requests over a large hit set: from $0$, size $10$; from $9000$, size $10$. Mama Put's own six dishes page as $(0,2), (2,2), (4,2)$ — $3$ pages.

**Want:** positions examined by each request, and their ratio $= ?$

## Worked example 5 continued: deep paging examines nine hundred times more
<!-- bite: ad99e459-e786-4537-b8d2-4fac55d70c46 -->

**Put in the values:** shallow page examines $0 + 10 = \mathbf{10}$ positions. Deep page examines $9000 + 10 = \mathbf{9010}$ positions for the same $10$ documents handed back. Ratio $= 9010 \div 10 = \mathbf{901}$ times as many positions examined, one division after the two additions. On six dishes nobody feels this; on a grown menu the `from` a user can type becomes a bill the cluster pays per request, which is why deep paging moves to a `search_after` cursor over a tie-broken sort — named, priced, and left as the advanced path it is.

![Positions examined for one ten-document page: ten from the top against nine thousand and ten from deep down, modelled.](images/es-04-pagination.svg)

## Common pitfalls
<!-- bite: f57e4342-1f59-4d45-95bc-a1c5f0b2a280 -->

1. **Expecting term to analyse.** Term compares raw whole values; case and punctuation are part of the comparison (worked example 2). Folded questions belong to match.
2. **Aggregating or sorting on the text field.** Tokens are not whole values. Route exact sorts, buckets and terms to keyword fields and sub-fields (worked example 4) instead of reaching for fielddata.
3. **Assuming the standard analyser removes stop words.** It does not; and and with tokenise like any word in the declared standard chain (section 2). A custom analyser is a declared choice with its own lessons to verify, not a default to assume.
4. **Typing deep pages with from.** Examined positions grow with `from` (worked example 5). User-typed offsets are a cost dial; cursors over sort keys are the deep path.
5. **Believing the inverted index is free on writes.** Every analysed field pays posting maintenance per write — the theory lesson's secondary-structure bill, paid in segments (lesson 10).
6. **Searching keyword fields for fragments.** Tags rice matches the whole label rice and never the fragment ric. Fragment questions belong to analysed text.

## Limits: where this index bends
<!-- bite: 2512883b-68e1-4651-be38-e8db13fc1592 -->

- **One structure per field, priced per field.** Adding analysed fields multiplies posting maintenance on every write. Analyse what questions ask; store the rest as keywords or not at all.
- **Token lists are per field and per shard.** Name postings and description postings are separate dictionaries, and lesson 11 splits them across shard copies; the merge picture holds, the lists just arrive from more places.
- **Scores need the lists plus statistics.** Frequencies and document counts feed the ranking model of lesson 04; an empty intersection or a rare token changes scores, not just hit sets. Live scoring details remain queued checks.
- **All lists here are modelled.** No server built these postings for this subject. The Python analyser in the diagram script asserts every list and count over the canonical six documents, and a live run's explain and profile outputs are the queued confirmation.

## Check your understanding: worked problems
<!-- bite: 8b5b1b16-372a-4899-8ded-6fade9439dc4 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="44528a57" answer="520" -->
   A request asks from $500$ with size $20$. How many hit positions are examined to return the page?

   <details><summary>Answer</summary>

   520. Examined $= 500 + 20 = \mathbf{520}$, worked example 5's addition at a shallower depth than the lesson's $9000$.
   </details>

2. <!-- q: exact id="098d2994" answer="1" -->
   Over the six canonical dishes, the keyword `tags` value spicy posts to how many dishes?

   <details><summary>Answer</summary>

   1. Only dish $4$, Suya platter, carries the whole label spicy: $\mathbf{1}$, the posting-set size worked example 3's method reads directly.
   </details>

3. <!-- q: open id="cee922c8" -->
   Token fried posts to $[5]$ in `name` and $[2, 5]$ in `description`. A name-only match for fried rice hits which dishes, and why does dish $2$ miss?

   <details><summary>Answer</summary>

   Model answer: dishes $5$ and $1$ — name fried $[5]$ union name rice $[1, 5]$. Dish $2$ misses because its fried token lives only in its description, and a name-only query never reads that field's lists (worked example 1's per-field lists).
   </details>

4. <!-- q: open id="c597c598" -->
   A menu page offers page numbers a user can type, letting `from` grow without bound. Name the cost mechanism and the honest alternative.

   <details><summary>Answer</summary>

   Model answer: examined positions $=$ from $+$ size grow with the typed offset, so each deep page re-scores and re-collects every skipped hit (worked example 5). The alternative is a `search_after` cursor keyed on the sort values with a unique tie-breaker, paging forward from the last returned hit instead of counting from the top.
   </details>

## Practice: open the lists yourself
<!-- bite: 9e0e38c8-236b-4fcc-9847-e8d896534a41 -->

1. Write the token lists for name and description over the six dishes by hand (analyser chain first), then check rice, fried and the description-only hits against worked examples 1 and 3.
2. Run the tag unions and intersections for rice, vegan and spicy; confirm $4$ for the lesson 06 union and $0$ for rice-and-vegan.
3. Page the six dishes by `from`/`size` in twos ($3$ pages), then compute the modelled deep-page bill for from $9000$, size $10$ by the formula.
4. Sort by `name.keyword` and confirm Beans and plantain lands first.

**Done when** your hand-built lists match the modelled postings, the union and intersection counts are $4$ and $0$, the page walk covers $6$ dishes in $3$ pages, and the deep-page arithmetic reads $9010$ examined for $10$ returned.

## Before moving on
<!-- bite: 7b28a067-d60d-4462-be3a-4d767e67fcfe -->

You are ready for the next note when you can, without looking:

- build posting lists for a token in two fields and merge them for or and and;
- trace the standard analyser chain on a document and on a query;
- price pagination by from $+$ size and name the cursor alternative.

**Recap:** the inverted index stores tokens pointing at documents per field, the standard analyser (tokenise, lowercase) runs on both sides of a match, keyword sub-fields carry whole values for exact work, and offset paging bills by depth — all modelled lists over the canonical six, asserted in code.

**Previous:** [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]].

**Next:** [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]]. Visibility gets honest: refresh windows, optimistic writes by sequence number, bulk shape, and the multi-document transactions this engine plainly does not offer.

## Related
<!-- bite: 78b1db24-fcc6-414c-a877-82552329137d -->
- Previous: [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]] — posting lists, analysers, keyword sub-fields and paging cost.

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], secondary structures as the shared idea, B-tree there and inverted index here.
- The documents these lists index: [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: d55a9507-55db-462f-accb-8be7bd137903 -->

**Level:** Intermediate. Lesson 07 of the Elasticsearch subject, part 2 of 2 on indexes. Covers the inverted index and posting lists per field, union and intersection merging priced by list size, the standard analyser chain on document and query sides, keyword sub-fields for exact sorts and buckets, and `from`/`size` pagination cost with the `search_after` cursor named. Folded from the former NoSQL reference §7.4 (mapping with analysers and keyword sub-fields) adapted to Mama Put, and credited here rather than copied; the reference's custom analyser payload (stop and snowball filters) is corrected rather than carried — the declared standard chain used here keeps stop words as tokens, and a custom chain is presented as a declared choice to verify live, not as the dishes default. **WRITTEN-NOT-RUN throughout:** every posting list and count is modelled by the Python analyser in `scripts/diagrams/db_engines_elasticsearch.py` over the canonical six documents and asserted there; no server built an index for this subject.
