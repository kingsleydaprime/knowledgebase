---
id: 53de66b4-99f3-4449-a492-7ad7c17f0a18
---

# Null Safety

**Null safety is Kotlin's type-system rule that a value must be declared nullable if it may be missing, so the compiler can force every use to handle the missing case.**

## Before you start
<!-- bite: 5236c696-0dbd-4863-a2b6-8344f2f271a3 -->

You should already be able to read the greet and User snippets from [[languages/09-kotlin/01-installing-and-setting-up-kotlin|01 — Installing and Setting Up Kotlin]], and say what `val`, a string template and `copy` do there. Comparing with Java helps, because the Java habit this lesson replaces — any reference may silently be missing — is the one to unlearn.

After this lesson you will be able to:

1. Distinguish a non-null type from a nullable type, and predict which assignments and dereferences the compiler refuses.
2. Trace a safe call, an Elvis default, a smart cast after a null check, and a `let` body, one step at a time.
3. Say why `!!` needs justification, and what `requireNotNull` gives you instead.
4. Name the platform-type hole at the Java boundary, and the three distinct shapes of a nullable collection.

Every trace here is modelled in Python beside the rule it illustrates — the narrowing states are labelled modelled, and the Kotlin snippets are written-not-run (see "About this lesson").

## What null safety is
<!-- bite: f4b3d3ad-2430-4340-ade5-c67a47be217c -->

But what actually happens when code uses a value that is not there? In Java the answer is a crash at the use site, often far from where the missing value began, and it is one of the most common bugs in that world. Kotlin moves the question to the declaration: say whether missing is allowed, and the compiler holds every later use to that answer. Within pure Kotlin code the guarantee is genuine. Where Java code crosses the border, a hole remains — that hole gets its own section below.

## Think of it like this
<!-- bite: 96b8d1de-5745-4498-a38e-08135836c30b -->

Think of filling in a paper form at a clinic. Some boxes are marked must-fill-in: the clerk hands the form straight back if one is blank. Others are marked may-leave-blank: an empty box is allowed, but nobody may pretend the empty box contains writing. Kotlin types put exactly those two markings on every value, and the compiler is the clerk who checks before the form is ever handed in.

**Where the analogy stops working.** A clerk checks one form once. The compiler re-checks every path on every build, and two things no form captures still bite: another thread can change a shared `var` between your check and your use, and a Java form arrives with its markings blank — the platform-type hole below.

## Where we stopped
<!-- bite: 1ccfae24-7de8-4371-9993-7dd3ad38d37a -->

`kotlin-course/` holds [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]'s `hello.kt` and `user.kt`. This lesson's snippets are new files saved beside them and run the same way. This lesson adds standalone snippets of its own — the maybe snippet, the user and address chain, the repository `find` fragments, and the Java-boundary fragment — each either a whole programme with a `main`, or labelled a fragment where it leans on types defined elsewhere. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/kotlin_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: 791aaedd-cf7f-4f44-a8fd-6f3579dd69ab -->

1. **Non-null type**: A type like `String` whose values can never be null. Assigning null to it is a compile error, not a warning.
2. **Nullable type**: A type written with a question mark, like `String?`, whose values may be null. The compiler will not let you dereference one without handling the null case.
3. **Safe call `?.`**: A call that returns null instead of throwing when the receiver is null. `maybe?.length` is null when `maybe` is null.
4. **Elvis operator `?:`**: The operator that supplies a right-hand value when the left-hand value is null: `maybe?.length ?: 0`.

## Terms used in this lesson: assertions and boundaries
<!-- bite: 1ad147db-17f3-4f94-913c-8d92668916a5 -->

5. **Smart cast**: The compiler narrowing a nullable type to its non-null form after a null check it can trust — typically on a local `val`. Inside the check, the value is usable as `String`.
6. **Not-null assertion `!!`**: An operator that says "I guarantee this isn't null" and throws a NullPointerException if the guarantee is wrong. Deliberately ugly, because every use is a claim.
7. **Platform type**: A Java type Kotlin cannot classify, written `String!`. Kotlin admits it does not know whether null is allowed, so dereferences compile and may crash.
8. **`lateinit` and `lazy`**: `lateinit var` declares a property initialised after construction, throwing UninitializedPropertyAccessException if read too early. `by lazy` instead computes a `val` once, on first access, thread-safe by default.

## Nullability is in the type system
<!-- bite: f6d34366-d077-4e50-9bfe-c7d4e52fea84 -->

```kotlin
var name: String  = "Ada"     // can NEVER be null
var maybe: String? = null     // nullable

name = null                   // ❌ compile error
maybe.length                  // ❌ compile error — must handle null first
```

**`String` and `String?` are different types.** The compiler will not let you dereference the nullable one without handling the null case — which eliminates NullPointerException as a category in pure Kotlin code.

**Same idea as [[languages/08-swift/02-values-references-and-optionals|Swift's optionals]]**, arrived at independently, and it's now the consensus design for new languages.

## Step 1: predict the safe call and the Elvis default
<!-- bite: 7f9b68ff-088a-4979-9fb4-78b0d346b33e -->

Write the maybe snippet as a whole programme. Predict all three lines before compiling — the first value is missing, the second is present, the third decides its default on the spot:

```kotlin
fun main() {
    var maybe: String? = null
    var present: String? = "Ada"
    println(maybe?.length)
    println(present?.length)
    println(maybe?.length ?: 0)
}
```

**Done when** your prediction reads `null`, then $3$, then $0$ — the safe call passing null through, the present value giving its length, and Elvis supplying $0$ only where the left side was null — and the programme should print exactly those three lines.

## Handling null
<!-- bite: 0c567e82-754e-415a-b3d8-6742daefca02 -->

```kotlin
// 1. Safe call — returns null instead of throwing
val len: Int? = maybe?.length

// 2. Chained
val city = user?.address?.city
```

A null link short-circuits the rest of a chain: with no address, the city expression is null, and no dereference is attempted. The result type stays nullable, so the next use still has to decide what null means.

## Handling null: Elvis, early return, early throw
<!-- bite: d807f901-d46a-40f2-a0da-d555741cb4d4 -->

Elvis supplies a default, or decides the exit right there — a fragment leaning on the repository snippet, so it is labelled a fragment:

```kotlin
val len = maybe?.length ?: 0
val user = repo.find(id) ?: return null
val user = repo.find(id) ?: throw NotFoundException()
```

The decision lives on the same line as the missing value, instead of hiding in a later check nobody connects back to it.

## Handling null: smart casts, and copying to a local `val`
<!-- bite: 0d1eeb32-82ae-4092-b8c0-73e7a0b0e7ee -->

```kotlin
if (maybe != null) {
    println(maybe.length)     // no ?. needed — the compiler KNOWS
}
```

**Smart casts are the pleasant part** — after a null check, the compiler narrows the type automatically, so you don't repeat `?.` everywhere. Modelled as type states: `String?` before the check, `String` inside it, on a variable the compiler can trust.

**Smart casts don't work on `var` properties of other classes**, because another thread could change them between the check and the use. **Copy into a local `val` first** — that's the standard workaround, and the reason for it is worth understanding.

## Handling null: `let` for do-this-only-if-not-null
<!-- bite: 2ef6a5a4-90d2-4995-b569-7534ef6d50df -->

```kotlin
maybe?.let { println(it.length) }
```

Inside the `let` body, `it` is the value already known non-null — the safe call on the outside does the checking, so the body never runs for a missing value. Counted in the model: a null receiver runs the body $0$ times; `"Ada"` runs it once and reads length $3$.

## `!!` — the operator to justify
<!-- bite: ce3e1378-8124-448e-8ab3-d5b2d56cfa6e -->

**`!!` says "I guarantee this isn't null" and throws NPE if you're wrong.** It's deliberately ugly.

**Legitimate uses are rare.** Almost every `!!` in real code should be a `?:` with a sensible default, a `requireNotNull` with a message, or a restructure so the value can't be null in the first place.

```kotlin
val user = requireNotNull(repo.find(id)) { "No user for $id" }   // better than !!
```

**A `!!` that throws gives you a stack trace and no explanation.** `requireNotNull` gives you the same trace plus the reason.

## Seeing the narrowing states
<!-- bite: 5738e4ef-ad28-469d-b012-3e0e2b008534 -->

The type-state picture for the toolkit above: one nullable declaration, four different fates for its uses. The narrowing arrows are the modelled smart-cast rule, labelled modelled in the diagram script:

![Null safety narrowing traced: a nullable String question declaration feeds a safe call that yields a nullable length and an Elvis supplying 0, a local val copy narrowed to String after a null check, a var property of another class that is not narrowed, and a double-exclamation assertion that raises on null as a stated rule](images/kt-null-narrowing.svg)

## The hole: platform types
<!-- bite: 483c96af-c508-4b29-b1bb-060c7e2e0bab -->

**Kotlin cannot know whether Java code returns null.** So Java types become **platform types**, written `String!`:

```kotlin
val s = javaObject.getName()      // String! — Kotlin doesn't know
s.length                          // compiles. May NPE at runtime.
```

**This is where NPEs still come from in Kotlin**, and it's most of Android's older framework surface. In the code above the second line compiles — that compiling is the modelled rule; what a missing value then does at runtime is the stated outcome, not an observation from this machine.

## The hole: what to do at the boundary
<!-- bite: a58a3709-98cf-4e41-8225-5f6bd6ef65b9 -->

**What to do:**

- **Declare the type explicitly at the boundary** — `val s: String? = javaObject.getName()` forces you to handle it
- **Annotate your Java** with `@Nullable`/`@NonNull` — Kotlin respects these and the platform type disappears
- **Treat every Java boundary as suspect**

Declaring the type explicitly is the whole move: the value has not changed, but now the compiler's null handling applies to it downstream.

## `lateinit`
<!-- bite: 097a1804-6db9-4852-81c5-f5a8378948de -->

For properties genuinely initialised after construction — dependency injection, Android's `onCreate`:

```kotlin
lateinit var repository: Repository

if (::repository.isInitialized) { }      // check, if you must
```

**Throws `UninitializedPropertyAccessException` if read too early** — a clearer error than an NPE, at least. **Only for `var`, only for non-null non-primitives.**

## `lateinit`: prefer `by lazy` where you can
<!-- bite: 882cd35d-e993-43cc-bb83-1c03c0d7243d -->

```kotlin
val expensive: Config by lazy { loadConfig() }    // computed once, on first access
```

`lazy` is thread-safe by default and needs no initialisation ceremony. Modelled as a load counter: two reads of the lazy value run the loader $1$ time, not $2$.

## Nullable collections
<!-- bite: a635707a-9375-4006-9269-ed79912164b5 -->

Three distinct things, and mixing them up is common:

```kotlin
List<String>?     // the list may be null
List<String?>     // the list holds nullable strings
List<String?>?    // both
```

```kotlin
val clean: List<String> = maybeNulls.filterNotNull()
```

`filterNotNull()` turns the middle shape into the safe one: every remaining element is non-null, so the result type can say so.

## Step 2: count what `filterNotNull` keeps
<!-- bite: bd8fca63-3821-40b4-97ea-b7dea38f0ce6 -->

Write the collections snippet and predict the size before running:

```kotlin
fun main() {
    val maybeNulls: List<String?> = listOf("Ada", null, "Bayo")
    val clean: List<String> = maybeNulls.filterNotNull()
    println(clean.size)
    println(clean)
}
```

**Done when** the size line should print $2$ — three elements in, one null dropped — and the list line should show the two kept names, with the declared element type explaining why no null handling is needed afterwards.

## Key insight
<!-- bite: 5cb3e993-67ea-4ffd-a3cb-70856532301e -->

**Kotlin didn't remove null — it moved it into the type system so the compiler can check it.** The guarantee is genuine and holds completely within Kotlin, and **it stops at the Java boundary**, where platform types silently reintroduce the risk. So the discipline that remains is: annotate your Java, declare types explicitly at boundaries, and treat `!!` as something you have to justify.

## Worked example 1: narrowing a local, step by step
<!-- bite: ca168b46-bd10-4f2c-b298-384f7d25809d -->

Modelled type states for a local `val` copy of `"Ada"`, one state change per line:

1. **Declaration.** `val local: String? = "Ada"` — the state is `String?`: null is still possible as far as the compiler knows.
2. **Check.** `if (local != null)` succeeds for this value — modelled as the guard passing.
3. **Narrowed.** Inside the block the state is `String`, so `local.length` needs no safe call and should return $3$.
4. **Contrast.** The same check on a `var` property of another class leaves the state at `String?` — modelled as not narrowed, because another thread owns the value between check and use.

**Answer:** the copy earns the narrowing; the other class's `var` never does.

## Worked example 2: the toolkit on a missing value
<!-- bite: 799f1108-5834-4a6b-942a-37e53b237eb3 -->

Run `maybe = null` through each tool, one operation per line:

1. **Safe call.** `maybe?.length` — the receiver is null, so the call returns null. Nothing is dereferenced.
2. **Elvis.** `maybe?.length ?: 0` — the left side is null, so the right side supplies $0$.
3. **`let`.** `maybe?.let { ... }` — the safe call short-circuits, so the body runs $0$ times.
4. **`!!`.** `maybe!!.length` — the assertion claims non-null, the claim is false, and the stated outcome is a NullPointerException.
5. **`requireNotNull`.** `requireNotNull(maybe) { "No user for 42" }` — the same stop, but carrying the message $42$'s caller wrote.

**Answer:** null passed quietly through steps 1–3, and stopped loudly — with a reason in step 5, without one in step 4.

## Worked example 3: crossing the Java boundary
<!-- bite: 2ee245f0-04d9-4274-8c90-da59278a31d6 -->

A Java method returns null in the model. Two declarations of the same return value, traced separately:

1. **Explicit nullable.** `val s: String? = javaObject.getName()` — the state is `String?`, so `s?.length` is required and should return null through the safe call.
2. **Platform type.** `val s = javaObject.getName()` — the state is `String!`, so `s.length` compiles in the model: Kotlin does not know, and does not ask.
3. **Stated runtime outcome.** On the platform-type line a missing value reaches `.length` unchecked, where the explicit one was handled. That runtime step is the language rule as stated, labelled `[reference]` beyond the modelled trace.

**Answer:** same Java return, two different compile-time worlds — the declaration at the boundary decides which one you are in.

## The Kotlin in this lesson
<!-- bite: 67caed6b-4705-4135-8392-4f943b34c319 -->

1. **Nullable types**: `String` can never hold null; `String?` may. Assigning null to the first and dereferencing the second unchecked are both compile errors.
2. **Safe calls**: `maybe?.length` and chains like `user?.address?.city` return null on a null link instead of throwing.
3. **Elvis**: `?:` supplies a default, an early return, or a thrown error on the same line as the missing value.
4. **Smart casts**: a local `val` narrows to non-null inside its null check; a `var` property of another class does not, so copy it to a local first.
5. **`!!` versus `requireNotNull`**: the assertion throws with no explanation; `requireNotNull(value) { message }` throws carrying yours.
6. **Boundaries and collections**: platform types `String!` are the Java hole; `lateinit` and `by lazy` cover late initialisation; `List<String>?`, `List<String?>` and `filterNotNull()` keep three collection shapes distinct.

## Common pitfalls and traps
<!-- bite: 54831362-e1c7-4940-af85-fad2eea1d246 -->

1. **Dereferencing a nullable type unchecked.** `maybe.length` is a compile error for a reason: handle the null case with a safe call, Elvis, a smart cast or a `let` first.
2. **Sprinkling `!!` to make the compiler stop talking.** Every `!!` is an unjustified claim until proved otherwise; the trace it throws carries no reason. Prefer `?:`, `requireNotNull` with a message, or a restructure.
3. **Waiting for a smart cast on someone else's `var`.** A `var` property of another class is never narrowed after a check, because another thread may change it. Copy it into a local `val` and check the copy.
4. **Trusting the Java boundary.** A platform type `String!` compiles a dereference Kotlin cannot vouch for. Declare the boundary type explicitly, or annotate the Java with `@Nullable`/`@NonNull`.
5. **Reading `lateinit` as lazy.** `lateinit var` is a promise somebody else must keep before first read, and reading early throws. Where a `val` computed on first access will do, `by lazy` keeps the promise inside the type.

## Check your understanding
<!-- bite: b2b22460-9463-4125-9e7e-64803490216c -->

Try each one before you open the answer.

1. <!-- q: mcq id="6aca4bd4" -->
   `var name: String = "Ada"`, then `name = null`. What does the compiler do?

   - [x] Refuses it — a compile error, because `String` can never be null
   - [ ] Accepts it and throws at runtime
   - [ ] Converts `name` to `String?` automatically

   <details><summary>Answer</summary>

   A compile error. `String` and `String?` are different types, and the non-null type never holds null — that refusal is the guarantee working.

   </details>

2. <!-- q: exact id="5ec07209" answer="3" -->
   `val present: String? = "Ada"`. What should `present?.length` return?

   <details><summary>Answer</summary>

   $3$ — the safe call on a present value reads its length; only a null receiver passes null through.

   </details>

3. <!-- q: gap id="f5d879b7" answers="Elvis" -->
   The ___ operator supplies a default, an early return or a throw when the left side is null: `value ?: fallback`.

   <details><summary>Answer</summary>

   Elvis (`?:`). It decides on the same line as the missing value, instead of leaving the decision to a later check.

   </details>

4. <!-- q: mcq id="3eeba428" -->
   Why does a smart cast not apply to a `var` property of another class after a null check?

   - [ ] Smart casts only work on strings
   - [x] Another thread could change the property between the check and the use, so copy it into a local `val` first
   - [ ] The property has no declared type

   <details><summary>Answer</summary>

   The check proves a moment, not a duration, for a value others can rewrite. A local `val` copy is the value the compiler can trust for the whole block.

   </details>

5. <!-- q: open id="92447efe" -->
   Why is `requireNotNull(repo.find(id)) { "No user for $id" }` better than `repo.find(id)!!` when the value is missing?

   <details><summary>Answer</summary>

   Model answer: both stop the programme, but `!!` throws a bare NullPointerException with a stack trace and no explanation. `requireNotNull` throws carrying the caller's message — the id that missed — so the failure says why it happened. Almost every `!!` should become a `?:`, a `requireNotNull`, or a restructure.

   </details>

6. <!-- q: exact id="f0637387" answer="2" -->
   `listOf("Ada", null, "Kemi", null)` with type `List<String?>` goes through `filterNotNull()`. How many elements are kept?

   <details><summary>Answer</summary>

   $2$ kept — `"Ada"` and `"Kemi"`. The two null elements drop out, and the result type `List<String>` says none remain.

   </details>

## Check your understanding: worked problems
<!-- bite: a2715620-c890-4909-880b-4aaca70452fe -->

1. <!-- q: exact id="4bf9399f" answer="4" -->
   `val present: String? = "Kemi"`. What should `present?.length` return?

   <details><summary>Answer</summary>

   $4$ — a four-letter name through the safe call, modelled length for `"Kemi"`.

   </details>

2. <!-- q: exact id="4b5ff084" answer="4" -->
   `maybe` is null, and the expression is `maybe?.length ?: 0` but with the present value `"Bayo"` on the left instead. What should it return?

   <details><summary>Answer</summary>

   $4$ — the left side is present, so Elvis never takes the $0$; the length of `"Bayo"` is the result.

   </details>

3. <!-- q: exact id="9bc12f20" answer="null" -->
   `user?.address?.city` where `user` is present but `user.address` is null. What should the expression return?

   <details><summary>Answer</summary>

   null — the chain short-circuits at the null address link, and no city is dereferenced.

   </details>

4. <!-- q: open id="7c8938a5" -->
   A Java method returns null. Predict, as language rules, what happens differently under `val s: String? = javaObject.getName()` and under the platform-type declaration `val s = javaObject.getName()`, each followed by a length read.

   <details><summary>Answer</summary>

   Model answer: declared `String?`, the plain dereference is a compile error and the safe call returns null quietly. As a platform type `String!`, the dereference compiles because Kotlin does not know — and on a missing value the stated runtime outcome is a NullPointerException. The fix at the boundary is the explicit declaration, or `@Nullable`/`@NonNull` on the Java.

   </details>

## Practice — independent task
<!-- bite: 036d2741-3e9c-40a5-b562-65aafd43a240 -->

1. Extend the maybe snippet with a present value of your own name. Predict the safe-call, Elvis and `let` outcomes for both the missing and the present value before running, then compare.
2. Build a `List<String?>` of your own with a missing element in the middle, predict the `filterNotNull()` size, and run it.

**Done when** both predictions match what the programmes should print — null passing through the safe call and Elvis supplying its default only on the missing arm, the kept-element count after filtering — and you can say, for one `var` property of another class, why its check earns no smart cast.

## Tradeoffs, limits and extensions
<!-- bite: 5e68e5d5-f7e1-4915-a7f0-d30e25b3771e -->

The guarantee is bought inside Kotlin and stops at its border: platform types, unannotated Java and the framework surface carry the old risk into otherwise checked code, and the discipline left to the programmer is explicit boundary declarations, Java annotations, and justified assertions. `lateinit` trades a compile-time promise for an initialisation-order promise, which is why `by lazy` is preferred where it fits. Runtime behaviour at the Java boundary beyond the modelled traces — what a platform-type dereference does on a given Android version, for instance — stays `[reference]` here: stated as a language rule in the original notes, not observed on this machine.

## Before moving on
<!-- bite: c8872297-c97f-4901-b42d-e62ae776fa83 -->

The maybe snippet now passes null safely, narrows honestly on a local copy, and counts its kept elements — and every value in it was still declared by hand, one variable at a time. Data that travels as a bundle — a user, a screen state — needs types that carry their fields together and, for states with several shapes, a family the compiler can check exhaustively. That modelling work is next.

**Next:** [[languages/09-kotlin/03-types-and-data-classes|03 — Types, Data Classes and Sealed Hierarchies]]. `data class` and generated equality, sealed hierarchies with exhaustive `when`, value classes, variance and delegation.

## Related
<!-- bite: c3ab47d2-3690-4a14-a145-d7c318b468a8 -->

- [[languages/09-kotlin/03-types-and-data-classes|types and data classes]]
- [[languages/08-swift/02-values-references-and-optionals|Swift's optionals]] — the same idea
- [[languages/01-java/index|Java]] — where the platform types come from

## About this lesson
<!-- bite: ed21b48f-9479-44dd-a7b1-56dae12ef9c3 -->

- **Not run yet:** no Kotlin compiler exists on the authoring machine (one bounded recheck: `which kotlinc kotlin` found nothing; `~/.sdkman/candidates/kotlin/*/bin/kotlinc`, `/opt/kotlin*/bin/kotlinc` and `/usr/share/kotlin/bin/kotlinc` do not exist; nothing was installed or downloaded), so the maybe programme, the `filterNotNull()` programme and every trace above are what they should print or return, modelled in `scripts/diagrams/kotlin_course.py` (the length of `"Ada"` is $3$; a safe call on null returns null and Elvis then supplies $0$; a local `val` narrows in the model while a `var` property of another class does not; a `let` body runs $0$ times on null and once on `"Ada"`; `filterNotNull()` keeps $2$ of the modelled three; a lazy loader runs once across two reads) — asserted there before drawing, not observed Kotlin behaviour, and the narrowing states are labelled modelled. Smart-cast refusals, the `!!` outcome on null and the platform-type runtime step are stated as language rules, not compiler or runtime observations. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]–[[languages/09-kotlin/04-functions-and-idioms|lesson 04]]'s risks, ahead of any Java-boundary fixture.
- **Level:** Beginner → Intermediate. Part of [[languages/09-kotlin/index|Kotlin]]: the feature Kotlin is best known for, and the hole in it. The subject stays deliberately shorter than the Java subject because the Java course covers the shared JVM; this lesson covers what Kotlin adds. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Kotlin subject's pre-conversion lesson 02 notes and subject page (reference, Aug 2026).
