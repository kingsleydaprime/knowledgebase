---
id: 9b3d2e2b-4f14-4a37-bd0e-3096c692f508
---

# Memory

**A module's memory is one long row of bytes that both the module and JavaScript can read and change.**

## Before you start
<!-- bite: 2253b003-3562-487c-9cc4-b7aabf1f6131 -->

You need the `bill` folder and wabt, from [[languages/17-webassembly/02-the-text-format/index|The Text Format]].

After this lesson you will be able to:

- hand a list and a text to a module, and get a text back;
- read a number from four bytes by hand;
- explain two memory mistakes: the loud one and the silent one.

## What memory is
<!-- bite: afc94448-069a-4e94-892f-732f9fc49822 -->

A function in a module takes numbers and gives back numbers. So how do you hand it a name, or a list of forty prices? You don't. You write them down in a place that both sides can reach, and you hand over a number that says where.

> **Linear memory is a contiguous, growable array of bytes that a WebAssembly module can read and write.**

Hold on, it's friendlier than it sounds. **Array of bytes**: a row of boxes, each with a number from 0 to 255. **Contiguous**: with no gaps. **Growable**: you can ask for more. The place of a box, counted from 0, is its **address**.

And that's all there is. No texts, no lists, only boxes. What they mean is up to us.

## Think of it like this
<!-- bite: 0fa4ba93-0c9a-44e5-95ea-62d50a6e6c4d -->

You and a friend share one long street of small lockers, numbered from 0. You put things into lockers 256, 257 and so on, and you send a message: "Start at 256, there are three". The friend opens those, does the work, and sends back an answer.

Nobody owns a locker. If you both use number 16, the second one simply replaces what the first one put there.

Where the picture stops working: you'd see that a locker is full. Memory never says so. An empty box holds 0, and 0 is also a number.

## Where we stopped
<!-- bite: b594deff-ebce-4877-9665-6737d67a3105 -->

`bill` has a module that works out a bill from three numbers, a page for it, and 12 tests. Now we want to print a receipt: a thank you with the customer's name in capitals, and the total of a whole list of prices.

## Step 1: a module with a memory
<!-- bite: 1bd98f56-0d99-4365-b952-7ee69aacc0bf -->

Save this as `receipt.wat`:

```wasm
(module
  (memory (export "memory") 1)
  (data (i32.const 0) "Thank you, ")

  ;; Add up $count numbers. The first one is at address $at.
  (func (export "sum") (param $at i32) (param $count i32) (result i32)
    (local $sum i32)
    block $done
      loop $again
        local.get $count
        i32.eqz
        br_if $done

        local.get $sum
        local.get $at
        i32.load
        i32.add
        local.set $sum

        local.get $at
        i32.const 4
        i32.add
        local.set $at

        local.get $count
        i32.const 1
        i32.sub
        local.set $count
        br $again
      end
    end
    local.get $sum)

  ;; Turn a to z into A to Z, in place, for $count bytes from address $at.
  (func (export "capitals") (param $at i32) (param $count i32)
    (local $byte i32)
    block $done
      loop $again
        local.get $count
        i32.eqz
        br_if $done

        local.get $at
        i32.load8_u
        local.set $byte

        local.get $byte
        i32.const 97   ;; a
        i32.ge_u
        local.get $byte
        i32.const 122  ;; z
        i32.le_u
        i32.and
        if
          local.get $at
          local.get $byte
          i32.const 32
          i32.sub
          i32.store8
        end

        local.get $at
        i32.const 1
        i32.add
        local.set $at

        local.get $count
        i32.const 1
        i32.sub
        local.set $count
        br $again
      end
    end))
```

```bash
wat2wasm receipt.wat
```

Three things are new. `(memory (export "memory") 1)` asks for one **page** of memory, and lets JavaScript use it. A page is 65,536 bytes. `data` puts a text there before anything runs. And `sum` doesn't get a list. It gets an address and a count.

## Step 1: how the loops end
<!-- bite: 42132c06-e06a-4f36-b604-d1af8801ced4 -->

These loops may have nothing to do, if the list is empty. So the question comes first, and the jump out needs a `block`:

![br_if done jumps down past the end of the block. br again jumps up to the word loop](../images/wasm3-loop.svg)

This is the one rule to remember. A jump to a **loop** goes to its start. A jump to a **block** goes to its end.

`br` jumps always. `br_if` jumps only if it takes a number that isn't 0.

## Step 1: reading and writing bytes
<!-- bite: 3413c952-ec0d-4769-b76d-96f11488af02 -->

Four instructions touch the memory here. Each takes an address from the stack:

1. **`i32.load`** reads 4 bytes and makes one number of them.
2. **`i32.load8_u`** reads 1 byte.
3. **`i32.store8`** takes an address and a value, and writes 1 byte.
4. **`data`** isn't an instruction. It fills in bytes when the module starts.

A price is an i32, so it takes 4 bytes. That's why `sum` adds 4 to `$at` each time round, and `capitals` adds only 1.

In `capitals`, a small letter is a byte from 97 (`a`) to 122 (`z`). Its capital is always 32 lower. `i32.and` leaves 1 only if both answers were 1.

## How a number sits in four bytes
<!-- bite: b786ebf9-9ce9-4bc3-9498-a8f7f2dcc3f6 -->

A byte stops at 255, so 1500 needs more than one. WebAssembly puts the **smallest** part first. This order is called **little-endian**.

$$
\text{number} = b_0 + b_1 \times 256 + b_2 \times 65{,}536 + b_3 \times 16{,}777{,}216
$$

$b_0$ is the first byte, at the lowest address, and $b_3$ is the last. Each place is worth 256 times the one before it, as each place in 1500 is worth 10 times the one to its right.

## Worked example 1: dc 05 00 00
<!-- bite: d55c14fc-a8d1-42f6-9f8e-c3256f80fb76 -->

First turn the hex into plain numbers. `dc` is 13 × 16 + 12 = 220, and `05` is 5. The last two bytes are 0, so they add nothing.

$$
\begin{aligned}
\text{number} &= b_0 + b_1 \times 256 &&\text{put the values in} \\
\text{number} &= 220 + 5 \times 256 &&\text{multiply} \\
\text{number} &= 220 + 1280 &&\text{add} \\
\text{number} &= 1500
\end{aligned}
$$

![The number 1500 in four bytes: dc is 220 ones, 05 is 5 times 256, and the last two are 00](../images/wasm3-1500.svg)

## Worked example 2: 20 03 00 00
<!-- bite: a643bf17-cb03-47c6-a686-61c530c2cb4c -->

`20` is 2 × 16 + 0 = 32, and `03` is 3.

$$
\begin{aligned}
\text{number} &= b_0 + b_1 \times 256 &&\text{put the values in} \\
\text{number} &= 32 + 3 \times 256 &&\text{multiply} \\
\text{number} &= 32 + 768 &&\text{add} \\
\text{number} &= 800
\end{aligned}
$$

![The number 800 in four bytes: 20 is 32 ones, 03 is 3 times 256, and the last two are 00](../images/wasm3-800.svg)

## Worked example 3: three bytes in use
<!-- bite: 87fd5213-6a5b-4e46-bcf7-dc681ece6ffe -->

What number is `70 11 01 00`? `70` is 7 × 16 + 0 = 112, `11` is 1 × 16 + 1 = 17, and `01` is 1.

$$
\begin{aligned}
\text{number} &= b_0 + b_1 \times 256 + b_2 \times 65{,}536 &&\text{put the values in} \\
\text{number} &= 112 + 17 \times 256 + 1 \times 65{,}536 &&\text{multiply 17 by 256} \\
\text{number} &= 112 + 4352 + 1 \times 65{,}536 &&\text{multiply 1 by 65,536} \\
\text{number} &= 112 + 4352 + 65{,}536 &&\text{add the first two} \\
\text{number} &= 4464 + 65{,}536 &&\text{add} \\
\text{number} &= 70{,}000
\end{aligned}
$$

![The number 70,000 in four bytes: 70 is 112 ones, 11 is 17 times 256, 01 is one 65,536, and the last is 00](../images/wasm3-70000.svg)

## Step 2: the glue
<!-- bite: 65ad650f-cd3a-4485-a601-6f9b3a6c6983 -->

The module can't read a JavaScript text, and JavaScript can't call `sum` with a list. The code between them is called **glue**. Save this as `receipt.mjs`:

```js
// Where things go in the module's memory. Nobody checks this for us.
const NAME = 11;     // right after "Thank you, ", which is 11 bytes long
const PRICES = 256;  // a multiple of 4, with room for a long name before it

export function makeReceipt({ memory, sum, capitals }) {
  function receipt(name, prices) {
    const letters = new TextEncoder().encode(name);
    if (NAME + letters.length > PRICES) throw new RangeError("this name is too long");

    new Int32Array(memory.buffer, PRICES, prices.length).set(prices);
    new Uint8Array(memory.buffer, NAME, letters.length).set(letters);
    capitals(NAME, letters.length);

    const text = new Uint8Array(memory.buffer, 0, NAME + letters.length);
    return { thanks: new TextDecoder().decode(text), total: sum(PRICES, prices.length) };
  }

  // Eight bytes of memory, for people to look at.
  function look(at) {
    const bytes = [...new Uint8Array(memory.buffer, at, 8)];
    const pairs = bytes.map((byte) => byte.toString(16).padStart(2, "0"));
    return `${String(at).padStart(3)}: ${pairs.join(" ")}`;
  }

  return { receipt, look };
}
```

`memory.buffer` is the row of bytes. `Uint8Array` looks at it as single bytes, and `Int32Array` as groups of four. Neither copies anything. They are two pairs of glasses for the same boxes. An `Int32Array` must start at a multiple of 4. At 11 it says `RangeError: start offset of Int32Array should be a multiple of 4`.

`TextEncoder` turns a text into bytes, and `TextDecoder` turns bytes back into a text. One letter isn't always one byte: `ẹba` has 3 letters and 5 bytes. So we count `letters.length` after encoding, never `name.length`.

## Step 3: run it and look inside
<!-- bite: d2c83552-6c28-4af2-8be0-b0e5580beb59 -->

Save this as `print.mjs`, and run it with `node print.mjs`:

```js
import { readFileSync } from "node:fs";
import { makeReceipt } from "./receipt.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("receipt.wasm"));
const { receipt, look } = makeReceipt(instance.exports);

console.log(receipt("Adunni", [1500, 800, 500]));
console.log(look(0));
console.log(look(8));
console.log(look(256));
```

```text
{ thanks: 'Thank you, ADUNNI', total: 2800 }
  0: 54 68 61 6e 6b 20 79 6f
  8: 75 2c 20 41 44 55 4e 4e
256: dc 05 00 00 20 03 00 00
```

There are your two numbers from the worked examples, 1500 and 800, at address 256. This is the whole plan of the memory:

![Memory: Thank you, in bytes 0 to 10, the name in capitals in bytes 11 to 16, and from 256 the numbers 1500, 800 and 500 with four bytes each](../images/wasm3-memory.svg)

## Step 4: the page
<!-- bite: d046ad0d-93cf-4fa0-9305-a7b2722cc82d -->

Put this in `index.html`, in place of the old page:

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>The bill</title>
<style>
  body { font: 20px system-ui, sans-serif; margin: 20px; max-width: 380px; }
  label, output { display: block; margin: 12px 0; }
  input { font: inherit; width: 7em; float: right; }
  button { font: inherit; padding: 6px 20px; }
  output { font-size: 26px; font-weight: bold; }
  pre { font-size: 18px; }
</style>

<h1>The receipt</h1>
<label>Name <input id="name" value="Adunni"></label>
<label>Prices <input id="prices" value="1500 800 500"></label>
<button id="go">Print</button>
<output id="answer"></output>
<pre id="bytes"></pre>

<script type="module">
  import { makeReceipt } from "./receipt.mjs";

  const find = (id) => document.getElementById(id);
  const { instance } = await WebAssembly.instantiateStreaming(fetch("receipt.wasm"));
  const { receipt, look } = makeReceipt(instance.exports);

  find("go").onclick = () => {
    try {
      const prices = find("prices").value.trim().split(/\s+/).map(Number);
      const { thanks, total } = receipt(find("name").value, prices);
      find("answer").textContent = `${thanks}: ₦${total}`;
      find("bytes").textContent = [0, 8, 16, 256, 264].map(look).join("\n");
    } catch (problem) {
      find("answer").textContent = problem;
    }
  };
</script>
</html>
```

Run `node serve.mjs`, open its address, and press **Print**. The page shows the bytes too:

![The page The receipt in Firefox: name Adunni, prices 1500 800 500. It says Thank you, the name in capitals, and ₦2800, with five rows of bytes under it](../images/wasm3-page.png)

## Step 5: two things in one place
<!-- bite: 5f6a1f3d-7ba1-4efe-9e81-2aad49ff6542 -->

In `receipt.mjs`, change `PRICES = 256` to `PRICES = 16`, and reload. Our own check catches it: `RangeError: this name is too long`. Good. Now delete that line, the one with `if (NAME`, and reload again:

![The page with the same name and prices, but the total is ₦2653. In the row of address 16 the first byte is 49, and the row of 256 is empty](../images/wasm3-wrong-bill.png)

₦2653. No error, no red line, just a wrong bill.

The name fills addresses 11 to 16, and the prices now start at 16. So the `I` of `ADUNNI`, byte `49`, landed on the `dc` of 1500. `49 05 00 00` is 1353, which is 147 less. And 2800 − 147 = 2653.

This is the silent mistake. The module can't know that those boxes were taken. Put both lines back.

## Step 6: past the end
<!-- bite: b22dd754-5966-450c-b9de-3beea0293835 -->

Now change `sum(PRICES, prices.length)` to `sum(PRICES, 20000)`, and reload:

![The page with the same name and prices. The answer line says RuntimeError: index out of bounds](../images/wasm3-trap.png)

This is the loud mistake. 20,000 numbers need 80,000 bytes, and there are only 65,536. Reading past the end is a trap. Node's words are `RuntimeError: memory access out of bounds`.

It's also what keeps your browser safe. A module can only touch its own memory. It has no address for the rest of your computer.

## Step 7: more memory, and a surprise
<!-- bite: 3dfe1f7b-4099-4978-86d9-88c043f6abf5 -->

A module can ask for more pages. Save this as `grow.mjs`, and run it with `node grow.mjs`:

```js
const memory = new WebAssembly.Memory({ initial: 1 });
const old = new Uint8Array(memory.buffer);
console.log("one page: ", old.length);

memory.grow(1);
console.log("old view: ", old.length);
console.log("new view: ", new Uint8Array(memory.buffer).length);
```

```text
one page:  65536
old view:  0
new view:  131072
```

After growing, the old `Uint8Array` has length **0**. The bytes are still there, but in a new buffer. That's why `receipt.mjs` makes a new view each time, and never keeps one.

## Step 8: test it
<!-- bite: 9984e877-1f81-4f0f-848c-986d3cb78f97 -->

Save this as `receipt.test.mjs`:

```js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { makeReceipt } from "./receipt.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("receipt.wasm"));
const { receipt } = makeReceipt(instance.exports);
const { memory, sum } = instance.exports;

test("a name and three prices", () => {
  assert.deepEqual(receipt("Adunni", [1500, 800, 500]), { thanks: "Thank you, ADUNNI", total: 2800 });
});
test("a shorter name leaves nothing of the longer one", () => {
  assert.equal(receipt("Bo", [100]).thanks, "Thank you, BO");
});
test("no prices make 0", () => assert.equal(receipt("Bo", []).total, 0));
test("only a to z change", () => assert.equal(receipt("`az{ ẹba", [1]).thanks, "Thank you, `AZ{ ẹBA"));
test("the longest name that fits doesn't touch the prices", () => {
  assert.equal(receipt("a".repeat(245), [1500, 800]).total, 2300);
  assert.throws(() => receipt("a".repeat(246), [1]), RangeError);
});
test("the last four bytes may be read, one step further may not", () => {
  assert.equal(memory.buffer.byteLength, 65536);
  assert.equal(sum(65532, 1), 0);
  assert.throws(() => sum(65533, 1), WebAssembly.RuntimeError);
});
```

With the tests of the last two lessons, `node --test` should say `pass 18`.

We broke the two files in 13 ways, one at a time. Two got past the tests. One was a `z` that stayed small, so the test now has an `a`, a `z` and the signs just outside them. The other, `i32.load8_s` in place of `i32.load8_u`, gives the same receipts, so there was nothing to notice.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/03-memory/labs/webassembly) beside this lesson.

## Your project so far
<!-- bite: ddf17a7e-5408-4b7c-a340-abd7335a45a6 -->

```text
bill/
├── add.test.mjs      ← checks add.wasm
├── add.wasm          ← the 41 bytes from lesson 1
├── add.wat           ← the same module in words
├── again.wasm        ← made from add.wat, the same bytes
├── bill.mjs          ← calls the bill in Node
├── bill.test.mjs     ← checks bill.wasm
├── bill.wasm         ← made from bill.wat
├── bill.wat          ← total, shares and savings
├── grow.mjs          ← shows what growing does to a view
├── index.html        ← the page, now for the receipt
├── make.mjs          ← the bytes you typed in lesson 1
├── print.mjs         ← prints a receipt in Node
├── receipt.mjs       ← the glue: where things go in memory
├── receipt.test.mjs  ← checks the receipt
├── receipt.wasm      ← made from receipt.wat
├── receipt.wat       ← a memory, sum and capitals
├── run.mjs           ← calls add in Node
└── serve.mjs         ← gives the files to the browser
```

## Check your understanding
<!-- bite: 8c222787-dbce-4044-95fe-b6b92c681568 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8054bc75" -->
   A module's function should add up a list of prices that JavaScript has. What does JavaScript hand over in the call?

   - [ ] The list itself
   - [x] An address and a count, after writing the prices into the memory
   - [ ] The name of the list

   <details><summary>Answer</summary>

   A call like this can only carry numbers. The prices go into the memory first.

   </details>

2. <!-- q: gap id="ce70cded" answers="end;start|top|beginning" -->
   In WebAssembly, a jump to a block goes to its ___, and a jump to a loop goes to its ___.

   <details><summary>Answer</summary>

   To the **end** of a block, and to the **start** of a loop.

   </details>

3. <!-- q: mcq id="023317c3" -->
   A name is written over the first price in a module's memory. Both are far from the end of the memory. What do you see?

   - [ ] A trap
   - [ ] The module is refused
   - [x] A wrong total, and no error

   <details><summary>Answer</summary>

   To the module they are all just bytes. Only going past the end is a trap.

   </details>

4. <!-- q: open id="9cf3bccb" -->
   Your code makes one `Uint8Array` of a module's memory at the start, and uses it all day. It works, until one day every text comes out empty. What happened, and what's the cure?

   <details><summary>Answer</summary>

   Model answer: the memory grew. That gives it a new buffer, and the old view now has length 0. Make a new view from `memory.buffer` each time you need one.

   </details>

## Check your understanding: worked problems
<!-- bite: 48eae0f8-dbfc-4606-b6c6-3dd8dedac16e -->

1. <!-- q: exact id="2b05c061" answer="300" -->
   Four bytes in a module's memory are `2c 01 00 00`. The smallest part comes first. Which number is it? (`c` is 12.)

   <details><summary>Answer</summary>

   `2c` is 2 × 16 + 12 = 44, and `01` is 1.

   $$
   \begin{aligned}
   \text{number} &= b_0 + b_1 \times 256 &&\text{put the values in} \\
   \text{number} &= 44 + 1 \times 256 &&\text{multiply} \\
   \text{number} &= 44 + 256 &&\text{add} \\
   \text{number} &= 300
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="78956b4f" answer="272" -->
   A list of i32 numbers starts at address 256. At which address does its **fifth** number start?

   <details><summary>Answer</summary>

   Four numbers come before it, with 4 bytes each.

   $$
   \begin{aligned}
   \text{address} &= \text{start} + \text{numbers before it} \times 4 &&\text{put the values in} \\
   \text{address} &= 256 + 4 \times 4 &&\text{multiply} \\
   \text{address} &= 256 + 16 &&\text{add} \\
   \text{address} &= 272
   \end{aligned}
   $$

   </details>

3. <!-- q: exact id="c9efa268" answer="16384" accept="16,384" -->
   One page of memory has 65,536 bytes. How many i32 numbers fit in it?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{count} &= \frac{\text{bytes}}{4} &&\text{put the value in} \\
   \text{count} &= \frac{65{,}536}{4} &&\text{divide} \\
   \text{count} &= 16{,}384
   \end{aligned}
   $$

   </details>

## Flashcards
<!-- bite: f97aaafc-fd96-439d-b8b5-c112e71b2f3b -->

1. <!-- card: id="7ed3bddc" --> What is linear memory?

   <details><summary>Answer</summary>

   A contiguous, growable array of bytes that a WebAssembly module can read and write.

   </details>

2. <!-- card: id="5d4c276c" --> How big is one page of WebAssembly memory?

   <details><summary>Answer</summary>

   65,536 bytes.

   </details>

3. <!-- card: id="fbd2381e" --> What does little-endian mean?

   <details><summary>Answer</summary>

   The smallest part of a number comes first, at the lowest address.

   </details>

4. <!-- card: id="febe6b8b" --> What is glue code?

   <details><summary>Answer</summary>

   The code between a module and JavaScript, which writes texts and lists into the memory and reads them back.

   </details>

5. <!-- card: id="bbe216bd" --> What happens when a module reads past the end of its memory?

   <details><summary>Answer</summary>

   A trap. JavaScript gets a `RuntimeError`.

   </details>

## Practice — independent task
<!-- bite: dfb27d08-6acc-4456-80c8-684b0cc4bc69 -->

Add a function `biggest` to `receipt.wat`. It takes an address and a count, like `sum`, and gives back the largest number of the list. For an empty list, give 0.

1. Write three tests first: `1500 800 500` gives 1500, `500 800 1500` gives 1500, and an empty list gives 0.
2. Copy `sum`, and change what happens to each number. You need a second local to hold the number you just read.
3. Show it on the page, as "dearest plate".

**Done when** all your tests pass, and the page shows 1500 for the prices `500 800 1500`.

## Before moving on
<!-- bite: 93d4ad8f-3f27-403e-b90a-406f561f3cf0 -->

You're ready when you can say what is at address 0, 11 and 256 of our module, and who decided that. (We did. Nobody else.)

**Next:** [[languages/17-webassembly/04-a-module-from-c/index|A Module from C]]. You've now placed every byte by hand and seen how easily two of them meet. A compiler does that work for you, so next we write C, and look at what comes out.

## Related
<!-- bite: 29251472-de76-4d54-86fe-77e1fcfd853a -->

- [[assembly/07-memory-sram-and-pointers|Memory, SRAM and Pointers]]: addresses on a real chip.
- [[languages/17-webassembly/02-the-text-format/index|The Text Format]]: the stack, `if` and loops.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: 34523db0-88d4-4b03-ac8e-92b390c5f4d7 -->

**Level:** Intermediate. Lesson 3 of 8 on WebAssembly. **Checked** on 2026-12-25 with wabt 1.0.39, Node 26.15 and Firefox 162 on Linux. All output and screenshots are real, and the practice function was written and run in Node. **Not tried:** any other browser. **Sources:** the [WebAssembly specification](https://webassembly.github.io/spec/core/) and [MDN's page on WebAssembly memory](https://developer.mozilla.org/en-US/docs/WebAssembly/Reference/JavaScript_interface/Memory).
