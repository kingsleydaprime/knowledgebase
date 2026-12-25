---
id: 4d119c3d-4d3d-4ed1-8778-32d1ea137e5f
---

# Sharing a Scope

**A Suya scope has many users who can all change it, so Rust makes us say so out loud.**

## Before you start
<!-- bite: f3510e0c-9f56-4bfb-bd6c-4cfdf25f66f4 -->

You need the parser from [[practicals/dynamically-typed-programming-language-in-rust/02-a-tree-in-boxes/index|A Tree in Boxes]], and `Rc` and `RefCell` from [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers and Interior Mutability]].

After this lesson you will be able to:

- walk a tree with `match` and work out its value;
- explain why a scope needs `Rc<RefCell<…>>`;
- run a real Suya program.

## What an evaluator in Rust is
<!-- bite: 15143192-7504-4cfe-a3f8-3e6cd1ed62d1 -->

The tree `(+ 1 (* 2 3))` says what to do. The evaluator does it: ask the left branch for its value, ask the right branch, then add.

> **A tree-walking interpreter evaluates a program by visiting the nodes of its abstract syntax tree directly.**

A **node** is a piece of the tree. **Visiting** it means running our function on it. In Rust that function is one `match`, with one arm for each kind of piece.

## Think of it like this
<!-- bite: fcc8ea97-911e-4a68-a6cc-b9fdd43b1ac5 -->

A family keeps one shopping list on the fridge. Everybody may read it, and anybody may add to it. Two rules keep the peace: the list stays up as long as someone in the family still needs it, and only one person writes at a time.

`Rc` is the first rule and `RefCell` is the second.

Where the picture stops working: if two people grab the pen, they argue. If two parts of a Rust program do, `RefCell` stops the program with a panic.

## Where we stopped
<!-- bite: 957c9614-4bc7-4fb0-a709-cb0495f7ba8f -->

`parser.rs` gives us a `Vec<Stmt>`. Nothing runs yet.

## Where names live
<!-- bite: fe64d120-02ba-450b-a806-8fa64276c5a4 -->

```text
let a = 1;
{
    let a = 2;
    print a;
}
print a;
```

This must print 2, then 1. So each `{ }` gets its own map of names, with an arrow to the scope outside. To find a name, look in your own map, then follow the arrow.

![The inner scope holds a = 2 and points to the outer scope, which holds a = 1 and price = 1500](../../images/suya-scopes.svg)

## Why one owner isn't enough
<!-- bite: 209ecc57-44a9-44fb-968d-014f3e512163 -->

Who owns the outer scope? The running program uses it, and the inner scope points to it. In the next lesson functions will point to it too, and may still need it after everyone else has left. There is no single owner.

`Rc` solves that. It counts the arrows to a value and frees the value when the count reaches zero.

> **Reference counting is a memory management technique in which each value keeps a count of the references to it and is freed when the count becomes zero.**

But `Rc` only lets you **read**, and `a = 5;` must write. `RefCell` allows writing through a shared arrow, and checks while the program runs that nobody else is using the value at that moment.

![An arrow from the running code and an arrow from an inner scope both lead to one Rc with a count of 2, which holds a RefCell around the map of names](../../images/suya-rust-rc.svg)

## Step 1: scopes
<!-- bite: 02e3a6d1-fd4c-445d-8ea7-e2d946c97970 -->

Save this as `src/env.rs`:

```rust
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

use crate::error::{Error, fail};
use crate::value::Value;

/// A scope: the names made inside it, and the scope around it.
/// Cloning an Env copies the arrow, not the names.
#[derive(Clone)]
pub struct Env(Rc<Scope>);

struct Scope {
    names: RefCell<HashMap<String, Value>>,
    parent: Option<Env>,
}

impl Env {
    pub fn new(parent: Option<Env>) -> Env {
        Env(Rc::new(Scope {
            names: RefCell::new(HashMap::new()),
            parent,
        }))
    }

    /// Makes a new name in this scope.
    pub fn define(&self, name: &str, value: Value, line: usize) -> Result<(), Error> {
        let mut names = self.0.names.borrow_mut();
        if names.contains_key(name) {
            return fail(line, format!("{name} already exists here"));
        }
        names.insert(name.to_string(), value);
        Ok(())
    }

    /// Finds a name here, or in a scope further out.
    pub fn get(&self, name: &str, line: usize) -> Result<Value, Error> {
        if let Some(value) = self.0.names.borrow().get(name) {
            return Ok(value.clone());
        }
        match &self.0.parent {
            Some(parent) => parent.get(name, line),
            None => fail(line, format!("I don't know the name {name}")),
        }
    }

    /// Changes a name that already exists, here or further out.
    pub fn set(&self, name: &str, value: Value, line: usize) -> Result<(), Error> {
        if let Some(slot) = self.0.names.borrow_mut().get_mut(name) {
            *slot = value;
            return Ok(());
        }
        match &self.0.parent {
            Some(parent) => parent.set(name, value, line),
            None => fail(line, format!("I don't know the name {name}")),
        }
    }
}
```

`parent` has no `RefCell`, because a scope's parent never changes. Only `names` does. Make shared things changeable only where you must.

## Step 2: the rules of Suya
<!-- bite: f981e7a2-781f-43a2-b555-e4f380507896 -->

1. Only `false` and `nil` count as false, so `0` counts as true.
2. Text plus anything joins them: `"₦" + 1500` is `₦1500`.
3. Dividing by zero is a mistake.
4. So is a name that doesn't exist, or making the same name twice in one scope.

## Step 3: the evaluator
<!-- bite: ae84abaa-7ece-4161-a8a3-30f3648bc524 -->

Save this as `src/interp.rs`:

```rust
use std::io::Write;

use crate::ast::{Expr, Stmt};
use crate::env::Env;
use crate::error::{Error, fail};
use crate::value::Value;

/// Runs a tree, and sends what it prints to out.
pub struct Interp<W: Write> {
    out: W,
}

impl<W: Write> Interp<W> {
    pub fn new(out: W) -> Self {
        Interp { out }
    }

    /// Does statements in order.
    pub fn run(&mut self, statements: &[Stmt], env: &Env) -> Result<(), Error> {
        for statement in statements {
            self.exec(statement, env)?;
        }
        Ok(())
    }

    /// Does one statement.
    fn exec(&mut self, statement: &Stmt, env: &Env) -> Result<(), Error> {
        match statement {
            Stmt::Let { name, value, line } => {
                let value = self.eval(value, env)?;
                env.define(name, value, *line)?;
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
            } => {
                if self.eval(cond, env)?.truthy() {
                    return self.exec(then, env);
                } else if let Some(otherwise) = otherwise {
                    return self.exec(otherwise, env);
                }
            }
            Stmt::While { cond, body } => {
                while self.eval(cond, env)?.truthy() {
                    self.exec(body, env)?;
                }
            }
        }
        Ok(())
    }

    /// Works out the value of one expression.
    fn eval(&mut self, expr: &Expr, env: &Env) -> Result<Value, Error> {
        match expr {
            Expr::Literal(value) => Ok(value.clone()),
            Expr::Var { name, line } => env.get(name, *line),
            Expr::Assign { name, value, line } => {
                let value = self.eval(value, env)?;
                env.set(name, value.clone(), *line)?;
                Ok(value)
            }
            Expr::Unary { op, right, line } => {
                let right = self.eval(right, env)?;
                match *op {
                    "!" => Ok(Value::Bool(!right.truthy())),
                    _ => Ok(Value::Number(-number(op, &right, *line)?)),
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
                    "and" if !left.truthy() => return Ok(left),
                    "or" if left.truthy() => return Ok(left),
                    _ => {}
                }
                let right = self.eval(right, env)?;
                binary(left, op, right, *line)
            }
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

    let (l, r) = (number(op, &left, line)?, number(op, &right, line)?);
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

/// Checks that a value is a number before we do maths with it.
fn number(op: &str, value: &Value, line: usize) -> Result<f64, Error> {
    match value {
        Value::Number(n) => Ok(*n),
        other => fail(line, format!("{op} needs numbers, but got {other}")),
    }
}
```

Three things to notice:

- **The scope is passed in as `env`.** When a block ends, we simply stop using its scope. There is nothing to put back.
- **`?` is everywhere.** Any step can find a mistake, and it travels up without extra code.
- **There is no `_` arm** in `exec` or `eval`. That looks like a small thing. In the next lesson it will do half our work.

## Step 4: put it together
<!-- bite: 97aa128f-683b-44c7-ac73-2e7e3938c60d -->

Save this as `src/main.rs`:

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

use std::io::Write;
use std::{env as system, fs, process};

/// Takes source code all the way to its output.
fn run(source: &str, out: impl Write) -> Result<(), error::Error> {
    let program = parser::parse(lexer::lex(source)?)?;
    interp::Interp::new(out).run(&program, &env::Env::new(None))
}

fn main() {
    let Some(path) = system::args().nth(1) else {
        eprintln!("usage: cargo run program.suya");
        process::exit(2);
    };
    let source = fs::read_to_string(&path).unwrap_or_else(|problem| {
        eprintln!("{path}: {problem}");
        process::exit(1);
    });
    if let Err(mistake) = run(&source, std::io::stdout()) {
        eprintln!("{mistake}");
        process::exit(1);
    }
}
```

## Step 5: a real program
<!-- bite: c4467075-2cfb-4727-a25f-d10fe4b0495f -->

Count to 15, with one word for multiples of 3, another for multiples of 5, and both for multiples of 15. Save it as `fizzbuzz.suya`:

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

```text
1
2
suya
4
pepper
suya
7
8
suya
pepper
11
suya
13
14
suya pepper
```

Your own language, running. Take a moment.

## Step 6: test it
<!-- bite: e65f8975-04f9-4b71-8528-be37c6ffea64 -->

Replace `src/tests.rs` with this and run `cargo test`:

```rust
use crate::run;

fn output(source: &str) -> String {
    let mut out = Vec::new();
    run(source, &mut out).unwrap();
    String::from_utf8(out).unwrap().trim().to_string()
}

fn mistake(source: &str) -> String {
    run(source, Vec::new()).unwrap_err().to_string()
}

#[test]
fn programs() {
    let tests = [
        ("print 1 + 2 * 3;", "7"),
        ("print \"₦\" + 1500 * 2;", "₦3000"),
        ("let a = 1; { let a = 2; print a; } print a;", "2\n1"),
        ("let a = 1; { a = 2; } print a;", "2"),
        ("print false and 1 / 0;", "false"),
    ];
    for (source, want) in tests {
        assert_eq!(output(source), want, "{source}");
    }
}

#[test]
fn mistakes() {
    let tests = [
        ("let a = 1;\nprint b;", "line 2: I don't know the name b"),
        ("let a = 1; let a = 2;", "line 1: a already exists here"),
        ("print 1 / 0;", "line 1: can't divide by zero"),
        (
            "print \"rice\" * 2;",
            "line 1: * needs numbers, but got rice",
        ),
        (
            "let price = 5\nprint price;",
            "line 2: expected ; but found print",
        ),
        ("let b = @;", "line 1: I don't know the character '@'"),
    ];
    for (source, want) in tests {
        assert_eq!(mistake(source), want, "{source}");
    }
}
```

`run` writes to anything that implements `Write`. The real program gives it the screen, and the tests give it a `Vec`.

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-rust/03-sharing-a-scope/labs/rust) beside this lesson.

## Your project so far
<!-- bite: 311acb08-24a8-403e-a2f6-9e289d9c8418 -->

```text
suya/
├── Cargo.toml      ← the project's name and settings
├── fizzbuzz.suya   ← your first real program
├── price.suya      ← your first Suya program
└── src/
    ├── ast.rs      ← the pieces of the tree
    ├── env.rs      ← scopes: where names and values live
    ├── error.rs    ← a mistake, with its line
    ├── interp.rs   ← walks the tree and does the work
    ├── lexer.rs    ← cuts text into tokens
    ├── main.rs     ← runs a .suya file
    ├── parser.rs   ← builds the tree
    ├── tests.rs    ← checks whole programs
    ├── token.rs    ← what a token is
    └── value.rs    ← what a Suya value can be
```

## Common pitfalls and traps
<!-- bite: e3413205-affc-4f94-82dd-c1dd3748c817 -->

1. **Holding a borrow too long.** If you keep `names.borrow_mut()` while running more Suya code, that code may touch the same scope and panic. We work out the value first, then borrow.
2. **Putting `RefCell` around everything.** The compiler can't check inside it any more, so you find mistakes later.
3. **Adding a `_` arm to quiet the compiler.** You lose the warning you'll want most.
4. **Working out both sides of `and` first.** Then `false and 1 / 0` stops the program.

## Check your understanding
<!-- bite: 47fac306-f2b3-4415-938c-801176e7edb9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b9c16818" -->
   In `Rc<RefCell<HashMap<…>>>`, what does each part add?

   - [x] `Rc` allows many owners, and `RefCell` allows changes through a shared arrow
   - [ ] `Rc` allows changes, and `RefCell` counts the owners
   - [ ] Both make the map safe to use from many threads

   <details><summary>Answer</summary>

   `Rc` counts the owners and `RefCell` allows the changes. Neither works across threads; `Arc` and `Mutex` are for that.

   </details>

2. <!-- q: exact id="329c0f53" answer="7" -->
   In Suya, what does this print?

   ```text
   let n = 4;
   { n = 7; let n = 9; }
   print n;
   ```

   <details><summary>Answer</summary>

   **7.** `n = 7` runs before the inner `let`, so it finds and changes the outer `n`. Then `let n = 9` makes a new one that ends with the block.

   </details>

3. <!-- q: open id="6c2d9594" -->
   What happens if two parts of a program borrow a `RefCell` for writing at the same time, and when do you find out?

   <details><summary>Answer</summary>

   Model answer: the program panics. You find out while it runs, not when it compiles, because `RefCell` moves the borrow check to run time.

   </details>

## Practice — independent task
<!-- bite: a710facf-dd23-450f-bd3e-4431bd21d17d -->

Write `total.suya`, which adds the numbers from 1 to 100 with `while` and prints the total.

Then give `print` several values: `print "Total:", total;` puts a space between them.

**Done when** `total.suya` prints `Total: 5050`, the new `print` has a test, and the old tests pass.

## Before moving on
<!-- bite: 4f2fa373-3510-42e9-ae50-532649bb59e6 -->

You're ready when you can say who points to the outer scope and why no single one of them can own it.

**Next:** [[practicals/dynamically-typed-programming-language-in-rust/04-following-the-compiler/index|Following the Compiler]]. We add functions, and the compiler tells us where.

## Related
<!-- bite: 9c24145f-941e-43a6-bbc3-73109b0396a3 -->

- [[practicals/dynamically-typed-programming-language-in-go/03-running-programs/index|Running Programs]]: the same evaluator, where the garbage collector takes care of sharing.
- [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers and Interior Mutability]]: `Rc` and `RefCell` in full.

## About this lesson
<!-- bite: 206be282-b362-4027-b0b3-c55bfbe011be -->

**Level:** Intermediate. Part 3 of 5 on writing a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed.
