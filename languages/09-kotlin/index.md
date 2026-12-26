# Kotlin

## What Kotlin is

**Kotlin is a programming language for Android apps, and the one Google recommends.** It runs everywhere Java runs, with shorter and safer code.

**Java's ecosystem with twenty years of language-design hindsight applied to the syntax.** Android's official language since 2017, Kotlin-first since 2019.

> **The one idea:** Kotlin inverts Java's defaults — **final instead of open, non-null instead of nullable, properties instead of fields, expressions instead of statements, coroutines instead of threads.** Every inversion is a lesson from twenty years of Java, and the platform underneath is unchanged.

## By the end you'll be able to

- use Kotlin's null safety instead of fighting it;
- model data with data classes and sealed hierarchies;
- write idiomatic functions, extension functions and scope functions;
- write coroutines and Flows with structured concurrency;
- call Java from Kotlin and Kotlin from Java;
- serialise JSON, test Kotlin code, and share code across platforms.

## Lessons

**02 and 05 are the load-bearing ones.** Null safety is what Kotlin is known for; coroutines are what takes longest to learn properly.

- [[languages/09-kotlin/00-introduction|00 — Introduction to Kotlin]] — what the language is for and the route through the subject, before lesson 01.
1. [[languages/09-kotlin/01-installing-and-setting-up-kotlin|01 — Installing and Setting Up Kotlin]] — install a JDK and Kotlin on any system, IntelliJ IDEA, compile and run a first file, what transfers from Java (most of it), what changes, and Gradle
2. [[languages/09-kotlin/02-null-safety|02 — Null Safety]] — nullability in the type system, the safe-call/Elvis/smart-cast toolkit, and **platform types, which is the hole**
3. [[languages/09-kotlin/03-types-and-data-classes|03 — Types, Data Classes and Sealed Hierarchies]] — `data class`, **sealed hierarchies and exhaustive `when` (the highest-value pattern here)**, `value class`, and variance
4. [[languages/09-kotlin/04-functions-and-idioms|04 — Functions and Idioms]] — **extension functions**, the five scope functions demystified, `inline`, and the collection API
5. [[languages/09-kotlin/05-coroutines-and-flow|05 — Coroutines and Flow]] — **the most important lesson here.** Structured concurrency, dispatchers, cooperative cancellation, `StateFlow` vs `SharedFlow`
6. [[languages/09-kotlin/06-classes-objects-and-interop|06 — Classes, Objects and Java Interop]] — the object model, `by` delegation, and the `@Jvm*` annotations Java callers need
7. [[languages/09-kotlin/07-serialisation-and-testing|07 — Serialisation and Testing]] — kotlinx.serialization (**and why `ignoreUnknownKeys` isn't optional**), `runTest`'s virtual clock, Turbine, and fakes over mocks
8. [[languages/09-kotlin/08-multiplatform-and-performance|08 — Multiplatform and Performance]] — KMP's bet, and where Kotlin's costs actually are

**Capstone project — kt-till**

9. [[languages/09-kotlin/09-capstone-1-orders-and-serialisation|09 — Capstone 1: Orders and Serialisation]] — `Dish`, `OrderStatus`, `Order` with `@Serializable`, null-safe by construction
10. [[languages/09-kotlin/10-capstone-2-coroutines-and-persistence|10 — Capstone 2: Coroutines and Persistence]] — `OrderService`, coroutine status changes, `SupervisorJob`, `Dispatchers.IO`
11. [[languages/09-kotlin/11-capstone-3-report-and-interop|11 — Capstone 3: Report and Interop]] — `ShiftReport`, `@JvmName` Java seam, finished program

## If you only take three things

1. **Model state as a sealed hierarchy**, so the compiler forces you to handle every case ([[languages/09-kotlin/03-types-and-data-classes|03]]).
2. **Never swallow `CancellationException`** in a generic catch — it breaks structured concurrency ([[languages/09-kotlin/05-coroutines-and-flow|05]]).
3. **`ignoreUnknownKeys = true`**, or adding a field to your API crashes every installed app ([[languages/09-kotlin/07-serialisation-and-testing|07]]).

## About this subject

- **Level:** intermediate. Read the [[languages/01-java/index|Java course]] first: it covers the JVM, garbage collection, the memory model and the collections framework, which apply to Kotlin unchanged. This subject covers what Kotlin adds. Written alongside the [[mobile/index|mobile]] subject.
- **Checked:** no Kotlin compiler was available, so the programmes were written but not run, and each is labelled that way. Every counted claim was checked by the script that draws its picture. Coroutine scheduling is shown as worked state traces; Android and multiplatform code is labelled as fragments.
- **Nothing outstanding:** the lessons, the kt-till capstone project (09–11) and the interview bank are all written — each labelled as not run, since no Kotlin compiler was available on the authoring machine.

## Related
- [[languages/01-java/index|Java]] — the platform underneath, and it still applies
- [[mobile/frameworks/android/index|Android]] — the main destination
- [[mobile/index|mobile]] — the course this was written alongside
- [[languages/09-kotlin/interview/index|Kotlin Interview Questions]] — three rounds: null safety and data modelling; coroutines and Flow; interop, multiplatform and performance
- [[languages/index|languages]] · [[languages/projects|projects]]
