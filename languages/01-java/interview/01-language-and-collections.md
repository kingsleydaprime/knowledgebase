---
id: d8d82e00-d0b9-4352-a4a3-d0a50078c1aa
kind: interview-bank
---

# Java Interview Questions: Language and Collections

This is the screening round: equality, strings, the collections, generics, modern Java and error handling. Get these fast and clean so the conversation can move on to the interesting parts.

## Equality and strings

### == vs equals
<!-- q: interview id="39951d65" level="beginner" hot="2" -->

What's the difference between `==` and `.equals()`, and what contract must you not break?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- For objects, `==` compares references (is it the same object); for primitives it compares values.
- `.equals()` compares logical equality, the way the class defines it.
- If you override `equals`, you must override `hashCode`, because equal objects must have equal hash codes.
- Break that and the object silently misbehaves in every `HashMap` and `HashSet`: you put it in and can't find it, because lookup goes to a different bucket. It's silent data loss, not an exception.
- `equals` must also be reflexive, symmetric, transitive and consistent; a subclass that adds a field to the comparison is the classic symmetry break.

**Follow-up:** `Integer a = 127, b = 127;` gives `a == b` as `true`. What happens at 128, and why?

**Detail worth adding:** At 128 it's `false`. `Integer.valueOf` caches the boxed values −128 to 127, so small values share one object and larger ones don't. Never compare boxed types with `==`. `record` types generate `equals` and `hashCode` correctly, which is one good reason to reach for them.

**Revise:** [[languages/01-java/01-language/02-oop|Object-Oriented Programming in Java]].

</details>

### String immutability and interning
<!-- q: interview id="bddcded5" level="intermediate" hot="1" -->

Why is `String` immutable, and what's the interning trap?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An immutable string is safe to share across threads without locks.
- It's safe as a `HashMap` key, because its hash can't change and can be cached.
- It can be passed around without defensive copies.
- String literals are interned in a pool, so identical literals are the same object.
- That's why `==` seems to work on strings and then breaks once a string comes from user input or runtime concatenation; always use `.equals()`.

**Follow-up:** What's wrong with building a string with `+` inside a loop?

**Detail worth adding:** Each `+` makes a new string and copies the old one, so the loop is O(n²); use a `StringBuilder`. Since Java 9, `+` compiles to `invokedynamic` with `StringConcatFactory`, which is faster than the old `StringBuilder` translation, but it still isn't free in a loop.

**Revise:** [[languages/01-java/01-language/08-core-apis|Core APIs]].

</details>

## Collections

### ArrayList vs LinkedList
<!-- q: interview id="44e254af" level="beginner" hot="2" -->

`ArrayList` vs `LinkedList`: when would you actually use `LinkedList`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `ArrayList` is backed by an array: O(1) random access, O(n) insert in the middle, and amortised O(1) append (with a resize and copy now and then).
- `LinkedList` is a doubly linked list: O(1) insert or remove *once you have the node*, but O(n) to find it and O(n) random access.
- The honest answer is almost never.
- Even with many middle inserts, `ArrayList` usually wins, because its elements sit next to each other in memory (cache-friendly), while `LinkedList` chases pointers across the heap and carries a node object per element.
- For queue behaviour, use `ArrayDeque`, which beats both.

**Follow-up:** Big-O says `LinkedList` insert is O(1). Why doesn't that win?

**Detail worth adding:** Big-O ignores constant factors, and at realistic sizes the memory hierarchy dominates: a cache miss on every node costs far more than shifting a contiguous block. Saying "O(1) insert, so LinkedList" is the wrong answer; this is a mechanical-sympathy question in disguise.

**Revise:** [[languages/01-java/01-language/04-collections|The Collections Framework]].

</details>

### How HashMap works
<!-- q: interview id="23cd35e6" level="intermediate" hot="2" -->

How does `HashMap` work internally?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It's an array of buckets; a key's bucket is its hash, spread and masked to the table size.
- Collisions chain in a linked list, and since Java 8 a bucket turns into a red-black tree at 8 entries (back to a list at 6), so the worst-case lookup is O(log n), not O(n).
- When the size passes the load factor (0.75), the table doubles and every entry is rehashed.
- The table size is always a power of two, so the index is a cheap `hash & (n-1)` instead of a modulo.
- `HashMap` mixes the hash with `h ^ (h >>> 16)`, because a `hashCode` that only varies in its high bits would otherwise collide all the time.

**Follow-up:** Why shouldn't two threads share a plain `HashMap`, and why were the tree buckets added?

**Detail worth adding:** Historically, two threads resizing at once could form a circular linked list, so a later `get` spun forever at 100% CPU, a bug you'll never see in a test; use `ConcurrentHashMap`. The tree buckets were added partly to blunt hash-collision denial of service, where an attacker sends keys built to land in one bucket and turns every lookup into O(n).

**Revise:** [[languages/01-java/01-language/04-collections|The Collections Framework]].

</details>

### Streams vs collections
<!-- q: interview id="92ea67ad" level="intermediate" hot="2" -->

What's the difference between a stream and a collection, and when do streams hurt?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A collection *holds* elements; a stream *describes a computation* over them.
- Streams are lazy (nothing runs until a terminal operation), single-use, and don't change the source.
- On hot paths, streams allocate (lambdas, boxed values, intermediate objects) and are harder for the JIT to inline, so a tight numeric loop is usually faster as a plain loop.
- `parallelStream()` uses the shared common `ForkJoinPool`, so one slow parallel stream can starve every other user of it.
- Parallel streams only pay off on large data with CPU-bound work that has no side effects.

**Follow-up:** You're writing low-latency code. Would you use streams on the hot path?

**Detail worth adding:** No. In allocation-sensitive code you keep streams off the hot path for the same reason you avoid boxing: every allocation is GC pressure, and GC pressure shows up as p99 latency. See [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM internals]] for the GC side.

**Revise:** [[languages/01-java/01-language/05-functional-programming|Functional Programming]].

</details>

## Types and modern Java

### What final means
<!-- q: interview id="d8ff68a0" level="intermediate" hot="2" -->

What does `final` mean in each place it can appear?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A `final` variable can't be reassigned.
- The object it points at can still change: a `final List` can still be added to, and that's the distinction they're testing.
- A `final` method can't be overridden.
- A `final` class can't be extended.

**Follow-up:** Does `final` have anything to do with threads?

**Detail worth adding:** Yes. The Java memory model guarantees that a properly constructed object's `final` fields are visible to other threads without synchronisation, as long as the reference doesn't escape during construction. That's why immutability is a real concurrency strategy, not just a style preference.

**Revise:** [[languages/01-java/01-language/01-fundamentals|Java Fundamentals]], [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]].

</details>

### Generics and type erasure
<!-- q: interview id="2d03b264" level="intermediate" hot="1" -->

Explain generics and type erasure. What does erasure cost you?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Generics are compile-time only: the compiler checks types and inserts casts, then erases the type parameter to its bound (usually `Object`).
- So `List<String>` and `List<Integer>` are the same class at runtime.
- You can't write `new T[]` or `instanceof List<String>`, and you can't overload on `List<String>` vs `List<Integer>`, because the erased signatures match.
- To get type information at runtime you need a `Class<T>` token or a `TypeReference`, which is why Jackson's API looks the way it does.
- It was done for migration: pre-generics code had to keep working, a deliberate trade of runtime power for adoption.

**Follow-up:** When do you write `? extends T` and when `? super T`?

**Detail worth adding:** PECS: Producer Extends, Consumer Super. Use `? extends T` when you only read `T`s out of the collection, and `? super T` when you only put `T`s in. For example, `Collections.copy(List<? super T> dest, List<? extends T> src)`.

**Revise:** [[languages/01-java/01-language/03-generics|Generics]].

</details>

### Records, sealed types and pattern matching
<!-- q: interview id="6f6a310e" level="intermediate" hot="1" -->

What are records, sealed types and pattern matching for?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A `record` is an immutable data carrier, with the constructor, accessors, `equals`, `hashCode` and `toString` generated.
- A `sealed` type lists exactly which subtypes are allowed.
- Pattern matching (`instanceof` patterns and switch patterns) takes values apart by their shape.
- Together they bring algebraic data types and exhaustive matching to Java.

**Follow-up:** What does "exhaustive" buy you in practice?

**Detail worth adding:** With a sealed type and a switch over it, the *compiler* tells you when you've missed a case, so a whole class of runtime bug becomes a compile error. Add a new subtype and every switch that doesn't handle it stops compiling. Modelling a domain as data this way is far more pleasant than the visitor-pattern gymnastics it used to need.

**Revise:** [[languages/01-java/01-language/07-modern-java|Modern Java]].

</details>

## Errors and missing values

### Checked vs unchecked exceptions
<!-- q: interview id="3d296157" level="intermediate" hot="1" -->

Checked vs unchecked exceptions: what's your actual policy?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Checked exceptions extend `Exception` and must be declared or caught; unchecked ones extend `RuntimeException` and needn't be. The intent was "checked means recoverable".
- Have an opinion: checked exceptions largely failed in practice, because they don't work with lambdas and streams, leak implementation details through interfaces, and push people into `catch (Exception e) {}`.
- Most modern Java leans unchecked, keeping checked for conditions the caller can really act on; Spring wraps checked exceptions into unchecked ones for this reason.
- Whatever the policy, never swallow an exception silently.

**Follow-up:** What else goes wrong with exceptions regardless of checked or unchecked?

**Detail worth adding:** Losing the cause: when you wrap, always pass it on (`new XException(msg, e)`), or you destroy the original stack trace. And don't use exceptions for control flow; they're expensive, mostly because capturing the stack trace is.

**Revise:** [[languages/01-java/01-language/06-exceptions|Exceptions]].

</details>

### Where Optional belongs
<!-- q: interview id="40e77d8b" level="advanced" hot="1" -->

Why is `Optional` recommended as a return type but not as a field or a parameter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Optional` was designed to say "this method may not return a value" at an API boundary, so callers can't ignore it the way they ignore a possible `null`.
- As a field it's wasteful (an extra object per instance) and isn't `Serializable`.
- As a parameter it only moves the null check: callers now have to build an `Optional` just to pass nothing.
- Returning `Optional<List<T>>` is almost always wrong; return an empty list instead.

**Follow-up:** What are the common ways people misuse `Optional`?

**Detail worth adding:** Calling `optional.get()` without checking is just a worse `NullPointerException`. `Optional.of(maybeNull)` throws on null, so use `Optional.ofNullable`. Prefer `orElse`, `orElseGet` (when the default is expensive to build), `map` and `orElseThrow` over `isPresent()` followed by `get()`.

**Revise:** [[languages/01-java/01-language/05-functional-programming|Functional Programming]].

</details>
