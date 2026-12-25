---
id: 891bed3b-cdde-430d-a42c-3f681c2402e9
---

# Multiplatform and Performance

**Kotlin Multiplatform shares logic across platforms with native UIs, and Kotlin's costs sit on top of the JVM.**

## Before you start
<!-- bite: d010fd43-135b-45b6-8648-74ffa43e44c6 -->

You should already be able to collect a cold Flow and name a fake-backed test fragment from [[languages/09-kotlin/07-serialisation-and-testing|07 — Serialisation and Testing]], and to say what boxing and a value class are from the threads of [[languages/09-kotlin/03-types-and-data-classes|lesson 03]] and [[languages/09-kotlin/04-functions-and-idioms|lesson 04]], because the cost accounting at the end of this lesson leans on both.

After this lesson you will be able to:

1. Fan one `expect` declaration out to its shown `actual` shapes on paper, and say which source sets the lesson names.
2. List the shared ecosystem and the four frictions at the original's depth, labelled as reference claims.
3. Count the five named overheads and three named free things, with modelled counts for boxing, lambda allocation, intermediate collections and `copy`.
4. State the compile-time and Android-specific advice as advice to verify on your own target — measure on the target, never quoted from here.

The fan-out and the cost counts below are modelled in Python beside their rules; every platform spelling is a labelled fragment, and no build, benchmark or device was touched on the authoring machine (see "About this lesson").

## What multiplatform sharing and performance are
<!-- bite: c78f340d-8805-4a18-beef-993902b8719c -->

But the same logic — networking, storage, rules — now has to live on Android and on iOS at once. Writing all of it twice doubles the surface where bugs breed, while writing the whole app in one cross-platform UI toolkit gives up the native feel. Multiplatform Kotlin is the middle answer: share the logic in Kotlin, keep each screen native. And performance is the second question that follows any sharing story: what does the language itself cost, on top of the platform it already runs on?

## Think of it like this
<!-- bite: 79bef666-49eb-4b7c-bd6a-3545bfa0fa66 -->

Think of a restaurant group with one shared kitchen manual and two dining rooms. The recipes, stock lists and prep rules are written once, in one binder both kitchens follow. Each dining room keeps its own front-of-house staff, its own menu cards and its own way of taking orders, because that is the part guests actually experience. The saving is real but partial: nobody pretends the two dining rooms became one.

**Where the analogy stops working.** A shared manual is read by two kitchens that already speak the same language. Shared Kotlin has to be translated at a border — declared once in common code, then supplied per platform — and the translation is only as smooth as the tooling between the two worlds. The friction list below is that border, item by item.

## Where we stopped
<!-- bite: fa37c3e0-ee81-4a01-83d4-7c86f8917db0 -->

By name, the thread so far is the greet snippet and User preview, the maybe snippets, the UiState snippet, the extension, scope-function and users programmes, the modelled coroutine and delegation traces, and the serialisation and testing fragments. This lesson builds no programme file at all: the `expect` and `actual` declarations lean on Android and iOS platform types, the performance fragments lean on a JVM and devices this machine does not have, and the build advice leans on Gradle projects that were never scaffolded here. Every spelling is therefore a labelled fragment, and the fan-out and cost counts are modelled in `scripts/diagrams/kotlin_course.py`. No cumulative project folder is claimed, and nothing was built, run or measured on the authoring machine.

## Terms used in this lesson
<!-- bite: af56216f-f1e7-49bc-b4ff-f4c215b1985d -->

1. **Kotlin Multiplatform (KMP)**: Sharing logic — networking, database, business rules, view models — written once in Kotlin, while each platform keeps its own native UI.
2. **`expect` and `actual`**: The mechanism. `expect` declares a shape in common code; each platform supplies an `actual` implementation of that shape.
3. **Source set**: A named bucket of code for one target — `commonMain` for shared code, then a set per platform such as `androidMain` or `iosMain`.
4. **Boxing**: Wrapping a primitive value in an object because a generic type erased the primitive. A `List<Int>` boxes every element; an `IntArray` does not.

## Terms used in this lesson: costs and builds
<!-- bite: 20885a4a-d0a9-45e2-8e3a-261b9fa5eff9 -->

5. **Intermediate collection**: The full list a collection chain allocates at each eager step — a `map` result, then a `filter` result — before the next step reads it.
6. **Value class, revisited**: A wrapper erased to its underlying type, so at runtime it is just the wrapped value — here, one plain `String` underneath.
7. **KSP**: Kotlin Symbol Processing, the annotation-processing route the notes recommend over kapt, named as substantially faster for processors such as Room, Hilt and Moshi.
8. **R8**: The Android shrinker and optimiser the notes name for release builds, with keep rules flagged as the thing to test rather than trust.

## Kotlin Multiplatform
<!-- bite: 84309d7c-1fe4-4bab-886d-1a0e807c31ca -->

**Share logic, not UI.** Write networking, database, business rules and view models once in Kotlin; write the UI natively in SwiftUI and Compose.

Four source sets are named in this lesson's account: `commonMain` for the shared Kotlin — models, repositories, view models — and one platform set per target, `androidMain`, `iosMain` and `jvmMain` among them. That is the whole geography: shared code in the middle, platform code at the named edges, and the next section is the bridge between them.

## Step 1: fan the `expect` declaration out on paper
<!-- bite: 06f6288f-5041-4b91-b9e3-77f37b696e2c -->

Predict the fan-out before the picture: one `expect` declaration with one member, and an `actual` supplied for each of the two shown platforms. The spellings are fragments leaning on platform types defined elsewhere:

```kotlin
// commonMain
expect class Platform { val name: String }

// androidMain
actual class Platform { actual val name = "Android ${Build.VERSION.SDK_INT}" }

// iosMain
actual class Platform { actual val name = UIDevice.currentDevice.systemName() }
```

**Done when** your prediction fans the single declared member — $1$ `name` — out to $2$ shown actuals, one per platform fragment, giving $3$ declarations in the trace between the promise and its two deliveries, and you can say which side each fragment belongs to: `Build` on Android, `UIDevice` on iOS, neither in common code.

## Seeing the expect and actual fan-out
<!-- bite: 0a4ab0f3-53f3-4013-912a-2b6478c85faf -->

![Expect and actual platform fan-out drawn as labelled fragments: common code declares one expect Platform shape with a single name member, the androidMain actual and the iosMain actual each supply that shape for their platform as fragments, and shared logic lives in commonMain beside the listed jvmMain platform set](images/kt-expect-actual-fanout.svg)

## Kotlin Multiplatform: the mechanism and the ecosystem
<!-- bite: 0bb0ce21-a5b4-4ab3-a560-d85b251d777d -->

**`expect`/`actual` is the mechanism** — declare the shape in common code, implement per platform.

**The ecosystem:** Ktor (networking), SQLDelight or Room KMP (database), kotlinx.serialization, kotlinx.coroutines, Koin (dependency injection). **All multiplatform, all mature enough** — as the notes state it, labelled `[reference]` here: this lesson builds with none of the five, so the list is the original's geography of the shared stack, not a verified shopping list, and each entry wants checking against the version your own project would pin.

## Kotlin Multiplatform: why the middle option, honestly
<!-- bite: e27d3b05-148a-405e-ab74-ae3535aee607 -->

**Why it's the interesting middle option:** the UI stays genuinely native on both platforms, and **adoption is incremental** — add a shared module to an existing app rather than rewriting → [[mobile/14-native-vs-cross-platform|native vs cross-platform]].

**The friction, honestly:**

- **Swift interop is workable, not seamless.** Kotlin sealed classes, generics and `suspend` functions don't map cleanly to Swift. SKIE improves this significantly; the raw experience is clunkier
- **iOS developers must build Kotlin**, which means Gradle in their workflow
- **You still write two UIs**, so the saving is smaller than Flutter's
- **Tooling is younger** — debugging shared code from Xcode is improving but not effortless

Four frictions, counted as listed, all stated claims from the notes at their original depth and labelled `[reference]`: no Swift caller, Xcode session or Gradle build was exercised here, and how clunky any of it feels on your toolchain is a check-and-record item for your own machine, in the same spirit as [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]'s version strings.

## Kotlin Multiplatform: Compose Multiplatform is a different bet
<!-- bite: 924dd342-0633-4c4e-8555-b15d26910978 -->

**Compose Multiplatform** shares UI too, including on iOS. **Stable, and a different bet** — you're back to non-native widgets, so it's Flutter's trade with Kotlin's language.

Kept as the original's framing, labelled `[reference]`: the moment the UI is shared too, the middle-option argument — logic shared, screens native — has been traded away for a single UI toolkit, and the comparison to weigh is Flutter's, not the shared-logic case above.

## Performance
<!-- bite: 9ea7fa03-a8d4-476c-b8f5-0c27934c4611 -->

**It's the JVM, so [[languages/01-java/index|everything in the Java course]] applies** — GC, JIT, escape analysis, the memory model. Kotlin's own costs are on top of that.

**Where Kotlin adds overhead:**

**1. Boxing from generics.** JVM generics are erased, so `List<Int>` boxes every element into `Integer`. **Use `IntArray` rather than `List<Int>`** in hot numeric code.

**2. Lambdas that aren't inlined.** A non-inline higher-order function allocates a `Function` object per call. **Standard-library collection operations are `inline`**, so `map`/`filter` don't allocate the lambda — but your own higher-order functions do unless you mark them.

## Performance: intermediates, null checks and `copy`
<!-- bite: e52c7be2-c568-473a-bd0b-ace56fce6756 -->

**3. Intermediate collections.** `list.map { }.filter { }.take(5)` allocates a full list per step. **`asSequence()` makes it lazy** and short-circuits — worth it on large collections, slower on small ones.

**4. Null checks.** The compiler inserts `Intrinsics.checkNotNull` at Java boundaries. Negligible individually, occasionally visible in a tight loop.

**5. `data class` `copy` in a loop** allocates each time.

Five overheads, counted as listed: boxing, non-inlined lambdas, intermediate collections, null checks and looped `copy`. Every runtime shape in that list is the notes' stated rule, labelled `[reference]` beyond the modelled counts in Step 2 — no profiler, allocation counter or benchmark ran here, and "slower on small ones" stays advice to measure on your target.

## Performance: the things described as free
<!-- bite: 8785cf33-dd7c-44d1-a9cf-65d7d143dc38 -->

**And the things that are free:**

- **Extension functions** — static method calls
- **`value class`** — erased to the underlying type
- **Coroutines** — a suspended coroutine is a state-machine object, far cheaper than a thread. **Thousands are fine**

Three free things, counted as listed, and the same labelling as the overheads: extension functions as static calls is [[languages/09-kotlin/04-functions-and-idioms|lesson 04]]'s stated resolution rule, the value class erasure is [[languages/09-kotlin/03-types-and-data-classes|lesson 03]]'s stated runtime shape, and the coroutine claim is a modelled count — $1{,}000$ state objects against a handful of modelled threads in the diagram script, a shape of the arithmetic rather than scheduled, timed evidence. "Far cheaper than a thread" is the original's judgement; on your target, profiling decides.

## Step 2: count the costs on paper
<!-- bite: 19c107c7-d124-496c-954c-68e9a2577af1 -->

Model each overhead as a count over a small fixture, and predict all four before checking:

1. **Boxing.** A list of $5$ integers through `List<Int>`: how many boxed elements in the model? The same five through an `IntArray`: how many?
2. **Lambdas.** A non-inline higher-order function called $3$ times: how many `Function` allocations in the model?
3. **Intermediates.** `map` then `filter` then `take(5)` over a list: how many intermediate lists does the eager model allocate before the take? The lazy-sequence model?
4. **`copy` in a loop.** Three iterations each copying: how many copies in the model?

**Done when** your predictions read $5$ boxed against $0$, $3$ lambda allocations, $2$ eager intermediates against $0$ lazy, and $3$ copies — modelled counts standing for the stated rules, with the measure-on-your-target advice attached to every one.

## Compile time
<!-- bite: 09ad3a17-83d6-432f-98f0-0212087e376c -->

**Kotlin compiles more slowly than Java**, noticeably on a large module. Stated at the original's depth and labelled `[reference]`: no module was compiled or timed here, so treat the sentence as the notes' report about large modules, and the four remedies as the actionable half:

- **Use KSP, not kapt.** KSP is substantially faster, and most annotation processors (Room, Hilt, Moshi) now support it
- **Modularise.** Gradle rebuilds only changed modules; one huge module rebuilds everything
- **The K2 compiler** (Kotlin 2.0) is meaningfully faster — be on it
- **Enable Gradle's configuration cache and build cache**

Four remedies, counted as listed. Each is a build-configuration spelling to check on your own project — processor support and cache behaviour included — never a timing claim from this machine.

## Android-specific
<!-- bite: 40530ab8-e19f-4a15-a1ba-a545428c2ae8 -->

- **R8** shrinks and optimises. **Test your release build** — R8 with reflection-based libraries can strip things you need. Keep rules matter
- **Coroutines are cheap; `Dispatchers.IO` threads are not.** It's a bounded pool; blocking it starves other work
- **Watch APK size** from dependency bloat → [[mobile/11-performance-and-battery|app size]]

Three Android-specific warnings, kept at the original's depth and labelled `[reference]`: a release build stripped by R8, a starved IO pool and an APK grown by dependencies are all things to verify on a real Android target — the lesson's own instruction is "test your release build", which no fragment here satisfies.

## Key insight
<!-- bite: 7c719d67-d48d-4f76-a04d-805e403eff67 -->

**KMP's bet is that the UI is the part worth writing twice and the logic isn't** — which is the opposite of Flutter's bet, and defensible for exactly the apps where platform feel matters. On performance, Kotlin's own costs are small and predictable (boxing, non-inlined lambdas, intermediate collections); **the JVM underneath is still the dominant factor**, and profiling beats guessing about either.

## Worked example 1: shared logic, native screens
<!-- bite: 99451c66-7d9d-4ffc-a7bb-3db356bcc86a -->

Decide, for each piece of a two-platform app, which side of the KMP bet it falls on:

1. **The networking client and its JSON parsing.** Logic, written once in common code under the shared stack — the bet's home ground.
2. **The screen that shows the parsed result.** Experience, written natively on each platform — SwiftUI on one side, Compose on the other — because that is the part worth writing twice.
3. **The platform's own name for the share.** A shape the two sides genuinely differ on, so it is declared `expect` in common code and supplied `actual` per platform — the Step 1 fan-out, counted $1$ promise to $2$ shown deliveries.

**Answer:** logic shared, screens native, differing shapes declared once and delivered per platform — and the friction list (two UIs, Gradle in the iOS workflow) is the price, stated plainly.

## Worked example 2: the five overheads, counted
<!-- bite: 6212b0d6-40e5-4898-9eec-895c89ced678 -->

Count the Step 2 fixture one operation per line:

1. **Boxing.** $5$ integers in a `List<Int>` box $5$ times in the model; the same $5$ in an `IntArray` box $0$ times.
2. **Lambda.** $3$ calls to a non-inline higher-order function allocate $3$ `Function` objects in the model; the standard-library collection operations are stated `inline`, allocating $0$ for their lambdas as a rule.
3. **Intermediates.** Eager `map` allocates $1$ list, `filter` allocates a second — $2$ before `take(5)` reads anything. The lazy model allocates $0$ intermediates over the same steps.
4. **`copy`.** $3$ loop iterations, $3$ copies.

**Answer:** $5$ against $0$, $3$, $2$ against $0$, and $3$ — small, countable shapes, with whether any of them matters at your scale left to profiling on the target.

## Worked example 3: a slow build, four levers
<!-- bite: f2420115-c4a7-4a95-b2b0-531282852cbc -->

A large module rebuilds slowly (the stated premise). Walk the four remedies in order:

1. **Annotation processing.** If the module still runs kapt, switching its processors to KSP is the named substantial win — check each processor's KSP support first.
2. **Module shape.** One huge module rebuilds everything on any change; splitting it confines rebuilds to the changed modules.
3. **Compiler generation.** Moving to the K2 compiler is the named meaningfully-faster step, a version decision for your own toolchain to record.
4. **Caches.** Gradle's configuration cache and build cache stop repeatable work being repeated.

**Answer:** processor, shape, compiler, caches — in that order — each a configuration to verify on your project, none of them a time quoted from here.

## The Kotlin in this lesson
<!-- bite: 98fcf873-1104-4f41-a4de-13b09d6ef0c7 -->

1. **Multiplatform sharing**: logic — networking, database, rules, view models — written once in `commonMain`, screens native per platform, with `expect`/`actual` declaring one shape ($1$ member) and delivering it per platform ($2$ shown actuals); four source sets and a five-entry shared ecosystem named as `[reference]` geography.
2. **The friction ledger**: Swift interop workable-not-seamless, Gradle inside the iOS workflow, two UIs to write, younger tooling — $4$ items at the original's depth, and Compose Multiplatform named as the different, UI-sharing bet.
3. **Kotlin's overheads**: boxing from erased generics, non-inlined lambda allocation, intermediate eager collections, boundary null checks and looped `copy` — $5$ named shapes, modelled counts of $5$/$0$, $3$, $2$/$0$ and $3$ standing for stated rules.
## The Kotlin in this lesson: costs, builds and Android
<!-- bite: 06a2fdfd-5574-473f-a774-1fb45c19bf54 -->

4. **The free things**: extension functions as static calls, value classes erased to their underlying type, and coroutines as state-machine objects — $3$ named shapes, the last modelled at $1{,}000$ states, all `[reference]` beyond the counts.
5. **Build time**: slower-than-Java compilation stated for large modules, with KSP over kapt, modularisation, the K2 compiler and Gradle's caches as the four check-on-your-project remedies.
6. **Android specifics**: test release builds against R8 stripping, respect the bounded IO thread pool under cheap coroutines, and watch APK size against dependency bloat — each a verify-on-target instruction.

## Common pitfalls and traps
<!-- bite: f41c2ed3-f156-43cf-a555-46461679865a -->

1. **Sharing the UI and calling it the shared-logic bet.** Compose Multiplatform is Flutter's trade, not KMP's middle option. Participant in the wrong comparison, the choice looks like a compromise instead of a bet.
2. **Quoting a cost from these pages as a measurement.** Boxing counts, allocations and compile-time speeds here are modelled shapes and stated rules. Measure on your target before optimising against any of them.
3. **Reaching for `List<Int>` in hot numeric code.** Erased generics box every element. Use `IntArray`; the model counts $5$ boxes against $0$ on the same five values.
4. **Leaving a long eager chain unexamined on large data.** Each step allocates a full intermediate. For large collections the lazy sequence short-circuits; for small ones it can cost more — measure before switching.
5. **Shipping an untested release build.** R8 with reflection-based libraries strips what it cannot see. Test the release build and keep its rules deliberately.

## Check your understanding
<!-- bite: f95025ea-db5e-4cb2-904c-4420e31ee9b8 -->

Try each one before you open the answer.

1. <!-- q: exact id="8fbdd6cb" answer="2" -->
   One `expect` declaration is supplied by the two actual fragments shown in this lesson. How many actuals is that fan-out?

   <details><summary>Answer</summary>

   $2$ actuals — Android and iOS, as labelled fragments, for the one declared-shape promise.

   </details>

2. <!-- q: mcq id="3e5bcf03" -->
   Which piece of a two-platform app does KMP's bet say to write once?

   - [ ] The screens, in a shared UI toolkit
   - [x] The logic — networking, database, rules and view models — keeping screens native
   - [ ] The platform build tools

   <details><summary>Answer</summary>

   The logic. KMP's bet is that the UI is worth writing twice and the logic is not; sharing the UI as well is Compose Multiplatform's different bet.

   </details>

3. <!-- q: gap id="ef790402" answers="boxed" -->
   A `List<Int>` holds five integers; an `IntArray` holds the same five. The list version has every element ___.

   <details><summary>Answer</summary>

   Boxed. Erased generics wrap each element in an object, while the primitive array stores the values directly — $5$ against $0$ in the model.

   </details>

4. <!-- q: exact id="dfdaec1a" answer="5" -->
   The lesson numbers five places Kotlin adds overhead on top of the JVM. How many overheads are listed?

   <details><summary>Answer</summary>

   $5$ — boxing, non-inlined lambdas, intermediate collections, null checks, and `data class` `copy` in a loop.

   </details>

5. <!-- q: open id="4dee6208" -->
   A colleague quotes this lesson's allocation counts as proof their hot loop is fine. Correct them in two sentences, naming what would replace the quotes.

   <details><summary>Answer</summary>

   Model answer: the counts are modelled shapes standing for stated rules, and no profiler or benchmark ran here, so they cannot prove anything about a real loop on a real device. Profiling the actual target workload would replace the quotes — the JVM underneath is still the dominant factor either way.

   </details>

6. <!-- q: mcq id="45263f8b" -->
   A large module's builds are slow and it still uses kapt. Which lever does the lesson name first?

   - [ ] Enabling the build cache alone
   - [x] Moving annotation processing to KSP, checking each processor supports it
   - [ ] Switching hot lists to `IntArray`

   <details><summary>Answer</summary>

   KSP over kapt, as the substantially faster processing route — with processor support checked. Caches and modularisation follow as the other named levers.

   </details>

## Check your understanding: worked problems
<!-- bite: d8f864d2-3d6f-4bbf-9a09-33e6735cb020 -->

1. <!-- q: exact id="1cc419af" answer="0" -->
   The same five integers go into an `IntArray` instead of a `List<Int>`. In the model, how many elements are boxed?

   <details><summary>Answer</summary>

   $0$ boxed — the primitive array stores values directly, against $5$ boxes for the generic list.

   </details>

2. <!-- q: exact id="315aeec7" answer="2" -->
   An eager `map` then `filter` then `take(5)` chain runs over a list, then the same steps run lazily as a sequence. How many intermediate lists does the eager model allocate before the `take`?

   <details><summary>Answer</summary>

   $2$ intermediates — one full list from the `map`, one from the `filter`. The lazy model allocates $0$.

   </details>

3. <!-- q: exact id="9808d467" answer="4" -->
   The lesson names four source sets and four compile-time remedies. How many source sets are named?

   <details><summary>Answer</summary>

   $4$ source sets — `commonMain`, `androidMain`, `iosMain` and `jvmMain`.

   </details>

4. <!-- q: open id="79149615" -->
   An R8-shrunk release build starts failing where the debug build worked, around a reflection-based library. Using only this lesson's Android-specific section, walk the diagnosis.

   <details><summary>Answer</summary>

   Model answer: R8 shrinks and optimises, and reflection-based libraries are exactly what it can strip because the needed members are only reached reflectively. The lesson's instruction is to test the release build and keep its rules deliberate — so the fix is keep rules for that library, verified against a release build on the target, not a change quoted from here.

   </details>

## Practice — independent task
<!-- bite: 0e54cebe-7253-4833-9ba2-bb7743044f4a -->

1. Invent a third platform shape of your own for the `expect` declaration — a name for a desktop or web target, say. Predict the new fan-out count and which code stays in common code, on paper.
2. Re-run Step 2's counts with $8$ integers, $5$ non-inline calls and a $3$-step eager chain. Predict boxed, allocations, intermediates and loop `copy` counts before checking the pattern.
3. For your own largest Kotlin module, list which of the four compile-time levers applies today — processor, shape, compiler generation, caches — as check-items, not assumed timings.

**Done when** the predictions match the modelled patterns — the fan-out growing by your one actual, counts scaling as $8$-against-$0$, $5$, $3$ intermediates and your loop count — and the module checklist names a lever with the evidence your machine would need to supply for each.

## Tradeoffs, limits and extensions
<!-- bite: ab8ffc05-7e14-4bdb-bd9b-304cd9d52d54 -->

The multiplatform bet trades a second UI and a younger, border-crossing toolchain for logic written once; the UI-sharing alternative trades platform feel back for a single toolkit. On performance, Kotlin's own costs are presented as small, countable shapes — and that framing is the limit as much as the claim: boxing, allocation, intermediate-list and compile-time figures here are modelled counts and stated rules, labelled `[reference]` wherever they describe runtime behaviour. Nothing was compiled, profiled, benchmarked or run on a device, so every "faster", "cheaper" and "slower" in the original survives only as guidance to verify by measuring on the target. The JVM underneath remains, by the lesson's own key insight, the dominant factor.

## Before moving on
<!-- bite: 03316c38-fd64-45f1-9958-31846bf11681 -->

The subject's eight lessons now stand converted: one `expect` fans out to $2$ shown actuals, five overheads and three free things are counted, and every performance sentence ends where it honestly should — measure on your target. What conversion does not supply is the beast-tier work that comes after the lessons: a capstone that assembles the whole subject into one independent build, and an interview bank to rehearse it against. That phase is the planned next step for this subject in [[languages/projects|the languages projects page]] — read its introduction honestly: it carries no Kotlin entry yet, and no Kotlin interview bank exists yet either, so both remain to be built rather than pointed at. Until then, the finish line is the predictive one: trace an unfamiliar Kotlin snippet — nulls, sealed cases, scope returns, a cancelled scope, a forwarded delegation, a decode with an unknown key — and say what it should do before anyone runs it.

**Next:** the beast-tier phase for Kotlin — capstone and interview bank, next in plan via [[languages/projects|projects]] — once it exists; re-read any lesson above against a fresh snippet until then.

## Related
<!-- bite: 607565bf-4cc5-48b5-a130-764c5a3486ab -->
- [[mobile/14-native-vs-cross-platform|native vs cross-platform]] — where KMP fits
- [[languages/01-java/index|Java]] — the JVM performance model
- [[languages/09-kotlin/05-coroutines-and-flow|coroutines]] — cheap concurrency
- [[computer-architecture/13-performance|performance method]]

## About this lesson
<!-- bite: 19a917f5-94eb-4bb5-a667-ef3fbc33d0b0 -->

- **Not run yet:** no Kotlin compiler exists on the authoring machine (one bounded recheck: `which kotlinc kotlin` found nothing; `~/.sdkman/candidates/kotlin/*/bin/kotlinc`, `/opt/kotlin*/bin/kotlinc` and `/usr/share/kotlin/bin/kotlinc` do not exist; nothing was installed or downloaded), so every `expect`/`actual`, performance and build spelling above is a labelled fragment or a stated rule, and its counts are modelled in `scripts/diagrams/kotlin_course.py` ($4$ named source sets; $1$ declared member fanning out to $2$ shown actuals, $3$ declarations in the trace; a $5$-entry shared ecosystem and $4$ frictions at the original's depth; $5$ overheads against $3$ free things, with boxing modelled $5$ against $0$, non-inline lambda allocations $3$ for $3$ calls, eager intermediates $2$ against lazy $0$, looped `copy` counted $3$, a value class wrapping $1$ underlying value, and $1{,}000$ modelled coroutine states against a handful of threads; $4$ compile-time remedies and $3$ Android-specific warnings) — asserted there before drawing, not observed Kotlin behaviour. Swift-interop smoothness, SKIE, ecosystem maturity, Compose Multiplatform stability, boxing and allocation shapes at runtime, slower-than-Java compilation and KSP/K2 speedups, R8 stripping behaviour and IO-pool starvation are the original notes' claims kept at their original depth and labelled `[reference]` beyond the modelled counts: measure on the target, as the lesson says. A LIVE-style queue entry for this subject puts the first real compile-and-run of [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]–[[languages/09-kotlin/08-multiplatform-and-performance|lesson 08]]'s snippets first among its risks, ahead of any platform or profiling check.
- **Level:** Advanced. Part of [[languages/09-kotlin/index|Kotlin]]: KMP, and where Kotlin's costs are. The subject stays deliberately shorter than the Java subject because the Java course covers the shared JVM; this lesson covers what Kotlin adds. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Kotlin subject's pre-conversion lesson 08 notes and subject page (reference, Aug 2026).
