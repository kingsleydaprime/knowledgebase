---
id: d19871c0-723a-45d0-8d45-b1fb6ac06270
---

# A Function Is a Type Too

**When a function can be handed around like a number, its type has to say what goes in and what comes out.**

## Before you start
<!-- bite: f33fcfd8-2b26-4a82-95e8-4669de1d1f15 -->

You need checked functions from [[practicals/statically-typed-programming-language-in-rust/03-a-promise-on-every-path/index|A Promise on Every Path]].

After this lesson you will be able to:

- read and write a type such as `fn(number): text`;
- check functions that take or give back other functions;
- explain how a name made too late can fool a checker.

## What a function type is
<!-- bite: 86598cce-5090-4b3c-a44f-be5e9d342abb -->

In Suya you can put a function behind a name, hand it to another function, or give it back. For that to be safe, we need its type.

> **A function type describes a function by the types of its parameters and the type of its result.**

Take the first line of a function and throw away the names. What's left is its type:

![fn bill(plates: number, price: number): number loses its names bill, plates and price, and becomes fn(number, number): number](../../images/suya-static-fntype.svg)

| Type | What it is |
|---|---|
| `fn(number, number): number` | takes two numbers, gives a number |
| `fn(): text` | takes nothing, gives a text |
| `fn(number)` | takes a number, gives back only `nil` |

## Think of it like this
<!-- bite: 1c5ce084-89d7-4a51-b78b-7d86553046e8 -->

You need someone to drive your bus. You don't ask for a person called Emeka. You ask for anybody with a bus licence. Emeka has one, and so does Aisha. Either can take the seat.

A function type is that licence. It doesn't say who the function is or how it works. It says what it can do.

Where the picture stops working: two drivers with the same licence can drive very differently. The type only promises what goes in and what comes out, not that the work is good.

## Where we stopped
<!-- bite: 7e7c17a7-5d7d-4058-a094-aceca92d08a1 -->

Functions have types inside the checker. But a program can't write such a type yet.

## Step 1: reading it
<!-- bite: 063f89c3-0e5c-4554-9069-f8636915aeb7 -->

In `src/parser.rs`, `type_name` gets a new part, between `nil` and the names. This is the whole function now:

```rust
    /// Reads a type: number, or fn(number, number): number
    fn type_name(&mut self) -> Result<Type, Error> {
        if self.matches("nil") {
            return Ok(Type::Nil);
        }
        if self.matches("fn") {
            self.expect("(")?;
            let mut params = Vec::new();
            while !self.sees(")") {
                params.push(self.type_name()?);
                if !self.matches(",") {
                    break;
                }
            }
            self.expect(")")?;
            return Ok(Type::Function(params, Box::new(self.result()?)));
        }
        let Kind::Name(name) = self.peek().kind.clone() else {
            return self.wanted("a type");
        };
        let line = self.next().line;
        match name.as_str() {
            "number" => Ok(Type::Number),
            "text" => Ok(Type::Text),
            "bool" => Ok(Type::Bool),
            _ => fail(line, format!("I don't know the type {name}")),
        }
    }
```

`type_name` calls itself for each parameter. So a function type can stand inside another one: `fn(fn(number): number, number): number` takes a function and a number.

## Step 1: comparing two of them
<!-- bite: cf5e2fd4-8df6-4ad5-b4a1-fc5ab1c2b7e9 -->

And the checker? It needs nothing new. It already compares types with `==`, and that works for function types too: the same list going in, and the same result coming out.

## Step 2: the counters, with types
<!-- bite: 77d71f6d-d05f-44d4-89bd-bf1c30b4d27f -->

Save this as `orders.suya`:

```text
# One counter for each table. Each one remembers its own number.
fn make_counter(table: text): fn(): text {
    let orders = 0;
    fn add(): text {
        orders = orders + 1;
        return table + ": " + orders;
    }
    return add;
}

let table_one = make_counter("Table 1");
let table_two = make_counter("Table 2");
print table_one();
print table_one();
print table_two();

fn fib(n: number): number {
    if n < 2 { return n; }
    return fib(n - 1) + fib(n - 2);
}
print fib(20);
```

## Step 2: what is new in it
<!-- bite: 96f7b151-14bf-4798-9d4d-0e33f51a4660 -->

Only three lines are different from the dynamic one. `make_counter` takes a text, and gives back an `fn(): text`: a function that takes nothing and gives a text. `add` is exactly such a function, so `return add;` keeps the promise.

```bash
cargo run orders.suya
```

```text
Table 1: 1
Table 1: 2
Table 2: 1
6765
```

![table_one and table_two are two functions with the same code, and each one points to its own scope: Table 1 has orders = 2 and Table 2 has orders = 1](../../images/suya-closures.svg)

And what's the type of `table_one`? Nobody wrote it. The checker worked it out from the call: `fn(): text`.

## Step 3: handing over a function
<!-- bite: 61fd4ad1-f4f0-4ec5-a7f0-9bfb60e64662 -->

A function can take another one:

```text
fn twice(f: fn(number): number, n: number): number {
    return f(f(n));
}
fn add(n: number): number { return n + 5; }
print twice(add, 1);
```

It prints 11, because 1 + 5 is 6, and 6 + 5 is 11.

**Predict:** `twice` doesn't know which function it'll get. How can the checker be sure that `f(f(n))` is fine?

<details><summary>Check</summary>

It reads the licence. `f` takes a number and gives a number. So `f(n)` is a number, and it may go into `f` again. Any function with that type will do.

</details>

## Step 4: a trap
<!-- bite: a7fe45d0-d279-4270-bb69-1056c54621f8 -->

So far it has all gone well. Too well? Save this as `trap.suya`, and read it slowly:

```text
let x = 1;
{
    fn double(): number { return x * 2; }
    print double();
    let x = "rice";
    print double();
}
```

```bash
cargo run trap.suya
```

```text
2
line 3: * needs numbers, but got rice
```

What?! The checker said this program was fine. Then it ran, and a **type** mistake happened. That must never be. If a checker lets such things through, you can't trust it with anything.

## Step 4: what went wrong
<!-- bite: b0e34a83-b9f9-4c4c-95ba-69575c7790d2 -->

Follow the `x` inside `double`.

- **When the checker reads line 3**, there's only one `x`: the one outside, a number. So `x * 2` is fine.
- **When line 6 runs**, `double` looks for `x` again. First in its own block. And by now there **is** an `x` in the block, made on line 5. It's a text.

![The checker reads double when only the outer x, a number, exists. When double runs the second time, its own block has a new x that holds "rice", and it's found first](../../images/suya-static-trap.svg)

The checker and the evaluator were looking at two different names that are both called `x`.

> **A name shadows another when it is declared in an inner scope with the same name as one in an outer scope, so that the outer one can't be seen from there.**

Shadowing itself is fine, and [[practicals/statically-typed-programming-language-in-rust/02-names-that-keep-their-type/index|lesson 2]] allowed it. The trouble is a name that starts to shadow **after** a function has already used the outer one.

## Step 5: two ways out
<!-- bite: 8b0215bc-e5e5-43d7-9a72-0b5dcf1c827c -->

1. **Change the evaluator.** Let it remember which `x` was meant. Many real languages do this.
2. **Refuse the program.** Nobody would miss it. Even a person reading it gets confused.

We take the second. It's small, and every program we accept still does exactly what it did in the dynamic Suya.

So the rule is: **if a function in a block already uses a name from outside, that block can't make the same name any more.**

## Step 6: remember what was borrowed
<!-- bite: 6c925bc8-b280-4e1c-b8d2-94930d055f26 -->

For this, a scope must remember more than its names. In `src/check.rs`, the first lines become:

```rust
use std::collections::{HashMap, HashSet};

use crate::ast::{Expr, Function, Stmt};
use crate::error::{Error, fail};
use crate::types::Type;
use crate::value::Value;

/// The names made in one block, with their types.
#[derive(Default)]
struct Scope {
    names: HashMap<String, Type>,
    /// Is this the inside of a function?
    function: bool,
    /// Names from further out that a function made in this block uses.
    borrowed: HashSet<String>,
}
```

A `HashSet` is a bag of names where each name is there at most once. `#[derive(Default)]` lets us write `Scope::default()` for an empty one.

In `Checker`, the field for the maps and the comment above it become one line, `scopes: Vec<Scope>,`. In `check` and in the arm for `Stmt::Block`, `HashMap::new()` becomes `Scope::default()`. And `function` opens its scope like this:

```rust
        self.scopes.push(Scope {
            function: true,
            ..Scope::default()
        });
```

## Step 6: define and find
<!-- bite: 8c958216-b3ef-48cf-a770-435cd4c26a11 -->

Replace both functions:

```rust
    /// Makes a new name in the innermost scope.
    fn define(&mut self, name: &str, ty: Type, line: usize) -> Result<(), Error> {
        let scope = self.scopes.last_mut().expect("there is always one scope");
        if scope.names.contains_key(name) {
            return fail(line, format!("{name} already exists here"));
        }
        if scope.borrowed.contains(name) {
            return fail(
                line,
                format!("a function here already uses the {name} from outside"),
            );
        }
        scope.names.insert(name.to_string(), ty);
        Ok(())
    }

    /// Finds the type of a name, here or further out.
    fn find(&mut self, name: &str, line: usize) -> Result<Type, Error> {
        let mut left_function = false;
        for scope in self.scopes.iter_mut().rev() {
            if let Some(ty) = scope.names.get(name) {
                return Ok(ty.clone());
            }
            if left_function {
                scope.borrowed.insert(name.to_string());
            }
            left_function = left_function || scope.function;
        }
        fail(line, format!("I don't know the name {name}"))
    }
}
```

`find` still walks outwards. Once it has walked out of a function, it leaves a note in every scope it passes: "a function in here uses `x` from further out". Later, `define` reads the notes.

One detail: the last two lines of the loop. First we write the note, and then we see if this scope was a function. So a function's own scope gets no note for its own search. Only the scopes around it do.

The last `}` in this piece closes the `impl`. Check that you don't have it twice.

## Step 7: test it
<!-- bite: 00dc230d-c4d5-4027-a6fe-670eb612dd68 -->

```bash
cargo run trap.suya
```

```text
line 5: a function here already uses the x from outside
```

Add these at the end of the list in `programs`:

```rust
        (
            "fn make(): fn(): number { let n = 0; fn up(): number { n = n + 1; return n; } return up; }\nlet a = make(); let b = make(); a(); a(); print a(); print b();",
            "3\n1",
        ),
        (
            "fn twice(f: fn(number): number, n: number): number { return f(f(n)); }\nfn add(n: number): number { return n + 5; } print twice(add, 1);",
            "11",
        ),
        (
            "let x = 1; { let x = x + 1; fn f() { print x; } f(); }",
            "2",
        ),
```

And these at the end of the list in `refused_before_running`:

```rust
        (
            "fn f(n: number) {} let g: fn(text) = f;",
            "line 1: g holds fn(text), but got fn(number)",
        ),
        (
            "let x = 1;\n{ fn f(): number { return x * 2; } let x = \"rice\"; print f(); }",
            "line 2: a function here already uses the x from outside",
        ),
        (
            "let x = 1; { { fn f() { print x; } f(); } let x = 2; }",
            "line 1: a function here already uses the x from outside",
        ),
```

## Step 7: what is still allowed
<!-- bite: 914951c4-7730-4679-8d2a-1b2ea853673b -->

`cargo test` says three passed. The last program in the first group is worth a look: `let x = x + 1;` inside a block is still allowed, because no function used the outer `x` before.

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/statically-typed-programming-language-in-rust/04-a-function-is-a-type-too/labs/rust) beside this lesson.

## Your project so far
<!-- bite: 632fb3d7-fc72-4d97-895d-1f5722852eba -->

```text
suya-static/
├── bill.suya
├── fizzbuzz.suya
├── orders.suya     ← functions that give back functions
├── shop.suya
├── trap.suya       ← it fooled the checker once
└── src/
    ├── check.rs    ← remembers borrowed names
    ├── parser.rs   ← reads fn(number): number
    ├── tests.rs
    └── …           ← the rest is as it was
```

## Common pitfalls and traps
<!-- bite: b9860695-33ff-4e61-a47d-e9cb670b0435 -->

1. **Trusting a checker because its own tests pass.** `trap.suya` got through with every test green.
2. **Writing names in a function type.** It's `fn(number): number`, not `fn(n: number): number`.
3. **Mixing up `f` and `f()`.** `return add;` gives back the function. `return add();` calls it, and gives back a text.

## Check your understanding
<!-- bite: ff28604f-2d23-402e-9519-0c70dde22b73 -->

Try each one before you open the answer.

1. <!-- q: exact id="2c6666ab" answer="fn(text, number): bool" accept="fn(text,number): bool|fn(text,number):bool|fn(text, number):bool" -->
   A Suya function begins with `fn fits(name: text, size: number): bool {`. Write its type.

   <details><summary>Answer</summary>

   **fn(text, number): bool**. Take away the names, and keep the rest.

   </details>

2. <!-- q: mcq id="e13507c0" -->
   `greet` has the type `fn(text)`. What does `let answer = greet("Ada");` give `answer`?

   - [ ] A text
   - [x] `nil`
   - [ ] The function itself

   <details><summary>Answer</summary>

   `nil`. There's no result after the brackets, so the function gives back `nil`.

   </details>

3. <!-- q: mcq id="e3bf4861" -->
   Which of these blocks does our checker refuse, if there's an `x` outside?

   - [ ] `{ let x = 2; fn f() { print x; } f(); }`
   - [x] `{ fn f() { print x; } let x = 2; f(); }`
   - [ ] `{ fn f() { let x = 2; print x; } f(); }`

   <details><summary>Answer</summary>

   The second. `f` already uses the outer `x`, and then the block makes an `x` of its own. In the first, `f` uses the block's `x` from the start. In the third, `f` uses its own.

   </details>

4. <!-- q: open id="7bfc2455" -->
   A checker approves a program, and then a type mistake happens while it runs. Why is that worse than a checker that refuses too much?

   <details><summary>Answer</summary>

   Model answer: people stop looking for type mistakes once the checker has said yes. If its yes can be wrong, it's worth nothing. A no that's too strict is annoying, but you see it at once, and you can write the program another way.

   </details>

## Practice — independent task
<!-- bite: b6e56e99-c7d7-423c-a0f7-938ca5c3301a -->

Write a program with discounts, using types everywhere:

1. `make_discount` takes a percentage, and gives back a function that takes a price and gives the new price.
2. `show` takes a text, a price and such a function, and prints a line like `rice: ₦1350`.
3. Use it for 10 per cent off rice at ₦1500, and 50 per cent off soup at ₦800.

Then break it on purpose in three ways, and **before** each run, write down the exact message you expect.

**Done when** it prints `rice: ₦1350` and `soup: ₦400`, and you guessed at least two of the three messages.

## Before moving on
<!-- bite: 40b5e1e4-81a3-40be-b50f-900abfd2dfa7 -->

You're ready when you can explain `trap.suya` to a friend, with a pencil, without looking.

**Next:** [[practicals/statically-typed-programming-language-in-rust/05-what-is-left-and-the-price/index|What's Left, and the Price]]. The checker promises a lot now. So what can the evaluator stop doing? And what does all this safety cost us?

## Related
<!-- bite: 8bfb4c9a-4560-4498-b0ea-e8dce1afd1fe -->

- [[practicals/dynamically-typed-programming-language-in-rust/03-sharing-a-scope/index|Sharing a Scope]]: how the evaluator finds a name.
- [[compilers/04-asts-and-semantic-analysis|ASTs and Semantic Analysis]]: the first way out, called name resolution.

## About this lesson
<!-- bite: 077b93c7-495c-4dad-8566-94dcf0c59753 -->

**Level:** Intermediate, with one hard step. Part 4 of 5 on adding types to a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed. The practice task was solved and run.
