---
id: ffe1bdb5-82b7-4ed0-b056-72d9d0c6dacc
---

# Capstone: Suya in a Web Page

**Your own programming language can run in a web page, on the computer of anyone who opens it.**

## Before you start
<!-- bite: 5f0d5f3c-abcb-402b-bf85-a97d12014852 -->

You need three things:

1. The `bill` folder from [[languages/17-webassembly/07-outside-the-browser/index|Outside the Browser]].
2. The tools from [[languages/17-webassembly/05-a-module-from-rust/index|A Module from Rust]]: the Rust target `wasm32-unknown-unknown`, and `wasm-bindgen`.
3. The finished Suya language from [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|A Full Stack and a Leak]]. If you didn't build it, you can still follow: take the folder `suya` from [this lesson's files](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/08-suya-in-a-page/labs/webassembly).

After this lesson you will be able to:

- turn a finished Rust program into a module, almost without changing it;
- run long work beside the page, and stop it when you want;
- measure how much room a program needs, and choose a safe limit.

## What we're building
<!-- bite: 8cfd57d5-1e81-4435-9699-fdd28b169f73 -->

You type a program into a box on a page, press **Run**, and your own language runs it. No server does the work.

Suya is an **interpreter**.

> **An interpreter is a program that reads another program and carries out its instructions directly.**

Hold on, a program that runs a program, inside a module, inside a page? It sounds like too much, but you have every piece already. Suya reads a text and gives back texts. Your module `buka` did the same with an order.

The hard part is somewhere else. Until now, *you* wrote the program that ran. Now a stranger writes it, and a stranger can write one that never ends.

## Think of it like this
<!-- bite: af81748a-d8e3-4257-8be3-6be05ba361f0 -->

You own a buka, and today you let customers bring their own recipes. You don't cook at the front, where people order. If a recipe says "stir for ever", nobody could order any more.

So you hire a cook, in a kitchen at the back. You pass the recipe through the door, and plates come out one by one. If the cook gets stuck, you send them home and hire another. The front stays open.

The page is the front, and the cook is a second program beside it.

Where the picture stops working: a new cook costs money and takes days to find. A new one here takes a moment, and is free.

![The page sends a program to the worker, and the worker gives it to the module with Suya inside. Printed lines come back the same way. The page can stop the worker at any time](../images/wasm8-map.svg)

## Where we stopped
<!-- bite: c8f7c0e5-ab4e-4c4f-8b20-44f59b214504 -->

`bill` has modules by hand, from C and from Rust, and all its tests pass. Suya runs in the terminal, with `cargo run orders.suya`. It has never seen a browser.

## Step 1: bring Suya in
<!-- bite: f7d27ca1-f274-4b70-8683-03ae33bd5b5e -->

Copy your `suya` folder into `bill`. If the two folders are side by side, that's:

```bash
cp -r ../suya suya
rm suya/src/main.rs
```

This removes `main.rs` only from the copy. That file read a program from the disk and printed to the terminal, and a page has neither.

Then replace `suya/Cargo.toml`. You know every line of it from `buka`:

```toml
[package]
name = "suya"
version = "0.1.0"
edition = "2024"

[lib]
crate-type = ["cdylib"]

[dependencies]
wasm-bindgen = "=0.2.131"

[profile.release]
opt-level = "s"
```

## Step 2: a door for JavaScript
<!-- bite: 3f1983e9-4137-45ed-b9fe-b025ef0d4896 -->

Save this as `suya/src/lib.rs`:

```rust
mod ast;
mod env;
mod error;
mod interp;
mod lexer;
mod parser;
#[cfg(test)]
mod tests;
mod token;
mod value;

use std::io::{self, LineWriter, Write};
use wasm_bindgen::prelude::*;

/// Takes source code all the way to its output.
fn run(source: &str, out: impl Write) -> Result<(), error::Error> {
    let program = parser::parse(lexer::lex(source)?)?;
    interp::Interp::new(out).run(&program, &env::Env::new(None))?;
    Ok(())
}

/// JavaScript must lend us this function.
#[wasm_bindgen]
extern "C" {
    fn show(text: &str);
}

/// A place to write to, like the terminal. Everything goes to show.
struct Page;

impl Write for Page {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        show(&String::from_utf8_lossy(bytes));
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

/// Runs a Suya program. A mistake in it becomes a JavaScript error.
#[wasm_bindgen]
pub fn play(source: &str) -> Result<(), JsError> {
    run(source, LineWriter::new(Page)).map_err(|mistake| JsError::new(&mistake.to_string()))
}
```

`run` is the old one from `main.rs`, with one thing gone: the thread with its big stack. The browser's kind of module can't start a thread like that. We tried it, and got `RuntimeError: unreachable`, which is how a panic looks from outside. We'll pay for that missing stack in step 7.

The rest of Suya, about 800 lines, stays as it is.

## Step 3: what is new, and building it
<!-- bite: 724668ac-c185-401c-8f3a-a42c11b64964 -->

1. **`extern "C"`** with `#[wasm_bindgen]` above it turns the arrow around. JavaScript must lend *us* a function, called `show`. Forget to lend it, and you get `ReferenceError: show is not defined`.
2. **`impl Write for Page`** makes `Page` a place that Rust can write to, like a file or the terminal. Suya already sends its output to "anything you can write to", so it doesn't notice the difference.
3. **`LineWriter`** collects the pieces until a line is complete. Suya writes `6765` and the end of the line as two pieces, and we want one call to `show`, not two.

And `play` turns Suya's mistake into a `JsError`, as `total` did with the fish.

Why not give back one long text at the end? Because some programs never reach the end. This way you see each line as soon as it's printed.

Now save this as `suya.sh`, and run `sh suya.sh`:

```bash
cd suya
cargo build --release --target wasm32-unknown-unknown
cd ..
wasm-bindgen --target web --out-dir glue suya/target/wasm32-unknown-unknown/release/suya.wasm
```

There are four new files in `glue/`. The module, `suya_bg.wasm`, is 138,221 bytes. `buka` was 32,046. That's a whole language for the size of one photo.

## Step 4: hire the cook
<!-- bite: 02065b63-8c26-49e4-ac14-3d2fa90b0bd3 -->

If the page called `play` itself, the program `while true {}` would freeze it. You couldn't even press a Stop button. So we use what the race page only mentioned:

> **A Web Worker is a script that runs in the background, separately from the page that started it.**

A worker can't touch the page, not even one button. The two only send each other messages. Save this as `worker.mjs`:

```js
import start, { play } from "./glue/suya.js";

// Rust calls this for every line that a program prints.
globalThis.show = (text) => postMessage({ print: text });

onmessage = ({ data }) => {
  try {
    play(data);
    postMessage({ end: "" });
  } catch (problem) {
    // A mistake in the program is a normal Error. Anything else means that the module itself fell over.
    postMessage(problem.name === "Error" ? { end: problem.message } : { crash: String(problem) });
  }
};

try {
  await start();
  postMessage({ ready: true });
} catch (problem) {
  postMessage({ missing: String(problem) });
}
```

`postMessage` sends a message to the page, and `onmessage` runs when one arrives. This worker sends five kinds:

1. **`ready`**: the module is loaded.
2. **`missing`**: the module couldn't be loaded.
3. **`print`**: a line from the program.
4. **`end`**: the program is finished. If there was a mistake, it's in here.
5. **`crash`**: Suya itself fell over. That isn't the visitor's mistake, so we keep it apart.

## Step 5: the page
<!-- bite: c0760e60-63d2-4b28-84d6-4dbf714258a2 -->

Save this as `suya.html`:

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Suya</title>
<style>
  body { font: 20px system-ui, sans-serif; margin: 20px; max-width: 420px; }
  textarea { font: 17px ui-monospace, monospace; width: 100%; height: 11em; box-sizing: border-box; }
  button { font: inherit; padding: 6px 20px; margin: 10px 10px 0 0; }
  pre { font: 18px ui-monospace, monospace; white-space: pre-wrap; overflow-wrap: anywhere; }
  #problem { color: #b00020; }
</style>

<h1>Suya</h1>
<textarea id="program" aria-label="Your program" spellcheck="false">
fn cost(plates, price) {
  return plates * price;
}

let bill = cost(2, 1500) + cost(1, 800);
print "The bill: ₦" + bill;
if bill > 3000 {
  print "Free zobo for you!";
}
</textarea>
<button id="go" disabled>Loading…</button>
<button id="stop" disabled>Stop</button>
<p id="problem"></p>
<pre id="output"></pre>

<script type="module">
  const MOST = 1000;  // messages from one program
  const find = (id) => document.getElementById(id);
  let worker, printed;

  function waiting(yes) {
    find("go").disabled = !yes;
    find("stop").disabled = yes;
  }

  function hire() {
    worker = new Worker("worker.mjs", { type: "module" });
    worker.onmessage = ({ data }) => {
      if (data.ready) {
        find("go").textContent = "Run";
        waiting(true);
      } else if (data.missing) {
        find("go").textContent = "Not working";
        find("problem").textContent = `We couldn't load Suya. ${data.missing}`;
      } else if (data.print) {
        find("output").append(data.print);
        printed += 1;
        if (printed === MOST) replace(`Stopped after ${MOST} lines.`);
      } else if (data.crash) {
        replace(`Suya itself fell over. ${data.crash}`);
      } else {
        find("problem").textContent = data.end;
        waiting(true);
      }
    };
  }

  // Send this worker home, whatever it's doing, and start with a new one.
  function replace(why) {
    worker.onmessage = null;
    worker.terminate();
    find("problem").textContent = why;
    find("go").disabled = find("stop").disabled = true;
    hire();
  }

  find("go").onclick = () => {
    printed = 0;
    find("output").textContent = "";
    find("problem").textContent = "";
    waiting(false);
    worker.postMessage(find("program").value);
  };
  find("stop").onclick = () => replace("You stopped the program.");
  hire();
</script>
</html>
```

Three parts matter most:

1. **`hire`** starts a worker, and says what to do with each kind of message.
2. **`replace`** stops the worker in the middle of whatever it's doing, with `terminate()`. Then it hires a new one.
3. **`append` and `textContent`** put text on the page only as text. If a program prints `<h1>`, you see those four letters, and the page isn't changed by them.

## Run it
<!-- bite: e25ca72f-fb03-45ef-ad7d-34c2f71ca3fc -->

Start `node serve.mjs`, and add `/suya.html` to the address. When the button says **Run**, press it:

![The Suya page in Firefox. A program works out a bill with a function called cost. Under the buttons it says The bill: ₦3800 and Free zobo for you!](../images/wasm8-page.png)

That's your language, in a browser. Take a moment, you earned it.

Now guess before you try: what does the page show if you change the program to this?

```text
print "Rice: ₦" + 1500;
print "Fish: ₦" + fish;
```

![The page with the two new lines. In red it says line 2: I don't know the name fish. Under it is the output Rice: ₦1500](../images/wasm8-mistake.png)

The first line was already printed when the second one failed. The words, and the line number, come from the `error.rs` that you wrote for the terminal.

## Step 6: programs that never end
<!-- bite: 445bc739-4bd4-4800-b5d6-de2233403513 -->

Type this, press **Run**, and then **Stop**:

```text
while true {}
```

![The page with the program while true. In red it says You stopped the program](../images/wasm8-stopped.png)

You could still press the button, because the loop turned in the worker and not in the page. Run another program, and the new worker does it.

There's a second kind of endless program:

```text
let i = 0;
while true { i = i + 1; print i; }
```

This one floods the page with lines. So the page counts them, and after 1,000 it says `Stopped after 1000 lines.` That's the job of `MOST`.

## Step 7: programs that go too deep
<!-- bite: d6e5dfab-3d8c-4ce8-9a81-1fb1a7f50c2d -->

Suya stops a function that calls itself more than 1,000 times. In the terminal we made sure that 1,000 calls fit, with a stack of 64 MB. Here nobody gave us that stack. This function does a little more work in each call:

```text
fn f(n) {
  if n == 0 { return 0; }
  while true { if true { return 1 + (1 * (0 + f(n - 1))); } }
}
print f(999);
```

![The page with the program that calls itself 1,000 times. In red it says Suya itself fell over. InternalError: too much recursion](../images/wasm8-too-deep.png)

That's a crash, not a message from Suya. And a crash does lasting damage. We crashed a module in Node with 5,000 brackets inside each other, and then gave the same module `print 1;`. It crashed again, and it would do so for ever. The stack was left full, and nobody emptied it. That's why the page hires a new worker after a crash.

But a crash is a bad answer to an ordinary program. We need a limit that fits. For that we must know how much room one call takes.

## Step 8: measure the room
<!-- bite: a79bda4b-8a7d-44e4-84bb-a8d3be8908f1 -->

There are two stacks here. Rust keeps one inside the module's memory, in the first 1 MB. The browser keeps another one of its own. We can only look into the first, so let's do that.

The trick is paint. Fill the empty stack with the number 170, run a program, and see how much paint is gone. Save this as `room.mjs`, and run `node room.mjs`:

```js
import { readFileSync } from "node:fs";
import { initSync, play } from "./glue/suya.js";

const ROOM = 1024 * 1024;  // the stack is the first 1 MB of the memory
const wasm = initSync({ module: readFileSync("glue/suya_bg.wasm") });
globalThis.show = () => {};

// Paint the empty stack, run the program, and look how much of the paint is gone.
function used(program) {
  new Uint8Array(wasm.memory.buffer).fill(170, 0, ROOM - 1000);
  play(program);
  return ROOM - new Uint8Array(wasm.memory.buffer).findIndex((byte) => byte !== 170);
}

const small = (more) => `fn f(n) { if n == 0 { return 0; } return 1 + f(n - 1); } f(${more});`;
const heavy = (more) => `fn f(n) { if n == 0 { return 0; } while true { if true { return 1 + (1 * (0 + f(n - 1))); } } } f(${more});`;

for (const calls of [101, 201, 500]) {
  console.log(calls, "calls:", used(small(calls - 1)), "bytes, or", used(heavy(calls - 1)), "for a heavy function");
}
```

```text
101 calls: 44264 bytes, or 130664 for a heavy function
201 calls: 87464 bytes, or 260264 for a heavy function
500 calls: 216632 bytes, or 647768 for a heavy function
```

From 101 to 201 calls, the small function needs 43,200 bytes more. That's 432 bytes for each call. The heavy one needs 1,296. For both, the first call takes 1,064, because the start of the program is in there too.

`small(100)` makes 101 calls, because the call with 0 counts as well.

## Worked example 1: 101 small calls
<!-- bite: f2fd32fb-9e0e-4b3b-8592-d21e47ad7f01 -->

Start with the first call, and add the others:

$$
\text{bytes} = \text{first} + \text{each} \times (\text{calls} - 1)
$$

For the small function, the first call takes 1,064 bytes and each one after it takes 432. How much do 101 calls need?

$$
\begin{aligned}
\text{bytes} &= \text{first} + \text{each} \times (\text{calls} - 1) &&\text{put the values in} \\
\text{bytes} &= 1064 + 432 \times (101 - 1) &&\text{subtract} \\
\text{bytes} &= 1064 + 432 \times 100 &&\text{multiply} \\
\text{bytes} &= 1064 + 43200 &&\text{add} \\
\text{bytes} &= 44264
\end{aligned}
$$

`room.mjs` said the same.

![101 small calls fill 44,264 of the 1,048,576 bytes, a thin slice of the bar](../images/wasm8-room-1.svg)

## Worked example 2: 500 heavy calls
<!-- bite: 4d1f3b81-277a-4795-9e50-4f29ee17bc87 -->

Now the heavy function: 1,064 for the first call, and 1,296 for each one after it. Do 500 calls fit in the stack of 1,048,576 bytes?

$$
\begin{aligned}
\text{bytes} &= \text{first} + \text{each} \times (\text{calls} - 1) &&\text{put the values in} \\
\text{bytes} &= 1064 + 1296 \times (500 - 1) &&\text{subtract} \\
\text{bytes} &= 1064 + 1296 \times 499 &&\text{multiply} \\
\text{bytes} &= 1064 + 646704 &&\text{add} \\
\text{bytes} &= 647768
\end{aligned}
$$

647,768 is less than 1,048,576, so they fit.

![500 heavy calls fill 647,768 of the 1,048,576 bytes, a little more than half of the bar](../images/wasm8-room-2.svg)

## Worked example 3: how many heavy calls fit?
<!-- bite: 364e6f62-5bbb-48a0-a2f2-08e10884e7db -->

Turn the formula around: take away the first call, and see how often `each` goes into the rest.

$$
\begin{aligned}
\text{calls} &= \frac{\text{room} - \text{first}}{\text{each}} + 1 &&\text{put the values in} \\
\text{calls} &= \frac{1048576 - 1064}{1296} + 1 &&\text{subtract} \\
\text{calls} &= \frac{1047512}{1296} + 1 &&\text{divide, and drop the part of a call} \\
\text{calls} &= 808 + 1 &&\text{add} \\
\text{calls} &= 809
\end{aligned}
$$

![809 heavy calls fill the whole bar of 1,048,576 bytes. The old limit of 1,000 calls would go past its end](../images/wasm8-room-3.svg)

So a limit of 1,000 was never safe here. And 809 is only the most that Rust's stack can hold. The browser's own stack was full sooner: on a page that was just opened, Firefox managed 600 of these calls, and fell over at 700.

So we choose 500. In `suya/src/interp.rs`, change one number, and run `sh suya.sh`:

```rust
const MAX_DEPTH: usize = 500;
```

Now the program from step 7 gets a proper answer: `line 3: f called itself too many times`. A function that is much heavier still can crash. Then the page says so, and hires a new worker.

## Step 9: test it
<!-- bite: ccf4cd13-9791-49b4-8f55-a978ad770e18 -->

Save this as `suya.test.mjs`:

```js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

// "?1" and "?2" make Node load the glue again, so every test gets a module of its own.
let copies = 0;
async function newSuya() {
  const { initSync, play } = await import(`./glue/suya.js?${++copies}`);
  initSync({ module: readFileSync("glue/suya_bg.wasm") });
  return (program) => {
    let printed = "";
    globalThis.show = (text) => { printed += text; };
    try {
      play(program);
      return { printed, problem: "" };
    } catch (problem) {
      return { printed, problem: `${problem.name}: ${problem.message}` };
    }
  };
}

test("functions that remember", async () => {
  const play = await newSuya();
  const { printed, problem } = play(readFileSync("suya/orders.suya", "utf8"));
  assert.equal(printed, "Table 1: 1\nTable 1: 2\nTable 2: 1\n6765\n");
  assert.equal(problem, "");
});
test("every line is shown at once, with its own letters", async () => {
  const play = await newSuya();
  const shown = [];
  play("print 1;");
  assert.equal(play(`print "₦" + 1500; print "ẹba";`).printed, "₦1500\nẹba\n");
  globalThis.show = (text) => shown.push(text);
  const { play: raw } = await import(`./glue/suya.js?${copies}`);
  raw("print 1; print 2;");
  assert.deepEqual(shown, ["1\n", "2\n"]);
});
test("a mistake comes after what was printed", async () => {
  const play = await newSuya();
  assert.deepEqual(play("print 1;\nprint rice;"), { printed: "1\n", problem: "Error: line 2: I don't know the name rice" });
  assert.equal(play("print 2;").printed, "2\n");
});
test("a function that calls itself for ever is stopped by Suya", async () => {
  const play = await newSuya();
  const tooMany = "Error: line 1: f called itself too many times";
  assert.equal(play("fn f() { return f(); } f();").problem, tooMany);
  assert.equal(play("fn f() { while true { if true { return 1 + (1 * (0 + f())); } } } f();").problem, tooMany);
});
test("after a crash the module is spoiled, and a new one works", async () => {
  const play = await newSuya();
  assert.match(play(`print ${"(".repeat(5000)}1${")".repeat(5000)};`).problem, /^R\w+Error/);
  assert.match(play("print 1;").problem, /^R\w+Error/);
  const fresh = await newSuya();
  assert.equal(fresh("print 1;").printed, "1\n");
});
```

With the tests of the earlier lessons, `node --test` should say `pass 51`.

The old Rust tests still work too. They run on your computer and not in a page, where a debug build needs a bigger stack:

```bash
cd suya
RUST_MIN_STACK=67108864 cargo test
```

It should say `2 passed`. That's for Linux and macOS.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/08-suya-in-a-page/labs/webassembly) beside this lesson.

## Step 10: give it to other people
<!-- bite: 7b75e412-a2d0-4d17-913a-2f5e43760595 -->

The page needs only four files: `suya.html`, `worker.mjs`, `glue/suya.js` and `glue/suya_bg.wasm`. Any place that hands out files on the web can hold them, if `glue` stays a folder. `serve.mjs` was only for you.

Is it safe to let strangers type programs? Each one runs on the visitor's own computer, in the closed room you know from the last lesson. All we lent it was `show`. It can't read files, and it can't reach you.

One small fault stays. Remember the memory leak in Suya, where a function and its scope hold each other? In the terminal it didn't matter, because the program ended. Here the module lives on. We ran `orders.suya` (with a smaller `fib`) 10,000 times in one module, and its memory grew from 1.1 MB to 34 MB. That's about 3 KB each time, and reloading the page clears it. It's fine for a page like this one, but not for one that runs programs all day.

## Your project so far
<!-- bite: d016807a-5a0f-4e1c-985d-bcd52b8a31e6 -->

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
│   ├── buka_bg.wasm.d.ts  ← for TypeScript
│   ├── suya.d.ts          ← for TypeScript
│   ├── suya.js            ← the glue for Suya
│   ├── suya_bg.wasm       ← your language, 138 KB
│   └── suya_bg.wasm.d.ts  ← for TypeScript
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
├── room.mjs          ← measures how much stack a program uses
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
├── suya/             ← your language, copied in
│   ├── Cargo.lock     ← the exact versions, written by Cargo
│   ├── Cargo.toml     ← now makes a library
│   ├── orders.suya    ← functions that remember
│   ├── src/
│   │   ├── ast.rs     ← the shapes in the tree
│   │   ├── env.rs     ← scopes and their names
│   │   ├── error.rs   ← a mistake and its line
│   │   ├── interp.rs  ← walks the tree, 500 calls deep at most
│   │   ├── lexer.rs   ← cuts the text into words
│   │   ├── lib.rs     ← the door for JavaScript
│   │   ├── parser.rs  ← builds the tree
│   │   ├── tests.rs   ← programs and mistakes
│   │   ├── token.rs   ← the kinds of words
│   │   └── value.rs   ← what a name can hold
│   └── target/        ← Cargo's own work, safe to delete
├── suya.html         ← the page where people type programs
├── suya.sh           ← builds the language and its glue
├── suya.test.mjs     ← checks the language from JavaScript
├── target/           ← Cargo's own work, safe to delete
├── wasi.mjs          ← runs shop.wasm in Node
└── worker.mjs        ← runs programs beside the page
```

## Check your understanding
<!-- bite: 437bdf7d-eaed-430a-ac18-7271ff184e7a -->

Try each one before you open the answer.

1. <!-- q: mcq id="a17a8fad" -->
   A page starts a long calculation in a Web Worker. What can the visitor do while it runs?

   - [ ] Nothing, the page is frozen
   - [x] Scroll, type and press buttons
   - [ ] Only close the page

   <details><summary>Answer</summary>

   The worker runs beside the page, so the page stays free.

   </details>

2. <!-- q: mcq id="e0ed557e" -->
   A worker has finished a sum. How does the answer get onto the page?

   - [ ] The worker writes it into the page itself
   - [x] The worker sends a message, and the page shows it
   - [ ] The page reads the worker's variables

   <details><summary>Answer</summary>

   A worker can't touch the page. The two only send each other messages, with `postMessage`.

   </details>

3. <!-- q: gap id="ebafb85e" answers="interpreter" -->
   A program that reads another program and carries out its instructions directly is called an ___.

   <details><summary>Answer</summary>

   An **interpreter**. Suya is one.

   </details>

4. <!-- q: open id="3f204cb2" -->
   A module crashed because its stack was full. A friend catches the error in JavaScript, and goes on using the same module. Why is that a bad idea, and what should they do?

   <details><summary>Answer</summary>

   Model answer: the crash stopped the module in the middle of its work, so its stack was never emptied. The next call can crash too, even a tiny one. They should throw the module away and start a new one, for example with a new worker.

   </details>

## Check your understanding: worked problems
<!-- bite: 7ce8c803-5c41-409a-8d50-9ddd827c6f76 -->

1. <!-- q: exact id="24b6b575" answer="22664" accept="22,664" -->
   The first call of a function takes 1,064 bytes of stack, and each call after it takes 432. How many bytes do 51 calls need?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{bytes} &= \text{first} + \text{each} \times (\text{calls} - 1) &&\text{put the values in} \\
   \text{bytes} &= 1064 + 432 \times (51 - 1) &&\text{subtract} \\
   \text{bytes} &= 1064 + 432 \times 50 &&\text{multiply} \\
   \text{bytes} &= 1064 + 21600 &&\text{add} \\
   \text{bytes} &= 22664
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="30b731e2" answer="31" -->
   A stack has 10,000 bytes. The first call takes 1,000, and each call after it takes 300. How many calls fit?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{calls} &= \frac{\text{room} - \text{first}}{\text{each}} + 1 &&\text{put the values in} \\
   \text{calls} &= \frac{10000 - 1000}{300} + 1 &&\text{subtract} \\
   \text{calls} &= \frac{9000}{300} + 1 &&\text{divide} \\
   \text{calls} &= 30 + 1 &&\text{add} \\
   \text{calls} &= 31
   \end{aligned}
   $$

   </details>

3. <!-- q: exact id="d9f17d2b" answer="73" -->
   A stack has 65,536 bytes. The first call takes 536, and each call after it takes 900. How many whole calls fit?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{calls} &= \frac{\text{room} - \text{first}}{\text{each}} + 1 &&\text{put the values in} \\
   \text{calls} &= \frac{65536 - 536}{900} + 1 &&\text{subtract} \\
   \text{calls} &= \frac{65000}{900} + 1 &&\text{divide, and drop the part of a call} \\
   \text{calls} &= 72 + 1 &&\text{add} \\
   \text{calls} &= 73
   \end{aligned}
   $$

   </details>

## Flashcards
<!-- bite: 982e5d3d-7354-4681-94e6-bd39d9f68b89 -->

1. <!-- card: id="907b321a" --> What is an interpreter?

   <details><summary>Answer</summary>

   A program that reads another program and carries out its instructions directly.

   </details>

2. <!-- card: id="a96f93d8" --> What is a Web Worker?

   <details><summary>Answer</summary>

   A script that runs in the background, separately from the page that started it.

   </details>

3. <!-- card: id="697b2aa2" --> How do a page and its worker talk to each other?

   <details><summary>Answer</summary>

   With messages: `postMessage` sends one, and `onmessage` runs when one arrives.

   </details>

4. <!-- card: id="08393e11" --> What does `worker.terminate()` do?

   <details><summary>Answer</summary>

   It stops the worker at once, even in the middle of an endless loop.

   </details>

5. <!-- card: id="aa7718a9" --> Why start a new module after a stack overflow?

   <details><summary>Answer</summary>

   The old one stopped halfway, and its stack stays full. Even a tiny call can crash it again.

   </details>

## Practice — independent task
<!-- bite: b57ac3a4-6732-4f96-bf65-71efaf14a930 -->

Make the page something that you'd show a friend. Three things are missing, and this time you get no code:

1. **Examples.** A menu with at least two programs of your own. Choosing one puts it into the box.
2. **A stopwatch.** When a program ends well, the page says how long it took, such as "Done in 12 ms".
3. **A memory.** Close the page and open it again, and your last program is still there.

Hints, if you're stuck: `<select>` has an `onchange`. `performance.now()` is the stopwatch from the race. `localStorage.setItem` and `getItem` keep a text in the browser.

**Done when** all three work, a program with a mistake still shows its line number, **Stop** still stops `while true {}`, and all your tests pass.

## Before moving on
<!-- bite: 5a4a7b47-cd85-486c-a5d6-0e28ed770338 -->

You're ready when you can follow one `print` from the program in the box to the line on the page, and name everything it passes through.

That's the end of WebAssembly. You typed 41 bytes by hand, and now a language of your own runs in a page.

**Next:** [[compilers/index|Compilers]]. Suya walks along its tree again and again, and that's slow. A compiler would turn the tree into instructions once. You know what those instructions look like in WebAssembly, so your language could write them itself.

## Related
<!-- bite: 363e9cbe-b607-4264-84e7-01c73fd41218 -->

- [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]]: how Suya was made, step by step.
- [[languages/17-webassembly/06-in-a-page/index|In a Page, and When It's Slower]]: loading a module well, and measuring it.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: 2d24006a-7cdc-49be-a352-655ab35aa956 -->

**Level:** Intermediate. Lesson 8 of 8 on WebAssembly. **Checked** on 2026-12-25 with Rust 1.96.0, wasm-bindgen 0.2.131, Node 26.15 and Firefox 162 on Linux. All output and screenshots are real, and the practice task was written and run. The bytes for each call can change with another version of Rust, and the depth a browser allows changes from browser to browser. **Not tried:** any other browser, a phone, or putting the page on the web. **Source:** the [wasm-bindgen guide](https://wasm-bindgen.github.io/wasm-bindgen/) and [MDN on Web Workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API).
