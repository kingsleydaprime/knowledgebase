---
id: 38741b54-7a68-4db6-bd73-e96a2fd9a33c
---

# A Mistake Nobody Ran

**A type checker reads your program and finds the mistakes in it before the first line runs.**

## Before you start
<!-- bite: f3db90c5-9fa8-4f90-b698-8566e77502ac -->

You need the finished Suya from [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|A Full Stack and a Leak]]. We start from that code, and we won't explain its lexer, parser and evaluator again.

After this lesson you will be able to:

- say what a type checker does that a running program can't;
- work out the type of an expression without working out its value;
- make Suya refuse a program before line 1 runs.

## What a type checker is
<!-- bite: b81f2b1b-3570-4980-9eda-4625e6e90b22 -->

Every value is of some kind. `1500` is a number. `"rice"` is a text. That kind is called its **type**.

Some operations only make sense for some types. You can multiply two numbers. You can't multiply rice.

> **A type checker is a program that works out the type of every expression in the source code, and reports each operation whose types do not fit, without running the code.**

Relax, it's only two jobs. An **expression** is a piece of code that has a value, such as `1500 * 2`. The checker asks what type each one has. Then it asks if those types may meet.

The last words matter most: **without running the code**. Our Suya already complains about `"rice" * 2`. It just complains too late.

## Think of it like this
<!-- bite: 6538b5f4-9a6c-42b7-8dc7-1ee732ecb1e1 -->

You're travelling from Lagos to Abuja by bus. Your ticket has the wrong date on it.

One company checks tickets on the road. You find out at Lokoja, at night, with your bag. The other company checks every ticket at the park, before the engine starts. The mistake is the same. But now you're still at the park, and you can fix it.

Where the picture stops working: the man at the park looks at real tickets. Our checker never sees a real value. It only sees the program's text.

## Where we stopped
<!-- bite: 3178a258-ed34-4392-862e-420159c8599b -->

Suya runs programs with names, choices, loops and functions. Make a copy of that folder, so the old one stays as it is:

```bash
cp -r suya suya-static
cd suya-static
```

You don't have it? Take the finished files from [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/labs/rust) of that lesson.

## Step 1: the mistake that hides
<!-- bite: d4620623-ef35-4adf-ba85-7cb270a707c1 -->

Save this as `shop.suya`:

```text
print "The shop is open.";
if 1 > 2 {
    print "rice" * 2;
}
print "The shop is closed.";
```

```bash
cargo run shop.suya
```

```text
The shop is open.
The shop is closed.
```

No complaint at all! 1 is never greater than 2, so the line with the mistake never runs. And Suya only checks a line when it gets there.

Now think of a real shop. The hidden line could be the one for customers who pay by transfer on a public holiday. The program works for months. Then one day, a customer finds the mistake for you.

## Step 1: where the checker goes
<!-- bite: c7b1da54-b288-4e35-a008-1847b23d618a -->

> **In a statically typed language, types are checked before the program runs. In a dynamically typed language, they are checked while it runs.**

**Static** means standing still: we check while the program is standing still. **Dynamic** means moving. Python and our old Suya are dynamic. Rust and Go are static.

![In the dynamic Suya the tree goes straight to running. In the static Suya it goes through a checker first, which either lets it run or stops it with a mistake](../../images/suya-static-gate.svg)

The checker needs the tree, so it stands after the parser. If it finds a mistake, the evaluator never starts.

## Step 2: a type is a small enum
<!-- bite: aa6cdd01-84fc-4a21-95f6-bad63c083a1b -->

Save this as `src/types.rs`:

```rust
use std::fmt;

/// What kind of value something is. We know it before the program runs.
#[derive(Debug, Clone, PartialEq)]
pub enum Type {
    Nil,
    Bool,
    Number,
    Text,
}

/// Writes a type the way a Suya program does.
impl fmt::Display for Type {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Type::Nil => write!(f, "nil"),
            Type::Bool => write!(f, "bool"),
            Type::Number => write!(f, "number"),
            Type::Text => write!(f, "text"),
        }
    }
}
```

Compare it with `Value` in `src/value.rs`. `Value::Number(1500.0)` says which number. `Type::Number` only says "some number". That's the difference between knowing the answer and knowing what sort of answer it'll be.

`nil` has a type too, also called `nil`. Functions come in [[practicals/statically-typed-programming-language-in-rust/03-a-promise-on-every-path/index|lesson 3]].

## Step 3: types climb up the tree
<!-- bite: d498fe0a-d5d2-473d-b211-6d6194b2ec26 -->

How do we find the type of `"₦" + 1500 * 2`? We start at the bottom of the tree, where it's easy, and climb.

![A tree. 1500 and 2 are numbers, so times gives number. "₦" is text, and text plus number gives text](../../images/suya-static-tree.svg)

1. `1500` is a number, and `2` is a number.
2. `*` takes two numbers and gives a number.
3. `"₦"` is a text.
4. `+` with a text on one side joins, and gives a text.

So the whole thing is a text. Notice that nobody worked out 3000.

**Predict:** in `1500 * 2 > 1000`, which types do `*` and `>` give?

<details><summary>Check</summary>

`*` gives a number. `>` takes two numbers and gives a **bool**, which is `true` or `false`.

</details>

## Step 4: the rules for operators
<!-- bite: f6c97f3e-46e3-4364-bbda-ac71d30b6e14 -->

Now we write down which types may meet. This is where you design your language, so here are our choices:

| Operator | Takes | Gives |
|---|---|---|
| `-` `*` `/` `%` | two numbers | number |
| `<` `<=` `>` `>=` | two numbers | bool |
| `+` | two numbers | number |
| `+` | a text, with a text, a number or a bool | text |
| `and` `or` | two bools | bool |
| `==` `!=` | two of the same type | bool |

`!` takes a bool, and `-` in front of a value takes a number.

This is stricter than before. The old Suya could join `"₦"` and `nil`, and print `₦nil`. Have you ever seen "Dear null" at the top of an email? That's the same mistake, and we refuse it.

## Step 5: the checker
<!-- bite: 5ecee997-f73d-4560-8614-174653c8e007 -->

Save this as `src/check.rs`:

```rust
use crate::ast::{Expr, Stmt};
use crate::error::{Error, fail};
use crate::types::Type;
use crate::value::Value;

/// Reads a whole program before it runs, and refuses it if the types don't fit.
pub fn check(program: &[Stmt]) -> Result<(), Error> {
    for part in program {
        statement(part)?;
    }
    Ok(())
}

fn statement(part: &Stmt) -> Result<(), Error> {
    match part {
        Stmt::Print(value) | Stmt::Expr(value) | Stmt::Return(value) => {
            expr(value)?;
            Ok(())
        }
        Stmt::Block(body) => check(body),
        Stmt::If {
            cond,
            then,
            otherwise,
        } => {
            expr(cond)?;
            statement(then)?;
            match otherwise {
                Some(otherwise) => statement(otherwise),
                None => Ok(()),
            }
        }
        Stmt::While { cond, body } => {
            expr(cond)?;
            statement(body)
        }
        Stmt::Let { line, .. } => fail(*line, "I can't check names yet"),
        Stmt::Fn(function) => fail(function.line, "I can't check functions yet"),
    }
}

/// Works out the type of an expression, without working out its value.
fn expr(part: &Expr) -> Result<Type, Error> {
    match part {
        Expr::Literal(value) => Ok(match value {
            Value::Nil => Type::Nil,
            Value::Bool(_) => Type::Bool,
            Value::Number(_) => Type::Number,
            Value::Text(_) => Type::Text,
            Value::Function(..) => unreachable!("the parser never makes this"),
        }),
        Expr::Unary { op, right, line } => {
            let wanted = if *op == "!" { Type::Bool } else { Type::Number };
            let got = expr(right)?;
            need(op, wanted, &got, *line)
        }
        Expr::Binary {
            left,
            op,
            right,
            line,
        } => {
            let (left, right) = (expr(left)?, expr(right)?);
            binary(&left, op, &right, *line)
        }
        Expr::Var { line, .. } | Expr::Assign { line, .. } => {
            fail(*line, "I can't check names yet")
        }
        Expr::Call { line, .. } => fail(*line, "I can't check functions yet"),
    }
}

/// The type an operator gives, if it can work with these two sides.
fn binary(left: &Type, op: &str, right: &Type, line: usize) -> Result<Type, Error> {
    match (op, left, right) {
        ("==" | "!=", _, _) if left == right => Ok(Type::Bool),
        ("==" | "!=", _, _) => fail(
            line,
            format!("{op} needs the same type on both sides, but got {left} and {right}"),
        ),
        ("+", Type::Text, other) | ("+", other, Type::Text) => match other {
            Type::Text | Type::Number | Type::Bool => Ok(Type::Text),
            _ => fail(line, format!("+ can't join text and {other}")),
        },
        ("and" | "or", _, _) => {
            need(op, Type::Bool, left, line)?;
            need(op, Type::Bool, right, line)
        }
        _ => {
            need(op, Type::Number, left, line)?;
            need(op, Type::Number, right, line)?;
            match op {
                "<" | "<=" | ">" | ">=" => Ok(Type::Bool),
                _ => Ok(Type::Number),
            }
        }
    }
}

/// Something that only works with one type.
fn need(what: &str, wanted: Type, got: &Type, line: usize) -> Result<Type, Error> {
    if wanted == *got {
        return Ok(wanted);
    }
    fail(line, format!("{what} needs {wanted}, but got {got}"))
}
```

## Step 5: reading it
<!-- bite: dceec8f1-84e4-4a6d-a152-c31a74be046a -->

Put `expr` beside `eval` in `src/interp.rs`. They walk the same tree in the same order. But `eval` gives back a `Value`, and `expr` gives back a `Type`.

There's one big difference. Look at the arm for `Stmt::If`. The evaluator picks **one** side. The checker goes through **both**, because it doesn't know which one will run. That's how it finds our hidden mistake.

The `while` is different too. The evaluator may go round a million times. The checker looks at the body once.

`need` does the refusing: "this operator needs a number, but got a text".

For names and functions, the checker honestly says "I can't check that yet". Those are the next lessons.

## Step 6: put it in the way
<!-- bite: e889d4e9-5b72-4d68-b64c-9e2b696f6fb4 -->

In `src/main.rs`, add two lines to the list at the top, so that Rust finds the new files:

```rust
mod check;
mod types;
```

And in `run`, put the checker between the parser and the evaluator:

```rust
        let program = parser::parse(lexer::lex(source)?)?;
        check::check(&program)?;
        interp::Interp::new(out).run(&program, &env::Env::new(None))?;
```

The `?` does all the work. If `check` gives back a mistake, `run` stops there, and the next line never happens.

```bash
cargo run shop.suya
```

```text
line 3: * needs number, but got text
```

"The shop is open." isn't printed any more. The program was refused before line 1 ran. That's what we came for!

## Step 7: test it
<!-- bite: 3f6345b3-b864-4a78-abe5-d57193c8453d -->

The old tests use names and functions, so we start a new list. Replace `src/tests.rs` with this:

```rust
use crate::run;

/// Runs a program. Gives back what it printed, and the mistake that stopped it.
fn suya(source: &str) -> (String, String) {
    let mut out = Vec::new();
    let mistake = match run(source, &mut out) {
        Ok(()) => String::new(),
        Err(mistake) => mistake.to_string(),
    };
    let printed = String::from_utf8(out).unwrap().trim().to_string();
    (printed, mistake)
}

#[test]
fn programs() {
    let tests = [
        ("print 1 + 2 * 3;", "7"),
        ("print \"₦\" + 1500 * 2;", "₦3000"),
        ("print false and 1 / 0 == 0;", "false"),
        ("print 100000; print 3000.0;", "100000\n3000"),
        ("print \"open: \" + true;", "open: true"),
    ];
    for (source, want) in tests {
        assert_eq!(suya(source), (want.to_string(), String::new()), "{source}");
    }
}

/// Each program starts with a print. Nothing may come out of it.
#[test]
fn refused_before_running() {
    let tests = [
        (
            "print \"rice\" * 2;",
            "line 1: * needs number, but got text",
        ),
        (
            "if 1 > 2 { print \"rice\" * 2; }",
            "line 1: * needs number, but got text",
        ),
        ("print -true;", "line 1: - needs number, but got bool"),
        ("print !0;", "line 1: ! needs bool, but got number"),
        (
            "print 1 and true;",
            "line 1: and needs bool, but got number",
        ),
        ("print true + 1;", "line 1: + needs number, but got bool"),
        (
            "print 1 == true;",
            "line 1: == needs the same type on both sides, but got number and bool",
        ),
        ("print \"₦\" + nil;", "line 1: + can't join text and nil"),
    ];
    for (source, want) in tests {
        let source = format!("print \"open\"; {source}");
        assert_eq!(suya(&source), (String::new(), want.to_string()), "{source}");
    }
}

/// The checker can't see these coming, so "open" is already printed.
#[test]
fn stopped_while_running() {
    let tests = [("print 1 / 0;", "line 1: can't divide by zero")];
    for (source, want) in tests {
        let source = format!("print \"open\"; {source}");
        let got = ("open".to_string(), want.to_string());
        assert_eq!(suya(&source), got, "{source}");
    }
}
```

Look at the second and third lists. Every program there starts with `print "open"`. For the second list, nothing may come out. For the third, `open` must come out, because that mistake only happens while the program runs.

```bash
cargo test
```

```text
test result: ok. 3 passed; 0 failed
```

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/statically-typed-programming-language-in-rust/01-a-mistake-nobody-ran/labs/rust) beside this lesson.

## Step 8: what it can't see
<!-- bite: 864a00aa-4e15-4c36-b749-84bf95a320a4 -->

`1 / 0` passes the checker, and still stops the program. Why?

Because `1` is a number and `0` is a number, and `/` takes two numbers. The types fit perfectly. The trouble is in the **value**, and the checker never looks at values.

So a type checker doesn't promise that your program is right. It only promises that the types fit. If you write `price + 2` where you meant `price * 2`, it'll smile and let you through.

## Your project so far
<!-- bite: 50fc39ce-4e40-47a9-8419-eeafdac76466 -->

```text
suya-static/
├── Cargo.toml
├── shop.suya       ← a mistake on a line that never runs
└── src/
    ├── ast.rs
    ├── check.rs    ← new: refuses programs whose types don't fit
    ├── env.rs
    ├── error.rs
    ├── interp.rs
    ├── lexer.rs
    ├── main.rs     ← now checks before it runs
    ├── parser.rs
    ├── tests.rs    ← a new list
    ├── token.rs
    ├── types.rs    ← new: what a type is
    └── value.rs
```

Your older `.suya` files are still there as well.

## Common pitfalls and traps
<!-- bite: bc5ef288-10f6-43ea-92a1-dc85f9baae8f -->

1. **Checking only the side that will run.** The checker must go into both sides of an `if`.
2. **Mixing up a type and a value.** `Type::Number` holds no number.
3. **Thinking "it passed the checker" means "it's correct".** It means the types fit.

## Check your understanding
<!-- bite: 169a4e6c-d8f2-4d7a-8c93-5d6c62decb46 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8cb36cd9" -->
   A statically typed language refuses a program with `"rice" * 2` in it. When does that happen?

   - [ ] When the program reaches that line
   - [x] Before the program's first line runs
   - [ ] Only if the line runs often

   <details><summary>Answer</summary>

   Before the first line runs. A dynamically typed language would find it when the program gets to that line, and never if it doesn't get there.

   </details>

2. <!-- q: exact id="399d8406" answer="bool" accept="boolean|a bool" -->
   In our Suya, what type does `2 * 3 == 6` have?

   <details><summary>Answer</summary>

   **bool**. `2 * 3` is a number, `6` is a number, and `==` between two values of the same type gives `true` or `false`.

   </details>

3. <!-- q: mcq id="a10800fc" -->
   Which of these programs can a type checker like ours **not** refuse?

   - [ ] `print true + 1;`
   - [x] `print 10 / (5 - 5);`
   - [ ] `print !7;`

   <details><summary>Answer</summary>

   `print 10 / (5 - 5);`. All its types fit. It divides by zero, and that's about a value.

   </details>

4. <!-- q: open id="b07ea838" -->
   Why does the checker look at both sides of an `if`, when only one of them will run?

   <details><summary>Answer</summary>

   Model answer: which side runs depends on a value, and the checker only knows types. Either side could run one day, so both must be fine.

   </details>

## Practice — independent task
<!-- bite: 5c637452-c9dd-4012-aac2-8f2f4cb3c56a -->

Make the checker refuse `print 1 / 0;` before the program runs.

1. In the arm for `Expr::Binary`, look for a `/` or a `%` with the number 0 written on its right side. Give the same message as the evaluator.
2. Before you run the tests, predict which ones will fail. There are two!
3. Try `print 1 / (1 - 1);`.

**Done when** you can explain why each of the two tests failed, and why the program in point 3 still gets through.

<details><summary>Hint</summary>

One of the two never divides at all when it runs. Is it fair to refuse it? Keep that question. [[practicals/statically-typed-programming-language-in-rust/05-what-is-left-and-the-price/index|Lesson 5]] is about it.

</details>

## Before moving on
<!-- bite: 84ae748e-aef0-4319-8789-ddcbe4b02ab9 -->

You're ready when you can say what `expr` gives back and what `eval` gives back, and which of them looks at both sides of an `if`.

**Next:** [[practicals/statically-typed-programming-language-in-rust/02-names-that-keep-their-type/index|Names That Keep Their Type]]. A shop needs names such as `price`, and our checker still says "I can't check names yet".

## Related
<!-- bite: 5164aff9-92cf-463c-b6ac-e6e242ab382e -->

- [[compilers/05-type-systems-and-checking|Type Systems and Checking]]: the theory, with many kinds of type systems.
- [[compilers/04-asts-and-semantic-analysis|ASTs and Semantic Analysis]]: everything a compiler checks between the parser and running.

## About this lesson
<!-- bite: 49421164-2abe-4bd3-a37e-8bef090a7ca1 -->

**Level:** Intermediate. Part 1 of 5 on adding types to a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed. The practice task was solved and run.
