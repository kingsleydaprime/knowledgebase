---
id: cc044254-025b-4e28-8b89-1d0f271eaf82
kind: interview-bank
---

# C# Interview Questions: Types and Values

C# interviews test whether you can predict what copying, sharing and comparing actually do — the language makes you choose, so the choice is the question. Every count below is a modelled count from the course's diagram script and every programme a labelled fragment: no .NET SDK ran on the authoring machine, so answers state what the code should do, never what it was observed to do. Each question links back to the converted lesson that teaches it.

## Copying and sharing

### Value copy against reference share
<!-- q: interview id="79251bf2" level="intermediate" hot="2" -->

`Point p2 = p1; p2.X = 99;` — what is `p1.X` afterwards? Does the answer change if `Point` is a class?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- For a struct, assignment copies the value: `p2` is an independent copy, so `p1.X` stays $1$ while `p2.X` becomes $99$ — the modelled trace.
- For a class, assignment copies the reference: both names point at one heap object, so `p1.X` reads $99$ too.
- The choice is the type author's, declared once (`struct` or `class`) — unlike Java, C# lets the programmer pick copy-or-share per type.
- A struct sits inline where it is stored; $1000$ eight-byte structs occupy $1000 \times 8 = 8000$ bytes inline, while $1000$ class references occupy the same $8000$ bytes for the pointers alone, heap objects extra.

```csharp
// fragment — spelling only; the trace values are the modelled counts
Point p1 = new() { X = 1 };
Point p2 = p1;
p2.X = 99;   // struct: p1.X stays 1 — class: p1.X becomes 99
```

**Follow-up:** You pass a large struct to a method that only reads it. What does the copy cost you, and what is the fix?

**Detail worth adding:** The parameter copies the whole struct on entry, on every call — the fix is `in` (readonly reference) for read-only parameters, or making the struct small enough that copying is the point. Passing by `ref` instead invites the mutation surprises readonly structs exist to prevent ([[languages/07-csharp/02-the-type-system|note 02]]).

**Revise:** [[languages/07-csharp/02-the-type-system|The Type System]].

</details>

### Boxing and the five-boxes claim
<!-- q: interview id="573947de" level="intermediate" hot="2" -->

What is boxing, and how many allocations does storing five prices in an `object` list cost?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Boxing wraps a value type in a heap object so it can sit where a reference is expected — one allocation per boxed value, invisible at the call site.
- Five prices — $2500$, $1400$, $900$, $600$, $400$ — stored as `object` box five times: $5$ heap objects in the model, against $0$ in a reified `List<int>`.
- The arithmetic is identical either way: $2500 + 1400 = 3900$, on to a $5800$ total. The optimisation is refusing the wrapper, not changing the sum.
- Non-generic collections (`ArrayList`, `object[]`) are where boxing hides; reified generics are the standing fix, because `List<int>` stores the ints themselves.
- The count is modelled — objects a defined Python trace creates — not bytes a profiler read; the omission discipline is the answer's tail, not an apology.

```csharp
// fragment — spellings only; counts are the modelled 5 against 0
var boxed = new ArrayList { 2500, 1400, 900, 600, 400 };  // 5 boxed values
var plain = new List<int> { 2500, 1400, 900, 600, 400 };  // 0 boxed values
```

**Follow-up:** Where else does boxing hide besides an `object` list?

**Detail worth adding:** Anywhere a value meets an `object` slot — string formatting with `object` parameters, non-generic helpers, interface calls on a struct that box to satisfy the interface. The tell is always the same: a value type converted to a reference type at a boundary the type system allowed silently ([[languages/07-csharp/13-performance-and-the-runtime|note 13]]).

**Revise:** [[languages/07-csharp/13-performance-and-the-runtime|Performance and the Runtime]].

</details>

### Record equality against class identity
<!-- q: interview id="98bf4f8c" level="intermediate" hot="2" -->

Two objects with identical fields: when are they equal in C#, and when are they merely alike?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A plain class compares by identity: two class points both holding $(1, 2)$ are different objects and `==` is false, however alike their fields.
- A record compares by value: two records $(1, 2)$ are equal with matching hashes, so a dictionary keyed by one answers a lookup by the other.
- The `with` expression makes a changed copy — $(1, 2)$ `with { Y = 99 }` gives $(1, 99)$ beside an untouched original — the non-destructive edit classes cannot offer.
- Hash follows equality: equal records must hash equal, or the dictionary silently breaks — the record synthesises both from the same fields.
- The equal/not-equal calls and the hash match are modelled verdicts over $(1, 2)$ and $(1, 99)$, stated as language rules, not observed runs.

```csharp
// fragment — spellings only; (1, 2) against (1, 99) are the modelled values
record Point(int X, int Y);
var a = new Point(1, 2);
var b = a with { Y = 99 };   // a stays (1, 2); b is (1, 99)
```

**Follow-up:** Why does a mutable record still make a dangerous dictionary key?

**Detail worth adding:** The hash is computed from the fields, so mutating a field of a record already inside hashtable changes its hash under the table — the lookup then fails for an object that is visibly present. Records earn their keep immutable; a mutable record in a hash table is the class-identity trap wearing value clothing ([[languages/07-csharp/03-classes-records-and-structs|note 03]]).

**Revise:** [[languages/07-csharp/03-classes-records-and-structs|Classes, Records and Structs]].

</details>

## Nullability and inference

### Nullable flow and the honesty of `!`
<!-- q: interview id="aff130c2" level="intermediate" hot="2" -->

What does `<Nullable>enable</Nullable>` actually check, and what does `!` do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It turns the compiler's nullable flow analysis on: every dereference of a possibly-null reference warns until the value is checked or narrowed — the highest-value line in the project file, because whole classes of `NullReferenceException` become compile-time warnings.
- Narrowing is proof-shaped: an `if (x is not null)` guard, a pattern match, or `??` fallback makes the analysis believe the right thing for the right reason.
- `!`, the null-forgiving operator, silences the warning without checking anything — it asserts to the compiler what the runtime will not test, so a wrong `!` converts a warning back into a crash.
- The honest use is narrow and argued: a value known non-null by a mechanism the checker cannot see, with the reason named — never a blanket sprinkled to make warnings go away.
- Flow verdicts here are stated as language rules, labelled reference: no compiler on the authoring machine narrowed or refused anything.

```csharp
// fragment — spelling only; no warning was observed or suppressed by a run
string? name = FindName();
if (name is not null)
    Console.WriteLine(name.Length);   // narrowed: believed
// Console.WriteLine(name!.Length);   // silenced, not checked: the dishonest shape
```

**Follow-up:** A legacy project enables nullable and gets four hundred warnings. What do you do first?

**Detail worth adding:** Not `!` four hundred times — that re-hides exactly what enabling was for. Triage by boundary: fix the constructors and public surfaces first, annotate what genuinely may be null, and let the warnings shrink module by module. The count matters less than the widening path, and `!` is the admission that none was found ([[languages/07-csharp/02-the-type-system|note 02]]).

**Revise:** [[languages/07-csharp/02-the-type-system|The Type System]].

</details>

### `var` and where it stops
<!-- q: interview id="3a58e020" level="beginner" hot="1" -->

Is `var` dynamic typing? When does `var` help, and when does it hurt?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- No: the type is inferred once, at compile time, from the initializer — `var x = 42` is an `int` forever after, checked exactly as if `int` were written.
- `var` helps where the type is already obvious from the right-hand side — the `new` expression, a factory call — and the name carries the meaning.
- It hurts where the type is the information: `var order = GetOrder()` hides whether the value is a class, a struct or a nullable, and the reader must fetch the method to learn what they hold.
- Modern C# leans on it for restated constructions (`var point = new Point(1, 2)`), where spelling `Point` twice buys nothing.

```csharp
// fragment — spellings only
var total = 2500 + 1400;        // int, inferred — obvious from the right-hand side
var order = desk.Find(42);      // type hidden behind the call: costs the reader
```

**Follow-up:** Does `var x = null` compile?

**Detail worth adding:** No — there is no best common type to infer from a bare `null`, so the declaration has no type and is refused. That refusal is the proof of the model: inference needs a typed expression to copy, which is compile-time machinery, not the runtime late binding of `dynamic` ([[languages/07-csharp/02-the-type-system|note 02]]).

**Revise:** [[languages/07-csharp/02-the-type-system|The Type System]].

</details>

### `dynamic` and its boundary
<!-- q: interview id="d2c47f88" level="intermediate" hot="1" -->

What does `dynamic` give you, and what does it take away?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `dynamic` defers member binding to run time: the compiler emits a call-site lookup instead of a checked call, so missing members refuse at runtime, not compile time.
- It exists for genuinely duck-typed boundaries — COM objects, scripting hosts, JSON of unknown shape — where no static type describes the value.
- The cost is every guarantee: no refactoring safety, no editor navigation, no analyzer sight of the call — the exact surface `<Nullable>enable</Nullable>` and analyzers exist to defend.
- `var` is not the halfway house: `var` infers a static type at compile time, `dynamic` opts out of static typing for that variable entirely.

```csharp
// fragment — spelling only; no binding was executed or refused here
dynamic payload = GetExternalPayload();
Console.WriteLine(payload.Total);   // bound at run time; a miss here is a runtime error
```

**Follow-up:** Your API returns JSON. `dynamic` or a typed record?

**Detail worth adding:** The record, with validation at the boundary — a typed shape turns the same unknown JSON into compile-checked fields and a refusal at deserialisation, where `dynamic` moves every typo to a runtime binder exception at first use. `dynamic` earns its place only where the shape genuinely cannot be known when the code is written ([[languages/07-csharp/02-the-type-system|note 02]]).

**Revise:** [[languages/07-csharp/02-the-type-system|The Type System]].

</details>

## Structs worn carefully

### Readonly structs, the copy illusion and `default`
<!-- q: interview id="33bc41b6" level="advanced" hot="1" -->

What footguns come with structs, and what is `default`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A mutable struct's method that appears to mutate a copy does nothing to the original — the `Serving` shape keeps `readonly` so the illusion cannot arise: a `readonly record struct` never pretends.
- `default(T)` is the all-zeroes value without allocation or a constructor call: `0` for `int`, `null` for references, every field zeroed for a struct — and code must treat a default struct as a real, reachable state.
- The model's serving copy makes the point in numbers: a $400$-gram serving copied alongside a $350$-gram original, the original untouched — copy semantics you can price.
- A struct stored in an interface slot or `object` boxes on the way in, re-importing the allocation the inline layout avoided; interfaces over small structs are spent knowingly or not at all.

```csharp
// fragment — spelling only; 400 against 350 grams are the modelled values
public readonly record struct Serving(string Dish, int Grams);
var serving = new Serving("Jollof", 400);
var copy = serving;   // an independent value — no shared mutation exists
```

**Follow-up:** Why must a struct's parameter-free state (`default`) be valid?

**Detail worth adding:** Because arrays of structs are zero-initialised without constructors, so `default` is not an edge case but the birth state of every element. A struct whose zero fields are meaningless — a null name, a zero capacity that divides — carries a bug in every fresh array ([[languages/07-csharp/03-classes-records-and-structs|note 03]]).

**Revise:** [[languages/07-csharp/03-classes-records-and-structs|Classes, Records and Structs]].

</details>

### Interfaces satisfied implicitly, seen from the consumer
<!-- q: interview id="f53c17e0" level="intermediate" hot="1" -->

A class never mentions your interface. Can code written against the interface still use it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Yes — satisfaction is structural at the assignment: any type whose members match the interface's signatures can stand where the interface is expected, declared or not, written before or after the interface.
- The consumer side is where this pays: code programs to `IClock` and never learns whether it holds the system clock or the hand-rolled fake — the composability [[languages/07-csharp/11-the-standard-library-and-ecosystem|lesson 11]] built the spine on.
- No inheritance links the type to the contract, so the same type can satisfy several unrelated interfaces without a hierarchy, and can stop satisfying one by no longer matching.
- The matching is a compile-time question of member names, signatures and accessibility — stated here as the language rule, since no compiler on the authoring machine accepted or refused a declaration.

```csharp
// fragment — spelling only; the fake's 12:30 reads are the modelled counts from note 12
public interface IClock { DateTimeOffset Now { get; } }
void Stamp(IClock clock) => Console.WriteLine(clock.Now);   // any matching type qualifies
```

**Follow-up:** What breaks if two interfaces demand the same member with different meanings?

**Detail worth adding:** Nothing structural — the type satisfies both by shape, and the ambiguity surfaces only at a call site that must choose, where explicit implementation disambiguates. The consumer-side lesson stands either way: programmers who think in assignment compatibility stop designing hierarchies and start designing seams ([[languages/07-csharp/11-the-standard-library-and-ecosystem|note 11]]).

**Revise:** [[languages/07-csharp/11-the-standard-library-and-ecosystem|The Standard Library and Ecosystem]].

</details>

### Pattern exhaustiveness and its open-hierarchy limit
<!-- q: interview id="38b1f168" level="intermediate" hot="2" -->

A switch expression over order states: when does the compiler guarantee every case is covered?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Over a closed set — an enum's named states, a relational cover — the switch expression is exhaustiveness-checked: miss an arm and the compiler refuses, moving the bug to compile time.
- Over an open hierarchy the guarantee ends: new subtypes can always arrive, so the discard arm is mandatory in spirit — an unknown status falls to `_` and throws `NotSupportedException` in the modelled trace.
- Arm order is first-match: the VIP discount arm for totals over $1000$ must precede the over-$500$ arm, or the narrower case is shadowed — $1200$ at $20\%$ is $240$ before the $10\%$ arm's $120$ is ever considered.
- The modelled decision table maps Placed to acknowledge, Ready to notify, Cancelled to refund-check, and the unknown state to the throwing discard — asserted in the model, the refusal stated as the language rule.

```csharp
// fragment — spelling only; arm verdicts are the modelled table
public static string StatusLine(OrderState state) => state switch
{
    OrderState.Placed => "acknowledge the order",
    OrderState.Ready => "notify order ready",
    _ => throw new NotSupportedException($"unknown state {state}")
};
```

**Follow-up:** Enum exhaustiveness protects you today. A sixth state is added upstream next year — what happens to your build?

**Detail worth adding:** The switch stops compiling until the new arm is written — the guarantee working as designed, turning a silent fall-through at runtime into a loud refusal at build time. That is the whole bargain: closed sets get compile-time completeness, open sets get the discard arm and its honest throw ([[languages/07-csharp/10-pattern-matching-and-modern-csharp|note 10]]).

**Revise:** [[languages/07-csharp/10-pattern-matching-and-modern-csharp|Pattern Matching and Modern C#]].

</details>

## Generics underneath

### Reified generics against erasure
<!-- q: interview id="7cbf8495" level="intermediate" hot="1" -->

Why does `List<int>` outperform Java's `List<Integer>` on the same numbers?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- C# generics are reified: the runtime knows the constructed type, so `List<int>` stores raw ints inline — no boxing, no per-element heap object.
- Java erases: `List<Integer>` stores references to boxed `Integer` objects the garbage collector must reclaim, one per element.
- The modelled five-price trace prices the gap exactly: $5$ boxed values in an `object` list against $0$ in `List<int>`, identical $5800$ totals.
- Reification also answers runtime questions erasure cannot — `typeof` on a constructed generic is a real runtime value in C#, a compile-time ghost in erased languages.

```csharp
// fragment — spellings only; the 5-against-0 count is modelled
var prices = new List<int> { 2500, 1400, 900, 600, 400 };  // ints inline, unboxed
```

**Follow-up:** If reification is strictly better, why did Java choose erasure?

**Detail worth adding:** Compatibility: erasure let generic syntax ride on pre-generic bytecode and libraries without versioning the runtime. C# paid the runtime-versioning price instead and reaped the unboxed storage — the trade is visible in every generic collection's layout ([[languages/07-csharp/02-the-type-system|note 02]]).

**Revise:** [[languages/07-csharp/02-the-type-system|The Type System]].

</details>

### Constraints: refusing early instead of casting late
<!-- q: interview id="81570b5b" level="intermediate" hot="1" -->

What does `where T : IComparable<T>` buy `Max<T>`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The constraint promises the operations the body uses: `Max(3, 7)` compiles because `int` compares to `int`, returning $7$ — no cast, no boxing, no runtime surprise inside the helper.
- A type outside the constraint is refused at the call site, at compile time, with the missing member named — the failure arrives where the mistake was made.
- `INumber<T>` extends the same promise to arithmetic: `Sum` over `int` gives $1 + 2 + 3 = 6$ and over `decimal` gives $2500 + 1400 + 900 = 4800$, one body, two element types.
- Per-construction statics stay independent: a counter on the `int` instantiation does not advance the `string` one — $(1, 0)$ in the model — reification made visible.

```csharp
// fragment — spelling only; 7 and 4800 are the modelled verdicts
public static T Max<T>(T a, T b) where T : IComparable<T>
    => a.CompareTo(b) >= 0 ? a : b;
Console.WriteLine(Max(3, 7));   // 7
```

**Follow-up:** Drop the constraint. What does the compiler do with `a.CompareTo(b)`?

**Detail worth adding:** It refuses the body itself — `T` unconstrained has no `CompareTo` to call, so the generic definition will not compile for any instantiation. The constraint is not documentation; it is the licence the body spends ([[languages/07-csharp/05-generics-and-constraints|note 05]]).

**Revise:** [[languages/07-csharp/05-generics-and-constraints|Generics and Constraints]].

</details>

### `default(T)` as a value you will meet
<!-- q: interview id="81dc192e" level="intermediate" hot="1" -->

Where does `default` actually appear in running code, and why must your types survive it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Array elements are born `default`: a fresh `Serving[12]` holds twelve all-zero structs before any constructor runs — $12 \times 10000 = 120000$ bytes of pre-initialised block in the modelled count.
- `out` parameters are assigned `default` on the failure path by convention: the `TryParse` shape hands back $(False, 0)$ — the `0` is `default(int)`, meaningful only because the caller checked the bool first.
- Generic code reaches for `default(T)` as the neutral element: the initial accumulator, the empty slot — and must know it means zeros, not "absent" as a separate state.
- A struct whose zero state is invalid — null name, zero divisor — is broken in every array and every `out` slot; designing the zero state valid is part of designing the struct.

```csharp
// fragment — spelling only; the (False, 0) pair is the modelled TryParse shape
bool TryParsePrice(string text, out int price)
{
    price = default;             // 0 — the value a failed parse hands back
    return int.TryParse(text, out price);
}
```

**Follow-up:** `default(string)` and `default(int)` — same idea?

**Detail worth adding:** Same rule, different literals: references default to `null`, value types to their all-zero bit pattern. The asymmetry is the type system being honest — a nullable absence for references, a numeric zero for values — and well-written generics handle both through the constraint rather than assuming either ([[languages/07-csharp/03-classes-records-and-structs|note 03]]).

**Revise:** [[languages/07-csharp/03-classes-records-and-structs|Classes, Records and Structs]].

</details>

## Related
- [[languages/07-csharp/index|the C# course]]
- [[languages/07-csharp/interview/02-async-memory-and-errors|async, memory and errors]] — the runtime round
- [[languages/07-csharp/interview/03-linq-testing-and-performance|LINQ, testing and performance]] — the practice round
- [[languages/01-java/interview/index|Java interview prep]] — the erasure contrast

*Source: [reference] — assembled Dec 2026; every count modelled in the course's diagram script, every programme a labelled fragment, no .NET SDK on the authoring machine.*
