---
id: cfbeaf36-de13-44ca-a2cb-de711f0c15aa
kind: interview-bank
---

# Dart Interview Questions: Types and Null Safety

Dart interviews on types test whether you understand the guarantee, not the syntax. If you can trace a promotion from `String?` to `String` — and say exactly where it stops — you've shown the model every other answer in this round depends on. Each question links back to the note in [[languages/10-dart/index|the Dart course]] that teaches it. Every Dart spelling below is a written-not-run fragment, and every counted trace is labelled modelled: no Dart toolchain exists on the authoring machine, so nothing here is an observed run.

## Soundness and the toolkit

### Sound null safety
<!-- q: interview id="af9afa67" level="beginner" hot="2" -->

What does "sound" null safety actually guarantee, and what hole does Dart not have?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A value declared `String` can never be null at runtime — the guarantee is total, so the compiler can optimise null checks away.
- A value that may be missing must say so in its type: `String?` is a different type from `String`, and assigning null to the second is a compile error, not a runtime surprise.
- There is no platform-type hole: Kotlin's Java interop lets a platform type declared non-null still arrive null, and Dart has no Java boundary to inherit that hole from.
- Dereferencing a nullable value unchecked — `maybe.length` on a `String?` — is refused at compile time, before any programme runs.

Fragment (written-not-run; the type spellings should refuse the assignment):

```dart
String name = 'Ada';
name = null;   // compile error — String can never hold null
```

**Follow-up:** If the guarantee is total, why does the bang assertion exist at all?

**Detail worth adding:** Because totals are proved from types, and some facts live outside the type — a value fetched, parsed or handed over by code the checker cannot see through. The bang is the programmer asserting that outside knowledge, and a false assertion throws: the soundness is in the types, the risk is relocated to the assertion site, named in the next questions ([[languages/10-dart/02-types-and-null-safety|note 02]]). Kotlin's hole is taught in full at [[languages/09-kotlin/02-null-safety|Kotlin's null safety]], and Swift's optionals make the same promise in another spelling ([[languages/08-swift/02-values-references-and-optionals|Swift optionals]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### Null-aware access and coalescing
<!-- q: interview id="e05b778d" level="beginner" hot="1" -->

What do `?.` and `??` each do on a missing value — and on a present one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `?.` passes null through quietly: on a null receiver it returns null and dereferences nothing.
- `??` supplies its right-hand value only where the left side is null — the decision happens on the same line as the missing value.
- On a present value both operators are transparent: `present?.length` reads the length, and `present ?? 'default'` keeps the present value.
- Modelled trace: with `maybe` null, `maybe?.length` models as null and `maybe ?? 'default'` models as `default`; with `'Ada'` present, the length models as $3$.

Fragment (written-not-run; should print null, default, then $3$):

```dart
String? maybe;
String? present = 'Ada';
print(maybe?.length);          // null
print(maybe ?? 'default');     // default
print(present?.length);        // 3
```

**Follow-up:** Why prefer `?? 'default'` over a later `if` that checks again?

**Detail worth adding:** The later check re-opens the question the first expression already answered, and on a field it re-opens it against a value another reference may have rewritten in between — the promotion problem below. Coalescing decides once, at the point of use, which is why the modelled trace reads as a single state change rather than two ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### Null-aware chains
<!-- q: interview id="3f751e28" level="intermediate" hot="2" -->

In `profile?.address?.city`, what happens at each link when a middle value is missing — and what does not get evaluated?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The chain short-circuits at the first null: everything past it is not evaluated, because there is no value left to access on.
- Modelled evaluation counts, fresh trace: a null profile evaluates $0$ address accesses; a present profile with a null address evaluates $1$ of the $2$ links and stops; a present address evaluates $2$ and returns the city.
- The whole chain's type is nullable — the city's type with a question mark — so the result still needs `??`, a check, or another `?.` before use.
- Short-circuit is what makes the chain safe to write on partly-built data: the missing middle is a null result, not an exception with a stack somewhere else.

Fragment (written-not-run; the counts above are the model's evaluation trace):

```dart
final city = profile?.address?.city ?? 'unknown';
// profile null: 0 links evaluated. address null: 1 link evaluated.
```

**Follow-up:** The chain returns null somewhere in the middle. How do you tell which link was missing?

**Detail worth adding:** From the expression alone, you cannot — that is the chain's deliberate bargain. Debugging it means splitting the chain and checking each link, or structuring the data so the missing link is impossible. Naming the bargain — safety bought with diagnosability — is what lifts the answer above "it handles nulls" ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### The bang assertion
<!-- q: interview id="59b8b144" level="intermediate" hot="1" -->

What does `maybe!` promise, and what is the failure shape when the promise is wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The bang asserts "this isn't null" and strips the question mark — it is a claim the programmer makes, not a check the compiler performs.
- A false claim throws at runtime, at the assertion site, with the assertion as the only explanation: modelled as a raise on a null receiver, stated as a language rule.
- Sprinkling bangs to silence the compiler relocates every null-safety risk to runtime, one unjustified claim at a time.
- The honest alternatives are `??` with a sensible default, a promotion through a check, or restructuring so the value cannot be null.

Fragment (written-not-run; the throw is the stated rule, modelled):

```dart
maybe!.length;   // asserts non-null; throws if maybe is null
```

**Follow-up:** When is a bang ever the right tool?

**Detail worth adding:** When the non-null fact is real but invisible to the checker — a value assigned earlier in a flow the compiler cannot follow, say — and when you can state why, in a comment, at the site. The tell of the memorised answer is treating `!` as punctuation; the understood answer treats it as a bearing-the-cost claim, priced in crashes ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

## Promotion, modelled as type states

### Local promotion versus field promotion
<!-- q: interview id="9052488f" level="intermediate" hot="2" -->

After `if (u.name != null)`, why can you use a local's length but not the field's — and what earns the field its promotion?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A local narrows after its check: the modelled type state moves from `String?` to `String` inside the guard, so `.length` needs no assertion.
- A field of another object does not narrow — the modelled state stays `String?` — because another reference could rewrite it between your check and your use.
- The check proves a moment, not a duration, for a value somebody else owns; the local is the value this function owns for the whole block.
- Copying the field into a local `final` first earns the promotion the field never gets: copy, check the copy, use the copy — modelled length $3$ for the value `'Ada'`.

Fragment (written-not-run; the type states are the labelled model):

```dart
void show(User u) {
  final name = u.name;                 // copy the field to a local
  if (name != null) print(name.length); // promoted: String, no bang
}
```

**Follow-up:** `u` is a parameter nobody else touches in this function. Why won't the compiler promote anyway?

**Detail worth adding:** Because the rule is about what the type system can prove, not what you know about callers: a mutable field is reachable through other references by construction, aliases or not, so the narrowing is refused structurally. The copy-to-a-local idiom is the same workaround as Kotlin's, for the same aliasing reason — naming that shared mechanism is the detail that separates understanding from a memorised snippet ([[languages/09-kotlin/02-null-safety|Kotlin's null safety]]; [[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### Where promotion comes from
<!-- q: interview id="63609a56" level="intermediate" hot="1" -->

Name the ways a nullable local earns its non-null type — and what all four have in common.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A null check: after `if (name == null) return;`, the surviving path knows the value is present.
- A `return`, a `throw`, or an assertion each exit the null path at their own site — $4$ exits in the lesson's count.
- What they share is that every null-carrying path leaves the block, so inside it the compiler's knowledge is a single non-null state.
- The modelled trace is a state change, not a runtime event: nothing is checked again at runtime once the type has narrowed.

Fragment (written-not-run; the guard's surviving path is the promoted one):

```dart
void greet(String? name) {
  if (name == null) return;
  print(name.length);   // promoted — no bang needed
}
```

**Follow-up:** After an assertion exit, is the guarantee the compiler's or yours?

**Detail worth adding:** Yours. The check, return and throw exits are proved by the compiler from the code; the assertion exit is proved by you, at runtime, with a throw as the price of being wrong. Grouping all four as "exits" while separating who underwrites each is the precise answer ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### Late and lazy-once
<!-- q: interview id="b7fc6a12" level="intermediate" hot="1" -->

What does `late final` with an initialiser promise, and what happens on an early read of an unassigned `late`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `late final` with an initialiser is lazy: the initialiser runs on first access, once, and later reads return the stored value.
- Modelled load count: across $3$ reads the loader runs $1$ time — first read builds, second and third hand back the stored value.
- An unassigned `late` read before assignment throws `LateInitializationError` — a runtime promise replacing the compile-time one, with a clearer message than a null dereference.
- The genuine uses are assigned-before-use shapes — dependency injection setup, an `initState`-style window — not silencing the compiler about a value that is simply allowed to be missing.

Fragment (written-not-run; the load count $1$ across reads is the model):

```dart
late final controller = TextEditingController();  // built on first read, once
```

**Follow-up:** Why not declare the field nullable and check it everywhere instead?

**Detail worth adding:** Because that tax is paid at every use site for a value that, by the programme's own lifecycle, is always there by the time anyone reads it. `late` pays once, at first read, and moves the proof obligation to initialisation order. Reaching for it where the value genuinely may be absent is the misuse — those belong in a nullable type ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

## The wider type system

### Dynamic versus Object?
<!-- q: interview id="56ad06c3" level="intermediate" hot="1" -->

`dynamic` and `Object?` both accept anything. Why is one almost always the wrong choice?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `dynamic` disables type checking: misuse surfaces as a runtime error, at the use site, far from the declaration.
- `Object?` accepts any value including null but forces narrowing before use — the compiler stays in the loop.
- The declaration is honest in the second case: "something unknown arrives" is stated, and every use pays the narrowing tax explicitly.
- Choosing `dynamic` where `Object?` was wanted is choosing runtime errors where compile errors were available for the same input.

Fragment (written-not-run; the two declarations' checking differs by the stated rule):

```dart
dynamic x = 'anything';   // checking off — errors move to runtime
Object? y = 'anything';   // any value, but narrowing required before use
```

**Follow-up:** Is there any place `dynamic` earns its keep?

**Detail worth adding:** At genuine dynamic boundaries where the shape is unknowable and the code is written to absorb it — and even there, the narrowing discipline of `Object?` usually serves better. The interview point is the direction of travel: `Object?` moves errors earlier, `dynamic` moves them later, and later is where they cost most ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### Records
<!-- q: interview id="cafc5ccd" level="beginner" hot="1" -->

What problem do records solve, and what does `analyse([5, 5, 10])` return as a record?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Records carry multiple return values without declaring a class — a sum and a count travel together out of one call.
- Fresh modelled trace: `analyse([5, 5, 10])` should return the record $(20, 3)$ — $5 + 5 = 10$, then $10 + 10 = 20$, with length $3$ beside it.
- Destructuring reads the fields in declaration order at the call site: `final (name, age) = pair` binds both in one line.
- Named fields read by name at the use site, positional fields by position — the shape is chosen where the value is declared.

Fragment (written-not-run; the record $(20, 3)$ is the model's trace):

```dart
(int sum, int count) analyse(List<int> xs) =>
    (xs.fold(0, (a, b) => a + b), xs.length);
```

**Follow-up:** When does a record stop being the right shape and a class take over?

**Detail worth adding:** When the value needs behaviour, identity, or a constructor's invariants — [[languages/10-dart/03-classes-and-collections|lesson 03]]'s `User` territory, where equality and `copyWith` become questions a record does not answer. The capstone's log entry is deliberately a record because it is five fields and no behaviour ([[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|capstone 1]]). Records are the cheap shape; classes are the expensive one bought on purpose ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### Sealed exhaustiveness
<!-- q: interview id="b799c547" level="intermediate" hot="2" -->

A sealed family gains a fourth subclass and a `switch` keeps its original three arms. What happens, and why is that the payoff?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The `switch` is no longer exhaustive and fails to compile — $3$ arms against a $4$-case family, by the stated rule.
- Nothing at runtime is involved: the refusal is the compiler handing you the list of places to update, at build time.
- That is the payoff of sealed types: a new case cannot slip through a switch that silently produces a wrong or missing value.
- The modelled handled-set check says the same thing in the script: `{Loading, Success, Failure}` equals the $3$-case family, and falls one short the moment a fourth case exists.

Fragment (written-not-run; deleting an arm is a compile error by the stated rule):

```dart
sealed class UiState {}
class Loading extends UiState {}
class Success extends UiState { final List<Item> items; Success(this.items); }
class Failure extends UiState { final String message; Failure(this.message); }
// switch (state) with only Loading and Success arms: not exhaustive.
```

**Follow-up:** Why not just add a `default` arm and move on?

**Detail worth adding:** Because the default would swallow the new case into whatever the old code did with unknowns — precisely the silent wrong-value path sealed types exist to close. A discard arm has its place for genuinely unlisted data, as the capstone's status classes show; over a sealed family it is a deliberate surrender of the compile-time list ([[languages/10-dart/02-types-and-null-safety|note 02]]; [[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|capstone 1]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>

### Integer and double division
<!-- q: interview id="5a59f2c9" level="beginner" hot="1" -->

`int` and `double` are distinct in Dart. What do `9 / 2` and `9 ~/ 2` each produce?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `/` always produces a `double`: $9 / 2 = 4.5$ as a double, never truncated.
- `~/` is integer division: $9$ `~/` $2 = 4$ as an `int`, the fractional part discarded by the operator's definition.
- `int` and `double` are distinct types with `num` as their supertype — the result type is part of the answer, not a detail.
- Fresh modelled pairs trace the same rule: $10 / 4 = 2.5$ against $10$ `~/` $4 = 2$; [[languages/10-dart/02-types-and-null-safety|lesson 02]]'s carried pair is $7 / 2 = 3.5$ against $7$ `~/` $2 = 3$.

Fragment (written-not-run; the values are the modelled traces):

```dart
print(9 / 2);    // 4.5  (double)
print(9 ~/ 2);   // 4    (int)
```

**Follow-up:** A port from JavaScript assumes division truncates. Where does that assumption break first in Dart?

**Detail worth adding:** It breaks at the type, before any value: code expecting an `int` from `/` has the wrong type in hand, and the compiler says so at the expression. The trap for porters is not a wrong number but a wrong type silently widening a computation — $4.5$ where $4$ was assumed, propagating as a double through every downstream step ([[languages/10-dart/02-types-and-null-safety|note 02]]).

**Revise:** [[languages/10-dart/02-types-and-null-safety|Types and Null Safety]].

</details>
