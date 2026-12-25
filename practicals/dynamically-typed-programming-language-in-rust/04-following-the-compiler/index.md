---
id: f35d312c-82a2-4058-812d-fbd8bb7844fd
---

# Following the Compiler

**When you add a new kind of piece to a Rust enum, the compiler lists every place that has to learn about it.**

## Before you start
<!-- bite: d887db61-ac99-4842-9aff-852bda3cd51b -->

You need the running interpreter from [[practicals/dynamically-typed-programming-language-in-rust/03-sharing-a-scope/index|Sharing a Scope]].

After this lesson you will be able to:

- add functions and closures by following the compiler's errors;
- put "we are leaving this function" into a type;
- explain why a closure keeps the scope it was made in.

## What a Suya function is made of
<!-- bite: 507a6f87-0226-40f6-87de-271d064404e7 -->

A function is two things together: its code, and the scope it was made in.

> **A closure is a function together with the environment in which it was defined, so that it can use variables from that environment even after the surrounding code has finished.**

The **environment** is the scope: the map of names. So a closure is code with an arrow to the scope where it was born. In Rust we can write exactly that: `Function(Rc<Function>, Env)`.

## Think of it like this
<!-- bite: b48c0929-25cd-47c3-9416-af262f1e90f8 -->

You add a new dish to a restaurant's menu. Now the kitchen needs a recipe, the waiter needs a price, and the cashier needs a button. In most places you find out what you forgot when a customer orders.

Here an inspector walks through the building before opening and hands you the list. That's the Rust compiler with an enum.

Where the picture stops working: the inspector only checks that every place **has** an answer. The answer can still be wrong, so we keep our tests.

## Where we stopped
<!-- bite: 2cdcf053-f527-448b-9d76-cd13607990a1 -->

Suya has names, choices and loops. This is the program we want next, `orders.suya`, where each table keeps its own count:

```text
# One counter for each table. Each one remembers its own number.
fn make_counter(table) {
    let orders = 0;
    fn add() {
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

fn fib(n) {
    if n < 2 { return n; }
    return fib(n - 1) + fib(n - 2);
}
print fib(20);
```

![table_one and table_two are two functions with the same code, and each one points to its own scope: Table 1 has orders = 2 and Table 2 has orders = 1](../../images/suya-closures.svg)

## Step 1: new pieces of the tree
<!-- bite: 06bed683-07a2-4a98-994e-cef26c4303d5 -->

In `src/ast.rs`, add `use std::rc::Rc;` under the first line. Then add this to `Expr`:

```rust
    Call {
        function: Box<Expr>,
        args: Vec<Expr>,
        line: usize,
    },
```

These two to `Stmt`:

```rust
    Fn(Rc<Function>),
    Return(Expr),
```

And this after `Stmt`:

```rust
/// The code of a function: fn add(a, b) { return a + b; }
#[derive(Debug)]
pub struct Function {
    pub name: String,
    pub params: Vec<String>,
    pub body: Vec<Stmt>,
    pub line: usize,
}
```

## Step 2: let the compiler lead
<!-- bite: 7455fd11-d4c2-4098-b332-24beb25c01e3 -->

Now run `cargo check` and read. It gives one error for each `match` that is no longer complete. This is one of them, shortened:

```text
error[E0004]: non-exhaustive patterns: `&Stmt::Fn(_)` and `&Stmt::Return(_)` not covered
  --> src/interp.rs:28:15
   |
28 |         match statement {
   |               ^^^^^^^^^ patterns `&Stmt::Fn(_)` and `&Stmt::Return(_)` not covered
```

> **An exhaustive match is a match that handles every possible value of its type. Rust requires every `match` to be exhaustive.**

**Exhaustive** just means nothing is left out. This is why we never wrote a `_` arm: it would have said "anything else is fine", and this list would be empty.

The next steps clear the errors one by one.

## Step 3: printing a call
<!-- bite: d657affd-9e3c-427f-ba93-4c53b590dabc -->

In `src/ast.rs`, the `match` in `Display` needs an arm for calls:

```rust
            Expr::Call { function, args, .. } => {
                write!(f, "(call {function}")?;
                for arg in args {
                    write!(f, " {arg}")?;
                }
                write!(f, ")")
            }
```

## Step 4: reading functions
<!-- bite: 17b4219a-0508-40da-a11a-e6fd088c3f33 -->

In `src/parser.rs`, put `use std::rc::Rc;` and an empty line at the top, and add `Function` to the names taken from `crate::ast`. In `statement`, add this after the part for `while`:

```rust
        if self.matches("fn") {
            return self.function(line);
        }
        if self.matches("return") {
            if self.matches(";") {
                return Ok(Stmt::Return(Expr::Literal(Value::Nil)));
            }
            let value = self.expression()?;
            self.expect(";")?;
            return Ok(Stmt::Return(value));
        }
```

And this function after `block`:

```rust
    fn function(&mut self, line: usize) -> Result<Stmt, Error> {
        let name = self.name()?;
        self.expect("(")?;
        let mut params = Vec::new();
        while !self.sees(")") {
            params.push(self.name()?);
            if !self.matches(",") {
                break;
            }
        }
        self.expect(")")?;
        let body = self.block()?;
        Ok(Stmt::Fn(Rc::new(Function {
            name,
            params,
            body,
            line,
        })))
    }
```

## Step 4: reading calls
<!-- bite: 298a3678-fc57-4272-9550-af7b196e55b2 -->

At the end of `unary`, change `self.primary()` to `self.call()`. Then add this just above `primary`:

```rust
    /// Reads a value, then any brackets after it: counter()()
    fn call(&mut self) -> Result<Expr, Error> {
        let mut value = self.primary()?;
        while self.sees("(") {
            let line = self.next().line;
            let mut args = Vec::new();
            while !self.sees(")") {
                args.push(self.expression()?);
                if !self.matches(",") {
                    break;
                }
            }
            self.expect(")")?;
            value = Expr::Call {
                function: Box::new(value),
                args,
                line,
            };
        }
        Ok(value)
    }
```

The loop lets a call follow a call: `counter()()` calls whatever `counter()` gave back.

## Step 5: a function is a value
<!-- bite: 2e0119ea-3228-4812-95b1-fa5e7db7108b -->

`src/value.rs` gets a new kind of value. We also have to say what "equal" means now. Two functions are the same only if they share the same code **and** the same scope. Replace the file with this:

```rust
use std::fmt;
use std::rc::Rc;

use crate::ast::Function;
use crate::env::Env;

/// Every kind of value a Suya program can hold.
#[derive(Debug, Clone)]
pub enum Value {
    Nil,
    Bool(bool),
    Number(f64),
    Text(Rc<str>),
    /// A function's code, and the scope it was made in.
    Function(Rc<Function>, Env),
}

impl Value {
    /// Only false and nil count as false.
    pub fn truthy(&self) -> bool {
        !matches!(self, Value::Nil | Value::Bool(false))
    }
}

impl PartialEq for Value {
    fn eq(&self, other: &Value) -> bool {
        match (self, other) {
            (Value::Nil, Value::Nil) => true,
            (Value::Bool(a), Value::Bool(b)) => a == b,
            (Value::Number(a), Value::Number(b)) => a == b,
            (Value::Text(a), Value::Text(b)) => a == b,
            (Value::Function(a, home_a), Value::Function(b, home_b)) => {
                Rc::ptr_eq(a, b) && home_a.same(home_b)
            }
            _ => false,
        }
    }
}

impl fmt::Display for Value {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Value::Nil => write!(f, "nil"),
            Value::Bool(b) => write!(f, "{b}"),
            Value::Number(n) => write!(f, "{n}"),
            Value::Text(text) => write!(f, "{text}"),
            Value::Function(function, _) => write!(f, "<fn {}>", function.name),
        }
    }
}
```

It needs a small helper in `src/env.rs`. Add this inside `impl Env`:

```rust
    pub fn same(&self, other: &Env) -> bool {
        Rc::ptr_eq(&self.0, &other.0)
    }
```

## Step 5: a scope that can't print itself
<!-- bite: 4701531a-602c-49ef-99e7-12ca4d6f57df -->

`Value` derives `Debug`, so `Env` needs `Debug` too. But a scope can hold a function that points back to the same scope. Printing it would go round for ever, so we write our own. In `src/env.rs`, add `use std::fmt;` above `use std::rc::Rc;`, and this at the end:

```rust
/// A scope can hold a function that points back to the scope,
/// so printing the names could go round for ever. We don't try.
impl fmt::Debug for Env {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "Env")
    }
}
```

Remember that circle. We'll meet it again.

## Step 6: return as a value
<!-- bite: 8445f733-2158-4a3f-939f-cbf09c41d913 -->

`return` can sit inside an `if` inside a `while`, and must leave them all. One way is to raise a flag and hope every loop remembers to check it. Rust lets us put it in the type:

```rust
pub enum Flow {
    Next,
    Return(Value),
}
```

Now `exec` gives back a `Flow`. "Carry on" and "we're leaving with this value" can't be confused, and the caller has to look.

## Step 6: the new evaluator
<!-- bite: 511687e6-44eb-4fd9-883f-d095d3652abe -->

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
                    if let Flow::Return(value) = self.exec(body, env)? {
                        return Ok(Flow::Return(value));
                    }
                }
            }
            Stmt::Fn(function) => {
                let value = Value::Function(function.clone(), env.clone());
                env.define(&function.name, value, function.line)?;
            }
            Stmt::Return(value) => return Ok(Flow::Return(self.eval(value, env)?)),
        }
        Ok(Flow::Next)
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
            return fail(line, "only functions can be called");
        };
        let (name, wanted) = (&function.name, function.params.len());
        if args.len() != wanted {
            return fail(
                line,
                format!("{name} needs {wanted} values, but got {}", args.len()),
            );
        }

        let scope = Env::new(Some(home));
        for (param, arg) in function.params.iter().zip(args) {
            let value = self.eval(arg, env)?;
            scope.define(param, value, function.line)?;
        }

        if self.depth == MAX_DEPTH {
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

The new scope in `call` is `Env::new(Some(home))`. It points to where the function was **made**, not where it was called. That one word is what makes closures work.

## Step 7: run it
<!-- bite: 5601d866-2d74-4475-b2aa-cb083ba9fa4d -->

```bash
cargo run orders.suya
```

```text
Table 1: 1
Table 1: 2
Table 2: 1
6765
```

`src/main.rs` stays as it was. Each table keeps its own count, and `fib(20)` works by calling itself.

## Step 8: test it
<!-- bite: ed048498-ffdf-4d06-8d4f-d24cda5cf1c5 -->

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
        ("fn f() {} print f(); print f;", "nil\n<fn f>"),
        (
            "fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();",
            "3",
        ),
        (
            "fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);",
            "6765",
        ),
        (
            "fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
          let a = make(); let b = make(); a(); a(); print a(); print b();",
            "3\n1",
        ),
        (
            "let x = \"outside\"; fn show() { print x; }
          fn go() { let x = \"inside\"; show(); } go();",
            "outside",
        ),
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
        ("fn f(a) {}\nf();", "line 2: f needs 1 values, but got 0"),
    ];
    for (source, want) in tests {
        assert_eq!(mistake(source), want, "{source}");
    }
}
```

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-rust/04-following-the-compiler/labs/rust) beside this lesson.

## Your project so far
<!-- bite: 9b1d4aa1-0689-41db-8413-bd51ea9cc2c0 -->

```text
suya/
├── Cargo.toml      ← the project's name and settings
├── fizzbuzz.suya   ← choices and loops
├── orders.suya     ← functions that remember
├── price.suya      ← your first Suya program
└── src/
    ├── ast.rs      ← the pieces of the tree
    ├── env.rs      ← scopes: where names and values live
    ├── error.rs    ← a mistake, with its line
    ├── interp.rs   ← walks the tree, calls functions
    ├── lexer.rs    ← cuts text into tokens
    ├── main.rs     ← runs a .suya file
    ├── parser.rs   ← builds the tree
    ├── tests.rs    ← checks whole programs
    ├── token.rs    ← what a token is
    └── value.rs    ← what a Suya value can be
```

## Common pitfalls and traps
<!-- bite: 2c3ab02f-d8cf-4a2f-8b4f-59bcd06a600f -->

1. **Pointing the new scope at the caller.** Pass `home`, not `env`.
2. **Letting the compiler write `todo!()` for you.** It builds, then panics when a program gets there.
3. **Working out the arguments in the new scope.** They belong to the caller, so use the caller's `env`.

## Check your understanding
<!-- bite: f74ae8f3-88c1-4d58-8590-90cad561ff3a -->

Try each one before you open the answer.

1. <!-- q: mcq id="6d41fce9" -->
   You add `Stmt::Break` to the enum. What does the compiler do?

   - [ ] Nothing, until a program uses `break`
   - [x] Refuses to build, and shows each `match` on `Stmt` that doesn't handle it
   - [ ] Writes the missing code for you

   <details><summary>Answer</summary>

   It refuses to build. Every `match` must be exhaustive, unless someone wrote a `_` arm, which would hide the problem.

   </details>

2. <!-- q: mcq id="f691635a" -->
   When a Suya function runs, what does its new scope point to?

   - [x] The scope the function was made in
   - [ ] The scope of the code that called it
   - [ ] Nothing

   <details><summary>Answer</summary>

   The scope it was made in, which we called `home`. That is how a counter still finds its own `orders`.

   </details>

3. <!-- q: open id="6dbeac3c" -->
   What does `Flow` do that a true-or-false flag for "a return has happened" doesn't?

   <details><summary>Answer</summary>

   Model answer: it is the answer `exec` gives back, so the caller has to look at it, and it carries the returned value with it. A flag can be forgotten, and the value has to be kept somewhere else.

   </details>

## Practice — independent task
<!-- bite: 7b1f5ff3-df8c-4371-b012-300d6abadef4 -->

Add `break;`, which leaves the nearest `while`. Start by adding one case to `Stmt` and one to `Flow`, then do nothing but follow the compiler's errors.

Decide what `break` outside a loop should do, and test it.

**Done when** `break` works inside an `if` inside a `while`, a `break` outside a loop gives a clear mistake, and you can name each `match` the compiler sent you to.

## Before moving on
<!-- bite: 932be35b-1a47-4e9c-be88-23ffe9d659ec -->

You're ready when you can say why there is no `_` arm in `exec`, and what `home` is.

**Next:** [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|A Full Stack and a Leak]]. All the tests pass. One more test, and the whole program falls over.

## Related
<!-- bite: 56ac62c1-7c35-4592-9caa-a119f63fb383 -->

- [[practicals/dynamically-typed-programming-language-in-go/04-functions-that-remember/index|Functions That Remember]]: the same step in Go.

## About this lesson
<!-- bite: 330ddca3-3301-4ef5-a57d-7f6f190c8615 -->

**Level:** Intermediate. Part 4 of 5 on writing a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed.
