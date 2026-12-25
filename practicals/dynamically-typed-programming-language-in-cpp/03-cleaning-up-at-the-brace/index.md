---
id: 3411a7ac-c67e-4e1e-addc-9becb0315594
---

# Cleaning Up at the Brace

**If a thing lives inside a pair of braces, C++ destroys it at the closing one, whatever happens in between.**

## Before you start
<!-- bite: e899f745-583a-4319-913b-6fe3ac2ea719 -->

You need the tree from [[practicals/dynamically-typed-programming-language-in-cpp/02-a-tree-that-frees-itself/index|A Tree That Frees Itself]], and maps from [[languages/05-cpp/10-the-stl-containers|The STL Containers]].

After this lesson you will be able to:

- hold any Suya value in one C++ type;
- run a program with names, choices and loops;
- say when each text and each scope is freed.

## What an evaluator in C++ is
<!-- bite: ffafa6b1-6f64-45fe-8907-3e6667e64230 -->

The tree says what to do. Now something must do it: work out `1500 * 2`, remember that `price` is 1500, print the answer.

> **A tree-walking interpreter is a program that runs source code by visiting the nodes of its syntax tree and doing what each node says.**

A **node** is one piece of the tree. So we need two more visitors: one that works out the value of an expression, and one that does a statement.

Running a program also makes things, over and over: new texts, new names. In C, those are the things you forget to free. Here we'll put each one inside a pair of braces, and see how far that gets us.

## Think of it like this
<!-- bite: 940f3a3b-1582-4b92-b939-81bb5a01b8bb -->

You rent a canopy and chairs for a party. The rental people have one rule: when the party ends, they pack up. They don't ask whether it went well. If the police stop the party at 9 pm, they still pack up.

The party is a pair of braces. The end of the party is `}`.

Where the picture stops working: they also pack up the chair you promised to a friend for tomorrow. Remember this one. We'll need it in the next lesson.

## Where we stopped
<!-- bite: 065166ec-170b-4e30-9ff4-5e491a98a26c -->

`parse` gives back a tree, and `main` shows it.

## Step 1: any value at all
<!-- bite: 9845e56b-c5f1-4b21-adb0-1a2fdc805bd2 -->

A name in Suya can hold a number now and a text later. So we need one C++ type that can be any of them. Save this as `value.h`:

```cpp
#pragma once

#include <string>
#include <variant>

/// Any value a Suya program can hold. std::monostate is C++'s "nothing", our nil.
using Value = std::variant<std::monostate, bool, double, std::string>;

bool truthy(const Value& value);
std::string to_text(const Value& value);
```

`std::monostate` is an empty type. It stands for "nothing here", which Suya calls `nil`.

> **In a dynamically typed language, types belong to values, not to variables, and are checked while the program runs.**

That's exactly what this variant does. The label travels with the value.

And this is `value.cpp`:

```cpp
#include "value.h"

#include "lexer.h"

namespace {

struct ToText {
    std::string operator()(std::monostate) const { return "nil"; }
    std::string operator()(bool truth) const { return truth ? "true" : "false"; }
    std::string operator()(double number) const { return write_number(number); }
    std::string operator()(const std::string& text) const { return text; }
};

} // namespace

/// Only false and nil count as false.
bool truthy(const Value& value) {
    if (const bool* truth = std::get_if<bool>(&value)) return *truth;
    return !std::holds_alternative<std::monostate>(value);
}

std::string to_text(const Value& value) { return std::visit(ToText{}, value); }
```

## Step 1: a case that can hide
<!-- bite: 8e09644d-a86c-43cb-b878-791764c62951 -->

Last lesson, a forgotten case didn't compile. There's a hole in that. We deleted the line for `bool` in `ToText`, in a copy. It compiled without a word. Then `print true;` printed:

```text
1
```

C++ can turn a `bool` into a `double` by itself, so the function for `double` was good enough. The variant knew the value was a `bool`. The visitor quietly accepted it as a number.

So "it compiles" means every kind has **a** function, not that it has the right one. The tests must cover the rest.

## Step 2: scopes
<!-- bite: b1924543-35d1-4334-89fe-e7875831973f -->

A **scope** is a place where names live. Each `{ }` in Suya makes a new one, inside the one around it.

![An inner scope with its own name a points out to the outermost scope, so looking for a name starts inside and goes outwards](../../images/suya-scopes.svg)

Save this as `scope.h`:

```cpp
#pragma once

#include <string_view>
#include <unordered_map>

#include "value.h"

/// The names made in one place, and an arrow to the scope outside.
class Scope {
public:
    explicit Scope(Scope* parent) : parent(parent) {}
    Scope(const Scope&) = delete; // a scope is a place, so there is only ever one of it
    Scope& operator=(const Scope&) = delete;

    void define(std::string_view name, Value value, int line);
    Value& find(std::string_view name, int line);

private:
    std::unordered_map<std::string_view, Value> names;
    Scope* parent; // only looking: it lives longer than we do
};
```

`parent` is a plain pointer, and here that's right. A plain pointer in modern C++ means "I'm only looking, I don't own this". The scope outside always lives longer than the one inside it, because its braces close later.

The two lines with `= delete` forbid copying. Two copies of a scope would mean two different values for one name.

## Step 2: looking for a name
<!-- bite: d4a441d9-756c-4310-830c-1f848ff21b88 -->

Save this as `scope.cpp`:

```cpp
#include "scope.h"

#include <utility>

#include "error.h"

/// Makes a new name in this scope.
void Scope::define(std::string_view name, Value value, int line) {
    bool added = names.try_emplace(name, std::move(value)).second;
    if (!added) throw Mistake(line, std::format("{} already exists here", name));
}

/// Finds where a name's value is kept, here or further out.
Value& Scope::find(std::string_view name, int line) {
    for (Scope* scope = this; scope != nullptr; scope = scope->parent) {
        auto found = scope->names.find(name);
        if (found != scope->names.end()) return found->second;
    }
    throw Mistake(line, std::format("I don't know the name {}", name));
}
```

`try_emplace` adds the name only if it isn't there, and `.second` says whether it did. `find` gives back a **reference** to the value, so the same function serves for reading `a` and for changing it.

## Step 3: the evaluator
<!-- bite: 9a86bcfd-396c-4933-8e36-c029ed3cce8f -->

Save this as `interp.h`:

```cpp
#pragma once

#include <vector>

#include "tree.h"

/// Does a whole program.
void run(const std::vector<Stmt>& program);
```

And this as `interp.cpp`:

```cpp
#include "interp.h"

#include <cmath>
#include <iostream>

#include "error.h"
#include "scope.h"

namespace {

void exec(const Stmt& stmt, Scope& scope);
Value eval(const Expr& expr, Scope& scope);

/// Checks that a value is a number before we do maths with it.
double need_number(Op op, const Value& value, int line) {
    if (const double* number = std::get_if<double>(&value)) return *number;
    throw Mistake(line, std::format("{} needs numbers, but got {}", text_of(op), to_text(value)));
}

/// Every operator except "and" and "or".
Value calculate(Op op, const Value& left, const Value& right, int line) {
    if (op == Op::Equal) return left == right;
    if (op == Op::NotEqual) return left != right;
    bool has_text =
        std::holds_alternative<std::string>(left) || std::holds_alternative<std::string>(right);
    if (op == Op::Add && has_text) return to_text(left) + to_text(right);

    double l = need_number(op, left, line);
    double r = need_number(op, right, line);
    if ((op == Op::Divide || op == Op::Remainder) && r == 0) {
        throw Mistake(line, "can't divide by zero");
    }
    switch (op) {
    case Op::Add: return l + r;
    case Op::Subtract: return l - r;
    case Op::Multiply: return l * r;
    case Op::Divide: return l / r;
    case Op::Remainder: return std::fmod(l, r);
    case Op::Less: return l < r;
    case Op::LessEqual: return l <= r;
    case Op::More: return l > r;
    case Op::MoreEqual: return l >= r;
    case Op::Or:
    case Op::And:
    case Op::Equal:
    case Op::NotEqual:
    case Op::Not: break; // done before we get here
    }
    return {};
}

/// Works out the value of each kind of expression.
struct Eval {
    Scope& scope;
    int line;

    Value operator()(const Nil&) const { return {}; }
    Value operator()(const Truth& truth) const { return truth.value; }
    Value operator()(const Number& number) const { return number.value; }
    Value operator()(const Text& text) const { return std::string(text.chars); }
    Value operator()(const Name& name) const { return scope.find(name.chars, line); }
    Value operator()(const Assign& assign) const {
        Value value = eval(*assign.value, scope);
        scope.find(assign.name.chars, line) = value;
        return value;
    }
    Value operator()(const Unary& unary) const {
        Value right = eval(*unary.right, scope);
        if (unary.op == Op::Not) return !truthy(right);
        return -need_number(unary.op, right, line);
    }
    Value operator()(const Binary& binary) const {
        Value left = eval(*binary.left, scope);
        // "and" and "or" may finish without looking at the right side.
        if (binary.op == Op::And) return truthy(left) ? eval(*binary.right, scope) : left;
        if (binary.op == Op::Or) return truthy(left) ? left : eval(*binary.right, scope);
        return calculate(binary.op, left, eval(*binary.right, scope), line);
    }
};

/// Does each kind of statement.
struct Exec {
    Scope& scope;
    int line;

    void operator()(const Let& let) const {
        scope.define(let.name.chars, eval(let.value, scope), line);
    }
    void operator()(const Print& print) const {
        std::cout << to_text(eval(print.value, scope)) << '\n';
    }
    void operator()(const Just& just) const { eval(just.value, scope); }
    void operator()(const Block& block) const {
        Scope inner(&scope);
        for (const Stmt& stmt : block.body) exec(stmt, inner);
    } // inner is freed here, and so is everything in it
    void operator()(const If& choice) const {
        if (truthy(eval(choice.cond, scope))) {
            (*this)(choice.then);
        } else if (choice.otherwise) {
            exec(*choice.otherwise, scope);
        }
    }
    void operator()(const While& loop) const {
        while (truthy(eval(loop.cond, scope))) (*this)(loop.body);
    }
};

void exec(const Stmt& stmt, Scope& scope) { std::visit(Exec{scope, stmt.line}, stmt.kind); }
Value eval(const Expr& expr, Scope& scope) { return std::visit(Eval{scope, expr.line}, expr.kind); }

} // namespace

void run(const std::vector<Stmt>& program) {
    Scope outermost(nullptr);
    for (const Stmt& stmt : program) exec(stmt, outermost);
}
```

`==` on two variants does what Suya wants already: the same type and the same value. In C, we wrote that by hand.

## Step 3: the block
<!-- bite: 6f0d549a-750f-4708-b1c7-23c63854c2fa -->

Of all that code, these lines matter most:

```cpp
    void operator()(const Block& block) const {
        Scope inner(&scope);
        for (const Stmt& stmt : block.body) exec(stmt, inner);
    } // inner is freed here, and so is everything in it
```

`inner` is an ordinary local variable. When the block ends, its destructor runs. That destroys the map, which destroys each value, which frees each text. We wrote none of it.

![The program's scope is open from the first line to the last. The scope of the block opens at its opening brace and is destroyed with its names at its closing brace](../../images/suya-cpp-brace.svg)

And if there's a mistake inside the block? The exception passes through here on its way out, and `inner` is destroyed all the same.

## Step 4: run it
<!-- bite: d77041c2-5605-43d2-93c9-f0da4d3ec5d6 -->

In `main.cpp`, add `#include "interp.h"` above the include of `parser.h`, and make the `try` do this:

```cpp
        std::string source = read_file(argv[1]);
        run(parse(source));
```

Save this as `fizzbuzz.suya`:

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
make
./suya fizzbuzz.suya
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

## Step 5: test it
<!-- bite: 2c313d83-e4e1-47a1-abb7-e3bc84dd6638 -->

In `test.sh`, keep everything up to the first `check` line, and replace the checks:

```sh
check 'print 1 + 2 * 3;' '7'
check 'print "₦" + 1500 * 2;' '₦3000'
check 'let a = 1; { let a = 2; print a; } print a;' '2
1'
check 'let a = 1; { a = 2; } print a;' '2'
check 'print false and 1 / 0;' 'false'
check 'let a = 1;
print b;' "line 2: I don't know the name b"
check 'let a = 1; let a = 2;' 'line 1: a already exists here'
check 'print 1 / 0;' "line 1: can't divide by zero"
check 'print "rice" * 2;' 'line 1: * needs numbers, but got rice'
check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let b = @;' "line 1: I don't know the character '@'"
```

`make test`, then `make check`:

```text
11 passed, 0 failed
```

**Lab:** these files are in [`labs/cpp/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-cpp/03-cleaning-up-at-the-brace/labs/cpp) beside this lesson.

## Step 6: a million texts
<!-- bite: c72cc911-356c-44a5-844e-4318aa5f47ab -->

Here's a program that makes rubbish. Each turn builds a new text, and the old one isn't needed any more. Save it as `busy.suya`:

```text
# Makes a new text a million times, and keeps only the last one.
let i = 0;
let plate = "";
while i < 1000000 {
    plate = "plate " + i;
    i = i + 1;
}
print plate;
```

```bash
/usr/bin/time -f '%M KB' ./suya busy.suya
```

```text
plate 999999
4100 KB
```

4 MB. A program that only prints one number needs 4 MB too, so those million texts cost nothing that lasted.

## Step 6: why it stays small
<!-- bite: 947d8402-21f5-4707-a1ef-3c5ef05c12bf -->

In the C version, the same program at the same stage used 95,780 KB, because nothing was ever freed. We had to write a garbage collector to fix it.

![Memory used by busy.suya: 95,780 KB in C with nothing freed, 2,660 KB in C with a garbage collector, and 4,100 KB in C++ with destructors](../../images/suya-cpp-memory.svg)

Here, `plate = "plate " + i` puts a new `std::string` over the old one, and the old one frees its letters at that moment. No collector, no `free`, no list of objects.

So are we done with memory? Did braces win?

## Your project so far
<!-- bite: a4fcf8b9-a34e-48d8-841a-34155b3d0ba5 -->

```text
suya/
├── Makefile
├── busy.suya           ← makes a lot of rubbish
├── error.h
├── fizzbuzz.suya       ← choices and loops
├── interp.cpp          ← walks the tree and does it
├── interp.h
├── lexer.cpp, lexer.h
├── main.cpp            ← now runs the program
├── parser.cpp, parser.h
├── price.suya
├── scope.cpp, scope.h  ← where names live
├── test.sh             ← now checks what programs print
├── tree.cpp, tree.h
└── value.cpp, value.h  ← what a Suya value can be
```

## Common pitfalls and traps
<!-- bite: 3a12d4d6-563a-49f5-8d0c-69475f79fbef -->

1. **Trusting a visitor because it compiles.** A `bool` slips into the function for `double`.
2. **Passing a `Scope` by value.** We deleted the copy, so the compiler stops you. Without that line, a change to a name would be made in a copy and lost.
3. **Working out the right side of `and` too early.** `false and 1 / 0` must give `false`, not a mistake.

## Check your understanding
<!-- bite: 437c2a2d-8905-45b5-9848-12de24e95c87 -->

Try each one before you open the answer.

1. <!-- q: exact id="09d278da" answer="1" -->
   What does this Suya program print?

   ```text
   let n = 1;
   { let n = 3; }
   print n;
   ```

   <details><summary>Answer</summary>

   **1**. The `let` inside the block makes a new `n` in the block's own scope, and that scope is destroyed at the `}`.

   </details>

2. <!-- q: mcq id="c12a844a" -->
   `Scope inner(&scope);` is a local variable. A `Mistake` is thrown while it's alive. What happens to `inner`?

   - [ ] It leaks, because the function never reached its end
   - [x] It's destroyed as the exception leaves the function
   - [ ] `main` must free it in the `catch`

   <details><summary>Answer</summary>

   C++ destroys every local variable on the way to the `catch`. That's why there's no cleaning code in `main`.

   </details>

3. <!-- q: open id="92a0e55a" -->
   `parent` is a plain pointer, and we never free it. Why isn't that a leak?

   <details><summary>Answer</summary>

   Model answer: a plain pointer here only looks at a scope that something else owns. The outer scope is a local variable in another function, and it's destroyed when its own braces close.

   </details>

4. <!-- q: open id="72c35ee5" -->
   A visitor has functions for `std::monostate`, `double` and `std::string`, but not for `bool`. Will it compile with our `Value`? What will `true` print as?

   <details><summary>Answer</summary>

   Model answer: yes, because a `bool` can turn into a `double` by itself. `true` becomes 1, so it prints as 1 and not as true.

   </details>

## Practice — independent task
<!-- bite: ec2fafc4-57a6-42ea-ba46-3bc02b8275b5 -->

Watch the destructors work.

1. In a copy, give `Scope` a destructor that prints `scope freed` to `std::cerr`.
2. Before you run it, write down how many lines `fizzbuzz.suya` will print. Count the blocks that run, and don't forget the outermost scope.
3. Now make a Suya program with a mistake inside two blocks, and predict again.

**Done when** both numbers match, and you can say why the mistake didn't skip any destructor.

## Before moving on
<!-- bite: c9554b72-e096-498d-ace1-1c52f38ac027 -->

You're ready when you can say what is destroyed at the `}` of a Suya block, and in which order it happens.

**Next:** [[practicals/dynamically-typed-programming-language-in-cpp/04-when-the-brace-is-too-early/index|When the Brace Is Too Early]]. We add functions, and one of them asks for the chair that was packed up yesterday.

## Related
<!-- bite: 11a9ec04-bd67-496d-86fc-05c3fbde226f -->

- [[practicals/dynamically-typed-programming-language-in-c/03-asking-for-memory/index|Asking for Memory]]: the same evaluator in C, where nothing is freed yet.
- [[practicals/dynamically-typed-programming-language-in-rust/03-sharing-a-scope/index|Sharing a Scope]]: the same step in Rust.
- [[languages/05-cpp/04-classes-and-raii|Classes and RAII]]: destructors, from the start.

## About this lesson
<!-- bite: 81f872a6-d77c-41fa-bc92-78c60041353c -->

**Level:** Intermediate. Part 3 of 5 on writing a language in C++. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed. The finished files were clean under AddressSanitizer, UndefinedBehaviorSanitizer and Valgrind. Memory was measured on one laptop on 2026-12-24, so yours will differ.
