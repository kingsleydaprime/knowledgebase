---
id: 8dd2dd6f-bbe4-4ed2-a607-22448de1bc30
---

# Modelling the Data 1: Mappings, Text and Keyword

**Modelling data in Elasticsearch is declaring, per index, which fields exist, what type each field is, and how text fields are analysed, before any document arrives.**

## Before you start
<!-- bite: 8dd5b912-1a09-4619-a587-eaccf47a95a1 -->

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
3. **Mapping**: This is the declared list of fields and their types for an index, set at creation. Changing a field's type means a new index and a reindex (lesson 12), never an in-place edit.
4. **Text field**: This is a field type analysed into tokens at index time so word search can find parts of it. The dish `name` and `description` are text.
5. **Keyword field**: This is a field type stored as one exact whole value, case included, for term filters, sorting and aggregations. The dish `tags` and `category` are keyword.
6. **Dynamic mapping**: This is the automatic guessing of field types from the first documents indexed into an undeclared index. Guesses are permanent for that index, which is the trap of worked example 2.

## More terms used in this lesson
<!-- bite: 88fef0ce-a792-4c81-9e1e-7cf58ae41b92 -->

7. **Sub-field**: This is a second indexing of the same field under a dotted name. A text `name` commonly carries a `name.keyword` keyword sub-field, so one field serves word search and exact matching.
8. **Analyser**: This is the machinery that turns text into tokens: a tokeniser that splits, plus filters such as lowercase. Lesson 06 builds it step by step; this lesson only needs that text fields are analysed and keyword fields are not.

## 1. Declare before you index: the dishes mapping
<!-- bite: 86d1a8a4-ea52-43f4-8b1b-f84286e78a4d -->

Create the index with its mapping in one written request — `PUT /dishes` carrying `settings` (one primary shard, zero replicas for the laptop node; lesson 11 prices both) and `mappings`, with no document in the body yet:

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

A text field is broken into tokens, so a `match` query for rice finds the word inside "Jollof rice" and inside "Fried rice" alike. A keyword field is one whole value, so a `term` query compares the entire string, case included: `name.keyword` equal to Jollof rice matches dish $1$, and equal to the lowercased jollof rice matches nothing, because nobody stored that exact string. Neither answer is wrong; they are answers to different questions, and the modelling sin is asking a word question of a keyword field or an exact question of a text field. Lesson 04 queries both shapes in full; this lesson fixes which field owns which question.

## 3. The second document shape: customers
<!-- bite: e6868a50-7c84-41de-ab37-ad80933c16a4 -->

The same discipline models customers as documents beside the record: `name` text with a `name.keyword` sub-field for searching people by name parts, and `city` keyword for exact city filters. Ada Okafor in Lagos, Tunde Bakare in Ibadan, Chioma Eze in Lagos, Musa Bello in Kano, Ngozi Obi in Enugu — five documents, ids $1$ to $5$, cities copied from PostgreSQL. Searching customers by a name fragment is exactly the shape the former reference used for user search by name; here it serves the Mama Put search box over people as well as dishes, and lesson 15 keeps both shapes in sync by the same patterns.

## 4. Everything here is a rebuildable copy
<!-- bite: 197fd9e9-173d-4a6f-b31f-f0a05a8190e2 -->

Say it plainly, because every later lesson leans on it: PostgreSQL is the system of record for dishes, customers, orders and payments; Elasticsearch holds searching copies. Deleting the whole `dishes` index loses search, not the menu — lesson 12 rebuilds all six documents from PostgreSQL rows as its centrepiece drill. The converse is forbidden: a price edited only in search, a dish created only as a document, a customer known only to the customers index — each is a copy pretending to be a record, and on any disagreement the PostgreSQL row wins. Replication inside Elasticsearch (lesson 11) copies the copy; it never promotes it.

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

## Before moving on
<!-- bite: ad8d0bd2-31d5-4cc5-9646-df3868fa20a0 -->

You can declare a mapping, choose text or keyword and say why the index is a rebuildable copy. **Next:** [[databases/engines/elasticsearch/03-modelling-the-data-2|03 — Modelling the Data 2: Mappings, Text and Keyword, Worked]], which runs each choice on real documents, the dynamic-mapping trap included.

## Related
<!-- bite: 0cde73e7-d77c-47f6-9378-237cf541cd68 -->

- Home subject for the document idea: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose search slice this lesson turns into Elasticsearch mappings.
- The canonical record this copy mirrors: [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 0b1638d2-7e2d-4899-8bbd-7e39c5309b10 -->

**Level:** Beginner. Lesson 02 of the Elasticsearch subject, part 1 of 2 on modelling the data. Covers declaring the mapping before indexing (the dynamic-mapping trap named and priced), text against keyword with the `name.keyword` sub-field, integer money fields, the customers second document shape, and the plain statement that Elasticsearch holds a rebuildable copy beside the PostgreSQL record. Folded from the former NoSQL reference §7.2, §7.4 and §8 search slices (index/document/shard concepts, mapping with keyword sub-fields, search as a re-indexable copy), adapted to Mama Put and credited here rather than copied; ageing shapes are corrected rather than carried — the reference's custom-analyser payload with stop and snowball filters is not carried as the dishes mapping (the declared standard-default text fields here are the lesson, with analysers built properly in lesson 06), and its example shard counts are replaced by the one-shard laptop arithmetic of worked example 1. **WRITTEN-NOT-RUN throughout:** no server was run at writing time, so the mapping payload, dynamic-mapping behaviour and every count are modelled in Python in `scripts/diagrams/db_engines_elasticsearch.py` over the canonical seed (dish descriptions and categories flagged in-lesson as search-document content over that seed) and labelled modelled where quoted.
