---
id: 936a8022-e945-41d0-8549-5b1864463a6e
---

# A Module Typed by Hand

**A complete WebAssembly program can be as small as 41 bytes, and you can type every one of them yourself.**

## Before you start
<!-- bite: f48cd0cb-0f98-437c-aa7a-2b64e030edfc -->

You need Node, from [[languages/13-javascript/01-installing-and-setting-up-javascript|Installing and Setting Up JavaScript]], and a web browser. You should have seen a [[languages/13-javascript/09-functions-scope-and-closures|JavaScript function]] and [[languages/13-javascript/17-promises-and-async-await|await]] before, and a page like the one in [[frontend/01-foundations/00-your-first-web-page|Your First Web Page]]. Nothing else to install.

After this lesson you will be able to:

- say what WebAssembly is, and who checks it;
- make a module byte by byte, and run it in Node and in a page;
- tell which answers `i32` gets wrong, and work them out by hand.

## What WebAssembly is
<!-- bite: 8a07d290-d6af-413d-bb61-806255b3ab46 -->

A web page does its work with JavaScript. But what if you have a program in C or Rust, and you want it in a page? The browser can't read C or Rust. It can read WebAssembly, and those languages can be turned into it. That's how Figma and the web version of Photoshop run in a browser.

> **WebAssembly (Wasm) is a binary instruction format for a stack-based virtual machine.**

Yh, I know. That's a lot of hard words for one line. Let's open them one by one:

- **Binary**: the file is made of bytes, not of words you can read.
- **Instruction format**: it's a list of small orders, such as "add these two".
- **Virtual machine**: a computer that doesn't exist as a box. Node and your browser each act it out.
- **Stack-based**: it works with a pile of numbers. That's the next lesson.

One file of WebAssembly is called a **module**. We'll make one that adds the prices of two plates of food.

## Think of it like this
<!-- bite: ca435dd7-c4cf-44ec-84e9-cdbbb3714977 -->

A food stall gives its cook an order slip. The slip has no sentences on it, only codes: `20`, `6a`, `0b`. Any cook who knows the codes can cook from it, in Lagos or in Kano. And a careful cook reads the whole slip first. If one code makes no sense, they cook nothing at all.

The slip is the module, and the cook is Node or the browser.

Where the picture stops working: a cook works from the slip each time. The browser turns the codes into the instructions of your own computer, and then runs those:

![The bytes in add.wasm are checked by Node or the browser, turned into instructions for this computer, and then add(1500, 800) gives 2300](../images/wasm1-journey.svg)

## Hex in one minute
<!-- bite: 761555c4-5b57-4270-bec7-6a97ec90bc29 -->

A byte is a number from 0 to 255. People who work with bytes write them in **hexadecimal**, or hex for short. It has sixteen digits: `0` to `9`, and then `a` to `f` for 10 to 15.

A byte is always two hex digits. The left one counts sixteens, and the right one counts ones:

$$
\begin{aligned}
\text{byte} &= \text{left} \times 16 + \text{right} &&\text{put in 6a: left is 6, right is a, which is 10} \\
\text{6a} &= 6 \times 16 + 10 &&\text{multiply} \\
\text{6a} &= 96 + 10 &&\text{add} \\
\text{6a} &= 106
\end{aligned}
$$

So `6a` is byte number 106. In WebAssembly it means "add". For more practice, see [[machine-code/02-bits-bytes-words-and-hex|Bits, Bytes, Words and Hex]].

## Step 1: type the module
<!-- bite: 4577431a-8429-4651-b9bc-246642932982 -->

Make a folder called `bill`. Every file of this subject goes in it. Save this as `make.mjs`:

```js
import { writeFileSync } from "node:fs";

// Each pair is one byte. The words after // are for us. The computer never sees them.
const typed = `
  00 61 73 6d                 // the first four bytes of every module
  01 00 00 00                 // version 1
  01 07 01 60 02 7f 7f 01 7f  // types: two numbers go in, one comes out
  03 02 01 00                 // functions: there is one, and it has that type
  07 07 01 03 61 64 64 00 00  // exports: others may call it by the name "add"
  0a 09 01 07 00              // code: one function, 7 bytes long
  20 00                       //   take the first number
  20 01                       //   take the second number
  6a                          //   add them
  0b                          //   end
`;

const pairs = typed.replace(/\/\/.*/g, "").trim().split(/\s+/);
const bytes = Uint8Array.from(pairs, (pair) => parseInt(pair, 16));

writeFileSync("add.wasm", bytes);
console.log(`add.wasm: ${bytes.length} bytes`);
```

`parseInt(pair, 16)` reads a pair as hex. The rest throws away the comments and writes the bytes to a file.

```bash
node make.mjs
```

```text
add.wasm: 41 bytes
```

That file is a whole program. No compiler made it. You did.

## What the 41 bytes say
<!-- bite: aacca86e-054d-4982-ab61-2d4874f0586b -->

![The 41 bytes of add.wasm in seven groups: the mark, the version, types, functions, exports, code, and the four instructions](../images/wasm1-bytes.svg)

After the first two rows come the **sections**. Each one starts with two numbers: which section it is, and how many bytes follow. `01 07` means "section 1, 7 bytes long". So if you take out one byte, you must correct the length too.

- **Types** say what goes in and what comes out. `7f` is the code for **i32**, a whole number kept in 32 bits.
- **Exports** give names to the outside. `61 64 64` are the letters a, d, d.
- **Code** holds the orders: take the first number, take the second, add, end.

**Predict:** which two bytes would you change to call the function `aaa`?

<details><summary>Check</summary>

The two `64`s in the exports row. `64` is `d` and `61` is `a`, so `61 61 61` spells `aaa`.

</details>

## Step 2: run it in Node
<!-- bite: 6f682497-5875-4c38-b12b-93b27c0d60aa -->

Save this as `run.mjs`:

```js
import { readFileSync } from "node:fs";

const { instance } = await WebAssembly.instantiate(readFileSync("add.wasm"));
const { add } = instance.exports;

console.log(add(1500, 800));
```

```bash
node run.mjs
```

```text
2300
```

`WebAssembly` is built into Node and into every modern browser. `instantiate` takes the bytes and gives back an **instance**, a module that's ready to run. Its `exports` hold what the module lets us call.

Now we want to see it in a page.

## Step 3: a small server
<!-- bite: 584d1cbd-0d33-43b7-82bf-db0053857ce3 -->

A page isn't allowed to read files from your disk by itself. It has to ask a server for them. Ours is 25 lines. Save it as `serve.mjs`:

```js
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";

const port = Number(process.argv[2] ?? 8000);
const kinds = { html: "text/html; charset=utf-8", mjs: "text/javascript", wasm: "application/wasm" };

const server = createServer(async (request, response) => {
  const name = request.url === "/" ? "index.html" : request.url.slice(1);
  const kind = kinds[name.split(".")[1]];
  try {
    // Only plain names such as add.wasm, so nobody can ask for a file outside this folder.
    if (!kind || !/^[a-z]+\.[a-z]+$/.test(name)) throw new Error("not ours to give");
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

Two things here matter for us:

1. `application/wasm` tells the browser what kind of file it gets. Without it, the way we load the module below is refused.
2. `no-store` tells the browser not to keep old copies. So when you change the module, a reload shows the new one.

## Step 4: the page
<!-- bite: 5412fc84-757a-46b8-ac4b-78915df375b9 -->

Save this as `index.html`:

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
</style>

<h1>The bill</h1>
<label>First plate, in naira <input id="first" type="number" value="1500"></label>
<label>Second plate, in naira <input id="second" type="number" value="800"></label>
<button id="go">Add</button>
<output id="answer"></output>

<script type="module">
  const find = (id) => document.getElementById(id);
  try {
    const { instance } = await WebAssembly.instantiateStreaming(fetch("add.wasm"));
    find("go").onclick = () => {
      const sum = instance.exports.add(Number(find("first").value), Number(find("second").value));
      find("answer").textContent = `₦${sum}`;
    };
  } catch (problem) {
    find("answer").textContent = problem;
  }
</script>
</html>
```

`instantiateStreaming` does the same as `instantiate`, but it starts while the file is still arriving. If anything goes wrong, `catch` writes the problem on the page, so we can see it.

## Step 4: what you should see
<!-- bite: 229b492b-cc36-4151-bcf1-3b2c304498b6 -->

```bash
node serve.mjs
```

```text
open http://localhost:8000 and press Ctrl+C here to stop
```

Open that address in your browser and press **Add**:

![The page The bill in Firefox: first plate 1500, second plate 800, an Add button, and the answer ₦2300](../images/wasm1-page.png)

The same 41 bytes ran in Node, and now in a page. We changed nothing in them.

The server stays on until you stop it. Press Ctrl+C in its terminal when you're done. If you forget, the next `node serve.mjs` stops with `EADDRINUSE`: the address is still in use.

## Step 4: when you double-click the file
<!-- bite: a4312700-a0b0-4be1-804f-33f3f5884dd1 -->

What if you skip the server, and open `index.html` with a double click? The page appears, and then this:

![The same page opened without a server. In place of an answer it says TypeError: NetworkError when attempting to fetch resource](../images/wasm1-no-server.png)

The address now starts with `file://`. For safety, Firefox doesn't let such a page fetch other files, even from its own folder. Other browsers use other words for this. We only tried Firefox.

The cure is the server from step 3.

## Step 5: change one byte
<!-- bite: 078d8f03-818c-4483-b64a-bed23ac1efca -->

`6a` means add. The next code, `6b`, means subtract. In `make.mjs`, change `6a` to `6b`, then:

```bash
node make.mjs
```

Reload the page and press **Add**:

![The page with the same prices, 1500 and 800, but the answer is now ₦700](../images/wasm1-minus.png)

One byte, and the program does another job. Nobody complained, because `6b` is a perfectly good order. It's just not the one we want on a bill.

Did you still get ₦2300? Then you forgot `node make.mjs`. The page shows what's in `add.wasm`, not what's in `make.mjs`.

## Step 6: a byte that makes no sense here
<!-- bite: 095b6d3c-4fb7-4a79-b5d4-bf2f911d7514 -->

Now put `7f` in the same place, run `node make.mjs`, and reload:

![The page before any click. It says CompileError: wasm validation error: at offset 39: type mismatch: expression has type i32 but expected i64](../images/wasm1-refused.png)

We didn't press the button. The browser read all the bytes, found that they don't fit together, and refused the whole module.

But wasn't `7f` the code for i32? Yes, in the types section. Among the orders, the same byte means "divide two **i64** numbers", which are 64 bits long. Ours are i32, so it doesn't fit. **Offset 39** is the place, counted from 0. It's the byte you changed.

> **Validation is the check of a whole module, before any of it runs, that every instruction gets values of the right type.**

Put `6a` back and run `node make.mjs` again.

## How big can a bill get?
<!-- bite: 55b0ca84-6096-4289-8428-fb19e4b04d3d -->

An i32 has 32 bits, so there are only 4,294,967,296 different ones. Half of them are below zero. What happens at the end?

![The i32 numbers on a line from -2147483648 to 2147483647. One step past the right end leads back to the left end](../images/wasm1-wrap.svg)

It goes round, like the counter of an old car. There's no error. To find the answer:

1. Add the two numbers as usual.
2. If the sum is **above** 2,147,483,647, take away 4,294,967,296.
3. If the sum is **below** −2,147,483,648, add 4,294,967,296.

There's one more surprise. An i32 is a whole number, so `add(1500.75, 800.75)` is 2300. The part after the point is thrown away. If you need kobo, count everything in kobo.

## Worked example 1: a sum that fits
<!-- bite: d4eaffa0-4e94-4ef2-b9e6-808b63c4e7b3 -->

What does `add(1000000000, 500000000)` give?

$$
\begin{aligned}
\text{sum} &= a + b &&\text{put the values in} \\
\text{sum} &= 1{,}000{,}000{,}000 + 500{,}000{,}000 &&\text{add} \\
\text{sum} &= 1{,}500{,}000{,}000
\end{aligned}
$$

That's below 2,147,483,647, so it fits. The answer is **1,500,000,000**.

![On the i32 line, 1,500,000,000 lies between 0 and the right end](../images/wasm1-sum-1.svg)

## Worked example 2: past the top
<!-- bite: 3239443c-1fbc-406e-b791-6cacb53b3401 -->

What does `add(2000000000, 500000000)` give?

$$
\begin{aligned}
\text{sum} &= a + b &&\text{put the values in} \\
\text{sum} &= 2{,}000{,}000{,}000 + 500{,}000{,}000 &&\text{add} \\
\text{sum} &= 2{,}500{,}000{,}000
\end{aligned}
$$

That's above 2,147,483,647, so rule 2 applies.

$$
\begin{aligned}
\text{answer} &= \text{sum} - 4{,}294{,}967{,}296 &&\text{put the sum in} \\
\text{answer} &= 2{,}500{,}000{,}000 - 4{,}294{,}967{,}296 &&\text{subtract} \\
\text{answer} &= -1{,}794{,}967{,}296
\end{aligned}
$$

Two large bills, added up to a debt. The answer is **−1,794,967,296**.

![The sum should land on 2,500,000,000, past the right end of the line. add gives -1,794,967,296, near the left end](../images/wasm1-sum-2.svg)

## Worked example 3: past the bottom
<!-- bite: 6c946d10-40d1-4704-a3d6-1cc387126364 -->

What does `add(-2000000000, -500000000)` give?

$$
\begin{aligned}
\text{sum} &= a + b &&\text{put the values in} \\
\text{sum} &= -2{,}000{,}000{,}000 + (-500{,}000{,}000) &&\text{add} \\
\text{sum} &= -2{,}500{,}000{,}000
\end{aligned}
$$

That's below −2,147,483,648, so rule 3 applies.

$$
\begin{aligned}
\text{answer} &= \text{sum} + 4{,}294{,}967{,}296 &&\text{put the sum in} \\
\text{answer} &= -2{,}500{,}000{,}000 + 4{,}294{,}967{,}296 &&\text{add} \\
\text{answer} &= 1{,}794{,}967{,}296
\end{aligned}
$$

The answer is **1,794,967,296**.

![The sum should land on -2,500,000,000, past the left end of the line. add gives 1,794,967,296, near the right end](../images/wasm1-sum-3.svg)

## Step 7: test it
<!-- bite: fec7e9aa-6a74-4912-9a09-efc64ca5a1bc -->

Save this as `add.test.mjs`:

```js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const bytes = readFileSync("add.wasm");
const { instance } = await WebAssembly.instantiate(bytes);
const { add } = instance.exports;

test("the module is 41 bytes", () => assert.equal(bytes.length, 41));

test("it adds two plates", () => assert.equal(add(1500, 800), 2300));

test("a number below zero works too", () => assert.equal(add(1500, -2000), -500));

test("past the biggest number, it starts again from the bottom", () => {
  assert.equal(add(2147483647, 1), -2147483648);
});

test("the part after the point is thrown away", () => assert.equal(add(1500.75, 800.75), 2300));
```

```bash
node --test
```

The report ends with the counts. These are the two lines to look for:

```text
ℹ pass 5
ℹ fail 0
```

Do the tests notice a wrong module? We put `6b` in again, and got `pass 1` and `fail 4`. The one that still passed is the test that counts 41 bytes.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/01-a-module-typed-by-hand/labs/webassembly) beside this lesson.

## Your project so far
<!-- bite: a308a616-56e6-4d20-a20d-e648b9d4383d -->

```text
bill/
├── add.test.mjs   ← checks the module
├── add.wasm       ← the 41 bytes, made by make.mjs
├── index.html     ← the page
├── make.mjs       ← the bytes as you typed them
├── run.mjs        ← calls add in Node
└── serve.mjs      ← gives the files to the browser
```

## Check your understanding
<!-- bite: 5d76a99f-cdb2-4cb7-9d72-330f1712720d -->

Try each one before you open the answer.

1. <!-- q: mcq id="128c3ef9" -->
   A module has 500 orders. One of them, near the end, gets a value of the wrong type. What does the browser do?

   - [ ] It runs the orders before it, and then stops
   - [x] It refuses the whole module before running anything
   - [ ] It skips that order

   <details><summary>Answer</summary>

   Validation looks at the whole module first. If one order doesn't fit, nothing runs.

   </details>

2. <!-- q: gap id="0470aa09" answers="module;instance" -->
   A file of WebAssembly is called a ___. When it's loaded and ready to run, you have an ___ of it.

   <details><summary>Answer</summary>

   **module**, and then **instance**. `WebAssembly.instantiate` makes the second from the first.

   </details>

3. <!-- q: mcq id="3fade157" -->
   In a module that subtracts, somebody changes the byte for "subtract" to the byte for "add". Both work on two i32 numbers. What happens?

   - [ ] The browser refuses the module
   - [x] The module loads, and gives other answers
   - [ ] The browser puts the old byte back

   <details><summary>Answer</summary>

   Validation checks that the types fit, not that the program does what you meant. Only a test can see that.

   </details>

4. <!-- q: open id="d6a32ae3" -->
   Your friend double-clicks an `index.html` that loads a module, and sees a NetworkError. On your screen it works. What's the difference, and what should your friend do?

   <details><summary>Answer</summary>

   Model answer: your friend's page was opened with a `file://` address, and the browser doesn't let such a page fetch other files. Yours came from a server. Your friend should start a small server and open its `http://localhost` address.

   </details>

## Check your understanding: worked problems
<!-- bite: cc76c314-ab3a-4475-beba-8c006daf7174 -->

1. <!-- q: exact id="139d8a15" answer="79" -->
   What number is the hex byte `4f`? (`f` is 15.)

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{byte} &= \text{left} \times 16 + \text{right} &&\text{put the values in} \\
   \text{4f} &= 4 \times 16 + 15 &&\text{multiply} \\
   \text{4f} &= 64 + 15 &&\text{add} \\
   \text{4f} &= 79
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="e127a53e" answer="-1894967296" accept="-1,894,967,296" -->
   A module adds two i32 numbers. The biggest i32 is 2,147,483,647, and there are 4,294,967,296 different ones. What does it give for 2,100,000,000 + 300,000,000?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{sum} &= a + b &&\text{put the values in} \\
   \text{sum} &= 2{,}100{,}000{,}000 + 300{,}000{,}000 &&\text{add} \\
   \text{sum} &= 2{,}400{,}000{,}000
   \end{aligned}
   $$

   That's past the top, so take away 4,294,967,296.

   $$
   \begin{aligned}
   \text{answer} &= \text{sum} - 4{,}294{,}967{,}296 &&\text{put the sum in} \\
   \text{answer} &= 2{,}400{,}000{,}000 - 4{,}294{,}967{,}296 &&\text{subtract} \\
   \text{answer} &= -1{,}894{,}967{,}296
   \end{aligned}
   $$

   </details>

3. <!-- q: exact id="b256f81e" answer="-3000" -->
   A module adds two i32 numbers. What does it give for 1000 + (−4000)?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{sum} &= a + b &&\text{put the values in} \\
   \text{sum} &= 1000 + (-4000) &&\text{add} \\
   \text{sum} &= -3000
   \end{aligned}
   $$

   It's far from both ends, so nothing goes round.

   </details>

## Flashcards
<!-- bite: fdef1ce7-ec0d-42e6-b48f-98c74d878a4c -->

1. <!-- card: id="dca5affa" --> What is WebAssembly?

   <details><summary>Answer</summary>

   A binary instruction format for a stack-based virtual machine.

   </details>

2. <!-- card: id="33655153" --> What is validation?

   <details><summary>Answer</summary>

   The check of a whole module, before any of it runs, that every instruction gets values of the right type.

   </details>

3. <!-- card: id="7e3a4245" --> What is an i32?

   <details><summary>Answer</summary>

   A whole number kept in 32 bits, from −2,147,483,648 to 2,147,483,647.

   </details>

4. <!-- card: id="49f4cd52" --> What does the exports section of a module do?

   <details><summary>Answer</summary>

   It gives names to the things that code outside the module may use.

   </details>

5. <!-- card: id="f7d1cc2c" --> Why must a server send `application/wasm` for a module?

   <details><summary>Answer</summary>

   `instantiateStreaming` refuses the file if it comes with another kind.

   </details>

## Practice — independent task
<!-- bite: 17dd946b-9a32-4a65-a965-9d6442170a4a -->

Make a second module, `triple.wasm`, with one function called `tri`. It takes **one** i32 and gives back three times that number.

1. Copy `make.mjs` to `triple.mjs`, and write to `triple.wasm`.
2. There's no "times three" byte. Take the same number three times, and add twice.
3. Now one number goes in, so the types change. Then correct every length that your change made wrong.

**Done when** `tri(1500)` gives 4500 in Node, and your file is 43 bytes long.

<details><summary>Hint</summary>

The types row becomes `01 06 01 60 01 7f 01 7f`. The orders are `20 00 20 00 6a 20 00 6a 0b`. Count them, and add 1 for the `00` before them. That's the length of the function. The section is 2 bytes longer than that.

</details>

## Before moving on
<!-- bite: 4ba5d0cd-ea6b-4d26-be59-fbb6930eadb2 -->

You're ready when you can point to the byte that adds, and say what happens if it's `6b`, and if it's `7f`.

**Next:** [[languages/17-webassembly/02-the-text-format/index|The Text Format]]. Typing hex was fun once. Nobody wants to count bytes for a longer program, so next we write the same module in words.

## Related
<!-- bite: ef7bd2b8-d933-4d14-b5c8-1e349d3fc86c -->

- [[machine-code/03-what-an-instruction-is|What an Instruction Is]]: the same idea on a real chip.
- [[compilers/10-bytecode-and-virtual-machines|Bytecode and Virtual Machines]]: how other languages use a machine that isn't there.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: e3caef08-484c-4998-89ce-0d7df988f506 -->

**Level:** Beginner to intermediate. Lesson 1 of 8 on WebAssembly. **Checked** on 2026-12-25 with Node 26.15 and Firefox 162 on Linux. All output and screenshots are real, and the practice task was solved and run. **Not tried:** Chrome, Safari and Edge, whose error messages use other words. **Sources:** the [WebAssembly specification](https://webassembly.github.io/spec/core/) and [MDN](https://developer.mozilla.org/en-US/docs/WebAssembly).
