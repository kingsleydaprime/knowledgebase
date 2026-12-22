---
id: d78fdc5b-d14b-44c8-9498-95c99ed05cfa
---

# Functional Programming

**Functional programming in Java passes behaviour as values: lambdas, lazy streams and `Optional`.**

## Before you start
<!-- bite: a51fbae4-86cb-417d-b1d3-f46c9192b620 -->

You need [[languages/01-java/01-language/05-collections|05 — Collections]]: the `List`/`Map`/`Set` surfaces streams flow over, `Comparator` composition, and safe iteration. You also lean on [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for one rule this lesson cannot relax: a lambda may capture only `final` or effectively final locals. Generics fluency (`Function<T, R>`, `Predicate<T>`) comes from [[languages/01-java/01-language/04-generics|04 — Generics]].

After this lesson you will be able to:

1. Write a lambda where a functional interface is expected, name the four method-reference forms, and say when an anonymous class is still the right tool.
2. State and obey the capture rule: captured locals are effectively final — and demonstrate the compile refusal and its fix.
3. Trace a stream pipeline element by element: nothing runs before the terminal operation, elements flow one at a time, and short-circuiting terminals stop early — with counts.
4. Compose predicates and functions (`and`, `andThen`, `thenComparing`) into named pieces, and collect streams with `groupingBy`, `counting`, `joining`.
5. Use `Optional` and `OptionalInt` as return types, consume them with `map`/`orElseGet`/`ifPresent`, and avoid the misuse shapes: eager `orElse`, `Optional.of(null)`, reusing a spent stream, and `Optional` fields or parameters.

Study route: functional interfaces and lambdas, the capture refusal and fix, method references, streams traced, composition, chaining, then `Optional`.

## What functional programming in Java is
<!-- bite: f37395d7-ec2f-4561-bf48-0d69f650dc47 -->

Java's core is objects and classes, yet the payment sandbox filters subscriptions with a stream and reads its retry count out of an `OptionalInt`. But what lets a behaviour be handed around like a value — filtered, mapped, composed, deferred — in a language built on classes? A **functional interface** has exactly one abstract method, so a lambda can stand in for an instance of it; the Stream API chains those lambdas lazily over a source until one terminal operation pulls everything through; and `Optional<T>` makes "might be missing" part of the signature instead of a `null` and a hope. This lesson runs each piece complete: the callback, the capture refusal, the laziness trace, the composition, and the absence handling.

## Think of it like this
<!-- bite: 17454675-67d3-4fde-993d-0174661b6aa1 -->

Think of a stream as a conveyor belt with inspectors standing along it. Each inspector — `filter`, `map`, `sorted` — has instructions pinned up but does nothing while the belt is switched off. A terminal operation is the switch: then boxes roll one at a time past every inspector in turn, and a short-circuiting switch (`anyMatch`) cuts the belt the moment one box passes the test it was watching for.

**Where the analogy stops working.** Boxes on a real belt take time whether or not anyone watches; a Java stream that is built but never terminated does literally nothing — no inspector runs, no box moves, and the source is not even touched, as the trace in Worked example 3 prints. The belt is also single-use: once the switch has run it to the end, the same belt cannot be switched on again. Both edges are ignorable in the picture and fatal in code, so both get run programmes below.

## Where we stopped
<!-- bite: bb7e9ee2-c155-4f44-a5bf-343419d8eed2 -->

Section 01 as written has no single threaded project, and this lesson keeps that shape: standalone scratch programmes — `FunctionalCheck`, `CaptureFixedCheck`, `StreamCheck`, `OptionalCheck` — no project tree. The ties to the SIWES projects are kept exactly where the original notes make them: the `SubscriptionService` stream filters over `SubscriptionRecord` and the `OptionalInt` config lookup are actual project code shapes, run here against stand-in records with the same field names and method calls. The roadmap.sh Java functional nodes (higher-order functions, composition) the projects never named explicitly are `[reference]` material, run-verified as stated in About this lesson.

## Terms used in functional programming
<!-- bite: f4c7d1f1-6a0b-416c-8ab5-ad770f5ebb35 -->

1. **Functional interface**: An interface with exactly one abstract method, so a lambda can implement it. `@FunctionalInterface` declares the intent and lets the compiler check it.
2. **Lambda**: An inline function value — `(tag, delivery) -> process(delivery)` — that stands in for an instance of a functional interface, replacing an anonymous class.
3. **Effectively final capture**: A local variable captured by a lambda must be `final` or effectively final — assigned once, never changed afterwards. The compiler refuses capture of a reassigned local.
4. **Method reference**: A lambda that only calls one existing method, written `Type::method` — four forms below. `Transaction::getAmount` is `t -> t.getAmount()` without the noise.
5. **Intermediate and terminal operations**: Intermediate stream operations (`filter`, `map`, `sorted`) are lazy and return a stream; a terminal operation (`toList`, `count`, `anyMatch`) actually runs the pipeline. Short-circuiting terminals stop early.

## Terms used in functional programming: continued
<!-- bite: 4a5ec1ce-ec65-4a75-90a8-fe3e4f9dcd52 -->

6. **Collector**: A recipe for finishing a stream into a container or summary — `groupingBy` into a map of lists, `counting`, `joining` into one string.
7. **Higher-order function and composition**: A function that takes or returns a function — `map`, `filter`, `Comparator.comparing`. `Predicate.and`, `Function.andThen` and `Comparator.thenComparing` compose small named pieces into bigger behaviour.
8. **`Optional<T>`**: A container that is either present with a `T` or empty, used chiefly as a return type to signal "might be missing" in the signature. `OptionalInt`/`OptionalLong`/`OptionalDouble` are the primitive forms that avoid boxing.
9. **Fluent chaining**: Each method returns `this` (or a new copy) so calls chain into a readable pipeline — the basis of builders, streams and `Optional` itself.

**Done when** each term can be pointed at in the programmes below — the capture rule in particular, since it is the one the compiler will enforce on your first attempt.

## Functional interfaces and lambdas
<!-- bite: c942d1fd-91db-4406-84d4-b85ee45942e8 -->

A **functional interface** has exactly one abstract method, so a lambda can stand in for an instance of it. This is the bridge between Java's object-oriented core and functional style:

```java
@FunctionalInterface
public interface DeliverCallback { void handle(String tag, Delivery msg) throws IOException; }

DeliverCallback cb = (tag, delivery) -> process(delivery);   // lambda replaces an anonymous class
```

This shape — a delivery callback from the projects' messaging code — runs complete in Worked example 1, with a stand-in `Delivery` type.

## Functional interfaces and lambdas: anonymous classes
<!-- bite: f6beff1d-3b2c-4bdd-bb78-2d79febcc215 -->

Before lambdas, the way to supply a one-off implementation inline was an **anonymous class**: `new SomeType() { ... }` creates an unnamed class *and* an instance of it in one expression, right where it's needed — no separate named class, used once. It's still the tool when the interface has **more than one method** (so a lambda can't apply), as with `TimerTask` ([[languages/01-java/01-language/09-core-apis|Core APIs]]):

```java
Runnable r = new Runnable() {              // anonymous class implementing Runnable
    @Override public void run() { System.out.println("running"); }
};

// For a single-abstract-method interface, the lambda is the same thing, shorter:
Runnable r2 = () -> System.out.println("running");
```

An anonymous class can capture effectively-final locals and can hold its own fields/multiple methods — the two things a lambda can't. It's a **local/inner class** distinction covered structurally in [[languages/01-java/01-language/03-oop|OOP]]; here the point is the lambda-vs-anonymous-class tradeoff.

## Functional interfaces and lambdas: the java.util.function shelf
<!-- bite: caf9acb1-7ca4-4ec0-b14e-c7faed38a583 -->

The `java.util.function` package supplies the general-purpose ones you'll use constantly:

| Interface | Shape | Typical use |
|---|---|---|
| `Function<T,R>` | `T -> R` | transform/map |
| `Predicate<T>` | `T -> boolean` | filter/test |
| `Consumer<T>` | `T -> void` | side effect (`forEach`) |
| `Supplier<T>` | `() -> T` | lazy/deferred value |
| `BiFunction<T,U,R>` | `(T,U) -> R` | two-arg transform |

A lambda captures surrounding local variables, which must be **effectively final** (assigned once) — the same rule from [[languages/01-java/01-language/02-fundamentals|Fundamentals]], and why loop bodies sometimes copy a counter into a `final` local before using it in a lambda. The next bite runs both the refusal and the fix, because capture is where first lambdas fail.

## Functional interfaces and lambdas: capture, refused and fixed
<!-- bite: 32354bb8-4135-48aa-b654-f1b6ac62403d -->

**Step 1** — save as `FailCapture.java`. It does not compile, and the diagnostic is the rule stated by the compiler (trimmed):

```text
FailCapture.java:8: error: local variables referenced from a lambda expression must be final or effectively final
            Runnable r = () -> System.out.println(counter + item);
                                                  ^
1 error
```

The loop's `counter++` reassigns the captured variable, so it is neither `final` nor effectively final.

## Functional interfaces and lambdas: capture fixed
<!-- bite: 5b203fe3-ef43-4d5a-a734-868169d0cb04 -->

The fix is the copy-the-counter idiom from the notes: capture a `final` local made from the changing value. Save as `CaptureFixedCheck.java` and run it:

```java
import java.util.List;

public class CaptureFixedCheck {
    public static void main(String[] args) {
        List<String> out = new java.util.ArrayList<>();
        for (String item : List.of("a", "b")) {
            final String label = item;
            Runnable r = () -> out.add(label);
            r.run();
        }
        System.out.println(out);

        int base = 40;
        Runnable two = () -> System.out.println("base+2=" + (base + 2));
        two.run();
    }
}
```

It printed `[a, b]` and `base+2=42`. Two details worth seeing: `out.add(label)` mutates the *object* the captured reference points at — capture freezes the variable, not its contents, the same `final` distinction as Fundamentals — and `base` was never reassigned, so it is effectively final and captures without ceremony.

**Done when** you can state the capture rule in one sentence and write the copy-to-`final` fix for a loop counter without looking at the refusal above.

## Worked example 1: a callback, an anonymous class and a lambda, references
<!-- bite: e5e02e21-58ba-4d69-8e1e-6bb616d93485 -->

**Step 2** — save as `FunctionalCheck.java` and run it. The `DeliverCallback` shape from the first bite, the anonymous/lambda pair from the second, and method references at the end:

```java
import java.io.IOException;
import java.math.BigDecimal;
import java.util.Comparator;
import java.util.List;

class Delivery {
    private final String body;
    Delivery(String body) { this.body = body; }
    public String getBody() { return body; }
}

@FunctionalInterface
interface DeliverCallback {
    void handle(String tag, Delivery msg) throws IOException;
}

class TxnF {
    private final String id;
    private final BigDecimal amount;
    TxnF(String id, String amount) { this.id = id; this.amount = new BigDecimal(amount); }
    public String getId() { return id; }
    public BigDecimal getAmount() { return amount; }
    @Override public String toString() { return id + ":" + amount.toPlainString(); }
}

public class FunctionalCheck {
    static void process(Delivery d) { System.out.println("processing delivery body=" + d.getBody()); }

    public static void main(String[] args) throws IOException {
        DeliverCallback cb = (tag, delivery) -> process(delivery);
        cb.handle("tag1", new Delivery("hello"));

        Runnable anonymous = new Runnable() {
            @Override public void run() { System.out.println("anonymous running"); }
        };
        Runnable lambda = () -> System.out.println("lambda running");
        anonymous.run();
        lambda.run();

        List<String> names = List.of("ada", "bola");
        names.forEach(System.out::println);
        System.out.println(names.stream().map(String::toUpperCase).toList());

        List<TxnF> txns = List.of(new TxnF("T2", "20.00"), new TxnF("T1", "30.00"));
        System.out.println(txns.stream().sorted(Comparator.comparing(TxnF::getAmount)).toList());
        System.out.println(txns.stream().map(t -> t.getAmount()).toList());
    }
}
```

It printed `processing delivery body=hello` through the lambda-typed callback, then `anonymous running` and `lambda running` — behaviourally the same line of output from the two shapes. The references printed `ada`, `bola` from `System.out::println`, `[ADA, BOLA]` from `String::toUpperCase`, and the sorted transactions `[T2:20.00, T1:30.00]` — amount ascending, answered by the getter reference inside `Comparator.comparing`.

**Done when** you can rewrite any one of the three reference lines as the lambda it abbreviates — `System.out::println` is `x -> System.out.println(x)` in a `Consumer`-shaped slot — and say why the anonymous class still prints the same word.

## Method references
<!-- bite: de2a8b8e-fa67-4a9d-92cc-4059740a8dc1 -->

When a lambda just calls one existing method, a **method reference** says so more directly — four forms:

```java
list.forEach(System.out::println);              // instance method of an arbitrary object
names.stream().map(String::toUpperCase)          // instance method on the stream element
     .map(Transaction::new)                      // constructor reference
     .sorted(Comparator.comparing(Transaction::getAmount));   // getter reference
```

`Transaction::getAmount` reads as "the function that, given a Transaction, returns its amount" — the same thing as `t -> t.getAmount()`, just without the noise.

The constructor form deserves its line: `Transaction::new` in a `map` slot is "given the constructor's arguments, build a Transaction" — used wherever a stream of raw parts becomes a stream of objects, and the form experiment programmes reach for once records enter in Modern Java.

## The Stream API
<!-- bite: 9dad359a-be12-4947-92a3-baf9e0904aca -->

A **stream** is a pipeline over a data source: a lazy chain of intermediate operations (`filter`, `map`, `sorted`, `distinct`, `limit`) ending in one terminal operation (`collect`, `toList`, `count`, `reduce`, `findFirst`, `anyMatch`) that actually runs the pipeline:

```java
List<SubscriptionRecord> active = subscriptions.values().stream()
        .filter(s -> s.getDebitAccount().equals(account))   // intermediate — lazy
        .filter(s -> "ACTIVE".equals(s.getStatus()))
        .sorted(Comparator.comparing(SubscriptionRecord::getCreatedAt))
        .toList();                                            // terminal — triggers execution
```

**Laziness matters**: nothing runs until the terminal op, and short-circuiting terminals (`findFirst`, `anyMatch`) stop early instead of processing the whole source. The next bite traces both halves with printed peeks, because "lazy" is the claim learners most often mis-picture as stage-by-stage bulk processing: elements actually flow through the whole chain one at a time.

## The Stream API: laziness traced, and a spent stream (intentional failure)
<!-- bite: 928c9a86-2f14-4938-a4f7-47e5efb44167 -->

**Step 3** — save as `StreamCheck.java` and run it. Two `peek` stages mark where each element is when, and an `anyMatch` counts how far the source was actually pulled:

```java
import java.time.LocalDate;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.Stream;

class SubscriptionRecord2 {
    private final String id;
    private final String debitAccount;
    private final String status;
    private final LocalDate createdAt;
    SubscriptionRecord2(String id, String debitAccount, String status, String createdAt) {
        this.id = id; this.debitAccount = debitAccount; this.status = status;
        this.createdAt = LocalDate.parse(createdAt);
    }
    public String getId() { return id; }
    public String getDebitAccount() { return debitAccount; }
    public String getStatus() { return status; }
    public LocalDate getCreatedAt() { return createdAt; }
    @Override public String toString() { return id; }
}

class TxnS {
    private final String id;
    private final String currency;
    TxnS(String id, String currency) { this.id = id; this.currency = currency; }
    public String getCurrency() { return currency; }
    @Override public String toString() { return id; }
}

public class StreamCheck {
    public static void main(String[] args) {
        System.out.println("building stream (nothing should print yet)...");
        Stream<Integer> lazy = Stream.of(1, 2, 3, 4)
                .peek(n -> System.out.println("  peek source " + n))
                .filter(n -> n % 2 == 0)
                .peek(n -> System.out.println("  peek after filter " + n))
                .map(n -> n * 10);
        System.out.println("still nothing from the stream; now terminal toList:");
        System.out.println("result=" + lazy.toList());

        int[] seen = {0};
        boolean anyBig = Stream.of(1, 2, 3, 4, 5, 6)
                .peek(n -> seen[0]++)
                .anyMatch(n -> n == 3);
        System.out.println("anyMatch ==3 found=" + anyBig + " elements seen=" + seen[0]);

        List<SubscriptionRecord2> subs = List.of(
                new SubscriptionRecord2("SUB2", "ACC1", "ACTIVE", "2026-01-15"),
                new SubscriptionRecord2("SUB1", "ACC1", "ACTIVE", "2026-01-01"),
                new SubscriptionRecord2("SUB3", "ACC1", "CANCELLED", "2026-01-20"),
                new SubscriptionRecord2("SUB4", "ACC2", "ACTIVE", "2026-01-05"));
        String account = "ACC1";
        List<SubscriptionRecord2> active = subs.stream()
                .filter(s -> s.getDebitAccount().equals(account))
                .filter(s -> "ACTIVE".equals(s.getStatus()))
                .sorted(Comparator.comparing(SubscriptionRecord2::getCreatedAt))
                .toList();
        System.out.println("active for ACC1 by createdAt=" + active);

        List<TxnS> txns = List.of(new TxnS("T1", "GHS"), new TxnS("T2", "USD"), new TxnS("T3", "GHS"));
        Map<String, List<TxnS>> byCurrency = txns.stream().collect(Collectors.groupingBy(TxnS::getCurrency));
        System.out.println("groupingBy currency=" + byCurrency);
        System.out.println("counting=" + txns.stream().collect(Collectors.counting())
                + " joining=" + txns.stream().map(TxnS::getCurrency).collect(Collectors.joining(",")));
    }
}
```

## The Stream API: laziness traced: what it printed
<!-- bite: 99abbfe3-faa6-497a-827b-674a203b8761 -->

It printed `building stream (nothing should print yet)...` and `still nothing from the stream; now terminal toList:` with **no peeks between them** — building the pipeline touched nothing. Then the terminal pulled: `peek source 1`, `peek source 2`, `peek after filter 2`, `peek source 3`, `peek source 4`, `peek after filter 4`, and `result=[20, 40]`. Note element $2$ travelled filter-then-map before element $3$ was even drawn from the source — per-element flow, not stage-by-stage batches. Then `anyMatch ==3 found=true elements seen=3`: the source $1$ to $6$ was pulled exactly $3$ times before the belt was cut. The project-shaped pipeline printed `active for ACC1 by createdAt=[SUB1, SUB2]` — account filter, status filter, then `sorted` by creation date, the `SubscriptionService` shape. Collectors printed `groupingBy currency={GHS=[T1, T3], USD=[T2]}` and `counting=3 joining=GHS,USD,GHS`.

## The Stream API: a spent stream (intentional failure)
<!-- bite: 276770e5-1889-442d-9920-7c5aa84e8778 -->

A stream is also **one-shot**. Reusing the same `Stream` object for a second terminal operation — a natural first mistake — throws. Trimmed real output from the run:

```text
[a, b]
Exception in thread "main" java.lang.IllegalStateException: stream has already been operated upon or closed
	at FailStreamReuse.main(FailStreamReuse.java:8)
```

(The first line, `[a, b]`, is the first terminal operation succeeding; the reuse is what throws.) Collections can be streamed repeatedly; a `Stream` object cannot — build it again from the source.

**Done when** you predicted the empty gap between the two building lines and the `seen=3` count, and can say why `sorted` in the subscription pipeline still yields `[SUB1, SUB2]` even though it must see every surviving element before answering.

## Seeing the stream pipeline
<!-- bite: 4c94d98c-726e-4b7d-9cb7-524415b3ae89 -->

The trace as one picture: silence while building, per-element pulls under the terminal, result $[20, 40]$, and the short-circuit cut at $3$ of $6$. Measured from the run above.

![Stream laziness pictured from the lesson run: building a pipeline of peeks filter and map prints nothing, then the terminal toList pulls one element at a time giving source 1, source 2, passed 2, source 3, source 4, passed 4 and the result 20 40, while anyMatch stops after seeing 3 of 6 elements when it finds a match](images/java-stream-laziness.svg)

## The Stream API: collectors and when not to stream
<!-- bite: c7d6cde7-5765-49f1-bdb4-914478a564c3 -->

`Collectors` build richer results — `groupingBy`, `toMap`, `joining`, `counting`:

```java
Map<String, List<Transaction>> byCurrency =
        txns.stream().collect(Collectors.groupingBy(Transaction::getCurrency));
```

Worked example 3 above ran `groupingBy`, `counting` and `joining` on the same three transactions: grouped `{GHS=[T1, T3], USD=[T2]}`, count $3$, joined `GHS,USD,GHS`.

**When *not* to reach for a stream**: a simple index-based loop, or one that mutates external state, is often clearer as a plain `for`. Streams shine for declarative transform/filter/aggregate pipelines, not for everything. And a parallel stream (`.parallelStream()`) is rarely the right lever — it splits work across the common ForkJoinPool and only helps for large, CPU-bound, side-effect-free workloads; on small or IO-bound data it's slower and riskier than a plain loop.

## Higher-order functions and composition
<!-- bite: 01df0886-06d0-441e-a7f3-db0fd537e3d5 -->

A **higher-order function** takes or returns a function — `map`, `filter`, and `Comparator.comparing` all are. `Function` and `Predicate` compose, which lets you build complex behavior from small named pieces:

```java
Predicate<Transaction> isLarge  = t -> t.getAmount().compareTo(THRESHOLD) > 0;
Predicate<Transaction> isGhs    = t -> "GHS".equals(t.getCurrency());
Predicate<Transaction> flag     = isLarge.and(isGhs);            // combine predicates

Function<Transaction, String> describe =
        ((Function<Transaction,BigDecimal>) Transaction::getAmount)
                .andThen(BigDecimal::toPlainString);            // f.andThen(g) = g(f(x))
```

`Comparator` composition (`comparing(...).thenComparing(...).reversed()`) is the most common real use — see [[languages/01-java/01-language/05-collections|Collections]].

The earnings of composition are naming and reuse: `flag` in the fragment is one test built from two named tests, each readable and reusable alone; `describe` is `getAmount` then `toPlainString`, read left to right as written. Worked example 4 runs both shapes over real transaction stand-ins.

## Method chaining and fluent APIs
<!-- bite: 5ebf2118-6d79-4d1a-aec5-f518026d140e -->

Returning `this` (or a new immutable copy) from each method lets calls chain into a readable pipeline — the basis of builders, streams, and `Optional`:

```java
SubscriptionRecord.builder().subscriptionId("SUB1").debitAmount("50.00").build();
```

The design principle is that each step returns something the next step can act on. Builders are covered in [[languages/01-java/03-tooling/03-lombok-and-builders|Lombok & Builders]].

That one line is a **fragment**: `builder()` there is the Lombok-generated apparatus of the Tooling section, not compiled in this lesson, and nothing in the run-verified programmes asserts it. What the runs do verify is the principle — every intermediate operation above returns a stream the next step consumes, and `Optional.map` returns an `Optional` the next call consumes.

## Optional — absence as a type
<!-- bite: 8f6f3e61-8867-4a2d-9818-d6b0f914af77 -->

`Optional<T>` makes "might be missing" explicit in the signature instead of relying on `null` and hoping callers check:

```java
public Optional<CountryDialingCode> fromIso(String iso) {
    return Arrays.stream(values()).filter(c -> c.matches(iso)).findFirst();
}

// Consuming it — no null check, no NPE:
String prefix = fromIso(country)
        .map(CountryDialingCode::prefix)
        .orElse("unknown");
```

Key operations: `map` / `flatMap` (transform if present), `filter`, `orElse` / `orElseGet` / `orElseThrow`, `ifPresent`.

## Optional: the primitive forms and the config lookup
<!-- bite: a0e62dd2-0e9b-401e-88a0-8dd89f3afba3 -->

`OptionalInt`/`OptionalLong`/`OptionalDouble` are the primitive-specialized versions that avoid boxing — the payment sandbox uses `OptionalInt` for reading a numeric config value that might be absent:

```java
OptionalInt retryAttempts = getConfigIntValue(config, "retryAttempts");
if (retryAttempts.isPresent() && retryAttempts.getAsInt() > 1) { /* validation error */ }
```

Worked example 4 runs this shape against a stand-in config map: present with value $3$, so the validation condition speaks.

## Optional: misuse shapes, run (intentional failures)
<!-- bite: 1beb5595-26d4-49ff-99e8-a370c02f197c -->

Three misuse shapes, each with its consequence run or stated. First, building an `Optional` the wrong way: `Optional.of(null)` throws immediately, trimmed real output:

```text
Exception in thread "main" java.lang.NullPointerException
	at java.base/java.util.Objects.requireNonNull(Objects.java:233)
	at java.base/java.util.Optional.of(Optional.java:113)
```

`Optional.of` demands a non-null value; `Optional.ofNullable(x)` is the constructor for values that may genuinely be absent, and `Optional.empty()` is the explicit empty. Second, eager defaults: `orElse(expensiveDefault())` evaluates its argument **before** `orElse` is called, present or not — Worked example 4 counts the calls and shows `orElseGet` paying none when a value is present. Third, the style rule: use `Optional` as a **return type** to signal optionality; don't use it for fields or method parameters (it adds allocation and awkwardness there).

## Worked example 4: composition, Optional consumption and the eager-default count
<!-- bite: 36dd0bf4-9606-46eb-8bca-031f19c15df4 -->

**Step 4** — save as `OptionalCheck.java` and run it. The composition fragment from Higher-order functions, the `fromIso`/`prefix` consumption from the Optional bite, the config lookup, and a call counter that exposes the eager `orElse`:

```java
import java.math.BigDecimal;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.OptionalInt;
import java.util.function.Function;
import java.util.function.Predicate;

enum CountryDialingCode {
    GHANA("233"), NIGERIA("234");
    private final String prefix;
    CountryDialingCode(String prefix) { this.prefix = prefix; }
    public String prefix() { return prefix; }
    boolean matches(String iso) { return name().equalsIgnoreCase(iso); }
}

class TxnO {
    private final String id;
    private final String currency;
    private final BigDecimal amount;
    TxnO(String id, String amount, String currency) { this.id = id; this.amount = new BigDecimal(amount); this.currency = currency; }
    public BigDecimal getAmount() { return amount; }
    public String getCurrency() { return currency; }
    public String getId() { return id; }
    @Override public String toString() { return id; }
}

public class OptionalCheck {
    static final BigDecimal THRESHOLD = new BigDecimal("100");

    static Optional<CountryDialingCode> fromIso(String iso) {
        return Arrays.stream(CountryDialingCode.values()).filter(c -> c.matches(iso)).findFirst();
    }

    static OptionalInt getConfigIntValue(Map<String, String> config, String key) {
        String raw = config.get(key);
        return raw == null ? OptionalInt.empty() : OptionalInt.of(Integer.parseInt(raw));
    }

    static int expensiveCalls = 0;
    static String expensiveDefault() { expensiveCalls++; System.out.println("  expensiveDefault() called"); return "fallback"; }

    public static void main(String[] args) {
        Predicate<TxnO> isLarge = t -> t.getAmount().compareTo(THRESHOLD) > 0;
        Predicate<TxnO> isGhs = t -> "GHS".equals(t.getCurrency());
        Predicate<TxnO> flag = isLarge.and(isGhs);
        List<TxnO> txns = List.of(new TxnO("T1", "150.00", "GHS"), new TxnO("T2", "150.00", "USD"), new TxnO("T3", "50.00", "GHS"));
        System.out.println("flagged=" + txns.stream().filter(flag).toList());
        System.out.println("not flagged=" + txns.stream().filter(flag.negate()).toList());

        Function<TxnO, String> describe =
                ((Function<TxnO, BigDecimal>) TxnO::getAmount).andThen(BigDecimal::toPlainString);
        System.out.println("describe T1=" + describe.apply(txns.get(0)));

        String prefix = fromIso("Ghana").map(CountryDialingCode::prefix).orElse("unknown");
        String missing = fromIso("Kenya").map(CountryDialingCode::prefix).orElse("unknown");
        System.out.println("prefix Ghana=" + prefix + " missing=" + missing);
        System.out.println("orElseGet=" + fromIso("Kenya").map(CountryDialingCode::prefix).orElseGet(() -> "via-get"));
        fromIso("NIGERIA").ifPresent(c -> System.out.println("ifPresent Nigeria prefix=" + c.prefix()));

        Map<String, String> config = new HashMap<>(Map.of("retryAttempts", "3"));
        OptionalInt retryAttempts = getConfigIntValue(config, "retryAttempts");
        System.out.println("retryAttempts present=" + retryAttempts.isPresent()
                + (retryAttempts.isPresent() ? " value=" + retryAttempts.getAsInt() : ""));
        if (retryAttempts.isPresent() && retryAttempts.getAsInt() > 1) System.out.println("validation passes (>1)");

        System.out.println("orElse with present value still calls expensiveDefault:");
        String a = fromIso("GHANA").map(CountryDialingCode::prefix).orElse(expensiveDefault());
        System.out.println("a=" + a + " calls so far=" + expensiveCalls);
        System.out.println("orElseGet with present value does not:");
        String b = fromIso("GHANA").map(CountryDialingCode::prefix).orElseGet(OptionalCheck::expensiveDefault);
        System.out.println("b=" + b + " calls so far=" + expensiveCalls);
    }
}
```

## Worked example 4: what it printed
<!-- bite: 3ccbff1b-d57a-41e6-a213-89416d85a3dd -->

It printed `flagged=[T1]` and `not flagged=[T2, T3]` — `isLarge.and(isGhs)` selected exactly the large Ghana-cedi transaction, and `negate()` took the complement. `describe T1=150.00` is `getAmount` composed with `toPlainString`. Consumption printed `prefix Ghana=233 missing=unknown`, then `orElseGet=via-get` on the empty case, then `ifPresent Nigeria prefix=234`. The config line printed `retryAttempts present=true value=3` and `validation passes (>1)`. ## Worked example 4: what it printed: the eager-default count
<!-- bite: 4e306164-62f0-4908-8889-b0cef97131e9 -->

The counter is the lesson: under `orElse with present value still calls expensiveDefault:` the method printed `expensiveDefault() called` and the tally read `calls so far=1` although a value was present — the argument was evaluated before the call, as Java arguments always are. Under `orElseGet` the tally stayed `calls so far=1`: the supplier was never invoked.

**Done when** you predicted both tallies — $1$ after `orElse`, still $1$ after `orElseGet` — and can say which shape a genuinely expensive fallback (a database call, a file read) must therefore use.

## The Java in this lesson
<!-- bite: 40a33c8e-f01a-4c06-851f-69c737aad39e -->

1. **Functional interfaces**: one abstract method, so a lambda stands in for an instance — `DeliverCallback cb = (tag, delivery) -> process(delivery);` ran and printed through the callback.
2. **Anonymous classes**: still the tool beyond one method (`TimerTask`); they can hold fields and multiple methods, a lambda cannot — both shapes printed `running` in Worked example 1.
3. **The shelf**: `Function<T,R>`, `Predicate<T>`, `Consumer<T>`, `Supplier<T>`, `BiFunction<T,U,R>` in `java.util.function`.
4. **Capture**: captured locals must be effectively final — `counter++` in the loop was refused (`must be final or effectively final`); the copy-to-`final` fix printed `[a, b]`.
## The Java in this lesson: continued
<!-- bite: 8c129fa2-7fd0-4fae-97c0-6a462b2b4b2c -->

5. **Method references**: `System.out::println`, `String::toUpperCase`, `Transaction::new`, `Transaction::getAmount` — each the lambda it abbreviates, without the noise.
6. **Streams**: intermediate operations are lazy, a terminal operation runs the pipeline one element at a time ($[20, 40]$ from $1..4$ traced), short-circuiting stops at $3$ of $6$ seen; `sorted` must see all survivors; a spent stream throws `IllegalStateException` on reuse.
7. **Collectors**: `groupingBy` grouped $\{GHS=[T1, T3], USD=[T2]\}$, `counting` gave $3$, `joining` gave `GHS,USD,GHS`.
8. **Composition**: `isLarge.and(isGhs)` flagged `[T1]`; `getAmount` composed `andThen` `BigDecimal::toPlainString` described `150.00`; comparators compose the same way.
9. **Optional**: return-type absence has a type — `fromIso("Ghana")` maps to `233`, a miss falls back to `unknown` without an NPE; `OptionalInt` carried the config retry count $3$; `Optional.of(null)` throws `NullPointerException` at construction; `orElse` evaluates eagerly (tally $1$) where `orElseGet` stays lazy (tally still $1$).

## Common pitfalls and traps
<!-- bite: 2ff0c0b2-40f2-4b03-a0f7-e176136e9b9c -->

1. **Capturing a reassigned local.** `counter++` then capturing `counter` — refused at compile time. Copy the changing value into a `final` local, or restructure so the captured variable is assigned once.
2. **Expecting stream stages to run in bulk.** Building prints nothing; under a terminal, element $2$ passed the filter and map before element $3$ was drawn. Code that assumes stage-by-stage side-effect order misreads traces like Worked example 3's.
3. **Reusing a spent stream.** A second terminal on the same `Stream` object throws `IllegalStateException: stream has already been operated upon or closed`. Build a fresh stream from the source (collections can be re-streamed; streams cannot).
4. **Eager fallbacks.** `orElse(expensive())` pays for `expensive()` on every call, present or not — the tally in Worked example 4 is $1$ either way. Expensive fallbacks belong in `orElseGet`.
## Common pitfalls and traps: continued
<!-- bite: 6166ebde-bb05-4494-a082-9c8235ec8977 -->

5. **`Optional.of(maybeNull)`.** Throws `NullPointerException` at construction. `ofNullable` for values that may be absent, `empty()` for the explicit miss.
6. **`Optional` as a field or parameter.** It is a return-type signal; stored or passed around it adds allocation and awkwardness without the signature benefit.
7. **Reaching for a stream for an index loop.** When the job needs indices or mutates outside state, a plain `for` says it more plainly; streams shine at declarative filter/map/aggregate.
8. **Parallelising small or IO-bound work.** `.parallelStream()` splits across the common pool and helps only large, CPU-bound, side-effect-free loads; on small data it is slower and riskier than the loop it replaced.
9. **Anonymous class where a lambda fits — and the reverse.** One-method jobs read shorter as lambdas; multi-method jobs (`TimerTask`) cannot be lambdas at all. Match the shape to the interface's abstract-method count.

## Check your understanding
<!-- bite: 618bd2ed-0bbd-421e-82ef-5edbabf98055 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d6618640" -->
   A stream pipeline is built — `filter`, `map`, `peek` — and no terminal operation is called. What has run?

   - [ ] Every stage once over the whole source
   - [x] Nothing: intermediate operations are lazy until a terminal operation pulls
   - [ ] The source has been fully read into a list

   <details><summary>Answer</summary>

   Nothing. Worked example 3 printed two building lines back to back with no peeks between them; the first peek appeared only under `toList()`. Laziness is the defining stream property, and the reason a built-but-unterminated pipeline is dead code.

   </details>

2. <!-- q: exact id="2ecf83a7" answer="3" -->
   `Stream.of(1, 2, 3, 4, 5, 6).peek(counter).anyMatch(n -> n == 3)` from Worked example 3, with `seen` counting peeks. Type `seen`.

   <details><summary>Answer</summary>

   $3$. `anyMatch` is short-circuiting: element $3$ satisfied the test, so elements $4$, $5$, $6$ were never pulled from the source. The run printed `elements seen=3`.

   </details>

3. <!-- q: gap id="cadc99d3" answers="effectively" -->
   A local variable captured by a lambda must be `final` or ___ final — which is why `counter++` inside the loop made the capture a compile error.

   <details><summary>Answer</summary>

   Effectively. Assigned once and never reassigned is effectively final; the increment in the failing programme broke it, and the fix copies the changing value into a `final` local before the lambda.

   </details>

4. <!-- q: mcq id="0af3c0a3" -->
   `Optional.ofNullableResult().orElse(expensiveDefault())` — a value is present. Does `expensiveDefault()` run?

   - [x] Yes: arguments are evaluated before the call, present or not
   - [ ] No: `orElse` skips its argument when a value is present
   - [ ] Yes, but only in a debug build

   <details><summary>Answer</summary>

   Yes — Worked example 4 counted it: tally $1$ after `orElse` with a present value, while `orElseGet` (which takes a supplier) left the tally untouched. Expensive fallbacks go through `orElseGet`.

   </details>

5. <!-- q: open id="767f58ae" -->
   Why does a `Stream` refuse a second terminal operation while a `List` happily streams twice?

   <details><summary>Answer</summary>

   Model answer: a stream is a one-shot pipeline description tied to a source iterator — running it consumes that iterator, and there is no rewinding. The run quoted here printed `[a, b]` for the first terminal and threw `IllegalStateException: stream has already been operated upon or closed` for the second. A collection still holds its elements after a stream over it is spent, so `list.stream()` builds a fresh pipeline each time.

   </details>

6. <!-- q: exact id="58746d8a" answer="230" -->
   `fromIso("Ghana").map(CountryDialingCode::prefix)` from Worked example 4 uses prefix `233`; suppose a new enum constant for Togo, with prefix `"228"`, were added after Ghana and Nigeria in the same order. Type `fromIso("TOGO").map(CountryDialingCode::prefix).orElse("unknown").length()`.

   <details><summary>Answer</summary>

   $3$. One step at a time: `fromIso` finds `TOGO`; `prefix` gives `"228"`; the value is present so `orElse` returns it; `"228"` has three characters, so the length is $\mathbf{3}$.

   </details>

## Check your understanding: worked problems
<!-- bite: b48102bd-8d76-4738-a2d6-90fc5340ad6a -->

1. <!-- q: exact id="be8bd051" answer="60" -->
   `Stream.of(1, 2, 3, 4).filter(n -> n % 2 == 0).map(n -> n * 10)` — the evens mapped, terminal `toList()`. Type the sum of the resulting list.

   <details><summary>Answer</summary>

   $60$. One step at a time: the filter keeps $2$ and $4$; the map gives $20$ and $40$; $20 + 40 = \mathbf{60}$. (Worked example 3's list was $[20, 40]$; this problem asks for its sum.)

   </details>

2. <!-- q: exact id="c08c4e77" answer="2" -->
   Transactions `T1` and `T3` priced in cedis and `T2` in dollars are grouped with `groupingBy(TxnS::getCurrency)` as in Worked example 3. Type the size of the cedi group.

   <details><summary>Answer</summary>

   $2$. One step at a time: `T1` joins `GHS`; `T2` joins `USD`; `T3` joins `GHS`. The `GHS` list is `[T1, T3]`, size $\mathbf{2}$ — the run printed `groupingBy currency={GHS=[T1, T3], USD=[T2]}`.

   </details>

3. <!-- q: mcq id="9edefed2" -->
   `isLarge.and(isGhs)` over `T1 = 150.00 GHS`, `T2 = 150.00 USD`, `T3 = 50.00 GHS` (threshold $100$) — which transactions does `filter(flag)` keep?

   - [ ] `T1` and `T2`
   - [x] `T1` only
   - [ ] `T1` and `T3`

   <details><summary>Answer</summary>

   `T1` only. `isLarge` keeps `T1`, `T2`; `isGhs` keeps `T1`, `T3`; the composed predicate keeps the intersection — large **and** Ghana-cedi — which is `T1`. Worked example 4 printed `flagged=[T1]`.

   </details>

4. <!-- q: open id="152c5998" -->
   A retry-config helper returns `OptionalInt`. A caller argues it should just return `int` with $-1$ for "absent". Give the two reasons this lesson's shape wins, naming the misuse the sentinel invites.

   <details><summary>Answer</summary>

   Model answer: first, the type carries the absence — `isPresent()` must be confronted before `getAsInt()`, where a bare `-1` flows silently into arithmetic as if it were a retry count of minus one. Second, there is no magic value to agree on or forget: $-1$, $0$ and `Integer.MAX_VALUE` have all played sentinel in real codebases, and each misread is a silent bug, while an empty `OptionalInt` throws on `getAsInt()` if the check is skipped. That throwing is the point — absence stated in the type cannot be used by accident, which is the whole `Optional` argument of this lesson.

   </details>

## Practice — independent task
<!-- bite: 10705bd4-7ff0-4bda-b31c-1c219993cd33 -->

In your own scratch folder:

1. Write `TraceCheck.java`: a stream over $1..6$ with peeks before and after a filter, terminated by `toList()`. Predict the exact interleaving in a comment first, then run and correct the comment to match.
2. Write `ComposeCheck.java`: two named predicates and a composed `Function` via `andThen` over your own small record type (id, amount, currency) — print the filtered list and one described element, in the shape of Worked example 4 but with your own threshold and currency.
3. Write `OptionalUseCheck.java`: a lookup returning `Optional<String>` over a small map, consumed with `map`, `orElseGet` with a counting supplier, and `ifPresent` — printing a present case, a missing case, and the supplier tally after each.

**Done when** your predicted trace matches the run (or your corrected comment says where it differed), the composed predicate selects exactly the intersection, and the supplier tally proves laziness: one increment for the missing case, none for the present one — each programme compiled and run.

## Tradeoffs, limits and extensions
<!-- bite: 1134d611-4ae0-435c-8b56-e0d40c2f1658 -->

Lambdas trade named-class ceremony for inline behaviour, and pay with the capture rule: effectively-final locals only, which is why loop counters copy into `final` before capture — and why mutation through a captured reference (Worked example 2's `out.add`) remains legal while the variable itself is frozen. Streams trade the plain `for`'s index-and-mutation freedom for declarative pipelines, and are lazy exactly until a terminal pulls — per element, with short-circuiting as the dividend and one-shot reuse as the price. Parallel streams are the standing temptation: large, CPU-bound, side-effect-free work only, across the common pool. `Optional` trades a `null` check at each call site for absence in the signature, and pays an object allocation where a sentinel `int` would not — the argument for keeping it a return type and reaching for `OptionalInt` where primitives are counted. Builders and fluent APIs generalise the chaining principle; their machinery belongs to the Tooling section, and the one builder line here stays a labelled fragment.

## Before moving on
<!-- bite: 4389cc61-6ffa-4517-8d84-9e6e55c0064b -->

Behaviour is now passable: lambdas fill single-method slots, captures obey their one rule, streams pull lazily and stop early, predicates compose into named tests, and absence carries a type. One question every programme so far has kept at arm's length is what happens when the work itself fails midway — a parse, a file, a lookup that throws.

**Next:** [[languages/01-java/01-language/07-exceptions|07 — Exceptions]]. Checked against unchecked, the exception hierarchy, custom exceptions, and try-with-resources — the failure side of every mechanism in this section.

## Related
<!-- bite: 1ba2a2b0-d25f-4923-809b-66e167be7ba1 -->
- [[languages/01-java/01-language/04-generics|Generics]] — the `<T,R>` type parameters on every functional interface
- [[languages/01-java/01-language/05-collections|Collections]] — what streams flow over
- [[languages/01-java/01-language/08-modern-java|Modern Java]] — pattern matching pairs with functional style

## About this lesson
<!-- bite: 5985e293-c271-40c4-a6c9-23ea1ebb6e1f -->

- **Source:** consolidated from the streams/lambdas/`Optional` material that used to live in `fundamentals`, drawn from both projects' real usage (the `SubscriptionService` stream filters and `OptionalInt` config lookups are actual code), plus the [roadmap.sh Java](https://roadmap.sh/java) functional nodes (higher-order functions, composition) the projects didn't name explicitly.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each with `javac -Xlint:all -d out <file>.java` and `java -cp out <Class>` — `FunctionalCheck` (callback through a lambda, anonymous and lambda `Runnable`s, method references, sorted amounts), `CaptureFixedCheck` (`[a, b]`, base $+2 = 42$), `StreamCheck` (silent build, per-element peek trace, result $[20, 40]$, `anyMatch` seen $3$ of $6$, active subscriptions `[SUB1, SUB2]`, grouping and counting), and `OptionalCheck` (flagged `[T1]`, `describe` $150.00$, prefix $233$/$234$, config $3$, eager-`orElse` tally $1$ against lazy-`orElseGet` tally unchanged). Intentional failures were run to capture real diagnostics, quoted trimmed and labelled in place: `FailCapture` (`local variables referenced from a lambda expression must be final or effectively final`), `FailStreamReuse` (`IllegalStateException: stream has already been operated upon or closed`, first terminal printed `[a, b]`), and `FailOptionalOfNull` (`NullPointerException` at `Optional.of`). Corrections against the original fragments, now run-verified in the printed programmes: the `DeliverCallback` sketch gains its stand-in `Delivery` type so the callback line compiles (Worked example 1), and the builder line in Method chaining is explicitly a labelled fragment, since `builder()` is Tooling-section Lombok machinery this batch does not compile.
- **Level:** Intermediate. **Covers:** functional interfaces and lambdas with the anonymous-class tradeoff, the `java.util.function` shelf, effectively-final capture refused and fixed, the four method-reference forms, the Stream API traced for laziness and short-circuiting with collectors and one-shot misuse, higher-order composition, fluent chaining as labelled principle, and `Optional`/`OptionalInt` consumption with its three misuse shapes run to ground.
