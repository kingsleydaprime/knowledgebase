---
id: 0b2fdb07-1da2-4015-9cc4-e4e5c8bc2d84
---

# Capstone 1: Orders and Serialisation

**The kt-till project begins: model orders with null-safe data classes, a sealed status hierarchy, and JSON serialisation — the first piece of a single growing program that the rest of the subject builds on.**

## Before you start
<!-- bite: c9e2a8e2-eafb-4826-8776-27d8e5a0e47c -->

You need null safety from [[languages/09-kotlin/02-null-safety|02 — Null Safety]], data classes and sealed hierarchies from [[languages/09-kotlin/03-types-and-data-classes|03 — Types, Data Classes and Sealed Hierarchies]], and serialisation from [[languages/09-kotlin/07-serialisation-and-testing|07 — Serialisation and Testing]]. You should be able to write a `data class` and say what `ignoreUnknownKeys` does. This lesson creates the `kt-till/` project, defines `Order`, `OrderStatus` and `Dish`, and writes them to and reads them from JSON.

## What this capstone is
<!-- bite: 9ace9d5a-2477-474d-b887-531c1fb31f08 -->

A capstone is the project spine: one program, carried lesson by lesson, that ends as a real artifact you can point at. `kt-till` is a kitchen till tool — it takes orders, tracks their status through preparation, persists them as JSON, and prints a shift report. Each capstone lesson adds one layer: this lesson models and serialises orders; the next makes status changes asynchronous with coroutines; the last adds a report and a Java interop seam.

## Think of it like this
<!-- bite: c0175ec6-d9c6-456e-9256-9920eb3e3ea5 -->

Think of the order rail above a kitchen pass. Every ticket on the rail is an order with a dish, a quantity, a price and a state — ordered, preparing, ready, served. The rail itself is the program's state, and each ticket moves through the states in one direction. This lesson builds the tickets and the rule that they must be written down (serialised) so the rail survives a restart.

## Where we stopped
<!-- bite: c9ade8b4-cb9b-424e-966d-7d2f20e7f073 -->

The Kotlin lessons so far are snippets in a `kotlin-course/` folder, each self-contained. There is no cumulative project folder yet. This lesson creates `kt-till/` and makes it the learner's project home, just as `bill/` is for Rust.

## Terms used in this lesson
<!-- bite: fae9333c-e576-4ec8-826c-8d629185eaf3 -->

1. **Capstone**: A single project carried through several lessons, ending in a real artifact rather than isolated snippets.
2. **Project spine**: The shared folder and growing program that each capstone lesson extends.
3. **Serialisation**: Turning an in-memory value into bytes (here JSON) and back, so the order rail survives between runs.
4. **Sealed hierarchy**: A closed set of subtypes the compiler knows about, so `when` over them is exhaustive.

## The kt-till project
<!-- bite: 1f553d96-2950-4e6a-8a58-a861df11a1ac -->

Create `kt-till/` with a Kotlin source tree. The project is intentionally small: one package, one main file, one data model file, and one JSON file produced at runtime.

`kt-till/src/Dish.kt`:

```kotlin
data class Dish(
    val id: Int,
    val name: String,
    val priceCents: Int,
)
```

`kt-till/src/OrderStatus.kt`:

```kotlin
sealed interface OrderStatus {
    object Ordered : OrderStatus
    object Preparing : OrderStatus
    object Ready : OrderStatus
    object Served : OrderStatus
    object Cancelled : OrderStatus
}
```

`kt-till/src/Order.kt`:

```kotlin
import kotlinx.serialization.Serializable

@Serializable
data class Order(
    val id: Int,
    val dish: Dish,
    val quantity: Int,
    val priceCents: Int,
    val status: OrderStatus = OrderStatus.Ordered,
    val customerName: String? = null,
)
```

`Order` is null-safe by construction: `customerName` is nullable and defaults to `null`, so an order without a customer name is still a valid order. `OrderStatus` is sealed, so a `when` over it is exhaustive and the compiler forces every state to be handled.

Serialise and deserialize:

```kotlin
import kotlinx.serialization.encodeToString
import kotlinx.serialization.decodeFromString
import kotlinx.serialization.json.Json

fun saveOrder(order: Order): String {
    return Json.encodeToString(order)
}

fun loadOrder(json: String): Order {
    return Json.decodeFromString(json)
}
```

`@Serializable` is kotlinx.serialization's equivalent of serde's derive: it generates both the writer and the reader from the class definition. `ignoreUnknownKeys` is not optional — set it on the `Json` instance so a JSON document with an unexpected field does not crash the reader ([[languages/09-kotlin/07-serialisation-and-testing|lesson 07]]).

## Check your understanding
<!-- bite: 68e7c41d-f11a-44d6-8604-1ab3b3184416 -->

1. <!-- q: mcq id="placeholder" -->
   Why is `customerName` declared `String?` with a default of `null`?

   - [ ] So every order must have a customer name
   - [x] So an order without a customer name is still valid
   - [ ] To force callers to always supply a name

   <details><summary>Answer</summary>
   A nullable type with a default means absence is legal: the order exists even when no customer name is known, which matches the real till where some orders are walk-ins.
   </details>

2. <!-- q: gap id="placeholder" answers="sealed|sealed interface" -->
   `OrderStatus` is a ___, so a `when` over all its values is exhaustive without an `else`.

   <details><summary>Answer</summary>
   `sealed interface` (or `sealed class`). The compiler knows every subtype, so handling all of them satisfies exhaustiveness.
   </details>

3. <!-- q: mcq id="placeholder" -->
   What does `@Serializable` generate?

   - [ ] Only a JSON writer
   - [x] Both a serializer and a deserializer for the class
   - [ ] Nothing unless `ignoreUnknownKeys` is set

   <details><summary>Answer</summary>
   Both directions — `encodeToString` and `decodeFromString` — generated from the class definition, the same way serde's derive generates `Serialize` and `Deserialize`.
   </details>

4. <!-- q: open id="placeholder" -->
   In your own words: what breaks if you add a new `OrderStatus` subtype but forget one `when` over `OrderStatus`?

   <details><summary>Answer</summary>
   Model answer: nothing breaks at runtime — instead the program stops compiling, because the sealed hierarchy makes the `when` exhaustive and the compiler refuses until the new state is handled. That is the feature's whole point: the type system finds every place to update.
   </details>

## Practice — independent task
<!-- bite: f9735d92-6b78-40fb-b677-28df2e8fd83e -->

In `kt-till/src/`, without looking back:

1. Add a `notes: String? = null` field to `Order`, write one JSON with a `notes` key and one without, and confirm both load.
2. Write `kt-till/src/OrderStatus.kt`'s missing piece: a `when(order.status)` that prints one line per state, with no `else`, and confirm it compiles.
3. Change `ignoreUnknownKeys` to `false`, load JSON containing an unknown key, and confirm it fails — then set it back to `true`.

**Done when** orders with and without optional fields load, the sealed `when` compiles without `else`, and unknown keys are rejected then accepted again.

## Your project so far
<!-- bite: 37eeef9c-9f18-4ca1-9be5-9260587cd042 -->

```text
kt-till/
├── src/
│   ├── Dish.kt            ← this lesson: dish id, name, price
│   ├── OrderStatus.kt     ← this lesson: sealed hierarchy of five states
│   └── Order.kt           ← this lesson: data class, @Serializable, nullable customer name
└── orders.json            ← produced later, when orders are saved
```

## Tradeoffs, limits and extensions
<!-- bite: b78aa8fe-d6c0-4d37-9225-d1654c74a442 -->

Serialising the whole order rail as one JSON document is simple but does not scale to a long shift: every write rewrites the whole file. Later lessons can append lines instead, or switch to a proper storage format. The model is also deliberately single-threaded so far — concurrency arrives in the next capstone lesson.

## Before moving on
<!-- bite: 37b0e589-3e4a-481d-a7e6-3759f270f7e2 -->

The order rail now has tickets (`Order` and `Dish`), states (`OrderStatus`), and a way to write them down (serialisation). The rail still lives in memory and vanishes when the program stops; persistence and asynchronous status changes come next.

**Next:** [[languages/09-kotlin/10-capstone-2-coroutines-and-persistence|10 — Capstone 2: Coroutines and Persistence]]. Make status changes asynchronous and save orders as they change.

## Related
<!-- bite: a3addce7-cfd0-4a89-8d33-043dac4478d8 -->

- [[languages/09-kotlin/03-types-and-data-classes|Types, Data Classes and Sealed Hierarchies]] — `data class` and sealed
- [[languages/09-kotlin/07-serialisation-and-testing|Serialisation and Testing]] — `@Serializable`, `ignoreUnknownKeys`
- [[languages/09-kotlin/index|Kotlin course map]]

## About this lesson
<!-- bite: 9affb6d5-364f-4287-a496-ca9728b6b0cb -->

- **Not run:** no Kotlin compiler was available on the authoring machine, so the program was written but not compiled or executed, and every snippet is labelled accordingly (see "About this subject" on the subject home page).
- **Level:** Intermediate → Advanced. **Covers:** project setup, data classes, sealed hierarchy, kotlinx.serialization, null-safe modelling.
