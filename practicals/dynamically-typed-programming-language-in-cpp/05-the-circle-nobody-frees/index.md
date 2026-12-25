---
id: 347e1666-db3b-4995-bbed-02d42416f8db
---

# The Circle Nobody Frees

**Counting owners never frees two things that own each other.**

## Before you start
<!-- bite: da68c9b1-1945-4c3f-9239-f63bd8355bdf -->

You need Suya with functions, from [[practicals/dynamically-typed-programming-language-in-cpp/04-when-the-brace-is-too-early/index|When the Brace Is Too Early]].

After this lesson you will be able to:

- read a leak report;
- explain why `shared_ptr` can't free a circle, and why `weak_ptr` doesn't help here;
- compare what Go, Rust, C and C++ each asked of you.

## What is still wrong
<!-- bite: 119b977c-6d69-4b11-88e3-7024a344cecb -->

All 18 tests pass, and `make check` is unhappy with the seven that use functions. The answers are right. Something is left behind when the program ends.

> **A memory leak is memory that a program has allocated, can no longer use, and never frees.**

**Allocated** means "asked for and got". So a leak doesn't give wrong answers. It gives a program that grows.

But we never call `free`, and every owner cleans up after itself. How can anything be left?

## Think of it like this
<!-- bite: d8ee72d9-f7fd-4395-bbb9-044c903d6d61 -->

Two people stand at a door. "After you," says the first. "No, after you," says the second. Both are polite, both follow the rule, and nobody ever goes through.

The rule in C++ is: I'm destroyed when my last owner lets go. If two things own each other, each one waits for the other.

Where the picture stops working: people get bored. Two counts of 1 will wait until the computer is switched off.

## Where we stopped
<!-- bite: c7925d37-9c24-4b41-919d-7eeca020ee69 -->

`orders.suya` runs, and each table keeps its own count. Scopes and functions have shared owners.

## Step 1: the smallest leak
<!-- bite: 752c65f6-ed18-4ebd-a88b-6ee947100590 -->

Save this as `leak.suya`:

```text
{ let a = 1; }
{ let a = 1; fn f() {} }
```

Two blocks. The only difference is a function that does nothing. Now ask:

```bash
make suya-check
./suya-check leak.suya
```

The part of AddressSanitizer that looks for leaks is called **LeakSanitizer**. Its report ended with:

```text
SUMMARY: AddressSanitizer: 496 byte(s) leaked in 6 allocation(s).
```

Remove the second block, and it says nothing. So it's the function.

**Valgrind** is another tool for this. It works on the normal build, so you don't compile again: `valgrind --leak-check=full ./suya leak.suya`. It counted the same 496 bytes.

## Step 2: draw the circle
<!-- bite: fe990f2e-9d03-415a-a2fb-5b772d39026c -->

When Suya reads `fn f() {}`, two things happen:

1. The function gets an arrow to its home: the block's scope.
2. The scope gets a name `f`, and its value is the function.

![While the block runs, its scope has two owners, the block and the function f. After the brace only f owns it, and it owns f, so both counts stay at 1](../../images/suya-cpp-circle.svg)

At the `}`, the block lets go, and the scope's count drops from 2 to 1. The last owner is `f`. And who owns `f`? The scope.

> **A reference cycle is a group of objects that refer to one another, so that their reference counts never reach zero and their memory is never freed.**

In Suya, **every** `fn` makes this circle, because the function is always put into the scope it came from.

## Step 2: is Rust any better?
<!-- bite: 46e67f90-2141-48fc-9dc4-c167b2b3c6a5 -->

We ran a program that makes 100,000 of these circles, `cycle.suya`:

```text
let i = 0; while i < 100000 { let a = 1; fn f() {} i = i + 1; }
```

Then we ran it again without the `fn f() {}`. This is the most memory each version used:

| | Without the function | With 100,000 circles |
|---|---|---|
| Rust, with `Rc` | 2,412 KB | 39,868 KB |
| C++, with `shared_ptr` | 4,100 KB | 46,344 KB |
| C, with our own collector | 3,348 KB | 3,456 KB |

`Rc` and `shared_ptr` are the same idea, and they leak the same circles. Rust stops you from using memory wrongly. It doesn't promise to free all of it.

## Step 3: the famous fix, and why it fails
<!-- bite: e4bffab2-6c3a-491e-87f9-9f51be5b7e93 -->

Search for this problem and you'll read: "use `std::weak_ptr`". A **weak pointer** looks at a shared object without counting as an owner, and it can tell you if the object is gone.

So we tried it in a copy: `home` became a `std::weak_ptr`. No circle, no leak. And then:

```text
FAILED: fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
let a = make(); let b = make(); a(); a(); print a(); print b();
  wanted: 3
1
  got:    line 1: I don't know the name n
17 passed, 1 failed
```

## Step 3: why it fails
<!-- bite: a381cda7-9f28-4f91-945e-6210e82ec33f -->

After `make` returns, `up` is the only one that still needs its home. If `up` doesn't count as an owner, the scope is destroyed, and `n` goes with it. We're back in [[practicals/dynamically-typed-programming-language-in-cpp/04-when-the-brace-is-too-early/index|lesson 4]], only more politely: the weak pointer knows that the scope is gone, so we get a message and not an endless loop.

A weak pointer works when one side is clearly the boss, such as a parent and a child that looks back up. Here, sometimes the scope outlives the function, and sometimes the function outlives the scope. Neither arrow may be weak.

## Step 4: keep a list
<!-- bite: 2dda1855-cdee-4129-9d12-6dfae09fcd7d -->

If we can't avoid the circles, we can at least break them at the end. To break them, we must find them. So every scope signs a list when it's made, and crosses itself out when it's destroyed.

A constructor and a destructor are perfect for that, because nobody can forget to call them. Replace `scope.h` with this:

```cpp
#pragma once

#include <cstddef>
#include <memory>
#include <string_view>
#include <unordered_map>

#include "value.h"

/// The names made in one place, and an arrow to the scope outside.
class Scope : public std::enable_shared_from_this<Scope> {
public:
    explicit Scope(std::shared_ptr<Scope> parent);
    ~Scope();
    Scope(const Scope&) = delete; // a scope is a place, so there is only ever one of it
    Scope& operator=(const Scope&) = delete;

    void define(std::string_view name, Value value, int line);
    Value& find(std::string_view name, int line);

    static void empty_all();
    static std::size_t made();
    static std::size_t stuck();

private:
    std::unordered_map<std::string_view, Value> names;
    std::shared_ptr<Scope> parent;
};
```

## Step 4: break the circles
<!-- bite: 980f3f7a-6df4-4543-921e-b9422c58aa73 -->

Replace `scope.cpp` with this:

```cpp
#include "scope.h"

#include <unordered_set>
#include <utility>
#include <vector>

#include "error.h"

namespace {

std::unordered_set<Scope*> living; // every scope that hasn't been freed
std::size_t total = 0;            // how many were ever made
std::size_t stuck_count = 0;      // how many were left when the program ended

} // namespace

Scope::Scope(std::shared_ptr<Scope> parent) : parent(std::move(parent)) {
    living.insert(this);
    total++;
}

Scope::~Scope() { living.erase(this); }

/// Makes a new name in this scope.
void Scope::define(std::string_view name, Value value, int line) {
    bool added = names.try_emplace(name, std::move(value)).second;
    if (!added) throw Mistake(line, std::format("{} already exists here", name));
}

/// Finds where a name's value is kept, here or further out.
Value& Scope::find(std::string_view name, int line) {
    for (Scope* scope = this; scope != nullptr; scope = scope->parent.get()) {
        auto found = scope->names.find(name);
        if (found != scope->names.end()) return found->second;
    }
    throw Mistake(line, std::format("I don't know the name {}", name));
}

/// Empties every scope that is left, which breaks every circle.
void Scope::empty_all() {
    stuck_count = living.size();
    std::vector<std::shared_ptr<Scope>> left; // holds them all until we finish
    for (Scope* scope : living) left.push_back(scope->shared_from_this());
    for (const auto& scope : left) scope->names.clear();
}

std::size_t Scope::made() { return total; }
std::size_t Scope::stuck() { return stuck_count; }
```

`empty_all` works in two moves:

1. It becomes an owner of every scope that's left, so none can disappear while we're working.
2. It empties their names. No scope holds a function now, so every circle is open.

Then `left` goes away at the `}`, and the counts really do reach zero.

## Step 5: when to call it
<!-- bite: 360a2892-61e1-4ffc-8b80-b43be6c385fb -->

It must run at the end of the program, even when a mistake ends it early. You know who's good at that: a destructor. In `interp.cpp`, add this below `eval`, above the end of the namespace:

```cpp
/// Empties the scopes when it goes, even if a mistake is on its way out.
struct Cleaner {
    ~Cleaner() { Scope::empty_all(); }
};
```

And make it the first thing in `run`:

```cpp
void run(const std::vector<Stmt>& program) {
    Cleaner cleaner;
    auto outermost = std::make_shared<Scope>(nullptr);
    exec_all(program, *outermost);
}
```

Local variables are destroyed in the opposite order. So `outermost` goes first, and `cleaner` goes last and finds what's left.

## Step 5: a way to see it
<!-- bite: 6108448c-c0e9-4440-a3d6-37ffa61264be -->

Replace `main.cpp` with this, so that `--memory` reports the scopes:

```cpp
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <string_view>

#include "interp.h"
#include "parser.h"
#include "scope.h"

/// Reads a whole file.
static std::string read_file(const std::string& path) {
    std::ifstream file(path, std::ios::binary);
    if (!file) throw std::runtime_error("can't open " + path);
    return std::string(std::istreambuf_iterator<char>(file), {});
}

int main(int argc, char** argv) {
    bool memory = argc == 3 && std::string_view(argv[1]) == "--memory";
    if (argc != 2 && !memory) {
        std::cerr << "usage: suya [--memory] program.suya\n";
        return 2;
    }
    try {
        std::string source = read_file(argv[argc - 1]);
        run(parse(source));
    } catch (const std::exception& problem) {
        std::cerr << problem.what() << '\n';
        return 1;
    }
    if (memory) {
        std::cerr << Scope::made() << " scopes made, " << Scope::stuck() << " stuck until the end\n";
    }
}
```

## Step 6: count them
<!-- bite: fd014790-13a4-417a-b3f7-d9038d1f2c44 -->

```bash
make
./suya --memory leak.suya
./suya --memory cycle.suya
./suya --memory orders.suya
```

After what the programs themselves print, the reports are:

```text
3 scopes made, 2 stuck until the end
100001 scopes made, 100001 stuck until the end
32843 scopes made, 3 stuck until the end
```

In `leak.suya`, the first block's scope was freed at its brace. The second was stuck. The outermost was stuck with it, because the second one's `parent` owns it.

And `orders.suya` made 32,843 scopes, nearly all of them for `fib`. Only 3 were stuck. Braces and counting did the rest.

And the tests:

```bash
make test
make check
```

```text
18 passed, 0 failed
18 passed, 0 failed
```

Both are happy now, and so is Valgrind.

**Lab:** the finished files are in [`labs/cpp/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-cpp/05-the-circle-nobody-frees/labs/cpp) beside this lesson.

## What we didn't fix
<!-- bite: f46c34a2-80ae-443f-8833-6fdedceb85cd -->

Be honest about what that green line means. We free the circles at the **end**. While the program runs, they still pile up. `cycle.suya` still uses about 50 MB, a little more than before, because of the list.

For a short script, that's fine. For a server that runs for months, it isn't. The real cure looks for circles **while** the program runs, and that's a garbage collector. The C version of this project has one, because there was no other way. In C++ we got very far without one, and then met the one thing that owners can't do.

## Four languages, side by side
<!-- bite: a670bb09-9057-4476-8bf0-2f89245f9691 -->

| | Go | Rust | C | C++ |
|---|---|---|---|---|
| A piece of the tree | any type, with a type switch | an enum | a tagged union | a variant |
| Forgetting a case | found when it runs | the compiler refuses | GCC refuses, if you ask | the compiler refuses, unless another type fits |
| Sharing a scope | a plain pointer | `Rc` and `RefCell` | a plain pointer | `shared_ptr` |
| Circles in memory | collected | they leak | collected, by you | they leak, until we break them |
| Using freed memory | can't happen | the compiler refuses | happens, and may stay silent | happens, and may stay silent |
| `fib(27)` on our laptop | 0.31 s | 0.20 s | 0.12 s | 0.19 s |

The times come from single runs, and the four programs aren't built the same way inside, so they don't rank the languages.

## What C++ really gave us
<!-- bite: 5ce85e0e-7af3-486a-82d6-e31e982f5481 -->

The C version needed about 190 lines to look after memory: a list of objects, marks, a sweep, and `protect` in every dangerous place. Here, owners did nearly all of it, and the part we wrote is a list and a loop.

The price is somewhere else. Building it from nothing took 5 seconds, and the C version took half a second. And twice in this project, code that looked fine used memory that was gone. Rust would have refused both. C++ let us do it, and a tool had to tell us.

## Your project so far
<!-- bite: c8d791c3-9b41-42b5-91a8-84e6e366779c -->

```text
suya/
├── Makefile
├── busy.suya, cycle.suya, fizzbuzz.suya
├── leak.suya           ← the smallest circle
├── orders.suya, price.suya
├── error.h
├── interp.cpp          ← empties the scopes at the end
├── interp.h
├── lexer.cpp, lexer.h
├── main.cpp            ← now has --memory
├── parser.cpp, parser.h
├── scope.cpp, scope.h  ← a list of every living scope
├── test.sh
├── tree.cpp, tree.h
└── value.cpp, value.h
```

## Common pitfalls and traps
<!-- bite: bc03ccc0-d2cc-4d60-a2ac-26f41b221e64 -->

1. **Thinking smart pointers can't leak.** One owner each can't. Shared owners in a circle do.
2. **Making an arrow weak because a website said so.** Ask who must keep whom alive. If the answer is "it depends", weak is wrong.
3. **Emptying the scopes while walking through `living`.** Destroying a scope changes that list under your feet. That's why `empty_all` copies it first.
4. **Taking a quiet leak report as "uses little memory".** It only says that everything was freed in the end.

## Check your understanding
<!-- bite: 3d006b57-bd94-4c70-9952-ec97c2bf6680 -->

Try each one before you open the answer.

1. <!-- q: exact id="411c3a9a" answer="1" -->
   A block makes a scope with one function `f` in it. While the block runs, the scope has 2 owners: the block and `f`. How many are left after the `}`?

   <details><summary>Answer</summary>

   The block lets go, so **1** is left: `f`. It never reaches 0, because `f` is owned by the scope itself.

   </details>

2. <!-- q: mcq id="0c7c349e" -->
   In which of these is a `std::weak_ptr` the right answer?

   - [ ] A closure's arrow to the scope it was made in
   - [x] A child window's arrow back to the parent window that owns it
   - [ ] The only pointer to an object you want to keep

   <details><summary>Answer</summary>

   The parent owns the child, and must outlive it. The arrow back only looks. A closure may have to keep its scope alive, and an object with only weak pointers is destroyed.

   </details>

3. <!-- q: gap id="1de541a2" answers="constructor;destructor" -->
   Each scope adds itself to the list in its ___, and removes itself in its ___.

   <details><summary>Answer</summary>

   Constructor and destructor. They always run, so the list is always right.

   </details>

4. <!-- q: open id="2c31e31e" -->
   `make check` is quiet now. A friend says, "So our language no longer leaks while it runs." What would you tell them?

   <details><summary>Answer</summary>

   Model answer: the tool only looks at the end. We break the circles when the program finishes, so by then all is freed. A long-running program that keeps making functions still grows until it stops.

   </details>

## Practice — independent task
<!-- bite: 7e359374-0037-47ab-962b-5fa7de59c6d3 -->

There's one more crash hiding, and it isn't a circle. Save this as `drop.suya`:

```text
# Each function remembers the one before it, and nothing makes a circle.
let last = nil;
fn link(old) {
    fn f() { return old; }
    last = f;
    f = nil;
}
let i = 0;
while i < 200000 {
    link(last);
    i = i + 1;
}
last = nil;
print "done";
```

1. Run it. Ours crashed. The line that does it is `last = nil;`. Draw what each function owns, and say what happens when the last one is let go.
2. The destructors call each other, 200,000 deep, and the C++ stack is full. Change `~Scope` so that they don't: put the names on a waiting list, and let only the first destructor empty that list, in a loop.
3. Check that a chain of 200,000 is freed, and that no scope is freed twice.

<details><summary>Hint</summary>

Use a `static std::vector` for the waiting list and a `static bool` that says "somebody is already emptying it". Move the names in. If somebody is busy, return at once.

</details>

**Done when** `drop.suya` prints `done`, `--memory` says that only 1 scope was stuck, and `make test` and `make check` still pass.

## Before moving on
<!-- bite: 3778f3f1-a5a0-4319-858f-80a38304093f -->

You're ready when you can draw the circle, and say why no `weak_ptr` can break it.

**Next:** [[build-your-own-shit/18-your-own-compiler|Your Own Compiler]]. Suya still walks its tree each time. A compiler turns the tree into real machine code, once.

## Related
<!-- bite: a86ef878-5cc0-40bf-8b3e-5bdcfb009020 -->

- [[practicals/dynamically-typed-programming-language-in-c/05-finding-what-is-still-used/index|Finding What Is Still Used]]: the collector that frees these circles while the program runs.
- [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|A Full Stack and a Leak]]: the same circle, in Rust.
- [[compilers/11-garbage-collection|Garbage Collection]]: the theory, including how counting and collecting are combined.

## About this lesson
<!-- bite: e1d876cd-4b23-4055-ba18-4f0a0e4c2fd1 -->

**Level:** Advanced. Part 5 of 5 on writing a language in C++. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed. The finished version was clean under AddressSanitizer, UndefinedBehaviorSanitizer and Valgrind, and the practice task was solved and run. Times and memory were measured on one laptop on 2026-12-24, so yours will differ.
