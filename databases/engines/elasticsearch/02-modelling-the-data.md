---
id: 8c9e3044-0211-4846-adab-8244e0f0db86
---

# Modelling the Data

**Modelling data in Elasticsearch is declaring, per index, which fields exist, what type each field is, and how text fields are analysed, before any document arrives.**

## Before you start
<!-- bite: dfec552f-e262-47e2-813c-8b5bd061a8b5 -->

You need:

- the running node and probes from [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]];
- the home-subject theory first: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns documents as an idea, and its search slice came from the former NoSQL reference section 7. This lesson teaches Elasticsearch's own modelling — indexes, documents and mappings — for that same idea, and never re-teaches the survey. PostgreSQL stays the system of record throughout; the canonical seed is the one in [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL Lesson 02]]: five customers, six dishes with their names, prices and tags, eight orders and seven payments.

**After this lesson you will be able to:**

1. declare the dishes mapping before indexing any document, with text, keyword, integer and boolean fields doing their own jobs;
2. explain the dynamic-mapping trap and its repair (delete the copy, declare, reindex);
3. keep exact filters on keyword fields and word search on text fields, quoting modelled counts;
4. state plainly that everything in Elasticsearch here is a rebuildable copy beside PostgreSQL.

**How to study it:** read each field slowly, predict the modelled counts in the worked examples, and keep the PostgreSQL dish rows beside you. Every REST shape here is WRITTEN-NOT-RUN and every count is modelled in Python; no server was run for this subject.

## What modelling data in Elasticsearch is
<!-- bite: 9ca01bb5-43f1-48e1-afbc-9dbe8fe6d594 -->

A menu page asks for words inside dish names, exact tags for filtering, and prices that sort numerically, so which Elasticsearch fields answer each question and which one is a trap? An index is the collection, a document is one JSON object in it, and the mapping is the declared field list with types: `text` for analysed word search, `keyword` for exact whole values, `integer` for whole numbers that sort and range correctly, `boolean` for true-or-false flags. Unlike a relational schema, the mapping declares search behaviour, not integrity rules: it does not promise that a price is positive, and PostgreSQL remains the record that does.

This is the Mama Put data layer taking its search shape: one `dishes` index holding the six canonical dishes as documents, and a `customers` index used in this lesson only to show the second document shape. The short dish descriptions and one-word categories in the documents below are search-document content, flagged as such where they appear; names, prices, tags and counts are canonical.

## Think of it like this
<!-- bite: 2079c577-eb56-40b0-84ee-32fe5055dc7a -->

Think of the mapping as the printed form at Mama Put's counter, revisited from the search side. The form has boxes: name written out in words for anyone to search inside, tags stamped as whole labels, price written as a number, available ticked or unticked. The cashier files the form where each box is findable in its own way: words in the back-of-book index, labels in the label file, numbers in the price list.

**Where the picture stops working.** A paper form tolerates a box filled in the wrong shape and nobody notices until audit. An undeclared index guesses field types from the first documents it sees, and a price sent as quoted text becomes a word field forever in that index — ranges and averages silently have nothing numeric to work on. The worked examples price that guess before choosing the declaration.

## Where we stopped
<!-- bite: c10024a8-410a-430b-af35-cd98e6ffe7a1 -->

Lesson 01 ended with a proven one-node connection and one dish indexed ad hoc. Nothing is declared yet: no mapping, no deliberate field types. This lesson creates the `dishes` index properly, with its mapping, and indexes the six canonical dishes the later lessons query.

## Terms used in this lesson
<!-- bite: 18ab9a3e-4294-40ca-b5eb-6fa76329894a -->

1. **Index**: This is a collection of JSON documents built for searching, roughly analogous to a table but optimised for word lookup and ranking rather than joins. One index holds one document shape here.
2. **Document**: This is one JSON object in an index, addressed by the index name and a document id such as `dishes` and $1$. Re-indexing the same id replaces that document.
3. **Mapping**: This is the declared list of fields and their types for an index, set at creation. Changing a field's type means a new index and a reindex (lesson 08), never an in-place edit.
4. **Text field**: This is a field type analysed into tokens at index time so word search can find parts of it. The dish `name` and `description` are text.
5. **Keyword field**: This is a field type stored as one exact whole value, case included, for term filters, sorting and aggregations. The dish `tags` and `category` are keyword.
6. **Dynamic mapping**: This is the automatic guessing of field types from the first documents indexed into an undeclared index. Guesses are permanent for that index, which is the trap of worked example 2.

## More terms used in this lesson
<!-- bite: 88fef0ce-a792-4c81-9e1e-7cf58ae41b92 -->

7. **Sub-field**: This is a second indexing of the same field under a dotted name. A text `name` commonly carries a `name.keyword` keyword sub-field, so one field serves word search and exact matching.
8. **Analyser**: This is the machinery that turns text into tokens: a tokeniser that splits, plus filters such as lowercase. Lesson 04 builds it step by step; this lesson only needs that text fields are analysed and keyword fields are not.

## 1. Declare before you index: the dishes mapping
<!-- bite: 86d1a8a4-ea52-43f4-8b1b-f84286e78a4d -->

Create the index with its mapping in one written request — `PUT /dishes` carrying `settings` (one primary shard, zero replicas for the laptop node; lesson 07 prices both) and `mappings`, with no document in the body yet:

```json
PUT /dishes
{
  "settings": { "number_of_shards": 1, "number_of_replicas": 0 },
  "mappings": { "properties": {
    "name":        { "type": "text", "fields": { "keyword": { "type": "keyword" } } },
    "description": { "type": "text" },
    "tags":        { "type": "keyword" },
    "category":    { "type": "keyword" },
    "price":       { "type": "integer" },
    "available":   { "type": "boolean" }
  } }
}
```

Each field earns its type from a question. `name` and `description` answer word questions ("which dishes mention rice?"), so they are analysed text; `name` also carries the `name.keyword` sub-field so exact whole-name filters and sorts have an exact target. `tags` and `category` answer label questions ("tagged rice, category vegan"), so they are keyword. `price` must sort, range and average as a number, so it is `integer`, whole naira with no floating drift — the same discipline as the relational subject's whole-naira columns. `available` is a true-or-false filter target, so `boolean`. The canonical documents then index under ids $1$ to $6$: Jollof rice $1500$ with tags rice and party, Beans and plantain $1200$, Pounded yam and egusi $2500$ and unavailable, Suya platter $2000$, Fried rice $1800$, Moi moi $900$ — prices, tags and the one unavailable dish exactly as seeded in PostgreSQL.

## 2. Text against keyword: two different questions
<!-- bite: b24acb22-023e-4c0b-b091-4cf60469d9c5 -->

A text field is broken into tokens, so a `match` query for rice finds the word inside "Jollof rice" and inside "Fried rice" alike. A keyword field is one whole value, so a `term` query compares the entire string, case included: `name.keyword` equal to Jollof rice matches dish $1$, and equal to the lowercased jollof rice matches nothing, because nobody stored that exact string. Neither answer is wrong; they are answers to different questions, and the modelling sin is asking a word question of a keyword field or an exact question of a text field. Lesson 03 queries both shapes in full; this lesson fixes which field owns which question.

## 3. The second document shape: customers
<!-- bite: e6868a50-7c84-41de-ab37-ad80933c16a4 -->

The same discipline models customers as documents beside the record: `name` text with a `name.keyword` sub-field for searching people by name parts, and `city` keyword for exact city filters. Ada Okafor in Lagos, Tunde Bakare in Ibadan, Chioma Eze in Lagos, Musa Bello in Kano, Ngozi Obi in Enugu — five documents, ids $1$ to $5$, cities copied from PostgreSQL. Searching customers by a name fragment is exactly the shape the former reference used for user search by name; here it serves the Mama Put search box over people as well as dishes, and lesson 10 keeps both shapes in sync by the same patterns.

## 4. Everything here is a rebuildable copy
<!-- bite: 197fd9e9-173d-4a6f-b31f-f0a05a8190e2 -->

Say it plainly, because every later lesson leans on it: PostgreSQL is the system of record for dishes, customers, orders and payments; Elasticsearch holds searching copies. Deleting the whole `dishes` index loses search, not the menu — lesson 08 rebuilds all six documents from PostgreSQL rows as its centrepiece drill. The converse is forbidden: a price edited only in search, a dish created only as a document, a customer known only to the customers index — each is a copy pretending to be a record, and on any disagreement the PostgreSQL row wins. Replication inside Elasticsearch (lesson 07) copies the copy; it never promotes it.

## Worked example 1: six fields declared before any document
<!-- bite: fa8299c2-c1e9-478b-aa7f-4aa5f2c8cfd4 -->

**Formula.** Declared fields $=$ one mapping entry per question the index must answer, with the keyword sub-field counted beside its parent. Shards and replicas are settings at creation: primary shards fixed then, replicas changeable later (lesson 07).

**Knowns:** the mapping in section 1. One sub-field, `name.keyword`, rides on the `name` text field.

**Want:** the field count, the sub-field count, and the laptop shard settings $= ?$

## Worked example 1 continued: six fields declared before any document
<!-- bite: d56b28cf-feb1-41c9-9882-a39ca921b2e3 -->

**Put in the values:** fields are name, description, tags, category, price and available — $\mathbf{6}$ fields, each earning its type in section 1. Sub-fields: $\mathbf{1}$, `name.keyword`. Settings: `number_of_shards` $\mathbf{1}$ and `number_of_replicas` $\mathbf{0}$ on the laptop node, the written shape modelled in the diagram script. Declaring all of this before the first document is the whole point; the next example shows what guessing costs instead.

![The six declared dishes fields, with name carrying its keyword sub-field, counted before any document.](images/es-02-dishes-mapping.svg)

## Worked example 2: the dynamic-mapping trap
<!-- bite: e0b3f437-0b60-494b-baf4-b9f414325aa0 -->

**Formula.** An undeclared index infers each field's type from the first value seen. A quoted `"1500"` is a string, so the guessed price type is text; an integer field answers range, sort and average questions, a text field does not.

**Knowns:** two writes to a fresh auto-created index: first `"price": "1500"` in quotes, then range and average questions against `price`.

**Want:** the guessed type, and the repair $= ?$

## Worked example 2 continued: the dynamic-mapping trap
<!-- bite: 46a85d92-4bc5-40e2-a57c-9070fa9b4c63 -->

**Put in the values:** the guessed type is $\mathbf{text}$ (with a keyword sub-field), because dynamic mapping reads the JSON quotes, not your intention. Every later numeric question against `price` now has no numeric field: the range filter has nothing to compare, the price sort has no ordered numbers, the average aggregation has no values to sum. The repair is never an edit in place — field types are fixed at creation — so the copy is deleted, the integer mapping is declared as in section 1, and the six documents are reindexed from PostgreSQL. Cheap here, because the record was never in the index.

![A quoted price lets dynamic mapping guess a text field, where a declared integer would have sorted and averaged.](images/es-02-dynamic-trap.svg)

## Worked example 3: text finds words, keyword demands the whole string
<!-- bite: a03ff504-705b-43c3-8e93-85d2c069478b -->

**Formula.** Text hits $=$ documents whose analysed tokens contain a query token. Keyword hits $=$ documents storing the exact whole value, case included.

**Knowns:** six dish names. Modelled in Python by the diagram script's analyser over the canonical names.

**Want:** hits for match name rice, term name.keyword exact case, and term name.keyword lowercased $= ?$

## Worked example 3 continued: text finds words, keyword demands the whole string
<!-- bite: 49eee534-adf1-48b0-a373-a50c6e813cfa -->

**Put in the values:** match on `name` for rice names $\mathbf{2}$ dishes, Jollof rice and Fried rice, because both carry the token. Term on `name.keyword` for the exact value Jollof rice names $\mathbf{1}$ dish. The lowercased term names $\mathbf{0}$, because the stored whole value keeps its capital J. Ask word questions of text and whole-value questions of keyword, and both shapes answer in one request each; swap them and both fail in opposite directions.

![Modelled counts: analysed match names two rice dishes, exact keyword terms name one, lowercased terms name none.](images/es-02-text-keyword.svg)

## Worked example 4: customers by name fragment and by city
<!-- bite: cfd5587c-0f00-46fa-9722-9e93165c2db4 -->

**Formula.** The same two rules on the second shape: name match $=$ documents carrying the token; city term $=$ documents storing the exact city keyword.

**Knowns:** five canonical customers, cities Lagos, Ibadan, Lagos, Kano, Enugu in id order.

**Want:** documents for a name match on Ada, and for a city term on Lagos $= ?$

## Worked example 4 continued: customers by name fragment and by city
<!-- bite: 0332d21e-d7f6-44b4-95db-b1ba1fc7fe69 -->

**Put in the values:** the name match names $\mathbf{1}$ document, Ada Okafor, because only her name carries the token ada. The city term names $\mathbf{2}$ documents, ids $1$ (Ada Okafor) and $3$ (Chioma Eze), both storing the exact keyword Lagos. Word-fragment questions and exact-label questions, one index, two field types doing their own jobs.

![Customer documents answering a name match for Ada and a city term for Lagos, modelled over five customers.](images/es-02-customer-search.svg)

## Worked example 5: delete the copy, the record stands
<!-- bite: 563c08a8-7db0-47db-9715-06fd547823b3 -->

**Formula.** Copy count after a rebuild $=$ record count in PostgreSQL, because the rebuild reads the record. Deleting the index changes the copy count to $0$ and the record count not at all.

**Knowns:** PostgreSQL holds $6$ canonical dishes. The search index holds a document per dish.

**Want:** search count, record count, and the record count after deleting the index $= ?$

## Worked example 5 continued: delete the copy, the record stands
<!-- bite: b3665207-1931-4c16-b29c-3c5595944f41 -->

**Put in the values:** search documents $= \mathbf{6}$, PostgreSQL dishes $= \mathbf{6}$, and after `DELETE /dishes` the search count is $0$ while PostgreSQL still answers $\mathbf{6}$. That asymmetry is the design, not a defect: lesson 08 rebuilds the six documents from the record and verifies the same counts. Any workflow that fears deleting its search index has quietly made the copy a record, and in this subject that fear is the bug report.

![Six dishes in PostgreSQL beside six searchable copies, and the record standing after the copy is deleted.](images/es-02-rebuild-copy.svg)

## Common pitfalls
<!-- bite: e43c9dc6-15d3-4d14-af89-520fd1799fcc -->

1. **Indexing first and declaring later.** Dynamic mapping guesses from the first documents; a quoted price becomes text permanently in that index (worked example 2). Declare the mapping before any document.
2. **Asking exact questions of text fields.** A term query against analysed `name` compares whole values against tokens and misses. Exact whole-value questions belong to `name.keyword`.
3. **Asking word questions of keyword fields.** A keyword `category` never matches the fragment "veg" for vegan. Word questions belong to text fields.
4. **Storing money as words or floats.** Price as quoted text cannot average; price as a float drifts. Whole-naira `integer` is the modelling discipline, as in PostgreSQL.
5. **Editing the copy as if it were the record.** A dish created only in search, or a price fixed only in a document, disappears at the next rebuild and deserves to. Write the record in PostgreSQL; copy from it.
6. **Reusing one index for two document shapes.** Dishes and customers have different fields and different questions; two indexes, one mapping each. A blended index makes both mappings wrong.

## Limits: where this modelling bends
<!-- bite: a91926e9-0345-4533-b7f5-944a7ab5858f -->

- **The mapping declares search behaviour, not integrity.** Nothing here refuses a negative price or a missing name; those guards live in PostgreSQL constraints. A document PostgreSQL would refuse can still be indexed if a writer bypasses the record, which is why sync writes the record first (lesson 10).
- **Field types are fixed at index creation.** Adding a new field later is fine; changing an existing field's type means a new index and a reindex of the copy, lesson 08's drill. Number_of_shards is likewise fixed (lesson 07) while replicas can change.
- **Descriptions and categories are document content.** The short dish descriptions and one-word categories used in this subject's documents are flagged search-copy wording over the canonical seed, not canonical PostgreSQL columns. In a live Mama Put they would be generated from the menu rows by the sync job of lesson 10.
- **All shapes are WRITTEN-NOT-RUN.** The mapping payload, dynamic-mapping behaviour and modelled counts are asserted in the diagram script's Python model over the canonical seed; no server confirmed them at writing time, and the queued live checks name each shape.

## Check your understanding
<!-- bite: a4dc8c49-89e0-4976-84d8-048e6df36feb -->

Try each one before you open the answer.

1. <!-- q: mcq id="a7366cd7" -->
   A search box must find dishes by a word inside the name and also filter by the exact whole name. Which modelling serves both?

   - [ ] Keyword `name` only
   - [x] Text `name` with a `name.keyword` keyword sub-field
   - [ ] Integer `name`
   - [ ] One text field per letter

   <details><summary>Answer</summary>

   Text with a keyword sub-field. The text side answers word matches (worked example 3) and `name.keyword` answers exact whole-value terms, sorts and aggregations.
   </details>

2. <!-- q: mcq id="92458262" -->
   The first document into an auto-created index carries `"price": "1500"` in quotes. What went wrong, and where is the fix?

   - [ ] Nothing; quotes are ignored
   - [x] Dynamic mapping guessed a text field for price; delete the copy, declare `price` as integer, and reindex from PostgreSQL
   - [ ] The cluster version is wrong
   - [ ] Prices must be booleans in search indexes

   <details><summary>Answer</summary>

   Dynamic mapping reads the quoted string as text (worked example 2), so numeric questions have no numeric field. Field types are fixed at creation, so the repair is a fresh declared mapping and a rebuild from the record.
   </details>

3. <!-- q: mcq id="3aa6b81f" -->
   A term query on `name.keyword` uses the lowercased value `jollof rice` and matches nothing, while the exact-case term matches dish $1$. Why?

   - [ ] Keyword fields are analysed to lowercase
   - [x] Keyword terms are exact whole values, case included, and the stored value is Jollof rice
   - [ ] Term queries ignore capital letters by rule
   - [ ] The document was not refreshed yet

   <details><summary>Answer</summary>

   Keyword storage keeps the whole string as sent, so the lowercased term compares unequal (worked example 3). Match on the text field would lowercase through the analyser instead — different question, different field.
   </details>

4. <!-- q: mcq id="fb61872a" -->
   Which fact is stored only in PostgreSQL on purpose, whatever the search copy holds?

   - [ ] The analyser used for dish names
   - [ ] The number of replicas on the laptop
   - [x] The dish price as the authoritative integer amount
   - [ ] The keyword sub-field name

   <details><summary>Answer</summary>

   The price record. Search holds an integer copy for sorting and averaging (section 1), but on any disagreement the PostgreSQL row wins and the copy is rebuilt from it (worked example 5).
   </details>

5. <!-- q: mcq id="e2b84b4d" -->
   A teammate proposes one blended index holding both dish and customer documents to save an index. Verdict?

   - [ ] Fine; one mapping can serve both shapes
   - [x] Refused: two shapes, two mappings, two indexes — blending makes both field sets wrong
   - [ ] Fine because documents are JSON
   - [ ] Required by shard settings

   <details><summary>Answer</summary>

   Refused. Section 3 models customers with their own fields (name text, city keyword) against the dishes mapping of section 1; one blended index forces each shape to carry the other's fields and miss its own questions.
   </details>

## Check your understanding: worked problems
<!-- bite: 6003a969-4326-4b51-bc84-35b2b514688c -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="3e849538" answer="6" -->
   A mapping declares name, description, tags, category, price and available. How many fields does it declare (sub-fields not counted)?

   <details><summary>Answer</summary>

   6. $\mathbf{6}$ fields, worked example 1's count, with `name.keyword` as the one sub-field beside them.
   </details>

2. <!-- q: exact id="57a6cf03" answer="2" -->
   Over the five canonical customers (Lagos, Ibadan, Lagos, Kano, Enugu), how many documents does a term query on the keyword city field for Lagos name?

   <details><summary>Answer</summary>

   2. Ada Okafor and Chioma Eze store the exact keyword Lagos: $\mathbf{2}$, worked example 4's count with the quiz's cities spelled out.
   </details>

3. <!-- q: open id="b14adda7" -->
   An auto-created index has guessed `price` as text from a quoted first document. State the repair sequence in order, naming what is never touched.

   <details><summary>Answer</summary>

   Model answer: delete the search index, create it again with `price` declared `integer` (worked example 2), and reindex the documents reading from PostgreSQL, which is never touched — deletions and rebuilds apply to the copy only (section 4).
   </details>

4. <!-- q: open id="a3623e21" -->
   A report needs dishes priced at most $2000$ naira, sorted cheapest first. Which field type must `price` have, and what breaks if it was guessed as text?

   <details><summary>Answer</summary>

   Model answer: `integer`, so the range compares numbers and the sort orders them (section 1). Guessed as text from a quoted first document, `price` holds words: the range has no numeric field, the sort is lexicographic over strings, and the average aggregation has no values — the worked example 2 trap.
   </details>

## Practice: declare, then index
<!-- bite: 14922fd6-3eef-41db-b675-ecbe2a66b586 -->

1. Create `PUT /dishes` with the section 1 mapping exactly ($1$ shard, $0$ replicas on the laptop), before any document.
2. Index the six canonical dishes under ids $1$ to $6$ with names, prices, tags, categories, availability and the flagged short descriptions; refresh, then count documents.
3. Run the text-against-keyword trio from worked example 3 and the customer pair from worked example 4 after creating the `customers` index the same declared way.
4. Reproduce the trap on a throwaway index: quote the first price, watch the guessed type, delete the copy, and redo it declared.

**Done when** the mapping shows $6$ fields with `name.keyword` present, the six dishes count $6$ with $5$ available, the exact-case term names $1$ dish while the lowercased term names $0$, and PostgreSQL still counts $6$ dishes whatever search did.

## Before moving on
<!-- bite: c50c06c1-d58b-448b-9b81-dc060cc106e0 -->

You are ready for the next note when you can, without looking:

- recite the six-field dishes mapping with each field's reason;
- explain the dynamic-mapping trap and its delete-declare-reindex repair;
- say which questions belong to text, which to keyword, and which facts only PostgreSQL owns.

**Recap:** indexes hold documents by shape, mappings declare fields before documents arrive, text answers word questions while keyword answers exact ones, and the whole search copy is rebuildable from PostgreSQL — which is why declaring first and guessing never is affordable.

**Previous:** [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]].

**Next:** [[databases/engines/elasticsearch/03-querying|03 — Querying]]. The declared fields get their query shapes: match, term, multi_match with a boosted title, bool composition, sorting, source filtering and aggregations.

## Related
<!-- bite: b55fc1f6-b323-465b-ac64-68f223e6812f -->

- Home subject for the document idea: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose search slice this lesson turns into Elasticsearch mappings.
- The canonical record this copy mirrors: [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 9132ad06-b221-4194-8e2b-debfe2ac4dfa -->

**Level:** Beginner. Lesson 02 of the Elasticsearch subject. Covers declaring the mapping before indexing (the dynamic-mapping trap named and priced), text against keyword with the `name.keyword` sub-field, integer money fields, the customers second document shape, and the plain statement that Elasticsearch holds a rebuildable copy beside the PostgreSQL record. Folded from the former NoSQL reference §7.2, §7.4 and §8 search slices (index/document/shard concepts, mapping with keyword sub-fields, search as a re-indexable copy), adapted to Mama Put and credited here rather than copied; ageing shapes are corrected rather than carried — the reference's custom-analyser payload with stop and snowball filters is not carried as the dishes mapping (the declared standard-default text fields here are the lesson, with analysers built properly in lesson 04), and its example shard counts are replaced by the one-shard laptop arithmetic of worked example 1. **WRITTEN-NOT-RUN throughout:** no server was run at writing time, so the mapping payload, dynamic-mapping behaviour and every count are modelled in Python in `scripts/diagrams/db_engines_elasticsearch.py` over the canonical seed (dish descriptions and categories flagged in-lesson as search-document content over that seed) and labelled modelled where quoted.
