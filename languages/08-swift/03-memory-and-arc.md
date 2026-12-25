---
id: dbdd715f-a539-4998-9c64-ca69483d9a87
---

# Memory and ARC

**ARC — automatic reference counting — is how Swift frees a class object the moment nobody strong refers to it any more, deterministically, with no garbage collector.**

## Before you start
<!-- bite: cb76fe60-b0e3-4eb1-833e-9558afc5e302 -->

You should already be able to trace the Point copy and the Node share from [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]], and say which of the two kinds of type is reference-counted at all.

After this lesson you will be able to:

1. Trace one object's strong count through creation, copying and dropping, and say where `deinit` runs.
2. Trace a strong cycle's counts and show why neither object ever reaches zero.
3. Choose `strong`, `weak` or `unowned` for a back-reference, and say what each one costs when you are wrong.
4. Say when `[weak self]` is required in a closure, and when adding it is only noise.

Every count here is modelled in Python beside the rule it illustrates — the retain traces are labelled modelled, and the Swift snippets are written-not-run (see "About this lesson").

## What ARC is
<!-- bite: 328a61a5-fc5b-45a5-8a8e-72d9236936fa -->

But who decides when a shared object may die, and when exactly does it happen? **Automatic Reference Counting.** Every class instance has a count of strong references to it. When the count hits zero, it's deallocated **immediately**.

```swift
var a = Node()      // count 1
var b = a           // count 2
a = nil             // count 1
b = nil             // count 0 → deinit runs RIGHT HERE
```

**The compiler inserts the retain/release calls**, so it's automatic — but it isn't a garbage collector.

## Think of it like this
<!-- bite: ea0ec80b-6690-40a7-9ee2-7e481e0c7dcc -->

Think of every strong reference as a hand holding a balloon. One hand holds it, the count is $1$ and the balloon stays. A second hand grabs it, the count is $2$. Hands letting go one by one bring it down — and the moment the last hand lets go, the balloon is gone at once, `deinit` and all. A weak reference is a hand that hovers beside the balloon without gripping: it can see it, but it never keeps it in the air.

**Where the analogy stops working.** Balloons need no keeper once dropped, but two balloons each holding the other by strong hands hang forever with nobody holding either — that is the cycle, and hands alone cannot rescue it. Only one side letting go weakly breaks the grip. And structs have no balloons at all: they are copies of the shape, counted nowhere.

## Where we stopped
<!-- bite: ad464da2-bdf7-44ca-a031-df69e808d395 -->

The Point and Node snippets from [[languages/08-swift/02-values-references-and-optionals|lesson 02]] are the thread so far, reached by name; this lesson reuses the Node name for its count trace and adds the Person and Apartment snippets and the ViewController closure fragment. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet that leans on a service or a view controller defined elsewhere is labelled a fragment. Outputs and counts are what each snippet should do, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: e5b70f88-f2fb-4b09-abcf-0e49f904db53 -->

1. **Strong reference**: A reference that adds $1$ to the object's count and keeps it alive. The default for class references.
2. **Retain and release**: The counting operations the compiler inserts whenever a strong reference appears or disappears. They are why the counting is automatic.
3. **`deinit`**: The work that runs when an object's count reaches $0$, at that predictable moment. Releasing a file handle or a socket there actually works because the moment is known.
4. **Retain cycle**: Two objects each holding the other strongly, so neither count ever reaches $0$. Nothing crashes and nothing warns — memory simply grows.

## Terms used in this lesson: the weak side
<!-- bite: fad7e11b-d777-42d7-9293-e747291dca49 -->

5. **`weak` reference**: A reference that adds $0$ to the count. It must be optional, and it becomes `nil` automatically when the object is deallocated.
6. **`unowned` reference**: A non-optional reference that adds $0$ and crashes if touched after deallocation. Reserved for lifetimes that genuinely guarantee the object outlives you.
7. **Capture list**: The bracketed list at a closure's head, as in `[weak self]`, naming how each captured value is held. It is where a stored closure's grip on `self` is loosened.
8. **Leak**: Memory held forever by objects nobody can reach but nobody freed either. In ARC the usual cause is a cycle; in a cache it can be an eviction policy that never runs.

## What ARC is: against a garbage collector
<!-- bite: 0284bf73-190f-453e-bc5a-3e9f8895c104 -->

| | ARC | GC (Java, Go, Kotlin) |
|---|---|---|
| When freed | **Immediately** at zero | Eventually, when the collector runs |
| Pauses | **None** | Pause or background cost |
| Cycles | **Leaked — your problem** | Collected automatically |
| Overhead | Counting on every ref change | Periodic scanning |

That is $4$ rows of trade. **Deterministic deallocation is the win** — `deinit` runs at a predictable moment, so releasing a file handle or a socket in it actually works. **Reference cycles are the price.**

**Note that structs aren't reference counted at all** — they're copied, and their memory is stack-allocated or inline. **Which is another argument for preferring structs** → [[languages/08-swift/02-values-references-and-optionals|value types]].

## Step 1: trace the count to zero
<!-- bite: 2c8fe146-f3e5-4160-9239-f76e8e2f0682 -->

Write the count snippet as a whole programme and predict the count after every line before running:

```swift
class Node {
    deinit { print("deinit") }
}

var a: Node? = Node()
var b = a
a = nil
b = nil
```

**Done when** your prediction reads $1$, then $2$, then $1$, then $0$ with `deinit` printed at the last drop — modelled here as a counter, so the run on your machine either prints `deinit` exactly at that last line or it does not. The moment is the stated ARC rule, not an observation claimed from this machine.

## Reference cycles — the one real hazard
<!-- bite: afd363ca-b3b4-4643-ac1c-c578d67c8859 -->

Two objects holding strong references to each other never reach zero:

```swift
class Person { var apartment: Apartment? }
class Apartment { var tenant: Person? }

let p = Person()
let a = Apartment()
p.apartment = a
a.tenant = p          // ← cycle. Neither is EVER deallocated
```

**Nothing crashes. Nothing warns you. Memory just grows.** This is the bug ARC doesn't solve, and it's why iOS apps leak.

Trace it in the model: each object sits at count $1$ from the other's strong reference, the outside names drop away, and both counts stay at $1$ — never $0$, so `deinit` never runs for either. That stuck-at-one trace is counted in `scripts/diagrams/swift_course.py`, labelled modelled.

## `weak` and `unowned`
<!-- bite: 92c8909e-34ae-4418-8c2b-872bb448d747 -->

```swift
class Apartment {
    weak var tenant: Person?      // does NOT increase the count
}
```

| | Behaviour | Use when |
|---|---|---|
| `strong` (default) | Keeps it alive | Ownership |
| **`weak`** | **Optional**, becomes `nil` automatically when deallocated | **The reference may outlive the target** |
| **`unowned`** | **Non-optional**, **crashes** if accessed after deallocation | You're certain it outlives you |

**`weak` is the safe default.** Use `unowned` only when the lifetimes genuinely guarantee it — the cost of being wrong is a crash.

**The ownership rule: the parent owns the child strongly; the child refers back weakly.** A view model owns its data; a delegate reference points back weakly.

**Delegates are almost always `weak`** — this is the single most common place cycles appear in UIKit code.

## Seeing the counts and the cycle
<!-- bite: 11106bb2-1f04-42e5-a308-0441c61da2de -->

The retain-count picture: one healthy descent to zero, one cycle stuck forever, and the weak reference that breaks it — all of it a labelled model, asserted in the diagram script:

![Automatic reference counting traced as a labelled model: one Node counted 1 then 2 then 1 then 0 with deinit at the last drop, a strong Person and Apartment cycle stuck at 1 and 1 forever, a weak back reference adding 0 so the count reaches zero, a stored closure capturing self strongly keeping the count at 1, and a weak self capture adding 0 with guard let self exiting](images/sw-arc-cycle.svg)

## Closures capture strongly — the commonest leak in Swift
<!-- bite: 29c19c5f-3518-4a3c-847f-dda8ea4d8f10 -->

```swift
class ViewController {
    var name = "x"

    func setup() {
        service.onComplete = {
            self.update(self.name)     // ← captures `self` STRONGLY
        }                              //   service holds the closure
    }                                  //   closure holds self
}                                      //   → cycle
```

**The fix — a capture list:**

```swift
service.onComplete = { [weak self] in
    guard let self else { return }
    self.update(self.name)
}
```

## Closures: the capture list, and when to skip it
<!-- bite: 217f56a9-6775-4cfa-a6b1-d701b9e24730 -->

**`[weak self]` then `guard let self` is the standard idiom**, and you'll write it constantly.

**When you don't need it:** a closure that isn't stored — `DispatchQueue.main.async { }`, or a `map`/`filter` body — runs and is discarded, so there's no cycle. **Adding `[weak self]` everywhere is noise**; add it where the closure is *retained* by something you own.

Modelled by counts: a stored closure capturing `self` strongly keeps its count at $1$ after the screen drops its own reference, so nothing is freed. A `[weak self]` capture adds $0$, and `guard let self` then exits on the nil arm instead of touching a dead object. The UIKit spelling `service.onComplete` is a labelled fragment here — the count rule is what the model asserts.

## Finding leaks
<!-- bite: 5c8778f8-d2c9-41b4-a3e7-0a3282a2cad9 -->

- **Xcode's Memory Graph Debugger** — pause, click the graph icon, and it **shows cycles visually with the retain chain.** This is the tool; learn it
- **Instruments → Leaks and Allocations**
- **A `deinit` with a print** during development — if it never fires when a screen closes, you have a leak. **Crude and extremely effective**

**The habit worth building:** navigate to a screen and back several times, then check the Memory Graph for multiple instances of that view controller or view model. **Repeated instances of a screen you closed is the signature of a leak.**

These tool spellings are labelled fragments for your machine: the debugger, Instruments and a `deinit` print are described as the original notes describe them, and no run of any of them is claimed here.

## Beyond cycles
<!-- bite: efda2ba9-eefd-4760-b71d-b286e2d60d78 -->

- **Retaining large data** — an image cache with no eviction is not a "leak" but will get you killed by the OS → [[mobile/11-performance-and-battery|memory]]
- **Timers and observers.** A repeating `Timer` retains its target; **you must invalidate it.** Same for notification observers in older code
- **`autoreleasepool`** for tight loops creating many temporary objects — rarely needed, occasionally essential

## Key insight
<!-- bite: ec7689cf-c81d-45a8-8933-73c428a93332 -->

**ARC trades GC pauses for one bug you have to think about.** Deterministic deallocation is genuinely valuable — `deinit` fires when you expect — and the cost is that cycles are invisible and permanent. **In practice this reduces to one habit: `[weak self]` in closures you store, and `weak` on delegates and back-references.** Get those two right and Swift memory management mostly disappears.

## Worked example 1: one Node, four counts
<!-- bite: 1e157af9-559b-41fd-adcc-99216f2b5983 -->

Modelled counts for the Step 1 programme, one operation per line:

1. **Create.** `var a = Node()` — one strong reference, count $1$.
2. **Copy.** `var b = a` — a second strong reference, count $2$.
3. **Drop one.** `a = nil` — count $1$. The object lives; `deinit` has not run.
4. **Drop the last.** `b = nil` — count $0$, and `deinit` runs at exactly this line, as the stated rule.

**Answer:** $1 \to 2 \to 1 \to 0$, with the teardown on the final drop and nowhere else.

## Worked example 2: the cycle that never reaches zero
<!-- bite: 7b26f8a1-c755-4bed-9e7e-d7c9bd379a25 -->

Run the Person and Apartment fragment through the same counter:

1. **Create both.** Each object is held by its outside name: Person $1$, Apartment $1$.
2. **Link strongly.** `p.apartment = a` raises Apartment to $2$; `a.tenant = p` raises Person to $2$.
3. **Drop both outside names.** Each falls by $1$ — Person to $1$ (held by Apartment), Apartment to $1$ (held by Person).
4. **Stop settling.** Both counts sit at $1$ forever in the model. Neither reaches $0$; no `deinit` runs; the pair leaks.

**Answer:** stuck at $1$ and $1$ — that is the whole hazard, and it is arithmetic, not misfortune.

## Worked example 3: breaking it two ways
<!-- bite: 6160a9d2-8003-4fb6-bee9-d8088ee647f0 -->

Fix the same pair twice, once per tool:

1. **`weak` back-reference.** `weak var tenant` adds $0$. Dropping the outside Person reference now takes Person to $0$ — its only remaining grip was the weak one — and Person's strong hold on Apartment releases, taking Apartment to $0$ in turn.
2. **Closure capture.** A stored `onComplete` capturing `self` strongly keeps the view controller at $1$ after its screen drops it — the same stuck-at-one shape. `[weak self]` adds $0$ instead, and `guard let self` exits cleanly on the nil arm when the controller is gone.
3. **Where the fix does not belong.** A `map` body or a one-off `DispatchQueue.main.async` closure is not stored by anything you own, so it runs and is discarded with no cycle to break. Adding `[weak self]` there is noise, not safety.

**Answer:** $0$ added by each weak grip is what lets the descent to zero happen at all.

## The Swift in this lesson
<!-- bite: 3a43fd7a-fcbd-43eb-b762-254d237b006b -->

1. **Strong counts**: creation $1$, copy $2$, drops $1$ then $0$ — and `deinit` runs at the zero crossing, immediately, as the stated rule.
2. **Cycles leak**: two strong holds keep both counts at $1$ after every outside name is gone. Nothing crashes; memory grows.
3. **`weak` as the safe default**: adds $0$, is optional, and nils itself on deallocation. Use it for back-references and delegates.
4. **`unowned` as the certain case**: adds $0$, stays non-optional, and crashes if touched too late. Only when lifetimes genuinely guarantee it.
5. **Stored closures capture `self`**: strongly by default, so `[weak self]` plus `guard let self` is the idiom wherever the closure is retained.
6. **Structs stand outside**: copied, never counted — one more reason the default type is the value type.

## Common pitfalls and traps
<!-- bite: 0a7f3d87-1a5b-4a5c-badd-69774be3a25b -->

1. **Waiting for ARC to collect a cycle.** It will not: stuck at $1$ and $1$ is forever. The fix is a `weak` back-reference, placed where the cycle would close.
2. **Reaching for `unowned` where `weak` belongs.** `unowned` crashes on a late touch; `weak` goes nil and lets `guard` handle it. Reserve `unowned` for lifetimes you can prove.
3. **Forgetting `[weak self]` in a stored closure.** The closure is held by your service, your service is held by your screen, and your screen is held by the closure — the cycle closes through the capture.
4. **Sprinkling `[weak self]` everywhere.** An unstored closure runs and is discarded, so there is no cycle to break. Add it where retention actually happens, or it is only noise.
5. **Calling a cache a leak, or a leak a cache.** An image cache with no eviction is retained on purpose and kills you by size; a cycle is retained by accident and kills you by repetition. Repeated closed screens in the Memory Graph mean the second one.

## Check your understanding
<!-- bite: 2551e906-369a-4694-8b0b-9843f4b6924a -->

Try each one before you open the answer.

1. <!-- q: mcq id="4e454499" -->
   `var a = Node()` (count $1$), `var b = a` (count $2$), then `a = nil`. What happens?

   - [x] The count falls to $1$ and `deinit` does not run yet
   - [ ] The count falls to $0$ and `deinit` runs immediately
   - [ ] Nothing changes until the programme ends

   <details><summary>Answer</summary>

   The count falls to $1$. Two strong references minus one dropped leaves one, and `deinit` waits for the zero crossing.

   </details>

2. <!-- q: exact id="69beb1af" answer="1" -->
   In the strong Person–Apartment cycle, after both outside names are dropped, what count does each object sit at in the model?

   <details><summary>Answer</summary>

   $1$ each — each is held by the other's strong reference, so neither ever reaches $0$.

   </details>

3. <!-- q: gap id="aeb8806d" answers="weak" -->
   The safe-default back-reference that adds $0$ to the count and becomes nil on deallocation is ___.

   <details><summary>Answer</summary>

   `weak`. It is optional by necessity, and the nil it turns into is what lets `guard` handle the ending cleanly.

   </details>

4. <!-- q: mcq id="ee20f61a" -->
   A stored closure on a service captures `self` strongly. The screen closes and drops its reference. What is true in the model?

   - [ ] `deinit` runs, because the screen let go
   - [x] The controller stays at count $1$, held around the cycle through the closure
   - [ ] The compiler warns and releases it automatically

   <details><summary>Answer</summary>

   It stays at $1$: service holds the closure, the closure holds `self`. `[weak self]` adds $0$ and breaks that grip.

   </details>

5. <!-- q: open id="4fefba36" -->
   Why is `unowned` riskier than `weak` for the same back-reference, in one idea?

   <details><summary>Answer</summary>

   Model answer: both add $0$ to the count, but `weak` is optional and becomes nil at deallocation, so the code can branch on the ending. `unowned` stays non-optional and crashes if touched after deallocation — the price of being certain about a lifetime you turned out to be wrong about.

   </details>

6. <!-- q: exact id="fe3f757a" answer="0" -->
   How much does the `weak` back-reference add to the target's count?

   <details><summary>Answer</summary>

   $0$ — that single zero is what lets the owner's drop take the count to $0$ and run `deinit`.

   </details>

## Check your understanding: worked problems
<!-- bite: 46dfce11-e0c0-4c9d-a519-474753e3665d -->

1. <!-- q: exact id="2f3898a1" answer="3" -->
   One Node is created (count $1$), then two more strong names are bound to it. What should the count be?

   <details><summary>Answer</summary>

   $3$ — creation gives $1$, and each further strong name adds $1$: $1 + 1 + 1 = 3$.

   </details>

2. <!-- q: exact id="bfafd992" answer="child" -->
   Deallocation ordering is stated in this lesson as a labelled reference rule: inner before outer. Which `deinit` runs first for a parent holding a child?

   <details><summary>Answer</summary>

   The child's. The modelled order list is `child`, then `parent` — labelled reference beyond the modelled trace, not an observed run.

   </details>

3. <!-- q: mcq id="b1240fa5" -->
   A `map` body closure uses `self` and is never stored. What does this lesson advise?

   - [x] Nothing special — it runs and is discarded, so there is no cycle to break
   - [ ] `[weak self]` is mandatory in every closure
   - [ ] `unowned self` is the safe choice

   <details><summary>Answer</summary>

   Nothing special. `[weak self]` belongs where something you own retains the closure; adding it everywhere is noise.

   </details>

4. <!-- q: open id="e6c4475a" -->
   You navigate to a screen and back five times, and the Memory Graph shows five instances of its view model. What is the signature, and what is the first fix you check?

   <details><summary>Answer</summary>

   Model answer: repeated instances of a closed screen are the signature of a leak — each visit's objects were retained by a cycle instead of reaching zero. Check first for a stored closure capturing `self` strongly (`[weak self]` plus `guard let self`) and for a strong back-reference or delegate that should be `weak`.

   </details>

## Practice — independent task
<!-- bite: 5f1b65de-dd84-454a-9016-0ee020c2bc19 -->

1. In the count programme, add a third strong name and predict the count after every line on paper. Run it and check where `deinit` prints.
2. Rewrite the Person–Apartment fragment with `weak var tenant`. Predict both counts, run it, and confirm `deinit` can now fire for both.

**Done when** your predictions match what the programmes should do — the descent $1 \to 2 \to 1 \to 0$ with `deinit` at the last drop, the cycle stuck at $1$ and $1$ before the fix and reaching $0$ after it — and you can say why the `map` body needed no capture list at all.

## Tradeoffs, limits and extensions
<!-- bite: 7ddfb82a-d99c-4833-8796-64a8575fdf8a -->

ARC trades GC pauses for one bug you have to think about, and the trade is kept honestly here: deterministic deallocation that makes `deinit` a real tool for file handles and sockets, against cycles that are invisible, permanent and silent. The modelled traces in this lesson assert counts — $1, 2, 1, 0$; stuck at $1$ and $1$; $0$ added by every weak grip — and nothing beyond them. Deallocation ordering for nested objects, `autoreleasepool` behaviour in tight loops, timer and observer retention in older code, and Instruments readings themselves stay `[reference]`: stated shapes from the original notes, labelled fragments for your machine, not observations from this one. Structs avoid the entire accounting, which is why [[languages/08-swift/02-values-references-and-optionals|lesson 02]]'s preference for values is also a memory preference.

## Before moving on
<!-- bite: 7889540a-6cb9-4754-8be0-53636ccba27d -->

Counts now descend honestly to zero, cycles stand exposed at one-and-one, and `[weak self]` is placed only where retention happens. Shared objects are accounted for — but the same types still need a way to promise abilities and to work over many element types without a base class in sight. That sharing of behaviour, without giving up the copied values you now prefer, is next.

**Next:** [[languages/08-swift/04-protocols-and-generics|04 — Protocols and Generics]]. Protocol extensions instead of base classes, associated types, and `some` against `any` where the performance lives.

## Related
<!-- bite: 8d3939d0-283c-4dc8-9ea2-2ffd78e56ac8 -->

- [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]] — structs avoid this entirely
- [[compilers/11-garbage-collection|garbage collection]] — the alternative approach
- [[languages/07-csharp/08-memory-gc-and-spans|C# memory]] — a GC'd comparison
- [[mobile/11-performance-and-battery|performance]] — leaks as a mobile problem

## About this lesson
<!-- bite: 11e7199c-dc6c-441b-b530-bfa25de4d2f0 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the count programme and every retain trace above are what they should do, modelled in `scripts/diagrams/swift_course.py` (counts $1 \to 2 \to 1 \to 0$ with `deinit` at the last drop; the strong cycle stuck at $1$ and $1$; `weak` adding $0$; a stored closure holding `self` at $1$ against a weak capture at $0$; the ARC–GC table at $4$ rows) — asserted there before drawing, not observed Swift behaviour, and the retain counts are labelled modelled throughout. `deinit` ordering for nested objects is labelled reference beyond the modelled order list, and Xcode's Memory Graph Debugger, Instruments, timers and `autoreleasepool` spellings are labelled fragments. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]–[[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]'s risks, ahead of any Memory Graph check.
- **Level:** Intermediate. Part of [[languages/08-swift/index|Swift]]: deterministic deallocation without a garbage collector, and the one bug it doesn't prevent. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled retain traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 03 notes and subject page (reference, Aug 2026).
