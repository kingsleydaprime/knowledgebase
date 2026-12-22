---
id: 8dd2dd6f-bbe4-4ed2-a607-22448de1bc30
---

# Modelling the Data 1: Mappings, Text and Keyword

**Before you save anything in Elasticsearch, tell it what kind of thing each field is.**

## Before you start
<!-- bite: 8dd5b912-1a09-4619-a587-eaccf47a95a1 -->

You need:

- Elasticsearch running, from [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]];
- to know what a table and a column are.

**After this lesson you will be able to:**

1. say what a mapping is;
2. choose between `text` and `keyword` for a field;
3. explain what goes wrong when Elasticsearch guesses;
4. say why we can delete everything in Elasticsearch and not panic.

## What modelling the data is
<!-- bite: 9ca01bb5-43f1-48e1-afbc-9dbe8fe6d594 -->

In the last lesson we saved Jollof Rice with a price of 1500. But how did Elasticsearch know that 1500 is a number you can add up, and not just some text?

It didn't know. It looked at what we sent and guessed. This time the guess was right. One day it won't be, so it's better to tell it ourselves.

Modelling the data means sitting down before you save anything and asking two questions. What will people search for? And what kind of thing must each field be, so that the search works?

## What a mapping is
<!-- bite: 5d88aa19-a0df-4adb-8f83-16a14fc8be76 -->

The list you end up with has a name:

> **A mapping is the definition of the fields in an index, including each field's data type and how it is indexed.**

Okay, breathe. It's just a list. Let's open it up.

1. **Index**: This is a group of documents you can search. Mama Put has one index for dishes.
2. **Field**: This is one named part of a document, such as `price`.
3. **Data type**: This is the kind of thing the field holds, such as a whole number.
4. **How it is indexed**: This means how the value is prepared for searching. For example, is the name broken into words, or kept whole?

So a mapping says, "`price` is a whole number, `available` is yes or no, and `name` should be broken into words."

If you know SQL, it's a little like the columns in `CREATE TABLE`. The difference is the last part: a mapping also decides how you can *search* each field.

## Think of it like this
<!-- bite: 2079c577-eb56-40b0-84ee-32fe5055dc7a -->

Think of a form at a school office. It has a box for your name, a box for your age, and a box to tick if you live in the hostel. Because each box has one job, the office can later say, "Give me everybody above 15," or "Give me everybody in the hostel."

Now imagine they gave everybody a blank sheet instead. One person writes "15", another writes "fifteen", another writes "I'm 15 o". How will the office count them?

The mapping is the form with the boxes.

**Where the picture stops working:** you can correct a paper form with a pen. In Elasticsearch, once a field has a type, you can't change it. You have to make a new index.

## Where we stopped
<!-- bite: c10024a8-410a-430b-af35-cd98e6ffe7a1 -->

Elasticsearch is running, and it's empty, because we deleted the practice dish. In this lesson we decide what a dish should look like. In the next one we create it and put in all six.

## Text and keyword: two ways to keep words
<!-- bite: b24acb22-023e-4c0b-b091-4cf60469d9c5 -->

Now, the most important choice in this whole lesson. Words can be kept in two ways.

**`text` breaks the words apart.** "Jollof rice" becomes `jollof` and `rice`. So a search for "rice" finds it, and a search for "RICE" finds it too. Use it for things people type into a search box.

**`keyword` keeps the whole thing as it is.** "Jollof rice" stays "Jollof rice", capital J included. Only an exact match finds it. Use it for labels you filter, sort or count by, such as a city or a tag.

## Text and keyword side by side
<!-- bite: 004245ab-cb6a-4f41-8ef0-7915dc63c363 -->

| You ask for | `text` field | `keyword` field |
|---|---|---|
| rice | finds Jollof rice and Fried rice | finds nothing |
| Jollof rice | finds both, Jollof rice first | finds only Jollof rice |
| jollof rice | finds both, Jollof rice first | finds nothing, small j |

![Searching the six dishes: the word rice finds two, the exact name finds one, and the name in small letters finds none.](images/es-02-text-keyword.svg)

## When you need both
<!-- bite: ebb4edef-7b5b-42e7-b21f-61f75dd5c80c -->

But what if we want people to search inside the dish name *and* we also want to sort the menu by name? One needs `text`, the other needs `keyword`.

You can have both. You keep `name` as `text`, and hang a second version under it, called `name.keyword`:

```json
"name": {
  "type": "text",
  "fields": { "keyword": { "type": "keyword" } }
}
```

You still send the name once. Elasticsearch keeps it in two ways. The second one is called a **sub-field**.

## Choosing a type for each field
<!-- bite: 86d1a8a4-ea52-43f4-8b1b-f84286e78a4d -->

Let's go through a dish, field by field. For each one, ask: what will people do with it?

| Field | What people do with it | Type |
|---|---|---|
| `name` | search for words in it, and sort by it | `text`, with a `keyword` sub-field |
| `description` | search for words in it | `text` |
| `tags` | tick a box: "vegan" | `keyword` |
| `category` | tick a box: "grill" | `keyword` |
| `price` | "below 2000", cheapest first, average | `integer` |
| `available` | yes or no | `boolean` |

## What integer and boolean mean
<!-- bite: 115ba0f5-7924-4ce7-988e-59dd518e9d95 -->

`integer` means a whole number. We keep prices in whole naira, the same way PostgreSQL does. `boolean` means true or false.

![The six fields of a dish. Only name is kept in two ways.](images/es-02-dishes-mapping.svg)

## What happens when Elasticsearch guesses
<!-- bite: 197fd9e9-173d-4a6f-b31f-f0a05a8190e2 -->

If you don't give it a mapping, Elasticsearch looks at the first document and decides the types by itself. This is called **dynamic mapping**.

It sounds helpful, until somebody sends the price like this:

```json
{ "name": "Jollof rice", "price": "1500" }
```

See the quotes around 1500? To Elasticsearch, anything in quotes is words. So it makes `price` a `text` field. Now you can't get the average price or sort by price, because there are no numbers in there, only text.

![With quotes, the price is guessed as text. Declared as an integer, it works as a number.](images/es-02-dynamic-trap.svg)

## Can you fix a wrong guess?
<!-- bite: 2ec64eb3-d303-4224-9e1d-38ede2bb5d5c -->

And you can't fix it by editing, because a field's type can't change. You delete the index, make a new one with the right mapping, and put the dishes back.

## A second index for customers
<!-- bite: e6868a50-7c84-41de-ab37-ad80933c16a4 -->

Mama Put also wants to look up customers. Should we put them in the same index as the dishes?

No. A customer has a city, not a price. A dish has a price, not a city. They are different things, so they get different indexes:

| Field | What people do with it | Type |
|---|---|---|
| `name` | search for "Ada" | `text`, with a `keyword` sub-field |
| `city` | pick "Lagos" from a list | `keyword` |

One index for one kind of thing. Remember this one.

## Terms used in this lesson
<!-- bite: 18ab9a3e-4294-40ca-b5eb-6fa76329894a -->

1. **Mapping**: This is the list of an index's fields and their types.
2. **Text**: This is a type for words people search inside. The value is broken into words.
3. **Keyword**: This is a type for exact labels. The value is kept whole.
4. **Sub-field**: This is a second version of the same field, kept in another way, like `name.keyword`.
5. **Dynamic mapping**: This is when Elasticsearch guesses the types from the first document it sees.
6. **Reindexing**: This means putting the documents into a new index, usually because the mapping has changed.

## Check your understanding
<!-- bite: a4dc8c49-89e0-4976-84d8-048e6df36feb -->

Try each one before you open the answer.

1. <!-- q: mcq id="a7366cd7" -->
   People should be able to search for a word inside a dish's name, and the menu should also be sorted by name. How do you set up `name`?

   - [ ] As `keyword` only
   - [x] As `text`, with a `keyword` sub-field
   - [ ] As `integer`
   - [ ] As `boolean`

   <details><summary>Answer</summary>

   The `text` version answers word searches. The `name.keyword` version keeps the whole name, so it can be sorted.

   </details>

2. <!-- q: mcq id="92458262" -->
   There is no mapping yet, and the first dish arrives with `"price": "1500"`, in quotes. What happens, and how do you fix it?

   - [ ] Nothing, Elasticsearch ignores the quotes
   - [x] The price is guessed as text. Delete the index, set `price` to `integer`, and put the dishes back
   - [ ] The dish is refused. Send it again
   - [ ] The price is saved as true. Send a new price

   <details><summary>Answer</summary>

   Quotes mean words, so the guess is `text`. A type can't be changed later, so you start a new index with the right mapping.

   </details>

3. <!-- q: mcq id="3aa6b81f" -->
   A dish is saved as "Jollof rice". You look for exactly "jollof rice" in `name.keyword`, and nothing comes back. Why?

   - [ ] Keyword fields change everything to small letters
   - [x] A keyword must match exactly, capital letters included
   - [ ] Keyword fields can't hold spaces
   - [ ] The dish was deleted

   <details><summary>Answer</summary>

   The saved value has a capital J and yours doesn't, so they are different. A word search on `name` would find it, because `text` ignores capital letters.

   </details>

4. <!-- q: mcq id="fb61872a" -->
   The price of Suya platter is 2000 in PostgreSQL and 1900 in Elasticsearch. Which one is right?

   - [ ] 1900, because search is faster
   - [ ] The newer one, whichever it is
   - [x] 2000, because PostgreSQL holds the real record
   - [ ] Neither, take the average

   <details><summary>Answer</summary>

   Elasticsearch only holds a copy. When they disagree, PostgreSQL wins, and we update the copy.

   </details>

5. <!-- q: mcq id="e2b84b4d" -->
   A teammate wants to put dishes and customers in one index, "to save space". What do you tell them?

   - [ ] Good idea, documents are flexible
   - [x] Use two indexes, because dishes and customers have different fields and different questions
   - [ ] Good idea, if the ids don't clash
   - [ ] Use one index for each dish

   <details><summary>Answer</summary>

   A dish has a price and a customer has a city. Mixed together, half the fields are empty in every document, and a search for "Ada" may bring back food.

   </details>

## Before moving on
<!-- bite: ad8d0bd2-31d5-4cc5-9646-df3868fa20a0 -->

A mapping tells Elasticsearch what each field is. `text` is for searching inside words, `keyword` is for exact labels, and numbers must be declared as numbers. If you leave it to guess, one pair of quotes can spoil your prices.

And if it does get spoiled? We delete the index and fill it again, because the real menu is safe in PostgreSQL. In the next lesson, you'll do exactly that.

**Previous:** [[databases/engines/elasticsearch/01-installing-elasticsearch-and-connecting|01 — Installing Elasticsearch and Connecting]].

**Next:** [[databases/engines/elasticsearch/03-modelling-the-data-2|03 — Modelling the Data 2: Mappings, Text and Keyword, Worked]].

## Related
<!-- bite: 0cde73e7-d77c-47f6-9378-237cf541cd68 -->

- [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], on storing records as documents.
- [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]], where the real dishes are.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 0b1638d2-7e2d-4899-8bbd-7e39c5309b10 -->

**Level:** Beginner, part 1 of 2. **Covers:** mappings, `text` against `keyword`, sub-fields, dynamic mapping, and one index per kind of thing. The search results are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
