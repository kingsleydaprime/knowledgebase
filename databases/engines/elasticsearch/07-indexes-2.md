---
id: 6334dd2f-9d49-4fd6-bbb7-f259b4752c1f
---

# Indexes 2: Postings, Analysers and Paging, Worked

**When a search doesn't find what you expect, ask Elasticsearch to show you the words it saved.**

## Before you start
<!-- bite: 39938843-3154-4640-86b9-f3389aa8c717 -->

You need:

- [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]];
- Elasticsearch running, with the six dishes in it;
- the `es` shortcut from [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]].

**After this lesson you will be able to:**

1. see how Elasticsearch cuts up any text;
2. build an inverted index by hand;
3. find out why a search misses;
4. go through results with a bookmark.

**Not run yet:** these commands haven't been tried on a live server, so your replies may look slightly different.

## What we are doing
<!-- bite: e309fcfb-7d55-4daa-975f-0f9eb9264e22 -->

You know that text is cut into words, cleaned, and put in lists. But can you see it happen?

Yes. Elasticsearch has a tool for that, called `_analyze`. You give it some text, and it shows you the words it would save. When somebody at work says, "The search is not finding my product," this is one of the first things to try.

## Think of it like this
<!-- bite: d5ac5077-012a-4492-95b1-ccd011933c95 -->

You put a yam in a blender and close the lid. You hear noise, but you can't see what's going on. `_analyze` takes the lid off. You pour something in and watch what comes out.

**Where the picture stops working:** a blender really changes your yam. `_analyze` saves nothing and changes nothing. It only shows you.

## Step 1: watch the text being cut
<!-- bite: 936eb9be-81b7-4207-94ba-c7ccf51cbead -->

```sh
es POST /_analyze '{"analyzer":"standard","text":"Jollof Rice!"}'
```

**Your guess:** what words come out?

**The answer:** two tokens, `jollof` and `rice`. The capital letters and the exclamation mark are gone.

![Jollof Rice with an exclamation mark is cut into two words, then changed to small letters. The same is done to what you search for.](images/es-04-analyser-chain.svg)

## Try some strange ones
<!-- bite: 80760971-add6-4ce6-a043-c45c71a18874 -->

Guess each one first:

```sh
es POST /_analyze '{"analyzer":"standard","text":"JOLLOF"}'
es POST /_analyze '{"analyzer":"keyword","text":"Jollof Rice!"}'
es POST /_analyze '{"analyzer":"standard","text":"Lagos nights"}'
es POST /_analyze '{"analyzer":"english","text":"Lagos nights"}'
```

**What to look for:**

1. "JOLLOF" becomes `jollof`. This is why capital letters don't matter to `match`.
2. The `keyword` one gives back `Jollof Rice!` in one piece, untouched.
3. `standard` keeps `nights`, with the s.
4. `english` cuts it to `night`. It also cuts `lagos` to `lago`! It thinks that s is an ending too, which shows you it only knows English.

## Step 2: build the index by hand
<!-- bite: 6f908f74-0572-4ae7-947e-b05dbd444d52 -->

Take a pen. Here are three new drinks:

| Id | Name |
|---|---|
| 1 | Cold Zobo |
| 2 | Zobo with Ginger |
| 3 | Ginger beer |

Cut each name into words, change them to small letters, and write each word once with its ids beside it. Do it before you look at the next part.

## Your list should look like this
<!-- bite: 255420c5-e525-4270-acf6-44f462629c49 -->

| Word | Drinks |
|---|---|
| beer | 3 |
| cold | 1 |
| ginger | 2, 3 |
| with | 2 |
| zobo | 1, 2 |

Did you remember `with`? The standard analyser keeps small words too.

Now answer from your list, without looking at the names:

- "zobo" **or** "ginger": 1, 2, 3
- "zobo" **and** "ginger": only 2

You've just done by hand what Elasticsearch does for you.

## Step 3: join the lists
<!-- bite: d16a4157-6a2d-4eb8-9bc6-b0d7bd1ccb30 -->

Back to the dishes. Search for dishes with the tag `rice` or `vegan`:

```sh
es GET /dishes/_search '{"query":{"terms":{"tags":["rice","vegan"]}}}'
```

`terms`, with an s, means "any of these values".

**Your guess:** `rice` is on 1 and 5, and `vegan` is on 2 and 6. How many come back?

**The answer:** 4 dishes, which are 1, 2, 5 and 6.

## Now ask for both tags
<!-- bite: 52e3b78a-0936-4fe2-a121-e81e6b4ad4bd -->

```sh
es GET /dishes/_search '{"query":{"bool":{"filter":[
  {"term":{"tags":"rice"}},
  {"term":{"tags":"vegan"}}]}}}'
```

**The answer:** 0. No dish has both tags.

An empty answer isn't an error. The question was understood, and the honest reply is "none".

![Two tags with two dishes each: together they name four dishes, and no dish is in both.](images/es-04-set-ops.svg)

## Step 4: sort from A to Z
<!-- bite: 56934e72-983e-4d6e-ad7b-323d4d07025b -->

Try to sort by the name:

```sh
es GET /dishes/_search '{"sort":[{"name":"asc"}]}'
```

You get an error. Read it. Somewhere in there it tells you to use a keyword field instead. So do that:

```sh
es GET /dishes/_search '{"sort":[{"name.keyword":"asc"}],"_source":["name"]}'
```

## What the sorting shows
<!-- bite: 658199d3-abad-4c05-b88f-55bf5c5b6e2e -->

The first name is Beans and plantain, then Fried rice, Jollof rice, Moi moi, Pounded yam and egusi, and Suya platter.

Be careful with one thing. A `keyword` keeps capital letters, and capitals are sorted *before* small letters. If somebody saves "akara" with a small a, it lands at the very bottom, after Suya platter. So save your names in the same style.

![Exact names, sorting and counting all use the keyword version of a field.](images/es-04-keyword-subfield.svg)

## Step 5: turn the pages
<!-- bite: 49d1685e-aea1-458c-8912-b55dc7f94f0b -->

Two dishes per page, cheapest first. This is page 2:

```sh
es GET /dishes/_search '{
  "from":2, "size":2,
  "sort":[{"price":"asc"}],
  "_source":["name","price"]}'
```

**Your guess:** the prices in order are 900, 1200, 1500, 1800, 2000 and 2500. Skip two and show two.

**The answer:** Jollof rice (1500) and Fried rice (1800).

## Go too deep on purpose
<!-- bite: 1da4dff6-a30c-4a58-aaed-29923f85cdd4 -->

Now go too deep and see what happens:

```sh
es GET /dishes/_search '{"from":10000,"size":10}'
```

You get an error, because 10000 + 10 is more than the 10,000 limit. And it doesn't matter that you have only six dishes. It refuses the *question*.

![To show ten results: page 1 ranks 10, and page 901 ranks 9010.](images/es-04-pagination.svg)

## Step 6: use a bookmark
<!-- bite: ad99e459-e786-4537-b8d2-4fac55d70c46 -->

Get the first page, sorted by price and then by name:

```sh
es GET /dishes/_search '{
  "size":2,
  "sort":[{"price":"asc"},{"name.keyword":"asc"}],
  "_source":["name"]}'
```

Look at the last dish in the reply. It has a `sort` part: `[1200, "Beans and plantain"]`. That's your bookmark. Put it in the next request:

```sh
es GET /dishes/_search '{
  "size":2,
  "sort":[{"price":"asc"},{"name.keyword":"asc"}],
  "search_after":[1200,"Beans and plantain"],
  "_source":["name"]}'
```

You get Jollof rice and Fried rice, and no counting from the top.

Why do we sort by the name too? If two dishes both cost 1200, the price alone can't say which one you stopped at. The name settles it.

## Common pitfalls
<!-- bite: f57e4342-1f59-4d45-95bc-a1c5f0b2a280 -->

1. **Using `term` with what somebody typed.** Their capital letters will ruin it. Use `match`.
2. **Sorting or counting on a `text` field.** You get an error. Use the `keyword` version.
3. **Thinking small words are removed.** The standard analyser keeps "and" and "with".
4. **Letting people type any page number.** Deep pages are heavy. Give them a "Next" button and use `search_after`.
5. **Making every field `text`.** Each one needs its own lists, and that's more work every time you save. Ask first, "Will anybody search inside this?"

## When a search finds nothing
<!-- bite: 2512883b-68e1-4651-be38-e8db13fc1592 -->

Next time a search misses something you *know* is there, go through these in order:

1. Is the document there? Get it by its id.
2. What type is the field? Check with `es GET /dishes/_mapping`.
3. What words were saved? Put the saved text in `_analyze`.
4. What words are you searching? Put your search text in `_analyze` too.
5. Do the two sets of words share anything? If they don't, you've found the problem.

## Check your understanding: worked problems
<!-- bite: 8b5b1b16-372a-4899-8ded-6fade9439dc4 -->

1. <!-- q: exact id="44528a57" answer="4040" -->
   A shop shows 40 products on a page and uses `from` and `size`. A customer opens page 101, so `from` is 4000. How many products must be ranked to show that page?

   <details><summary>Answer</summary>

   4040. It ranks the 4000 it skips and the 40 it shows: 4000 + 40 = 4040.

   </details>

2. <!-- q: exact id="098d2994" answer="3" -->
   Four books are called "The Lagos Story", "Lagos by Night", "Night Market" and "A Lagos Night". The field is `text`. How many ids are in the posting list for `lagos`?

   <details><summary>Answer</summary>

   3. The first, second and fourth titles have the word. "Night Market" doesn't.

   </details>

3. <!-- q: open id="cee922c8" -->
   A dish is called "Yam porridge" and its description says "Soft yam cooked in palm oil". A search for "palm" on `name` finds nothing. Why? How do you fix the search?

   <details><summary>Answer</summary>

   Model answer: Each field has its own list. "palm" is in the list for `description`, not in the one for `name`. I'd search both fields with `multi_match`, and give the name a boost if a match there should count more.

   </details>

4. <!-- q: open id="c597c598" -->
   A website has a box where people can type a page number. Somebody types 900 and the site becomes slow. Explain why, and say what you would do instead.

   <details><summary>Answer</summary>

   Model answer: To show page 900, Elasticsearch must rank every result before it and then throw them away. I'd replace the box with a "Next" button that uses `search_after`, so each page starts from the last result of the page before.

   </details>

## Practice: solve a missing dish
<!-- bite: 9e0e38c8-236b-4fcc-9847-e8d896534a41 -->

A customer says, "I searched for 'beans' and your Moi moi didn't come up. But it's made from beans!"

1. Look at the description of dish 6. What word does it have instead?
2. Use `_analyze` with `standard` on "beans", then on that description. Do they share a word?
3. Try both again with `english`. Do they share one now?
4. Write one sentence explaining the problem to the customer.

**Done when** you can say why `standard` misses it and `english` finds it.

## Before moving on
<!-- bite: 7b28a067-d60d-4462-be3a-4d767e67fcfe -->

You took the lid off. You saw text turned into tokens, built an index with a pen, joined lists, and turned pages with a bookmark. And when a search misses, you know how to find out why.

So far, only you have been using this index. What happens when two people change the price of Jollof rice at the same moment?

**Previous:** [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]].

**Next:** [[databases/engines/elasticsearch/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: Refresh, Versions and Bulk]].

## Related
<!-- bite: 78b1db24-fcc6-414c-a877-82552329137d -->

- [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], the kind of index PostgreSQL uses.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: d55a9507-55db-462f-accb-8be7bd137903 -->

**Level:** Beginner, part 2 of 2. **Covers:** the `_analyze` tool, building an inverted index by hand, joining posting lists, sorting on a keyword, `from` and `size`, and `search_after`. The commands haven't been run on a live server yet. The lists, orders and counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
