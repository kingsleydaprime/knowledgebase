---
id: 909b61d3-d2a7-4685-ba3a-dbd46aa4053e
---

# From a Backend 2: Dual Write, CDC and Reconciling, Worked

**A good program expects to crash, and knows how to clean up after itself.**

## Before you start
<!-- bite: 51df1907-e406-4464-be13-044506aadd0d -->

You need:

- [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]];
- Elasticsearch running;
- Node.js 18 or newer. Check with `node --version`.

**After this lesson you will be able to:**

1. fill an index from code;
2. show how a crash leaves an old price in search;
3. find and repair every difference;
4. explain why an outbox doesn't forget.

**Not run yet:** this program hasn't been tried against a live Elasticsearch server.

## What we are building
<!-- bite: ed7ce875-0d15-4fcc-a838-5e385b93aef6 -->

You know that a crash between two saves leaves the copy wrong. But how wrong, and how do you find it among a thousand dishes?

We'll write a small program, `sync.mjs`. It fills the search copy, breaks it in three ways, then finds and repairs every fault.

To keep it short, a list inside the program will play the part of PostgreSQL. In a real app, you'd read the same dishes with a `SELECT`. We'll use a new index called `menu`, so your `dishes` index stays safe.

## Think of it like this
<!-- bite: e41d0a73-433b-4848-a683-d682298c4e1b -->

At the end of the day, a cashier counts the money in the drawer and compares it with the receipts. If something doesn't match, they don't just write a new number. They look for the receipt that explains it.

Our program is that cashier. PostgreSQL has the receipts, and Elasticsearch is the drawer.

**Where the picture stops working:** a cashier compares two totals. Our program compares every dish, one by one.

## Step 1: the menu and one helper
<!-- bite: f151e456-e1f3-4fc7-88c3-16128fef6fdc -->

Make a file called `sync.mjs` and put this in it:

```js
const ES = 'http://localhost:19200';

// This list plays the part of PostgreSQL.
const menu = [
  { id: 1, name: 'Jollof rice', price: 1500 },
  { id: 2, name: 'Beans and plantain', price: 1200 },
  { id: 3, name: 'Pounded yam and egusi', price: 2500 },
  { id: 4, name: 'Suya platter', price: 2000 },
  { id: 5, name: 'Fried rice', price: 1800 },
  { id: 6, name: 'Moi moi', price: 900 },
];

async function send(method, path, body) {
  const res = await fetch(ES + path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body,
  });
  if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
  return res.json();
}
```

## What the helper does
<!-- bite: c67e6f3c-23eb-465d-9d3a-b027ec3f62df -->

`send` is the JavaScript version of our `es` shortcut. The `if` line matters: `fetch` stays quiet when the server says no, so we check, and shout.

## Step 2: fill the copy
<!-- bite: 9d8649ba-f260-4801-845f-47bc955fdaf9 -->

Add this below:

```js
async function rebuild() {
  await send('DELETE', '/menu?ignore_unavailable=true');
  await send('PUT', '/menu', JSON.stringify({
    settings: { number_of_replicas: 0 },
    mappings: { properties: {
      name: { type: 'text' },
      price: { type: 'integer' },
    } },
  }));
  const lines = menu.flatMap((dish) => [
    JSON.stringify({ index: { _id: String(dish.id) } }),
    JSON.stringify(dish),
  ]);
  const reply = await send('POST', '/menu/_bulk?refresh=true', lines.join('\n') + '\n');
  if (reply.errors) throw new Error('some dishes were not saved');
}
```

It's [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]] in code: delete, create with a mapping, then bulk. And it checks `errors`, as you learnt in [[databases/engines/elasticsearch/09-transactions-and-concurrency-2|lesson 09]].

## Why bulk, and not six saves?
<!-- bite: e7db3e3b-d3cf-4209-9620-f9bc6770b852 -->

Six dishes, saved one by one, are 6 trips. One bulk request is 1 trip. You save $6 - 1 = 5$ trips.

![Six dishes: six trips one by one, or one trip with bulk.](images/es-10-rest-requests.svg)

That's nothing for six. But for 10,000 dishes in batches of 500, it's 20 trips and not 10,000.

## Step 3: find the differences
<!-- bite: ee152cd9-b792-4ade-b8c9-05eb74096d4d -->

This is the cashier:

```js
async function check() {
  const reply = await send('GET', '/menu/_search?size=1000');
  const copy = new Map(reply.hits.hits.map((h) => [h._id, h._source]));
  const problems = [];
  for (const dish of menu) {
    const found = copy.get(String(dish.id));
    if (!found) problems.push({ id: dish.id, problem: 'missing' });
    else if (found.name !== dish.name || found.price !== dish.price)
      problems.push({ id: dish.id, problem: 'different' });
    copy.delete(String(dish.id));
  }
  for (const id of copy.keys()) problems.push({ id: Number(id), problem: 'extra' });
  return problems;
}
```

It ticks each dish off the copy as it goes. Whatever is left at the end shouldn't be there, so it's `extra`.

## Step 4: repair them
<!-- bite: d70e43c8-1b11-4e1f-9763-b9f7dbc08241 -->

```js
async function repair(problems) {
  for (const { id, problem } of problems) {
    const path = `/menu/_doc/${id}?refresh=true`;
    if (problem === 'extra') await send('DELETE', path);
    else await send('PUT', path, JSON.stringify(menu.find((d) => d.id === id)));
  }
}
```

It always repairs *from* the menu, never the other way. The menu is the truth.

![Search is compared with PostgreSQL. One dish is missing, one has an old price, and both are repaired.](images/es-10-reconcile.svg)

## Step 5: break it in three ways
<!-- bite: 87d23874-cf05-4b74-9960-4a9bf777e8d8 -->

Now the fun part. Add this at the bottom:

```js
await rebuild();
console.log('after rebuild:', await check());

menu[0].price = 1600;                                   // 1. "crash" before the copy
await send('DELETE', '/menu/_doc/4?refresh=true');      // 2. a dish goes missing
await send('PUT', '/menu/_doc/99?refresh=true',         // 3. a dish that doesn't exist
  JSON.stringify({ name: 'Pizza', price: 9000 }));

const problems = await check();
console.log('after trouble:', problems);
const { count } = await send('GET', '/menu/_count');
console.log('count:', count);

await repair(problems);
console.log('after repair:', await check());
```

The first one is the dual-write crash. PostgreSQL has the new price, and the program "died" before it told Elasticsearch.

**Your guess:** what will `count` say?

## Run it
<!-- bite: 8e1b9295-ed40-4965-92b4-478436deedf4 -->

```sh
node sync.mjs
```

You should see this:

```
after rebuild: []
after trouble: [
  { id: 1, problem: 'different' },
  { id: 4, problem: 'missing' },
  { id: 99, problem: 'extra' }
]
count: 6
after repair: []
```

## A perfect count with three faults
<!-- bite: 5c621e35-709b-4651-9b98-5df008abbf56 -->

Look at the count. It's **6**, a perfect number, with three things wrong! One went missing, one came in, and they cancelled out. If our program only counted, it would have gone to sleep happy.

![PostgreSQL is saved first. A crash before the second save leaves one old dish in search, until it's repaired.](images/es-10-dual-write.svg)

## Step 6: an outbox that doesn't forget
<!-- bite: d23bbba7-a690-43da-8856-f3513e4c8ac9 -->

The nightly check repairs things, but only at night. Let's stop forgetting in the first place. Make a second file, `outbox.mjs`. Copy Step 1 and Step 2 into it, then add:

```js
const outbox = [];

function changePrice(id, price) {
  // In PostgreSQL, these two lines are one transaction.
  menu.find((d) => d.id === id).price = price;
  outbox.push({ dishId: id, done: false });
}

async function relay({ crash = false } = {}) {
  for (const note of outbox.filter((n) => !n.done)) {
    const dish = menu.find((d) => d.id === note.dishId);
    await send('PUT', `/menu/_doc/${dish.id}?refresh=true`, JSON.stringify(dish));
    console.log('copied dish', dish.id);
    if (crash) return console.log('crashed before marking it as done!');
    note.done = true;
  }
}
```

The relay copies first, and marks as done after. What would happen if it marked first and then crashed? It would think the work was finished when it wasn't.

## Crash the relay
<!-- bite: 778ad4b5-1041-43bd-880f-8c39f375bce0 -->

Add this, then run `node outbox.mjs`:

```js
await rebuild();
changePrice(1, 1600);
await relay({ crash: true });
await relay();
const { count } = await send('GET', '/menu/_count');
console.log('count:', count, 'notes left:', outbox.filter((n) => !n.done).length);
```

You should see:

```
copied dish 1
crashed before marking it as done!
copied dish 1
count: 6 notes left: 0
```

## Why copying twice is fine
<!-- bite: dd7b336f-c515-479f-8c93-b0bc84572c0a -->

It copied dish 1 **twice**, and there are still 6 dishes. Doing it again changed nothing, and forgetting would have cost us. That's at-least-once delivery, working.

![The change and the note are saved together. The relay crashes, does the same work again, and there are still six dishes.](images/es-10-outbox.svg)

## How far behind are we?
<!-- bite: 5111972b-4ce3-4539-84af-d0a62fc00823 -->

Now some arithmetic for the bigger systems. A shop makes 4 changes a minute, and the copier dies for 90 minutes. What's the lag when it wakes up?

$$4 \times 90 = \mathbf{360} \text{ changes}$$

## How long until it catches up?
<!-- bite: 38df39f7-535d-4a51-bb09-c8db5046c15c -->

The copier wakes up and can copy 10 changes a minute. But the shop hasn't stopped! It still makes 4 new ones each minute. So each minute, the lag goes down by only $10 - 4 = 6$:

$$\frac{360}{6} = \mathbf{60} \text{ minutes}$$

If the copier could do only 4 a minute, it would *never* catch up. It would be running just to stay in the same place. So a copier must be faster than the changes, not just as fast.

![Changes made against changes copied. When the two are equal, the copy has caught up.](images/es-10-cdc-lag.svg)

## Common pitfalls
<!-- bite: 14f20eae-941f-496a-8b1c-9dcef648bfbb -->

1. **Saving to Elasticsearch first.** Search may show a price that was never saved.
2. **Not checking `res.ok`.** `fetch` won't tell you that the server refused.
3. **Letting Elasticsearch choose the ids.** Then a repeated save makes a second dish. Use the id from PostgreSQL.
4. **Marking the note as done before copying.** A crash then loses the change.
5. **Only counting.** You've just seen a perfect count with three faults behind it.

## What a real program would add
<!-- bite: c7711811-36c1-41c5-b782-98daed7a71b6 -->

Ours is a small model, so that you can see the idea. A real one would also:

- read the dishes from PostgreSQL, in batches;
- wait and try again when it gets a 429;
- keep the outbox in a PostgreSQL table, because our list disappears when the program stops;
- send you a message when the lag keeps growing, or the check finds many problems.

You've met every one of these ideas in this subject. You'd only be putting them together.

## Check your understanding: worked problems
<!-- bite: 2bf819a3-54ea-4ffa-b7e7-0d8a634e4315 -->

1. <!-- q: exact id="ae2bca11" answer="3" -->
   PostgreSQL has books 1, 2, 3, 4 and 5. Search has books 1, 2, 4, 5 and 8, and the price of book 2 is old. How many problems should a check report?

   <details><summary>Answer</summary>

   3. Book 3 is missing, book 2 is different, and book 8 is extra. Both sides have 5 books, so a count would find nothing.

   </details>

2. <!-- q: exact id="387d5362" answer="50" -->
   A copier was down and the lag is 400. It can copy 15 changes a minute, while the app makes 7 new ones a minute. How many minutes until it catches up?

   <details><summary>Answer</summary>

   50. Each minute, the lag drops by 15 − 7 = 8, and 400 ÷ 8 = 50.

   </details>

3. <!-- q: open id="518592fe" -->
   A teammate says, "Let's save to Elasticsearch first, so that customers see the new price faster." What do you say?

   <details><summary>Answer</summary>

   Model answer: If the program crashes after that, or PostgreSQL refuses the change, search shows a price that doesn't exist. If we save to PostgreSQL first, the worst case is an old price for a short time, and our check can repair it. Late is better than false.

   </details>

4. <!-- q: open id="8688d5c1" -->
   A relay saves each change with `POST /menu/_doc`, which lets Elasticsearch choose a new id each time. The relay crashes and repeats one change. What do customers see, and how do you fix it?

   <details><summary>Answer</summary>

   Model answer: They see the dish twice, because the second save made a new document with a new id. I'd use `PUT /menu/_doc/{id}` with the id from PostgreSQL. Then repeating it only replaces the same document.

   </details>

## Practice: finish the project
<!-- bite: 6140a097-e155-4632-91bc-16eb4aeedf03 -->

This is the last piece of Mama Put's search. Build a small search program:

1. Write `search.mjs`. It takes words from the command line, like `node search.mjs fried rice`.
2. It searches the `menu` index and prints each name and price, best match first.
3. If nothing is found, it says so kindly.
4. Add an option to show only dishes below a price you give.
5. Change a price in the menu, run the relay, and check that the search shows it.

**Done when** a friend who knows nothing about Elasticsearch can find a dish with your program.

## Before moving on
<!-- bite: 5cca5b8e-3eda-4d93-bdb7-ad0025b70e2c -->

You wrote a program that fills a search copy, survives crashes, and finds its own mistakes. That's not a toy idea. It's what teams do in real companies.

Look at how far you've come. In [[databases/engines/elasticsearch/00-introduction|lesson 00]], "inverted index" was a strange phrase. Now you've built one with a pen, scored a search with a calculator, crashed a server, brought back a deleted index, and connected it to a program.

**Can you say it now?** Close this page and explain to somebody at home what Elasticsearch is, in simple words. Then say the big definition from [[databases/engines/elasticsearch/00-introduction|lesson 00]], and explain each word in it. If you can do both, you've finished this subject properly.

**Previous:** [[databases/engines/elasticsearch/15-from-a-backend-1|15 — From a Backend 1: Dual Write, CDC and Reconciling]].

**Next:** that's the end of Elasticsearch. To go deeper into the ideas behind every database, go to the [[databases/index|databases subject]]. To learn the database that keeps Mama Put's real records, go to [[databases/engines/postgresql/index|PostgreSQL]].

## Related
<!-- bite: 69da5e5d-6245-4333-81b4-e03a8e573fa1 -->

- [[databases/engines/postgresql/index|PostgreSQL]], where the real records live.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: fd990895-965d-4a20-a5b0-f8d7c85f0184 -->

**Level:** Beginner, part 2 of 2. **Covers:** filling an index from JavaScript, comparing and repairing a copy, a relay that survives a crash, and working out lag. The program was tried against a small stand-in for Elasticsearch, not a live server. The counts are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
