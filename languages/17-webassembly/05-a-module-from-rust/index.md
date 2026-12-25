---
id: a9522de2-83b6-46b5-bc52-170008ab2f84
---

# A Module from Rust

**With Rust, a tool called wasm-bindgen writes the code between your module and JavaScript, so you can pass texts as if they were one language.**

## Before you start
<!-- bite: 98359f85-c57b-46ab-9f67-6d8f731c50ac -->

You need the `bill` folder from [[languages/17-webassembly/04-a-module-from-c/index|A Module from C]], and a little [[languages/03-rust/index|Rust]]: functions, `String` and `&str`, `Option` and `Result`.

You also need two things on top of Rust itself:

```bash
rustup target add wasm32-unknown-unknown
cargo install wasm-bindgen-cli --version 0.2.131
```

The first teaches your compiler to make WebAssembly. The second is the tool of this lesson. Check with `wasm-bindgen --version`.

After this lesson you will be able to:

- pass a text to Rust and get a text back, with no address in your code;
- turn a Rust error into a JavaScript error;
- say what the written glue does for you, and who gives the memory back.

## What wasm-bindgen is
<!-- bite: a12dc634-5265-40ea-95d4-80b05d55ea31 -->

Count what we had to keep right by hand in the last lesson: five sizes, the byte order, the encoding of the name, and the longest name that fits. The module helped with none of it.

> **wasm-bindgen is a Rust library and a command-line tool that generates the glue code between a WebAssembly module and JavaScript.**

Easy, easy, it's two halves of one thing. The **library** lets you mark a Rust function with `#[wasm_bindgen]`. The **tool** reads those marks, and writes a JavaScript file that does what your `order.mjs` did.

"Glue" you know already. This time you won't type it.

## Think of it like this
<!-- bite: b4329ac4-d3b2-40b8-9b0f-11179a414f06 -->

You only speak Yoruba, and your customer only speaks French. Until now you carried a phrase book and looked up every word yourself. That was our glue.

wasm-bindgen is an interpreter who stands between you. You speak normally, the customer speaks normally, and the interpreter does the work in the middle.

Where the picture stops working: an interpreter can guess what you meant. This one only knows the functions you marked, and it must be the same version on both sides.

## Where we stopped
<!-- bite: 7f73d347-f97e-4cf6-b670-4daf52e94f1e -->

`bill` takes an order such as `2x1500 1x800 3x500` through C, and has 24 tests. JavaScript cuts the order into numbers, and the glue puts them in the memory. Now Rust will do both jobs.

## Step 1: tell Cargo what to make
<!-- bite: 240486b4-6eeb-48ed-8683-97ad01340000 -->

Our crate is called `buka`, and it lives right in the `bill` folder. Save this as `Cargo.toml`:

```toml
[package]
name = "buka"
version = "0.1.0"
edition = "2024"

[lib]
crate-type = ["cdylib"]

[dependencies]
wasm-bindgen = "=0.2.131"

[profile.release]
opt-level = "s"
```

Three lines are special here:

1. **`crate-type = ["cdylib"]`**: make a library that other languages can call. For us that's a `.wasm` file.
2. **`"=0.2.131"`**: exactly this version, the same as the tool. The `=` matters.
3. **`opt-level = "s"`**: make it small, like `-Os` in C.

## Step 2: the Rust file
<!-- bite: df4eea47-c069-4a00-a404-f3b70abe449b -->

Make a folder `src`, and save this in it as `lib.rs`:

```rust
use wasm_bindgen::prelude::*;

/// The thank you, with the name in capitals.
#[wasm_bindgen]
pub fn thanks(name: &str) -> String {
    format!("Thank you, {}", name.to_uppercase())
}

/// What an order such as "2x1500 1x800" costs.
#[wasm_bindgen]
pub fn total(order: &str) -> Result<u32, JsError> {
    let mut sum: u32 = 0;
    for line in order.split_whitespace() {
        let cost = cost_of(line).ok_or_else(|| JsError::new(&format!("I can't read {line}")))?;
        sum = sum.checked_add(cost).ok_or_else(|| JsError::new("this bill is too big"))?;
    }
    Ok(sum)
}

/// "2x1500" is 3000. Anything we can't read, or too big for a u32, is None.
fn cost_of(line: &str) -> Option<u32> {
    let (count, price) = line.split_once('x')?;
    let count: u32 = count.parse().ok()?;
    let price: u32 = price.parse().ok()?;
    count.checked_mul(price)
}
```

This is normal Rust. `thanks` takes a text and gives back a text. There's no address, no count of bytes, and no longest name.

`#[wasm_bindgen]` marks the two functions that JavaScript may call. `cost_of` has no mark, so it stays inside.

If a line can't be read, `total` gives back a `JsError`. We'll see in a moment what becomes of that.

## Step 3: build it
<!-- bite: 12b270e9-d4fe-4867-af2f-c1f7a72a9591 -->

There are two commands, one after the other. Save them as `buka.sh`:

```bash
cargo build --release --target wasm32-unknown-unknown
wasm-bindgen --target web --out-dir glue target/wasm32-unknown-unknown/release/buka.wasm
```

Run `sh buka.sh`. The first command makes the module. The second reads it, and fills a folder called `glue`:

1. **`buka_bg.wasm`**: the module, tidied up.
2. **`buka.js`**: the glue. This is the file you import.
3. **`buka.d.ts`** and **`buka_bg.wasm.d.ts`**: descriptions for TypeScript. We don't need them.

`--target web` means: glue that a browser can load as it is.

The library and the tool must understand each other. We tried library 0.2.100 with tool 0.2.131, and the tool refused:

```text
      rust Wasm file schema version: 0.2.100
         this binary schema version: 0.2.131
```

Under that, it tells you the cure:

```text
        cargo update -p wasm-bindgen --precise 0.2.131
```

With `"=0.2.131"` in `Cargo.toml`, as we wrote it, you change the number there instead. Then build again.

It comes on the day you update only one of the two.

## Step 4: call it from Node
<!-- bite: d668da4b-864a-42e7-ba1a-ab35fb6b9877 -->

Save this as `greet.mjs`, and run it with `node greet.mjs`:

```js
import { readFileSync } from "node:fs";
import { initSync, thanks, total } from "./glue/buka.js";

initSync({ module: readFileSync("glue/buka_bg.wasm") });

console.log(thanks("Adunni"), total("2x1500 1x800 3x500"));
console.log(thanks("ẹba"));
try {
  total("2x1500 fish");
} catch (problem) {
  console.log(String(problem));
}
```

```text
Thank you, ADUNNI 5300
Thank you, ẸBA
Error: I can't read fish
```

`initSync` starts the module from bytes that you already have. After that, `thanks` and `total` are normal JavaScript functions.

Look at the second line. In C, `ẹba` became `ẹBA`, because we only knew a to z. Rust brings its own standard library, and `to_uppercase` knows the letters of many languages.

And the last line is our `JsError`. In JavaScript it's a normal error that you can catch.

## What the glue does
<!-- bite: 23742865-2742-45d1-8c82-dcaaa90740be -->

Nothing here is magic. It's still one memory, with addresses:

![Your page calls thanks. The glue asks Rust for 5 bytes and writes the name there. Rust makes the answer, and gives back its address and length. The glue reads the answer and gives its bytes back to Rust. Your page gets the text](../images/wasm5-glue.svg)

There's one new idea. In C we had fixed places, `thanks[64]` and `plates[20]`. Here the glue **asks Rust for room** each time, with the exact size. That's why no name is too long.

But whoever asks for room must also give it back. The glue does that too.

## How many bytes a text takes
<!-- bite: b5a082b4-7c5f-4976-811d-997a4bb24334 -->

The glue must ask for the right number of bytes. JavaScript hands over texts as **UTF-8**, where a letter takes from 1 to 4 bytes:

1. **1 byte**: `a` to `z`, `A` to `Z`, the digits, the space, and the common signs.
2. **2 bytes**: most other European letters, such as `é`.
3. **3 bytes**: `ẹ`, `ọ` and `₦`, among many others.
4. **4 bytes**: emoji, mostly.

So count the letters of each kind:

$$
\text{bytes} = n_1 + 2 \times n_2 + 3 \times n_3 + 4 \times n_4
$$

$n_1$ is how many letters take 1 byte, $n_2$ how many take 2, and so on.

## Worked example 1: Adunni
<!-- bite: 94fc0b47-b182-4fc4-89b7-515a7fb06b7b -->

All 6 letters are from A to z, so $n_1$ is 6, and the others are 0. We leave out the kinds we don't have.

$$
\begin{aligned}
\text{bytes} &= n_1 &&\text{put the value in} \\
\text{bytes} &= 6
\end{aligned}
$$

![Adunni: six letters with one byte each, 6 bytes](../images/wasm5-text-1.svg)

## Worked example 2: ẹba
<!-- bite: 5ec69e1d-6e80-4819-893a-95c26bee7eff -->

`b` and `a` take 1 byte each, so $n_1$ is 2. `ẹ` takes 3, so $n_3$ is 1.

$$
\begin{aligned}
\text{bytes} &= n_1 + 3 \times n_3 &&\text{put the values in} \\
\text{bytes} &= 2 + 3 \times 1 &&\text{multiply} \\
\text{bytes} &= 2 + 3 &&\text{add} \\
\text{bytes} &= 5
\end{aligned}
$$

![ẹba: the first letter takes three bytes, and b and a take one each, 5 bytes](../images/wasm5-text-2.svg)

## Worked example 3: ₦2800 café
<!-- bite: 54821d89-8b96-4e03-8893-3055a000a9f8 -->

The four digits, the space, and `c`, `a`, `f` take 1 byte each, so $n_1$ is 8. `é` takes 2, so $n_2$ is 1. `₦` takes 3, so $n_3$ is 1.

$$
\begin{aligned}
\text{bytes} &= n_1 + 2 \times n_2 + 3 \times n_3 &&\text{put the values in} \\
\text{bytes} &= 8 + 2 \times 1 + 3 \times 1 &&\text{multiply 2 by 1} \\
\text{bytes} &= 8 + 2 + 3 \times 1 &&\text{multiply 3 by 1} \\
\text{bytes} &= 8 + 2 + 3 &&\text{add the first two} \\
\text{bytes} &= 10 + 3 &&\text{add} \\
\text{bytes} &= 13
\end{aligned}
$$

![₦2800 café: the naira sign takes three bytes, the é takes two, and the other eight take one each, 13 bytes](../images/wasm5-text-3.svg)

## Step 5: go behind the glue
<!-- bite: b54045b4-dcde-47c7-aacb-8c099228d38a -->

Let's do the glue's job once, and call the module the way the glue does. Save this as `inside.mjs`:

```js
import { readFileSync } from "node:fs";
import { initSync } from "./glue/buka.js";

// initSync gives back the module's own functions, without the glue around them.
const wasm = initSync({ module: readFileSync("glue/buka_bg.wasm") });

const letters = new TextEncoder().encode("ẹba");
const at = wasm.__wbindgen_malloc(letters.length, 1);
new Uint8Array(wasm.memory.buffer).set(letters, at);
console.log("the name takes", letters.length, "bytes");

const [address, length] = wasm.thanks(at, letters.length);
const text = new Uint8Array(wasm.memory.buffer, address, length);
console.log("the answer takes", length, "bytes:", new TextDecoder().decode(text));
wasm.__wbindgen_free(address, length, 1);
```

```text
the name takes 5 bytes
the answer takes 16 bytes: Thank you, ẸBA
```

There are the 5 bytes from the second example. The answer has 11 for `Thank you, ` and 5 for `ẸBA`.

`__wbindgen_malloc` asks for room, and `__wbindgen_free` gives it back. We only give back the answer. The name's room went to Rust with the call, and Rust gives it back itself.

This file is only for looking. In real code, use the glue. These inner names can change with any version.

What if the glue forgot to give the room back? In a copy of `buka.js` we deleted the one line with `__wbindgen_free`, and called `thanks("Adunni")` 100,000 times:

```text
with the line:     1114112 bytes before, 1114112 after
without the line:  1114112 bytes before, 4325376 after
```

The answers were still right. But the memory grew to almost four times its size, and it never gets smaller again. This is a **memory leak**. A page that stays open all day would get slower and heavier, and nobody would know why.

## Step 6: the page
<!-- bite: 85a76dfb-5e9a-423f-a749-f07c87090582 -->

Our server only gives out names like `order.wasm`. Now the files are in `glue/`, with an underscore in one name. Two lines change in `serve.mjs`, `kinds` and the one with `if (!kind`. This is the whole file:

```js
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";

const port = Number(process.argv[2] ?? 8000);
const kinds = { html: "text/html; charset=utf-8", mjs: "text/javascript", js: "text/javascript", wasm: "application/wasm" };

const server = createServer(async (request, response) => {
  const name = request.url === "/" ? "index.html" : request.url.slice(1);
  const kind = kinds[name.split(".")[1]];
  try {
    // Only names such as add.wasm and glue/buka_bg.wasm, so nobody can ask for a file outside this folder.
    if (!kind || !/^([a-z]+\/)?[a-z_]+\.[a-z]+$/.test(name)) throw new Error("not ours to give");
    const body = await readFile(name);
    response.writeHead(200, { "content-type": kind, "cache-control": "no-store" });
    response.end(body);
  } catch {
    response.writeHead(404, { "content-type": "text/plain" });
    response.end("not found\n");
  }
});

// 127.0.0.1 means: only this computer can open the page.
server.listen(port, "127.0.0.1", () => {
  console.log(`open http://localhost:${server.address().port} and press Ctrl+C here to stop`);
});
```

And this is `index.html`, in place of the old page:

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
</style>

<h1>The order</h1>
<label>Name <input id="name" value="Adunni"></label>
<label>Plates <input id="plates" value="2x1500 1x800 3x500"></label>
<button id="go">Print</button>
<output id="answer"></output>

<script type="module">
  import start, { thanks, total } from "./glue/buka.js";

  const find = (id) => document.getElementById(id);
  await start();

  find("go").onclick = () => {
    try {
      const cost = total(find("plates").value);
      find("answer").textContent = `${thanks(find("name").value)}: ₦${cost}`;
    } catch (problem) {
      find("answer").textContent = problem;
    }
  };
</script>
</html>
```

In a page you call `start()`, which fetches the module by itself. Run `node serve.mjs`, open its address, and press **Print**:

![The page The order in Firefox: name Adunni, plates 2x1500 1x800 3x500. It says Thank you, ADUNNI: ₦5300](../images/wasm5-page.png)

## Step 7: change it, and break it
<!-- bite: c86e56a6-4b85-476a-b2b3-432fab18f3ed -->

In `src/lib.rs`, change `"Thank you, {}"` to `"Ẹ ṣé, {}"`, which is Yoruba for thank you. Run `sh buka.sh`, reload, and type `ẹba` as the name:

![The page with the name ẹba. It says Ẹ ṣé, ẸBA: ₦5300](../images/wasm5-changed.png)

In C we'd now have to count the bytes of the new greeting, and change `GREETING`. Here we changed one text.

Next, order `2x1500 fish`:

![The page with plates 2x1500 fish. The answer line says Error: I can't read fish](../images/wasm5-refused.png)

The words come from Rust, through `JsError`, into the `catch` of the page.

## Step 8: a panic says very little
<!-- bite: 9825e6d6-5cdf-4b43-bdad-14a5f89efe95 -->

Some Rust code doesn't return an error. It panics. In `total`, change the line that starts with `let cost` to this, build, and order the fish again:

```rust
        let cost = cost_of(line).unwrap();
```

![The page with plates 2x1500 fish. The answer line says RuntimeError: unreachable executed](../images/wasm5-panic.png)

`unreachable` is the instruction that a panic ends in. It's a trap, and Rust's own message is lost on the way. The customer learns nothing, and neither do you.

So use `Result` and `JsError` for everything that a user can get wrong. Now put `lib.rs` back as it was, and build again.

## Step 9: test it, and weigh it
<!-- bite: 6856aa2d-f10e-431c-93fb-8a05d4d2ccf1 -->

Save this as `buka.test.mjs`:

```js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { initSync, thanks, total } from "./glue/buka.js";

const { memory } = initSync({ module: readFileSync("glue/buka_bg.wasm") });

test("a name in capitals", () => assert.equal(thanks("Adunni"), "Thank you, ADUNNI"));
test("letters beyond a to z change too", () => assert.equal(thanks("ẹba"), "Thank you, ẸBA"));
test("a long name is fine", () => assert.equal(thanks("a".repeat(1000)).length, 1011));
test("three lines", () => assert.equal(total("2x1500 1x800 3x500"), 5300));
test("an empty order costs 0", () => assert.equal(total("  "), 0));
test("300 plates are 300 plates", () => assert.equal(total("300x1500"), 450000));
test("a line we can't read is named", () => {
  for (const line of ["fish", "2x", "x500", "-1x500", "2x1.5", "3x2000000000"]) {
    assert.throws(() => total(`1x800 ${line}`), { message: `I can't read ${line}` });
  }
});
test("the biggest bill, and one more", () => {
  assert.equal(total("1x4294967295"), 4294967295);
  assert.throws(() => total("1x4294967295 1x1"), { message: "this bill is too big" });
});
test("the memory is given back", () => {
  const before = memory.buffer.byteLength;
  for (let i = 0; i < 100_000; i++) thanks("Adunni");
  assert.equal(memory.buffer.byteLength, before);
});
```

With the tests of the earlier lessons, `node --test` should say `pass 33`.

All this comfort has a price. These are the sizes of our three modules. They don't do exactly the same work, but it's close:

| Module | Bytes |
| --- | ---: |
| `receipt.wasm`, by hand | 192 |
| `order.wasm`, from C | 334 |
| `buka_bg.wasm`, from Rust | 32,046 |

Rust brought along what it needs for capitals in many languages, for texts, and for giving out memory. 32 KB is less than one photo, so for most pages it doesn't matter. It's good to know, though.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/05-a-module-from-rust/labs/webassembly) beside this lesson.

## Your project so far
<!-- bite: 9c1c6ef8-0493-4174-ad79-e9b2dddff525 -->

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
├── order.c           ← the order in C
├── order.mjs         ← the glue for the C module
├── order.sh          ← turns order.c into order.wasm
├── order.test.mjs    ← checks the order
├── order.wasm        ← made from order.c
├── print.mjs         ← prints a receipt in Node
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
<!-- bite: 9e0846e2-594b-4111-827f-f17d31557821 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fcb4889d" -->
   In a Rust crate, one function has `#[wasm_bindgen]` above it and one doesn't. What's the difference?

   - [ ] The one without the mark isn't compiled
   - [x] JavaScript can call only the one with the mark
   - [ ] The one with the mark runs faster

   <details><summary>Answer</summary>

   The mark tells wasm-bindgen to write glue for that function. Other Rust code can still use the one without it.

   </details>

2. <!-- q: mcq id="22a2a1e6" -->
   A marked Rust function returns `Result<u32, JsError>`, and this time it returns the error. What does JavaScript see?

   - [ ] The number 0
   - [x] An error that is thrown, with the message from Rust
   - [ ] A `RuntimeError: unreachable`

   <details><summary>Answer</summary>

   The glue throws it, and `catch` can show its message. `unreachable` is what a panic looks like.

   </details>

3. <!-- q: gap id="2c842f3f" answers="leak" -->
   A program that keeps asking for memory, and never gives it back, has a memory ___.

   <details><summary>Answer</summary>

   A memory **leak**. The answers can stay right while the memory grows.

   </details>

4. <!-- q: open id="d45d8dd6" -->
   A Rust module worked yesterday. Today someone installed a newer `wasm-bindgen` tool, and the build stops with "schema version". What happened, and what's the cure?

   <details><summary>Answer</summary>

   Model answer: the tool and the library in `Cargo.toml` no longer have versions that understand each other. Make them the same: change the version in `Cargo.toml`, or install the older tool again. Then build again.

   </details>

## Check your understanding: worked problems
<!-- bite: b59e7c4c-70e0-438a-b565-027ed3c4f7b6 -->

1. <!-- q: exact id="00d1285d" answer="7" -->
   How many bytes does the text `₦1500` take in UTF-8? (Digits take 1 byte each, and `₦` takes 3.)

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{bytes} &= n_1 + 3 \times n_3 &&\text{put the values in} \\
   \text{bytes} &= 4 + 3 \times 1 &&\text{multiply} \\
   \text{bytes} &= 4 + 3 &&\text{add} \\
   \text{bytes} &= 7
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="3ac86dcb" answer="11" -->
   How many bytes does the text `René ọba` take in UTF-8? (`é` takes 2 bytes, `ọ` takes 3, and the others, with the space, take 1 each.)

   <details><summary>Answer</summary>

   `R`, `e`, `n`, the space, `b` and `a` make six letters with 1 byte.

   $$
   \begin{aligned}
   \text{bytes} &= n_1 + 2 \times n_2 + 3 \times n_3 &&\text{put the values in} \\
   \text{bytes} &= 6 + 2 \times 1 + 3 \times 1 &&\text{multiply 2 by 1} \\
   \text{bytes} &= 6 + 2 + 3 \times 1 &&\text{multiply 3 by 1} \\
   \text{bytes} &= 6 + 2 + 3 &&\text{add the first two} \\
   \text{bytes} &= 8 + 3 &&\text{add} \\
   \text{bytes} &= 11
   \end{aligned}
   $$

   </details>

3. <!-- q: exact id="1a2b046c" answer="17" -->
   A Rust function gives back `Thank you, ` (11 bytes) and then the name `Bọla`. The letters `B`, `l` and `a` take 1 byte each, and `ọ` takes 3. How many bytes must the glue read?

   <details><summary>Answer</summary>

   First the name.

   $$
   \begin{aligned}
   \text{name} &= n_1 + 3 \times n_3 &&\text{put the values in} \\
   \text{name} &= 3 + 3 \times 1 &&\text{multiply} \\
   \text{name} &= 3 + 3 &&\text{add} \\
   \text{name} &= 6
   \end{aligned}
   $$

   Then the greeting comes on top.

   $$
   \begin{aligned}
   \text{bytes} &= 11 + \text{name} &&\text{put the value in} \\
   \text{bytes} &= 11 + 6 &&\text{add} \\
   \text{bytes} &= 17
   \end{aligned}
   $$

   </details>

## Flashcards
<!-- bite: b6bf7c35-bc12-423c-83e5-b5bc8b18b5d7 -->

1. <!-- card: id="fcaac2d0" --> What is wasm-bindgen?

   <details><summary>Answer</summary>

   A Rust library and a command-line tool that generates the glue code between a WebAssembly module and JavaScript.

   </details>

2. <!-- card: id="7103a1e0" --> What must match between the wasm-bindgen library and the tool?

   <details><summary>Answer</summary>

   The version. Pin it with `=` in `Cargo.toml`.

   </details>

3. <!-- card: id="12964167" --> How many bytes does a letter take in UTF-8?

   <details><summary>Answer</summary>

   From 1 to 4. `a` takes 1, `é` takes 2, `ẹ` takes 3, and most emoji take 4.

   </details>

4. <!-- card: id="9e6013ac" --> What is a memory leak?

   <details><summary>Answer</summary>

   Memory that a program asked for, doesn't need any more, and never gives back.

   </details>

5. <!-- card: id="4be2bb01" --> What does a Rust panic look like in JavaScript?

   <details><summary>Answer</summary>

   `RuntimeError: unreachable`, without Rust's own message.

   </details>

## Practice — independent task
<!-- bite: 23cd885a-afda-4810-9fb3-f477468d9349 -->

Add a function `plates` to `src/lib.rs`. It takes the same order as `total`, and gives back how many plates there are.

1. Write three tests first: `2x1500 1x800 3x500` gives 6, an empty order gives 0, and `fish` gives the error `I can't read fish`.
2. Write the function, with `#[wasm_bindgen]` above it, and build.
3. Show it on the page: "6 plates".

**Done when** all your tests pass, and the page says 6 plates. Notice what you didn't touch: any glue.

## Before moving on
<!-- bite: bf2a5ffd-2ec5-46e1-81cf-c7e672d6fe1d -->

You're ready when you can say what happens to the bytes of a name, from the call in the page to the moment they're given back.

**Next:** [[languages/17-webassembly/06-in-a-page/index|In a Page, and When It's Slower]]. We've made three modules, and never asked if they're any faster than plain JavaScript. Next we measure it, and the answer isn't always yes.

## Related
<!-- bite: c752f983-7e65-4dd3-ac13-52b8ee736472 -->

- [[languages/03-rust/index|Rust]]: ownership, `Result` and crates.
- [[languages/17-webassembly/04-a-module-from-c/index|A Module from C]]: the same order, with the glue written by hand.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: ff4ff254-15f2-4130-9d46-2890fa3c1ad1 -->

**Level:** Intermediate. Lesson 5 of 8 on WebAssembly. **Checked** on 2026-12-25 with Rust 1.96.0, wasm-bindgen 0.2.131, Node 26.15 and Firefox 162 on Linux. All output and screenshots are real, and the practice function was written and run in Node. Your sizes can differ a little with another version of Rust. **Not tried:** any other browser. **Source:** the [wasm-bindgen guide](https://wasm-bindgen.github.io/wasm-bindgen/).
