---
id: 224f84b2-2843-4abb-82d9-f1aaee54ec96
---

# Types and Null Safety

**Sound null safety is Dart's rule that a value declared non-missing can never actually be null at runtime, and a value that may be missing must say so in its type.**

## Before you start
<!-- bite: 005dca68-4458-4420-87c1-6747b77d7618 -->

You should already be able to read the hello and greet programs from [[languages/10-dart/01-installing-and-setting-up-dart|01 — Installing and Setting Up Dart]], and say what `final`, `const`, a default named argument and interpolation do there.

After this lesson you will be able to:

1. Distinguish a non-null type from a nullable type, and predict which dereferences Dart refuses.
2. Trace a null-aware access, a null-coalescing default, a promoted local and an unpromoted field, one step at a time.
3. Say where `late` genuinely helps, and why `dynamic` is not the same tool as `Object?`.
4. Render records and every sealed case, and say why a missing case is a compile error.

Every promotion trace here is modelled in Python beside the rule it illustrates — the type states are labelled modelled, and the Dart snippets are written-not-run (see "About this lesson").

## What null safety is
<!-- bite: 2ec545da-2ca0-4313-bd5e-0a987367b6b9 -->

But what happens when code uses a value that is not there — a user profile with no photo yet, a search that found nothing? Types tell Dart what kind of value each variable holds, and null safety is Dart's way of making you say whether a value is allowed to be missing. Dart checks these things before your app runs, which stops many crashes — and the word that separates Dart's version from its neighbours is **sound**.

## Think of it like this
<!-- bite: 286cd921-49f0-465e-8f57-b80df2ca15ab -->

Think of a cloakroom with numbered tickets. Some tickets are issued only when a coat is actually hanging there: show the ticket, and a coat is guaranteed to come back. Other tickets are issued in advance for a coat that may arrive later: the ticket alone promises nothing, so the clerk must look at the rail before handing anything over. Dart types mark every value with one ticket or the other, and the compiler is the clerk who checks before the programme ever runs.

**Where the analogy stops working.** A clerk checks one ticket once. The compiler re-checks every path on every build, and two things no cloakroom captures still matter: a field on another object can be changed by another reference between your check and your use, and a `late` value is a coat promised for later with no ticket guarantee behind it at all.

## Where we stopped
<!-- bite: 8095398b-eec5-4520-8651-9d56b3501bcb -->

[[languages/10-dart/01-installing-and-setting-up-dart|Lesson 01]] left `dart_course/` with `hello.dart` and `greet.dart`, both run with `dart run`. This lesson adds files of its own to the same folder (the maybe snippet, the user field snippet, the `late` examples, and the records and sealed snippets), each a whole program with a `main` you run the same way, or labelled a fragment where it leans on types defined elsewhere. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/dart_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: 38dd2a78-3f51-4804-a365-12a03addc009 -->

1. **Non-null type**: A type like `String` whose values can never be null. If a variable is declared `String`, the compiler's guarantee is that it cannot be null at runtime.
2. **Nullable type**: A type written with a question mark, like `String?`, whose values may be null. The compiler will not let you dereference one without handling the null case.
3. **Null-aware access `?.`**: An access that returns null instead of throwing when the receiver is null. `maybe?.length` is null when `maybe` is null.
4. **Null-coalescing `??`**: The operator that supplies a right-hand value when the left-hand value is null: `maybe ?? 'default'`.

## Terms used in this lesson: promotion and escape hatches
<!-- bite: 45d3bef8-2400-4dca-a56e-7bd993240b7a -->

5. **Promotion**: The compiler narrowing a nullable type to its non-null form after a null check it can trust — typically on a local. Inside the check, the value is usable as `String`.
6. **Bang assertion `!`**: An operator that says "I guarantee this isn't null" and throws if the guarantee is wrong. `maybe!.length` is a claim, not a check.
7. **`late`**: A declaration that defers initialisation past the declaration point. Reading it before assignment throws `LateInitializationError` — a runtime promise, not a compile-time one.
8. **`dynamic` and `Object?`**: `dynamic` is a type that turns checking off. `Object?` accepts any value at all, including null, but still forces you to narrow before using it.

## Null safety
<!-- bite: 9fa3dff9-a9c3-4897-9bc9-f4673b7182b1 -->

```dart
String name = 'Ada';        // can never be null
String? maybe;              // may be null
int? age;

maybe.length;               // ❌ compile error
maybe?.length;              // ✅ null-aware — returns int?
maybe ?? 'default';         // ✅ default value
maybe!.length;              // ⚠️ assertion — THROWS if null
```

Same shape as [[languages/09-kotlin/02-null-safety|Kotlin]] and [[languages/08-swift/02-values-references-and-optionals|Swift]]. The distinguishing word is **sound**. The Kotlin lesson carries the full comparison, including the platform-type hole at the Java boundary — Dart has no equivalent hole to describe, because there is no Java to interoperate with, so that mechanism is linked there rather than repeated here.

## Null safety: what "sound" buys
<!-- bite: 7e53e7e4-a992-4a0c-bb26-1b50d03216e5 -->

**Sound means the compiler's guarantee is total:** if a variable is typed `String`, it **cannot** be null at runtime — the compiler proves it, and can therefore optimise away null checks entirely.

**Contrast with Kotlin**, where platform types from Java can still be null despite the declared type. **Dart has no such hole** — because there's no Java to interoperate with. That's a real advantage of a smaller ecosystem. Both halves of that contrast are stated here as language rules, modelled as type states in the diagram script, not observed from a compiler on this machine.

## Step 1: predict the null-aware access and the default
<!-- bite: 9dcc5584-dfe7-42eb-8565-357cb3b79316 -->

Write the maybe snippet as a whole programme. Predict all three lines before running it — the first value is missing, the second decides its default on the spot, the third is present:

```dart
void main() {
  String? maybe;
  String? present = 'Ada';

  print(maybe?.length);
  print(maybe ?? 'default');
  print(present?.length);
}
```

**Done when** your prediction reads `null`, then `default`, then $3$ — the null-aware access passing null through, the coalescing operator supplying its right-hand value only where the left side was null, and the present value giving its length — and the programme should print exactly those three lines.

## Flow analysis
<!-- bite: b8f75d2a-27e7-4ee6-9f7f-2a0c34b4ee15 -->

```dart
void greet(String? name) {
  if (name == null) return;
  print(name.length);        // no ! needed — the compiler PROMOTED it to String
}
```

**Promotion is automatic** after a null check, a `return`, a `throw`, or an assertion.

## Flow analysis: where promotion fails
<!-- bite: a07540f2-2aa1-4585-8971-a93a12d417dd -->

```dart
class User { String? name; }

void show(User u) {
  if (u.name != null) {
    print(u.name.length);    // ❌ won't promote — it's a FIELD, could change
  }
}
```

**Fields aren't promoted because another reference could mutate them between the check and the use.** The fix is in the next section, and it is the same workaround as Kotlin, for the same reason — see [[languages/09-kotlin/02-null-safety|Kotlin's null safety]] for the mechanism in full.

## Flow analysis: copy to a local first
<!-- bite: f2d39b35-7cfa-4d36-9c58-0fdf28c4fb18 -->

```dart
void show(User u) {
  final name = u.name;       // ✅ copy to a local
  if (name != null) print(name.length);
}
```

The copy is a value this function owns. Another reference cannot rewrite the local between the check and the use, so the compiler promotes the local — modelled below as a type state moving from `String?` to `String`.

## Step 2: trace the promotion, local against field
<!-- bite: 63539f60-644a-472d-933a-fc73d2592f15 -->

Trace both paths from the two sections above, one state change per line, with the value `"Ada"` in the model:

1. **Local, declared.** `String? name` — the modelled state is `String?`: null is still possible as far as the compiler knows.
2. **Local, checked.** `if (name == null) return;` — for a present value the guard passes and the function continues.
3. **Local, promoted.** Inside the guard the state is `String`, so `name.length` needs no `!` and should return $3$.
4. **Field, checked.** `if (u.name != null)` — the modelled state stays `String?`, because another reference owns the field between check and use.
5. **Field, copied.** `final name = u.name` then checked — the copy earns the promotion the field never does, and reads length $3$.

**Done when** your prediction says promoted for the local in steps 1–3, not promoted for the field in step 4, and promoted for the copied local in step 5 — the modelled type states, labelled modelled, not a compiler observation.

## Seeing the promotion states
<!-- bite: dd952f8f-a634-44d1-9c3d-3c63a58787e3 -->

The type-state picture for the toolkit above: one nullable declaration, and the different fates of its uses. The narrowing arrows are the modelled promotion rule, labelled modelled in the diagram script:

![Null safety promotion traced as modelled type states: a nullable String declaration feeds a null-aware access returning null and a null-coalescing default, a local copy narrowed to String after a null check, a field of another object that is not promoted until copied to a local, and a bang assertion that raises on null as a stated rule](images/dt-null-promotion.svg)

## `late`
<!-- bite: 7770afb4-8d7b-49a6-a3f1-7e5188343f01 -->

The snippets below are fragments leaning on types defined elsewhere:

```dart
late final Database db;      // initialised later, but definitely before use

class Widget {
  late final controller = TextEditingController();   // lazily initialised
}
```

**`late` defers the null check to runtime** — reading before assignment throws `LateInitializationError`, which is at least a clearer message than a null dereference.

**`late final` with an initialiser is lazy** — computed on first access, once. Genuinely useful for expensive setup.

**Don't reach for `late` to silence the compiler.** It's for genuine "definitely assigned before use" cases (dependency injection, `initState`), not for avoiding a nullable type.

## Step 3: trace `late` before you trust it
<!-- bite: 1bc3d72d-3a10-4fb6-8414-371fcd67aa2c -->

Model the lazy fragment as a load counter, two reads of the same value:

1. **First read.** The initialiser runs — the loader count goes from $0$ to $1$ — and the value is built.
2. **Second read.** The stored value is handed back. The loader does not run again, so the count stays at $1$.
3. **Early read, for contrast.** A `late` variable read before any assignment reaches the stated runtime outcome: `LateInitializationError`, modelled as a raise in the diagram script.

**Done when** your prediction says one load across two reads for the lazy form, and a thrown error — as a stated rule — for the early read of the unassigned form.

## The type system
<!-- bite: 009fe2cf-26db-4a97-acbb-166a356128c9 -->

```dart
dynamic x = 'anything';      // ALL type checking disabled. Avoid
Object? y = 'anything';      // any value, but you must check before using
var z = 'inferred';          // String, inferred
```

**`dynamic` turns off the type system** — errors move to runtime. **`Object?` is almost always what you actually want**: it accepts anything and still forces you to narrow before use.

**Common Dart types:** `int`, `double`, `num`, `String`, `bool`, `List<T>`, `Set<T>`, `Map<K,V>`, `Iterable<T>`, `Record`.

**Note `int` and `double` are distinct** and `num` is their supertype — unlike JavaScript, division always produces a `double`, and `~/` is integer division. On the modelled numbers: $7 / 2 = 3.5$ as a `double`, and $7$ `~/` $2 = 3$ as an `int`; $8 / 2 = 4.0$ against $8$ `~/` $2 = 4$.

## Records and patterns (Dart 3)
<!-- bite: 4387de5b-3dbd-44dd-aa47-85c098f06f01 -->

```dart
(String, int) pair = ('Ada', 36);
({String name, int age}) named = (name: 'Ada', age: 36);

final (name, age) = pair;              // destructuring
print(named.name);
```

**Records give you multiple return values without declaring a class:**

```dart
(int sum, int count) analyse(List<int> xs) => (xs.reduce((a,b) => a+b), xs.length);
```

## Records and patterns: `switch` as an expression
<!-- bite: 505ff2fb-a3f1-4907-94e4-cfb1c6149a81 -->

This fragment leans on `Success` and `Failure` types defined in the sealed section below, so it is a fragment:

```dart
final result = switch (response) {
  Success(:final data) => 'Got ${data.length}',
  Failure(:final message) => 'Error: $message',
};
```

**`switch` as an expression, with destructuring** — and with sealed classes, it's exhaustive.

## Sealed classes
<!-- bite: b99948b0-30b4-475a-b24d-32b6631c4057 -->

```dart
sealed class UiState {}
class Loading extends UiState {}
class Success extends UiState { final List<Item> items; Success(this.items); }
class Failure extends UiState { final String message; Failure(this.message); }

final text = switch (state) {           // EXHAUSTIVE — no default needed
  Loading()          => 'Loading…',
  Success(:final items) => '${items.length} items',
  Failure(:final message) => message,
};
```

**Add a subclass and every non-exhaustive `switch` fails to compile.** Same payoff as Kotlin's sealed and Swift's enums → [[mobile/05-state-and-architecture|state modelling]].

**`freezed`** is the package that generates this plus `copyWith`, `==` and `hashCode` — **near-universal in real Flutter codebases**, because writing it by hand is tedious. That package shape is a labelled fragment here; generating anything with it is later work.

## Step 4: render every sealed case
<!-- bite: 946c2a86-63a3-4231-8139-bcb6400a8e48 -->

Write the sealed snippet as a whole programme — `Item` is defined here so the snippet stands alone. Predict all three lines before running it:

```dart
class Item { final String label; const Item(this.label); }

sealed class UiState {}
class Loading extends UiState {}
class Success extends UiState { final List<Item> items; Success(this.items); }
class Failure extends UiState { final String message; Failure(this.message); }

String render(UiState state) => switch (state) {
  Loading() => 'Loading…',
  Success(:final items) => '${items.length} items',
  Failure(:final message) => message,
};
```

## Step 4, continued: call `render` on the three states
<!-- bite: 180c59fb-adc5-4384-ae02-3a836879df22 -->

Add this `main` to the same file, having predicted all three lines first:

```dart
void main() {
  print(render(Loading()));
  print(render(Success([Item('Jollof'), Item('Beans')])));
  print(render(Failure('No connection')));
}
```

**Done when** the lines should print `Loading…`, then `2 items` — the destructured list's length read into the interpolation — then `No connection`, and deleting the `Failure` branch on your own copy is understood as a compile error waiting for an exhaustive `switch`, not a runtime path.

## Key insight
<!-- bite: 4e03d816-b4f2-4a2c-9b66-8a7b0a5bdc10 -->

**Dart's null safety is sound, with no escape hatch equivalent to Kotlin's platform types** — so the guarantee actually holds end to end, and the compiler can optimise on it. **Dart 3's records, patterns and sealed classes closed the gap** with Kotlin and Swift on data modelling; the remaining weakness is that you need `freezed` and a build step to get what those languages generate at compile time.

## Worked example 1: the toolkit on a missing value
<!-- bite: 36616dda-ee1b-4649-b80f-6f482d36e883 -->

Run `maybe = null` through each tool, one operation per line:

1. **Null-aware access.** `maybe?.length` — the receiver is null, so the access returns null. Nothing is dereferenced.
2. **Null-coalescing.** `maybe ?? 'default'` — the left side is null, so the right side supplies `default`.
3. **Bang assertion.** `maybe!.length` — the assertion claims non-null, the claim is false, and the stated outcome is a throw.
4. **Promoted local, for contrast.** With `present = 'Ada'` checked and copied to a local, the modelled state is `String` and the length should return $3$.

**Answer:** null passed quietly through steps 1–2, stopped loudly in step 3, and never needed an assertion in step 4.

## Worked example 2: records, named and counted
<!-- bite: 5718823d-8e87-4cbe-a887-a4ea32cfa88d -->

Trace the records section on concrete values, one operation per line:

1. **Positional record.** `('Ada', 36)` — first field `'Ada'`, second field $36$.
2. **Named record.** `(name: 'Ada', age: 36)` — read back as `named.name` giving `'Ada'` and `named.age` giving $36$.
3. **Destructuring.** `final (name, age) = pair` — `name` takes `'Ada'`, `age` takes $36$, in declaration order.
4. **Multiple return.** `analyse([1, 2, 3])` — the reduce adds them: $1 + 2 = 3$, then $3 + 3 = 6$; the length is $3$. The record should be `(6, 3)`.
5. **A second case.** `analyse([10, 20])` — $10 + 20 = 30$, length $2$: the record should be `(30, 2)`.

**Answer:** `(6, 3)` and `(30, 2)` — a sum and a count carried out together, with no class declared.

## Worked example 3: rendering UiState, case by case
<!-- bite: 018536c0-360c-457f-bb93-456ebd01beb4 -->

Trace `render` from Step 4 on each of the three cases, plus one fresh size:

1. **`Loading`.** The object case matches first and returns `Loading…` — no data to read.
2. **`Success` with two items.** The pattern destructures `items`, the interpolation reads its length as $2$, and the text is `2 items`.
3. **`Success` with four items.** The same branch, a fresh length: $4$ items gives `4 items`.
4. **`Failure('No connection')`.** The pattern destructures `message` and returns it: `No connection`.
5. **A fourth case added.** The handled set `{Loading, Success, Failure}` is one short of the sealed family, so the `switch` is not exhaustive — a compile error, by the stated rule.

**Answer:** `Loading…`, `2 items`, `4 items`, `No connection` — and every case handled, or the compiler refuses the switch.

## The Dart in this lesson
<!-- bite: 5875f32a-69eb-48a5-8ccb-b05ff6c79e29 -->

1. **Nullable types**: `String` can never hold null; `String?` may. Dereferencing the second unchecked is a compile error, and `String`'s guarantee is sound — total at runtime, with no platform-type hole.
2. **Handling null**: `?.` passes null through quietly, `??` supplies a default or a decision on the same line, and `!` asserts non-null and throws if wrong.
3. **Promotion**: a local narrows to `String` after a null check, a `return`, a `throw` or an assertion; a field of another object does not, because another reference could mutate it — copy the field to a local `final` first.

## The Dart in this lesson: `late`, types and data modelling
<!-- bite: 3e3a14b0-516c-4e91-975a-d24544f3fc84 -->

4. **`late`**: a runtime promise instead of a compile-time one. `late final` with an initialiser computes lazily, once; reading before assignment throws `LateInitializationError`.
5. **The wider type system**: `dynamic` disables checking and moves errors to runtime, while `Object?` accepts anything and still forces narrowing; `int` and `double` are distinct under `num`, division always yields a `double`, and `~/` is integer division.
6. **Records, patterns and sealed classes**: records carry multiple returns and destructuring without a class; a sealed family makes `switch` expressions exhaustive, so a new case breaks every unhandled switch at compile time.

## Common pitfalls and traps
<!-- bite: 1bd15cf6-1206-47b1-8814-c8748d5d786f -->

1. **Dereferencing a nullable type unchecked.** `maybe.length` is a compile error for a reason: handle the null case with `?.`, `??`, a promotion, or a restructure first.
2. **Sprinkling `!` to make the compiler stop talking.** Every bang assertion is an unjustified claim until proved otherwise, and a false one throws with no explanation. Prefer `??` with a sensible default, or a restructure so the value cannot be null.
3. **Waiting for promotion on someone else's field.** A field of another object is never promoted after a check, because another reference may change it between check and use. Copy it into a local `final` and check the copy.
4. **Reaching for `late` to silence the compiler.** `late` trades a compile-time promise for an initialisation-order promise. It fits genuinely assigned-before-use cases such as dependency injection, not values that are simply allowed to be missing — those belong in a nullable type.
5. **Choosing `dynamic` where `Object?` was wanted.** `dynamic` switches the type system off and moves the error to runtime; `Object?` accepts the same values and still makes you narrow before use, which is almost always the tool actually wanted.

## Check your understanding
<!-- bite: 37dee6e4-dd9c-4507-a723-cd974f913e92 -->

Try each one before you open the answer.

1. <!-- q: mcq id="65837f1d" -->
   `String name = 'Ada';`, then `name = null;`. What does the compiler do?

   - [x] Refuses it — a compile error, because `String` can never be null
   - [ ] Accepts it and throws at runtime
   - [ ] Converts `name` to `String?` automatically

   <details><summary>Answer</summary>

   A compile error. `String` and `String?` are different types, and the non-null type never holds null — that refusal, holding totally at runtime, is what sound means.

   </details>

2. <!-- q: exact id="adaa3697" answer="3" -->
   `String? present = 'Ada';`. What should `present?.length` return?

   <details><summary>Answer</summary>

   $3$ — the null-aware access on a present value reads its length; only a null receiver passes null through.

   </details>

3. <!-- q: gap id="95825aff" answers="null-coalescing|null coalescing" -->
   The ___ operator supplies a right-hand value when the left side is null: `maybe ?? 'default'`.

   <details><summary>Answer</summary>

   Null-coalescing (`??`). It decides on the same line as the missing value instead of leaving the decision to a later check.

   </details>

4. <!-- q: mcq id="41164351" -->
   Why is `u.name` not promoted after `if (u.name != null)`?

   - [ ] Promotion only works on strings
   - [x] Another reference could mutate the field between the check and the use, so copy it into a local `final` first
   - [ ] The field has no declared type

   <details><summary>Answer</summary>

   The check proves a moment, not a duration, for a value another reference can rewrite. A local `final` copy is the value the compiler can trust for the whole block.

   </details>

5. <!-- q: open id="eb228ffc" -->
   Why is `Object?` almost always a better default than `dynamic` for a value of unknown type?

   <details><summary>Answer</summary>

   Model answer: `dynamic` turns the type system off, so misuse surfaces as a runtime error. `Object?` accepts any value, including null, so the declaration is honest about what may arrive — and it still forces you to narrow the value before using it, keeping the compiler in the loop.

   </details>

6. <!-- q: exact id="c68bf034" answer="3" -->
   `analyse([1, 2, 3])` returns `(xs.reduce((a, b) => a + b), xs.length)`. What should the `count` field be?

   <details><summary>Answer</summary>

   $3$ — the list holds three elements, and the record's second field is its length. The matching `sum` field should be $6$.

   </details>

## Check your understanding: worked problems
<!-- bite: fa4e4a5a-6df6-43f1-ae4a-da61a3db4861 -->

1. <!-- q: exact id="ce0b8b5a" answer="4" -->
   `String? present = 'Kemi';`. What should `present?.length` return?

   <details><summary>Answer</summary>

   $4$ — a four-letter name through the null-aware access, modelled length for `"Kemi"`.

   </details>

2. <!-- q: exact id="7c019092" answer="4 items" -->
   `Success` carries a list of $4$ items, rendered by `'${items.length} items'`. What should the text be?

   <details><summary>Answer</summary>

   `4 items` — the destructured `items` length, $4$, read into the interpolation.

   </details>

3. <!-- q: exact id="7ca656c7" answer="30" -->
   `analyse([10, 20])` returns `(xs.reduce((a, b) => a + b), xs.length)`. What should the `sum` field be?

   <details><summary>Answer</summary>

   $30$ — $10 + 20 = 30$, in one addition, with the count field alongside it at $2$.

   </details>

4. <!-- q: open id="3957cc31" -->
   A sealed family gains a fourth subclass, and a `switch` expression over it still has only the original three branches and no default. Predict, as a language rule, what happens and what the fix is worth.

   <details><summary>Answer</summary>

   Model answer: the switch is no longer exhaustive, so it fails to compile — the compiler hands you the list of places to update. That failure is the payoff: the new case cannot slip through a `switch` that silently produces a wrong or missing value, the way an unhandled case can slip past review instead.

   </details>

## Practice — independent task
<!-- bite: 1bdd212e-3f56-455f-99f9-74e6e4a33962 -->

1. Extend the maybe programme with a present value of your own name. Predict the null-aware, coalescing and promoted-local outcomes for both the missing and the present value before running, then compare.
2. Extend the sealed programme with a success list of a size you choose, predict its rendered line, and write down which branch a fourth case would leave unhandled.

**Done when** both predictions match what the programmes should print — null passing through `?.` and yielding its default only on the missing arm, the rendered count following your list — and you can say, for one field of another object, why its check earns no promotion.

## Tradeoffs, limits and extensions
<!-- bite: 4763d26e-508c-4b6d-9ce1-54aeb6589f78 -->

Soundness is bought by there being no Java boundary to cross: within Dart, a `String` is never null at runtime, and the hole that remains in the neighbours' story does not exist here — that contrast is stated as a language rule and linked to the Kotlin lesson rather than re-derived. Promotion's limit is the mirror of that guarantee: it stops at fields other references can rewrite, which is why the copy-to-a-local idiom carries the load. `late` trades the compile-time promise for an initialisation-order promise, and `dynamic` remains the standing escape hatch that moves errors to runtime. Records and sealed classes close the data-modelling gap with Kotlin and Swift, except that `freezed` plus a build step is still needed for generated equality and copying.

## Before moving on
<!-- bite: b33d1290-7cb2-49a7-a468-c257715cbf1d -->

The maybe programme now passes null safely, narrows honestly on a local copy, and renders all three of its sealed cases. What is still missing is the shape of the values themselves: how a user type is declared and constructed, how behaviour is composed onto it, and how the collections holding those values actually evaluate.

**Next:** [[languages/10-dart/03-classes-and-collections|03 — Classes and Collections]]. Constructors including named, redirecting and factory shapes, mixins and implicit interfaces, lazy iterables that need materialising, and control flow inside collection literals.

## Related
<!-- bite: 2d162995-0fbf-4f07-82aa-08f70df9e053 -->
- [[languages/10-dart/03-classes-and-collections|classes and collections]]
- [[languages/09-kotlin/02-null-safety|Kotlin's null safety]] — the comparison, including the hole Dart doesn't have
- [[mobile/frameworks/flutter/index|Flutter]]

## About this lesson
<!-- bite: cae3d487-57f6-4b95-9e1f-100533d0be02 -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so the maybe programme and the sealed programme above are what they should print, modelled in `scripts/diagrams/dart_course.py` (the length of `"Ada"` is $3$; a null-aware access on null returns null and coalescing then supplies `'default'`; a local narrows in the model while a field of another object does not until copied; a lazy `late final` loader runs once across two reads; $7 / 2 = 3.5$ against $7$ `~/` $2 = 3$; `analyse([1, 2, 3])` returns $(6, 3)$; three sealed cases render `Loading…`, `2 items` and `No connection`, with a four-item variant at `4 items`) — asserted there before drawing, not observed Dart behaviour, and the promotion states are labelled modelled. Promotion refusals, the bang outcome on null and sealed exhaustiveness failures are stated as language rules. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]–[[languages/10-dart/03-classes-and-collections|lesson 03]]'s risks, ahead of any `freezed` generation check.
- **Level:** Beginner → Intermediate. Part of [[languages/10-dart/index|the Dart subject]]: sound null safety, and what "sound" actually buys. This subject stays deliberately shorter because Dart holds few surprises for anyone who knows Java, C#, Kotlin, Swift or TypeScript, and the Flutter and mobile framework material lives in the mobile track — Flutter depth here stays bounded to the snippets above.
- **Sources:** the Dart subject's pre-conversion lesson 02 notes and subject page (reference, Aug 2026).
