---
id: 29962f47-5cca-41cb-ae51-8896fd11a888
---

# Names That Keep Their Type

**In a statically typed language, a name gets its type once and keeps it for as long as it lives.**

## Before you start
<!-- bite: 44fa2ddf-3e3e-4bb0-b64a-ee401b0d083f -->

You need the checker from [[practicals/statically-typed-programming-language-in-rust/01-a-mistake-nobody-ran/index|A Mistake Nobody Ran]].

After this lesson you will be able to:

- read a type after a name, as in `let price: number = 1500;`;
- work out the type when nobody wrote it;
- check names in blocks, and the question in every `if` and `while`.

## What the type of a name is
<!-- bite: 0c11983e-a5f5-4aa8-ac32-9b7b78a2aaeb -->

In the old Suya, a name was only a label. You could put a number behind it today and a text tomorrow:

```text
let price = 1500;
price = "free";
print price * 2;
```

The value has a type, but the name doesn't. So by looking at `price * 2`, nobody can tell if it's fine. You'd have to follow the whole program.

From now on, the **name** has a type. `price` holds a number, and only ever a number. Then `price * 2` is always fine, and we know it just by reading.

## Think of it like this
<!-- bite: 06f9fcec-03bd-4b4a-817a-aaad5e01c71a -->

Look at the plastic containers in a kitchen. One says "garri", one says "sugar", one says "salt". You can finish the sugar and pour in new sugar. But nobody may pour salt into the one that says "sugar", or your tea will suffer for it.

Who wrote the label? Sometimes you write it. Sometimes you just pour sugar in, and from that day it's the sugar container.

Where the picture stops working: you can wash a container and give it a new label. A name in Suya can't change its type at all.

## Where we stopped
<!-- bite: 44d7e651-ff19-4421-b443-964f7b29eb41 -->

The checker knows about numbers, texts, bools and nil. For a name, it gives up.

## Step 1: reading the label
<!-- bite: 64833296-cef6-4cc2-b3ed-aa505fb20d85 -->

We want to write a colon and a type after a name. The lexer doesn't know the colon yet. In `src/token.rs`, add it to `SYMBOLS`, and make the number 20:

```rust
pub const SYMBOLS: [&str; 20] = [
    "==", "!=", "<=", ">=", "+", "-", "*", "/", "%", "(", ")", "<", ">", "=", "!", "{", "}", ",",
    ";", ":",
];
```

In `src/ast.rs`, add `use crate::types::Type;` above `use crate::value::Value;`. Then `Let` gets a place for the type:

```rust
    Let {
        name: String,
        /// The type after the name, if the program gives one.
        ty: Option<Type>,
        value: Expr,
        line: usize,
    },
```

It's an `Option`, because you may leave the type out.

Give `If` and `While` a `line: usize,` as their last field too. We'll need it to say where a mistake is.

## Step 1: the parser
<!-- bite: a2b142e0-af7d-4350-ba3b-c655e2a869a1 -->

In `src/parser.rs`, add `use crate::types::Type;` in the same place. The part for `let` becomes this:

```rust
        if self.matches("let") {
            let name = self.name()?;
            let ty = if self.matches(":") {
                Some(self.type_name()?)
            } else {
                None
            };
            self.expect("=")?;
            let value = self.expression()?;
            self.expect(";")?;
            return Ok(Stmt::Let {
                name,
                ty,
                value,
                line,
            });
        }
```

## Step 1: the lines, and the type itself
<!-- bite: b12d1825-5e59-4440-a8b8-6de7c2a84a5d -->

Further down in the parser, where `If` and `While` are built, hand over the line:

```rust
            return Ok(Stmt::If {
                cond,
                then,
                otherwise,
                line,
            });
```

```rust
            return Ok(Stmt::While { cond, body, line });
```

And above `// Expressions.`, add a function that reads the type:

```rust
    // Types.

    /// Reads the name of a type, such as number.
    fn type_name(&mut self) -> Result<Type, Error> {
        if self.matches("nil") {
            return Ok(Type::Nil);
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

`number`, `text` and `bool` are not keywords. They only mean a type after a colon. So `let text = "hello";` still works.

## Step 2: the evaluator doesn't care
<!-- bite: 18da785e-e5d4-43f5-bd31-9d465d354c90 -->

Run `cargo check`. The compiler points at `src/interp.rs`: three patterns there don't mention the new fields. The evaluator has no use for them, so we write `..`, which means "and whatever else is in there":

```rust
            Stmt::Let {
                name, value, line, ..
            } => {
```

```rust
            Stmt::If {
                cond,
                then,
                otherwise,
                ..
            } => {
```

```rust
            Stmt::While { cond, body, .. } => {
```

Isn't that strange? We added types to the language, and the part that runs programs ignores them. By the time it starts, the types have already done their job.

## Step 3: scopes that hold types
<!-- bite: f51a475a-2586-4306-abd1-9ed284c90009 -->

The evaluator remembers names in scopes: one map for each block, and it looks from the inside outwards.

![An inner scope with its own name a points out to the outermost scope, so looking for a name starts inside and goes outwards](../../images/suya-scopes.svg)

The checker needs exactly that. But where the evaluator writes "`price` is 1500", the checker writes "`price` is a number".

![While running, the scope holds price = 1500 and name = "rice". While checking, it holds price: number and name: text](../../images/suya-static-scopes.svg)

## Step 3: a simpler kind of scope
<!-- bite: 758a979b-9678-42a7-81fe-df5abb5f8fe5 -->

The checker's scopes are simpler than the evaluator's. It reads the program once, from top to bottom. A block opens, and later it closes. So a plain list is enough: put a map at the end when a block opens, and take it off when it closes. No `Rc`, no `RefCell`.

## Step 4: the new checker
<!-- bite: ad8eab3d-7ae5-4671-a294-cf587a284a2d -->

In `src/check.rs`, replace everything **above** the line `/// The type an operator gives` with this:

```rust
use std::collections::HashMap;

use crate::ast::{Expr, Stmt};
use crate::error::{Error, fail};
use crate::types::Type;
use crate::value::Value;

/// Reads the whole tree before it runs, and refuses it if the types don't fit.
pub struct Checker {
    /// The names we have seen, with their types: one map for each open block.
    scopes: Vec<HashMap<String, Type>>,
}

/// Checks a whole program.
pub fn check(program: &[Stmt]) -> Result<(), Error> {
    let mut checker = Checker {
        scopes: vec![HashMap::new()],
    };
    checker.statements(program)
}

impl Checker {
    fn statements(&mut self, statements: &[Stmt]) -> Result<(), Error> {
        for statement in statements {
            self.statement(statement)?;
        }
        Ok(())
    }

    fn statement(&mut self, statement: &Stmt) -> Result<(), Error> {
        match statement {
            Stmt::Let {
                name,
                ty,
                value,
                line,
            } => {
                let got = self.expr(value)?;
                if let Some(wanted) = ty {
                    fits(name, wanted, &got, *line)?;
                }
                self.define(name, got, *line)
            }
            Stmt::Print(value) | Stmt::Expr(value) | Stmt::Return(value) => {
                self.expr(value)?;
                Ok(())
            }
            Stmt::Block(body) => {
                self.scopes.push(HashMap::new());
                self.statements(body)?;
                self.scopes.pop();
                Ok(())
            }
            Stmt::If {
                cond,
                then,
                otherwise,
                line,
            } => {
                let got = self.expr(cond)?;
                need("if", Type::Bool, &got, *line)?;
                self.statement(then)?;
                match otherwise {
                    Some(otherwise) => self.statement(otherwise),
                    None => Ok(()),
                }
            }
            Stmt::While { cond, body, line } => {
                let got = self.expr(cond)?;
                need("while", Type::Bool, &got, *line)?;
                self.statement(body)
            }
            Stmt::Fn(function) => fail(function.line, "I can't check functions yet"),
        }
    }

    /// Works out the type of an expression, without working out its value.
    fn expr(&mut self, expr: &Expr) -> Result<Type, Error> {
        match expr {
            Expr::Literal(value) => Ok(match value {
                Value::Nil => Type::Nil,
                Value::Bool(_) => Type::Bool,
                Value::Number(_) => Type::Number,
                Value::Text(_) => Type::Text,
                Value::Function(..) => unreachable!("the parser never makes this"),
            }),
            Expr::Var { name, line } => self.find(name, *line),
            Expr::Assign { name, value, line } => {
                let got = self.expr(value)?;
                let wanted = self.find(name, *line)?;
                fits(name, &wanted, &got, *line)?;
                Ok(wanted)
            }
            Expr::Unary { op, right, line } => {
                let wanted = if *op == "!" { Type::Bool } else { Type::Number };
                let got = self.expr(right)?;
                need(op, wanted, &got, *line)
            }
            Expr::Binary {
                left,
                op,
                right,
                line,
            } => {
                let (left, right) = (self.expr(left)?, self.expr(right)?);
                binary(&left, op, &right, *line)
            }
            Expr::Call { line, .. } => fail(*line, "I can't check functions yet"),
        }
    }

    /// Makes a new name in the innermost scope.
    fn define(&mut self, name: &str, ty: Type, line: usize) -> Result<(), Error> {
        let scope = self.scopes.last_mut().expect("there is always one scope");
        if scope.contains_key(name) {
            return fail(line, format!("{name} already exists here"));
        }
        scope.insert(name.to_string(), ty);
        Ok(())
    }

    /// Finds the type of a name, here or further out.
    fn find(&self, name: &str, line: usize) -> Result<Type, Error> {
        for scope in self.scopes.iter().rev() {
            if let Some(ty) = scope.get(name) {
                return Ok(ty.clone());
            }
        }
        fail(line, format!("I don't know the name {name}"))
    }
}
```

And add this at the very end of the file:

```rust
/// A name keeps the type it was made with.
fn fits(name: &str, wanted: &Type, got: &Type, line: usize) -> Result<(), Error> {
    if wanted == got {
        return Ok(());
    }
    fail(line, format!("{name} holds {wanted}, but got {got}"))
}
```

## Step 4: reading define and find
<!-- bite: 8f9a6009-c193-4523-bc7d-8d020cf81104 -->

`define` puts a new name in the innermost map. If the name is already in that same map, it's a mistake, as before.

`find` goes through the maps from the last to the first. That's what `.iter().rev()` means: go through, but in reverse. The first map that has the name wins. If none has it, we say "I don't know the name".

These two messages are old friends. The evaluator already gave them. But it gave them when it reached the line, and now they come before anything runs.

## Step 5: working it out
<!-- bite: 60fa919e-a82b-4854-bec2-fee4f55e09c7 -->

Look at the arm for `Stmt::Let` again:

```rust
            Stmt::Let {
                name,
                ty,
                value,
                line,
            } => {
                let got = self.expr(value)?;
                if let Some(wanted) = ty {
                    fits(name, wanted, &got, *line)?;
                }
                self.define(name, got, *line)
            }
```

For `let price = 1500;` nobody wrote a type. No problem: `got` is `number`, so `price` holds a number. We learned it from the value.

> **Type inference is the working out of a type by the language itself, from the code around it, when the programmer has not written it.**

To **infer** means to work something out from what you can see. You see wet ground, and you infer that it rained.

If you do write the type, `fits` compares the two. So why write it at all? Because then you say what you **meant**. With `let price: number = "1500";` the checker can tell you that you slipped.

## Step 6: a question must be a yes or a no
<!-- bite: 48cb16d7-0bea-4a4d-aa82-c4f664fedb49 -->

The old Suya let you write `if 1500 { … }`. It treated everything except `false` and `nil` as true. Handy, but it hides mistakes. Someone writes `if total` and meant `if total > 0`. With a total of 0, the old Suya says yes!

So now `if` and `while` take only a bool:

```rust
                need("if", Type::Bool, &got, *line)?;
```

It costs you a few more letters. You have to write the question you're really asking.

## Step 7: run it
<!-- bite: c48c70c6-62ce-48ac-8dc6-da0b6ff33dd0 -->

`fizzbuzz.suya` is a program we wrote long before there were any types. If you don't have it, here it is:

```text
# FizzBuzz, with suya and pepper
let i = 1;
while i <= 15 {
    if i % 15 == 0 { print "suya pepper"; }
    else if i % 3 == 0 { print "suya"; }
    else if i % 5 == 0 { print "pepper"; }
    else { print i; }
    i = i + 1;
}
```

```bash
cargo run fizzbuzz.suya
```

It still counts to 15, and we didn't change a letter. The checker worked out that `i` is a number, and that every question gives a bool. Now add this line at the end and run it again:

```text
i = "done";
```

```text
line 10: i holds number, but got text
```

Nothing was counted. Take the line out again.

## Step 8: test it
<!-- bite: 0e383f60-59c3-4452-a838-103c334f668a -->

In `src/tests.rs`, add these at the end of the list in `programs`:

```rust
        ("let a = 1; { let a = 2; print a; } print a;", "2\n1"),
        ("let a = 1; { a = 2; } print a;", "2"),
        ("let price: number = 1500; print price;", "1500"),
        (
            "let x = 1; { let x = \"rice\"; print x; } print x;",
            "rice\n1",
        ),
```

And these at the end of the list in `refused_before_running`:

```rust
        ("let a = 1;\nprint b;", "line 2: I don't know the name b"),
        ("let a = 1; let a = 2;", "line 1: a already exists here"),
        (
            "let price = 5\nprint price;",
            "line 2: expected ; but found print",
        ),
        ("let b = @;", "line 1: I don't know the character '@'"),
        (
            "let price: number = \"free\";",
            "line 1: price holds number, but got text",
        ),
        (
            "let price = 5; price = \"free\";",
            "line 1: price holds number, but got text",
        ),
        (
            "let price: number = nil;",
            "line 1: price holds number, but got nil",
        ),
        (
            "let price: money = 5;",
            "line 1: I don't know the type money",
        ),
        ("if 1 { print 2; }", "line 1: if needs bool, but got number"),
        ("while \"yes\" {}", "line 1: while needs bool, but got text"),
```

Run `cargo test`. Three passed.

Look at the fourth program in the first group: `{ let x = "rice"; … }` inside a block where `x` was a number. Is that allowed? Yes! It's a **new** name in a new block, which happens to be called `x` too. The old `x` is untouched.

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/statically-typed-programming-language-in-rust/02-names-that-keep-their-type/labs/rust) beside this lesson.

## Step 9: what happened to nil
<!-- bite: 39267eba-3912-4dca-ac69-fbd95973e8e5 -->

`let price: number = nil;` is refused. That's a decision, and a big one.

In many languages, "nothing" may hide in every name. Then every line must fear it. The man who added this idea to a language in 1965, Tony Hoare, later called it his "billion-dollar mistake".

In our Suya, if a name says `number`, there's a number in it. Full stop. The bad side: sometimes you really don't know the price yet, and we give you no way to say so. Rust has `Option` for that. We'll come back to it in [[practicals/statically-typed-programming-language-in-rust/05-what-is-left-and-the-price/index|lesson 5]].

## Your project so far
<!-- bite: 8d219e94-db48-4915-8db5-3d21a89e4abb -->

```text
suya-static/
├── fizzbuzz.suya   ← an old program that needed no change
├── shop.suya
└── src/
    ├── ast.rs      ← let has room for a type
    ├── check.rs    ← now knows names and blocks
    ├── interp.rs   ← ignores the types
    ├── parser.rs   ← reads : number
    ├── tests.rs
    ├── token.rs    ← knows the colon
    └── …           ← the rest is as it was
```

## Common pitfalls and traps
<!-- bite: a180ac51-5a06-4317-aa10-2fd7216f5844 -->

1. **Forgetting to take the map off when a block ends.** Names would leak out of their block.
2. **Checking the value after making the name.** In `let x = x + 1;` the second `x` is the one from outside, so the value comes first.
3. **Thinking that a type you didn't write isn't there.** `let price = 1500;` has a type. You just didn't have to say it.

## Check your understanding
<!-- bite: 1dfec3dd-51cd-4521-8d3a-a18fb3fa35a8 -->

Try each one before you open the answer.

1. <!-- q: exact id="065ebf0f" answer="text" accept="a text" -->
   In our Suya, `let label = "₦" + 1500;` has no type written. What type does `label` get?

   <details><summary>Answer</summary>

   **text**. `+` with a text on one side joins, and gives a text.

   </details>

2. <!-- q: mcq id="19914712" -->
   Which program does our checker refuse?

   - [ ] `let a = 1; { let a = "rice"; }`
   - [x] `let a = 1; { a = "rice"; }`
   - [ ] `let a = 1; { a = 2; }`

   <details><summary>Answer</summary>

   The second. Without `let`, it changes the outer `a`, and that one holds a number. The first makes a new name in the block.

   </details>

3. <!-- q: gap id="68bbf060" answers="inference" -->
   When the language works out a type that nobody wrote, that's called type ___.

   <details><summary>Answer</summary>

   Type inference.

   </details>

4. <!-- q: open id="ce83d10c" -->
   The evaluator keeps its scopes in `Rc` and `RefCell`. Why is a plain list of maps enough for the checker?

   <details><summary>Answer</summary>

   Model answer: when a program runs, a function can keep a scope alive after its block has ended. The checker only reads the text once, from top to bottom. When a block closes, nobody will ask for its names again, so its map can go.

   </details>

## Practice — independent task
<!-- bite: a3e0dfe2-29b1-45e7-9150-bcf7e7bb7af1 -->

Make the message for a wrong change more helpful. For this program:

```text
let price = 5;
price = "free";
```

it should say `line 2: price holds number since line 1, but got text`.

1. Let each map remember the line as well as the type: `HashMap<String, (Type, usize)>`.
2. Follow the compiler's errors until it builds.

**Done when** the message is right, and only one old test fails, because it still expects the old words.

## Before moving on
<!-- bite: 6d43debf-2170-41c9-a52f-8becf58413f3 -->

You're ready when you can say what the checker's map holds for `let price = 1500;`, and what the evaluator's map holds.

**Next:** [[practicals/statically-typed-programming-language-in-rust/03-a-promise-on-every-path/index|A Promise on Every Path]]. For names, we could work out the type from the value. For a function, there's no value to look at yet.

## Related
<!-- bite: 12b41521-4345-4cda-816a-68f9064cbd6a -->

- [[languages/03-rust/02-language-fundamentals|Language Fundamentals]]: how Rust itself does the same.
- [[compilers/05-type-systems-and-checking|Type Systems and Checking]]: more on inference.

## About this lesson
<!-- bite: 967b20ae-92f9-47c4-b1c6-26d858d4f3c1 -->

**Level:** Intermediate. Part 2 of 5 on adding types to a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed. The practice task was solved and run.
