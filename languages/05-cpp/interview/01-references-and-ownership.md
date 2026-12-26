---
id: f5d98e40-b5af-4d6e-8b76-e77a053e88ff
kind: interview-bank
---
# C++ Interview Questions: References, Const and Ownership

C++ interviews test whether you can predict what ownership code does — what copies, what moves, what frees, and when — before any machine runs it. Every programme quoted here was compiled and run with g++ 16.2.1 while the course was written. Each question links back to the lesson in [[languages/05-cpp/index|C++]] that teaches it.

## Zero overhead, weighed

### One vector, twenty-four bytes
<!-- q: interview id="90955a57" level="beginner" hot="2" -->

What should `sizeof(std::vector<int>)` print, and what are the three pieces of storage?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $24$ bytes on a 64-bit build (verified): three pointers — where the data starts, where it ends, and where the spare capacity ends.
- No header, no flag, no bookkeeping beyond what a hand-written C growable array would keep in a struct.
- That is the zero-overhead principle measured: "what you don't use, you don't pay for; what you do use, you couldn't hand-code any better" — the abstraction costs exactly the three pointers you would have written yourself.

**Follow-up:** Is $24$ guaranteed by the standard?

**Detail worth adding:** No — it is the implementation's layout (libstdc++ on LP64), verified here, not a standard promise. The principle is about added cost, and $24$ is its evidence, not its definition.

**Revise:** [[languages/05-cpp/02-what-cpp-added|02 — What C++ Added]].

</details>

### Reading a mangled name
<!-- q: interview id="9dc0168e" level="beginner" hot="1" -->

`nm` shows `_Z3addii` and `_Z3adddd` for two `add` overloads. Decode them, and say why C needs `extern "C"`.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `_Z` marks a mangled C++ name; `3add` is "length 3: a-d-d"; then one letter per argument — `i` for `int`, `d` for `double`, so `_Z3addii` is `add(int, int)` and `_Z3adddd` is `add(double, double)` (verified with `nm` and `nm -C`).
- Overloading works because the arguments are baked into the symbol the linker sees.
- A C function's name stays plain `add3`; without `extern "C"` the C++ side searches for a mangled name that was never emitted, and the link fails (verified: with it, the programme printed $6$).

**Follow-up:** What does `nm -C` change?

**Detail worth adding:** `-C` demangles for reading (`add(int, int)`); plain `nm` shows the raw linker names. The demangled spelling is display only — the linker lives in the mangled world.

**Revise:** [[languages/05-cpp/02-what-cpp-added|02 — What C++ Added]].

</details>

## References and const

### The assignment that does not rebind
<!-- q: interview id="626e7983" level="beginner" hot="2" -->

`int x = 5; int &r = x; int y = 7; r = y;` — afterwards, what are `x` and `y`, and what just happened to `r`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $x$ is $7$, $y$ is still $7$.
- `r = y` did not rebind `r` to `y` — references bind once, at initialisation, forever. It *assigned* $y$'s value into the referent, `x`.
- Verified shape: `ref = 10` on `x = 5` made `x` print $10$ — a reference is another name, not a copy and not a pointer you can reseat.

**Follow-up:** When is a pointer the right spelling instead?

**Detail worth adding:** When the thing might not exist (nullable) or might change to another object (reseatable). Reference when it must exist, pointer when it might not — that is the whole rule, and it is why C++ signatures are mostly references.

**Revise:** [[languages/05-cpp/03-references-and-const|03 — References and const]].

</details>

### Count the copies
<!-- q: interview id="da1985d9" level="intermediate" hot="2" -->

A struct counts its own copies in a static counter. `by_value(c)` then `by_cref(c)` (a `const Counted&` parameter) run. What does the counter print after each?

<details><summary>Answer</summary>

**Strong answer covers:**

- After `by_value(c)`: $1$ — the argument was copied into the parameter.
- After `by_cref(c)`: still $1$ — a `const` reference aliases, copies nothing.
- Verified outputs: `1`, then `1`. The by-value copy is the cost the signature chooses; for small trivial types that copy is cheaper than chasing a reference, which is why the threshold rule exists.

**Follow-up:** Why `const` in the reference version?

**Detail worth adding:** It documents and enforces read-only intent: the callee cannot modify through it, and the caller never wonders. `const T&` is the default for anything larger than a pointer precisely because it states both facts in the signature.

**Revise:** [[languages/05-cpp/03-references-and-const|03 — References and const]].

</details>

### The getter that broke the world
<!-- q: interview id="9e28a8f2" level="intermediate" hot="1" -->

A class's `area()` is forgotten-`const` in a codebase full of `const Rect&` parameters. What breaks, and where?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Everything downstream: through a `const&` you may only call `const` methods, so `print(const Rect&)` calling `r.area()` fails to compile the moment `area()` loses its `const`.
- Verified form: calling a non-`const` method on a `const Counter` gave `passing 'const Counter' as 'this' argument discards qualifiers`.
- That propagation is why const-correctness is written from the start, not retrofitted: one missing keyword breaks every consumer at once.

**Follow-up:** What is `mutable` for, then?

**Detail worth adding:** Members that don't affect logical state — a cache, a mutex in a logically-const getter. `mutable` on ordinary state is a lie in the signature: the compiler believes the promise you broke.

**Revise:** [[languages/05-cpp/03-references-and-const|03 — References and const]].

</details>

## Ownership

### The move that silently copied
<!-- q: interview id="99d87cd1" level="intermediate" hot="2" -->

A class declares only a destructor (plus a `std::vector` member). `Silent t = std::move(s);` — what is `s.size()` afterwards, and why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $3$ — unchanged. The "move" copied.
- Declaring a destructor suppresses the implicit move constructor, so overload resolution falls back to the copy constructor: `std::move` requested a move, none existed, and the copy was generated instead (verified: source kept all $3$ elements).
- The fixed version — all five declared, `= default` — moved for real: source $0$, destination $3$.
- Related rule: declaring any constructor suppresses the default one, so the fixed class also needs `Fixed() = default;` to be default-constructible at all.

**Follow-up:** Why does the rule of zero prevent this whole class of bug?

**Detail worth adding:** If the class owns nothing raw (a `std::vector` member manages itself), none of the five needs declaring, so none suppresses anything — the compiler generates a correct set. Hand-written fives are where suppression surprises live.

**Revise:** [[languages/05-cpp/05-copy-move-and-the-rule-of-five|05 — Copy, Move and the Rule of Five]].

</details>

### One owner, watched
<!-- q: interview id="d6cfa28b" level="beginner" hot="2" -->

Trace a `unique_ptr` through make, use, move, and reset. What does each print, and what is `sizeof(std::unique_ptr<Widget>)`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $8$ bytes — one raw pointer (verified: `8 8` against `sizeof(Widget*)`). Zero overhead is measurable here.
- `made` at creation, the use through `->` like a raw pointer, then `1 1` after the move (source null, destination owning), then `gone` at `reset()` — freed immediately, before the next line printed.
- Copying is a compile error (`use of deleted function`, verified) — exactly one owner is enforced by the type system, not by convention.

**Follow-up:** `w.reset()` on an already-null pointer — safe?

**Detail worth adding:** Yes: reset on null is a no-op in effect, and the moved-from source is explicitly null (`w == nullptr` printed true), so the checkable state is the point — Rust makes the use a compile error; C++ leaves you a null you can test.

**Revise:** [[languages/05-cpp/06-smart-pointers-and-ownership|06 — Smart Pointers and Ownership]].

</details>

### The leak that threw
<!-- q: interview id="c4963126" level="intermediate" hot="1" -->

A function does `Widget *w = new Widget();`, calls something that throws, then `delete w;`. Under AddressSanitizer's leak checker, what is reported — and what changes with `make_unique`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The raw version: `Direct leak of 1 byte(s) in 1 object(s)`, allocated at the `new` line (verified) — unwinding skipped the `delete` entirely.
- The `make_unique` version: the checker reported nothing, exit clean — the destructor ran during unwinding, before the `catch`.
- That is RAII doing the work: exceptions create exit paths nobody wrote; the destructor covers all of them.

**Follow-up:** Why not just add a `try/catch` that deletes and rethrows?

**Detail worth adding:** That is exactly Java's `try/finally` recreated by hand at every acquisition — the position RAII exists to avoid. One more acquisition, one more try block, one omission from a leak.

**Revise:** [[languages/05-cpp/06-smart-pointers-and-ownership|06 — Smart Pointers and Ownership]].

</details>

### Counts, cycles, and the missing destructor
<!-- q: interview id="ae443a4f" level="intermediate" hot="2" -->

Two `shared_ptr<Node>`s hold each other; both locals are reset. What prints from their destructors? Then: same shape with a `weak_ptr` back-reference?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Nothing. Verified: no destructor line at all — each object's count is held at $1$ by the other forever. A leaked cycle, silently, at program end.
- With `weak_ptr` for the back-reference: both destructors ran (`node gone`, twice) the moment the last strong owner reset — the weak side never kept anything alive.
- The counts along the way (verified): $1$ alone, $2$ shared, $1$ after the inner scope, destroyed at $0$ — and $16$ bytes a `shared_ptr` against `unique_ptr`'s $8$.

**Follow-up:** Can you call `weak_ptr::lock()` on an expired one safely?

**Detail worth adding:** Yes — `lock()` returns an empty `shared_ptr` if the object is gone, which is why the idiom is `if (auto p = w.lock())`. The count being thread-safe does not make the object thread-safe, though: two threads sharing the `shared_ptr` still need their own synchronisation around the pointee.

**Revise:** [[languages/05-cpp/06-smart-pointers-and-ownership|06 — Smart Pointers and Ownership]].

</details>

### Who owns this parameter?
<!-- q: interview id="1c0b6285" level="intermediate" hot="1" -->

Read these signatures and state each contract: `observe(const Widget&)`, `consume(std::unique_ptr<Widget>)`, `share(std::shared_ptr<Widget>)`, `create()` returning `unique_ptr<Widget>`.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `observe(const Widget&)`: borrows, read-only, must exist — the default for readers.
- `consume(unique_ptr<Widget>)` by value: takes ownership; the caller must `std::move`, and the callee's parameter frees it.
- `share(shared_ptr<Widget>)`: takes a co-ownership stake that may outlive the caller — justified only for genuine sharing.
- `create()` returning `unique_ptr<Widget>`: hands ownership to the caller.
- The anti-pattern to name: `const std::shared_ptr<T>&` for a mere reader — it couples the callee to the refcount model for nothing; `const T&` says read-only and nothing else.

**Follow-up:** What does `Widget& get_ref()` as a return promise?

**Detail worth adding:** The caller keeps ownership; the reference is a view whose lifetime is the owner's. That is the signature-level version of the string_view warning from lesson 06.

**Revise:** [[languages/05-cpp/06-smart-pointers-and-ownership|06 — Smart Pointers and Ownership]].

</details>

### Two names, one variable
<!-- q: interview id="0cef5d93" level="beginner" hot="1" -->

`int x = 5; int &ref = x; ref = 10;` — and separately: can `ref` be made null, or reseated to another variable later?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `x` prints $10$: `ref` is another name for `x`'s storage, not a copy and not a pointer variable.
- No to both: a reference must be initialised at binding, cannot be reseated (`ref = y` assigns into `x`), and cannot be null.
- The pointer/reference table: pointer yes-null/yes-reseat/arithmetic; reference no/no/no — syntax to use differs accordingly (`*p` vs plain `r`).

**Follow-up:** Under the hood, what is a reference?

**Detail worth adding:** Usually a pointer the compiler dereferences for you — the difference is entirely what the type system permits. That is why dangling references exist: the alias can outlive the referent, and nothing checks it (the returning-a-local case draws `-Wreturn-local-addr`, verified).

**Revise:** [[languages/05-cpp/03-references-and-const|03 — References and const]].

</details>

