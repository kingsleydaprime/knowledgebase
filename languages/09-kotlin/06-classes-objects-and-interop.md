---
id: d67a466d-8d5f-4969-b300-7102ae8603f3
---

# Classes, Objects and Java Interop

**A Kotlin class is a type whose constructor parameters can become its properties, closed by default, and interop is Kotlin and Java calling each other in one codebase.**

## Before you start
<!-- bite: e8939bf8-d2f6-4995-b256-8e86522301d3 -->

You should already be able to trace a `data class` copy from [[languages/09-kotlin/03-types-and-data-classes|03 — Types, Data Classes and Sealed Hierarchies]] and a nullable declaration from [[languages/09-kotlin/02-null-safety|02 — Null Safety]], because both return here: the first as the class shape this lesson slows down, the second as the platform-type hole at the Java border.

After this lesson you will be able to:

1. Predict a constructor-property class's computed property and its init check on a stated fixture.
2. State the four visibilities, the `open` and `override` rules, and what an interface may declare.
3. Count delegation forwarding by `by`: how many times the inner object is actually called.
4. Say what happens at each Java border in plain terms — platform types one way, five JVM annotation spellings the other — labelled as stated rules and fragments.

The forwarding and computed-property traces below are modelled in Python beside their rules; the Kotlin snippets leaning on Java or Android types are labelled fragments, and nothing here was run on the authoring machine (see "About this lesson").

## What classes, objects and interop are
<!-- bite: 583e9c4e-a671-4fa2-b5c9-9cd353a5fe1b -->

But a data holder is only half a type: the other half is behaviour — the things an object does, computes and refuses. Kotlin declares that behaviour with properties written into the constructor, classes that stay closed unless opened, interfaces that can carry default behaviour, and objects reused instead of rebuilt. And because real projects mix the languages, interop is the border discipline: what Kotlin assumes about Java's answers, and what Java needs spelled out about Kotlin's.

## Think of it like this
<!-- bite: d452a712-ebb6-44bf-9ec7-a046ea58bb99 -->

Think of a staff badge. The name and role are printed on it when it is issued, a department line recomputes itself from the name every time anyone looks, and a blank name is refused at the issuing desk. A subclass is a badge for a special role that inherits the standard printing but may restamp one line. Delegation is different again: a supervisor who holds another person's badge and answers every question by handing it over, except where they speak for themselves first.

**Where the analogy stops working.** A badge's printed department line does not recompute, and a supervisor's interruption is a social act. In Kotlin the computed property re-runs its expression on every read, `open` is a compile-time permission rather than a favour, and a delegated call is a fixed forwarding rule: the override, where one exists, always runs before the inner object is asked.

## Where we stopped
<!-- bite: 02b3f983-de5d-4640-b1cc-5140025796a5 -->

By name, the thread so far is the greet snippet and User preview, the maybe snippets, the UiState snippet, and the extension, scope-function and users-collection programmes — with coroutines from [[languages/09-kotlin/05-coroutines-and-flow|lesson 05]] ending in the modelled scope tree. This lesson adds standalone snippets of its own — the constructor-property `User` class traced in Step 1 and the in-memory repository programmes traced in Steps 2 and 3, each written as a whole programme with its own definitions — plus labelled fragments leaning on Java and Android types (a click listener, XML-called views, a checked exception type). No cumulative project folder is claimed, and nothing here was run on the authoring machine: outputs are what each snippet should print or return, modelled in `scripts/diagrams/kotlin_course.py`.

## Terms used in this lesson
<!-- bite: 2a0f1898-ce9e-4008-a258-e515e969b7f1 -->

1. **Class**: A named type declaration bundling properties and functions. Constructor parameters declared with `val` or `var` become properties directly.
2. **Computed property**: A property with a custom getter that computes its value from other state on each read, like a display name derived from a name.
3. **`open` and override**: `open` permits subclassing or overriding, inverting Java's default. `override` is mandatory on a member that replaces an inherited one.
4. **Interface**: A type contract that may declare abstract properties and functions and provide default implementations, while holding no state of its own.

## Terms used in this lesson: visibility and delegation
<!-- bite: 63998e74-c6a2-4822-a7da-9fde8f55c62f -->

5. **Visibility**: Who may see a declaration. Four spellings: `public` as the default, `internal` within the module, `protected` in subclasses, and `private` in its file or class.
6. **Delegation by `by`**: Implementing an interface by forwarding every unoverridden member to another object — composition without writing the forwarding methods yourself.
7. **Platform type**: A Java type Kotlin cannot classify, written `String!`. Kotlin admits it does not know whether null is allowed ([[languages/09-kotlin/02-null-safety|lesson 02]]'s hole, revisited at the border below).
8. **SAM conversion**: A Java single-abstract-method interface accepting a lambda where an object would otherwise be built by hand.

## Classes
<!-- bite: b1f89b6c-75d4-4d5a-bd6b-badceaf7fb9e -->

```kotlin
class User(
    val id: String,                   // property, declared in the constructor
    var name: String,
    private val secret: String,
) {
    val displayName: String
        get() = name.ifBlank { "Anonymous" }      // computed
    init { require(id.isNotBlank()) }              // runs at construction
}
```

**Constructor parameters with `val`/`var` become properties.** No field declaration, no assignment, no getter or setter. That alone removes most of a Java class's body.

## Classes: a computed property and an init check
<!-- bite: 62017343-8aea-4ebf-a14c-0b84f09e8acc -->

The `displayName` getter is not stored anywhere: every read runs `name.ifBlank { "Anonymous" }` against the current `name`, so changing `name` changes the next read. The `init` block runs at construction and `require(id.isNotBlank())` refuses a blank id before the object exists for anyone else. Modelled on the fixture: a user with an empty name reads `Anonymous`; a user named Ada reads Ada; a blank id raises the modelled `require` failure.

## Classes: closed by default, `open` to extend
<!-- bite: fc79ba85-4bde-48b9-b9df-b3a0c483f7db -->

**Everything is `final` by default.** To allow subclassing:

```kotlin
open class Base { open fun render() {} }
class Child : Base() { override fun render() {} }
```

**`open` rather than Java's `final`-by-omission** is a deliberate inversion — inheritance is opt-in, because subclassing something not designed for it is how fragile hierarchies happen.

**`override` is mandatory**, so you can't accidentally shadow or accidentally fail to override. Modelled dispatch: a `Base` renders as base, a `Child` as child, because the override replaces the open member for child receivers.

## Step 1: predict the display-name programme
<!-- bite: 59fef2de-e006-479f-89fa-8c9a0fea5bec -->

Write the class as a whole programme with its own definitions, and predict both lines before running:

```kotlin
class User(val id: String, var name: String) {
    val displayName: String
        get() = name.ifBlank { "Anonymous" }

    init { require(id.isNotBlank()) }
}

fun main() {
    println(User("u1", "").displayName)
    println(User("u2", "Ada").displayName)
}
```

**Done when** the lines should print `Anonymous` and then `Ada` — the blank name falling through the computed getter to its default, the present name passing through unchanged — and you can say which line would never print if the first user were built with a blank id instead.

## Visibility
<!-- bite: b5a99ccd-d6ba-4db1-a69f-0f3759511da5 -->

|             |                                                                                                 |
| ----------- | ----------------------------------------------------------------------------------------------- |
| `public`    | Default                                                                                         |
| `internal`  | **Visible within the module** — no Java equivalent, and genuinely useful for library boundaries |
| `protected` | Subclasses only                                                                                 |
| `private`   | The file (top-level) or the class                                                               |

## Visibility: `internal` is the one Java lacks
<!-- bite: 45d0681a-7a10-4388-b067-0c57d71b4997 -->

**`internal` is the one Java lacks.** It lets a library have implementation classes that are visible across its own source set but not to consumers.

Four rows in total: the default `public`, `internal` for the module, `protected` for subclasses, and `private` for the file or class. Hold onto the word *module* here — it means the compilation unit, the library's own source set, not the whole app that consumes the library.

## Interfaces
<!-- bite: e85b2cd3-995b-4ccd-acb1-ec9847a1bb6f -->

```kotlin
interface Repository {
    val name: String                       // abstract PROPERTY — Java can't do this
    fun get(id: String): User?
    fun exists(id: String) = get(id) != null    // default implementation
}
```

**Interfaces can declare properties and provide default implementations**, but hold no state.

## Interfaces: the default `exists`, traced
<!-- bite: 059cf45f-e793-4858-8f2f-ced1f16b736b -->

A fragment leaning on the `User` type, so it is labelled a fragment. The default body reads only two things: its own `get` and the null check. Over a modelled repository holding user $1$ only, `exists("1")` calls `get`, finds a user, and returns true; `exists("9")` calls `get`, finds null, and returns false. Each check costs exactly $1$ call to `get` in the model — which is why the delegation trace below can count what that costs through a wrapper.

## Objects and companions: a short recall
<!-- bite: 1c834efb-340d-429b-9056-90a055bbb365 -->

Three shapes from [[languages/09-kotlin/03-types-and-data-classes|lesson 03]] return here, because the interop section leans on the last one. A **sealed** hierarchy ([[languages/09-kotlin/03-types-and-data-classes|lesson 03]]) fixes its subtype set in one place for exhaustive handling. An **`object`** is a singleton: one instance, created lazily. A **companion object** inside a class replaces `static` and is a real object, so it can implement interfaces — and its functions are the ones `@JvmStatic` promotes into real static methods for Java callers below. Recalled as stated rules from [[languages/09-kotlin/03-types-and-data-classes|lesson 03]]; nothing here re-runs them.

## Step 2: predict the repository programme
<!-- bite: e77b3d9a-879d-4922-aaa7-e7d35684de71 -->

Write the interface as a whole programme with an in-memory implementation, and predict all three lines before running:

```kotlin
data class User(val id: String, val name: String)

interface Repository {
    val name: String
    fun get(id: String): User?
    fun exists(id: String) = get(id) != null
}

class InMemoryRepo : Repository {
    override val name = "inner-repo"
    private val db = mapOf("1" to User("1", "Ada"))
    override fun get(id: String): User? = db[id]
}

fun main() {
    val repo: Repository = InMemoryRepo()
    println(repo.exists("1"))
    println(repo.exists("9"))
    println(repo.name)
}
```

## Step 2, continued: what the repository programme should print
<!-- bite: 5dd93b5f-46d8-48c7-9c18-4e5f210a9fd6 -->

**Done when** the lines should print `true`, then `false`, then `inner-repo` — the default `exists` reading through the overridden `get` each time, and the abstract property answering from the implementation.

## Delegation with `by`
<!-- bite: b1650a2e-ce01-4dc7-a591-9ddddd89143e -->

```kotlin
class LoggingRepo(private val inner: Repository) : Repository by inner {
    override fun get(id: String): User? {
        log("get $id")
        return inner.get(id)
    }
}
```

**Implement an interface by forwarding to another object**, overriding only what you want to change. **This is composition without writing forwarding methods**, and it's a genuine answer to "prefer composition over inheritance" that most languages don't provide.

## Delegation with `by`: forwarding, counted
<!-- bite: dc5095d5-7fe8-416f-9ea9-213d2241493e -->

Forwarding is a rule you can count. The picture is labelled modelled: logging delegates every member to the inner repository, the overridden `get` logs once and forwards once, the default `exists` goes through the wrapper's own `get` so a second check forwards a second time, and the `name` property forwards with no inner `get` call at all.

![Delegation forwarding traced and counted: a logging repository delegates to an inner repository, its overridden get logs once and forwards once so the inner count is 1, the default exists check through its own get forwards again bringing the count to 2, and the name property forwards with no extra inner get call](images/kt-delegation-forwarding.svg)

## Step 3: predict the logging delegation programme
<!-- bite: 31529b23-9ddc-4b87-8df8-cee15d8f7d8f -->

Add this wrapper to Step 2's file, with a `println` standing in for its log. Predict all five lines before running:

```kotlin
class LoggingRepo(private val inner: Repository) : Repository by inner {
    override fun get(id: String): User? {
        println("get $id")
        return inner.get(id)
    }
}

fun main() {
    val repo = LoggingRepo(InMemoryRepo())
    println(repo.get("1")?.name)
    println(repo.exists("9"))
    println(repo.name)
}
```

**Done when** the lines should print `get 1`, `Ada`, `get 9`, `false`, `inner-repo` — the log line before each forwarded result, the default `exists` paying for its own logged `get`, and `name` answering silently because it was never overridden.

## Java interop — what to know
<!-- bite: f18f470a-473f-4f5e-9510-38c82f16c2f8 -->

**Calling Java from Kotlin** mostly just works, with two frictions:

**1. Platform types.** Java's return types become `String!` — Kotlin doesn't know if they're null. **Declare the type explicitly at the boundary** → [[languages/09-kotlin/02-null-safety|null safety]].

**2. SAM conversion.** A Java single-abstract-method interface accepts a lambda:

```kotlin
button.setOnClickListener { doThing() }
```

A fragment leaning on a Java button type defined elsewhere. The lambda-models-as-one-callback count is $1$ call in the diagram script; what a real platform type does at runtime on a given framework version stays labelled `[reference]` beyond the modelled trace, exactly as [[languages/09-kotlin/02-null-safety|lesson 02]] left it.

## Java interop: annotations for Kotlin called from Java
<!-- bite: d620ea7f-e782-4dc8-9c7b-24818a974d44 -->

**Calling Kotlin from Java** needs more care, and these annotations exist for it:

```kotlin
@JvmStatic          // companion function → a real static method
@JvmOverloads       // generates overloads for default arguments (Java has none)
@JvmName("check")   // rename in the bytecode
@JvmField           // expose the field directly, no getter
@Throws(IOException::class)   // declare a checked exception Java can catch
```

Labelled fragments: each spelling names the bytecode shape Java callers get, none of it compiled or run here. The modelled arity is the one to remember — one defaulted parameter gives a Java caller $2$ callable shapes under `@JvmOverloads`, with the argument and without it.

## Java interop: the overload and exception spellings
<!-- bite: fde992d3-fe73-4ca2-bee7-8fc364771dcf -->

**`@JvmOverloads` is the one you'll need most** — Java callers can't use default arguments, so without it they must pass every parameter. **Essential on custom Android Views**, whose constructors are called from XML: constructors are the extreme case of the same rule, because XML cannot pass arguments the annotation did not generate.

**Kotlin has no checked exceptions**, so a Kotlin function that throws `IOException` looks safe to Java. `@Throws` fixes the signature — as a stated rule, labelled `[reference]` beyond the fragment spelling.

## Things that don't map
<!-- bite: 2e522134-3086-4b56-bdc2-5e35fbf6294a -->

- **Kotlin's `Nothing`** — the type of an expression that never returns. `TODO()` returns it, which is why `val x: String = TODO()` compiles
- **`Unit`** vs Java's `void` — `Unit` is a real singleton type, so it can be a generic parameter
- **Inline classes** are erased to their underlying type in Java
- **Coroutines** — a `suspend` function seen from Java takes an extra `Continuation` parameter and is unpleasant to call. **Provide a callback or `CompletableFuture` wrapper** at the boundary

Four unmapped shapes, counted as listed. Each is a stated rule from the notes, labelled `[reference]` beyond the count: no Java caller was compiled against any of them on this machine.

## Key insight
<!-- bite: 926900e2-4a49-4eb3-a448-b13b1aadbb3a -->

**Kotlin's object model is Java's with the defaults inverted** — final instead of open, non-null instead of nullable, properties instead of fields, composition (`by`) made as cheap as inheritance. Every one of those inversions is a lesson learned from twenty years of Java, and the interop annotations exist because the two must still coexist in the same codebase.

## Worked example 1: the computed badge, read by read
<!-- bite: 0a4553be-4aaf-4fde-b841-a9538455d340 -->

Trace Step 1's class one operation per line:

1. **Blank name.** `User("u1", "")` constructs — the id check passes. Reading `displayName` runs the getter: `ifBlank` finds the name blank and returns `Anonymous`.
2. **Present name.** `User("u2", "Ada")` constructs. The getter's check fails to replace, and the read returns `Ada`.
3. **Changed name.** Assigning a new `name` later changes the next read immediately, because nothing was stored.
4. **Blank id.** `User("", "Ada")` stops in `init`: the modelled `require` raises before any read can happen.

**Answer:** `Anonymous`, then `Ada` — computed on every read, guarded once at construction.

## Worked example 2: delegation, counted call by call
<!-- bite: 3087ca9d-4fff-43ad-a4ee-eb70bfb4e937 -->

Trace Step 3 over the inner store holding only user $1$:

1. **`repo.get("1")`.** The override runs first: it prints the log line, then forwards to the inner `get`. Inner count is $1$; the result's name prints as Ada.
2. **`repo.exists("9")`.** The default body calls its own `get` — which is the override again. It logs, forwards, inner count reaches $2$, gets null, and returns false.
3. **`repo.name`.** Never overridden, so the delegated property answers from the inner object directly. Inner `get` count stays $2$; the printed name is the inner repository's.

**Answer:** $5$ printed lines in order, and $2$ inner gets behind them — one per override invocation, none for the property.

## Worked example 3: crossing to Java, shape by shape
<!-- bite: 5cb6d68e-c9fa-4d35-bd43-9790f9d634d4 -->

Decide each border crossing from the sections above, one line at a time:

1. **A Java method returning a maybe-missing string.** Declared explicitly as nullable, the value is handled safely; left a platform type, the dereference compiles unchecked. That runtime step stays labelled `[reference]`, as in [[languages/09-kotlin/02-null-safety|lesson 02]].
2. **A click listener written as a lambda.** SAM conversion accepts it, because the Java interface has exactly one abstract method. Modelled as $1$ callback invocation.
3. **A Kotlin function with a defaulted parameter called from Java.** Without `@JvmOverloads`, the Java caller must pass every parameter; with it, $2$ callable shapes exist for one defaulted parameter.
4. **A Kotlin function that may throw a checked-style failure.** Without `@Throws`, Java sees an ordinary signature; with it, the declared exception is visible to catch.

**Answer:** declare types at the Kotlin-ward border, annotate at the Java-ward border — five spellings, each fixing one named mismatch.

## The Kotlin in this lesson
<!-- bite: 7147a7ed-219e-4a91-916f-140e85728974 -->

1. **Classes**: constructor parameters with `val`/`var` become properties; computed properties re-run their getter per read; `init` guards construction with `require`.
2. **Inheritance rules**: everything is final by default, `open` opts in, and `override` is mandatory — the inverse of Java's defaults.
3. **Visibility**: `public` default, `internal` for the module (Java has no equivalent), `protected` for subclasses, `private` for file or class.
4. **Interfaces**: abstract properties and defaults with no state, where a default such as `exists` costs one `get` call through whatever implementation receives it.
5. **Delegation**: `by` forwards every unoverridden member to its object (modelled: $2$ inner gets across a logged get and a default exists, $0$ for the name property); sealed, singleton `object` and `companion object` shapes recalled from [[languages/09-kotlin/03-types-and-data-classes|lesson 03]].
6. **Java interop**: platform types and SAM conversion coming one way (labelled `[reference]` beyond modelled traces); `@JvmStatic`, `@JvmOverloads`, `@JvmName`, `@JvmField` and `@Throws` as fragments going the other.

## Common pitfalls and traps
<!-- bite: d9f71087-0dd5-458c-97da-39df93dd6cd8 -->

1. **Calling a class open by habit.** Classes are final unless `open` says otherwise, and the member must be open too. An override of a non-open member is refused — that refusal is the design.
2. **Forgetting `override`.** The mandatory keyword is what turns a near-miss redeclaration into a compile error. If the compiler asks for it, the member you meant to replace exists.
3. **Expecting an interface to hold state.** Interfaces declare properties and default behaviour but store nothing; state lives in the implementing object, which is exactly what `by` forwards to.
4. **Trusting a platform type at the Java border.** `String!` compiles a dereference Kotlin cannot vouch for. Declare the boundary type explicitly, as [[languages/09-kotlin/02-null-safety|lesson 02]]'s discipline says.
5. **Forgetting `@JvmOverloads` on a Kotlin entry point Java must call.** Default arguments do not exist for Java callers, so without the annotation every parameter is mandatory — worst on XML-called view constructors.

## Check your understanding
<!-- bite: 84d27ac0-d336-4f19-a02a-98b41e130e71 -->

Try each one before you open the answer.

1. <!-- q: mcq id="17940435" -->
   `User("u1", "")` is built from Step 1's class. What should `displayName` read?

   - [ ] An empty string, because the name is empty
   - [x] `Anonymous` — the computed getter supplies it for a blank name
   - [ ] A compile error, because the name may not be blank

   <details><summary>Answer</summary>

   `Anonymous`. The getter runs on every read and `ifBlank` replaces a blank name; only a blank *id* is refused, in `init`.

   </details>

2. <!-- q: exact id="9b0c8d8a" answer="4" -->
   The visibility table names `public`, `internal`, `protected` and `private`. How many visibilities is that?

   <details><summary>Answer</summary>

   $4$ visibilities — the default, the module, subclasses, and the file or class.

   </details>

3. <!-- q: gap id="1fd2e84b" answers="internal" -->
   The visibility Java lacks — visible within the module, for library boundaries — is ___.

   <details><summary>Answer</summary>

   `internal`. It is the one of the four visibilities with no Java equivalent.

   </details>

4. <!-- q: mcq id="c1438d7e" -->
   A `LoggingRepo` delegates by `inner` and overrides only `get`. A call to its default `exists` does what, in the model?

   - [ ] Bypasses the wrapper and asks the inner object directly
   - [x] Goes through its own overridden `get`, so it logs and forwards once
   - [ ] Fails to compile, because the default was not overridden

   <details><summary>Answer</summary>

   It goes through the wrapper's own `get`. Defaults dispatch to the receiver, so overriding `get` also intercepts every default built on it — the inner count reaches $2$ after Step 3's two calls.

   </details>

5. <!-- q: open id="a41417df" -->
   A Java method returns a possibly-missing string and Kotlin code reads its length directly. Explain the risk in platform-type terms and name the fix.

   <details><summary>Answer</summary>

   Model answer: the Java return is a platform type `String!`, so Kotlin compiles the dereference without knowing whether null is possible, and a missing value then fails at runtime. Declaring the boundary type explicitly (`val s: String? = ...`) forces the null case to be handled, which is [[languages/09-kotlin/02-null-safety|lesson 02]]'s boundary discipline.

   </details>

6. <!-- q: exact id="8ee575e6" answer="2" -->
   One parameter of a Kotlin function has a default, and `@JvmOverloads` is on the function. How many callable shapes does a Java caller gain for that parameter?

   <details><summary>Answer</summary>

   $2$ shapes — with the argument and without it. Java has no default arguments, so the annotation generates the overloads.

   </details>

## Check your understanding: worked problems
<!-- bite: 63e0af33-2598-4327-a015-9cc10b7e770d -->

1. <!-- q: exact id="f1a943a1" answer="Ada" -->
   Step 1's class is given `User("u7", "Ada")`. What should `displayName` return?

   <details><summary>Answer</summary>

   `Ada` — the name is not blank, so the computed getter passes it through unchanged.

   </details>

2. <!-- q: open id="2ac9d583" -->
   A wrapper delegates by an inner repository and overrides `get` to log. Walk one default-`exists` call on a missing id through it: what prints, what the inner count becomes, and what the call returns.

   <details><summary>Answer</summary>

   Model answer: the default calls its own `get`; the override logs, forwards once, receives null, and the default returns false, log line first.

   </details>

3. <!-- q: exact id="91b0471a" answer="5" -->
   The lesson names five `@Jvm…` / `@Throws` spellings for Java callers. How many are there?

   <details><summary>Answer</summary>

   $5$ spellings — `@JvmStatic`, `@JvmOverloads`, `@JvmName`, `@JvmField` and `@Throws`, all fragments here.

   </details>

4. <!-- q: mcq id="ff0c98f9" -->
   A library wants implementation classes visible across its own source set but hidden from consumers. Which visibility, and why not the default?

   - [ ] `private`, because consumers are outside the file
   - [x] `internal`, because the module is the boundary
   - [ ] `protected`, because consumers are subclasses

   <details><summary>Answer</summary>

   `internal`. The module is the library's own boundary; `public` exports to consumers, and `private` is too narrow to share across the source set.

   </details>

## Practice — independent task
<!-- bite: c59e92d9-4f24-4e0b-a7ae-631204d0b2bc -->

1. In the Step 1 class, change the second user's name to blank and predict both printed lines before running. Then predict what building a user with a blank id does, and why.
2. In the Step 3 programme, add an `exists("1")` call to `main` and predict the full printed sequence and the inner `get` count before running.
3. List the five Java-ward annotation spellings from memory, and for each one name the caller-side problem it fixes in one short phrase.

**Done when** the predictions match what the programmes should print — `Anonymous` beside the changed name, your extended log sequence with its inner count — and you can recite the four visibilities and five annotations without looking.

## Tradeoffs, limits and extensions
<!-- bite: 3fe4c18f-f612-4cac-82bc-149f51479afc -->

Closed-by-default classes trade the freedom to extend anything for hierarchies designed to be extended, and mandatory `override` trades a few keystrokes for shadowed-member bugs becoming compile errors. Delegation by `by` trades explicit forwarding methods for a compiler-generated forward — cheap, but invisible until you count it, which is why the lesson counts it. At the Java border the trade is honesty at the edges: platform types admit Kotlin does not know, and the five annotations spell out for Java what Kotlin's defaults hide. Everything runtime-shaped there — platform-type failures on a given framework version, generated overloads, erased inline classes — stays labelled `[reference]`: fragments and modelled traces, not runs on this machine.

## Before moving on
<!-- bite: b19c9a8a-98ae-4d5a-9420-a29ae17f3eb3 -->

The badge class computes its display name and guards its id, the repository's default `exists` costs one modelled `get` per check, delegation forwards $2$ inner gets across Step 3 with none spent on the name property, and the Java border is fenced with five fragment spellings. What still has no shape is data arriving from a server: fields renamed, unknown keys added by newer servers, enums extended — and the tests that pin all of it down.

**Next:** [[languages/09-kotlin/07-serialisation-and-testing|07 — Serialisation and Testing]]. kotlinx.serialization fragments with modelled decode counts, `runTest`'s virtual clock as a stated shape, and fakes over mocks.

## Related
<!-- bite: 78511de1-b2eb-4058-82d6-db2d211fd183 -->

- [[languages/09-kotlin/02-null-safety|null safety]] — platform types
- [[languages/01-java/index|Java]] — the platform and the contrast
- [[languages/09-kotlin/03-types-and-data-classes|data and sealed classes]]

## About this lesson
<!-- bite: c370d14e-6b06-4870-bcf2-506f83ab75b1 -->

- **Not run yet:** no Kotlin compiler exists on the authoring machine (one bounded recheck: `which kotlinc kotlin` found nothing; `~/.sdkman/candidates/kotlin/*/bin/kotlinc`, `/opt/kotlin*/bin/kotlinc` and `/usr/share/kotlin/bin/kotlinc` do not exist; nothing was installed or downloaded), so the User programme, the repository programme and the delegation programme above are what they should print, modelled in `scripts/diagrams/kotlin_course.py` (a blank name reading `Anonymous` and a present name `Ada` through the computed getter, a blank id refused by the modelled `require`; `exists` true for user $1$ and false for user $9$ at one inner `get` per check; a logging wrapper forwarding $1$ inner get for its overridden call and a second for the default `exists`, $2$ in total, with the delegated `name` property spending $0$ inner gets; $5$ JVM annotation fragments with $2$ modelled overload shapes for one defaulted parameter; $4$ unmapped shapes counted) — asserted there before drawing, not observed Kotlin behaviour. Open and override refusals, platform-type runtime behaviour, SAM conversion against a real Java listener, generated overloads and inline erasure are stated as language rules or labelled `[reference]` beyond the modelled traces, not compiled or run here. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]–[[languages/09-kotlin/08-multiplatform-and-performance|lesson 08]]'s risks, ahead of any Java-boundary fixture.
- **Level:** Intermediate. Part of [[languages/09-kotlin/index|Kotlin]]: the object model, and living alongside Java. The subject stays deliberately shorter than the Java subject because the Java course covers the shared JVM; this lesson covers what Kotlin adds. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Kotlin subject's pre-conversion lesson 06 notes and subject page (reference, Aug 2026).
