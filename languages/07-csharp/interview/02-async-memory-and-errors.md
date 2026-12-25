---
id: 2413f55f-c102-4193-a290-7318a7db760e
kind: interview-bank
---

# C# Interview Questions: Async, Memory and Errors

The runtime round: what `await` compiles to, what a slice may never do, and how failures travel. The state machine, the slice offsets and the finally-ladder order are modelled traces asserted in the course's diagram script; `ConfigureAwait` rules, GC generations and compaction are labelled reference rules from the lessons; no .NET SDK ran on the authoring machine, so no schedule, pause or stack trace below is an observation.

## Async underneath

### The async state machine, in five states
<!-- q: interview id="3f0da550" level="advanced" hot="2" -->

What does the compiler do to an `async` method? Walk me through it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The method body becomes a state machine: locals that live across an `await` become fields of a generated struct, and a state field numbers each suspension point.
- State $0$ runs until the first incomplete await, then saves state $1$ and returns an incomplete `Task` to the caller — the caller is never blocked.
- When the awaited work completes, the continuation resumes the machine at the saved state, runs to the next await or to completion, and the `Task` completes with the result.
- Two awaits give the modelled five states: enter, suspend at the first await, resume, suspend at the second, return — a shape, asserted in the model, not a scheduling claim.
- The costs follow the shape: the machine's fields allocate where a synchronous method's locals would live on the stack, which is why allocation-conscious paths care.

```csharp
// fragment — spelling only; the five states are the modelled shape
static async Task<string> BuildAsync()
{
    string a = await FetchAsync("menu");   // state 0, suspend: state 1 saved
    string b = await FetchAsync("beans");  // resume, suspend again
    return a + b;                          // final state: Task completes
}
```

**Follow-up:** Why can the compiler not simply block a thread at each await?

**Detail worth adding:** Because the caller's thread is the resource being freed: blocking it at the first await spends the thread the work was meant to save, and in a UI or request host it deadlocks outright when the continuation needs that same thread. Suspension with saved state is what lets one thread serve many waits ([[languages/07-csharp/07-async-await-and-tasks|note 07]]).

**Revise:** [[languages/07-csharp/07-async-await-and-tasks|Async, Await and Tasks]].

</details>

### `ConfigureAwait` as a host rule
<!-- q: interview id="61dd22ae" level="advanced" hot="1" -->

When do you write `ConfigureAwait(false)`, and who decides?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `ConfigureAwait(false)` says the continuation need not return to the captured synchronisation context — it resumes on a thread-pool thread, freeing the caller's context.
- The rule is a host rule, stated as reference from [[languages/07-csharp/07-async-await-and-tasks|lesson 07]]: library code defaults to `(false)`, because a library must not assume its host has a context worth returning to.
- Application code on ASP.NET Core has no synchronisation context to capture, so the option is inert there — writing it is harmless, omitting it is equally harmless, and neither is observed behaviour here.
- In a console programme, as in the capstone, there is likewise no context: the choice changes nothing, and the lesson states that rather than performing piety.
- No continuation anywhere in this bank was scheduled by a runtime; the rule is quoted, the mechanism labelled reference.

```csharp
// fragment — spelling only; the host rule is labelled reference, not a run
var report = await FetchAsync("menu").ConfigureAwait(false);
```

**Follow-up:** A library awaits with the default and produces deadlocks in a UI host. Why?

**Detail worth adding:** The library's continuation waits for the UI thread while the UI thread blocks waiting for the library — the classic capture deadlock. `(false)` breaks the cycle by letting the continuation leave the captured context; the fix is the host rule applied where the host was misunderstood ([[languages/07-csharp/07-async-await-and-tasks|note 07]]).

**Revise:** [[languages/07-csharp/07-async-await-and-tasks|Async, Await and Tasks]].

</details>

### `ValueTask` and the discipline of once
<!-- q: interview id="8033f2f1" level="advanced" hot="1" -->

`Task<T>` or `ValueTask<T>`? What decides?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The default is `Task<T>` — the choice needs a reason, because `ValueTask<T>` is the restricted type, not the general one.
- `ValueTask<T>` earns its place on a hot path awaited exactly once, synchronously completing often: it avoids the heap allocation a completed `Task` would cost.
- The restrictions are the price: a `ValueTask<T>` must be awaited once and only once, never stored for later, never awaited twice — violate them and behaviour is undefined, not merely slow.
- Stored, shared or re-awaited work is `Task<T>` by rule; the modelled choice table in [[languages/07-csharp/07-async-await-and-tasks|lesson 07]] states all three cases plainly.

```csharp
// fragment — spellings only; the choice table is the stated rule
ValueTask<int> price = lookup.TryGetPriceAsync(id);  // hot path, awaited once below
int total = await price;
Task<int> shared = FetchTotalAsync();                // stored and gathered: Task
```

**Follow-up:** What happens if you `await` one `ValueTask<T>` twice?

**Detail worth adding:** Undefined behaviour by contract — the second await may re-read a recycled pool object, return a stale result, or throw, and the runtime owes you none of those diagnoses. That is why the type is a discipline, not an optimisation you sprinkle: the once-awaited promise must be visible at the call site ([[languages/07-csharp/07-async-await-and-tasks|note 07]]).

**Revise:** [[languages/07-csharp/07-async-await-and-tasks|Async, Await and Tasks]].

</details>

## Memory discipline

### `Span<T>` and `stackalloc` ref-safety
<!-- q: interview id="bfa5c1b9" level="advanced" hot="2" -->

What may a `Span<T>` never do, and why four refusals?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A span is a view with borrowed lifetime: it may not live in a class field, be boxed, be captured by a lambda, or cross an `await` — four refusals, the `ref struct` rule set from [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]].
- The reason is single: the span aliases stack or pooled memory whose owner outlives nothing the compiler can prove — each refusal closes one way a view could outlive its buffer.
- `stackalloc` allocates a fixed buffer on the stack — $64$ zeroed slots in the model — freed when the method returns, which is exactly the borrowed lifetime spans require.
- The large-object boundary is stated as a documented reference value: $90000 \ge 85000$ crosses into the large-object heap, $1000$ does not — a rule quoted, no heap observed.
- Every refusal here is a language rule stated as reference; no compiler on the authoring machine refused a declaration.

```csharp
// fragment — spelling only; 64 slots is the modelled buffer
Span<int> scratch = stackalloc int[64];   // stack-born, dies with the method
var head = scratch[..2];                  // a view, never a field, never across an await
```

**Follow-up:** Why specifically may a span not cross an `await`?

**Detail worth adding:** Because the state machine moves the method's locals onto the heap between suspensions — a stack view saved into the machine would point at a stack frame the suspension abandons. Async methods and spans-over-awaits are refused by construction, which is why async APIs take `ReadOnlyMemory<T>` where spans will not serve ([[languages/07-csharp/08-memory-gc-and-spans|note 08]]).

**Revise:** [[languages/07-csharp/08-memory-gc-and-spans|Memory, GC and Spans]].

</details>

### Slice arithmetic over one buffer
<!-- q: interview id="180e7b82" level="intermediate" hot="1" -->

A bill buffer holds $2500$, $1400$, $900$, $600$, $400$. What do slices $[0..2]$, $[2..5]$ and $[1..3]$ cover?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- $[0..2]$ covers offsets $0$ to $2$: $2500$ and $1400$, totalling $2500 + 1400 = 3900$.
- $[2..5]$ covers offsets $2$ to $5$: $900$, $600$, $400$ — $900 + 600 + 400 = 1900$ — and the whole length-$5$ buffer totals $3900 + 1900 = 5800$.
- $[1..3]$ covers the middle pair $1400$ and $900$, totalling $2300$ — views named by offsets, asserted in the model.
- A slice reads the buffer as it stands: change index $2$ to $950$ and a fresh slice $[2..3]$ reads $[950]$ — the view-aliasing trace, modelled not observed.
- The teaching point is the absence: no copy is made by any of these slices, which is the whole `Span<T>` argument in one buffer.

```csharp
// fragment — spellings only; offsets and sums are the modelled trace
int[] bill = { 2500, 1400, 900, 600, 400 };
Sum(bill.AsSpan()[..2]);    // 3900
Sum(bill.AsSpan()[2..]);    // 1900
Sum(bill.AsSpan()[1..3]);   // 2300
```

**Follow-up:** `[..2]` and `[0..2]` — same thing?

**Detail worth adding:** Yes — the range's omitted start is $0$ and its omitted end is the length, so `[..2]`, `[0..2]` and `[2..]` are one notation for views by offset. What changes is only which offsets are named; the aliasing semantics never do ([[languages/07-csharp/08-memory-gc-and-spans|note 08]]).

**Revise:** [[languages/07-csharp/08-memory-gc-and-spans|Memory, GC and Spans]].

</details>

### Generations and compaction, labelled reference
<!-- q: interview id="4ec6203a" level="advanced" hot="1" -->

Explain generational garbage collection. What numbers may you quote?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Objects are born in generation $0$; survivors of a collection are promoted — the modelled trace promotes $0$ to $1$, then $1$ to $2$ — on the wager that young garbage dies young.
- Generation $2$ is the old generation, collected rarely and expensively; compaction slides live objects together to defragment, trading the collection's time for locality afterwards.
- The large-object heap sits apart for allocations at or over the documented $85000$-byte boundary — $90000$ crosses it, $1000$ does not, as reference values.
- No pause length, multiplier or millisecond figure may be quoted from this course: generations, compaction and Unity's collector are labelled reference rules, softened where the source carried figures.
- The honest sentence is the shape plus the label: the model promotes two steps and stops; a real pause needs `dotnet-counters` on a running process, which has not happened here.

```csharp
// fragment — spelling only; gen 0 to 1 to 2 is the modelled promotion
var young = new List<int>();   // born in generation 0, promoted only if it survives
```

**Follow-up:** Why does surviving promote an object at all?

**Detail worth adding:** Because survival is evidence: an object that lived through one collection has demonstrated it is not instant garbage, so the collector bets future collections against it less often. The wager is statistical, not certain — a long-lived temporary pays old-generation collection costs for its caution ([[languages/07-csharp/08-memory-gc-and-spans|note 08]]).

**Revise:** [[languages/07-csharp/08-memory-gc-and-spans|Memory, GC and Spans]].

</details>

## Failures, ordered

### The exception ladder and the filter
<!-- q: interview id="aebd6eb2" level="intermediate" hot="2" -->

A `DishNotFoundException` is thrown inside a `using` with a semaphore in `finally`. In what order does everything happen?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The modelled ladder runs: enter `using`, enter `try`, throw, match the typed `catch`, then `finally` releases the semaphore, then `using` disposes, then execution continues after the block.
- `finally` runs whatever happened — success, handled throw, unhandled throw — which is why cleanup lives there and not at the end of the happy path.
- The typed catch matches the failure's kind: `DishNotFoundException` is handled as a dish problem, not as generic noise, so the caller answers the menu question rather than crashing on it.
- A filter narrows further: `when (status == 429)` matches the $429$ case and refuses $404$ — first match wins, and the unfiltered remainder keeps travelling.
- The order is a modelled trace asserted in the script; stack-trace contents are the language rule (`throw;` preserves the site, `throw ex;` resets it), stated as reference, not observed.

```csharp
// fragment — spelling only; the ladder order is the modelled trace
try { return LoadDish(id); }
catch (DishNotFoundException) { return FallbackDish(id); }
finally { semaphore.Release(); }   // runs after the catch either way
```

**Follow-up:** `catch (Exception)` first, `catch (DishNotFoundException)` second — what breaks?

**Detail worth adding:** The second catch becomes unreachable and the compiler refuses it: arms are tried in order, and a broad arm first shadows every narrow arm after it. Order the ladder specific-to-general, and let filters refine within a kind — the decision-table discipline patterns teach ([[languages/07-csharp/09-error-handling|note 09]]).

**Revise:** [[languages/07-csharp/09-error-handling|Error Handling]].

</details>

### `using` and dispose order
<!-- q: interview id="4b2afc9e" level="intermediate" hot="1" -->

What does `using` guarantee that a manual `Dispose()` call at the end of the block does not?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `using` disposes on every exit path — normal completion, handled exception, propagation — because the dispose is woven into a `finally` the compiler emits for the block.
- The modelled order places `finally` release before `using` dispose: inner cleanups run in nesting order on the way out, last acquired, first released.
- A manual `Dispose()` at the block's end runs only on the happy path; the first throw skips it, and the resource leaks precisely when the programme is already failing.
- Deterministic disposal is not garbage collection: the GC reclaims memory eventually, `Dispose` releases the scarce thing — the handle, the lock, the connection — now, which is [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]]'s `IDisposable` argument.

```csharp
// fragment — spelling only; finally-then-dispose is the modelled order
using var session = new MenuSession();
using (session.Lease())
{
    return session.Load("Jollof rice");   // dispose runs even when this throws
}
```

**Follow-up:** The `using` block throws inside `Dispose` itself while an exception is in flight. What wins?

**Detail worth adding:** The dispose exception replaces the in-flight one unless guarded — a second failure masking the first is the ladder's sharpest edge, which is why `Dispose` implementations must be boring: release quietly, never throw, and let the original failure keep its evidence ([[languages/07-csharp/09-error-handling|note 09]]).

**Revise:** [[languages/07-csharp/09-error-handling|Error Handling]].

</details>

### Guard clauses
<!-- q: interview id="f6ba6030" level="beginner" hot="1" -->

What is a guard clause, and why does it throw before the work starts?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A guard is a precondition checked at the method's head that throws immediately on violation — a negative amount raises `ArgumentOutOfRangeException` in the modelled trace, before any state changes.
- Failing fast at the boundary keeps invalid values out of the body: downstream code assumes its inputs sane instead of re-checking at every use.
- The exception names the kind and parameter of the fault, which is the diagnostics the caller needs; a bare `false` return would leave the why to archaeology.
- Guards are for programming errors — arguments the caller got wrong — not for expected misses; expected misses belong to the `TryParse` shape in the next question.

```csharp
// fragment — spelling only; the named failure is the modelled trace
public decimal Charge(decimal amount)
{
    if (amount < 0)
        throw new ArgumentOutOfRangeException(nameof(amount), "amount must not be negative");
    return amount;
}
```

**Follow-up:** Negative amount from user-typed input — guard or `TryParse`?

**Detail worth adding:** `TryParse` at the input boundary, where the miss is expected data, then guard inside, where a negative reaching `Charge` is a programming error whoever let it through. The two tools split by expectation: anticipate the miss at the edge, refuse the impossible in the interior ([[languages/07-csharp/09-error-handling|note 09]]).

**Revise:** [[languages/07-csharp/09-error-handling|Error Handling]].

</details>

### The `TryParse` shape
<!-- q: interview id="6305e656" level="beginner" hot="1" -->

Why does the framework offer `TryParse` beside `Parse`? What does each return on garbage input?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Parse` throws on bad input; `TryParse` returns a bool and an `out` value — success carries the parsed number, failure carries `default` — modelled as $(True, 42)$ against $(False, 0)$ for inputs `"42"` and `"x"`.
- The split is by expectation: a value that must be well-formed by contract gets `Parse`'s loud failure; input that may legitimately be wrong gets `TryParse`'s quiet refusal.
- The `out` parameter's failure value is $0$ — `default(int)` — which is why the bool must be checked before the value is read: the $0$ is a placeholder, not a parse result.
- The shape generalises into the capstone's log parser: expected garble on some lines, refused with `false`, never thrown — exceptions stay for the unexpected.

```csharp
// fragment — spelling only; (True, 42) and (False, 0) are the modelled pairs
if (int.TryParse(text, out int value))
    Console.WriteLine(value);   // 42 for "42"
else
    Console.WriteLine("not a number");   // failure path: value holds default(0)
```

**Follow-up:** Why not catch the `Parse` exception instead of using `TryParse`?

**Detail worth adding:** Because control flow by exception pays the throw's cost on every expected miss and buries the common case in machinery built for the rare one. `TryParse` keeps the expected miss on the cheap path and reserves exceptions for failures nobody predicted — the idiomatic result type C# has had since v1 ([[languages/07-csharp/09-error-handling|note 09]]).

**Revise:** [[languages/07-csharp/09-error-handling|Error Handling]].

</details>

## Related
- [[languages/07-csharp/index|the C# course]]
- [[languages/07-csharp/interview/01-types-and-values|types and values]] — the language round
- [[languages/07-csharp/interview/03-linq-testing-and-performance|LINQ, testing and performance]] — the practice round
- [[languages/01-java/interview/02-jvm-and-concurrency|JVM and concurrency]] — the memory-model contrast

*Source: [reference] — assembled Dec 2026; traces modelled in the course's diagram script, host rules and GC shapes labelled reference, no .NET SDK on the authoring machine.*
