---
id: 8ccabfa0-97a8-4ea3-90d0-f1bbfb47c9cd
---

# Words That Carry Their Values

**In Rust, a word of a program can carry its value inside it, and the compiler won't let you read the wrong one.**

## Before you start
<!-- bite: 4b741304-84cd-4bd3-9a39-2506f84c0ff1 -->

You need Rust as far as errors: [[languages/03-rust/04-borrowing-and-references|Borrowing]], [[languages/03-rust/06-structs-enums-and-pattern-matching|Enums and Pattern Matching]] and [[languages/03-rust/07-option-and-result|Option and Result]]. You don't need the Go version of this project, and you don't need to know how languages are made.

After this lesson you will be able to:

- describe a word of a program with an enum;
- cut text into pieces without copying it;
- write a lexer that hands back a `Result`.

## What a lexer in Rust is
<!-- bite: aaee5845-f417-4059-b68c-2af401645448 -->

A programming language is a program that reads text and does what the text says. We're building one called **Suya**, in Rust. The first part takes a line like `let price = 1500;` and cuts it into words.

> **A lexer is a program that converts a sequence of characters into a sequence of tokens.**

A **character** is one letter, digit or sign. A **token** is one word of the program, and `;` counts as a word too. So the lexer turns letters into words, as you do when you read.

Why Rust for this? A language is full of "it's one of these things": a word is a number, or a name, or a symbol. Rust's enums say exactly that.

## Think of it like this
<!-- bite: 5c671b1b-9ff1-4578-ac75-5b779f107fb0 -->

At the post office, a clerk sorts what comes in. A letter goes in the letter tray, a parcel in the parcel tray with its weight written on it. Nobody asks for the weight of a letter, because the letter tray has no space for one.

A Rust enum is those trays. A number token has a place for its value. A `;` has none.

Where the picture stops working: a clerk can put a parcel in the wrong tray. Rust checks every use before the program runs.

## The three jobs
<!-- bite: b2f2bcb3-5b32-4c25-85ae-94cd8a66a516 -->

1. **Lexing**: cut the text into words.
2. **Parsing**: build a tree that shows which words belong together.
3. **Evaluating**: walk the tree and do what it says.

![Source code goes to the lexer, which makes tokens, then to the parser, which makes a tree, then to the evaluator, which gives the output](../../images/suya-pipeline.svg)

This lesson does the first.

## Step 1: start the project
<!-- bite: b99ab291-9c0d-4751-910c-5f41c2806233 -->

```bash
cargo new suya
cd suya
```

Every `.rs` file goes in `src/`. Suya programs go beside `Cargo.toml`.

## Step 2: what a token is
<!-- bite: dc5f828e-e1e1-4b69-964f-68db8f0afbfa -->

Save this as `src/token.rs`:

```rust
/// What sort of word a token is. Some kinds carry their value with them.
#[derive(Debug, Clone, PartialEq)]
pub enum Kind {
    Number(f64),
    Text(String),
    Name(String),
    /// A keyword or a symbol, such as "let" or "+".
    Word(&'static str),
    End,
}

/// One word of the program, and the line it is on.
#[derive(Debug, Clone, PartialEq)]
pub struct Token {
    pub kind: Kind,
    pub line: usize,
}

pub const KEYWORDS: [&str; 12] = [
    "let", "print", "if", "else", "while", "fn", "return", "true", "false", "nil", "and", "or",
];

/// Longer symbols come first, so "<=" is tried before "<".
pub const SYMBOLS: [&str; 19] = [
    "==", "!=", "<=", ">=", "+", "-", "*", "/", "%", "(", ")", "<", ">", "=", "!", "{", "}", ",",
    ";",
];
```

Look at `Number(f64)`. The value lives **inside** the kind. There is no way to have a number token without a number, or to ask a `;` for its value.

![Four tokens: Number carries 1500, Name carries price, Word carries a semicolon, and End carries nothing](../../images/suya-rust-token.svg)

`Word` holds a `&'static str`: text that is written into the program itself, so it lasts as long as the program runs and is free to copy.

## Step 3: mistakes are values
<!-- bite: 4ba82697-1186-4732-9d77-3cab5237382c -->

A mistake in a Suya program isn't a bug in ours. We hand it back as a `Result`. Save this as `src/error.rs`:

```rust
use std::fmt;

/// A mistake in the user's program, with the line it is on.
#[derive(Debug, PartialEq)]
pub struct Error {
    pub line: usize,
    pub message: String,
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "line {}: {}", self.line, self.message)
    }
}

/// Builds the "it went wrong" side of a Result.
pub fn fail<T>(line: usize, message: impl Into<String>) -> Result<T, Error> {
    Err(Error {
        line,
        message: message.into(),
    })
}
```

Every function that can go wrong will return `Result<…, Error>`, and `?` will pass the mistake upwards. You can see from its type which function can fail.

## Step 4: reading without copying
<!-- bite: 54e13d2d-15dd-4d6c-b25e-bfe3dd7947f3 -->

Our lexer keeps `rest`: the part of the text it hasn't read yet. It is a **slice**, which means a view into the original text, not a copy. To move forward, we make the view start later.

![The text let x = 5 with rest first covering all of it, then starting after let, then after the space](../../images/suya-rust-rest.svg)

One trap: Rust counts text in **bytes**, and `₦` takes three. Cut in the middle of a character and the program panics. So we always move by `text.len()` or `c.len_utf8()`, never by 1, unless we know the character is a plain one like `#` or a new line.

## Step 5: the lexer
<!-- bite: a10f2b59-a478-4b8c-b11f-60c7468683fd -->

Save this as `src/lexer.rs`:

```rust
use crate::error::{Error, fail};
use crate::token::{KEYWORDS, Kind, SYMBOLS, Token};

/// Cuts the source code into tokens.
pub fn lex(source: &str) -> Result<Vec<Token>, Error> {
    let mut tokens = Vec::new();
    let mut line = 1;
    let mut rest = source; // the part we haven't read yet

    while let Some(c) = rest.chars().next() {
        let (kind, length) = if c == '\n' {
            line += 1;
            rest = &rest[1..];
            continue;
        } else if c.is_whitespace() {
            rest = &rest[c.len_utf8()..];
            continue;
        } else if c == '#' {
            rest = &rest[rest.find('\n').unwrap_or(rest.len())..];
            continue;
        } else if c.is_ascii_digit() {
            let text = number_at_start(rest);
            (Kind::Number(text.parse().unwrap()), text.len())
        } else if c.is_alphabetic() || c == '_' {
            let text = take_while(rest, |c| {
                c.is_alphabetic() || c.is_ascii_digit() || c == '_'
            });
            match KEYWORDS.iter().find(|word| **word == text) {
                Some(word) => (Kind::Word(word), text.len()),
                None => (Kind::Name(text.to_string()), text.len()),
            }
        } else if c == '"' {
            let text = take_while(&rest[1..], |c| c != '"' && c != '\n');
            if !rest[1 + text.len()..].starts_with('"') {
                return fail(line, "this text has no closing quote");
            }
            (Kind::Text(text.to_string()), text.len() + 2)
        } else {
            match SYMBOLS.iter().find(|symbol| rest.starts_with(**symbol)) {
                Some(symbol) => (Kind::Word(symbol), symbol.len()),
                None => return fail(line, format!("I don't know the character '{c}'")),
            }
        };
        tokens.push(Token { kind, line });
        rest = &rest[length..];
    }
    tokens.push(Token {
        kind: Kind::End,
        line,
    });
    Ok(tokens)
}

/// The longest start of text where every character passes the test.
fn take_while(text: &str, test: impl Fn(char) -> bool) -> &str {
    let end = text.find(|c| !test(c)).unwrap_or(text.len());
    &text[..end]
}

/// Digits, and a decimal part if there is one: 12 or 1.5
fn number_at_start(text: &str) -> &str {
    let whole = take_while(text, |c| c.is_ascii_digit());
    if let Some(after) = text[whole.len()..].strip_prefix('.') {
        let part = take_while(after, |c| c.is_ascii_digit());
        if !part.is_empty() {
            return &text[..whole.len() + 1 + part.len()];
        }
    }
    whole
}
```

`take_while` receives the test as a closure, so the same small function reads names, digits and text in quotes.

**Predict:** the list of symbols has `<=` before `<`. What would `a<=b` become if they were swapped?

<details><summary>Check</summary>

Four words: `a`, `<`, `=`, `b`. The first symbol that fits wins, so the longer one must be tried first.

</details>

## Step 6: see the tokens
<!-- bite: 6597d947-b6af-4b7e-9fe6-aa8738ca76be -->

Save this as `src/main.rs`:

```rust
mod error;
mod lexer;
#[cfg(test)]
mod tests;
mod token;

use std::{env, fs, process};

/// Prints what we understand so far.
fn show(source: &str) -> Result<(), error::Error> {
    for token in lexer::lex(source)? {
        println!("line {}  {:?}", token.line, token.kind);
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

And a first Suya program, `price.suya`:

```text
# the price of two plates
let price = 1500;
print price * 2;
```

## Step 6: what it prints
<!-- bite: 0919407d-3193-4eb1-bd06-d7d5db214493 -->

```bash
cargo run price.suya
```

```text
line 2  Word("let")
line 2  Name("price")
line 2  Word("=")
line 2  Number(1500.0)
line 2  Word(";")
line 3  Word("print")
line 3  Name("price")
line 3  Word("*")
line 3  Number(2.0)
line 3  Word(";")
line 4  End
```

We never wrote code to print a token. `#[derive(Debug)]` asked the compiler to write it for us, and `{:?}` uses it.

## Step 7: test it
<!-- bite: a9e81109-03e8-4ab7-99de-23b19677a3a7 -->

Save this as `src/tests.rs`, then run `cargo test`:

```rust
use crate::lexer::lex;
use crate::token::Kind::{self, *};

fn kinds(source: &str) -> Vec<Kind> {
    lex(source)
        .unwrap()
        .into_iter()
        .map(|token| token.kind)
        .collect()
}

fn name(text: &str) -> Kind {
    Name(text.to_string())
}

#[test]
fn words() {
    let line = [
        Word("let"),
        name("x"),
        Word("="),
        Number(5.0),
        Word(";"),
        End,
    ];
    assert_eq!(kinds("let x = 5;"), line);
    assert_eq!(kinds("letter"), [name("letter"), End]); // one name, not let + ter
    assert_eq!(kinds("a<=b"), [name("a"), Word("<="), name("b"), End]);
    assert_eq!(kinds("1.5 # a comment"), [Number(1.5), End]);
    assert_eq!(
        kinds("\"jollof rice\""),
        [Text("jollof rice".to_string()), End]
    );
    assert_eq!(kinds("ẹja"), [name("ẹja"), End]); // Yoruba names work
}

#[test]
fn mistakes() {
    let message = |source| lex(source).unwrap_err().to_string();
    assert_eq!(
        message("let a = 1;\nlet b = @;"),
        "line 2: I don't know the character '@'"
    );
    assert_eq!(
        message("print \"rice;"),
        "line 1: this text has no closing quote"
    );
}
```

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-rust/01-words-that-carry-their-values/labs/rust) beside this lesson.

## Your project so far
<!-- bite: 3371a35d-64f9-4c64-a5d7-4fb4317c1b97 -->

```text
suya/
├── Cargo.toml     ← the project's name and settings
├── price.suya     ← your first Suya program
└── src/
    ├── error.rs   ← a mistake, with its line
    ├── lexer.rs   ← cuts text into tokens
    ├── main.rs    ← prints the tokens of a file
    ├── tests.rs   ← checks the lexer
    └── token.rs   ← what a token is
```

## Common pitfalls and traps
<!-- bite: 7a9289c7-bd5f-435a-943f-1960f918aa3f -->

1. **Moving by 1.** It works until someone writes `ẹ`, then it panics.
2. **Trying `<` before `<=`.** Longer symbols first.
3. **Looking for keywords too early.** Read the whole name, then check, or `letter` becomes `let` and `ter`.
4. **Using `unwrap` on the user's text.** We do it once, on digits we have already checked. Anywhere else, return the mistake.

## Check your understanding
<!-- bite: 8924d294-dec4-4efd-a4df-4379e4303e5f -->

Try each one before you open the answer.

1. <!-- q: mcq id="58b85a45" -->
   Why does `Kind::Number(f64)` hold the number inside it?

   - [x] So a number token always has its value, and other tokens can't be asked for one
   - [ ] Because Rust can't store numbers anywhere else
   - [ ] To make the program print faster

   <details><summary>Answer</summary>

   So the two always go together. To get the number you must match on `Number`, so you can't read it from a token that has none.

   </details>

2. <!-- q: exact id="c1fdce3d" answer="4" -->
   `₦` takes 3 bytes and each digit takes 1. How many bytes long is `"₦5"`, not counting the quotes?

   <details><summary>Answer</summary>

   $$3 + 1 = \mathbf{4}$$

   It has two characters but four bytes, which is why moving by 1 is dangerous.

   </details>

3. <!-- q: open id="a62593fb" -->
   What is the difference between a slice of some text and a copy of it?

   <details><summary>Answer</summary>

   Model answer: a slice is a view. It says where a piece starts and how long it is, and the text stays where it was. A copy is new text in new memory. Slices are cheap, but they can't outlive the text they look at.

   </details>

## Practice — independent task
<!-- bite: f2ecb151-0fec-47e3-b96f-a468c0eca831 -->

Let text contain a new line, written as `\n` inside the quotes.

1. Write a test first: `"a\nb"` in Suya should give a text token with a real new line in it.
2. Change the lexer until it passes.
3. Decide what `\q` should do, and test that too.

**Done when** both tests pass and the old ones still do.

## Before moving on
<!-- bite: 67a38a1a-9a74-4077-ba85-196e84709107 -->

You're ready when you can say what `rest` is and why it never copies the text.

**Next:** [[practicals/dynamically-typed-programming-language-in-rust/02-a-tree-in-boxes/index|A Tree in Boxes]]. The words are in a row. A tree will show which ones belong together, and Rust has an opinion about trees.

## Related
<!-- bite: a4f02928-3ec5-40ba-b936-d5d530d1b013 -->

- [[practicals/dynamically-typed-programming-language-in-go/01-cutting-code-into-words/index|Cutting Code into Words]]: the same lexer in Go, one character at a time.
- [[compilers/02-lexical-analysis|Lexical Analysis]]: the theory.

## About this lesson
<!-- bite: 8b673da9-1cba-48c7-99c2-0144c9b235c4 -->

**Level:** Intermediate. Part 1 of 5 on writing a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed.
