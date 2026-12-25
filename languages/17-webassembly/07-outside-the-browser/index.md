---
id: 66b4d692-096d-4151-a969-fb6fd6bfc3e0
---

# Outside the Browser

**A WebAssembly module can run without a browser, and it can only touch what you hand to it.**

## Before you start
<!-- bite: 7b7c4c34-5cdc-4808-ab3e-32d086e1b4e3 -->

You need the `bill` folder from [[languages/17-webassembly/06-in-a-page/index|In a Page, and When It's Slower]], and a little [[languages/03-rust/index|Rust]]: `match`, [[languages/03-rust/07-option-and-result|Option and Result]].

You also need two new things. **Wasmtime** is a program that runs modules in the terminal:

```bash
curl https://wasmtime.dev/install.sh -sSf | bash
rustup target add wasm32-wasip1
```

The first line is for Linux and macOS. On Windows, download the installer from the [Wasmtime releases page](https://github.com/bytecodealliance/wasmtime/releases). We only tried Linux. Open a new terminal, and check with `wasmtime --version`.

After this lesson you will be able to:

- run a module with no page and no JavaScript;
- give a program one folder, and be sure that it can't open any other;
- stop a program that would run for ever.

## What WASI is
<!-- bite: e97ba6be-a119-4fbb-a7f8-ccb1c8f113d1 -->

In a page, JavaScript hands things to the module. But in a terminal there's no JavaScript. So who opens a file for it? Who prints its answer?

> **WASI (WebAssembly System Interface) is a standard set of functions that a WebAssembly module can import to use files, the clock and other parts of a computer.**

Don't run away, you know half of it already. An **import** is a function that a module needs from outside, like the missing `toupper` in [[languages/17-webassembly/04-a-module-from-c/index|A Module from C]]. WASI is just a list of such functions that everybody agreed on: open a file, read it, print a text.

The program that runs the module, and gives it those functions, is called the **host**. Your browser is one. Wasmtime is another.

## Think of it like this
<!-- bite: 2839e410-0dd3-4bd0-8856-6dc0689d9706 -->

A plumber comes to fix the sink. You don't hand over all your keys. You open the kitchen door, and the bedroom stays locked. The plumber doesn't have to be honest for that to work. The door does the job.

A normal program is a plumber with all your keys. It can open any file that you can open. A module only gets the doors you open.

Where the picture stops working: a plumber can see that there is a bedroom. A module can't even see that. For it, the other files don't exist.

## Where we stopped
<!-- bite: 4a580774-03bb-406d-ac8e-ab65c8f2a59d -->

`bill` has modules by hand, from C and from Rust, and every one of them needed JavaScript to call it. Now the shop wants something else. At the end of the day there's a file with all the orders, and we want one command that adds them up.

## Step 1: a module without a page
<!-- bite: c002ed79-a615-4ab0-a919-0dd72550ab07 -->

Let's start with the 41 bytes that you typed in the first lesson. In the `bill` folder, run:

```bash
wasmtime run --invoke add add.wasm 1500 800
```

```text
warning: using `--invoke` with a function that takes arguments is experimental and may break in the future
warning: using `--invoke` with a function that returns values is experimental and may break in the future
2300
```

`--invoke add` means "call the function `add`". The warnings say that this way of calling may change one day. The answer is right: 2300. There's no page here, and no JavaScript.

## Step 2: a program in Rust
<!-- bite: 746dd3e0-bf21-4f36-b175-54dc85f2746c -->

Now a real program. Make a folder `shop` inside `bill`, and save this in it as `Cargo.toml`:

```toml
[package]
name = "shop"
version = "0.1.0"
edition = "2024"

[profile.release]
opt-level = "s"
```

Make a folder `src` inside `shop`, and save this in it as `main.rs`:

```rust
use std::{env, fs, process::exit};

fn main() {
    let Some(path) = env::args().nth(1) else {
        stop("which file? For example: orders/monday.txt");
    };
    let text = fs::read_to_string(&path)
        .unwrap_or_else(|problem| stop(&format!("I can't open {path}: {problem}")));

    let mut day: u64 = 0;
    for order in text.lines() {
        let cost = total(order).unwrap_or_else(|| stop(&format!("I can't read this order: {order}")));
        println!("{order}: ₦{cost}");
        day += cost;
    }
    println!("The whole day: ₦{day}");
}

/// Say what's wrong, and end with the number 1, which means "it didn't work".
fn stop(problem: &str) -> ! {
    eprintln!("{problem}");
    exit(1)
}

/// "2x1500 1x800" is 3800. Anything we can't read is None.
fn total(order: &str) -> Option<u64> {
    let mut sum = 0;
    for line in order.split_whitespace() {
        let (count, price) = line.split_once('x')?;
        let count: u32 = count.parse().ok()?;
        let price: u32 = price.parse().ok()?;
        sum += u64::from(count) * u64::from(price);
    }
    Some(sum)
}
```

Look for something about WebAssembly in there. There's nothing! It's a normal Rust program. A few words may be new:

1. **`env::args().nth(1)`** is the first word you type after the program's name. For us that's the file.
2. **`-> !`** says that `stop` never comes back, because it ends the program.
3. **`eprintln!`** prints to the place for problems, so that they don't get mixed up with the answers.

## Step 3: build it
<!-- bite: 7781061e-b58f-41b0-8aff-eedb031ae083 -->

First we need some orders. Make a folder `orders` in `bill`, and save this in it as `monday.txt`. Each line is one customer:

```text
2x1500 1x800 3x500
1x2500
4x700 2x300
```

Now save this as `shop.sh` in `bill`, and run it with `sh shop.sh`:

```bash
cargo build --release --target wasm32-wasip1 --manifest-path shop/Cargo.toml
cp shop/target/wasm32-wasip1/release/shop.wasm shop.wasm
```

`--target wasm32-wasip1` means "make WebAssembly that uses WASI". The `p1` is **preview 1**, the first version. There's a newer one, but preview 1 is the one that most tools can run. The second line copies the module to a place where it's easy to find.

## Step 4: refused, and then allowed
<!-- bite: b1d22d23-7e8b-401f-8fa0-d30a0160b9fb -->

Run it:

```bash
wasmtime shop.wasm orders/monday.txt
```

```text
I can't open orders/monday.txt: No such file or directory (os error 44)
```

But the file is there! You can see it. The module can't, because nobody opened a door. Now give it the folder:

```bash
wasmtime --dir orders shop.wasm orders/monday.txt
```

```text
2x1500 1x800 3x500: ₦5300
1x2500: ₦2500
4x700 2x300: ₦3400
The whole day: ₦11200
```

`--dir orders` is the open door. It must come **before** `shop.wasm`. Everything after the module's name is for the program itself.

## Step 5: try to get out
<!-- bite: e880f438-9ab9-44ee-bff7-d49d47fc5312 -->

In a path, `..` means "one folder up". So `orders/../shop.sh` goes into `orders`, back out, and takes `shop.sh`. Can the module get out like that?

```bash
wasmtime --dir orders shop.wasm orders/../shop.sh
```

```text
I can't open orders/../shop.sh: Operation not permitted (os error 63)
```

No. Now build the same `main.rs` as a normal program, and ask it the same thing:

```bash
cargo build --release --manifest-path shop/Cargo.toml
shop/target/release/shop orders/../shop.sh
```

```text
I can't read this order: cargo build --release --target wasm32-wasip1 --manifest-path shop/Cargo.toml
```

It complains that this isn't an order. But look: to say so, it opened the file and read it. You never gave permission. That's how every normal program on your computer works.

## What the module gets, and what it doesn't
<!-- bite: e5efc34c-6c35-428b-80d0-915a10c0067b -->

![The module shop.wasm sits in a closed room. The door to the folder orders is open. The doors to your other files, your settings, other programs and the internet are shut](../images/wasm7-doors.svg)

A closed room like this is called a **sandbox**. We wrote a small program that tries everything, and ran it in Wasmtime:

| It tries to | What happened |
|---|---|
| open a file, with no `--dir` | "No such file or directory" |
| change or delete a file in the `--dir` folder | it worked |
| read your settings, such as `HOME` | nothing there, until you add `--env NAME=value` |
| start another program | "operation not supported" |
| connect to a network | "operation not supported" |
| look at the clock | it worked |

Read the second line again. `--dir` lets the module read **and** write in that folder, and in every folder inside it. So give it the smallest folder that will do, never your whole home folder.

## Step 6: stop a program that never ends
<!-- bite: c611c9d5-5258-45bc-9411-6b8a1cd24445 -->

A sandbox keeps files safe. But a bad program can also just run for ever. Remember `days(5000, 0)` from [[languages/17-webassembly/02-the-text-format/index|The Text Format]]? It saves nothing each day, and never reaches ₦5,000. Give it one second:

```bash
wasmtime run -W timeout=1s --invoke days bill.wasm 5000 0
```

After the warnings, and a few lines on where it happened, it says:

```text
    2: wasm trap: interrupt
```

Wasmtime stopped it with a trap. You can also limit its memory. `-W max-memory-size=20000000` allows about 20 million bytes, and our test program that wanted 30 million was stopped.

## Fuel: counting the work
<!-- bite: 23db0885-b0d1-46c9-84e7-a83c0485e3e8 -->

A second is more work on a fast computer than on a slow one. If the limit must be the same everywhere, count instructions, not time. Wasmtime calls this **fuel**. Each instruction burns a little, and an empty tank is a trap.

Count the instructions between `loop` and `end` in `days`, in your `bill.wat`. There are 14. And that's just what we measured. The first round needs 2, and every round after it needs 14 more:

$$
\text{fuel} = 2 + 14 \times (\text{rounds} - 1)
$$

This is for `days` in Wasmtime 52. Another function has other numbers, and another version may count differently.

## Worked example 1: 4 rounds
<!-- bite: 61dead37-c3dc-4142-8e88-07d8892d273a -->

`days(1000, 100)` goes round 4 times. How much fuel does it need?

$$
\begin{aligned}
\text{fuel} &= 2 + 14 \times (\text{rounds} - 1) &&\text{put the value in} \\
\text{fuel} &= 2 + 14 \times (4 - 1) &&\text{subtract} \\
\text{fuel} &= 2 + 14 \times 3 &&\text{multiply} \\
\text{fuel} &= 2 + 42 &&\text{add} \\
\text{fuel} &= 44
\end{aligned}
$$

![Round 1 needs 2, and rounds 2 to 4 need 14 each, 44 together](../images/wasm7-fuel-1.svg)

Try it: `wasmtime run -W fuel=44 --invoke days bill.wasm 1000 100` says 4. With `fuel=43` it stops: "all fuel consumed by WebAssembly".

## Worked example 2: 5 rounds
<!-- bite: a3961731-299f-4de9-b6f4-e10edcd0394f -->

`days(1500, 100)` goes round 5 times.

$$
\begin{aligned}
\text{fuel} &= 2 + 14 \times (\text{rounds} - 1) &&\text{put the value in} \\
\text{fuel} &= 2 + 14 \times (5 - 1) &&\text{subtract} \\
\text{fuel} &= 2 + 14 \times 4 &&\text{multiply} \\
\text{fuel} &= 2 + 56 &&\text{add} \\
\text{fuel} &= 58
\end{aligned}
$$

![Round 1 needs 2, and rounds 2 to 5 need 14 each, 58 together](../images/wasm7-fuel-2.svg)

## Worked example 3: how far does 100 go?
<!-- bite: afa227df-0e3c-44d5-bdc3-971a1ae22cfc -->

Now the other way round. You give it 100. How many rounds can it do? Undo each step: take the 2 away, divide by 14, and add the first round again.

$$
\begin{aligned}
\text{rounds} &= \frac{\text{fuel} - 2}{14} + 1 &&\text{put the value in} \\
\text{rounds} &= \frac{100 - 2}{14} + 1 &&\text{subtract} \\
\text{rounds} &= \frac{98}{14} + 1 &&\text{divide} \\
\text{rounds} &= 7 + 1 &&\text{add} \\
\text{rounds} &= 8
\end{aligned}
$$

![Round 1 needs 2, and rounds 2 to 8 need 14 each, 100 together](../images/wasm7-fuel-3.svg)

After 8 days you've saved ₦3,600. So with 100 fuel, `days(3600, 100)` answers 8, and `days(3601, 100)` is stopped.

## Step 7: the same file in Node
<!-- bite: 07104dbf-823e-49b4-aa5b-19ac9cb7ef37 -->

`shop.wasm` isn't only for Wasmtime. Node can be the host too. Save this as `wasi.mjs`, and run it with `node wasi.mjs`:

```js
import { readFileSync } from "node:fs";
import { WASI } from "node:wasi";

const wasi = new WASI({
  version: "preview1",
  args: ["shop.wasm", "orders/monday.txt"],
  preopens: { orders: "orders" },  // the only folder it gets
});
const { instance } = await WebAssembly.instantiate(readFileSync("shop.wasm"), wasi.getImportObject());
wasi.start(instance);
```

You get the same four lines, after a warning that this part of Node is still experimental. `args` are the words you'd type, and `preopens` is Node's way of saying `--dir`.

![main.rs is built once into shop.wasm, and the same bytes run in Wasmtime and in Node](../images/wasm7-hosts.svg)

A normal program must be built again for Windows, for a Mac and for a phone. A module is built once, and the host does the rest.

One warning from Node's own pages: its WASI isn't a safe sandbox. For code that you don't trust, use a host that's made for it, such as Wasmtime.

This is why companies like it. Shopify lets other people's code run inside its shops this way. The code can work out a discount, but it can't read the files of the server.

## Step 8: build it for the wrong place
<!-- bite: f2ce5bf2-8c1c-4016-9274-22c8a4429880 -->

[[languages/17-webassembly/05-a-module-from-rust/index|A Module from Rust]] used another target, `wasm32-unknown-unknown`. "Unknown" means that the module knows nothing about the place where it runs. In `shop.sh`, write `wasm32-unknown-unknown` in place of `wasm32-wasip1`, in **both** lines. Run `sh shop.sh`, and then the shop again:

```bash
wasmtime --dir orders shop.wasm orders/monday.txt
```

You see nothing at all. No answer, and no error. Even `echo $?`, which asks how the last program ended, says 0, "all is well".

The program did run. But without WASI there's nobody to give it the file name, and nobody to print. Rust built it without a single complaint. So if a module is strangely silent, look at its target first.

Put `wasm32-wasip1` back in both lines, and run `sh shop.sh`.

## Step 9: test it
<!-- bite: dd757f5d-5832-4fc3-8e88-049e5050724e -->

Save this as `shop.test.mjs`:

```js
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";

// Run the module, and give back what it said and how it ended.
function shop(...words) {
  const { stdout, stderr, status, error } = spawnSync("wasmtime", words, { encoding: "utf8" });
  if (error) throw error;
  return { said: stdout, problem: stderr, status };
}

// A folder of our own that the module sees as "orders".
function folderWith(text) {
  const folder = mkdtempSync(join(tmpdir(), "orders-"));
  writeFileSync(join(folder, "day.txt"), text);
  return `${folder}::orders`;
}

test("a whole day", () => {
  const { said, status } = shop("--dir", "orders", "shop.wasm", "orders/monday.txt");
  assert.equal(status, 0);
  assert.match(said, /3x500: ₦5300\n.*₦2500\n.*₦3400\nThe whole day: ₦11200\n$/);
});
test("a day that is too big for 32 bits", () => {
  const { said } = shop("--dir", folderWith("1x4294967295\n1x4294967295\n"), "shop.wasm", "orders/day.txt");
  assert.match(said, /The whole day: ₦8589934590\n$/);
});
test("a line we can't read is named, and it counts as a failure", () => {
  const { problem, status } = shop("--dir", folderWith("1x800\n2x1500 fish\n"), "shop.wasm", "orders/day.txt");
  assert.deepEqual([problem, status], ["I can't read this order: 2x1500 fish\n", 1]);
});
test("no file name", () => {
  const { problem, status } = shop("shop.wasm");
  assert.match(problem, /^which file\?/);
  assert.equal(status, 1);
});
test("without the folder, it can't open the file", () => {
  assert.equal(shop("shop.wasm", "orders/monday.txt").status, 1);
});
test("with the folder, it still can't climb out of it", () => {
  const { problem, status } = shop("--dir", "orders", "shop.wasm", "orders/../shop.sh");
  assert.match(problem, /Operation not permitted/);
  assert.equal(status, 1);
});
```

`folder::orders` after `--dir` gives a folder another name. The module sees `orders`, and never learns the real name.

With the tests of the earlier lessons, `node --test` should say `pass 46`. Two of the new tests check that something is **not** possible. For a locked door, that's the test that matters.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/07-outside-the-browser/labs/webassembly) beside this lesson.

## Your project so far
<!-- bite: 50b62fc3-d8d0-4002-9d92-465e80c4a3c7 -->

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
├── orders/           ← one file for each day
│   └── monday.txt    ← three orders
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
├── shop.sh           ← builds the program into shop.wasm
├── shop.test.mjs     ← checks the shop, and its locked doors
├── shop.wasm         ← made from shop/
├── shop/             ← the program that adds up a day
│   ├── Cargo.lock     ← the exact versions, written by Cargo
│   ├── Cargo.toml     ← what Cargo should make
│   ├── src/
│   │   └── main.rs    ← the program
│   └── target/        ← Cargo's own work, safe to delete
├── src/
│   └── lib.rs        ← the order in Rust
├── target/           ← Cargo's own work, safe to delete
└── wasi.mjs          ← runs shop.wasm in Node
```

## Check your understanding
<!-- bite: 6251255e-ef3d-4bea-a5d1-62b3f73ea48e -->

Try each one before you open the answer.

1. <!-- q: mcq id="0c572c93" -->
   You run `wasmtime report.wasm notes/may.txt`. The file exists, but the module says "No such file or directory". What's missing?

   - [ ] A web server
   - [x] `--dir notes` before `report.wasm`
   - [ ] A second copy of the file

   <details><summary>Answer</summary>

   Nobody gave the module that folder, so for the module it doesn't exist.

   </details>

2. <!-- q: mcq id="b8677d85" -->
   A module runs with `--dir photos`. What can it do with your photos?

   - [ ] Only look at them
   - [x] Look at them, change them and delete them
   - [ ] Nothing, until you also give it `--env`

   <details><summary>Answer</summary>

   `--dir` is for reading and writing. If you only want it to look, give it a copy of the folder.

   </details>

3. <!-- q: gap id="0b572b17" answers="host" -->
   The program that runs a module and gives it functions from outside is called the ___.

   <details><summary>Answer</summary>

   The **host**. A browser, Node and Wasmtime are all hosts.

   </details>

4. <!-- q: open id="3ba895a6" -->
   A friend sends you a program that sorts your music. Why would you rather get it as a WASI module than as a normal program?

   <details><summary>Answer</summary>

   Model answer: a normal program can open every file that I can open, and use the internet, without asking me. A module only gets the folder I give it, so I can give it the music and nothing else. It can still spoil the music itself, so I'd give it a copy first.

   </details>

## Check your understanding: worked problems
<!-- bite: 4bcf88a6-a7b0-4426-bda9-5eced9ba77e8 -->

1. <!-- q: exact id="f35e60c2" answer="86" -->
   A loop needs 2 fuel for its first round and 14 for every round after it. How much fuel do 7 rounds need?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{fuel} &= 2 + 14 \times (\text{rounds} - 1) &&\text{put the value in} \\
   \text{fuel} &= 2 + 14 \times (7 - 1) &&\text{subtract} \\
   \text{fuel} &= 2 + 14 \times 6 &&\text{multiply} \\
   \text{fuel} &= 2 + 84 &&\text{add} \\
   \text{fuel} &= 86
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="dcdfd9c7" answer="11" -->
   The same loop (2 for the first round, 14 for every round after it) gets 142 fuel. How many rounds can it do?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{rounds} &= \frac{\text{fuel} - 2}{14} + 1 &&\text{put the value in} \\
   \text{rounds} &= \frac{142 - 2}{14} + 1 &&\text{subtract} \\
   \text{rounds} &= \frac{140}{14} + 1 &&\text{divide} \\
   \text{rounds} &= 10 + 1 &&\text{add} \\
   \text{rounds} &= 11
   \end{aligned}
   $$

   </details>

3. <!-- q: exact id="1ab9a8fd" answer="305" -->
   Another loop needs 5 fuel for its first round and 20 for every round after it. How much fuel do 16 rounds need?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{fuel} &= 5 + 20 \times (\text{rounds} - 1) &&\text{put the value in} \\
   \text{fuel} &= 5 + 20 \times (16 - 1) &&\text{subtract} \\
   \text{fuel} &= 5 + 20 \times 15 &&\text{multiply} \\
   \text{fuel} &= 5 + 300 &&\text{add} \\
   \text{fuel} &= 305
   \end{aligned}
   $$

   </details>

## Flashcards
<!-- bite: 5017b5cf-7d82-44d4-806a-bc4097213782 -->

1. <!-- card: id="825adf12" --> What is WASI?

   <details><summary>Answer</summary>

   The WebAssembly System Interface: a standard set of functions that a module can import to use files, the clock and other parts of a computer.

   </details>

2. <!-- card: id="8edabf7e" --> What is a host?

   <details><summary>Answer</summary>

   The program that runs a module and gives it functions from outside, such as a browser, Node or Wasmtime.

   </details>

3. <!-- card: id="6fb0f6f4" --> What is a sandbox?

   <details><summary>Answer</summary>

   A closed place where a program runs, and can touch only what it was given.

   </details>

4. <!-- card: id="e566bc31" --> What does `--dir orders` allow?

   <details><summary>Answer</summary>

   Reading and writing in the folder `orders`, and in the folders inside it.

   </details>

5. <!-- card: id="371f85b7" --> What is fuel in Wasmtime?

   <details><summary>Answer</summary>

   A limit on how much work a module may do, counted in instructions and not in seconds.

   </details>

## Practice — independent task
<!-- bite: a08ccfdd-2136-42dc-9721-9e1ca74b9ce2 -->

Let the shop write its answer down. If there's a second word after the file name, `shop` also writes the line `The whole day: ₦11200` into a file with that name:

```bash
wasmtime --dir orders shop.wasm orders/monday.txt orders/report.txt
```

1. `env::args().nth(2)` gives you the second word, if there is one.
2. `fs::write(&name, text)` writes the file. It gives back a `Result`, so use `stop` if it fails.
3. Then try to write to `report.txt`, outside the folder. Guess the message first.

**Done when** `orders/report.txt` has the right line, writing outside the folder ends with an error and the number 1, and all your old tests still pass.

## Before moving on
<!-- bite: 64dc9790-7ff0-4422-90dc-cb8ce3734340 -->

You're ready when you can say what a module may touch on your computer, just by reading the command that starts it.

**Next:** [[languages/17-webassembly/08-suya-in-a-page/index|Capstone: Suya in a Web Page]]. You've put a bill into a page. Next we put a whole programming language there.

## Related
<!-- bite: 9f9b2c7a-4033-4fbb-bccf-292146c7e302 -->

- [[languages/17-webassembly/05-a-module-from-rust/index|A Module from Rust]]: Rust for a page, with the other target.
- [[languages/03-rust/08-error-handling-in-practice|Error Handling in Practice]]: more on what to do when a file won't open.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: ceb122e0-1998-4d57-a6f3-b50879ac1190 -->

**Level:** Intermediate. Lesson 7 of 8 on WebAssembly. **Checked** on 2026-12-25 with Wasmtime 52.0.1, Rust 1.96.0 and Node 26.15 on Linux. All output is real, and the practice task was written and run. **Not tried:** Windows, macOS, or WASI's newer version. **Source:** the [Wasmtime documentation](https://docs.wasmtime.dev/), [Node's page on WASI](https://nodejs.org/api/wasi.html) and [WASI.dev](https://wasi.dev/).
