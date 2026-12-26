---
id: 2a356903-7621-4f39-9a87-b3215891c4f8
---

# Capstone 3: Report and Interop

**A shift report turns live orders into totals, and a Java interop seam shows how kt-till talks to the Java ecosystem underneath — the finished project spine for the Kotlin subject.**

## Before you start
<!-- bite: d8ed0a06-0629-4f60-b682-bdc0eebfd1f4 -->

You need the full `kt-till/` model and `OrderService` from capstones 1–2, Java interop from [[languages/09-kotlin/06-classes-objects-and-interop|06 — Classes, Objects and Java Interop]], and serialisation from capstone 1. You should be able to call a Kotlin function from Java and say what `@JvmName` does. This lesson adds a `ShiftReport` and a Java-callable seam.

## What this capstone finishes
<!-- bite: 0218abba-6c64-473c-9c34-70537b604faf -->

The kt-till project is now a real program: orders, states, asynchronous persistence, and a report. The report is the learner's artifact — totals by status, the day's revenue, and a count of orders — and the interop seam is the reminder that Kotlin runs on the JVM and talks to Java code every day.

## Think of it like this
<!-- bite: ca521fab-d4c1-44b2-889a-02e3a57440fd -->

Think of the end-of-shift handover. The kitchen has been running all day, tickets moving across the rail, and now someone needs the numbers: how many jollof plates, how much revenue, how many orders are still "preparing" when the shift ends. The report is that handover slip, computed from the rail's state. And the interop seam is the till talking to the older printer software written in Java — the same program, two languages, one boundary.

## Where we stopped
<!-- bite: 898a925c-329c-4652-8cbc-d3c03fdf637d -->

`kt-till/` holds `Dish`, `OrderStatus`, `Order` and `OrderService` from capstones 1–2. Orders are tracked in memory and saved as they change. Nothing computes a shift summary yet, and nothing calls Java.

## Terms used in this lesson
<!-- bite: 3ed36103-9b18-4907-9902-ff55df4e7615 -->

1. **Shift report**: A computed summary of one shift's orders — counts by status and total revenue.
2. **Interop seam**: The boundary where Kotlin code calls Java, or Java calls Kotlin, across the JVM.
3. **`@JvmName`**: Renames the generated JVM method or class so Java callers read naturally.

## ShiftReport
<!-- bite: e3eda0b5-9e06-4abc-9459-fc219c7043db -->

`kt-till/src/ShiftReport.kt`:

```kotlin
data class ShiftReport(
    val totalOrders: Int,
    val byStatus: Map<OrderStatus, Int>,
    val revenueCents: Int,
)

fun report(service: OrderService): ShiftReport {
    // orders is internal to OrderService in this sketch; a real version
    // exposes a snapshot through the service.
    val orders = service.snapshot()
    val byStatus = orders.groupBy { it.status }
    val revenueCents = orders.sumOf { it.quantity * it.priceCents }
    return ShiftReport(
        totalOrders = orders.size,
        byStatus = byStatus.mapValues { it.value.size },
        revenueCents = revenueCents,
    )
}
```

`groupBy` and `sumOf` are Kotlin's collection functions: `groupBy` sorts orders into buckets by status, and `sumOf` adds `quantity * priceCents` across all orders. The report is pure computation — no disk, no concurrency — so it runs on the caller's thread without blocking anything.

`OrderService.snapshot()` does not exist yet; add it to the service:

```kotlin
fun snapshot(): List<Order> = orders.values.toList()
```

## Java interop seam
<!-- bite: 60d90cdd-35d3-481d-863b-01c18959971a -->

`kt-till/src/TillInterop.kt`:

```kotlin
@JvmName("Till")
object TillInterop {
    @JvmName("placeOrder")
    fun place(order: Order): Boolean {
        service.place(order)
        return true
    }

    @JvmName("shiftReport")
    fun report(): String {
        return report(service).toString()
    }
}
```

`@JvmName("Till")` names the generated class `Till` instead of `TillInteropKt`, so Java calls `Till.placeOrder(order)` and `Till.shiftReport()` — natural Java names for Kotlin code. `@JvmName` on each function does the same for methods. The seam is one object with two functions, enough to show a Java caller how to reach into kt-till.

## Check your understanding
<!-- bite: cf9fe38a-5c70-4e5d-a9a4-318259660386 -->

1. <!-- q: mcq id="placeholder" -->
   What does `sumOf { it.quantity * it.priceCents }` compute?

   - [ ] The number of orders
   - [x] The total revenue in cents across all orders
   - [ ] The most expensive dish

   <details><summary>Answer</summary>
   It multiplies quantity by price for each order and adds them — total revenue in cents.
   </details>

2. <!-- q: gap id="placeholder" answers="groupBy|groupBy {" -->
   ___ sorts orders into buckets keyed by their status.

   <details><summary>Answer</summary>
   `groupBy { it.status }` — it produces a `Map<OrderStatus, List<Order>>`.
   </details>

3. <!-- q: mcq id="placeholder" -->
   What does `@JvmName("Till")` on the `TillInterop` object do?

   - [ ] Makes it run on a background thread
   - [x] Names the generated Java class `Till` instead of `TillInteropKt`
   - [ ] Makes the object serialisable

   <details><summary>Answer</summary>
   It renames the generated host class so Java code reads `Till.placeOrder(...)` instead of `TillInteropKt.placeOrder(...)`.
   </details>

4. <!-- q: open id="placeholder" -->
   In your own words: why does the report live outside `OrderService` rather than as a method on it?

   <details><summary>Answer</summary>
   Model answer: the report is read-only computation over a snapshot, so it does not belong on the service that owns mutable state and async saves. Keeping it separate keeps the service focused on state changes and makes the report easy to test in isolation.
   </details>

## Practice — independent task
<!-- bite: 5d2f61bc-55af-4b34-b39a-82dc56d581e9 -->

In `kt-till/src/`, without looking back:

1. Add `snapshot()` to `OrderService` and confirm `report()` can read all orders.
2. Add a `byDish` breakdown to `ShiftReport`: a `Map<Dish, Int>` counting orders per dish.
3. Write a `main` that places three orders of different dishes, sets two to `Ready`, prints the report, and calls `shutdown()`.

**Done when** the report shows totals by status and revenue, counts orders per dish, and a `main` runs end to end and shuts down cleanly.

## Your project so far
<!-- bite: 3646bb08-56d7-4083-9607-190120f88d7b -->

```text
kt-till/
├── src/
│   ├── Dish.kt            ← capstone 1
│   ├── OrderStatus.kt     ← capstone 1
│   ├── Order.kt           ← capstone 1
│   ├── OrderService.kt    ← capstone 2 (+ snapshot this lesson)
│   ├── ShiftReport.kt     ← this lesson: totals, byStatus, revenue
│   └── TillInterop.kt     ← this lesson: @JvmName seam for Java callers
└── orders.json            ← written by OrderService
```

## Tradeoffs, limits and extensions
<!-- bite: 25a0160c-dc1d-4d34-ae0a-64f18d432f9d -->

The report recomputes from the full snapshot each time — fine for a shift, slow for a busy till; a real version would keep running totals. The interop seam is deliberately minimal: two functions, one object, enough to show the shape without pretending it is a complete Java integration. kt-till is now a real program, but still a small one — production use would add a database, validation, and tests.

## Before moving on
<!-- bite: 6514eeee-8540-4472-9db0-1b536358aab9 -->

The Kotlin subject now has a project spine: kt-till, from orders to serialisation to asynchronous persistence to a shift report and a Java seam. That completes the lessons; the interview bank sits beside them at [[languages/09-kotlin/interview/index|Kotlin Interview Questions]].

**Next:** there is no topic lesson after this. Apply Kotlin in [[mobile/frameworks/android/index|Android]] or build a second program in it — the language subject is done.

## Related
<!-- bite: 3800f881-5647-4f21-a42b-58c0610b24dc -->

- [[languages/09-kotlin/06-classes-objects-and-interop|Classes, Objects and Java Interop]] — `@JvmName`, the JVM seam
- [[languages/09-kotlin/07-serialisation-and-testing|Serialisation and Testing]] — serialisation used in capstone 1
- [[languages/09-kotlin/interview/index|Kotlin Interview Questions]] — three rounds beside the lessons
- [[languages/09-kotlin/index|Kotlin course map]]

## About this lesson
<!-- bite: 1517950f-8711-4e74-80c9-1f7363122403 -->

- **Not run:** no Kotlin compiler was available on the authoring machine, so the program was written but not compiled or executed, and every snippet is labelled accordingly.
- **Level:** Intermediate → Advanced. **Covers:** shift report computation, `@JvmName`, Java interop seam, completing the kt-till capstone.
