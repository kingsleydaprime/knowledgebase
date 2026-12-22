---
id: ac1ced38-a0ff-4bb8-9f3f-3890541eef08
---

# Querying 2: Match, Term, Bool and Aggregations, Worked

**The best way to understand a search is to guess the answer before you run it.**

## Before you start
<!-- bite: 26ec8bc6-613e-4608-892c-48e8faa74bbb -->

You need:

- [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]];
- Elasticsearch running, with the six dishes in it;
- the `es` shortcut from [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]] pasted in your terminal.

**After this lesson you will be able to:**

1. guess which dishes a search finds, and in what order;
2. work out a score with a calculator;
3. build a search with filters, one condition at a time;
4. check a total by hand.

**Not run yet:** these commands haven't been tried on a live server. If your scores are a little different, look at the order instead.

## What we are doing
<!-- bite: d7283f8d-2634-45ac-ae2a-6577bfac51e1 -->

You've met `match`, `term`, `bool` and aggregations. But can you say what will come back *before* you press Enter?

That's the game in this lesson. Here is the menu. Keep it beside you:

| Id | Name | Tags | Price | Available |
|---|---|---|---|---|
| 1 | Jollof rice | rice, party | 1500 | yes |
| 2 | Beans and plantain | vegan, protein | 1200 | yes |
| 3 | Pounded yam and egusi | swallow | 2500 | no |
| 4 | Suya platter | grill, spicy | 2000 | yes |
| 5 | Fried rice | rice | 1800 | yes |
| 6 | Moi moi | vegan, steam | 900 | yes |

## Think of it like this
<!-- bite: ce41c69a-cb56-4cca-b54b-8ba6cd595aa8 -->

Before a penalty kick, the goalkeeper picks a side. Even when he is wrong, he learns something about the striker. If he only watches, he learns nothing.

So pick a side first. Write your guess, then run the command. A wrong guess here is the most useful thing that can happen to you.

**Where the picture stops working:** the striker can change his mind. The same search on the same dishes always gives the same answer.

## Step 1: search for "fried rice"
<!-- bite: f5d25457-0573-489c-bf16-37ece12fa43b -->

```sh
es GET /dishes/_search '{"query":{"match":{"name":"fried rice"}}}'
```

**Your guess:** how many dishes, and which one is first?

**The answer:** 2 dishes. Fried rice is first, with a score of about 2.80. Jollof rice is second, with about 1.12. It has only one of the two words.

![Scores for the search fried rice: Fried rice 2.80, Jollof rice 1.12.](images/es-03-match-or.svg)

Where is Beans and plantain? Its *description* says "fried", but we searched only the name.

## Where does 1.12 come from?
<!-- bite: 2a5d99f9-7814-4d15-840b-c5a88102be8b -->

Let's work it out. You need a calculator with an `ln` button. The score of one word is:

$$\text{score} = 2.2 \times \text{rarity} \times \text{fit}$$

**Rarity** says how rare the word is. $N$ is the number of dishes and $n$ is how many have the word:

$$\text{rarity} = \ln\left(1 + \frac{N - n + 0.5}{n + 0.5}\right)$$

**Fit** is for a word that appears once. $L$ is the number of words in this name, and $A$ is the average number of words in a name:

$$\text{fit} = \frac{1}{1 + 1.2\left(0.25 + 0.75 \times \frac{L}{A}\right)}$$

The 2.2, 1.2, 0.25 and 0.75 are fixed numbers that come with BM25. You don't choose them here.

## Working out the score for "rice"
<!-- bite: e2033f85-5247-4d2f-8310-24ea894a7d8a -->

**What we know:** there are 6 dishes, so $N = 6$. Two names have "rice", so $n = 2$. "Jollof rice" has 2 words, so $L = 2$. The six names have 2, 3, 4, 2, 2 and 2 words. That's 15 words, so $A = 15 \div 6 = 2.5$.

**Rarity:**

$$\ln\left(1 + \frac{6 - 2 + 0.5}{2 + 0.5}\right) = \ln(1 + 1.8) = \ln(2.8) = 1.030$$

**Fit:**

$$\frac{1}{1 + 1.2\left(0.25 + 0.75 \times \frac{2}{2.5}\right)} = \frac{1}{1 + 1.2 \times 0.85} = \frac{1}{2.02} = 0.495$$

**Score:**

$$2.2 \times 1.030 \times 0.495 = \mathbf{1.12}$$

"Fried" is rarer, because only 1 name has it. The same steps give it 1.68. So Fried rice gets $1.12 + 1.68 = \mathbf{2.80}$.

## Step 2: same words, three ways
<!-- bite: bf8e6c1f-6e60-4010-9573-8042fe53e3ce -->

Guess the number of dishes for each one:

```sh
es GET /dishes/_search '{"query":{"term":{"name.keyword":"Jollof rice"}}}'
es GET /dishes/_search '{"query":{"term":{"name.keyword":"jollof rice"}}}'
es GET /dishes/_search '{"query":{"match":{"name":"JOLLOF"}}}'
```

**The answers:** 1, 0 and 1.

The second fails because of one small letter. The third shouts in capital letters and still works, because `match` changes everything to small letters first.

![The exact name finds one dish, the name in small letters finds none, and match with capital letters finds one.](images/es-03-term-keyword.svg)

## Step 3: search the name and the description
<!-- bite: c147b3d4-e684-4359-a7a2-0f10020b8e28 -->

```sh
es GET /dishes/_search '{"query":{"multi_match":{
  "query":"fried rice",
  "fields":["name^3","description"]}}}'
```

**Your guess:** which dish joins the list this time?

**The answer:** Beans and plantain. Its description says "sweet **fried** plantain".

## Where the three scores come from
<!-- bite: 56c5807c-6ecd-481a-8d0e-f301c2e632e5 -->

| Dish | Best field | Score |
|---|---|---|
| Fried rice | name, times 3 | 8.40 |
| Jollof rice | name, times 3 | 3.36 |
| Beans and plantain | description | 0.92 |

The first two are the scores from Step 1 multiplied by 3. That's the `^3` at work.

![Scores with the name counting three times: Fried rice 8.40, Jollof rice 3.36, Beans and plantain 0.92.](images/es-03-multi-boost.svg)

## Now sort by price
<!-- bite: 7fa58157-7cf7-426b-8299-d623c2783242 -->

Run the same search, but ask for the cheapest first:

```sh
es GET /dishes/_search '{
  "query":{"multi_match":{
    "query":"fried rice",
    "fields":["name^3","description"]}},
  "sort":[{"price":"asc"}]}'
```

**The answer:** Beans and plantain (1200), Jollof rice (1500), Fried rice (1800).

The best match is now last! Nothing is wrong. You asked for price, so the score is ignored. This is why many shops sort by "best match" first and let the customer change it.

## Step 4: add conditions one at a time
<!-- bite: 248da150-6f64-4990-b910-f503ccb3879e -->

Our customer wants rice, available, at most 2000, nothing spicy, and likes jollof. Let's follow the dishes through:

| After this condition | Dishes left |
|---|---|
| `must`: name has "rice" | 1, 5 |
| `filter`: available | 1, 5 |
| `filter`: price at most 2000 | 1, 5 |
| `must_not`: spicy | 1, 5 |

All of them survived. So what does `should` do?

![Each condition keeps dishes 1 and 5. The should part then puts dish 1 first.](images/es-03-bool-query.svg)

## What should adds
<!-- bite: aaf73864-765f-4da0-85d5-5cb5f6b8d9bd -->

Without `should`, the two dishes are equal. Each matches only "rice", in a name of two words, so both score 1.12.

Now add `"should": [{"match": {"name": "jollof"}}]`. Jollof rice gets 1.68 extra and becomes 2.80. Fried rice stays at 1.12.

Same two dishes, but now there's a clear first. That's what `should` is for: it doesn't change *who* comes, it changes the *order*.

Run the full query from [[databases/engines/elasticsearch/04-querying-1|lesson 04]] and check the order.

## Step 5: the evening report
<!-- bite: 9ed98d74-9480-421b-a345-200c645fba3c -->

```sh
es GET /dishes/_search '{
  "size":0,
  "aggs":{
    "by_tag":{"terms":{"field":"tags"}},
    "average_price":{"avg":{"field":"price"}}}}'
```

**Your guess:** which tags have more than one dish? What's the average price?

**The answers:** `rice` has 2 and `vegan` has 2. Every other tag has 1. The average price is 1650.

## Check the average by hand
<!-- bite: d40e18dd-d36a-4507-a976-8da8e9c8c357 -->

Check it by hand: 1500 + 1200 + 2500 + 2000 + 1800 + 900 = 9900, and 9900 ÷ 6 = **1650**.

![Two dishes tagged rice, two tagged vegan, and an average price of 1650 naira.](images/es-03-aggregations.svg)

## Add a query to the report
<!-- bite: a80bc175-d004-4dce-b325-d53cdf1bdda3 -->

That average includes Pounded yam and egusi, which isn't available today. What's the average of the dishes people can actually buy?

An aggregation works on whatever the query finds. So add a query:

```sh
es GET /dishes/_search '{
  "size":0,
  "query":{"term":{"available":true}},
  "aggs":{"average_price":{"avg":{"field":"price"}}}}'
```

Work it out before you run it. The five prices are 1500, 1200, 2000, 1800 and 900. They add up to 7400, and 7400 ÷ 5 = **1480**.

## Common pitfalls
<!-- bite: d55b87f8-9ee6-47fb-bf45-252493850826 -->

1. **Expecting `match` to need every word.** One word is enough. Add `"operator": "and"` if you want them all.
2. **Using `term` for what somebody typed.** People don't type perfect capital letters. Use `match`.
3. **Putting yes-or-no conditions in `must`.** It works, but it disturbs the score. Use `filter`.
4. **Comparing scores from two different searches.** A score only ranks the dishes inside *one* search. A 2.8 here and a 2.8 there don't mean the same thing.
5. **Using a `text` field in an aggregation.** You get an error. Use a `keyword` field, like `tags`.

## Check your understanding: worked problems
<!-- bite: 1c726953-11ca-4c23-9bab-b1779a1baef9 -->

1. <!-- q: exact id="5aed98cf" answer="450" -->
   A `drinks` index has four drinks: Zobo 300, Kunu 400, Malt 600 and Palm wine 500. What does an `avg` aggregation on `price` return?

   <details><summary>Answer</summary>

   450. The prices add up to 1800, and 1800 ÷ 4 = 450.

   </details>

2. <!-- q: exact id="67389a93" answer="2" -->
   Four songs have these titles in a `text` field: "Lagos nights", "Night bus", "Good night Lagos" and "Rainy day". How many does a `match` for "night" find?

   <details><summary>Answer</summary>

   2: "Night bus" and "Good night Lagos". "Lagos nights" has "nights", which is a different word here, because nothing has cut off the "s".

   </details>

3. <!-- q: open id="f89819b6" -->
   A search has `must`: name has "rice", `filter`: available, and `should`: name has "suya". The rice dishes are Jollof rice and Fried rice, and both are available. Which dishes come back? Does the `should` change anything?

   <details><summary>Answer</summary>

   Model answer: Jollof rice and Fried rice come back. The `should` changes nothing, because neither of them has "suya" in its name. Suya platter doesn't come back either, because it fails the `must`.

   </details>

4. <!-- q: open id="e10e4e6d" -->
   A shop's search shows results by score. A customer clicks "Cheapest first", and now the best match is at the bottom. The customer says the search is broken. Explain what happened.

   <details><summary>Answer</summary>

   Model answer: The search is fine. When we sort by price, the score no longer decides the order. The same products came back, only arranged by price. The best match happens to be the most expensive one.

   </details>

## Practice: be the search box
<!-- bite: 8058b978-9284-4f8b-ad61-52ccc89f3190 -->

Write each query yourself. Guess first, then run it.

1. Dishes with "plantain" in the name or the description.
2. Available vegan dishes, cheapest first.
3. Dishes between 1000 and 1900 naira. (`gte` means "greater than or equal to".)
4. The number of dishes in each category, with no dishes shown.

**Done when** you get 1 dish, then Moi moi and Beans and plantain, then 3 dishes, and `rice` and `vegan` with 2 each.

## Before moving on
<!-- bite: 4a19634d-7b81-4e82-9446-f3243041d949 -->

You guessed, you ran, and you even worked out a score by hand. Many people who use Elasticsearch at work have never done that last one.

But how does it find "rice" so quickly, without reading every dish? In [[databases/engines/elasticsearch/00-introduction|lesson 00]] we said it uses an inverted index. Next, we open it and look inside.

**Previous:** [[databases/engines/elasticsearch/04-querying-1|04 — Querying 1: Match, Term, Bool and Aggregations]].

**Next:** [[databases/engines/elasticsearch/06-indexes-1|06 — Indexes 1: Postings, Analysers and Paging]].

## Related
<!-- bite: 45d47cde-3da6-40f7-8b75-53b0d395dff4 -->

- [[databases/engines/postgresql/03-querying|PostgreSQL 03 — Querying]], the same dishes with SQL.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: c20679a4-8c7f-4cbe-826d-fb96af0e5221 -->

**Level:** Beginner, part 2 of 2. **Covers:** running `match`, `term`, `multi_match`, `bool`, sorting and aggregations on the six dishes, and working out a BM25 score by hand. The commands haven't been run on a live server yet. The counts, averages and scores are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
