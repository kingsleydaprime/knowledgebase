---
id: aa6e3bde-d955-460c-9f21-764f1ad633cb
kind: interview-bank
---

# Kotlin Interview Questions: Null Safety and Data Modelling

Null safety is what Kotlin is known for, and data modelling — data classes, sealed hierarchies, exhaustive `when` — is where it pays off. Each question links back to [[languages/09-kotlin/index|the Kotlin course]].

## Nullability in the type system

### Non-null versus nullable
<!-- q: interview id="a1b2c3d4" level="beginner" hot="2" -->

What is the difference between `String` and `String?` in Kotlin, and why does the distinction exist?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `String` is a non-null type: a value of that type is guaranteed to hold a reference at runtime.
- `String?` is a nullable type: it may hold a reference or `null`.
- The distinction exists so the compiler can reject dereferences that might hit `null`, turning the billion-dollar mistake into a compile error.
- Kotlin inverts Java's default: non-null is the default, and you opt in to nullability with `?`.

**Follow-up:** What does Kotlin do at the bytecode level to enforce this?

**Detail worth adding:** Nothing at runtime for local variables — the check is compile-time static analysis. At Java interop boundaries the guarantee weakens, which is exactly what platform types are for ([[languages/09-kotlin/02-null-safety|lesson 02]]).

**Revise:** [[languages/09-kotlin/02-null-safety|Null Safety]].

</details>

### Safe call and Elvis
<!-- q: interview id="b2c3d4e5" level="beginner" hot="2" -->

How do `?.`, `?:` and `!!` differ, and when would you reach for each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `?.` is the safe call: it evaluates the right-hand side only if the receiver is non-null, otherwise short-circuits to `null`.
- `?:` is the Elvis operator: it supplies a default when the left-hand side is `null`.
- `!!` is the not-null assertion: it forces a non-null type and throws a `NullPointerException` at runtime if the value is actually null.
- Prefer `?.` and `?:` for most code; reserve `!!` for cases where a null would indicate an unrecoverable programming error and you want to fail loudly.

**Follow-up:** What is wrong with `name!!.length` when `name` is null?

**Detail worth adding:** It throws `NullPointerException` at the `!!`, not a graceful default — which is why the course says to reach for `expect`-style messages via `?:` instead, or to avoid `!!` entirely ([[languages/09-kotlin/02-null-safety|lesson 02]]).

**Revise:** [[languages/09-kotlin/02-null-safety|Null Safety]].

</details>

### Smart cast
<!-- q: interview id="c3d4e5f6" level="beginner" hot="1" -->

What is a smart cast, and when does the compiler refuse to apply it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A smart cast is the compiler automatically treating a nullable value as non-null within a scope where it has just been checked (an `if`, `when` or `??`-style guard).
- It works on `val` properties and local variables, but not on `var` mutable properties, because another thread could assign null between the check and the use.
- It also does not apply across function boundaries or after the value could have been reassigned.

**Follow-up:** Why can't a `var` be smart-cast even after a null check?

**Detail worth adding:** Because `var` is mutable: between the `if (x != null)` check and the use of `x`, another line could assign `null`, so the compiler conservatively refuses ([[languages/09-kotlin/02-null-safety|lesson 02]]).

**Revise:** [[languages/09-kotlin/02-null-safety|Null Safety]].

</details>

### Platform types
<!-- q: interview id="d4e5f6a7" level="intermediate" hot="2" -->

What is a platform type, and why is it called "the hole" in Kotlin's null safety?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A platform type is a type coming from Java that Kotlin cannot prove is nullable or not, written implicitly (it has no name you can write in source).
- It is "the hole" because Kotlin's null-safety guarantee breaks at the Java interop boundary: the value could be null at runtime even though Kotlin's type system cannot express that.
- The programmer decides whether to treat it as `T` or `T?`, and gets it wrong at their own peril — a `NullPointerException` surfaces where Java would have returned null.

**Follow-up:** How do you reduce the risk of platform types?

**Detail worth adding:** Wrap Java calls at the boundary, convert to explicit `T?` immediately, and prefer Kotlin-native APIs so the hole is small and localised ([[languages/09-kotlin/02-null-safety|lesson 02]]).

**Revise:** [[languages/09-kotlin/02-null-safety|Null Safety]].

</details>

## Data modelling

### Data class
<!-- q: interview id="e5f6a7b8" level="beginner" hot="1" -->

What does `data class` give you that a plain `class` does not?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `data class` auto-generates `equals()`, `hashCode()`, `toString()`, `componentN()` functions and a `copy()` method from the primary constructor properties.
- It is a value-like type: two data-class instances with the same contents are equal, unlike plain classes which compare by identity.
- The generated members keep the class concise and correct by hand-free boilerplate.

**Follow-up:** What is `copy()` for?

**Detail worth adding:** `copy()` produces a new instance with selected properties changed, which is the idiomatic way to create an updated value from an immutable one — especially useful with UI state ([[languages/09-kotlin/03-types-and-data-classes|lesson 03]]).

**Revise:** [[languages/09-kotlin/03-types-and-data-classes|Types, Data Classes and Sealed Hierarchies]].

</details>

### Sealed hierarchy and exhaustive when
<!-- q: interview id="f6a7b8c9" level="intermediate" hot="2" -->

What is a sealed hierarchy, and why does `when` over one not need an `else` branch?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A sealed hierarchy (`sealed class` / `sealed interface`) restricts subclasses to the same file/module, so the compiler knows the complete list of subtypes.
- Because the list is complete, a `when` over all subtypes is exhaustive: the compiler accepts it without `else`, and adding a new subtype forces you to update every `when` — a compile-time reminder instead of a runtime bug.
- It is the Kotlin way to model a closed set of states, such as UI `Loading` / `Success` / `Error`.

**Follow-up:** What happens when you add a new subtype to a sealed hierarchy?

**Detail worth adding:** Every exhaustive `when` over that hierarchy stops compiling until you handle the new subtype, which is the feature's whole point: the type system finds every place that needs updating ([[languages/09-kotlin/03-types-and-data-classes|lesson 03]]).

**Revise:** [[languages/09-kotlin/03-types-and-data-classes|Types, Data Classes and Sealed Hierarchies]].

</details>
