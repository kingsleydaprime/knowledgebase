---
id: beea9564-6f81-43a4-8c03-fbaa17d47668
---

# Structs, Classes and Initialisation

**Initialisation is the step that gives a new value all its starting data, and Swift's rules guarantee that no code ever sees that value half-built.**

## Before you start
<!-- bite: fc20a190-9a7d-42e0-b4ac-575fb531ff23 -->

You should already be able to say what a struct copies and what a class shares from [[languages/08-swift/02-values-references-and-optionals|02 — Values, References and Optionals]], and what an extension adds to a type from [[languages/08-swift/04-protocols-and-generics|04 — Protocols and Generics]].

After this lesson you will be able to:

1. Use a struct's free memberwise initialiser, and say when a package needs an explicit `public init`.
2. Order a class initialiser's own stored properties, its `super.init` call and its first use of `self`.
3. Trace computed properties, a `lazy` load and property observers over concrete values.
4. Read a property wrapper's clamping, and say what an extension may and may not add.

Every trace here is modelled in Python beside the rule it illustrates — initialiser ordering and delegation are stated language rules, and the Swift snippets are written-not-run (see "About this lesson").

## What structs, classes and initialisation are
<!-- bite: 19ee8605-aecd-4100-b1ec-58abbebfd012 -->

[[languages/08-swift/07-closures-and-collections|Lesson 07]] asked who gives a value its starting data once closures and collections are understood. But before a value can be sorted, mapped or captured, something has to build it: stored properties filled, superclass state in place, nothing yet allowed to look at a half-finished object. Swift gives that building step strict, compiler-enforced rules. Structs get one initialiser for free and classes write every one themselves, and the difference between the two is mostly about what those rules have to protect.

## Think of it like this
<!-- bite: 6d3f6689-a369-4a7e-ae57-8956feeb10c2 -->

Think of building flat-pack furniture with the instruction sheet in charge. You fit your own shelf boards first, then slot the whole unit into the frame the instructions provide, and only then are you allowed to lean on it. Lean on it halfway and the sheet refuses — not from fussiness, but because a half-built shelf holding weight is how injuries happen.

**Where the analogy stops working.** Paper instructions cannot stop a determined person forcing a board in crooked. The compiler can: initialising in the wrong order, or using `self` before the superclass call, is not a wobbly shelf but a refusal to build anything at all, on every compile, until the order is right.

## Where we stopped
<!-- bite: 3feb89ea-e74b-4a3f-a204-2d98c74306d7 -->

The LoadState snippet from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the Point memberwise fragment, the Vehicle and Car programme, the Circle properties fragment and the Clamped wrapper programme. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on helpers defined elsewhere — `computeOnce`, a screen's settings — is labelled a fragment. `deinit` belongs to [[languages/08-swift/03-memory-and-arc|lesson 03]] and is not re-taught here; this lesson models initialiser delegation instead. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: 8e5580b6-367f-4d57-9265-4c42554942f9 -->

1. **Struct and class**: Swift's two ways to define your own types. A struct copies on assignment; a class shares one identity behind every reference to it.
2. **Designated initialiser**: A class initialiser that establishes the object's own stored state and calls up to the superclass — the load-bearing initialiser of the type.
3. **Convenience initialiser**: A secondary initialiser that must delegate to a designated one in the same class.
4. **Failable initialiser**: An initialiser marked `init?`, returning an optional — nil when the starting data is invalid.

## Terms used in this lesson: building completions
<!-- bite: be64f29d-7325-4b72-8f96-7d50387e2aa0 -->

5. **Required initialiser**: An initialiser marked `required`, which every subclass must implement itself.
6. **Memberwise initialiser**: The initialiser a struct gets automatically, taking one labelled argument per stored property.
7. **Computed property**: A property with getter and setter code and no storage of its own, like a `diameter` derived from a stored `radius`.
8. **Property wrapper**: A struct with a `wrappedValue` that stands behind a property's storage, as `@Clamped` stands behind `volume` below.

## Initialisers
<!-- bite: 3cbdbf2d-5f04-4704-8f8e-fff18b169cfc -->

```swift
struct Point {
    var x: Int
    var y: Int
}
let p = Point(x: 1, y: 2)          // memberwise init — FREE for structs
```

**Structs get a memberwise initialiser automatically. Classes do not** — you write every initialiser yourself.

**A caution:** the memberwise init is **`internal`**, so it isn't visible outside your module. **A struct in a package needs an explicit `public init`**, and forgetting that is the most common Swift package mistake.

**And defining any `init` in the struct's own declaration suppresses the memberwise one.** Put custom initialisers in an `extension` to keep both.

## Initialisers: the memberwise fine print
<!-- bite: 9f01fc29-0633-47a0-aabd-e09ffccacb7d -->

Modelled as stated rules, four of them. The struct's memberwise initialiser is free: `Point(x: 1, y: 2)` stores the pair $(1, 2)$ with nothing written by hand. A class gets no such free initialiser. The free one is `internal`, so outside the module it is not visible and a package struct needs a `public init` written on purpose. And a custom `init` written in the struct's own declaration suppresses the memberwise one, which is why custom initialisers go in an `extension` when both are wanted. None of these is a run from this machine; they are the rules the snippet is written under.

## Structs or classes: the decision so far
<!-- bite: b6963ce9-0439-49eb-ba33-74e8bfedd2be -->

The choice this subject has been teaching, gathered in one place. Reach for a struct when the value is data that copies cleanly — a point, a setting, a model — and when no identity is needed: two copies being equal is fine, and the free memberwise initialiser builds them. Reach for a class when identity matters: when several references must see the same object change, when mutable state is shared on purpose, or when a deallocation moment must exist, which is [[languages/08-swift/03-memory-and-arc|lesson 03]]'s subject. That is the decision the initialiser rules then price: the struct's convenience is bought with copy semantics from [[languages/08-swift/02-values-references-and-optionals|lesson 02]], and the class's sharing is bought with hand-written initialisers and the ordering rules below.

## Step 1: predict the Car
<!-- bite: 39efd79d-7d34-4f7c-92d7-402dcae0a7c3 -->

Write the Vehicle and Car snippet as a whole programme, with brand `"Roadster"`, and predict the two printed lines before you look at the code:

## Step 1: the programme
<!-- bite: be3164db-2025-4cc3-960a-009d8159526b -->

```swift
class Vehicle {
    var wheels: Int
    init(wheels: Int) { self.wheels = wheels }
}

class Car: Vehicle {
    var brand: String
    init(brand: String) {
        self.brand = brand          // 1. own properties FIRST
        super.init(wheels: 4)       // 2. then super
    }
}

let car = Car(brand: "Roadster")
print(car.brand)
print(car.wheels)
```

**Done when** the programme should print `Roadster` and then `4` — written-not-run here, so on your machine the lines either match that or they do not, and swapping the two steps inside `Car.init` would be the stated refusal this lesson describes, not a quieter build.

## The class initialisation rules
<!-- bite: ff46ef27-4f9a-4a34-8432-2160f4610bff -->

```swift
class Vehicle {
    var wheels: Int
    init(wheels: Int) { self.wheels = wheels }
}

class Car: Vehicle {
    var brand: String
    init(brand: String) {
        self.brand = brand          // 1. own properties FIRST
        super.init(wheels: 4)       // 2. then super
    }
}
```

**The order is enforced:** initialise your own stored properties, then call `super.init`, then you may use `self`. **The compiler will tell you**, but knowing why saves confusion — Swift guarantees no method sees a partially-initialised object, which is a real class of bug in C++ and Java.

## The class initialisation rules: delegation modelled
<!-- bite: b25ab4aa-f428-4cd0-8914-649334e3d92b -->

Modelled as ordered steps for the Step 1 programme. First, `Car` stores its own property, `brand` becomes `"Roadster"`. Second, it calls `super.init(wheels: 4)`, and the superclass stores its $4$ wheels. Third, only now may `self` be used — the object the print statements read has a brand and a wheel count, nothing half-built.

Around that chain sit the other named kinds. **`required init`** must be implemented by subclasses. **`convenience init`** must delegate to a designated initialiser in the same class. **Failable initialisers** return an optional:

```swift
init?(rawValue: String) { ... }        // nil if invalid
```

The ordering and delegation rules are stated language rules; the brand-and-wheels trace is the modelled part.

## Seeing the delegation chain
<!-- bite: a5a656af-426c-4990-9734-4d4b722ff4ef -->

One picture for the lesson: the Car's three delegation steps, the convenience rule, the clamped range, and the Circle's diameter arithmetic:

![Initialiser delegation traced: Car stores its own brand first, then calls super init with wheels 4, and only then may use self, a convenience initialiser delegates to a designated one in the same class, a clamped value of 150 stores 100 inside 0 to 100, and setting a diameter of 10 on a radius 2 circle gives radius 5](images/sw-init-delegation.svg)

## Properties
<!-- bite: c91b5de7-4ab8-496e-a9d5-8aa91060501e -->

```swift
struct Circle {
    var radius: Double

    var area: Double { .pi * radius * radius }        // COMPUTED — no storage

    var diameter: Double {
        get { radius * 2 }
        set { radius = newValue / 2 }
    }

    lazy var expensive = computeOnce()                 // computed on first access only

    var name: String = "" {
        willSet { print("about to become \(newValue)") }
        didSet  { print("was \(oldValue)") }            // OBSERVERS
    }
}
```

**`lazy` is genuinely useful** for expensive setup you may not need — but it makes the struct mutating on first read, so a `lazy var` in a struct can't be read from a `let`.

**`didSet` doesn't fire during initialisation** — a real gotcha when you rely on it to keep something in sync.

## Properties: modelled counts
<!-- bite: 54d1b423-8e31-48a9-bd12-cb5b1c524ff7 -->

This fragment leans on `computeOnce` defined elsewhere, so it stays a labelled fragment; the counts are modelled for one instance. For `lazy`, the expensive call runs $0$ times before first access, $1$ time on first access, and still $1$ time on a second access — computed on first access only. For the observers, initialisation fires $0$ observer events, and a later assignment fires $2$, `willSet` then `didSet` — which is the gotcha above: anything `didSet` keeps in sync starts out of sync until the first real assignment. For the computed pair, a radius of $2$ gives a diameter of $4$ and an area of $\pi \times 4$; setting the diameter to $10$ writes the radius to $5$.

## Property wrappers
<!-- bite: 66414609-f46e-4eee-87e9-82856ec42068 -->

The mechanism behind `@State`, `@Published` and friends:

```swift
@propertyWrapper
struct Clamped {
    private var value: Int
    private let range: ClosedRange<Int>
    var wrappedValue: Int {
        get { value }
        set { value = min(max(newValue, range.lowerBound), range.upperBound) }
    }
    init(wrappedValue: Int, _ range: ClosedRange<Int>) {
        self.range = range
        self.value = min(max(wrappedValue, range.lowerBound), range.upperBound)
    }
}
struct Settings {
    @Clamped(0...100) var volume = 50
    // volume = 150  →  stores 100
}
```

## Property wrappers: the clamp modelled
<!-- bite: 93026092-f1ed-4277-9173-08b0615db997 -->

**Worth understanding rather than writing.** Knowing that `@State` is a struct with a `wrappedValue` demystifies why the SwiftUI wrappers behave as they do — including why `@ObservedObject` recreates its object and `@StateObject` doesn't → [[mobile/frameworks/ios/index|SwiftUI]].

The wrapper's arithmetic, modelled one value at a time. A starting volume of $50$ sits inside $0$ to $100$ and stores $50$. Assigning $150$ stores $100$, the range's upper bound, exactly as the fragment's comment promises. Assigning $-5$ stores $0$, the lower bound. The `min`/`max` pair is the whole mechanism: push the value up to the floor, then down to the ceiling. Those SwiftUI sentences stay labelled reference at the originals' depth; the clamp arithmetic is the modelled part.

## Extensions
<!-- bite: 149e5493-7863-40bc-90e8-720284ff1fc8 -->

```swift
extension String {
    var isValidEmail: Bool { contains("@") }
}

extension Array where Element: Numeric {
    var total: Element { reduce(0, +) }
}
```

**Add methods to any type, including the standard library's and Apple's.** No subclassing, no wrappers.

**You cannot add stored properties** — only computed ones — because that would change the type's memory layout.

**Extensions are also the idiomatic way to organise a file**: the type's stored properties in the main declaration, and each protocol conformance in its own extension. That's the convention across the ecosystem.

## Extensions: what the examples settle to
<!-- bite: 8683a825-b62c-4ade-b1eb-e1ee4e3506bd -->

Modelled over the fragment's own tests. The email check is true for a string containing an at-sign and false for one without it — `a@b.example` passes, `ab` does not, a one-character test modelled twice. The numeric total reduces the modelled array $10$, $20$, $30$ to $60$. The stated limits around the examples are the lesson's rules: no stored properties may be added, only computed ones, because stored properties would change the type's memory layout; and the file convention — stored properties in the main declaration, each conformance in its own extension — is the ecosystem habit the memberwise caution above depends on.

## `static` vs `class` members
<!-- bite: 320fb4bc-2a6c-4474-8bf7-73937202edd4 -->

```swift
struct Config { static let shared = Config() }
class Base { class func make() -> Self { ... } }   // `class` = overridable static
```

## `static` vs `class` members: the one difference
<!-- bite: 86e223f4-2cfe-453f-8942-4ff407566f54 -->

Modelled as the stated rule the fragment's comment names. Both spellings put a member on the type rather than an instance. The difference is the override: a `class` member is overridable by subclasses, an overridable static, while a `static` member is the fixed one. The shared `Config` in the fragment is the `static` shape — one shared value on the type — and `make()` returning `Self` is the `class` shape, meant to be replaced per subclass. These are stated rules at the originals' depth; nothing here was run.

## Key insight
<!-- bite: 95b8158e-244c-43b0-9b28-47e1b70098e7 -->

**Swift's initialisation rules exist to guarantee that no code ever observes a partially-constructed object** — which is why the ordering is enforced and why classes don't get a free memberwise init. The rules feel fussy until you've debugged the equivalent bug in a language that doesn't have them.

## The Swift in this lesson
<!-- bite: d96589b9-1c53-4a33-92bc-14ca52fc2b70 -->

1. **Free for structs, written for classes**: the memberwise initialiser builds a `Point` from $(1, 2)$ unaided, is `internal` until a package writes a `public init`, and is suppressed by any custom `init` in the declaration.
2. **Delegation in order**: own stored properties first, then `super.init`, then `self` — "Roadster" with $4$ wheels in the model — with convenience initialisers delegating to designated ones in the same class.
3. **The other kinds**: `required` initialisers implemented by every subclass, and failable `init?` returning nil for invalid data — $4$ kinds named in all.
4. **Properties with arithmetic and timing**: a radius of $2$ giving diameter $4$ and area $\pi \times 4$, a diameter set to $10$ giving radius $5$, a `lazy` load counting $0$ then $1$ calls, and observers firing $0$ times during initialisation.
5. **Wrappers and extensions**: `@Clamped` storing $50$, $100$ and $0$ for inputs $50$, $150$ and $-5$; extensions adding computed members only, never stored ones.

## Worked example 1: the Circle's computed pair
<!-- bite: de4de577-102d-41c8-9db7-d221f3a9d7f2 -->

Start from a stored radius of $2$ and work the two computed properties, one operation per line:

1. **Diameter, reading.** diameter $= \text{radius} \times 2$.
   diameter $= 2 \times 2$.
   diameter $= 4$.
2. **Area, reading.** area $= \pi \times \text{radius} \times \text{radius}$.
   area $= \pi \times 2 \times 2$.
   area $= \pi \times 4$.
3. **Diameter, writing $10$.** The setter writes radius $=$ newValue $/ 2$.
   radius $= 10 / 2$.
   radius $= 5$.

**Answer:** diameter $4$ and area $\pi \times 4$ from radius $2$; radius $5$ after writing diameter $10$ — computed properties carry no storage, so every read and write is this arithmetic, modelled in the diagram script.

## Worked example 2: delegating the Car into existence
<!-- bite: 378e63cd-c4bf-4a18-ae9d-332bbce64727 -->

Build `Car(brand: "Roadster")` step by step:

1. **Own properties first.** `self.brand = brand` stores `"Roadster"`. The superclass state does not exist yet, and `self` may not be used.
2. **Superclass next.** `super.init(wheels: 4)` runs the `Vehicle` initialiser, which stores $4$ wheels.
3. **Use after delegation.** With both levels stored, the object is whole: brand `"Roadster"`, wheels $4$.

**Answer:** $3$ ordered steps — own, super, then use — the chain the compiler enforces as a stated rule and the model traces step by step.

## Worked example 3: clamping the volume
<!-- bite: 5b9c959b-988a-45b7-ad79-795de7d00dbd -->

Push three values through `@Clamped(0...100)`, one value per line:

1. **Value $50$.** max with the lower bound: $\max(50, 0) = 50$. Then min with the upper bound: $\min(50, 100) = 50$. Stored: $50$.
2. **Value $150$.** max with the lower bound: $\max(150, 0) = 150$. Then min with the upper bound: $\min(150, 100) = 100$. Stored: $100$.
3. **Value $-5$.** max with the lower bound: $\max(-5, 0) = 0$. Then min with the upper bound: $\min(0, 100) = 0$. Stored: $0$.

**Answer:** $50$, $100$ and $0$ stored — the floor first, then the ceiling, modelled in the diagram script.

## Worked example 4: lazy once, observers not at birth
<!-- bite: b9b3041e-2817-4dc3-9f49-d692744217b7 -->

Trace the `Circle` fragment's timing rules:

1. **Before any access.** The lazy counter reads $0$: `computeOnce` has not run, because lazy means first access, not initialisation.
2. **First access.** The load runs once. Counter: $1$.
3. **Second access.** The stored result is read again. Counter: still $1$.
4. **Initialisation.** The observer list is empty: `didSet` does not fire while the value is being built.
5. **First assignment.** `willSet` then `didSet` fire once each. Events: $2$.

**Answer:** $1$ expensive load however often read, $0$ observer events at birth and $2$ on the first real assignment — the two timing traps modelled side by side.

## Common pitfalls and traps
<!-- bite: 96806ad2-a368-4e8f-b967-3ac67af6ae0e -->

1. **Forgetting the package `public init`.** The memberwise initialiser is `internal`, so a package struct used outside its module has no visible way to be built until one is written by hand — the most common package mistake in the notes.
2. **Writing a custom `init` in the declaration and losing the memberwise one.** Any custom initialiser in the declaration suppresses it; put custom initialisers in an `extension` to keep both.
3. **Using `self` before `super.init`.** Own properties first, superclass second, use third — the compiler enforces the order because no method may see a half-built object.
4. **Leaning on `didSet` to sync derived state at birth.** It does not fire during initialisation, so the derived state starts unsynced until the first assignment.
5. **Reading a struct's `lazy var` through a `let`.** First read mutates, so a `let` binding cannot perform it.

## Check your understanding
<!-- bite: d058f6ed-775a-44f2-9a65-7ff4a54113a7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="eb290d3c" -->
   Why does a class not get the free memberwise initialiser a struct gets?

   - [ ] Classes never have stored properties
   - [x] The compiler cannot assume the class's own and superclass state are built in the right order, so every class initialiser is written by hand
   - [ ] Memberwise initialisers only exist for value types by accident

   <details><summary>Answer</summary>

   Classes write every initialiser themselves. The ordering rules — own properties, then superclass, then use — exist so no code sees a partially-initialised object.

   </details>

2. <!-- q: exact id="d434c463" answer="4" -->
   `Car` calls `super.init(wheels: 4)`. How many wheels does the superclass store for the modelled car?

   <details><summary>Answer</summary>

   $4$ wheels, stored by the `Vehicle` initialiser after `Car` stores its own brand.

   </details>

3. <!-- q: gap id="1c69382d" answers="internal" -->
   A struct's free memberwise initialiser is ___ by default, so a package struct needs an explicit `public init` for outside use.

   <details><summary>Answer</summary>

   Internal. It is not visible outside its module, and forgetting the public one is the most common package mistake in these notes.

   </details>

4. <!-- q: mcq id="44cb6f67" -->
   What must a convenience initialiser delegate to, in the same class?

   - [ ] A `super.init` call directly
   - [x] A designated initialiser in the same class
   - [ ] A memberwise initialiser

   <details><summary>Answer</summary>

   A designated initialiser in the same class — that delegation is what keeps the own-first, super-next ordering enforceable.

   </details>

5. <!-- q: open id="cfb0645e" -->
   Why does keeping something in sync from `didSet` fail silently at birth?

   <details><summary>Answer</summary>

   Model answer: `didSet` does not fire during initialisation, so the synced state is never written until the first real assignment — $0$ observer events at birth in the model.

   </details>

6. <!-- q: exact id="99ea5d46" answer="0" -->
   A `@Clamped(0...100)` property is assigned $-5$. What value does it store?

   <details><summary>Answer</summary>

   $0$ — the lower bound, after the floor operation lifts $-5$ to $0$ and the ceiling leaves it there.

   </details>

## Check your understanding: worked problems
<!-- bite: 813a21a1-ad67-4315-b1e2-49e6c048d958 -->

1. <!-- q: exact id="0d008e99" answer="100" -->
   `@Clamped(0...100)` is assigned $120$. Working floor first, then ceiling, what value is stored?

   <details><summary>Answer</summary>

   $100$ — $\max(120, 0) = 120$, then $\min(120, 100) = 100$.

   </details>

2. <!-- q: exact id="537a6f96" answer="6" -->
   A `Circle` has stored radius $3$ and `diameter` computed as radius $\times 2$. What diameter should read?

   <details><summary>Answer</summary>

   $6$ — $3 \times 2 = 6$, computed on read with no storage of its own.

   </details>

3. <!-- q: exact id="2ef93cc7" answer="nil" accept="nil" -->
   A failable `init?(rawValue:)` receives a raw value naming no case. What does the initialiser return, by its stated rule?

   <details><summary>Answer</summary>

   Nil — the optional result of a failed initialisation, the same shape as an unknown raw value in [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]].

   </details>

4. <!-- q: open id="00f60c1b" -->
   A subclass initialiser stores its own brand, calls `super.init`, and then reads `self`. Predict, from this lesson, what happens if the `self` read is moved above the `super.init` call, and name the three-step order that prevents it.

   <details><summary>Answer</summary>

   Model answer: the build is refused as a stated compiler rule, because `self` may only be used after both levels are stored. The order is own properties first, then `super.init`, then use of `self`.

   </details>

## Practice — independent task
<!-- bite: c8176b83-cc16-4532-abf9-70de1764a548 -->

1. Change `super.init(wheels: 4)` to `super.init(wheels: 6)` in the Step 1 programme. Predict the second printed line on paper first, then run and compare.
2. Set the Circle fragment's radius to $3$ and predict its diameter and the radius after writing diameter $8$, before running anything.

**Done when** both predictions match what the programmes should do — `6` wheels, diameter $6$ from radius $3$ and radius $4$ after the write — and you can recite the delegation order own, super, then use without looking.

## Tradeoffs, limits and extensions
<!-- bite: 42970655-2121-4b93-9378-1cf0844058d8 -->

The bargain is stated in the original notes and kept whole: the initialisation rules look fussy until the alternative is named — a half-built object observed by a method mid-construction, a real class of bug in C++ and Java that these rules make a compile-time refusal instead. The price is paid per type: classes write every initialiser by hand where structs get one free, and the free one quietly stops at the module boundary until a `public init` is written on purpose. Around the edges, computed properties trade storage for arithmetic on every read, `lazy` trades a mutating first read for work done only when needed, and observers trade a birth they never see for a hook on every later assignment. Property wrappers are worth understanding rather than writing for most code: knowing `@State` is a struct with a `wrappedValue` demystifies the SwiftUI wrappers, at the originals' depth, without this lesson modelling any SwiftUI behaviour itself.

## Before moving on
<!-- bite: 3276362e-f21c-41c6-9cab-f7419eaf48eb -->

Types can now be built in an order nothing can interrupt halfway. One everyday job remains for nearly every model those types describe: turning them into the JSON a server sends and back again, without writing the mapping by hand. That is the next lesson's whole subject.

**Next:** [[languages/08-swift/09-codable-and-json|09 — Codable and JSON]]. Free serialisation, and the two things that must be customised: dates, and unknown enum values.

## Related
<!-- bite: 9a328e1f-41f8-4db8-9e98-df620eda52bd -->
- [[languages/08-swift/02-values-references-and-optionals|value vs reference types]]
- [[languages/08-swift/04-protocols-and-generics|protocols and extensions]]
- [[mobile/frameworks/ios/index|SwiftUI]] — property wrappers in practice

## About this lesson
<!-- bite: 18bc7e66-0d8b-4cbe-ac1e-ff8d6f929b8c -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the Car programme and every trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (`Point` storing $(1, 2)$; `Circle` radius $2$ giving diameter $4$ and area $\pi \times 4$, diameter $10$ writing radius $5$; the lazy counter $0$ then $1$; $0$ observer events at birth against $2$ on assignment; `Car` delegating own brand, then `super.init` wheels $4$, then use, giving "Roadster" with $4$ wheels; `@Clamped` storing $50$, $100$, $0$ for $50$, $150$, $-5$; the email test and a numeric total of $60$) — asserted there before drawing, not observed Swift behaviour. Memberwise suppression and visibility, delegation ordering, convenience and required delegation, `static` versus `class` overridability and the no-stored-properties extension limit are stated as language rules, and the SwiftUI wrapper sentences stay labelled reference at the originals' depth. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/09-codable-and-json|lesson 09]]'s risks, ahead of any Codable fixture.
- **Level:** Intermediate. Part of [[languages/08-swift/index|Swift]]: the initialiser rules, property observers, and what `@State` actually is. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 08 notes and subject page (reference, Aug 2026).
