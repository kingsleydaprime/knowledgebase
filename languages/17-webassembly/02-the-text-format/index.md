---
id: 8fab3a49-343c-48cf-b2c9-6e6dd9c73006
---

# The Text Format

**Every WebAssembly module can also be written in words, and a small program turns the words into bytes.**

## Before you start
<!-- bite: dbdaee44-c75e-4c73-bd87-722d0ee23792 -->

You need the `bill` folder from [[languages/17-webassembly/01-a-module-typed-by-hand/index|A Module Typed by Hand]].

After this lesson you will be able to:

- write a module in the text format and turn it into bytes;
- follow the stack by hand through sums, an `if` and a loop;
- say what a trap is, and cause one.

## What the text format is
<!-- bite: 6261f5a7-5908-40de-9af7-cc916f228bf7 -->

We typed 41 bytes to add two numbers. What would a real bill need? Prices times plates, money off for a large order, friends who share. Nobody wants to count bytes for all that. So we write words, and let a tool do the counting.

> **The WebAssembly text format (WAT) is a human-readable form of a WebAssembly module, which is converted to the binary format before it runs.**

Don't let the long sentence scare you. You write `i32.add`, the tool writes `6a`. That's nearly all of it.

It isn't a new language on top. Each word is one instruction, the same ones the machine has. So this is the best place to see how the machine thinks.

## Think of it like this
<!-- bite: 3c36081b-2f6e-4946-a072-c0d091782bbd -->

In a canteen, clean plates stand in one pile. You put a plate on the top, and you take a plate from the top. You can't pull one out of the middle.

WebAssembly keeps its numbers in a pile like that. "Add" means: take the two top numbers off, and put their sum on.

Where the picture stops working: a pile of plates may stay there all night. A function has to leave exactly what it promised on the pile. One number too many or too few, and the module is refused.

## Where we stopped
<!-- bite: f1d0d4cb-1c03-4d96-8f4a-cc9fd8cec58b -->

In `bill` there's a module with one function, `add`, that we typed in hex. A page and a Node program both call it. It can add two plates, and that's all.

## Step 1: install the tools
<!-- bite: 31fbdf40-6b68-4806-be8f-f3130e9eb487 -->

We need **wabt**, a set of small tools for WebAssembly. People say "wabbit".

- **Fedora:** `sudo dnf install wabt`
- **Ubuntu or Debian:** `sudo apt install wabt`
- **macOS**, with Homebrew: `brew install wabt`
- **Windows:** download the Windows file from the [wabt releases page](https://github.com/WebAssembly/wabt/releases), unpack it, and add its `bin` folder to your PATH.

Then check it:

```bash
wat2wasm --version
```

```text
1.0.39
```

Your number may be higher. We only tried the Fedora way.

## Step 2: add again, in words
<!-- bite: e87c2f5e-867c-459a-9bd2-d86bf8bead66 -->

Save this as `add.wat`:

```wasm
(module
  (func (export "add") (param $a i32) (param $b i32) (result i32)
    local.get $a
    local.get $b
    i32.add))
```

`param` is a number that goes in, and `result` is what comes out. A name starts with `$`. Now turn it into bytes, and compare them with the ones you typed:

```bash
wat2wasm add.wat -o again.wasm
cmp add.wasm again.wasm && echo same
```

```text
same
```

All 41 bytes are the same. You can go back from bytes to words as well:

```bash
wasm-objdump -d add.wasm
```

```text
add.wasm:	file format wasm 0x1

Code Disassembly:

000022 func[0] <add>:
 000023: 20 00                      | local.get 0
 000025: 20 01                      | local.get 1
 000027: 6a                         | i32.add
 000028: 0b                         | end
```

The names `$a` and `$b` are gone. They were only for us. The machine knows "number 0" and "number 1".

## The stack
<!-- bite: 3c400856-a1ed-42cb-9aba-c5263343e44d -->

The pile has a real name.

> **A stack is a collection where the last item put in is the first one taken out.**

This is `add(1500, 800)`, one instruction at a time:

![After local.get a the stack holds 1500. After local.get b it holds 1500 with 800 on top. After i32.add it holds only 2300](../images/wasm2-stack.svg)

What's left at the end is the result.

The order matters when you subtract. `i32.sub` takes the **lower** number minus the **top** one.

**Predict:** the instructions are `i32.const 9`, `i32.const 4`, `i32.sub`, `i32.const 2`, `i32.mul`. What's left? (`i32.const` puts a fixed number on the stack.)

<details><summary>Check</summary>

**10**. After `i32.sub` the stack holds 9 − 4 = 5. Then 2 goes on top, and 5 × 2 = 10.

</details>

## Step 3: a real bill
<!-- bite: 5903d848-3705-4152-b6f7-ec091e5fb365 -->

Save this as `bill.wat`. Lines that start with `;;` are comments:

```wasm
(module
  ;; The price of some plates. Ten plates or more: 500 naira off.
  (func (export "total") (param $price i32) (param $plates i32) (result i32)
    (local $sum i32)

    local.get $price
    local.get $plates
    i32.mul
    local.set $sum

    local.get $plates
    i32.const 10
    i32.ge_s
    if
      local.get $sum
      i32.const 500
      i32.sub
      local.set $sum
    end

    local.get $sum)

  ;; Friends share a bill: what each one pays, and what is left over.
  (func (export "each") (param $sum i32) (param $people i32) (result i32)
    local.get $sum
    local.get $people
    i32.div_s)

  (func (export "left") (param $sum i32) (param $people i32) (result i32)
    local.get $sum
    local.get $people
    i32.rem_s)

  ;; Put away $step on day 1, twice that on day 2, and so on.
  ;; On which day do you have $goal?
  (func (export "days") (param $goal i32) (param $step i32) (result i32)
    (local $day i32)
    (local $saved i32)

    loop $again
      local.get $day
      i32.const 1
      i32.add
      local.set $day

      local.get $saved
      local.get $day
      local.get $step
      i32.mul
      i32.add
      local.set $saved

      local.get $saved
      local.get $goal
      i32.lt_s
      br_if $again
    end

    local.get $day))
```

```bash
wat2wasm bill.wat
```

It prints nothing, and that's good news. You now have `bill.wasm`, with four functions in 139 bytes.

## Step 3: a place to keep a number
<!-- bite: 827b5861-4851-43f9-85e7-e344acf2a893 -->

Look at `total`. It has something new, `(local $sum i32)`.

1. **Local**: A local is a named place inside a function that holds one number. It starts at 0. `local.set $sum` takes the top number off the stack and keeps it there. `local.get $sum` puts a copy back on the stack.
2. **`i32.ge_s`**: The letters mean "greater or equal". It takes two numbers and puts on 1 for yes, or 0 for no. The `s` means **signed**: numbers below zero count as below zero. With `u`, **unsigned**, no number is below zero. You must write one of the two.
3. **`if` … `end`**: `if` takes one number off. If it's 0, everything up to `end` is skipped.

There's no `if (plates >= 10)` in one piece. First the question leaves a 1 or a 0 on the stack. Then `if` picks it up.

## Worked example 1: ten plates
<!-- bite: 9ef51e25-5dd3-4fb7-95a6-0d9790f8ef4c -->

What does `total(1550, 10)` give?

First `i32.mul`:

$$
\begin{aligned}
\text{sum} &= \text{price} \times \text{plates} &&\text{put the values in} \\
\text{sum} &= 1550 \times 10 &&\text{multiply} \\
\text{sum} &= 15500
\end{aligned}
$$

Then the question: is 10 at least 10? Yes, so `i32.ge_s` leaves 1, and `if` goes in. This is the stack inside it:

![Inside the if: local.get sum puts 15500 on the stack, i32.const 500 puts 500 on top, i32.sub leaves 15000, and local.set sum takes it off](../images/wasm2-total.svg)

$$
\begin{aligned}
\text{sum} &= \text{sum} - 500 &&\text{put the value in} \\
\text{sum} &= 15500 - 500 &&\text{subtract} \\
\text{sum} &= 15000
\end{aligned}
$$

The last `local.get $sum` puts it on the stack as the result: **15000**.

## Worked example 2: three plates
<!-- bite: 5cede815-5b07-4596-90e4-626832db8612 -->

What does `total(1550, 3)` give?

$$
\begin{aligned}
\text{sum} &= \text{price} \times \text{plates} &&\text{put the values in} \\
\text{sum} &= 1550 \times 3 &&\text{multiply} \\
\text{sum} &= 4650
\end{aligned}
$$

Now the question: is 3 at least 10?

![The question whether 3 is 10 or more: 3 goes on the stack, then 10, i32.ge_s leaves 0 for no, and if takes the 0 and skips its lines](../images/wasm2-if.svg)

The 0 makes `if` skip its lines, so nothing is taken away. The answer is **4650**.

## A loop
<!-- bite: 01b202c6-7dc7-48d9-8e9a-a3372c65113d -->

`days` answers a saver's question. You put away ₦100 on day 1, ₦200 on day 2, ₦300 on day 3, and so on. On which day do you have ₦1,000? The program just tries, day after day.

A `loop` in WebAssembly doesn't go round by itself. It's only a place with a name, that you may jump back to:

![br_if again jumps up to the word loop when it takes a 1. With a 0 the program carries on after end](../images/wasm2-loop.svg)

`br_if` takes a number off the stack. If it's not 0, it jumps ("br" comes from *branch*). If it's 0, the program walks on, past `end`.

So the loop always runs at least once: `days(0, 100)` is 1, not 0. And a loop can also run forever. `days(5000, 0)` saves nothing, day after day, and we had to stop it ourselves. In a page, it would freeze the tab.

## Worked example 3: saving up
<!-- bite: 56537725-4fa1-437c-b502-4cd110de3aa7 -->

What does `days(1000, 100)` give? Go round once for each row:

| `$day` | put away today | `$saved` | less than 1000? |
|---|---|---|---|
| 1 | 1 × 100 = 100 | 0 + 100 = 100 | yes, go again |
| 2 | 2 × 100 = 200 | 100 + 200 = 300 | yes, go again |
| 3 | 3 × 100 = 300 | 300 + 300 = 600 | yes, go again |
| 4 | 4 × 100 = 400 | 600 + 400 = 1000 | no, carry on |

![Savings after each day: 100, 300, 600 and 1000. The bar of day 4 reaches the goal of 1000](../images/wasm2-days.svg)

1000 isn't **less** than 1000, so the loop ends. The answer is **4**.

**Now you:** what does `days(1001, 100)` give?

<details><summary>Check</summary>

**5**. After day 4 you have 1000, which is less than 1001. So it goes round once more, and `$saved` becomes 1500.

</details>

## Step 4: run it and test it
<!-- bite: 84a231d1-ffed-4e22-a1f4-235826a24c2f -->

Save this as `bill.mjs`, and run it with `node bill.mjs`:

```js
import { readFileSync } from "node:fs";

const { instance } = await WebAssembly.instantiate(readFileSync("bill.wasm"));
const { total, each, left, days } = instance.exports;

console.log("3 plates: ", total(1550, 3));
console.log("10 plates:", total(1550, 10));
console.log("each pays:", each(15000, 7), "and", left(15000, 7), "is left");
console.log("day:      ", days(1000, 100));
```

```text
3 plates:  4650
10 plates: 15000
each pays: 2142 and 6 is left
day:       4
```

`i32.div_s` throws away what's left over, and `i32.rem_s` gives exactly that ("rem" is *remainder*). Now the tests, in `bill.test.mjs`:

```js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const { instance } = await WebAssembly.instantiate(readFileSync("bill.wasm"));
const { total, each, left, days } = instance.exports;

test("under ten plates, no money off", () => assert.equal(total(1550, 9), 13950));
test("at ten plates, 500 off", () => assert.equal(total(1550, 10), 15000));

test("shares and leftovers make the whole bill again", () => {
  assert.equal(each(15000, 7) * 7 + left(15000, 7), 15000);
});
test("nobody can share with zero people", () => {
  assert.throws(() => each(15000, 0), WebAssembly.RuntimeError);
});

test("the goal is reached exactly on day 4", () => assert.equal(days(1000, 100), 4));
test("one naira more needs one day more", () => assert.equal(days(1001, 100), 5));
test("the loop always runs once", () => assert.equal(days(0, 100), 1));
```

`node --test` runs these 7 and the 5 from the last lesson, so look for `pass 12`.

We also broke `bill.wat` in seven ways, one at a time: another discount, `i32.gt_s` in place of `i32.ge_s`, no jump, and so on. The tests noticed all seven.

**Lab:** these files are in [`labs/webassembly/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/languages/17-webassembly/02-the-text-format/labs/webassembly) beside this lesson.

## Step 5: the page
<!-- bite: 6c8c82bb-cdc8-4271-b086-e72c2d27d6eb -->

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
</style>

<h1>The bill</h1>
<label>Price of a plate <input id="price" type="number" value="1550"></label>
<label>How many plates <input id="plates" type="number" value="10"></label>
<label>People sharing <input id="people" type="number" value="7"></label>
<button id="go">Work it out</button>
<output id="answer"></output>

<script type="module">
  const find = (id) => document.getElementById(id);
  const number = (id) => Number(find(id).value);
  const { instance } = await WebAssembly.instantiateStreaming(fetch("bill.wasm"));
  const { total, each, left } = instance.exports;

  find("go").onclick = () => {
    try {
      const sum = total(number("price"), number("plates"));
      find("answer").textContent = `Total: ₦${sum}`;
      const people = number("people");
      find("answer").textContent += `, each pays ₦${each(sum, people)}, ₦${left(sum, people)} is left`;
    } catch (problem) {
      find("answer").textContent = problem;
    }
  };
</script>
</html>
```

Start the server with `node serve.mjs`, open its address, and press **Work it out**:

![The page in Firefox: price 1550, 10 plates, 7 people. The answer is Total: ₦15000, each pays ₦2142, ₦6 is left](../images/wasm2-page.png)

## Step 6: change the rule
<!-- bite: eeaee193-c41c-43d3-bb53-8f43a0a138f2 -->

Business is good, so a large order now gets ₦1,000 off. In `bill.wat`, change `i32.const 500` to `i32.const 1000`. Run `wat2wasm bill.wat`, and reload the page:

![The same page and the same inputs, but now Total: ₦14500, each pays ₦2071, ₦3 is left](../images/wasm2-changed.png)

The page itself didn't change. The rule lives in the module.

Put the 500 back when you're done. If you forget, the tests will tell you.

## Step 7: share with nobody
<!-- bite: dfaba84f-98b4-4a99-bb67-970c3574a458 -->

Type `0` for the people sharing, and press the button:

![The page with 0 people sharing. The answer line says RuntimeError: integer divide by zero](../images/wasm2-zero.png)

In JavaScript, `15000 / 0` is `Infinity`, and the program carries on. An i32 has no `Infinity`, so WebAssembly stops.

> **A trap is an error that stops a WebAssembly program at once, and is reported to the code that called it.**

The module was fine, and validation had passed it. Only this call was wrong. JavaScript gets a `RuntimeError`, which our `catch` shows. Node says it in other words: `RuntimeError: divide by zero`.

## Break it on purpose
<!-- bite: fdd1566f-a790-4735-9c02-8e7ae19ff63d -->

Before validation in the browser, `wat2wasm` checks your words. Take the line `local.get $b` out of `add.wat`, and run it:

```text
add.wat:4:5: error: type mismatch in i32.add, expected [i32, i32] but got [i32]
    i32.add))
    ^^^^^^^
```

Read it like this: line 4, place 5. `i32.add` wants two numbers on the stack, and there's only one.

Now write `$c` in place of `$b`:

```text
add.wat:4:15: error: undefined local variable "$c"
    local.get $c
              ^^
```

No `.wasm` file is written when there's an error. So the page keeps running the old one, and you can wonder for a long time why nothing changed. Read the terminal first.

## Your project so far
<!-- bite: dfa07446-4231-43dc-be61-2a0df79887c3 -->

```text
bill/
├── add.test.mjs   ← checks add.wasm
├── add.wasm       ← the 41 bytes from lesson 1
├── add.wat        ← the same module in words
├── again.wasm     ← made from add.wat, the same bytes
├── bill.mjs       ← calls the bill in Node
├── bill.test.mjs  ← checks bill.wasm
├── bill.wasm      ← made from bill.wat
├── bill.wat       ← total, shares and savings
├── index.html     ← the page, now for the whole bill
├── make.mjs       ← the bytes you typed in lesson 1
├── run.mjs        ← calls add in Node
└── serve.mjs      ← gives the files to the browser
```

## Check your understanding
<!-- bite: 6ba1b858-85af-4755-989f-45806f3879f8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ecbd5dac" -->
   What does `br_if $again` do when it takes a 0 from the stack, and `$again` is the name of a loop?

   - [ ] It jumps to the top of the loop
   - [x] It does nothing, and the next instruction runs
   - [ ] It stops the module with an error

   <details><summary>Answer</summary>

   0 means no. The program walks on, past the `end` of the loop.

   </details>

2. <!-- q: gap id="0ee99b1f" answers="trap" -->
   A WebAssembly program divides an i32 by zero, and stops at once. This kind of error is called a ___.

   <details><summary>Answer</summary>

   A **trap**. JavaScript sees it as a `RuntimeError`.

   </details>

3. <!-- q: mcq id="f707d8cb" -->
   A function promises one i32 as its result. At its end, two numbers are on the stack. What happens?

   - [ ] The top one is the result
   - [ ] The two are added
   - [x] The module is refused before it runs

   <details><summary>Answer</summary>

   A function must leave exactly what it promised. The check happens before anything runs.

   </details>

4. <!-- q: open id="79687f5f" -->
   You change a rule in a `.wat` file and reload the page, but the page still uses the old rule. The browser keeps no old copies. Name two things to check.

   <details><summary>Answer</summary>

   Model answer: did you run `wat2wasm` after the change? And did it print an error? In both cases the old `.wasm` file is still there, and that's the one the page loads.

   </details>

## Check your understanding: worked problems
<!-- bite: 464e8439-968b-4ee1-b484-bb11242b7c4f -->

1. <!-- q: exact id="1b890b48" answer="70" -->
   What is left on the stack after `i32.const 20`, `i32.const 6`, `i32.sub`, `i32.const 5`, `i32.mul`?

   <details><summary>Answer</summary>

   `i32.sub` takes the lower number minus the top one.

   $$
   \begin{aligned}
   \text{left} &= (20 - 6) \times 5 &&\text{subtract} \\
   \text{left} &= 14 \times 5 &&\text{multiply} \\
   \text{left} &= 70
   \end{aligned}
   $$

   </details>

2. <!-- q: exact id="eaa09aa1" answer="7900" -->
   A function multiplies the price by the plates. If there are 10 plates or more, it then takes 500 off. What does it give for a price of 700 and 12 plates?

   <details><summary>Answer</summary>

   $$
   \begin{aligned}
   \text{sum} &= \text{price} \times \text{plates} - 500 &&\text{put the values in} \\
   \text{sum} &= 700 \times 12 - 500 &&\text{multiply} \\
   \text{sum} &= 8400 - 500 &&\text{subtract} \\
   \text{sum} &= 7900
   \end{aligned}
   $$

   </details>

3. <!-- q: exact id="db555984" answer="3" -->
   A loop adds 1 to `$day`, then adds `$day` × 200 to `$saved`, and goes again while `$saved` is less than 700. Both start at 0. What is `$day` at the end?

   <details><summary>Answer</summary>

   | `$day` | `$saved` | less than 700? |
   |---|---|---|
   | 1 | 0 + 200 = 200 | yes |
   | 2 | 200 + 400 = 600 | yes |
   | 3 | 600 + 600 = 1200 | no |

   So it's **3**.

   </details>

## Flashcards
<!-- bite: 66e754a4-9550-4598-85d0-89d299f19a9a -->

1. <!-- card: id="cd825c54" --> What is a stack?

   <details><summary>Answer</summary>

   A collection where the last item put in is the first one taken out.

   </details>

2. <!-- card: id="a9878350" --> What is a trap in WebAssembly?

   <details><summary>Answer</summary>

   An error that stops the program at once, and is reported to the code that called it.

   </details>

3. <!-- card: id="f3f76314" --> What does `local.set` do to the stack?

   <details><summary>Answer</summary>

   It takes the top number off, and keeps it in the local.

   </details>

4. <!-- card: id="7e4d630b" --> In `i32.sub`, which number is taken away from which?

   <details><summary>Answer</summary>

   The top one is taken away from the one below it.

   </details>

5. <!-- card: id="adc2e09e" --> What does the `_s` in `i32.ge_s` mean?

   <details><summary>Answer</summary>

   Signed: numbers below zero count as below zero.

   </details>

## Practice — independent task
<!-- bite: c43b2de1-bc97-46aa-b2ec-632f08dd0ec3 -->

`days(5000, 0)` never ends. Repair it.

1. Add a test first: `days(5000, 0)` and `days(5000, -10)` should both give 0. **Don't run it yet**, because it would never finish.
2. At the top of `days`, ask if `$step` is less than 1.
3. If it is, put 0 on the stack and leave the function with `return`.

**Done when** `node --test` says `pass 13` and `fail 0`, and it finishes in a moment.

<details><summary>Hint</summary>

`i32.lt_s` asks "is it less than?". Your `if` holds two instructions: `i32.const 0` and `return`.

</details>

## Before moving on
<!-- bite: 912fe547-a6d2-4267-a76f-e2e09f4dc365 -->

You're ready when you can follow `total(100, 10)` on paper, and write down the stack after every instruction.

**Next:** [[languages/17-webassembly/03-memory/index|Memory]]. Our functions only take numbers. A receipt has a name on it and a whole list of prices, and those don't fit on the stack.

## Related
<!-- bite: b14f5555-a41c-47d0-b0ac-3b800f19ad73 -->

- [[dsa/02-data-structures/05-stacks-and-queues|Stacks and Queues]]: the same pile, as a data structure.
- [[assembly/05-branches-and-loops|Branches and Loops]]: jumping on a real chip.
- [[languages/17-webassembly/index|WebAssembly]]: all the lessons of this subject.

## About this lesson
<!-- bite: 79c02db3-1184-4e0e-90b5-a4aab1dca911 -->

**Level:** Beginner to intermediate. Lesson 2 of 8 on WebAssembly. **Checked** on 2026-12-25 with wabt 1.0.39, Node 26.15 and Firefox 162 on Linux. All output and screenshots are real, and the practice task was solved and run. **Not tried:** installing wabt on Ubuntu, macOS or Windows, and any other browser. **Sources:** the [WebAssembly specification](https://webassembly.github.io/spec/core/) and [MDN's page on the text format](https://developer.mozilla.org/en-US/docs/WebAssembly/Guides/Understanding_the_text_format).
