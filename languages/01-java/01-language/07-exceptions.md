---
id: c597b1e3-e884-4ae5-846b-9d3a19d0739b
---

# Exceptions

**An exception in Java is a failure object that unwinds the call stack to the nearest matching `catch`.**

## Before you start
<!-- bite: 629fdc78-6a1b-40c9-80c0-6d6c2db89223 -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for methods, `throws` clauses and `null`, and [[languages/01-java/01-language/03-oop|03 — OOP]] for inheritance, because the whole exception hierarchy is a class tree. You also lean on [[languages/01-java/01-language/06-functional-programming|06 — Functional Programming]] for one contrast this lesson uses: an `Optional` is the cheap way to signal a missing value, an exception is the expensive way to abandon a plan.

After this lesson you will be able to:

1. Place any throwable on the hierarchy — `Error`, checked `Exception`, or unchecked `RuntimeException` — and say which branch the compiler polices.
2. Trace propagation: a throw unwinds through `finally` blocks until a matching `catch`, most specific first, and demonstrate the compile refusal when the order is reversed.
3. Write a custom exception (unchecked by default, checked only where callers must handle it) and chain the cause instead of discarding it.
4. Use try-with-resources for every `AutoCloseable`, predict reverse-order closing, and read the suppressed exceptions when a `close()` also fails.
5. Apply the handling rules: catch specific types, never swallow silently, never use exceptions for control flow, and fail fast on programmer error.

Study route: the hierarchy and the checked refusal, `try`/`catch`/`finally` order, custom exceptions and chaining (Worked example 1), then try-with-resources and suppressed exceptions (Worked example 2).

## What exceptions are
<!-- bite: 8888a8d6-1d4d-4cfc-b179-c8f0529881a6 -->

Every programme so far has assumed the work succeeds: a parse parses, a file reads, a subscription saves. But what happens when the work itself fails midway — a duplicate key from the database, a file that is not there, a number that will not parse? In Java the failure becomes an **object** thrown up the call stack until something that knows how to handle it catches it. The compiler sorts failures into two kinds: **checked** exceptions, which a method must catch or declare, and **unchecked** ones, which signal programming errors and need no declaration. This lesson runs the propagation, the chaining, and the automatic cleanup complete, and quotes the compiler's own refusals where the language rejects the shape outright.

## Think of it like this
<!-- bite: 4bc2d4c7-ad5e-4bc0-98bf-5e48fe605dd3 -->

Think of a throw like a parcel being handed back up a chain of workers. Each worker who cannot finish the job hands the parcel upward — along with a note saying what went wrong — to the person who called them. Anyone standing in the doorway still does their tidy-up job on the way out (`finally`), and the first worker up the chain who actually knows how to deal with that kind of problem stops the handover and takes responsibility.

**Where the analogy stops working.** Real parcels carry one note; a Java throw carries a whole stack trace naming every worker who held it, and the "workers" above the hand-off point never resume — unwinding abandons their remaining work permanently, it does not pause it. A tidy-up that itself fails (`close()` throwing) also does not replace the original problem: it is stapled to it as a suppressed exception, which no parcel on a shelf ever did.

## Where we stopped
<!-- bite: 493005c0-b375-4bb9-90d4-8b7b0d439f89 -->

Section 01 as written has no single threaded project, and this lesson keeps that shape: standalone scratch programmes — `ExceptionsCheck`, `TryWithResourcesCheck` — no project tree. The honesty split from the original notes is preserved exactly: the try-with-resources and catch-and-handle material is real project code (the JDBC and RabbitMQ paths in [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|JDBC & Data Modeling]] and [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]]); the checked/unchecked hierarchy and custom-exception design are filled in from [roadmap.sh Java](https://roadmap.sh/java). The database fragments below are therefore labelled fragments — no database is opened in this lesson's runs — while the propagation, chaining and suppression mechanisms are run complete against stand-in types.

## Terms used in exceptions
<!-- bite: 9a6fc749-fa88-49c2-86ab-f2547567264b -->

1. **Throwable**: The root of everything that can be thrown. It splits into `Error` (a JVM-level failure, not catchable in practice) and `Exception` (everything a programme throws on purpose or by accident).
2. **Checked exception**: An `Exception` subclass that is not a `RuntimeException`. The compiler forces every method that can throw one to catch it or declare it in `throws` — recoverable failures at a boundary, such as a file read or a database call.
3. **Unchecked exception**: A `RuntimeException` subclass (including `NullPointerException` and `IllegalArgumentException`). No declaration is required, because these model programming errors rather than expected failures.
4. **Propagation**: A throw unwinds the call stack — each caller either catches the exception or passes it upward — until a matching `catch` block takes it or `main` lets it kill the programme.
5. **`finally` block**: Code that runs on every exit path from a `try` — success, caught exception, or uncaught exception, even across a `return`.

## Terms used in exceptions: continued
<!-- bite: 7864e221-8858-4227-8916-bcadebb0065c -->

6. **Try-with-resources**: A `try` header declaring `AutoCloseable` resources; the variables are closed automatically, in reverse declaration order, when the block exits — on success or on exception.
7. **Suppressed exception**: When a `close()` during unwinding throws while another exception is already in flight, the close failure is attached to the in-flight exception as suppressed, retrievable with `getSuppressed()`, instead of replacing it.
8. **Cause chaining**: Wrapping a lower-level exception in a more meaningful one while passing the original as the `cause`, so the new stack trace does not discard the old one.
9. **Custom exception**: A domain exception class of your own — extending `RuntimeException` for an unchecked failure, or `Exception` for a checked one.

**Done when** each term can be pointed at in the programmes below — the checked refusal first, since it is the one the compiler will enforce on your first attempt.

## The exception hierarchy
<!-- bite: bd3e0f88-d65c-4033-ad44-a42bd9ffffc0 -->

Everything throwable descends from `Throwable`, which splits into two branches:

- `Throwable`
  - `Error` — JVM-level, unrecoverable (`OutOfMemoryError`, `StackOverflowError`). Don't catch.
  - `Exception`
    - `RuntimeException` — **unchecked** (`NullPointerException`, `IllegalArgumentException`, `IllegalStateException`, `ClassCastException`)
    - everything else under `Exception` — **checked** (`IOException`, `SQLException`)

The checked/unchecked split is the distinction that matters, and the next bite makes it concrete.

## The exception hierarchy: checked against unchecked
<!-- bite: b8024e65-9ffa-4dbc-9ad1-5302bf7f550b -->

- **Checked** exceptions must be either caught or declared in the method's `throws` clause — the compiler enforces it. They model recoverable, expected failures at a boundary (a DB call, a file read): `SQLException`, `IOException`.
- **Unchecked** (`RuntimeException` and subclasses) need no declaration — they model programming errors that generally shouldn't be caught-and-continued: `NullPointerException`, `IllegalArgumentException`, `IllegalStateException`, `ClassCastException`.

An `Error` sits outside both kinds: the JVM is signalling that continuing is not meaningful, so application code leaves `Error` alone.

## The exception hierarchy: a checked exception, refused (intentional failure)
<!-- bite: fddd3797-1ebc-4ae9-a520-f9bb4d6911ca -->

**Step 1** — save as `FailChecked.java` and try to compile it. `readIt` honestly declares `throws IOException`; `main` neither catches nor declares it:

```java
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class FailChecked {
    static String readIt() throws IOException {
        return Files.readString(Path.of("words.txt"));
    }
    public static void main(String[] args) {
        System.out.println(readIt());
    }
}
```

The compiler refuses (trimmed real diagnostic):

```text
FailChecked.java:10: error: unreported exception IOException; must be caught or declared to be thrown
1 error
```

## The exception hierarchy: a checked exception, refused: what the refusal means
<!-- bite: 37de39fe-c45e-4cfa-8d35-f82c11b992ba -->

That refusal is the checked contract stated by the compiler: the boundary failure is expected, so the caller must make a visible decision — handle it here, or pass the obligation upward with `throws`. An unchecked failure such as `IllegalArgumentException` compiles with no declaration at all, which is exactly the asymmetry the hierarchy encodes.

**Done when** you can classify `IOException`, `SQLException`, `NullPointerException` and `OutOfMemoryError` into checked, unchecked and `Error` — and say which one of the four the compiler would refuse to let `main` ignore.

## try / catch / finally
<!-- bite: 42fdbde8-d194-4cba-b171-36edfed8df57 -->

```java
try {
    repository.save(record);
} catch (SQLIntegrityConstraintViolationException e) {
    // most specific first — a duplicate key: regenerate and retry
} catch (SQLException e) {
    // more general DB error
} finally {
    // runs no matter what — success, caught exception, or uncaught
}
```

This is a **fragment**: `repository` and the JDBC types belong to real project code and no database is opened in this lesson's runs. What the fragment teaches is the shape — order catch blocks **most-specific first**, because the first matching catch wins; `finally` always runs, even if the `try` or a `catch` returns; and multi-catch collapses identical handling into one block: `catch (IOException | TimeoutException e)`.

## try / catch / finally: general before specific, refused (intentional failure)
<!-- bite: bd4620b9-3737-469a-958d-fa6925bb7b52 -->

Reversing that order is not a style issue, it is a compile error. A programme that catches `RuntimeException` before `IllegalArgumentException` was refused (trimmed real diagnostic):

```text
FailCatchOrder.java:7: error: exception IllegalArgumentException has already been caught
1 error
```

A broader type before a narrower one makes the narrower catch unreachable, and the compiler says so. The same rule governs the multi-catch in Worked example 1: `IOException | IllegalStateException` is legal there because neither alternative subsumes the other.

## Custom exceptions
<!-- bite: 9f05c502-3b7e-48dc-bbb5-739f5bbb701d -->

Define your own when a failure is meaningful to the domain and callers might handle it specifically. Extend `RuntimeException` for unchecked (the common modern default — checked exceptions are increasingly seen as caller-burden), or `Exception` for checked:

```java
public class DuplicateReferenceException extends RuntimeException {
    public DuplicateReferenceException(String reference) {
        super("Subscription already exists for reference: " + reference);
    }
}
```

## Custom exceptions: preserve the cause
<!-- bite: d0b76dd1-90de-4dd2-a58e-44554d5c4e7f -->

**Always preserve the cause** when wrapping a lower-level exception, or you throw away the stack trace that tells you what actually broke:

```java
catch (SQLException e) {
    throw new DataAccessException("failed to save transaction", e);   // e is the cause — chained, not discarded
}
```

One correction the run forced: a serialisable exception class compiled with `-Xlint:all` draws a `[serial]` warning for a missing `serialVersionUID`. The run-verified programme below adds `private static final long serialVersionUID = 1L;` to each custom class, and compiles warning-free.

## Worked example 1: propagation, a specific catch, and chained causes
<!-- bite: b75f1fa8-7ea7-4687-8fe7-5885421c2e4f -->

**Step 2** — save as `ExceptionsCheck.java` and run it. Predict each line before running: where the `finally` prints relative to the catch, what the chained cause reports, and which exception the multi-catch names.

```java
import java.io.IOException;

class DuplicateReferenceException extends RuntimeException {
    private static final long serialVersionUID = 1L;
    DuplicateReferenceException(String reference) {
        super("Subscription already exists for reference: " + reference);
    }
}

class DataAccessException extends RuntimeException {
    private static final long serialVersionUID = 1L;
    DataAccessException(String message, Throwable cause) {
        super(message, cause);
    }
}

public class ExceptionsCheck {
    static int finallyRuns = 0;

    static void innerSave() {
        throw new DuplicateReferenceException("ref7");
    }

    static void outerSave() {
        try {
            innerSave();
        } finally {
            finallyRuns++;
            System.out.println("inner finally ran");
        }
    }

    static String parseAmount(String s) {
        try {
            return "amount=" + Integer.parseInt(s);
        } catch (NumberFormatException e) {
            throw new DataAccessException("failed to parse amount", e);
        }
    }

    public static void main(String[] args) {
        try {
            outerSave();
        } catch (DuplicateReferenceException e) {
            System.out.println("caught specific: " + e.getMessage());
        } catch (RuntimeException e) {
            System.out.println("caught general runtime: " + e.getMessage());
        }
        System.out.println("finallyRuns=" + finallyRuns);

        try {
            parseAmount("abc");
        } catch (DataAccessException e) {
            System.out.println("caught wrapped: " + e.getMessage());
            System.out.println("cause: " + e.getCause().getClass().getSimpleName()
                    + ": " + e.getCause().getMessage());
        }

        try {
            if (args.length == 0) throw new IOException("simulated read failure");
        } catch (IOException | IllegalStateException e) {
            System.out.println("multi-catch handled: "
                    + e.getClass().getSimpleName() + ": " + e.getMessage());
        }
    }
}
```

## Worked example 1: what it printed
<!-- bite: a9491d9a-a564-4267-905f-d56d0becb71d -->

It printed, in order:

```text
inner finally ran
caught specific: Subscription already exists for reference: ref7
finallyRuns=1
caught wrapped: failed to parse amount
cause: NumberFormatException: For input string: "abc"
multi-catch handled: IOException: simulated read failure
```

Read the trace against the picture: the throw in `innerSave` unwound through `outerSave`, whose `finally` ran ($finallyRuns = 1$) **before** the specific catch in `main` was reached — propagation passes the doorway tidy-up first, then hands over. The general `RuntimeException` catch did not fire, because the most specific match wins. The wrapped exception kept its cause: `DataAccessException` reports "failed to parse amount" while `getCause()` still names the `NumberFormatException` and its input string `"abc"`. The multi-catch named the type actually thrown, `IOException`.

**Done when** you predicted the `finally` line coming first and the cause line naming `NumberFormatException`, and can say what the output would lose if `parseAmount` had thrown the new exception without passing `e` as the cause.

## Try-with-resources — automatic cleanup
<!-- bite: 762fba46-4a66-4640-9d4a-a15ad53027d3 -->

Anything implementing `AutoCloseable` declared in the `try (...)` header is closed automatically when the block exits, in **reverse** declaration order, even on exception — no `finally` needed:

```java
try (Connection conn = DatabaseConfig.getConnection();
     PreparedStatement stmt = conn.prepareStatement(sql)) {
    stmt.executeUpdate();
}   // stmt.close() then conn.close(), guaranteed
```

This is a **fragment** (project JDBC code, not run here — see the source labelling in About this lesson). It is strictly better than a manual `finally { conn.close(); }`, which is easy to get wrong (forgetting to null-check, or an exception *inside* `close()` masking the original). Try-with-resources also correctly handles the "exception during close" case by attaching it as a *suppressed* exception rather than losing the primary one. The projects use it everywhere JDBC connections, statements, and file readers are opened. Worked example 2 runs the mechanism complete with failing closes, so the suppression order is measured rather than asserted.

## Worked example 2: reverse-order closing and suppressed exceptions, run
<!-- bite: 1b2ec400-516a-4d2c-8d46-4d5d7188f938 -->

**Step 3** — save as `TryWithResourcesCheck.java` and run it. Two resources whose `close()` both throw, a body that throws a primary failure, then a real file round-trip through `BufferedWriter`/`BufferedReader` in the same shape:

```java
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.nio.file.Files;
import java.nio.file.Path;

class Res implements AutoCloseable {
    private final String name;
    private final boolean failClose;
    Res(String name, boolean failClose) { this.name = name; this.failClose = failClose; }
    String name() { return name; }
    @Override public void close() {
        System.out.println("closing " + name);
        if (failClose) throw new IllegalStateException("close failed " + name);
    }
}

public class TryWithResourcesCheck {
    public static void main(String[] args) throws Exception {
        try (Res first = new Res("first", true);
             Res second = new Res("second", true)) {
            System.out.println("body running with " + first.name() + " and " + second.name());
            throw new IllegalArgumentException("primary body failure");
        } catch (IllegalArgumentException e) {
            System.out.println("caught primary: " + e.getMessage());
            System.out.println("suppressed count=" + e.getSuppressed().length);
            for (Throwable s : e.getSuppressed()) {
                System.out.println("suppressed: " + s.getMessage());
            }
        }

        Path tmp = Files.createTempFile("twr-check", ".txt");
        try (BufferedWriter w = Files.newBufferedWriter(tmp)) {
            w.write("line one\nline two\n");
        }
        try (BufferedReader r = Files.newBufferedReader(tmp)) {
            String line;
            while ((line = r.readLine()) != null) {
                System.out.println("read: " + line);
            }
        }
        Files.deleteIfExists(tmp);
        System.out.println("temp file deleted=" + !Files.exists(tmp));
    }
}
```

## Worked example 2: what it printed
<!-- bite: f2f802e3-3397-41ec-b398-fbb803cdda50 -->

It printed:

```text
body running with first and second
closing second
closing first
caught primary: primary body failure
suppressed count=2
suppressed: close failed second
suppressed: close failed first
read: line one
read: line two
temp file deleted=true
```

Three facts are measured here, not asserted. First, closing ran in **reverse declaration order**: `second` closed before `first`, although `first` was declared first. Second, the body failure stayed primary — `caught primary: primary body failure` — because the catch was for `IllegalArgumentException`, and the two close failures attached to it as suppressed in close order (`close failed second`, then `close failed first`), count $2$.

## Worked example 2: what it printed: the third fact
<!-- bite: f4efd6b7-ad14-4b3e-8e5e-56a7f6522511 -->

Third, the same construct closed the real file writer and reader with no `finally` block at all, and the temp file was deleted afterwards.

**Done when** you predicted `closing second` before `closing first`, a suppressed count of $2$, and the primary message surviving both close failures.

## Seeing propagation and suppressed closes
<!-- bite: e8bb709a-c7fa-4712-92f8-c684f36b3552 -->

The two traces as one picture: the throw unwinding past a `finally` into the specific catch, and the body failure staying primary while reverse-order closes attach as suppressed. Measured from the runs above.

![Exception propagation and suppressed close failures pictured from the lesson runs: innerSave throws a duplicate reference exception, the inner finally runs once, the specific catch reports the subscription already exists for reference ref7, and in the try-with-resources shape the body failure stays primary while second and first close failures attach as two suppressed exceptions in reverse declaration order](images/java-exception-flow.svg)

## Practical rules
<!-- bite: 72135954-1b87-4fbc-b557-f48803ecb52a -->

- **Catch specific, not `Exception` / `Throwable`** — a blanket catch swallows bugs (an NPE from a typo) alongside the failure you meant to handle. The projects' consumer catches the *specific* constraint-violation to distinguish a retryable duplicate from a real error.
- **Never swallow silently** — an empty `catch { }` is how failures vanish. At minimum log it with the throwable (`log.error("...", e)`) so the stack trace survives (see [[languages/01-java/03-tooling/05-logging-and-observability|Logging]]).
## Practical rules: continued
<!-- bite: b5a76a70-41b1-4940-9d5c-1efdbafc34e3 -->

- **Don't use exceptions for control flow** — they model exceptional failures, and the stack capture they perform serves unwinding, not branching; a null check or an `Optional` is cheaper than catching an NPE. (The cost claim is the original notes' reference claim — this lesson's runs do not time exception creation, and no timing is asserted here.)
- **Fail fast on programmer error** — validate arguments and throw `IllegalArgumentException`/`IllegalStateException` early, close to the mistake, rather than letting a bad value propagate into a confusing failure later.

The message-queue consumer is a worked example of *deliberate* exception strategy: a transient failure is retried, a permanent one is routed to a Dead Letter Queue, and the raw payload is logged for replay — see [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]].

## The Java in this lesson
<!-- bite: d9c1789b-cb77-4b9e-adf8-fc6750ea3ccc -->

1. **Hierarchy**: `Throwable` splits into `Error` (do not catch), checked `Exception` subclasses (`IOException`, `SQLException` — catch or declare), and unchecked `RuntimeException` subclasses (`NullPointerException`, `IllegalArgumentException` — no declaration needed). The refusal was quoted: `unreported exception IOException; must be caught or declared to be thrown`.
2. **Propagation**: a throw unwinds through each caller's `finally` (Worked example 1: $finallyRuns = 1$ printed before the catch) until the first matching `catch`.
3. **Catch order**: most specific first — general-before-specific was refused (`exception IllegalArgumentException has already been caught`); multi-catch `IOException | IllegalStateException` handled either type in one block.

## The Java in this lesson: continued
<!-- bite: 43bc0e68-3c72-42c0-badb-dae936eb9516 -->

4. **Custom exceptions**: domain classes extending `RuntimeException` (the modern default) or `Exception`; the run-verified shape carries `serialVersionUID` so `-Xlint:all` is clean.
5. **Chaining**: wrap with the cause preserved — `new DataAccessException("failed to save transaction", e)` — so `getCause()` still reports the `NumberFormatException` underneath.
6. **Try-with-resources**: `AutoCloseable` resources declared in the header close automatically in reverse declaration order on every exit path; a failing `close()` during an in-flight failure attaches as **suppressed** ($2$ of them, in close order) and never replaces the primary.
7. **Handling rules**: catch specific types, log with the throwable, keep exceptions out of control flow, and fail fast with `IllegalArgumentException`/`IllegalStateException` on programmer error.

## Common pitfalls and traps
<!-- bite: 4687f9d6-5795-4bc5-b633-31709453f753 -->

1. **Ignoring the checked contract.** Calling a `throws`-declared method without catching or declaring it does not compile — `unreported exception IOException`. Decide at the boundary: handle it, or declare it upward.
2. **Catching general before specific.** `catch (RuntimeException)` ahead of `catch (IllegalArgumentException)` makes the second block unreachable and fails compilation. Most specific first, always.
3. **Catching `Exception` or `Throwable` as a habit.** A blanket catch swallows the typo-driven `NullPointerException` alongside the failure you meant to handle, and turns bugs into silent misbehaviour.
4. **Swallowing silently.** An empty `catch { }` loses the failure and its stack trace. Log the throwable at minimum, so the trace survives.

## Common pitfalls and traps: continued
<!-- bite: 485000a8-94e5-423e-8030-e4ae66b794e9 -->

5. **Discarding the cause when wrapping.** `throw new DataAccessException("failed")` without passing the original `e` throws away the stack trace that says what actually broke. Always chain.
6. **Manual `finally` cleanup.** Closing by hand invites null-checks, missed paths, and a `close()` failure masking the original error. Declare `AutoCloseable` resources in the try header and let suppression preserve both failures.
7. **Expecting cleanup in declaration order.** Resources close in **reverse** declaration order — `second` before `first` in Worked example 2 — which matters when a later resource wraps an earlier one.
8. **Exceptions as control flow.** Using a throw to branch (catching an NPE as a null check) buries intent and pays for stack capture on the ordinary path; an `Optional` or a null check says the same thing plainly.

## Check your understanding
<!-- bite: d5971421-ebac-468b-b4d2-d19b859d0ad3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="12f5fff5" -->
   Which of these must a method catch or declare in `throws` before it may call a method that can throw it?

   - [x] `IOException`
   - [ ] `NullPointerException`
   - [ ] `IllegalArgumentException`
   - [ ] `OutOfMemoryError`

   <details><summary>Answer</summary>

   `IOException`. It is a checked `Exception` that is not a `RuntimeException`, so the compiler enforces catch-or-declare — Worked example 1's refusal quoted `unreported exception IOException; must be caught or declared to be thrown` for exactly that omission. `NullPointerException` and `IllegalArgumentException` are unchecked `RuntimeException`s, and `OutOfMemoryError` is an `Error`: don't catch.

   </details>

2. <!-- q: exact id="04251c5a" answer="1" -->
   In Worked example 1, `outerSave` throws through a `finally` that increments `finallyRuns`, and `main` catches the specific type. Type `finallyRuns` after the catch block.

   <details><summary>Answer</summary>

   $1$. One step at a time: `innerSave` throws; unwinding enters `outerSave`'s `finally`, which increments the counter once and prints; only then does `main`'s specific catch run. The run printed `finallyRuns=1`, before the catch line's message — the doorway tidy-up precedes the hand-off.

   </details>

3. <!-- q: gap id="916175e6" answers="suppressed" -->
   When a `close()` throws while a body exception is already in flight under try-with-resources, the close failure is attached to the in-flight exception as a ___ exception.

   <details><summary>Answer</summary>

   Suppressed. Worked example 2 measured it: the primary stayed `primary body failure` while both close failures attached in close order, retrievable with `getSuppressed()` — count $2$.

   </details>

4. <!-- q: mcq id="e6337d89" -->
   A `try` declares resources `first` then `second`. On exit — success or exception — in what order do they close?

   - [ ] Declaration order: `first`, then `second`
   - [x] Reverse declaration order: `second`, then `first`
   - [ ] Parallel order, whichever finishes first

   <details><summary>Answer</summary>

   Reverse declaration order. Worked example 2 printed `closing second` before `closing first` even though `first` was declared first — the mechanism mirrors creation, so a resource wrapping an earlier one is closed while what it wraps still stands.

   </details>

5. <!-- q: open id="9d424e83" -->
   Why does general-before-specific catch order fail to compile, rather than merely being bad style?

   <details><summary>Answer</summary>

   Model answer: the first matching catch wins, so a broader type ahead of a narrower one makes the narrower block unreachable — no thrown value can ever reach it. The compiler refuses dead catch blocks outright, quoting `exception IllegalArgumentException has already been caught` in the run. Style rules advise; this one is enforced, because the unreachable block is provably dead.

   </details>

6. <!-- q: exact id="899d3ae1" answer="2" -->
   In Worked example 2 both closes throw during unwinding from a primary body failure. Type the suppressed count measured by `e.getSuppressed().length`.

   <details><summary>Answer</summary>

   $2$. One step at a time: the body throws the primary; `second` closes and throws — suppressed item one; `first` closes and throws — suppressed item two. The run printed `suppressed count=2`, listing `close failed second` then `close failed first`.

   </details>

## Check your understanding: worked problems
<!-- bite: f3154eae-5e42-4468-be9a-3e602ad3cfa5 -->

1. <!-- q: exact id="c8e77128" answer="1" -->
   `parseAmount` from Worked example 1 is called with `"12x"`. It catches the `NumberFormatException` and rethrows wrapped. Type the number of suppressed exceptions on the wrapped `DataAccessException`.

   <details><summary>Answer</summary>

   $0$. One step at a time: `Integer.parseInt("12x")` throws one `NumberFormatException`; the catch wraps it as the cause and throws a fresh `DataAccessException`; no `close()` ran during unwinding, so nothing was suppressed — suppressed count $\mathbf{0}$, with the cause chain carrying the failure instead.

   </details>

2. <!-- q: mcq id="26f293c0" -->
   A method declares `throws IOException`. Its caller catches `FileNotFoundException` first, then `IOException`. A missing file is read. Which catch handles it?

   - [x] The `FileNotFoundException` catch — most specific first
   - [ ] The `IOException` catch — it is declared in `throws`
   - [ ] Neither; it propagates past both

   <details><summary>Answer</summary>

   The `FileNotFoundException` catch. `FileNotFoundException` extends `IOException`, so the most-specific-first order reaches it for a missing file; the general `IOException` catch takes every other I/O failure. This is the SQL fragment's shape from the lesson: specific constraint-violation first, general `SQLException` second.

   </details>

3. <!-- q: exact id="19fb23ca" answer="2" -->
   A try-with-resources declares three resources `a`, `b`, `c` in that order, and the body throws. The `close()` of `c` throws, the other two closes succeed. Type the suppressed count on the primary exception.

   <details><summary>Answer</summary>

   $1$. One step at a time: exit closes in reverse order — `c` first, and its failure attaches as suppressed item one; `b` closes cleanly; `a` closes cleanly. Suppressed count $\mathbf{1}$: only failing closes attach, and the primary body exception survives regardless.

   </details>

4. <!-- q: open id="f36f629f" -->
   A colleague wraps a `SQLException` as `throw new DataAccessException("failed to save transaction")` — no cause passed — then logs only the new message. What evidence is lost, and what is the one-line fix?

   <details><summary>Answer</summary>

   Model answer: the entire `SQLException` stack trace and its SQLState — where the database actually failed — replaced by a fresh trace starting at the wrap site, which says nothing about the database. Worked example 1's run kept both layers because the cause was chained: the wrapper reported the intent, `getCause()` reported the `NumberFormatException` underneath. The fix is one argument: `new DataAccessException("failed to save transaction", e)`.

   </details>

## Practice — independent task
<!-- bite: f954f005-822c-4531-9e51-c792b992b84e -->

In your own scratch folder:

1. Write `PropagateCheck.java`: three nested calls, the innermost throws your own unchecked exception, the middle method has a `finally` that increments a counter, and `main` catches the specific type before a general `RuntimeException`. Predict the exact print order first, then run and correct.
2. Write `WrapCheck.java`: a parse method that catches its low-level exception and rethrows a domain exception with the cause chained — print the wrapper message and `getCause()`'s class and message, in the shape of Worked example 1 but with your own failure.
3. Write `CloseOrderCheck.java`: a try-with-resources over three `AutoCloseable` resources, exactly one `close()` failing while the body throws — predict the close order, the primary message, and the suppressed count, then run.

**Done when** your predicted trace matches each run (or your corrected comment says where it differed), the specific catch demonstrably wins over the general one, the cause chain names the underlying exception, and the suppressed count equals the number of failing closes — each programme compiled and run.

## Tradeoffs, limits and extensions
<!-- bite: 9fcdd402-0ec2-4f60-bf14-3e11e125e26c -->

Checked exceptions buy a compile-time obligation at every boundary and pay in signature noise — `throws` clauses that propagate decisions upward until someone can actually handle the failure; unchecked exceptions buy quiet signatures and pay in documentation discipline, because nothing forces a caller to learn they exist. The modern default in the original notes — extend `RuntimeException` for domain failures — trades the first cost for the second deliberately. What this lesson does **not** measure is exception creation cost: the original notes call exceptions expensive because of stack capture, and that claim is carried here as a labelled reference claim, since none of the runs above time a throw. The mechanism costs that *are* measured are qualitative: unwinding always passes `finally` first, closes always run in reverse order, and suppressed exceptions preserve, rather than replace, the primary failure. The JDBC and messaging fragments stay fragments by design — their database and broker behaviour belongs to the persistence and applied-systems lessons, where the same catch-and-handle shapes run against real infrastructure.

## Before moving on
<!-- bite: 200dd389-0f22-4a9d-8cfa-ad83ee54b178 -->

Failures now have a shape: checked where the compiler forces a decision, unchecked where they signal a bug, propagated through `finally` tidy-ups into the most specific catch, wrapped with causes chained, and cleaned up automatically with suppressed close failures preserved. The next question is what modern Java changed about writing the code around all of this — data carriers, closed hierarchies, and matching values without cast dances.

**Next:** [[languages/01-java/01-language/08-modern-java|08 — Modern Java]]. Records, sealed classes, pattern matching, `var`, text blocks and switch expressions — the idioms the Lombok-heavy project code predated.

## Related
<!-- bite: 96a8dd37-b40b-431f-9d66-1a5699115f20 -->
- [[languages/01-java/01-language/02-fundamentals|Fundamentals]] — where try-with-resources first appears
- [[languages/01-java/03-tooling/05-logging-and-observability|Logging & Observability]] — logging a throwable with its stack trace
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]] — exceptions as a pipeline failure-handling strategy

## About this lesson
<!-- bite: c565b22a-a915-4eec-a13a-94310bf5d8e3 -->

- **Source:** the try-with-resources and catch-and-handle material is real project code (the JDBC and RabbitMQ paths in [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|JDBC & Data Modeling]] and [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]]); the checked/unchecked hierarchy and custom-exception design are filled in from [roadmap.sh Java](https://roadmap.sh/java). Those two threads are preserved per lesson in Where we stopped: project-grounded shapes stay labelled as project code, reference material stays `[reference]`-honest in the Java summary, and no threaded project is claimed for this section.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each with `javac -Xlint:all -d out <file>.java` and `java -cp out <Class>` — `ExceptionsCheck` (finally before the specific catch, $finallyRuns = 1$; chained cause `NumberFormatException` for input `"abc"`; multi-catch naming `IOException`) and `TryWithResourcesCheck` (reverse-order closes `second` then `first`; primary preserved with suppressed count $2$ in close order; real file round-trip read back `line one`, `line two`). Intentional failures were compiled to capture real diagnostics, quoted trimmed and labelled in place: `FailChecked` (`unreported exception IOException; must be caught or declared to be thrown`) and `FailCatchOrder` (`exception IllegalArgumentException has already been caught`). Corrections against the original fragments, now run-verified in the printed programmes: the custom-exception classes gain `serialVersionUID` (the `-Xlint:all` `[serial]` warning the first run raised), and the JDBC/repository fragments are explicitly labelled fragments — no database is opened in this lesson, and nothing here claims otherwise. The exception-cost remark ("expensive (stack capture)") is carried as the original notes' `[reference]` claim: no timing was measured in these runs and none is asserted.
- **Level:** Intermediate. **Covers:** the `Throwable` hierarchy with the checked/unchecked split refused and enforced by the compiler, `try`/`catch`/`finally` with most-specific-first order and multi-catch, custom exceptions with cause chaining, try-with-resources with reverse-order closing and suppressed exceptions demonstrated by failing closes, and the four practical handling rules.
