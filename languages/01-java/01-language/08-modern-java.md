---
id: b65f4d36-b2c5-4816-8db2-f31eb4bb7296
---

# Modern Java

**Modern Java is post-8 Java: records, sealed types, pattern matching, `var`, text blocks and switch expressions.**

## Before you start
<!-- bite: 466a8b49-a7ce-4c50-93a9-079ba5f4a6b7 -->

You need [[languages/01-java/01-language/03-oop|03 — OOP]] for inheritance and interfaces, because sealed types close a hierarchy you already know how to open. You also lean on [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for types and declarations (what `var` leaves unsaid), [[languages/01-java/01-language/05-collections|05 — Collections]] for the `HashMap` declaration `var` shortens, [[languages/01-java/01-language/06-functional-programming|06 — Functional Programming]] for the functional style pattern matching pairs with, and [[languages/01-java/01-language/07-exceptions|07 — Exceptions]] for the `IllegalArgumentException` a compact constructor throws.

After this lesson you will be able to:

1. Declare a record, validate it in a compact canonical constructor, and predict its generated `equals`/`hashCode`/`toString` and accessor names.
2. Seal an interface with `permits`, write an exhaustive pattern-matching `switch` with no `default`, and state the two compile-time refusals that guard it.
3. Use `instanceof` patterns and guarded patterns (`when`) in `switch`, deconstruct a record in a case label, and recognise a dominated case label.
4. Use `var` only where the initializer makes the type obvious, and state its hard limits — locals only, never `null`, never a field, parameter or return type.
5. Write text blocks with correct indentation stripping (and the `\s` trailing-space escape), and switch expressions with arrow labels, multiple labels and `yield`.

Study route: `var` and its refusal, text blocks, switch expressions, records (Worked example 1), sealed types and exhaustiveness (Worked example 2), pattern matching (Worked example 3), then `var`, text blocks and switches run together (Worked example 4).

## What modern Java is
<!-- bite: db7ef221-25b3-49d5-b70c-b49920ead385 -->

Failures now have a shape, and the Lombok-heavy project code behind this subject — `@Data` DTOs, hand-written type checks, colon switches with `break` — was written before the language grew built-ins for most of that boilerplate. But what did Java itself absorb? Java ships a new release every six months now, with a LTS every two years (8, 11, 17, 21, 25…). "Modern Java" here means the features that have genuinely changed how idiomatic code reads since Java 8: **records** generate the data-carrier boilerplate, **sealed** types close a hierarchy so the compiler can check a `switch` over it exhaustively, **pattern matching** binds and deconstructs in the case label, and `var`, text blocks and switch expressions tidy the lines around them. Each piece below is compiled and run complete under Java 21.

## Think of it like this
<!-- bite: a67f7a5d-6c5d-4792-9ebe-fc32ac600b8d -->

Think of the older style as cooking every meal from raw ingredients: grow the beans, grind the flour, then cook. Modern Java hands you some things pre-made — a record is a pre-cut data carrier with its constructor, equality and printing already done, and a sealed hierarchy is a set of labelled jars on a shelf whose contents the compiler can list completely, so a `switch` over the shelf can promise "every jar is handled".

**Where the analogy stops working.** A pre-cut ingredient changes nothing about the dish; a record changes the type itself — it is implicitly final, cannot be extended, and its fields are final, so the "pre-made" parts are also restrictions. And the shelf is closed by the compiler, not by convention: add a jar the shelf never listed and the build refuses, which no kitchen shelf ever did.

## Where we stopped
<!-- bite: 813a458b-8686-40c6-8e43-379ff35e0700 -->

Section 01 as written has no single threaded project, and this lesson keeps that shape: standalone scratch programmes — `RecordsCheck`, `SealedCheck`, `PatternCheck`, `ModernCheck` — no project tree. The source split from the original notes is preserved exactly: text blocks and switch expressions are real project code (the JDBC SQL statements and the payment sandbox's `ScenarioEngine`); records, sealed classes, pattern matching and `var` are **[reference]** — the projects predated or didn't adopt them, but they are the current idiomatic language and directly relevant to the Lombok-heavy DTO code the projects *did* write. That split is labelling, not behaviour: every complete programme below, reference material included, was compiled and run, and the About section says which is which.

## Terms used in modern Java
<!-- bite: 69b61b2a-f31c-4a06-b3fb-2242ce8816a1 -->

1. **Record**: An immutable data class where the compiler generates the constructor, private final fields, accessors (named after the components, no `get` prefix), `equals`, `hashCode` and `toString` from a one-line declaration.
2. **Canonical and compact constructors**: The canonical constructor takes every component; a **compact** canonical constructor — written with no parameter list — runs validation before the generated assignments, so a record can refuse bad state at construction.
3. **Sealed type**: A class or interface restricted by a `permits` clause to a named, closed set of direct subtypes. No other type may extend or implement it.
4. **Pattern matching**: Testing a type and binding a typed variable in one step — `o instanceof Transaction t` — and, in `switch`, deconstructing a record's components directly in the case label.
5. **Guarded pattern**: A pattern with a `when` condition, `case String s when s.length() > 3`, tried only when both the type test and the condition pass.

## Terms used in modern Java: continued
<!-- bite: 885f3e08-805d-4558-9a3d-541259a7284a -->

6. **`var`**: Local-variable type inference — the compiler infers the declared type from the initializer. The variable is still statically typed; the type is fixed at compile time, just not spelled out.
7. **Text block**: A multi-line string literal delimited by `"""` (Java 15+), replacing fragile concatenation for SQL, JSON and HTML. Indentation common to all lines is stripped based on the closing delimiter.
8. **Switch expression**: A `switch` that produces a value: arrow labels, no fall-through, no `break`, comma-separated multiple labels, and compiler-checked exhaustiveness. A multi-line `{ }` arm returns its value with `yield`.

**Done when** each term can be pointed at in the programmes below — the exhaustiveness refusal first, since it is the payoff the whole sealed/pattern-matching trio exists for.

## `var` — local type inference
<!-- bite: 18c6d495-876a-49d7-a2dd-2f05ced1be19 -->

`var` lets the compiler infer a local variable's type from its initializer. It's still **statically typed** — `var` is not `Object` and not dynamic; the type is fixed at compile time, just not spelled out:

```java
var subscriptions = new HashMap<String, SubscriptionRecord>();   // inferred as HashMap<String, SubscriptionRecord>
var total = BigDecimal.ZERO;
```

Use it where the type is obvious from the right-hand side (cuts noise on verbose generics); avoid it where it hurts readability (`var x = getThing()` hides what `x` is). Locals only — not fields, not method parameters or return types. Worked example 4 runs both lines' shapes and prints the inferred runtime class, so "inferred, not dynamic" is measured rather than asserted.

## `var` — local type inference: the null refusal (intentional failure)
<!-- bite: bfe9ed4e-e167-433d-a2db-12432e6313e9 -->

Inference needs something to infer **from**. A `null` initializer carries no type, and the compiler refuses (trimmed real diagnostic from `FailVar.java`):

```text
FailVar.java:3: error: cannot infer type for local variable nothing
  (variable initializer is 'null')
1 error
```

That single refusal states the boundary of the feature: `var` reads the type off its initializer, so an initializer that says nothing (`null`) — or is absent, as a field or parameter declaration would require — has nothing to read. The other limits follow from the same definition: locals only, because a field, parameter or return type must *declare* its type for other code to rely on.

## Text blocks
<!-- bite: b7f2c7dc-19c5-4e3e-83b0-9ebb39d7c9d1 -->

Multi-line string literals (`"""`), Java 15+ — they replace fragile concatenation for SQL, JSON, HTML. Leading whitespace common to all lines is stripped based on the closing delimiter's indentation:

```java
String sql = """
        INSERT INTO transactions (id, amount)
        VALUES (?, ?)
        """;
```

Real project use: every JDBC SQL statement and the OpenAPI description Markdown. `\s` at line-end forces a trailing space that would otherwise be trimmed — Worked example 4 measures both: the SQL's first line reads `INSERT INTO transactions (id, amount)` with no leading spaces, and a `\s`-terminated line measures length $6$ (`hello` plus the forced space).

## Switch expressions
<!-- bite: d36377b6-ded3-4c0c-9971-c163755b29e0 -->

Modern `switch` is an **expression** that produces a value — arrow labels, no fall-through, no `break`, and the compiler can enforce exhaustiveness:

```java
String message = switch (responseCode) {
    case "01"        -> "Success";
    case "100", "101" -> "Failed";        // multiple labels
    default          -> "Unknown";
};
```

The payment sandbox's `ScenarioEngine` maps account suffixes to outcomes this way. A `yield` statement returns a value from a multi-line `{ }` case body.

## Switch expressions: the beginner form
<!-- bite: 20472bd0-3d5c-444c-8383-33f6276170fc -->

At the beginner level the point is simpler: the **arrow (enhanced) switch replaces a long `else if` chain** that all tests the same variable. Each `case` runs only its own arm — there's no fall-through and no `break` to forget, which is exactly the bug the old colon-and-`break` switch invited. Comma-separated labels collapse duplicate arms, and `default` plays the role of the trailing `else`:

```java
String day = scanner.nextLine();
switch (day) {
    case "Saturday", "Sunday" -> System.out.println("Weekend");
    case "Monday", "Tuesday", "Wednesday", "Thursday", "Friday" -> System.out.println("Weekday");
    default -> System.out.println(day + " is not a day");
}
```

## Switch expressions: the calculator
<!-- bite: f6bf9dad-a448-4293-ab0b-d8b1e62958c0 -->

A worked project — the beginner **calculator**, dispatching on a `char` operator (note the single-quoted `char` labels and the multi-line `{ }` arm guarding divide-by-zero):

```java
try (Scanner scanner = new Scanner(System.in)) {
    System.out.print("First number: ");
    double a = scanner.nextDouble();
    System.out.print("Operator (+ - * / ^): ");
    char op = scanner.next().charAt(0);        // take the first typed char
    System.out.print("Second number: ");
    double b = scanner.nextDouble();

    Double result = switch (op) {
        case '+' -> a + b;
        case '-' -> a - b;
        case '*' -> a * b;
        case '/' -> b == 0 ? null : a / b;     // guard divide-by-zero
        case '^' -> Math.pow(a, b);
        default  -> null;                      // invalid operator
    };

    if (result == null) System.out.println("Invalid operation");
    else                System.out.printf("Result: %.2f%n", result);
}
```

That calculator is a **fragment** in its original interactive form (it reads three values from standard input). Worked example 4 runs the same switch shape with fixed inputs — $12 \div 4$ and a zero-divisor guard — so the dispatch arithmetic is measured without a keyboard; the adaptation is stated there and in About this lesson.

## Records — the data carrier
<!-- bite: 2981314e-1bde-4e14-ace2-4f59bf442141 -->

A `record` is an immutable data class where the compiler generates the constructor, private final fields, accessors, `equals`, `hashCode`, and `toString` from a one-line declaration:

```java
public record CancelRequest(String subscriptionId, String reason) {}
```

That single line replaces exactly the boilerplate Lombok's `@Data` generates — which is the honest connection to the projects: they used `@Data` because records either didn't exist yet or weren't adopted. **Records are the language's built-in answer to the same problem Lombok solves**, with no annotation processor and no dependency:

| | Lombok `@Data` class | `record` |
|---|---|---|
| Mutability | mutable (has setters) | **immutable** (no setters, final fields) |
| Dependency | Lombok (compile-time) | none — pure language |
| `equals`/`hashCode`/`toString` | generated | generated |
| Inheritance | can extend a class | cannot extend (can implement interfaces) |
| Best for | mutable entities/records | DTOs, value objects, tuples |

## Records — the data carrier: the DTO default
<!-- bite: 5af663d3-44b9-447b-9646-deab14174f36 -->

For a request/response DTO — inherently immutable, value-based — a record is the better modern default. See [[languages/01-java/03-tooling/03-lombok-and-builders|Lombok & Builders]] for where Lombok still earns its place (mutable entities, `@Builder`, `@Slf4j`).

## Records — the data carrier: the compact constructor
<!-- bite: d7def3b1-41b3-410a-b364-87eb81e5a41d -->

You can add validation in a **compact canonical constructor**:

```java
public record Money(BigDecimal amount, String currency) {
    public Money {                                  // compact constructor — no parameter list
        if (amount.signum() < 0) throw new IllegalArgumentException("negative amount");
    }
}
```

## Worked example 1: records, compact validation and copy equality
<!-- bite: 1eccdf1b-1041-4d6b-9d81-e153700d2efd -->

**Step 1** — save as `RecordsCheck.java` and run it. Predict before running: the `toString` shape, whether two equal copies compare equal, and what the negative amount does.

```java
import java.math.BigDecimal;

record CancelRequest(String subscriptionId, String reason) {}

record Money(BigDecimal amount, String currency) {
    public Money {
        if (amount.signum() < 0) throw new IllegalArgumentException("negative amount");
    }
}

public class RecordsCheck {
    public static void main(String[] args) {
        Money m1 = new Money(new BigDecimal("12.50"), "GHS");
        Money m2 = new Money(new BigDecimal("12.50"), "GHS");
        System.out.println("m1=" + m1);
        System.out.println("amount=" + m1.amount() + " currency=" + m1.currency());
        System.out.println("equal copies=" + m1.equals(m2));
        System.out.println("same hash=" + (m1.hashCode() == m2.hashCode()));

        CancelRequest c = new CancelRequest("SUB1", "customer asked to cancel");
        System.out.println("cancel=" + c);

        try {
            new Money(new BigDecimal("-1.00"), "GHS");
            System.out.println("BUG: negative accepted");
        } catch (IllegalArgumentException e) {
            System.out.println("negative refused: " + e.getMessage());
        }
    }
}
```

## Worked example 1: what it printed
<!-- bite: 2e99f194-70c5-4e76-86f2-a944d0c434c3 -->

It printed `m1=Money[amount=12.50, currency=GHS]` — the generated `toString` names the record and every component — then `amount=12.50 currency=GHS` through the accessor names `amount()` and `currency()` (no `get` prefix, ever, for a record). Two separately constructed copies reported `equal copies=true` and `same hash=true`: equality and hashing are generated over all components. `cancel=CancelRequest[subscriptionId=SUB1, reason=customer asked to cancel]` is the one-line DTO from the Records bite, printed. And the compact constructor refused the negative: `negative refused: negative amount` — validation ran before the generated assignment, so no half-built `Money` escaped.

**Done when** you can write the one-line record, name its accessors without a `get`, and say where validation goes and why it runs before the fields exist.

## Sealed classes
<!-- bite: d3406d8f-02e8-475f-939b-715832696d56 -->

A `sealed` type restricts *which* classes may extend or implement it — the hierarchy is closed and known to the compiler:

```java
public sealed interface PaymentEvent permits Authorized, Declined, Refunded {}
public record Authorized(String id) implements PaymentEvent {}
public record Declined(String id, String reason) implements PaymentEvent {}
public record Refunded(String id, BigDecimal amount) implements PaymentEvent {}
```

The payoff is exhaustiveness: because the compiler knows the complete set of subtypes, a `switch` over a sealed type needs **no `default`** and will fail to compile if you add a new subtype and forget to handle it — turning "did I cover every case?" from a runtime hope into a compile-time guarantee. This pairs directly with pattern matching.

## Worked example 2: an exhaustive switch over a sealed hierarchy
<!-- bite: b0aafa6e-d5e4-4f7b-8b84-87185806deae -->

**Step 2** — save as `SealedCheck.java` and run it. Note the switch has **no `default`**: three cases cover the three permitted subtypes, and the `Declined` case deconstructs the record instead of naming a variable.

```java
import java.math.BigDecimal;

sealed interface PaymentEvent permits Authorized, Declined, Refunded {}

record Authorized(String id) implements PaymentEvent {}
record Declined(String id, String reason) implements PaymentEvent {}
record Refunded(String id, BigDecimal amount) implements PaymentEvent {}

public class SealedCheck {
    static String describe(PaymentEvent e) {
        return switch (e) {
            case Authorized a -> "authorized " + a.id();
            case Declined(var id, var reason) -> "declined " + id + ": " + reason;
            case Refunded r -> "refunded " + r.id() + " " + r.amount().toPlainString();
        };
    }

    public static void main(String[] args) {
        System.out.println(describe(new Authorized("P1")));
        System.out.println(describe(new Declined("P2", "insufficient funds")));
        System.out.println(describe(new Refunded("P3", new BigDecimal("30.00"))));
    }
}
```

## Worked example 2: what it printed
<!-- bite: dd8897d0-d110-47c5-86dc-f6e60a7579c9 -->

It printed `authorized P1`, then `declined P2: insufficient funds` — the deconstruction pattern bound `id` and `reason` straight from the record's components, with no cast and no accessor call in the case label — and `refunded P3 30.00`. The switch compiled with no `default` at all: exhaustiveness was discharged by the `permits` clause listing exactly these three subtypes.

**Done when** you can say which list the compiler checked the switch against, and what breaks — loudly, at compile time — the day a fourth permitted subtype is added.

## Seeing the sealed hierarchy checked
<!-- bite: 67e8a3a0-1301-403c-b115-815126558844 -->

The hierarchy and its three cases as one picture: one case per permitted subtype, deconstruction on `Declined`, no `default` needed. Measured from the run above.

![Sealed hierarchy exhaustiveness pictured from the lesson run: PaymentEvent permits Authorized Declined and Refunded, one switch case per subtype with the Declined record deconstructed and no default needed, so forgetting a case or adding an unlisted subtype fails at compile time instead of falling through at runtime](images/java-sealed-exhaustiveness.svg)

## Sealed classes: the two compiler refusals (intentional failures)
<!-- bite: 0c7c6087-00b1-4e3b-b396-d2fee95e6ada -->

Both directions of the guarantee were run as intentional failures. First, drop the `Refunded` case from `describe` (no `default` added) and compile: trimmed real diagnostic —

```text
FailSealed.java:11: error: the switch expression does not cover all possible input values
1 error
```

Second, widen the hierarchy from the other side — a record `Extra` implementing `PaymentEvent` without being listed in `permits`:

```text
FailPermit.java:4: error: class is not allowed to extend sealed class: PaymentEvent (as it is not listed in its 'permits' clause)
1 error
```

Together they close both loopholes: a `switch` that forgets a permitted subtype will not compile, and a subtype that was never permitted cannot sneak into the hierarchy. "Did I cover every case?" stops being a runtime hope in both directions.

## Pattern matching
<!-- bite: dfa2a0df-84c8-44ac-a8c1-64deb1438227 -->

**`instanceof` patterns** bind the cast variable in one step, killing the classic test-then-cast dance:

```java
// Old
if (o instanceof Transaction) { Transaction t = (Transaction) o; use(t); }
// Pattern matching
if (o instanceof Transaction t) { use(t); }        // t is in scope and typed when the test passes
```

## Pattern matching: in `switch`
<!-- bite: 9957e070-4903-42bf-9fde-199ca67b6f48 -->

**Pattern matching in `switch`** dispatches on type and deconstructs records in one expression — combined with sealed types, it's exhaustive:

```java
String describe(PaymentEvent e) {
    return switch (e) {
        case Authorized a          -> "authorized " + a.id();
        case Declined(var id, var reason) -> "declined " + id + ": " + reason;   // record deconstruction
        case Refunded r            -> "refunded " + r.id() + " " + r.amount();
        // no default needed — the sealed hierarchy is complete
    };
}
```

This trio — sealed types + records + pattern matching switch — is Java's answer to algebraic data types and the modern alternative to the visitor pattern for closed hierarchies. Worked example 3 runs the guarded form, where a case matches only when its `when` condition also passes.

## Worked example 3: guarded patterns over plain `Object`
<!-- bite: f6773bf2-7ae4-4cb3-95dc-f5abe4451202 -->

**Step 3** — save as `PatternCheck.java` and run it. Predict each line: which arm a long string, a short string, a negative integer, `null`, and a `Double` each land in.

```java
public class PatternCheck {
    static String classify(Object o) {
        return switch (o) {
            case String s when s.length() > 3 -> "long text: " + s;
            case String s -> "short text: " + s;
            case Integer i when i < 0 -> "negative " + i;
            case Integer i -> "non-negative " + i;
            case null -> "null";
            default -> "other";
        };
    }

    public static void main(String[] args) {
        Object o = "hello";
        if (o instanceof String t) {
            System.out.println("instanceof pattern: " + t.toUpperCase());
        }
        System.out.println(classify("Ghana"));
        System.out.println(classify("GH"));
        System.out.println(classify(-5));
        System.out.println(classify(7));
        System.out.println(classify(null));
        System.out.println(classify(2.5));
    }
}
```

## Worked example 3: what it printed
<!-- bite: a8156792-151a-494a-bb2d-743f006f23ed -->

It printed `instanceof pattern: HELLO` — `t` was typed `String` inside the branch with no cast — then `long text: Ghana` (the guard `s.length() > 3` passed), `short text: GH` (the guard failed, so dispatch fell through to the unguarded `String` case), `negative -5`, `non-negative 7`, `null` (explicit `case null`, no NullPointerException), and `other` for the `Double`. Guarded cases are tried in order and skipped when their condition fails; the unguarded cases beneath them remain reachable precisely because the guards above may decline.

**Done when** each of the seven outputs is traced to its arm, including why `"GH"` reaches the second `String` case instead of the first.

## Pattern matching: a dominated case, refused (intentional failure)
<!-- bite: 8ff359a3-7e2f-45f0-96ab-6b923d652f8b -->

That reachability is policed. Put an **unconditional** pattern first and everything beneath it is dead — the compiler refuses both the domination and the now-pointless `default` (trimmed real diagnostics from `FailDominance.java`, whose switch opened with `case Object any -> "any"`, then `case String s`, then `default`):

```text
FailDominance.java:6: error: switch has both an unconditional pattern and a default label
FailDominance.java:5: error: this case label is dominated by a preceding case label
2 errors
```

The rule to carry away: a case label that can never be reached — because an earlier unconditional pattern already matches everything it would match — is a compile error, not a warning. Guards are what keep a general case honest; without one, the compiler treats the label below as unreachable and says so.

## Worked example 4: `var`, text blocks and switch expressions, run together
<!-- bite: 6daf30fa-e725-4fcb-8b41-1a9781dc7374 -->

**Step 4** — save as `ModernCheck.java` and run it. This is the everyday-lines programme: `var` with its inferred class printed, a text-block SQL statement, the `\s` trailing space measured by length, the response-code switch as value and with `yield`, the day switch on a fixed day, and the calculator's switch shape on fixed inputs (the interactive original is the fragment in Switch expressions above; the inputs here are fixed so the run is reproducible).

```java
import java.math.BigDecimal;
import java.util.HashMap;

public class ModernCheck {
    public static void main(String[] args) {
        var total = BigDecimal.ZERO.add(new BigDecimal("2.50"));
        System.out.println("var infers: " + total.getClass().getSimpleName() + " " + total.toPlainString());
        var subs = new HashMap<String, Integer>();
        subs.put("SUB1", 1);
        System.out.println("var map size=" + subs.size());

        String sql = """
                INSERT INTO transactions (id, amount)
                VALUES (?, ?)
                """;
        System.out.println("sql first line=[" + sql.lines().findFirst().orElse("") + "]");

        String spaced = """
                hello\s
                world
                """;
        String first = spaced.lines().findFirst().orElse("");
        System.out.println("trailing-space line length=" + first.length());

        String responseCode = "101";
        String message = switch (responseCode) {
            case "01" -> "Success";
            case "100", "101" -> "Failed";
            default -> "Unknown";
        };
        System.out.println("switch value: " + message);

        String label = switch (responseCode) {
            case "01" -> {
                String s = "Success";
                yield s;
            }
            case "100", "101" -> {
                yield "Failed";
            }
            default -> "Unknown";
        };
        System.out.println("yield value: " + label);

        String day = "Sunday";
        switch (day) {
            case "Saturday", "Sunday" -> System.out.println("Weekend");
            case "Monday", "Tuesday", "Wednesday", "Thursday", "Friday" -> System.out.println("Weekday");
            default -> System.out.println(day + " is not a day");
        }

        double a = 12.0;
        char op = '/';
        double b = 4.0;
        Double result = switch (op) {
            case '+' -> a + b;
            case '-' -> a - b;
            case '*' -> a * b;
            case '/' -> b == 0 ? null : a / b;
            case '^' -> Math.pow(a, b);
            default -> null;
        };
        System.out.println(result == null ? "Invalid operation"
                : String.format("Result: %.2f", result));

        double zero = 0.0;
        char slash = '/';
        Double bad = switch (slash) {
            case '+' -> a + zero;
            case '-' -> a - zero;
            case '*' -> a * zero;
            case '/' -> zero == 0 ? null : a / zero;
            case '^' -> Math.pow(a, zero);
            default -> null;
        };
        System.out.println(bad == null ? "Invalid operation (divide by zero guarded)" : bad);
    }
}
```

## Worked example 4: what it printed
<!-- bite: 6d18df83-77e5-441a-92fc-91240bad9459 -->

It printed `var infers: BigDecimal 2.50` — the inferred type is the real `BigDecimal`, fixed at compile time — and `var map size=1`. The text block's first line printed `[INSERT INTO transactions (id, amount)]` with the common indentation stripped, and the `\s` line measured `trailing-space line length=6`: `hello` plus the one forced space. Both switch shapes printed `Failed` for response code `"101"` (multi-label arm, once as an expression value and once through `yield`), the fixed day printed `Weekend` with no fall-through, the calculator shape printed `Result: 3.00` for $12 \div 4$, and the zero divisor was guarded to `Invalid operation (divide by zero guarded)` instead of an infinite decimal.

**Done when** you predicted all eight lines — in particular the length $6$ and both `Failed` lines — and can say why the day switch prints exactly one line even though a colon switch would have needed a `break` to stop at one.

## Why this matters even against a Lombok/JDBC codebase
<!-- bite: 462900f2-1a14-4bb4-a2e9-536e741bc0ed -->

The projects this domain is built from used `@Data` DTOs and hand-written type checks because that was the idiom at the time. Knowing records/sealed/pattern-matching is what lets you *modernize* that code with judgment — swapping an immutable DTO to a record, or replacing a chain of `instanceof`-and-cast with an exhaustive switch — rather than cargo-culting the old style forward.

## The Java in this lesson
<!-- bite: 1fadd8e5-2d22-4cd3-a7dc-de4e654e3a1b -->

1. **`var`**: local type inference from the initializer — still statically typed (`var infers: BigDecimal`), locals only; `var nothing = null` was refused (`cannot infer type for local variable nothing`).
2. **Text blocks**: `"""` literals with indentation stripped from the closing delimiter (`INSERT INTO transactions (id, amount)` printed clean); `\s` forces a trailing space (measured length $6$).
3. **Switch expressions**: arrow labels, multi-label arms, no fall-through; a value from the expression (`switch value: Failed`) or from `yield` in a block arm (`yield value: Failed`); the calculator dispatch ran fixed inputs ($12 \div 4 = 3.00$, zero guarded).

## The Java in this lesson: continued
<!-- bite: beccd7fb-d033-4f2e-a6c7-9e5707ac8b5c -->

4. **Records**: one line generates constructor, final fields, accessors `amount()`/`currency()`, `equals`/`hashCode` (copies equal, same hash) and `toString` (`Money[amount=12.50, currency=GHS]`); a compact canonical constructor validates before assignment (negative refused). Immutable, cannot extend, no dependency — the built-in answer to Lombok `@Data` for DTOs.
5. **Sealed types**: `permits` closes the hierarchy; a switch over it needs no `default` (`authorized P1` … `refunded P3 30.00`). Forgetting a case was refused (`the switch expression does not cover all possible input values`); an unlisted subtype was refused (`not listed in its 'permits' clause`).
6. **Pattern matching**: `instanceof` patterns bind typed variables (`HELLO` printed with no cast); record patterns deconstruct in the label (`declined P2: insufficient funds`); guarded patterns try conditions in order (`long text` / `short text`); a dominated case label is a compile error (`this case label is dominated by a preceding case label`).

## Common pitfalls and traps
<!-- bite: d4f8e9e8-1736-42da-a6b8-56f126e99abe -->

1. **`var` hiding the type.** `var x = getThing()` compiles and tells the reader nothing. Use `var` where the initializer is the type statement — `new HashMap<...>(...)`, `BigDecimal.ZERO.add(...)` — not as a default.
2. **`var` from `null`.** There is nothing to infer from, and the compiler refuses. Write the type out.
3. **Expecting `var` on fields or parameters.** Inference is locals-only; a field or a signature must declare its type.
4. **Text-block indentation drift.** Stripping keys off the closing delimiter's indentation, so moving the closing delimiter silently changes every line's leading spaces.

## Common pitfalls and traps: continued
<!-- bite: ee9ac278-a706-42b9-9f3d-b410610fde80 -->

5. **Mutable where a record fits — and the reverse.** A record is immutable and final; an entity that must change after construction still wants a class (often Lombok's) — and a DTO written as a mutable class pays boilerplate for nothing.
6. **Forgetting a sealed case and adding `default` to silence it.** `default` throws the exhaustiveness guarantee away — the missing case then compiles and silently mis-handles the new subtype. Let the refusal do its job.
7. **Unconditional pattern first.** `case Object any` dominates every label beneath it; the dominated labels (and a redundant `default`) are compile errors. General patterns go last, or carry a guard.
8. **Colon-switch habits in arrow switches.** No fall-through exists to manage: each arm runs alone, and a block arm returns with `yield`, never `break` or `return`.

## Check your understanding
<!-- bite: 608d42c4-b919-4df5-8761-a4f01dbd09bf -->

Try each one before you open the answer.

1. <!-- q: mcq id="a20f1e57" -->
   `classify` in Worked example 3 receives the string `"GH"`. Which arm handles it?

   - [ ] `case String s when s.length() > 3`
   - [x] `case String s` (the unguarded one)
   - [ ] `case null`

   <details><summary>Answer</summary>

   The unguarded `String` case. The guarded arm's type test passes but its condition — length greater than $3$ — fails for a $2$-character string, so dispatch falls through to the next `String` case and prints `short text: GH`. Guards decline; they do not error.

   </details>

2. <!-- q: exact id="e6e88c91" answer="6" -->
   In Worked example 4 the text block line `hello\s` is measured with `lines().findFirst()`. Type the measured length of that first line.

   <details><summary>Answer</summary>

   $6$. One step at a time: the literal text is `hello`; the `\s` escape at line-end forces one trailing space that stripping would otherwise remove; $5 + 1 = \mathbf{6}$. The run printed `trailing-space line length=6`.

   </details>

3. <!-- q: gap id="99f27016" answers="permits" -->
   A sealed interface declares the complete list of subtypes it allows in its ___ clause.

   <details><summary>Answer</summary>

   Permits. `sealed interface PaymentEvent permits Authorized, Declined, Refunded` is the closed list the compiler checks both directions: an unlisted subtype is refused to extend it, and a `switch` missing one of the three is refused to compile.

   </details>

4. <!-- q: mcq id="d0fa794a" -->
   Two calls construct `new Money(new BigDecimal("12.50"), "GHS")`. What does the generated equality report?

   - [x] `true` — equal components, equal hash codes
   - [ ] `false` — distinct objects are never equal
   - [ ] It depends on object identity

   <details><summary>Answer</summary>

   `true`, with equal hash codes. Worked example 1 printed `equal copies=true` and `same hash=true`: a record's `equals`/`hashCode` are generated over all components, which is the boilerplate the one-line declaration replaces.

   </details>

5. <!-- q: open id="6c418dac" -->
   Why does `var nothing = null` fail to compile, when `var total = BigDecimal.ZERO.add(...)` succeeds?

   <details><summary>Answer</summary>

   Model answer: `var` has no type of its own — it is inferred from the initializer, and the inference needs a type to read. `BigDecimal.ZERO.add(...)` has the concrete type `BigDecimal` (the run printed `var infers: BigDecimal`), while `null` carries no type at all, so there is nothing to infer and the compiler refuses, quoting `cannot infer type for local variable nothing`. The variable would still be statically typed either way — `var` only omits writing the type, never creates a dynamic one.

   </details>

6. <!-- q: exact id="241a2791" answer="3" -->
   The sealed `PaymentEvent` in Worked example 2 permits three subtypes. Type the number of case labels its exhaustive `describe` switch carries.

   <details><summary>Answer</summary>

   $3$. One step at a time: the `permits` clause lists `Authorized`, `Declined`, `Refunded`; the switch carries one label per subtype — an ordinary label, a deconstructing `Declined(var id, var reason)`, and a `Refunded` label — with no `default`. Dropping any one was refused (`the switch expression does not cover all possible input values`), so $\mathbf{3}$ labels, no more, no fewer.

   </details>

## Check your understanding: worked problems
<!-- bite: f784b7b0-538b-4b4c-8116-7c29546386d1 -->

1. <!-- q: exact id="bdb33d1d" answer="3" -->
   The calculator switch from Worked example 4 runs with $a = 12.0$, operator `'/'`, and $b = 4.0$. Type the sum of the result's digits as printed by `%.2f` — the printed text is `3.00`.

   <details><summary>Answer</summary>

   $3$. One step at a time: the `'/'` arm runs because $b \ne 0$; $12.0 / 4.0 = 3.0$; formatted to two places, `3.00`; the digit sum is $3 + 0 + 0 = \mathbf{3}$. (With $b = 0$ the same arm yields `null` and the guard prints `Invalid operation` instead.)

   </details>

2. <!-- q: mcq id="5c930bd2" -->
   `classify(-5)` in Worked example 3: which arm matches, and what prints?

   - [ ] `case Integer i` — the first integer arm
   - [x] `case Integer i when i < 0` — prints `negative -5`
   - [ ] `default` — prints `other`

   <details><summary>Answer</summary>

   The guarded arm. `-5` is an `Integer`, the type test passes, and the guard $i < 0$ holds, so the first matching arm wins and prints `negative -5`. Had the guard failed (as with `7`), dispatch would have fallen to the unguarded `Integer` case.

   </details>

3. <!-- q: exact id="7590cc54" answer="0" -->
   `describe(new Declined("P2", "insufficient funds"))` from Worked example 2 deconstructs the record in its case label. Type the number of times an accessor such as `id()` is called in that arm.

   <details><summary>Answer</summary>

   $0$. One step at a time: the label `Declined(var id, var reason)` binds both components directly; the body concatenates the bound variables `id` and `reason`; no accessor call appears. The count is $\mathbf{0}$ — the run printed `declined P2: insufficient funds` from the bindings alone.

   </details>

4. <!-- q: open id="83db7c9c" -->
   A `switch` over the sealed `PaymentEvent` gains a `default -> "unknown event"` arm, and a fourth permitted subtype `Chargeback` is added next month without touching the switch. What now happens, and what was given up?

   <details><summary>Answer</summary>

   Model answer: nothing happens at compile time — the `default` absorbs the new subtype silently, and every `Chargeback` is mis-reported as `unknown event` at runtime. What was given up is the exhaustiveness guarantee that made the sealed hierarchy worth sealing: without `default`, adding `Chargeback` to `permits` fails compilation at the switch (`the switch expression does not cover all possible input values`) until the new case is written. The `default` traded a compile-time refusal for a runtime shrug.

   </details>

## Practice — independent task
<!-- bite: 09ec474a-27b2-4d8c-a44e-b8f9657cde22 -->

In your own scratch folder:

1. Write `RecordUseCheck.java`: a record with a compact constructor that validates magnitude (your own rule), two equal copies, and a refused construction — print the generated `toString`, the accessors, the equality verdict, and the refusal message.
2. Write `SealedDispatchCheck.java`: your own sealed interface with three record subtypes and an exhaustive switch with no `default`, one case deconstructing its record — then delete one case, confirm the compiler refusal, and restore it.
3. Write `GuardedCheck.java`: a `switch` over `Object` with a guarded pattern, its unguarded fallback, a `null` case, and a `default` — predict the arm for five inputs of your choosing, then run.

**Done when** each programme compiles and runs as predicted (or your corrected comment says where it differed), the deleted-case refusal was seen with your own eyes, and the guard fall-through lands exactly where you predicted — each programme compiled and run.

## Tradeoffs, limits and extensions
<!-- bite: 1d6e7004-6190-465a-920c-802692c09f3b -->

Records trade mutability and inheritance for generated boilerplate: final fields, no setters, no `extends` (interfaces remain open) — the right trade for DTOs and value objects, the wrong one for entities that change after construction, which is where Lombok classes still earn their place in Tooling. Sealed types trade an open hierarchy for compiler-checked dispatch: exhaustive switches and deconstruction today, and a deliberate compile break the day a subtype is added — a feature when the hierarchy is truly closed, friction when third parties were meant to extend it. Pattern matching's guards buy selective cases at the price of reachability rules the compiler enforces by refusal. `var` trades spelled-out types for reading the initializer, and only pays where the initializer *is* the statement. These are `[reference]` mechanisms with respect to the projects — run-verified here, not yet exercised in project code — and the Lombok-heavy DTOs are the honest migration path: swap the immutable ones first, one record at a time, rather than rewriting the codebase in an afternoon.

## Before moving on
<!-- bite: 6543d635-7902-40dc-b2c2-3942b1624e41 -->

Data now carries itself, closed hierarchies dispatch exhaustively, and the everyday lines — `var`, text blocks, arrow switches — read the way they mean. One surface remains in this section: the standard library an ordinary programme actually touches day to day — time, patterns, files, sockets and keys.

**Next:** [[languages/01-java/01-language/09-core-apis|09 — Core APIs]]. `java.time`, regular expressions, NIO files, loopback networking, modules, annotations and cryptography — the toolkit lesson that completes section 01.

## Related
<!-- bite: 36a24978-5ee9-4ade-94e2-61222fb6366d -->
- [[languages/01-java/03-tooling/03-lombok-and-builders|Lombok & Builders]] — the library records partly supersede
- [[languages/01-java/01-language/03-oop|OOP]] — sealed types close an inheritance hierarchy
- [[languages/01-java/01-language/06-functional-programming|Functional Programming]] — pattern matching pairs with functional dispatch

## About this lesson
<!-- bite: 19a2865b-9685-4b3b-88ab-4e8528910b63 -->

- **Source:** text blocks and switch expressions are real project code (SQL statements and the `ScenarioEngine`); records, sealed classes, pattern matching, and `var` are **[reference]** — the projects predated or didn't adopt them, but they're the current idiomatic language and directly relevant to the Lombok-heavy DTO code the projects *did* write. The beginner day-switch and calculator are the original notes' worked beginner projects, labelled fragments in interactive form and run in fixed-input form in Worked example 4. No threaded project is claimed for this section; the two-threads honesty is preserved per lesson.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each with `javac -Xlint:all -d out <file>.java` and `java -cp out <Class>` — `RecordsCheck` (`Money[amount=12.50, currency=GHS]`, equal copies, same hash, negative refused), `SealedCheck` (`authorized P1`, `declined P2: insufficient funds`, `refunded P3 30.00`, no `default`), `PatternCheck` (instanceof pattern `HELLO`; guarded `long text`/`short text`; `negative -5`; `null`; `other`), and `ModernCheck` (`var infers: BigDecimal 2.50`; text-block first line stripped; `\s` line length $6$; `switch value: Failed` and `yield value: Failed`; `Weekend`; `Result: 3.00`; divide-by-zero guarded). Intentional failures were compiled to capture real diagnostics, quoted trimmed and labelled in place: `FailVar` (`cannot infer type for local variable nothing`), `FailSealed` (`the switch expression does not cover all possible input values`), `FailPermit` (`class is not allowed to extend sealed class: PaymentEvent (as it is not listed in its 'permits' clause)`), and `FailDominance` (`switch has both an unconditional pattern and a default label`; `this case label is dominated by a preceding case label`). Corrections and adaptations, stated where they occur: the interactive calculator and day switch are labelled fragments and run in `ModernCheck` with fixed inputs instead of standard input, so the dispatch is reproducible; no other original claim failed compilation or running.
- **Level:** Intermediate. **Covers:** `var` inference with its limits refused at compile time, text blocks with measured stripping and the `\s` escape, switch expressions with multiple labels and `yield` (project-shaped and beginner forms), records with compact canonical validation and generated equality, sealed hierarchies with exhaustive dispatch and both compiler refusals, and pattern matching including guarded patterns and dominated-label refusal.
