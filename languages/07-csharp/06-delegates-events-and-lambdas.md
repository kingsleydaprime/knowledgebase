---
id: b72f3e66-1b2e-4f9c-9518-0363bd6c31cd
---

# Delegates, Events and Lambdas

**A delegate is a type-safe variable that holds a function, a lambda is a short function written on the spot, and an event is how one object tells others that something happened — clicking a button and having code respond is the everyday shape.**

## Before you start
<!-- bite: f842ae4a-1615-4f56-a2a0-29b138763a58 -->

You should have `menu/` from [[languages/07-csharp/05-generics-and-constraints|05 — Generics and Constraints]]: the dish records, generic `Max`/`Sum`/`Swap` in `Helpers.cs`, and the lambdas inside the LINQ pipelines, still unexamined.

After this lesson you will be able to:

1. Name the delegate type a lambda becomes — `Func`, `Action`, `Predicate` — and say what each returns.
2. Trace a multicast invocation in subscription order, and say what an exception in the middle handler does to the rest.
3. Predict what a capturing lambda prints, for a shared loop variable and for a copied local.
4. Subscribe to, raise and unsubscribe from an event on `menu/`, and explain why a forgotten unsubscribe leaks.

The pipelines in [[languages/07-csharp/04-collections-and-linq|lesson 04]] were written in lambdas; this lesson opens those lambdas up.

## What delegates, events and lambdas are
<!-- bite: 2182d849-e9c0-42b5-b704-f37596b5d3bc -->

Remember a lambda like `o => o.Status == Paid` sitting inside a `Where` in [[languages/07-csharp/04-collections-and-linq|lesson 04]], borrowed without anyone asking what type it had? A lambda on its own is just a short spelling. Given a delegate type to land in, it becomes a function value the programme can store, pass and call later — and an event is the restricted form of that storage, where the owner alone may raise the shout and everyone else may only add or remove their ears. That is the whole lesson: function values, what they capture, and how the event form keeps control of who may shout.

## Think of it like this
<!-- bite: 6fa48cfc-cdb4-4a3f-93db-fa094988d654 -->

Think of a kitchen bell for ready orders. The cook who judges an order ready rings the bell — that ringing is the event being raised. The screen at the pass and the printer in the kitchen each have ears on the bell: they subscribed, so each one responds the moment it rings, in the order they signed up. A delegate is the list of ears itself, kept somewhere; a lambda is one ear's quick written note of what to do on hearing the ring, written on the spot instead of taught in advance.

**Where the analogy stops working.** A real bell shouts at everyone at once and cannot be stopped mid-ring. A multicast delegate calls its handlers one after another, in order, and if the kitchen handler throws, the ledger handler's turn never comes. And a bell cannot hold a listener prisoner: a forgotten unsubscribe leaves the event holding a strong reference to a subscriber that should have been free to go. The picture carries who shouts and who listens; order, stopping and holding are the edges below.

## Where we stopped
<!-- bite: e183a522-3e9d-4999-a541-f8dac6b37266 -->

`menu/` answers questions with pipelines full of lambdas, and [[languages/07-csharp/05-generics-and-constraints|lesson 05]]'s helpers take comparable values but never behaviour. Nothing in `menu/` yet reacts to anything: an order becoming ready would have to be polled, or every part of the programme would have to be told by hand. This lesson gives `menu/` its first reactive part — an order desk that raises an event when an order is ready — and the delegate machinery under every lambda it already uses.

## Terms used in this lesson
<!-- bite: 04f58255-2ee3-4e75-afb8-fdac77bf8725 -->

1. **Delegate**: A type-safe variable that holds a function. Declaring `Func<int, int>` defines a type whose values are one-argument functions from `int` to `int`; assigning a lambda or a method name fills it.
2. **Lambda**: A short anonymous function written where it is used — `x => x * 2`. It has no name of its own; the delegate type it lands in decides what it can be called as.
3. **`Func<T, TResult>`**: The built-in delegate for a function that returns a value. The last type argument is the return type: `Func<int, int, int>` takes two ints and returns an int.
4. **`Action<T>`**: The built-in delegate for a function that returns nothing, like the logger in `s => Console.WriteLine(s)`. `Predicate<T>` is the returning-`bool` cousin `Where` asks for.

## Terms used in this lesson: capture and notification
<!-- bite: d7e470f5-84d7-4c44-a104-c86fa4fa963f -->

5. **Closure**: A lambda that uses a variable from its surroundings. The compiler generates a holding object for the captured variables and the lambda runs against it, so the variable stays reachable as long as the lambda does.
6. **Capture**: What a closure does to a variable — it keeps the variable itself, not a copy of its value at the moment the lambda was written. Change the variable later and the lambda sees the change.
7. **Multicast delegate**: A delegate value holding an invocation list of several functions. Adding with `+=` appends to the list; invoking runs the list in the order it was built.
8. **Event**: A delegate field with restricted access, declared with the `event` keyword. Subscribers may add and remove handlers with `+=` and `-=`; only the declaring type may raise it.

## Delegates
<!-- bite: 4348f1a8-140c-4cbf-92ab-040fda11c944 -->

**A delegate is a type-safe function pointer.** Declaring one defines a *type*:

```csharp
public delegate int Transform(int x);

Transform t = x => x * 2;
t(5);                                  // 10
```

**In practice you almost never declare your own** — the built-in generic ones cover it:

```csharp
Func<int, int>         square = x => x * x;        // takes int, returns int
Func<int, int, int>    add    = (a, b) => a + b;   // last parameter is the return
Action<string>         log    = s => Console.WriteLine(s);   // returns void
Predicate<int>         isEven = n => n % 2 == 0;   // returns bool
```

**`Func` returns; `Action` doesn't.** That's the whole convention, and it's why `Where` takes a `Func<T, bool>` and `ForEach` takes an `Action<T>` → [[languages/07-csharp/04-collections-and-linq|LINQ]].

## Multicast invocation: order, then stop on a throw
<!-- bite: 48a944d8-9d58-4183-8b31-555ae760615e -->

A delegate variable built with `+=` holds a list, and invoking it walks the list front to back. The return value, if the delegate type has one, comes from the last handler to run — everyone else's return is discarded. That is the stated rule, and it is also the trap: nothing stops the walk except an exception.

```csharp
Action<string> shout = null!;
shout += s => Console.WriteLine("screen: " + s);
shout += s => Console.WriteLine("kitchen: " + s);
shout("order 1 ready");
```

The programme should print `screen: order 1 ready` then `kitchen: order 1 ready` — subscription order, not alphabetical order and not completion order, because the calls are synchronous and sequential. If the kitchen handler throws, the invocation stops there: later handlers never run, and the exception leaves the `shout(...)` line. There is no per-handler catching built into multicast invocation.

## Lambdas and closures
<!-- bite: 2aee5eba-0871-440c-bef6-139bf36441ab -->

```csharp
int factor = 3;
Func<int, int> scale = x => x * factor;    // captures `factor`
```

**A lambda that captures a variable becomes a closure** — the compiler generates a class holding the captured variables, and the lambda becomes a method on it.

**Capture allocates.** A capturing lambda creates a heap object. A **non-capturing** lambda is cached and allocates nothing. In a hot loop this is the difference between zero allocation and one per iteration. That cost shape is stated here as the compiler's transform, not measured: [[languages/07-csharp/08-memory-gc-and-spans|lesson 08]] returns to what allocation does to a busy loop.

## Closures capture the variable, not the value
<!-- bite: 89182e65-b562-4ba8-bf0f-74c247886651 -->

**Closures capture the variable, not the value** — the same trap as every other language:

```csharp
var actions = new List<Action>();
for (int i = 0; i < 3; i++)
    actions.Add(() => Console.WriteLine(i));
// all three actions read the one shared i, which by call time is 3
```

**C# 5 changed `foreach` to declare a fresh variable per iteration**, which fixed the commonest form. **A classic `for` loop still shares one `i`.** Copy into a local if you capture it → [[languages/06-python/04-functions-and-scope|the same trap in Python]].

## Step 1: a capturing lambda reads the live variable
<!-- bite: c0ecbb04-a005-4b57-943e-d4c93ae03771 -->

Spend the capture on the menu prices. In `Program.cs`:

```csharp
decimal factor = 3m;
Func<decimal, decimal> scale = price => price * factor;
Console.WriteLine(scale(2500m));
Console.WriteLine(scale(1400m));
factor = 2m;
Console.WriteLine(scale(900m));
```

**Done when** the programme should print $7500$, then $4200$, then $1800$ — the third line is the proof: the lambda was written while `factor` was $3$, yet it multiplied by the later $2$, because it captured the variable, not the value it held at write time.

## Events
<!-- bite: 3be428df-572f-4324-941f-5b1f3c4fffdf -->

**A delegate field with restrictions**, and the restrictions are the point:

```csharp
public class Downloader
{
    public event EventHandler<ProgressEventArgs>? Progress;

    protected virtual void OnProgress(int percent)
        => Progress?.Invoke(this, new ProgressEventArgs(percent));
}
```

Underneath, the compiler generates a private delegate field to hold that invocation list — subscribers never see it directly. **What `event` buys over a public delegate field:** subscribers can only `+=` and `-=`. They **cannot** invoke it, and they cannot overwrite the whole list with `=`. Only the declaring type can raise it.

## Events: raising it safely
<!-- bite: 936f793f-149b-4bd9-86ce-5c7b23046bf2 -->

Raising is the owner's side of the bargain, and it has its own two details:

**Details that matter:**

- **`?.Invoke`** — a null delegate means no subscribers, and invoking null throws. **Always null-check**
- **Multicast**: a delegate holds an invocation list. **If one handler throws, later handlers never run**

## A subscription is a strong reference
<!-- bite: cac7187a-d151-4806-a835-575b182ae4f0 -->

**Events are a memory-leak source.** A subscription is a **strong reference from publisher to subscriber**. A long-lived publisher keeps short-lived subscribers alive forever. **Always unsubscribe** — this is the single most common managed memory leak in .NET and Unity → [[frontend/interview/02-javascript-and-typescript|the same leak in JS]].

The mechanism is the hidden field from the last bite: the publisher's invocation list holds the subscriber's handler, and handlers usually point back at their object, so the publisher roots the subscriber. Unsubscribing with `-=` the same delegate value removes it from the list and drops that root. An anonymous lambda subscribed inline cannot be unsubscribed afterwards — no variable holds its delegate value — which is why the menu step below names its handlers first.

**The Unity note:** `OnEnable`/`OnDisable` exist largely for this — subscribe in one, unsubscribe in the other, or your pooled objects leak → [[game-development/engines/unity/index|Unity]].

## Step 2: the order desk raises order-ready on `menu/`
<!-- bite: 53a42d83-e0e9-4404-a3ee-3b22f53b7ae0 -->

Create `OrderDesk.cs` in `menu/` — the desk, the order it announces, and the states an order passes through:

```csharp
public enum OrderStatus { Placed, Preparing, Ready, Delivered, Cancelled }
public record Order(int Id, string DishName, decimal Total, OrderStatus Status);

public class OrderDesk
{
    public event EventHandler<Order>? OrderReady;

    public void MarkReady(Order order)
        => OrderReady?.Invoke(this, order with { Status = OrderStatus.Ready });
}
```

## Step 2 continued: subscribe, raise, unsubscribe
<!-- bite: 03d4f0f0-67d3-4820-88ce-5106e510036c -->

Now spend the desk from `Program.cs` — subscribe two named handlers, raise twice, unsubscribe one between the raises:

```csharp
var desk = new OrderDesk();
EventHandler<Order> screen = (_, o) => Console.WriteLine($"screen: order {o.Id} ready");
EventHandler<Order> kitchen = (_, o) => Console.WriteLine($"kitchen: order {o.Id} ready");
desk.OrderReady += screen;
desk.OrderReady += kitchen;
desk.MarkReady(new Order(1, "Jollof rice", 2500m, OrderStatus.Preparing));
desk.OrderReady -= kitchen;
desk.MarkReady(new Order(2, "Beans and plantain", 1400m, OrderStatus.Preparing));
```

**Done when** the programme should print `screen: order 1 ready`, `kitchen: order 1 ready`, then `screen: order 2 ready` alone — subscription order first, the unsubscribed handler gone, and the desk the only raiser throughout.

## Seeing the multicast list run
<!-- bite: febcce03-d229-41f9-aac9-2f5f234cbdb9 -->

Step 2's trace with a third ear, and the throw that stops it. The model in `scripts/diagrams/csharp_course.py` asserts the order before drawing: subscribers join as screen, kitchen, ledger; the invocation runs in exactly that order; when the kitchen handler throws, the trace stops at kitchen and the ledger handler never runs.

![Multicast delegates invoke their list in subscription order and stop when a handler throws: screen then kitchen then ledger run in that order, and if kitchen throws the ledger handler never runs](images/cs-delegate-multicast.svg)

## The observer pattern, three ways
<!-- bite: 73a0fefb-ca6c-4a7e-b9a7-046b640bdca8 -->

C# gives you three, and they're for different scales:

| | Use for |
|---|---|
| **`event`** | Classic in-process notification, few subscribers |
| **`IObservable<T>` / Rx** | Streams of events, composition, backpressure |
| **`IAsyncEnumerable<T>`** | **Asynchronous sequences** — often the simplest modern answer |

```csharp
await foreach (var line in ReadLinesAsync(path))   // IAsyncEnumerable
    Process(line);
```

**`IAsyncEnumerable` (C# 8) replaced a lot of Rx** for the common "stream of things arriving over time" case, and it composes with `async`/`await` naturally. The async half of that sentence is the next lesson's ground, so it stays a labelled pointer here rather than a taught mechanism.

## Expression trees — the LINQ magic
<!-- bite: 969a44b8-f22d-4492-bb34-d5379375d69e -->

```csharp
Func<int, bool>            f = x => x > 5;   // compiled delegate
Expression<Func<int,bool>> e = x => x > 5;   // a DATA STRUCTURE describing the code
```

**The second is an object graph you can inspect and translate.** That's how Entity Framework turns a C# lambda into SQL — it walks the expression tree rather than executing it → [[languages/07-csharp/04-collections-and-linq|IQueryable]].

**This is genuinely unusual.** Most languages let you pass functions; C# lets you pass the *structure* of a function to something that reinterprets it. It's also why not every C# expression translates — the provider must understand each node.

## Worked example 1: the invocation list, walked in order
<!-- bite: a7262789-b5d9-4b36-8142-f601bf82e103 -->

Three handlers subscribe to one `Action<string>` event-shaped delegate, in this order: screen, kitchen, ledger. Then the delegate is invoked with `"order 1 ready"`, and separately invoked again after the kitchen handler is taught to throw. Predict each trace before reading it:

1. **Subscribe.** List built: screen appended, then kitchen, then ledger. Nothing has run — subscribing is not invoking.
2. **Invoke, no throw.** Screen runs and prints. Kitchen runs and prints. Ledger runs and prints. Trace: screen, kitchen, ledger — the list order, start to finish.
3. **Invoke, kitchen throws.** Screen runs. Kitchen runs and throws. The walk stops at the throw: ledger's turn never comes, and the exception propagates out of the invocation line to whoever raised it.
4. **Unsubscribe kitchen, invoke again.** List now: screen, ledger. Both run, in that relative order.

**Answer:** in order, stop-on-throw, then the shorter list in its surviving order — multicast is a queue of calls, not a broadcast.

## Worked example 2: the shared loop variable, traced
<!-- bite: 03b8aec7-f305-4c70-861b-d5793c323f80 -->

The `for` loop from the capture bite, run to the end before any action is called. One variable, three actions:

1. **Iteration $i = 0$.** An action capturing $i$ is stored. Nothing prints yet.
2. **Iteration $i = 1$.** A second action capturing the same $i$ is stored.
3. **Iteration $i = 2$.** A third action capturing $i$ is stored.
4. **Loop ends.** $i$ increments to $3$ and the condition $3 < 3$ fails. The shared variable now holds $3$.
5. **Call the three actions.** Each reads the variable as it stands: $3$, then $3$, then $3$.

**Answer:** $3, 3, 3$ — contrast the copied-local version, model-asserted beside it: $0, 1, 2$, one frozen local per iteration. The `foreach` form since C# 5 behaves like the copied version; the `for` form does not.

## Worked example 3: the leak, counted as references
<!-- bite: f0b3966f-92f6-4f51-bcba-a6597d20151f -->

A short-lived screen object subscribes to a long-lived desk, then the programme drops its own reference to the screen. What still points at the screen?

1. **Subscribe.** Desk's hidden invocation list holds the screen's handler: one strong reference, desk → screen.
2. **Programme drops its variable.** That was one reference. The desk's is still there, so the screen object is still reachable — the collector cannot take it, however finished the programme is with it.
3. **Unsubscribe.** The handler leaves the desk's list. The last strong reference drops, and the screen becomes collectable.

**Answer:** subscribed means rooted; unsubscribed means free. The count that matters is references held by the publisher, and it only falls when `-=` runs with the same delegate value.

## The C# in this lesson
<!-- bite: cfad9e6a-64fa-442e-9a3c-51e265e761c6 -->

1. **Delegate types as contracts**: `Func` returns and `Action` doesn't, `Predicate<T>` returns `bool` — the type named at the declaration decides what the lambda may be called as, which is why `Where` and `ForEach` ask for different ones.
2. **Multicast invocation list**: `+=` appends, invocation walks in order, an exception stops the walk, and a return value survives only from the last handler.
3. **Closure generation**: capturing turns the lambda into a method on a generated class holding the captured variables; non-capturing lambdas are cached and capture nothing.
4. **Capture by variable**: the `for`-loop trap and Step 1's live `factor` are one rule — the variable, never a snapshot of its value.
5. **Event restriction over a hidden field**: the compiler-generated private delegate field is reachable only through `+=`, `-=` and the declaring type's own raise, with `?.Invoke` for the no-subscribers case.
6. **Expression trees as inspectable functions**: the same lambda spelling stored as `Expression<Func<...>>` is data for a provider to translate, not code to run.

## Common pitfalls and traps
<!-- bite: 619249fb-427b-4285-9ec7-2f8945d5d759 -->

1. **Assuming handlers run in parallel or in subscription-independent order.** Multicast invocation is sequential, in list order, and stops at the first throw. If later handlers matter, they must survive an earlier handler's exception by the raiser's own catching — or not be on the same invocation.
2. **Capturing the `for` loop variable.** All closures share the one `i` and read its final value $3$. Copy into a fresh local per iteration, or use `foreach`, whose variable is fresh per iteration since C# 5.
3. **Subscribing an anonymous lambda and expecting to unsubscribe.** No variable holds the delegate value, so `-=` has nothing to name. Name the handler first, subscribe the name, unsubscribe the name.
## Common pitfalls and traps: continued
<!-- bite: aa64d0e3-6b00-4bad-9ceb-aa7e90045752 -->

The remaining traps are about references, wrappers and overwriting:

4. **Forgetting to unsubscribe from a long-lived publisher.** The hidden invocation list roots the subscriber: the classic managed leak. Subscribe and unsubscribe as a pair, in the same two lifecycle places.
5. **Invoking an event without a null check.** No subscribers means a null delegate field, and invoking null throws. `?.Invoke` is the guard, every time.
6. **Overwriting an event with `=`.** Subscribers get `+=` and `-=` only — that restriction is the point of the keyword. A public delegate field would let anyone replace the whole list, or invoke it.

## Check your understanding
<!-- bite: 2f2b4351-245e-48fc-9285-d4ebcdde6763 -->

Try each one before you open the answer.

1. <!-- q: mcq id="86e209e6" -->
   `Where` takes a `Func<T, bool>` and `ForEach` takes an `Action<T>`. What does the `Func`/`Action` split decide?

   - [ ] `Func` is faster than `Action`
   - [x] `Func` returns a value and `Action` returns nothing — the last type argument of a `Func` is its return
   - [ ] `Action` can only be used for events

   <details><summary>Answer</summary>

   The return. `Func<T, TResult>` carries its result in the last type argument; `Action<T>` is the void-returning delegate. The names say which question each answers.

   </details>

2. <!-- q: exact id="24f9eeff" answer="3" -->
   A `for` loop adds three actions capturing its loop variable $i$, none called inside the loop. The loop ends with $i$ at $3$. What does the first stored action print when called afterwards?

   <details><summary>Answer</summary>

   $3$ — closures capture the variable, and the shared $i$ stands at $3$ when the actions finally run. All three print $3$.

   </details>

3. <!-- q: gap id="7fe15aeb" answers="+=|plus-equals" -->
   A subscriber adds a handler to an event with `___`, and can remove exactly that handler later with `-=` using the same delegate value.

   <details><summary>Answer</summary>

   `+=` — subscribing appends to the hidden invocation list. Only the declaring type may raise it; subscribers get `+=` and `-=` and nothing else.

   </details>

4. <!-- q: mcq id="b5013f91" -->
   Three multicast handlers run in order on an invocation. The second one throws. What happens to the third?

   - [ ] It runs anyway — multicast isolates handlers
   - [x] It never runs — the exception stops the walk and leaves the invocation
   - [ ] The first handler runs again to compensate

   <details><summary>Answer</summary>

   It never runs. Multicast invocation is a sequential walk of the list; a throw ends the walk at that handler and propagates out of the invoking line.

   </details>

5. <!-- q: open id="aa9ecba6" -->
   Why is `event` worth its keyword over a public delegate field of the same type?

   <details><summary>Answer</summary>

   Model answer: a public field lets any outsider invoke the whole list, overwrite it with `=`, or read who is subscribed — the publisher loses control of its own notification. The `event` keyword keeps the generated delegate field private and exposes only `+=` and `-=` to subscribers, reserving raising to the declaring type. Push instead of poll survives; control of the shout stays with the shouter.

   </details>

6. <!-- q: exact id="5e155e77" answer="1800" -->
   `factor` is $3$ when `scale = price => price * factor` is written, then set to $2$, then `scale(900m)` is called. What should it return?

   <details><summary>Answer</summary>

   $900 \times 2 = 1800$ — the closure captured the variable, so it reads the live $2$. Step 1's third line, on its own.

   </details>

## Check your understanding: worked problems
<!-- bite: 16f72d86-7310-4d06-854f-749c05987e0d -->

1. <!-- q: exact id="3ee3dd1a" answer="1000" -->
   A capturing lambda multiplies by `factor`, and `factor` is $5$ when `scale(200m)` is called. $200 \times 5$ gives what?

   <details><summary>Answer</summary>

   $200 \times 5 = 1000$ — one multiplication, the captured variable read as it stands.

   </details>

2. <!-- q: exact id="2a7ca9fa" answer="4" -->
   A `for` loop over $i = 0$ to $i < 4$ stores four actions capturing $i$; all are called after the loop. How many of them print $4$?

   <details><summary>Answer</summary>

   $4$ — every action shares the one $i$, which ends at $4$; the fourth action prints $4$ alongside the other three.

   </details>

3. <!-- q: exact id="1a912887" answer="2" -->
   Handlers subscribe in the order screen, kitchen, ledger to one invocation list, and kitchen then unsubscribes. How many handlers run on the next invocation?

   <details><summary>Answer</summary>

   $3 - 1 = 2$ — screen and ledger remain, in their surviving relative order.

   </details>

4. <!-- q: open id="bd4bbc49" -->
   A handler subscribed as an anonymous lambda to a long-lived desk can never be removed, however long the programme runs. Predict the consequence, and name the two-line fix in shape.

   <details><summary>Answer</summary>

   Model answer: the desk's hidden list holds the anonymous delegate forever, so whatever that lambda captured — often the finished subscriber object itself — stays rooted and uncollectable: a leak that grows with every subscription. The fix is to name the handler in a variable first, subscribe that variable, and later unsubscribe the same variable with `-=`, dropping the publisher's reference.

   </details>

## Practice — independent task
<!-- bite: 1b2aaa3a-806f-4264-af6c-3dee3ebed193 -->

1. On `menu/`, add a third named handler (`ledger`) to the order-ready subscription, raise once, and confirm the three print in subscription order; then unsubscribe `kitchen`, raise again, and confirm the surviving order. Make `kitchen` throw on a third raise and record where the trace stops.
2. Rewrite Step 1's loop trap both ways on scratch code — shared `for` variable, then copied local — and call the stored actions after each loop ends.

**Done when** `menu/` should print the three handlers in order, the two-handler order after the unsubscribe, a trace that stops dead at the throwing handler, and the capture pair $3, 3, 3$ against $0, 1, 2$ — and you can point at `OrderDesk`'s hidden field, name who may raise it, and say which reference an unsubscribe drops.

## Your project so far
<!-- bite: 98c0dea6-1953-4a72-ba4a-c27537df930a -->

```text
menu/
├── menu.csproj          ← LTS target; Nullable and ImplicitUsings on
├── Program.cs           ← menu, LINQ questions, generic helpers, capture and order-ready calls
├── Dish.cs              ← record Dish and readonly record struct Serving
├── Helpers.cs           ← Max<T>, Sum<T> and Swap<T>, constrained and reused
└── OrderDesk.cs         ← OrderStatus, Order, and the desk raising OrderReady
```

$5$ files. The menu now reacts: the desk shouts order-ready and named handlers answer in order, closures read live variables, and every lambda in the older pipelines has a type you can name. The next wait in the programme — something finishing *later*, without holding a thread — is where delegates give way to tasks.

## Tradeoffs, limits and extensions
<!-- bite: 77cbc81d-b2f4-4f37-8f16-86eeae398bb7 -->

Delegates trade a little indirection for passable behaviour: every lambda needs a named delegate type to land in, multicast hides its sequential stop-on-throw walk behind a single call shape, and events trade the publisher's control for a strong-reference leash on every subscriber that must be deliberately released. Closures trade allocation for reach — a capturing lambda builds its holding object, a non-capturing one is cached — and capture the variable faithfully, surprises included. The behaviour modelled here — invocation order, the final-$3$ capture, live-factor reads — is queued for the first real SDK run in "About this lesson".

## Before moving on
<!-- bite: 64a965c2-b9bd-4ab5-82e5-489d63db8773 -->

`menu/` carries named handlers answering an order-ready event in order, closures traced to the variable they hold, and the unsubscribe habit that keeps subscribers collectable. Everything so far has happened now, on the calling thread: a handler that waits on something slow would hold that thread the whole wait. Waiting without holding the thread — and what the compiler does to a method that awaits — is next.

**Next:** [[languages/07-csharp/07-async-await-and-tasks|07 — Async, Await and Tasks]]. The state machine behind `await`, sequential against concurrent waits, `ConfigureAwait`, cancellation, and when `ValueTask` earns its restrictions.

## Related
<!-- bite: bd00886c-2486-4ffe-86d7-1431e46debfb -->

- [[languages/07-csharp/04-collections-and-linq|collections and LINQ]] — built on all of this
- [[languages/07-csharp/07-async-await-and-tasks|async and tasks]]
- [[programming-fundamentals/14-programming-paradigms|paradigms]] — functions as values

## About this lesson
<!-- bite: 251fc7d8-31f6-4c19-9258-9aa4048581be -->

- **Not run yet:** no .NET SDK exists on the authoring machine (`which dotnet` found nothing; `dotnet --version` answered "command not found"; `~/.dotnet/sdk/*/dotnet`, `/usr/share/dotnet/dotnet` and `/opt/dotnet/dotnet` do not exist; nothing was installed), so the delegate types, multicast order, closure traces, capture-allocation shape and the `OrderDesk` event above are what those programmes should do when compiled, modelled in `scripts/diagrams/csharp_course.py` (invocation screen, kitchen, ledger in order; kitchen throwing stops ledger; shared capture $3, 3, 3$ against frozen $0, 1, 2$; scale $2500 \times 3 = 7500$, $1400 \times 3 = 4200$, then $900 \times 2 = 1800$ after the live reassignment) — asserted there before drawing, not observed .NET behaviour. The closure-allocation and compiler-generated-field shapes are labelled reference transforms, following the original text. A LIVE-style queue entry for this subject puts the exception short-circuit and the final-$i$ capture first among this lesson's risks on the first real SDK run.
- **Level:** Intermediate. Part of [[languages/07-csharp/index|C#]]: functions as values — the machinery under LINQ, callbacks, and every event-driven API in .NET. `[reference]` — from the C# language reference, Aug 2026; no C# projects in this vault.
- **Sources:** the C# language reference (reference, Aug 2026).
