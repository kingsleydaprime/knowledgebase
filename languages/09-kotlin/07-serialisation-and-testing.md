---
id: 8517d03b-d45a-4ef4-a94d-7f9fffccb7bf
---

# Serialisation and Testing

**Serialisation turns data into text like JSON to save or send, and testing checks code against a fake clock.**

## Before you start
<!-- bite: fbfa25b8-753c-43ba-b513-d8930c610c14 -->

You should already be able to trace a sealed `when` from [[languages/09-kotlin/03-types-and-data-classes|03 — Types, Data Classes and Sealed Hierarchies]] and a cold Flow collection from [[languages/09-kotlin/05-coroutines-and-flow|05 — Coroutines and Flow]], because both return here: sealed types as the polymorphic JSON shape, and Flow as the thing Turbine collects in a test.

After this lesson you will be able to:

1. Predict a modelled decode: which field a renamed key lands in, what a missing field defaults to, and what an unknown key does under each parser setting.
2. Say why `ignoreUnknownKeys = true` is not optional on a mobile app, in one concrete failure story.
3. Predict the modelled counts behind the testing fragments — cached calls, retry attempts, virtual time, emitted states — without claiming any test ran here.
4. Choose fakes over mocks (and MockK over Mockito) for a stated boundary, with the reason.

Every decode and count below is modelled in Python beside its rule; the kotlinx.serialization, JUnit and Turbine spellings are labelled fragments, and no test was run on the authoring machine (see "About this lesson").

## What serialisation and testing are
<!-- bite: 699299f4-17a2-4a9c-a8a2-41a55eb64563 -->

But data has to cross a border twice in an app's life: out to a server as text, and back in as objects your code can use — and on the way back, the server is allowed to change its mind. Serialisation is the pair of translations at that border. Testing is the discipline that checks the translations, and the coroutine work from [[languages/09-kotlin/05-coroutines-and-flow|lesson 05]], before a user discovers something is wrong.

## Think of it like this
<!-- bite: 69998a35-9574-4df0-9357-e67035dff856 -->

Think of posting a parcel by writing your address on a form at the depot. The form has named boxes, some pre-filled when you leave them alone, and a clerk who either quietly bins boxes the form does not have, or hands the whole parcel back because of one. A test is the rehearsal where you post a practice parcel to a fake depot clock that can skip an hour in a blink, and count how many times the van actually drove.

**Where the analogy stops working.** A depot form cannot refuse a box it has no name for quite the way a strict parser throws, and a practice run that never leaves the building cannot prove the real van, road or server behaves. That is why every count here is labelled modelled: the rehearsal arithmetic is exact, the performance of the real system is not claimed.

## Where we stopped
<!-- bite: 91dbd1bd-ad67-4768-854e-d5f86fca5083 -->

By name, the thread so far is the greet snippet and User preview, the maybe snippets, the UiState snippet, the extension, scope-function and users programmes, the modelled coroutine traces, and the class and delegation programmes. This lesson adds no standalone runnable programme of its own: the serialisation snippets lean on the kotlinx.serialization library and its compiler plugin, and the testing snippets lean on JUnit, a fake API and Turbine, so every one is a labelled fragment shaped like the code an app would write. No cumulative project folder is claimed, and nothing here was compiled, run or tested on the authoring machine: decodes, counts and emissions are what each fragment should do, modelled in `scripts/diagrams/kotlin_course.py`.

## Terms used in this lesson
<!-- bite: 79cb3015-e5d6-493b-a5d2-bcc2253dc831 -->

1. **Serialisation**: Turning an object into a storable or sendable format — here JSON, the text format servers send. The reverse trip, text back to object, is decoding.
2. **`@Serializable`**: The annotation marking a type for kotlinx.serialization, whose compiler plugin then generates the encoder and decoder with no reflection.
3. **`@SerialName`**: The annotation renaming a property in the JSON text — `displayName` travelling as `display_name`.
4. **`Json` configuration**: The parser settings object, configured once: whether unknown keys throw, whether missing values coerce to defaults, and whether nulls are written out.

## Terms used in this lesson: testing shapes
<!-- bite: 9ce71dce-3020-4a5d-8130-a2101afec663 -->

5. **Fake**: A real, simple in-memory implementation standing in for a dependency you own — a `FakeApi` counting its calls instead of touching a network.
6. **`runTest` and virtual time**: The kotlinx-coroutines-test runner that executes suspending test code against a virtual clock, so a long `delay` completes without real waiting.
7. **Turbine**: The standard library for collecting a Flow inside a test, awaiting each emission as an assertion step.
8. **Mock**: A generated stand-in for a boundary you do not own, programmed with stubbed answers. Fakes replace it wherever the boundary is yours.

## kotlinx.serialization
<!-- bite: d24cf90f-e30b-4c8a-b62e-9b3bcb5a412a -->

Compile-time generated, no reflection:

```kotlin
@Serializable
data class User(
    val id: String,
    @SerialName("display_name") val displayName: String,
    val tags: List<String> = emptyList(),      // default = optional in JSON
)

val user = Json.decodeFromString<User>(text)
val text = Json.encodeToString(user)
```

A labelled fragment: the plugin, the `Json` object and the `text` value all live in a project this lesson does not build. What the fragment shapes is the contract — three properties, one renamed in transit, one optional by its default.

## kotlinx.serialization: configuring the parser once, deliberately
<!-- bite: 634284ec-9caf-4a55-8a40-4d4352d140d3 -->

**Configure the parser once, deliberately:**

```kotlin
val json = Json {
    ignoreUnknownKeys = true        // ← ESSENTIAL. Without it, a new server field CRASHES old apps
    coerceInputValues = true        // null → default for non-null properties
    explicitNulls = false           // omit nulls when encoding
}
```

Three settings, counted as listed. They are fragments here — a `Json` built this way in a real project — and the decode arithmetic in Step 1 models what each setting does to a stated payload.

**`ignoreUnknownKeys = true` is not optional in a mobile app.** Old app versions live for years, and the default (throw on unknown keys) means **adding a field to your API breaks every installed client** → [[mobile/08-networking-on-mobile|API compatibility]].

## Step 1: predict a decode on paper
<!-- bite: c91e86b5-d2ad-47f0-9aad-7f96164fb83b -->

The server sends this payload fragment: an `id` of $1$, a `display_name` of Ada, and one extra key the installed app has never seen. The `tags` field is absent. Predict the modelled decode under the configured parser before reading the trace:

| JSON key | Lands in |
| --- | --- |
| `id` | `id` |
| `display_name` | `displayName` |
| `server_total` | dropped, with `ignoreUnknownKeys = true` |
| *(absent)* | `tags` takes its default, the empty list |

**Done when** your prediction says the decoded value holds `1`, Ada and an empty `tags` list — $3$ properties, the unknown key tolerated, the missing one defaulted — and you can say the same decode under a strict parser (`ignoreUnknownKeys = false`) raises instead of returning, in the model. No decoder ran here: the plugin-generated code is a fragment, the trace is the diagram script's model of its stated rules.

## Seeing the serialiser pipeline
<!-- bite: 328dc307-d34b-4f36-ada2-3ebc63bab016 -->

The whole border in one labelled fragment-shaped picture:

![The serialiser shape pipeline drawn as a labelled fragment: JSON text reaches a Json config with ignoreUnknownKeys true, the decoder maps display_name onto displayName and fills a missing tags default, sealed Event cases click and scroll map the polymorphic shapes, and encoding with explicitNulls false omits null fields](images/kt-serialiser-pipeline.svg)

## kotlinx.serialization: polymorphic types
<!-- bite: 5513971d-af79-41f0-91be-5c940241116e -->

**Polymorphic types** map cleanly onto sealed hierarchies:

```kotlin
@Serializable
sealed interface Event {
    @Serializable @SerialName("click") data class Click(val x: Int, val y: Int) : Event
    @Serializable @SerialName("scroll") data class Scroll(val offset: Int) : Event
}
```

Two cases in this fragment, each travelling under its discriminator name: `click` carrying $x$ and $y$, `scroll` carrying one offset. The sealed shape is [[languages/09-kotlin/03-types-and-data-classes|lesson 03]]'s, now with a JSON name per case — a stated mapping rule, modelled as the two discriminator entries, not a generated serialiser anyone ran.

## kotlinx.serialization: against Gson and Moshi
<!-- bite: 05c414a6-41f0-4f67-99a2-bb7743044f4a -->

**vs Gson and Moshi:** Gson uses reflection, doesn't respect Kotlin's null safety (**it will happily put `null` in a non-null property**, producing an NPE far from the cause), and doesn't understand default values. **Moshi with its Kotlin codegen is fine.** kotlinx.serialization is the Kotlin-native choice and the one to prefer for new code.

Kept at the original's depth and labelled `[reference]`: this lesson compiles none of the three libraries, so the contrasts are the notes' stated claims — reflection against generated code, null safety respected or not, defaults understood or not — not benchmarks or crash reproductions from this machine.

## Unknown enum values
<!-- bite: 3f76bde9-2947-4c74-b315-2f45b116f79a -->

Same trap as everywhere:

```kotlin
@Serializable
enum class Status {
    @SerialName("active") ACTIVE,
    @SerialName("closed") CLOSED,
    UNKNOWN;                                    // fallback
}

val json = Json { coerceInputValues = true }    // unknown → the default/UNKNOWN
```

Three cases in the fragment: the two the server used to send, and the fallback for the one it will send next year. Modelled mapping: `active` maps to itself, an unlisted newer value maps to `UNKNOWN` under the coercing configuration, and the old app keeps a value it can switch on instead of failing the decode.

## Testing
<!-- bite: 40852fc3-1043-4190-bb24-56a37292a781 -->

```kotlin
class UserRepositoryTest {
    private val api = FakeApi()
    private val repo = UserRepository(api)

    @Test
    fun `returns cached user without hitting the network`() = runTest {
        repo.get("1")
        repo.get("1")
        assertEquals(1, api.callCount)
    }
}
```

**Backtick test names** are idiomatic Kotlin and make failure output readable.

**`runTest`** (from `kotlinx-coroutines-test`) runs suspending code with a **virtual clock** — `delay(30_000)` completes instantly. **This is what makes testing coroutine code practical**; without it you're either sleeping or racing.

A labelled fragment: `FakeApi`, `UserRepository` and the runner live elsewhere, and `assertEquals(1, api.callCount)` is a modelled expected count, not an observed result.

## Testing: retrying in virtual time
<!-- bite: 2c209b76-e28f-4b53-83d2-08e984f35af9 -->

The shortest honest version of the virtual-clock claim is arithmetic: a modelled `delay` of $30{,}000$ advances the virtual clock by $30{,}000$ and returns, with no real time spent in the model. The fragment below spends that arithmetic on a retry:

```kotlin
@Test fun `retries with backoff`() = runTest {
    repo.fetchWithRetry()
    advanceTimeBy(60_000)          // skip an hour of backoff instantly
    assertEquals(3, api.attempts)
}
```

Modelled expected count: $3$ attempts behind the assertion, and $60{,}000$ milliseconds of virtual advance in the trace ($30{,}000$ plus the modelled second delay). Whether a real `runTest` advances exactly so is the library's stated behaviour, labelled `[reference]` beyond the model; no clock here ticked.

## Testing: Flow with Turbine
<!-- bite: 0bdfdb21-2556-4ede-9e65-bbfd64bfd885 -->

**Testing Flow:**

```kotlin
@Test fun `emits loading then success`() = runTest {
    viewModel.state.test {                      // Turbine
        assertEquals(Loading, awaitItem())
        assertEquals(Success(items), awaitItem())
        cancelAndIgnoreRemainingEvents()
    }
}
```

**Turbine is the standard library for this** — collecting a `Flow` in a test without it is awkward and flaky. Modelled as an emission list: Loading first, Success second, $2$ awaited items in order, then the collector cancelled with nothing remaining awaited. The shape is a fragment; the count is the model's.

## Step 2: predict the testing fragments' counts
<!-- bite: 84187afa-ccc1-48d7-8df0-aaecaea07e0a -->

Gather the three fragments above and predict each modelled count on paper before checking the traces:

1. **Cache.** Two `repo.get("1")` calls against one fake API: how many network calls in the model?
2. **Retry.** One `fetchWithRetry()` under virtual time: how many attempts does the assertion expect, and how much virtual time does the trace advance?
3. **Flow.** `Loading` then `Success` through Turbine: how many items are awaited, in what order?

**Done when** your predictions read $1$ call, $3$ attempts with $60{,}000$ modelled virtual milliseconds across the trace, and $2$ awaited items Loading-then-Success — every one a modelled expected count, with no test run claimed anywhere in the lesson.

## The stack
<!-- bite: 105f1318-3c79-4ed0-9dbc-6f2dceb4dec8 -->

| | |
|---|---|
| **JUnit 5** / **kotlin.test** | The runner |
| **Turbine** | Testing Flow |
| **kotlinx-coroutines-test** | `runTest`, virtual time |
| **MockK** | **Kotlin-aware mocking** — handles final classes, coroutines, objects |
| **Fakes** | **Often better than mocks** — a real in-memory implementation |
| **Kotest** | Property-based testing, if you want it |
| **Robolectric** | Android framework classes on the JVM, fast |

Seven rows, counted as listed.

## The stack: fakes over mocks
<!-- bite: 3a2025ad-b7f2-4ffe-89e2-267b04c26f64 -->

**Prefer fakes over mocks.** A `FakeUserRepository` backed by a `MutableMap` is more readable than five `every { … } returns …` lines, and it doesn't break when you refactor the interface. **Mock at boundaries you don't own; fake the ones you do.**

**MockK over Mockito** in Kotlin — Kotlin classes are final by default, and MockK handles that plus `suspend` functions natively. Both paragraphs are stated guidance from the notes, labelled `[reference]` here: the rationale is the count above — one fake class with a map behind it against five stubbed lines that must be rewritten when the interface moves — not a comparison anyone benchmarked on this machine.

## What to actually test
<!-- bite: 9930c164-5695-4a07-bd89-c3b21a4625ad -->

Same as [[mobile/05-state-and-architecture|the architecture note]]:

- **ViewModels heavily** — pure logic, fake repository, milliseconds
- **Repositories** — caching, merging, conflict handling
- **Serialisation** against real API payloads, including malformed ones
- **A few instrumented UI tests** for critical flows only

## Key insight
<!-- bite: dd2d3e0a-36ff-4137-8e62-6ad1b093d6db -->

**`runTest`'s virtual clock is what makes coroutine-heavy code genuinely testable** — retries, timeouts and polling become instant and deterministic rather than slow and flaky. Combined with fakes over mocks, the valuable tests (view-model logic) become cheap enough that you'll actually write them.

The determinism half of that sentence is the modelled part: virtual milliseconds are counted, never slept through, in every trace here. The cheapness half is the original's judgement, kept as guidance rather than a measured claim.

## Worked example 1: the unknown key that must not crash
<!-- bite: 89732a08-9473-4426-8e39-201bc68ddf2a -->

Trace Step 1's payload through both parser settings, one step per line:

1. **Configured parser.** `ignoreUnknownKeys = true`; the decoder meets `server_total`, tolerates it, and returns the $3$-property value with `tags` defaulted.
2. **Strict parser.** With unknown keys refused, the same payload raises in the model at the unrecognised key — no value returned.
3. **The installed-base reading.** The server added one field for its own new clients. Under the strict parser every old installed app fails this decode; under the configured one, old and new apps both decode, differing only in data the old one ignores.

**Answer:** tolerate under configuration, raise under strictness — and the configuration is the one that ships, because old versions live for years.

## Worked example 2: the enum value from the future
<!-- bite: 9e3937e9-cd3f-4328-bebc-26364c4ba880 -->

Trace the modelled status mapping over three server values, with `coerceInputValues = true`:

1. **`active`.** Listed, maps to `ACTIVE`. The switch downstream sees a known case.
2. **`closed`.** Listed, maps to `CLOSED`.
3. **An unlisted newer value.** Not among the $2$ listed cases, so coercion routes it to the declared fallback: `UNKNOWN`, the third case of the enum.

**Answer:** known values arrive as themselves; unknown values arrive as `UNKNOWN` instead of failing the whole decode. Without the fallback case there is nowhere honest left for the trace to land.

## Worked example 3: cache, retry and emissions, counted
<!-- bite: 2c5330de-8b91-42db-a724-404c252389e1 -->

Run the three testing fragments' models side by side:

1. **Cache.** First `get("1")` misses, calls the fake once — count $1$ — and stores. Second `get("1")` hits the store. Network calls stay at $1$ across $2$ gets.
2. **Retry.** Attempts tick $1$, $2$, $3$ under virtual advances totalling $60{,}000$ modelled milliseconds. The assertion expects $3$.
3. **Flow.** Turbine awaits Loading, then Success — $2$ items — then cancels with the remainder ignored.

**Answer:** $1$, $3$ and $2$ — the three counts every assertion in those fragments is built around, none of them observed from a run.

## The Kotlin in this lesson
<!-- bite: e00b824d-2b6f-4ba9-bf6b-b4e810f1b6f3 -->

1. **Serialisation fragments**: `@Serializable` data classes with `@SerialName` renames and default-optional fields, decoded and encoded through a configured `Json` — generated shapes, labelled fragments, modelled traces.
2. **Parser configuration**: `ignoreUnknownKeys`, `coerceInputValues` and `explicitNulls` as the three deliberate settings, where tolerating an unknown key is the mobile-essential one.
3. **Polymorphism and enums**: sealed hierarchies carry a discriminator name per case (`click`, `scroll`), and enums carry an `UNKNOWN` fallback so newer server values decode instead of crashing.
## The Kotlin in this lesson: testing and the stack
<!-- bite: 49d2ad0d-f215-4140-afa7-6da54b547d12 -->

4. **Testing fragments**: backtick-named JUnit tests over fakes, with `runTest`'s virtual clock modelled at $30{,}000$ and $60{,}000$ milliseconds and Turbine awaiting Loading-then-Success.
5. **The stack**: seven named rows from JUnit and kotlin.test through Turbine, MockK, fakes, Kotest and Robolectric — stated guidance at the original's depth.
6. **What to test**: ViewModels heavily over fake repositories, repositories for caching and merging, serialisation against real and malformed payloads, and a few instrumented tests for critical flows only.

## Common pitfalls and traps
<!-- bite: 9b996b19-d789-4cfb-99e9-bf0af09d4de6 -->

1. **Shipping a strict parser to installed apps.** One new server field then breaks every old version at decode time. Configure `ignoreUnknownKeys = true` before the server moves, not after.
2. **Decoding a strict enum with no fallback.** The server's next value has nowhere to land. Declare `UNKNOWN` and configure coercion so the old app represents "newer than I know".
3. **Trusting a `null` that arrives for a non-null property from a reflection-based parser.** The failure surfaces far from the cause. Prefer the generated, null-aware route for Kotlin types.
4. **Sleeping or racing real time in coroutine tests.** A $30$-second delay either wastes the suite or flakes it. Run suspending test code under `runTest`'s virtual clock and count the advances.
5. **Mocking the repositories you own.** Five stub lines per interface, rewritten at every refactor. Fake them with a real in-memory implementation, and reserve mocks for boundaries you do not own.

## Check your understanding
<!-- bite: 6f51c6dd-5f4c-4309-a8c6-d67b75940424 -->

Try each one before you open the answer.

1. <!-- q: exact id="c6f46450" answer="3" -->
   A payload carries `id`, `display_name`, an unknown `server_total` key, and no `tags`. Under `ignoreUnknownKeys = true`, how many properties does the modelled decode return?

   <details><summary>Answer</summary>

   $3$ properties — `id`, `displayName` from the renamed key, and `tags` from its default. The unknown key is tolerated, not returned.

   </details>

2. <!-- q: mcq id="9c047f67" -->
   Why is `ignoreUnknownKeys = true` described as essential rather than tidy?

   - [ ] It makes encoding faster
   - [x] Without it, one new server field makes every old installed app fail to decode
   - [ ] It renames fields to match the server

   <details><summary>Answer</summary>

   Old app versions live for years beside new servers. A strict parser turns the server's next field into a crash on every installed client; tolerating unknown keys confines the change to the new clients that understand it.

   </details>

3. <!-- q: gap id="f5640dad" answers="UNKNOWN" -->
   A server enum gains values an old app has never seen. The fallback case that receives them is ___.

   <details><summary>Answer</summary>

   `UNKNOWN`. With coercion configured, unlisted values land there instead of failing the decode.

   </details>

4. <!-- q: exact id="15b26ff8" answer="1" -->
   A cached repository is asked for user $1$ twice, against a fake API. In the model, how many times does the fake API get called?

   <details><summary>Answer</summary>

   $1$ time. The first get misses and stores; the second is answered from the cache.

   </details>

5. <!-- q: open id="8d3f1385" -->
   Distinguish a fake from a mock using the boundary rule from this lesson, with one example of each.

   <details><summary>Answer</summary>

   Model answer: a fake is a real in-memory implementation of a boundary you own — a `FakeUserRepository` over a map, counting its calls like `FakeApi` does here. A mock is a generated stand-in for a boundary you do not own, stubbed per test. Fake the ones you own, mock the ones you do not.

   </details>

6. <!-- q: exact id="93e9e8fa" answer="3" -->
   The retry fragment asserts the fake API's attempt count after virtual advances. What count does it expect?

   <details><summary>Answer</summary>

   $3$ attempts, as a modelled expected count — no test run is claimed for it in this lesson.

   </details>

## Check your understanding: worked problems
<!-- bite: 58b43ab5-82b3-4b90-93b8-56d02cb38b72 -->

1. <!-- q: exact id="b8a78396" answer="UNKNOWN" -->
   With coercion on, a server sends a status value that is neither `active` nor `closed` and is not declared in the enum. What should the modelled mapping return?

   <details><summary>Answer</summary>

   `UNKNOWN` — the declared fallback case receives values newer than the installed app knows.

   </details>

2. <!-- q: exact id="9eec6ebf" answer="2" -->
   Turbine awaits Loading and then Success from a state flow. How many items does the fragment await, in the model?

   <details><summary>Answer</summary>

   $2$ items — Loading first, Success second, then the collector is cancelled.

   </details>

3. <!-- q: exact id="9d187b4d" answer="7" -->
   The stack table lists a runner, Turbine, coroutines-test, MockK, fakes, Kotest and Robolectric. How many rows is that?

   <details><summary>Answer</summary>

   $7$ rows, counted as listed.

   </details>

4. <!-- q: open id="450702fc" -->
   A mobile app ships with a strict JSON parser. Walk through what happens the day its server adds one field, first to the newest clients and then to clients a year old, and name the one-line configuration change that prevents it.

   <details><summary>Answer</summary>

   Model answer: newest clients were built knowing the field, so they decode. Year-old clients meet an unknown key under a strict parser and fail the decode — every one of them, for a change neither made nor wanted. Setting `ignoreUnknownKeys = true` in the one shared `Json` configuration makes old clients tolerate and drop the new field instead.

   </details>

## Practice — independent task
<!-- bite: 9c134bc0-9fc9-47c4-bcd4-741bc5ee2051 -->

1. Take Step 1's payload and add a `tags` field of your own to the server fragment. Predict the modelled decode again, property by property, before checking the trace.
2. Extend the status enumeration on paper with a third listed value of your own invention. Predict the new mapping table for listed, unlisted and fallback values.
3. For the cache, retry and Turbine fragments, write the three modelled counts ($1$, $3$, $2$) from memory and one sentence each on what real run would have to show to replace them.

**Done when** every prediction matches the modelled traces — $3$ decoded properties with the unknown key tolerated, the fallback receiving only unlisted values, the three counts recited accurately — and you can state the boundary rule for fakes and mocks without looking.

## Tradeoffs, limits and extensions
<!-- bite: def4f1d7-0404-40db-8068-41926d05ed0a -->

Generated serialisation trades a compiler plugin and its build wiring for reflection-free, null-aware codecs whose shapes this lesson can only model: the decode counts are exact arithmetic over stated rules, not output captured from a decoder. The testing stack trades real waiting for virtual time and real dependencies for fakes you maintain, buying determinism at the price of trusting that the fake and the clock faithfully stand in — a trust this lesson labels rather than earns, since no fragment here was compiled, run or observed. Everything at the library border — plugin generation, `runTest` advancement, Turbine awaiting, MockK's handling of final classes and suspend functions — stays at the original's stated depth, labelled `[reference]` beyond the modelled counts.

## Before moving on
<!-- bite: d19b7c4d-7a8c-46ee-919c-f7414db0cec2 -->

The payload decodes to $3$ properties with its unknown key tolerated, listed enum values map to themselves and unlisted ones to `UNKNOWN`, the fake API is called once across two gets, and the virtual clock advances $60{,}000$ modelled milliseconds behind $3$ attempts. One question remains for the subject: the same logic now has to live on more than one platform, and the costs of the language itself — where they are paid, and what is actually free — need an honest accounting.

**Next:** [[languages/09-kotlin/08-multiplatform-and-performance|08 — Multiplatform and Performance]]. `expect` and `actual` as labelled fragments, the fanned-out platform shapes, and Kotlin's own costs with the JVM underneath.

## Related
<!-- bite: 462af280-2f76-47fc-a986-6473d6c720a1 -->
- [[languages/09-kotlin/05-coroutines-and-flow|coroutines and Flow]]
- [[mobile/frameworks/android/index|Android]] — Robolectric and instrumented tests
- [[languages/09-kotlin/03-types-and-data-classes|sealed types]] — polymorphic serialisation

## About this lesson
<!-- bite: 7a3e786c-a793-4391-857c-bb4a9d0e7a1f -->

- **Not run yet:** no Kotlin compiler exists on the authoring machine (one bounded recheck: `which kotlinc kotlin` found nothing; `~/.sdkman/candidates/kotlin/*/bin/kotlinc`, `/opt/kotlin*/bin/kotlinc` and `/usr/share/kotlin/bin/kotlinc` do not exist; nothing was installed or downloaded), so every serialisation and testing snippet above is a labelled fragment leaning on libraries and types defined elsewhere, and its counts are modelled in `scripts/diagrams/kotlin_course.py` ($3$ Json settings; a decode returning `id`, `displayName` and a defaulted empty `tags` with the unknown key tolerated, and raising in the model under strictness; an encode omitting its one null field under `explicitNulls = false`; $2$ sealed Event discriminators, `click` and `scroll`; $3$ enum cases with an unlisted value mapping to `UNKNOWN`; a cached repository calling the fake $1$ time across two gets; virtual advances of $30{,}000$ then $60{,}000$ modelled milliseconds behind $3$ retry attempts; Turbine awaiting $2$ items, Loading then Success; a $7$-row stack table) — asserted there before drawing, not observed Kotlin behaviour, and no test is claimed to have run. Plugin generation, Gson and Moshi contrasts, MockK's finals-and-suspend handling and Robolectric and Kotest behaviour are stated at the original's depth and labelled `[reference]` beyond the modelled traces. A LIVE-style queue entry for this subject puts the first real compile-and-run of the subject's snippets first among [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]–[[languages/09-kotlin/08-multiplatform-and-performance|lesson 08]]'s risks, ahead of any serialisation-against-real-payloads check.
- **Level:** Intermediate. Part of [[languages/09-kotlin/index|Kotlin]]: kotlinx.serialization, and the testing stack. The subject stays deliberately shorter than the Java subject because the Java course covers the shared JVM; this lesson covers what Kotlin adds. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Kotlin subject's pre-conversion lesson 07 notes and subject page (reference, Aug 2026).
