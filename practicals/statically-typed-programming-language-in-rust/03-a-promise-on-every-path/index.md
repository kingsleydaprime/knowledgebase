---
id: 144ba3e4-59ef-46a2-8ad1-0aa48d3fe4a0
---

# A Promise on Every Path

**The first line of a function is a promise: give me these types, and I'll give you back that one.**

## Before you start
<!-- bite: 1170f6a5-c4e8-4a43-b080-760c1edad36f -->

You need the checker with names from [[practicals/statically-typed-programming-language-in-rust/02-names-that-keep-their-type/index|Names That Keep Their Type]].

After this lesson you will be able to:

- write the types of a function's inputs and of its answer;
- check a function without calling it, and a call without looking into the function;
- find a function that forgets to give an answer.

## What a function promises
<!-- bite: 7fb0d8ca-3e4c-4d55-a0f9-3811b221d9a4 -->

Look at this first line:

```text
fn bill(plates: number, price: number): number {
```

It says: "Give me two numbers, and you'll get a number." That's all a caller needs to know. How the work is done inside is the function's own business.

> **A function signature is the part of a function's definition that gives its name, the types of its parameters and the type of its result.**

The **parameters** are the names in the brackets. The **result** is what comes back. So a signature is the function without its body.

## Think of it like this
<!-- bite: 3cacdb0b-cae9-4564-af76-f8c48275ae6e -->

You take cloth to a tailor. The board outside says: "Bring 4 yards and your measurements. You get one agbada."

You check your side: do I have 4 yards? The tailor's boss checks the other side: does everybody who brings cloth really go home with an agbada? You don't enter the workshop, and the boss doesn't follow you home. Both of you only read the board.

Where the picture stops working: a real tailor can disappoint you in December. If our checker lets a function through, the promise about types is kept every time.

## Where we stopped
<!-- bite: 685fbc04-0430-4966-9f3a-293762ec6f19 -->

The checker knows names and blocks. For anything with `fn`, it says "I can't check functions yet".

## Step 1: why we must write it
<!-- bite: 34d26bf1-93af-4174-8273-226d5111fe3f -->

For `let price = 1500;` we worked out the type. Why not do that here too? Look at an old function:

```text
fn add(a, b) { return a + b; }
```

What type is `a`? If it's a number, `b` can be a number or a text. If it's a text, `b` can be a number, a text or a bool. There's no value to look at. There's only a name.

And `fib` calls itself. To work out what `fib` gives back, you'd first need to know what `fib` gives back!

Some languages can still work it out, with much cleverer checkers. We do what Rust does. You write the types of the parameters and the result, and inside the function you may leave out the rest.

If a function names no result, it gives back `nil`: `fn greet(name: text) { … }`.

## Step 2: a type for functions
<!-- bite: 4fd3c359-ac9e-431f-aab8-5056b3e76596 -->

A name can hold a function, so the checker needs a type for it. Replace `src/types.rs` with this:

```rust
use std::fmt;

/// What kind of value something is. We know it before the program runs.
#[derive(Debug, Clone, PartialEq)]
pub enum Type {
    Nil,
    Bool,
    Number,
    Text,
    /// What a function takes, and what it gives back.
    Function(Vec<Type>, Box<Type>),
}

/// Writes a type the way a Suya program does: fn(number, number): number
impl fmt::Display for Type {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Type::Nil => write!(f, "nil"),
            Type::Bool => write!(f, "bool"),
            Type::Number => write!(f, "number"),
            Type::Text => write!(f, "text"),
            Type::Function(params, result) => {
                let params: Vec<String> = params.iter().map(Type::to_string).collect();
                write!(f, "fn({})", params.join(", "))?;
                match **result {
                    Type::Nil => Ok(()),
                    _ => write!(f, ": {result}"),
                }
            }
        }
    }
}
```

`Vec<Type>` is the list of what goes in. The result sits in a `Box`, for the same reason as in the tree: a type that contains a type needs a known size.

## Step 2: the tree
<!-- bite: 6d63ff82-330c-40d2-befe-d042a5672347 -->

In `src/ast.rs`, `Return` learns its line, as `If` and `While` did:

```rust
    Return {
        value: Expr,
        line: usize,
    },
```

And `Function` changes. Replace it with these two:

```rust
/// One name in the brackets of a function, with its type: price: number
#[derive(Debug)]
pub struct Param {
    pub name: String,
    pub ty: Type,
}

/// The code of a function: fn add(a: number, b: number): number { return a + b; }
#[derive(Debug)]
pub struct Function {
    pub name: String,
    pub params: Vec<Param>,
    /// What it gives back. Nil if the program names no type.
    pub result: Type,
    pub body: Vec<Stmt>,
    pub line: usize,
}
```

## Step 3: the parser
<!-- bite: d54b7710-d59d-42e6-a80d-a497fdce3e26 -->

In `src/parser.rs`, add `Param` to the names from `crate::ast`. Then the part for `return` becomes this:

```rust
        if self.matches("return") {
            let value = if self.sees(";") {
                Expr::Literal(Value::Nil)
            } else {
                self.expression()?
            };
            self.expect(";")?;
            return Ok(Stmt::Return { value, line });
        }
```

In `function`, each parameter now has a type. Replace `params.push(self.name()?);` with:

```rust
            let name = self.name()?;
            self.expect(":")?;
            let ty = self.type_name()?;
            params.push(Param { name, ty });
```

After the closing bracket, read the result. This goes just above `let body = self.block()?;`, and `result,` goes below `params,` where the `Function` is built:

```rust
        let result = self.result()?;
```

And `result` itself goes under `type_name`:

```rust
    /// What a function gives back. No type means nil.
    fn result(&mut self) -> Result<Type, Error> {
        if self.matches(":") {
            return self.type_name();
        }
        Ok(Type::Nil)
    }
```

## Step 3: the evaluator, again
<!-- bite: 0ac06271-b58e-49f9-b98c-208b1a956825 -->

The compiler finds two more places in `src/interp.rs`. They need two small changes:

```rust
            Stmt::Return { value, .. } => return Ok(Flow::Return(self.eval(value, env)?)),
```

```rust
            scope.define(&param.name, value, function.line)?;
```

## Step 4: remember where we are
<!-- bite: 1d32f8e8-876b-4c5f-8c83-7b9024ef6055 -->

When the checker meets `return total;`, it has to ask: which function am I in, and what did it promise? So the `Checker` gets one more field:

```rust
/// Reads the whole tree before it runs, and refuses it if the types don't fit.
pub struct Checker {
    /// The names we have seen, with their types: one map for each open block.
    scopes: Vec<HashMap<String, Type>>,
    /// The function we are inside, if any: its name, and what it gives back.
    inside: Option<(String, Type)>,
}
```

In `check`, it starts with `inside: None,` because the program begins outside every function. And at the top of the file, take `Function` from `crate::ast` too.

## Step 4: checking a function
<!-- bite: 0096292c-9f0f-4482-b5af-2129fa1ba7a0 -->

In `statement`, `Return` leaves the group with `Print` and `Expr`. The last arm, for `Fn`, makes room for these two:

```rust
            Stmt::Fn(function) => self.function(function),
            Stmt::Return { value, line } => {
                let got = self.expr(value)?;
                match &self.inside {
                    Some((_, wanted)) if got == *wanted => Ok(()),
                    Some((name, wanted)) => fail(
                        *line,
                        format!("{name} gives back {wanted}, but this return has {got}"),
                    ),
                    None => fail(*line, "return only works inside a function"),
                }
            }
```

Then add this function under `statement`:

```rust
    /// Checks a function once, where it is made. Nobody has to call it.
    fn function(&mut self, function: &Function) -> Result<(), Error> {
        let Function {
            name,
            params,
            result,
            body,
            line,
        } = function;
        let types = params.iter().map(|param| param.ty.clone()).collect();
        // The name comes first, so the body can call its own function.
        self.define(name, Type::Function(types, Box::new(result.clone())), *line)?;

        self.scopes.push(HashMap::new());
        for param in params {
            self.define(&param.name, param.ty.clone(), *line)?;
        }
        let outside = self.inside.replace((name.clone(), result.clone()));
        self.statements(body)?;
        self.inside = outside;
        self.scopes.pop();

        if *result != Type::Nil && !body.iter().any(leaves) {
            return fail(
                *line,
                format!("{name} gives back {result}, but it can end without a return"),
            );
        }
        Ok(())
    }
```

`self.inside.replace(…)` puts in the new function and hands us the old one. We put that back at the end, because functions can sit inside functions.

The body is checked once, where the function is made. Nobody has to call it. And the parameters? We don't know their values. But we know their types, because the signature says so. That's enough.

## Step 5: checking a call
<!-- bite: 494714fa-c286-488d-8cb2-27fa6eb7b113 -->

In `expr`, the last arm becomes:

```rust
            Expr::Call {
                function,
                args,
                line,
            } => self.call(function, args, *line),
```

And this goes above `define`:

```rust
    fn call(&mut self, callee: &Expr, args: &[Expr], line: usize) -> Result<Type, Error> {
        let (params, result) = match self.expr(callee)? {
            Type::Function(params, result) => (params, *result),
            other => {
                return fail(
                    line,
                    format!("only functions can be called, but this is {other}"),
                );
            }
        };
        let name = match callee {
            Expr::Var { name, .. } => name,
            _ => "this function",
        };
        if args.len() != params.len() {
            let (wanted, got) = (params.len(), args.len());
            return fail(line, format!("{name} needs {wanted} values, but got {got}"));
        }
        for (i, (arg, wanted)) in args.iter().zip(&params).enumerate() {
            let got = self.expr(arg)?;
            if got != *wanted {
                let place = i + 1;
                return fail(
                    line,
                    format!("{name} needs {wanted} for value {place}, but got {got}"),
                );
            }
        }
        Ok(result)
    }
```

It never looks at the function's body. It compares the values you hand over with the signature, one by one, and then gives back the result type. The body was already checked against the same signature. Two people read one board, and they never have to meet.

## Step 6: every path
<!-- bite: 97184572-c07a-417f-82d0-249cfd35cabb -->

Here's a function with a hole in it:

```text
fn delivery(total: number): number {
    if total < 5000 { return 500; }
}
```

For a big order, no `return` is reached. The old Suya quietly gave back `nil`. Then somewhere far away, `total + nil` went wrong, and you'd look for the mistake in the wrong place.

![Two paths through delivery. When total is under 5000 the path ends at return 500. Otherwise the path reaches the end of the function with nothing to give back](../../images/suya-static-paths.svg)

A **path** is one way through the code. The function promised a number, so every path must end in a `return`.

## Step 6: does this statement leave?
<!-- bite: e3862504-67de-488b-bdd5-c8d58963d186 -->

Add this to `src/check.rs`, above `/// The type an operator gives`:

```rust
/// Does this statement always leave the function?
fn leaves(statement: &Stmt) -> bool {
    match statement {
        Stmt::Return { .. } => true,
        Stmt::Block(body) => body.iter().any(leaves),
        Stmt::If {
            then,
            otherwise: Some(otherwise),
            ..
        } => leaves(then) && leaves(otherwise),
        // Suya has no break, so only a return gets out of this loop.
        Stmt::While { cond, .. } => matches!(cond, Expr::Literal(Value::Bool(true))),
        _ => false,
    }
}
```

Read it as a question: "After this statement, are we surely out of the function?"

- A `return`: yes.
- A block: yes, if anything in it surely leaves.
- An `if`: only if there's an `else`, and **both** sides leave.
- A `while`: normally no, since it may run zero times. But `while true` never ends on its own. Only a `return` gets out of it.

## Step 7: run it
<!-- bite: 2a25456c-6bd0-48ea-92c6-7a9983456491 -->

Save this as `bill.suya`:

```text
# What a table pays. Delivery is free from ₦5000.
fn delivery(total: number): number {
    if total >= 5000 { return 0; }
    return 500;
}

fn bill(plates: number, price: number): number {
    let total = plates * price;
    return total + delivery(total);
}

print "₦" + bill(2, 1500);
print "₦" + bill(4, 1500);
```

```bash
cargo run bill.suya
```

```text
₦3500
₦6000
```

Now change the last line to `print "₦" + bill(4, "1500");` and run it again:

```text
line 13: bill needs number for value 2, but got text
```

Put the line back. Then delete `return 500;` and run it:

```text
line 2: delivery gives back number, but it can end without a return
```

It points at the promise, on line 2. Put that line back too.

## Step 8: test it
<!-- bite: 5b2e23c5-3614-4ed7-bc8f-57d81c13483a -->

Add these at the end of the list in `programs`:

```rust
        ("fn f() {} print f(); print f;", "nil\n<fn f>"),
        (
            "fn f(): number { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();",
            "3",
        ),
        (
            "fn fib(n: number): number { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);",
            "6765",
        ),
        (
            "let x = \"outside\"; fn show() { print x; }\nfn go() { let x = \"inside\"; show(); } go();",
            "outside",
        ),
        (
            "fn size(n: number): text { if n > 5 { return \"big\"; } else { return \"small\"; } }\nprint size(9);",
            "big",
        ),
```

These at the end of the list in `refused_before_running`:

```rust
        (
            "fn f(a: number) {}\nf();",
            "line 2: f needs 1 values, but got 0",
        ),
        ("fn f(a) {}", "line 1: expected : but found )"),
        (
            "fn f(a: number) {} f(\"rice\");",
            "line 1: f needs number for value 1, but got text",
        ),
        (
            "fn f(): number { return \"rice\"; }",
            "line 1: f gives back number, but this return has text",
        ),
        (
            "fn f() { return 1; }",
            "line 1: f gives back nil, but this return has number",
        ),
        (
            "fn f(n: number): number { if n > 1 { return n; } }",
            "line 1: f gives back number, but it can end without a return",
        ),
        (
            "fn f(n: number): number { while n > 1 { return n; } }",
            "line 1: f gives back number, but it can end without a return",
        ),
        ("return 1;", "line 1: return only works inside a function"),
        (
            "fn f() {} print \"₦\" + f();",
            "line 1: + can't join text and nil",
        ),
        (
            "let a = 1; a();",
            "line 1: only functions can be called, but this is number",
        ),
```

And this at the end of the list in `stopped_while_running`:

```rust
        (
            "fn f() { return f(); } f();",
            "line 1: f called itself too many times",
        ),
```

`cargo test` says three passed.

The last one is worth a look. `f` calls itself for ever. Its types are perfect, so the checker lets it go, and it stops while running. Like dividing by zero, it's not a question of types.

**Lab:** these files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/statically-typed-programming-language-in-rust/03-a-promise-on-every-path/labs/rust) beside this lesson.

## Your project so far
<!-- bite: 1036bdc4-a088-4c89-982d-550f596f3d7b -->

```text
suya-static/
├── bill.suya       ← functions with types
├── fizzbuzz.suya
├── shop.suya
└── src/
    ├── ast.rs      ← parameters and results have types
    ├── check.rs    ← checks functions, calls and every path
    ├── interp.rs
    ├── parser.rs   ← reads the types in a first line
    ├── tests.rs
    ├── types.rs    ← functions have a type
    └── …           ← the rest is as it was
```

## Common pitfalls and traps
<!-- bite: 0ea48f62-8244-4c0d-a763-550f232647db -->

1. **Making the function's name after checking its body.** Then `fib` wouldn't know the name `fib`.
2. **Forgetting to put back `inside`.** After an inner function, a `return` in the outer one would be compared with the wrong promise.
3. **Counting an `if` without `else` as leaving.** There's a way past it.

## Check your understanding
<!-- bite: bc067a35-dff8-45ab-b567-6dcc8afab4d1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8efcda24" -->
   `fn half(n: number): number { return n / 2; }` is never called. When does our checker look at its body?

   - [ ] Never
   - [x] Once, where the function is made
   - [ ] Every time it's called

   <details><summary>Answer</summary>

   Once, where it's made. The types of the parameters come from the signature, so no call is needed.

   </details>

2. <!-- q: mcq id="baf06ae1" -->
   Each of these is the body of a function that promised a number. Which ones does our checker accept?

   - [ ] `if n > 0 { return 1; }`
   - [x] `if n > 0 { return 1; } else { return 2; }`
   - [ ] `while n > 0 { return 1; }`
   - [x] `while true { return 1; }`

   <details><summary>Answer</summary>

   The second and the fourth. In the first, there's a way past the `if`. In the third, the loop may run zero times. `while true` can only be left by a `return`.

   </details>

3. <!-- q: exact id="9b249dfa" answer="nil" -->
   A Suya function begins with `fn greet(name: text) {`. What type does it give back?

   <details><summary>Answer</summary>

   **nil**. No type after the brackets means that it gives back nothing useful.

   </details>

4. <!-- q: open id="7ae57aa2" -->
   Someone changes the inside of `delivery`, but not its first line. Do the functions that call it have to be checked again? Why?

   <details><summary>Answer</summary>

   Model answer: no. The callers were only compared with the signature, and that's the same as before. Only the body of `delivery` has to be compared with it again.

   </details>

## Practice — independent task
<!-- bite: dcb7e01a-5b3a-4b20-9d7b-d188958ffd78 -->

After a `return`, nothing else in the function can run. Yet our checker says nothing about this:

```text
fn f(): number { return 1; print 2; }
```

1. In `function`, use `leaves` to find a statement that surely leaves, and has more code after it.
2. Refuse it with `f has code that can never run`, on the function's line.
3. Look only at the function's own statements, not into its blocks.

**Done when** the program above is refused, `fn f(): number { if true { return 1; } print 2; return 3; }` is still accepted, and all the old tests pass.

<details><summary>Hint</summary>

`body.iter().position(leaves)` gives the place of the first statement that leaves, if there is one. Compare it with `body.len()`.

</details>

## Before moving on
<!-- bite: cb95aa51-787d-4a34-bec9-2ab34f2679a5 -->

You're ready when you can explain how a function and its caller are both checked without looking at each other.

**Next:** [[practicals/statically-typed-programming-language-in-rust/04-a-function-is-a-type-too/index|A Function Is a Type Too]]. `orders.suya` has a function that gives back a function. What do we write after its colon?

## Related
<!-- bite: 5223776b-bb6b-42f5-92e1-3c5802a71024 -->

- [[practicals/dynamically-typed-programming-language-in-rust/04-following-the-compiler/index|Following the Compiler]]: how these functions run.
- [[compilers/05-type-systems-and-checking|Type Systems and Checking]]: how some languages manage without written signatures.

## About this lesson
<!-- bite: 89988d2e-afce-4c65-bd5d-91e4a4c56d9f -->

**Level:** Intermediate. Part 3 of 5 on adding types to a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed. The practice task was solved and run.
