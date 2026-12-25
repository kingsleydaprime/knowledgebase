---
id: 57203af6-3e80-4b2b-952d-e230a05bce11
---

# The Type System

**A type system is the set of rules a language uses to say what kind of value each variable holds and what you can do with it — in C# deciding whether a value can be empty and whether handing it over copies it or shares it.**

## Before you start
<!-- bite: b7d1391c-9964-4ff0-bfdd-d1b6e0d565b6 -->

You should have `menu/` running from a terminal with its project file switched on, as [[languages/07-csharp/01-installing-and-setting-up-csharp|01 — Installing and Setting Up C#]] left it: two files, the greeting printing, `<Nullable>enable</Nullable>` in the project file.

After this lesson you will be able to:

1. Predict whether assigning a variable copies the value or shares one object, for a struct and for a class.
2. Explain where value types live, and what boxing costs when one is handed to `object`.
3. Use a nullable reference annotation so the compiler warns on a dereference that might be null — and say why that warning is not a runtime guarantee.
4. Say why `var` is compile-time inference, not dynamic typing.

Two programming ideas you already own do the heavy lifting: a variable is a name bound to a value, and some values are copied while others are shared. The names in this lesson simply make C# declare, per type, which of the two you get.

## What the type system is
<!-- bite: f97fd057-630c-4610-a3aa-df3a8a244dfe -->

A type system is the set of rules a language uses to say what kind of value each variable holds and what you can do with it. In C# this decides things like whether a value can be empty (null) and whether passing it around makes a copy. Knowing these rules helps you avoid some of the most common C# bugs — the rest of this lesson is about the two decisions C# makes you state for every type you meet: copied or shared, and may-be-null or not.

## Think of it like this
<!-- bite: 029c3c6c-7f17-4fa3-9c3d-a69dd870f7a7 -->

Think of two ways to hand over a recipe card. For a small card you photocopy it: each cook now holds their own copy, and changing one copy leaves the others untouched. For the kitchen's one big ledger you hand over the ledger itself: everyone who opens it is looking at the same pages, so a correction written by one cook appears for all of them. A C# value type is the photocopied card; a reference type is the ledger, and the variable holds not the ledger but the shelf reference to it.

**Where the analogy stops working.** Photocopies and ledgers stay where you put them; C# values live in specific memory — value types inline with their container, reference-type objects on the heap with only the reference beside the name — and the ledger can be collected by the garbage collector once nobody refers to it. The copy-versus-share picture is exact; the storage picture is the next sections' job.

## Where we stopped
<!-- bite: a163295a-86fe-44db-a309-8f656a2c5f11 -->

`menu/` prints a heading and three dish names, and nothing else: no price, no quantity, no way for a dish to be absent. This lesson gives the greeting amounts and absence — a bill built from the three dishes at `decimal` prices, and a promo code that may legitimately not exist. Both changes land on the same `Program.cs`; no new file appears yet, because the lesson's whole point is what the types themselves do.

## Terms used in this lesson
<!-- bite: 0b484451-f152-48fa-8438-f36740358d23 -->

1. **Value type**: A type whose variable holds its data directly — `struct`, `int`, `bool`, `double`, `enum` and every primitive. Assignment copies the data.
2. **Reference type**: A type whose variable holds a reference to one object — `class`, `interface`, `string`, arrays, delegates. Assignment copies the reference, so both names point at one object.
3. **Boxing**: Assigning a value type to `object` or to a non-generic interface. The value is copied into a fresh heap box, and that allocation is the trap.
4. **Nullable reference type**: A reference declared `string?` under `<Nullable>enable</Nullable>` — the annotation says "this may be null", and the compiler flow-checks dereferences. The `?` is erased at runtime.
## Terms used in this lesson: null and inference
<!-- bite: bb1b43cf-1071-4a87-b371-55fe7ff10d0d -->

5. **Null-forgiving operator `!`**: `name!.Length` tells the compiler "trust me, not null". Every use is a claim the programmer is making.
6. **`var`**: Type inference at compile time. The compiler works the type out and fixes it; `var` is not dynamic typing.
7. **`dynamic`**: The actually-dynamic escape hatch — binding deferred to runtime. Rare, and usually a smell.
8. **Reified generic**: A generic whose type argument survives to runtime, so `typeof(List<int>)` differs from `typeof(List<string>)`. The full treatment is [[languages/07-csharp/05-generics-and-constraints|lesson 05]]'s; here it is named because it explains unboxed storage.

## Value types and reference types
<!-- bite: 77701b1f-f74f-4d3a-b468-31566e740c27 -->

**The distinction Java doesn't really have, and it matters constantly in C#.**

**Value types** (`struct`, `int`, `bool`, `double`, `enum`, and every primitive) hold their data **directly**. Assignment **copies**.

**Reference types** (`class`, `interface`, `string`, arrays, delegates) hold a **reference**. Assignment copies the reference — both names point at one object.

```csharp
struct Point { public int X, Y; }
class  Box   { public int X, Y; }

var p1 = new Point { X = 1 }; var p2 = p1; p2.X = 99;
// p1.X == 1   ← copied

var b1 = new Box { X = 1 };   var b2 = b1; b2.X = 99;
// b1.X == 99  ← shared
```

**This is the same names-and-objects distinction as programming fundamentals** — except C# lets _you_ choose which behaviour a type has.

## Where value types live, and when to use a struct
<!-- bite: 4ed92881-c8d0-4b1b-b0d3-638b2ed16475 -->

**Where value types live:** on the stack when local, **inline inside their container** when a field. That's the performance argument — an array of 1,000 structs is one contiguous block; an array of 1,000 class instances is 1,000 scattered heap objects plus a pointer array. **This is why game code uses structs for vectors and particles.**

**When to use a struct:** small (roughly ≤16 bytes), logically a single value, immutable, short-lived. `Vector3`, `Complex`, `DateTime`.

**When not to:** anything large (copying costs), anything mutable (copies diverge confusingly), anything with identity.

**Boxing** is the trap: assigning a value type to `object` or a non-generic interface **allocates a heap box and copies into it**. In a hot loop this is invisible allocation pressure and a real cause of GC spikes in Unity.

## Seeing copy against share
<!-- bite: 1601f90f-08fa-4d76-95ac-2536875afaeb -->

The trace as one picture: the struct assignment photocopies, the class assignment hands over the same heap object.

![Value types copy and reference types share: a struct point assigned to a second name and changed to 99 leaves the first at 1, while a class box assigned to a second name and changed to 99 shows 99 in the first because both names refer to one heap object](images/cs-value-reference.svg)

## Step 1: prove copy-versus-share on `menu/`
<!-- bite: 27646143-86e4-420e-9247-5a45d6d1c509 -->

Add the trace from the section above to `menu/Program.cs` after the greeting, then read the two printed `X` values as the lesson's verdict, not as decoration:

```csharp
var p1 = new Point { X = 1 }; var p2 = p1; p2.X = 99;
Console.WriteLine($"Point: p1.X={p1.X} p2.X={p2.X}");
var b1 = new Box { X = 1 }; var b2 = b1; b2.X = 99;
Console.WriteLine($"Box: b1.X={b1.X} b2.X={b2.X}");
```

**Done when** the programme should print `Point: p1.X=1 p2.X=99` and `Box: b1.X=99 b2.X=99` — one copied, one shared — and you can point at the type declaration, not the assignment, as the place the behaviour was chosen.

## Step 2: give the menu bill amounts, and a maybe-absent promo code
<!-- bite: abf0363a-17f9-4e7b-8b02-b2fc43413145 -->

`decimal` is the money type: exact base-10 fractions, so a bill total is exact where binary floating point would wobble. Replace the trace lines with the bill (keep them if you predict them above — they are the worked example below):

```csharp
decimal jollof = 2500m;
decimal beans = 1400m;
decimal total = jollof + beans;
string? promo = null;                 // no promo code this order
decimal voucher = promo is null ? 0m : 400m;
Console.WriteLine($"Total: {total - voucher}");
```

**Done when** the total line should print $3500$ — jollof plus beans, minus a voucher that is $0$ while `promo` is null — and the declaration above it shows why no warning appears: `promo` was declared nullable, and the null case is handled, not dereferenced.

## Nullable reference types
<!-- bite: 782dde86-6c5c-426e-b52b-369e5460b748 -->

**C#'s best recent feature, and it's opt-in.** With `<Nullable>enable</Nullable>` (switched on in [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]]):

```csharp
string  name;    // NOT nullable — the compiler warns if it could be null
string? maybe;   // explicitly nullable
```

The compiler performs **flow analysis** and warns when you dereference something that might be null:

```csharp
void Greet(string? name)
{
    Console.WriteLine(name.Length);      // ⚠ warning: may be null
    if (name is null) return;
    Console.WriteLine(name.Length);      // ✓ narrowed — no warning
}
```

## Three things to know about the warnings
<!-- bite: 097c78e4-ed75-4393-be74-27ed28473246 -->

**Three things to know:**

**It's warnings, not errors, and it's erased at runtime.** Nothing stops null arriving from an un-annotated library, from reflection, or from deserialisation. **`<WarningsAsErrors>Nullable</WarningsAsErrors>` is how you make it bite.**

**`!` is the null-forgiving operator** — `name!.Length` tells the compiler "trust me". **Every use is a claim you're making**; they should be rare and justified.

**Adopt incrementally.** Turning it on in a large legacy codebase produces thousands of warnings, nobody triages them, and it gets switched off. Enable per-file with `#nullable enable`, or per-project as you touch things.

## The null-handling operators
<!-- bite: 0ae916c7-abe3-41a2-bd9e-e8357a4baf76 -->

**The null-handling operators worth knowing:**

```csharp
var len   = name?.Length;              // null-conditional → int?
var value = name ?? "default";         // null-coalescing
name    ??= "default";                 // null-coalescing assignment
```

## `var`, and what it isn't
<!-- bite: 1d70eb7b-fa63-466c-80cd-9f6cf9f25f9f -->

`var` is **type inference, not dynamic typing.** The type is fixed at compile time; `var` just saves you writing it.

```csharp
var list = new List<string>();     // List<string>, statically
list.Add(42);                      // compile error
```

**`dynamic` is the actually-dynamic one** — it defers binding to runtime, and it's rare and usually a smell.

## Step 3: watch `var` refuse the wrong type
<!-- bite: 852f4dff-4d82-4ad0-b683-4ef0ef94fed5 -->

In the bill programme, change the promo line to inference and try the refusal once, on purpose:

```csharp
var prices = new List<decimal> { 2500m, 1400m };
prices.Add(900m);        // fine: decimal
// prices.Add("free");   // compile error — var fixed the element type already
Console.WriteLine(prices.Count);
```

**Done when** the count should print $3$, the commented line is understood as a compile error waiting to happen (uncomment it and the build refuses before anything runs), and you can say the sentence that matters: `var` fixed `List<decimal>` at compile time — runtime had no vote.

## Generics — and why they're better than Java's
<!-- bite: 9b36ab94-381d-41db-a8bf-2e6dc3a3cace -->

C# generics are **reified**: the type argument survives to runtime.

```csharp
var list = new List<int>();
typeof(List<int>) != typeof(List<string>);      // true — distinct runtime types
```

**Java erases generics; C# doesn't.** The consequences:

- **`List<int>` stores unboxed ints** in a contiguous array. Java's `List<Integer>` stores boxed objects — a real performance difference
- You can do `typeof(T)`, `new T()` (with a constraint), and overload on generic arity
- No need for the `Class<T>` token-passing that Java code is full of

**This is a genuine and underappreciated advantage.** Reified generics get their full lesson at 05; here the claim needed is only the storage one: `List<int>` over the bill's prices stores the numbers themselves, while an erased, boxed list would store a heap box per number.

## Worked example 1: the copy/shared trace, line by line
<!-- bite: 64205c61-2091-49b8-8fe4-a6d1a7b77afb -->

Starting from `p1.X = 1` and `b1.X = 1`, one operation per line:

1. `p2 = p1` — a struct assignment: $p2$ receives its own copy, $X = 1$.
2. `p2.X = 99` — writes the copy only. Read back: $p1.X = 1$, $p2.X = 99$.
3. `b2 = b1` — a class assignment: $b2$ receives the same reference.
4. `b2.X = 99` — writes the one shared object through the second name. Read back: $b1.X = 99$, $b2.X = 99$.

**Answer:** copied $\to$ first value survives; shared $\to$ first value changes with the second. The assignment syntax is identical — the type declaration carried the difference all along.

## Worked example 2: the bill total, one operation per line
<!-- bite: c7bc6397-1ae8-4017-bc22-096f73fc623d -->

1. **Add.** $\text{total} = 2500 + 1400 = 3900$ — the bill before any voucher.
2. **Voucher.** `promo` is null, so the voucher arm is $0$.
3. **Subtract.** $\text{payable} = 3900 - 0 = 3900$ — what the order pays with no promo.

And the lesson-01-to-02 programme's other arm, the same shape with a promo present: $3900 - 400 = 3500$. **Answer:** $3900$ with no promo, $3500$ with the $400$ voucher — the null check chose the arm before any subtraction ran.

## Worked example 3: narrowing a nullable, step by step
<!-- bite: d413e437-af40-434d-890c-07e0c845c0ac -->

`Greet(null)` and `Greet("Ada")` through the flow analysis above:

1. **Argument `null`.** `name` is declared `string?`. The first `name.Length` sits where null is still possible: warning. The `is null` return fires, so nothing after it runs. **Outcome:** one call, zero lengths printed, no dereference.
2. **Argument `"Ada"`.** The guard does not return. Past the guard the compiler has narrowed `name` to non-null, so the second `name.Length` is clean. **Outcome:** `3` printed — the length of a three-letter name, computed only on the path where null was excluded.
3. **The unguarded `!` version** would print the same $3$ for `"Ada"` and throw at runtime for `null`: the warning was silenced, the possibility was not removed. That asymmetry is the pitfall below.

## The C# in this lesson
<!-- bite: 95087025-6d40-46bb-b6fd-68837c2e1aaf -->

1. **Struct copy on assignment**: `p2 = p1` copies every field. There is no aliasing to reason about — which is why mutable structs are a footgun (copies diverge), taught with structs in [[languages/07-csharp/03-classes-records-and-structs|lesson 03]].
2. **Heap reference on assignment**: `b2 = b1` copies the reference. Two names, one object, one garbage-collector lifetime.
3. **`decimal` for money**: Exact decimal arithmetic for the bill; `2500m` is a decimal literal, the `m` suffix marking the type because a bare `2500` would be an `int`.
4. **Flow narrowing on `is null`**: After the guard returns, the compiler knows the variable is not null on the remaining path. The knowledge is compile-time only — the `?` annotation is erased at runtime.
5. **Null operators**: `?.` yields null instead of throwing, `??` substitutes a default, `??=` assigns only when null. Together they are how nullable code stays readable without `!` everywhere.
6. **Reified `List<int>`**: The element type survives to runtime and the list stores unboxed ints in one array — the storage advantage Java's erasure cannot offer.

## Common pitfalls and traps
<!-- bite: 33ef4011-a030-443a-a9b7-7890441215cf -->

1. **Expecting a struct assignment to alias.** `p2.X = 99` never touches `p1`. Code written as if structs were classes silently works on copies that are then thrown away.
2. **Boxing in a hot loop.** Handing a value type to `object` or a non-generic interface news a heap box per call. In a game loop that invisible allocation is a real GC-spike cause; the generic collections in [[languages/07-csharp/04-collections-and-linq|lesson 04]] exist partly to avoid it.
3. **Trusting nullable annotations at runtime.** Warnings, not errors, and erased: null can still arrive from an un-annotated library, reflection or deserialisation. `<WarningsAsErrors>Nullable</WarningsAsErrors>` makes the compiler bite, but no annotation makes null impossible.
4. **Sprinkling `!` to silence warnings.** `name!.Length` is a claim, not a fix. If the claim is wrong the programme throws where the warning would have spoken.
5. **Turning nullable on everywhere at once in legacy code.** Thousands of untriaged warnings get switched off again. Adopt per file (`#nullable enable`) or per project as you touch it.

## Check your understanding
<!-- bite: 59099d1b-d3b8-4c1b-997c-8275d615e373 -->

Try each one before you open the answer.

1. <!-- q: mcq id="32539dd6" -->
   `var p2 = p1` where `p1` is a struct, then `p2.X = 99`. What is `p1.X`?

   - [ ] 99 — both names share one object
   - [x] Unchanged — the struct assignment copied the value
   - [ ] 0 — the struct was cleared

   <details><summary>Answer</summary>

   Unchanged. Value types copy on assignment; the write lands on `p2`'s own copy.

   </details>

2. <!-- q: exact id="7364ecfb" answer="3900" -->
   Jollof costs $2500$ and beans $1400$, with no promo voucher. What does the bill total come to?

   <details><summary>Answer</summary>

   $2500 + 1400 = 3900$ — worked example 2's first two lines, on the menu's own prices.

   </details>

3. <!-- q: gap id="5eeb2a1b" answers="inference" -->
   `var list = new List<string>()` fixes the type by compile-time ___, not by runtime behaviour.

   <details><summary>Answer</summary>

   Inference. `var` saves writing the type; after inference the type is static, which is why `list.Add(42)` is a compile error.

   </details>

4. <!-- q: mcq id="11f8d261" -->
   Why can null still reach a `string` variable even with nullable warnings on?

   - [ ] The compiler never checks flow
   - [x] The annotations are warnings and are erased at runtime; un-annotated libraries, reflection and deserialisation can still deliver null
   - [ ] `string` is a value type

   <details><summary>Answer</summary>

   Warnings, not errors, and nothing survives to runtime to enforce them. `<WarningsAsErrors>Nullable</WarningsAsErrors>` raises the compiler's stakes; it does not change the runtime facts.

   </details>

5. <!-- q: open id="9016dc00" -->
   A struct array holds 1,000 points and a class array holds 1,000 points. Explain, in storage terms, why the struct version is one block and the class version is not.

   <details><summary>Answer</summary>

   Model answer: struct elements live inline in the array itself — one contiguous block of the structs, offsets computable from position. Class elements live as references in the array, pointing at 1,000 separately allocated heap objects, so the array alone is a pointer table and the points are scattered. That locality difference is the performance argument.

   </details>

6. <!-- q: exact id="a02176c3" answer="3500" -->
   The $3900$ bill carries a $400$ voucher. One subtraction: what is payable?

   <details><summary>Answer</summary>

   $3900 - 400 = 3500$ — the arm the programme takes when `promo` is not null.

   </details>

## Check your understanding: worked problems
<!-- bite: e11664d4-dc7d-4d8c-9dcf-707555479276 -->

1. <!-- q: exact id="1755fc9d" answer="5" -->
   A struct point starts at `X = 5`. It is assigned to a second name, and the second name's `X` is set to $9$. What is the first name's `X`?

   <details><summary>Answer</summary>

   $5$ — copied on assignment, so the $9$ landed on the copy only. The same lines with a class would read $9$ through both names.

   </details>

2. <!-- q: exact id="4ac482b9" answer="2250" -->
   A bill is $1800$ for one dish and $700$ for another, then a $250$ promo is subtracted. Work it one operation per line and give the payable amount.

   <details><summary>Answer</summary>

   $1800 + 700 = 2500$, then $2500 - 250 = 2250$. Each line changed exactly one thing: first the addition, then the subtraction.

   </details>

3. <!-- q: exact id="2e9355db" answer="8000" -->
   An array holds $1000$ structs of $8$ bytes each, stored inline in one block. How many bytes is that block?

   <details><summary>Answer</summary>

   $1000 \times 8 = 8000$ bytes for the block itself. The class version pays the same $8000$ for its reference table alone, before any heap object exists.

   </details>

4. <!-- q: open id="4f0febc0" -->
   `Greet` receives a `string?` name. Predict, step by step, what happens for `Greet(null)` with the guarded version, and what the unguarded `name!.Length` version would do instead.

   <details><summary>Answer</summary>

   Model answer: guarded — the `is null` check returns before any dereference, so nothing prints and nothing throws. Unguarded with `!` — the compiler is silenced, the null hits `.Length` at runtime, and the call throws. The warning was the only thing standing between the two outcomes, which is why `!` claims must be justified.

   </details>

## Practice — independent task
<!-- bite: 80e7593e-cbb8-48f3-9b0c-b1f35a4c384d -->

1. Add a third dish at $900$ to the bill programme and recompute the total by hand first (one operation per line, on paper), then run and compare.
2. Add a `Box` trace beside the `Point` trace with a different starting `X`, and predict both printed values before running.

**Done when** the bill programme should print the total your hand working reached (with and without the voucher arm), the Point/Box lines match your predictions, and you can say — for each variable in the file — whether it copies or shares, and whether it may be null.

## Your project so far
<!-- bite: 58fd3817-c9b0-469a-868a-9356fc59af65 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on (lesson 01)
└── Program.cs           ← greeting, the Point/Box copy-share trace, and the decimal bill with a nullable promo code
```

Still $2$ files — the lesson changed types, not structure. Dishes are still bare names with loose prices beside them; giving a dish one declaration that carries its name and price together is the next lesson's work.

## Tradeoffs, limits and extensions
<!-- bite: 16a06a39-8936-4b0a-ab51-0685964a3bb1 -->

Structs buy contiguous storage and copy semantics at the price of copying: small, immutable, short-lived values win, large or identity-bearing ones lose — the full decision, with the mutable-struct footgun, is [[languages/07-csharp/03-classes-records-and-structs|lesson 03]]'s. Nullable annotations buy compile-time warnings at the price of runtime erasure: they catch the dereferences you wrote, none of the nulls other code delivers. The runtime facts behind both (stack versus heap, when the collector runs) come from the .NET documentation; a real memory measurement waits for the live run named in "About this lesson".

## Before moving on
<!-- bite: 82d1d013-46dd-4b2a-a15c-fb8edf814b63 -->

`menu/` now knows that its bill copies or shares by type, that a promo may be absent, and that `var` fixed every type at compile time before anything ran. What it still lacks is a home for a dish: a name and a price and an availability flag wandering as three loose variables will drift apart the moment a fourth dish arrives. Classes give behaviour a home, structs give small values one, and records give plain data one — with equality semantics decided per choice.

**Next:** [[languages/07-csharp/03-classes-records-and-structs|03 — Classes, Records and Structs]]. The three ways to declare a type, `init` and primary constructors, record equality and `with`, the readonly-struct caveats, and which one to reach for.

## Related
<!-- bite: 4ec44619-cdf5-4fe2-b956-17e129ce4c64 -->

- [[languages/07-csharp/03-classes-records-and-structs|classes, records and structs]]
- [[languages/07-csharp/08-memory-gc-and-spans|memory, GC and spans]] — where boxing bites
- [[programming-fundamentals/05-variables-and-types|variables and types]] — the language-agnostic version

## About this lesson
<!-- bite: be8010c4-7b97-497d-8ebe-54b160756b59 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so the Point/Box trace, the bill total and the nullable narrowing above are what those programmes should print, modelled in `scripts/diagrams/csharp_course.py` (struct copy leaves $p1.X = 1$; shared class reads $b1.X = 99$; $2500 + 1400 = 3900$, less the $400$ voucher $= 3500$; $1000$ structs of $8$ bytes $= 8000$ bytes inline) — asserted there before drawing, not observed .NET behaviour. A LIVE-style queue entry for this subject puts the first real run of these traces first among this lesson's risks, ahead of any stack/heap measurement.
- **Level:** Beginner → Intermediate. Part of [[languages/07-csharp/index|C#]]: value types vs reference types and nullable reference types — the two things that cause most C# surprises.
- **Sources:** the C# language reference (reference, Aug 2026).
