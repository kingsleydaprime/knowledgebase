---
id: 17e62425-7afc-48de-8697-bef387092a37
---

# In a Page, and When It's Slower

**WebAssembly isn't always faster than JavaScript, and the only way to know is to measure both.**

## Before you start
<!-- bite: 6110c0f9-12e2-4535-a4c9-e228b46a8615 -->

You need the `bill` folder from [[languages/17-webassembly/05-a-module-from-rust/index|A Module from Rust]], and clang with lld from [[languages/17-webassembly/04-a-module-from-c/index|A Module from C]]. There's nothing new to install.

After this lesson you will be able to:

- load a module in a page so that a visitor always knows what's going on;
- measure two programs fairly;
- say which jobs belong in WebAssembly, and which should stay in JavaScript.

## What a benchmark is
<!-- bite: 205cba9e-f50b-4b0b-81d7-fb899cf737cd -->

We've made three modules, and never asked if they were worth it. People say "WebAssembly is fast". Fast at what?

> **A benchmark is a test that measures how long a program takes to do a fixed job, so that it can be compared with another program doing the same job.**

Relax, it's only a race with a stopwatch. The important words are **the same job**. If one runner takes a short cut, the race says nothing.

We'll run three races between JavaScript and C. JavaScript wins two of them.

## Think of it like this
<!-- bite: af1b2465-2444-4f7e-8405-e819b1a21372 -->

You sell rice in Yaba, and there's a very fast cook in Ikorodu. A customer wants one plate. Do you send the order to Ikorodu? The road takes longer than the cooking.

But for a wedding with 500 guests, the road is nothing next to the cooking. Now the fast cook wins easily.

The road is the way from JavaScript into the module and back. The cooking is the real work.

Where the picture stops working: our road is very short, about 15 billionths of a second. You only notice it when you travel millions of times.

## Where we stopped
<!-- bite: 83942231-3f85-4893-8c7b-799f8bc19d99 -->

The page takes an order through Rust, and shows an error when it can't read it. But if the module itself never arrives, the page says nothing at all, and the button does nothing. We'll do better on today's page.

## Step 1: three jobs in C
<!-- bite: 51078e22-2a08-447f-9037-a91373a94e2d -->

Save this as `race.c`:

```c
#define BIGGEST 100000

// JavaScript writes an order such as "2x1500 1x800" here.
unsigned char text[1000];

// found[b] will be the number of ways to pay a bill of b naira.
unsigned int found[BIGGEST + 1];

// Race 1: a tiny job.
int add(int a, int b) {
  return a + b;
}

// Race 2: read the order, letter by letter.
unsigned int total(int length) {
  unsigned int sum = 0, count = 0, number = 0;
  for (int i = 0; i < length; i++) {
    if (text[i] == 'x') { count = number; number = 0; }
    else if (text[i] == ' ') { sum += count * number; number = 0; }
    else number = number * 10 + (text[i] - '0');
  }
  return sum + count * number;
}

// Race 3: in how many ways can you pay a bill with ₦1, ₦2 and ₦5?
unsigned int ways(int bill) {
  static const int money[3] = {1, 2, 5};
  if (bill < 0 || bill > BIGGEST) __builtin_trap();
  for (int b = 0; b <= bill; b++) found[b] = 0;
  found[0] = 1;
  for (int m = 0; m < 3; m++) {
    for (int b = money[m]; b <= bill; b++) found[b] += found[b - money[m]];
  }
  return found[bill];
}
```

And this as `race.sh`. Then run `sh race.sh`:

```bash
clang --target=wasm32 -nostdlib -O3 -fvisibility=default \
  -Wl,--no-entry -Wl,--export-dynamic -Wl,--strip-all \
  -o race.wasm race.c
```

One thing changed since [[languages/17-webassembly/04-a-module-from-c/index|A Module from C]]: `-O3` in place of `-Os`. `-Os` means "make it small", and `-O3` means "make it fast".

`__builtin_trap()` is a trap that we ask for ourselves. Without it, a bill that's too big would write past the end of `found`.

The third job needs a word. In how many ways can you pay ₦5 with ₦1, ₦2 and ₦5? You could try them all by hand, but the table does it faster:

![A table of the ways to pay bills from ₦0 to ₦5. With only ₦1 every bill has 1 way. With ₦2 too, the bills have 1, 1, 2, 2, 3, 3 ways. With ₦5 too, ₦5 has 4 ways](../images/wasm6-ways.svg)

Take ₦4 in the second row. Without any ₦2 there was 1 way. If you do use a ₦2, there's ₦2 left to pay, and that box already says 2. So 1 + 2 = 3 ways.

That's the whole job: look back a few boxes, and add. For a bill of ₦100,000 the module does it about 300,000 times.

## Step 2: the same jobs in JavaScript
<!-- bite: 9142e041-0b57-4ed5-991a-18e4fd7d67b2 -->

Save this as `plain.mjs`:

```js
// The same three jobs as race.c, in plain JavaScript.
const found = new Uint32Array(100_001);

export function add(a, b) {
  return (a + b) | 0;
}

// The short way: cut the text into pieces.
export function totalSplit(order) {
  let sum = 0;
  for (const line of order.split(" ")) {
    const [count, price] = line.split("x");
    sum += count * price;
  }
  return sum;
}

// The careful way: letter by letter, like the C.
export function total(order) {
  let sum = 0, count = 0, number = 0;
  for (let i = 0; i < order.length; i++) {
    const letter = order.charCodeAt(i);
    if (letter === 120) { count = number; number = 0; }       // x
    else if (letter === 32) { sum += count * number; number = 0; }  // a space
    else number = number * 10 + (letter - 48);                // 48 is "0"
  }
  return sum + count * number;
}

export function ways(bill) {
  found.fill(0);
  found[0] = 1;
  for (const money of [1, 2, 5]) {
    for (let b = money; b <= bill; b++) found[b] += found[b - money];
  }
  return found[bill];
}
```

Three small things in there may look strange:

1. **`| 0`** keeps the answer a whole number of 32 bits, like the i32 in the module.
2. **`charCodeAt(i)`** gives the number of the letter at place `i`. `x` is 120, a space is 32, and `0` is 48.
3. **`Uint32Array`** is a list that holds only whole numbers from 0 up, 4 bytes each, like `found` in the C.

There are two ways to read an order here. `totalSplit` is what most of us would write first. `total` goes letter by letter, exactly like the C. We race both, because a race against a slow runner proves nothing.

## Step 3: rules for a fair race
<!-- bite: 1e27a468-2f59-41d5-9519-5ae78ceb5ac3 -->

It's easy to fool yourself with a stopwatch. These rules help:

1. **The same job.** Both must give the same answer, and we check that.
2. **Repeat a tiny job.** In a page, Firefox rounds the clock to whole milliseconds. One `add` would take 0 ms. Ten million of them take long enough to see.
3. **More than one round.** The first rounds are often slower, because the browser is still improving the code while it runs. And another program may get in the way.
4. **Take the middle time.** Put the times in order and pick the one in the middle. That's the **median**. One unlucky round can't change it much, but it can ruin an average.
5. **Use the answer.** If nobody uses it, the browser may skip the work completely.

For example, the times 9, 100, 8, 10 and 9.5 ms are 8, 9, 9.5, 10 and 100 in order. The median is 9.5 ms. The average is 27.3 ms, and no round took that long except the unlucky one.

## Step 4: the race
<!-- bite: 8aee7e70-3475-4836-abfc-d917f1cbb014 -->

Save this as `race.mjs`:

```js
import * as plain from "./plain.mjs";

const ORDER = "2x1500 1x800 3x500";
const ROUNDS = 11;

export function median(times) {
  const sorted = times.toSorted((a, b) => a - b);
  return sorted[(sorted.length - 1) / 2];
}

// Do the work 11 times. Give back the middle time, and the answer.
function measure(work) {
  const times = [];
  let answer;
  for (let round = 0; round < ROUNDS; round++) {
    const start = performance.now();
    answer = work();
    times.push(performance.now() - start);
  }
  return { ms: median(times), answer };
}

// Every runner has its own loop, so that one can't slow down another.
export function makeRaces(wasm) {
  const letters = new Uint8Array(wasm.memory.buffer, wasm.text.value, 1000);
  const encoder = new TextEncoder();
  return [
    { name: "add, 10,000,000 times", runners: {
      "JavaScript": () => { let sum = 0; for (let i = 0; i < 10_000_000; i++) sum = plain.add(sum, i & 7); return sum; },
      "WebAssembly": () => { let sum = 0; for (let i = 0; i < 10_000_000; i++) sum = wasm.add(sum, i & 7); return sum; },
    } },
    { name: "read an order, 100,000 times", runners: {
      "JavaScript, split": () => { let sum = 0; for (let i = 0; i < 100_000; i++) sum += plain.totalSplit(ORDER); return sum; },
      "JavaScript, by letter": () => { let sum = 0; for (let i = 0; i < 100_000; i++) sum += plain.total(ORDER); return sum; },
      "WebAssembly": () => { let sum = 0; for (let i = 0; i < 100_000; i++) sum += wasm.total(encoder.encodeInto(ORDER, letters).written); return sum; },
    } },
    { name: "ways to pay ₦100,000, 100 times", runners: {
      "JavaScript": () => { let sum = 0; for (let i = 0; i < 100; i++) sum += plain.ways(100_000); return sum; },
      "WebAssembly": () => { let sum = 0; for (let i = 0; i < 100; i++) sum += wasm.ways(100_000); return sum; },
    } },
  ];
}

export function run({ name, runners }) {
  const results = Object.entries(runners).map(([who, work]) => ({ who, ...measure(work) }));
  // Different answers would mean different jobs, and then the times say nothing.
  if (results.some(({ answer }) => answer !== results[0].answer)) throw new Error(`${name}: the answers differ`);
  return results;
}
```

`performance.now()` is the stopwatch. It gives the time in milliseconds.

`i & 7` gives the numbers 0 to 7, again and again. So `add` gets a new number each time, and nobody can guess the answer without doing the work.

Look at the WebAssembly runner that reads an order. Every time, it turns the text into bytes and writes them into the memory, because a module can't see a JavaScript text. That's part of the job, so it counts.

## Step 5: race in Node
<!-- bite: 3d5e7475-8fcb-46bf-8a24-26a1e632d037 -->

Save this as `measure.mjs`, and run `node measure.mjs`:

```js
import { readFileSync } from "node:fs";
import { makeRaces, run } from "./race.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("race.wasm"));

for (const race of makeRaces(instance.exports)) {
  console.log(race.name);
  for (const { who, ms } of run(race)) console.log(`  ${who.padEnd(22)}${ms.toFixed(1).padStart(6)} ms`);
}
```

```text
add, 10,000,000 times
  JavaScript               9.8 ms
  WebAssembly             54.2 ms
read an order, 100,000 times
  JavaScript, split       47.3 ms
  JavaScript, by letter    7.8 ms
  WebAssembly             13.9 ms
ways to pay ₦100,000, 100 times
  JavaScript              73.8 ms
  WebAssembly             28.6 ms
```

Your numbers will be different, and they change a little every time. Look at who wins, and roughly by how much.

## Why each race ends like that
<!-- bite: 9503398f-5fb2-4c93-956b-88cd19636bed -->

1. **`add`: JavaScript wins.** Adding takes almost no time. Node can put our little JavaScript function right inside the loop, so nothing is called at all. The module has to be called ten million times.
2. **Reading an order: careful JavaScript wins.** We timed the two halves of the WebAssembly runner. Reading took about 4 ms, less than JavaScript's 7. But turning the text into bytes took another 10.
3. **The ways to pay: WebAssembly wins.** One call, and then 300,000 steps with whole numbers, and no JavaScript in between.

![Two pictures. With many tiny calls, the border between JavaScript and WebAssembly is crossed for every small piece of work. With one big call it's crossed once, for a long piece of work](../images/wasm6-crossings.svg)

Look at the second race again. If we had only written `totalSplit`, we'd have said "WebAssembly is faster!" But the cure was better JavaScript.

## Step 6: a page that loads well
<!-- bite: c6745b62-3300-4d07-b25f-d4a6ad74504a -->

A module takes time to arrive, and sometimes it doesn't arrive. A good page does three things:

1. **It waits openly.** The button says "Loading…", and nobody can press it yet.
2. **It says what went wrong**, in words, on the page.
3. **It loads the module once**, not again on every click.

Save this as `race.html`:

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>The race</title>
<style>
  body { font: 20px system-ui, sans-serif; margin: 20px; max-width: 400px; }
  button { font: inherit; padding: 6px 20px; }
  table { border-collapse: collapse; margin: 16px 0; width: 100%; }
  th { text-align: left; padding-top: 14px; }
  td:last-child { text-align: right; }
</style>

<h1>The race</h1>
<button id="go" disabled>Loading…</button>
<p id="problem"></p>
<table id="times"></table>

<script type="module">
  import { makeRaces, run } from "./race.mjs";

  const find = (id) => document.getElementById(id);

  async function load(name) {
    const response = await fetch(name);
    if (!response.ok) throw new Error(`${name}: the server said ${response.status}`);
    const { instance } = await WebAssembly.instantiateStreaming(response);
    return instance.exports;
  }

  function show(first, second, tag) {
    const row = find("times").insertRow();
    for (const text of [first, second]) {
      const cell = document.createElement(tag);
      cell.textContent = text;
      row.append(cell);
    }
  }

  try {
    const races = makeRaces(await load("race.wasm"));
    find("go").textContent = "Race";
    find("go").disabled = false;
    find("go").onclick = async () => {
      find("go").disabled = true;
      find("times").textContent = "";
      for (const race of races) {
        show(race.name, "", "th");
        await new Promise((resolve) => setTimeout(resolve, 50));  // let the page draw
        for (const { who, ms } of run(race)) show(who, `${Math.round(ms)} ms`, "td");
      }
      find("go").disabled = false;
    };
  } catch (problem) {
    find("go").textContent = "Not working";
    find("problem").textContent = `We couldn't load the race. ${problem.message}`;
  }
</script>
</html>
```

Why do we check `response.ok`? Because a page that says "not found" is an answer too. `fetch` is happy with it, and you'd get a confusing error about the wrong kind of file later.

## The race in Firefox
<!-- bite: bfaf13b0-609f-4fcf-bda8-e3f4d09ec810 -->

Run `node serve.mjs`, and add `/race.html` to the address. Press **Race** and wait a few seconds:

![The race page in Firefox. add: JavaScript 30 ms, WebAssembly 141 ms. Read an order: JavaScript with split 168 ms, by letter 18 ms, WebAssembly 58 ms. Ways to pay: JavaScript 268 ms, WebAssembly 33 ms](../images/wasm6-page.png)

These are the same times as bars:

![Bars for the three races in Firefox. JavaScript is shortest for add with 30 ms and for reading an order by letter with 18 ms. WebAssembly is shortest for the ways to pay with 33 ms](../images/wasm6-race.svg)

The same runners win as in Node, but not by the same amount. Every browser has its own **engine**, the part that runs JavaScript and WebAssembly. So measure in the browsers that your visitors use, and on a cheap phone too if you can.

Did you try to scroll during the race? The page was frozen. A long job blocks the page, in WebAssembly just like in JavaScript. For really long jobs there's a **Web Worker**, which is a second program that runs beside the page.

## Worked example 1: one call
<!-- bite: a6ce148e-2ccc-495a-9c64-3ea639f8f52f -->

How long does one call take? Share the time between the calls. One millisecond is 1,000,000 nanoseconds (ns), so:

$$
\text{time for one call} = \frac{\text{milliseconds} \times 1{,}000{,}000}{\text{calls}}
$$

Say 10,000,000 calls took 150 ms.

$$
\begin{aligned}
\text{time for one call} &= \frac{\text{milliseconds} \times 1{,}000{,}000}{\text{calls}} &&\text{put the values in} \\
\text{time for one call} &= \frac{150 \times 1{,}000{,}000}{10{,}000{,}000} &&\text{multiply} \\
\text{time for one call} &= \frac{150{,}000{,}000}{10{,}000{,}000} &&\text{divide} \\
\text{time for one call} &= 15\ \text{ns}
\end{aligned}
$$

![150 ms for 10,000,000 calls is shared out, and one call gets 15 ns](../images/wasm6-time-1.svg)

## Worked example 2: how many times as fast
<!-- bite: bea81d56-1e1f-4420-bd1a-0682617029ca -->

To compare two runners, divide the slower time by the faster time:

$$
\text{times as fast} = \frac{\text{slower time}}{\text{faster time}}
$$

Say JavaScript takes 270 ms and WebAssembly 30 ms.

$$
\begin{aligned}
\text{times as fast} &= \frac{\text{slower time}}{\text{faster time}} &&\text{put the values in} \\
\text{times as fast} &= \frac{270}{30} &&\text{divide} \\
\text{times as fast} &= 9
\end{aligned}
$$

![A bar of 270 ms is as long as nine bars of 30 ms](../images/wasm6-time-2.svg)

## Worked example 3: what the visitor feels
<!-- bite: 97a485b0-c8da-405d-ba5e-2c15ef54b06d -->

Only the job that you move gets faster. The rest of the page stays as it was:

$$
\text{new time} = \text{the rest} + \frac{\text{the job}}{\text{times as fast}}
$$

Say a click takes 100 ms. The job is 60 ms of that, and the rest is 40 ms. You move the job to a module that is 3 times as fast.

$$
\begin{aligned}
\text{new time} &= \text{the rest} + \frac{\text{the job}}{\text{times as fast}} &&\text{put the values in} \\
\text{new time} &= 40 + \frac{60}{3} &&\text{divide} \\
\text{new time} &= 40 + 20 &&\text{add} \\
\text{new time} &= 60\ \text{ms}
\end{aligned}
$$

![Before: 40 ms for the rest and 60 ms for the job, 100 ms. After: 40 ms for the rest and 20 ms for the job, 60 ms](../images/wasm6-time-3.svg)

The job is 3 times as fast, but the click isn't. It went from 100 ms to 60. So first find out where the time goes.

## Step 7: change it, and break it
<!-- bite: fdef9b0c-9747-44d6-bf3b-26410bdc5ac8 -->

In `race.sh`, change `-O3` to `-O0`, which means "don't improve anything". Run `sh race.sh`, reload, and race again:

![The race page with the slow build. Ways to pay: JavaScript 321 ms, WebAssembly 152 ms. Read an order by letter 12 ms, WebAssembly 75 ms](../images/wasm6-slow-build.png)

The ways to pay went from 33 ms to 152. It's the same C, with one flag changed. In Node, this build even lost to JavaScript, with 147 ms against 122. Rust has the same trap: without `--release`, you measure the slow build.

Put `-O3` back and build. Now delete `race.wasm`, and reload:

![The page says Not working on the button, and under it: We couldn't load the race. race.wasm: the server said 404](../images/wasm6-missing.png)

A visitor knows what's going on, and you know where to look. Run `sh race.sh` to get the module back.

## Step 8: test it
<!-- bite: f1745369-6ae5-4fd9-a147-700b09e2fced -->

Save this as `race.test.mjs`:

```js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as plain from "./plain.mjs";
import { makeRaces, median, run } from "./race.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("race.wasm"));
const wasm = instance.exports;
const letters = new Uint8Array(wasm.memory.buffer, wasm.text.value, 1000);
const read = (order) => wasm.total(new TextEncoder().encodeInto(order, letters).written);

test("the middle time, not the average", () => assert.equal(median([9, 100, 8, 10, 9.5]), 9.5));
test("all three read an order the same way", () => {
  for (const [order, cost] of [["2x1500 1x800 3x500", 5300], ["1x5", 5], ["300x1500", 450000]]) {
    assert.deepEqual([plain.totalSplit(order), plain.total(order), read(order)], [cost, cost, cost]);
  }
});
test("₦5 can be paid in 4 ways", () => assert.deepEqual([plain.ways(5), wasm.ways(5)], [4, 4]));
test("the ways agree with counting one by one", () => {
  for (let bill = 0; bill <= 60; bill++) {
    let count = 0;
    for (let fives = 0; fives * 5 <= bill; fives++) {
      for (let twos = 0; fives * 5 + twos * 2 <= bill; twos++) count++;  // the rest is paid with ₦1
    }
    assert.deepEqual([plain.ways(bill), wasm.ways(bill)], [count, count]);
  }
});
test("a bill that is too big is refused", () => assert.throws(() => wasm.ways(100_001), WebAssembly.RuntimeError));
test("runners with different answers stop the race", () => {
  assert.throws(() => run({ name: "x", runners: { a: () => 1, b: () => 2 } }), /the answers differ/);
});
test("every race has one answer", () => { for (const race of makeRaces(wasm)) run(race); });
```

With the tests of the earlier lessons, `node --test` should say `pass 40`.

No test says "WebAssembly must be faster". Times change with the computer and with what else is running, so a test like that would fail on some days for no reason. We test the answers, and we measure the times.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/06-in-a-page/labs/webassembly) beside this lesson.

## When to use WebAssembly
<!-- bite: 2c56e513-07fa-4529-a4fa-5ca9cc43a931 -->

Choose it when:

1. **the work is long and the calls are few**: pictures, sound, games, big calculations;
2. **the code already exists** in C, C++ or Rust, and you don't want to write it again. That's a good reason even when it isn't faster.

Stay with JavaScript when:

1. **the work is short**: checking a form, adding up a bill;
2. **it's mostly texts, or changing the page.** A module can't touch the page by itself. Every change goes through JavaScript.

By these rules, our bill should have stayed in JavaScript. We used it because it's easy to follow, not because it needed the speed.

## Your project so far
<!-- bite: e1a31c27-0901-4db8-887d-c41789c76aad -->

```text
bill/
├── Cargo.lock        ← the exact versions, written by Cargo
├── Cargo.toml        ← what Cargo should make
├── add.test.mjs      ← checks add.wasm
├── add.wasm          ← the 41 bytes from lesson 1
├── add.wat           ← the same module in words
├── again.wasm        ← made from add.wat, the same bytes
├── bill.mjs          ← calls the bill in Node
├── bill.test.mjs     ← checks bill.wasm
├── bill.wasm         ← made from bill.wat
├── bill.wat          ← total, shares and savings
├── buka.sh           ← builds the Rust module and its glue
├── buka.test.mjs     ← checks the Rust module
├── glue/             ← written by wasm-bindgen, never by hand
│   ├── buka.d.ts          ← for TypeScript
│   ├── buka.js            ← the glue
│   ├── buka_bg.wasm       ← the module from Rust
│   └── buka_bg.wasm.d.ts  ← for TypeScript
├── greet.mjs         ← calls Rust from Node
├── grow.mjs          ← shows what growing does to a view
├── index.html        ← the page, now with Rust behind it
├── inside.mjs        ← does the glue's job by hand, once
├── make.mjs          ← the bytes you typed in lesson 1
├── measure.mjs       ← runs the race in Node
├── order.c           ← the order in C
├── order.mjs         ← the glue for the C module
├── order.sh          ← turns order.c into order.wasm
├── order.test.mjs    ← checks the order
├── order.wasm        ← made from order.c
├── plain.mjs         ← the three jobs in JavaScript
├── print.mjs         ← prints a receipt in Node
├── race.c            ← the three jobs in C
├── race.html         ← the race page
├── race.mjs          ← the races, and the stopwatch
├── race.sh           ← turns race.c into race.wasm
├── race.test.mjs     ← checks that both sides agree
├── race.wasm         ← made from race.c
├── receipt.mjs       ← the glue for the receipt
├── receipt.test.mjs  ← checks the receipt
├── receipt.wasm      ← made from receipt.wat
├── receipt.wat       ← a memory, sum and capitals
├── run.mjs           ← calls add in Node
├── sell.mjs          ← prints an order in Node
├── serve.mjs         ← gives the files to the browser, also from glue/
├── src/
│   └── lib.rs        ← the order in Rust
└── target/           ← Cargo's own work, safe to delete
```

## Check your understanding
<!-- bite: fa9a1fe5-1f6b-4d76-91fd-f3eae00d52bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="d563d521" -->
   A page calls a tiny WebAssembly function once for each of 5 million dots, and it's slower than JavaScript was. What should you try first?

   - [ ] A faster server
   - [x] One call that works through all the dots
   - [ ] Loading the module again before each call

   <details><summary>Answer</summary>

   Put the loop inside the module. Then you cross the border once, not 5 million times.

   </details>

2. <!-- q: mcq id="1fb3e916" -->
   Why do we take the median of 11 rounds, and not the average?

   - [ ] The median is always smaller
   - [x] One unlucky round hardly changes it
   - [ ] The clock can only measure a median

   <details><summary>Answer</summary>

   If another program gets in the way once, that round is far too long. It pulls the average up, but the middle time stays about the same.

   </details>

3. <!-- q: gap id="4ee3b0aa" answers="benchmark" -->
   A test that measures how long a program takes to do a fixed job is called a ___.

   <details><summary>Answer</summary>

   A **benchmark**. Both runners must do the same job, or the times mean nothing.

   </details>

4. <!-- q: open id="4385f10b" -->
   A friend says: "I moved my form check to Rust, because WebAssembly is faster." The form has five short texts. What do you tell them?

   <details><summary>Answer</summary>

   Model answer: the work is tiny, and each text must first be turned into bytes and copied into the module's memory. That can take longer than the check itself. Measure both. Most likely, plain JavaScript is as fast or faster, and the page has less to download.

   </details>

## Check your understanding: worked problems
<!-- bite: fb8d3992-eae5-492a-8e9d-f33207d8c5b6 -->

1. <!-- q: exact id="a375cc78" answer="20" accept="20 ns|20ns" -->
   A page makes 5,000,000 calls into a module, and they take 100 ms together. How many nanoseconds does one call take? (1 ms is 1,000,000 ns.)

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{time for one call} &= \frac{\text{milliseconds} \times 1{,}000{,}000}{\text{calls}} &&\text{put the values in} \\
   \text{time for one call} &= \frac{100 \times 1{,}000{,}000}{5{,}000{,}000} &&\text{multiply} \\
   \text{time for one call} &= \frac{100{,}000{,}000}{5{,}000{,}000} &&\text{divide} \\
   \text{time for one call} &= 20\ \text{ns}
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="4bd6a998" answer="12" accept="12 ms|12ms" -->
   Five rounds took 12, 11, 95, 14 and 10 ms. What is the median, in ms?

   <details><summary>Answer</summary>

   In order: 10, 11, 12, 14, 95. The one in the middle is the third, 12 ms.

   </details>

3. <!-- q: exact id="e9ab2913" answer="110" accept="110 ms|110ms" -->
   A click takes 200 ms. A calculation is 120 ms of that, and the rest is 80 ms. You move the calculation to a module that does it 4 times as fast. How many milliseconds does a click take now?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{new time} &= \text{the rest} + \frac{\text{the job}}{\text{times as fast}} &&\text{put the values in} \\
   \text{new time} &= 80 + \frac{120}{4} &&\text{divide} \\
   \text{new time} &= 80 + 30 &&\text{add} \\
   \text{new time} &= 110\ \text{ms}
   \end{aligned}
   $$

   </details>

## Flashcards
<!-- bite: 3dc40b04-84bb-41b3-a88f-6dc3cf3fdde5 -->

1. <!-- card: id="2f2ca8c4" --> What is a benchmark?

   <details><summary>Answer</summary>

   A test that measures how long a program takes to do a fixed job, so that it can be compared with another program doing the same job.

   </details>

2. <!-- card: id="9d6d95b9" --> When does WebAssembly usually beat JavaScript?

   <details><summary>Answer</summary>

   When there are few calls and each one does a lot of work with numbers.

   </details>

3. <!-- card: id="cfdf38a0" --> Why can a short text be slower through WebAssembly?

   <details><summary>Answer</summary>

   It must be turned into bytes and written into the module's memory first.

   </details>

4. <!-- card: id="231adc49" --> What is the median?

   <details><summary>Answer</summary>

   The middle value, once the values are in order.

   </details>

5. <!-- card: id="40c3c37c" --> Which three things does a page do to load a module well?

   <details><summary>Answer</summary>

   It shows that it's loading, it says so when loading fails, and it loads the module once.

   </details>

## Practice — independent task
<!-- bite: d15171c0-08cc-45a0-845a-e4765a7ddd47 -->

Add a fourth race: a **stamp** for an order, one big number made from all its letters. Change one letter, and the stamp is completely different.

1. Start with the number 14695981039346656037.
2. For each letter, mix its code into the number with `^`, in C and in JavaScript. This is called **XOR**. It compares two numbers bit by bit, and gives 1 where the bits are different and 0 where they're the same. So `5 ^ 1` is 4, because `101` and `001` differ only in the first bit.
3. Then multiply by 1099511628211, and keep only the lowest 64 bits.

In C, use `unsigned long long`, which keeps 64 bits by itself. In JavaScript these numbers are too big for a normal number. Use `BigInt`, and `& 0xffffffffffffffffn` after multiplying.

The module gives you a `BigInt` that may be negative. `BigInt.asUintN(64, answer)` puts that right.

**Done when** both sides give 12638187200555641996 for the order `a`, and your race makes the stamp of our order 10,000 times on each side. Guess the winner before you run it.

<details><summary>What we measured</summary>

In Node, JavaScript took 18.4 ms and WebAssembly 1.2 ms. The text still has to cross the border, but `BigInt` is so slow that it doesn't matter.

</details>

## Before moving on
<!-- bite: 8f485ce5-b44c-49aa-9dd5-0b199bcfead7 -->

You're ready when you can look at a job and guess who will win, and say how you'd check your guess.

**Next:** [[languages/17-webassembly/07-outside-the-browser/index|Outside the Browser]]. A module doesn't need a page, or even JavaScript. Next we run one on its own, and see what it isn't allowed to touch.

## Related
<!-- bite: ee321f4f-159b-4693-96e1-00951999f122 -->

- [[languages/17-webassembly/04-a-module-from-c/index|A Module from C]]: the compiler, its flags and its addresses.
- [[languages/17-webassembly/05-a-module-from-rust/index|A Module from Rust]]: what the glue does with every text.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: e1ecdcb0-14e8-4fa0-8c43-dce71ef5a8e3 -->

**Level:** Intermediate. Lesson 6 of 8 on WebAssembly. **Checked** on 2026-12-25 with clang 22.1.8, Node 26.15 and Firefox 162 on Linux, on a laptop with an Intel i7-8650U. All times and screenshots are real, but other programs were busy on the laptop, so the times moved from run to run. In four runs in Node and three in Firefox, the winner of each race was always the same. The practice task was written and run in Node. **Not tried:** any other browser, or a phone. **Source:** MDN on [`performance.now()`](https://developer.mozilla.org/en-US/docs/Web/API/Performance/now) and [`WebAssembly.instantiateStreaming()`](https://developer.mozilla.org/en-US/docs/WebAssembly/Reference/JavaScript_interface/instantiateStreaming_static).
