---
id: 18371104-7426-489b-8892-1ff23d05711b
---

# Error Handling

**Exceptions in C# are typed reports of failure that unwind the call stack to a matching `catch` — so a menu operation that cannot find its dish can say exactly that, in its type, instead of quietly returning nothing.**

## Before you start
<!-- bite: 3e155787-06ad-4c8c-8b42-87cb9b10799e -->

You should have `menu/` from [[languages/07-csharp/08-memory-gc-and-spans|08 — Memory, GC and Spans]]: the bill totalled through span views, `BillBuffer.cs`, and `using` already met as deterministic cleanup.

After this lesson you will be able to:

1. Read the exception hierarchy by fault — caller's argument, wrong state, bug, expected cancellation — and say which types must never be caught on purpose.
2. Trace a throw through `try`, the matching `catch`, `finally`, and a surrounding `using`, in that order.
3. Explain why `throw;` preserves evidence and `throw ex;` destroys the original site.
4. Write a typed menu exception carrying structured data, a `when` filter, guard clauses, and a `TryX` result for expected failures.

No .NET SDK exists on the authoring machine, so programmes are labelled written-not-run and the flow order is asserted in the diagram script's model, not observed from a run.

## What error handling in C# is
<!-- bite: c603a8a7-b4c6-4a41-9d5b-acf255d48b60 -->

Remember `FindDish` shapes from the menu lessons — a lookup that quietly had nothing to hand back when the name was not there? A failure answered with silence sends the caller hunting for a reason that was never recorded. C#'s answer is to throw: stop the current line of work, carry a typed object describing what failed up the stack, and let the nearest handler that names that type decide what the failure means. No null travelling disguised as an answer, no half-finished result — just the failure, typed, until someone chooses to handle it.

## Think of it like this
<!-- bite: 14c9bc6c-a2ec-456d-b3d9-9a08888a84b2 -->

Think of a parcel that cannot be delivered. The courier does not leave it with a neighbour and shrug; the parcel comes back along the route with a card attached saying exactly why — address not found, nobody in, box damaged. Each station it passes checks the card: this is mine to deal with, or not mine, pass it on. Back at the depot, the clerk who owns that kind of failure reads the card and decides: retry tomorrow, phone the sender, write it off. Along the way, the depot door is locked behind the parcel and the courier's van is signed back in, whatever the card says.

**Where the analogy stops working.** A returned parcel is re-sent from where it failed; a catch usually does not resume the throwing line — execution continues after the handler, with the operation abandoned, unless the handler deliberately retries. And the card's "where it failed" is the stack trace inside the exception object: throw it carelessly on the way back and the card is rewritten with the new desk's address, which is the `throw ex;` trap below.

## Where we stopped
<!-- bite: eb84ec61-9d9f-4342-9c61-139d89b7657f -->

`menu/` handles its happy paths: dishes sum, orders announce, reports fetch. Nothing in it yet says what happens when the dish asked for is not on the menu at all — the lookup would answer with a quiet nothing and the caller would go on building a bill from emptiness. This lesson gives menu operations typed failures, a handler that catches by type, and the ladder of `finally` and `using` that runs however the failure lands.

## Terms used in this lesson
<!-- bite: 79fa944b-90fe-43d4-9605-a655a824bc9c -->

1. **Exception**: An object describing a failure, thrown by a line that cannot complete its work. Its type says what kind of failure it is; its stack trace says where it was thrown. Throwing unwinds execution to the nearest matching handler.
2. **`try` / `catch` / `finally`**: The handling shape. The `try` block holds the work; each `catch` names one exception type it can handle; the `finally` block runs on every path out — handled, rethrown or not.
3. **Stack trace**: The recorded path of calls at the moment of the throw, carried inside the exception. It is the evidence for diagnosing the failure, and it survives only if rethrows preserve it.
4. **Inner exception**: The exception a handler wraps when it throws a new, better-typed one — `new ConfigurationException("...", ex)`. The chain keeps both the original evidence and the new meaning.

## Terms used in this lesson: handling choices
<!-- bite: 5f669436-4189-44bc-8b09-7ff7aab999b6 -->

5. **Exception filter (`when`)**: A condition on a `catch` clause, tested before the stack unwinds. If the filter says no, the exception continues with its original trace intact — the handler never took hold.
6. **Guard clause**: A check at a method's boundary that throws immediately on a bad argument — null, negative, empty — instead of letting the failure surface deeper, unnamed.
7. **Result pattern (`TryX`)**: A method answering expected failure through its return — `bool` plus an `out` value — instead of a throw. `int.TryParse` is the built-in shape, there since the beginning.

## The hierarchy
<!-- bite: 51bc3056-dc2e-451d-84cc-354d7235a871 -->

```csharp
try
{
    var data = await LoadAsync(path, ct);
    Process(data);
}
catch (FileNotFoundException ex)
{
    _logger.LogWarning(ex, "Config missing at {Path}, using defaults", path);
    Process(Defaults);
}
catch (JsonException ex)
{
    throw new ConfigurationException($"Malformed config at {path}", ex);   // chain it
}
finally
{
    _semaphore.Release();          // runs regardless
}
```

## The hierarchy: whose fault is it
<!-- bite: 8a5b0026-388e-4931-93fe-45e21e1f6eba -->

The root is `Exception`; the useful knowledge is which branch a failure belongs to:

`Exception` at the root. The ones worth knowing:

- **`ArgumentException`** / `ArgumentNullException` / `ArgumentOutOfRangeException` — **the caller's fault**
- **`InvalidOperationException`** — right arguments, wrong state ("the connection isn't open")
- **`NullReferenceException`** — a bug, always. Never catch it; fix it → [[languages/07-csharp/02-the-type-system|nullable reference types]]
- **`OperationCanceledException`** — **expected**, not a failure → [[languages/07-csharp/07-async-await-and-tasks|note 07]]
- **`OutOfMemoryException`**, `StackOverflowException` — **you cannot meaningfully handle these.** `StackOverflowException` can't even be caught; the process dies

## `throw;` against `throw ex;`
<!-- bite: cc783504-f482-484d-849f-2a8e79f96434 -->

**`throw;` vs `throw ex;`** — a small syntax difference with a real consequence:

```csharp
catch (Exception ex) { LogIt(ex); throw; }      // ✓ preserves the original stack trace
catch (Exception ex) { LogIt(ex); throw ex; }   // ✗ RESETS it to this line
```

**`throw ex;` destroys the evidence you need.** Use bare `throw;` to rethrow, or wrap with an inner exception. The diagram model asserts the shape as two site strings — the original throw site, kept; the rethrow line, substituted — because the trace is the diagnostic payload, and rewriting it is how a failure ends up pointing at its handler instead of its cause.

## Step 1: a typed dish error, caught by type
<!-- bite: bcbc0269-fcc7-4f6e-9220-b5cd95156b30 -->

Create `MenuErrors.cs` in `menu/` — the typed failure, a disposable session for Step 2, and the lookup that throws it:

```csharp
public class DishNotFoundException(string dishName)
    : Exception($"No dish named {dishName} on the menu")
{
    public string DishName { get; } = dishName;
}

public class MenuSession : IDisposable
{
    public void Dispose() => Console.WriteLine("session closed");
}

public static class MenuLookup
{
    public static Dish FindDish(IReadOnlyList<Dish> menu, string name)
        => menu.FirstOrDefault(d => d.Name == name)
           ?? throw new DishNotFoundException(name);
}
```

## Step 1 continued: catch it by type
<!-- bite: 63ff4164-4b08-46fd-b779-a0d6424c8082 -->

Now spend the throwing lookup from `Program.cs`:

```csharp
try
{
    Console.WriteLine(MenuLookup.FindDish(menu, "Pizza").Name);
}
catch (DishNotFoundException ex)
{
    Console.WriteLine($"missing: {ex.DishName}");
}
finally
{
    Console.WriteLine("menu checked");
}
```

**Done when** the programme should print `missing: Pizza` then `menu checked` — the throw unwound out of `FindDish`, the catch that names `DishNotFoundException` took it, and `finally` ran on the way out regardless of the catch having handled it.

## What not to do
<!-- bite: 8d32b47a-bf4a-40d0-ace7-df5207579f52 -->

```csharp
try { DoThing(); } catch { }              // ✗ swallows everything, silently
catch (Exception) { return null; }        // ✗ turns a failure into a null
```

**Same argument as [[languages/06-python/09-errors-and-exceptions|Python's `except: pass`]]:** you catch your own bugs, discard the diagnostics, and continue in an unknown state. The failure then surfaces somewhere unrelated.

**Catching broadly is legitimate at a boundary** — the top of a request handler, a message-consumer loop, a background worker — precisely so one bad item doesn't kill the process. **Everywhere else it's hiding something.** And at that boundary, **log with the exception object**, not `ex.Message`, or you lose the stack trace.

## Step 2: the finally-and-dispose ladder, in order
<!-- bite: df0e855b-631b-41ee-9539-f4676a22c29a -->

Wrap Step 1's block in the session, so the order of exits is observable:

```csharp
using (new MenuSession())
{
    try { MenuLookup.FindDish(menu, "Pizza"); }
    catch (DishNotFoundException ex) { Console.WriteLine($"missing: {ex.DishName}"); }
    finally { Console.WriteLine("menu checked"); }
}
Console.WriteLine("after session");
```

**Done when** the programme should print `missing: Pizza`, `menu checked`, `session closed`, `after session` — handled inside, released by `finally` on the way out, disposed by `using` after that, and only then continuing. That ladder is asserted in the diagram model and drawn next, bite by bite.

## Seeing the exception ladder
<!-- bite: 62fe9251-0e1f-4c5f-b40b-d3157cc042db -->

The trace from Step 2 as one picture: enter the `using`, enter the `try`, throw, catch by type, `finally` releases, `using` disposes last. The model asserts `finally` after the catch and dispose after `finally` before anything is drawn.

![Exception flow down the using ladder: the try block throws, the matching catch handles it, the finally block releases the semaphore whatever happened, and the using disposes last before execution continues after the block](images/cs-exception-flow.svg)

## Exception filters
<!-- bite: b5b267ae-3946-490d-9fb4-19e1a1041a31 -->

C#-specific and genuinely useful:

```csharp
catch (HttpRequestException ex) when (ex.StatusCode == HttpStatusCode.TooManyRequests)
{
    await Task.Delay(backoff, ct);
}
```

**`when` filters run *before* the stack unwinds**, so if the filter returns false the exception continues with its original stack intact. That's better than catching, testing and rethrowing — and it's a nice diagnostic trick: `catch (Exception ex) when (Log(ex))` where `Log` always returns false logs without ever handling. The model asserts the two verdicts: status $429$ matches this filter, status $404$ does not, and the non-matching failure keeps travelling with its trace untouched.

## Custom exceptions
<!-- bite: 6c8c0fdd-ab83-4f08-a219-ce472745729e -->

```csharp
public class InsufficientFundsException(decimal requested, decimal available)
    : Exception($"Requested {requested:C} but only {available:C} available")
{
    public decimal Requested { get; } = requested;
    public decimal Available { get; } = available;
}
```

**Carry structured data as properties**, not just a formatted string — the message is for humans, the properties are for the code deciding what to do. `DishNotFoundException` from Step 1 follows the same shape: `DishName` for the code, the message for the human reading a log.

**One base exception per application** (`AppException`) is worth having on day one: it lets callers write `catch (AppException)` meaning "something *we* raised" as distinct from "something broke" → [[languages/06-python/09-errors-and-exceptions|the same advice in Python]].

## The result-type debate
<!-- bite: 104e01bb-621d-4275-92b8-0482a722322f -->

**Exceptions are for exceptional cases. Failure that's part of normal operation arguably isn't exceptional.**

```csharp
// exceptions
var user = await GetUserAsync(id);       // throws if not found

// result type
Result<User> result = await GetUserAsync(id);
if (result.IsSuccess) { … } else { … }
```

**The case for results:** the failure is in the *type signature*, so the compiler makes you handle it. You can't forget. And exceptions are expensive when thrown frequently — a throw costs microseconds, which matters in a hot loop. That cost is kept as the original's qualitative argument, not a figure measured here.

## The result-type debate: the case in C#
<!-- bite: e5a24d4f-65dd-4e08-8ac5-23bf8068e5e2 -->

Against that stands the language as shipped:

**The case against, in C# specifically:** the language and the entire BCL are exception-based, so you end up converting at every boundary. There's no built-in `Result<T>`, no `?` operator, and no exhaustiveness checking on your own union — so you get the verbosity without the guarantees → [[languages/03-rust/index|Rust's `Result`]] and [[languages/02-go/05-errors|Go's errors as values]].

**The pragmatic position, and the one most codebases land on:** exceptions for genuinely exceptional and unrecoverable conditions; **`TryParse`-style methods or a result type for expected failures** — "not found", "invalid input", "already exists".

## TryParse: the result type C# already ships
<!-- bite: d8975ad4-34bf-488c-8ca4-4a8109c4d0f4 -->

```csharp
if (int.TryParse(input, out var n)) { … }        // the BCL's own answer
```

**`TryX` is C#'s idiomatic result type**, and it's been there since the beginning. On `menu/`, a price arriving as text takes the same shape:

```csharp
bool ok = decimal.TryParse("1400", out decimal price);
Console.WriteLine(ok ? price : 0m);
```

**Done when** the programme should print `True`-shaped success as $1400$ — the value riding in the `out` parameter, no exception thrown for an expected, everyday failure like text that does not parse. The model asserts the shape directly: `"42"` parses to $(True, 42)$, `"x"` refuses to $(False, 0)$.

## Guard clauses
<!-- bite: 1057e3cd-a999-4512-bf1b-4580b6d9a02c -->

```csharp
ArgumentNullException.ThrowIfNull(user);
ArgumentOutOfRangeException.ThrowIfNegative(amount);
```

**Fail fast, at the boundary, with a message naming the parameter.** These helpers (.NET 6+) replaced a lot of hand-written `if (x is null) throw` and are worth using — an exception at the point of the bad argument beats a `NullReferenceException` three frames deeper.

## Step 3: guards at the menu boundary
<!-- bite: cb0ff4ca-04cd-42e0-85ef-ffec3e830159 -->

Spend the guards on a charging helper in `Program.cs`:

```csharp
static void Charge(decimal amount)
{
    ArgumentOutOfRangeException.ThrowIfNegative(amount);
    Console.WriteLine(amount);
}

Charge(2500m);
try { Charge(-400m); }
catch (ArgumentOutOfRangeException ex) { Console.WriteLine($"bad amount: {ex.ParamName}"); }
```

**Done when** the programme should print $2500$ then `bad amount: amount` — the negative charge refused at the boundary by a guard naming its parameter, caught by its exact type one line up, before any bill was touched.

## Worked example 1: the ladder, rung by rung
<!-- bite: ef48f022-18a1-41be-b6f7-37c7dc62999c -->

Step 2's block, traced from the outside in:

1. **Enter `using`.** The session is created. Whatever happens inside, its `Dispose` is now owed.
2. **Enter `try`.** `FindDish(menu, "Pizza")` runs, finds nothing, throws `DishNotFoundException`.
3. **Catch by type.** The handler naming `DishNotFoundException` takes it and prints `missing: Pizza`. The failure is handled — but the block is not finished.
4. **`finally`.** `menu checked` prints. This rung runs because the `try` was entered, not because the catch succeeded; it would print identically on the success path.
5. **Dispose.** Leaving the `using` scope runs `session closed`.
6. **Continue.** `after session` prints, with the failure fully handled and both resources released.

**Answer:** missing, checked, closed, after — in that order, asserted as a trace in the model: catch inside, finally next, dispose last.

## Worked example 2: what `throw;` keeps and `throw ex;` spends
<!-- bite: 6034a452-3d9e-4e04-8c2a-71484063346a -->

A failure is thrown deep inside `LoadAsync`, caught for logging, and rethrown. The exception object carries a site string through both spellings:

1. **Original throw.** Site recorded: the `LoadAsync` line that failed. This is the evidence.
2. **Bare `throw;`.** The same exception object leaves the catch untouched. Site after rethrow: still the original `LoadAsync` line.
3. **`throw ex;` instead.** The line throws the caught variable afresh, so the runtime records a new site: the rethrow line in the handler.
4. **Downstream.** With $2$, the next handler logs a trace pointing at the true cause. With $3$, it logs a trace pointing at the logging code — and the cause must be re-derived by guesswork.

**Answer:** same exception, two different evidences — `throw;` keeps the original, `throw ex;` resets it. The model asserts the two site strings differ; which line a real trace shows is a run this vault has not done.

## Worked example 3: filter and guard verdicts
<!-- bite: a79bfe7d-90bd-4ca4-ba41-1d50c253e64c -->

Three verdicts against the rules above, no run needed because each is a stated shape:

1. **Filter matches.** `HttpRequestException` with status $429$ meets `when (ex.StatusCode == TooManyRequests)`: the filter runs before unwinding, returns true, and the catch takes it into the backoff delay.
2. **Filter refuses.** The same exception type with status $404$: the filter returns false, the handler never takes hold, and the exception continues to the next handler with its original stack intact — no catch-test-rethrow round trip, no rewritten trace.
3. **Guard fires.** `Charge(-400m)` meets `ThrowIfNegative(amount)` at the boundary: an `ArgumentOutOfRangeException` naming `amount` is thrown there, before any state changes, and Step 3's exact-type catch prints `bad amount: amount`.

**Answer:** retry on $429$, pass through on $404$, refuse at the gate on a negative amount — filter by condition, guard by boundary, catch by exact type.

## The C# in this lesson
<!-- bite: 0ae2899f-da8b-43fc-b23f-df6c343dcb8b -->

1. **Typed unwinding**: the throw searches outward for the handler naming its type, with the stack trace carried as evidence and `finally` guaranteed on every path out.
2. **Rethrow discipline**: bare `throw;` preserves the original site; `throw ex;` resets it to the handler — or wrap the new exception around the old one as its inner exception.
3. **The fault taxonomy**: caller's-argument types, wrong-state `InvalidOperationException`, the never-catch `NullReferenceException`, and expected `OperationCanceledException` each say whose problem the failure is.
4. **Filters before unwinding**: a `when` clause tests the exception where it stands, so a refusal costs no trace and no round trip.
5. **Structured custom exceptions**: properties for code, message for humans, one `AppException` base so "ours" can be caught apart from "broke".
6. **Expected failure as result**: `TryX` methods answer in the return value for failures that are normal operation — the pragmatic split the debate lands on.

## Common pitfalls and traps
<!-- bite: 2b15b4cc-4ee1-4b2e-83ac-d8b0a94f7b4e -->

1. **Catching everything and answering with null.** The failure becomes indistinguishable from a legitimate absence, and surfaces somewhere unrelated. Catch the type you mean, handle it, or let it travel.
2. **`throw ex;` out of a logging catch.** The trace now points at the handler, and the original cause is gone. Bare `throw;`, or a new exception with the old one as inner.
3. **Catching `NullReferenceException` as a strategy.** It is a bug report, not a condition: fix the null. Nullable reference types exist to make the bug visible before runtime.
## Common pitfalls and traps: continued
<!-- bite: 9b884efd-65d7-44ce-b38d-94b20852ee33 -->

The remaining traps are about what gets logged and where checks sit:

4. **Logging `ex.Message` at a boundary.** The stack trace — the diagnostic payload — is dropped. Log the exception object.
5. **Handling `OperationCanceledException` as an error.** Cancellation is expected: log it as noise at most, never as failure.
6. **Validating deep instead of guarding at the boundary.** A bad argument caught three frames down arrives without its parameter's name attached to the moment of refusal. Guard clauses fail at the gate, naming the parameter.
7. **Throwing for everyday outcomes in a hot loop.** "Not found" that happens constantly is a result, not an exception — reach for the `TryX` shape.

## Check your understanding
<!-- bite: d21e6093-c5c9-4c9f-ba01-a2b2160157bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="11290bdc" -->
   A handler logs an exception and wants the caller to deal with it next. Which rethrow keeps the evidence?

   - [ ] `throw ex;`
   - [x] `throw;` — bare, preserving the original stack trace
   - [ ] `return null;`

   <details><summary>Answer</summary>

   Bare `throw;`. `throw ex;` resets the recorded site to the handler's own line, and returning null hides the failure entirely.

   </details>

2. <!-- q: exact id="1167e44b" answer="amount" -->
   `Charge(amount)` is called with amount $-400$, guarded by `ThrowIfNegative(amount)`. Which parameter name does the thrown exception carry?

   <details><summary>Answer</summary>

   `amount` — the guard fails at the boundary naming its parameter, which Step 3's catch prints as `bad amount: amount`.

   </details>

3. <!-- q: gap id="0a0da9fe" answers="finally" -->
   Whichever way a `try` block is left — success, handled failure or rethrow — the `___` block always runs.

   <details><summary>Answer</summary>

   `finally` — it is entered because the `try` was entered. In Step 2's ladder it runs after the catch and before the `using` disposes.

   </details>

4. <!-- q: mcq id="3eb7afb7" -->
   An `HttpRequestException` with status $404$ meets `catch (...) when (ex.StatusCode == TooManyRequests)`. What happens?

   - [ ] The catch runs and retries anyway
   - [x] The filter refuses before unwinding, so the exception travels on with its original stack intact
   - [ ] The exception is swallowed by the filter

   <details><summary>Answer</summary>

   It travels on untouched. The `when` test happens before unwinding; a false verdict means this handler never took hold, and no trace was rewritten getting there.

   </details>

5. <!-- q: open id="29e028b9" -->
   Why should `NullReferenceException` never be caught as a handling strategy, when `OperationCanceledException` should be expected quietly?

   <details><summary>Answer</summary>

   Model answer: a null-reference failure means the programme's own reasoning broke — a value was used that the code believed non-null — so catching it papers over a bug and continues in an unknown state, the `except: pass` shape. Cancellation, by contrast, is a designed outcome: the token was checked, the operation stopped as asked, and `OperationCanceledException` is the normal receipt. One is evidence of a defect; the other is the mechanism working.

   </details>

6. <!-- q: exact id="f64f1d44" answer="1400" -->
   `decimal.TryParse("1400", out var price)` succeeds. What value does `price` hold?

   <details><summary>Answer</summary>

   $1400$ — the parsed value rides back in the `out` parameter while the method answers `True`: expected failure and success both in the return, no throw.

   </details>

## Check your understanding: worked problems
<!-- bite: 05273d28-5d8b-4aef-a32d-4c26fe07e716 -->

1. <!-- q: exact id="a3eafa07" answer="2" -->
   Step 2's ladder runs with a missing dish. How many lines print before `session closed`?

   <details><summary>Answer</summary>

   $2$ — `missing: Pizza` from the catch, then `menu checked` from `finally`; the dispose line is third.

   </details>

2. <!-- q: exact id="e3e2db63" answer="throw ex;" accept="throw ex" -->
   A trace shows the handler's own line as the throw site after a catch-and-rethrow. Which spelling was used? Answer `throw;` or `throw ex;`.

   <details><summary>Answer</summary>

   `throw ex;` — it resets the recorded site to the rethrow line. Bare `throw;` would have kept the original site inside the failing operation.

   </details>

3. <!-- q: exact id="c0f75ec3" answer="42" -->
   `int.TryParse` is given the text `42`. What does the `out` value hold on success?

   <details><summary>Answer</summary>

   $42$ — success answers `True` and carries the number in `out`, the shape the model asserts as $(True, 42)$ against $(False, 0)$ for `"x"`.

   </details>

4. <!-- q: open id="56d16083" -->
   A menu lookup returns `null` for a missing dish and the caller builds a bill line from it three calls later, failing far from the lookup. Predict the fix in shape, and name the two gains.

   <details><summary>Answer</summary>

   Model answer: throw a typed `DishNotFoundException` carrying the requested name as a property, caught by type at the boundary that knows the fallback. The gains: the failure is immediate and located — the trace and the `DishName` say what was missing — and the handler decides the meaning (fallback dish, message to the customer) instead of every caller re-deriving it from a null.

   </details>

## Practice — independent task
<!-- bite: fcbdac34-201d-4e81-a6e9-00a5f87d4757 -->

1. On `menu/`, run Step 2's ladder with `Pizza` and with a dish that exists, and confirm the four-line handled order against the two-line success order — `finally` and dispose printing either way.
2. Add a `when` filter to Step 1's catch so `DishNotFoundException` is only handled for the name `Pizza`, then ask for `Burger` and watch it pass through to an outer handler you add.

**Done when** `menu/` should print the handled ladder `missing: Pizza`, `menu checked`, `session closed`, `after session`, the success path without the first line, the guard's `bad amount: amount`, and you can point at the exact rung where `finally` and `Dispose` each run.

## Your project so far
<!-- bite: 29e9b115-4069-401a-81d1-9c3924103a91 -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ, generics, events, report, slices, and the error ladder
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
├── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
├── MenuReport.cs        ← concurrent fetches assembled with Task.WhenAll
├── BillBuffer.cs        ← Sum over a Span view, no copied sub-bills
└── MenuErrors.cs        ← DishNotFoundException, MenuSession, and the throwing lookup
```

$8$ files. The menu now fails loudly and by type: missing dishes throw named errors, guards refuse bad amounts at the gate, and cleanup runs on the ladder whatever happens. The last shape left unexamined is deciding between cases — which branch when the order's state, the customer's tier and the total all vary at once.

## Tradeoffs, limits and extensions
<!-- bite: f8f73c21-c8d2-47dd-bde6-065209167859 -->

Exceptions trade a hidden control path for loud, typed failure: the happy path reads clean, and in exchange the trace is the only map of how the failure travelled, a careless rethrow rewrites that map, and frequent throws cost more than a returned flag — hence `TryX` for everyday outcomes. Catching broadly is right at boundaries and wrong everywhere else, filters soften that line by testing before unwinding, and custom types buy structured decisions at the price of a hierarchy to maintain. The behaviour modelled here — ladder order, site preservation shape, filter and guard verdicts — is queued for the first real SDK run in "About this lesson".

## Before moving on
<!-- bite: 61cee0e2-0714-4a97-bc7f-6f7c6dd41cf7 -->

`menu/` throws typed errors for missing dishes, guards its amounts at the gate, parses expected failures as results, and disposes in a guaranteed order. What remains is the everyday counterpart of failure: choosing between cases constantly — order placed, preparing, ready; VIP or not; total over the line or under it — without a thicket of nested `if`s. Pattern matching over the order states is next.

**Next:** [[languages/07-csharp/10-pattern-matching-and-modern-csharp|10 — Pattern Matching and Modern C#]]. Switch expressions over order states, property and relational patterns, and the syntax — required members, collection expressions, primary constructors — that removed the ceremony.

## Related
<!-- bite: e663a1ac-938e-4d5e-8003-00687d118e45 -->

- [[languages/07-csharp/07-async-await-and-tasks|async and tasks]] — exceptions across await
- [[languages/06-python/09-errors-and-exceptions|Python's version]] · [[languages/02-go/05-errors|Go's]]
- [[programming-fundamentals/10-errors-and-debugging|errors and debugging]]

## About this lesson
<!-- bite: ddefc07f-ec23-4594-ad01-ccecb1fd2411 -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so the hierarchy, `throw;`/`throw ex;` sites, filters, guards and the `MenuErrors` ladder above are what those programmes should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (ladder order: enter using, throw, catch `DishNotFoundException`, finally, dispose, continue; original site kept against rethrow site substituted; filter matches $429$ and refuses $404$; guard raises `ArgumentOutOfRangeException`; `TryParse` shape $(True, 42)$ against $(False, 0)$) — asserted there before drawing, not observed .NET behaviour. The "throw costs microseconds" line from the source is kept as a qualitative argument, not a measured figure, and stack-trace contents are stated as the language rule, labelled as not run. A LIVE-style queue entry for this subject puts the finally/dispose order and the preserved-site rethrow first among this lesson's risks on the first real SDK run.
- **Level:** Intermediate. Part of [[languages/07-csharp/index|C#]]: exceptions, the ones you should never catch, and the result-type debate. `[reference]` — from the .NET documentation, Aug 2026; no C# projects in this vault.
- **Sources:** the .NET documentation (reference, Aug 2026).
