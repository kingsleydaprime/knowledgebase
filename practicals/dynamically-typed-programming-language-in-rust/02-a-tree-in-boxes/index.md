---
id: 1c210316-ce51-4a1b-9526-db82d63c0202
---

# A Tree in Boxes

**A Rust type can't contain itself directly, so a tree keeps its branches in boxes.**

## Before you start
<!-- bite: 9081c05d-4d37-4df0-bb9f-0383964fae21 -->

You need the lexer from [[practicals/dynamically-typed-programming-language-in-rust/01-words-that-carry-their-values/index|Words That Carry Their Values]] and `Box` from [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers]].

After this lesson you will be able to:

- describe a program as a tree of enums;
- explain why the tree needs `Box`;
- write a parser that knows `*` goes before `+`.

## What a parser in Rust is
<!-- bite: 34d5b5b1-9e5d-401b-9309-8df003e7736b -->

In `1 + 2 * 3`, the `*` must take the `2` before the `+` does. A row of tokens can't say that. A tree can, because whatever is lower gets done first.

![The tree for 1 plus 2 times 3: plus is at the top with 1 on its left and times on its right, and times has 2 and 3 below it](../../images/suya-tree-precedence.svg)

The part that builds this tree is the **parser**, and the tree is called an **abstract syntax tree**, or **AST**. We'll write it with brackets, the operator first: `(+ 1 (* 2 3))`.

## Think of it like this
<!-- bite: e8119e21-642d-407f-81bb-9bc77d0455ec -->

You are packing a gift box, and the gift is another box of the same size. It won't fit, and if every box held another box its own size, the first would have to be endless.

So you put in a **card with an address** instead: "the next box is in the store room". A card is always small, however big the thing it points to.

Where the picture stops working: anybody can copy an address card. A Rust `Box` has exactly one owner, and when the owner goes, the thing it points to goes too.

## Where we stopped
<!-- bite: 7463ab82-90d3-4088-9b10-d45167b4cf49 -->

`lexer.rs` turns a file into tokens, or into a mistake with a line number.

## Why the tree needs Box
<!-- bite: 7367adf9-c037-41a9-9082-4bfad0e2db8b -->

Try to describe an expression in the obvious way:

```rust
enum Expr {
    Number(f64),
    Add(Expr, Expr),
}
```

Rust refuses, with error E0072: the type "has infinite size". It must know how much memory an `Expr` needs. But an `Expr` holds two `Expr`s, which hold two more, and it never ends.

`Box<Expr>` stores the inner one elsewhere on the heap and keeps only its address, which has a fixed size.

> **A recursive type is a type whose definition contains itself. In Rust it needs indirection, such as a `Box`, so that its size is known at compile time.**

**Indirection** is a long word for the address card: go through it to reach the thing.

## Step 1: the values
<!-- bite: 052ddd9b-f79c-4ffb-a991-4663777d98ae -->

Suya has four kinds of value for now. Save this as `src/value.rs`:

```rust
use std::fmt;
use std::rc::Rc;

/// Every kind of value a Suya program can hold.
#[derive(Debug, Clone, PartialEq)]
pub enum Value {
    Nil,
    Bool(bool),
    Number(f64),
    Text(Rc<str>),
}

impl Value {
    /// Only false and nil count as false.
    pub fn truthy(&self) -> bool {
        !matches!(self, Value::Nil | Value::Bool(false))
    }
}

impl fmt::Display for Value {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Value::Nil => write!(f, "nil"),
            Value::Bool(b) => write!(f, "{b}"),
            Value::Number(n) => write!(f, "{n}"),
            Value::Text(text) => write!(f, "{text}"),
        }
    }
}
```

`Rc<str>` is text that several places can share without copying it. Suya programs pass values around a lot, so this keeps it cheap.

## Step 2: the tree
<!-- bite: 9c13564b-536d-4249-87ed-71ff43f4f958 -->

Save this as `src/ast.rs`:

```rust
use std::fmt;

use crate::value::Value;

/// An expression: a piece of the program that has a value.
#[derive(Debug)]
pub enum Expr {
    Literal(Value),
    Var {
        name: String,
        line: usize,
    },
    Assign {
        name: String,
        value: Box<Expr>,
        line: usize,
    },
    Unary {
        op: &'static str,
        right: Box<Expr>,
        line: usize,
    },
    Binary {
        left: Box<Expr>,
        op: &'static str,
        right: Box<Expr>,
        line: usize,
    },
}

/// A statement: a piece of the program that does something.
#[derive(Debug)]
pub enum Stmt {
    Let {
        name: String,
        value: Expr,
        line: usize,
    },
    Print(Expr),
    Expr(Expr),
    Block(Vec<Stmt>),
    If {
        cond: Expr,
        then: Box<Stmt>,
        otherwise: Option<Box<Stmt>>,
    },
    While {
        cond: Expr,
        body: Box<Stmt>,
    },
}

/// Writes an expression with brackets around each piece: (+ 1 (* 2 3))
impl fmt::Display for Expr {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Expr::Literal(Value::Text(text)) => write!(f, "\"{text}\""),
            Expr::Literal(value) => write!(f, "{value}"),
            Expr::Var { name, .. } => write!(f, "{name}"),
            Expr::Assign { name, value, .. } => write!(f, "(= {name} {value})"),
            Expr::Unary { op, right, .. } => write!(f, "({op} {right})"),
            Expr::Binary {
                left, op, right, ..
            } => write!(f, "({op} {left} {right})"),
        }
    }
}
```

`otherwise` is an `Option`, because not every `if` has an `else`. There is no "nil node" to forget about.

## Step 3: who holds tighter?
<!-- bite: d83f6fb7-be78-45d1-b49b-52fedc9be20c -->

Each operator gets a strength: `+` is 5 and `*` is 6. The function `binary(min)` reads operators, but only those with strength `min` or more. For the right side it calls itself with the operator's strength **plus 1**.

That "plus 1" is what makes equal operators go from the left. Let's trace both cases.

## Worked example 1: 1 + 2 * 3
<!-- bite: d1c4d4a2-4ed3-4cb4-8a1c-1219e05f9e15 -->

1. `binary(1)` reads `1`, then sees `+`, strength 5. 5 is at least 1, so take it.
2. For the right side, call `binary(6)`.
3. `binary(6)` reads `2`, then sees `*`, strength 6. 6 is at least 6, so take it.
4. Its right side is `binary(7)`, which gives `3`.
5. `binary(6)` gives back `(* 2 3)`.
6. The answer is **`(+ 1 (* 2 3))`**.

## Worked example 2: 10 - 3 - 2
<!-- bite: 27b06bc2-23d2-439c-8b06-40413b49f19c -->

1. `binary(1)` reads `10`, then sees `-`, strength 5. Take it.
2. For the right side, call `binary(6)`.
3. `binary(6)` reads `3`, then sees `-`, strength 5. 5 is **not** at least 6, so it stops and gives back `3`.
4. `binary(1)` has `(- 10 3)`. It loops, takes the second `-`, and reads `2`.
5. The answer is **`(- (- 10 3) 2)`**, which is 5.

![The tree for 10 minus 3 minus 2: the lower minus has 10 and 3, and the top minus takes that answer and 2](../../images/suya-tree-left.svg)

## Worked example 3: n < 2 or ok
<!-- bite: 82232891-6c30-42ce-be5b-1d0184ec05b3 -->

1. `binary(1)` reads `n`, then sees `<`, strength 4. Take it.
2. For the right side, `binary(5)` reads `2`, sees `or` with strength 1, and stops.
3. `binary(1)` has `(< n 2)`. It loops and takes `or`, since 1 is at least 1.
4. The answer is **`(or (< n 2) ok)`**.

![The tree for n less than 2 or ok: or is at the top, with the comparison on its left and ok on its right](../../images/suya-tree-or.svg)

## Step 4: the parser
<!-- bite: ced63e6b-6aa2-4414-b567-f8387a1ceec7 -->

Save this as `src/parser.rs`:

```rust
use crate::ast::{Expr, Stmt};
use crate::error::{Error, fail};
use crate::token::{Kind, Token};
use crate::value::Value;

/// Walks along the tokens and builds the tree.
pub struct Parser {
    tokens: Vec<Token>,
    pos: usize,
}

/// Turns tokens into a list of statements.
pub fn parse(tokens: Vec<Token>) -> Result<Vec<Stmt>, Error> {
    let mut parser = Parser { tokens, pos: 0 };
    let mut program = Vec::new();
    while parser.peek().kind != Kind::End {
        program.push(parser.statement()?);
    }
    Ok(program)
}

impl Parser {
    // Small helpers do all the walking.

    fn peek(&self) -> &Token {
        &self.tokens[self.pos]
    }

    fn next(&mut self) -> Token {
        let token = self.peek().clone();
        if token.kind != Kind::End {
            self.pos += 1;
        }
        token
    }

    fn sees(&self, word: &str) -> bool {
        matches!(self.peek().kind, Kind::Word(w) if w == word)
    }

    fn matches(&mut self, word: &str) -> bool {
        let found = self.sees(word);
        if found {
            self.next();
        }
        found
    }

    fn expect(&mut self, word: &str) -> Result<(), Error> {
        if self.matches(word) {
            return Ok(());
        }
        self.wanted(word)
    }

    fn name(&mut self) -> Result<String, Error> {
        if let Kind::Name(name) = &self.peek().kind {
            let name = name.clone();
            self.next();
            return Ok(name);
        }
        self.wanted("a name")
    }

    fn wanted<T>(&self, what: &str) -> Result<T, Error> {
        let token = self.peek();
        let found = match &token.kind {
            Kind::Number(n) => n.to_string(),
            Kind::Text(text) | Kind::Name(text) => text.clone(),
            Kind::Word(word) => word.to_string(),
            Kind::End => "end of file".to_string(),
        };
        fail(token.line, format!("expected {what} but found {found}"))
    }

    // Statements.

    fn statement(&mut self) -> Result<Stmt, Error> {
        let line = self.peek().line;
        if self.matches("let") {
            let name = self.name()?;
            self.expect("=")?;
            let value = self.expression()?;
            self.expect(";")?;
            return Ok(Stmt::Let { name, value, line });
        }
        if self.matches("print") {
            let value = self.expression()?;
            self.expect(";")?;
            return Ok(Stmt::Print(value));
        }
        if self.matches("if") {
            let cond = self.expression()?;
            let then = Box::new(Stmt::Block(self.block()?));
            let otherwise = if !self.matches("else") {
                None
            } else if self.sees("if") {
                Some(Box::new(self.statement()?))
            } else {
                Some(Box::new(Stmt::Block(self.block()?)))
            };
            return Ok(Stmt::If {
                cond,
                then,
                otherwise,
            });
        }
        if self.matches("while") {
            let cond = self.expression()?;
            let body = Box::new(Stmt::Block(self.block()?));
            return Ok(Stmt::While { cond, body });
        }
        if self.sees("{") {
            return Ok(Stmt::Block(self.block()?));
        }
        let value = self.expression()?;
        self.expect(";")?;
        Ok(Stmt::Expr(value))
    }

    fn block(&mut self) -> Result<Vec<Stmt>, Error> {
        self.expect("{")?;
        let mut body = Vec::new();
        while !self.sees("}") && self.peek().kind != Kind::End {
            body.push(self.statement()?);
        }
        self.expect("}")?;
        Ok(body)
    }

    // Expressions.

    fn expression(&mut self) -> Result<Expr, Error> {
        let left = self.binary(1)?;
        let line = self.peek().line;
        if !self.matches("=") {
            return Ok(left);
        }
        match left {
            Expr::Var { name, .. } => {
                let value = Box::new(self.expression()?);
                Ok(Expr::Assign { name, value, line })
            }
            _ => fail(line, "only a name can go on the left of ="),
        }
    }

    /// Reads operators that are at least as strong as min.
    fn binary(&mut self, min: u8) -> Result<Expr, Error> {
        let mut left = self.unary()?;
        while let Kind::Word(op) = self.peek().kind {
            let strength = strength(op);
            if strength < min {
                break;
            }
            let line = self.next().line;
            let right = Box::new(self.binary(strength + 1)?);
            left = Expr::Binary {
                left: Box::new(left),
                op,
                right,
                line,
            };
        }
        Ok(left)
    }

    fn unary(&mut self) -> Result<Expr, Error> {
        if let Kind::Word(op @ ("-" | "!")) = self.peek().kind {
            let line = self.next().line;
            let right = Box::new(self.unary()?);
            return Ok(Expr::Unary { op, right, line });
        }
        self.primary()
    }

    fn primary(&mut self) -> Result<Expr, Error> {
        let Token { kind, line } = self.peek().clone();
        let expr = match kind {
            Kind::Number(n) => Expr::Literal(Value::Number(n)),
            Kind::Text(text) => Expr::Literal(Value::Text(text.into())),
            Kind::Name(name) => Expr::Var { name, line },
            Kind::Word("true") => Expr::Literal(Value::Bool(true)),
            Kind::Word("false") => Expr::Literal(Value::Bool(false)),
            Kind::Word("nil") => Expr::Literal(Value::Nil),
            Kind::Word("(") => {
                self.next();
                let inside = self.expression()?;
                self.expect(")")?;
                return Ok(inside);
            }
            Kind::End => return fail(line, "the program stopped where I expected a value"),
            Kind::Word(_) => return self.wanted("a value"),
        };
        self.next();
        Ok(expr)
    }
}

/// How tightly an operator holds the values beside it. 0 means "not one".
fn strength(op: &str) -> u8 {
    match op {
        "or" => 1,
        "and" => 2,
        "==" | "!=" => 3,
        "<" | "<=" | ">" | ">=" => 4,
        "+" | "-" => 5,
        "*" | "/" | "%" => 6,
        _ => 0,
    }
}
```

Follow `left` in `binary`. Each time round, the old tree is **moved** into a new box and becomes the left branch of a bigger one. Nothing is copied. Ownership describes tree building very well: every branch has one parent.

## Step 5: see your trees
<!-- bite: 6a7c3cd4-dc72-480c-9855-0b4354e58cd3 -->

Save this as `src/main.rs`:

```rust
mod ast;
mod error;
mod lexer;
mod parser;
#[cfg(test)]
mod tests;
mod token;
mod value;

use std::{env, fs, process};

/// Prints what we understand so far.
fn show(source: &str) -> Result<(), error::Error> {
    for statement in parser::parse(lexer::lex(source)?)? {
        println!("{statement:?}");
    }
    Ok(())
}

fn main() {
    let Some(path) = env::args().nth(1) else {
        eprintln!("usage: cargo run program.suya");
        process::exit(2);
    };
    let source = fs::read_to_string(&path).unwrap_or_else(|problem| {
        eprintln!("{path}: {problem}");
        process::exit(1);
    });
    if let Err(mistake) = show(&source) {
        eprintln!("{mistake}");
        process::exit(1);
    }
}
```

```bash
cargo run price.suya
```

```text
Let { name: "price", value: Literal(Number(1500.0)), line: 2 }
Print(Binary { left: Var { name: "price", line: 3 }, op: "*", right: Literal(Number(2.0)), line: 3 })
```

Rust also warns that some fields, such as `line`, are never read. It's right. The next lesson reads them.

## Step 6: test it
<!-- bite: 7dc19887-2b76-401d-ae2a-f7cd6b261103 -->

Replace `src/tests.rs` with this and run `cargo test`:

```rust
use crate::ast::Stmt;
use crate::lexer::lex;
use crate::parser::parse;

fn tree(source: &str) -> String {
    match &parse(lex(source).unwrap()).unwrap()[0] {
        Stmt::Expr(expr) => expr.to_string(),
        other => panic!("not an expression: {other:?}"),
    }
}

#[test]
fn trees() {
    assert_eq!(tree("1 + 2 * 3;"), "(+ 1 (* 2 3))");
    assert_eq!(tree("(1 + 2) * 3;"), "(* (+ 1 2) 3)");
    assert_eq!(tree("10 - 3 - 2;"), "(- (- 10 3) 2)");
    assert_eq!(tree("-2 + 5;"), "(+ (- 2) 5)");
    assert_eq!(tree("a = b = 3;"), "(= a (= b 3))");
    assert_eq!(
        tree("n < 2 or n == 5 and ok;"),
        "(or (< n 2) (and (== n 5) ok))"
    );
}

#[test]
fn mistakes() {
    let message = |source| parse(lex(source).unwrap()).unwrap_err().to_string();
    assert_eq!(
        message("let price = 5\nprint price;"),
        "line 2: expected ; but found print"
    );
    assert_eq!(
        message("print 2 +"),
        "line 1: the program stopped where I expected a value"
    );
    assert_eq!(
        message("2 = 5;"),
        "line 1: only a name can go on the left of ="
    );
    assert_eq!(
        message("{ print 1;"),
        "line 1: expected } but found end of file"
    );
}
```

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-rust/02-a-tree-in-boxes/labs/rust) beside this lesson.

## Your project so far
<!-- bite: 15e5f6b5-e1a0-43b6-b17e-18df3daa281c -->

```text
suya/
├── Cargo.toml     ← the project's name and settings
├── price.suya     ← your first Suya program
└── src/
    ├── ast.rs     ← the pieces of the tree
    ├── error.rs   ← a mistake, with its line
    ├── lexer.rs   ← cuts text into tokens
    ├── main.rs    ← prints the tree of each statement
    ├── parser.rs  ← builds the tree
    ├── tests.rs   ← checks the parser
    ├── token.rs   ← what a token is
    └── value.rs   ← what a Suya value can be
```

## Common pitfalls and traps
<!-- bite: 84e7fc22-2838-4ba0-a9d5-c0da55bda3d4 -->

1. **Boxing everything.** Only a type that contains itself needs it. `args: Vec<Expr>` would not, because a `Vec` already keeps its items on the heap.
2. **Forgetting the plus 1.** `10 - 3 - 2` quietly becomes 9.
3. **Fighting the borrow checker in `peek`.** It gives back a borrowed token, so you can't call `next` while you hold it. Copy out the small thing you need first.
4. **Very deep brackets.** The parser calls itself for each `(`, so thousands of them can use up its stack.

## Check your understanding
<!-- bite: 858dc7e7-1b51-479a-aadd-7898cc7e3ccf -->

Try each one before you open the answer.

1. <!-- q: mcq id="ff7de8c7" -->
   Why does `Expr` hold a `Box<Expr>` and not an `Expr`?

   - [ ] Boxes are faster to read
   - [x] Without it, the size of an `Expr` would be endless
   - [ ] So that two parents can share one branch

   <details><summary>Answer</summary>

   The size would be endless. A `Box` is only an address, so its size is fixed. It does not allow sharing: a `Box` has one owner.

   </details>

2. <!-- q: exact id="2d059e3d" answer="(+ (* 6 2) 1)" -->
   Write the tree for `6 * 2 + 1` with brackets, operator first, like `(- 5 4)`.

   <details><summary>Answer</summary>

   `*` is stronger, so it takes `6` and `2`. Then `+` takes that answer and `1`: **`(+ (* 6 2) 1)`**.

   </details>

3. <!-- q: exact id="498874d9" answer="(- (- 9 4) 1)" -->
   Write the tree for `9 - 4 - 1`. The `-` operator goes from the left.

   <details><summary>Answer</summary>

   The first `-` takes `9` and `4`, and the second takes that answer and `1`: **`(- (- 9 4) 1)`**, which is 4.

   </details>

4. <!-- q: open id="372cb2a7" -->
   Why is `otherwise` an `Option<Box<Stmt>>` in the `If` statement?

   <details><summary>Answer</summary>

   Model answer: an `if` may have no `else`. `Option` says so in the type, and Rust makes every reader handle the missing case. The `Box` is there because a statement can contain another statement.

   </details>

## Practice — independent task
<!-- bite: 68294a91-4edd-469b-9b92-59fad7fbf35d -->

Add `**` for powers, stronger than `*`. Powers go from the **right**: `2 ** 3 ** 2` means `2 ** (3 ** 2)`.

1. Write a test for the tree `(** 2 (** 3 2))`.
2. Change the lexer and `binary` until it passes.

<details><summary>Hint, after you've tried</summary>

In worked example 2, what would step 3 do without the "plus 1"?

</details>

**Done when** the new test and the old ones pass.

## Before moving on
<!-- bite: 0005a6dd-70c4-4627-a3c1-de2e13d160b7 -->

You're ready when you can explain error E0072 to a friend with the gift boxes.

**Next:** [[practicals/dynamically-typed-programming-language-in-rust/03-sharing-a-scope/index|Sharing a Scope]]. The tree has one owner for each branch. Variables won't be so tidy.

## Related
<!-- bite: bd54f3a9-ef00-4045-804f-a405e924b8ea -->

- [[practicals/dynamically-typed-programming-language-in-go/02-building-the-tree/index|Building the Tree]]: the same parser, with more on the small moves it makes.
- [[compilers/03-parsing|Parsing]]: the theory.

## About this lesson
<!-- bite: 8e16cc92-1e5d-468d-b521-7b0be1d3d00c -->

**Level:** Intermediate. Part 2 of 5 on writing a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed.
