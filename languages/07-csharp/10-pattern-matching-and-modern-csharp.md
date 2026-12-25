---
id: c928d509-720a-4305-a6aa-72b007bfbc4d
---

# Pattern Matching and Modern C#

**Pattern matching checks the shape or value of data and acts on it in one short expression — deciding what to do by whether an order is placed, preparing, ready or cancelled is the typical job, and modern C# has steadily removed the ceremony around the rest of the code.**

## Before you start
<!-- bite: 7481cd1f-7c56-4e00-aa8e-62ef37913cb1 -->

You should have `menu/` from [[languages/07-csharp/09-error-handling|09 — Error Handling]]: typed failures for missing dishes, guard clauses, `TryX` results, and `MenuErrors.cs` completing the project.

After this lesson you will be able to:

1. Write a switch expression over order states and predict its arm — first match wins, discard catches the rest.
2. Read property patterns, relational patterns and list patterns, and say what each arm is asking.
3. State exhaustiveness as a compiler rule — proved over today's enum members, unprovable over an open type hierarchy without a discard arm.
4. Use the modern shapes honestly: collection expressions, `required`/`init` members, and primary constructors with their capture behaviour named.

The `OrderStatus` enum from [[languages/07-csharp/06-delegates-events-and-lambdas|lesson 06]] has been carried around as a label ever since. This lesson finally decides things by it.

## What pattern matching is
<!-- bite: 8b1fd2a8-ff36-4996-a121-f80d59ba2168 -->

Remember every `if` chain the menu has avoided writing so far — check the state, then check the customer, then check the total, each nested one level deeper? Pattern matching folds that chain into one expression: the question and the answer sit side by side as arms, the first arm whose pattern fits wins, and the compiler checks the arms cover the space you claimed they cover. It is a decision table you can read top to bottom, and the table below puts the whole order workflow into one.

## Think of it like this
<!-- bite: 7434dbd0-d0ba-4b10-a970-f700cd853b94 -->

Think of the seating board in a restaurant. Each order card clipped to the rail matches one slot — just in, on the grill, by the pass, gone out, struck through — and the staff act on the card by which slot it is in, not by re-reading the whole ticket each time. A VIP card in the top slot with a big total gets the manager's discount before the ordinary big-total rule even comes up, because the board is read top to bottom: first matching slot wins.

**Where the analogy stops working.** A board can hold a card in no slot and nobody notices until service slows; a switch expression refuses to compile until every path returns a value, and the discard arm decides what an unknown card does — by throwing, in this lesson, rather than by being ignored. And patterns nest checks a board cannot: "VIP *and* total over $1000$" is one arm asking two questions at once, in one line.

## Where we stopped
<!-- bite: ff4221e2-6b43-4540-af26-fdb6dd70dec8 -->

`menu/` carries order states it never decides by: `Placed`, `Preparing`, `Ready`, `Delivered`, `Cancelled` sit on the record while the programme prints what it was told to print, and discounts would be a fresh `if` nest every time the rules are asked for. This lesson builds the decision table for order states and customer bills, then clears the remaining ceremony — required members, collection expressions, primary constructors — with their honest limits attached.

## Terms used in this lesson
<!-- bite: 53f7636a-72e1-4e8f-9d50-b552be7725df -->

1. **Pattern**: A question asked of a value in one line — is it this type, this constant, in this range, a shape with these properties? A switch arm's pattern is matched first; only a matching arm's expression runs.
2. **Switch expression**: A `value switch { pattern => result, ... }` that *produces* a value, so it must answer on every path. The compiler warns or errors when a case is unhandled — the exhaustiveness rule below.
3. **Property pattern**: A pattern asking about members — `{ Total: > 1000 }` asks whether the value's `Total` is over $1000$, without naming a variable or opening a block.
4. **Discard arm (`_`)**: The final arm matching anything left, including `null`. Over an open hierarchy it is not optional decoration; it is where the unknown case is decided, usually by throwing.

## Terms used in this lesson: the modern shapes
<!-- bite: 01517869-cfa4-403b-9763-8385b720e14a -->

5. **Exhaustiveness**: The compiler's judgement that a switch expression's arms cover every possible input. Over an enum naming every member it can be proved for today's members; over a type hierarchy C# has no closed union to prove it against, so the discard arm carries the rest.
6. **Required member**: A property a type declares with `required`, so object initialisation refuses to compile until it is set. Combined with `init`, it can be set once at construction and never after.
7. **Collection expression**: A bracketed literal — `[1, 2, 3]`, with `..` spreading one collection into another — usable wherever the target type is known, replacing `new List<int> { ... }` ceremony.
8. **Primary constructor**: Constructor parameters declared on the type itself — `class Service(ILogger logger)` — in scope throughout the type, captured as state wherever members use them.

## Pattern matching
<!-- bite: 48f2303c-ffc6-4526-be0d-760b42d5af43 -->

C# has accumulated a genuinely powerful pattern-matching system, and it changed idiomatic style substantially.

```csharp
// type pattern + declaration
if (shape is Circle c) return Math.PI * c.Radius * c.Radius;

// switch EXPRESSION — returns a value, exhaustiveness-checked
var area = shape switch
{
    Circle c            => Math.PI * c.Radius * c.Radius,
    Rectangle r         => r.Width * r.Height,
    Triangle { Base: var b, Height: var h } => 0.5 * b * h,
    null                => throw new ArgumentNullException(nameof(shape)),
    _                   => throw new NotSupportedException($"{shape.GetType()}")
};
```

## Pattern matching: why it matters beyond brevity
<!-- bite: 430e244c-3962-4dad-afd2-4f5b78a1b5ca -->

Brevity is the least of it; the compiler check is the point:

**Why this matters beyond brevity:** a `switch` **expression** must produce a value on every path, so the compiler warns when a case is unhandled. **It moves a class of bug from runtime to compile time**, and it composes — patterns nest arbitrarily.

**Records exist partly to be matched on** → [[languages/07-csharp/03-classes-records-and-structs|note 03]]. `record` + `switch` expression is C#'s answer to algebraic data types, and it's the same shape as [[languages/03-rust/index|Rust's `match`]] — with the notable gap that **C# has no closed union type**, so exhaustiveness over a type hierarchy can't be fully proven and you still need a `_` arm. That gap is a stated language rule here, not a behaviour anyone ran: the proof claim is about what the compiler checks, labelled reference in the "About" section.

## Property, relational and list patterns
<!-- bite: 10d84c13-c760-480a-8a60-3b471fa65bd4 -->

```csharp
// property patterns
var discount = order switch
{
    { Customer.IsVip: true, Total: > 1000 } => 0.20m,
    { Total: > 500 }                        => 0.10m,
    _                                       => 0m
};
```

Read top to bottom, first fitting arm wins: a VIP bill over $1000$ never reaches the over-$500$ arm, however well it would also fit. The discount verdicts here are asserted in the diagram model as a decision table.

## Relational and list patterns
<!-- bite: e1073568-67f1-489a-9484-220d857160f0 -->

Two more pattern shapes ask range and shape questions the same way — bands asserted in the model, list patterns asserted by shape: empty, one element, first-and-last.

```csharp
// relational and logical patterns
var band = temp switch
{
    < 0        => "freezing",
    >= 0 and < 15 => "cold",
    >= 15 and < 25 => "mild",
    _          => "hot"
};

// list patterns (C# 11)
var describe = numbers switch
{
    []             => "empty",
    [var single]   => $"one: {single}",
    [var first, .., var last] => $"{first} … {last}",
};
```

## Step 1: order states through one switch expression
<!-- bite: 0acf2198-f3d3-4574-a7f7-55d20728260b -->

Create `OrderRules.cs` in `menu/` — the customer and bill shapes the patterns ask about, then the two decision functions:

```csharp
public record Customer(string Name, bool IsVip);
public record Bill(Customer Customer, decimal Total);
public static class OrderRules
{
    public static string StatusLine(Order order) => order.Status switch
    {
        OrderStatus.Placed    => "acknowledge the order",
        OrderStatus.Preparing => "show kitchen working",
        OrderStatus.Ready     => "notify order ready",
        OrderStatus.Delivered => "close the order",
        OrderStatus.Cancelled => "check the refund",
        _                     => throw new NotSupportedException($"{order.Status}")
    };
    public static decimal Discount(Bill bill) => bill switch
    {
        { Customer.IsVip: true, Total: > 1000 } => 0.20m,
        { Total: > 500 }                        => 0.10m,
        _                                       => 0m
    };
}
```

## Step 1 continued: spend the switches in `Program.cs`
<!-- bite: 99f48145-c20d-4871-b09a-0968d9673599 -->

Now spend both decision functions from `Program.cs`:

```csharp
Console.WriteLine(OrderRules.StatusLine(new Order(1, "Jollof rice", 2500m, OrderStatus.Ready)));
Console.WriteLine(OrderRules.Discount(new Bill(new Customer("Ada", true), 1200m)));
```

**Done when** the programme should print `notify order ready` then $0.20$ — the Ready arm for the state, the first discount arm for the VIP bill — and you can say which arm an unknown status would reach: the discard, throwing.

## Seeing the decision table
<!-- bite: 083aa642-5e7d-4ce6-8169-8ee13e7b4228 -->

Step 1's status arms as one table. The diagram model implements the same switch in Python and asserts every row — Placed, Preparing, Ready, Delivered, Cancelled, and the unknown state reaching the discard — before drawing.

![Pattern matching as a decision table in arm order: Placed acknowledges, Preparing shows kitchen working, Ready notifies order ready, Delivered closes, Cancelled checks the refund, and an unknown state falls to the discard arm](images/cs-pattern-decision.svg)

## The syntax that removed the ceremony
<!-- bite: a658145f-0cc2-4bd8-8d23-7f4c8d24f268 -->

**Top-level statements** — no class, no `Main`:
```csharp
Console.WriteLine("Hello");
```

**File-scoped namespaces** — one less level of indentation across every file:
```csharp
namespace MyApp.Services;
```

**Global usings** — declare once, available everywhere:
```csharp
global using System.Text.Json;
```
With `<ImplicitUsings>enable</ImplicitUsings>`, the common namespaces are already there.

**Target-typed `new`:**
```csharp
Dictionary<string, List<int>> map = new();      // type not repeated
```

## Collection expressions and raw strings
<!-- bite: bc36c607-e447-4b78-808a-ca7cde931f3b -->

**Collection expressions** (C# 12) — a bracketed literal whose element type comes from where it lands:
```csharp
int[] a = [1, 2, 3];
List<int> b = [..a, 4, 5];          // spread
```

The spread `..a` pours the existing collection's elements into the new one, in place, so `b` holds $5$ elements: $1, 2, 3$ from `a`, then $4, 5$ appended. The model asserts exactly that list. Prices spread the same way — `[..prices, 400m]` over the three dish prices totals $5200$ — asserted beside it.

**Raw string literals** — no escaping, which is transformative for JSON and SQL:
```csharp
var json = """
    { "name": "Ada", "path": "C:\Users" }
    """;
```

## Required and init: a draft that cannot start half-built
<!-- bite: bd0cd4f4-bfde-41d0-a4f1-15f440db9073 -->

A positional record like `Order` makes every part mandatory at construction. For types built by name, `required` gives the same guarantee property by property, and `init` makes each member settable only during that construction:

```csharp
public record OrderDraft
{
    public required string DishName { get; init; }
    public decimal Total { get; init; }
    public OrderStatus Status { get; init; } = OrderStatus.Placed;
}

var draft = new OrderDraft { DishName = "Jollof rice", Total = 2500m };
var halfBuilt = new OrderDraft { Total = 2500m };   // ✗ refused: DishName is required
```

The refusal is a stated language rule, modelled in the diagram script as a missing-field check — asserted there as *the lesson's shape*, not as a compiler message this vault observed. What you gain is an order draft that cannot exist nameless; what you pay is a constructor-shaped obligation spread over the properties, which a positional record already states more compactly when the parts never change.

## Primary constructors, honestly
<!-- bite: 59df8538-6245-427c-bcf2-19fadac85687 -->

**Primary constructors** (C# 12):
```csharp
public class Service(ILogger logger, IRepository repo)
{
    public void Run() => logger.LogInformation("{Count}", repo.Count);
}
```

**That last one deletes the field-declare-assign triplet** that made C# constructors verbose for twenty years.

## Primary constructors: the captured state
<!-- bite: dc3aae98-d2c1-4153-acea-17ac405969c3 -->

The deletion has a cost side, and it is captured state. The honest half of the story, stated as reference: parameters are in scope for the whole type body, and wherever a member uses one the compiler captures it as state — effectively a hidden field holding `logger` for `Run`'s lifetime. That is convenient for small services and surprising in a large type, where a parameter quietly becomes captured state readers must hunt for, and where an explicit constructor's field list is the clearer contract. On `menu/` the captured shape is small enough to read at a glance:

```csharp
public class PriceList(IReadOnlyList<Dish> dishes)
{
    public decimal Total() => dishes.Sum(d => d.Price);
}
```

Here `dishes` is captured once and `Total()` reads it — the same total the generic `Sum` reached in [[languages/07-csharp/05-generics-and-constraints|lesson 05]], $4800$ over the three prices.

## Step 2: the report, rebuilt without the ceremony
<!-- bite: 9dc35c09-e019-44de-b298-9dbba6a144b3 -->

Rebuild the report line using the new shapes together — a required draft, a spread collection, a primary-constructor price list:

```csharp
var draft = new OrderDraft { DishName = "Jollof rice", Total = 2500m };
decimal[] prices = [2500m, 1400m, 900m];
List<decimal> withDelivery = [..prices, 400m];
Console.WriteLine(draft.DishName);
Console.WriteLine(withDelivery.Count);
Console.WriteLine(new PriceList(menu).Total());
```

**Done when** the programme should print `Jollof rice`, then $4$, then $4800$ — the draft's required name, the spread list's length ($3$ prices plus the $400$m delivery line), and the captured price list's total, all through the shapes this lesson just priced.

## Deconstruction and tuples
<!-- bite: 1a2c0e70-813f-4a53-8624-47dfbf172552 -->

```csharp
var (name, age) = person;                        // deconstruct a record
(int min, int max) MinMax(int[] xs) => (xs.Min(), xs.Max());
var (lo, hi) = MinMax(numbers);
(a, b) = (b, a);                                 // swap
```

**Value tuples are structs**, so they don't allocate — genuinely useful for multiple return values without defining a type. Over the menu prices, `MinMax` returns $(900, 2500)$ — the cheapest and dearest dish — asserted in the model beside the spread total.

**Use them for local, private returns.** For anything crossing a public API boundary, a `record` gives you names that survive and can gain members later.

## What this adds up to
<!-- bite: 365d03d0-e268-4a93-bd24-944b6a027c6a -->

**C# written in 2026 looks substantially different from C# written in 2015.** The verbosity that gave it a reputation — `public class Program { public static void Main(string[] args) { ... } }`, explicit types everywhere, hand-written equality — is mostly gone.

**The practical warning:** most C# tutorials, Stack Overflow answers and existing codebases predate these features. You'll read old style constantly, and Unity's older language versions won't accept much of this → [[languages/07-csharp/01-installing-and-setting-up-csharp|note 01]].

## Worked example 1: the discount arms, first match wins
<!-- bite: d03e3e18-324d-4407-b504-962b3e08e0c2 -->

Four bills through the discount switch, arms tried top to bottom. Each bill is a `Customer` and a `Total`:

1. **VIP, $1200$ total.** Arm 1 asks: IsVip true *and* Total $> 1000$? Both hold — $0.20$ wins immediately. Discount amount: $1200 \times 0.20 = 240$.
2. **Non-VIP, $1200$ total.** Arm 1 fails on IsVip. Arm 2 asks Total $> 500$: yes — $0.10$. Amount: $1200 \times 0.10 = 120$.
3. **VIP, $400$ total.** Arm 1 fails on the total. Arm 2 fails too ($400$ is not over $500$). Discard — $0$.
4. **Non-VIP, $600$ total.** Arm 1 fails. Arm 2 holds — $0.10$. Amount: $600 \times 0.10 = 60$.

**Answer:** $0.20$, $0.10$, $0$, $0.10$ — the table asserted in the model, where the order of the arms is part of the meaning: swap arms 1 and 2 and case 1 changes its answer.

## Worked example 2: the order-state table, including the unknown
<!-- bite: 494371be-60c0-4554-ba6d-e56787e53966 -->

Each state through `StatusLine`, in arm order:

1. **Placed.** First arm matches: `acknowledge the order`.
2. **Preparing.** Placed fails, Preparing matches: `show kitchen working`.
3. **Ready.** The third arm matches: `notify order ready` — Step 1's printed line.
4. **Delivered, then Cancelled.** `close the order`, then `check the refund`, each on its own arm.
5. **A state no arm names.** Every arm fails, the discard arm throws `NotSupportedException` carrying the state — the unknown case decided loudly instead of falling through to a silent default.

**Answer:** five named arms, five answers, and the discard arm as the sixth row of the table — the exhaustiveness hole plugged on purpose, since C# has no closed union to plug it for you over an open hierarchy.

## Worked example 3: collection expression, spread counted
<!-- bite: 7be67346-6d4c-40fa-8ed0-fea9d8ac1a59 -->

Building `[..a, 4, 5]` where `a` is $[1, 2, 3]$, element by element:

1. **Target declared.** `List<int> b = [..a, 4, 5]` — the target type is known, so the brackets suffice; no `new List<int>` written.
2. **Spread.** `..a` pours in $1$, then $2$, then $3$. Running contents: $[1, 2, 3]$.
3. **Append.** $4$ goes in, then $5$. Length: $3 + 2 = 5$. Contents: $[1, 2, 3, 4, 5]$.
4. **Prices twin.** $[..prices, 400]$ over $[2500, 1400, 900]$: $2500 + 1400 = 3900$, $3900 + 900 = 4800$, $4800 + 400 = 5200$.

**Answer:** $[1, 2, 3, 4, 5]$ at length $5$, and the prices twin totalling $5200$ — both asserted in the model.

## The C# in this lesson
<!-- bite: ece16fba-bbf7-469f-b7b0-473faabd6dc4 -->

1. **First-match arms**: a switch expression is a decision table read top to bottom — arm order is semantics, as the VIP bill's escape from the second arm shows.
2. **Nested property questions**: `{ Customer.IsVip: true, Total: > 1000 }` asks two questions of one value in one pattern, where an `if` nest would spend three lines and two braces.
3. **Exhaustiveness as compiler rule**: a value-producing switch must answer everywhere; proved over a fully named enum, carried by the discard arm over open hierarchies — stated, labelled reference here.
## The C# in this lesson: continued
<!-- bite: 47eec016-f4ad-49b5-ac20-c53cc6f8d45c -->

The remaining points are the modern shapes and their prices:

4. **Collection expressions**: target-typed brackets with `..` spread replace constructor ceremony and count their elements plainly.
5. **`required` plus `init`**: mandatory-at-construction members settable once, for named construction where a positional record's compactness does not fit.
6. **Primary-constructor capture**: parameters in scope throughout the type and captured as state where members use them — deletion of the triplet, with the hidden fields named honestly.
7. **Deconstruction and tuples**: positional records unpack by name, value tuples return pairs without a type or an allocation, swaps stay one line.

## Common pitfalls and traps
<!-- bite: 293a24a0-bf74-4526-8230-caa8e8477fc9 -->

1. **Ordering arms by habit instead of by question.** First match wins, so a general arm placed above a specific one quietly eats the specific case — the VIP bill would take $0.10$ forever. Specific arms go first, on purpose.
2. **Forgetting the discard arm's job.** Over an open hierarchy the `_` arm is the only row handling the unknown; left as `_ => 0m` silence, a new state or shape passes unnoticed. Throw, or decide out loud.
3. **Believing exhaustiveness was proved over a hierarchy.** C# has no closed union: naming every shape you know proves nothing about the next one. The compiler covers the switch expression's paths; the discard covers the world's.
## Common pitfalls and traps: continued
<!-- bite: a42a2d2f-4682-41ed-b9d3-b5885645ee8c -->

The remaining traps are about construction shapes and old tutorials:

4. **Setting a `required` member after construction.** `init` permits the value once, in the initializer — later assignment is the refusal the keyword exists to give. Build the draft whole, or build a new one with `with`.
5. **Primary-constructor parameters treated as locals.** They are captured state wherever members use them — hidden fields with a reader's-eye view of the parameter list. In a large type, prefer the explicit constructor whose fields can be seen.
6. **Tuples crossing public boundaries.** A value tuple's element names are local courtesy; a record's survive, evolve and document. Tuples for private returns, records for anything other code must live with.
7. **Reading pre-2015 tutorials as current style.** Top-level statements, file-scoped namespaces and collection expressions will look foreign in old answers — and Unity's older language versions refuse several of them outright.

## Check your understanding
<!-- bite: a3abfc84-e251-4af3-9cb1-7c8776b042aa -->

Try each one before you open the answer.

1. <!-- q: mcq id="4719f076" -->
   A VIP bill totalling $1200$ meets the two discount arms — VIP-and-over-$1000$ first, over-$500$ second. Which rate applies?

   - [ ] $0.10$ — both arms fit, so they split it
   - [x] $0.20$ — the first matching arm wins, and arm order is part of the meaning
   - [ ] $0$ — property patterns cannot ask two questions

   <details><summary>Answer</summary>

   $0.20$. Arms are tried top to bottom; the VIP arm fits first, so the over-$500$ arm is never reached for this bill.

   </details>

2. <!-- q: exact id="a2e79b9e" answer="0.1" accept="0.10|10%" -->
   A non-VIP bill totals $600$. Through the same switch, what discount rate?

   <details><summary>Answer</summary>

   $0.10$ — the VIP arm fails on IsVip, the over-$500$ arm fits. Written as a rate: $0.1$.

   </details>

3. <!-- q: gap id="4cf2cc28" answers="required" -->
   An `OrderDraft` whose `DishName` is declared `___` refuses to compile until the initializer sets it.

   <details><summary>Answer</summary>

   `required` — with `init` beside it, the member can be set in that initializer and nowhere after.

   </details>

4. <!-- q: mcq id="1ed4af94" -->
   Why does the shape switch still end in a discard arm that throws, even with every known shape named?

   - [ ] The compiler exige it syntactically
   - [x] C# has no closed union type, so exhaustiveness over the hierarchy cannot be proved — the discard arm decides the unknown case
   - [ ] Switch expressions always throw on the discard arm

   <details><summary>Answer</summary>

   There is no closed set of shapes for the compiler to check against. Naming today's shapes proves nothing about tomorrow's, so the `_` arm carries every future case — here, loudly, by throwing.

   </details>

5. <!-- q: open id="784ad2d9" -->
   A primary-constructor parameter is used inside three methods of a small class. What has the compiler actually built, and when is that a problem rather than a convenience?

   <details><summary>Answer</summary>

   Model answer: the parameter is captured as state — a hidden field the methods read — because the type must retain it beyond construction. Convenient in a small service, where the capture is visible at a glance; a problem in a large type, where parameters silently become fields readers must hunt for and the explicit constructor's field list would have stated the contract plainly.

   </details>

6. <!-- q: exact id="bf283df7" answer="5" -->
   `[..a, 4, 5]` with `a` holding $[1, 2, 3]$ — how many elements does the result hold?

   <details><summary>Answer</summary>

   $3 + 2 = 5$ — the spread pours in three, the two literals append after.

   </details>

## Check your understanding: worked problems
<!-- bite: 3b27069d-e38e-41bf-80a7-02b0055c3fd4 -->

1. <!-- q: exact id="c37298da" answer="0.1" accept="0.10|10%" -->
   A VIP bill totals $800$. The arms are VIP-and-over-$1000$ ($0.20$), over-$500$ ($0.10$), discard ($0$). Which rate, given as a decimal?

   <details><summary>Answer</summary>

   $0.1$ — the VIP arm fails on the total ($800$ is not over $1000$), the over-$500$ arm fits.

   </details>

2. <!-- q: exact id="6fb32b5d" answer="mild" -->
   Temperature $18$ through the bands — freezing below $0$, cold from $0$, mild from $15$, hot as discard. Which band label?

   <details><summary>Answer</summary>

   `mild` — $18 \geq 15$ and $18 < 25$, the third arm's range.

   </details>

3. <!-- q: gap id="a52a24cc" answers="900" -->
   `MinMax` over the menu prices $[2500, 1400, 900]$ returns a tuple; its first element, the minimum, is ___.

   <details><summary>Answer</summary>

   $900$ — the tuple is $(900, 2500)$, cheapest and dearest dish, deconstructed in one line.

   </details>

4. <!-- q: open id="22ec1065" -->
   Reorder the discount arms — over-$500$ first, VIP arm second — and predict the fate of a VIP bill over $1000$, with the reason named.

   <details><summary>Answer</summary>

   Model answer: it silently drops to $0.10$. First match wins, and the reordered first arm now fits every bill over $500$, VIP or not, before the VIP question is ever asked — arm order is the decision table's semantics, so reordering a table is editing its meaning, the way moving a row moves the answer.

   </details>

## Practice — independent task
<!-- bite: b51d8438-19a2-4866-b002-b4bac3ac5e84 -->

1. On `menu/`, add a `Cancelled` bill through `StatusLine` and a VIP bill of $400$ through `Discount`, predicting both rows of the tables before running; then swap the discount arms and re-predict the VIP-$1200$ bill.
2. Build `OrderDraft` both ways once — with `DishName` set, and half-built — and read the compiler's refusal for the omission; then capture the same in a primary-constructor `PriceList` and name the captured field.

**Done when** `menu/` should print `check the refund` for the cancelled order, $0$ for the small VIP bill, $0.10$ after the arm swap on the big VIP bill, and you can recite which shape — positional record, `required`/`init`, primary constructor — you would choose for the next menu type and why.

## Your project so far
<!-- bite: a32063f3-b4a9-49a8-b8ed-4c41a6a20276 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ, generics, events, report, slices, errors, and the decision tables
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
├── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
├── MenuReport.cs        ← concurrent fetches assembled with Task.WhenAll
├── BillBuffer.cs        ← Sum over a Span view, no copied sub-bills
├── MenuErrors.cs        ← DishNotFoundException, MenuSession, and the throwing lookup
└── OrderRules.cs        ← Customer, Bill, and the status and discount switches
```

$9$ files. The menu now decides by pattern: order states route to their lines, VIP bills take their arm, drafts cannot start nameless, and the ceremony is gone from the new code. What it does not yet do is the remaining ground of the language around it — the standard library, testing, and where the runtime's speed actually comes from.

## Tradeoffs, limits and extensions
<!-- bite: e64f6619-a8f4-4b0c-bf1f-f117de358e15 -->

Pattern matching trades nested conditionals for a table whose arm order is load-bearing semantics: reorder a row and the meaning changes, and over open hierarchies the discard arm — not the compiler — carries the unknown case, since C# has no closed union to prove exhaustiveness against. The modern shapes trade explicitness for brevity at different prices: collection expressions and target-typed `new` cost nothing but familiarity, `required`/`init` spread a constructor's obligation over properties, and primary constructors hide captured fields where an explicit constructor would list them. Every verdict here — arm order, spread lengths, the required refusal's shape — is modelled in the diagram script; exhaustiveness and capture are stated language rules, and the behaviour is queued for the first real SDK run in "About this lesson".

## Before moving on
<!-- bite: 7c887fc9-0526-4727-8260-c831707e4cd1 -->

`menu/` decides by pattern — order states routed, VIP bills discount-rated first-match, drafts that cannot start nameless — and the new code is written in the modern shapes without their ceremony. What surrounds `menu/` is still unexamined: the standard library it calls every line, dependency injection built into the platform, and the data-access mistakes that hide behind innocent-looking queries.

**Next:** [[languages/07-csharp/11-the-standard-library-and-ecosystem|11 — The Standard Library and Ecosystem]]. The base class library, `HttpClient` reuse, `DateTimeOffset`, dependency injection as a platform feature — and the N+1 waiting in the data layer.

## Related
<!-- bite: 08d5d414-3eaa-42d4-a6fd-d30b8e67d3d4 -->

- [[languages/07-csharp/03-classes-records-and-structs|records]] — what you match on
- [[languages/03-rust/index|Rust]] — where the pattern matching came from
- [[programming-language-theory/04-type-systems-formally|type systems]] — exhaustiveness

## About this lesson
<!-- bite: e3bbc234-b923-4d6a-979a-2ba108811031 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so every switch, spread and constructor shape above is what those programmes should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (status arms Placed through Cancelled mapped, unknown state raising; discount VIP-$1200$ at $0.20$ before the over-$500$ arm, non-VIP-$1200$ at $0.10$, small VIP at $0$; bands at $-1, 0, 14, 15, 24, 25$; spread $[1, 2, 3, 4, 5]$ at length $5$ and prices totalling $5200$ with the $400$ line; `MinMax` $(900, 2500)$; required-`DishName` draft refused as a missing field) — asserted there before drawing, not observed .NET behaviour. Exhaustiveness over enums, the missing closed union over hierarchies, primary-constructor capture and the `required` refusal are stated as language rules following the original text, labelled reference — no compiler run observed them. A LIVE-style queue entry for this subject puts the discard arm over an unknown state and the first-match arm order first among this lesson's risks on the first real SDK run.
- **Level:** Intermediate. Part of [[languages/07-csharp/index|C#]]: the features that make current C# feel like a different language from the one people remember. `[reference]` — from the C# language reference, Aug 2026; no C# projects in this vault.
- **Sources:** the C# language reference (reference, Aug 2026).
