---
id: 55a14713-158d-497a-b925-096d822394d0
---

# When the Brace Is Too Early

**A function that remembers a scope needs that scope to stay alive after its closing brace.**

## Before you start
<!-- bite: cfc2d675-37e1-4116-8fd2-290c9c54943f -->

You need the running interpreter from [[practicals/dynamically-typed-programming-language-in-cpp/03-cleaning-up-at-the-brace/index|Cleaning Up at the Brace]], and `std::shared_ptr` from [[languages/05-cpp/06-smart-pointers-and-ownership|Smart Pointers and Ownership]].

After this lesson you will be able to:

- add functions and closures by following GCC's errors;
- recognise a pointer to a dead local variable, and find it with AddressSanitizer;
- choose between a plain pointer, `unique_ptr` and `shared_ptr`.

## What a Suya function is made of
<!-- bite: 4aa040f5-59c4-41a3-ab8e-5bed491662ee -->

A function is two things together: its code, and the scope it was made in.

> **A closure is a function together with the environment in which it was defined, so that it can use variables from that environment even after the surrounding code has finished.**

The **environment** is the scope: the place where the names live.

Last lesson ended with a question: did braces win? Read that definition again, slowly. "Even after the surrounding code has finished." Our scopes are destroyed exactly when the surrounding code finishes. You can see the fight coming.

## Think of it like this
<!-- bite: f215c2f3-706a-4835-8c90-a077c751c481 -->

Four friends share a flat, and one rule: the last one to leave gives back the key. Nobody needs to know today who that will be. They only keep count of who still lives there.

When the count reaches zero, the flat goes back to the landlord.

Where the picture stops working: friends know when they've moved out. In a program, two flatmates can keep each other on the list for ever. That's the next lesson's problem.

## Where we stopped
<!-- bite: 81d309ba-7fa4-46e0-9b10-a9fdca7c7e76 -->

Suya has names, choices and loops. A scope is a local variable in C++, destroyed at its brace. This is the program we want next, `orders.suya`, where each table keeps its own count:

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

## Step 1: new pieces, and a list of work
<!-- bite: 92082384-b9d3-40b0-9fa0-fd5a7ed3f4fa -->

In `tree.h`, add this below `Binary`:

```cpp
struct Call { ExprPtr callee; std::vector<Expr> args; };
```

And these two below `While`:

```cpp
struct Fn { Name name; std::vector<Name> params; Block body; };
struct Return { Expr value; };
```

Then name them in the two variants:

```cpp
    std::variant<Nil, Truth, Number, Text, Name, Assign, Unary, Binary, Call> kind;
    std::variant<Let, Print, Just, Block, If, While, Fn, Return> kind;
```

Now let the compiler lead. Run this, to see only the lines that matter:

```bash
make -k 2>&1 | grep 'no matching function for call'
```

`-k` means "keep going after an error". Without the file names, we got:

```text
error: no matching function for call to ‘__invoke({anonymous}::Exec, const Fn&)’
error: no matching function for call to ‘__invoke({anonymous}::Exec, const Return&)’
error: no matching function for call to ‘__invoke({anonymous}::Eval, const Call&)’
error: no matching function for call to ‘__invoke({anonymous}::Show, const Call&)’
error: no matching function for call to ‘__invoke({anonymous}::Show, const Fn&)’
error: no matching function for call to ‘__invoke({anonymous}::Show, const Return&)’
```

That's our list of work. `Show`, `Eval` and `Exec` each have something to learn.

## Step 2: showing the new pieces
<!-- bite: e032c91f-9e1b-4267-84c4-038f0c070685 -->

In `tree.cpp`, add these to `Show`:

```cpp
    void operator()(const Call& call) const {
        out << "(call " << *call.callee;
        for (const Expr& arg : call.args) out << ' ' << arg;
        out << ')';
    }
```

```cpp
    void operator()(const Fn& fn) const {
        out << "(fn " << fn.name.chars;
        for (const Name& param : fn.params) out << ' ' << param.chars;
        out << ' ';
        (*this)(fn.body);
        out << ')';
    }
    void operator()(const Return& result) const { out << "(return " << result.value << ')'; }
```

## Step 3: reading functions and calls
<!-- bite: 0185d0ac-9d23-44f8-817a-e28375db198a -->

In `parser.cpp`, add this above `choice`:

```cpp
    Fn function() {
        Fn fn{name(), {}, {}};
        expect("(");
        while (!sees(")")) {
            if (!fn.params.empty()) expect(",");
            fn.params.push_back(name());
        }
        expect(")");
        fn.body = block();
        return fn;
    }
```

In `statement`, add this after the line for `{`:

```cpp
        if (match("fn")) return {function(), line};
```

In `simple`, add this after the line for `print`:

```cpp
        if (match("return")) {
            if (sees(";")) return {Return{Expr{Nil{}, line}}, line};
            return {Return{expression()}, line};
        }
```

A bare `return;` gives `nil`.

Then calls. Add this above `unary`:

```cpp
    /// A value, then any calls after it: make("Table 1")()
    Expr call() {
        Expr left = primary();
        while (sees("(")) {
            int line = next().line;
            Call call{box(std::move(left)), {}};
            while (!sees(")")) {
                if (!call.args.empty()) expect(",");
                call.args.push_back(expression());
            }
            expect(")");
            left = {std::move(call), line};
        }
        return left;
    }
```

In the last line of `unary`, change `primary()` to `call()`.

The `while` is there because a call can give back a function, which you can call too: `make("Table 1")()`.

## Step 4: a function is a value
<!-- bite: c7492e21-83a7-4cec-a2ad-5a7e59ea55d4 -->

Replace `value.h` with this:

```cpp
#pragma once

#include <memory>
#include <string>
#include <variant>

#include "tree.h"

class Scope;

/// A function's code, and the scope it was made in.
struct Function {
    const Fn* code;              // only looking: the tree owns it
    Scope* home;
};

/// Any value a Suya program can hold. std::monostate is C++'s "nothing", our nil.
using Value =
    std::variant<std::monostate, bool, double, std::string, std::shared_ptr<Function>>;

bool truthy(const Value& value);
std::string to_text(const Value& value);
```

Two pointers, and two different jobs:

1. A Suya function can sit in many names at once, so its values **share** one `Function`. That's a `std::shared_ptr`.
2. `code` and `home` only look. The tree owns the code. And the scope belongs to its block, as `parent` did last lesson. It worked for `parent`, so it should work here too. Right?

In `value.cpp`, add this to `ToText`:

```cpp
    std::string operator()(const std::shared_ptr<Function>& function) const {
        return "<fn " + std::string(function->code->name.chars) + ">";
    }
```

## Step 5: the new evaluator
<!-- bite: 85b110e2-e933-4e9c-9288-7fa5432d252a -->

`return` may sit inside a loop inside an `if`. All of them must stop, and the value must travel out.

So a statement now gives back something: a `Flow`. It's a `std::optional<Value>`, a box that may be empty. Empty means "carry on". Full means "we're leaving, and this is the value". In C this took an enum and an extra pointer. Here one type says both.

Replace `interp.cpp` with this:

```cpp
#include "interp.h"

#include <cmath>
#include <iostream>
#include <optional>
#include <utility>

#include "error.h"
#include "scope.h"

namespace {

constexpr int MAX_DEPTH = 1000;

int depth = 0; // how many Suya calls we are inside

/// Empty means "carry on". A value means "we are leaving the function with this".
using Flow = std::optional<Value>;

Flow exec(const Stmt& stmt, Scope& scope);
Value eval(const Expr& expr, Scope& scope);

/// Does statements in order, and stops early at a return.
Flow exec_all(const std::vector<Stmt>& stmts, Scope& scope) {
    for (const Stmt& stmt : stmts) {
        if (Flow flow = exec(stmt, scope)) return flow;
    }
    return {};
}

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
    Value operator()(const Call& call) const;
};

Value Eval::operator()(const Call& call) const {
    Value callee = eval(*call.callee, scope);
    auto* held = std::get_if<std::shared_ptr<Function>>(&callee);
    if (held == nullptr) throw Mistake(line, "only functions can be called");
    const Function& function = **held;
    const Fn& code = *function.code;
    if (call.args.size() != code.params.size()) {
        throw Mistake(line, std::format("{} needs {} values, but got {}", code.name.chars,
                                        code.params.size(), call.args.size()));
    }

    Scope inner(function.home);
    for (std::size_t i = 0; i < call.args.size(); i++) {
        inner.define(code.params[i].chars, eval(call.args[i], scope), line);
    }

    if (depth == MAX_DEPTH) {
        throw Mistake(line, std::format("{} called itself too many times", code.name.chars));
    }
    depth++;
    Flow flow = exec_all(code.body.body, inner);
    depth--;
    return flow.value_or(Value{});
}

/// Does each kind of statement.
struct Exec {
    Scope& scope;
    int line;

    Flow operator()(const Let& let) const {
        scope.define(let.name.chars, eval(let.value, scope), line);
        return {};
    }
    Flow operator()(const Print& print) const {
        std::cout << to_text(eval(print.value, scope)) << '\n';
        return {};
    }
    Flow operator()(const Just& just) const {
        eval(just.value, scope);
        return {};
    }
    Flow operator()(const Block& block) const {
        Scope inner(&scope);
        return exec_all(block.body, inner);
    }
    Flow operator()(const If& choice) const {
        if (truthy(eval(choice.cond, scope))) return (*this)(choice.then);
        if (choice.otherwise) return exec(*choice.otherwise, scope);
        return {};
    }
    Flow operator()(const While& loop) const {
        while (truthy(eval(loop.cond, scope))) {
            if (Flow flow = (*this)(loop.body)) return flow;
        }
        return {};
    }
    Flow operator()(const Fn& fn) const {
        auto function = std::make_shared<Function>(&fn, &scope);
        scope.define(fn.name.chars, function, line);
        return {};
    }
    Flow operator()(const Return& result) const { return eval(result.value, scope); }
};

Flow exec(const Stmt& stmt, Scope& scope) { return std::visit(Exec{scope, stmt.line}, stmt.kind); }
Value eval(const Expr& expr, Scope& scope) { return std::visit(Eval{scope, expr.line}, expr.kind); }

} // namespace

void run(const std::vector<Stmt>& program) {
    Scope outermost(nullptr);
    exec_all(program, outermost);
}
```

Look at the call. The new scope's parent is the function's **home**, not the place where it was called. That's how `add` finds `orders`.

## Step 6: run it
<!-- bite: a82f9db6-d06f-433f-aa4e-227ba45f84fb -->

Add these to `test.sh`, after the check for `false and 1 / 0`:

```sh
check 'fn f() {} print f(); print f;' 'nil
<fn f>'
check 'fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();' '3'
check 'fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);' '6765'
check 'fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
let a = make(); let b = make(); a(); a(); print a(); print b();' '3
1'
check 'let x = "outside"; fn show() { print x; }
fn go() { let x = "inside"; show(); } go();' 'outside'
```

And these at the end of the checks:

```sh
check 'fn f(a) {}
f();' 'line 2: f needs 1 values, but got 0'
check 'fn f() { return f(); } f();' 'line 1: f called itself too many times'
```

`make test` started, and never finished. The guilty one is this small program, which we saved as `make.suya`:

```text
fn make() {
    let n = 0;
    fn up() { n = n + 1; return n; }
    return up;
}
let a = make();
print a();
```

It should print 1. Ours printed nothing and never stopped. Press Ctrl and C to stop yours.

## Step 6: ask the tool
<!-- bite: cf3e327c-d7f9-4f75-a5bf-54879fa2f20a -->

```bash
make suya-check
./suya-check make.suya
```

The report is long. These are the lines to look for:

```text
ERROR: AddressSanitizer: stack-use-after-return
    #5 Scope::find ... scope.cpp:16
    ...
    [768, 832) 'inner' (line 110) <== Memory access at offset 792 is inside this variable
```

It even gives the name of the variable: `inner`, made at line 110 of `interp.cpp`. That's the `Scope inner(function.home);` in the call.

## Step 6: what happened
<!-- bite: 5d8660d9-6d6a-4e82-b91e-846c0f09340c -->

1. `make()` ran, with its scope in the local variable `inner`.
2. It gave back `up`, whose `home` points to `inner`. Then came the `}`, and `inner` was destroyed.
3. Calling `a` made a new `inner`, in the same place on the stack. We checked this: its parent was **itself**. So looking for `n` went round and round.

![After make returns, its scope is destroyed but up still points there. The next call puts its scope in the same place, so its parent is itself](../../images/suya-cpp-early.svg)

> **A dangling pointer is a pointer to an object whose lifetime has ended.**

Using one is undefined behaviour, so yours may crash, or even print 1. In the C version we got the same endless loop, by calling `free` too early. There, somebody typed `free`. Here nobody typed anything. The brace did it.

## Step 7: count the owners
<!-- bite: fd8b6d16-54e9-4589-afcf-ed2796ae1c00 -->

The scope of `make` must live as long as `up` can still be called. No brace in our C++ code is the right place for that. So we count.

> **Reference counting is a technique in which each object keeps the number of references to it, and is destroyed when that number reaches zero.**

`std::shared_ptr` does this. Copy one, and the count goes up. Destroy one, and it goes down. The last one out destroys the object.

![While make runs, its scope has two owners: the call, and the function up. After make returns, up still owns it, so the count is 1 and the scope stays](../../images/suya-cpp-shared.svg)

## Step 7: the new scope
<!-- bite: aac76aa9-e0fc-46c9-abd5-9a65c90ab19d -->

In `value.h`, the arrow becomes an owner:

```cpp
    std::shared_ptr<Scope> home; // one of the owners
```

Replace `scope.h` with this:

```cpp
#pragma once

#include <memory>
#include <string_view>
#include <unordered_map>

#include "value.h"

/// The names made in one place, and an arrow to the scope outside.
class Scope : public std::enable_shared_from_this<Scope> {
public:
    explicit Scope(std::shared_ptr<Scope> parent);
    Scope(const Scope&) = delete; // a scope is a place, so there is only ever one of it
    Scope& operator=(const Scope&) = delete;

    void define(std::string_view name, Value value, int line);
    Value& find(std::string_view name, int line);

private:
    std::unordered_map<std::string_view, Value> names;
    std::shared_ptr<Scope> parent;
};
```

`parent` is an owner too. If `up` keeps its home alive, the home must keep the scope outside it alive, all the way out.

In `scope.cpp`, add this above `define`:

```cpp
Scope::Scope(std::shared_ptr<Scope> parent) : parent(std::move(parent)) {}
```

And in `find`, change `scope->parent` in the `for` line to `scope->parent.get()`, which gives the plain pointer inside.

## Step 7: four places in the evaluator
<!-- bite: 452bcc23-ae82-460a-90a6-37692927ace5 -->

`std::enable_shared_from_this` lets a scope hand out a new owner of itself, with `shared_from_this()`. So our functions can go on taking a `Scope&`. Only the places that **make** something change.

In the call, `inner` becomes shared. Write `inner->define` and `*inner` in the lines below it:

```cpp
    auto inner = std::make_shared<Scope>(function.home);
```

In the function for `Block`, the last two lines:

```cpp
        auto inner = std::make_shared<Scope>(scope.shared_from_this());
        return exec_all(block.body, *inner);
```

In the function for `Fn`:

```cpp
        auto function = std::make_shared<Function>(&fn, scope.shared_from_this());
```

And in `run`:

```cpp
    auto outermost = std::make_shared<Scope>(nullptr);
    exec_all(program, *outermost);
```

## Step 8: run it again
<!-- bite: a0f09f18-fb5f-4175-af26-6287a91a7937 -->

```bash
make
./suya orders.suya
```

```text
Table 1: 1
Table 1: 2
Table 2: 1
6765
```

Each table has its own count. And `make test`:

```text
18 passed, 0 failed
```

Before you celebrate, run `make check` as well. Ours ended like this:

```text
11 passed, 7 failed
```

The seven are the seven tests with a function in them. Every answer they print is right. So what is the tool complaining about?

**Lab:** these files are in [`labs/cpp/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-cpp/04-when-the-brace-is-too-early/labs/cpp) beside this lesson.

## Which pointer when?
<!-- bite: 59d1bd10-cd70-484e-bb71-601586ac0d4a -->

We now have all three in one project:

| Pointer | It means | Ours |
|---|---|---|
| `Scope*` | I'm only looking. Somebody else keeps it alive | the loop in `find` |
| `std::unique_ptr` | I'm the only owner | a branch of the tree |
| `std::shared_ptr` | I'm one of the owners | a function's home |

Start from the top and go down only when you must. A `shared_ptr` costs memory for its count, and it makes it harder to say when something is freed.

## Your project so far
<!-- bite: cb9c2dd0-2070-4667-b106-64c53bffac4b -->

```text
suya/
├── Makefile
├── busy.suya
├── error.h
├── fizzbuzz.suya
├── interp.cpp          ← now calls functions
├── interp.h
├── lexer.cpp, lexer.h
├── main.cpp
├── orders.suya         ← functions that remember
├── parser.cpp, parser.h  ← now reads fn, return and calls
├── price.suya
├── scope.cpp, scope.h  ← a scope can have many owners
├── test.sh
├── tree.cpp, tree.h    ← three new pieces
└── value.cpp, value.h  ← a function is a value too
```

## Common pitfalls and traps
<!-- bite: e0a4ba5a-f069-4652-916a-f98c7db546a8 -->

1. **Keeping a pointer to a local variable.** It works while the function runs, and not one moment longer.
2. **Calling `shared_from_this()` on a scope that no `shared_ptr` owns.** It throws. Make every scope with `std::make_shared`.
3. **Using the caller's scope as the parent.** Then a function would change its meaning depending on who calls it.
4. **Using `shared_ptr` everywhere "to be safe".** The tree has one owner for each branch, and that's easier to think about.

## Check your understanding
<!-- bite: 9ccbd23b-cbf0-498d-a222-6bc60d5277f0 -->

Try each one before you open the answer.

1. <!-- q: exact id="013de23b" answer="2" -->
   What does this print?

   ```text
   fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
   let a = make();
   let b = make();
   a();
   b();
   print a();
   ```

   <details><summary>Answer</summary>

   **2**. `a` and `b` have different homes, so calling `b` doesn't change the count in `a`.

   </details>

2. <!-- q: mcq id="f72f28f3" -->
   A class holds a pointer to a settings object that `main` made, and that lives until the program ends. The class never frees it. Which pointer fits best?

   - [x] A plain pointer or a reference
   - [ ] `std::unique_ptr`
   - [ ] `std::shared_ptr`

   <details><summary>Answer</summary>

   It's only looking. The object has an owner already, and that owner lives longer.

   </details>

3. <!-- q: exact id="a3f486fb" answer="2" -->
   `auto a = std::make_shared<int>(5); auto b = a; auto c = a; c.reset();` How many owners does the number have now? (`reset` lets go.)

   <details><summary>Answer</summary>

   One for `a`, one for `b`, one for `c` makes 3. Then `c` lets go, so **2**.

   </details>

4. <!-- q: open id="e446318f" -->
   `parent` was a plain pointer in the last lesson, and it was fine. Why isn't a plain pointer fine for `home`?

   <details><summary>Answer</summary>

   Model answer: a block always ends before the scope around it, so `parent` can't outlive what it points to. A function can be returned out of the scope where it was made, so it can live longer than its home.

   </details>

## Practice — independent task
<!-- bite: 504a245d-4c9d-4cdb-bc64-ce8194f596d5 -->

Find out how many owners a scope has.

1. In a copy, print `inner.use_count()` in the call, just before the function gives back its answer.
2. Predict the number for `make()` in `make.suya`, and for a call to `fib` in `orders.suya`.
3. Run it. If a number surprises you, draw every arrow that points to that scope.

**Done when** you can name each owner behind each number.

## Before moving on
<!-- bite: 0891432b-c4d7-46fd-993c-4b625a09d8e3 -->

You're ready when you can say which `}` destroyed the scope too early, and who keeps it alive now.

**Next:** [[practicals/dynamically-typed-programming-language-in-cpp/05-the-circle-nobody-frees/index|The Circle Nobody Frees]]. All 18 tests pass, and `make check` is unhappy with seven of them.

## Related
<!-- bite: b16cd891-d441-4d7b-9b66-001a09a63e8d -->

- [[practicals/dynamically-typed-programming-language-in-c/04-when-can-you-free-it/index|When Can You Free It?]]: the same bug in C, written by hand.
- [[practicals/dynamically-typed-programming-language-in-rust/04-following-the-compiler/index|Following the Compiler]]: the same functions in Rust, where the bug doesn't compile.
- [[practicals/dynamically-typed-programming-language-in-go/04-functions-that-remember/index|Functions That Remember]]: the same functions in Go.

## About this lesson
<!-- bite: fb71c202-aefe-4ab4-8c58-c6360aa6981c -->

**Level:** Advanced. Part 4 of 5 on writing a language in C++. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed, including the version with the bug. The scope that became its own parent was confirmed with a check in `find`. Apart from the memory it never frees, which is the next lesson, the finished version was clean under AddressSanitizer and UndefinedBehaviorSanitizer.
