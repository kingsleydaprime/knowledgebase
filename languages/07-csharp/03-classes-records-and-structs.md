---
id: 216fedb6-9503-4ff8-b5c3-f186240de0f9
---

# Classes, Records and Structs

**Classes, records and structs are the three main ways C# lets you define your own types — a class for things with behaviour and identity, a record for plain data compared by value, and a struct for small values copied by value.**

## Before you start
<!-- bite: 02f4e5b2-e2e3-4658-b98a-5707360452c0 -->

You should have `menu/` from [[languages/07-csharp/02-the-type-system|02 — The Type System]]: the greeting, the bill at `decimal` prices, and a promo code allowed to be absent. The project file still carries the nullable switch from [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]].

After this lesson you will be able to:

1. Declare a class with properties, an `init` setter and a primary constructor, and say what each removed.
2. Declare a record and predict `==`, `Equals`, `GetHashCode` and a `with` copy for two instances.
3. Declare a `readonly record struct`, and explain the mutable-struct footgun and the ever-present `default`.
4. Choose between class, record, struct and interface for a new type, and defend the choice in one sentence.

If "copied or shared" from the last lesson is still fuzzy, re-read its first section before this one: every choice here is that choice, made deliberately.

## What classes, records and structs are
<!-- bite: e862adc3-088c-41eb-9b96-7e045841ccb2 -->

Classes, records and structs are the three main ways C# lets you define your own types. A class suits things with behaviour, like a player in a game, a record suits plain data, like an order receipt, and a struct suits small values, like a point on a screen. This lesson shows how each one works and which to reach for — and the deciding questions are always the type system's: is it copied or shared, and is it compared by identity or by value?

## Think of it like this
<!-- bite: a15595b8-5edf-4651-8e46-525f747a475b -->

Think of three kitchen objects. The stand mixer is a class: one shared machine with dials and behaviour, borrowed by whoever is cooking, and "the mixer" means that one machine. A recipe card is a record: plain written data — ingredients, quantities, time — and two cards with identical writing are the same recipe wherever they were printed. A pinch of salt measured into a spoon is a struct: a tiny value, handed over by copying the spoonful, impossible to share because there is nothing to share.

**Where the analogy stops working.** Recipe cards do not come with automatic equality machinery, and spoons do not have a hidden empty spoonful that always exists. C# records generate `Equals` and `GetHashCode` from their values, and every struct has a parameterless `default` you cannot prevent — both facts matter below, and neither has a kitchen counterpart.

## Where we stopped
<!-- bite: 39351929-7722-4fca-835c-d198b4ae83cd -->

`menu/` knows its dishes as loose variables: a name here, a price there, the bill added by hand. Nothing checks that a name, its price and its availability travelled together, and two mentions of "jollof, 2500, available" are two unrelated facts that can drift. This lesson gives each dish one declaration — a record — and gives a serving size a small struct, on the same folder.

## Terms used in this lesson
<!-- bite: 3fb285c3-326c-4a5e-9044-10ac6ad331b5 -->

1. **Class**: A reference type for behaviour and identity — a service, a controller, an entity with a database id. Two class instances with identical fields are still two objects.
2. **Property**: A declared member with `get` (and maybe `set` or `init`) instead of a raw field, so logic can be added later at no call-site cost. A computed property has only a `get` expression.
3. **`init` setter**: Settable only during construction, including object-initialiser syntax — immutability without a long constructor.
4. **Primary constructor**: Parameters declared in the type header, usable in member initialisers — the C# 12 ceremony cut for simple types.
5. **Record**: A class (or struct) with value-based equality generated for you: `Equals`/`GetHashCode` over the values, a `ToString()` that prints them, deconstruction, and `with` expressions.
## Terms used in this lesson: values and contracts
<!-- bite: cb108045-ba9b-41f8-8db7-fb6da60db4f9 -->

6. **`with` expression**: `a with { Y = 99 }` makes a copy of a record with named members changed; the original is untouched.
7. **Struct**: A value type, copied on assignment and stored inline — right for small values, wrong for large or identity-bearing ones.
8. **`readonly record struct`**: The modern default for small value types: value semantics, value equality, no defensive copies, no heap allocation.
9. **Interface**: A contract of members a type may implement. A type can implement many interfaces and inherit one class.
10. **`sealed`**: Marks a class that cannot be inherited from — it documents intent and lets the JIT devirtualise calls.

## Classes
<!-- bite: 9254ab88-acc6-42e3-8bda-a6879039336a -->

Reference types, the workhorse. Standard OOP.

```csharp
public class Account
{
    private decimal _balance;
    public string Owner { get; }                       // get-only
    public decimal Balance => _balance;                // expression-bodied

    public Account(string owner, decimal opening = 0)
    {
        if (opening < 0) throw new ArgumentException("negative opening balance");
        Owner = owner; _balance = opening;
    }

    public void Deposit(decimal amount)
    {
        if (amount <= 0) throw new ArgumentOutOfRangeException(nameof(amount));
        _balance += amount;
    }
}
```

## Properties, init and primary constructors
<!-- bite: c37823bd-8691-4abe-873a-e0c0b2981f9b -->

**Properties are the thing to notice.** C# has real properties, so there is no getter/setter boilerplate and no cost to starting with a field-like property and adding logic later:

```csharp
public string Name { get; set; }              // auto-property
public string Name { get; init; }             // settable only during construction
public decimal Total => Price * Quantity;     // computed, read-only
```

**`init` is the one that changed practice.** It gives you object-initialiser syntax *and* immutability, which previously required a constructor with ten parameters.

**Primary constructors** (C# 12) cut the ceremony further:

```csharp
public class Account(string owner)
{
    public string Owner { get; } = owner;
}
```

## Step 1: feel the class/read-write trade on the bill
<!-- bite: 1a8b2db6-965c-476d-b8d1-17a32fed75d0 -->

On `menu/`, keep the bill but guard it the class way for one screenful — a tiny `Bill` class whose `Total` is computed, so the number can never disagree with its lines:

```csharp
class Bill
{
    public decimal Jollof { get; init; } = 2500m;
    public decimal Beans { get; init; } = 1400m;
    public decimal Total => Jollof + Beans;   // computed, always consistent
}
var bill = new Bill();
Console.WriteLine(bill.Total);
```

**Done when** the programme should print $3900$ — the same total as [[languages/07-csharp/02-the-type-system|lesson 02]], now un-drift-able because nobody can set `Total` to a wrong value — and you can name which members are `init`, which are computed, and why identity (this one bill, remembered) is the right semantics over value equality here.

## Records — use these for data
<!-- bite: 046e455b-4836-4d17-86db-5b17e5e48b25 -->

**A record is a class (or struct) with value-based equality generated for you.**

```csharp
public record Point(int X, int Y);
```

That single line gives you: a constructor, `init`-only properties, **`Equals`/`GetHashCode` comparing values**, `ToString()` printing the contents, deconstruction, and `with` expressions.

```csharp
var a = new Point(1, 2);
var b = new Point(1, 2);
a == b                      // true  ← value equality, not reference
var c = a with { Y = 99 };  // non-destructive mutation
Console.WriteLine(a);       // Point { X = 1, Y = 2 }
```

## Record or class: choosing by equality
<!-- bite: bfa6b688-6ec9-4b76-98f1-63dfbdf9f5ae -->

**Compare the class equivalent**: ~40 lines of `Equals`, `GetHashCode`, `ToString` and a copy constructor, all of which drift when a field is added.

**Use a record when the type is data** — DTOs, API models, domain values, events, configuration. **Use a class when the type has behaviour and identity** — a service, a controller, an entity with a database id.

**The equality point matters more than it looks:** two `Point` classes with the same coordinates are *different objects*; two `Point` records are *equal*. For value-like concepts, reference equality is almost always the wrong default, and getting it right by hand is exactly the `__eq__`/`__hash__` contract people forget → [[languages/06-python/05-classes-and-the-object-model|Python note 05]].

## Step 2: give each dish one record declaration
<!-- bite: d27e4b6b-dea4-42e5-9275-7d120e189b9a -->

Replace the loose bill variables with the dish as data — the record this lesson exists to produce. Create `Dish.cs` in `menu/` holding the declaration, and build the list in `Program.cs`:

```csharp
// Dish.cs
public record Dish(string Name, decimal Price, bool Available);

var menu = new List<Dish>
{
    new("Jollof rice", 2500m, true),
    new("Beans and plantain", 1400m, true),
    new("Moi moi", 900m, false),
};
foreach (var dish in menu) Console.WriteLine(dish);
```

**Done when** the programme should print three `Dish { ... }` lines from the record's generated `ToString()`, the first two dishes' prices re-add to the lesson-02 total in your head ($2500 + 1400 = 3900$), and no loose price variable remains beside a name it does not belong to.

## Seeing record equality against class identity
<!-- bite: 37010076-8747-4847-9ab2-eaef61b0f470 -->

The picture puts the two defaults side by side: same coordinates, opposite verdicts.

![Record equality against class identity: two class points with the same coordinates are different objects and not equal, while two records with X 1 and Y 2 are equal with the same hash, and with Y 99 makes a changed copy leaving the original at Y 2](images/cs-record-equality.svg)

## Structs
<!-- bite: 858b10dc-b141-4f78-a838-dbb887bda9cc -->

Value types. Copied on assignment, stored inline.

```csharp
public readonly record struct Vector2(float X, float Y)
{
    public float Length => MathF.Sqrt(X * X + Y * Y);
    public static Vector2 operator +(Vector2 a, Vector2 b) => new(a.X + b.X, a.Y + b.Y);
}
```

**`readonly record struct` is the modern default for small value types** — value semantics, value equality, no defensive copies, and no heap allocation.

## The struct rules
<!-- bite: 9eca5c69-7e11-4a74-bbc7-f2fc186b5db8 -->

**The rules:**

- **Keep them small** — every assignment and every argument pass copies the whole thing
- **Make them `readonly`.** A mutable struct is a genuine footgun: `list[0].X = 5` on a `List<MutableStruct>` mutates a *copy* and silently does nothing
- **Watch for boxing** — passing one as `object` or a non-generic interface allocates
- **A struct always has a parameterless default** (`default(T)`, all fields zeroed) that you cannot prevent

**This is why game code is full of structs**: an array of 10,000 `Vector3` structs is one contiguous 120 KB block; the class version is 10,000 heap objects with terrible locality.

## Step 3: a serving size as a readonly record struct
<!-- bite: 3091f2bc-c7d4-4fb9-b5ec-301005ddd3a6 -->

Give a dish a small values-only companion, sized like the `Vector2` above — two fields' worth, never a heap object. Add it to `Dish.cs`, and use it from `Program.cs`:

```csharp
// Dish.cs
public readonly record struct Serving(decimal Grams);
var portion = new Serving(350m);
var same = portion with { Grams = 400m };
Console.WriteLine(portion);   // Serving { Grams = 350 }
Console.WriteLine(same);      // Serving { Grams = 400 }
```

**Done when** both lines should print as shown — the `with` copy carries $400$ while the original portion keeps $350$ grams — and you can state the two caveats that came with the struct: it copied on assignment (`same` never touched `portion`), and `default(Serving)` exists with $0$ grams whether you authored a constructor or not.

## Interfaces
<!-- bite: bf1270b8-db44-48ef-9749-c7f9cdc1f6c8 -->

```csharp
public interface IRepository<T>
{
    Task<T?> GetAsync(int id);
    Task SaveAsync(T item);

    async Task<T> GetRequiredAsync(int id)          // default implementation (C# 8+)
        => await GetAsync(id) ?? throw new KeyNotFoundException();
}
```

**Interfaces are how you get substitutability**, and C# leans on them heavily — dependency injection is built into ASP.NET Core around them.

**Prefer interfaces to abstract classes** unless you genuinely need shared state. A type can implement many interfaces and inherit one class.

## Inheritance, briefly
<!-- bite: 1f5d7e61-c675-4e71-9eac-59668876da86 -->

C# has single inheritance, `virtual`/`override`, and `sealed`.

**The modern consensus applies here as everywhere: prefer composition.** Deep hierarchies age badly, and C#'s records, interfaces with default implementations, and generics cover most of what inheritance used to be reached for.

**`sealed` is worth using deliberately** — it documents intent and lets the JIT devirtualise calls, which is a small real performance win.

## Which to reach for
<!-- bite: f264e312-c26b-462d-9fb0-43114016462b -->

| The type is… | Use |
|---|---|
| Data, immutable, compared by value | **`record`** |
| Small value, performance-sensitive | **`readonly record struct`** |
| Behaviour, identity, injected | **`class`** |
| A contract | **`interface`** |

## Worked example 1: record equality and hash, traced
<!-- bite: 771b40e8-ff74-4f4a-9291-0a67c6e14cca -->

Two `Point` records, `(1, 2)` built twice, then one `with`:

1. **Build.** `a = (1, 2)`, `b = (1, 2)`. Different heap objects, identical values.
2. **Compare.** Record `==` asks the generated `Equals`: $X$ matches ($1 = 1$) and $Y$ matches ($2 = 2$), so `a == b` is `true`.
3. **Hash.** `GetHashCode` is generated from the same values, so both hashes agree — the precondition a hash table needs to find `b` when `a` was the key.
4. **Copy.** `c = a with { Y = 99 }` builds $(1, 99)$. `a` still reads $(1, 2)$; `c` differs from `a` in exactly one field.

**Answer:** equal, same hash, one dictionary slot — and the `with` copy changed one field without touching the original.

## Worked example 2: the class version of the same two points
<!-- bite: 8745a8a2-d0dc-4862-ac2b-4ab527a0e7fc -->

Same coordinates, declared as a class, field by field:

1. `a.X = 1, a.Y = 2`; `b.X = 1, b.Y = 2`. Every value matches — and the inherited comparison asks about identity instead.
2. `a == b` answers `false`: two objects, one each. Reference equality is the class default, and value equality must be hand-written (~40 lines of `Equals`, `GetHashCode`, `ToString` and copy logic) — all of which drift the day a field is added and the hand code is not updated with it.
3. In a dictionary, `b` would not find `a`'s slot under the default hash: the lookup misses even though the data matches.

**Answer:** the class default is "same object?", the record default is "same values?" — choose per type, deliberately, because the wrong default fails silently.

## Worked example 3: the mutable-struct footgun and the 120 KB block
<!-- bite: 063081cb-13db-4bac-8938-e4d2e375052e -->

Two struct facts, traced with their numbers:

1. **The footgun.** `list[0].X = 5` on a `List<MutableStruct>`: indexing a list hands back a *copy* of the element, so the assignment writes $5$ into a temporary. The list still holds the old value, and nothing warns. Making the struct `readonly` removes the writable-copy illusion at the type level.
2. **The block.** A `Vector3` is three floats: $4 + 4 + 4 = 12$ bytes. For $10{,}000$ of them: $12 \times 10000 = 120000$ bytes — the one contiguous ~120 KB block, against $10{,}000$ separate heap objects for the class version.

**Answer:** small, readonly, copied-by-value is the struct bargain — contiguous storage and no defensive copies, paid for with copies on every pass and a `default` you cannot forbid.

## The C# in this lesson
<!-- bite: 70d09391-02c5-4d20-9666-f4ceac2a8aeb -->

1. **Properties over fields**: `{ get; set; }`, `{ get; init; }` and computed `=>` expressions are declarations with room to grow logic; the call site never changes when a field later needs a guard.
2. **`init` setters**: Construction-time-only writes. They made immutable-by-default data practical without ten-parameter constructors.
3. **Primary constructors**: Header parameters captured by member initialisers (`public class Account(string owner)`), cutting the boilerplate constructor every simple type used to carry.
4. **Record-generated equality**: `Equals`/`GetHashCode`/`ToString` from the declared values, plus deconstruction — one line buys the contract a class hand-writes in ~40 lines.
5. **`with` copies**: Non-destructive mutation for records and record structs; the original is a bystander, the result a new value.
6. **Interface default implementations**: `GetRequiredAsync` ships in the interface (C# 8+), so every implementer inherits the guard-and-throw behaviour for free.
7. **`sealed` classes**: No inheritance below them; the JIT can devirtualise calls on a sealed type, a small win bought by declaring the closedness.

## Common pitfalls and traps
<!-- bite: 72b8691e-29e8-4e6e-9b1d-c1826cce20f2 -->

1. **Reaching for a class for plain data.** Identity equality, hand-rolled `Equals` drift, and mutable-by-default objects for what is really a receipt. Data wants a record.
2. **Mutable structs.** Copies diverge, `list[0].X = 5` writes a temporary, and defensive copies appear wherever the compiler cannot prove readonly. Make small structs `readonly record struct`.
3. **Assuming a struct needs a constructor to exist.** `default(T)` — all fields zeroed — always exists and cannot be prevented. A validation that only lives in a constructor does not cover the default path.
4. **Boxing a struct through `object` or a non-generic interface.** The copy-into-a-heap-box tax again: zero allocation is the struct's whole argument, and boxing spends it silently.
5. **Deep inheritance where composition was available.** Single inheritance plus records, interface defaults and generics cover most of what hierarchies are reached for; depth ages badly.

## Check your understanding
<!-- bite: 39febae8-13e2-4d46-b2b7-db52af70b627 -->

Try each one before you open the answer.

1. <!-- q: mcq id="65951162" -->
   Two `Point` records both hold $(1, 2)$. What is `a == b`?

   - [ ] False — different objects
   - [x] True — record equality compares values
   - [ ] A compile error — records have no `==`

   <details><summary>Answer</summary>

   True. The generated `Equals` compares $X$ and $Y$; identity is never consulted. The same coordinates as a class would compare false.

   </details>

2. <!-- q: exact id="624d56ee" answer="99" -->
   `var c = a with { Y = 99 }` where `a.Y` was $2$. What is `c.Y`?

   <details><summary>Answer</summary>

   $99$, from the copy. `with` builds a new record with `Y` changed; `a.Y` still reads $2$.

   </details>

3. <!-- q: gap id="6b716d34" answers="init" -->
   A property that can be set only during construction uses the ___ setter.

   <details><summary>Answer</summary>

   `init` — object-initialiser syntax with immutability, the point that changed how data types are written.

   </details>

4. <!-- q: mcq id="af2dee23" -->
   A small point type is passed around constantly and must never alias. Which declaration fits?

   - [ ] A mutable class
   - [x] A `readonly record struct`
   - [ ] A deep class hierarchy

   <details><summary>Answer</summary>

   `readonly record struct` — copied by value, stored inline, equal by value, no defensive copies. Make it readonly or the copies diverge.

   </details>

5. <!-- q: open id="671f6d7a" -->
   Why does record equality matter beyond convenience — what breaks when equal-by-value data is compared by identity?

   <details><summary>Answer</summary>

   Model answer: lookups. A hash table finds a key only if equal values also hash equally; with identity equality a second `Point(1, 2)` record-as-class misses the first one's slot and the dictionary silently behaves as if the entry were absent. Value-like concepts need the value contract generated correctly — which is exactly the hand-written contract people forget.

   </details>

6. <!-- q: exact id="6e7d2891" answer="120000" -->
   $10{,}000$ `Vector3` structs at $12$ bytes each, in one inline array. How many bytes is the block?

   <details><summary>Answer</summary>

   $12 \times 10000 = 120000$ bytes — the contiguous ~120 KB block, against ten thousand separate heap objects for the class version.

   </details>

## Check your understanding: worked problems
<!-- bite: ee978098-4902-4f5e-a096-ad8d622c536b -->

1. <!-- q: exact id="a16aaf04" answer="2" -->
   Records `a = (3, 4)` and `b = (3, 4)`. Both coordinates match ($3 = 3$ and $4 = 4$). How many coordinates match in all, and so do the records compare equal?

   <details><summary>Answer</summary>

   $2$ coordinates match — $3 = 3$ and $4 = 4$ — so the records compare equal. Fresh coordinates, same rule: every member must match.

   </details>

2. <!-- q: exact id="87df7809" answer="400" -->
   A `Serving` record struct starts at $350$ grams. `portion with { Grams = 400m }` makes a copy. How many grams does the copy hold?

   <details><summary>Answer</summary>

   $400$ grams in the copy; the original `portion` still holds $350$. One field changed, one object untouched.

   </details>

3. <!-- q: exact id="cea88dc6" answer="0" -->
   `default(Serving)` has every field zeroed, constructor or not. What grams value does it hold?

   <details><summary>Answer</summary>

   $0$ — the parameterless default always exists for a struct and cannot be prevented. Validation living only in a constructor never sees this path.

   </details>

4. <!-- q: open id="146d2def" -->
   A `List<MutableStruct>` element is edited with `list[0].X = 5` and the list still shows the old value afterwards. Explain the mechanism, and name the declaration change that removes the trap.

   <details><summary>Answer</summary>

   Model answer: indexing the list returns a copy of the struct element, so the assignment writes $5$ into that copy and it is discarded; the stored element never changed and nothing warned. Declaring the struct `readonly` (a `readonly record struct`) removes the mutable-copy illusion — there is no writable member for the copy to diverge through.

   </details>

## Practice — independent task
<!-- bite: 1bf1bbd8-91f6-4042-80c6-6e82389a961f -->

1. Add a fourth dish record that duplicates the first dish's values exactly, then ask the programme whether the two records are `==` and whether a dictionary keyed by the first finds the second under that key. Predict both answers before running.
2. Change `Serving.Grams` handling: try to set it after construction on the readonly struct and note the compiler's refusal; then do the same experiment on a mutable copy of the struct in a scratch file.

**Done when** the programme should print your predicted equality and hash-lookup outcomes for the duplicate dish, the `with` serving copy shows $400$ beside an untouched $350$ original, and you can defend class/record/struct/interface for a dish, a serving and a bill in one sentence each.

## Your project so far
<!-- bite: 44073fe4-0bd3-42ee-88bf-ecc4bc676a82 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← greeting, bill, and the copy/share traces from lessons 01–02
└── Dish.cs              ← record Dish (Name, Price, Available) and readonly record struct Serving
```

$3$ files. Dishes are now single declarations that cannot drift apart, and equality over them is value equality. What the menu still cannot do is *ask* anything of the list — filter it, total it, rank it — without handwritten loops everywhere.

## Tradeoffs, limits and extensions
<!-- bite: d63a9129-b36b-4040-85e7-ae9066e67fac -->

Records trade a little generated ceremony for a correct-by-construction equality contract; the cost is that records are data-shaped by design — behaviour and identity still belong to classes, and forcing behaviour into a record fights the type. Structs trade copies for locality: keep them small and readonly, because every argument pass copies the whole value and a mutable member turns list indexing into a silent no-op. Interfaces with default implementations trade a little magic (behaviour you did not write inside your type) for substitutability without inheritance — shared state remains the honest reason to reach for an abstract class instead. All of it stays base-library only and `[reference]`-labelled until the live run in "About this lesson" compiles it.

## Before moving on
<!-- bite: a9aa991e-9263-4300-b86f-abb6a97bec6c -->

A dish is now one record, a serving is a small readonly struct beside it, and the class/record/struct/interface choice has a one-line rule you can defend. The menu list itself is still inert data: answering "which available dishes cost under $2000$, dearest first, and what do they add up to" takes a loop per question, rewritten every time the question changes. Collections give that list its fast shapes, and LINQ turns the loop-per-question into one composable query — with a deferred-execution trap timed to bite the unwary.

**Next:** [[languages/07-csharp/04-collections-and-linq|04 — Collections and LINQ]]. The standard collections and their costs, LINQ's operators, deferred execution traced step by step, and the `IQueryable` line where `.ToList()` moves a filter from SQL into memory.

## Related
<!-- bite: 3476fac0-faba-4d90-9f55-ad208735ad2f -->

- [[languages/07-csharp/02-the-type-system|the type system]] — value vs reference
- [[languages/07-csharp/10-pattern-matching-and-modern-csharp|pattern matching]] — records exist partly to be matched on
- [[programming-fundamentals/13-objects-and-classes|objects and classes]]

## About this lesson
<!-- bite: 3d836f0e-e4fc-4f85-aa4d-f134e59e6008 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so the class, record, struct and interface shapes above are what they should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (record $(1, 2)$ equal with matching hash, `with` makes $(1, 99)$ beside an untouched original; class points with identical fields compare unequal; serving copy at $400$ grams beside a $350$ original; $12 \times 10000 = 120000$ bytes for the struct block) — asserted there before drawing, not observed .NET behaviour. A LIVE-style queue entry for this subject puts equality, hash and `with` verification first among this lesson's risks on the first real SDK run.
- **Level:** Beginner → Intermediate. Part of [[languages/07-csharp/index|C#]]: three ways to define a type, and the modern C# defaults that changed which one you should reach for. `[reference]` — from the C# language reference, Aug 2026; no C# projects in this vault, and ASP.NET Core belongs in backend/frameworks.
- **Sources:** the C# language reference (reference, Aug 2026).
