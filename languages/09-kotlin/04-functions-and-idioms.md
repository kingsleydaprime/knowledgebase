---
id: 5d251b53-9cb4-46a2-a211-f324a50c344c
---

# Functions and Idioms

**A Kotlin function is a named, callable piece of code; idioms are the natural Kotlin habits — extensions, scope functions, collections — for writing it.**

## Before you start
<!-- bite: 682dc6b5-5fc5-4aa6-b630-51c9c2742f11 -->

You should already be able to trace a `data class` copy and a sealed `when` without help, as [[languages/09-kotlin/03-types-and-data-classes|03 — Types, Data Classes and Sealed Hierarchies]] left the UiState snippet rendering its three cases. The `greet` snippet from [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]] comes back here in full.

After this lesson you will be able to:

1. Predict an extension function's result, and say why a same-signature member function wins over it.
2. Distinguish all five scope functions by two questions — the receiver's name and the return — and trace each one's outcome.
3. Trace the users collection operations and the lazy-sequence call counts on a stated fixture.
4. State the `inline` bargain honestly: modelled call counts here, allocation shape as a labelled rule.

The collection and scope traces below are modelled in Python beside their rules; the Kotlin snippets are written-not-run (see "About this lesson").

## What functions and idioms are
<!-- bite: 3143380d-5e7e-40a9-a097-ebf47a599549 -->

But what makes code read as Kotlin instead of Java with new spelling? A function is a named piece of code you can call — that much every language shares. An idiom is a common, natural way of writing something in a language: Kotlin's own habits, like adding new functions to existing types and short helpers such as `let` and `apply`. Learning those habits is most of what this lesson is for.

## Think of it like this
<!-- bite: e410cc41-6f6d-4867-a472-5703435c1f8d -->

Think of a kitchen you did not build and may not rebuild. You cannot move its built-in drawers, but you can hang your own labelled hooks on the wall beside them — hooks anyone can see, at exactly the spot where the spelling says they are. A scope function is a way of holding the bowl you are working in: sometimes you need the bowl itself handed back, and sometimes you need whatever the mixing produced.

**Where the analogy stops working.** Hooks do not attach themselves at runtime: an extension function is settled at compile time, statically, and a drawer built into the kitchen — a member function — always wins over a hook with the same label. And "which thing comes back" for a scope function is a type rule, not a matter of manners: returning the bowl when you wanted the mixture is a type error's close cousin.

## Where we stopped
<!-- bite: 527e8fbf-9166-4691-97a8-2687a9c1e4d9 -->

By name, the thread so far is the greet snippet and User preview, the maybe snippets, and the UiState snippet. This lesson adds three standalone snippets of its own — an extension-functions programme built on the greet snippet's string habits, a scope-functions programme with its own `Bill` and `Config` classes, and the users collection programme — plus labelled fragments leaning on Android types (`Intent`) and on a repository type. No cumulative project folder is claimed for any of them, and nothing was run on the authoring machine: outputs are what each programme should print, modelled in `scripts/diagrams/kotlin_course.py`.

## Terms used in this lesson
<!-- bite: 347d4f46-5980-4051-b62b-fcf59f607660 -->

1. **Function**: A named piece of code you can call, with parameters in and a result out. `greet("Ada")` calls one and returns a string.
2. **Expression body**: A function body written as a single expression after `=`, with no block and no explicit return. The return type is inferred from that expression.
3. **Extension function**: A function declared on a receiver type you may not own — `fun String.isValidEmail()` — callable as if it were a member, but resolved statically to a call on the receiver.
4. **Receiver**: The object a function or lambda is invoked on. Inside a scope function it is named either `this` or `it`, and that naming is the whole distinction between the five of them.

## Terms used in this lesson: lambdas and inline
<!-- bite: af900c86-7177-46cb-b5ad-e4a7972dbf20 -->

5. **Lambda**: A function written inline as a value, such as `{ it.age >= 18 }`. With one parameter, that parameter is named `it` automatically.
6. **Scope function**: One of `let`, `run`, `apply`, `also`, `with` — a small helper that executes a lambda with a receiver in scope. Two questions separate them: is the receiver `this` or `it`, and does the call return the lambda's result or the object?
7. **Higher-order function**: A function that takes a function as a parameter, or returns one. `measure(block)` and the collection operations are higher-order.
8. **`inline`**: A modifier marking a function for substitution at the call site. It is what enables `reified` type parameters and non-local returns.

## Functions
<!-- bite: c97427a8-e7a5-4d1a-8f87-fad684b02103 -->

```kotlin
fun greet(name: String, greeting: String = "Hello"): String = "$greeting, $name"

greet("Ada")                          // "Hello, Ada"
greet(name = "Ada", greeting = "Hi")  // named arguments, any order
```

**Default and named arguments remove the need for overloads and builders**, which is one of the biggest ergonomic wins over Java.

## Functions: expression bodies
<!-- bite: 432534f9-5fc5-4b0b-b216-5709e32def9f -->

**Expression bodies** (`= ...`) for anything that's one expression — very common, and the return type can be inferred. The `greet` line above is one: the `= "$greeting, $name"` after the signature is the whole body, and `String` is the inferred-or-written result type of that single expression. A function needing several steps keeps a block body instead; the expression body is for the one-expression case it fits naturally.

## Extension functions
<!-- bite: 9fbad625-071b-4f91-9e94-ef8487560c7a -->

Add methods to types you don't own:

```kotlin
fun String.isValidEmail(): Boolean = contains("@") && contains(".")
"a@b.com".isValidEmail()

fun <T> List<T>.second(): T = this[1]
```

**These are resolved statically** — compiled to a static method with the receiver as the first parameter. So:

- **No runtime cost**
- **No dynamic dispatch** — an extension is not overridden by a subclass. If a member function with the same signature exists, **the member wins**
- **They can't access private members**

## Extension functions: where they pay off
<!-- bite: e1f64ed9-78fe-439c-8881-2e0c6b94ee4a -->

**Extensions are everywhere in Kotlin** — most of the standard library's collection operations are extension functions, and Android's KTX libraries are almost entirely this. **It's the mechanism that lets Kotlin improve Java APIs without changing them.** The receiver-first model in the diagram script stands for exactly that static call: a plain function whose first argument is the receiver, chosen when the code is compiled.

## Step 1: run the extension snippet on paper first
<!-- bite: 3255b761-ea39-4b21-bb53-980937b1a557 -->

Write the snippet as a whole programme. Predict both lines before compiling — `"a@b.com"` passes both halves of the check, and `second()` is index $1$ of the receiver list:

```kotlin
fun String.isValidEmail(): Boolean = contains("@") && contains(".")

fun <T> List<T>.second(): T = this[1]

fun main() {
    println("a@b.com".isValidEmail())
    println(listOf(10, 20, 30).second())
}
```

**Done when** the lines should print `true` and then $20$ — and you can point at the receiver parameter in each declaration as the value `this` the body reads.

## The scope functions
<!-- bite: cb64f3f2-486e-4ce8-92b2-eb3f307e0008 -->

Five small functions that cause more confusion than anything else in Kotlin. **The distinction is only two questions: what's the receiver called, and what does it return?**

| | Receiver | Returns | Use for |
|---|---|---|---|
| `let` | `it` | lambda result | **Null checks**, transforming |
| `run` | `this` | lambda result | Compute with an object |
| `apply` | `this` | **the object** | **Configuring** an object |
| `also` | `it` | **the object** | **Side effects** in a chain |
| `with` | `this` | lambda result | Multiple calls on one object |

## The scope functions: `let` and `apply` in code
<!-- bite: c628ff57-3ff9-4be0-9d35-6da78268251b -->

Fragments leaning on a `user` value and the Android `Intent` type, labelled as fragments:

```kotlin
// let — the most common: do this only if not null
user?.let { sendEmail(it.email) }

// apply — configure and return
val intent = Intent().apply {
    action = Intent.ACTION_VIEW
    putExtra("id", id)
}
```

**In practice you'll use `let` and `apply` constantly and the others rarely.** Learn those two properly and pick up the rest as you meet them. `let` transforms or guards with `it`; `apply` configures with `this` and hands the same object back.

## The scope functions: `also` in a chain
<!-- bite: f3cbb5ff-a936-4488-b631-1717498f2b8e -->

```kotlin
// also — a side effect without breaking the chain
val users = repo.load()
    .also { log("loaded ${it.size}") }
    .filter { it.isActive }
```

`also` names the receiver `it`, runs its side effect, and returns the object itself — so the chain continues with the same value it would have had without the log line.

**Don't nest them.** Nested `let { it.let { } }` blocks are unreadable — name the variable instead.

## The scope functions: `run` and `with`
<!-- bite: 83e6b51d-2445-45b4-b7fc-036311ea6d07 -->

`run` and `with` are the `this`-named twins of `let`: the receiver is the implicit `this` inside the lambda, and the call returns the lambda's result, not the object. Reach for them to compute with an object over several calls — `bill.run { jollof + beans }` — where `let`'s `it` would make every field access resummon the receiver by name. If you wanted the configured object back, the row you needed was `apply`; if you wanted a side effect mid-chain, it was `also`.

## Seeing the five scope functions by their two questions
<!-- bite: f2d45f27-79be-426e-8210-1cc86ff82a3f -->

Two questions sort all five: `it` or `this`, and the lambda's result or the object itself.

![The five scope functions separated by two questions: let names the receiver it and returns the lambda result, run and with name it this and return the lambda result, apply names it this and returns the object itself, and also names it it and returns the object itself](images/kt-scope-functions.svg)

## Step 2: predict the scope-functions programme
<!-- bite: 8a306178-de20-4c21-90b9-303a7addf19f -->

Write the first scope programme with its own small class, so nothing leans on Android types. Predict both lines before compiling:

```kotlin
class Bill(val jollof: Int, val beans: Int)

fun main() {
    val bill = Bill(2500, 1400)
    println(bill.run { jollof + beans })
    println(with(bill) { jollof + beans })
}
```

**Done when** the lines should print $3900$ and $3900$ — `run` and `with` both returning the lambda's computed total, not the bill.

## Step 2, continued: `apply` returns the object, `let` skips null
<!-- bite: 795c655b-f906-4a06-b0d1-1ed1dcf61eba -->

Write a second small programme for the two object-returning rows and the null guard. Predict all four lines before compiling:

```kotlin
class Config {
    var action: String? = null
    var extra: String? = null
}

fun main() {
    val cfg = Config()
    val applied = cfg.apply { action = "VIEW"; extra = "u1" }
    println(applied === cfg)
    println(applied.action)
    println(applied.extra)
    var maybe: String? = null
    var calls = 0
    maybe?.let { calls++ }
    println(calls)
}
```

**Done when** the lines should print `true`, `VIEW`, `u1`, $0$ — `apply` returning the identical object it configured, and `let` on a null receiver never running its body.

## Higher-order functions and `inline`
<!-- bite: c17ab94a-6712-45e8-b481-288d165f39ab -->

```kotlin
inline fun measure(block: () -> Unit) {
    val start = System.nanoTime()
    block()
    println(System.nanoTime() - start)
}
```

**`inline` substitutes the function body at the call site**, which avoids allocating a lambda object. **That's why the standard library's collection operations are inline** — `list.map { }` allocates nothing for the lambda. The allocation half of that claim is the stated inline rule, labelled `[reference]` here: what this lesson models is the call count — the block runs once between the two clock reads — with no timing claimed anywhere.

## Higher-order functions: lambdas capture variables
<!-- bite: eab1471e-4657-46d6-9c61-71571f3fccfa -->

A lambda closes over the variables around it and reads them when it is called, not when it is written. Modelled with a shared box standing for the captured variable:

```kotlin
var factor = 3
val scaled: () -> Int = { factor * 100 }
println(scaled())   // reads the current factor
factor = 4
println(scaled())   // reads it again, later
```

The modelled trace in the diagram script reads $300$ first, then $400$ after the variable changes — labelled modelled capture, a Python shared box standing for the rule, not a Kotlin run. The practical consequence is the one Step 2 spends: a `let` body sees the receiver's value at call time, and a block stored for later sees its captures then too.

## Higher-order functions: `reified`, non-local returns, small only
<!-- bite: e81069c9-385e-4a2d-a1ea-4a9a63555307 -->

**It also enables `reified` type parameters and non-local returns:**

```kotlin
inline fun <reified T> parse(s: String): T = ...     // T known at runtime
```

A fragment: the body is elided, and the type argument is only known because the function is inlined at each call site. **Don't mark large functions `inline`** — you're duplicating the body at every call site, and bytecode size matters on Android.

## Collections
<!-- bite: 015010a8-9c88-4d41-9ca0-1105e269f92d -->

```kotlin
val names   = users.map { it.name }
val adults  = users.filter { it.age >= 18 }
val byCity  = users.groupBy { it.city }
val total   = prices.sumOf { it.amount }
val first   = users.firstOrNull { it.isAdmin }
val (a, b)  = users.partition { it.isActive }
users.associateBy { it.id }                          // List → Map keyed by id
```

**`it` is the implicit single parameter** — the equivalent of Swift's `$0`.

## Collections: `List` is a view, not a guarantee
<!-- bite: f0e2cc9c-d8dd-401c-8008-54ff76952beb -->

**Mutability is in the type:**

```kotlin
val list: List<String>          // read-only VIEW
val list: MutableList<String>   // mutable
```

**`List` is read-only, not immutable** — the underlying object may be mutable and held elsewhere. **`kotlinx.collections.immutable` provides genuinely immutable collections** if you need the guarantee. The type keeps your code from writing through this reference; it says nothing about other references to the same object.

## Collections: sequences for large chains
<!-- bite: 5d67b314-7564-4840-8eac-ffaee3581614 -->

```kotlin
list.asSequence().map(expensive).filter(test).first()   // lazy, short-circuits
```

**Kotlin collection operations are eager and allocate an intermediate list per step.** For long chains on large data, `asSequence()` makes it lazy — and for short chains on small lists it's slower. **Measure.** Step 3 and Worked example 3 model the call counts behind that advice; no timing is claimed here, and the "slower on small lists" half stays labelled advice to measure, not a measurement from this machine.

## Step 3: predict the users collection programme
<!-- bite: ddd76136-fb51-4ff9-b231-0aa7fb28ac0c -->

Write the users snippet as a whole programme with its own fixture. Predict the first five lines before compiling:

```kotlin
data class User(val id: String, val name: String, val age: Int,
                val city: String, val isActive: Boolean,
                val isAdmin: Boolean, val amount: Int)

fun main() {
    val users = listOf(
        User("u1", "Ada", 36, "Lagos", true, true, 2500),
        User("u2", "Bayo", 17, "Abuja", false, false, 1400),
        User("u3", "Kemi", 24, "Lagos", true, false, 900))
    println(users.map { it.name })
    println(users.filter { it.age >= 18 }.size)
    println(users.groupBy { it.city }.keys)
    println(users.sumOf { it.amount })
    println(users.firstOrNull { it.isAdmin }?.name)
}
```

**Done when** the first five lines should print `[Ada, Bayo, Kemi]`, $2$, `[Lagos, Abuja]`, $4800$, `Ada` — every operation reading the fixture by the rules modelled in the diagram script.

## Step 3, continued: partition and key the users
<!-- bite: c7a72c03-8f4e-41d9-93df-269fc1d2401d -->

Add these lines to the same `main`, before its closing brace, having predicted the three lines they should print:

```kotlin
    val (a, b) = users.partition { it.isActive }
    println(a.size)
    println(b.size)
    println(users.associateBy { it.id }.keys)
```

**Done when** the added lines should print $2$, $1$, `[u1, u2, u3]` — the partition splitting active from inactive, and `associateBy` keying the same fixture by `id`.

## Idioms worth adopting
<!-- bite: 0a82a5f3-a10b-44a8-a04f-bb51a5281e6f -->

A fragment leaning on `risky()` and a fallback value defined elsewhere:

```kotlin
require(age >= 0) { "age must be non-negative" }        // argument validation → IllegalArgumentException
check(state == Ready) { "not ready" }                   // state validation → IllegalStateException
requireNotNull(user) { "no user for $id" }

val result = runCatching { risky() }.getOrElse { fallback }

repeat(3) { retry() }
```

**`require`/`check` beat manual `if (…) throw`** — they read better and carry the message lazily.

## Key insight
<!-- bite: aa445917-1bb5-466f-8502-4784a4adcdfe -->

**Extension functions are Kotlin's most-used feature and the reason the language could improve Java's ecosystem without replacing it** — you add the API you wish existed, at zero runtime cost. Combined with `inline` lambdas and default arguments, that's most of what makes Kotlin feel lighter than Java while running on exactly the same platform.

## Worked example 1: extension dispatch and the receiver
<!-- bite: 5bbcdf36-c4f3-4c39-9156-64b93ac2175d -->

Trace the Step 1 calls, one operation per line:

1. `"a@b.com".isValidEmail()` — the receiver string goes in as the first argument of the static call: `contains("@")` is true.
2. `contains(".")` is true, and true `&&` true is true. **Result:** `true`.
3. The same check on `"ada@example"` — the second half is false, so the whole check is false. The snippet is a spelling-shaped teaching check, not production email validation.
4. `listOf(10, 20, 30).second()` — the receiver is the list, `this[1]` is its second element: $20$.
5. **Dispatch rule:** if the receiver type itself declared `second()` as a member, that member would win and this extension would never be picked — extensions do not override members.

## Worked example 2: the scope functions, traced
<!-- bite: 458e1eb8-bd92-4689-a6d3-0e314f5dc11b -->

Run each scope function over the Step 2 material, one question at a time:

1. **`run`.** `bill.run { jollof + beans }` — receiver named `this`, fields read directly: $2500 + 1400 = 3900$. The call returns $3900$, not the bill.
2. **`with`.** `with(bill) { jollof + beans }` — same `this`, same lambda result: $3900$.
3. **`apply`.** `cfg.apply { action = "VIEW"; extra = "u1" }` — receiver named `this`, both fields set on `cfg`, and the call returns `cfg` itself: the identity check should print `true`.
4. **`also`.** Over a three-name list, `also { log(it.size) }` names the receiver `it`, logs $3$, and returns the same list into the next chain step unchanged.
5. **`let` on null.** `maybe?.let { calls++ }` — the safe call short-circuits before the body, so `calls` stays $0$.

**Answer:** results from `run`, `with` and `let`; the object itself from `apply` and `also` — the two questions give all five rows of the table.

## Worked example 3: collections, then the lazy short-circuit
<!-- bite: 9ba99fbc-a0e4-4808-85d7-e654ac31330a -->

First the eager fixture, amounts one operation per line: $2500 + 1400 = 3900$, then $3900 + 900 = 4800$. Adults are Ada ($36$) and Kemi ($24$): $2$ of $3$ pass `age >= 18`. Grouping by city counts Lagos $2$ and Abuja $1$. Partition by active splits $2$ and $1$.

Then the sequence counts, modelled, over $1$ to $6$ with `map { it * 2 }`, `filter { it > 4 }`, `first()`:

1. Element $1$ — mapped to $2$ (call $1$), filtered out.
2. Element $2$ — mapped to $4$ (call $2$), filtered out: $4$ is not over $4$.
3. Element $3$ — mapped to $6$ (call $3$), passes, and `first()` stops the walk.

**Answer:** eagerly the map runs on all $6$ elements before filtering; lazily it runs $3$ times. The counts are the model's; whether that wins in time on a given machine is the measure-it advice, not a claim here.

## The Kotlin in this lesson
<!-- bite: e0825e45-f1b3-4602-a2c0-55103e18c69f -->

1. **Defaults, named arguments, expression bodies**: overloads and builders mostly disappear, and a one-expression body needs no block.
2. **Extension functions**: statically resolved with the receiver first — no runtime cost, no dynamic dispatch, member wins, no private access — which is how Java APIs gain new spelling without changing.
3. **Scope functions**: `let` (`it`, result) for null guards and transforms; `run`/`with` (`this`, result) to compute with an object; `apply` (`this`, object) to configure; `also` (`it`, object) for side effects mid-chain.
4. **Higher-order functions and lambdas**: captures read at call time (modelled trace $300$ then $400$); `inline` substitutes at the call site, enabling `reified` types and non-local returns, with the allocation shape a labelled rule.
5. **Collections**: eager `map`/`filter`/`groupBy`/`sumOf`/`firstOrNull`/`partition`/`associateBy` over a read-only `List` view; `asSequence()` for lazy short-circuiting chains on large data.
6. **Adoptable idioms**: `require`/`check`/`requireNotNull` carrying lazy messages, `runCatching` with a fallback, and `repeat(n)` for counted retries.

## Common pitfalls and traps
<!-- bite: 5b0aeb5a-6e19-472d-b188-427f66dab234 -->

1. **Expecting an extension to override a member.** Extensions are resolved statically and a same-signature member always wins; to change that behaviour you change the type's own member, not the extension.
2. **Confusing what a scope function returns.** Assigning an `apply` or `also` result as if it were a computed value hands you the object back. Ask the two questions — receiver name, return — before reaching.
3. **Nesting scope functions until nobody can read it.** Nested `let { it.let { } }` blocks hide every receiver; name an intermediate variable instead.
4. **Marking large functions `inline`.** Inlining duplicates the body at every call site, and bytecode size matters on Android. Inline the small higher-order helpers, as the standard library does.
5. **Reading `List` as `immutable`, and sequences as always faster.** `List` is a read-only view over an object others may hold mutably; a lazy sequence on a short chain over small data also costs more. For the guarantee use the immutable collections, and measure before switching.

## Check your understanding
<!-- bite: 0876ba40-4d7b-43f4-b3ad-d72738caceae -->

Try each one before you open the answer.

1. <!-- q: mcq id="07e3a064" -->
   A type declares a member `second()`, and an extension `second()` exists for the same type. Which one does `value.second()` call?

   - [ ] The extension, because it was declared nearest the call
   - [x] The member — extensions are statically resolved and never override a same-signature member
   - [ ] Whichever was compiled first

   <details><summary>Answer</summary>

   The member wins. Extensions compile to a static call with the receiver first, with no dynamic dispatch — there is no override to pick the extension.

   </details>

2. <!-- q: exact id="6c784bd3" answer="8" -->
   `listOf(7, 8, 9).second()` with the extension `fun <T> List<T>.second(): T = this[1]`. What should it return?

   <details><summary>Answer</summary>

   $8$ — index $1$ of the receiver list, the second element.

   </details>

3. <!-- q: gap id="53bc07d7" answers="object" -->
   `apply` configures its receiver with `this` and returns the ___ itself, ready to assign or chain.

   <details><summary>Answer</summary>

   The object. That return row is what separates `apply` (and `also`, which returns the object too) from `let`, `run` and `with`, which return the lambda's result.

   </details>

4. <!-- q: mcq id="2b40eca8" -->
   Which pair names the receiver `it` inside its lambda?

   - [x] `let` and `also`
   - [ ] `run` and `with`
   - [ ] `apply` and `run`

   <details><summary>Answer</summary>

   `let` and `also` take `it`; `run`, `with` and `apply` take `this`. Combined with the return question, that sorts all five scope functions.

   </details>

5. <!-- q: open id="77ea7d3a" -->
   Why is nesting scope functions discouraged, and what do you do instead?

   <details><summary>Answer</summary>

   Model answer: nested `let { it.let { } }` blocks bury which receiver each `it` and `this` refers to, until the code cannot be read linearly. Name the intermediate value in a plain `val` instead — one receiver per block, readable top to bottom.

   </details>

6. <!-- q: exact id="91366599" answer="3" -->
   `repeat(3) { retry() }` runs its block how many times?

   <details><summary>Answer</summary>

   $3$ times — the counted-retry idiom from the adopting section, modelled as a three-count loop.

   </details>

## Check your understanding: worked problems
<!-- bite: 94bef90d-1ef4-40e0-8751-e1f05f2922bc -->

1. <!-- q: exact id="5a80f288" answer="Hello, Bayo" accept="Hello,Bayo" -->
   `greet` has a default greeting of `Hello`. What should `greet("Bayo")` return?

   <details><summary>Answer</summary>

   `Hello, Bayo` — the omitted argument takes its default, exactly as in the [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]] trace with a fresh name.

   </details>

2. <!-- q: exact id="2716f5da" answer="400" -->
   Amounts $100$, $250$ and $50$ go through `sumOf`. Work it one operation per line and give the total.

   <details><summary>Answer</summary>

   $100 + 250 = 350$, then $350 + 50 = 400$. `sumOf` adds the mapped amount of every element.

   </details>

3. <!-- q: exact id="d0398d89" answer="2" -->
   Users Ada ($36$), Bayo ($17$) and Kemi ($24$) go through `filter { it.age >= 18 }`. How many pass?

   <details><summary>Answer</summary>

   $2$ pass — Ada and Kemi are $18$ or over; Bayo at $17$ does not. The boundary is inclusive: $18$ itself passes.

   </details>

4. <!-- q: open id="5302f7cd" -->
   A programmer writes `val total = bill.apply { jollof + beans }` expecting `total` to hold the sum. Walk through what goes wrong using the two scope questions, and name the fix.

   <details><summary>Answer</summary>

   Model answer: `apply` names the receiver `this` and returns the object itself, so `total` holds the bill, and the lambda's $3900$ is computed and thrown away. The fix is a result-returning row: `bill.run { jollof + beans }` (or `with(bill) { ... }`), which returns the lambda's result.

   </details>

## Practice — independent task
<!-- bite: 24868418-9496-4eff-9882-15621a32ba00 -->

1. Test the extension snippet on an email-shaped string and a string missing the dot, predicting `true`/`false` from the two `contains` halves before running each.
2. In the scope programme, change the two bill amounts, recompute the `run` total by hand one operation per line, then run and compare. Change the `let` receiver from null to a name and predict the new `calls` line.
3. In the users programme, move one user's age across the $18$ boundary and predict the new adult count before running.

**Done when** every prediction matches what the programmes should print — the extension verdicts, the hand-computed total, the adult count — and you can sort all five scope functions by receiver and return without looking at the table.

## Tradeoffs, limits and extensions
<!-- bite: ba0d1a60-438a-429f-824f-a70c8e0dd969 -->

Static extension resolution buys zero-cost added API at the price of no overriding and no private access — the member always wins, which is a rule to design around, not a bug. `inline` buys call-site knowledge (`reified` types, non-local returns, the stated no-lambda-allocation shape) at the price of body duplication per call site, labelled `[reference]` here beyond the modelled call counts: no allocation or timing was measured on this machine. Lazy sequences trade their per-step intermediate lists for call overhead on short chains, so the lesson's advice is to measure before switching; the genuinely immutable collections are a separate library choice from the read-only `List` view.

## Before moving on
<!-- bite: faa92088-49e8-44ad-9584-b4e2db74c567 -->

The extension snippet dispatches statically, the scope programme returns its six predicted lines, and the users programme counts its adults, groups and partitions — the idioms are in hand. One habit underneath several of them has not been opened yet: work that is not finished when the call returns, and the structured way Kotlin starts, cancels and streams it. That is the next lesson's subject, and it builds directly on the inline lambdas and higher-order helpers met here.

**Next:** [[languages/09-kotlin/05-coroutines-and-flow|05 — Coroutines and Flow]]. Structured concurrency, dispatchers, cooperative cancellation, and `StateFlow` against `SharedFlow`.

## Related
<!-- bite: 8754b330-86de-4ffd-b620-38ecba7211c1 -->

- [[languages/09-kotlin/03-types-and-data-classes|types and data classes]]
- [[languages/09-kotlin/05-coroutines-and-flow|coroutines]] — built on `inline` and suspending lambdas
- [[languages/01-java/index|Java]] — what these idioms replace

## About this lesson
<!-- bite: c8f0893a-6758-4ec2-ab1a-734835b7d9e2 -->

- **Not run yet:** no Kotlin compiler exists on the authoring machine (one bounded recheck: `which kotlinc kotlin` found nothing; `~/.sdkman/candidates/kotlin/*/bin/kotlinc`, `/opt/kotlin*/bin/kotlinc` and `/usr/share/kotlin/bin/kotlinc` do not exist; nothing was installed or downloaded), so the extension programme, the scope-functions programme and the users programme above are what they should print, modelled in `scripts/diagrams/kotlin_course.py` (`Hello, Ada` and `Hello, Bayo` from the greet snippet; the email check true on `"a@b.com"` and false when a half is missing, `second()` returning $20$ and $8$ on its modelled lists; all five scope rows with `run`/`with` totals at $3900$, `apply` returning the identical configured object, `also` leaving its list untouched after logging $3$, a `let` body running $0$ times on null; lambda capture modelled as $300$ then $400$ after the captured variable changes; the users fixture counting $2$ adults, Lagos $2$ and Abuja $1$, a total of $4800$, a partition of $2$ and $1$; a lazy chain calling its mapping $3$ times against $6$ eagerly; `repeat(3)` counted at $3$) — asserted there before drawing, not observed Kotlin behaviour. The `inline` allocation shape, the "slower on short chains" advice and static-dispatch runtime cost are stated as language rules or labelled `[reference]`, not measured here. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]–[[languages/09-kotlin/04-functions-and-idioms|lesson 04]]'s risks, ahead of any sequence-versus-list timing.
- **Level:** Intermediate. Part of [[languages/09-kotlin/index|Kotlin]]: extension functions, scope functions, and the shortcuts that define idiomatic Kotlin. The subject stays deliberately shorter than the Java subject because the Java course covers the shared JVM; this lesson covers what Kotlin adds. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Kotlin subject's pre-conversion lesson 04 notes and subject page (reference, Aug 2026).
