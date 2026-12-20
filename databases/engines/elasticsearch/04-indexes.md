---
id: 6334dd2f-9d49-4fd6-bbb7-f259b4752c1f
---

# Indexes

**The inverted index is a per-field dictionary from each token to the list of documents containing it, where each list entry is called a posting.**

## Before you start
<!-- bite: 39938843-3154-4640-86b9-f3389aa8c717 -->

You need:

- the query shapes of [[databases/engines/elasticsearch/03-querying|03 — Querying]] running over the six declared dishes;
- the theory counterpart first: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] owns secondary structures as an idea — an extra structure, maintained on write, that turns scans into lookups. This lesson teaches Elasticsearch's own such structure, the inverted index, and links back instead of re-teaching the theory. The contrast matters: a B-tree answers exact-key questions in key order, while this index answers word questions by token.

**After this lesson you will be able to:**

1. read a posting list for a token and combine lists with union and intersection, pricing each by list size;
2. trace the standard analyser chain on documents and on queries, and say why case folds in match but not in term;
3. place exact sorts and aggregations on keyword sub-fields instead of text fields;
4. price `from`/`size` pagination and name the cursor alternative for deep paging.

**How to study it:** every posting list below is modelled by the analyser in `scripts/diagrams/db_engines_elasticsearch.py` over the six canonical documents and asserted there before drawing. No server was run for this subject; shapes are WRITTEN-NOT-RUN and counts are the model's, labelled so.

## What the inverted index is
<!-- bite: 72078a15-1bb1-4968-9e14-607262bca4fc -->

Every search so far named dishes by words, so what structure actually holds the word-to-dish mapping, and what does a deep page of results really cost to reach? Indexing turns a document inside-out: instead of storing dishes with their words attached, the index stores words with their dishes attached, so a query reads the posting lists of its tokens and merges them — union for or, intersection for and — instead of reading every document. That inversion is the whole trick behind lesson 03's ranked piles, and it is also a write-time cost: every analysed field of every document pays tokenisation and posting maintenance on each write, the same secondary-structure bill the theory lesson prices for B-trees.

Mama Put's dishes index therefore holds, beside the stored documents themselves, token dictionaries for `name` and `description`, and exact-value structures for the keyword fields. Searches read the dictionaries; document reads fetch the stored fields.

## Think of it like this
<!-- bite: 81a1ea1e-03f2-4e2c-b7c3-af3a14fc4a91 -->

Think of the back-of-book index one more time, now opening it. Under R you do not find "rice dishes" as a phrase; you find the single word rice, then page numbers $1$ and $5$. Under F, fried lists page $5$ in the name index and pages $2$ and $5$ in the description index, because the two indexes are separate books. To answer "fried rice" you merge list F with list R and count overlaps; to answer "rice but not spicy" you subtract list S.

**Where the picture stops working.** Book pages are integers in order. Postings carry positions and frequencies inside segments, and merges across shards (lesson 07) collect lists from several Lucene indexes at once. The picture still prices the essential thing: a search costs lists read, not documents scanned, and deep pagination can still make you carry thousands of collected hits past the page you wanted.

## Where we stopped
<!-- bite: 737f0ff5-6ab7-4224-ab27-6cb5a7f5371a -->

Lesson 03 ended with ranked hits, bool composition and bucket counts over the six dishes, all answers without ever opening the structure beneath them. This lesson opens it: tokens, postings, analysers, keyword sub-fields, and the pagination bill.

## Terms used in this lesson
<!-- bite: 4dc3bd0d-5dbd-47d7-85d3-58f668dfd241 -->

1. **Token**: This is one analysed word unit from a text field or query, such as rice from Jollof rice after tokenising and lowercasing.
2. **Posting (list)**: This is the index entry for one token: the documents containing it in that field, carried inside a Lucene segment (lesson 06). Posting lists merge for multi-token queries.
3. **Analyser**: This is the tokeniser-plus-filters chain applied at index time (and, for match queries, at query time). The standard analyser tokenises on word boundaries and lowercases.
4. **Inverted index**: This is the whole token-to-documents structure per field: the dictionary of tokens with their posting lists, built from the documents and maintained on every write.
5. **Keyword sub-field**: This is the exact-value indexing of a text field under a dotted name such as `name.keyword`, serving term filters, sorts and aggregations that tokens cannot answer.
6. **From/size pagination**: This is offset paging over ranked hits: skip `from` hits, return `size`. Every skipped hit was still scored and collected into the top window.

## 1. Postings: reading the lists
<!-- bite: 73a4d76b-9655-49f7-936c-7eeed29dd239 -->

Open the model over the six documents (written shape; the lists are asserted in the diagram script). Field `name`: token rice posts to dishes $[1, 5]$; token fried posts to $[5]$ alone. Field `description`: rice posts to $[1, 5]$ again, while fried posts to $[2, 5]$, because Beans and plantain's description carries the words sweet fried plantain. A name match for fried rice merges fried $[5]$ with rice $[1, 5]$ under or semantics to hit set $\{1, 5\}$, and the overlap count per document is what lesson 03's scores priced. Keyword fields keep no token lists at all: tags rice is a whole-value entry pointing at $\{1, 5\}$ as labels, not as words inside longer strings.

## 2. Analysers: the same chain on both sides
<!-- bite: 5c888978-6609-4641-bdb3-1d0e614e8da4 -->

The standard analyser is a chain of two steps here: the standard tokeniser splits text into word tokens (punctuation separates, words survive), then the lowercase filter folds each token to lowercase. Index Jollof Rice! and the tokens are jollof and rice; query JOLLOF through a match and the chain folds it to jollof before any list is read, which is why match ignores case while term — which never analyses — does not. The custom analyser in the former reference (stop-word removal, stemming filters) is a different declared chain for fields whose language wants it; the dishes mapping of lesson 02 declared no custom analyser, so stop words such as and and with survive as ordinary tokens in the standard chain, and this lesson's lists include them honestly rather than pretending they vanish.

## 3. Keyword sub-fields: exact machinery beside tokens
<!-- bite: 38c76ed6-26e0-47b5-817f-3247380d0b79 -->

Whole-value questions cannot be answered from token lists: sorting dish names alphabetically, bucketing exact names, or filtering one exact name needs the undigested string. The `name.keyword` sub-field stores exactly that string per document, so term, sort and terms-aggregation requests run on whole values. The alternative — enabling fielddata on the text field to load token lists into memory for sorting and aggregating — is the expensive escape hatch this subject does not teach you to reach for in the entry path; the sub-field costs disk at index time and answers in one look-up-shaped read. Lesson 02 declared this sub-field for the same reason; here it is priced as machinery, not just named.

## 4. Pagination: from/size prices the skipped hits
<!-- bite: d7a25c55-51b7-482f-8793-561636782a8f -->

A search collects its top window of hits in score order, then returns the slice the request asks for. With `from` $0$ and `size` $10$, the window examined is $10$ positions. With `from` $9000$ and `size` $10$, the cluster still scores and collects $9010$ positions to hand you the last ten — $901$ times the examination for the same ten documents returned. On Mama Put's six dishes the page arithmetic is trivial (three pages of two), which is precisely why the cost hides until a real menu grows: offset paging charges by depth, and deep paging belongs to a cursor keyed on the sort values (`search_after` on a unique tie-breaker sort), named here as the honest alternative and priced in worked example 5.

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

**Put in the values:** the standard tokeniser splits Jollof Rice! into Jollof and Rice — the exclamation mark is a separator, not a token. The lowercase filter folds both: $\mathbf{jollof}$ and $\mathbf{rice}$ are the indexed tokens, in that order. The query JOLLOF walks the same chain and arrives as $\mathbf{jollof}$, so the match finds dish $1$'s posting list. A term query sending JOLLOF would compare the raw string against stored whole values and miss, because term never runs the chain — worked example 2 of lesson 03, now with its machinery showing.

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
5. **Believing the inverted index is free on writes.** Every analysed field pays posting maintenance per write — the theory lesson's secondary-structure bill, paid in segments (lesson 06).
6. **Searching keyword fields for fragments.** Tags rice matches the whole label rice and never the fragment ric. Fragment questions belong to analysed text.

## Limits: where this index bends
<!-- bite: 2512883b-68e1-4651-be38-e8db13fc1592 -->

- **One structure per field, priced per field.** Adding analysed fields multiplies posting maintenance on every write. Analyse what questions ask; store the rest as keywords or not at all.
- **Token lists are per field and per shard.** Name postings and description postings are separate dictionaries, and lesson 07 splits them across shard copies; the merge picture holds, the lists just arrive from more places.
- **Scores need the lists plus statistics.** Frequencies and document counts feed the ranking model of lesson 03; an empty intersection or a rare token changes scores, not just hit sets. Live scoring details remain queued checks.
- **All lists here are modelled.** No server built these postings for this subject. The Python analyser in the diagram script asserts every list and count over the canonical six documents, and a live run's explain and profile outputs are the queued confirmation.

## Check your understanding
<!-- bite: 65b3c6ea-53c7-49f1-a07d-fc55d3bf4c62 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bc2b5b83" -->
   A match query for rice reads posting lists instead of documents. What is one posting list?

   - [ ] The stored JSON of one document
   - [x] The documents containing one token in one field, such as rice in `name` posting to dishes $1$ and $5$
   - [ ] A list of user passwords
   - [ ] The cluster's node list

   <details><summary>Answer</summary>

   A token-to-documents entry inside the inverted index. Worked example 1 shows rice posting to $[1, 5]$ in both text fields; the search merges lists, it does not scan dishes.
   </details>

2. <!-- q: mcq id="8b5e6ea7" -->
   Why does match JOLLOF find dish $1$ while term JOLLOF on `name.keyword` would not?

   - [ ] Match ignores the query entirely
   - [x] Match runs the analyser chain (tokenise, lowercase) on the query; term performs no analysis and compares raw strings
   - [ ] Keyword fields store lowercased values always
   - [ ] The document was reindexed with capitals removed

   <details><summary>Answer</summary>

   The chain folds JOLLOF to jollof before list lookup (worked example 2); term sends the raw string against whole stored values, capital J and all.
   </details>

3. <!-- q: mcq id="588e3570" -->
   Sorting dishes by whole name alphabetically should run on which field?

   - [ ] The analysed text `name` tokens
   - [x] The `name.keyword` keyword sub-field
   - [ ] The `description` field
   - [ ] The document `_id` as text

   <details><summary>Answer</summary>

   The keyword sub-field stores one whole string per dish for exactly these reads (worked example 4). Token lists hold fragments and positions, not sortable wholes.
   </details>

4. <!-- q: mcq id="b38e471c" -->
   A page request asks from $500$, size $20$ over a large hit set. How many positions are examined?

   - [ ] $20$
   - [ ] $500$
   - [x] $520$
   - [ ] $480$

   <details><summary>Answer</summary>

   Examined $=$ from $+$ size $= 500 + 20 = \mathbf{520}$ positions to return $20$ documents — worked example 5's formula at the quiz's depth.
   </details>

5. <!-- q: mcq id="09209272" -->
   Tags rice is $\{1, 5\}$ and tags spicy is $\{4\}$. What does an or-search over the two tag values hit?

   - [ ] $0$ dishes, always empty
   - [x] Dishes $1$, $4$ and $5$ — the union of the two whole-value sets
   - [ ] All $6$ dishes
   - [ ] Only dish $4$

   <details><summary>Answer</summary>

   Union $\{1, 5\} \cup \{4\} = \{1, 4, 5\}$ priced by list sizes $2$ and $1$ — worked example 3's set operation on keyword values.
   </details>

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
2. Run the tag unions and intersections for rice, vegan and spicy; confirm $4$ for the lesson 04 union and $0$ for rice-and-vegan.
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

**Previous:** [[databases/engines/elasticsearch/03-querying|03 — Querying]].

**Next:** [[databases/engines/elasticsearch/05-transactions-and-concurrency|05 — Transactions and Concurrency]]. Visibility gets honest: refresh windows, optimistic writes by sequence number, bulk shape, and the multi-document transactions this engine plainly does not offer.

## Related
<!-- bite: 78b1db24-fcc6-414c-a877-82552329137d -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], secondary structures as the shared idea, B-tree there and inverted index here.
- The documents these lists index: [[databases/engines/elasticsearch/02-modelling-the-data|02 — Modelling the Data]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: d55a9507-55db-462f-accb-8be7bd137903 -->

**Level:** Intermediate. Lesson 04 of the Elasticsearch subject. Covers the inverted index and posting lists per field, union and intersection merging priced by list size, the standard analyser chain on document and query sides, keyword sub-fields for exact sorts and buckets, and `from`/`size` pagination cost with the `search_after` cursor named. Folded from the former NoSQL reference §7.4 (mapping with analysers and keyword sub-fields) adapted to Mama Put, and credited here rather than copied; the reference's custom analyser payload (stop and snowball filters) is corrected rather than carried — the declared standard chain used here keeps stop words as tokens, and a custom chain is presented as a declared choice to verify live, not as the dishes default. **WRITTEN-NOT-RUN throughout:** every posting list and count is modelled by the Python analyser in `scripts/diagrams/db_engines_elasticsearch.py` over the canonical six documents and asserted there; no server built an index for this subject.
