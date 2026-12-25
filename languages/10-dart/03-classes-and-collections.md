---
id: 5d8c4a5f-e008-45c4-9c54-909c0c9a6169
---

# Classes and Collections

**A Dart class is your own object type, and a Dart collection holds many values — lazily, or as a literal with control flow inside it.**

## Before you start
<!-- bite: ffb8b34c-d5dd-4e81-a33f-d0b3a3161042 -->

You should already be able to read the hello and greet programs from [[languages/10-dart/01-installing-and-setting-up-dart|01 — Installing and Setting Up Dart]], and trace a nullable value through a check and a promotion, as [[languages/10-dart/02-types-and-null-safety|02 — Types and Null Safety]] left the maybe snippet doing. Named parameters with `required` appeared there as a preview; here they carry a whole class.

After this lesson you will be able to:

1. Predict the main, anonymous and const `User` constructors and the `display` getter for each.
2. Say what redirecting and factory constructors forward to, and what `extends`, `implements` and a mixin each contribute.
3. Materialise a lazy `map` or `where` with `.toList()`, and count what a literal with `if`, `for` and spread builds.
4. State Dart's identity equality rule, and which collection costs are reference shapes rather than modelled counts.

Every constructor, laziness and literal count below is modelled in Python beside the rule it illustrates; the Dart snippets are written-not-run (see "About this lesson").

## What classes and collections are
<!-- bite: 6642d507-f60a-4c4a-8895-42ec7734cdf5 -->

But what holds a bundle of values together once a programme has more than a loose name and a loose age, and what holds many such bundles at once? A class is a way of defining your own type with its own data and behaviour, and a collection is a type that holds many values, like a list or a map. Every Flutter screen and its data are built from classes and collections. This lesson covers how Dart does both, including mixins.

## Think of it like this
<!-- bite: 928a9db0-f9b6-4154-8430-c15c923498df -->

Think of a printed form with named boxes — this box for an id, that box for a name — where several different printings of the form use the same layout. Beside it, think of a recipe written as steps for a tray of bakes: the steps alone bake nothing until somebody follows them through and produces the tray. A Dart class is the form's layout, and a lazy `map` is the recipe's steps, waiting for `.toList()` to follow them.

**Where the analogy stops working.** A printed form never refuses a wrongly filled box, and a recipe does not run its steps again every time you re-read it. Dart checks the boxes at compile time, objects carry live behaviour, and a lazy iterable re-evaluates its steps on each fresh iteration until you materialise it into a list.

## Where we stopped
<!-- bite: b3e20182-cf73-429b-93c2-e9e2d9a01d74 -->

The thread so far is by name: the hello and greet programs from [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]], the maybe snippet from [[languages/10-dart/02-types-and-null-safety|lesson 02]]. This lesson promotes a User type to a full class treatment and adds standalone snippets of its own — the Mixins fragment, the Repository and FakeRepo `implements` fragment, the users collection snippet and the widget literal fragment. The originals are standalone snippets rather than files built up lesson by lesson, so no cumulative project folder is claimed and no project tree is shown; a whole programme says so and carries a `main`, and a fragment leaning on types defined elsewhere is labelled. Nothing here was run on the authoring machine: outputs are what each snippet should print or return, modelled in `scripts/diagrams/dart_course.py`.

## Terms used in this lesson
<!-- bite: 1c2a9c79-54c9-480e-a11a-3a3e02ed248b -->

1. **Class**: Your own object type, declaring fields and behaviour together under one name. `User` below is a class with an `id`, a `name`, an `age` and a `display` getter.
2. **Constructor**: The named way a class's fields get their first values when an object is created. Dart classes can have several, including named ones.
3. **Named parameter with `required`**: A parameter written in braces that the caller must supply by name: `{required this.id}`. The caller reads `User(id: '1', name: 'Ada')` and sees exactly what each value is for.
4. **`const` constructor**: A constructor whose objects are compile-time constants, canonicalised so identical constant objects are the same value. Flutter can skip rebuilding a `const` widget entirely.

## Terms used in this lesson: composition and evaluation
<!-- bite: 4e58bb48-15c5-4ccb-a61a-7a7927cf3a63 -->

5. **Mixin**: A bundle of behaviour composed onto a class with `with`, without a shared parent class. `UserRepo extends Repository with Loggable` gains `log` from the mixin.
6. **Implicit interface**: Every Dart class defines an interface of its members automatically, so any class can be `implements`-ed — handy for test fakes without a separate interface declaration.
7. **Lazy `Iterable`**: A collection pipeline like `map` or `where` that does no per-element work until it is iterated. Materialising it with `.toList()` is what produces a `List`.
8. **Identity equality**: Dart's default `==`, which compares whether two variables hold the same object, not whether their fields match. Two `User` objects with identical fields are not equal until `==` is overridden.

## Classes
<!-- bite: ea24dd8e-1162-46e8-8b4f-c07dfc09a11e -->

```dart
class User {
  final String id;
  final String name;
  int age;

  User({required this.id, required this.name, this.age = 0});   // the Flutter idiom

  User.anonymous() : id = '0', name = 'Anonymous', age = 0;      // named constructor

  const User.empty() : id = '', name = '', age = 0;              // CONST constructor
```

## Classes: the getter and `toString`
<!-- bite: bc80676c-4007-4279-9ef4-e391e9156fa4 -->

The rest of the original class, kept with it:

```dart
  String get display => name.isEmpty ? 'Anonymous' : name;      // getter

  @override
  String toString() => 'User($id, $name)';
}
```

**`this.field` in the constructor parameter list** assigns directly — no body needed. A getter computes its value on read, so `display` follows whatever `name` currently holds.

## Classes: named, required and `const`
<!-- bite: fc59d7ff-5648-4cf5-b806-434704640318 -->

**Named parameters with `required` are the dominant style**, because it's what Flutter's widget constructors use — and with a dozen optional parameters, positional arguments would be unreadable.

**`const` constructors matter more than they look.** A `const` widget is canonicalised and **Flutter can skip rebuilding it entirely**. Turn on `prefer_const_constructors` — it's a free performance win → [[mobile/frameworks/flutter/index|Flutter]].

## Step 1: predict the three User constructors
<!-- bite: cfff2a1d-4ace-4445-8bbc-33ed06ba3865 -->

Write the User class as a whole programme — the class above, unchanged — with a `main` that builds one user each way. Predict all three lines before running it:

```dart
void main() {
  print(User(id: '1', name: 'Ada').display);
  print(User.anonymous().display);
  print(const User.empty().display);
}
```

**Done when** the lines should print `Ada`, then `Anonymous`, then `Anonymous` again — the main constructor carrying the given name, the anonymous constructor supplying its fixed name, and the empty user's empty name falling back through the getter to `Anonymous`.

## Constructors: redirecting and factory shapes
<!-- bite: 9bf93eb3-eff2-4d65-b09e-21b5794d452b -->

Two further shapes reach the same fields, stated here as rules at the same depth. A **redirecting constructor** forwards to another constructor of the same class instead of initialising fields itself — a fragment leaning on the `User` class above:

```dart
User.guest() : this(id: '0', name: 'Anonymous');
```

A **factory constructor** returns an instance through a body, so it can delegate to the main constructor from data it is handed:

```dart
factory User.fromMap(Map<String, String> data) =>
    User(id: data['id'] ?? '', name: data['name'] ?? '');
```

**Done when** you can predict the guest's `toString` as `User(0, Anonymous)` — the redirect reusing the main constructor's parameter assignments — and the factory-built user from `{'id': '2', 'name': 'Kemi'}` as `User(2, Kemi)`, from the modelled map lookup, not from a run.

## Everything is an object
<!-- bite: 0cc892af-4985-4f96-9334-a20bd60bad71 -->

`int`, `bool`, functions and `null` are all objects. **There are no primitives** and no `static` classes — a top-level function is fine and idiomatic.

## Mixins
<!-- bite: 21ae1308-9ad2-46fd-a229-c8a992fece77 -->

Dart's answer to multiple inheritance — a fragment leaning on a `Repository` type defined in the next section:

```dart
mixin Loggable {
  void log(String m) => print('[$runtimeType] $m');
}

mixin Cacheable on Repository {       // only usable on Repository subclasses
  final _cache = <String, Object>{};
}

class UserRepo extends Repository with Loggable, Cacheable { }
```

**`with` composes behaviour without a hierarchy.** The `on` clause constrains where a mixin can be applied, so it can safely call the base type's members.

**Order matters** — later mixins override earlier ones.

## `abstract` and `implements`
<!-- bite: d18d0a4a-0296-4223-8859-cde41dd9a320 -->

A fragment leaning on the `User` type from the Classes section:

```dart
abstract class Repository {
  Future<User?> get(String id);
  bool exists(String id) => true;      // may have implementations
}

class FakeRepo implements Repository {  // implements = interface only, no inheritance
  @override Future<User?> get(String id) async => null;
  @override bool exists(String id) => false;    // MUST implement everything
}
```

**Every class implicitly defines an interface**, so you can `implements` any class — which is genuinely handy for test fakes without declaring a separate interface.

**`extends` inherits implementation; `implements` requires you to provide all of it.**

**Dart 3 added `sealed`, `final`, `base` and `interface` modifiers** for controlling this precisely — `sealed` is the one you'll use → [[languages/10-dart/02-types-and-null-safety|sealed classes]].

## Collections
<!-- bite: e8c848dd-43d2-4412-b7b7-2e8939f13241 -->

```dart
final list = <String>['a', 'b'];
final set  = <int>{1, 2, 3};
final map  = <String, int>{'a': 1};
```

Three literal shapes: an ordered `List`, an unordered-unique `Set` written with braces, and a `Map` written with key–value pairs. The type arguments in angle brackets say what each one holds.

## Collections: lazy pipelines
<!-- bite: 481a50a9-2f51-43ce-b7f9-2d8f64a0af63 -->

```dart
final names   = users.map((u) => u.name).toList();      // .toList() — map is LAZY
final adults  = users.where((u) => u.age >= 18).toList();
final total   = prices.fold<int>(0, (sum, p) => sum + p);
final first   = users.firstWhere((u) => u.isAdmin, orElse: () => User.anonymous());
final any     = users.any((u) => u.isAdmin);
final sorted  = [...users]..sort((a, b) => a.age.compareTo(b.age));
```

**`map` and `where` return a lazy `Iterable`, not a `List`.** Forgetting `.toList()` is the classic Dart mistake — the operation silently doesn't materialise, or re-evaluates every time you iterate.

**`firstWhere` throws if nothing matches** unless you pass `orElse`. Use `firstWhereOrNull` from `package:collection` instead — it returns null, which is almost always what you meant.

## Collections: the cascade
<!-- bite: 26b59996-aaf0-4411-a3d1-c23fefb45ca2 -->

**The cascade `..`** returns the receiver, so you can chain mutations:

```dart
final list = [...users]..sort()..removeWhere((u) => !u.isActive);
```

Each `..` call acts on the same list and hands the same list onwards, so sorted-then-filtered reads as one statement instead of two.

## Step 2: materialise a `map` and a `where`
<!-- bite: 9091944a-0294-4f4c-b0fe-f275b456c708 -->

Write the users snippet as a whole programme — a minimal stand-in type is defined here so the snippet stands alone, and the `main` follows in the next section. Predict all three printed lines before running it:

```dart
class Person {
  final String name;
  final int age;
  final bool isAdmin;
  const Person(this.name, this.age, this.isAdmin);
}
```

## Step 2, continued: the `main` that materialises
<!-- bite: 7b3d544c-63ef-474b-ac30-a2018f42a0b0 -->

```dart
void main() {
  const users = [
    Person('Ada', 36, true),
    Person('Bayo', 17, false),
    Person('Kemi', 24, false),
  ];
  final names = users.map((u) => u.name).toList();
  final adults = users.where((u) => u.age >= 18).map((u) => u.name).toList();
  final prices = [2500, 1400, 900];
  print(names);
  print(adults);
  print(prices.fold<int>(0, (sum, p) => sum + p));
}
```

**Done when** the programme should print `[Ada, Bayo, Kemi]`, then `[Ada, Kemi]` — two adults by the $age \ge 18$ test — then $4800$, the fold adding $2500 + 1400 = 3900$ and then $3900 + 900 = 4800$.

## Collections: what the shapes cost
<!-- bite: b902cb8d-26a3-4117-87eb-049a9bf061e8 -->

The modelled counts in this lesson are operation counts in Python, not Dart timings. The runtime cost shapes below are **[reference]** — stated shapes from the original notes' world, not measured here:

| Shape | Stated cost shape `[reference]` |
|---|---|
| `List<T>` | Reading a slot by position is about constant time; searching for a value walks elements until one matches |
| `Set<T>` | Membership is a hash lookup, about constant time on average, resting on `==` and `hashCode` |
| `Map<K, V>` | Reading a value by key is a hash lookup, about constant time on average, resting on the same two members |

The `==` and `hashCode` dependence is why the Equality section below matters beyond correctness: a `hashCode` that changes while an object sits in a set or a map breaks the lookup the table promises.

## Collection literals with control flow
<!-- bite: d368db56-bdb4-445e-94cd-56c312db187a -->

Unusual and heavily used in Flutter — a fragment leaning on widget types defined elsewhere:

```dart
final widgets = [
  const Header(),
  if (isLoggedIn) const ProfileTile(),          // conditional element
  for (final item in items) ItemTile(item),     // loop inside a literal
  ...extraWidgets,                              // spread
  ...?maybeNullList,                            // null-aware spread
];
```

**This is why Flutter widget trees don't need helper functions** for conditional children — it's the single most distinctive piece of Dart syntax, and it reads well once you've seen it.

## Step 3: count what a literal builds
<!-- bite: 51ccac83-dc4e-423b-9a8e-3106b4ffdce4 -->

Build the widget literal element by element in the model. Logged in, with two items, one spread element and a missing optional list:

1. **Header.** The literal starts with one element: `Header`.
2. **Conditional.** `if (isLoggedIn)` is true, so `ProfileTile` joins — $2$ elements.
3. **Loop.** `for` over two items joins `ItemTile(Jollof)` and `ItemTile(Beans)` — $4$ elements.
4. **Spread.** `...extraWidgets` contributes its one element, `Footer` — $5$ elements.
5. **Null-aware spread.** `...?maybeNullList` over a missing list contributes $0$ elements.

**Done when** your count says $5$ elements logged in — and, for the logged-out variant with one item, a `Footer` and a `Banner` spread, $1 + 1 + 1 + 1 = 4$ elements with no `ProfileTile` among them.

## Seeing the class shapes and collection counts
<!-- bite: 68030a29-882c-48ff-b85d-859f31e0c2c4 -->

One picture for both halves of the lesson: the five constructor shapes reaching the same fields, and the lazy pipeline that runs nothing until it is materialised. List, Set and Map runtime costs beyond these modelled counts are labelled reference in the table above.

![Class constructor shapes and collection counts traced: a User main constructor with required named fields, an anonymous named constructor, a const empty constructor, a redirecting guest constructor and a factory constructor from a map, beside a three-entry users list whose lazy map runs zero times before materialising to three names with two adults and a fold total of 4800, and a widget literal building five elements logged in and four logged out](images/dt-classes-collections.svg)

## `package:collection`
<!-- bite: ab7a57dc-d775-4594-9c3f-273851537fc0 -->

The standard library is thin. **Add `collection` immediately** — it provides `firstWhereOrNull`, `groupBy`, `sortedBy`, `equals` for deep comparison, and much of what Kotlin has built in.

```dart
final byCity = groupBy(users, (User u) => u.city);
```

On the modelled fixture, `groupBy` by city should give Lagos holding Ada and Kemi, and Abuja holding Bayo — $2$ keys, $3$ users between them.

## Equality
<!-- bite: c515b53f-ae6d-4f21-a9be-0e30869db200 -->

**Dart's `==` is identity by default** — two `User` objects with identical fields are not equal unless you override `==` and `hashCode`.

**Nobody writes those by hand.** Use **`freezed`** (code generation) or **`equatable`**. This is the most-felt consequence of Dart lacking `data class` → [[languages/10-dart/06-tooling-and-codegen|code generation]].

## Key insight
<!-- bite: 46e2eb30-ad44-4a8c-ae57-878ee0408732 -->

**Dart's object model is conventional; what's distinctive is the collection syntax** — lazy `Iterable`s that need `.toList()`, cascades, and control flow inside literals. That last one is why Flutter's declarative widget trees read cleanly, and it's the piece of Dart most worth internalising early.

## Worked example 1: the constructors, field by field
<!-- bite: 37f708f2-1de8-4269-9f6b-7a637788e194 -->

Trace each constructor from Step 1 and the redirecting shape, one assignment per line:

1. **Main.** `User(id: '1', name: 'Ada')` — `id` is `'1'`, `name` is `'Ada'`, and `age` takes its default $0$. `display` reads the name: `Ada`. `toString` gives `User(1, Ada)`.
2. **Anonymous.** `User.anonymous()` — the initializer list sets `id` to `'0'`, `name` to `'Anonymous'`, `age` to $0$. `display` reads `Anonymous`.
3. **Const empty.** `const User.empty()` — `id` is the empty string, `name` is empty, `age` is $0$, and identical const values are canonicalised to one. `display` sees an empty name and returns `Anonymous`.
4. **Redirecting guest.** `User.guest()` forwards to the main constructor with `id: '0'`, `name: 'Anonymous'` — the same fields as the anonymous shape, reached by forwarding instead of initializing.
5. **Factory from a map.** `User.fromMap({'id': '2', 'name': 'Kemi'})` — the body builds through the main constructor: `User(2, Kemi)`.

**Answer:** `Ada`, `Anonymous`, `Anonymous` from the three printed getters — and five shapes, from five constructor kinds, landing on the same three fields.

## Worked example 2: laziness, counted
<!-- bite: e34afb42-6f1a-4959-8be0-682fd0f5b0e9 -->

Model `users.map((u) => u.name)` over the three-entry fixture, one stage per line:

1. **Build the pipeline.** `map` is called and a lazy `Iterable` exists. The name closure has run $0$ times — three users are waiting, none has been visited.
2. **Materialise.** `.toList()` iterates: the closure runs once for Ada, once for Bayo, once for Kemi — $3$ runs — and the list `[Ada, Bayo, Kemi]` now exists.
3. **Iterate again without a list.** A second pass over the unmaterialised pipeline re-runs the closure $3$ more times: $6$ runs in total, producing the same names again.

**Answer:** $0$ runs before materialising, $3$ to build the list, $6$ after a wasteful second pass — the re-evaluation the classic forgetting-`.toList()` mistake silently pays for. The filtered case counts the same way: `where` by age $\ge 18$ keeps Ada and Kemi, $2$ of $3$.

## Worked example 3: the literal and the groupBy, element by element
<!-- bite: 7876f808-2c97-4b91-af7b-32d0ef526184 -->

1. **Literal, logged in.** Header ($1$), conditional tile ($1$, logged in), loop over two items ($2$), spread footer ($1$), null-aware spread over a missing list ($0$): $1 + 1 + 2 + 1 + 0 = 5$ elements, counted one addition at a time in Step 3.
2. **Literal, logged out.** No conditional tile; one loop item; footer and banner spread: $1 + 1 + 1 + 1 = 4$ elements.
3. **`groupBy` by city.** Lagos collects Ada, then Kemi; Abuja collects Bayo. The result holds $2$ keys — Lagos with $2$ users, Abuja with $1$ — and $2 + 1 = 3$ users in total, every user accounted for exactly once.
4. **Fold check.** `prices` $[2500, 1400, 900]$ folds to $2500 + 1400 = 3900$, then $3900 + 900 = 4800$.

**Answer:** $5$ and $4$ literal elements, $2$ city groups holding Ada, Kemi and Bayo between them, and a fold total of $4800$.

## The Dart in this lesson
<!-- bite: 9020d2ed-2c97-4076-8e98-52319211f0ad -->

1. **Constructors**: the main constructor takes `required` named parameters with defaults; named constructors like `anonymous` and `const empty` initialize the same fields differently; a redirecting constructor forwards to another constructor, and a factory constructor returns an instance built through a body.
2. **`const` and fields**: `this.field` parameters assign directly with no body; a `const` constructor canonicalises its objects so Flutter can skip rebuilding the widget.
3. **Composition**: `extends` inherits implementation, `with` mixes in behaviour such as `Loggable`, and `implements` takes only the implicit interface — every member provided by hand, which is what makes test fakes cheap.
4. **Lazy collections**: `map` and `where` return a lazy `Iterable` that runs its closures $0$ times until iterated; `.toList()` materialises it, and forgetting to does not fail loudly — it re-evaluates on every pass.
5. **Literal control flow**: `if`, `for`, spread `...` and null-aware spread `...?` inside a list literal build Flutter widget trees without helper functions.
6. **Equality**: `==` is identity by default, so equal fields do not mean equal objects until `==` and `hashCode` are provided — by `freezed` or `equatable`, not by hand.

## Common pitfalls and traps
<!-- bite: f879c83b-c348-4c84-864f-9b4d5974c26f -->

1. **Forgetting `.toList()` after `map` or `where`.** The pipeline is a lazy `Iterable`: nothing materialises, and every fresh iteration re-runs the closures. Materialise at the point the values are needed, and the count is paid once.
2. **Calling `firstWhere` with no match in sight.** Without `orElse` it throws when nothing matches. `firstWhereOrNull` from `package:collection` returns null instead, which is almost always what was meant.
3. **Expecting `==` to compare fields.** Two `User` objects with identical `id`, `name` and `age` are still not equal by default. Override `==` and `hashCode` — or generate them with `freezed` or `equatable`.
4. **Half-implementing an interface.** `implements` gives you the implicit interface and nothing else: every member must be provided, unlike `extends`, which inherits what the parent already has.
5. **Applying a mixin to the wrong base.** A mixin with an `on` clause such as `Cacheable on Repository` only fits subclasses of that base. Outside it, the mixin cannot safely use the members it was written against.

## Check your understanding
<!-- bite: 61a18f40-d157-4052-bb11-fc04ee2729e3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="67350bf3" -->
   `final names = users.map((u) => u.name);` with no `.toList()`. What is `names`?

   - [ ] A `List` of the three names, built immediately
   - [x] A lazy `Iterable` — the name closure has run $0$ times and nothing is materialised yet
   - [ ] A compile error, because `map` needs a list

   <details><summary>Answer</summary>

   A lazy `Iterable`. `map` and `where` do no per-element work until iterated; `.toList()` is what produces the list, and forgetting it means the work silently does not happen — or happens again on every pass.

   </details>

2. <!-- q: exact id="6be2fcc7" answer="4800" -->
   `prices.fold<int>(0, (sum, p) => sum + p)` over `[2500, 1400, 900]`. What total should the fold produce?

   <details><summary>Answer</summary>

   $4800$ — $2500 + 1400 = 3900$, then $3900 + 900 = 4800$, built one addition at a time.

   </details>

3. <!-- q: gap id="f5625816" answers="identity" -->
   Dart's `==` is ___ equality by default: two `User` objects with identical fields are not equal unless `==` and `hashCode` are overridden.

   <details><summary>Answer</summary>

   Identity. The comparison asks whether both variables hold the same object, which is why value equality has to be provided deliberately — or generated by `freezed` or `equatable`.

   </details>

4. <!-- q: mcq id="57ba36c2" -->
   `FakeRepo implements Repository` gives the fake which of these?

   - [ ] The parent's field values and method bodies, inherited
   - [x] The interface only — every member, `get` and `exists` included, provided by the fake itself
   - [ ] A mixin, composed in with `with`

   <details><summary>Answer</summary>

   The interface only. `extends` inherits implementation; `implements` requires you to provide all of it — which is exactly why a fake can differ from the real repository in the members it chooses to fake.

   </details>

5. <!-- q: open id="86fcd775" -->
   Why does a second iteration of an unmaterialised `map` cost more than iterating the list built from it?

   <details><summary>Answer</summary>

   Model answer: the lazy `Iterable` holds steps, not results, so each fresh iteration re-runs the closure once per element — $3$ runs for the modelled three users, twice over for two passes. The materialised list already holds the three names, so iterating it re-runs nothing.

   </details>

6. <!-- q: exact id="e433ddd4" answer="Anonymous" -->
   `const User.empty().display` — the empty user's name is the empty string. What should the getter return?

   <details><summary>Answer</summary>

   `Anonymous` — the getter's empty-name branch. The main constructor's `Ada` and the anonymous constructor's own name are the contrasting cases in Step 1.

   </details>

## Check your understanding: worked problems
<!-- bite: 5a635130-68d2-4cc1-a446-9de2b96d47e5 -->

1. <!-- q: exact id="c8e010df" answer="2" -->
   `users.where((u) => u.age >= 18).toList()` over Ada at $36$, Bayo at $17$ and Kemi at $24$. How many users should the list hold?

   <details><summary>Answer</summary>

   $2$ — Ada and Kemi pass the age test; Bayo at $17$ does not.

   </details>

2. <!-- q: exact id="746cf5f8" answer="5" -->
   A widget literal builds: one header, one conditional tile while logged in, two loop items, one spread footer, and a null-aware spread over a missing list. How many elements should it hold?

   <details><summary>Answer</summary>

   $5$ elements — $1 + 1 + 2 + 1 + 0$: the conditional and spread arms each contribute what their condition allows, and the null-aware spread contributes nothing.

   </details>

3. <!-- q: exact id="a403af26" answer="2" -->
   `groupBy(users, (u) => u.city)` over Ada and Kemi in Lagos and Bayo in Abuja. How many keys should the result hold?

   <details><summary>Answer</summary>

   $2$ keys — Lagos holding $2$ users and Abuja holding $1$ — with all $3$ users accounted for exactly once.

   </details>

4. <!-- q: open id="1e2f2311" -->
   A cascade sorts a copied users list and then removes inactive users, over Ada (active), Bayo (active) and Kemi (inactive), sorted by age. Predict the names left, in order, and say what the cascade returned.

   <details><summary>Answer</summary>

   Model answer: sorted by age the copy is Bayo, Kemi, Ada; removing the inactive drops Kemi, leaving Bayo then Ada. The cascade returns the receiver itself, so the chained calls mutate and hand back the one list rather than building intermediate results.

   </details>

## Practice — independent task
<!-- bite: 7ba201b5-ccbb-4001-924e-dd5008b38b03 -->

1. In the Step 2 programme, change one age so the adult list changes. Predict the new line before running, and say how many closure runs the materialisation should take.
2. Build a widget literal of your own with a conditional element switched off and a null-aware spread over a present list. Predict its element count before running, then compare.

**Done when** both predictions match what the programmes should print — the materialised names and the $2$-adult count following your age change, the literal count following your arms — and you can say why the list from step 1 paid its closure runs exactly once.

## Tradeoffs, limits and extensions
<!-- bite: 31367922-f5e4-4e73-8653-7b53298082a0 -->

Laziness trades a surprise for a saving: pipelines cost nothing until iterated, and cost again on every pass until materialised, which is why `.toList()` at the point of need is the standing rule. Mixins trade a hierarchy for composition, bounded by their `on` clause and ordered so later mixins win. `implements` trades inheritance for flexibility — cheap fakes, duplicated members — and is the reason every class carries an implicit interface. The List, Set and Map cost shapes in the table above stay **[reference]** beyond the modelled operation counts: hash-based shapes rest on `==` and `hashCode`, and identity equality means that contract is yours to provide, by hand-written overrides or by `freezed` and `equatable` generation. Nothing in this lesson measures a Dart runtime cost.

## Before moving on
<!-- bite: c11ca7b0-3f80-493c-93a1-2eb92cfb6f94 -->

The User class now constructs five ways and reads its display name the same way back, the lazy pipelines materialise on demand, and the literal builds its conditional children without helper functions. One property of the runtime all of that has quietly assumed remains: a single thread of execution per isolate, which is why background work needs its own model rather than a lock.

**Next:** [[languages/10-dart/04-async-and-isolates|04 — Async and Isolates]]. A single-threaded event loop with no locks and no data races, and isolates for CPU work that would freeze the interface.

## Related
<!-- bite: 905df4d5-2206-4945-b121-6170ca2ee06e -->
- [[languages/10-dart/02-types-and-null-safety|types and null safety]]
- [[languages/10-dart/06-tooling-and-codegen|codegen]] — `freezed`, and why you need it
- [[mobile/frameworks/flutter/index|Flutter]] — where the collection syntax pays off

## About this lesson
<!-- bite: 79e63167-989b-481f-907d-22177ad9162c -->

- **Not run yet:** no Dart or Flutter toolchain exists on the authoring machine (one bounded recheck: `which dart flutter` found nothing; `/opt/flutter/bin/dart`, `~/flutter/bin/dart`, `~/.pub-cache/bin/dart` and `/usr/lib/dart/bin/dart` do not exist; nothing was installed or downloaded), so the User programme, the Step 2 programme and every trace above are what they should print or return, modelled in `scripts/diagrams/dart_course.py` (the `display` getter returning `Ada` for the main user and `Anonymous` for the anonymous and empty shapes; a lazy `map` running its closure $0$ times before materialising, $3$ times to build the list and $6$ across a second unmaterialised pass; adults counting $2$ of $3$; a fold total of $4800$; widget literals building $5$ elements logged in and $4$ logged out; `groupBy` giving Lagos $2$ users and Abuja $1$) — asserted there before drawing, not observed Dart behaviour. Constructor canonicalisation for `const`, mixin override order and identity equality are stated as language rules. List, Set and Map runtime costs beyond the modelled counts are labelled `[reference]` in the table above, not measured. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]–[[languages/10-dart/03-classes-and-collections|lesson 03]]'s risks, ahead of any `package:collection` check.
- **Level:** Intermediate. Part of [[languages/10-dart/index|the Dart subject]]: the object model, and the collection idioms Flutter code is built from. This subject stays deliberately shorter because Dart holds few surprises for anyone who knows Java, C#, Kotlin, Swift or TypeScript, and the Flutter and mobile framework material lives in the mobile track — so `const` widget behaviour, `freezed` and `package:collection` depth stays bounded to what the snippets above state. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Dart subject's pre-conversion lesson 03 notes and subject page (reference, Aug 2026).
