---
id: 8c9e3044-0211-4846-adab-8244e0f0db86
---

# Modelling the Data 2: Mappings, Text and Keyword, Worked

**You can delete a whole index and bring it back in two commands, as long as the real records are safe somewhere else.**

## Before you start
<!-- bite: dfec552f-e262-47e2-813c-8b5bd061a8b5 -->

You need:

- [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]];
- Elasticsearch running: `docker start mama-put-es`.

**After this lesson you will be able to:**

1. create an index with your own mapping;
2. save many documents with one command;
3. show the difference between `text` and `keyword` on real dishes;
4. delete an index and rebuild it.

**Not run yet:** these commands haven't been tried on a live server, so your replies may look slightly different.

## What we are building
<!-- bite: ddb7a013-b273-41e8-8f35-8e746ba87417 -->

Last time we chose a type for every field of a dish. But a table on paper doesn't search anything, so now we make it real.

You'll create the `dishes` index, put Mama Put's six dishes in it, and ask it a few questions. Then you'll break something on purpose, so that you know what it looks like when it happens by mistake.

## Think of it like this
<!-- bite: 5436a3fa-a475-4e01-9747-124bf9a01f26 -->

Think of setting up a new shop. First you put up the shelves and label them. Then you carry in the goods. If you throw the goods in first and look for shelves later, you'll be sorting things out all night.

The mapping is the shelves, and the dishes are the goods. Shelves first.

**Where the picture stops working:** you can move a shelf in a shop. You can't change a field's type here. You build a new shop, which is thankfully quick.

## Step 1: a shortcut for typing less
<!-- bite: 97a59935-e9bb-4dfe-a672-4c81dc79ce0f -->

Typing that long `curl` command every time is tiring. So let's make a small shortcut called `es`. Paste this in your terminal:

```sh
es() {
  case "$2" in
    *\?*) url="$2&pretty" ;;
    *)    url="$2?pretty" ;;
  esac
  curl -s -X "$1" "http://localhost:19200$url" \
    -H "Content-Type: application/json" ${3:+-d "$3"}
}
```

You don't need to understand every symbol. It takes three things: what to do, where, and the data if there is any. Test it:

```sh
es GET /
```

You should see the same "Who are you?" reply as before. The shortcut disappears when you close the terminal, so paste it again next time, or put it in your `~/.bashrc` or `~/.zshrc` file.

## Step 2: create the index
<!-- bite: fa8299c2-c1e9-478b-aa7f-4aa5f2c8cfd4 -->

```sh
es PUT /dishes '{
  "settings": { "number_of_shards": 1, "number_of_replicas": 0 },
  "mappings": { "properties": {
    "name": { "type": "text",
              "fields": { "keyword": { "type": "keyword" } } },
    "description": { "type": "text" },
    "tags":        { "type": "keyword" },
    "category":    { "type": "keyword" },
    "price":       { "type": "integer" },
    "available":   { "type": "boolean" }
  } }
}'
```

Look for `"acknowledged": true`, which means "I have heard you."

The `mappings` part is the table from the last lesson. The `settings` part says, "Keep the data in one piece, and make no spare copies." You have one node, so a spare would have nowhere to go anyway.

Check what it saved with `es GET /dishes/_mapping`.

## Step 3: put in the six dishes
<!-- bite: d56b28cf-feb1-41c9-9882-a39ca921b2e3 -->

We could send six commands, but there's a faster way called **bulk**. You write two lines for each dish: the first says what to do, the second is the dish.

```sh
es POST '/dishes/_bulk?refresh=true' '{"index":{"_id":"1"}}
{"name":"Jollof rice","description":"Smoky party jollof rice with tomato and peppers","tags":["rice","party"],"category":"rice","price":1500,"available":true}
{"index":{"_id":"2"}}
{"name":"Beans and plantain","description":"Beans with sweet fried plantain and a filling plate","tags":["vegan","protein"],"category":"vegan","price":1200,"available":true}
{"index":{"_id":"3"}}
{"name":"Pounded yam and egusi","description":"Pounded yam with rich egusi soup","tags":["swallow"],"category":"swallow","price":2500,"available":false}
{"index":{"_id":"4"}}
{"name":"Suya platter","description":"Grilled spicy suya platter with onions","tags":["grill","spicy"],"category":"grill","price":2000,"available":true}
{"index":{"_id":"5"}}
{"name":"Fried rice","description":"Fried rice with vegetables and egg","tags":["rice"],"category":"rice","price":1800,"available":true}
{"index":{"_id":"6"}}
{"name":"Moi moi","description":"Steamed bean cake, a light vegan dish","tags":["vegan","steam"],"category":"vegan","price":900,"available":true}
'
```

## Did all six go in?
<!-- bite: 7e21fc78-3b8f-4a89-8b39-2d9464f4e0bb -->

Look for `"errors": false`. Then count them:

```sh
es GET /dishes/_count
```

You should see `"count": 6`. Each dish must stay on one line, and the last line must end with a new line. That's why the closing quote sits alone at the bottom.

## Step 4: test text and keyword
<!-- bite: a03ff504-705b-43c3-8e93-85d2c069478b -->

Three searches. Before you run each one, write down how many dishes you expect.

```sh
es GET /dishes/_search '{"query":{"match":{"name":"rice"}}}'
```

```sh
es GET /dishes/_search '{"query":{"term":{"name.keyword":"Jollof rice"}}}'
```

```sh
es GET /dishes/_search '{"query":{"term":{"name.keyword":"jollof rice"}}}'
```

`match` searches inside words, and `term` looks for the exact value. [[databases/engines/elasticsearch/04-querying-1|Lesson 04]] explains both properly.

## What the three searches show
<!-- bite: 49eee534-adf1-48b0-a373-a50c6e813cfa -->

Look at `hits`, then `total`, then `value` in each reply.

1. **The word "rice" finds 2.** Jollof rice and Fried rice both have that word inside.
2. **The exact name finds 1.** Only one dish is called exactly "Jollof rice".
3. **The small j finds 0.** "jollof rice" and "Jollof rice" are not the same to a `keyword`.

![The word rice finds two dishes, the exact name finds one, and the name in small letters finds none.](images/es-02-text-keyword.svg)

If you guessed all three, you've understood the last lesson.

## Step 5: spoil a price on purpose
<!-- bite: e0b3f437-0b60-494b-baf4-b9f414325aa0 -->

Let's make the mistake in a safe place. This index has no mapping, and the price is in quotes:

```sh
es PUT '/mistake/_doc/1?refresh=true' '{"name":"Jollof rice","price":"1500"}'
es GET /mistake/_mapping
```

Look at `price` in the reply. It says `"type": "text"`. Now ask for the average price:

```sh
es GET /mistake/_search '{"size":0,"aggs":{"average":{"avg":{"field":"price"}}}}'
```

You get an error. It can't find the average of words, the same way you can't find the average of "yam" and "beans".

## Fixing it
<!-- bite: 46a85d92-4bc5-40e2-a57c-9070fa9b4c63 -->

The type can't be changed, so we throw that index away:

```sh
es DELETE /mistake
```

Now ask the same question to our proper index:

```sh
es GET /dishes/_search '{"size":0,"aggs":{"average":{"avg":{"field":"price"}}}}'
```

You should see 1650. Let's check it by hand: the six prices add up to 9900, and 9900 ÷ 6 = 1650.

![With quotes, the price is guessed as text. Declared as an integer, it works as a number.](images/es-02-dynamic-trap.svg)

## Step 6: the customers
<!-- bite: cfd5587c-0f00-46fa-9722-9e93165c2db4 -->

A customer is a different kind of thing, so it gets its own index:

```sh
es PUT /customers '{
  "settings": { "number_of_shards": 1, "number_of_replicas": 0 },
  "mappings": { "properties": {
    "name": { "type": "text",
              "fields": { "keyword": { "type": "keyword" } } },
    "city": { "type": "keyword" }
  } }
}'
es POST '/customers/_bulk?refresh=true' '{"index":{"_id":"1"}}
{"name":"Ada Okafor","city":"Lagos"}
{"index":{"_id":"2"}}
{"name":"Tunde Bakare","city":"Ibadan"}
{"index":{"_id":"3"}}
{"name":"Chioma Eze","city":"Lagos"}
{"index":{"_id":"4"}}
{"name":"Musa Bello","city":"Kano"}
{"index":{"_id":"5"}}
{"name":"Ngozi Obi","city":"Enugu"}
'
```

## Searching for customers
<!-- bite: 0332d21e-d7f6-44b4-95db-b1ba1fc7fe69 -->

Find Ada by part of the name, then everybody in Lagos:

```sh
es GET /customers/_search '{"query":{"match":{"name":"ada"}}}'
es GET /customers/_search '{"query":{"term":{"city":"Lagos"}}}'
```

The first finds 1 person, Ada Okafor, even though we typed a small "a". The second finds 2 people, Ada Okafor and Chioma Eze.

![Searching five customers: the name Ada finds one, and the city Lagos finds two.](images/es-02-customer-search.svg)

## Step 7: delete it all and bring it back
<!-- bite: 563c08a8-7db0-47db-9715-06fd547823b3 -->

This one feels dangerous. Do it anyway.

```sh
es DELETE /dishes
es GET /dishes/_count
```

The count gives an error, because the index is gone. Did Mama Put lose the menu? No. The menu lives in PostgreSQL, and nobody touched it.

Now run Step 2 and Step 3 again, and count. You're back to 6.

![Six real dishes in PostgreSQL and six copies in Elasticsearch. The copies can always be made again.](images/es-02-rebuild-copy.svg)

If deleting your index would ever scare you in real life, something is wrong: you're keeping something there that exists nowhere else.

## Common pitfalls
<!-- bite: e43c9dc6-15d3-4d14-af89-520fd1799fcc -->

1. **Saving first and mapping later.** By then Elasticsearch has already guessed. Create the index first.
2. **Using `term` on a `text` field.** "Jollof rice" was broken into two words, so no single word equals "Jollof rice". Use `name.keyword`.
3. **Searching inside a `keyword`.** "veg" will not find "vegan". A keyword matches whole or not at all.
4. **Forgetting the last new line in a bulk command.** Elasticsearch will complain that the request must end with a newline.
5. **Fixing a price only in Elasticsearch.** The next rebuild will bring the old price back. Fix it in PostgreSQL.

## What a mapping won't do for you
<!-- bite: a91926e9-0345-4533-b7f5-944a7ab5858f -->

A mapping checks the *kind* of value, not whether it makes sense. It will happily accept a price of -500, because -500 is a whole number. It will also accept a dish with no name.

PostgreSQL is the one that refuses such things, with rules like `CHECK (price > 0)`. That is one more reason the real records live there.

You can add a *new* field to a mapping at any time. You only can't change the type of an old one.

## Check your understanding: worked problems
<!-- bite: 6003a969-4326-4b51-bc84-35b2b514688c -->

1. <!-- q: exact id="3e849538" answer="3" -->
   A `drinks` index has six bottles named "Cold zobo", "Zobo with ginger", "Palm wine", "Ginger beer", "Kunu" and "ZOBO". `name` is `text`. How many does a word search for "zobo" find?

   <details><summary>Answer</summary>

   3. "Cold zobo", "Zobo with ginger" and "ZOBO" all have the word in them. A `text` field ignores capital letters.

   </details>

2. <!-- q: exact id="57a6cf03" answer="2" -->
   Six shops are saved with a `keyword` field called `city`: Lagos, Abuja, lagos, Lagos, Lagos Island, Kano. How many does an exact search for `Lagos` find?

   <details><summary>Answer</summary>

   2. Only the first and the fourth are exactly "Lagos". One has a small l, and one has an extra word.

   </details>

3. <!-- q: open id="b14adda7" -->
   A price was guessed as `text` in the `dishes` index. Write the steps to fix it, in order. Which database do you never touch?

   <details><summary>Answer</summary>

   Model answer: Delete the index. Create it again with `price` as `integer`. Put the dishes back, taking them from PostgreSQL. I never change PostgreSQL, because it has the right prices.

   </details>

4. <!-- q: open id="a3623e21" -->
   Mama Put wants to see dishes that cost at most 2000, cheapest first. What type must `price` be? What goes wrong if it is `text`?

   <details><summary>Answer</summary>

   Model answer: It must be `integer`, so Elasticsearch can compare and sort numbers. As `text`, sorting gives an error. Comparing would also go wrong, because it compares character by character, and "900" comes after "2000" when 9 is compared with 2.

   </details>

## Practice: a drinks index
<!-- bite: 14922fd6-3eef-41db-b675-ecbe2a66b586 -->

Mama Put now sells drinks. Do this on your own:

1. Decide the type of each field: `name`, `size_cl`, `price`, `alcoholic`.
2. Create a `drinks` index with that mapping, and no spare copies.
3. Add four drinks with one bulk command.
4. Find a drink by one word in its name, then find the ones that have alcohol.
5. Delete the index and build it again.

**Done when** `/drinks/_count` says 4 both before and after you delete it.

## Before moving on
<!-- bite: c50c06c1-d58b-448b-9b81-dc060cc106e0 -->

You made an index with your own mapping, filled it, searched it, spoiled one, and rebuilt one. You're no longer afraid of `DELETE`, at least not here.

You also used `match` and `term` without a proper explanation. What exactly do they do, and how does Elasticsearch decide which dish comes first? That's next.

**Previous:** [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]].

**Next:** [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]].

## Related
<!-- bite: b55fc1f6-b323-465b-ac64-68f223e6812f -->

- [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]], where the real dishes are.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 9132ad06-b221-4194-8e2b-debfe2ac4dfa -->

**Level:** Beginner, part 2 of 2. **Covers:** creating an index with a mapping, bulk saving, `text` against `keyword` on real dishes, the quoted-price mistake, and rebuilding an index. The commands haven't been run on a live server yet. The counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
