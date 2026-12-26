---
id: 8cc8e12e-8876-4c9c-924d-381183984b43
kind: interview-bank
---

# Kotlin Interview Questions: Interop, Multiplatform and Performance

Calling Java from Kotlin and Kotlin from Java, `expect`/`actual` multiplatform sharing, and where Kotlin's costs sit on top of the JVM. Each question links back to [[languages/09-kotlin/index|the Kotlin course]].

## Java interop

### Calling Java from Kotlin
<!-- q: interview id="f801ed01" level="beginner" hot="1" -->

What changes when you call Java code from Kotlin, and what are platform types?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Kotlin compiles to JVM bytecode and calls Java naturally, but Java types do not carry nullability, so Kotlin sees them as platform types (no `?`, no guarantee).
- Java getters/setters are exposed as Kotlin properties (`getName()` becomes `name`).
- Java `void` methods return `Unit` in Kotlin, and Java checked exceptions are unchecked in Kotlin.
- `@JvmName`, `@JvmStatic` and `@JvmOverloads` shape how Kotlin members look to Java callers, not the other way around.

**Follow-up:** What is a platform type and why is it a risk?

**Detail worth adding:** A platform type is Kotlin's name for "Java could return null here, I do not know" — treating it as non-null when it is null throws a `NullPointerException`, so the boundary is where you convert to explicit nullability ([[languages/09-kotlin/02-null-safety|lesson 02]]).

**Revise:** [[languages/09-kotlin/06-classes-objects-and-interop|Classes, Objects and Java Interop]].

</details>

### Kotlin from Java
<!-- q: interview id="d3b4632c" level="beginner" hot="1" -->

How does Java call a Kotlin function, and what do `@JvmStatic` and `@JvmName` do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Kotlin top-level functions compile to a class named `<FileName>Kt` with static methods, so Java calls `FileNameKt.functionName()`.
- `@JvmStatic` moves a companion-object method so Java can call it without the companion instance.
- `@JvmName` renames the generated Java method or class so Java code reads naturally.
- `@JvmOverloads` generates overloads for default parameters, because Java has no default-argument syntax.

**Follow-up:** Why does Java see top-level functions under a `Kt` suffix?

**Detail worth adding:** Because the JVM has no top-level functions — everything lives in a class — so Kotlin generates a host class per file, conventionally named after the file with `Kt` appended ([[languages/09-kotlin/06-classes-objects-and-interop|lesson 06]]).

**Revise:** [[languages/09-kotlin/06-classes-objects-and-interop|Classes, Objects and Java Interop]].

</details>

## Multiplatform

### expect and actual
<!-- q: interview id="843fa6e0" level="intermediate" hot="1" -->

How do `expect` and `actual` work in Kotlin Multiplatform?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `expect` declares an API in common code without an implementation; each platform supplies an `actual` implementation of the same signature.
- Source sets (`commonMain`, `androidMain`, `iosMain`, …) separate shared code from platform code.
- The shared logic compiles once per target, and each target links its own `actual`s, so networking and business rules stay in one place while UIs stay native.

**Follow-up:** What is shared and what is not shared in KMP?

**Detail worth adding:** Business logic, networking, storage and view models are shared; UI is not — each platform keeps its own native UI (Compose, SwiftUI), so the saving is real but partial ([[languages/09-kotlin/08-multiplatform-and-performance|lesson 08]]).

**Revise:** [[languages/09-kotlin/08-multiplatform-and-performance|Multiplatform and Performance]].

</details>

## Performance

### Boxing and value classes
<!-- q: interview id="17f286cc" level="intermediate" hot="1" -->

What is boxing, and how does a value class avoid it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Boxing wraps a primitive in an object because a generic type erased the primitive — a `List<Int>` boxes every `Int`, while `IntArray` does not.
- A value class (`value class UserId(val value: String)`) is erased to its underlying type at runtime, so at runtime it is just a `String` — no allocation per instance.
- Value classes trade some flexibility (no subclasses, limited members) for zero-allocation wrappers.

**Follow-up:** When is a value class a bad idea?

**Detail worth adding:** When you need identity or polymorphism — a value class is not a real object, so you cannot subclass it or rely on reference equality in the way you might expect ([[languages/09-kotlin/03-types-and-data-classes|lesson 03]]).

**Revise:** [[languages/09-kotlin/03-types-and-data-classes|Types, Data Classes and Sealed Hierarchies]].

</details>

### Inline and intermediate collections
<!-- q: interview id="11dd79a5" level="intermediate" hot="1" -->

What does `inline` do to a lambda, and what is an intermediate collection?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `inline` copies the function's bytecode into the call site, so a lambda parameter becomes actual code rather than an object allocation plus an `invoke` — it removes the function-object cost.
- An intermediate collection is the full list a collection chain allocates at each eager step (a `map` result, then a `filter` result) before the next step reads it.
- Kotlin's standard collections are eager, so long chains allocate repeatedly; sequences (`asSequence()`) make the chain lazy and avoid the intermediate lists.

**Follow-up:** What is the downside of `inline`?

**Detail worth adding:** Larger bytecode (the function body is duplicated at every call site) and the inability to use `inline` on a function that stores its lambda for later ([[languages/09-kotlin/04-functions-and-idioms|lesson 04]]).

**Revise:** [[languages/09-kotlin/04-functions-and-idioms|Functions and Idioms]].

</details>
