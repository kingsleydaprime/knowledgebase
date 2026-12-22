---
id: b990d34d-c25b-46dc-93b3-3877459dea55
---

# Object-Oriented Programming in Java

**OOP in Java binds state and behaviour into classes that stand in for one another through supertypes and interfaces.**

## Before you start
<!-- bite: b2603cd2-e84b-4188-bdb8-dd9b3a74fc2b -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]]: variables and scope, `final`, methods, access modifiers, `static` vs instance, and pass-by-value — polymorphism is pass-by-value with a supertype reference, and the `equals`/`hashCode` contract is what hash collections in the next lessons will assume. You should be able to compile and run a single-file programme with plain `javac`:

After this lesson you will be able to:

1. Write a class with fields, constructors that delegate with `this(...)`, and methods that guard an invariant — and predict which constructor runs.
2. Explain inheritance, composition, polymorphism and abstraction as four separate tools, and choose between a superclass and an interface for a new type.
3. Distinguish overloading (compile-time, static binding) from overriding (runtime, dynamic binding), and say what `@Override` buys you.
4. Write `equals` and `hashCode` as a matched pair, and demonstrate with a `HashMap` what breaks when only one of them is written.
5. Name the four nested-class flavours, read an array of objects starting full of `null`s, and state construction order correctly.

Study route: classes and constructors first, then the four pillars one at a time, interfaces against abstract classes, binding, nested classes, and the contract — running each worked example at its pause.

## What object-oriented programming in Java is
<!-- bite: 72a7882f-05f1-4c9f-aeeb-f8a65de3d005 -->

In the last lesson a programme was loose variables and loose methods: a `total` here, a `bump()` there, nothing tying them together. But what ties state to the behaviour that acts on it — and what lets one piece of code use another type it has never seen, through a supertype name? A **class** bundles fields with the methods that operate on them. **Inheritance** lets one class extend another, **interfaces** describe a capability any class can promise, and **polymorphism** lets a variable typed as the supertype dispatch to the actual object's version of a method at runtime. The four pillars — encapsulation, inheritance, polymorphism, abstraction — are the names for those four moves, and the `equals`/`hashCode` contract is the identity rule every object owes the collections.

## Think of it like this
<!-- bite: 603cf023-a7ee-40b7-a3ca-8c74a1b2c794 -->

Think of a class as a cookie cutter and each object as a cookie pressed from it: same shape every time, but each cookie is its own thing you can frost differently. A payment is a cutter labelled "process a payment"; a card payment is a specialised cutter that still fits the same tray, so the machine that runs trays of cutters never needs to know which cutter pressed this batch.

**Where the analogy stops working.** Cookies do not dispatch: a cutter cannot change how the oven behaves at runtime, but a `CardPayment` object behind a `Payment` reference runs *its own* `process()` — the behaviour is chosen by the object, not by the variable's label. And the cutter picture hides the identity bargain: two cookies with the same chips are still two cookies (`==`), while two `Transaction` objects with the same `id` are equal by value (`equals`) and must hash alike or a map loses one. Both edges get run programmes in this lesson.

## Where we stopped
<!-- bite: 78e335d5-d019-4583-8569-457129fbb772 -->

Section 01 as written has no single threaded project, and this lesson keeps that shape honestly: no project tree grows here. The programmes are standalone scratch files — `ClassesCheck`, `PolymorphismCheck`, `EqualsHashCheck`, `NestedLifecycleCheck` — tied to the SIWES projects exactly where the original notes tie them: the `Store`/`InMemoryStore` interface and `SubscriptionRecord` types from the direct-debit sandbox, and the `Transaction` type. `[reference]` material, run-verified as stated in About this lesson: the pillar-by-pillar framing follows roadmap.sh, and the projects themselves never had the OOP model written up as its own topic.

## Terms used in OOP
<!-- bite: c64ea0b2-2493-4e3e-9bb6-d98efa3c49e9 -->

1. **Class and object**: A class is a blueprint — fields (state) plus methods (behaviour). An object is one concrete instance built from it by `new`, which allocates it and runs a constructor.
2. **Constructor and `this`**: A constructor initialises a new object and shares the class's name. `this` is the current object; `this(...)` as a first statement delegates to another constructor of the same class.
3. **Encapsulation**: Keeping fields `private` and exposing controlled access through methods, so the object itself enforces its invariants — the rules its state must always obey.
4. **Inheritance**: A subclass `extends` a superclass, inheriting its fields and methods and optionally adding or overriding. Java allows one `extends` per class.
5. **Composition**: Building a class by holding another object as a field — a car *has-a* engine — instead of extending it. Inheritance is an *is-a* relationship; composition is *has-a*.

## Terms used in OOP: continued
<!-- bite: dbb03b26-c06e-4636-8041-0e05e38faac2 -->

6. **Polymorphism and dynamic binding**: One supertype reference, many runtime behaviours. A call on the reference dispatches to the actual object's method — decided by the JVM at runtime, not by the declared type.
7. **Abstraction, interface, abstract class**: Expose what a thing does, hide how. An **interface** is a pure contract (no instance fields, no constructor, many implementors). An **abstract class** can hold state and concrete methods but cannot be instantiated.
8. **Overloading and overriding**: Overloading is same name, different parameter lists, resolved at compile time (**static binding**). Overriding is a subclass replacing an inherited method with the same signature, resolved at runtime (**dynamic binding**).
9. **Nested class**: A class declared inside another — static nested, inner (non-static, holding the enclosing instance), local (inside a method), or anonymous (a one-shot implementation at the point of use).
10. **The `equals`/`hashCode` contract**: `equals` compares logical value; `hashCode` must agree — if `a.equals(b)` then `a.hashCode() == b.hashCode()`. Break it and hash-based collections cannot find keys they hold.

**Done when** you can point at each term in code you have run, not just in this list.

## Classes and objects
<!-- bite: f516d75b-da6c-4749-90b8-f9cb1cdfc43d -->

A **class** is a blueprint; an **object** is a concrete instance of it. A class bundles **state** (fields/attributes) with **behavior** (methods) that operates on that state:

```java
public class Transaction {
    private String id;              // attribute (field)
    private BigDecimal amount;

    public Transaction(String id, BigDecimal amount) {   // constructor
        this.id = id;
        this.amount = amount;
    }

    public BigDecimal getAmount() { return amount; }     // method (behavior)
}

Transaction t = new Transaction("T1", new BigDecimal("34.02"));  // an object
```

`new` allocates the object on the heap and runs the constructor. `this` refers to the current object — needed here to disambiguate the field `id` from the parameter `id`.

## Classes and objects: the disappearing default constructor
<!-- bite: 6f4126bb-efe4-4920-b8e6-9d4a82d933ac -->

A class with no explicit constructor gets a no-arg default one; declare any constructor and the default disappears. That disappearance is a compile error you can capture: a class whose only constructor takes a `String`, instantiated with no arguments, is refused with `constructor OnlyArg in class OnlyArg cannot be applied to given types; required: String, found: no arguments` (run-verified, quoted trimmed in About this lesson).

## Classes and objects: overloaded constructors
<!-- bite: 28b0f303-76e3-4508-87d2-535356b0c62e -->

**Overloaded constructors** give a class several ways to be built — same name, different parameter lists (the general overloading rule below). One constructor can delegate to another with `this(...)` so the real initialization lives in a single place:

```java
public class Pizza {
    private String bread, sauce, cheese;

    public Pizza() {                                 // no-arg: sensible defaults
        this("Hand-tossed", "Marinara", "Mozzarella");
    }
    public Pizza(String bread, String sauce, String cheese) {   // full control
        this.bread = bread;
        this.sauce = sauce;
        this.cheese = cheese;
    }
}
new Pizza();                                    // uses the defaults
new Pizza("Thin", "Pesto", "Feta");             // fully specified
```

`this(...)` must be the first statement in the constructor, and is the beginner echo of `super(...)`, which calls the *parent's* constructor (see Inheritance below).

## Worked example 1: constructors, delegation and an invariant that holds
<!-- bite: ecb6f805-2814-474d-a193-9510540f1c87 -->

**Step 1** — save as `ClassesCheck.java` and run it. `Pizza()` delegates through `this(...)` to the three-argument constructor, so the defaults live in exactly one place; `Account.deposit` is the only way `balance` changes, and a zero deposit is refused by the object itself:

```java
import java.math.BigDecimal;

class Transaction {
    private String id;
    private BigDecimal amount;
    public Transaction(String id, BigDecimal amount) {
        this.id = id;
        this.amount = amount;
    }
    public String getId() { return id; }
    public BigDecimal getAmount() { return amount; }
}

class Pizza {
    private String bread, sauce, cheese;
    public Pizza() {
        this("Hand-tossed", "Marinara", "Mozzarella");
    }
    public Pizza(String bread, String sauce, String cheese) {
        this.bread = bread;
        this.sauce = sauce;
        this.cheese = cheese;
    }
    public String describe() { return bread + " / " + sauce + " / " + cheese; }
}

class Account {
    private BigDecimal balance = BigDecimal.ZERO;
    public void deposit(BigDecimal amount) {
        if (amount.signum() <= 0) throw new IllegalArgumentException("must be positive");
        balance = balance.add(amount);
    }
    public BigDecimal getBalance() { return balance; }
}

public class ClassesCheck {
    public static void main(String[] args) {
        Transaction t = new Transaction("T1", new BigDecimal("34.02"));
        System.out.println(t.getId() + " amount=" + t.getAmount().toPlainString());

        System.out.println("default Pizza: " + new Pizza().describe());
        System.out.println("full Pizza: " + new Pizza("Thin", "Pesto", "Feta").describe());

        Account account = new Account();
        account.deposit(new BigDecimal("50.00"));
        System.out.println("balance=" + account.getBalance().toPlainString());
        try {
            account.deposit(new BigDecimal("0"));
            System.out.println("zero deposit accepted (unexpected)");
        } catch (IllegalArgumentException e) {
            System.out.println("zero deposit refused: " + e.getMessage() + " balance still " + account.getBalance().toPlainString());
        }
    }
}
```

It printed `T1 amount=34.02`, `default Pizza: Hand-tossed / Marinara / Mozzarella`, `full Pizza: Thin / Pesto / Feta`, `balance=50.00`, and `zero deposit refused: must be positive balance still 50.00`. The refused deposit changed nothing — the invariant lives inside `deposit`, the only door to `balance`.

**Done when** you can say which constructor each `new Pizza(...)` ran, and why no caller can put `balance` at $-10$ through any public method in this programme.

## The four pillars
<!-- bite: 6e2d3ccd-264e-40a4-8bd2-63a71ba2d670 -->

### 1. Encapsulation

Keep fields `private` and expose controlled access through methods. The point isn't ceremony — it's that the object controls its own invariants, and callers can't put it in an invalid state or depend on its internal representation:

```java
public class Account {
    private BigDecimal balance = BigDecimal.ZERO;
    public void deposit(BigDecimal amount) {
        if (amount.signum() <= 0) throw new IllegalArgumentException("must be positive");
        balance = balance.add(amount);   // the only way balance changes — the invariant is enforceable here
    }
    public BigDecimal getBalance() { return balance; }
}
```

If `balance` were public, every caller could set it to anything and the "never negative" rule would live nowhere.

## The four pillars: inheritance
<!-- bite: 8d92622e-c54f-44fc-a0eb-69c52699fe43 -->

### 2. Inheritance

A subclass `extends` a superclass, inheriting its fields and methods and optionally adding or overriding. These two declarations are **fragments** — run complete, as package-private classes in one file, in Worked example 2:

```java
public class Payment { protected BigDecimal amount; void process() { /* base logic */ } }
public class CardPayment extends Payment {
    private String cardNumber;
    @Override void process() { super.process(); /* card-specific */ }   // super calls the parent version
}
```

Java has **single inheritance** for classes (one `extends`) but a class can implement many interfaces. `super` reaches the parent: `super(...)` calls the parent constructor (must be the first line of the child constructor), and `super.method()` calls the parent's version of an overridden method.

## The four pillars: composition over inheritance
<!-- bite: b1024321-e88c-4cb0-b6d4-0b4a15d27bb6 -->

Favor **composition over inheritance** — inheritance couples a subclass tightly to its parent's implementation, and a deep hierarchy is rigid; holding a collaborator as a field (composition) is usually more flexible. Reach for inheritance only for a genuine "is-a" relationship, not just to reuse code. The distinction is **is-a vs has-a**: a `Car` *is-a* Vehicle (inheritance), but a `Car` *has-a* Engine (composition) — the car is built *from* an engine object it holds as a field:

```java
class Engine { void start() { System.out.println("Vroom"); } }

class Car {
    private final Engine engine = new Engine();   // has-a: Car is composed of an Engine
    void drive() { engine.start(); }              // delegates to its part
}
```

## The four pillars: polymorphism
<!-- bite: cfb3b5bd-5b11-4d5e-9dba-7589b9914d0e -->

### 3. Polymorphism

One reference type, many runtime behaviors. A variable typed as the supertype can hold any subtype, and a call dispatches to the actual object's version:

```java
Payment p = new CardPayment();
p.process();   // runs CardPayment.process() — decided at runtime by the object's real type
```

This is **dynamic (runtime) binding** — the JVM picks the method based on the object, not the reference type. It's what lets the payment sandbox's `Store store` field hold an `InMemoryStore` today and a `DatabaseStore` tomorrow with zero caller changes.

Note the boundary of the idea: the reference type still controls what you may *call*. Through a `Payment` reference you can call `Payment` methods; the object decides *which version* runs. Fields are the exception learners trip on — field access is bound by the declared type, not the object — which is why the run below reads `amount` through a helper that takes the supertype.

## The four pillars: abstraction
<!-- bite: fba6d3eb-e3e9-4e17-9eed-06dd1c54d476 -->

### 4. Abstraction

Expose *what* something does, hide *how*. Interfaces and abstract classes are the tools; the `Store` interface is pure abstraction — callers depend on the operations, never the map-vs-database implementation behind them.

`Store` returns in the next bite with its implementor, and in Worked example 2 a `Store`-typed variable holds an `InMemoryStore` while callers use only `createSubscription`, `getSubscription` and `exists`.

## Interfaces vs abstract classes
<!-- bite: 07f0498d-dac1-480a-ad59-df0d7e932bdd -->

An **interface** is a pure contract — historically no state and no implementation (Java 8+ allows `default` methods with bodies, but still no instance fields). A class `implements` it and must provide every abstract method or the build fails:

```java
public interface Store {
    void createSubscription(String id, SubscriptionRecord record);
    SubscriptionRecord getSubscription(String id);
    default boolean exists(String id) { return getSubscription(id) != null; }  // default method — optional to override
}

public class InMemoryStore implements Store {
    // must implement createSubscription and getSubscription, or won't compile
}
```

## Interfaces vs abstract classes: the empty implementor, refused
<!-- bite: 184adf25-0ea0-47f8-abdb-4984c61af683 -->

That empty body really does not compile. Run complete with both methods missing, `javac` (trimmed) says:

```text
FailStore.java:7: error: InMemoryStoreWrong is not abstract and does not override abstract method getSubscription(String) in Store2
class InMemoryStoreWrong implements Store2 {
^
1 error
```

An **abstract class** sits in between: it *can* hold state and concrete methods, but can't be instantiated and may declare `abstract` methods subclasses must fill in:

## Interfaces vs abstract classes: the choosing table
<!-- bite: f24efa0c-59f2-4922-8e0f-fe9f789ebe87 -->

| | Interface | Abstract class |
|---|---|---|
| Multiple inheritance | Yes — implement many | No — extend one |
| Instance fields / state | No | Yes |
| Constructor | No | Yes |
| Use when | Defining a capability/contract many unrelated types can offer | Sharing state + partial implementation among close relatives |

Default guidance: prefer interfaces (they keep types decoupled and composable); use an abstract class only when subclasses genuinely share state and near-identical code.

The instantiation ban is also a real diagnostic, run to capture it: `new Notifier()` on an `abstract class Notifier` with one abstract `send` method fails with `Notifier is abstract; cannot be instantiated`.

## Worked example 2: inheritance, composition, dynamic binding and the Store contract
<!-- bite: 16f503ce-5ff6-4141-ba6d-66fb8de7b504 -->

**Step 2** — save as `PolymorphismCheck.java` and run it. Three pillars in one programme: `CardPayment` *is-a* `Payment` and overrides `process()` calling `super.process()` first; `Car` *has-a* `Engine` and delegates; a `Store`-typed variable holds an `InMemoryStore` (**Step 2**, continued):

```java
import java.math.BigDecimal;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

class Payment {
    protected BigDecimal amount = new BigDecimal("10.00");
    void process() { System.out.println("base process " + amount.toPlainString()); }
}

class CardPayment extends Payment {
    private String cardNumber = "****1234";
    @Override void process() { super.process(); System.out.println("card " + cardNumber); }
}

class Engine { void start() { System.out.println("Vroom"); } }

class Car {
    private final Engine engine = new Engine();
    void drive() { engine.start(); }
}

class SubscriptionRecord {
    private final String id;
    private final String status;
    SubscriptionRecord(String id, String status) { this.id = id; this.status = status; }
    public String getId() { return id; }
    public String getStatus() { return status; }
}

interface Store {
    void createSubscription(String id, SubscriptionRecord record);
    SubscriptionRecord getSubscription(String id);
    default boolean exists(String id) { return getSubscription(id) != null; }
}

class InMemoryStore implements Store {
    private final Map<String, SubscriptionRecord> byId = new HashMap<>();
    public void createSubscription(String id, SubscriptionRecord record) { byId.put(id, record); }
    public SubscriptionRecord getSubscription(String id) { return byId.get(id); }
}

public class PolymorphismCheck {
    static String amountLabel(Payment p) {
        return "amount=" + p.amount.toPlainString();
    }

    public static void main(String[] args) {
        Payment p = new CardPayment();
        p.process();
        System.out.println(amountLabel(p));

        Car car = new Car();
        car.drive();

        Store store = new InMemoryStore();
        store.createSubscription("SUB1", new SubscriptionRecord("SUB1", "ACTIVE"));
        System.out.println("store exists SUB1=" + store.exists("SUB1") + " SUB2=" + store.exists("SUB2"));
        System.out.println("store record status=" + Objects.requireNonNull(store.getSubscription("SUB1")).getStatus());
    }
}
```

It printed `base process 10.00` then `card ****1234` — the `Payment`-typed call ran `CardPayment.process()`, which called the parent version through `super` first. Then `amount=10.00` through the supertype helper, then `Vroom` from the composed engine, then `store exists SUB1=true SUB2=false` and `store record status=ACTIVE` — the `default exists` method working on top of the two methods `InMemoryStore` was forced to provide.

**Done when** you can say, for the `p.process()` line, what the declared type is, what the object's type is, and which of the two decided what ran — and why `store.exists` needed no `InMemoryStore` code at all.

## Overloading vs overriding
<!-- bite: 76eb6312-ce2b-40d7-954c-2488aa1df36a -->

- **Overloading** — same method name, different parameter lists, in the same class. Resolved at **compile time** by the argument types (*static binding*): `stmt.setString(1, x)` vs `stmt.setBigDecimal(2, y)`.
- **Overriding** — a subclass replaces an inherited method with the same signature. Resolved at **runtime** by the object's actual type (*dynamic binding*). Mark it `@Override` — not required, but the compiler then rejects a typo'd "override" that silently becomes a new method instead.

Static vs dynamic binding is exactly the overloading-vs-overriding distinction: overload resolution is fixed at compile time; override resolution is deferred to runtime.

The two constructors of `Pizza` in Worked example 1 are overloading you have already run: `new Pizza()` and `new Pizza("Thin", "Pesto", "Feta")` bind at compile time by argument count and types. And `CardPayment.process()` overriding `Payment.process()` is the other half in the same run.

## Nested classes
<!-- bite: 364863a6-d56a-4e01-bb43-d266ed45252f -->

A class declared inside another. Four flavors, by use:

- **Static nested** — a helper that doesn't need the outer instance (`Map.Entry`).
- **Inner (non-static)** — holds an implicit reference to the enclosing object; can access its private fields.
- **Local** — declared inside a method.
- **Anonymous** — a one-shot implementation at the point of use, largely superseded by lambdas for single-method interfaces (see [[languages/01-java/01-language/06-functional-programming|Functional Programming]]).

All four run in Worked example 4 below: a static nested helper attached to an `Outer` class, an inner object reading the outer's private field, a local class inside a method, and an anonymous `Runnable`.

## The equals / hashCode contract
<!-- bite: f2a7adbc-0560-4e55-9d15-a4d16204ece4 -->

`==` compares references; `.equals()` compares logical value. `Object`'s default `equals` *is* `==`, so value types must override it — and whenever you override `equals`, you **must** override `hashCode` to match, or hash-based collections break:

**The contract:** if `a.equals(b)` then `a.hashCode() == b.hashCode()`. (The reverse needn't hold — different objects may collide on the same hash.)

Break it and a `HashMap` can't find a key you definitely put in, because it looks in the bucket chosen by `hashCode()` and never gets to the `equals()` check:

```java
@Override public boolean equals(Object o) {
    if (this == o) return true;
    if (!(o instanceof Transaction t)) return false;   // pattern matching — see Modern Java
    return Objects.equals(id, t.id);
}
@Override public int hashCode() { return Objects.hash(id); }
```

This is exactly the boilerplate Lombok's `@Data` and Java `record`s generate for you ([[languages/01-java/03-tooling/03-lombok-and-builders|Lombok]], [[languages/01-java/01-language/08-modern-java|Modern Java]]) — but you have to understand the contract to know why a broken `equals` corrupts a map, and to spot it in code that hand-rolls one.

## Worked example 3: the contract, broken on purpose and then kept
<!-- bite: 9ab45ee2-a01f-4296-b6e8-787c171d5fb3 -->

**Step 3** — save as `EqualsHashCheck.java` and run it. `BrokenKey` overrides `equals` by `id` but hashes by a per-object creation counter, so two equal keys hash to $1$ and $2$. `GoodKey` hashes by `id`, so equal keys hash alike. Predict each `map.get` before running:

```java
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

class BrokenKey {
    private static int nextHash = 0;
    private final String id;
    private final int hash;
    BrokenKey(String id) { this.id = id; this.hash = ++nextHash; } // deliberately broken teaching class
    @Override public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof BrokenKey other)) return false;
        return Objects.equals(id, other.id);
    }
    @Override public int hashCode() { return hash; } // broken: equal objects get different hashes
}

class GoodKey {
    private final String id;
    GoodKey(String id) { this.id = id; }
    @Override public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof GoodKey other)) return false;
        return Objects.equals(id, other.id);
    }
    @Override public int hashCode() { return Objects.hash(id); }
}

public class EqualsHashCheck {
    public static void main(String[] args) {
        BrokenKey b1 = new BrokenKey("T1");
        BrokenKey b2 = new BrokenKey("T1");
        System.out.println("broken equals=" + b1.equals(b2) + " b1.hash=" + b1.hashCode() + " b2.hash=" + b2.hashCode());
        Map<BrokenKey, String> broken = new HashMap<>();
        broken.put(b1, "found?");
        System.out.println("broken map.get(equal new key)=" + broken.get(b2));

        GoodKey g1 = new GoodKey("T1");
        GoodKey g2 = new GoodKey("T1");
        System.out.println("good equals=" + g1.equals(g2) + " g1.hash=" + g1.hashCode() + " g2.hash=" + g2.hashCode());
        Map<GoodKey, String> good = new HashMap<>();
        good.put(g1, "found!");
        System.out.println("good map.get(equal new key)=" + good.get(g2));
        System.out.println("same reference == ? " + (g1 == g2) + " same value equals? " + g1.equals(g2));
    }
}
```

It printed `broken equals=true b1.hash=1 b2.hash=2` and then `broken map.get(equal new key)=null` — the map holds `"found?"` under the first key and the equal second key cannot find it, because hashes $1$ and $2$ send the lookup to a different bucket and `equals` is never consulted. Then `good equals=true g1.hash=2684 g2.hash=2684` and `good map.get(equal new key)=found!`. The last line printed `same reference == ? false same value equals? true` — two objects, one value.

**Done when** you can explain the `null` without the word "bug": equal keys, different hashes, different buckets, `equals` never reached — and state the contract sentence that forbids it.

## Seeing the equals/hashCode buckets
<!-- bite: 2960de9c-9cba-458d-bdf0-e16aba778fab -->

The same run as one picture: the broken pair landing in buckets $1$ and $2$ (miss), the fixed pair both hashing to $2684$ (same bucket, `equals` consulted, found). Hash numbers measured from the run above; bucket choice modelled from those hashes.

![The equals and hashCode contract pictured from the lesson run: a broken key gives two equal objects hashes 1 and 2 so the map lookup lands in a different bucket and returns null although the keys are equal, while a fixed key gives both equal objects hash 2684 so they share one bucket, equals is consulted, and the lookup finds the value](images/java-equals-hash-buckets.svg)

## toString — a readable object
<!-- bite: f008771e-5b89-4fbd-a288-22af59a16d2b -->

`Object`'s default `toString()` returns something useless like `Transaction@1b6d3586` (class name + hex hash). Printing an object, or concatenating it into a string, calls `toString()` implicitly — so override it to return something readable:

```java
public class Car {
    private String make, model;
    private int year;
    // ... constructor ...
    @Override public String toString() {
        return year + " " + make + " " + model;   // 2024 Toyota Corolla
    }
}

Car car = new Car("Toyota", "Corolla", 2024);
System.out.println(car);   // System.out.println(car.toString()) — "2024 Toyota Corolla"
```

This is purely for a human-readable representation (logging, debugging) — distinct from `equals`/`hashCode`, which define *identity*. Records and Lombok's `@Data` generate `toString` for you ([[languages/01-java/01-language/08-modern-java|Modern Java]], [[languages/01-java/03-tooling/03-lombok-and-builders|Lombok]]).

## Arrays of objects
<!-- bite: d3f2fc9e-787f-4660-93fd-4022e02b3e99 -->

An array (or `ArrayList`) can hold object references just like it holds primitives — the natural way to manage a collection of the same type. Each slot is a reference, so a freshly-`new`ed object array starts full of `null` until you populate it:

```java
Car[] garage = new Car[3];                 // three nulls
garage[0] = new Car("Toyota", "Corolla", 2024);
garage[1] = new Car("Honda", "Civic", 2023);
garage[2] = new Car("Ford", "Focus", 2022);

for (Car c : garage) {
    System.out.println(c);                 // calls each car's toString()
}
```

This is the shape behind the beginner "quiz" and "library of books" projects — an array of custom objects walked with a for-each loop. For a resizable version, use `ArrayList<Car>` ([[languages/01-java/01-language/05-collections|Collections]]). Remember the `null` start: printing slot $0$ before assigning it prints `null`, and calling a method on it throws — Worked example 4 prints the fresh slot first so you see it.

## Object lifecycle and initializer blocks
<!-- bite: 3a5122f2-56c7-49cb-be07-b1545f321540 -->

An object lives from `new` until it becomes unreachable, at which point it's eligible for garbage collection ([[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]]). Construction order: static initializers (once, at class load) → instance initializer blocks and field initializers (in source order, top to bottom) → constructor body. `finalize()` is deprecated and effectively dead — for cleanup, use try-with-resources / `AutoCloseable` ([[languages/01-java/01-language/07-exceptions|Exceptions]]), never a finalizer. Compiling a class that overrides `finalize()` with `-Xlint:all` on Temurin 21.0.13 gives one real warning, quoted trimmed:

```text
DeprecationCheck.java:3: warning: [removal] finalize() in Object has been deprecated and marked for removal
        @Override protected void finalize() throws Throwable {
                                 ^
1 warning
```

Deprecation-for-removal is the compiler telling you the API will not merely be discouraged but taken away; write cleanup into `AutoCloseable.close()` and let try-with-resources call it on time, every time.

## enums
<!-- bite: 950ae565-0424-4b8e-b4cb-054207cb5f79 -->

An enum is a class with a fixed set of instances, safer than string/int constants and free to validate against — Jackson maps a matching JSON string to the constant and rejects anything else:

```java
public enum FrequencyType { DAILY, WEEKLY, MONTHLY, YEARLY }
```

Because they're real classes, enums can carry fields and methods — useful as lookup tables:

```java
public enum Channel {
    MTN("233"), TELECEL("233"), CARD(null);
    private final String prefix;
    Channel(String prefix) { this.prefix = prefix; }
    public String prefix() { return prefix; }
}
```

Both enums run complete in Worked example 4: `FrequencyType.WEEKLY` prints with ordinal $1$, and `Channel` prints prefixes `233` and `null` — a lookup table that can honestly say "no prefix".

## Worked example 4: nested classes, arrays of objects, enums and construction order
<!-- bite: fdfea1c4-70c3-45d0-b730-048848796570 -->

**Step 4** — save as `NestedLifecycleCheck.java` and run it. Watch four things: the fresh array slot, the four nested flavours, the enum tables, and the numbered construction order at the end:

```java
class InitDemo {
    static { System.out.println("1 static initializer"); }
    String fieldInit = mark("2 field initializer");
    { System.out.println("3 instance initializer block"); }
    InitDemo() { System.out.println("4 constructor body"); }
    static String mark(String s) { System.out.println(s); return s; }
}

class Car2 {
    private String make, model;
    private int year;
    Car2(String make, String model, int year) { this.make = make; this.model = model; this.year = year; }
    @Override public String toString() { return year + " " + make + " " + model; }
}

enum FrequencyType { DAILY, WEEKLY, MONTHLY, YEARLY }

enum Channel {
    MTN("233"), TELECEL("233"), CARD(null);
    private final String prefix;
    Channel(String prefix) { this.prefix = prefix; }
    public String prefix() { return prefix; }
}

class Outer {
    private String secret = "outer-secret";
    static class StaticNested {
        String who() { return "static nested, no outer instance"; }
    }
    class Inner {
        String reveal() { return "inner sees: " + secret; }
    }
    String viaLocal() {
        class Local { String greet() { return "local class says hi"; } }
        return new Local().greet();
    }
}

public class NestedLifecycleCheck {
    public static void main(String[] args) {
        Car2[] garage = new Car2[3];
        System.out.println("fresh garage[0]=" + garage[0]);
        garage[0] = new Car2("Toyota", "Corolla", 2024);
        garage[1] = new Car2("Honda", "Civic", 2023);
        garage[2] = new Car2("Ford", "Focus", 2022);
        for (Car2 c : garage) System.out.println(c);

        Outer outer = new Outer();
        System.out.println(new Outer.StaticNested().who());
        System.out.println(outer.new Inner().reveal());
        System.out.println(outer.viaLocal());

        Runnable r = new Runnable() {
            @Override public void run() { System.out.println("anonymous Runnable running"); }
        };
        r.run();

        System.out.println("Frequency " + FrequencyType.WEEKLY + " ordinal=" + FrequencyType.WEEKLY.ordinal());
        System.out.println("MTN prefix=" + Channel.MTN.prefix() + " CARD prefix=" + Channel.CARD.prefix());

        new InitDemo();
    }
}
```

It printed `fresh garage[0]=null`, then the three cars through their `toString()`: `2024 Toyota Corolla`, `2023 Honda Civic`, `2022 Ford Focus`. Then the nested flavours: `static nested, no outer instance`, `inner sees: outer-secret` — the inner object reaching its enclosing instance's private field — `local class says hi`, and `anonymous Runnable running`. Then `Frequency WEEKLY ordinal=1` and `MTN prefix=233 CARD prefix=null`. Last, construction in order: `1 static initializer`, `2 field initializer`, `3 instance initializer block`, `4 constructor body` — instance initializers and field initializers run interleaved in source order, after the static block, before the constructor body.

**Done when** you predicted the `null` first line and the $1$-$2$-$3$-$4$ order before running, and can name which flavour each of the four middle lines came from.

## The Java in this lesson
<!-- bite: 528fb910-c633-4c0a-ae02-771e22ecdfb9 -->

1. **Classes and objects**: fields plus methods in one blueprint; `new` allocates and constructs; `this(...)` delegates constructors so defaults live in one place.
2. **Encapsulation**: `private` fields, guarded methods — `Account.deposit` refuses a zero deposit and the balance never blinks.
3. **Inheritance**: one `extends`, `super(...)` for the parent constructor, `super.method()` for the parent version; `is-a` only.
4. **Composition**: `Car` *has-a* `Engine` held as a field and delegates — more flexible than a deep hierarchy.
5. **Polymorphism**: a `Payment` reference holding a `CardPayment` runs `CardPayment.process()` — dynamic binding by the object's type, while the declared type still limits what may be called.
## The Java in this lesson: continued
<!-- bite: 9f448c37-e4dd-4cf3-b6a0-0b09cabea4d4 -->

6. **Interfaces vs abstract classes**: `Store` is a contract many types can implement, with a `default` method on top; an abstract class may hold state but cannot be instantiated — both refusals are compile errors quoted above.
7. **Overloading vs overriding**: compile-time choice by arguments (`Pizza`, `setString`/`setBigDecimal`) against runtime choice by object (`process()`); `@Override` turns a typo'd override into an error instead of a silent new method.
8. **Nested classes**: static nested (`Outer.StaticNested`), inner (`outer.new Inner()`, sees private state), local, and anonymous — all four printed in Worked example 4.
9. **equals/hashCode**: equal objects must hash equally — $1$ versus $2$ put the key in the wrong bucket and the fixed $2684$/$2684$ pair found it.
10. **Objects in arrays, lifecycle, enums**: a fresh object array is `null`s; construction runs static → field/instance initializers in source order → constructor; `finalize()` is deprecated for removal; enums are classes with fixed instances and can carry lookup fields.

## Common pitfalls and traps
<!-- bite: d7272222-281f-415a-88e6-1d4f171db1a3 -->

1. **A public field where an invariant should live.** If `balance` is public, the "never negative" rule lives nowhere and every caller can break it, as the encapsulation bite shows.
2. **Overriding `equals` without `hashCode`.** The map then cannot find a key it holds — Worked example 3 ran the `null` outcome. The two methods are one contract, written together or not at all.
3. **Comparing values with `==`.** Two `GoodKey("T1")` objects are `==`-false and `equals`-true in the same run. References compare with `==`; logical value needs `equals`.
4. **Extending for code reuse instead of `is-a`.** Inheritance welds a subclass to its parent's implementation. A *has-a* relationship wants a field and delegation, like `Car` and `Engine`.
## Common pitfalls and traps: continued
<!-- bite: e2b1455c-c11e-469b-a8fb-09f0a3ea92d1 -->

5. **Forgetting the default constructor disappears.** Declare any constructor and the no-arg one is gone — `new OnlyArg()` then fails with `required: String, found: no arguments`.
6. **A typo'd "override" without `@Override`.** Without the annotation the compiler accepts a brand-new method where you meant to replace the parent's, and dynamic binding never calls yours.
7. **Calling a method on a fresh array slot.** `new Car2[3]` starts as three `null`s; slot $0$ printed `null` in Worked example 4 and would throw on any method call before assignment.
8. **Writing cleanup into `finalize()`.** It is deprecated for removal (`[removal] finalize() ... marked for removal`); cleanup belongs in `AutoCloseable` under try-with-resources.
9. **Expecting the declared type to decide behaviour.** `Payment p = new CardPayment(); p.process()` runs the card version. The declared type limits the call list; the object's type picks the implementation.

## Check your understanding
<!-- bite: a4359501-59d7-488e-a8d1-d9d2d1d73e22 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0e7fdcf0" -->
   `Payment p = new CardPayment(); p.process();` where `CardPayment` overrides `process()` — what runs?

   - [ ] `Payment.process()`, because the variable is declared `Payment`
   - [x] `CardPayment.process()`, because dynamic binding follows the object's type
   - [ ] A compile error: the declared type and the object type differ

   <details><summary>Answer</summary>

   `CardPayment.process()`. The declared type controls which methods may be called through `p`; the object's actual type decides which version runs — dynamic binding. Worked example 2 printed the base line (from `super.process()`) followed by the card line.

   </details>

2. <!-- q: exact id="11745c9f" answer="null" -->
   In Worked example 3's broken map: `broken.put(b1, "found?")` with `b1` hashing to $1$, then `broken.get(b2)` with an equal `b2` hashing to $2$. Type what `get` returns.

   <details><summary>Answer</summary>

   `null`. Equal objects with different hashes land in different buckets, so the lookup never reaches the `equals` check that would have answered `true`. The contract — equal objects must hash equally — is exactly what the broken key violates.

   </details>

3. <!-- q: gap id="af292da8" answers="compile|compile-time" -->
   A subclass writes `proces()` where `process()` was meant to be overridden, with no `@Override` annotation. The compiler accepts it as a ___-time new method, silently.

   <details><summary>Answer</summary>

   A new method. Without `@Override` nothing tells the compiler an override was intended, so the typo'd signature is just an overload-shaped addition — and dynamic binding will never call it through the parent type. The annotation turns that silence into an error.

   </details>

4. <!-- q: mcq id="1ff2db28" -->
   `new Pizza()` runs the no-arg constructor, which begins `this("Hand-tossed", "Marinara", "Mozzarella");`. What does that first statement do?

   - [ ] Creates a second `Pizza` object and copies its fields over
   - [x] Delegates to the three-argument constructor of the same object being built
   - [ ] Calls the superclass constructor with three pizza words

   <details><summary>Answer</summary>

   It delegates within the same construction: the no-arg constructor hands its job to the three-argument constructor, so field initialisation lives in one place. `super(...)` is the parent-class version of the same first-statement idea.

   </details>

5. <!-- q: open id="b1382fdf" -->
   A `Car` class needs engine behaviour. Why does this lesson favour holding an `Engine` field over `class Car extends Engine`, in one or two sentences?

   <details><summary>Answer</summary>

   Model answer: a car *has-a* engine, it is not an engine — composition expresses that, and swapping or upgrading the engine object never disturbs the `Car` type. Inheritance would weld `Car` to `Engine`'s implementation: it *is-a* relationship Car does not have, a deep rigid hierarchy in exchange for reuse that delegation gives anyway. Worked example 2 ran the field version: `engine.start()` printed `Vroom` through pure delegation.

   </details>

6. <!-- q: exact id="37aa7402" answer="1" -->
   `FrequencyType` is declared `DAILY, WEEKLY, MONTHLY, YEARLY`. Type `FrequencyType.WEEKLY.ordinal()`.

   <details><summary>Answer</summary>

   $1$. Ordinals count from $0$: `DAILY` is $0$, `WEEKLY` is $1$ — the run printed `Frequency WEEKLY ordinal=1`.

   </details>

## Check your understanding: worked problems
<!-- bite: 96928eb0-fd9a-43df-bbe8-717256207b7a -->

1. <!-- q: exact id="7f13535a" answer="4" -->
   A fixed key hashes to $2684$. A fresh `HashMap` has $16$ buckets, and the bucket number is the hash masked to the low four bits — modelled here as $2684 \bmod 16$. Type the bucket number.

   <details><summary>Answer</summary>

   $4$. The formula: bucket $= 2684 \bmod 16$. One operation at a time: $16 \times 167 = 2672$; $2684 - 2672 = \mathbf{4}$. An equal key with the same hash lands in bucket $4$ too, which is why the fixed lookup worked.

   </details>

2. <!-- q: exact id="3ca07c46" answer="2" -->
   `FrequencyType` is declared `DAILY, WEEKLY, MONTHLY, YEARLY`. Type `FrequencyType.MONTHLY.ordinal()`.

   <details><summary>Answer</summary>

   $2$. Counting from $0$: `DAILY` $= 0$, `WEEKLY` $= 1$, `MONTHLY` $= \mathbf{2}$. (Ordinals are for reasoning exercises like this one; production code should not store them — names survive reordering, numbers do not.)

   </details>

3. <!-- q: mcq id="e0081224" -->
   `class SavingsAccount extends Account` exists, and a field is declared `Account a = new SavingsAccount();`. Calling `a.deposit(x)` runs which version?

   - [ ] It cannot compile: the field type and the object type differ
   - [x] `SavingsAccount`'s `deposit` if it overrides one, otherwise `Account`'s — the object's type decides
   - [ ] Always `Account.deposit`, because the field is declared `Account`

   <details><summary>Answer</summary>

   The object's version. Declaring the field as the supertype is exactly what polymorphism is for: the call list is limited by `Account`, the implementation is chosen by the actual `SavingsAccount` object at runtime.

   </details>

4. <!-- q: open id="08c67b92" -->
   A teammate overrides `equals` on a `Transaction` key type but leaves `hashCode` inherited from `Object`, so equal transactions hash differently. A `HashMap` lookup for a transaction already put returns `null` sometimes. Diagnose it in two sentences, naming the contract clause broken.

   <details><summary>Answer</summary>

   Model answer: the contract requires that if `a.equals(b)` then `a.hashCode() == b.hashCode()`; inheriting `Object.hashCode` breaks it, because equal transactions get identity hashes and land in different buckets. The lookup therefore never reaches `equals` and reports the key absent. Fix: override `hashCode` from the same fields `equals` compares, as `Objects.hash(id)` does in this lesson.

   </details>

## Practice — independent task
<!-- bite: adff5a2b-3245-4f19-a9c3-43471999fe65 -->

In your own scratch folder:

1. Write `InvariantCheck.java`: a `Wallet` class with a `private` balance in cents, a `credit(int)` that refuses non-positive amounts, and a `String` constructor overload delegating through `this(...)`. Drive it with a good credit and a refused one, printing the balance after each.
2. Write `BindingCheck.java`: a `Greeter` supertype with `greet()`, two overriding subtypes, and a third type that *has-a* `Greeter` field delegating to it. Call all three through supertype references and print the lines.
3. Write `ContractCheck.java`: your own key class with a correct `equals`/`hashCode` pair and a `HashMap` round-trip — put under one equal instance, get under another — printing the found value and both hashes.

**Done when** the refused credit demonstrably changed nothing, the three greetings printed in the order the objects (not the declared types) decided, and your two equal keys show identical hashes with a found value — each programme compiled and run, with the contract sentence written in a comment in `ContractCheck.java`.

## Tradeoffs, limits and extensions
<!-- bite: 41c355f5-b33b-4e4a-819b-b866dd2068c4 -->

Encapsulation trades a little ceremony for invariants that live in one place; inheritance trades flexibility for a welded hierarchy, which is why composition is the default and *is-a* the exception. Interfaces decouple callers from implementations — `Store` today, a database tomorrow — at the cost of a contract every implementor must fulfil, enforced exactly as the missing-method error above shows. The `equals`/`hashCode` contract is a standing bargain with every hash collection: two methods, one pair of fields, forever in step, and Lombok `@Data` and records generate the pair correctly only because they generate both. Construction order and reachability-based collection are JVM behaviour the original notes state; the order half was run here ($1$-$2$-$3$-$4$), while when unreachable objects are actually collected belongs to the JVM lessons and is asserted nowhere in this lesson. `finalize()`'s deprecation-for-removal warning is the compiler's own measured word on that API: cleanup belongs to `AutoCloseable`, on time, under try-with-resources.

## Before moving on
<!-- bite: 22ab7de7-5736-41c7-bf80-93000dff3840 -->

Classes now carry their state and guard it, subtypes dispatch by object, interfaces promise capabilities, and equal objects hash alike or maps lose them. One limitation stands out in everything you ran: every field type was written out in full — `Box` would need rewriting for `String`, for `Transaction`, for every element type. The compiler knows the shape of the container but nothing about its contents.

**Next:** [[languages/01-java/01-language/04-generics|04 — Generics]]. Type parameters, bounded types, wildcards with the PECS rule taught by compiling and failing programmes, and type erasure — so one `Box<T>` serves every element type, safely.

## Related
<!-- bite: 52d3b45f-4f02-4956-b37b-77b6ce30652c -->
- [[languages/01-java/01-language/02-fundamentals|Fundamentals]] — access modifiers, static vs instance
- [[languages/01-java/01-language/04-generics|Generics]] — parameterizing the types these classes hold
- [[languages/01-java/01-language/08-modern-java|Modern Java]] — records and sealed classes, the modern evolution of OOP modeling
- [[concepts/02-design-patterns/index|Design Patterns]] — OOP patterns applied

## About this lesson
<!-- bite: 21ffb358-8f04-4e54-ab5c-74238b7a2584 -->

- **Source:** **[reference]** — the projects used classes and interfaces heavily but never had the OOP model written up as its own topic. Examples below are drawn from the projects' actual types (`Store`/`InMemoryStore`, `SubscriptionRecord`) where genuine; the pillar-by-pillar framing follows [roadmap.sh Java](https://roadmap.sh/java).
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each with `javac -Xlint:all -d out <file>.java` and `java -cp out <Class>` — `ClassesCheck` (default and full `Pizza`, refused zero deposit, balance $50.00$), `PolymorphismCheck` (`base process` then `card ****1234` through a `Payment` reference, `Vroom`, `store exists SUB1=true`), `EqualsHashCheck` (broken hashes $1$/$2$ with `map.get` returning `null`, fixed $2684$/$2684$ found), and `NestedLifecycleCheck` (fresh slot `null`, four nested flavours, enum ordinal $1$, construction order $1$-$2$-$3$-$4$). Intentional failures were run to capture real diagnostics, quoted trimmed in place: `FailStore` (missing `getSubscription`), `FailAbstract` (`Notifier is abstract; cannot be instantiated`), `FailNoDefaultCtor` (`required: String, found: no arguments`), and the `finalize()` deprecation-for-removal warning under `-Xlint:all` (`[removal] finalize() in Object has been deprecated and marked for removal`). Fragments are labelled fragment where they stand — the original two-`public`-class `Payment`/`CardPayment` sketch runs complete in Worked example 2 as package-private classes in one file, and the `toString` sketch's constructor placeholder runs complete as `Car2` in Worked example 4. Correction from the first drafts, now fixed in the printed programmes: a constant `hashCode() + 1` offset still hashes equal keys equally, so the broken key hashes by per-object counter instead.
- **Level:** Beginner-to-intermediate. **Covers:** classes and objects with delegating constructors, the four pillars with composition against inheritance, interfaces vs abstract classes, overloading vs overriding and static vs dynamic binding, nested classes, the `equals`/`hashCode` contract demonstrated in a `HashMap`, `toString`, arrays of objects, lifecycle and initializer order with the `finalize()` removal warning, and enums as lookup-carrying classes.
