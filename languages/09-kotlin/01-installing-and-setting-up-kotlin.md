---
id: b4a314d6-1480-48eb-b472-32cd3082852b
---

# Installing and Setting Up Kotlin

**Setting up Kotlin means installing a Java Development Kit and the Kotlin compiler, compiling a first file to a program the JVM runs, and opening your work in IntelliJ IDEA, so every later lesson runs the same way on your machine.**

## Before you start
<!-- bite: ee13bb16-8271-4602-935c-9c878d8ef1c7 -->

You should already be able to write a small program with variables, choices, loops and functions, and run a command in a terminal. [[programming-fundamentals/index|Programming Fundamentals]] covers those shared ideas if you need them again; [[languages/09-kotlin/00-introduction|00 — Introduction to Kotlin]] said what Kotlin is for. No Kotlin is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install a JDK and the Kotlin compiler on Windows, macOS or Linux, and record the versions you got.
2. Compile and run a Kotlin file from the terminal, and run it from IntelliJ IDEA.
3. Predict what the greet program and the User copy program print.
4. Say what Kotlin keeps from Java and what it changes, and what it does not fix.

## What Kotlin is
<!-- bite: fa1284b7-9814-4977-8cda-e0a5419aa261 -->

What does a Java programmer gain by changing the language but keeping the platform? Kotlin is the answer JetBrains built: **a language for the Java Virtual Machine that fixes Java's ergonomics without abandoning its libraries.** Google made it Android's official language in 2017 and "Kotlin-first" in 2019, so new Android code is essentially all Kotlin. It is also used on servers (Ktor, Spring Boot) and for sharing code across platforms with [[mobile/14-native-vs-cross-platform|Kotlin Multiplatform]].

Its design goal is concise, null-safe code that is **100% interoperable with Java**: Kotlin calls Java and Java calls Kotlin in the same project. Because Kotlin compiles to JVM bytecode, setting it up means two things: a **JDK** (Java Development Kit), which brings the JVM, and the **Kotlin compiler**, `kotlinc`.

## Think of it like this
<!-- bite: 728f1f01-5182-416e-ac74-0bd82a55b1a6 -->

Think of learning a new dialect of a language you already speak fluently, to use with the same traders in the same market. The market, its roads and its opening hours stay exactly as they were. What changes is how you ask: shorter sentences, a clearer warning when a price is missing, and fresh words for jobs the old dialect made clumsy. Nobody has to rebuild the market to speak the new dialect.

**Where the analogy stops working.** A dialect never changes a market's foundations. Kotlin still runs on the Java Virtual Machine, so startup time, memory use and garbage-collection pauses belong to that platform, and a Java library's missing-value habits cross the border unchanged.

## Where we stopped
<!-- bite: 9eb84c18-3d82-4564-9d79-074f1eed7639 -->

Nothing exists yet, and maybe no JDK or Kotlin either. By the end of this lesson, a folder called `kotlin-course/` will hold `hello.kt` and `user.kt`, each compiled and run from the terminal and from IntelliJ IDEA. The early lessons are standalone snippets: each one is a file you save in `kotlin-course/` and run the same way.

## Terms used in this lesson
<!-- bite: a635b8c4-8454-48f8-856e-23d2f3d8ce8e -->

1. **JVM (Java Virtual Machine)**: The platform Java programs run on. Kotlin compiles to the same bytecode, so the libraries, memory model and garbage collection underneath carry over.
2. **JDK (Java Development Kit)**: The JVM plus Java's tools. Kotlin needs one to run what it compiles.
3. **`kotlinc`**: The Kotlin compiler's command. It turns `.kt` files into a `.jar` the JVM runs.
4. **Gradle**: The build tool real Kotlin projects use, declared in `build.gradle.kts`; `./gradlew` is its wrapper inside a project.
5. **`val` and `var`**: An immutable binding (cannot be reassigned) and a mutable one. The convention is to prefer `val`.
6. **`data class`**: A class whose `equals`, `hashCode`, `toString` and `copy` are generated from its fields.

## Step 1: Install a JDK and the Kotlin compiler
<!-- bite: eb3e792e-9f4e-4e5c-9b2a-6aee53512b7e -->

First check, do not assume: run `java -version` and `kotlinc -version`. If both print, go straight to step 2. Otherwise install what is missing — a JDK first (version 17 or newer; 21 is the current long-term release), then Kotlin:

- **macOS:** `brew install openjdk@21 kotlin` with [Homebrew](https://brew.sh).
- **Linux, macOS or WSL:** [SDKMAN](https://sdkman.io) installs both and keeps them updated:

```bash
curl -s "https://get.sdkman.io" | bash      # then open a new terminal
sdk install java 21-tem
sdk install kotlin
```

  (On Fedora or Ubuntu the JDK can also come from the system: `sudo dnf install java-21-openjdk-devel` or `sudo apt install openjdk-21-jdk`.)
- **Windows:** `winget install EclipseAdoptium.Temurin.21.JDK`, then the Kotlin compiler with [Scoop](https://scoop.sh) (`scoop install kotlin`), or the zip from Kotlin's GitHub releases with its `bin` folder added to `PATH`.

Open a **new** terminal afterwards and run both version commands again.

**Done when** a new terminal prints a version for both `java -version` and `kotlinc -version`.

## Step 2: Record your versions, and what each version brought
<!-- bite: 0a1c3a8b-7786-4558-a2a5-bc5d166f9d77 -->

```bash
java -version
kotlinc -version
```

Write both lines down: later claims about what compiles are claims about *those* tools. The authoring machine had `openjdk version "21.0.13.1"` and no Kotlin. Kotlin has changed in a few big steps:

| Version | Brought |
|---|---|
| 1.0 (2016) | the first stable release |
| 1.3 (2018) | **coroutines** stable |
| 1.5 (2021) | value classes, sealed interfaces |
| 1.9 (2023) | `data object`, `entries` for enums |
| 2.0 (2024) | **the K2 compiler**: faster builds, one front end for every platform |

**Done when** both version lines are written down and you can name the version that made coroutines stable.

## Step 3: Set up your editor: IntelliJ IDEA
<!-- bite: e9434406-0481-40ef-b868-3703387144ad -->

Kotlin is made by JetBrains, and its best editor is theirs: **IntelliJ IDEA** (the free edition is enough), or **Android Studio** for Android apps, which is built on it. VS Code's Kotlin support is much thinner.

1. Install IntelliJ IDEA from [jetbrains.com/idea](https://www.jetbrains.com/idea/) (or with the JetBrains Toolbox app). Kotlin support is built in.
2. Open the `kotlin-course/` folder from step 4 once it exists: **File → Open…**. When asked for a JDK, pick the one from step 1.

A short tour:

- **Project** (left): your files.
- **Run icon** (green ▶ in the margin beside `fun main`): compiles and runs that file, with the output in the **Run** panel at the bottom.
- **Problems** (`Alt+6`, macOS `Cmd+6`): errors and warnings as you type.
- **Terminal** (`Alt+F12`, macOS `Option+F12`): opens inside `kotlin-course/`.
- **Java-to-Kotlin converter**: paste Java into a `.kt` file and IntelliJ offers to convert it — useful for learning.

**Done when** IntelliJ has `kotlin-course/` open with your JDK selected, and its terminal starts there.

## Step 4: Compile and run your first file
<!-- bite: 0c47e4b2-8eda-4bcf-bb93-0acc848242b0 -->

```bash
mkdir kotlin-course && cd kotlin-course
```

Save this as `hello.kt`:

```kotlin
fun greet(name: String, greeting: String = "Hello"): String = "$greeting, $name"

fun main() {
    println(greet("Ada"))
    println(greet(name = "Ada", greeting = "Hi"))
}
```

```bash
kotlinc hello.kt -include-runtime -d hello.jar
java -jar hello.jar
```

`kotlinc` compiles to `hello.jar`, and `-include-runtime` packs Kotlin's own library into it so plain `java` can run it. Predict both lines first: the first call omits `greeting`, so the default supplies it; the second names both arguments. Then run it a second way: the green ▶ beside `fun main` in IntelliJ.

**Done when** both ways should print `Hello, Ada` then `Hi, Ada`.

## Step 5: A data class, copied
<!-- bite: 44aeb707-fc68-4fec-8998-6271d1c0012b -->

Save this as `user.kt` and predict all three printed lines on paper first:

```kotlin
data class User(val id: String, val name: String, val age: Int)

fun main() {
    val u = User("1", "Ada", 36)
    val older = u.copy(age = 37)
    println(older.age)
    println(u.age)
    val (id, name, _) = u
    println("$id $name")
}
```

```bash
kotlinc user.kt -include-runtime -d user.jar && java -jar user.jar
```

**`data class` generates `equals`, `hashCode`, `toString`, `copy` and the `componentN` functions** that make `val (id, name, _) = u` work. The Java equivalent runs to dozens of lines and gets `equals`/`hashCode` wrong regularly; Java records cover some of it now, but `copy` with named arguments is still better.

**Done when** the program should print `37`, then `36`, then `1 Ada`.

## The syntax, briefly
<!-- bite: 5f1a2e29-857e-4983-9f5b-e9ad0cb33408 -->

```kotlin
val x = 5              // immutable — prefer this
var y = 5              // mutable

val result = when (status) {     // an expression; status is a Status defined elsewhere
    Status.ACTIVE -> "running"
    Status.CLOSED -> "done"
}
```

**`val` over `var` is the strong convention** — and unlike Java's `final`, it is short enough that people actually use it. The types of `x` and `y` are inferred from the values. **Everything is an expression**: `if`, `when` and `try` all return values, so there is no ternary operator and no assigning in every branch. The `when` above (a fragment: `Status` lives elsewhere) returns its text straight into `result`.

## What transfers from Java
<!-- bite: 9514c152-ef84-4083-8509-8da2462a2886 -->

**A great deal.** The JVM, the memory model, garbage collection, the collections framework, the whole library ecosystem and most of the tooling → [[languages/01-java/index|the Java course]]. **What Kotlin changes is the language surface**, not the platform:

| Java | Kotlin |
|---|---|
| `null` everywhere | **Nullability in the type system** |
| Getters, setters, boilerplate | Properties, `data class` |
| Checked exceptions | None |
| Statements | **Expressions** — `if`, `when`, `try` all return values |
| Threads, `CompletableFuture` | **Coroutines** |
| Utility classes | **Extension functions** |

![The Kotlin and JVM map: hello.kt snippets and unchanged Java sources both compile to JVM bytecode, Gradle with the Kotlin DSL builds and tests with dependency versions kept in one catalogue file, and the JVM runs both languages with garbage collection and the memory model carried over from Java](images/kt-toolchain-jvm.svg)

Real projects build with **Gradle** and its Kotlin build file, `build.gradle.kts`: IntelliJ's **New Project → Kotlin → Gradle** makes one, with `./gradlew build` and `./gradlew test` inside. The early lessons need only `kotlinc`.

## Worked example 1: the greeting, call by call
<!-- bite: d1e5caaf-3b24-4854-983f-ac49e31cc5c2 -->

Trace the two calls from step 4, one substitution at a time:

1. `greet("Ada")` — only `name` is given, so `greeting` takes its default: `Hello`.
2. The template `"$greeting, $name"` builds `Hello, Ada`.
3. `greet(name = "Ada", greeting = "Hi")` — named arguments fill both parameters explicitly, in any order.
4. The template builds `Hi, Ada`.

**Answer:** the default supplies the word the caller omits, and named arguments make every value's parameter visible at the call.

## Worked example 2: which side of the transfer table?
<!-- bite: a9f42847-c5d3-4b0b-a234-78c198545119 -->

Three complaints land on the same desk. Decide each one from the table, one line at a time:

1. "Our JVM service still pauses for garbage collection." — **Platform, unchanged.** No row in the table touches it.
2. "A missing value crashed code that never checked for one." — **Surface, changed.** Nullability moves into the type system, which is the next lesson's whole subject.
3. "Every data holder needs forty lines of getters, setters and equality." — **Surface, changed.** Properties and `data class` generate that boilerplate.

## Worked example 3: the User copy, field by field
<!-- bite: e3e0b200-f25b-4f6f-894b-46ed9482c2c5 -->

Start from `User("1", "Ada", 36)`, one operation per line:

1. `u.copy(age = 37)` copies the three fields, then changes only the named one: age 36 → 37.
2. `older.age` is 37, because the copy carries the new value.
3. `u.age` is still 36, because `copy` never touches the original.
4. `val (id, name, _) = u` reads fields in declaration order: `id` is `1`, `name` is `Ada`, the rest is discarded.

**Answer:** 37 for the copy, 36 for the original, `1 Ada` for the destructured pair.

## The Kotlin in this lesson
<!-- bite: b323c4fd-6799-41cd-ad3c-c68a2f860931 -->

1. **`java -version`, `kotlinc -version`**: The check-and-record habit.
2. **`kotlinc file.kt -include-runtime -d file.jar` then `java -jar file.jar`**: Compile one file and run it on the JVM.
3. **Expression bodies and default arguments**: `fun greet(...): String = "$greeting, $name"`.
4. **`data class` and `copy`**: generated equality and printing, and an immutable update.
5. **`val` first, `when` as an expression**: the two habits that remove most of Java's ceremony.

## Common pitfalls and traps
<!-- bite: da0cddc4-a2c2-4c87-a8a7-4da1783ba368 -->

1. **Installing Kotlin without a JDK.** `kotlinc` and `java -jar` both need one. Install the JDK first.
2. **Leaving out `-include-runtime`.** The jar then lacks Kotlin's library, and `java -jar` fails with `NoClassDefFoundError: kotlin/jvm/internal/Intrinsics`.
3. **Expecting Kotlin to fix platform costs.** Startup time, memory and garbage-collection pauses are the JVM's, carried over unchanged.
4. **Reaching for `var` by habit.** `val` first; `var` only where a value really changes.
5. **Running `./gradlew` outside a project.** The wrapper exists only inside a folder a Gradle project created.

## Check your understanding
<!-- bite: f52c902d-6093-44f0-84c1-8ba254363c72 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1d743510" -->
   Kotlin code runs on which platform, shared with Java?

   - [ ] A new runtime that replaces the JVM
   - [x] The JVM — same bytecode, libraries, memory model and garbage collection
   - [ ] Only inside Android Studio, with no other runtime

   <details><summary>Answer</summary>

   The JVM. Kotlin changes the language surface; the platform underneath — bytecode, libraries, GC and tooling — transfers from Java. That is why setting up Kotlin starts with a JDK.

   </details>

2. <!-- q: exact id="9e25de4b" answer="2.0" accept="2|2.0|Kotlin 2.0" -->
   Which Kotlin version brought the K2 compiler?

   <details><summary>Answer</summary>

   Kotlin 2.0, in 2024: faster builds and one compiler front end shared by every platform Kotlin targets.

   </details>

3. <!-- q: gap id="2f88d6b3" answers="val" -->
   The strong convention prefers an immutable ___ binding over a mutable one.

   <details><summary>Answer</summary>

   `val`. It is the declaration people actually use because, unlike Java's `final`, it is short.

   </details>

4. <!-- q: mcq id="0ae3421b" -->
   You compiled `hello.kt` with `kotlinc hello.kt -include-runtime -d hello.jar`. Which command runs it?

   - [ ] `kotlinc hello.jar`
   - [x] `java -jar hello.jar`
   - [ ] `./gradlew hello.jar`

   <details><summary>Answer</summary>

   `java -jar hello.jar`. Kotlin compiled to JVM bytecode, so the JVM from your JDK runs it, with Kotlin's library packed inside by `-include-runtime`.

   </details>

5. <!-- q: open id="ed4e5848" -->
   Why could a Java team adopt Kotlin gradually instead of rewriting everything at once?

   <details><summary>Answer</summary>

   Model answer: the languages are 100% interoperable in one project, so Java and Kotlin sources compile side by side to the same JVM bytecode and call each other. A team converts file by file and keeps the libraries, tooling and platform it already has.

   </details>

6. <!-- q: exact id="23633d75" answer="37" -->
   `val u = User("1", "Ada", 36)` and `val older = u.copy(age = 37)`. What should `older.age` be?

   <details><summary>Answer</summary>

   37 — the copy carries the named change. The original `u` stays at 36; `copy` never changes it.

   </details>

## Check your understanding: worked problems
<!-- bite: 49bc5414-c269-4258-9ce0-2321a483cb54 -->

1. <!-- q: exact id="02fe3261" answer="Hello, Bola" accept="Hello,Bola" -->
   `greet` has a default greeting of `Hello`. What should `greet("Bola")` return?

   <details><summary>Answer</summary>

   `Hello, Bola` — the caller supplies only the name, so the default greeting fills the template.

   </details>

2. <!-- q: exact id="301d5212" answer="40" -->
   A user starts at age 36 and `copy(age = 40)` makes a second value. What age should the copy show?

   <details><summary>Answer</summary>

   40 — the one named field changes; the 36 original is untouched.

   </details>

3. <!-- q: mcq id="2d214b0c" -->
   `java -jar hello.jar` fails with `NoClassDefFoundError: kotlin/jvm/internal/Intrinsics`. What was left out?

   - [x] `-include-runtime` when compiling
   - [ ] The JDK
   - [ ] A `build.gradle.kts` file

   <details><summary>Answer</summary>

   `-include-runtime`. Without it the jar holds your code but not Kotlin's own library, so the JVM cannot find Kotlin's classes. (With no JDK at all, `java` itself would be "command not found".)

   </details>

4. <!-- q: open id="60c967da" -->
   A colleague says: "Kotlin is faster to write, so our garbage-collection pauses will shrink." Correct them in two sentences from the transfer table.

   <details><summary>Answer</summary>

   Model answer: the table changes the language surface, not the platform, and garbage collection belongs to the JVM underneath. Writing shorter code leaves startup, memory footprint and collection pauses exactly where Java left them.

   </details>

## Practice — independent task
<!-- bite: c49ae630-3ca6-414b-8f47-d3e95fef2f87 -->

1. Record your `java -version` and `kotlinc -version` lines in a note in `kotlin-course/`.
2. In `hello.kt`, change the name to your own, predict both printed lines on paper, then run it from the terminal and from IntelliJ and compare.
3. In `user.kt`, choose an age change of your own, predict both ages and the destructured line, then run and compare.
4. Compile `hello.kt` once without `-include-runtime`, run the jar, and read the error.

**Done when** both version lines are written down, both programs print the lines you predicted, you have seen the missing-runtime error and can say what fixes it, and you can classify three changes from the transfer table as platform or surface without looking.

## Your project so far
<!-- bite: a91e9fdf-484f-45b0-834d-fd612d7159ce -->

```text
kotlin-course/
├── hello.kt                ← lesson 01: greet with a default argument and named arguments
└── user.kt                 ← lesson 01: a data class, copied and destructured
```

The `.jar` files are build output, not source; `kotlinc` remakes them. IntelliJ also adds a hidden `.idea/` folder of its own settings.

## Tradeoffs, limits and extensions
<!-- bite: 11de1232-be23-4660-8eea-442606e93b4d -->

**Kotlin is Java's ecosystem with twenty years of language-design hindsight applied to the syntax.** Everything about the platform transfers; what changes is that null is in the type system, boilerplate is generated, everything is an expression, and concurrency is coroutines instead of threads. Knowing Java makes Kotlin quickly familiar — the part that takes longest to learn properly is coroutines.

What it doesn't fix: **it's still the JVM** (startup time, memory footprint, garbage-collection pauses → [[languages/01-java/index|the Java course]]); **Gradle is still Gradle**, the most-complained-about part of Android development (use version catalogs, `libs.versions.toml`, to keep dependencies sane); **compile times are slower than Java's**, especially with annotation processing (KSP is faster than kapt — use it); and **null safety stops at the Java boundary**, where platform types (`String!`) can still throw a NullPointerException.

## Before moving on
<!-- bite: e5b7b2ed-56ce-4674-9374-5b200fafc75c -->

A JDK and Kotlin are installed and recorded, `kotlin-course/` is open in IntelliJ, the greet program runs on defaults and named arguments, and the User program copies without changing the original. One inherited Java habit survives all of that: a value that might be missing, passed around as an ordinary value until something uses it. Kotlin's answer to that habit is the next lesson's whole subject.

**Next:** [[languages/09-kotlin/02-null-safety|02 — Null Safety]]. Nullability in the type system, the safe-call, Elvis and smart-cast toolkit, and the platform-type hole at the Java boundary.

## Related
<!-- bite: 11d6e58c-58ec-4cab-b656-6ead83a45331 -->

- [[languages/09-kotlin/00-introduction|Introduction to Kotlin]] — what Kotlin is for, and the route through this subject
- [[languages/09-kotlin/index|the Kotlin course]]
- [[languages/01-java/index|Java]] — the platform underneath, and it still applies
- [[mobile/frameworks/android/index|Android]] — the main destination

## About this lesson
<!-- bite: fcfc9dff-e3aa-41fe-98f3-f687055500c7 -->

- **Not run yet:** the authoring machine has a JDK (`openjdk version "21.0.13.1"`) but no Kotlin compiler, so `hello.kt` and `user.kt` are what they should print (`Hello, Ada` / `Hi, Ada`; `37`, `36`, `1 Ada`), not what they printed; those values are asserted in `scripts/diagrams/kotlin_course.py`. The install commands for each system and the IntelliJ steps are instructions for your machine, written from each tool's documentation.
- **Level:** Beginner. Installing a JDK and Kotlin, compiling and running a first file, IntelliJ set up to match, and what Kotlin keeps from Java and what it changes.

*Sources: kotlinlang.org (command-line compiler, "What's new" pages), sdkman.io, the IntelliJ IDEA documentation.*
