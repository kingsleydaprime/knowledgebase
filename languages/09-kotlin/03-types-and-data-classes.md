---
id: a264bbfb-f12f-4e76-8d51-913b6264fac2
---

# Types, Data Classes and Sealed Hierarchies

**A data class is a Kotlin type made for holding data with generated equality and copying, and a sealed hierarchy is a closed family of types the compiler can check exhaustively.**

## Before you start
<!-- bite: cb50f428-f05f-4913-84c4-b4dbee1c8bee -->

You should already be able to trace a nullable value through a safe call and a smart cast, as [[languages/09-kotlin/02-null-safety|02 — Null Safety]] left the maybe snippet doing. You also met `User` as a preview snippet there and in [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]; here it gets its full treatment.

After this lesson you will be able to:

1. Predict data-class equality, `copy` and destructuring outcomes, including the primary-constructor caveat.
2. Render every case of a sealed hierarchy and say why a missing case is a compile error, not a runtime surprise.
3. Choose between an enum, a sealed type and a value class for a stated job.
4. State the variance substitutions `out` allows and `MutableList` refuses, as language rules.

Every equality, copy and rendering value below is modelled in Python beside the rule it illustrates; the Kotlin snippets are written-not-run (see "About this lesson").

## What data classes and sealed hierarchies are
<!-- bite: 3328396b-e688-4d6c-ae0d-8035582a6643 -->

But what holds a bundle of values together once a programme has more than a loose name, a loose age and a loose city? A screen that is either loading, showing results or showing an error is the shape to keep in mind: one screen, three mutually exclusive states, each carrying different data. A data class describes one such bundle. A sealed hierarchy describes the whole family of bundles a thing can be, with the members listed in one place.

## Think of it like this
<!-- bite: fd6433fd-2eb7-45d2-9a7b-62a4e6cfdb4b -->

Think of a labelled lunchbox with separate compartments for a sandwich, fruit and a drink. A copy of the lunchbox is a new box with the same contents list — swapping the drink changes the new box only. Beside it, think of a vending machine with exactly three buttons fixed to its front: nobody can add a fourth button from outside, so a sign listing what each button dispenses can safely cover every case.

**Where the analogy stops working.** A lunchbox does not compare contents for equality, and a vending machine's buttons are checked by eyes, not by a compiler. The Kotlin versions are stricter: equality is generated from the declared fields only, and a `when` over the sealed family that misses a button fails to compile, everywhere in the codebase at once.

## Where we stopped
<!-- bite: 14aa72ae-f963-4a13-9632-bff7f7cd2b9c -->

The thread so far is by name: the greet snippet and User preview from [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]], the maybe and user snippets from [[languages/09-kotlin/02-null-safety|lesson 02]]. This lesson promotes the User snippet to a full `data class` treatment and adds standalone snippets of its own — the inferred-types snippet, the UiState sealed snippet, the Status enum fragment, and the Box, value-class and delegation fragments. Whole programmes say so and carry a `main`; fragments leaning on types defined elsewhere are labelled. No cumulative project folder is claimed, and nothing here was run on the authoring machine: outputs are what each snippet should print or return, modelled in `scripts/diagrams/kotlin_course.py`.

## Terms used in this lesson
<!-- bite: da3888e6-a9e1-4733-bad9-5a586199292e -->

1. **Data class**: A class declared with `data`, made for holding data. It generates `equals`, `hashCode`, `toString`, `copy` and `componentN` from its primary-constructor properties.
2. **Primary constructor**: The parameter list in the class declaration itself — `User(val id: String, val name: String, val age: Int)`. Only properties declared here take part in the generated members.
3. **Sealed hierarchy**: A class or interface with a known, closed set of subtypes, all declared in one place. The compiler knows every member.
4. **Exhaustive `when`**: A `when` expression over a sealed type that handles every subtype, so no `else` branch is needed — and adding a subtype without handling it is a compile error.

## Terms used in this lesson: wrappers and variance
<!-- bite: 88e1495d-0f9d-41ee-a478-8e44066ed6cf -->

5. **Value class**: A wrapper type that is a distinct type at compile time while costing nothing extra at runtime — just the wrapped value. `UserId` and `OrderId` over one `String` stop each other's values being passed by mistake.
6. **Enum class**: A fixed set of named cases carrying no per-case data — `ACTIVE`, `SUSPENDED`, `CLOSED` — with helpers like `values()` and `valueOf`.
7. **Companion object**: The object inside a class that replaces `static`. It is a real object, so it can implement interfaces, which `static` cannot.
8. **Variance**: Whether a generic type may be substituted for its supertype. `out T` means only produces: a `List<String>` may be passed where a `List<Any>` is expected. `in T` means only consumes.

## Inferred types and string templates
<!-- bite: 21b266c0-703d-45a3-92b9-c4e2d90ffedc -->

Types are written where the reader benefits, and inferred where the value already says them:

```kotlin
val x = 5                    // Int, inferred
val name = "Ada"             // String, inferred
val age = 36                 // Int, inferred
val label = "$name is $age"  // String template → "Ada is 36"
```

Inference fixes each type at compile time — `x` is an `Int` for the whole programme, and assigning it a string later is refused by the same compiler that inferred it. The template builds `"Ada is 36"`, $9$ characters in the model.

## `data class`
<!-- bite: 4f9b2ca2-4530-4d48-bb6d-950e23cb72d8 -->

```kotlin
data class User(val id: String, val name: String, val age: Int)
```

Generates `equals`, `hashCode`, `toString`, `copy` and `componentN`. **Only properties in the primary constructor count** — one declared in the body is excluded from `equals`, which surprises people.

## `data class`: `copy` and destructuring
<!-- bite: 8bbd60fa-7921-4f18-bdbf-5d640c247595 -->

```kotlin
val older = user.copy(age = 37)         // immutable update — the idiom
val (id, name) = user                   // destructuring
```

**`copy` with named arguments is the pattern for state updates**, and it's what makes immutable state ergonomic enough to actually use. Destructuring reads the primary-constructor fields in declaration order through `componentN` — `component1` is the `id`, `component2` the `name` — so a body property is invisible to both `copy` and destructuring as well.

## Step 1: predict equality and the copy before running
<!-- bite: 5781a8fa-ecff-4446-86f0-622caaf94f58 -->

Write the User snippet as a whole programme. Predict all four lines first — the equality line is the one most people get wrong the first time:

```kotlin
data class User(val id: String, val name: String, val age: Int)

fun main() {
    val u = User("1", "Ada", 36)
    val older = u.copy(age = 37)
    println(u == User("1", "Ada", 36))
    println(older.age)
    println(u.age)
    val (id, name, _) = u
    println(name)
}
```

**Done when** your prediction says `true` for the equality — two separately built users with the same primary fields are equal — then $37$ for the copy, $36$ for the original, and `Ada` from destructuring, and the programme should print exactly those four lines.

## Seeing equality and the copy
<!-- bite: e6846ac8-acb6-4526-a159-4b3c773d579e -->

The trace as one picture: equality over the primary fields, one field changed by `copy`, destructuring in order.

![Data class copy and equality traced: a User with id 1, name Ada and age 36 equals another User with the same three fields and the same hash, a copy with age 37 leaves the original at 36, and destructuring reads id 1 and name Ada in declaration order](images/kt-data-copy.svg)

## `sealed` — the important one
<!-- bite: 1ee17c45-6f81-40df-8f2b-613a5e736897 -->

A sealed class or interface has a **known, closed set of subtypes**:

```kotlin
sealed interface UiState {
    data object Loading : UiState
    data class Success(val items: List<Item>) : UiState
    data class Error(val message: String, val retryable: Boolean) : UiState
}
```

Three cases, each carrying different data: nothing, a list of items, or a message with a retry flag.

## `sealed`: exhaustive `when`
<!-- bite: c3c4a22c-d294-488d-b7f6-720d943e3197 -->

```kotlin
val text = when (state) {                    // no `else` needed
    UiState.Loading   -> "Loading…"
    is UiState.Success -> "${state.items.size} items"   // smart cast
    is UiState.Error   -> state.message
}
```

**Exhaustiveness is the point.** Add a case to the sealed interface and **every `when` that doesn't handle it fails to compile.** The compiler hands you the list of places to update.

> **Avoid `else` in a `when` over your own sealed type.** It silences exactly the error you want.

## `sealed`: interface over class, and `data object`
<!-- bite: b2e07816-7dfd-40e3-8c52-7e78a3e08bca -->

**`sealed interface` over `sealed class`** where you can — it allows multiple inheritance and has no constructor.

**`data object`** for cases carrying no data — it gets a sensible `toString` and a single instance. `Loading` carries nothing, so it is an object, not a class with an empty constructor.

**This is the single highest-value pattern in Kotlin application code** → [[mobile/05-state-and-architecture|state modelling]].

## Step 2: render every UiState case
<!-- bite: 81c25484-560b-40ad-80c6-ede164a2249d -->

Start the UiState file — `Item` is defined here so the snippet stands alone — with the sealed definition and the rendering function. Predict what each branch returns before the calls are added:

```kotlin
data class Item(val label: String)

sealed interface UiState {
    data object Loading : UiState
    data class Success(val items: List<Item>) : UiState
    data class Error(val message: String, val retryable: Boolean) : UiState
}

fun render(state: UiState): String = when (state) {
    UiState.Loading -> "Loading…"
    is UiState.Success -> "${state.items.size} items"
    is UiState.Error -> state.message
}
```

## Step 2, continued: call `render` on the three states
<!-- bite: 5f76910e-07d6-4183-9cbb-5f9a784a084a -->

Add this `main` to the same file, having predicted all three lines first:

```kotlin
fun main() {
    println(render(UiState.Loading))
    println(render(UiState.Success(listOf(Item("Jollof"), Item("Beans"), Item("Salad")))))
    println(render(UiState.Error("No connection", true)))
}
```

**Done when** the lines should print `Loading…`, then `3 items` — the template reading the list size off the smart-cast `Success` — then `No connection`, and deleting the `Error` branch on your own copy is understood as a compile error waiting for an exhaustive `when`, not a runtime path.

## `object` and companions
<!-- bite: 37ff5d04-d3f0-480c-bfc5-57f04bafc4e1 -->

```kotlin
object Config { val apiUrl = "..." }          // singleton, thread-safe, lazy

class User {
    companion object {
        fun fromJson(s: String): User = ...    // Kotlin's "static"
    }
}
```

The `fromJson` body is elided in this fragment; the shape is the lesson: a singleton `object`, and a factory living in a companion.

## Companions: Kotlin's replacement for `static`
<!-- bite: d2015e56-9d02-4476-8412-623392045ca9 -->

**There's no `static`.** `companion object` is the replacement, and it's a real object — so it can implement interfaces, which `static` can't. The `object Config` above is the same idea at file scope: one instance, created lazily, thread-safe as stated.

## `value class` — a wrapper with no cost
<!-- bite: 44d98891-c00d-47ad-b861-547bcc3a159d -->

```kotlin
@JvmInline
value class UserId(val value: String)
```

**At runtime it's just a `String`** — no allocation, no boxing. At compile time it's a distinct type:

```kotlin
fun load(id: UserId) { }
load(orderId)     // ❌ compile error, even though both wrap String
```

**This is how you stop passing the wrong ID**, which is a real bug class in any codebase with several string identifiers. **Cheap to adopt, and it catches things.** The runtime cost shape here is the language rule as stated in the notes, labelled `[reference]` beyond the modelled type distinction.

## Enums vs sealed
<!-- bite: 3f8c5613-ec6d-42be-86f7-2dac04b2435a -->

```kotlin
enum class Status { ACTIVE, SUSPENDED, CLOSED }        // fixed set, NO per-case data
```

**Use an enum when the cases carry no data** and you want `values()`, `valueOf` and serialisation. **Use sealed when cases carry different data.** Both are exhaustive in `when`.

## Enums vs sealed: when the server adds a value
<!-- bite: 299d1653-cf68-4799-ac3c-4f1344f6abaa -->

**The same mobile caution as Swift:** a strict enum deserialised from a server **breaks when the server adds a value**, and old app versions live for years. **Add an `UNKNOWN` case and map to it** → [[mobile/08-networking-on-mobile|API compatibility]].

Modelled as a mapping rule: `"ACTIVE"` maps to itself, an unlisted `"PAUSED"` from a newer server maps to `UNKNOWN`, and the old app keeps running instead of failing to decode a case it has never seen.

## Generics and variance
<!-- bite: e32aafd2-3a08-4cc0-9e8b-6a9fbe0e17ef -->

```kotlin
class Box<T>(val item: T)
fun <T : Comparable<T>> max(a: T, b: T): T = if (a > b) a else b

interface Producer<out T> { fun get(): T }      // covariant — produces T
interface Consumer<in T> { fun accept(t: T) }   // contravariant — consumes T
```

**`out` = "only produces", `in` = "only consumes"** — declaration-site variance, which is nicer than Java's wildcards at every use site. **`List<out T>` is why `List<String>` can be passed where `List<Any>` is expected**, and `MutableList` can't. Both substitutions are stated as language rules here, modelled in the diagram script as allowed and refused — not observed compiler runs.

## Generics and variance: reified types
<!-- bite: 85892f64-e4a8-486d-a3a4-b46c3b1f6daa -->

**Reified type parameters** — the escape from JVM erasure:

```kotlin
inline fun <reified T> Gson.parse(json: String): T = fromJson(json, T::class.java)
val user: User = gson.parse(text)      // the type is known at runtime
```

A fragment leaning on a `Gson` type defined elsewhere. **Only works on `inline` functions**, because the type is substituted at the call site — the function must be inlined for its type argument to be known there.

## Delegation
<!-- bite: c2b93b77-6965-4886-a3ce-5c379c65e117 -->

```kotlin
class Repo(private val cache: Cache) : Cache by cache      // delegate the interface

var name: String by Delegates.observable("") { _, old, new -> log(old, new) }
val config: Config by lazy { load() }
```

**`by` implements an interface by forwarding to another object** — composition without writing forwarding methods, which is a real answer to "prefer composition over inheritance." Modelled by call count: one `Repo.get()` through the delegate is one call on the cache, not a wrapper method of your own.

## Key insight
<!-- bite: 2418ee31-b633-4f16-952f-08cc435d0a58 -->

**Sealed hierarchies plus exhaustive `when` are Kotlin's best feature for application code**, because they move "did I handle every case" from a code-review question to a compile error. Combined with `data class` immutability and `value class` type safety, you can encode most of your domain's rules in types the compiler checks.

## Worked example 1: equality, copy and the body caveat
<!-- bite: f4b3e495-849d-49a9-99fa-a13fc49ea45b -->

Modelled over the primary fields `(id, name, age)`, one step per line:

1. **First user.** `User("1", "Ada", 36)` — primary tuple `("1", "Ada", 36)`.
2. **Second user.** `User("1", "Ada", 36)` — the same tuple, so generated `equals` says equal and `hashCode` matches: one slot in a hash set, not two.
3. **Copy.** `copy(age = 37)` — tuple becomes `("1", "Ada", 37)`: not equal to the first, and the first still reads $36$.
4. **Body caveat.** A body property such as a seen-tag differs between two users while the primary tuple stays the same — modelled equality still says equal, because the body never entered the generated members.

**Answer:** equality and hash follow the primary constructor; `copy` changes the copy only; the body is invisible to both.

## Worked example 2: rendering UiState, case by case
<!-- bite: aec0abe9-1112-491d-817e-cf892bf0e500 -->

Trace `render` from Step 2 on each of the three cases:

1. **`Loading`.** The object case matches first and returns `Loading…` — no data to read.
2. **`Success` with three items.** The `is` branch smart-casts `state` to `Success`, the template reads `items.size` as $3$, and the text is `3 items`.
3. **`Error("No connection", true)`.** The `is` branch smart-casts to `Error` and returns `state.message`: `No connection`. The `retryable` flag is carried by the type but not read by this rendering.

**Answer:** three lines — `Loading…`, `3 items`, `No connection` — and a fourth case added to the sealed interface would leave this `when` one branch short: a compile error, by the exhaustiveness rule.

## Worked example 3: choosing the modelling tool
<!-- bite: d21ad8d9-2436-4c71-86b8-f234dc94b739 -->

Three jobs, decided one line at a time from the sections above:

1. **A status with no data per case** (`ACTIVE`, `SUSPENDED`, `CLOSED`) — an **enum**: fixed set, `values()` and `valueOf`, exhaustive in `when`.
2. **A screen state whose cases carry different data** (nothing, items, message-plus-flag) — a **sealed hierarchy**: each case is its own type, and exhaustiveness forces every `when` to keep up.
3. **Two string identifiers that keep being swapped** (`UserId`, `OrderId`) — a **value class** each: distinct at compile time, one plain `String` underneath, and the swap becomes the compile error in its section.

## The Kotlin in this lesson
<!-- bite: 59369068-5289-4360-9605-c7e641e265ea -->

1. **Inferred types and templates**: `val x = 5` infers `Int` once at compile time; `"$name is $age"` builds a string from the values it names.
2. **`data class`**: generated `equals`, `hashCode`, `toString`, `copy` and `componentN` over the primary constructor only — a body property is excluded from equality, `copy` and destructuring.
3. **`copy` and destructuring**: `copy(age = 37)` makes an immutable update named field by field; `(id, name, _)` reads fields in declaration order.
4. **Sealed hierarchies**: a closed subtype set with exhaustive `when` and no `else`; `sealed interface` where you can, `data object` for cases carrying no data.
5. **Objects and wrappers**: `object` singletons and `companion object` in place of `static`; `value class` for distinct types at no extra runtime cost, as stated.
6. **Generics, enums and delegation**: declaration-site `out`/`in` variance, `reified` types only on `inline` functions, enums for data-free cases with an `UNKNOWN` mapping, and `by` delegation forwarding an interface to another object.

## Common pitfalls and traps
<!-- bite: f7295f7f-246a-43a0-8068-664b224999e9 -->

1. **Expecting a body property to count.** A property declared in the class body is excluded from generated `equals`, `hashCode`, `copy` and `componentN` — two users differing only there still compare equal. Declare travelling data in the primary constructor.
2. **Silencing exhaustiveness with `else`.** An `else` branch over your own sealed type hides the next case you add. Leave it off and let the missing branch be a compile error with a list of places to fix.
3. **Decoding a server enum strictly.** When the server adds a value, old installed apps meet a case they do not know. Add an `UNKNOWN` case and map unlisted values to it.
4. **Assuming `MutableList` substitutes like `List`.** `List<out T>` lets a `List<String>` stand where a `List<Any>` is expected; the mutable type is invariant and refuses — it can be written through, so the substitution would be unsafe.
5. **Expecting a `reified` type on an ordinary function.** Reified parameters are substituted at the call site, so they only work where the function is `inline`.

## Check your understanding
<!-- bite: f3e7d9c3-b7f2-4883-94c2-9b74b57d202e -->

Try each one before you open the answer.

1. <!-- q: mcq id="307ed42f" -->
   A `data class` gains a property declared in its body, not its primary constructor. What happens to generated equality?

   - [ ] The new property now decides equality too
   - [x] It is excluded — only primary-constructor properties count, in equality, `copy` and destructuring
   - [ ] The class stops being a data class

   <details><summary>Answer</summary>

   Excluded. Generated members read the primary constructor only, which is the caveat that surprises people: two users differing only in a body property still compare equal.

   </details>

2. <!-- q: exact id="e62d9650" answer="Ada is 36" -->
   With `name = "Ada"` and `age = 36`, what should the template `"$name is $age"` build?

   <details><summary>Answer</summary>

   `Ada is 36` — the template substitutes both values in place; the modelled string is $9$ characters.

   </details>

3. <!-- q: gap id="b166a80b" answers="exhaustive" -->
   Add a case to a sealed type and every non-___ `when` over it fails to compile.

   <details><summary>Answer</summary>

   Exhaustive. Handling every subtype is what makes the `when` checked — and an `else` branch would silence exactly that check.

   </details>

4. <!-- q: mcq id="a0688c60" -->
   `load(id: UserId)` is called with an `OrderId` value that wraps the same kind of string. What happens?

   - [ ] It loads, because both wrap `String`
   - [x] A compile error — the value classes are distinct types, even though each is just a `String` at runtime
   - [ ] It loads after an implicit conversion of the ID

   <details><summary>Answer</summary>

   A compile error. That refusal is the point of a value class: swapped identifiers are caught at compile time, while underneath each wrapper is plain `String`.

   </details>

5. <!-- q: open id="f6327028" -->
   Why avoid `else` in a `when` over your own sealed type?

   <details><summary>Answer</summary>

   Model answer: exhaustiveness is the safety being bought — adding a subtype should make every unhandled `when` fail to compile, handing you the list of places to update. An `else` branch accepts the new case silently, moving "did I handle every case" back to a code-review question.

   </details>

6. <!-- q: exact id="21d55aed" answer="4 items" -->
   `UiState.Success` carries a list of $4$ items, rendered by `"${state.items.size} items"`. What should the text be?

   <details><summary>Answer</summary>

   `4 items` — the smart-cast `Success` branch reads the size $4$ into the template.

   </details>

## Check your understanding: worked problems
<!-- bite: d5439db2-4463-4e70-8806-323968d403d9 -->

1. <!-- q: exact id="a0ad9863" answer="36" -->
   `val u = User("1", "Ada", 36)`, then `val older = u.copy(age = 37)`. What should `u.age` still be?

   <details><summary>Answer</summary>

   $36$ — `copy` builds a changed second value; the original is never mutated.

   </details>

2. <!-- q: exact id="4db88020" answer="9" -->
   The generic `max(a, b)` returns the larger argument. What should `max(9, 4)` return?

   <details><summary>Answer</summary>

   $9$ — the larger of the two comparable values, by the stated `Comparable` rule.

   </details>

3. <!-- q: exact id="b4bf61e4" answer="3" -->
   `enum class Status { ACTIVE, SUSPENDED, CLOSED }`. How many cases does the enum declare?

   <details><summary>Answer</summary>

   $3$ cases — a fixed, data-free set, which is exactly the enum-shaped job.

   </details>

4. <!-- q: open id="ad08568c" -->
   A server your app has talked to for years adds a new status value to its responses. Walk through what a strict enum does to an old installed app, and what the `UNKNOWN` mapping does instead.

   <details><summary>Answer</summary>

   Model answer: a strict enum meets a case it does not declare when deserialising, and the old app breaks — old versions live for years. Mapping unlisted values to an added `UNKNOWN` case lets the old app keep running and represent "something newer than I know" instead of failing.

   </details>

## Practice — independent task
<!-- bite: 3ade0f05-6308-4b1c-8727-123e67366cb5 -->

1. Add a body property to the User snippet (a tag, say) and predict, for two users equal in the primary constructor but differing in the tag, what generated equality says. Then check your prediction against the modelled rule, not against a run claim.
2. Extend the UiState snippet with a success list of a size you choose, predict its rendered line, and write down which branch a fourth UiState case would leave unhandled.

**Done when** both predictions match the modelled traces — equality following the primary fields only, the rendered count following your list — and you can say for one data-free case-set and one data-carrying case-set why enum or sealed respectively is the tool.

## Tradeoffs, limits and extensions
<!-- bite: 2f1026cf-1c31-490b-b189-2869a4d0d799 -->

Each tool here trades a constraint for a compiler check: enums give up per-case data for a fixed, serialisable set; sealed types give up openness — every subtype in one place — for exhaustive handling everywhere; value classes give up a plain `String` alias for swapped-ID compile errors, with the no-allocation runtime shape stated as a language rule in the notes and labelled `[reference]` beyond the modelled type distinction. Declaration-site variance moves Java's per-use-site wildcards into the declaration, and `by` delegation trades a forwarding method you write for one the compiler generates. None of these runtime shapes was measured on this machine.

## Before moving on
<!-- bite: 84548d7e-8398-456d-bbef-7b2ed9d19e31 -->

The User snippet now compares by its primary fields, copies immutably, and destructures in order; the UiState snippet renders all three of its cases under an exhaustive `when`; identifiers can be told apart by type. What is still missing is behaviour attached to those types in the Kotlin way — functions added to types you do not own, small helpers that configure, transform and observe, and the collection operations that replace loops. That is the next lesson's work.

**Next:** [[languages/09-kotlin/04-functions-and-idioms|04 — Functions and Idioms]]. Extension functions resolved statically, the five scope functions by receiver and return, `inline` honesty, and the collection API.

## Related
<!-- bite: eff7c08a-a53c-40de-b393-46582a3413e5 -->

- [[languages/09-kotlin/02-null-safety|null safety]]
- [[languages/08-swift/05-enums-and-pattern-matching|Swift's enums]] — the direct equivalent
- [[mobile/05-state-and-architecture|state modelling]] — where sealed types pay off

## About this lesson
<!-- bite: f44c521a-c10b-4b9d-acdf-04abe5dfebce -->

- **Not run yet:** no Kotlin compiler exists on the authoring machine (one bounded recheck: `which kotlinc kotlin` found nothing; `~/.sdkman/candidates/kotlin/*/bin/kotlinc`, `/opt/kotlin*/bin/kotlinc` and `/usr/share/kotlin/bin/kotlinc` do not exist; nothing was installed or downloaded), so the User programme and the UiState programme above are what they should print, modelled in `scripts/diagrams/kotlin_course.py` (the template `"Ada is 36"` at $9$ characters; primary-field tuples equal with the same hash, a copy at age $37$ against $36$, a body tag leaving equality unchanged; three sealed cases rendering `Loading…`, `3 items` and `No connection`, with a four-item variant at `4 items`; an unlisted server status mapping to `UNKNOWN`; `List<String>` substituting for `List<Any>` allowed in the model while the mutable substitution is refused) — asserted there before drawing, not observed Kotlin behaviour. Exhaustiveness compile errors, the value-class load refusal and the variance refusals are stated as language rules. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]–[[languages/09-kotlin/04-functions-and-idioms|lesson 04]]'s risks, ahead of any runtime-cost check on value classes.
- **Level:** Intermediate. Part of [[languages/09-kotlin/index|Kotlin]]: modelling data, and the feature that makes exhaustive state handling possible. The subject stays deliberately shorter than the Java subject because the Java course covers the shared JVM; this lesson covers what Kotlin adds. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Kotlin subject's pre-conversion lesson 03 notes and subject page (reference, Aug 2026).
