---
id: 8196a30d-b104-428c-bdd2-27ff8e44e324
---

# Lifetimes

**A lifetime is how long a reference stays valid, and annotations describe those spans so the compiler can check them.**

## Before you start
<!-- bite: 90f619fb-efdf-4631-9ae9-ea7a26aaf20a -->

You need the borrowing programme from [[languages/03-rust/04-borrowing-and-references|04 — Borrowing and References]]: a dish measured, changed and read by reference, slices returned from one function and used before the next mutation. You should be able to say the borrow rule from memory and point at the last use that ends any borrow in that programme. This lesson names the windows those borrows live in, shows the one signature shape that must spell a relationship out, and shows why almost every other signature never does.

After this lesson you will be able to:

1. Say what a lifetime is and what an annotation does — and does not — change about how long anything lives.
2. Read `longest<'a>(x: &'a str, y: &'a str) -> &'a str` word by word and predict which scope its result is confined to.
3. Apply the three elision rules to decide whether a signature needs annotations, including the `&self` rule that covers most methods.
4. Hold a borrowed field in a struct with a declared lifetime, tell `&'static T` from `T: 'static`, and recognise an outlives bound when it appears.

## What lifetimes are
<!-- bite: 6b1a1960-e7d7-4299-8320-80ca23c842b2 -->

[[languages/03-rust/04-borrowing-and-references|Lesson 04]] ended at a boundary: every borrow there was proved inside one function, where the compiler could follow each handle from creation to last use on its own. But what happens at the moment a borrow crosses a function boundary — say, a function handed two borrowed strings that chooses at runtime which one to hand back? The compiler then needs the relationship between the inputs and the output stated in the signature, so it can check every caller against that relationship without guessing. That statement is a lifetime annotation, and this lesson is about reading it, writing it in the rare cases that need it, and recognising the common cases where elision writes it for you.

## Think of it like this
<!-- bite: 90085405-b452-4a2f-939b-955b0e79b19a -->

Think of a bus ticket. It is only valid until the end of the trip printed on it: you may show it as many times as you like during the journey, and showing it afterwards is a mistake no conductor will wave through. The ticket does not lengthen the journey, and the journey does not stop because tickets exist; the printed end is a statement about a trip that was already fixed.

**Where the analogy stops working.** A conductor reads one ticket at a time and can be persuaded. The compiler compares every ticket it is handed against the actual scopes of the things borrowed, rejects a ticket whose trip ends before its use, and does so before the programme runs. It also lets the common tickets go unwritten: where the journey is obvious from the shape of the request, no printed end is demanded at all, which is elision below.

## Where we stopped
<!-- bite: 35bda105-7785-4edc-afec-9d1033c4a03c -->

`bill/src/main.rs` holds the [[languages/03-rust/04-borrowing-and-references|lesson 04]] program: the dish measured by `&str`, grown by `&mut String`, two readers before one last writer, and a first word returned as a slice. `bill-experiments/` holds the slices and four-patterns programmes. This lesson rewrites `main.rs` around a zero-copy parser that borrows the order text instead of copying it, plus a longest-string experiment and a parser experiment, and catalogues the two refusals that teach lifetimes faster than any correct programme: the unannotated choice and the result that outlives its shorter input.

## Terms used in this lesson
<!-- bite: b95c7bfc-dbb3-403f-9173-6f6cb80a4746 -->

1. **Lifetime**: The scope during which a reference is valid — the stretch of programme time from the value's creation to its drop, within which the reference may be used. Every reference has one.
2. **Lifetime annotation**: A label such as `'a` written in a signature to state a relationship between lifetimes, for example that an output reference lasts no longer than a named input. It describes; it does not extend anything.
3. **Elision**: The compiler's inference of lifetimes that a signature leaves unwritten, following three fixed rules. When the rules fully determine the answer, you write no annotations at all.
4. **Static lifetime**: Written `'static`, the lifetime spanning the whole programme. String literals hold it, because they are baked into the binary's static data.
## Terms used in this lesson: continued
<!-- bite: a703eb9d-34c4-496f-a609-e51d1ed9d179 -->

5. **Static bound**: Written `T: 'static`, the requirement that a type contains no non-`'static` references — it owns its data or holds only `'static` references. It does not mean the value lives forever.
6. **Outlives bound**: Written `'b: 'a`, the statement that lifetime `'b` lasts at least as long as lifetime `'a`. A reference with the longer lifetime may be used wherever the shorter is expected, because lifetimes are covariant in most positions.
7. **Higher-ranked bound**: Written `for<'a>`, the requirement that something work for any lifetime `'a`, not one particular one. It is usually inferred, and you meet it explicitly mostly around stored closures.

## What they actually are
<!-- bite: 68c62797-8d54-4dfa-bd5e-a9bf69fb51c6 -->

A lifetime is **the scope for which a reference is valid**. Every reference has one; the compiler infers it almost always. Annotations appear only when it cannot.

The crucial thing to get straight, because it is the usual misconception:

> **Lifetime annotations do not change how long anything lives.** They *describe* a relationship between the lifetimes of existing values, so the compiler can check it.

You are not allocating or extending anything. You are telling the compiler "the reference coming out is valid as long as the one going in", and it verifies you. The values lived exactly as long as their scopes said they did, annotations or no annotations; the annotation only makes the relationship checkable across a boundary the compiler cannot see through.

**Done when** you can say in one sentence what an annotation changes (what the compiler may assume) and what it does not change (how long any value lives).

## Why they're needed
<!-- bite: 3ff7d04c-1fb2-466b-8d96-412fc064b469 -->

The one shape that needs them, as a fragment; worked example 3 runs it whole and failing:

```rust
// fragment — not a complete program
fn longest(x: &str, y: &str) -> &str {      // ERROR E0106: missing lifetime specifier
    if x.len() > y.len() { x } else { y }
}
```

The compiler cannot tell whether the return value borrows from `x` or from `y` — it depends on runtime data. Without knowing, it cannot check that the result does not outlive whichever it came from.

```rust
// fragment — not a complete program. Run whole in worked example 1.
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() { x } else { y }
}
```

## Why they're needed: the shorter scope wins
<!-- bite: 970716f1-c64e-4121-a8c6-106e0642c042 -->

Read `'a` as a label: "these two inputs and the output all share a lifetime." Concretely, `'a` resolves to the **shorter** of the two inputs' lifetimes, and the compiler checks the caller against that:

```rust
// fragment — not a complete program. The use after the block fails: worked example 3 runs it whole.
let s1 = String::from("long string");
let result;
{
    let s2 = String::from("short");
    result = longest(&s1, &s2);      // 'a is the shorter one — s2's scope
}
println!("{}", result);              // ERROR E0597: s2 doesn't live long enough
```

That error is the whole feature working. In C++ this compiles and reads freed memory. The result is not forbidden to exist; it is forbidden to be *used* past the end of the shorter input it might have come from, because the compiler must assume it did.

## Why they're needed: only where it constrains
<!-- bite: ac3524c2-379d-415f-8221-8b7d65dc78dc -->

Note that a lifetime only needs to appear where it constrains something:

```rust
// fragment — not a complete program. Run whole in worked example 1.
fn first<'a>(x: &'a str, _y: &str) -> &'a str { x }   // _y is unrelated; give it its own
```

The unused input needs no label tying it to the output, because the output never borrows from it. Annotating everything uniformly would state relationships that do not exist and refuse callers for no reason; the discipline is to label exactly the inputs the output can come from.

## Elision — why you rarely write them
<!-- bite: 59b80112-8077-4349-91a0-de057de39002 -->

Three rules let the compiler infer lifetimes in the common cases. If they fully determine the answer, you write nothing:

1. **Each elided input lifetime gets its own parameter.**
2. **If there is exactly one input lifetime, it is assigned to all output lifetimes.**
3. **If one of the inputs is `&self` or `&mut self`, its lifetime is assigned to all output lifetimes.**

```rust
// fragments — signatures only
fn first_word(s: &str) -> &str { }        // rule 2 — unambiguous, no annotation needed
```

That fragment is a signature sketch, not a runnable body: worked example 1 of [[languages/03-rust/04-borrowing-and-references|lesson 04]] already ran `first_word` whole and printing. The pattern is the point — one input lifetime, one output, rule 2 ties them without a word written.

## Elision: why methods almost never need them
<!-- bite: 73e2d5d5-8d64-4f93-9406-4b6e3bfb5513 -->

Rule 3 is why methods almost never need annotations, and it is also why `longest` *does* need one: two inputs, no `self`, so rules 1 and 2 leave the output ambiguous. A method returning a borrow is presumed to borrow from its receiver:

```rust
// fragment — not a complete program
impl Parser {
    fn name(&self) -> &str { &self.input }  // rule 3 — output borrows from self
}
```

Here the field is `input`, the borrowed text the parser holds; the original sketch of this example named a field the struct did not have, and the corrected field is the one the structs bite below declares. The presumption is the useful kind of wrong to have stated: if a method truly returned a borrow of something else, it would say so with an annotation, and the compiler would check that claim instead.

**Done when**, shown any new signature, you can run the three rules in order and say either "elided, by rule 2" or "annotated, because rule 1 leaves two candidates and there is no `self`."

## Lifetimes in structs
<!-- bite: d3eb4351-1736-4ce9-b6f1-21a25c13bdc9 -->

A struct holding a reference must declare that it cannot outlive what it borrows:

```rust
// fragment — not a complete program. Run whole in worked example 2.
struct Parser<'a> {
    input: &'a str,
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a str) -> Self { Parser { input, pos: 0 } }

    fn rest(&self) -> &str { &self.input[self.pos..] }   // rule 3 applies
}
```

`Parser<'a>` means "a Parser that borrows something living at least `'a`". This is the zero-copy parsing pattern: the parser holds slices into the original buffer rather than allocating `String`s, which is a real performance win and a place Rust shines. Worked example 2 runs this parser whole, advances it past `jollof `, and still has the original text usable afterwards, because dropping the parser drops only its slice handles.

## Lifetimes in structs: when to own instead
<!-- bite: d69d4bb3-6f8d-487e-874d-3814dee9ed36 -->

**When a struct starts collecting lifetime parameters, consider owning the data instead.** A `String` field rather than an `&'a str` costs an allocation and removes the constraint entirely: the struct can outlive any single buffer, move freely, and be stored beside the text it parses. Fighting three lifetime parameters to avoid one `clone()` in a config struct is a bad trade. Measure before assuming the copy matters; in application code it usually does not, and in hot parsing loops it sometimes does, which is exactly the order to decide in.

## `'static`
<!-- bite: 57afb1ec-c528-4e21-9d3a-129d091552ce -->

```rust
// fragment — not a complete program. Run whole in worked example 1.
let s: &'static str = "I live for the whole program";
```

`'static` means the reference is valid for the program's entire duration. String literals are `'static` because they are baked into the binary.

## `'static`: the bound that does not mean forever
<!-- bite: 20e617d7-b830-4a64-886a-7274bc9d5fcc -->

Two distinct meanings get conflated, and keeping them apart removes most `'static` confusion:

- **`&'static T`** — a reference valid forever, like the literal above.
- **`T: 'static`** — a *type* that contains no non-`'static` references: it either owns all its data or only holds `'static` references. `String` is `T: 'static`. `&'a str` is not.

The second is what you see in thread-spawn and async bounds: `thread::spawn` requires `F: 'static` because the closure might outlive the caller. It does **not** mean "lives forever"; it means "does not borrow anything short-lived". Worked example 1 runs a small function under that bound accepting both an owned `String` and a plain integer, which is the ownership meaning in action.

When the compiler suggests adding a `'static` bound, that is usually the wrong fix. It is telling you something borrowed is escaping a scope, and the right answer is normally to own it — `to_owned()`, `Arc`, or restructuring — not to promise it lives forever.

## Bounds and subtyping
<!-- bite: 8486d15c-5580-4ed2-8183-4106ce437b67 -->

```rust
// fragment — not a complete program. Constructed whole in worked example 1.
struct Wrapper<'a, 'b: 'a> {    // 'b outlives 'a
    long: &'b str,
    short: &'a str,
}
```

`'b: 'a` reads "'b outlives 'a". You will meet this rarely, mostly in library code.

Lifetimes are **covariant** in most positions, meaning a longer lifetime can be used where a shorter one is expected — which is why passing a `'static` reference to a function wanting `&'a str` just works, as worked example 1 does with its literals.

## Higher-ranked bounds
<!-- bite: 3c2952c7-72bd-439d-9cb8-4d4408e1ccb4 -->

```rust
// fragment — not a complete program. Run whole in worked example 1.
fn apply<F>(f: F) where F: for<'a> Fn(&'a str) -> &'a str { }
```

`for<'a>` means "for *any* lifetime `'a`", not one specific one — the function must work for all of them. It is usually inferred; you will only write it explicitly for closures stored in structs. Filed here so it is not alarming when you see it: the worked example calls it with an identity closure under two different borrows, and the bound is what licenses both calls.

## Practical advice
<!-- bite: 157b8c0d-2892-4d0b-9a8c-ea2984300f34 -->

1. **Do not add lifetimes until the compiler asks.** Elision covers most code.
2. **When you are stuck, try owning the data.** `String` over `&'a str`, `Vec<T>` over `&'a [T]`. Correct first, optimise later.
3. **Read the error message.** "Borrowed value does not live long enough" names the exact scope that ends too early.
4. **`'static` in an error is a hint, not usually the fix.** It means something is escaping.
5. **Multiple lifetime parameters are a smell** in application code. Common and correct in libraries; usually over-engineering elsewhere.

Lifetimes are the last big concept of the hard part, and they are less used day to day than ownership and borrowing. Most application Rust has almost no explicit lifetime annotations at all — which is the design working, not a gap in your reading.

## The bill program now parses without copying
<!-- bite: 0ca7ae78-d458-4e61-9793-2b79d37a27c2 -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. The parser borrows the order text, the longest of two orders is chosen by length under one shared label, and no text is copied anywhere:

```rust
struct Parser<'a> {
    input: &'a str,
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a str) -> Self {
        Parser { input, pos: 0 }
    }

    fn rest(&self) -> &str {
        &self.input[self.pos..]
    }

    fn first_word(&self) -> &str {
        match self.rest().find(' ') {
            Some(i) => &self.rest()[..i],
            None => self.rest(),
        }
    }
}

fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() {
        x
    } else {
        y
    }
}

fn main() {
    let order = String::from("jollof rice beans");
    let parser = Parser::new(&order);
    println!("first word {}", parser.first_word());
    println!("rest {}", parser.rest());

    let a = String::from("long order");
    let b = String::from("short");
    println!("longest {}", longest(&a, &b));

    let late: &'static str = "kitchen open all day";
    println!("{late}");
}
```

**Done when** the first word and the rest print from the borrowed order, the longest of the two strings is `long order`, and you can say which elision rule covered `rest` and which annotation `longest` needed and why.

## Worked example 1: longest, first, static and friends
<!-- bite: 30dde4bf-9869-4d66-b2fb-b3c8a12b0200 -->

Save as `bill-experiments/longest_static.rs` and run it from `bill-experiments/`:

```rust
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() {
        x
    } else {
        y
    }
}

fn first<'a>(x: &'a str, _y: &str) -> &'a str {
    x
}

fn needs_static<T: 'static>(value: T) -> &'static str {
    let _held = value;
    "owned and safe"
}

struct Wrapper<'a, 'b: 'a> {
    long: &'b str,
    short: &'a str,
}

fn apply<F>(f: F)
where
    F: for<'a> Fn(&'a str) -> &'a str,
{
    let owned = String::from("beans");
    println!("apply saw {}", f(&owned));
    println!("apply saw {}", f("rice"));
}

fn main() {
    let s1 = String::from("long string");
    let s2 = String::from("short");
    println!("longest {}", longest(&s1, &s2));
    println!("first {}", first(&s1, &s2));

    let literal: &'static str = "I live for the whole program";
    println!("{literal}");
    println!("longest of literals {}", longest("aaa", "b"));

    // String owns its data, so String is 'static as a type.
    println!("{}", needs_static(String::from("owned")));
    println!("{}", needs_static(42));

    let w = Wrapper {
        long: "long-lived words",
        short: "short",
    };
    println!("wrapper {} / {}", w.long, w.short);

    apply(|s: &str| s);
}
```

## Worked example 1: the trace
<!-- bite: f790a82a-f410-4400-842a-e22c8bcf313a -->

```text
longest long string
first long string
I live for the whole program
longest of literals aaa
owned and safe
owned and safe
wrapper long-lived words / short
apply saw beans
apply saw rice
```

`longest` chose by length, $11$ against $5$, and returned the long string; `first` returned its labelled input untouched by the unlabelled one. The literal printed under a `'static` reference, and the same literal family was passed to `longest` where a short `'a` was wanted — covariance letting the forever-lifetime shrink to fit. Both `needs_static` calls printed the same safe line: an owned `String` and a plain integer each satisfy `T: 'static` because neither borrows anything short-lived, which is the bound's whole meaning. The wrapper held its long and short fields under the outlives bound, and `apply` ran its identity closure twice, once over an owned local and once over a literal, the two lifetimes the higher-ranked bound quantifies over.

## Seeing the lifetime relationship
<!-- bite: ffd97590-04ec-440b-a4a8-e872147b2107 -->

The shared label from `longest` pictured: the result confined to the shorter input's scope, a use past that end refused, and the `'static` span covering the whole programme by contrast.

![The lifetime relationship pictured as the result of longest confined to the intersection of its two inputs scopes ending when the shorter input s2 ends with a later use rejected by error E0597, beside a static reference spanning the whole program, and the annotation describing the relationship without changing how long anything lives](images/rust-lifetime-relationship.svg)

## Worked example 2: the parser that only borrows
<!-- bite: 517d7a20-2863-4839-84a7-f7a9538dd646 -->

Save as `bill-experiments/parser_check.rs` and run it from `bill-experiments/`:

```rust
struct Parser<'a> {
    input: &'a str,
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a str) -> Self {
        Parser { input, pos: 0 }
    }

    fn name(&self) -> &str {
        self.input
    }

    fn rest(&self) -> &str {
        &self.input[self.pos..]
    }

    fn advance(&mut self, n: usize) {
        self.pos += n;
    }
}

fn main() {
    let text = String::from("jollof rice beans");
    let parser = Parser::new(&text);
    println!("name {}", parser.name());
    println!("rest {}", parser.rest());

    let mut parser = Parser::new(&text);
    parser.advance(7);
    println!("after 7: {}", parser.rest());
    drop(parser);
    println!("text still usable: {text}");
}
```

## Worked example 2: the trace
<!-- bite: d7ab85aa-739b-4f9e-be75-72ffea18aab3 -->

```text
name jollof rice beans
rest jollof rice beans
after 7: rice beans
text still usable: jollof rice beans
```

`name` and the first `rest` both read the whole borrowed order, the second by rule 3 elision from `&self` with no annotation anywhere in the impl's method signatures. `advance(7)` moved `pos` past `jollof ` — six letters plus the space — so the next `rest` reads `rice beans`. Dropping the parser then dropped only its two-word slice handle and a `usize`, leaving `text` itself fully usable on the last line: the zero-copy bargain, observed. Had the parser owned a `String` instead, that last line would still compile; the difference would be one allocation paid at construction for freedom the programme never used, which is the owning-instead bite's measuring advice in miniature.

## Worked example 3: the two refusals that teach lifetimes
<!-- bite: 09cf527d-5cc0-42d5-80f4-ab573c2fa97d -->

Two complete programmes, each an **intentional failure**. First, the unannotated choice:

```rust
fn longest(x: &str, y: &str) -> &str {
    if x.len() > y.len() {
        x
    } else {
        y
    }
}

fn main() {
    println!("{}", longest("aaa", "b"));
}
```

```text
error[E0106]: missing lifetime specifier
  |
1 | fn longest(x: &str, y: &str) -> &str {
  |               ----     ----     ^ expected named lifetime parameter
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `x` or `y`
help: consider introducing a named lifetime parameter
  |
1 | fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
```

## Worked example 3: lifetime refusals, continued
<!-- bite: 7f0a96d1-41ee-4f3c-974a-0b81a7c2f3c9 -->

Second, the annotated function used past its shorter input. This complete program is also an **intentional failure**:

```rust
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() {
        x
    } else {
        y
    }
}

fn main() {
    let s1 = String::from("long string");
    let result;
    {
        let s2 = String::from("short");
        result = longest(&s1, &s2);
    }
    println!("{result}");
}
```

```text
error[E0597]: `s2` does not live long enough
  |
13 |         let s2 = String::from("short");
  |             -- binding `s2` declared here
14 |         result = longest(&s1, &s2);
  |                               ^^^ borrowed value does not live long enough
15 |     }
  |     - `s2` dropped here while still borrowed
16 |     println!("{result}");
  |                ------ borrow later used here
```

**Done when** both errors have been seen whole, you can trace `'a` to the end of `s2`'s block in the second, and you can say which of the three elision rules refused to write the first signature's label for you.

## The Rust in this lesson
<!-- bite: b2944783-c70e-418f-b870-407c84a44403 -->

1. **Lifetimes describe, never extend**: An annotation states a relationship between existing scopes so the compiler can check it; no value lives a moment longer for being labelled.
2. **The shared label**: `longest<'a>(x: &'a str, y: &'a str) -> &'a str` confines its result to the shorter input's lifetime, and only the constraining inputs need labels.
3. **Elision**: One input lifetime per parameter; a single input lifetime flows to all outputs; `&self` or `&mut self` flows to all outputs. Rules that fail to determine a unique answer are where annotations begin.
4. **Lifetimes in structs**: `Parser<'a>` declares it borrows text living at least `'a` — the zero-copy parsing pattern, weighed against owning a `String` when parameters pile up.
## The Rust in this lesson: continued
<!-- bite: 52221e66-a117-41fc-82bc-2950622612f1 -->

5. **`'static` twice**: `&'static T` is a reference valid for the whole programme, as literals are; `T: 'static` is a type holding no short-lived borrows, as `String` qualifies and `&'a str` does not.
6. **Bounds and covariance**: `'b: 'a` states an outlives relationship for library-shaped types, and a longer lifetime serves wherever a shorter is wanted.
7. **Higher-ranked bounds**: `for<'a>` quantifies over every lifetime at once, usually inferred, written explicitly around stored closures.

## Common pitfalls and traps
<!-- bite: 7a228dac-b7c0-4c25-b173-2f8fe6628f3d -->

1. **Believing an annotation lengthens a value.** Writing `'a` never keeps a buffer alive one line longer. It only advertises a relationship the compiler then enforces, so "annotate to fix the drop" repairs nothing.
2. **Annotating every reference uniformly.** Labelling inputs the output never borrows from invents constraints that refuse legal callers. Label the inputs the output can actually come from.
3. **Adding `'static` where the compiler suggests it.** A suggested `'static` bound almost always means something borrowed is escaping its scope. Own the data, shorten the scope, or restructure — do not promise forever.
## Common pitfalls and traps: continued
<!-- bite: 7ae841fc-12c3-485b-9184-824fa22037ae -->

4. **Reading `T: 'static` as "lives forever".** It means "borrows nothing short-lived". A fresh `String` satisfies it for the whole call and is dropped at the call's end, quite legally.
5. **Fighting several lifetime parameters to save one copy.** Each parameter is a constraint every constructor and caller must satisfy. A `String` field or a `Vec` costs an allocation and deletes the whole class of refusals.
6. **Expecting elision to read your mind between two inputs.** Two borrowed inputs and a borrowed output with no `self` is exactly the ambiguous shape: the compiler asks which one, and the label is your answer.
## Common pitfalls and traps: continued again
<!-- bite: b0481c33-85fc-4559-9bee-575c92db8068 -->

7. **Confusing the label with the values.** `'a` is not a variable holding a string; it is a name for a scope. Two references sharing `'a` need not point at the same text, only inside scopes that overlap enough.
8. **Blaming the annotation for a scope error.** When E0597 fires, the block that ends too early is named in the message. Moving the use inside that scope, or owning the shorter value, fixes it; relabelling does not.

## Check your understanding
<!-- bite: 38637aa8-3a05-46a8-9c7f-7434a9dfa996 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4ecde01a" -->
   What does adding a lifetime annotation to a signature change?

   - [ ] How long the borrowed values live, by extending the shorter one
   - [x] What the compiler may assume about the relationship between inputs and output, so it can check callers
   - [ ] Whether the values are copied when passed

   <details><summary>Answer</summary>

   Only the compiler's assumptions. Annotations describe relationships between existing scopes and change no lifetime and no copying; the values live exactly as long as their scopes dictate either way.

   </details>

2. <!-- q: gap id="a8c56497" answers="relationship" accept="the relationship|relationships" -->
   A lifetime annotation describes a ___ between the lifetimes of existing values; it does not change how long anything lives.

   <details><summary>Answer</summary>

   A relationship. `longest<'a>` states that the output shares its lifetime with both inputs, and the compiler checks every caller against that stated relationship.

   </details>

3. <!-- q: exact id="b754cb43" answer="E0597" accept="e0597" -->
   `result` is assigned from `longest(&s1, &s2)` inside `s2`'s block and printed after it. Type the error code.

   <details><summary>Answer</summary>

   E0597, `s2` does not live long enough. The shared label `'a` resolves to the shorter scope, `s2`'s block, and the print sits past its end.

   </details>

4. <!-- q: mcq id="730f0d82" -->
   `fn first_word(s: &str) -> &str` carries no annotation. Which elision rule covers it?

   - [ ] Rule 3, the `&self` rule, because methods elide
   - [x] Rule 2, because there is exactly one input lifetime to assign to the output
   - [ ] Rule 1, because every input gets its own parameter

   <details><summary>Answer</summary>

   Rule 2. One input lifetime exists, so it is assigned to the one output lifetime. Rule 1 names the inputs separately but says nothing about outputs, and there is no `self` here for rule 3.

   </details>

5. <!-- q: exact id="3432cf50" answer="'static" accept="static|'static lifetime" -->
   A string literal assigned to a `&str` binding can be used for the whole programme. Type the lifetime name for that span.

   <details><summary>Answer</summary>

   `'static`. Literals live in the binary's static data, so their slices remain valid for the programme's entire duration.

   </details>

6. <!-- q: open id="e18ebb22" -->
   In your own words: what does the bound `T: 'static` require of `T`, and why is a fresh `String` allowed under it?

   <details><summary>Answer</summary>

   Model answer: it requires that `T` contain no references to anything short-lived — either it owns all its data or every reference inside it is itself `'static`. A `String` owns its heap buffer outright, so there is no borrowed scope for it to outlive, and it may be dropped whenever its owner dies without dangling anything.

   </details>

## Check your understanding: worked problems
<!-- bite: 4594e3ac-3757-4c4b-a1ce-de2a2ef9b40d -->

1. <!-- q: exact id="c87e145a" answer="long string" accept="long string|the long string" -->
   `longest` is called with `"long string"` and `"short"`. Type the returned text.

   <details><summary>Answer</summary>

   `long string`. The body compares lengths — $11$ against $5$ — and returns the longer input, which the shared label then confines to the shorter input's scope at the caller.

   </details>

2. <!-- q: exact id="5f1185e3" answer="covariant" accept="covariance|covariant" -->
   A `'static` reference is passed where `&'a str` is wanted, and it is accepted. Lifetimes are ___ in most positions, meaning a longer lifetime may serve wherever a shorter is expected. Type the one word.

   <details><summary>Answer</summary>

   Covariant. A longer lifetime may be used where a shorter one is expected, never the reverse. The literal passed to `longest` in the worked example is exactly that shrinking from `'static` to `'a`.

   </details>

3. <!-- q: mcq id="f6429c35" -->
   A method `fn rest(&self) -> &str` returns a slice of the receiver's own field. No annotation is written. Why does that compile?

   - [ ] The compiler guesses the longest possible lifetime
   - [x] Elision rule 3 assigns the `&self` lifetime to the output
   - [ ] Methods are exempt from borrow checking

   <details><summary>Answer</summary>

   Rule 3. With `&self` among the inputs, its lifetime is assigned to all output lifetimes, which is why the parser's `rest` needs no label and exactly describes borrowing from the receiver.

   </details>

4. <!-- q: open id="35030244" -->
   A struct collects three lifetime parameters and every constructor fights the compiler, all to avoid copying one config string. Apply the lesson's advice: what do you try first, and what does it cost?

   <details><summary>Answer</summary>

   Model answer: own the data — change the borrowed field to a `String` (or clone once at construction). The cost is one heap allocation and a copy per construction; the gain is deleting the lifetime parameters, their every call-site constraint, and the refusal class they kept generating. Measure afterwards whether the copy shows up anywhere that matters.

   </details>

## Practice — independent task
<!-- bite: f456246a-7c41-4eee-b0fe-776c88338779 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Write `bill-experiments/predict_lifetimes.rs`: call `longest` with the longer string created inside a block and the shorter outside it, predict in a comment whether printing the result after the block compiles, then run it and read the verdict — repairing it by moving the print inside the block.
2. In the `bill/` parser, add a method returning the text after the first space by borrowing from `self`, writing no annotation, and state in one sentence which elision rule covered it.
## Practice — independent task: continued
<!-- bite: 63537ec0-3b1b-4f0e-8af7-068a962a21d2 -->

3. Change a copy of the parser to own its input as a `String`, run the same prints, and write one sentence beside the code on what the ownership cost and bought.
4. Write the unannotated `longest` from scratch on purpose, read E0106 whole, then annotate it minimally — labels only on the inputs the output can come from.

**Done when** the outlived-result prediction matched the compiler's verdict and its repaired version prints inside the block, the new parser method compiles annotation-free with its rule named, the owning parser runs beside the borrowing one with its cost sentence written, and the minimal annotation fixes E0106.

## Your project so far
<!-- bite: cd7349dc-5a12-45d6-bd62-e682d12055a2 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 05: a zero-copy Parser borrowing the order, longest under a shared label, a static line
bill-experiments/
├── bindings_types.rs           ← lesson 02 worked example 1: shadowing, overflow four ways, conversions, compound types
├── expressions.rs              ← lesson 02 worked example 2: if, match, block and loop as values, ranges, labelled break
├── strings_check.rs            ← lesson 02 worked example 3: owned String, borrowed slice, greet, UTF-8 counts
├── move_copy_drop.rs           ← lesson 03 worked example 1: clone, mem::take, Copy, reverse-order drops, explicit drop
├── functions_partial.rs        ← lesson 03 worked example 2: takes, gives, take-and-give-back, partial move, remove and take
├── nll_slices.rs               ← lesson 04 worked example 1: last-use borrows, text and vector slices, general signatures
├── four_patterns.rs            ← lesson 04 worked example 2: shorten, restructure, split fields and slices, clone-out last
├── longest_static.rs           ← lesson 05 worked example 1: shared label, first, the static bound, outlives wrapper, for-all bound
└── parser_check.rs             ← lesson 05 worked example 2: Parser<'a> borrowing the text, advancing, dropping only its handles
```

## Tradeoffs, limits and extensions
<!-- bite: 2cee9d58-adcc-43a2-aba5-2633d28e2745 -->

Lifetimes turned out to be the smallest of the hard three: a naming layer over scopes the compiler already tracked, written explicitly only where a boundary hides which input an output borrows from. The trade it offers is precision about relationships in exchange for occasional signature ceremony in library-shaped code — structs of borrowed fields, outlives bounds, higher-ranked closures — and the standing temptation to over-annotate, which the practical advice answers by owning the data and measuring. What remains genuinely open after this lesson is everything the ownership rules enable rather than enforce: modelling data with structs and enums, where these borrowed fields will meet owned ones, is the next modelling stretch of the subject.

## Before moving on
<!-- bite: da93f650-9ae2-4044-baa2-310347dd8147 -->

The hard part stands complete: one owner at a time, one writer or many readers under last-use endings, and labels that describe those relationships across boundaries without changing them — proved on one small bill programme that now parses borrowed text, chooses a longest order, and drops nothing by accident. Data well-shaped is asking for behaviour and shape together: records to hold an order in, choices of dish stated as types, and matching that refuses the unhandled case.

**Next:** [[languages/03-rust/06-structs-enums-and-pattern-matching|06 — Structs, Enums and Pattern Matching]]. Sum types, exhaustive `match`, and making invalid states unrepresentable, on the same `bill/` programme.

## Related
<!-- bite: 10525222-e170-4794-b443-7f06a43668ae -->
- [[languages/03-rust/04-borrowing-and-references|Borrowing and References]] — what lifetimes describe
- [[languages/03-rust/10-generics-and-trait-bounds|Generics and Trait Bounds]] — lifetimes are a kind of generic parameter
- [[languages/03-rust/14-async-and-tokio|Async and Tokio]] — where `'static` bounds bite hardest
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 8b7a0043-7c29-45a8-8cfc-9b918c57f394 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 05 `bill/` program built by cargo printed the parser's first word and rest, `long order` from the shared-label function, and the static kitchen line; `longest_static.rs` printed the longest and first results, the literal under `'static`, both `'static`-bound calls reporting safe, the outlives wrapper, and the higher-ranked closure over an owned local and a literal; `parser_check.rs` printed the whole order, the rest after advancing seven bytes, and the text still usable after the parser dropped. The intentional failures failed as quoted: E0106 for the unannotated two-input choice, with the compiler's own suggested label, and E0597 for the result used past the shorter input's block. Two corrections against the original text: the elision sketch's `&self.name` became `&self.input`, the field the parser struct actually declares, and the `first_word` signature sketch is labelled a fragment with its runnable body belonging to [[languages/03-rust/04-borrowing-and-references|lesson 04]] rather than an empty body that would not compile.
- **Level:** Intermediate. **Covers:** the scariest-looking syntax in Rust, which turns out to be describing something you already understand. `[reference]` material, run-verified as above; the `bill/` program remains the learner project built inside these lessons, not production experience.
