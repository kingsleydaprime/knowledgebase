---
id: 34441253-19b8-4c6e-a5c4-45022d46e44d
---

# A Tree That Frees Itself

**When every branch of a tree has exactly one owner, letting go of the root lets go of everything.**

## Before you start
<!-- bite: b853ab78-151c-4da7-8d70-c6f14c232958 -->

You need the lexer from [[practicals/dynamically-typed-programming-language-in-cpp/01-a-view-of-the-text/index|A View of the Text]], `std::move` from [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]], and `std::unique_ptr` from [[languages/05-cpp/06-smart-pointers-and-ownership|Smart Pointers and Ownership]].

After this lesson you will be able to:

- build a tree with `std::variant` and `std::unique_ptr`;
- explain why there is no code to free it;
- read the long error GCC gives when a visitor forgets a case.

## What a parser in C++ is
<!-- bite: ea11cd86-cae9-4d88-8181-4368bb393f4e -->

In `1 + 2 * 3`, the `*` must take the `2` before the `+` does. A row of tokens can't say that. A tree can, because whatever is lower gets done first.

![The tree for 1 plus 2 times 3: plus is at the top with 1 on its left and times on its right, and times has 2 and 3 below it](../../images/suya-tree-precedence.svg)

The part that builds this tree is the **parser**, and the tree is called an **abstract syntax tree**, or **AST**. We'll write it with brackets, the operator first: `(+ 1 (* 2 3))`.

Each piece is a different thing: a number, a `+` with two sides, an `if` with three parts. You've met the answer to that already. It's a variant. The new question is who looks after the branches.

## Think of it like this
<!-- bite: d42e4283-c778-4e21-b479-cc69d9eb7cad -->

In a company, every worker has exactly one boss. The director closes the company by telling the managers "you're done". Each manager tells their own people, and they tell theirs. Nobody needs a list of all the workers.

And if a worker moves to another department, they get a new boss and leave the old one. Nobody has two.

Where the picture stops working: people can refuse to go. In C++, when the owner goes, what it owns goes too, at that very moment.

## Where we stopped
<!-- bite: a74aaf21-3894-44cb-acc7-d977cbdb0657 -->

`Lexer` hands out one token each time you call `next`.

## Step 1: why a branch needs a pointer
<!-- bite: 13b10312-8d06-47c4-92ad-aeff43221484 -->

A `+` has two expressions inside it, and each can be another `+`. How big is that? An expression inside an expression inside an expression has no fixed size, and C++ must know the size of everything.

So a `+` doesn't hold its sides. It holds two **pointers** to them, and a pointer is always 8 bytes here. But a plain pointer doesn't say who must free the thing. `std::unique_ptr` does.

> **A unique pointer is a smart pointer that is the only owner of an object, and destroys that object when the pointer itself is destroyed.**

![The tree for 1 plus 2 times 3 with arrows marked owns: the program owns plus, plus owns 1 and times, and times owns 2 and 3](../../images/suya-cpp-owners.svg)

## Step 2: the tree
<!-- bite: a92fc25c-d7f7-4032-ac1b-23e4cdecb6bd -->

Save this as `tree.h`:

```cpp
#pragma once

#include <array>
#include <memory>
#include <ostream>
#include <string_view>
#include <variant>
#include <vector>

#include "lexer.h"

enum class Op {
    Or, And, Equal, NotEqual,
    Less, LessEqual, More, MoreEqual,
    Add, Subtract, Multiply, Divide, Remainder,
    Not, // only ever on its own: !ready
};

/// How each operator is written, in the same order as Op.
constexpr std::array<std::string_view, 14> OP_TEXT = {"or", "and", "==", "!=", "<", "<=", ">",
                                                      ">=", "+",   "-",  "*",  "/", "%",  "!"};

inline std::string_view text_of(Op op) { return OP_TEXT[static_cast<std::size_t>(op)]; }

// Expressions: pieces that have a value. Number, Text and Name come from the lexer.
struct Expr;
using ExprPtr = std::unique_ptr<Expr>; // owns one expression, and frees it

struct Nil {};
struct Truth { bool value; };
struct Assign { Name name; ExprPtr value; };
struct Unary { Op op; ExprPtr right; };
struct Binary { Op op; ExprPtr left, right; };

struct Expr {
    std::variant<Nil, Truth, Number, Text, Name, Assign, Unary, Binary> kind;
    int line;
};

// Statements: pieces that do something.
struct Stmt;

struct Let { Name name; Expr value; };
struct Print { Expr value; };
struct Just { Expr value; }; // an expression on its own, such as a = 5
struct Block { std::vector<Stmt> body; };
struct If { Expr cond; Block then; std::unique_ptr<Stmt> otherwise; }; // may be empty
struct While { Expr cond; Block body; };

struct Stmt {
    std::variant<Let, Print, Just, Block, If, While> kind;
    int line;
};

std::ostream& operator<<(std::ostream& out, const Expr& expr);
std::ostream& operator<<(std::ostream& out, const Stmt& stmt);
```

`Number`, `Text` and `Name` come straight from the lexer, so a token can walk into the tree as it is.

Look at `Block`. It holds a `std::vector` of statements. A vector keeps its things elsewhere and owns them, so it needs no `unique_ptr`. And `struct Expr;` alone on a line only says "this will exist". That's enough to point to one, but not enough to hold one.

**Predict:** which line in this file frees the tree?

<details><summary>Check</summary>

None. `unique_ptr` and `vector` each free what they own, and C++ writes the destructors of our structs for us. In the C version, the tree needed its own file of chunks and a `free_tree` that `main` had to remember.

</details>

## Step 3: show the tree
<!-- bite: 7401fe4e-8058-4338-b980-775e931913e2 -->

Save this as `tree.cpp`:

```cpp
#include "tree.h"

namespace {

/// Writes each kind of piece with brackets around it: (+ 1 (* 2 3))
struct Show {
    std::ostream& out;

    void operator()(const Nil&) const { out << "nil"; }
    void operator()(const Truth& truth) const { out << (truth.value ? "true" : "false"); }
    void operator()(const Number& number) const { out << write_number(number.value); }
    void operator()(const Text& text) const { out << '"' << text.chars << '"'; }
    void operator()(const Name& name) const { out << name.chars; }
    void operator()(const Assign& assign) const {
        out << "(= " << assign.name.chars << ' ' << *assign.value << ')';
    }
    void operator()(const Unary& unary) const {
        out << '(' << text_of(unary.op) << ' ' << *unary.right << ')';
    }
    void operator()(const Binary& binary) const {
        out << '(' << text_of(binary.op) << ' ' << *binary.left << ' ' << *binary.right << ')';
    }

    void operator()(const Let& let) const {
        out << "(let " << let.name.chars << ' ' << let.value << ')';
    }
    void operator()(const Print& print) const { out << "(print " << print.value << ')'; }
    void operator()(const Just& just) const { out << just.value; }
    void operator()(const Block& block) const {
        out << "(block";
        for (const Stmt& stmt : block.body) out << ' ' << stmt;
        out << ')';
    }
    void operator()(const If& choice) const {
        out << "(if " << choice.cond << ' ';
        (*this)(choice.then);
        if (choice.otherwise) out << ' ' << *choice.otherwise;
        out << ')';
    }
    void operator()(const While& loop) const {
        out << "(while " << loop.cond << ' ';
        (*this)(loop.body);
        out << ')';
    }
};

} // namespace

std::ostream& operator<<(std::ostream& out, const Expr& expr) {
    std::visit(Show{out}, expr.kind);
    return out;
}

std::ostream& operator<<(std::ostream& out, const Stmt& stmt) {
    std::visit(Show{out}, stmt.kind);
    return out;
}
```

It's one visitor, with one function for each kind of piece. The two functions at the bottom teach C++ what `<<` means for our types, so `out << *binary.left` shows a whole branch.

## Step 3: forget one on purpose
<!-- bite: 46b52cdf-5ff1-4be3-b310-db1d946488a1 -->

Delete the line for `Truth` and run `make`. GCC gave us 89 lines. Take a breath. This is the one that matters:

```text
error: no matching function for call to ‘__invoke({anonymous}::Show, const Truth&)’
```

Read it from the right: `Show` has no function for a `Truth`. That's all it says. When a variant error fills your screen, look for "no matching function", then for the last type on that line.

Put the line back. In C, the compiler warns about a forgotten case only because we asked it to. With `std::visit` there's nothing to ask: every kind must have an answer, or it doesn't build.

## Step 4: the parser
<!-- bite: dd78146b-6d55-4b60-9fc2-6663e94dde04 -->

Save this as `parser.h`:

```cpp
#pragma once

#include <string_view>
#include <vector>

#include "tree.h"

/// Turns source code into a tree. The tree points into the source, so keep both.
std::vector<Stmt> parse(std::string_view source);
```

Moving is the new thing in the next file. A `unique_ptr` can't be copied, because then a branch would have two owners. It can only be **moved**: `std::move(left)` hands the branch over, and `left` is left empty.

Inside a class, functions can use each other in any order. That's handy here, because statements contain expressions, blocks contain statements, and so on.

## Step 4: the whole parser
<!-- bite: 121e7608-a86b-433a-b3d3-82e99986ca3f -->

Save this as `parser.cpp`:

```cpp
#include "parser.h"

#include <utility>

#include "error.h"

namespace {

/// How tightly each operator holds the values beside it, in the same order as Op.
constexpr std::array<int, 13> STRENGTH = {1, 2, 3, 3, 4, 4, 4, 4, 5, 5, 6, 6, 6};

ExprPtr box(Expr expr) { return std::make_unique<Expr>(std::move(expr)); }

/// Walks along the tokens, and builds the tree.
class Parser {
public:
    explicit Parser(std::string_view source) : lexer(source), token(lexer.next()) {}

    std::vector<Stmt> program() {
        std::vector<Stmt> stmts;
        while (!at_end()) stmts.push_back(statement());
        return stmts;
    }

private:
    Lexer lexer;
    Token token; // the one we are looking at

    // Small helpers do all the walking.

    Token next() { return std::exchange(token, lexer.next()); }

    bool at_end() const { return std::holds_alternative<End>(token.kind); }

    bool sees(std::string_view chars) const {
        const Word* word = std::get_if<Word>(&token.kind);
        return word != nullptr && word->chars == chars;
    }

    bool match(std::string_view chars) {
        bool found = sees(chars);
        if (found) next();
        return found;
    }

    Mistake wanted(std::string_view what) const {
        return Mistake(token.line, std::format("expected {} but found {}", what, spelling(token)));
    }

    void expect(std::string_view chars) {
        if (!match(chars)) throw wanted(chars);
    }

    Name name() {
        const Name* found = std::get_if<Name>(&token.kind);
        if (found == nullptr) throw wanted("a name");
        Name copy = *found; // next() is about to replace the token
        next();
        return copy;
    }

    // Statements.

    Block block() {
        Block block;
        expect("{");
        while (!sees("}") && !at_end()) block.body.push_back(statement());
        expect("}");
        return block;
    }

    If choice() {
        If choice{expression(), block(), nullptr};
        if (match("else")) {
            int line = token.line;
            choice.otherwise = std::make_unique<Stmt>(
                match("if") ? Stmt{this->choice(), line} : Stmt{block(), line});
        }
        return choice;
    }

    Stmt statement() {
        int line = token.line;
        if (sees("{")) return {block(), line};
        if (match("if")) return {choice(), line};
        if (match("while")) return {While{expression(), block()}, line};

        // The rest end with a semicolon.
        Stmt stmt = simple(line);
        expect(";");
        return stmt;
    }

    Stmt simple(int line) {
        if (match("let")) {
            Name chosen = name();
            expect("=");
            return {Let{chosen, expression()}, line};
        }
        if (match("print")) return {Print{expression()}, line};
        return {Just{expression()}, line};
    }

    // Expressions.

    Expr primary() {
        if (match("(")) {
            Expr inside = expression();
            expect(")");
            return inside;
        }
        int line = token.line;
        if (match("nil")) return {Nil{}, line};
        if (match("true")) return {Truth{true}, line};
        if (match("false")) return {Truth{false}, line};
        if (at_end()) throw Mistake(line, "the program stopped where I expected a value");
        if (std::holds_alternative<Word>(token.kind)) throw wanted("a value");

        Token value = next();
        if (auto* number = std::get_if<Number>(&value.kind)) return {*number, line};
        if (auto* text = std::get_if<Text>(&value.kind)) return {*text, line};
        return {std::get<Name>(value.kind), line};
    }

    Expr unary() {
        int line = token.line;
        if (match("-")) return {Unary{Op::Subtract, box(unary())}, line};
        if (match("!")) return {Unary{Op::Not, box(unary())}, line};
        return primary();
    }

    /// Reads operators that are at least as strong as min.
    Expr binary(int min) {
        Expr left = unary();
        for (;;) {
            std::size_t i = 0;
            while (i < STRENGTH.size() && !sees(OP_TEXT[i])) i++;
            if (i == STRENGTH.size() || STRENGTH[i] < min) return left;
            int line = next().line;
            Expr right = binary(STRENGTH[i] + 1);
            left = {Binary{static_cast<Op>(i), box(std::move(left)), box(std::move(right))}, line};
        }
    }

    Expr expression() {
        Expr left = binary(1);
        if (!sees("=")) return left;
        int line = next().line;
        const Name* name = std::get_if<Name>(&left.kind);
        if (name == nullptr) throw Mistake(line, "only a name can go on the left of =");
        return {Assign{*name, box(expression())}, line};
    }
};

} // namespace

std::vector<Stmt> parse(std::string_view source) { return Parser(source).program(); }
```

`box` takes an expression, moves it to its own place in memory, and gives back the owner.

## Step 4: how it handles strength
<!-- bite: 802c1a1e-c17b-41ca-a62e-ada38e580d06 -->

`binary` is the clever part. `STRENGTH` says that `*` (6) holds tighter than `+` (5).

1. Read one value on the left.
2. Look at the operator. If it's weaker than `min`, stop, and let whoever called us have it.
3. Read the right side, taking only operators that are **stronger** than this one.
4. The two sides become the new left side. Go back to 2.

Step 4 is where `left` moves into the new piece, and the new piece becomes `left`. That's why `10 - 3 - 2` is `(- (- 10 3) 2)`: the tree grows to the left.

![The tree for 10 minus 3 minus 2: the top minus has another minus on its left, holding 10 and 3, and 2 on its right](../../images/suya-tree-left.svg)

## Step 4: forget a move
<!-- bite: cb759290-a551-4227-902b-6eb51b43d0ad -->

What if you write `box(left)` instead of `box(std::move(left))`? That asks for a copy, and GCC refuses:

```text
parser.cpp:141:51: error: use of deleted function ‘Expr::Expr(const Expr&)’
```

"Deleted function" means "this type can't be copied". Nobody deleted it by hand. `Expr` can hold a `unique_ptr`, a `unique_ptr` can't be copied, so C++ worked out that `Expr` can't be either. One owner for each branch, and the compiler checks it.

## Step 5: run it
<!-- bite: c9ecfa2b-6c72-464b-974c-cc22decb343b -->

In `main.cpp`, change `#include "lexer.h"` to `#include "parser.h"`. Remove the includes of `<array>` and `<format>`, and the `KIND` list. Then put these two lines inside the `try`, in place of what's there:

```cpp
        std::string source = read_file(argv[1]);
        for (const Stmt& stmt : parse(source)) std::cout << stmt << '\n';
```

`parse` gives back a vector of statements. The loop shows them, and then the vector goes away and takes the tree with it. `source` is above, so it lives longer than the tree that views it.

```bash
make
./suya price.suya
```

```text
(let price 1500)
(print (* price 2))
```

## Step 6: test it
<!-- bite: 55b1ad58-33d1-4939-83d6-26ff2797a7eb -->

In `test.sh`, replace the function `check` and the checks below it. The whole file is now:

```sh
#!/bin/sh
# Runs small Suya programs and compares what they print.
suya=$1
file=$(mktemp)
trap 'rm -f "$file"' EXIT
passed=0
failed=0

check() { # check PROGRAM WANTED
    printf '%s' "$1" > "$file"
    got=$("$suya" "$file" 2>&1)
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check '1 + 2 * 3;' '(+ 1 (* 2 3))'
check '10 - 3 - 2;' '(- (- 10 3) 2)'
check 'n < 2 or ok;' '(or (< n 2) ok)'
check '(1 + 2) * 3;' '(* (+ 1 2) 3)'
check 'a = b = -c;' '(= a (= b (- c)))'
check 'let x = "rice"; print x;' '(let x "rice")
(print x)'
check 'if a { b; } else if c { d; }' '(if a (block b) (if c (block d)))'

check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let = 5;' 'line 1: expected a name but found ='
check 'print 1 +' 'line 1: the program stopped where I expected a value'
check '1 = 2;' 'line 1: only a name can go on the left of ='

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
```

Run `make test`, then `make check`:

```text
11 passed, 0 failed
```

Look at the last four checks. Each one throws in the middle of a half-built tree. `make check` would complain about any branch left behind, and it says nothing.

**Lab:** these files are in [`labs/cpp/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-cpp/02-a-tree-that-frees-itself/labs/cpp) beside this lesson.

## Your project so far
<!-- bite: 67de0ac1-b516-428a-a396-57b85939839b -->

```text
suya/
├── Makefile
├── error.h
├── lexer.cpp
├── lexer.h
├── main.cpp      ← now shows the tree
├── parser.cpp    ← turns tokens into a tree
├── parser.h
├── price.suya
├── test.sh       ← now checks trees
├── tree.cpp      ← writes a tree with brackets
└── tree.h        ← every kind of piece, and who owns it
```

## Common pitfalls and traps
<!-- bite: 25f6fec8-428c-47b3-a8ac-76c8edda1031 -->

1. **Using something after you moved it.** `left` is empty after `std::move(left)`, until you give it a new value. C++ doesn't stop you from looking inside.
2. **Reading the first line of a variant error.** The first lines are about the library. Search for "no matching function".
3. **Pointing at a token, then calling `next`.** `next` replaces the token. That's why `name` makes a copy first.

## Check your understanding
<!-- bite: 36decbed-4d9e-4fb0-be59-4605f16188fd -->

Try each one before you open the answer.

1. <!-- q: mcq id="05dade26" -->
   `ExprPtr a = box(...); ExprPtr b = std::move(a);` Who owns the expression now?

   - [ ] `a`
   - [x] `b`
   - [ ] Both of them

   <details><summary>Answer</summary>

   `b`. Moving hands over the ownership, and `a` is left empty.

   </details>

2. <!-- q: exact id="98b9093f" answer="(- (* 8 2) 5)" -->
   How does our program show the tree of `8 * 2 - 5;`?

   <details><summary>Answer</summary>

   **(- (* 8 2) 5)**. `*` is stronger, so it's lower in the tree and is done first.

   </details>

3. <!-- q: gap id="34d99fa4" answers="unique_ptr|std::unique_ptr;moved" -->
   Each branch of the tree is held by a ___, which can't be copied, only ___.

   <details><summary>Answer</summary>

   A `unique_ptr`, and moved.

   </details>

4. <!-- q: open id="d3c23360" -->
   The parser throws a `Mistake` when half of a tree is built. Who frees that half?

   <details><summary>Answer</summary>

   Model answer: its owners. As the exception leaves each function, the local variables are destroyed. The ones that own branches free them, and those branches free their own.

   </details>

## Practice — independent task
<!-- bite: b36015f1-017f-445a-b027-25bfcfeaec19 -->

Add `**` for powers, such as `2 ** 3`.

1. Add the tests first: `2 ** 3 * 4;` should give `(* (** 2 3) 4)`.
2. Powers group to the **right**: `2 ** 3 ** 2;` should give `(** 2 (** 3 2))`. What must change in the call to `binary` for the right side?
3. `make` will stop you in some places and not in others. Write down which.

**Done when** both tests pass, the eleven old ones still do, and `make check` is quiet.

## Before moving on
<!-- bite: d9b2875d-7bbe-434d-8280-92b94078fba0 -->

You're ready when you can point at any piece of the tree and name its owner.

**Next:** [[practicals/dynamically-typed-programming-language-in-cpp/03-cleaning-up-at-the-brace/index|Cleaning Up at the Brace]]. The tree is ready to run. Running it makes new texts and new names all the time, and we'd like not to free any of them by hand.

## Related
<!-- bite: 4d5534d9-eeec-418b-a01c-8d4796049eab -->

- [[practicals/dynamically-typed-programming-language-in-c/02-one-struct-many-shapes/index|One Struct, Many Shapes]]: the same tree in C, with a union and a tag you check yourself.
- [[practicals/dynamically-typed-programming-language-in-rust/02-a-tree-in-boxes/index|A Tree in Boxes]]: the same tree in Rust, where `Box` does the job of `unique_ptr`.
- [[languages/05-cpp/07-inheritance-and-virtual-dispatch|Inheritance and Virtual Dispatch]]: the older C++ way to build a tree of different pieces.

## About this lesson
<!-- bite: 52a60d17-ffab-4575-b2d9-37f889ec24c5 -->

**Level:** Intermediate. Part 2 of 5 on writing a language in C++. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed. The finished files were clean under AddressSanitizer, UndefinedBehaviorSanitizer and Valgrind.
