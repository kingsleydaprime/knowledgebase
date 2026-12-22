---
id: 1344b2b0-1aaa-4798-9b39-11301699403c
---

# Generics

**Generics are compile-time type parameters: `List<String>` is checked by `javac` as a list of Strings, then erased to a plain `List` before the JVM ever sees it.**

## Before you start
<!-- bite: 7c340f46-9396-4686-87bb-3cefb3293e07 -->

You need [[languages/01-java/01-language/03-oop|03 — OOP]] — classes, interfaces, `Comparable`, and the `equals`/`hashCode` contract — and the collections vocabulary will help but is not required: `List<String>` and `Map<String, SubscriptionRecord>` have been written on sight since the Fundamentals lesson. You should be able to say what a type parameter in `Comparable<T>` is already doing in the OOP lesson's `compareTo` signature.

After this lesson you will be able to:

1. Author a generic class and a generic method, inferring type parameters from arguments, and state the naming convention for `T`, `E`, `K`, `V`, `R`.
2. Read and write a bounded type parameter `<T extends Comparable<T>>`, and say which methods the bound unlocks.
3. Apply the PECS rule — Producer `extends`, Consumer `super` — by compiling the accepting programmes and reading the real diagnostics of the refusing ones.
4. Explain invariance: why `List<Number>` refuses an `ArrayList<Integer>`, and why wildcards are the escape hatch.
5. State what type erasure removes — runtime element types, `new T()`, generic arrays, `instanceof List<String>` — and what it costs: nothing at runtime, and no reflection recovery afterwards.

Study route: the pre-generics problem first, then authored generics, bounds, wildcards with their failing programmes side by side, and erasure last.

## What generics are
<!-- bite: b6c09a99-5323-49bf-804b-2e0f9e5d34db -->

Before generics, a collection held `Object` and every value came back out untyped, needing a cast you wrote yourself — and a wrong cast waited politely until runtime to blow up. But what if the container could say what it holds, once, in its type? That is a **type parameter**: `<T>` stands for "a type to be filled in", `List<String>` means a list whose element type is `String`, and `javac` enforces it while it still can — at compile time. The JVM then runs the erased, unparameterised code. This lesson authors generic classes and methods, bounds them, opens them with wildcards, and finishes with what erasure takes away.

## Think of it like this
<!-- bite: 72182b48-421c-4e47-8969-c83fd88ba2d3 -->

Think of a labelled shipping box. The old way is a plain cardboard box labelled only "contents": you may pack shoes or plates, nothing checks, and at the other end someone opens it and discovers — by breaking — whether what came out matches what the label implied. Generics prints the contents on the label at packing time: `Box<String>` can only be packed with strings, the packer is refused instantly for trying to force a plate in, and the opener reads the exact contents off the label with no surprise.

**Where the analogy stops working.** The printed label is removed before shipping. At runtime the JVM sees a plain box — `List<String>` and `List<Integer>` are the same `ArrayList` class, printed `true` in Worked example 1 — so nothing downstream can ask the box what it was labelled for, instantiate the label type, or test for it. The label did all its work at packing time, which is compile time. Every consequence in the erasure bite is that one sentence, unfolded.

## Where we stopped
<!-- bite: 0ad54c21-e011-447b-bbb5-463ba1f29186 -->

This is a standalone topic lesson: section 01 has no single threaded project, and the real-project spine is section 06, Applied Systems. No project tree grows here. The programmes are standalone scratch files — `GenericsCheck`, `WildcardCheck` — tied to the SIWES projects exactly where the original notes tie them: the projects used generic *collections* (`List<Transaction>`, `Map<String, SubscriptionRecord>`, `ConcurrentHashMap.newKeySet()`) constantly but never *authored* a generic type or method. So the collection usages are real `[reference — barely exercised]` material, the authored-generics examples are illustrative, and every complete programme below is run-verified as stated in About this lesson.

## Terms used in generics
<!-- bite: 37df99d7-ae8f-410c-9385-c40b02a9908f -->

1. **Type parameter**: A placeholder type in a declaration — `<T>` in `Box<T>` — filled in at each use. `Box<Transaction>` is `Box` with `T` filled in as `Transaction`.
2. **Type inference and the diamond**: `new ArrayList<>()` leaves the type to be inferred from the left-hand side. `List<String> list = new ArrayList<>();` needs no explicit `String` on the right.
3. **Bound**: `<T extends Comparable<T>>` constrains `T` to subtypes of `Comparable<T>`. The bound is what lets generic code call that supertype's methods.
4. **Wildcard**: `? extends Number` or `? super Integer` in a parameter type — "some subtype of `Number`" or "some supertype of `Integer`", with the exact type deliberately unknown. `<?>` is some unknown type at all.
5. **Invariance**: `List<Integer>` is not a subtype of `List<Number>` in Java, however `Integer` relates to `Number`. Parameterised types are invariant unless a wildcard says otherwise — this one word explains most wildcard error messages.

## Terms used in generics: continued
<!-- bite: b4b9c052-f2a0-4192-9ab1-96006852c2b3 -->

6. **PECS**: Producer `extends`, Consumer `super`. Reading from a collection wants `? extends`; writing into one wants `? super`. The wildcard tells the compiler which direction is safe.
7. **Type erasure**: The compiler checks generic types, then erases them. At runtime `List<String>` and `List<Integer>` are both just `List` — the parameter does not exist for the JVM.
8. **Raw type**: A generic type used without parameters, `List` for `List<E>`. Raw types compile with warnings (`[rawtypes]`, `[unchecked]` under `-Xlint`) and opt out of the checking generics exist to provide.
9. **Capture**: When the compiler reads `? extends Number`, it internally names the unknown type a fresh captured variable — which is why a refusal message says `CAP#1 extends Number from capture of ? extends Number`. The capture is the unknown type, given a name for the duration of the check.

## The problem generics solve
<!-- bite: bd915c26-0e9e-49d9-b740-6d857f2402a7 -->

Before generics (Java 5), collections held `Object`, so everything came out untyped and needed casting — and a wrong cast blew up at runtime, not compile time:

```java
List list = new ArrayList();
list.add("hello");
String s = (String) list.get(0);   // manual cast, and nothing stops list.add(42)
```

Generics move that type check to **compile time**. `List<String>` means "a list of Strings," enforced by the compiler, with no casts and no runtime surprise:

```java
List<String> list = new ArrayList<>();   // <> = the diamond operator, type inferred from the left
list.add("hello");
String s = list.get(0);                   // no cast; list.add(42) won't compile
```

## The problem generics solve: the refusal, captured
<!-- bite: f7ed5cf2-407c-438d-bf13-bf3fa952f095 -->

The refusal is real and was captured. Adding an `int` to a `List<String>` fails to compile (`javac 21.0.13`, trimmed):

```text
FailListAddInt.java:8: error: incompatible types: int cannot be converted to String
        list.add(42);
                 ^
1 error
```

## The problem generics solve: raw-type warnings
<!-- bite: 323e98aa-1e9f-4329-8e29-b1c555c7e63b -->

And the raw version's warnings are real too. The same raw shape without any suppression, compiled with `javac -Xlint:rawtypes -Xlint:unchecked`, gives three warnings (trimmed to the first of each kind):

```text
RawWarningCheck.java:6: warning: [rawtypes] found raw type: List
        List list = new ArrayList();
        ^
  missing type arguments for generic class List<E>
RawWarningCheck.java:7: warning: [unchecked] unchecked call to add(E) as a member of the raw type List
        list.add("hello");
                ^
3 warnings
```

That raw programme compiles and prints `hello` — the warnings are the compiler telling you the check was skipped. What it skipped becomes visible the moment an `int` joins the list; the runtime version is run in the intentional-failure bite below.

## Generic classes and methods
<!-- bite: da9c1432-9d0c-4e28-a2ef-153596333780 -->

A **type parameter** (`<T>`) lets a class or method work over any type while staying type-safe. This is the whole reason one `ArrayList` implementation serves every element type:

```java
public class Box<T> {
    private T value;
    public void set(T value) { this.value = value; }
    public T get() { return value; }
}
Box<Transaction> box = new Box<>();   // T is Transaction here
```

A **generic method** declares its own type parameter before the return type — the compiler infers it from the arguments:

```java
public static <T> T firstOrNull(List<T> items) {
    return items.isEmpty() ? null : items.get(0);
}
String s = firstOrNull(List.of("a", "b"));   // T inferred as String
```

## Generic classes and methods: several type parameters
<!-- bite: 74a36a73-614a-47fe-b69d-4bce9cfe324f -->

A class can declare **several type parameters** at once — the comma-separated form behind `Map<K, V>` and `Pair`-like carriers:

```java
public class Pair<T, U> {                 // two independent type parameters
    private final T first;
    private final U second;
    public Pair(T first, U second) { this.first = first; this.second = second; }
    public T first()  { return first; }
    public U second() { return second; }
}
Pair<String, Double> product = new Pair<>("Apple", 0.50);   // T=String, U=Double
```

Convention: `T` (type), `E` (element), `K`/`V` (key/value), `R` (result), and `U`/`S` for a second/third type after `T`.

## Bounded type parameters
<!-- bite: 26b41be9-4d5d-43c2-9bcd-f65e73b5e583 -->

`<T extends SomeType>` constrains `T` to a subtype, which unlocks that type's methods inside the generic code. `extends` here means "is a subtype of," and works for both classes and interfaces:

```java
public static <T extends Comparable<T>> T max(List<T> items) {
    T best = items.get(0);
    for (T item : items) if (item.compareTo(best) > 0) best = item;  // compareTo available because of the bound
    return best;
}
```

Without the bound, `T` is effectively `Object` and you couldn't call `compareTo`.

## Worked example 1: a generic box, a pair, inference and a bounded max
<!-- bite: b84da0f2-7dba-450e-a4c2-4396ffb707e0 -->

**Step 1** — save as `GenericsCheck.java` and run it. `Box<T>` and `Pair<T, U>` are authored generic classes; `firstOrNull` infers `T` from its argument with no type written anywhere near the call; `max` uses the `Comparable` bound to call `compareTo` on a type it has never met:

```java
import java.util.List;

class Box<T> {
    private T value;
    public void set(T value) { this.value = value; }
    public T get() { return value; }
}

class Pair<T, U> {
    private final T first;
    private final U second;
    public Pair(T first, U second) { this.first = first; this.second = second; }
    public T first() { return first; }
    public U second() { return second; }
}

class Txn implements Comparable<Txn> {
    private final String id;
    private final double amount;
    Txn(String id, double amount) { this.id = id; this.amount = amount; }
    public double getAmount() { return amount; }
    @Override public int compareTo(Txn other) { return Double.compare(this.amount, other.amount); }
    @Override public String toString() { return id + ":" + amount; }
}

public class GenericsCheck {
    public static <T> T firstOrNull(List<T> items) {
        return items.isEmpty() ? null : items.get(0);
    }

    public static <T extends Comparable<T>> T max(List<T> items) {
        T best = items.get(0);
        for (T item : items) if (item.compareTo(best) > 0) best = item;
        return best;
    }

    public static void main(String[] args) {
        Box<String> box = new Box<>();
        box.set("hello");
        System.out.println("box=" + box.get());

        Pair<String, Double> product = new Pair<>("Apple", 0.50);
        System.out.println("pair first=" + product.first() + " second=" + product.second());

        String s = firstOrNull(List.of("a", "b"));
        Integer none = firstOrNull(List.of());
        System.out.println("firstOrNull=" + s + " empty=" + none);

        Txn biggest = max(List.of(new Txn("T2", 20), new Txn("T1", 30), new Txn("T3", 5)));
        System.out.println("max=" + biggest);
        System.out.println("max strings=" + max(List.of("apple", "pear", "fig")));

        List<String> a = new java.util.ArrayList<>();
        List<Integer> b = new java.util.ArrayList<>();
        System.out.println("erasure same class? " + (a.getClass() == b.getClass()) + " class=" + a.getClass().getName());
    }
}
```

It printed `box=hello`, `pair first=Apple second=0.5`, `firstOrNull=a empty=null` — `T` inferred as `String` at the first call and as `Integer` at the second, with the empty list returning `null` — then `max=T1:30.0` for the transactions and `max strings=pear`, the same bounded method serving both. The last line printed `erasure same class? true class=java.util.ArrayList`: at runtime both lists are the one erased class.

**Done when** you can say what `T` was in each of the three `max`/`firstOrNull` calls before running, and why `max` compiles at all when `firstOrNull`'s body could not call `compareTo`.

## Wildcards — `? extends` vs `? super`
<!-- bite: 5e0e82b2-9dbd-4467-852e-b24ebc12edff -->

Wildcards appear in method *parameters* to accept a family of parameterizations. The guiding rule is **PECS — Producer `extends`, Consumer `super`**:

```java
// Producer: you READ T out of it → use ? extends T
double sum(List<? extends Number> nums) {          // accepts List<Integer>, List<Double>, ...
    double total = 0;
    for (Number n : nums) total += n.doubleValue();  // reading is safe
    // nums.add(...) is NOT allowed — the compiler can't know the exact element type
    return total;
}

// Consumer: you WRITE T into it → use ? super Integer
void addInts(List<? super Integer> sink) {          // accepts List<Integer>, List<Number>, List<Object>
    sink.add(1);                                     // writing an Integer is safe
    // reading gives back Object — the exact type is unknown
}
```

## Wildcards: why the asymmetry
<!-- bite: e7e7c984-f27a-4f9f-a4dd-0a5b9a38ea87 -->

Why the asymmetry: with `? extends Number` you know every element *is at least* a `Number` (safe to read as `Number`) but not the exact subtype (unsafe to add). With `? super Integer` you know the list *accepts at least* `Integer` (safe to add) but reading yields only `Object`. An **unbounded** `<?>` means "some unknown type" — read-only as `Object`, useful when the type genuinely doesn't matter (`List<?> anything`).

## Wildcards: the refusals, run to capture them
<!-- bite: 092dbc17-85fe-43ce-96c9-7937bb96051d -->

Each direction of PECS has a compiler refusal behind it, and all three were run complete. First, **invariance** itself — generics are invariant, so this does not compile even though every `Integer` is a `Number`:

```text
FailInvariance.java:6: error: incompatible types: ArrayList<Integer> cannot be converted to List<Number>
        List<Number> numbers = new ArrayList<Integer>();
                               ^
1 error
```

Second, adding into a producer. `nums.add(1)` inside `sum(List<? extends Number>)` is refused because the compiler cannot know the captured element type (`CAP#1`), trimmed:

```text
FailWildcardAdd.java:5: error: incompatible types: int cannot be converted to CAP#1
        nums.add(1);
                 ^
  where CAP#1 is a fresh type-variable:
    CAP#1 extends Number from capture of ? extends Number
1 error
```

## Wildcards: the refusals: reading a consumer
<!-- bite: 0dfba773-141f-4c8b-ac65-756652caa945 -->

Third, reading out of a consumer as the exact type. `Integer first = sink.get(0);` inside `addInts(List<? super Integer>)` is refused the mirror way, trimmed:

```text
FailWildcardRead.java:6: error: incompatible types: CAP#1 cannot be converted to Integer
        Integer first = sink.get(0);
                                ^
  where CAP#1 is a fresh type-variable:
    CAP#1 extends Object super: Integer from capture of ? super Integer
1 error
```

Read the capture lines as the compiler thinking aloud: `? extends Number` becomes a fresh unknown type that *extends* `Number` — readable as `Number`, writable with nothing, because an `Integer` is not necessarily that unknown subtype. `? super Integer` becomes a fresh unknown that is a supertype of `Integer` — writable with `Integer`, readable only as `Object`, because the sink might be a `List<Number>` whose elements the compiler will only promise as objects.

## Worked example 2: PECS, accepting and reading back
<!-- bite: fcbca0f5-2f18-42f9-9ea4-fbe6e8899aea -->

**Step 2** — save as `WildcardCheck.java` and run it. `sum` reads producers of any `Number` subtype; `addInts` writes into sinks of `Integer`, `Number` or `Object`; the read-back line shows what statically comes out of a `super` sink:

```java
import java.util.ArrayList;
import java.util.List;

public class WildcardCheck {
    static double sum(List<? extends Number> nums) {
        double total = 0;
        for (Number n : nums) total += n.doubleValue();
        return total;
    }

    static void addInts(List<? super Integer> sink) {
        sink.add(1);
        sink.add(2);
    }

    static void printAll(List<?> anything) {
        for (Object o : anything) System.out.print(o + " ");
        System.out.println();
    }

    public static void main(String[] args) {
        System.out.println("sum integers=" + sum(List.of(1, 2, 3)));
        System.out.println("sum doubles=" + sum(List.of(1.5, 2.5)));

        List<Integer> ints = new ArrayList<>();
        List<Number> numbers = new ArrayList<>();
        List<Object> objects = new ArrayList<>();
        addInts(ints);
        addInts(numbers);
        Object readBack = numbers.get(0);
        addInts(objects);
        System.out.println("ints sink=" + ints);
        System.out.println("numbers sink=" + numbers + " readBack class=" + readBack.getClass().getSimpleName() + " value=" + readBack);
        System.out.println("objects sink=" + objects);

        printAll(List.of("a", 1, true));
    }
}
```

It printed `sum integers=6.0` and `sum doubles=4.0` — $1 + 2 + 3 = 6$ and $1.5 + 2.5 = 4$, one `doubleValue()` at a time. All three sinks printed `[1, 2]`: `List<Integer>`, `List<Number>` and `List<Object>` each accepted into `List<? super Integer>`. The read-back declared `Object readBack` — the only honest static type out of a super sink — while its runtime class printed `Integer` with value `1`: the object really is an `Integer`, but the compiler promised only `Object`, and the code may rely only on the promise. The unbounded `printAll` printed `a 1 true`.

**Done when** you can say, for each of the three failing programmes above, which single direction — read or write — the compiler refused, and which PECS half a fix would use.

## Seeing the PECS rule
<!-- bite: 656d77fc-b09b-40fa-8345-0ccc080def37 -->

The two directions as one picture: read from `? extends` (adds refused, sums $6.0$ and $4.0$ measured), write into `? super` (all three sinks hold $[1, 2]$ measured, reads back only `Object`).

![The PECS wildcard rule pictured from the lesson run: a producer read through question mark extends Number accepts lists of Integer and Double and sums to 6.0 and 4.0 but refuses any add, while a consumer written through question mark super Integer accepts Integer, Number and Object sinks each holding 1 2 but reads back only Object](images/java-pecs.svg)

## Type erasure — what generics are *not*
<!-- bite: 416876f6-5b3f-4733-9e1d-e957caa3d285 -->

Generics are a **compile-time** feature. The compiler checks types, then **erases** them — at runtime `List<String>` and `List<Integer>` are both just `List`. This has hard consequences worth knowing:

```java
List<String> a = new ArrayList<>();
List<Integer> b = new ArrayList<>();
a.getClass() == b.getClass();     // true — both are just ArrayList at runtime

// You cannot do any of these, because the type isn't there at runtime:
if (obj instanceof List<String>) { }   // compile error
T value = new T();                       // can't instantiate a type parameter
T[] array = new T[10];                   // can't create a generic array
```

## Type erasure: the refusals, run
<!-- bite: 75dff040-e9dc-4b95-9118-e7630c5ddc29 -->

All three refusals were run in one file; `javac` reported the first two (trimmed, two errors in total):

```text
FailErasure.java:4: error: unexpected type
    T make() { return new T(); }
                          ^
  required: class
  found:    type parameter T
FailErasure.java:10: error: Object cannot be safely cast to List<String>
        if (obj instanceof List<String>) {
            ^
2 errors
```

## Type erasure: zero cost, no recovery
<!-- bite: 2381277a-54ff-448d-857d-0100b58fb626 -->

Erasure is why generics add zero runtime cost (no specialized classes per type, unlike C++ templates) — but also why reflection can't recover the element type of a `List`, and why you occasionally pass a `Class<T>` token when a method genuinely needs the runtime type. It's the single most common "gotcha" source in Java generics, and a frequent interview question.

## Type erasure: the raw-type failure at runtime (intentional failure)
<!-- bite: b4fd7850-91c4-4ee0-8069-67a06bfc3b45 -->

**Step 3** — the pre-generics programme, run to ground. Save as `FailRawCast.java`. It compiles (the warnings are suppressed here, which changes nothing at runtime) and then throws where the cast finally checks what the compiler was never told:

```java
import java.util.ArrayList;
import java.util.List;

public class FailRawCast {
    @SuppressWarnings({"rawtypes", "unchecked"})
    public static void main(String[] args) {
        List list = new ArrayList();
        list.add("hello");
        list.add(42);
        String s = (String) list.get(1);
        System.out.println(s);
    }
}
```

Trimmed real output:

```text
Exception in thread "main" java.lang.ClassCastException: class java.lang.Integer cannot be cast to class java.lang.String (java.lang.Integer and java.lang.String are in module java.base of loader 'bootstrap')
	at FailRawCast.main(FailRawCast.java:10)
```

That single exception is the whole motivation of the lesson: the raw list accepted the `Integer`, the cast at retrieval discovered it at runtime, and generics exist to move exactly this check to the `list.add(42)` line at compile time — where Worked example 1's `List<String>` version is refused before running at all.

**Done when** you can point at the line that should have been refused (`list.add(42)` into a `List<String>`) and name the compile-time check that refuses it in the generic version.

## Where this shows up in real code
<!-- bite: 19f436a1-828a-470c-beed-4ff86dee64a8 -->

Every collection is generic (`Map<String, SubscriptionRecord>`), every stream carries a type (`Stream<Transaction>`), and `Optional<T>`, `CompletableFuture<T>`, and `Comparable<T>` are all generic. You'll *read* generic signatures far more than you write them — the payoff of this file is being able to read `Map<String, ? extends List<Transaction>>` without flinching, and knowing why `list.add(x)` sometimes won't compile against a wildcard.

Read that payoff example one piece at a time: `Map<String, ? extends List<Transaction>>` is a map from `String` keys to values that are *some* `List<Transaction>` subtype — the key type is pinned, the value type is a producer wildcard, so you may read transactions out of each value list but must not add to it. Every refusal in the wildcard bite above is that sentence with the direction flipped.

## The Java in this lesson
<!-- bite: d0bf1cfb-b1d6-4fcc-b062-2abab5d407e8 -->

1. **The problem**: raw `List` accepts anything and casts at retrieval — `ClassCastException` at runtime, where `List<String>` refuses `add(42)` at compile time with `incompatible types: int cannot be converted to String`.
2. **Generic classes**: `Box<T>` serves every element type; `Pair<T, U>` carries two independent parameters, the `Map<K, V>` shape.
3. **Generic methods**: `<T> T firstOrNull(List<T> items)` infers `T` from the argument — `String` at one call, `Integer` at the next.
4. **Bounds**: `<T extends Comparable<T>>` unlocks `compareTo` inside the generic code; unbounded `T` is effectively `Object`.
5. **Invariance**: `ArrayList<Integer>` will not convert to `List<Number>` — `incompatible types`, run and quoted.
## The Java in this lesson: continued
<!-- bite: 7a5dba12-c225-4667-a4cf-346bc54e6a8f -->

6. **PECS**: producer `? extends` for reading (adds refused against the capture `CAP#1 extends Number`), consumer `? super` for writing (exact reads refused against `CAP#1 extends Object super: Integer`); unbounded `<?>` reads as `Object`.
7. **Erasure**: `a.getClass() == b.getClass()` is `true` for `List<String>` and `List<Integer>`; `new T()`, `new T[10]` and `instanceof List<String>` are compile errors because the type is gone at runtime.
8. **Zero runtime cost, zero runtime recovery**: no specialised classes per parameterisation — and no reflection path back to the element type, which is the occasional `Class<T>` token's whole reason to exist.

## Common pitfalls and traps
<!-- bite: 57b63c73-0b0f-47ea-aa64-c15b323f02ca -->

1. **Expecting covariance from plain parameterisation.** `List<Number> n = new ArrayList<Integer>();` — refused. Java generics are invariant; `? extends` in a parameter is the only door, and it closes against writes.
2. **Adding to a `? extends` collection.** `nums.add(1)` on `List<? extends Number>` fails against `CAP#1`, because the exact element type is unknown and an `Integer` may not be it.
3. **Reading a `? super` collection as the exact type.** `Integer i = sink.get(0)` on `List<? super Integer>` fails: the sink might be a `List<Number>`, so the honest read type is `Object`.
4. **Going raw to "make it compile."** Raw types compile with `[rawtypes]`/`[unchecked]` warnings and hand you the runtime `ClassCastException` instead — Step 3 ran it. The warning is the compiler telling you the check was skipped.
## Common pitfalls and traps: continued
<!-- bite: f1ac9124-c8cb-4691-a56e-1d6e9bd96ede -->

5. **Trying to instantiate or array-create `T`.** `new T()` and `new T[10]` are refused (`required: class, found: type parameter T`) — erasure leaves no class to instantiate. Pass a `Class<T>` token when the runtime type is genuinely needed.
6. **`instanceof` with parameters.** `obj instanceof List<String>` is refused (`Object cannot be safely cast to List<String>`). Test the raw type, then cast the elements individually with care.
7. **Forgetting the bound is what unlocks methods.** Without `<T extends Comparable<T>>`, `T` is effectively `Object` inside the method and `compareTo` simply is not there to call.
8. **Naming parameters whimsically.** `T`, `E`, `K`/`V`, `R`, then `U`/`S` — the convention is how a reader skims `Map<String, ? extends List<Transaction>>` without stalling.

## Check your understanding
<!-- bite: 2d9ec96b-0de3-4956-9d01-bc91ac38c433 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c829b8ac" -->
   `List<Number> numbers = new ArrayList<Integer>();` — what happens?

   - [x] Compile error: Java generics are invariant, `List<Integer>` is not a `List<Number>`
   - [ ] It compiles, because every `Integer` is a `Number`
   - [ ] It compiles, but adding an `Integer` later throws `ClassCastException`

   <details><summary>Answer</summary>

   Compile error, run and quoted in this lesson: `incompatible types: ArrayList<Integer> cannot be converted to List<Number>`. If the variable were a `List<Number>` you could legally add a `Double` through it, which would corrupt an `Integer` list — invariance closes that hole, and `? extends` in a parameter is the safe way to read across parameterisations.

   </details>

2. <!-- q: exact id="6a4612c6" answer="true" -->
   `List<String> a = new ArrayList<>(); List<Integer> b = new ArrayList<>();` then `a.getClass() == b.getClass()`. Type the result.

   <details><summary>Answer</summary>

   `true`. Type erasure removes both parameters before the JVM runs the code; both lists are the one `java.util.ArrayList` class at runtime, as Worked example 1 printed.

   </details>

3. <!-- q: gap id="abe5cbfd" answers="extends" -->
   PECS: Producer `extends`, Consumer `super`. To *read* values out of a `List<Number>`-family parameter without knowing the exact element type, the parameter is written `List<? ___ Number>`.

   <details><summary>Answer</summary>

   `extends`. A `List<? extends Number>` may be read as `Number` everywhere, because every element is at least a `Number` — and the same wildcard is what refuses every add, since the exact subtype is unknown.

   </details>

4. <!-- q: mcq id="57f53028" -->
   Inside `static void addInts(List<? super Integer> sink)`, which line compiles?

   - [ ] `Integer first = sink.get(0);`
   - [x] `sink.add(1);`
   - [ ] `sink.add(1.5);`

   <details><summary>Answer</summary>

   `sink.add(1);` only. A `? super Integer` sink accepts at least `Integer`, so writing an `Integer` is safe; reading back yields only `Object` (the exact read is refused against the capture), and a `Double` is not an `Integer` under either promise.

   </details>

5. <!-- q: open id="ff0b29dd" -->
   Why can generic code not call `compareTo` on an unbounded `<T>`, and what one change to the declaration fixes it?

   <details><summary>Answer</summary>

   Model answer: without a bound, `T` is effectively `Object` inside the method, and `Object` has no `compareTo` — the compiler only permits methods of the bound. Declaring `<T extends Comparable<T>>` constrains `T` to subtypes of `Comparable<T>`, which is exactly the interface that declares `compareTo`, so the call becomes legal. Worked example 1's `max` runs on precisely that change.

   </details>

6. <!-- q: exact id="006aae34" answer="ArrayList" -->
   `List<String> a = new ArrayList<>();` — after erasure, `a.getClass().getSimpleName()` is what? Type the simple class name.

   <details><summary>Answer</summary>

   `ArrayList`. The parameter is erased at compile time; the runtime object is a plain `ArrayList` with no memory of `String` anywhere on it.

   </details>

## Check your understanding: worked problems
<!-- bite: f4b890d6-9fac-44a0-ab04-aff33e2cd3e6 -->

1. <!-- q: exact id="9c540e83" answer="-1" -->
   `String s = firstOrNull(List.of("pear", "fig"));` using Worked example 1's method, then `Integer.signum("apple".compareTo(s))` is evaluated. Type the result.

   <details><summary>Answer</summary>

   $-1$. One step at a time: `firstOrNull` returns the first element, so $s$ is `"pear"`. Comparing `"apple"` with `"pear"`: first letters `a` against `p`, and `a` comes before `p` in the alphabet, so the comparison is negative. Its sign is $\mathbf{-1}$.

   </details>

2. <!-- q: mcq id="90f7606b" -->
   `Map<String, ? extends List<Transaction>> byAccount` is a parameter you will only read from. Which PECS direction is in force, and what may you do to each value list?

   - [x] Producer `extends`: read `Transaction`s out; adding to a value list is refused against the capture
   - [ ] Consumer `super`: add `List<Transaction>` values in; reading them back gives only `Object`
   - [ ] Neither: unbounded `<?>` would be the read-only form here, and this type is illegal

   <details><summary>Answer</summary>

   Producer `extends`. Each value is *some* `List<Transaction>` subtype; elements read out are at least `Transaction`s, but the exact list type is unknown — the same unknown that refuses `add` in the `? extends Number` refusal ran in this lesson.

   </details>

3. <!-- q: exact id="63ad6e72" answer="6" -->
   `sum(List.of(1, 2, 3))` from Worked example 2, but the list is `List.of(4, 2)` of integers and every element is read through `doubleValue()`. Type the total.

   <details><summary>Answer</summary>

   $6$. One operation at a time: $4$ as a `double` is $4.0$; $2$ as a `double` is $2.0$; $4.0 + 2.0 = \mathbf{6}$.

   </details>

4. <!-- q: open id="bdc6d9bc" -->
   A method needs to create a `T` at runtime given only a `List<T>`. Erasure forbids `new T()` — name the standard workaround from this lesson and say what extra parameter it costs.

   <details><summary>Answer</summary>

   Model answer: pass a `Class<T>` token alongside the list — `T make(Class<T> type)` then calls `type.getDeclaredConstructor().newInstance()`-style reflection on a real class object. The cost is one extra parameter at every call site. It is needed precisely because erasure removed the runtime type the `new` would have named; Worked example 1's `a.getClass() == b.getClass()` line is the same fact from the other side.

   </details>

## Practice — independent task
<!-- bite: 6af79cbd-8059-4c92-9c51-7075c30d281f -->

In your own scratch folder:

1. Write `PairCheck.java` from the `Pair<T, U>` fragment, then a `swap` generic method `<T, U> Pair<U, T> swap(Pair<T, U> p)` returning the pair reversed. Print both orders for a `Pair<String, Integer>`.
2. Write `PecsCheck.java`: a `total(List<? extends Number>)` that also refuses — in a comment — the add it cannot perform, and a `fill(List<? super Integer>, int value)` writing three copies. Call `total` on a `List<Double>` and `fill` on a `List<Number>`, printing both results.
3. In a separate file that you expect to fail, write the invariance line `List<Object> objs = new ArrayList<String>();`, compile it, and paste the trimmed diagnostic into a comment at the top of `PecsCheck.java` — then delete the failing line so everything you submit compiles.

**Done when** `swap` prints the reversed pair through inference with no explicit type arguments at the call, `total` sums the doubles and `fill` leaves three copies in the `Number` list, and your comment quotes a real `javac` refusal from your own machine — not one copied from this lesson.

## Tradeoffs, limits and extensions
<!-- bite: 3d58d3e9-ee8c-4514-a183-b0eb3b59333b -->

Generics buy compile-time checking for zero runtime cost — no specialised classes per parameterisation, unlike C++ templates — and pay for it with erasure: no runtime element types, no `new T()`, no generic arrays, no parameterised `instanceof`, and reflection that cannot recover what the compiler knew. Invariance is the safe default that makes `List<Number>` refuse an `ArrayList<Integer>`; wildcards reopen exactly the safe directions, reads under `extends` and writes under `super`, and the capture diagnostics (`CAP#1`) are the compiler naming the unknown type it refused to guess. Raw types remain for legacy interop at the price of `[rawtypes]`/`[unchecked]` warnings and the runtime cast failure run in Step 3; suppressing the warnings, as that programme does, silences the compiler without touching the runtime risk. Reading generic signatures fluently — `Map<String, ? extends List<Transaction>>` — is the everyday skill; authoring bounds and captures fresh is the rarer one.

## Before moving on
<!-- bite: 1d7acbe0-98f5-45cb-a3c7-5aa2af153ad1 -->

One `Box<T>` now serves every element type, `max` works over anything comparable, and the PECS refusals are quotable diagnostics rather than folklore. Everything so far, though, has used containers one at a time, by hand, in toy programmes. Real code chooses among lists, sets, maps, queues and deques — each with its own implementation costs — and iterates them safely.

**Next:** [[languages/01-java/01-language/05-collections|05 — Collections]]. The `List`/`Set`/`Map`/`Queue`/`Deque` implementations and their costs, `Iterator` fail-fast semantics demonstrated at runtime, and `Comparable` against `Comparator`.

## Related
<!-- bite: 98b1010d-9d77-473b-805e-eae35516bd30 -->
- [[languages/01-java/01-language/05-collections|Collections]] — the generics you use constantly
- [[languages/01-java/01-language/06-functional-programming|Functional Programming]] — `Function<T,R>`, `Predicate<T>`, and other generic functional interfaces
- [[languages/01-java/01-language/03-oop|OOP]] — `Comparable<T>` and the type bounds it enables

## About this lesson
<!-- bite: d77c58ad-d6d9-48e8-bb5e-446d65f8a119 -->

- **Source:** **[reference — barely exercised]** — the projects used generic *collections* (`List<Transaction>`, `Map<String, SubscriptionRecord>`, `ConcurrentHashMap.newKeySet()`) constantly but never *authored* a generic type or method. This file covers the topic properly because it's fundamental and interview-critical; the collection usages are real, the authored-generics examples are illustrative.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only — `GenericsCheck` with `javac -Xlint:all` (box, pair, inference on two types, `max` over transactions and strings, erasure class equality `true`), `WildcardCheck` with `javac -Xlint:all` (sums $6.0$ and $4.0$, three sinks each holding $[1, 2]$, runtime read-back class `Integer`), and `FailRawCast` compiled plain and run (throws `ClassCastException`, quoted trimmed). Intentional failures were run to capture real diagnostics, quoted trimmed and labelled in place: `FailListAddInt` (`incompatible types: int cannot be converted to String`), `FailInvariance` (`ArrayList<Integer> cannot be converted to List<Number>`), `FailWildcardAdd` and `FailWildcardRead` (both capture refusals, `CAP#1`), `FailErasure` (`unexpected type` for `new T()` and `Object cannot be safely cast to List<String>`, two errors), and `RawWarningCheck` under `-Xlint:rawtypes -Xlint:unchecked` (three warnings: two `[rawtypes]`, one `[unchecked]`). Correction caught while authoring the check questions and fixed in place: the `compareTo` sign in Worked problem 1 now compares `"apple"` against the inferred `"pear"` (`a` before `p`, sign $-1$) and was re-derived letter by letter.
- **Level:** Intermediate. **Covers:** the pre-generics problem, generic classes and methods with several type parameters, bounded type parameters, wildcards and the PECS rule taught through compiling and failing programmes side by side, invariance, and type erasure with its runtime consequences and the raw-type failure that motivates all of it.
