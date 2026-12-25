---
id: 2c813df4-da41-4656-9e05-a6cc98419ac4
---

# What's Left, and the Price

**A checker lets the evaluator do less, and it charges for that by refusing some programs that were fine.**

## Before you start
<!-- bite: ef85ffb2-e7dc-4d84-8f73-cf3d2dcab1eb -->

You need the checker without the trap, from [[practicals/statically-typed-programming-language-in-rust/04-a-function-is-a-type-too/index|A Function Is a Type Too]].

After this lesson you will be able to:

- say which mistakes can still happen while a checked program runs;
- take checks out of the evaluator, and measure what that saves;
- show correct programs that a checker refuses, and say why it must.

## What a sound checker is
<!-- bite: 17134e55-b04d-45b0-b3d3-e3697adcaf56 -->

When the checker says yes, we want to be able to believe it.

> **A type system is sound if no program that it accepts can have a type mistake when it runs.**

**Sound** here means solid, like a sound roof: nothing leaks through. In the last lesson we had a leak, the program `trap.suya`, and we closed it.

If our checker is sound, the evaluator is doing useless work. It still asks before every `*`: "Is this really a number?" We already know. So let's take those questions out, and see what's left.

## Think of it like this
<!-- bite: bc2e03bd-a918-4e39-8fdf-6506404d7aa4 -->

A concert has one gate, and the guard checks every ticket. Inside, nobody asks you again: not at your seat, not at the drinks. Life inside is easy, because the gate is strict.

But the guard is strict with everybody. Your ticket fell in water and the date can't be read? You paid, and you're honest. He still won't let you in.

Where the picture stops working: you can beg a guard. You can't beg a checker.

## Where we stopped
<!-- bite: 9a55991b-76c2-4daa-8d82-731b00da1b14 -->

The checker knows all of Suya. The evaluator still works as if there were no checker.

## Step 1: which mistakes moved?
<!-- bite: 4fed996f-b202-474b-a24b-210253351d24 -->

The dynamic Suya had 18 test programs. Eight of them had a mistake in them. Here's when each one is found now:

| The mistake | Dynamic | Static |
|---|---|---|
| a missing `;` | before running | before running |
| a strange character, `@` | before running | before running |
| a name nobody made | while running | **before running** |
| the same name made twice | while running | **before running** |
| `"rice" * 2` | while running | **before running** |
| a call with too few values | while running | **before running** |
| `1 / 0` | while running | while running |
| calling itself too many times | while running | while running |

Four of them moved. Two didn't, and we know why: they depend on values.

And the ten programs that were fine? Six run without a change. Three needed types in the first line of their functions. One had to be rewritten: `print false and 1 / 0;`, because `and` now wants a bool on both sides.

## Step 2: values that can't be wrong
<!-- bite: dae30eca-6a30-4701-81b0-a0f364cb16d3 -->

In `src/value.rs`, take out the part with `truthy`, and put this in its place:

```rust
/// These two only take out what the checker has already promised is there.
impl Value {
    pub fn bool(&self) -> bool {
        match self {
            Value::Bool(b) => *b,
            other => unreachable!("the checker let {other} through as a bool"),
        }
    }

    pub fn number(&self) -> f64 {
        match self {
            Value::Number(n) => *n,
            other => unreachable!("the checker let {other} through as a number"),
        }
    }
}
```

A `Value` is still an enum, so Rust makes us say what happens in the other cases. `unreachable!` says "we can never get here". If we do, the program crashes loudly.

Is that good? Yes! If our checker has a leak, we want to hear about it.

## Step 2: scopes that can't fail
<!-- bite: d9b75aae-78dc-46e0-bfa1-10e167d88153 -->

A name is always there when we look for it, and never there twice. So in `src/env.rs`, `define`, `get` and `set` don't need a `Result` any more. Replace those three with this:

```rust
    /// Makes a new name in this scope. The checker knows it is new.
    pub fn define(&self, name: &str, value: Value) {
        self.0.names.borrow_mut().insert(name.to_string(), value);
    }

    /// Finds a name here, or in a scope further out.
    pub fn get(&self, name: &str) -> Value {
        if let Some(value) = self.0.names.borrow().get(name) {
            return value.clone();
        }
        self.outside(name).get(name)
    }

    /// Changes a name that already exists, here or further out.
    pub fn set(&self, name: &str, value: Value) {
        if let Some(slot) = self.0.names.borrow_mut().get_mut(name) {
            *slot = value;
            return;
        }
        self.outside(name).set(name, value);
    }

    fn outside(&self, name: &str) -> &Env {
        let parent = self.0.parent.as_ref();
        parent.unwrap_or_else(|| unreachable!("the checker let the name {name} through"))
    }
```

And take out the line `use crate::error::{Error, fail};`.

## Step 3: a lighter evaluator
<!-- bite: b881c4b1-f1b3-443a-ad98-c58880c5366d -->

Replace `src/interp.rs` with this:

```rust
use std::io::Write;

use crate::ast::{Expr, Stmt};
use crate::env::Env;
use crate::error::{Error, fail};
use crate::value::Value;

const MAX_DEPTH: usize = 1000;

/// What a statement tells the code around it to do next.
pub enum Flow {
    Next,
    Return(Value),
}

/// Runs a tree, and sends what it prints to out.
pub struct Interp<W: Write> {
    out: W,
    depth: usize,
}

impl<W: Write> Interp<W> {
    pub fn new(out: W) -> Self {
        Interp { out, depth: 0 }
    }

    /// Does statements in order, and stops early at a return.
    pub fn run(&mut self, statements: &[Stmt], env: &Env) -> Result<Flow, Error> {
        for statement in statements {
            if let Flow::Return(value) = self.exec(statement, env)? {
                return Ok(Flow::Return(value));
            }
        }
        Ok(Flow::Next)
    }

    /// Does one statement.
    fn exec(&mut self, statement: &Stmt, env: &Env) -> Result<Flow, Error> {
        match statement {
            Stmt::Let { name, value, .. } => {
                let value = self.eval(value, env)?;
                env.define(name, value);
            }
            Stmt::Print(value) => {
                let value = self.eval(value, env)?;
                writeln!(self.out, "{value}").expect("could not write the output");
            }
            Stmt::Expr(value) => {
                self.eval(value, env)?;
            }
            Stmt::Block(body) => return self.run(body, &Env::new(Some(env.clone()))),
            Stmt::If {
                cond,
                then,
                otherwise,
                ..
            } => {
                if self.eval(cond, env)?.bool() {
                    return self.exec(then, env);
                } else if let Some(otherwise) = otherwise {
                    return self.exec(otherwise, env);
                }
            }
            Stmt::While { cond, body, .. } => {
                while self.eval(cond, env)?.bool() {
                    if let Flow::Return(value) = self.exec(body, env)? {
                        return Ok(Flow::Return(value));
                    }
                }
            }
            Stmt::Fn(function) => {
                let value = Value::Function(function.clone(), env.clone());
                env.define(&function.name, value);
            }
            Stmt::Return { value, .. } => return Ok(Flow::Return(self.eval(value, env)?)),
        }
        Ok(Flow::Next)
    }

    /// Works out the value of one expression.
    fn eval(&mut self, expr: &Expr, env: &Env) -> Result<Value, Error> {
        match expr {
            Expr::Literal(value) => Ok(value.clone()),
            Expr::Var { name, .. } => Ok(env.get(name)),
            Expr::Assign { name, value, .. } => {
                let value = self.eval(value, env)?;
                env.set(name, value.clone());
                Ok(value)
            }
            Expr::Unary { op, right, .. } => {
                let right = self.eval(right, env)?;
                match *op {
                    "!" => Ok(Value::Bool(!right.bool())),
                    _ => Ok(Value::Number(-right.number())),
                }
            }
            Expr::Binary {
                left,
                op,
                right,
                line,
            } => {
                let left = self.eval(left, env)?;
                // "and" and "or" may finish without looking at the right side.
                match *op {
                    "and" if !left.bool() => return Ok(left),
                    "or" if left.bool() => return Ok(left),
                    _ => {}
                }
                let right = self.eval(right, env)?;
                binary(left, op, right, *line)
            }
            Expr::Call {
                function,
                args,
                line,
            } => self.call(function, args, *line, env),
        }
    }

    fn call(
        &mut self,
        callee: &Expr,
        args: &[Expr],
        line: usize,
        env: &Env,
    ) -> Result<Value, Error> {
        let Value::Function(function, home) = self.eval(callee, env)? else {
            unreachable!("the checker let a call through");
        };

        let scope = Env::new(Some(home));
        for (param, arg) in function.params.iter().zip(args) {
            let value = self.eval(arg, env)?;
            scope.define(&param.name, value);
        }

        if self.depth == MAX_DEPTH {
            let name = &function.name;
            return fail(line, format!("{name} called itself too many times"));
        }
        self.depth += 1;
        let flow = self.run(&function.body, &scope)?;
        self.depth -= 1;

        match flow {
            Flow::Return(value) => Ok(value),
            Flow::Next => Ok(Value::Nil),
        }
    }
}

/// Every operator except the early exits of "and" and "or".
fn binary(left: Value, op: &str, right: Value, line: usize) -> Result<Value, Error> {
    match (op, &left, &right) {
        ("and" | "or", _, _) => return Ok(right),
        ("==", _, _) => return Ok(Value::Bool(left == right)),
        ("!=", _, _) => return Ok(Value::Bool(left != right)),
        ("+", Value::Text(_), _) | ("+", _, Value::Text(_)) => {
            return Ok(Value::Text(format!("{left}{right}").into()));
        }
        _ => {}
    }

    let (l, r) = (left.number(), right.number());
    Ok(match op {
        "+" => Value::Number(l + r),
        "-" => Value::Number(l - r),
        "*" => Value::Number(l * r),
        "/" | "%" if r == 0.0 => return fail(line, "can't divide by zero"),
        "/" => Value::Number(l / r),
        "%" => Value::Number(l % r),
        "<" => Value::Bool(l < r),
        "<=" => Value::Bool(l <= r),
        ">" => Value::Bool(l > r),
        ">=" => Value::Bool(l >= r),
        _ => unreachable!("unknown operator {op}"),
    })
}
```

## Step 3: what went away
<!-- bite: 4f66a353-b4de-4881-99fd-2109f69616e8 -->

Count the places that can still `fail`. There are two: dividing by zero, and calling too deep. Those are the last two rows of our table.

In `call`, two whole checks are gone: "is this a function?" and "did it get the right number of values?". The function `number`, which looked at every value before every sum, is gone too.

```bash
cargo run orders.suya
```

It prints the same as before.

## Step 4: is it faster?
<!-- bite: 76747663-af5c-409d-9fae-ad37d2c7a636 -->

Less work should mean more speed. That's what everybody says about statically typed languages. Let's not believe it, let's measure it. Save this as `fib.suya`:

```text
fn fib(n: number): number {
    if n < 2 { return n; }
    return fib(n - 1) + fib(n - 2);
}
print fib(27);
```

```bash
cargo build --release
time ./target/release/suya fib.suya
```

It calls `fib` more than 600,000 times. We ran each version 25 times and took the middle time:

![Time for fib(27): dynamic Suya 0.188 seconds, with types and all checks kept 0.191, with types and the checks taken out 0.183](../../images/suya-static-speed.svg)

It's about 3% faster. Are you disappointed? We were too.

## Step 4: why so little?
<!-- bite: fd8c1a70-571f-47c9-815b-ca1368797f98 -->

We looked at where the time goes, with a tool called Valgrind that counts the steps a program takes. Nearly half of them, 45%, go into finding names in the maps. `fib`, `n`, `n`, `fib`, again and again. Asking "are you a number?" was never the slow part.

So types alone don't make a language fast. What they do is **know things early**, and a compiler can use that:

- Every value in Suya still carries a label that says "I'm a number". Rust knows the types before running, so its numbers carry no label at all.
- Our checker already knows in which scope each name lives. If it wrote that down, the evaluator wouldn't have to search.

Those are the next steps for a fast language, and they start from what you've built here.

## Step 5: the price
<!-- bite: b58003d1-1fe5-407d-83e6-2b738e7542c6 -->

Now the other side. All of these programs are **correct**. The dynamic Suya runs each one to the end. Our checker refuses them all.

**The mistake that never runs.** Nothing bad would ever happen here:

```text
if false { print "rice" * 2; }
print "fine";
```

**A price we don't know yet.** `price` holds `nil`, and may never hold anything else:

```text
let price = nil;
price = 1500;
print price;
```

**An `if` that covers everything.** You can see that one of the two is always true. The checker can't, because it doesn't look at values:

```text
fn sign(n: number): text {
    if n < 0 { return "-"; }
    if n >= 0 { return "+"; }
}
```

## Step 5: two bigger ones
<!-- bite: fa86e974-1040-4e39-a581-a65da9fbade0 -->

**One function for all types.** `same` works for anything, but we have to pick one type:

```text
fn same(x: number): number { return x; }
print same("rice");
```

**Two functions that need each other.** We read from top to bottom, so `even` can't know `odd` yet:

```text
fn even(n: number): bool { if n == 0 { return true; } return odd(n - 1); }
fn odd(n: number): bool { if n == 0 { return false; } return even(n - 1); }
print even(10);
```

You'll get `line 1: I don't know the name odd`.

## Step 6: why it must be so
<!-- bite: 7eb86e83-cbe7-4ce6-9f57-0ad0f930ca15 -->

Couldn't a cleverer checker accept all of them? Many of them, yes. That's what the big languages do:

| The problem | What Rust has for it |
|---|---|
| a value that may be missing | `Option` |
| one function for all types | generics, such as `fn same<T>(x: T) -> T` |
| functions that need each other | it reads all the first lines before any body |

## Step 6: why the price never goes away
<!-- bite: fbe45722-e08a-4fba-8da5-5616d4936ddc -->

Couldn't we accept **all** correct programs, then? No. To be sure what a program will do, you'd have to run it, and some programs never end. So a checker that always gives an answer must sometimes guess. A sound one guesses "no".

> **A type system is conservative: it refuses some correct programs, so that it never accepts one with a type mistake.**

![All programs, with a smaller area for those without type mistakes, and inside it a still smaller area for those the checker accepts. Between the last two lie the correct programs that are refused](../../images/suya-static-price.svg)

The yellow ring is the price. A better type system makes it thinner. It never goes away.

## Step 7: test it
<!-- bite: 5c4b497e-3087-4248-b5f6-fcc808a80246 -->

Add this at the end of `src/tests.rs`:

```rust
/// Nothing would go wrong in these, but the checker can't know that.
#[test]
fn correct_but_refused() {
    let tests = [
        (
            "if false { print \"rice\" * 2; } print \"fine\";",
            "line 1: * needs number, but got text",
        ),
        (
            "let price = nil; price = 1500; print price;",
            "line 1: price holds nil, but got number",
        ),
        (
            "fn same(x: number): number { return x; } print same(\"rice\");",
            "line 1: same needs number for value 1, but got text",
        ),
        (
            "fn even(n: number): bool { if n == 0 { return true; } return odd(n - 1); }\nfn odd(n: number): bool { if n == 0 { return false; } return even(n - 1); }\nprint even(10);",
            "line 1: I don't know the name odd",
        ),
        (
            "fn sign(n: number): text { if n < 0 { return \"-\"; } if n >= 0 { return \"+\"; } }\nprint sign(5);",
            "line 1: sign gives back text, but it can end without a return",
        ),
    ];
    for (source, want) in tests {
        assert_eq!(suya(source), (String::new(), want.to_string()), "{source}");
    }
}
```

```bash
cargo test
```

```text
test result: ok. 4 passed; 0 failed
```

**Lab:** the finished files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/statically-typed-programming-language-in-rust/05-what-is-left-and-the-price/labs/rust) beside this lesson.

## Step 8: looking for leaks
<!-- bite: 5e2748f6-204f-4419-a7ba-ff14171c1eb6 -->

Is our checker sound? We haven't proved it. But we tried hard to break it.

We wrote a script that makes random Suya programs. It ran each one on the static Suya, and then without its types on the dynamic one. Out of 21,000 programs, the checker accepted about 8,500. All of those printed exactly the same on both.

But wait. Would the script even **notice** a leak? We took one rule out of the checker, the one for `trap.suya`, and ran it again. No difference found! Our random programs were too tame. So we taught the script to make names twice, on purpose. Then it found the leak 18 times in 6,000 programs.

Remember this one: **before you trust a test that finds nothing, break something and see if it shouts.**

## Your project so far
<!-- bite: 0de4d622-284b-47f5-ad2a-fae3d979a483 -->

```text
suya-static/
├── bill.suya
├── fib.suya        ← for measuring
├── fizzbuzz.suya
├── orders.suya
├── shop.suya
├── trap.suya
└── src/
    ├── ast.rs
    ├── check.rs    ← the gate
    ├── env.rs      ← can't fail any more
    ├── error.rs
    ├── interp.rs   ← only two mistakes left in it
    ├── lexer.rs
    ├── main.rs
    ├── parser.rs
    ├── tests.rs    ← also the correct programs we refuse
    ├── token.rs
    ├── types.rs
    └── value.rs
```

## Common pitfalls and traps
<!-- bite: 311fe112-8e23-41c2-90a6-64078262896a -->

1. **Taking out the checks before the checker is finished.** With a leak, the evaluator now crashes instead of giving a message.
2. **Saying "static is faster" without measuring.** Ours gained 3%.
3. **Seeing every refusal as your own mistake.** Sometimes the program was fine, and the checker just couldn't know. Then you write it in another way.

## Check your understanding
<!-- bite: fc4df592-eb7c-46e4-b2f0-23046ae6607b -->

Try each one before you open the answer.

1. <!-- q: mcq id="ff1aa623" -->
   Which mistake can still happen in a Suya program that the checker accepted?

   - [ ] Multiplying a text by a number
   - [x] Dividing by zero
   - [ ] Using a name that doesn't exist

   <details><summary>Answer</summary>

   Dividing by zero. It depends on a value, and the checker only knows types.

   </details>

2. <!-- q: gap id="26375aad" answers="sound;conservative" -->
   A type system that never accepts a program with a type mistake is called ___. One that refuses some correct programs to be safe is called ___.

   <details><summary>Answer</summary>

   Sound, and conservative. Ours is meant to be the first, and it's certainly the second.

   </details>

3. <!-- q: mcq id="4ca36ee1" -->
   After taking the type checks out of the evaluator, `fib(27)` was only 3% faster. Why?

   - [ ] The checker runs again on every call
   - [x] Most of the work was somewhere else, such as finding names
   - [ ] Rust can't make fast programs

   <details><summary>Answer</summary>

   Most of the work was somewhere else. Nearly half of the steps went into finding names in maps. The checker runs only once, before the program.

   </details>

4. <!-- q: open id="403af405" -->
   A friend says: "Your checker refused my program, and my program was right. So your checker is broken." What do you say?

   <details><summary>Answer</summary>

   Model answer: it can refuse a correct program without being broken. It only knows types, not values, so sometimes it can't be sure. Then it says no, because a wrong yes would be worse. It'd be broken if it accepted a program that then had a type mistake.

   </details>

## Practice — independent task
<!-- bite: 2bf70ed7-6701-4083-9bca-3599c45f6f55 -->

Make `even` and `odd` work.

1. In `statements`, first go through the list and `define` every function in it. Then check the statements one by one, as before. `function` doesn't have to define its name any more.
2. Run the tests. Predict which one fails, and why that's good news.
3. Now try this program: `f(); fn f() {}`.

**Done when** `even(10)` prints `true`, and you can explain what happened in point 3, and what you'd have to change to stop it.

<details><summary>Hint</summary>

The checker now knows `f` from the start of the block. When does the evaluator get to know it? You've opened a new leak, and `unreachable!` tells you so.

</details>

## Before moving on
<!-- bite: dcfe39b8-a7b1-4861-9ffe-1471c1335df2 -->

You're ready when you can name two mistakes a type checker can't find, and two correct programs that ours refuses.

**Next:** [[build-your-own-shit/18-your-own-compiler|Your Own Compiler]]. Now that the types are known before running, a compiler can turn the tree into real machine code, with no labels on the values.

## Related
<!-- bite: 4ed08f28-9bff-4097-adcb-897a2abea92a -->

- [[compilers/05-type-systems-and-checking|Type Systems and Checking]]: soundness, inference and generics, in depth.
- [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]]: the same language without types.
- [[languages/03-rust/10-generics-and-trait-bounds|Generics and Trait Bounds]]: how Rust writes one function for many types.

## About this lesson
<!-- bite: 4a52308f-988d-4f30-88c9-e7dfdbbd8124 -->

**Level:** Intermediate. Part 5 of 5 on adding types to a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed. The practice task was solved and run. The times are the middle of 25 runs each, on one laptop on 2026-12-24, so yours will differ. The steps were counted with Valgrind 3.28 on `fib(18)`.
