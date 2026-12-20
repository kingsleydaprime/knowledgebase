---
id: d81eb1bb-8718-4c7b-a4e2-7a5a066a85b4
---

# Indexes 1: Postings, Analysers and Paging

**The inverted index is a per-field dictionary from each token to the list of documents containing it, where each list entry is called a posting.**

## Before you start
<!-- bite: e6178979-8cd9-4eeb-a1ac-80ceb3e06ed6 -->

You need:

- the query shapes of [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]] running over the six declared dishes;
- the theory counterpart first: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] owns secondary structures as an idea — an extra structure, maintained on write, that turns scans into lookups. This lesson teaches Elasticsearch's own such structure, the inverted index, and links back instead of re-teaching the theory. The contrast matters: a B-tree answers exact-key questions in key order, while this index answers word questions by token.

**After this lesson you will be able to:**

1. read a posting list for a token and combine lists with union and intersection, pricing each by list size;
2. trace the standard analyser chain on documents and on queries, and say why case folds in match but not in term;
3. place exact sorts and aggregations on keyword sub-fields instead of text fields;
4. price `from`/`size` pagination and name the cursor alternative for deep paging.

**How to study it:** every posting list below is modelled by the analyser in `scripts/diagrams/db_engines_elasticsearch.py` over the six canonical documents and asserted there before drawing. No server was run for this subject; shapes are WRITTEN-NOT-RUN and counts are the model's, labelled so.

## What the inverted index is
<!-- bite: 72078a15-1bb1-4968-9e14-607262bca4fc -->

Every search so far named dishes by words, so what structure actually holds the word-to-dish mapping, and what does a deep page of results really cost to reach? Indexing turns a document inside-out: instead of storing dishes with their words attached, the index stores words with their dishes attached, so a query reads the posting lists of its tokens and merges them — union for or, intersection for and — instead of reading every document. That inversion is the whole trick behind lesson 04's ranked piles, and it is also a write-time cost: every analysed field of every document pays tokenisation and posting maintenance on each write, the same secondary-structure bill the theory lesson prices for B-trees.

Mama Put's dishes index therefore holds, beside the stored documents themselves, token dictionaries for `name` and `description`, and exact-value structures for the keyword fields. Searches read the dictionaries; document reads fetch the stored fields.

## Think of it like this
<!-- bite: 81a1ea1e-03f2-4e2c-b7c3-af3a14fc4a91 -->

Think of the back-of-book index one more time, now opening it. Under R you do not find "rice dishes" as a phrase; you find the single word rice, then page numbers $1$ and $5$. Under F, fried lists page $5$ in the name index and pages $2$ and $5$ in the description index, because the two indexes are separate books. To answer "fried rice" you merge list F with list R and count overlaps; to answer "rice but not spicy" you subtract list S.

**Where the picture stops working.** Book pages are integers in order. Postings carry positions and frequencies inside segments, and merges across shards (lesson 11) collect lists from several Lucene indexes at once. The picture still prices the essential thing: a search costs lists read, not documents scanned, and deep pagination can still make you carry thousands of collected hits past the page you wanted.

## Where we stopped
<!-- bite: 737f0ff5-6ab7-4224-ab27-6cb5a7f5371a -->

Lesson 04 ended with ranked hits, bool composition and bucket counts over the six dishes, all answers without ever opening the structure beneath them. This lesson opens it: tokens, postings, analysers, keyword sub-fields, and the pagination bill.

## Terms used in this lesson
<!-- bite: 4dc3bd0d-5dbd-47d7-85d3-58f668dfd241 -->

1. **Token**: This is one analysed word unit from a text field or query, such as rice from Jollof rice after tokenising and lowercasing.
2. **Posting (list)**: This is the index entry for one token: the documents containing it in that field, carried inside a Lucene segment (lesson 10). Posting lists merge for multi-token queries.
3. **Analyser**: This is the tokeniser-plus-filters chain applied at index time (and, for match queries, at query time). The standard analyser tokenises on word boundaries and lowercases.
4. **Inverted index**: This is the whole token-to-documents structure per field: the dictionary of tokens with their posting lists, built from the documents and maintained on every write.
5. **Keyword sub-field**: This is the exact-value indexing of a text field under a dotted name such as `name.keyword`, serving term filters, sorts and aggregations that tokens cannot answer.
6. **From/size pagination**: This is offset paging over ranked hits: skip `from` hits, return `size`. Every skipped hit was still scored and collected into the top window.

## 1. Postings: reading the lists
<!-- bite: 73a4d76b-9655-49f7-936c-7eeed29dd239 -->

Open the model over the six documents (written shape; the lists are asserted in the diagram script). Field `name`: token rice posts to dishes $[1, 5]$; token fried posts to $[5]$ alone. Field `description`: rice posts to $[1, 5]$ again, while fried posts to $[2, 5]$, because Beans and plantain's description carries the words sweet fried plantain. A name match for fried rice merges fried $[5]$ with rice $[1, 5]$ under or semantics to hit set $\{1, 5\}$, and the overlap count per document is what lesson 04's scores priced. Keyword fields keep no token lists at all: tags rice is a whole-value entry pointing at $\{1, 5\}$ as labels, not as words inside longer strings.

## 2. Analysers: the same chain on both sides
<!-- bite: 5c888978-6609-4641-bdb3-1d0e614e8da4 -->

The standard analyser is a chain of two steps here: the standard tokeniser splits text into word tokens (punctuation separates, words survive), then the lowercase filter folds each token to lowercase. Index Jollof Rice! and the tokens are jollof and rice; query JOLLOF through a match and the chain folds it to jollof before any list is read, which is why match ignores case while term — which never analyses — does not. The custom analyser in the former reference (stop-word removal, stemming filters) is a different declared chain for fields whose language wants it; the dishes mapping of lesson 02 declared no custom analyser, so stop words such as and and with survive as ordinary tokens in the standard chain, and this lesson's lists include them honestly rather than pretending they vanish.

## 3. Keyword sub-fields: exact machinery beside tokens
<!-- bite: 38c76ed6-26e0-47b5-817f-3247380d0b79 -->

Whole-value questions cannot be answered from token lists: sorting dish names alphabetically, bucketing exact names, or filtering one exact name needs the undigested string. The `name.keyword` sub-field stores exactly that string per document, so term, sort and terms-aggregation requests run on whole values. The alternative — enabling fielddata on the text field to load token lists into memory for sorting and aggregating — is the expensive escape hatch this subject does not teach you to reach for in the entry path; the sub-field costs disk at index time and answers in one look-up-shaped read. Lesson 02 declared this sub-field for the same reason; here it is priced as machinery, not just named.

## 4. Pagination: from/size prices the skipped hits
<!-- bite: d7a25c55-51b7-482f-8793-561636782a8f -->

A search collects its top window of hits in score order, then returns the slice the request asks for. With `from` $0$ and `size` $10$, the window examined is $10$ positions. With `from` $9000$ and `size` $10$, the cluster still scores and collects $9010$ positions to hand you the last ten — $901$ times the examination for the same ten documents returned. On Mama Put's six dishes the page arithmetic is trivial (three pages of two), which is precisely why the cost hides until a real menu grows: offset paging charges by depth, and deep paging belongs to a cursor keyed on the sort values (`search_after` on a unique tie-breaker sort), named here as the honest alternative and priced in worked example 5.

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

## Before moving on
<!-- bite: 16828594-e036-4842-966d-b1a2984fe535 -->

You can read posting lists, follow an analyser and price deep paging. **Next:** [[databases/engines/elasticsearch/07-indexes-2|07 — Indexes 2: Postings, Analysers and Paging, Worked]], which reads posting lists, runs the analyser chain and prices deep paging.

## Related
<!-- bite: a165a667-c860-4827-bec8-825bd994067a -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], secondary structures as the shared idea, B-tree there and inverted index here.
- The documents these lists index: [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: d5b4a5bf-af16-4eaf-841f-caaa6ed62f74 -->

**Level:** Intermediate. Lesson 06 of the Elasticsearch subject, part 1 of 2 on indexes. Covers the inverted index and posting lists per field, union and intersection merging priced by list size, the standard analyser chain on document and query sides, keyword sub-fields for exact sorts and buckets, and `from`/`size` pagination cost with the `search_after` cursor named. Folded from the former NoSQL reference §7.4 (mapping with analysers and keyword sub-fields) adapted to Mama Put, and credited here rather than copied; the reference's custom analyser payload (stop and snowball filters) is corrected rather than carried — the declared standard chain used here keeps stop words as tokens, and a custom chain is presented as a declared choice to verify live, not as the dishes default. **WRITTEN-NOT-RUN throughout:** every posting list and count is modelled by the Python analyser in `scripts/diagrams/db_engines_elasticsearch.py` over the canonical six documents and asserted there; no server built an index for this subject.
