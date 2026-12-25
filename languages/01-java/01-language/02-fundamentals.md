---
id: bf1a1e05-f2dd-4a95-8b81-f17002fe2e62
---

# Java Fundamentals

**Java fundamentals are the ground floor: types, strings, arrays, control flow, pass-by-value and exact money.**

## Before you start
<!-- bite: 42ac2734-b702-4edb-a2d5-67bab4198b3e -->

You need a working JDK and the `java-course/` folder from [[languages/01-java/01-language/01-installing-and-setting-up-java|01 — Installing and Setting Up Java]], where `Hello` was compiled with `javac` and run with `java`. Every programme in this lesson is a single `.java` file compiled and run with plain `javac` and `java` — no build tool yet; Maven and Gradle belong to section 03, Tooling. The runs quoted here were made with `javac 21.0.13` (Temurin OpenJDK 21.0.13 LTS); that string is recorded for reproducibility, not required of your own machine.

After this lesson you will be able to:

1. Compile and run a single-file Java programme, and predict and explain at least one compile error it refuses.
2. Use the eight primitives, their wrappers, casting, operators and `Math`/`Random`, saying where each output number comes from.
3. Trace pass-by-value for a primitive argument and for a list reference argument — mutation versus reassignment — without hesitation.
4. Handle strings and arrays correctly: immutability and `StringBuilder`, half-open `substring`, `length` field versus `length()` method, and varargs.
5. Read console input with `Scanner` without falling into the leftover-newline trap, and format output with `printf`.
6. Sum money with `BigDecimal` built from a `String`, and say exactly why `double` is wrong for it.

Study route: read through to Worked example 1 and run it yourself at the first pause, then continue in order — strings and arrays, control flow, static and access, pass-by-value with its picture, then money.

## What Java fundamentals are
<!-- bite: 5ddbf8a0-e2bd-4ee9-a14d-7144915ab004 -->

You have met Java as "write once, run anywhere": `javac` turns a `.java` file into portable bytecode and the JVM runs that bytecode. But what is actually in the file? A variable here holds an `int`, a method there takes a `List`, money must never touch a `double` — and the compiler enforces most of it before the program ever runs. This lesson is that ground floor: types and casting, operators, console input and output, strings, arrays, control flow, methods, access, `static` and `final`, pass-by-value, `null`, and `BigDecimal` money. Larger topics that used to be bundled here now have their own lessons — classes and objects in OOP, exceptions, collections, functional programming, modern Java, and core APIs — and the handoffs near the end name each one.

## Think of it like this
<!-- bite: fcb1eaeb-ce5c-4068-8e6c-668ad4a86d90 -->

Think of every Java variable as a labelled jar on a shelf. The label says what kind of thing may go in — `int` jars hold only whole numbers, `String` jars hold words — and the compiler is the strict shelf-keeper who checks the label every time you reach for a jar. When you hand a jar to a helper, you hand over a photocopy of its label with the contents copied onto it for small things, or a slip of paper with the shelf address written on it for big things. The helper can rearrange what's at that address, but writing a new address on the photocopy does not move the jar on your shelf.

**Where the analogy stops working.** A real shelf has one keeper and one moment; a Java programme has a compiler that checks the labels once at compile time and a JVM that runs the result later, possibly on another machine. The photocopy picture also hides the real rule for objects: what is copied is always the *value* — for an object, the reference to the object — never the object itself. That one rule, pass-by-value, is the centrepiece of this lesson, and the picture in Worked example 3 traces it with real output instead of metaphor.

## Where we stopped
<!-- bite: a5d46fdb-32a0-4165-b889-9a8972eab1e7 -->

[[languages/01-java/01-language/01-installing-and-setting-up-java|Lesson 01]] left `java-course/` with `Hello.java` compiled into `out/`. Section 01 has no single growing project (the real-project spine is section 06, Applied Systems), so each lesson adds standalone programs to the same folder: here `TypesCheck`, `StringsArraysCheck`, `PassByValueCheck`, `TempConverter`, `MoneyAndGuessCheck` and a small two-file package program, each compiled with `javac -d out` and run with `java -cp out`. Where an example comes from the SIWES projects (the direct-debit package name, the `Boolean.TRUE.equals(...)` trigger-status line), it is labelled a project-grounded fragment.

## Terms used in Java fundamentals
<!-- bite: 60797bde-5af5-453a-a4c1-002bb5625e64 -->

1. **Statically typed**: Every variable's type is declared in the code and checked by the compiler before the programme runs, not discovered from the value at runtime.
2. **Bytecode**: The compiled form of a `.java` file — a portable instruction form stored in `.class` files, which the JVM loads and runs on any machine.
3. **Primitive**: One of Java's eight built-in value types — `byte`, `short`, `int`, `long`, `float`, `double`, `boolean`, `char`. A primitive value is stored directly, is never `null`, and has no methods.
4. **Object and reference**: Everything else is an object reached through a reference. A reference variable holds an address-like handle to an object, or `null` when it points at no object.
5. **Wrapper type**: The object type paired with each primitive — `Integer` for `int`, `Boolean` for `boolean`, and so on. **Autoboxing** is the compiler converting between a primitive and its wrapper automatically; a wrapper can be `null`, a primitive cannot.

## Terms used in Java fundamentals: continued
<!-- bite: 9fda9f5f-d7f1-4664-bc62-2b28e6901468 -->

6. **Scope**: The block `{ }` inside which a variable exists, from its declaration to the closing brace. Outside that block the name does not exist.
7. **`final` and effectively final**: A `final` variable may be assigned exactly once. A captured local variable in a lambda must be `final` or **effectively final** — never reassigned after its first assignment — which is the same rule relaxed just enough to be practical.
8. **Immutable**: A `String` is immutable: every operation that seems to change it returns a new `String`, and the original is untouched.
9. **Pass-by-value**: The argument's value is copied into the parameter. For a primitive the value is copied; for an object the reference is copied. Reassigning the parameter never affects the caller's variable.
10. **`null` and `NullPointerException`**: `null` means "no object". Calling a method on a `null` reference — or unboxing a `null` wrapper into a primitive — throws `NullPointerException` at runtime.
11. **`BigDecimal`**: Java's exact decimal arithmetic type for money. Built from a `String` it represents decimal fractions exactly, the way `double` cannot.

## Why Java looks the way it does
<!-- bite: 703bcd66-39d2-4179-b6e0-ec230b9381e1 -->

Java is **statically typed** — every variable's type is declared and checked at compile time, not discovered at runtime. This fragment is labelled **fragment**: it is the two lines inside a `main` method that the failing run below used, run complete as a scratch programme:

```java
String name = "Kingsley";   // type declared up front
name = 42;                  // compile error — a String variable can't hold an int
```

The run rejected it before anything executed. Trimmed real `javac 21.0.13` output:

```text
FailType.java:4: error: incompatible types: int cannot be converted to String
        name = 42;
               ^
1 error
```

## Why Java looks the way it does: compiled, verbose, portable
<!-- bite: f1e461ef-6640-4d75-9183-182f04f76bf8 -->

It is **compiled** to bytecode before it runs, so a whole class of errors surfaces at compile time instead of in production. It is **verbose** on purpose — the braces, semicolons, and explicit types make large, multi-author codebases easier to read at the cost of being slower to write. That tradeoff (verbosity for readability-at-scale) is why Java dominates enterprise and fintech: every bank needs codebases many engineers can safely modify years after the original author left.

A `.java` file is compiled by `javac` into `.class` bytecode, which the JVM loads and runs — "write once, run anywhere," because the bytecode is portable and the JVM is what's platform-specific. What the JVM actually does with that bytecode (loading, JIT-compiling, garbage-collecting) is [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|its own topic]].

## The program's entry point
<!-- bite: 01a0d041-622a-431d-859c-7561148c59f1 -->

Every programme starts at one method. [[languages/01-java/01-language/01-installing-and-setting-up-java|Lesson 01]]'s `Hello.java` had two lines in `main`; here is the smallest version, to look at each word — **Step 1**:

```java
public class Hello {
    public static void main(String[] args) {   // the JVM calls this to start the program
        System.out.println("Hello");
    }
}
```

Compile and run it with plain `javac` and `java` (flags used for every complete programme in this lesson are stated in About this lesson):

```bash
javac -d out Hello.java
java -cp out Hello
```

It printed `Hello`. `main` must be `public static void` with a `String[]` parameter — `static` because the JVM calls it without constructing an object first (see Static vs instance below). Every file's public class name must match the filename exactly (`Hello.java` ↔ `class Hello`).

**Done when** `Hello` prints `Hello` from `java-course/`, compiled by `javac` and run by `java`, and you can say why `main` is `static`.

## Packages and imports
<!-- bite: ed17690d-6e7f-48d6-af2b-4d9cbd41af35 -->

Every file opens with a package declaration — a namespace mirroring the folder path, in reverse-domain notation for global uniqueness. This line is a **project-grounded fragment** from the direct-debit sandbox, kept exactly as the original notes carried it:

```java
package com.itc.direct_debit_sandbox.subscriptions;
// lives in src/main/java/com/itc/direct_debit_sandbox/subscriptions/
```

To use a type from another package, `import` it. `java.lang` (String, Integer, System, …) is imported implicitly.

## Packages and imports: a two-file programme
<!-- bite: e1cd6e32-066c-4ed8-9941-2327e7135fa1 -->

Packages are not decoration: a public type in package `demo` cannot be used from package `app` until it is imported, and the compiler checks that. The two files below are one complete two-file programme, run exactly as printed. Save `Greeter.java` in a `demo/` folder and `Main.java` in an `app/` folder, then compile both files together with plain `javac` — no classpath jar, no build tool:

```java
package demo;

public class Greeter {
    public String greeting() { return "Hello from demo.Greeter"; }
}
```

```java
package app;

import demo.Greeter;

public class Main {
    public static void main(String[] args) {
        System.out.println(new Greeter().greeting());
    }
}
```

```bash
javac -d out app/Main.java demo/Greeter.java
java -cp out app.Main
```

It printed `Hello from demo.Greeter`. Note the shapes that carry over: importing a type from another package, and holding the caller and the callee in different packages with the import making the relationship explicit.

**Done when** you can state which package each file belongs to, which line imports the other file's type, and why `java app.Main` — not `java Main` — is the run command for a packaged class.

## Variables, scope, and `final`
<!-- bite: 6f928f81-952d-4dae-aeb6-198b35d2a0e7 -->

A variable's **scope** is the block `{ }` it's declared in — it exists from its declaration to the closing brace, and referencing it outside is a compile error. This is why loop counters don't leak and why you can reuse a name in a sibling block.

`final` means a variable can be assigned exactly once and never reassigned. This **fragment** was run complete and fails before running:

```java
final int MAX = 100;
MAX = 200;   // compile error
```

Trimmed real `javac 21.0.13` output:

```text
FailFinal.java:4: error: cannot assign a value to final variable MAX
        MAX = 200;
        ^
1 error
```

## Variables, scope, and `final`: freezing a reference, not an object
<!-- bite: 7ee2aef4-4377-41af-b239-be5b221d625e -->

`final` on a **reference** freezes the reference, not the object it points at — `final List<String> xs = new ArrayList<>()` still allows `xs.add(...)`, just not `xs = somethingElse`. This distinction matters for lambdas and threads, which require captured local variables to be *effectively final* (see [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]]).

## Data types: primitives vs objects
<!-- bite: 8d2cedf9-f5e4-48f8-aa24-1a4af301e641 -->

Java has eight **primitives** (stored as raw values, never null) and everything else is an **object** (a reference, which can be null). These lines are a **fragment**, run complete inside Worked example 1 below:

```java
int    count = 5;          // 32-bit integer
long   big   = 100_000L;    // 64-bit — note the L suffix and _ digit separators
double price = 34.02;       // 64-bit floating point
float  f     = 1.5f;        // 32-bit — note the f suffix
boolean ok   = true;
char   c     = 'A';         // single 16-bit UTF-16 unit
byte, short                 // 8-bit, 16-bit integers

Integer boxedCount = 5;     // object wrapper — can be null, needed for generics/collections
```

Each primitive has an object **wrapper** (`int`↔`Integer`, `boolean`↔`Boolean`, …). **Autoboxing** converts between them automatically, but two traps follow from it: a `null` `Integer` unboxed into an `int` throws `NullPointerException`, and `==` on two wrapper objects compares references, not values (use `.equals()` or unbox first). See [`Boolean.TRUE.equals()`](#null-and-nullpointerexception) below for the null-safe idiom.

## Data types: primitives vs objects: parsing with wrappers
<!-- bite: 1bceb7b3-bb6f-4bfd-a6d6-c1f94fc2a29c -->

The wrappers also hold the **parsing** utilities — turning a `String` (e.g. a line of user input) into a number, and constants like the type's min/max:

```java
int    n = Integer.parseInt("42");        // "42" → 42; throws NumberFormatException on garbage
double d = Double.parseDouble("3.14");
int    max = Integer.MAX_VALUE;           // 2_147_483_647
```

## Data types: primitives vs objects: casting
<!-- bite: 4702e8e5-ed7b-466c-bdfa-463ce805a472 -->

**Widening** (smaller → larger) is implicit; **narrowing** (larger → smaller) needs an explicit cast and can lose data. Fragment lines, run complete in Worked example 1:

```java
int i = 100;
long l = i;             // widening — automatic
int back = (int) l;     // narrowing — explicit cast required
int truncated = (int) 3.99;   // 3 — the fractional part is dropped, not rounded
```

For objects, a cast asserts a subtype relationship the compiler can't prove; if wrong at runtime it throws `ClassCastException` (which modern **pattern matching** makes safer — see [[languages/01-java/01-language/08-modern-java|Modern Java]]).

**Done when** you can say, before running, what `(int) 3.99` gives and why — dropped fraction, never rounded — and what `long l = i` gives for free that the reverse direction does not.

## Operators and math
<!-- bite: 58664983-33b0-4d34-afba-74dc84bdc2ac -->

Standard arithmetic (`+ - * / %`), comparison (`== != < > <= >=`), logical (`&& || !`), and the ternary (below). Two gotchas worth internalizing:

- **Integer division truncates**: `7 / 2` is `3`, not `3.5`. Force floating point with a cast or a literal: `7 / 2.0`.
- **`==` on objects compares references, not contents** — `"a" == new String("a")` is `false`; use `.equals()`. This is the single most common beginner bug in Java.

**Order of operations** follows PEMDAS — **P**arentheses, **E**xponents, **M**ultiplication/**D**ivision (left to right), **A**ddition/**S**ubtraction (left to right). `2 + 3 * 4` is `14`, not `20`; parenthesize when in doubt — `(2 + 3) * 4` is `20`. Compound-assignment operators (`+= -= *= /= %=`) and increment/decrement (`x++`, `++x`) are the usual shorthand; pre-increment (`++x`) increments *then* yields the new value, post-increment (`x++`) yields the old value *then* increments.

## Operators and math: the ternary operator
<!-- bite: f74485ba-a1ca-452a-9613-a10fc67a3469 -->

`condition ? valueIfTrue : valueIfFalse` is an **expression** (it returns a value), so it's a compact `if/else` for assignments and inline choices — not a replacement for multi-branch logic. Fragment, run complete in Worked example 1 (the original snippet used an undefined `n` in the parity line; the run version declares it):

```java
int n = 7;
int score = 68;
String grade = score >= 60 ? "Pass" : "Fail";   // "Pass"
String parity = (n % 2 == 0) ? "even" : "odd";  // "odd"
```

## Operators and math: the Math class
<!-- bite: 0f6f85e5-86f6-41b7-b613-fdaca3b0248d -->

`Math` holds the numeric toolkit — access every member statically off the class name. Each line below is a fragment expression; Worked example 1 prints every one of them:

```java
Math.PI              // 3.141592653589793 — and Math.E for Euler's number
Math.pow(2, 3)       // 8.0  — base to a power (returns double)
Math.sqrt(9)         // 3.0
Math.abs(-5)         // 5    — distance from zero; also the idiom for a non-negative bucket: Math.abs(x.hashCode()) % n
Math.max(10, 20)     // 20   — and Math.min(10, 20) → 10
Math.round(3.14)     // 3    — nearest whole; Math.ceil(3.14) → 4.0 (up), Math.floor(3.99) → 3.0 (down)
Math.random()        // a double in [0.0, 1.0) — see Random below for bounded ints
```

`Math.floorMod` is the one non-obvious member — unlike `%`, it never returns a negative result, so it's the correct modulo for wrapping indices. A worked example — the **hypotenuse of a right triangle**, $c = \sqrt{a^2 + b^2}$ for $a = 3$ and $b = 4$ gives $9 + 16 = 25$ under the root, then $c = 5$:

```java
double a = 3, b = 4;
double c = Math.sqrt(Math.pow(a, 2) + Math.pow(b, 2));   // 5.0
```

## Operators and math: Random numbers
<!-- bite: 633c82bf-9802-4ea5-84a7-7cce4f637689 -->

`java.util.Random` generates pseudo-random values. Construct one, then pull values by type. Fragment lines, run complete with a fixed seed in Worked example 1:

```java
Random random = new Random();
int die   = random.nextInt(1, 7);    // 1..6 — lower-inclusive, upper-EXCLUSIVE (so 7, not 6)
int pct   = random.nextInt(100);     // legacy single-arg form: 0..99
double d  = random.nextDouble();     // [0.0, 1.0)
boolean b = random.nextBoolean();    // coin flip
```

The exclusive upper bound is the classic off-by-one trap: `nextInt(1, 6)` never yields 6. Passing a fixed **seed** (`new Random(42)`) makes the sequence reproducible — invaluable for tests. For concurrent code prefer `ThreadLocalRandom`, and for anything security-sensitive (tokens, keys) use `SecureRandom` — see [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation]].

## Worked example 1: types, casting, operators, Math and a seeded Random
<!-- bite: cc7f450f-9707-40f3-a357-1b7c9a9bafeb -->

**Step 2** — save as `TypesCheck.java` in your scratch folder and run it. Predict each line's output before you run it; the comments in the original notes claimed every value below, and the run confirms them:

```java
import java.util.Random;

public class TypesCheck {
    public static void main(String[] args) {
        int count = 5;
        long big = 100_000L;
        double price = 34.02;
        float f = 1.5f;
        boolean ok = true;
        char c = 'A';
        Integer boxedCount = 5;
        System.out.println(count + " " + big + " " + price + " " + f + " " + ok + " " + c + " " + boxedCount);

        int n = Integer.parseInt("42");
        double d = Double.parseDouble("3.14");
        System.out.println("parsed " + n + " " + d + " max " + Integer.MAX_VALUE);

        int i = 100;
        long l = i;
        int back = (int) l;
        int truncated = (int) 3.99;
        System.out.println("widened " + l + " back " + back + " truncated " + truncated);

        System.out.println("7 / 2 = " + (7 / 2));
        System.out.println("7 / 2.0 = " + (7 / 2.0));
        System.out.println("2 + 3 * 4 = " + (2 + 3 * 4));
        System.out.println("(2 + 3) * 4 = " + ((2 + 3) * 4));
        System.out.println("\"a\" == new String(\"a\"): " + ("a" == new String("a")));

        int score = 68;
        String grade = score >= 60 ? "Pass" : "Fail";
        System.out.println(grade);

        double a = 3, b = 4;
        double hyp = Math.sqrt(Math.pow(a, 2) + Math.pow(b, 2));
        System.out.println("hypotenuse " + hyp);
        System.out.println("pow " + Math.pow(2, 3) + " sqrt " + Math.sqrt(9) + " abs " + Math.abs(-5)
                + " max " + Math.max(10, 20) + " round " + Math.round(3.14)
                + " ceil " + Math.ceil(3.14) + " floor " + Math.floor(3.99));
        System.out.println("floorMod(-1, 5) " + Math.floorMod(-1, 5) + " -1 % 5 " + (-1 % 5));
        System.out.println("PI " + Math.PI);

        Random random = new Random(42);
        System.out.println("seeded dice: " + random.nextInt(1, 7) + " " + random.nextInt(1, 7) + " " + random.nextInt(1, 7));
        System.out.println("seeded pct <100: " + random.nextInt(100));
        Random fresh = new Random(42);
        System.out.println("fresh same first die: " + fresh.nextInt(1, 7));
    }
}
```

It printed `5 100000 34.02 1.5 true A 5`, then `parsed 42 3.14 max 2147483647`, then `widened 100 back 100 truncated 3`, then `7 / 2 = 3` against `7 / 2.0 = 3.5`, `2 + 3 * 4 = 14` against `(2 + 3) * 4 = 20`, and `"a" == new String("a"): false`. The grade line printed `Pass`. The hypotenuse printed `5.0`; the toolkit line printed `pow 8.0 sqrt 3.0 abs 5 max 20 round 3 ceil 4.0 floor 3.0`; `floorMod(-1, 5)` printed `4` where `-1 % 5` printed `-1`; and `PI` printed `3.141592653589793`. The seeded dice printed `3 4 1`, the next seeded percentage printed `84`, and a fresh `new Random(42)` restarted the sequence with the same first die `3` — the seed makes the sequence reproducible, which is exactly what a test wants.

**Done when** your run matches those lines and you can point at the three places the notes warned about — truncated division, reference equality, and the exclusive upper bound of `nextInt(1, 7)` — and say why each printed what it printed.

## Console I/O — reading input and formatting output
<!-- bite: c083b288-c152-476d-a1b1-44a81d7582e4 -->

Most beginner programs follow one shape: **read input → process → print output**. `Scanner` handles the input half.

## Console I/O: Scanner — reading user input
<!-- bite: e63c6d90-a1dd-4b56-ae97-a16748f6ab9e -->

`Scanner` wraps an input source (`System.in` for the keyboard) and hands back typed values. It lives in `java.util`, so `import java.util.Scanner;`. Fragment shape, run complete in two worked examples below:

```java
Scanner scanner = new Scanner(System.in);

System.out.print("Enter your name: ");
String name = scanner.nextLine();     // reads a whole line, spaces included

System.out.print("Enter your age: ");
int age = scanner.nextInt();          // reads one int; nextDouble()/nextBoolean() for other types

scanner.close();                      // release the resource when done
```

## Console I/O: Scanner — reading user input: the two traps
<!-- bite: 41bfb63e-f13e-454a-9a3c-2749619d93a7 -->

The read methods mirror the primitive types: `nextInt()`, `nextDouble()`, `nextBoolean()`, `next()` (one whitespace-delimited token), and `nextLine()` (the rest of the line). Two traps:

- **`next()` vs `nextLine()`** — `next()` stops at the first space (`"Kingsley Ihe"` → `"Kingsley"`); `nextLine()` takes the whole line.
- **The leftover-newline trap** — `nextInt()`/`nextDouble()` consume the number but *leave the trailing newline in the buffer*, so the next `nextLine()` reads an empty string. The fix is to consume that dangling newline with a throwaway `scanner.nextLine();` right after the numeric read:

```java
int qty = scanner.nextInt();
scanner.nextLine();                   // discard the leftover newline
String note = scanner.nextLine();     // now reads real input, not ""
```

## Console I/O: Scanner as a resource
<!-- bite: 995584be-d427-4a5c-8a26-28f0744f1d6a -->

Because `Scanner` is a resource, the idiomatic form is **try-with-resources**, which closes it automatically ([[languages/01-java/01-language/07-exceptions|Exceptions]]). This is a **project-shaped fragment**, labelled as such; its pieces (next-token reads and `printf`) run complete in Worked example 4:

```java
try (Scanner scanner = new Scanner(System.in)) {
    System.out.print("Enter two words for a Mad Libs: ");
    String noun = scanner.next();
    String verb = scanner.next();
    System.out.printf("The %s likes to %s.%n", noun, verb);
}   // scanner.close() runs automatically
```

## Console I/O: the leftover-newline trap, run
<!-- bite: c4ecdbb3-9d05-43ec-b334-2252c1374a2e -->

**Step 3** — save as `ScannerTrapCheck.java`, feed it the two lines `3` and `note here` on standard input, and watch the trap fire and then be spent. `java` reads piped input exactly as if typed:

```java
import java.util.Scanner;

public class ScannerTrapCheck {
    public static void main(String[] args) {
        try (Scanner scanner = new Scanner(System.in)) {
            int qty = scanner.nextInt();
            String leftover = scanner.nextLine();
            System.out.println("qty=" + qty + " nextLine right after int=[" + leftover + "]");
            String note = scanner.nextLine();
            System.out.println("next nextLine=[" + note + "]");
        }
        System.out.println("fix: treat that first empty nextLine() as the discard, then read again");
    }
}
```

```bash
printf '3\nnote here\n' | java -cp out ScannerTrapCheck
```

It printed `qty=3 nextLine right after int=[]` — the empty string is the leftover newline being handed back as if it were a line of input — and then `next nextLine=[note here]`. That first empty read *is* the discard: in real code you throw it away silently. One `Scanner` only, note: a second `Scanner` over the same `System.in` can starve, because the first one buffers ahead — a failure this run's first draft hit with `NoSuchElementException` when it opened two scanners over one piped stream.

**Done when** you can explain, in one sentence, why the first `nextLine()` after `nextInt()` returned `""` — and write the discard line without looking.

## Console I/O: printf — formatted output
<!-- bite: 83fb2374-b9cf-4b80-bc1a-7cfd84bcbfa9 -->

`System.out.printf` (and its string-returning twin `String.format`) formats output with `%`-placeholders instead of `+` concatenation. Each placeholder is `%` + optional flags/width/precision + a **conversion character**:

| Specifier | For | Example → output |
|---|---|---|
| `%s` | string | `printf("%s", "Bob")` → `Bob` |
| `%d` | integer | `printf("%d", 30)` → `30` |
| `%f` | floating point | `printf("%f", 9.5)` → `9.500000` |
| `%c` | char | `printf("%c", 'A')` → `A` |
| `%b` | boolean | `printf("%b", true)` → `true` |
| `%n` | platform newline | (portable `\n`) |

`printf` does **not** add a newline — end lines with `%n` yourself. Arguments are comma-separated and fill the placeholders left to right:

```java
System.out.printf("%s is %d years old%n", name, age);   // Bob is 30 years old
```

## Console I/O: printf flags, width and precision
<!-- bite: 02be428b-9510-462b-a8b3-74e50da67324 -->

Between the `%` and the specifier you can add, in order, **flags → width → precision**:

- **Precision** `%.2f` — digits after the decimal (rounds): `printf("%.2f", 9.999)` → `10.00`. Essential for money and the compound-interest project.
- **Width** `%5d` — minimum field width, right-justified; `%-5d` left-justifies; `%05d` zero-pads (`1` → `00001`). Used to align columns of IDs.
- **Flags** — `+` forces a sign on positives, `,` adds thousands grouping (`%,d` → `1,000,000`), `(` wraps negatives in parentheses, space reserves a leading space for the sign.

```java
System.out.printf("%-10s $%,.2f%n", "Total:", 1234567.5);   // Total:     $1,234,567.50
```

## Strings
<!-- bite: ec25192e-9844-453a-bf8e-5ff8cdf31e46 -->

`String` is **immutable** — every operation that "changes" a string returns a new one; the original is untouched. This makes strings safe to share across threads but means building a string in a loop with `+` creates a new object every iteration ($O(n^2)$ garbage for $n$ parts):

```java
// Wrong for loops — allocates a new String each iteration
String s = "";
for (String part : parts) s += part;

// Right — StringBuilder mutates one buffer
StringBuilder sb = new StringBuilder();
for (String part : parts) sb.append(part);
String s = sb.toString();
```

`StringBuilder` is the mutable, single-threaded builder (`StringBuffer` is its synchronized, rarely-needed cousin).

## Strings: the common methods
<!-- bite: 1c87a09c-f9d6-4af7-8472-f4ca35a480e8 -->

Fragment lines, each printed by Worked example 2 below:

```java
String s = "Hello World";
s.length();                 // 11 — a method, unlike array.length (a field)
s.charAt(0);                // 'H'
s.indexOf("World");         // 6  — first index of a substring, or -1 if absent
s.toUpperCase();            // "HELLO WORLD"  — and toLowerCase()
s.trim();                   // strips leading/trailing whitespace (strip() is the Unicode-aware modern form)
s.replace("World", "Java"); // "Hello Java"
s.contains("ell");          // true
s.split(" ");               // ["Hello", "World"] — splits on a regex
s.equals("hello");          // false — case-sensitive; equalsIgnoreCase() ignores case
s.isEmpty();                // false; isBlank() is true for whitespace-only
```

## Strings: substring and text blocks
<!-- bite: 12be2777-4421-4d7d-ab41-7def6ad4c1f2 -->

**`substring`** extracts a slice. `substring(begin)` runs from `begin` to the end; `substring(begin, end)` is **begin-inclusive, end-exclusive** — the same half-open convention as most Java ranges, so `end - begin` is the length of the result:

```java
String email = "Kingsley@gmail.com";
int at = email.indexOf("@");              // 8
String user   = email.substring(0, at);   // "Kingsley"  — indices 0..7
String domain = email.substring(at + 1);  // "gmail.com"  — index 9 to the end
```

For multi-line strings, use **text blocks** ([[languages/01-java/01-language/08-modern-java|Modern Java]]) — triple-quoted `"""..."""`, ideal for the ASCII art the beginner dice-roller project builds:

```java
String dieFace = """
    -------
    |     |
    |  o  |
    |     |
    -------""";
```

## Arrays
<!-- bite: 647425dd-5bb5-4b60-8b11-3395f3c7d046 -->

A fixed-length, indexed, homogeneous sequence — length is set at creation and never changes. Fragment lines, run complete in Worked example 2:

```java
int[] nums = new int[5];        // five zeros
int[] xs = {1, 2, 3};           // literal
xs[0] = 10;
int n = xs.length;              // a field, not a method (unlike String.length())
int[][] grid = new int[3][4];   // 2D
```

For a growable sequence, reach for `ArrayList` ([[languages/01-java/01-language/05-collections|Collections]]) — `array-vs-ArrayList` is a classic interview question: arrays are fixed-size and can hold primitives directly; `ArrayList` grows dynamically but only holds objects (boxed primitives).

## Arrays: two-dimensional arrays
<!-- bite: d8f8f6df-1b7f-488d-a165-366356f9a9f7 -->

Arrays nest to form **2D arrays** (arrays of arrays), the natural shape for grids, matrices, and the beginner quiz/telephone-pad projects:

```java
int[][] pad = {
    {1, 2, 3},
    {4, 5, 6},
    {7, 8, 9},
};
int middle = pad[1][1];         // 5 — [row][column]
for (int[] row : pad)           // outer loop walks rows
    for (int cell : row)        // inner loop walks columns
        System.out.print(cell);
```

## Arrays: varargs — a variable number of arguments
<!-- bite: a26c6a3f-74b9-4f04-871b-44dac04a5f6c -->

A parameter written `Type... name` lets a method accept **zero or more** arguments of that type; inside the method it's just an array. Only one varargs parameter is allowed, and it must be **last**:

```java
static double sum(double... numbers) {   // numbers is a double[]
    double total = 0;
    for (double n : numbers) total += n;
    return total;
}

sum();               // 0.0  — zero arguments is legal
sum(1.5, 2.5);       // 4.0
sum(1, 2, 3, 4, 5);  // 15.0
```

Varargs is what lets `String.format`, `printf`, and `List.of(...)` accept any number of arguments. You can still pass an actual array where varargs is expected.

## Worked example 2: strings, arrays and varargs
<!-- bite: bfe1c073-5e6a-4de0-b519-7b54461926f9 -->

**Step 4** — save as `StringsArraysCheck.java` and run it. The `sum` and `pad` fragments above become one programme here:

```java
import java.util.ArrayList;
import java.util.List;

public class StringsArraysCheck {
    static double sum(double... numbers) {
        double total = 0;
        for (double n : numbers) total += n;
        return total;
    }

    public static void main(String[] args) {
        String[] parts = {"Hello", " ", "World"};
        String joinedByPlus = "";
        for (String part : parts) joinedByPlus += part;
        StringBuilder sb = new StringBuilder();
        for (String part : parts) sb.append(part);
        System.out.println("plus: " + joinedByPlus + " builder: " + sb + " same=" + joinedByPlus.equals(sb.toString()));

        String original = "Hello World";
        String upper = original.toUpperCase();
        System.out.println("original stays: " + original + " upper: " + upper);
        System.out.println("len=" + original.length() + " charAt0=" + original.charAt(0)
                + " indexOfWorld=" + original.indexOf("World") + " indexOfAbsent=" + original.indexOf("Java"));
        System.out.println("replace: " + original.replace("World", "Java") + " contains=" + original.contains("ell"));
        System.out.println("split: " + java.util.Arrays.toString(original.split(" ")));
        System.out.println("equals hello? " + original.equals("hello") + " ignoreCase? " + original.equalsIgnoreCase("hello world"));
        System.out.println("trimmed: [" + "  hi  ".trim() + "] blank? " + "  ".isBlank() + " empty? " + "".isEmpty());

        String email = "Kingsley@gmail.com";
        int at = email.indexOf("@");
        String user = email.substring(0, at);
        String domain = email.substring(at + 1);
        System.out.println("at=" + at + " user=" + user + " domain=" + domain + " userLen=" + user.length());

        String dieFace = """
                -------
                |     |
                |  o  |
                |     |
                -------""";
        System.out.println(dieFace);

        int[] xs = {1, 2, 3};
        xs[0] = 10;
        int[][] pad = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
        System.out.println("xs length field=" + xs.length + " xs0=" + xs[0] + " pad middle=" + pad[1][1]);
        for (int[] row : pad) {
            for (int cell : row) System.out.print(cell);
            System.out.println();
        }

        List<String> growable = new ArrayList<>(List.of("a", "b"));
        growable.add("c");
        System.out.println("ArrayList grows: " + growable + " size=" + growable.size());

        System.out.println("sum()=" + sum() + " sum(1.5,2.5)=" + sum(1.5, 2.5) + " sum(1..5)=" + sum(1, 2, 3, 4, 5));
    }
}
```

It printed `plus: Hello World builder: Hello World same=true`, then `original stays: Hello World upper: HELLO WORLD` — the original never moved. The method lines printed `len=11 charAt0=H indexOfWorld=6 indexOfAbsent=-1`, `replace: Hello Java contains=true`, `split: [Hello, World]`, `equals hello? false ignoreCase? true`, and `trimmed: [hi] blank? true empty? true`. The email split printed `at=8 user=Kingsley domain=gmail.com userLen=8` — half-open indices $0$ to $7$, length $8 - 0 = 8$. The text block printed the five-line die face exactly as written. Arrays printed `xs length field=3 xs0=10 pad middle=5`, then the pad rows `123`, `456`, `789`; the growable list printed `[a, b, c] size=3` after one `add` past its starting contents. Varargs printed `sum()=0.0 sum(1.5,2.5)=4.0 sum(1..5)=15.0`.

**Done when** your run matches, and you can say why `original` still reads `Hello World` after `toUpperCase()` was called on it, and why `userLen` is $8$ and not $9$.

## Control flow
<!-- bite: 51f2fa12-2c21-45ef-9860-af5043868b51 -->

`if`/`else if`/`else` chains, and four loop forms:

```java
for (int i = 0; i < 5; i++) { ... }      // classic — init; condition; update
for (var x : xs) { ... }                  // enhanced for-each — read-only walk over a collection/array
while (condition) { ... }                 // check-then-run — may run zero times
do { ... } while (condition);             // run-then-check — always runs at least once
```

`break` exits the enclosing loop entirely; `continue` skips to that loop's next iteration. **Nested `if`** and **nested loops** compose the same way — an `if` inside an `if`, or a loop inside a loop (the 2D-array walk above is a nested loop). The modern `switch` is covered in [[languages/01-java/01-language/08-modern-java|Modern Java]] (it's now an expression that returns a value).

A worked example tying loops, `Random`, and `break` together — the beginner **number-guessing game** — is run complete, with a fixed guess list standing in for the keyboard, in Worked example 5 below. The original interactive shape is kept there as its loop logic; `do...while` runs at least once, which is why guessing games use it.

## Methods
<!-- bite: 4e365b0e-ba6c-4e94-b8a4-62e9052d8a36 -->

A **method** is a named, reusable block of code. Its signature is `returnType name(parameters)`; `void` means it returns nothing, any other type requires a `return` of that type. Callers pass **arguments** that bind to the **parameters**:

```java
static int add(int a, int b) {        // returns an int
    return a + b;
}
static void greet(String name) {      // returns nothing
    System.out.println("Hello " + name);
}

int sum = add(3, 4);                   // 7 — call and use the returned value
greet("Kingsley");                     // call for its side effect
```

Parameters are passed **by value** (see [Pass-by-value](#pass-by-value--always) below). **Overloading** lets several methods share a name with different parameter lists — the compiler picks by argument types ([[languages/01-java/01-language/03-oop|OOP]]). Methods that don't need an object are `static` (below); the rest are called on an instance.

## Access modifiers
<!-- bite: 95e4ecc6-bc6d-477d-8b6d-60a16043cf37 -->

| Modifier | Visible to |
|---|---|
| `public` | Anyone, anywhere |
| `private` | Only the same class |
| `protected` | Same class + subclasses + same package |
| *(none — package-private)* | Only the same package |

Rule of thumb: default to `private`; widen only when something outside genuinely needs it. Encapsulation ([[languages/01-java/01-language/03-oop|OOP]]) is built on this.

## Static vs instance
<!-- bite: b530c40d-b424-4a97-98cb-1e9a011241b2 -->

```java
public class Counter {
    static int total;        // one copy, shared by the whole class
    int value;               // one copy per object

    static void reset() { total = 0; }   // called as Counter.reset()
    int get() { return value; }          // called on an object: c.get()
}
```

`static` members belong to the class itself, not to any object — accessed via the class name, and unable to reference instance fields (there's no `this`). This `Counter` runs complete inside Worked example 3 below.

## Static vs instance: the static initializer
<!-- bite: 97e671ad-252c-44dc-bcf1-63c2ac56875b -->

A **static initializer block** (`static { ... }`) runs once when the class is first loaded, before any object exists — used for one-time shared setup like a connection pool. This next block is a **fragment** naming an external library type (`HikariDataSource`) that this lesson does not compile (build tools and dependencies belong to section 03):

```java
public class DatabaseConfig {
    private static HikariDataSource dataSource;
    static {
        dataSource = new HikariDataSource(buildConfig());   // one pool, however many times the class is referenced
    }
}
```

If a static initializer throws, the class fails to load and the JVM throws `ExceptionInInitializerError` — the app dies at startup rather than failing subtly later. That last sentence is a JDK behaviour claim carried from the original notes, labelled reference here; no picture and no programme in this lesson asserts it.

## Pass-by-value — always
<!-- bite: 605560af-c66c-429e-95e9-fd4f1581fb37 -->

Java is **always pass-by-value**, with no exceptions — a classic interview trap because it *looks* like pass-by-reference for objects. What's passed by value is the **reference** (the pointer), not the object. So a method can mutate the object a reference points to, but reassigning the parameter doesn't affect the caller's variable:

```java
void mutate(List<String> list) { list.add("x"); }   // caller sees "x" added — same object
void reassign(List<String> list) { list = new ArrayList<>(); }   // caller unaffected — only the local copy of the reference changed
```

For primitives it's unambiguous — the value is copied, and the method can't touch the caller's variable at all.

## null and NullPointerException
<!-- bite: 95c3bcdd-1f25-4ad6-b8f7-57c7d271bdc7 -->

`null` means "no object," and any object-typed variable can hold it. Calling a method on a null reference throws `NullPointerException` (NPE) — the most common Java runtime error:

```java
Record r = store.get(id);
if (r == null) return error();   // guard before use
r.getStatus();
```

## null and NullPointerException: unboxing a null wrapper
<!-- bite: fcd4a5bf-55a7-4b54-8a58-7c897f9d4d65 -->

Unboxing is the quieter version of the same trap. This **fragment** was run complete and throws before printing:

```java
Integer boxed = null;
int value = boxed;   // unboxing null throws NullPointerException
```

## null and NullPointerException: the thrown exception
<!-- bite: 90d53966-0c48-4b84-acf9-d6cd5b720909 -->

Trimmed real output from the run (`java` on Temurin 21.0.13):

```text
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "java.lang.Integer.intValue()" because "<local1>" is null
```

The `Boolean`-under-null idiom: comparing a boxed `Boolean` directly (`if (flag == true)`) throws NPE when it's null. `Boolean.TRUE.equals(flag)` is null-safe — `false` for null, false, or non-Boolean, never throwing. This line is a **project-grounded fragment** from the direct-debit sandbox, kept exactly:

```java
.triggerDebitStatus(Boolean.TRUE.equals(req.getTriggerDebitStatus()))
```

Modern Java's `Optional` ([[languages/01-java/01-language/06-functional-programming|Functional Programming]]) is the type-level answer to "this might be absent."

## BigDecimal for money — never double
<!-- bite: bdce9f5b-4ca0-4750-a83d-bd281eeacb9a -->

`double`/`float` use IEEE 754 binary floating point, which cannot exactly represent most decimal fractions — `0.1 + 0.2` prints `0.30000000000000004` in every language that uses it. For money, sub-cent errors compound across millions of transactions:

```java
BigDecimal total = BigDecimal.ZERO;
for (int i = 0; i < 1000; i++) total = total.add(new BigDecimal("34.10"));
// 34100.00 — exact
```

Always construct `BigDecimal` from a **String** (`new BigDecimal("34.10")`), never a double (`new BigDecimal(34.10)` inherits the double's imprecision). The MySQL counterpart is `DECIMAL(18,2)` — see [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|JDBC & Data Modeling]].

## Worked example 3: pass-by-value, static state, null-safety and exact money
<!-- bite: 3a436f30-4ab0-4437-a67e-62b47c07b71d -->

**Step 5** — save as `PassByValueCheck.java` and run it. Predict the caller's list before and after each call; the picture below traces the middle three lines:

```java
import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

class Counter {
    static int total;
    int value;
    static void reset() { total = 0; }
    int get() { return value; }
    void bump() { value++; total++; }
}

public class PassByValueCheck {
    static void incPrimitive(int x) {
        x = x + 1;
        System.out.println("inside incPrimitive x=" + x);
    }

    static void mutate(List<String> list) {
        list.add("x");
    }

    static void reassign(List<String> list) {
        list = new ArrayList<>();
        list.add("local-only");
        System.out.println("inside reassign list=" + list);
    }

    public static void main(String[] args) {
        int caller = 5;
        incPrimitive(caller);
        System.out.println("caller after incPrimitive=" + caller);

        List<String> xs = new ArrayList<>(List.of("a"));
        mutate(xs);
        System.out.println("after mutate=" + xs);
        reassign(xs);
        System.out.println("after reassign=" + xs);

        final List<String> frozen = new ArrayList<>(List.of("one"));
        frozen.add("two");
        System.out.println("final reference, mutated object=" + frozen);

        Counter c1 = new Counter();
        Counter c2 = new Counter();
        c1.bump();
        c1.bump();
        c2.bump();
        System.out.println("c1.value=" + c1.get() + " c2.value=" + c2.get() + " Counter.total=" + Counter.total);
        Counter.reset();
        System.out.println("after Counter.reset() total=" + Counter.total);

        Boolean flag = null;
        System.out.println("Boolean.TRUE.equals(null flag)=" + Boolean.TRUE.equals(flag));
        System.out.println("Boolean.TRUE.equals(Boolean.TRUE)=" + Boolean.TRUE.equals(Boolean.TRUE));

        System.out.println("0.1 + 0.2 = " + (0.1 + 0.2));
        BigDecimal total = BigDecimal.ZERO;
        for (int i = 0; i < 1000; i++) total = total.add(new BigDecimal("34.10"));
        System.out.println("BigDecimal 1000 x 34.10 = " + total.toPlainString());
    }
}
```

It printed `inside incPrimitive x=6` and then `caller after incPrimitive=5` — the callee edited its copy. Then `after mutate=[a, x]`: both references point at one list, so the add shows. Then `inside reassign list=[local-only]` against `after reassign=[a, x]`: the local copy was pointed at a new list, and the caller's list never learned about it. The `final` line printed `final reference, mutated object=[one, two]` — the reference is frozen, the object is not. Static state printed `c1.value=2 c2.value=1 Counter.total=3` — one `total` shared by both objects, three bumps in all — and `after Counter.reset() total=0`. Null-safety printed `false` for `Boolean.TRUE.equals(null)` and `true` for the `TRUE` case, no exception either way. Money printed `0.1 + 0.2 = 0.30000000000000004` for `double`, then `BigDecimal 1000 x 34.10 = 34100.00` — exact, one String-built addition at a time: $34.10 \times 1000 = 34100.00$.

**Done when** you predicted `after reassign=[a, x]` before running, and can say in one sentence why `mutate` showed through but `reassign` did not.

## Seeing pass-by-value
<!-- bite: 3879bca8-d452-43df-8e2d-d0b8aa9406b3 -->

The trace from Worked example 3 as one picture: a copied primitive, a mutated shared list, and a reassigned local reference — mutation sticks, reassignment does not. Measured from the run above; no JDK internals are claimed.

![Pass by value pictured from the lesson run: a primitive argument copies the value 5 so the callee edits its copy to 6 while the caller stays 5, a list reference argument copies the reference so adding x is visible in both as a x, and reassigning the parameter to a new list changes only the local copy while the caller list stays a x](images/java-pass-by-value.svg)

## Worked beginner projects
<!-- bite: bca499b9-a0c6-455f-99b2-e4bf5ada7897 -->

These small programs combine everything above (Scanner, `printf`, `Math`, `Random`, control flow) and match the classic beginner-course project set. Projects that lean on a topic with its own file live there instead: the **calculator** (enhanced `switch`) in [[languages/01-java/01-language/08-modern-java|Modern Java]], the **slot machine** (`HashMap`) in [[languages/01-java/01-language/05-collections|Collections]], the **array-of-objects / banking-with-objects / animals / shapes** in [[languages/01-java/01-language/03-oop|OOP]], and the **audio player, hangman, countdown timer, and alarm clock** in [[languages/01-java/01-language/09-core-apis|Core APIs]].

## Worked beginner projects: temperature converter
<!-- bite: 36fa5860-1ec4-407b-94b8-f025766c9cec -->

**Temperature converter** — Scanner input, a branch, `printf` precision. Save as `TempConverter.java`, feed it `C` then `100` on standard input (**Step 6**):

```java
import java.util.Scanner;

public class TempConverter {
    public static void main(String[] args) {
        try (Scanner scanner = new Scanner(System.in)) {
            System.out.print("C to F, or F to C? ");
            String mode = scanner.next();
            System.out.print("Temperature: ");
            double temp = scanner.nextDouble();
            if (mode.equalsIgnoreCase("C")) {
                System.out.printf("%.1f°C = %.1f°F%n", temp, temp * 9 / 5 + 32);
            } else {
                System.out.printf("%.1f°F = %.1f°C%n", temp, (temp - 32) * 5 / 9);
            }
            System.out.printf("%-10s $%,.2f%n", "Total:", 1234567.5);
            System.out.printf("%05d|%+d|%.2f%n", 1, 42, 9.999);
        }
    }
}
```

```bash
printf 'C\n100\n' | java -cp out TempConverter
```

It printed `C to F, or F to C? Temperature: 100.0°C = 212.0°F`, then `Total:     $1,234,567.50` — the width flag left-justifying `Total:` in ten columns, the comma flag grouping thousands, the precision rounding to cents — and `00001|+42|10.00` for the zero-pad, sign and rounding flags together: $100 \times 9 / 5 + 32 = 212$.

Note `temp * 9 / 5` uses `double` arithmetic — with `int`s, `9 / 5` would truncate to `1` (the integer-division trap above).

**Done when** feeding it `F` then `32` prints `32.0°F = 0.0°C`, and you can say which single change would break the Celsius direction into integer division.

## Worked beginner projects: compound interest and guessing
<!-- bite: c2d66849-9563-42da-a2f0-026e2c12a26f -->

**Compound interest** — `Math.pow` and money-friendly formatting, $A = P\left(1 + \frac{r}{n}\right)^{nt}$ — and the **number-guessing game** loop, with a fixed guess list standing in for the keyboard so the run is reproducible. Save as `MoneyAndGuessCheck.java` (**Step 7**):

```java
public class MoneyAndGuessCheck {
    public static void main(String[] args) {
        double principal = 1000, rate = 0.05;
        int timesPerYear = 12, years = 10;
        double amount = principal * Math.pow(1 + rate / timesPerYear, timesPerYear * years);
        System.out.printf("After %d years: $%,.2f%n", years, amount);

        System.out.printf("%s is %d years old%n", "Bob", 30);
        System.out.printf("%f %c %b%n", 9.5, 'A', true);

        int target = 42;
        int[] guesses = {10, 90, 42};
        int attempts = 0;
        int guess;
        int idx = 0;
        do {
            guess = guesses[idx++];
            attempts++;
            if (guess > target) System.out.println("Too high");
            else if (guess < target) System.out.println("Too low");
        } while (guess != target);
        System.out.println("Correct in " + attempts + " attempts!");

        int n = 3;
        int total = 0;
        for (int i = 0; i < n; i++) {
            total += i;
            if (i == 1) continue;
            System.out.println("i=" + i + " total so far " + total);
        }
        for (int i = 0; i < 10; i++) {
            if (i == 2) break;
            System.out.print("loop4-" + i + " ");
        }
        System.out.println();
    }
}
```

It printed `After 10 years: $1,647.01` — with $P = 1000$, $r = 0.05$, $n = 12$ and $t = 10$: the formula $A = 1000 \times (1 + 0.05/12)^{120}$, worked one operation at a time in Worked problem 3 below. (For real money, compute with `BigDecimal`, not `double` — see the [BigDecimal](#bigdecimal-for-money--never-double) section.) The guessing loop printed `Too low`, `Too high`, then `Correct in 3 attempts!`, and the `continue`/`break` tail printed `i=0 total so far 0`, `i=2 total so far 3`, and `loop4-0 loop4-1` — `continue` skipped the print for $i = 1$ but not the addition, and `break` ended the second loop at $i = 2$.

**Done when** you can trace the three guesses against the target $42$ without running it, and say why the loop body ran before any check — `do...while` checks after.

## Worked beginner projects: shopping-cart total (fragment)
<!-- bite: d8ca7acf-242e-4e6c-8532-40b27d88da0f -->

**Shopping-cart total** — accumulating in a loop over user input. This block is a **fragment**: it is the loop body shape from the original notes, without the class and `main` around it, so it is not run complete here. Its moving parts do run complete elsewhere in this lesson — `nextLine()`/`nextDouble()`/`nextInt()` reads in Worked example 4 and the leftover-newline discard in Step 3, which is exactly the `scanner.nextLine();` line marked inside it:

```java
try (Scanner scanner = new Scanner(System.in)) {
    double total = 0;
    String item;
    System.out.print("Item (or 'done'): ");
    while (!(item = scanner.nextLine()).equalsIgnoreCase("done")) {
        System.out.print("Price: ");
        double price = scanner.nextDouble();
        System.out.print("Quantity: ");
        int qty = scanner.nextInt();
        scanner.nextLine();                      // clear the leftover newline before the next nextLine()
        total += price * qty;
        System.out.print("Item (or 'done'): ");
    }
    System.out.printf("Total: $%.2f%n", total);
}
```

## Handoffs — where the rest of "the basics" went
<!-- bite: 6cbebe57-e902-42f7-9d4b-82ceca85706f -->

This file is deliberately the ground floor. The topics it used to bundle now have dedicated treatment:

- Classes, objects, inheritance, interfaces, the four OOP pillars → [[languages/01-java/01-language/03-oop|OOP]]
- `try`/`catch`/`finally`, try-with-resources, checked vs unchecked → [[languages/01-java/01-language/07-exceptions|Exceptions]]
- `List`/`Map`/`Set` and friends → [[languages/01-java/01-language/05-collections|Collections]]
- Streams, lambdas, `Optional` → [[languages/01-java/01-language/06-functional-programming|Functional Programming]]
- `switch` expressions, text blocks, records, `var` → [[languages/01-java/01-language/08-modern-java|Modern Java]]
- Date/time, regex, files, networking, annotations → [[languages/01-java/01-language/09-core-apis|Core APIs]]

## The Java in this lesson
<!-- bite: 9badbdd1-28d6-4f21-9f2a-6db9fec5919c -->

1. **Static typing**: `String name = "Kingsley"; name = 42;` is refused by `javac` — `incompatible types: int cannot be converted to String` — before anything runs.
2. **Primitives and wrappers**: eight raw-value types, never `null`; wrappers that box and unbox automatically, and throw `NullPointerException` when a `null` wrapper is unboxed.
3. **Casting**: widening is free, narrowing is explicit and may truncate — `(int) 3.99` is $3$.
4. **Operators**: integer division truncates ($7 / 2 = 3$), `==` on objects compares references, PEMDAS decides `2 + 3 * 4 = 14`.
5. **Math and Random**: `Math.sqrt(Math.pow(3, 2) + Math.pow(4, 2))` is $5.0$; `nextInt(1, 7)` yields $1$ to $6$ — upper bound exclusive — and a seed makes it reproducible.
## The Java in this lesson: continued
<!-- bite: d077dca9-cde8-4079-a6d0-30286b604584 -->

6. **Console I/O**: `Scanner` reads by token or by line, the leftover newline after a numeric read must be discarded, and `printf` formats with `%d`, `%.2f`, width and grouping flags.
7. **Strings and arrays**: `String` is immutable — build with `StringBuilder` in loops; `substring` is half-open; arrays fix their length at creation, `length` is a field, `String.length()` is a method, and varargs arrive as an array.
8. **Scope, `final`, access, `static`**: a variable lives inside its block; `final` freezes one assignment (the reference, not the object); default to `private`; `static` members belong to the class, one copy shared.
9. **Pass-by-value, always**: primitives are copied, references are copied — mutation through a copied reference shows in the caller, reassignment of the parameter does not.
10. **Money**: `new BigDecimal("34.10")` added a thousand times is exactly $34100.00$; `0.1 + 0.2` in `double` is not $0.3$.

## Common pitfalls and traps
<!-- bite: cbb59db2-7510-4404-92d5-2dc8052b19d5 -->

1. **Assigning across types and expecting a conversion.** `name = 42` on a `String` variable is a compile error, not a runtime surprise — that is static typing doing its job; parse or convert explicitly.
2. **Comparing objects with `==`.** `"a" == new String("a")` is `false` because the references differ. Contents need `.equals()`; wrapper identity needs unboxing or `.equals()` too.
3. **Integer division and narrowing casts.** $7 / 2 = 3$ and $(int)\ 3.99 = 3$ both throw information away silently. Force `double` with a literal or a cast where the fraction matters — temperature conversion is the standing example.
4. **The exclusive upper bound.** `nextInt(1, 6)` never yields $6$. The bound you pass is the first value you will *not* get.
## Common pitfalls and traps: continued
<!-- bite: 5a7863a8-f4c4-4a20-b07a-6fff06a700cf -->

5. **The leftover newline.** After `nextInt()`, the next `nextLine()` returns `""`. Discard it deliberately, as Step 3 ran it, or your first real line of input vanishes.
6. **Freezing the wrong thing with `final`.** `final List<String> xs` still allows `xs.add(...)`. `final` freezes the reference; it never freezes the object.
7. **Unboxing a possibly-null wrapper.** `int value = boxed` with `boxed == null` throws `NullPointerException` at the unbox, not at any later use. `Boolean.TRUE.equals(flag)` is the null-safe comparison idiom.
8. **`new BigDecimal(double)` for money.** It inherits the double's binary imprecision. Build from a `String`, always.
9. **Building strings with `+` in a loop.** Each iteration allocates a new `String` ($O(n^2)$ garbage for $n$ parts). `StringBuilder.append` mutates one buffer.
10. **Reading `length` and `length()` as the same.** Array length is a field — `xs.length`, no brackets. String length is a method — `s.length()`, with brackets. Mixing them is a compile error either way, which is the compiler being kind.

## Check your understanding
<!-- bite: 1762726b-4ee9-4945-8fe7-7238b0568ba0 -->

Try each one before you open the answer.

1. <!-- q: exact id="22570c70" answer="false" -->
   `"a" == new String("a")` — type what this evaluates to.

   <details><summary>Answer</summary>

   `false`. `==` on objects compares references, and the two `String` objects are different objects at different addresses. Contents need `.equals()`, which would answer `true` here.

   </details>

2. <!-- q: mcq id="26d12707" -->
   `Integer boxed = null; int value = boxed;` — what happens?

   - [ ] It compiles and `value` becomes $0$
   - [x] It throws `NullPointerException` at the unboxing
   - [ ] It compiles and `value` stays unassigned

   <details><summary>Answer</summary>

   It throws `NullPointerException`: unboxing a `null` `Integer` calls `intValue()` on nothing. The run quoted in this lesson shows exactly that exception.

   </details>

3. <!-- q: gap id="9713a559" answers="exclusive|upper-exclusive" -->
   `new Random().nextInt(1, 7)` can yield $6$ but never $7$, because the upper bound is ___.

   <details><summary>Answer</summary>

   Exclusive. The upper bound is the first value that will not be produced, so a die roll needs `nextInt(1, 7)` to reach $6$.

   </details>

4. <!-- q: mcq id="619ba477" -->
   A method does `list = new ArrayList<>();` on its `List` parameter, adding one element to the new list. What does the caller's list show afterwards?

   - [ ] The new element, because the parameter is the caller's list
   - [x] Nothing — only the method's local copy of the reference changed
   - [ ] A compile error: parameters cannot be reassigned

   <details><summary>Answer</summary>

   Nothing. Java is always pass-by-value: the reference is copied, reassigning the copy points only the copy at the new list, and the caller's variable still holds the old reference. Mutating through the copied reference would have shown; reassigning cannot.

   </details>

5. <!-- q: open id="d6082f25" -->
   Why does the first `nextLine()` after `nextInt()` return an empty string, and what is the one-line fix?

   <details><summary>Answer</summary>

   Model answer: `nextInt()` consumes the digits but stops before the newline that ends the line, leaving it in the buffer. The next `nextLine()` returns everything up to that newline — nothing — as an empty string. The fix is one throwaway `scanner.nextLine();` right after the numeric read to consume the leftover newline deliberately, after which the following `nextLine()` reads real input. Step 3 ran both readings side by side.

   </details>

6. <!-- q: exact id="8cd482f4" answer="9" -->
   `(int) 9.99` in Java — type the result.

   <details><summary>Answer</summary>

   $9$. Narrowing a `double` to `int` drops the fraction; it never rounds. $9.99$ becomes $9$, just as $3.99$ became $3$ in the lesson run.

   </details>

## Check your understanding: worked problems
<!-- bite: 1b9f5192-66d1-41f6-8dfe-b3aaf5cde6b7 -->

1. <!-- q: exact id="4eaff210" answer="6" -->
   Type the value of `(int) 3.99 + 7 / 2` in Java.

   <details><summary>Answer</summary>

   $6$. The formula: cast first, division before addition, then add. One operation at a time: $(int)\ 3.99 = 3$; $7 / 2 = 3$; $3 + 3 = 6$.

   </details>

2. <!-- q: exact id="f218b6d4" answer="8" -->
   `String email = "Kingsley@gmail.com"; int at = email.indexOf("@"); String user = email.substring(0, at);` Type `user.length()`.

   <details><summary>Answer</summary>

   $8$. The formula: a half-open slice from $0$ to `at` has length `at - 0`. What we know: `@` sits at index $8$. Put in the values one at a time: $8 - 0 = 8$. So `user` is `Kingsley`, eight characters, indices $0$ to $7$.

   </details>

3. <!-- q: exact id="e8508f1c" answer="2420" -->
   Compound interest with $P = 2000$, $r = 0.10$, $n = 1$ and $t = 2$ years, using $A = P\left(1 + \frac{r}{n}\right)^{nt}$. Type $A$, to the nearest whole unit.

   <details><summary>Answer</summary>

   $2420$. The formula: $A = P\left(1 + \frac{r}{n}\right)^{nt}$. What we know: $P = 2000$, $r = 0.10$, $n = 1$, $t = 2$. What we want: $A = ?$. Put in the values: $A = 2000 \times (1 + 0.10/1)^{1 \times 2}$. One operation at a time: $0.10/1 = 0.10$; $1 + 0.10 = 1.10$; $1 \times 2 = 2$; $1.10^2 = 1.21$; $2000 \times 1.21 = \mathbf{2420}$.

   </details>

4. <!-- q: exact id="b82c31c2" answer="3075" -->
   A `BigDecimal` total starts at `BigDecimal.ZERO` and adds `new BigDecimal("12.30")` exactly $250$ times. Type the total.

   <details><summary>Answer</summary>

   $3075.00$. The formula: total $= 250 \times 12.30$. One operation at a time: $250 \times 12 = 3000$; $250 \times 0.30 = 75$; $3000 + 75 = \mathbf{3075}$. Built from a `String`, every partial sum is exact — no binary floating point is ever involved.

   </details>

## Practice — independent task
<!-- bite: 325aaee1-a87d-4705-a950-43040e685a56 -->

In your own scratch folder, with plain `javac` and `java` only:

1. Write `TempCheck.java`: read a mode and a temperature as in Worked example 4, but also print the integer-division warning case — compute `(int) temp * 9 / 5 + 32` beside the true `double` result — and say in a comment which one a real programme should print and why.
2. Write `RefCheck.java`: a method that mutates an `int[]` argument (`arr[0] = 99`) and a method that reassigns its parameter (`arr = new int[]{7}`), called in order on one caller array. Predict the caller's array after each call before running.
3. Write `CartCheck.java`: loop with `Scanner` over item lines exactly as the shopping-cart fragment does — price, quantity, discard line, accumulate — but accumulate the total in a `BigDecimal` built from the price token read as a `String` (`next()`), never a `double`. Feed it two items and `done`.

**Done when** `TempCheck` prints both results with your comment naming the trustworthy one, `RefCheck` shows the mutation sticking and the reassignment not, and `CartCheck` prints an exact decimal total for your two fed items — each compiled and run, none from memory of the worked examples.

## Tradeoffs, limits and extensions
<!-- bite: 78027d9c-231b-47ba-9eec-11b4e21706b2 -->

Static typing and bytecode buy compile-time checking and portability at the price of verbosity: braces, semicolons and explicit types slow down writing small programmes and speed up reading large ones, which is the trade enterprise Java is built on. Autoboxing buys convenience and brings two traps with it — a `null` wrapper unboxing into an NPE, and `==` comparing wrapper references — both demonstrated by run above rather than asserted. `final` freezes a reference, never the object, and effectively-final capture is what lambdas require; thread-safety questions that capture raises belong to the concurrency lessons, where they can be evidenced instead of folklore. `double` money is wrong in a way that compounds: `0.1 + 0.2` already prints `0.30000000000000004` on a two-operand sum, and a million-transaction ledger multiplies that. `BigDecimal` from a `String` is exact decimal arithmetic; the matching database type is `DECIMAL(18,2)`. Static-initializer failure dying at startup and the cost of boxed collections are taught with evidence in the JVM and concurrency lessons.

## Before moving on
<!-- bite: b98688b7-7c4b-472b-b10f-5049f030422d -->

The ground floor is built: types are declared and checked before anything runs, strings refuse to change in place, arrays keep their length, references are copied on every call while objects are shared, and money is exact decimal. One thing every programme so far has done by hand is grouping state with the behaviour that acts on it — a `Transaction` here, a `Counter` there, always as separate variables and loose methods. Classes exist to bind the two together.

**Next:** [[languages/01-java/01-language/03-oop|03 — OOP]]. Classes and objects, the four pillars, binding, nested classes, and the `equals`/`hashCode` contract — the ground floor you just built, organised into types that carry their own state and behaviour.

## Related
<!-- bite: 791d7b0a-72b1-4a54-9ce0-309547f82ff5 -->
- [[languages/01-java/01-language/03-oop|OOP]] — the next step up
- [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]] — what runs the bytecode this file compiles to
- [[dsa/index|DSA]] — language-agnostic algorithms and data structures
- [[languages/01-java/01-language/index|01 — Language]] — the section's reading order

## About this lesson
<!-- bite: 5a6f9fd4-0967-4bb1-a303-d83898c07dea -->

- **Source:** the ground-floor material merged from both projects' `01-java-fundamentals.md`, expanded to cover the "Learn the Basics" topics ([roadmap.sh Java](https://roadmap.sh/java)) the projects didn't exercise (type casting, operator/scoping details, `final`, pass-by-value). The deeper topics this file used to bundle now have dedicated homes — see the handoffs below. Project-grounded fragments kept exactly as carried: the `com.itc.direct_debit_sandbox.subscriptions` package line and the `.triggerDebitStatus(Boolean.TRUE.equals(...))` line. The remaining material follows the roadmap.sh topics, run-verified as below.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each with `javac -Xlint:all -d out <file>.java` and `java -cp out <Class>` — `Hello` (prints `Hello`), the two-file `app.Main`/`demo.Greeter` programme (prints `Hello from demo.Greeter`), `TypesCheck` (seeded dice `3 4 1`, percentage `84`, hypotenuse $5.0$), `StringsArraysCheck` (email user length $8$, pad middle $5$, sums $0.0$/$4.0$/$15.0$), `ScannerTrapCheck` (empty leftover line, then `note here`), `PassByValueCheck` (`[a, x]` after mutate, unchanged after reassign, `34100.00` exact), `TempConverter` (`212.0°F`, `$1,234,567.50`, `00001|+42|10.00`), and `MoneyAndGuessCheck` (`$1,647.01`, correct in $3$ attempts). Intentional failures were run to capture real diagnostics, quoted trimmed in place: `FailType` (`incompatible types: int cannot be converted to String`), `FailFinal` (`cannot assign a value to final variable MAX`), and `FailNullUnbox` (`NullPointerException` on unboxing a `null` `Integer`). Fragments are labelled fragment where they stand: the `DatabaseConfig` static-initializer block (external `HikariDataSource` type, not compiled here), the shopping-cart loop, the Mad Libs try-with-resources shape, and the project-grounded lines above. The static-initializer startup-failure claim is from the JDK documentation, not measured here.
- **Level:** Beginner. **Covers:** static typing and the compile/run split, the entry point, packages and imports, scope and `final`, primitives vs objects with casting, operators, `Math` and `Random`, console I/O with `Scanner` and `printf`, strings, arrays and varargs, control flow, methods, access modifiers, `static` vs instance, pass-by-value always, `null` safety, and `BigDecimal` money.
