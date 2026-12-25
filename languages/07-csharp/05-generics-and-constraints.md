---
id: d00cb885-3518-4999-965c-8a86c541e0cd
---

# Generics and Constraints

**Generics name a type parameter once and reuse the code for every type that satisfies its constraints — in C# reified, so the chosen type argument survives to runtime and `List<int>` stores real ints.**

## Before you start
<!-- bite: ee654b60-574f-4ea0-92a7-ad1f9313b2ea -->

You should have `menu/` from [[languages/07-csharp/04-collections-and-linq|04 — Collections and LINQ]]: the dish records, the LINQ pipeline answering filter/order/total questions, and the deferred trace counted at $0$ calls for a built query.

After this lesson you will be able to:

1. Explain reification: why `List<int>` needs no boxing and `typeof(List<int>)` differs from `typeof(List<string>)`.
2. Read a constraint list — `class`, `struct`, `new()`, `unmanaged`, interfaces — and say what each one buys.
3. Write generic helpers (`Max`, `Sum`, `Swap`) that work for ints, decimals and dishes without duplication.
4. Predict variance verdicts: which `Dog`/`Animal` substitutions compile, which refuse, and why arrays are the wart.

[[languages/07-csharp/02-the-type-system|Lesson 02]] named reified generics in passing; this lesson is where that naming becomes code you write.

## What generics and constraints are
<!-- bite: 0ece81da-b67a-416b-ab8f-564ac37cc86c -->

```csharp
public class Repository<T> where T : class, IEntity, new()
{
    private readonly List<T> _items = [];
    public T? Find(int id) => _items.FirstOrDefault(x => x.Id == id);
    public T Create() => new();            // possible because of the new() constraint
}
```

That one declaration is the whole lesson in miniature: `T` stands for a type chosen later, the constraint list after `where` states the rules the choice must obey, and the body may then rely on them — `new()` included. Without constraints, `T` is only `object` and you can barely do anything with it; with them, one helper serves ints, decimals and dishes.

## Think of it like this
<!-- bite: b5cc183d-65f1-438b-a3bd-a26eb5e484af -->

Think of a standard serving ladle in a kitchen. The ladle itself is one tool, but it only works on pots within a size the kitchen stocks — too large a pot and it cannot reach, an empty ladle with no handle end is useless. The ladle shape is the generic method; the pot sizes are the constraints; and whatever soup happens to be in this pot — tomato today, beans tomorrow — flows through the same curved steel. Nobody casts tomato soup into a generic soup type, and nobody ladles beans with a tomato-only tool: pick the pot, and the ladle already knows its job.

**Where the analogy stops working.** Ladles carry liquids, not types — a ladle cannot refuse a pot at the door the way a constraint refuses `string` where `IComparable<T>` was promised, with a compile error naming the rule. And one ladle does not have a separate storage drawer per soup, the way `Cache<int>` and `Cache<string>` hold separate static fields. The picture carries reuse-with-rules; the refusals and the per-type statics are the edges below.

## Where we stopped
<!-- bite: bad34460-73a0-4493-bba3-7c8a468518ea -->

`menu/` answers its questions with concrete pipelines — `Sum(d => d.Price)` over decimals here, a hand-rolled maximum over ints there, a swap written out longhand. Every new element type re-opens the copying. This lesson writes the helpers once, generically — maximum, sum, swap — constrained just enough to compile, and spends them on the existing menu data without changing a dish.

## Terms used in this lesson
<!-- bite: 74a6548a-2e24-4473-8542-14d10f452a46 -->

1. **Type parameter**: A placeholder type in a declaration — `T` in `Repository<T>`, `Max<T>`, `List<T>` — substituted with a real type at each use.
2. **Reified generic**: A generic whose type argument survives to runtime. `typeof(List<int>) != typeof(List<string>)` is `true`, `new T()` works given the constraint, and `List<int>` stores unboxed ints.
3. **Constraint**: A `where` clause limiting what a type argument may be. `where T : class` means a reference type; `where T : struct` a non-nullable value type; `where T : new()` a public parameterless constructor; `where T : unmanaged` no references — safe for pointers and `Span`.
4. **`IComparable<T>` constraint**: The type can compare itself to its own kind, which is what makes a generic `Max` writable at all.
## Terms used in this lesson: contracts and substitution
<!-- bite: ecad34ba-9ec6-4d20-a326-6967b03b910c -->

5. **`INumber<T>`**: The C# 11 generic-maths interface whose static abstract members (`T.Zero`, `+`) let one `Sum` serve `int`, `double` and `decimal`.
6. **Variance**: Where generic types may substitute for each other. `out` covariance: producers — an `IEnumerable<Dog>` is an `IEnumerable<Animal>`. `in` contravariance: consumers — an `IComparer<Animal>` compares dogs. Invariant by default: `List<T>`.
7. **Inference**: Working `T` out from the arguments. `Swap(ref x, ref y)` infers `int` with no `<int>` written — and nothing infers from a return type.
8. **Arity**: How many type parameters a generic takes. `Foo<T>` and `Foo<T, U>` coexist because their arities differ.

## Reified — the difference that matters
<!-- bite: ac389242-42b7-4f94-b380-e7fad63e5f26 -->

**C# generics survive to runtime.** Java erases them.

```csharp
typeof(List<int>) != typeof(List<string>);     // true — distinct runtime types
var t = typeof(T);                             // works
var x = new T();                               // works, given new()
```

**Three practical consequences:**

**`List<int>` stores unboxed ints** in a contiguous `int[]`. Java's `List<Integer>` stores boxed objects on the heap. **For numeric collections this is a large, real performance gap.**

**No type tokens.** Java code is full of `Class<T> clazz` parameters passed purely to recover the erased type. C# doesn't need them.

**You can overload on generic arity** — `Foo<T>` and `Foo<T,U>` coexist.

## Step 1: `Max<T>` once, for ints and decimals both
<!-- bite: 3cc0db4f-dc53-4482-ba45-16fe25a36a26 -->

The constrained helper, spent on the menu's prices. Create `Helpers.cs` in `menu/`:

```csharp
public static class Helpers
{
    public static T Max<T>(T a, T b) where T : IComparable<T>
        => a.CompareTo(b) >= 0 ? a : b;
}
```

```csharp
// Program.cs
Console.WriteLine(Helpers.Max(2500m, 1400m));   // 2500
Console.WriteLine(Helpers.Max(3, 7));           // 7
```

**Done when** the programme should print $2500$ then $7$ — one method body, two type arguments, no cast anywhere — and you can name the single constraint that made `CompareTo` legal: `where T : IComparable<T>`.

## Constraints
<!-- bite: 66c3196b-f1e2-4d1f-9030-36ba03ea5376 -->

Without constraints, `T` is only `object` — you can barely do anything with it.

| Constraint | Means |
|---|---|
| `where T : class` | Reference type |
| `where T : struct` | Non-nullable value type |
| `where T : notnull` | Not nullable |
| `where T : IComparable<T>` | Implements the interface |
| `where T : BaseClass` | Derives from it |
| `where T : new()` | Has a public parameterless constructor |
| `where T : U` | Related to another parameter |
| `where T : unmanaged` | No references — safe for pointers/`Span` |

**Constraints are how a generic method becomes useful:**

```csharp
public static T Max<T>(T a, T b) where T : IComparable<T>
    => a.CompareTo(b) >= 0 ? a : b;
```

## Generic maths with INumber<T>
<!-- bite: 4945c9df-1ab6-4d5a-9aab-16770f9c6064 -->

**Generic maths (C# 11+)** finally allowed arithmetic on `T`:

```csharp
public static T Sum<T>(IEnumerable<T> values) where T : INumber<T>
{
    T total = T.Zero;
    foreach (var v in values) total += v;
    return total;
}
```

**This closed a twenty-year gap.** Before `INumber<T>`, writing one `Sum` that worked for `int`, `double` and `decimal` was impossible without duplication or boxing — the interfaces now expose **static abstract members**, which is what makes `T.Zero` legal.

## Step 2: `Sum<T>` over the whole menu, ints included
<!-- bite: 4d724f24-e94d-4cd5-baae-c664d49b5d40 -->

Add the maths helper beside `Max` in `Helpers.cs` and spend it twice, on different type arguments:

```csharp
// Helpers.cs — appended inside the class is the body above
Console.WriteLine(Helpers.Sum(new[] { 2500m, 1400m, 900m }));  // 4800
Console.WriteLine(Helpers.Sum(new[] { 1, 2, 3 }));            // 6
```

**Done when** the programme should print $4800$ for the three dish prices and $6$ for the small int list — the same `foreach` body adding decimals in one call and ints in the other, with `T.Zero` legal only because `INumber<T>`'s static abstract members gave the type parameter a zero and an addition.

## Variance
<!-- bite: 1abb30ca-bac2-47eb-883d-8894ed85ebc5 -->

**Where generic types can substitute for each other**, and the source of "cannot convert `List<Dog>` to `List<Animal>`".

**`out` — covariance.** `IEnumerable<out T>`: an `IEnumerable<Dog>` **is** an `IEnumerable<Animal>`, because you only ever get values *out*.

**`in` — contravariance.** `IComparer<in T>`: an `IComparer<Animal>` **can** compare dogs, because it only takes values *in*.

**Invariant by default**, and `List<T>` is invariant for a good reason:

```csharp
List<Animal> animals = new List<Dog>();   // ✗ — and thank goodness
animals.Add(new Cat());                   // would corrupt the List<Dog>
```

## Arrays: the historical mistake
<!-- bite: dbcb702f-15cd-47e8-b875-6bc86fe3ec41 -->

**Arrays are the historical mistake:** `Animal[] a = new Dog[10]` compiles, and `a[0] = new Cat()` throws at *runtime*. Array covariance is unsound and predates generics — **a real language wart, kept for compatibility**, and worth knowing because it turns a compile-time error into a runtime one.

**The mnemonic: `out` for producers, `in` for consumers.**

## Seeing variance as substitution verdicts
<!-- bite: e9610a4e-fbd9-421e-b8bb-34d1ec9e8495 -->

Each arrow is a substitution question with a compiler verdict: producers widen, consumers widen the other way, invariant lists refuse.

![Variance as substitution verdicts: an IEnumerable of Dog is an IEnumerable of Animal because values only come out, an IComparer of Animal can compare Dogs because values only go in, a List of Dog is not a List of Animal because a cat added through the Animal list would corrupt the Dog list, and the array version compiles then fails at run time when a cat is stored](images/cs-variance.svg)

## Generic methods and inference
<!-- bite: 36528bc0-45de-4f5d-8e71-eb6e452630d3 -->

```csharp
public static void Swap<T>(ref T a, ref T b) { (a, b) = (b, a); }

int x = 1, y = 2;
Swap(ref x, ref y);           // T inferred as int — no <int> needed
```

**Inference works from arguments, not from the return type.** `var x = Parse<int>("42")` needs the explicit argument because there's nothing to infer from.

## Step 3: spend inference and static-per-type knowledge on `menu/`
<!-- bite: a5d0d4e8-974b-4bd8-a31a-75855ab3e809 -->

Two menu-ready uses, one line each. Swap the first and last dish prices through the inferred `Swap`, and note what a per-type static would mean before reaching for it:

```csharp
decimal first = 2500m, last = 900m;
Helpers.Swap(ref first, ref last);          // T = decimal, inferred — no <decimal>
Console.WriteLine($"{first} {last}");       // 900 2500
```

**Done when** the programme should print `900 2500` with no type argument written at the call, and you can complete the sentence: inference read `T` from the two `ref decimal` arguments — never from anything the method returns, which is why a `Parse<int>`-shaped call must name its type argument explicitly.

## Where generics stop
<!-- bite: 7b2c0770-e52e-443d-9b6e-c0235b8e97cf -->

- **You cannot constrain to "has operator +"** — that's what `INumber<T>` fixed
- **You cannot inherit from a type parameter**
- **Static members are per-constructed-type**: `Cache<int>.Items` and `Cache<string>.Items` are different fields. Occasionally useful, frequently surprising

## Worked example 1: `Max<T>` traced for two type arguments
<!-- bite: 0512de96-2b33-4279-a413-797a3edcbe6f -->

`Max(2500m, 1400m)` with $T = \text{decimal}$, then `Max(3, 7)` with $T = \text{int}$, one body both times:

1. **Decimal call.** `a.CompareTo(b)`: $2500$ against $1400$ is positive ($\geq 0$), so the conditional yields $a$. **Answer:** $2500$.
2. **Int call.** $3$ against $7$ compares negative, so the conditional yields $b$. **Answer:** $7$.
3. **The constraint's job in both:** without `where T : IComparable<T>`, `CompareTo` is not a member of plain `object` and neither body compiles. The constraint is not decoration — it is the method's working toolkit.

## Worked example 2: `Sum<T>` accumulated, one addition per line
<!-- bite: d6766ad5-620b-429e-a17c-9a1f8aefe8fe -->

`Sum` over the three menu prices ($T = \text{decimal}$), starting from the interface-supplied zero:

1. **Start.** $\text{total} = 0$ — `T.Zero` for decimal.
2. **Add.** $\text{total} = 0 + 2500 = 2500$ — after the first price.
3. **Add.** $\text{total} = 2500 + 1400 = 3900$ — after the second price.
4. **Add.** $\text{total} = 3900 + 900 = 4800$ — the menu's three prices summed.

The int call `$T = \text{int}$` runs the identical lines over $1, 2, 3$ to $6$: $0 + 1 = 1$, $1 + 2 = 3$, $3 + 3 = 6$. **Answer:** $4800$ and $6$ from one body — before `INumber<T>` this needed three bodies or boxing, and now it needs a constraint.

## Worked example 3: variance verdicts, one substitution at a time
<!-- bite: 01e296e0-cbad-4932-8118-bc66425c9c2b -->

Ask each substitution question in order, with `Dog` and `Cat` both animals:

1. **`IEnumerable<Dog>` as `IEnumerable<Animal>`?** Only `out` flows: whoever holds the `Animal` view receives dogs, never writes cats into it. **Compiles** — covariant, `out`.
2. **`IComparer<Animal>` comparing two dogs?** Only `in` flows: the comparer was built to take animals, dogs are animals, so feeding it dogs is safe. **Compiles** — contravariant, `in`.
3. **`List<Dog>` as `List<Animal>`?** A list both produces and consumes, so neither direction is safe: through the `Animal` view, `Add(new Cat())` would corrupt the dog list. **Refused at compile time** — invariant, and thank goodness.
4. **`Animal[] a = new Dog[10]`, then `a[0] = new Cat()`?** Arrays predate generics and allow the first line. The store is caught only when it runs. **Compiles, then throws at runtime** — the wart.

**Answer:** producer widenings and consumer widenings in opposite directions, lists refusing both, arrays permitting what lists forbid — at the wrong time.

## The C# in this lesson
<!-- bite: 9c33418a-dd59-4a1a-8414-3e3fecbab593 -->

1. **Reified storage**: `List<int>` keeps an `int[]` of unboxed values because the element type reached runtime. Generic maths and generic collections share that foundation.
2. **Constraint as toolkit**: `IComparable<T>` lends `CompareTo`, `new()` lends construction, `unmanaged` lends pointer safety — each constraint is a specific power granted to the body.
3. **Static abstract members**: `INumber<T>` declares `Zero` and operators as static abstract, implemented per numeric type — the mechanism that makes `T.Zero` and `total += v` legal on a type parameter.
4. **Variance annotations**: `out T` on producers and `in T` on consumers are declarations the compiler checks — a type that takes `T` in cannot claim covariance.
5. **Inference from arguments**: `Swap(ref x, ref y)` needs no `<int>`; a return-position `Parse<int>` needs the argument written, because returns never feed inference.
6. **Per-constructed-type statics**: `Cache<int>` and `Cache<string>` each own their static fields — reification's visible scar, occasionally a feature (a cache per element type), usually a surprise.

## Common pitfalls and traps
<!-- bite: f642de2c-0801-4bc5-870f-b44f2a4a6770 -->

1. **Writing a generic body with no constraints.** `T` is `object` until constrained: no `CompareTo`, no `+`, no construction. The fix is naming the power you need in the `where` clause, not casting inside.
2. **Expecting `List<Dog>` to satisfy `List<Animal>`.** Invariance refuses it, soundly: the consumer direction would let a cat into the dog list. Use an `out`-annotated producer interface when only reading is needed.
3. **Trusting array covariance.** It compiles and throws at runtime — the compile-time error lists give you was traded away for compatibility. Prefer generic collections where the substitution matters.
4. **Expecting inference from the return type.** `var x = Parse("42")` cannot pick `T` from where `x` will be used. Write `Parse<int>` when there are no arguments to infer from.
5. **Sharing statics across closed generic types by assumption.** Static state is per constructed type: the counter on `Cache<int>` never sees `Cache<string>`'s increments.

## Check your understanding
<!-- bite: 7363eaa7-86c9-43fa-9a55-e5505dbc42d4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a44f1246" -->
   Why does `List<int>` outperform an erased boxed list for numeric data?

   - [ ] It is written in a faster language
   - [x] Reification keeps the element type at runtime, so ints store unboxed in one array
   - [ ] It skips the garbage collector entirely

   <details><summary>Answer</summary>

   Reified generics survive to runtime: `List<int>` holds a contiguous `int[]` of values, where erasure would box each number onto the heap. Same code shape, different storage.

   </details>

2. <!-- q: exact id="c3eb890c" answer="7" -->
   `Helpers.Max(3, 7)` with the `IComparable<T>`-constrained helper. What does it return?

   <details><summary>Answer</summary>

   $7$ — $3$ compares negative against $7$, so the conditional yields the second argument.

   </details>

3. <!-- q: gap id="efd9c6d6" answers="out" -->
   Producers widen: `IEnumerable<___ T>` lets an `IEnumerable<Dog>` stand where `IEnumerable<Animal>` is expected.

   <details><summary>Answer</summary>

   `out` — covariance for values that only come out. The mnemonic: `out` for producers, `in` for consumers.

   </details>

4. <!-- q: mcq id="1de13e57" -->
   Which substitution does the compiler refuse?

   - [ ] `IEnumerable<Dog>` held as `IEnumerable<Animal>`
   - [ ] An `IComparer<Animal>` asked to compare two dogs
   - [x] `List<Dog>` held as `List<Animal>`, then a cat added through it

   <details><summary>Answer</summary>

   The list. `List<T>` is invariant because it both produces and consumes: the cat addition through the wider view would corrupt the dog list, so the conversion never compiles.

   </details>

5. <!-- q: open id="53db2337" -->
   Why did generic maths need `INumber<T>`'s static abstract members rather than a constraint like "has operator +"?

   <details><summary>Answer</summary>

   Model answer: C# has no "has operator +" constraint — a constraint names types and interfaces, not operators. `INumber<T>` closes the gap by declaring `Zero` and the arithmetic operators as static abstract members that each numeric type implements, so the generic body can write `T.Zero` and `total += v` against the interface. Before it, one sum over int, double and decimal needed duplication or boxing.

   </details>

6. <!-- q: exact id="678db1ba" answer="4800" -->
   The menu prices $2500$, $1400$ and $900$ go through `Sum<T>` with `$T = \text{decimal}$`. What total does the accumulation reach?

   <details><summary>Answer</summary>

   $0 + 2500 = 2500$, $2500 + 1400 = 3900$, $3900 + 900 = 4800$ — one addition per line, the answer $4800$.

   </details>

## Check your understanding: worked problems
<!-- bite: cec8a7f4-c075-492f-b059-6f7f45f9d048 -->

1. <!-- q: exact id="83e18ad2" answer="11" -->
   `Helpers.Max(11, 4)` on fresh numbers. $11$ compares how against $4$, and what is returned?

   <details><summary>Answer</summary>

   $11$ compares positive against $4$ ($\geq 0$), so the conditional returns the first argument: $11$.

   </details>

2. <!-- q: exact id="6085a7d4" answer="1000" -->
   `Sum` over $[700, 300]$ as decimals, from `$T = \text{decimal}$`'s zero. Work one addition per line and give the total.

   <details><summary>Answer</summary>

   $0 + 700 = 700$, then $700 + 300 = 1000$. Two lines, one operation each: **1000**.

   </details>

3. <!-- q: exact id="2518af9d" answer="0" -->
   `Cache<int>.Items` has had one item added; `Cache<string>.Items` has had none. How many items does the string cache's static list hold?

   <details><summary>Answer</summary>

   $0$ — statics are per constructed type. `Cache<int>` and `Cache<string>` own different fields entirely; the int cache's additions never appear in the string cache.

   </details>

4. <!-- q: open id="98bdd415" -->
   `Animal[] a = new Dog[10]; a[0] = new Cat();` — predict when this fails, why the equivalent `List` version fails earlier, and which language-era decision is responsible.

   <details><summary>Answer</summary>

   Model answer: the array version compiles (array covariance is allowed, a compatibility wart predating generics) and throws at runtime when the cat store executes — the backing array really is dogs. The `List<T>` version is refused at compile time because `List<T>` is invariant: the compiler can see a cat could be added through the `Animal` view, so the substitution never forms. Same unsound idea, two different catching times.

   </details>

## Practice — independent task
<!-- bite: fcec52ed-b26a-4064-8445-fe84ff58af5c -->

1. On `menu/`, run `Max` over three dish prices pairwise (max of maxes) and confirm the dearest dish wins whichever grouping you choose; then run `Sum` over the ints $[4, 5, 6]$ and predict $15$ before checking.
2. Write the three variance verdicts from worked example 3 as a comment block beside a scratch `IEnumerable<Animal>` variable, then try the `List<Animal> = new List<Dog>()` line once and read the compiler's refusal.

**Done when** `menu/` should print the dearest price from the generic `Max`, the int sum your prediction named, and the swapped `900 2500` line — all through `Helpers.cs` — and you can state, for each of the four substitutions, whether it compiled, refused, or threw, and why.

## Your project so far
<!-- bite: 08f4f377-6bef-4e3f-b6b8-455018d7d938 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ questions, and the generic-helper calls
├── Dish.cs              ← record Dish and readonly record struct Serving
└── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
```

$4$ files. The menu now asks its questions generically: one maximum and one sum serve every numeric type, and variance verdicts are a checked habit rather than a surprise. Whatever comes next in the subject — delegates in [[languages/07-csharp/06-delegates-events-and-lambdas|lesson 06]] — is what the lambdas inside these pipelines have been made of all along.

## Tradeoffs, limits and extensions
<!-- bite: 79503765-5198-4baf-ab7d-a1a80fcc8069 -->

Generics trade a constraint vocabulary for reuse: every power the body needs must be named in the `where` clause, and some shapes still have no constraint — there is no "has operator" beyond what `INumber<T>` now supplies, no inheriting from a type parameter, and inference never reads a return type. Reification trades a little runtime type identity (distinct closed types, statics per construction) for unboxed storage and token-free APIs. Variance trades surface area for soundness: `out` and `in` widen only in the safe direction, lists stay invariant on purpose, and array covariance is kept as a labelled wart rather than corrected. The behaviour modelled here — runtime type identity, static-per-type fields, generic maths — is queued for the first real SDK run in "About this lesson".

## Before moving on
<!-- bite: 9c51b14b-c813-4d02-8715-8bad9cbde6bb -->

`menu/` carries generic helpers reused across `int` and `decimal`, constraints naming exactly the powers the bodies use, and variance verdicts predicted before compiling. The lambdas those pipelines are written in — `o => o.Status == Status.Paid`, delegate types, closures capturing the loop variable the deferred lesson warned about — have been borrowed without inspection. What a lambda *is*, how it becomes a delegate, and why an event subscription is a strong reference that leaks are next.

**Next:** [[languages/07-csharp/06-delegates-events-and-lambdas|06 — Delegates, Events and Lambdas]]. `Func`/`Action`, closures capturing variables, events as a memory leak, and expression trees — the machinery under every query in [[languages/07-csharp/04-collections-and-linq|lesson 04]].

## Related
<!-- bite: ec978f7d-3eb9-4a07-ae37-318dde9b8a41 -->

- [[languages/07-csharp/02-the-type-system|the type system]]
- [[languages/07-csharp/04-collections-and-linq|collections and LINQ]] — generics' biggest consumer
- [[programming-language-theory/04-type-systems-formally|type systems]] — variance, formally

## About this lesson
<!-- bite: 1f40ea27-bcb2-4c8e-b872-9383c1790d53 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so `Max<T>`, `Sum<T>`, `Swap<T>`, reified `typeof` checks and the variance verdicts above are what they should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (`Max(3, 7) = 7` and `Max(2500, 1400) = 2500`; sums $1 + 2 + 3 = 6$ and $2500 + 1400 + 900 = 4800$; `IEnumerable<Dog>` widening and `IComparer<Animal>` on dogs allowed, `List<Dog>` as `List<Animal>` refused, per-type statics independent) — asserted there before drawing, not observed .NET behaviour. A LIVE-style queue entry for this subject puts the covariance/contravariance substitutions and `INumber<T>` accumulation first among this lesson's risks on the first real SDK run.
- **Level:** Intermediate. Part of [[languages/07-csharp/index|C#]]: reified generics, constraints, and variance — the parts that make C#'s version genuinely better than Java's. `[reference]` — from the C# language reference, Aug 2026; no C# projects in this vault, and ASP.NET Core belongs in backend/frameworks.
- **Sources:** the C# language reference (reference, Aug 2026).
