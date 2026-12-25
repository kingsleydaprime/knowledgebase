---
id: 99b973bb-cbe2-4460-9cfc-e352f740a681
---

# A Module from C

**A C compiler can write a WebAssembly module for you, and it decides where everything goes in the memory.**

## Before you start
<!-- bite: 8f16143f-ec82-4cda-bf36-42c348b5d839 -->

You need the `bill` folder from [[languages/17-webassembly/03-memory/index|Memory]], and a little [[languages/04-c/index|C]]: functions, arrays, structs and pointers.

You also need two programs: **clang**, a C compiler, and **lld**, which joins the pieces into a module. On Fedora:

```bash
sudo dnf install clang lld
```

On Ubuntu or Debian it's `sudo apt install clang lld`. Check with `clang --version`. We used 22.1.8.

After this lesson you will be able to:

- turn a C file into a module, and call it from a page;
- work out where any field of a C list sits in the memory;
- cure the two mistakes everybody meets: a forgotten gap, and a missing function.

## What a compiler does here
<!-- bite: 89a69d51-336c-4ece-b244-1a2d500d910b -->

You wrote `receipt.wat` one instruction at a time, and you chose every address yourself. For a bigger program, nobody has that patience. So we write C, and let a program do the rest.

> **A compiler is a program that translates source code into another form, such as machine instructions or WebAssembly.**

Yh, "source code", big words. It only means the text you type. The compiler reads your C, and writes the same kind of `.wasm` file that you made by hand.

It also picks the addresses. That's less work for us, but it brings a new question. If the compiler chose the places, how does JavaScript know where to write?

## Think of it like this
<!-- bite: 1d92976b-5c96-4d5a-b9e4-a6a3f372da7b -->

You bring twenty guests to a big party. The usher seats them. You don't choose the chairs, so when you want to send food to your aunty, you ask the usher: "Which seat?"

The compiler is the usher. It never seats two people on one chair, which is just what went wrong in the last lesson. And it tells you the seat when you ask.

Where the picture stops working: an usher would stop you from putting food on the wrong table. Here, once you know the address, nobody watches what you write there.

## Where we stopped
<!-- bite: 009f460c-6df5-4cc4-ae9a-b32844d1db25 -->

`bill` has a receipt with a name and a list of prices, written by hand, and 18 tests. But people buy two plates of one thing. So now an order has lines such as `2x1500`: two plates, ₦1500 each.

## Step 1: the C file
<!-- bite: 3b83655b-3934-45f8-ba4e-3d30f255fc3b -->

Save this as `order.c`:

```c
// One line of the order: how many plates, and what one plate costs.
struct plate {
  unsigned char count;
  int price;
};

// We say how big these are. The compiler picks their addresses.
char thanks[64] = "Thank you, ";
struct plate plates[20];

// What the first `lines` lines of the order cost together.
int total(int lines) {
  int sum = 0;
  for (int i = 0; i < lines; i++) {
    sum += plates[i].count * plates[i].price;
  }
  return sum;
}

// Turn a to z into A to Z, in place, for `count` bytes.
void capitals(char *at, int count) {
  for (int i = 0; i < count; i++) {
    if (at[i] >= 'a' && at[i] <= 'z') at[i] -= 32;
  }
}
```

There's no `main` and no `printf`. It's only data and two functions, because JavaScript is the one calling.

A `struct` keeps things together that belong together. Here it's a count and a price. `plates` has room for 20 of them.

`at[i] -= 32` is the same step from small to capital letter that you wrote by hand in `receipt.wat`.

## Step 2: compile it
<!-- bite: abb48e4d-37b8-4fe1-881d-2e8f5e8e2d6b -->

The command is long, so keep it in a file. Save this as `order.sh`:

```bash
clang --target=wasm32 -nostdlib -Os -fvisibility=default \
  -Wl,--no-entry -Wl,--export-dynamic -Wl,--strip-all \
  -o order.wasm order.c
```

Run it with `sh order.sh`. No message means it worked. This is what each part says:

1. **`--target=wasm32`**: make WebAssembly with 32-bit addresses, not a program for this laptop.
2. **`-nostdlib`**: don't look for C's standard library. There is none here.
3. **`-Os`**: make it small.
4. **`-fvisibility=default`** and **`--export-dynamic`**: let JavaScript see our functions and our data.
5. **`--no-entry`**: there's no `main`, and that's fine.
6. **`--strip-all`**: leave out the names and notes that only people read.

`-Wl,` in front of a word means "pass this on to the linker", which is lld.

## Step 3: look at what came out
<!-- bite: 549ff7b6-4ea0-49b8-b36a-c684af9ee912 -->

`order.wasm` has 334 bytes. Your `receipt.wasm` had 192, with an easier `sum`. Let's read what the compiler wrote:

```bash
wasm-objdump -d order.wasm
```

This is the middle of `total`. We cut off the addresses on the left:

```text
i32.const 65600
local.set 2
loop
  local.get 2
  i32.const 4
  i32.add
  i32.load 2 0
  local.get 2
  i32.load8_u 0 0
  i32.mul
  local.get 1
  i32.add
  local.set 1
  local.get 2
  i32.const 8
  i32.add
  local.set 2
```

You can read this! It loads four bytes for the price, and one byte for the count. It multiplies them, and adds the answer to the sum in local 1.

Two things look odd. The list starts at 65600, and each time round the address grows by 8. But a count is 1 byte and a price is 4. That makes 5, not 8.

## Step 3: where things went
<!-- bite: bae5bd14-ea09-4ec2-b102-c717d3659df5 -->

First the 65600. This is the whole memory of the module:

![The memory from the top: the stack from address 0, thanks from 65536 with 64 bytes, plates from 65600 with 160 bytes, and nothing yet from 65760](../images/wasm4-places.svg)

C keeps the first page for its own **stack**, where it puts local variables that need an address. Ours need none, so that page stays empty. (It's not the stack of numbers from [[languages/17-webassembly/02-the-text-format/index|lesson 2]]. Same name, another thing.)

After it come our two arrays, one behind the other: 65536 + 64 = 65600.

Don't learn these numbers by heart. Another version of clang may choose others. That's why we'll ask.

## How a struct sits in memory
<!-- bite: 3568d18e-e1cf-439e-bc24-0587b8364613 -->

Now the 8. An `int` has 4 bytes, and C puts it at an address that's a multiple of 4. If the count is at byte 0, the price can't start at byte 1. It has to wait until byte 4:

![One struct plate in eight bytes: the count 2 in byte 0, a gap in bytes 1 to 3, and the price 1500 in bytes 4 to 7](../images/wasm4-gap.svg)

The three empty bytes between are called **padding**. The compiler adds them, and doesn't tell you.

A `short` has 2 bytes, so it starts at a multiple of 2. A `char` can go anywhere. The size of the whole struct is a multiple of its biggest field, so that the next one also starts well.

To find a field, jump over the structs before it, and then step inside:

$$
\text{address} = \text{start} + \text{place} \times \text{size} + \text{inside}
$$

"Place" counts from 0, and "inside" is where the field starts in its struct.

## Worked example 1: the third price
<!-- bite: c9391a59-7548-4c56-98bb-8890c980a9b2 -->

Where is the price of the **third** line? Its place is 2. The list starts at 65600, a plate takes 8 bytes, and the price starts at 4.

$$
\begin{aligned}
\text{address} &= \text{start} + \text{place} \times \text{size} + \text{inside} &&\text{put the values in} \\
\text{address} &= 65600 + 2 \times 8 + 4 &&\text{multiply} \\
\text{address} &= 65600 + 16 + 4 &&\text{add the first two} \\
\text{address} &= 65616 + 4 &&\text{add} \\
\text{address} &= 65620
\end{aligned}
$$

![From 65600 a jump of 2 times 8 leads to 65616, and 4 more bytes lead to 65620, its price](../images/wasm4-address-1.svg)

## Worked example 2: the last count
<!-- bite: 0cc8a928-abc0-4e59-a483-184a8aaa5238 -->

Where is the count of the **last** of the 20 lines? Its place is 19, and the count starts at 0.

$$
\begin{aligned}
\text{address} &= \text{start} + \text{place} \times \text{size} + \text{inside} &&\text{put the values in} \\
\text{address} &= 65600 + 19 \times 8 + 0 &&\text{multiply} \\
\text{address} &= 65600 + 152 + 0 &&\text{add the first two} \\
\text{address} &= 65752 + 0 &&\text{add} \\
\text{address} &= 65752
\end{aligned}
$$

![From 65600 a jump of 19 times 8 leads to 65752, and 0 more bytes lead to 65752, its count](../images/wasm4-address-2.svg)

## Worked example 3: another struct
<!-- bite: e72b8dfe-fc87-4a74-af18-a212b48550b2 -->

A list of drinks starts at address 1024. Where is the price at place 5?

```c
struct drink {
  unsigned char count;
  short price;
};
```

A `short` starts at a multiple of 2, so after the count there is 1 empty byte, and the price starts at 2. The struct takes 2 + 2 = 4 bytes.

$$
\begin{aligned}
\text{address} &= \text{start} + \text{place} \times \text{size} + \text{inside} &&\text{put the values in} \\
\text{address} &= 1024 + 5 \times 4 + 2 &&\text{multiply} \\
\text{address} &= 1024 + 20 + 2 &&\text{add the first two} \\
\text{address} &= 1044 + 2 &&\text{add} \\
\text{address} &= 1046
\end{aligned}
$$

![From 1024 a jump of 5 times 4 leads to 1044, and 2 more bytes lead to 1046, its price](../images/wasm4-address-3.svg)

## Step 4: the glue
<!-- bite: 74e0e257-93f5-4f08-a7a6-64712d7a2bc2 -->

Save this as `order.mjs`:

```js
// These sizes must match order.c. Nobody checks that for us. The addresses we ask for.
const GREETING = 11;  // "Thank you, "
const THANKS = 64;    // char thanks[64]
const LINES = 20;     // struct plate plates[20]
const PLATE = 8;      // one struct plate, with its gap
const PRICE = 4;      // where the price starts inside it

export function makeOrder({ memory, thanks, plates, total, capitals }) {
  function order(name, lines) {
    const letters = new TextEncoder().encode(name);
    if (GREETING + letters.length > THANKS) throw new RangeError("this name is too long");
    if (lines.length > LINES) throw new RangeError("this order has too many lines");

    const bytes = new DataView(memory.buffer);
    lines.forEach(([count, price], i) => {
      const at = plates.value + i * PLATE;
      bytes.setUint8(at, count);
      bytes.setInt32(at + PRICE, price, true);  // true: the smallest part first
    });

    const nameAt = thanks.value + GREETING;
    new Uint8Array(memory.buffer, nameAt, letters.length).set(letters);
    capitals(nameAt, letters.length);

    const text = new Uint8Array(memory.buffer, thanks.value, GREETING + letters.length);
    return { thanks: new TextDecoder().decode(text), total: total(lines.length) };
  }

  // The eight bytes of one line of the order, for people to look at.
  function look(line) {
    const at = plates.value + line * PLATE;
    const bytes = [...new Uint8Array(memory.buffer, at, PLATE)];
    return `${at}: ${bytes.map((byte) => byte.toString(16).padStart(2, "0")).join(" ")}`;
  }

  return { order, look };
}
```

This is how we ask the usher. C's arrays come out as exports, and `plates.value` is the **address** of `plates`, not what's in it.

An `Int32Array` holds only i32 numbers. Our lines mix one byte with four, so we use a **`DataView`**. It writes one value of any size at any address. JavaScript puts the biggest part first unless you say `true`, so don't forget that `true`.

## Step 5: run it
<!-- bite: 5e5cf906-6671-4b07-8ea5-ebed9e821328 -->

Save this as `sell.mjs`, and run it with `node sell.mjs`:

```js
import { readFileSync } from "node:fs";
import { makeOrder } from "./order.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("order.wasm"));
const { order, look } = makeOrder(instance.exports);

console.log("thanks is at", instance.exports.thanks.value);
console.log("plates is at", instance.exports.plates.value);
console.log(order("Adunni", [[2, 1500], [1, 800], [3, 500]]));
console.log([0, 1, 2].map(look).join("\n"));
```

```text
thanks is at 65536
plates is at 65600
{ thanks: 'Thank you, ADUNNI', total: 5300 }
65600: 02 00 00 00 dc 05 00 00
65608: 01 00 00 00 20 03 00 00
65616: 03 00 00 00 f4 01 00 00
```

Check the bill: 2 × 1500 is 3000, 1 × 800 is 800, and 3 × 500 is 1500. Together that's 5300.

And look at the three `00` after each count. There's the gap.

## Step 6: the page
<!-- bite: 5f423b31-7f8f-4dd5-9ba6-b8aa01461db8 -->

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
  input { font: inherit; width: 11em; float: right; }
  button { font: inherit; padding: 6px 20px; }
  output { font-size: 26px; font-weight: bold; }
  pre { font-size: 18px; }
</style>

<h1>The order</h1>
<label>Name <input id="name" value="Adunni"></label>
<label>Plates <input id="plates" value="2x1500 1x800 3x500"></label>
<button id="go">Print</button>
<output id="answer"></output>
<pre id="bytes"></pre>

<script type="module">
  import { makeOrder } from "./order.mjs";

  const find = (id) => document.getElementById(id);
  const loading = WebAssembly.instantiateStreaming(fetch("order.wasm"));
  loading.catch((problem) => { find("answer").textContent = problem; });
  const { instance } = await loading;
  const { order, look } = makeOrder(instance.exports);

  find("go").onclick = () => {
    try {
      const lines = find("plates").value.trim().split(/\s+/).map((line) => line.split("x").map(Number));
      const { thanks, total } = order(find("name").value, lines);
      find("answer").textContent = `${thanks}: ₦${total}`;
      find("bytes").textContent = lines.map((_, i) => look(i)).join("\n");
    } catch (problem) {
      find("answer").textContent = problem;
    }
  };
</script>
</html>
```

Run `node serve.mjs`, open its address, and press **Print**:

![The page The order in Firefox: name Adunni, plates 2x1500 1x800 3x500. It says Thank you, ADUNNI: ₦5300, with three rows of eight bytes under it](../images/wasm4-page.png)

The page doesn't know that it's C behind the button. A module is a module.

## Step 7: forget the gap
<!-- bite: c971c40e-fa03-42cc-b62d-e33436261d0d -->

A count is 1 byte and a price is 4, so surely a plate is 5 bytes? Let's believe that for a moment. In `order.mjs`, write `PLATE = 5` and `PRICE = 1`, and reload:

![The same order, but the bill is ₦104858112. The rows start at 65600, 65605 and 65610, and have five bytes each, with no gap](../images/wasm4-no-gap.png)

Over a hundred million naira, for six plates! And no error.

JavaScript wrote the lines with no gap. C still looks for the price at byte 4, and finds `00 01 20 03` there: the end of one price and the start of the next line. That's 52,429,056, times 2 plates.

So the sizes and gaps in the glue must match the C file. Put 8 and 4 back.

## Step 8: a function that isn't there
<!-- bite: 4f3d74b2-3ca2-4279-b4c6-803a34fcec21 -->

C already has `toupper`, which makes a letter a capital. Why not use it? Above the struct in `order.c`, add the first line here. Then put the second in place of the line with `if`:

```c
int toupper(int letter);

    at[i] = toupper(at[i]);
```

`sh order.sh` now stops. The name of the file in the middle will be different for you:

```text
wasm-ld: error: /tmp/order-a0a67e.o: undefined symbol: toupper
clang: error: linker command failed with exit code 1 (use -v to see invocation)
```

We only promised that `toupper` exists. Its code is in C's standard library, and `-nostdlib` said there is none.

You can tell the linker not to worry. In `order.sh`, write `-Wl,--strip-all -Wl,--allow-undefined`, run it, and reload the page:

![The page with the same order. The answer line says TypeError: second argument must be an object](../images/wasm4-missing.png)

It built, and now the browser refuses. The module has an **import**: a function that it needs from outside. The missing "second argument" is where you hand it over. In `sell.mjs` it looks like this:

```js
const { instance } = await WebAssembly.instantiate(readFileSync("order.wasm"), {
  env: { toupper: (letter) => (letter >= 97 && letter <= 122 ? letter - 32 : letter) },
});
```

Now `node sell.mjs` prints `ADUNNI` again, and C is calling JavaScript. `env` is the name clang gives to "somewhere outside".

Big C programs need far more than one function. For those, people use **Emscripten**, which brings a whole standard library. Now put `order.c`, `order.sh` and `sell.mjs` back as they were, and run `sh order.sh` again.

## Step 9: test it
<!-- bite: 53646e7f-7bc6-4854-b008-558a158a327e -->

Save this as `order.test.mjs`:

```js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { makeOrder } from "./order.mjs";

const { instance } = await WebAssembly.instantiate(readFileSync("order.wasm"));
const { order } = makeOrder(instance.exports);

test("a name and three lines", () => {
  assert.deepEqual(order("Adunni", [[2, 1500], [1, 800], [3, 500]]), { thanks: "Thank you, ADUNNI", total: 5300 });
});
test("no lines make 0", () => assert.equal(order("Bo", []).total, 0));
test("only a to z change", () => assert.equal(order("`az{ ẹba", []).thanks, "Thank you, `AZ{ ẹBA"));
test("255 plates still fit in one byte", () => assert.equal(order("Bo", [[255, 100000]]).total, 25500000));
test("the longest name doesn't touch the plates", () => {
  assert.equal(order("a".repeat(53), [[2, 1500]]).total, 3000);
  assert.throws(() => order("a".repeat(54), []), RangeError);
});
test("twenty lines fit, one more doesn't", () => {
  assert.equal(order("Bo", Array(20).fill([1, 100])).total, 2000);
  assert.throws(() => order("Bo", Array(21).fill([1, 100])), RangeError);
});
```

With the tests of the earlier lessons, `node --test` should say `pass 24`.

We broke the C and the glue in 15 ways, one at a time, and the tests caught 14. The one that got past was `plates[19]` in the C file. The twentieth line then lands behind the array, in memory that nobody uses yet, so the bill is still right. It would go wrong on the day something else is put there.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/04-a-module-from-c/labs/webassembly) beside this lesson.

## Your project so far
<!-- bite: 6ac0124a-2f40-4337-b16f-3c1a8f651565 -->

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
├── index.html        ← the page, now for the order
├── make.mjs          ← the bytes you typed in lesson 1
├── order.c           ← the order in C
├── order.mjs         ← the glue for the C module
├── order.sh          ← turns order.c into order.wasm
├── order.test.mjs    ← checks the order
├── order.wasm        ← made from order.c
├── print.mjs         ← prints a receipt in Node
├── receipt.mjs       ← the glue: where things go in memory
├── receipt.test.mjs  ← checks the receipt
├── receipt.wasm      ← made from receipt.wat
├── receipt.wat       ← a memory, sum and capitals
├── run.mjs           ← calls add in Node
├── sell.mjs          ← prints an order in Node
└── serve.mjs         ← gives the files to the browser
```

## Check your understanding
<!-- bite: e9562790-d1d1-45ec-926b-f0c3c99a6722 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9c9910e4" -->
   A C file has `int scores[10];`, and JavaScript gets it as the export `scores`. What is `scores.value`?

   - [ ] The first score
   - [x] The address where the list starts
   - [ ] A JavaScript array with ten numbers

   <details><summary>Answer</summary>

   C's data comes out as an address. To read the scores, you look in the memory at that address.

   </details>

2. <!-- q: gap id="24ddd465" answers="padding" -->
   The empty bytes that a C compiler puts between the fields of a struct are called ___.

   <details><summary>Answer</summary>

   **Padding.** It lets each field start at an address that suits its size.

   </details>

3. <!-- q: mcq id="91d0c710" -->
   A C module builds with `--allow-undefined`, but the browser won't start it, because `env` is missing. What does the module want?

   - [ ] More memory
   - [ ] A `main` function
   - [x] A function that JavaScript must hand over

   <details><summary>Answer</summary>

   The C code calls a function that nobody wrote. The linker made it an import, and imports come from JavaScript.

   </details>

4. <!-- q: open id="0abe9485" -->
   A friend's page has the address 65600 typed into its JavaScript, because that's where the C array was. What can go wrong, and what should they do?

   <details><summary>Answer</summary>

   Model answer: the compiler chooses the address. After a change in the C file, or with another version of the compiler, the array may be somewhere else, and the page would write over other data with no error. They should ask the module, for example with `plates.value`.

   </details>

## Check your understanding: worked problems
<!-- bite: ea01f286-64d1-40fc-8ac2-3829f2154604 -->

1. <!-- q: exact id="42a5ea14" answer="2092" -->
   A list of `struct plate` (an `unsigned char` count, then an `int` price) starts at address 2048. At which address is the price at **place 5**?

   <details><summary>Answer</summary>

   A plate takes 8 bytes, and the price starts at 4.

   $$
   \begin{aligned}
   \text{address} &= \text{start} + \text{place} \times \text{size} + \text{inside} &&\text{put the values in} \\
   \text{address} &= 2048 + 5 \times 8 + 4 &&\text{multiply} \\
   \text{address} &= 2048 + 40 + 4 &&\text{add the first two} \\
   \text{address} &= 2088 + 4 &&\text{add} \\
   \text{address} &= 2092
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="3ebbf9eb" answer="12" -->
   How many bytes does this struct take, with its padding?

   ```c
   struct pot {
     unsigned char count;
     int price;
     unsigned char spoons;
   };
   ```

   <details><summary>Answer</summary>

   The count is at byte 0. The price must start at a multiple of 4, so it takes bytes 4 to 7. The spoons are at byte 8. That makes 9 bytes. The size must be a multiple of the biggest field, 4, and the next one after 9 is **12**.

   </details>

3. <!-- q: exact id="30b1c999" answer="44" -->
   JavaScript writes 300 into one byte with `setUint8`. A byte starts again at 0 after 255. Which number is in the byte?

   <details><summary>Answer</summary>

   One full round of a byte has 256 values.

   $$
   \begin{aligned}
   \text{byte} &= \text{number} - 256 &&\text{put the value in} \\
   \text{byte} &= 300 - 256 &&\text{subtract} \\
   \text{byte} &= 44
   \end{aligned}
   $$

   </details>

## Flashcards
<!-- bite: 14ab7cd2-5f3e-4562-b9c2-f7f149e5e755 -->

1. <!-- card: id="ca8e2850" --> What is a compiler?

   <details><summary>Answer</summary>

   A program that translates source code into another form, such as machine instructions or WebAssembly.

   </details>

2. <!-- card: id="2a3a734b" --> What is padding in a C struct?

   <details><summary>Answer</summary>

   Empty bytes that the compiler adds, so that each field starts at an address that suits its size.

   </details>

3. <!-- card: id="b36fcaf7" --> What is an import of a WebAssembly module?

   <details><summary>Answer</summary>

   Something the module needs from outside, such as a JavaScript function. You hand it over when the module starts.

   </details>

4. <!-- card: id="73223629" --> What does `-nostdlib` tell clang?

   <details><summary>Answer</summary>

   Don't use C's standard library. So there's no `printf`, `malloc` or `toupper`.

   </details>

5. <!-- card: id="76db2c07" --> How do you find a field in a list of structs?

   <details><summary>Answer</summary>

   Start + place × size + where the field starts inside its struct.

   </details>

## Practice — independent task
<!-- bite: ae826bfc-e0dc-4530-9017-af665514be0b -->

There's a mistake left in our order. Type `300x1500` in the page. It should cost ₦450000, but it says ₦66000, because a count has only one byte.

1. Write a test for 300 plates first, and see it fail.
2. In `order.c`, make the count an `unsigned short`, which has two bytes. Work out on paper where the price starts now, and how big a plate is.
3. Change the one line of `order.mjs` that writes the count. Mind the order of the bytes.

**Done when** all your tests pass, and the page shows ₦450000 for `300x1500`.

## Before moving on
<!-- bite: 4b8ca99c-78f4-47d5-b243-55a3a8a7f587 -->

You're ready when you can explain why a plate takes 8 bytes, and who knows where `plates` starts.

**Next:** [[languages/17-webassembly/05-a-module-from-rust/index|A Module from Rust]]. The compiler placed the bytes, but we still wrote the glue, with five sizes that nobody checks. In Rust, a tool writes the glue too.

## Related
<!-- bite: 3a00f7c1-dab8-482e-9414-9aa009a671cf -->

- [[languages/04-c/index|C]]: structs, pointers and arrays in full.
- [[languages/17-webassembly/03-memory/index|Memory]]: the same job, with every address chosen by hand.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: 2f1b3634-1c8c-49ec-b76d-4ee988017988 -->

**Level:** Intermediate. Lesson 4 of 8 on WebAssembly. **Checked** on 2026-12-25 with clang and lld 22.1.8, wabt 1.0.39, Node 26.15 and Firefox 162 on Linux. All output and screenshots are real, and the practice task was solved and run in Node. **Not tried:** older versions of clang, which may put the data at other addresses, and any other browser. **Sources:** the [WebAssembly page of lld](https://lld.llvm.org/WebAssembly.html) and [MDN's page on `DataView`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/DataView).
