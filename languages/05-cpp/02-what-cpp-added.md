---
id: 053abe04-7b6e-430c-8e0e-e79578ed9de5
---

# What C++ Added

**C++ is C with abstraction added: classes, templates and a large standard library, built so you pay nothing for the features you don't use.**

## Before you start
<!-- bite: 2b7f975a-49b5-4a69-beb9-997c55afcd86 -->

You need `g++` working and `menu/main.cpp` printing its greeting from [[languages/05-cpp/01-installing-and-setting-up-cpp|01 — Installing and Setting Up C++]], and C's [[languages/04-c/02-the-compilation-model|compilation model]] — the four build steps a program goes through before it can run.

After this lesson you will be able to:

1. Say, in plain words, what the biggest additions to C are, and what each one fixes.
2. State the zero-overhead principle and test it with `sizeof`.
3. Read a mangled symbol name with `nm -C`, and say why C code needs `extern "C"`.
4. Name the subset of C++ these lessons write, and why the language forces you to choose one.

Every program quoted below was compiled and run with `g++` 16.2.1 while this lesson was written (the exact commands are in Worked examples 1 and 2, and Practice). If your compiler disagrees with a printed line, your machine wins — copy the difference into "About this lesson" country: tell someone.

## What C++ added
<!-- bite: a46405d9-3cc5-4a69-91d4-b201b65b15a5 -->

Why would anyone pick C++ today, when C is smaller and [[languages/03-rust/index|Rust]] is safer? Because C++ lets you build your own tools that behave like built-in types — a `string`, a `vector`, a `Matrix` of your own design — and still run as fast as hand-written C. You give up nothing in speed. You give up something else: you must do the careful part yourself.

## Think of it like this
<!-- bite: a80c820a-7b4d-48d0-b5ba-7bb89d399d55 -->

Think of C as a good knife: fast, honest, and it will cut you if you hold it wrong. C++ is that same knife with a fitted handle — a `string` that remembers its own length, a container that tidies up after itself, a class that locks its own door when it leaves the room. None of that makes the blade blunt. It makes the handle worth holding.

**Where the analogy stops working.** A handle cannot stop you using the knife wrong. C++ kept every sharp edge C had — raw pointers, manual memory, all of C's undefined behaviour — and added more of its own. The handle helps only if you actually grip it: use the safe subset this subject teaches, in [[languages/05-cpp/15-modern-cpp-and-modules|lesson 15]]'s list.

## Where we stopped
<!-- bite: b9388708-fbd9-4fc8-834d-ad8c88ab0584 -->

[[languages/05-cpp/01-installing-and-setting-up-cpp|Lesson 01]] left `menu/main.cpp` printing a greeting, built with `g++ -std=c++20`. This lesson does not touch that program. Instead it adds two scratch programs beside it — small files you build, run, look at, and may delete. Scratch programs are how you test a claim about a compiler without disturbing the program you care about.

## Terms used in this lesson
<!-- bite: ff0f20e3-bea8-4d6e-b541-4fe674eda9e2 -->

1. **Abstraction**: Hiding messy detail behind something simple to use. A `string` hides "array of characters plus a length" behind one name you can copy and compare.
2. **Class**: Your own type with its own rules, bundling data and the functions that work on it. [[languages/05-cpp/04-classes-and-raii|Lesson 04]] builds the first one.
3. **Template**: Code that is written once and stamped out for each type you use it with. `std::vector` is a template: one design, many element types.
4. **RAII**: Short for "resource acquisition is initialization". In plain words: an object grabs what it needs when it is created — a file, a lock, memory — and lets go of it automatically when it dies. Lesson 04 teaches it properly.
5. **Translation unit**: One `.cpp` file together with everything it includes, compiled separately before linking. The build steps work one translation unit at a time.
6. **Name mangling**: The trick of turning a function name like `add` into a longer secret name that also encodes its arguments, so two `add`s with different arguments stay two different functions for the linker.
7. **Undefined behaviour**: When the language rules say "anything may happen" — the program has no promised behaviour left. [[languages/04-c/11-undefined-behaviour|C's undefined behaviour]] is inherited, and C++ adds its own.

## The premise
<!-- bite: e67d6170-1fd9-4cc2-bea9-403f0e5a2887 -->

Bjarne Stroustrup started with "C with Classes" in 1979. The goal was **abstraction without giving up control**: build a `string`, a `vector`, a `Matrix` that behave like built-in types, and pay nothing for the ones you don't use.

That promise has a name:

> *What you don't use, you don't pay for. What you do use, you couldn't hand-code any better.*

Yh, I know, that sounds like marketing. It is not that deep sha — it is a testable claim, and Step 1 tests it. If the claim holds, there is no garbage collector running behind your back, no runtime checking every index, no interpreter. Nothing is kept alive for you. That is why the same language can run a game engine and an embedded controller, and also why C++ never promised you safety: nothing checks you.

The result is a language that is genuinely faster to *write* than C and just as fast to *run* — while being enormously harder to learn than either.

## Step 1: meet a vector, and weigh it
<!-- bite: bf338f50-e3db-449a-842d-5f9e263d3b5f -->

A `std::vector<int>` is the standard library's growable list of ints — the thing C made you build from raw arrays and counters. Here is the whole claim of this lesson in one small program. Type it as `menu/vec.cpp`, build it with the command from [[languages/05-cpp/01-installing-and-setting-up-cpp|lesson 01]], and run it:

```cpp
#include <vector>
#include <iostream>
int main() {
    std::cout << sizeof(std::vector<int>) << "\n";
    std::vector<int> v{10, 20, 30};
    std::cout << v.size() << " " << v[1] << "\n";
}
```

On the machine this lesson was written on (g++ 16.2.1, Linux) it printed:

```text
24
3 20
```

Twenty-four bytes: three pointers' worth of storage — where the data starts, where it ends, and where the spare room ends. That is the whole object. No header, no flag, no bookkeeping beyond the three addresses a hand-written C growable array would keep in a struct. The abstraction is real — `v[1]` just works, the vector cleans up its own memory when the program ends — and the cost is exactly the three pointers you would have written yourself.

**Done when** your copy prints `24` on the first line, and you can say what the three pointers are for.

## What it added to C
<!-- bite: eb12dc76-3dfc-451b-8d73-1af56d8c3cf9 -->

| Addition | Fixes what in C |
|---|---|
| **Classes and destructors → RAII** | manual `free`/`fclose`/`unlock`, and forgetting them |
| **References** | pointer syntax where you never wanted null |
| **`std::string`, `std::vector`** | `char*` and manual arrays → [[languages/04-c/07-arrays-strings-and-decay\|decay and overflow]] |
| **Templates** | `void*` and macros for generic code |
| **Function/operator overloading** | `abs`/`labs`/`fabs`, and `add_int`/`add_float` |
| **Namespaces** | `module_prefix_on_every_symbol` |
| **Exceptions** | `if (rc != 0) goto cleanup` everywhere |
| **`const` that means something** | `const` that everyone casts away |
| **Smart pointers** | ownership as a comment |

**RAII is the big one.** If you take one idea from C++ into other languages, take that one. Everything else is convenience; RAII is a genuinely different way to manage resources — the object cleans up when it dies, so forgetting is taken out of your hands. → [[languages/05-cpp/04-classes-and-raii|Classes and RAII]]

## What it kept — including the bad parts
<!-- bite: 059373cf-5c9b-46ed-b180-84dcc8b39921 -->

C++ is **almost** a superset of C, and that compatibility is both its distribution strategy and its greatest weakness:

- **Raw pointers, manual `new`/`delete`, pointer arithmetic** — all still there
- **[[languages/04-c/11-undefined-behaviour|Undefined behaviour]]** — all of C's, plus more of its own
- **The preprocessor** — still required, because [[languages/04-c/03-headers-and-the-translation-unit|headers]] are still the compilation model
- **No memory safety.** C++ is *safer* than C if you use it well, and it is not *safe*. Use-after-free, dangling references, iterator invalidation and data races are all reachable in ordinary-looking modern code.

That last point matters, because the industry conversation is about it. Microsoft's and Google's ~70% memory-safety-bug figures cover C **and** C++. Modern C++ with smart pointers and containers eliminates most of the easy mistakes; it does not eliminate the category, because nothing checks you.

## The real problem: it's several languages
<!-- bite: 01b6d26b-b7e9-4b57-8274-31c89966aa15 -->

C++ has accumulated 45 years of features without removing any. You can write:

```cpp
// 1990s C++: raw pointers, manual new/delete, inheritance hierarchies
Shape *s = new Circle(5);
s->draw();
delete s;

// 2010s C++: RAII, smart pointers, algorithms, lambdas
auto s = std::make_unique<Circle>(5);
s->draw();

// 2020s C++: ranges, concepts, structured bindings
auto evens = data | std::views::filter([](int n){ return n % 2 == 0; });
for (auto [key, value] : map) { }
```

All three compile (with the small classes they assume). All three are "C++". A codebase usually contains all three, written by different people in different decades.

**This is why C++ is hard.** Not any individual feature — the fact that there are five ways to do everything, three of them obsolete, and the language won't tell you which is which. Learning C++ is mostly learning **which subset to write**.

> **The subset to write:** RAII everywhere, `std::unique_ptr` for owning pointers, containers instead of raw arrays, algorithms instead of hand-written loops, `const` and references by default, and `new`/`delete` essentially never. That is "modern C++", and it is what these notes teach.

## Seeing the build on the page
<!-- bite: 8c7db017-5dca-4e26-bf49-95baa1a20ff7 -->

The four build steps, and the two linker names from Worked example 1 (drawn from the verified `nm` output, not a screenshot):

![How a C++ program is built one translation unit at a time: preprocess, then compile, then assemble, then link; and two functions both called add whose linker names are _Z3addii for the int version and _Z3adddd for the double version](images/cpp-pipeline.svg)

## Compilation — same model as C
<!-- bite: bfaeac6e-a75a-4b1b-aebc-60d3686d72b3 -->

Preprocess → compile → assemble → link, one [[languages/04-c/03-headers-and-the-translation-unit|translation unit]] at a time. Everything in the C note applies.

Two C++-specific differences:

**Name mangling.** Because C++ has overloading, namespaces and templates, the linker needs distinct symbol names:

```cpp
int add(int, int);        // _Z3addii
double add(double, double); // _Z3adddd
```

```bash
nm -C app | grep add       # -C demangles
```

This is why calling C from C++ needs `extern "C"` to suppress mangling:

```cpp
extern "C" {
    #include <some_c_header.h>
}
```

And why a C library's headers usually contain:

```c
#ifdef __cplusplus
extern "C" {
#endif
/* declarations */
#ifdef __cplusplus
}
#endif
```

**Templates are compiled per-instantiation**, which is why template code lives in headers and why C++ builds are slow. → [[languages/05-cpp/09-templates-and-concepts|Templates]]

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -g -O2 main.cpp -o main
clang++ -std=c++23 ...
```

Use `g++`/`clang++`, not `gcc`, or you won't link the C++ standard library.

## Worked example 1: reading mangled names
<!-- bite: 54d8a209-5808-41e5-9740-87d7e2401061 -->

Type this as `menu/mangling.cpp`, build it the [[languages/05-cpp/01-installing-and-setting-up-cpp|lesson 01]] way, and run it:

```cpp
#include <iostream>
int add(int a, int b) { return a + b; }
double add(double a, double b) { return a + b; }
int main() {
    std::cout << add(2, 3) << "\n";
    std::cout << add(2.5, 0.5) << "\n";
    std::cout << sizeof(void*) << "\n";
}
```

Run on the authoring machine (g++ 16.2.1), it printed `5`, then `3`, then `8` — two calls with the same name picked the right function each time, by their arguments. That picking is **overloading**: same name, different argument types, different functions.

Now look at what the linker actually stored, with `nm`:

```text
add(double, double)   linker name: _Z3adddd
add(int, int)         linker name: _Z3addii
```

(`nm -C` demangled the names for reading; plain `nm` shows `_Z3adddd` and `_Z3addii`.) Read `_Z3addii` piece by piece: `_Z` marks a mangled C++ name, `3add` is "length 3, the letters a-d-d", then `i` for `int`, `i` again for the second `int`. The double version ends `dd`. The compiler invented these names so the linker — which only sees plain symbol strings — can tell the two `add`s apart.

**Answer:** overloading works because the arguments are baked into the symbol name. And that is exactly why a C function, whose name stays plain `add3`, needs `extern "C"` before C++ will call it by its plain name — Worked example 2.

## Worked example 2: calling a C function from C++
<!-- bite: 54edcd16-d6f0-4eb8-a596-2c8406d17961 -->

Two files, built separately, linked together. First the C file, `menu/cfunc.c`:

```c
int add3(int a, int b, int c) { return a + b + c; }
```

Then the C++ file, `menu/usec.cpp`, which declares the function with `extern "C"` so the compiler looks for the plain name `add3`, not a mangled one:

```cpp
#include <iostream>
extern "C" int add3(int a, int b, int c);
int main() { std::cout << add3(1, 2, 3) << "\n"; }
```

Build each file to an object, then link the objects into one program:

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -c cfunc.c -o cfunc.o
g++ -std=c++20 -Wall -Wextra -Wpedantic -c usec.cpp -o usec.o
g++ cfunc.o usec.o -o usec
./usec
```

Run on the authoring machine, it printed `6`. Step by step: `gcc` compiled the C file alone; `g++ -c` compiled the C++ file alone, leaving a hole shaped exactly like the plain symbol `add3`; the final `g++` link filled that hole from `cfunc.o`. Remove the `extern "C"` and the hole is mangled instead — the link fails with an undefined reference, which is the compiler telling you the two names do not match.

**Answer:** `6`, and the reason `extern "C"` exists: it switches mangling off for that declaration, so C++ and C agree on the name.

## Where C++ fits
<!-- bite: 1a927f1e-7b27-438b-8b20-6b5a3da6d74a -->

**Good at:** game engines, trading systems, browsers, databases, CAD, embedded with a real toolchain, scientific computing, and any large existing C++ codebase. It's the default where you need C-level performance *and* substantial abstraction.

**Bad at:** anything where compile times or onboarding matter, small tools, and new systems work where [[languages/03-rust/index|Rust]] is viable. It's also poorly suited to teams without a strong shared convention, because the language won't enforce one.

The comparison that matters now that all four are here:

| | [[languages/04-c/index\|C]] | C++ | [[languages/03-rust/index\|Rust]] | [[languages/02-go/index\|Go]] |
|---|---|---|---|---|
| Resource management | manual | **RAII** | RAII + ownership | GC |
| Memory safety | none | partial, by discipline | guaranteed | guaranteed |
| Abstraction cost | n/a | zero | zero | small |
| Language size | tiny | enormous | large | small |
| Compile speed | fast | slow | slow | fast |
| Learning curve | shallow, deep pitfalls | very steep | steep | shallow |

C++ and Rust occupy nearly the same performance niche. The difference is that C++ gives you RAII and asks you to be careful, while Rust gives you RAII and checks.

## The C++ in this lesson
<!-- bite: 95241929-9442-4959-91b3-56a04b02b747 -->

1. **The promise**: abstraction without giving up control; what you don't use, you don't pay for.
2. **The additions**: classes and RAII, references, `string`/`vector`, templates, overloading, namespaces, exceptions, meaningful `const`, smart pointers.
3. **The kept dangers**: raw pointers, manual `new`/`delete`, the preprocessor, all of C's undefined behaviour plus C++'s own. Safer if you use it well; never safe by guarantee.
4. **The subset**: RAII everywhere, `unique_ptr` for owning, containers over raw arrays, algorithms over hand loops, `const` and references by default, `new`/`delete` essentially never.
5. **The build**: same four steps as C, one translation unit at a time; mangled names for overloaded functions, switched off by `extern "C"` for C interoperability.

## Common pitfalls and traps
<!-- bite: 3f414882-f8bb-486a-834b-6559896d11ac -->

1. **Building C++ with `gcc`.** The compile may succeed and the link fail, because `gcc` does not link the C++ standard library. Use `g++` (or `clang++`) for every link step.
2. **Believing "zero overhead" means zero cost.** It means no *added* cost beyond what you wrote. A `vector` still costs its three pointers, and a class with a destructor still runs that destructor — you pay for what you use, exactly as promised.
3. **Calling C++ safe because it has classes.** Classes do not stop use-after-free; only discipline (and the subset) reduces it. The language checks almost nothing for you.
4. **Mixing eras without knowing.** Raw `new`/`delete` beside `unique_ptr` beside ranges in one file is legal C++ and a maintenance trap: the next reader must guess which rules apply. Pick the subset, then stay in it.
5. **Declaring a C function without `extern "C"`.** The link fails with an undefined reference to a mangled name. The cure is the declaration, not a linker flag.

## Check your understanding
<!-- bite: b1ce1efe-5529-4071-92ca-2a1a3388f4ad -->

Try each one before you open the answer.

1. <!-- q: mcq id="edd501a9" -->
   What does the zero-overhead principle promise?

   - [x] Features you don't use cost nothing; features you do use cost no more than hand-written C
   - [ ] Every C++ program runs twice as fast as the same C program
   - [ ] The compiler removes all bugs for you

   <details><summary>Answer</summary>

   The first one. It is a promise about *added* cost: unused abstraction is free, and used abstraction costs what the hand-written version would.

   </details>

2. <!-- q: exact id="af695ce3" answer="_Z3addii" -->
   In Worked example 1, what is the linker name of `add(int, int)`?

   <details><summary>Answer</summary>

   `_Z3addii`: `_Z`, then `3add` (length 3, "add"), then `i` for each `int`.

   </details>

3. <!-- q: gap id="d1b8e8b9" answers="mangling" -->
   Baking the argument types into a function's linker name is called name ___.

   <details><summary>Answer</summary>

   Mangling. Plain `nm` shows the mangled names; `nm -C` demangles them back to `add(int, int)` for reading.

   </details>

4. <!-- q: mcq id="34cab718" -->
   Why does a C++ file need `extern "C"` to call a C function?

   - [ ] C functions cannot be linked into C++ programs at all
   - [x] Without it, the compiler looks for a mangled name, but the C function's name is plain
   - [ ] `extern "C"` makes the call faster

   <details><summary>Answer</summary>

   The mangled-name mismatch. `extern "C"` switches mangling off for that declaration, so both sides agree on the plain name.

   </details>

5. <!-- q: open id="0de68cd4" -->
   In your own words: why is learning C++ mostly learning which subset to write?

   <details><summary>Answer</summary>

   Model answer: C++ kept 45 years of features without removing any, so several styles all compile — raw pointers, RAII with constructors, ranges. The language will not tell you which style a codebase follows or which is current. You must choose a subset (the modern one: RAII, containers, `unique_ptr`, `const` by default) and write inside it.

   </details>

6. <!-- q: exact id="9a18030e" answer="24" -->
   On the authoring machine (g++ 16.2.1, Linux), what did `sizeof(std::vector<int>)` print?

   <details><summary>Answer</summary>

   $24$ bytes — three pointers: start, end of data, end of spare room. Your machine should agree on a 64-bit build.

   </details>

## Check your understanding: worked problems
<!-- bite: 9b724ceb-be85-4d0b-9877-839ccef3936a -->

1. <!-- q: exact id="df84c189" answer="_Z3adddd" -->
   A program has `double add(double, double)`. What is its linker name, as plain `nm` shows it?

   <details><summary>Answer</summary>

   `_Z3adddd`: `_Z`, `3add`, then `d` for each `double`.

   </details>

2. <!-- q: exact id="779fc03e" answer="6" -->
   Worked example 2's program calls `add3(1, 2, 3)`. What should it print?

   <details><summary>Answer</summary>

   $6$: $1 + 2 + 3$, from the C object file linked in.

   </details>

3. <!-- q: exact id="e19dbad2" answer="3" -->
   Worked example 1's program, third line removed. What are its first two printed lines?

   <details><summary>Answer</summary>

   $5$ then $3$: `add(2, 3)` picks the int version, `add(2.5, 0.5)` picks the double version and prints `3`.

   </details>

4. <!-- q: exact id="54c83129" answer="RAII" accept="raii" -->
   Classes whose objects clean up automatically when they die — the idea named in the additions table — go by the initials ___.

   <details><summary>Answer</summary>

   RAII: resource acquisition is initialization — the object grabs its file, lock or memory at birth and releases it at death.

   </details>

## Practice — independent task
<!-- bite: 34658539-59b3-4a97-be88-97c085e9d97f -->

Build all three scratch programs from this lesson yourself, in `menu/`:

1. `vec.cpp` from Step 1. Predict `sizeof(std::vector<int>)` before running — then check the number is really $24$ on your machine, and say what the three pointers point at.
2. `mangling.cpp` from Worked example 1. Run it, then run plain `nm` and `nm -C` on the binary and find both `add` symbols yourself.
3. `usec.cpp` + `cfunc.c` from Worked example 2. Break it on purpose: remove `extern "C"`, relink, and read the undefined-reference error. Then put it back.

**Done when** all three build and run, your predictions matched (`24` bytes, `5`/`3`/`8`, and `6`), and you can read the broken link's error out loud.

## Tradeoffs, limits and extensions
<!-- bite: ae633d97-0266-408d-866c-f3430dc8e26f -->

The zero-overhead promise is why C++ survives everywhere speed matters: engines, browsers, trading systems, databases. The price is paid in compile time, in learning curve, and in discipline — nothing enforces the modern subset, so teams that drift into mixing eras pay in review and in bugs. [[languages/04-c/index|C]] stays smaller and more honest about its dangers. [[languages/03-rust/index\|Rust]] occupies the same performance niche and checks the things C++ merely advises. [[languages/05-cpp/15-modern-cpp-and-modules|Lesson 15]] names the subset positively, as the crystallised style this subject writes from there on.

## Before moving on
<!-- bite: 4c9b7391-702c-4a5f-a8b2-30778fd0d33b -->

You know what C++ added to C, what it kept, why the language is really several eras at once, and the subset these lessons write. The first piece of that subset is how C++ passes values around without copying them.

**Next:** [[languages/05-cpp/03-references-and-const|03 — References and const]]. References, `const` by default, `auto` and `nullptr`.

## Related
<!-- bite: 2fc34804-3e34-457d-affa-4db3d1f99c23 -->
- [[languages/05-cpp/01-installing-and-setting-up-cpp|Installing and Setting Up C++]] — the compiler and the build command
- [[languages/05-cpp/04-classes-and-raii|Classes and RAII]] — the central idea
- [[languages/04-c/02-the-compilation-model|C: The Compilation Model]] — the model C++ inherited
- [[languages/05-cpp/15-modern-cpp-and-modules|Modern C++ and Modules]] — what changed and what to write
- [[languages/03-rust/index|Rust]] — the same niche, checked
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: d9418c2e-6beb-4719-98c4-051d035f95be -->

- **Run:** every program quoted here was compiled and run on the authoring machine with g++ 16.2.1 (`-std=c++20 -Wall -Wextra -Wpedantic -g -O2`; the C file in Worked example 2 with `gcc -std=c17`), 2026-12-26: `vec.cpp` printed `24` then `3 20`; `mangling.cpp` printed `5`, `3`, `8` with symbols `_Z3addii`/`_Z3adddd` under `nm`; `usec` printed `6`. Other compilers and standards may print the same values (they are the standard's, not g++'s) — `sizeof` can differ on 32-bit builds.
- **Level:** Beginner → Intermediate. **Covers:** C++ only makes sense as a reaction to C. What it added, the principle it never compromised, and the reason it's the hardest mainstream language to learn.
