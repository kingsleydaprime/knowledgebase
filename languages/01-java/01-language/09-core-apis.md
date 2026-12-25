---
id: 512d8b24-e7b9-4cb8-9f31-2982e00dc746
---

# Core APIs

**The core APIs are Java's standard toolbox: `java.time`, regex, NIO files, sockets, annotations and hashing.**

## Before you start
<!-- bite: 1df148cf-94d5-46b4-9265-aa66f8024b8c -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for strings and file basics, [[languages/01-java/01-language/06-functional-programming|06 — Functional Programming]] for streams (the `Files.lines` stream in this lesson is a lazy stream like any other), and [[languages/01-java/01-language/07-exceptions|07 — Exceptions]] for the checked `IOException` every file and socket call can throw and the try-with-resources that closes them. [[languages/01-java/01-language/08-modern-java|08 — Modern Java]] helps where records or text blocks appear in passing.

After this lesson you will be able to:

1. Choose the right `java.time` type for a date, a zoneless time, or a zoned instant, format and parse it, and convert to and from JDBC timestamps at the boundary.
2. Compile a `Pattern` once, extract groups with a `Matcher`, explain why `split(",")` breaks quoted CSV, and run a bounded backtracking experiment behind a timeout guard.
3. Read and write files the classic way (`FileWriter`/`BufferedReader`) and the NIO.2 way (`Path`, `Files.readAllLines`, `Files.lines`, `Files.walk`, atomic move), predicting each output.
4. Run a loopback socket exchange and a loopback HTTP request with bounded timeouts — and say why nothing here ever leaves `127.0.0.1`.
5. Read a runtime-retained annotation by reflection, hash with `MessageDigest` (SHA-256), and draw secure randomness from `SecureRandom` — separating what ran from the labelled fragments (modules, audio, the alarm clock).

Study route: time (Worked example 1), regex and its two traps (Worked example 2), files classic then NIO (Worked example 3), loopback networking (Worked example 4), annotations and cryptography run together (Worked example 5), then the labelled fragments — modules, audio, scheduling run, and the alarm clock capstone.

## What the core APIs are
<!-- bite: 31c87f6a-d596-4297-841d-3d229ea9d0d0 -->

Records and sealed switches write cleaner code, but a programme still has to answer ordinary questions: what day is it, does this error message contain a duplicate key, what is in this file, who is on the other end of the socket? But which standard-library surface answers each question safely? The core APIs are the always-available toolbox — `java.time` replaced the broken legacy `Date`/`Calendar`, `java.nio.file` replaced raw `java.io` streams for paths, `java.net.http` replaced hand-rolled HTTP, and `java.security` supplies hashing and secure randomness next to the language. This lesson runs each surface that can run locally — time, regex, files, loopback sockets, hashing — and labels the rest (modules, audio playback, the alarm-clock poll loop) as fragments at exactly the originals' depth, saying what was not run and why.

## Think of it like this
<!-- bite: 6bad8e71-0551-4da5-be8b-b83094c69f1e -->

Think of the core APIs as the labelled drawers in a workshop you did not build. Dates live in the clock drawer (`java.time`), patterns in text in the stencil drawer (regex), files in the cabinet (`java.io`/`java.nio.file`), messages to other machines in the pigeonhole drawer (`java.net`), and locks and fingerprints in the safe (`java.security`). Each drawer has one obvious tool for the obvious job, and the labels — type names like `LocalDate` and `Path` — tell you which concept each tool models before you pick it up.

**Where the analogy stops working.** Workshop tools cannot hurt anyone across town; these can. A drawer opened on the network reaches real machines, a regex stencil applied to hostile text can spin for minutes, and a file path can point at data you must not overwrite — so several drawers below get safety guards (loopback-only sockets, timeout-bounded regex) that no workshop ever needed. The labels also lie by omission: `Files.move` looks atomic in the catalogue and is only guaranteed so within one file system, as the run below discusses.

## Where we stopped
<!-- bite: f2f51ba7-5b43-44fd-a09b-be42f83940b1 -->

Section 01 as written has no single threaded project, and this lesson keeps that shape: standalone scratch programmes — `TimeCheck`, `RegexCheck`, `IoNioCheck`, `LoopbackCheck`, `CryptoAnnotationCheck`, `TimerCheck` — no project tree. The source split from the original notes is preserved exactly: the date/time↔JDBC bridging and the quoted-CSV regex/parsing are real project code; the rest (NIO, networking, modules, annotations, cryptography beyond SHA-256) is **[reference]** — roadmap.sh Java nodes the projects didn't exercise, covered here as an orientation map rather than deep dives, with pointers to where the applied versions live. Run status is stated per item below: time, regex, files, loopback networking, annotations-by-reflection, `MessageDigest`/`SecureRandom`, and the shortened `Timer` countdown were compiled and run; modules, audio playback and the alarm-clock `playSound` stub are labelled fragments that were not run, for the reasons given in place.

## Terms used in core APIs
<!-- bite: 6e44e459-9162-46ea-ba4b-c5e4505bc96f -->

1. **`java.time` type**: An immutable value modelling one time concept — `LocalDate` (a date, no time, no zone), `LocalTime` (a time of day), `LocalDateTime` (date plus time, no zone), `ZonedDateTime` (with a zone), and `Instant` (a point on the UTC timeline). "Modifying" one returns a new value.
2. **Regex `Pattern` and `Matcher`**: `Pattern.compile` turns a regular expression into a reusable compiled form; a `Matcher` runs it against one input, exposing captured groups to `group(1)` and friends.
3. **Backtracking**: A regex engine trying alternatives by retreating — re-trying shorter/longer matches — which on ambiguous patterns against failing input can grow explosively with input length.
4. **Classic IO (`java.io`)**: Stream-based file access — `InputStream`/`OutputStream` for bytes, `Reader`/`Writer` for characters, typically wrapped in `BufferedReader`/`BufferedWriter`.
5. **NIO.2 (`java.nio.file`)**: The modern path API — `Path` objects plus `Files` operations such as `readAllLines`, `lines` (a lazy stream), `walk`, `move` and `deleteIfExists`. Preferred for new code.

## Terms used in core APIs: continued
<!-- bite: 896ca774-955f-436b-b455-dc7963b8911a -->

6. **Socket**: A network endpoint. `ServerSocket` listens on a port; `Socket` connects to one and exchanges bytes both ways. On loopback (`127.0.0.1`) both ends live on this machine.
7. **Annotation**: Metadata attached to code — `@Retention` controls whether it survives to runtime, `@Target` where it may be applied; frameworks read runtime-retained annotations by reflection.
8. **Module (JPMS)**: The Java Platform Module System layer above packages: a `module-info.java` declaring what a module `requires` and `exports`, giving strong encapsulation across jar boundaries.
9. **`MessageDigest` and `SecureRandom`**: `MessageDigest` computes a hash fingerprint (SHA-256 here); `SecureRandom` draws cryptographically secure random bytes — never plain `Random` for anything security-adjacent.

**Done when** each term can be pointed at in the programmes below — networking first, since it is the one drawer with a hard safety boundary (loopback only, bounded timeouts, no external network).

## Date and Time (`java.time`)
<!-- bite: 2cb3dc5e-1a05-416b-a5a8-8cd50e4d26cc -->

The Java 8 `java.time` API replaced the broken, mutable, not-thread-safe legacy `Date`/`Calendar`. The core types are **immutable** and each models one concept precisely:

| Type | Represents |
|---|---|
| `LocalDate` | a date, no time, no zone (`2026-07-30`) |
| `LocalTime` | a time of day, no date |
| `LocalDateTime` | date + time, **no** zone |
| `ZonedDateTime` | date + time + zone — the one to use for absolute instants across zones |
| `Instant` | a point on the UTC timeline (epoch-based) |
| `Duration` / `Period` | an amount of time / calendar amount |

```java
LocalDate start = LocalDate.parse("2026-07-30");        // ISO-8601 by default
if (!end.isAfter(start)) throw new IllegalArgumentException("end must be after start");
```

## Date and Time (`java.time`): the everyday surface
<!-- bite: 01e1294c-2eac-4b2c-a36c-86464801e00d -->

Because the types are immutable, "modifying" returns a new value: `now.plusHours(1)`, `today.plusDays(7)` — the original is untouched. At the beginner level the everyday surface is `now()`, the accessors, comparison, and formatting — the pieces the alarm-clock project leans on (see the capstone bite below):

```java
LocalDate.now();                    // today
LocalTime now = LocalTime.now();    // current time of day
now.getHour(); now.getMinute(); now.getSecond();      // component accessors
LocalTime alarm = LocalTime.parse("08:00");
now.isBefore(alarm);                // true — also isAfter(); the basis for a "wait until" loop

// Formatting — turn a temporal into a string (and parse back)
String pretty = now.format(DateTimeFormatter.ofPattern("HH:mm:ss"));   // "07:26:41"
```

## Date and Time (`java.time`): the JDBC bridge
<!-- bite: 6442d9aa-992d-4fe1-8e64-b5c745fee07a -->

**The JDBC bridge** is real project friction: `java.time` postdates JDBC's `java.sql.Timestamp` by two decades, so you convert at the boundary:

```java
stmt.setTimestamp(5, Timestamp.valueOf(localDateTime));               // write
LocalDateTime dt = resultSet.getTimestamp("col").toLocalDateTime();  // read
```

`Timestamp.valueOf` treats the value as local (no zone) — fine only when app and DB share a timezone; otherwise go through `Instant`/`ZonedDateTime`. The `stmt`/`resultSet` lines are a **fragment** (no database in this lesson); the conversion they perform — `Timestamp.valueOf(dt).toLocalDateTime()` — is run complete in Worked example 1 and round-trips equal.

## Worked example 1: time values, formatting, durations and the JDBC round-trip
<!-- bite: 2aa105e2-3247-4232-a260-cedfd0ae76b0 -->

**Step 1** — save as `TimeCheck.java` and run it. Every input is a fixed literal (no `now()`), so the output is reproducible line for line.

```java
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.Period;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;

public class TimeCheck {
    public static void main(String[] args) {
        LocalDate start = LocalDate.parse("2026-07-30");
        LocalDate end = LocalDate.parse("2026-07-29");
        if (!end.isAfter(start)) System.out.println("end must be after start");

        LocalDate weekLater = start.plusDays(7);
        System.out.println("start=" + start + " weekLater=" + weekLater);

        LocalDateTime dt = LocalDateTime.parse("2026-07-30T07:26:41");
        String pretty = dt.format(DateTimeFormatter.ofPattern("HH:mm:ss"));
        System.out.println("formatted=" + pretty);
        System.out.println("hour=" + dt.getHour() + " minute=" + dt.getMinute() + " second=" + dt.getSecond());

        System.out.println("duration to +2h=" + Duration.between(dt, dt.plusHours(2)));
        System.out.println("period to weekLater=" + Period.between(start, weekLater));

        Timestamp ts = Timestamp.valueOf(dt);
        System.out.println("jdbc roundtrip equal=" + ts.toLocalDateTime().equals(dt));

        ZonedDateTime zoned = ZonedDateTime.of(dt, ZoneId.of("Africa/Accra"));
        Instant instant = Instant.from(zoned);
        System.out.println("zoned=" + zoned);
        System.out.println("instant=" + instant);
    }
}
```

## Worked example 1: what it printed
<!-- bite: 7dccd39e-0a77-4fe8-a232-8fee2a346958 -->

It printed `end must be after start` — the validation the fragment throws on, here printed so the run continues — then `start=2026-07-30 weekLater=2026-08-06`: `plusDays(7)` returned a new date and `start` still prints `2026-07-30`, immutability measured. Formatting gave `formatted=07:26:41` with accessors `hour=7 minute=26 second=41`. The amounts printed `duration to +2h=PT2H` (a time-based amount) and `period to weekLater=P7D` (a calendar amount) — the `Duration`/`Period` split in one pair of lines. The JDBC bridge round-tripped: `jdbc roundtrip equal=true`. Finally `zoned=2026-07-30T07:26:41Z[Africa/Accra]` and the same moment as an `Instant`, `2026-07-30T07:26:41Z` — Accra keeps GMT, so the zoned and UTC renderings coincide here; the zone is carried, not invented.

**Done when** you predicted the unchanged `start`, both amount formats (`PT2H`, `P7D`), and the round-trip verdict — and can say which type you would store for an instant that must survive a timezone change (the `Instant`/`ZonedDateTime`, not the zoneless `LocalDateTime`).

## Regular expressions
<!-- bite: 7fb6fc9a-b26c-4229-82db-22115552a088 -->

`Pattern` compiles a regex; `Matcher` runs it. Compile once and reuse for anything hot — compilation isn't free:

```java
private static final Pattern DUP_ID =
        Pattern.compile("Duplicate entry '(.+?)' for key 'PRIMARY'");   // compiled once

Matcher m = DUP_ID.matcher(sqlErrorMessage);
if (m.find()) String id = m.group(1);   // extract the colliding key from a MySQL error
```

That's real code from the pipeline's PK-collision handler. `String.split`, `matches`, and `replaceAll` all take regexes — which is exactly the trap in the CSV parser ([[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing]]): `split(",")` breaks on commas inside quoted fields, so a quote-aware parser is needed instead. Worked example 2 runs the extraction and the trap on literal inputs.

## Regular expressions: the split trap, measured
<!-- bite: a1a3ecc1-c6fb-4fbb-993d-2480c993496b -->

The trap in one input: `"a,\"b,c\",d"` has three logical fields, but `split(",")` sees every comma equally. Worked example 2 measured `naive split count=4`, with parts `[a]`, `["b]`, `[c"]`, `[d]` — the quoted field torn into two pieces at its inner comma. No regex tweak to `split` fixes that reliably; the fix is a quote-aware parser that tracks in-quotes state (the batch-processing lesson's parser), because the delimiter's meaning depends on context a flat split cannot see.

## Regular expressions: backtracking, bounded
<!-- bite: 6ab88996-02a4-44eb-b226-7fa06bbfe337 -->

An ambiguous pattern matched against a failing input makes a backtracking engine retry combinations of splits — work that can grow very fast with input length. Two honest measurements from this lesson's runs, because the textbook shape misleads in Java:

- The classic nested-quantifier shape `(a+)+$` against `"a"` repeated $n$ times plus `"!"` finished in $0$ ms at every $n$ from $10$ to $28$ in separate bounded JVM runs on this machine (Temurin 21). **That shape did not explode here** — the Java engine fast-fails it, whatever other engines do. Anyone quoting `(a+)+$` as a Java time bomb has not run it under this JDK.
- A repeated-choice chain `a*a*a*a*a*a*a*a*b` (eight `a*` groups, then a `b` that never comes) against `"a"` repeated $n$ times **did** grow measurably in Worked example 2's timeout-guarded run: $n = 18$ finished in $29$ ms, $n = 22$ in $31$ ms, $n = 26$ in $80$ ms, $n = 30$ in $208$ ms (this machine; yours will differ). The claim is the growth shape behind a guard, not any millisecond figure.

## Regular expressions: backtracking, bounded: the guard
<!-- bite: d784b6b8-6366-4a34-9785-2b89ab710e82 -->

The guard matters more than the pattern: the demo submits each match to an executor and waits at most $3000$ ms per input with a daemon thread, stopping at the first timeout — an unbounded experiment against an adversarial pattern is how a lesson (or a service) hangs. Treat patterns supplied by untrusted input the same way: bound the wait, or do not run them at all.

## Worked example 2: extracting a key, the split trap, and the bounded backtracking run
<!-- bite: d1dd73f7-6ed1-47ca-91b6-caa0382c58da -->

**Step 2** — save as `RegexCheck.java` and run it. Timings in the last four lines are this-machine measurements behind the $3000$ ms guard; predict the first five lines exactly and the growth shape of the rest.

```java
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class RegexCheck {
    private static final Pattern DUP_ID =
            Pattern.compile("Duplicate entry '(.+?)' for key 'PRIMARY'");

    public static void main(String[] args) throws Exception {
        String sqlErrorMessage = "Duplicate entry 'SUB42' for key 'PRIMARY'";
        Matcher m = DUP_ID.matcher(sqlErrorMessage);
        if (m.find()) System.out.println("extracted id=" + m.group(1));

        String csv = "a,\"b,c\",d";
        String[] naive = csv.split(",");
        System.out.println("naive split count=" + naive.length);
        for (int i = 0; i < naive.length; i++) System.out.println("part " + i + "=[" + naive[i] + "]");

        benchCatastrophic();
    }

    static void benchCatastrophic() throws Exception {
        Pattern chain = Pattern.compile("a*a*a*a*a*a*a*a*b");
        ExecutorService pool = Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r);
            t.setDaemon(true);
            return t;
        });
        try {
            for (int n : new int[]{18, 22, 26, 30}) {
                String input = "a".repeat(n);
                long t0 = System.nanoTime();
                Future<Boolean> f = pool.submit(() -> chain.matcher(input).matches());
                try {
                    boolean matched = f.get(3000, TimeUnit.MILLISECONDS);
                    long ms = (System.nanoTime() - t0) / 1_000_000;
                    System.out.println("n=" + n + " finished matched=" + matched + " in " + ms + " ms");
                } catch (TimeoutException e) {
                    System.out.println("n=" + n + " did not finish within 3000 ms (bounded demo stops waiting)");
                    break;
                } catch (ExecutionException e) {
                    System.out.println("n=" + n + " error " + e.getCause());
                    break;
                }
            }
        } finally {
            pool.shutdownNow();
        }
    }
}
```

## Worked example 2: what it printed
<!-- bite: a0124ac9-56b6-457c-a034-adb15e27a551 -->

It printed `extracted id=SUB42` — the compiled-once `DUP_ID` pattern captured the colliding key from the MySQL-shaped message — then the split trap: `naive split count=4` with parts `[a]`, `["b]`, `[c"]`, `[d]`, against three logical fields. The bounded chain run finished each guarded match: `n=18 … in 29 ms`, `n=22 … in 31 ms`, `n=26 … in 80 ms`, `n=30 … in 208 ms`, all `matched=false` (no `b` ever arrives). The growth is the lesson; the milliseconds are this machine's, behind a $3000$ ms guard that would have stopped waiting on any input that ran away.

**Done when** you predicted `SUB42` and the count $4$ before the timings, and can state why the guard — not a smaller input — is what makes the experiment safe to rerun anywhere.

## IO and NIO
<!-- bite: 5402891b-7264-4502-adb2-19c7024731ef -->

Two generations of file/stream APIs:

- **Classic IO** (`java.io`) — stream-based: `InputStream`/`OutputStream` (bytes), `Reader`/`Writer` (chars), wrapped in `BufferedReader`/`BufferedWriter` for efficiency. The pipeline streams a 1.5GB CSV line-by-line through a `BufferedReader` — flat memory regardless of file size (see [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing]]).
- **NIO.2** (`java.nio.file`) — the modern path/file API: `Path`, `Files.readAllLines`, `Files.lines` (a lazy `Stream<String>`), `Files.newBufferedReader`, `Files.deleteIfExists`. Prefer it for new code.

```java
try (BufferedReader r = Files.newBufferedReader(Path.of(filePath))) {
    r.lines().forEach(this::process);   // streaming — never loads the whole file
}
```

Always wrap resources in try-with-resources ([[languages/01-java/01-language/07-exceptions|Exceptions]]).

## IO and NIO: the classic pair
<!-- bite: defc2997-40b2-48cd-8a7d-033ccbcb0583 -->

At the beginner level, the classic pair is `FileWriter` to write and `BufferedReader` + `FileReader` to read line-by-line. File access can fail, so the calls are checked (`IOException`) and belong in try-with-resources:

```java
// Write — FileWriter creates/overwrites (new FileWriter(path, true) appends instead)
try (FileWriter writer = new FileWriter("output.txt")) {
    writer.write("Hello\n");
    writer.write("World\n");
}

// Read — BufferedReader.readLine() returns null at end-of-file, the natural loop sentinel
try (BufferedReader reader = new BufferedReader(new FileReader("words.txt"))) {
    String line;
    while ((line = reader.readLine()) != null) {
        System.out.println(line);
    }
}
```

Reading a word list from a file this way — then picking one at random — is exactly how the beginner **hangman** project loads its answers instead of hard-coding them. Worked example 3 runs both generations against one temp directory and cleans up after itself.

## Worked example 3: classic IO, NIO reads, a walk, and an atomic move
<!-- bite: d577f9c6-334e-4623-ad79-468e9d4ebbce -->

**Step 3** — save as `IoNioCheck.java` and run it. Everything happens under a fresh temp directory the programme creates and deletes, so reruns are clean; predict the walk's four lines and the move verdicts before running.

```java
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.stream.Stream;

public class IoNioCheck {
    public static void main(String[] args) throws IOException {
        Path dir = Files.createTempDirectory("java-io-nio-check");
        Path words = dir.resolve("words.txt");

        try (FileWriter writer = new FileWriter(words.toFile())) {
            writer.write("Hello\n");
            writer.write("World\n");
        }
        try (BufferedReader reader = new BufferedReader(new FileReader(words.toFile()))) {
            String line;
            while ((line = reader.readLine()) != null) {
                System.out.println("classic read: " + line);
            }
        }

        Path nioFile = dir.resolve("names.txt");
        Files.writeString(nioFile, "ada\nbola\n");
        System.out.println("readAllLines=" + Files.readAllLines(nioFile));
        try (Stream<String> lines = Files.lines(nioFile)) {
            System.out.println("lines count=" + lines.count());
        }
        try (BufferedReader r = Files.newBufferedReader(nioFile)) {
            r.lines().forEach(line -> System.out.println("streamed: " + line));
        }

        Path sub = Files.createDirectories(dir.resolve("sub"));
        Files.writeString(sub.resolve("file-a.txt"), "a");
        Files.writeString(sub.resolve("file-b.txt"), "b");
        try (Stream<Path> walk = Files.walk(dir)) {
            walk.filter(Files::isRegularFile).sorted().forEach(p ->
                    System.out.println("walk: " + dir.relativize(p)));
        }

        Path moved = dir.resolve("words-moved.txt");
        try {
            Files.move(words, moved, StandardCopyOption.ATOMIC_MOVE);
            System.out.println("atomic move ok, source exists=" + Files.exists(words)
                    + " target exists=" + Files.exists(moved));
        } catch (AtomicMoveNotSupportedException e) {
            System.out.println("atomic move not supported here: " + e.getMessage());
        }

        System.out.println("deleteIfExists=" + Files.deleteIfExists(nioFile));
        try (Stream<Path> walk = Files.walk(dir)) {
            walk.sorted(java.util.Comparator.reverseOrder())
                .forEach(p -> {
                    try { Files.deleteIfExists(p); } catch (IOException ignored) {}
                });
        }
        System.out.println("dir cleaned exists=" + Files.exists(dir));
    }
}
```

## Worked example 3: what it printed
<!-- bite: 285e6032-9ce7-4d51-83df-77aa03d5b090 -->

It printed `classic read: Hello` and `classic read: World` from the `FileWriter`/`BufferedReader` pair. NIO then read the same-shaped file three ways: `readAllLines=[ada, bola]`, `lines count=2` from the lazy `Files.lines` stream (closed by its try-with-resources), and both names `streamed:` through `Files.newBufferedReader`. The walk listed four regular files in sorted relative order — `names.txt`, `sub/file-a.txt`, `sub/file-b.txt`, `words.txt`. The move reported `atomic move ok, source exists=false target exists=true`: within one directory on one file system, `ATOMIC_MOVE` held here — that is the claim scoped to what ran, not a cross-device promise. `deleteIfExists=true` on the existing file, and the programme deleted its own temp tree (`dir cleaned exists=false`).

**Done when** you predicted the four walk lines, both move verdicts, and can say which read (`readAllLines` vs `lines`) is the streaming one that keeps memory flat on the $1.5$ GB CSV shape.

## Seeing the NIO file operations
<!-- bite: 4e72ad91-fde6-41aa-b8b4-cf36e16623d1 -->

The five operations as one flow: classic read-back, NIO read three ways, the four-file walk, the atomic move within the directory, and the cleanup delete. Measured from the run above.

![NIO file operations pictured from the lesson run: classic FileWriter and BufferedReader read Hello and World, Files writeString and readAllLines give ada and bola, the Files lines stream counts two, Files walk lists four files in sorted relative order, an atomic move within the same directory removes the source and leaves the target, and deleteIfExists reports true](images/java-nio-file-flow.svg)

## Networking
<!-- bite: d9f6352e-5499-4f67-84cb-2a71403dca47 -->

`java.net` for sockets (`Socket`, `ServerSocket`) and the modern `java.net.http.HttpClient` (Java 11+) for HTTP:

```java
HttpClient client = HttpClient.newHttpClient();
HttpResponse<String> resp = client.send(
        HttpRequest.newBuilder(URI.create(url)).GET().build(),
        HttpResponse.BodyHandlers.ofString());
```

In a Spring app you'd typically use `RestTemplate`/`WebClient` instead ([[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|API Design]]) — the payment sandbox fires callbacks with `RestTemplate`. Raw sockets matter mostly for low-level/latency-sensitive work, which is where the JVM-internals and concurrency material earns its keep. Worked example 4 runs both shapes — a raw `Socket`/`ServerSocket` exchange and an `HttpClient` request — against **loopback only** (`127.0.0.1`, ephemeral ports, $5$-second timeouts everywhere): nothing in this lesson touches an external network.

## Worked example 4: a loopback socket exchange and a loopback HTTP request
<!-- bite: 109052ec-5702-437a-b914-d9a159fd2f22 -->

**Step 4** — save as `LoopbackCheck.java` and run it. Two adaptations from the fragment above, stated plainly: the address is pinned to `127.0.0.1` with an OS-chosen ephemeral port (`new ServerSocket(0, ...)`), no URL is typed anywhere; and the HTTP half uses `HttpClient.newBuilder()` with a $5$-second connect timeout and a $5$-second request timeout against a raw loopback responder, instead of the fragment's unbounded `newHttpClient()` against an arbitrary `url`. The `send(...)` shape being taught is unchanged.

```java
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

public class LoopbackCheck {
    public static void main(String[] args) throws Exception {
        InetAddress loopback = InetAddress.getByName("127.0.0.1");
        System.out.println("loopback=" + loopback.getHostAddress()
                + " isLoopback=" + loopback.isLoopbackAddress());

        try (ServerSocket server = new ServerSocket(0, 1, loopback)) {
            server.setSoTimeout(5000);
            int port = server.getLocalPort();
            System.out.println("server bound on 127.0.0.1 ephemeral port, port>0=" + (port > 0));

            Thread client = new Thread(() -> {
                try (Socket s = new Socket(loopback, port)) {
                    s.setSoTimeout(5000);
                    BufferedWriter w = new BufferedWriter(
                            new OutputStreamWriter(s.getOutputStream(), StandardCharsets.UTF_8));
                    w.write("ping\n");
                    w.flush();
                    BufferedReader r = new BufferedReader(
                            new InputStreamReader(s.getInputStream(), StandardCharsets.UTF_8));
                    System.out.println("client received: " + r.readLine());
                } catch (IOException e) {
                    System.out.println("client error: " + e.getMessage());
                }
            });
            client.setDaemon(true);
            client.start();

            try (Socket accepted = server.accept()) {
                accepted.setSoTimeout(5000);
                BufferedReader r = new BufferedReader(
                        new InputStreamReader(accepted.getInputStream(), StandardCharsets.UTF_8));
                System.out.println("server received: " + r.readLine());
                BufferedWriter w = new BufferedWriter(
                        new OutputStreamWriter(accepted.getOutputStream(), StandardCharsets.UTF_8));
                w.write("pong\n");
                w.flush();
            }
            client.join(5000);
        }

        httpLoopback();
    }

    static void httpLoopback() throws Exception {
        InetAddress loopback = InetAddress.getByName("127.0.0.1");
        try (ServerSocket server = new ServerSocket(0, 1, loopback)) {
            server.setSoTimeout(5000);
            int port = server.getLocalPort();
            Thread responder = new Thread(() -> {
                try (Socket s = server.accept()) {
                    s.setSoTimeout(5000);
                    BufferedReader r = new BufferedReader(
                            new InputStreamReader(s.getInputStream(), StandardCharsets.UTF_8));
                    String line;
                    while ((line = r.readLine()) != null && !line.isEmpty()) {
                        // drain request headers on loopback only
                    }
                    String body = "hello";
                    String response = "HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n"
                            + "Content-Length: " + body.length() + "\r\nConnection: close\r\n\r\n" + body;
                    s.getOutputStream().write(response.getBytes(StandardCharsets.UTF_8));
                    s.getOutputStream().flush();
                } catch (IOException e) {
                    System.out.println("responder error: " + e.getMessage());
                }
            });
            responder.setDaemon(true);
            responder.start();

            HttpClient client = HttpClient.newBuilder()
                    .connectTimeout(Duration.ofSeconds(5))
                    .build();
            HttpRequest req = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/"))
                    .timeout(Duration.ofSeconds(5))
                    .GET().build();
            HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());
            System.out.println("http status=" + resp.statusCode() + " body=" + resp.body());
            responder.join(5000);
        }
    }
}
```

## Worked example 4: what it printed
<!-- bite: 6cd4ca45-6e4f-4973-8aa1-5bb14288b6e4 -->

It printed `loopback=127.0.0.1 isLoopback=true`, then `server bound on 127.0.0.1 ephemeral port, port>0=true` — the port is chosen by the OS at bind time, so no fixed port number is claimed (a learner's run will print `true` for the same check). The exchange printed `server received: ping` and `client received: pong` in that order. The HTTP half printed `http status=200 body=hello` from the loopback responder. Every blocking call was bounded: $5000$ ms socket timeouts, a $5000$ ms join on the client thread, $5$-second connect and request timeouts on the `HttpClient`.

**Done when** your run shows the same five verdicts (`isLoopback=true`, `port>0=true`, `ping`, `pong`, `200`/`hello`) and you can point at the three timeout settings that keep a stuck peer from hanging the programme forever.

## Annotations
<!-- bite: 73b82253-6b41-4e18-86a1-ecb477e310be -->

Metadata attached to code, readable at compile time or runtime. You *consume* them everywhere (`@Override`, `@FunctionalInterface`, Spring's `@Service`, JPA's `@Entity`); occasionally you *define* one:

```java
@Retention(RetentionPolicy.RUNTIME)   // available via reflection at runtime
@Target(ElementType.METHOD)
public @interface RateLimited { int perSecond() default 10; }
```

`@Retention` controls whether the annotation survives to runtime (`RUNTIME`) or is discarded (`SOURCE`/`CLASS`); `@Target` restricts where it can be applied. Frameworks read runtime-retained annotations via **reflection** to wire behavior — how Spring finds `@Service` beans and springdoc builds the OpenAPI spec ([[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|API Design]]). Reflection also underlies Lombok's compile-time processing and mocking libraries ([[languages/01-java/03-tooling/04-testing|Testing]]). Worked example 5 defines this annotation shape and reads `perSecond` back by reflection, run complete.

## Worked example 5: annotation reflection, SHA-256, and secure randomness
<!-- bite: 0526308e-85c5-4d15-a4bc-262628e2eb35 -->

**Step 5** — save as `CryptoAnnotationCheck.java` and run it. The hash is a known vector for the fixed input; the secure-random line asserts a length, never a value.

```java
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.util.HexFormat;

@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
@interface RateLimited { int perSecond() default 10; }

class Worker {
    @RateLimited(perSecond = 25)
    void send() { System.out.println("sending"); }
}

public class CryptoAnnotationCheck {
    public static void main(String[] args) throws Exception {
        String input = "idempotency-key-demo";
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        String hash = HexFormat.of().formatHex(md.digest(input.getBytes(StandardCharsets.UTF_8)));
        System.out.println("sha256=" + hash);

        SecureRandom random = new SecureRandom();
        byte[] token = new byte[16];
        random.nextBytes(token);
        System.out.println("secure token bytes=" + token.length);

        RateLimited ann = Worker.class.getDeclaredMethod("send")
                .getAnnotation(RateLimited.class);
        System.out.println("perSecond=" + ann.perSecond());
    }
}
```

## Worked example 5: what it printed
<!-- bite: c067ec91-3b2b-4c78-ba56-3338365d5114 -->

It printed `sha256=fef79418cb6c80ef96c3c51b960344428df0c68c573e9e12f8d468e6d6e3e222` for the fixed input `"idempotency-key-demo"` — a reproducible fingerprint, the idempotency-key shape the pipeline uses. `secure token bytes=16` measured the length of the `SecureRandom` draw; the bytes themselves are deliberately not printed as an expected value, because secure randomness that could be predicted from a lesson would not be secure. And reflection read the annotation back: `perSecond=25`, the value written on `Worker.send`, surviving to runtime under `@Retention(RUNTIME)` exactly as the Annotations bite described.

**Done when** your hash line matches the vector above for the same input string, your token line reads $16$ (with different bytes every run), and `perSecond` reads $25$ through reflection.

## Modules (JPMS)
<!-- bite: e43a94b5-9b86-4dcd-8769-dc852f1f7a1b -->

The Java Platform Module System (Java 9+) adds a layer above packages: a `module-info.java` declares what a module `exports` and what it `requires`, giving strong encapsulation across jar boundaries:

```java
module com.itc.pipeline {
    requires java.sql;
    exports com.itc.pipeline.api;   // only this package is visible to other modules
}
```

Most application code (including both projects) runs fine on the unnamed classpath without modules; JPMS matters most for large libraries and for building slim custom runtimes with `jlink`. **[reference — not used in either project]** This bite is a **fragment**: it is not compiled or run in this lesson (there is no module path in any programme above, and the projects run on the classpath), so the declaration is taught at the original's depth — what `requires`/`exports` promise — without a run claim. The applied module work, if it ever happens, belongs with tooling, not here.

## Cryptography
<!-- bite: c8b57386-6be9-4679-8cde-ce44ebe01b56 -->

`java.security` / `javax.crypto`: `MessageDigest` (hashing), `Cipher` (encryption), `SecureRandom` (cryptographically secure randomness), `KeyGenerator`. The pipeline uses two of these for real:

```java
MessageDigest md = MessageDigest.getInstance("SHA-256");
String hash = HexFormat.of().formatHex(md.digest(input.getBytes(StandardCharsets.UTF_8)));   // idempotency key
SecureRandom random = new SecureRandom();   // unpredictable IDs — never plain Random for anything security-adjacent
```

SHA-256 as an idempotency fingerprint is in [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation]]; `SecureRandom` for ID generation is there too. Both lines ran complete in Worked example 5 (default provider, standard library only). For actual encryption, prefer vetted higher-level libraries over hand-assembling `Cipher` — anything needing providers, keys or modes beyond the stdlib defaults is beyond this lesson's runs and stays a named pointer, not a claim: the deeper cryptography material lives in [[cybersecurity/05-cryptography/index|cybersecurity/cryptography]].

## Playing audio (`javax.sound.sampled`)
<!-- bite: 1abb383e-95cc-4721-a4e5-b2b886f86a8e -->

**Fragment — not run in this lesson.** The built-in sound API plays uncompressed audio (WAV/AIFF — **not** MP3, which needs an external library or a conversion to WAV). Three types cooperate: `AudioSystem` (the factory), `AudioInputStream` (the decoded stream), and `Clip` (an in-memory player you can `start`/`stop`/`close` and seek). Every step throws a checked exception, so the whole thing is a try-with-resources with several `catch` arms:

```java
try (AudioInputStream audio = AudioSystem.getAudioInputStream(new File("song.wav"))) {
    Clip clip = AudioSystem.getClip();
    clip.open(audio);
    clip.start();                                    // non-blocking — returns immediately
    clip.setMicrosecondPosition(0);                  // seek to start (a "reset")
    // ... keep the program alive while it plays (below), then clip.stop() / clip.close()
} catch (UnsupportedAudioFileException e) {           // wrong/compressed format
    System.out.println("Audio format not supported");
} catch (LineUnavailableException e) {                // the audio line is busy
    System.out.println("Audio line unavailable");
} catch (IOException e) {                             // catch-all safety net, listed last
    System.out.println("Error reading audio file");
}
```

## Playing audio (`javax.sound.sampled`): keeping it alive
<!-- bite: 4681b04e-a0e9-4970-8871-07b39f9198e0 -->

The catch order matters: **most-specific first, the broad `IOException` last** ([[languages/01-java/01-language/07-exceptions|Exceptions]]). One beginner gotcha: `clip.start()` returns immediately, so a program that starts a clip and then ends will cut the sound off — you must keep the main thread alive (a blocking `scanner.nextLine()`, a `Thread.sleep`, or a loop on `clip.isRunning()`). This is the whole **audio player** project: a menu loop reading `p`/`s`/`r`/`q` and calling `clip.start()` / `clip.stop()` / `setMicrosecondPosition(0)` / `clip.close()`. For a simple system beep with no file at all: `Toolkit.getDefaultToolkit().beep();`. None of this ran here: the authoring environment is headless and has no audio line or `song.wav`, so the shape above is taught as a labelled fragment at the original's depth, with the keep-alive rule preserved.

## Scheduling: `java.util.Timer` and `TimerTask`
<!-- bite: 07881b89-8375-411a-a267-9b6ad967c8e6 -->

`Timer` runs a `TimerTask` on a background thread — once after a delay, or repeatedly at a fixed rate. `TimerTask` is abstract with one method to fill in, `run()`, which is the textbook use for an **anonymous class** ([[languages/01-java/01-language/06-functional-programming|Functional Programming]]). The countdown shape below is the original beginner project (counting from $10$); the run-verified programme after it shortens the count to keep the experiment at about two seconds.

## Scheduling: `java.util.Timer` and `TimerTask`: the countdown, run
<!-- bite: c7310809-4545-41e6-bc12-755eeb9457e4 -->

**Step 6** — save as `TimerCheck.java` and run it. The only change from the project shape is the starting count ($2$ instead of $10$) and a bounded sleep in `main` so the programme ends by itself; the anonymous `TimerTask`, the array-boxed counter, and the mandatory `timer.cancel()` are unchanged.

```java
import java.util.Timer;
import java.util.TimerTask;

public class TimerCheck {
    public static void main(String[] args) throws Exception {
        Timer timer = new Timer();
        int[] count = {2};
        timer.scheduleAtFixedRate(new TimerTask() {
            @Override public void run() {
                System.out.println(count[0]);
                if (count[0]-- <= 0) {
                    System.out.println("Happy New Year!");
                    timer.cancel();
                }
            }
        }, 0, 1000);
        Thread.sleep(3500);
        System.out.println("timer programme ended");
    }
}
```

## Scheduling: `java.util.Timer` and `TimerTask`: what it printed
<!-- bite: ec82a6da-c86b-4e89-aee6-8175055b0cfb -->

It printed `2`, `1`, `0`, `Happy New Year!`, then `timer programme ended`. The boxed `int[]` is why the anonymous class can mutate the counter (it captures the array reference, not a reassigned local — the capture rule from Functional Programming). `scheduleAtFixedRate(task, delay, period)` fired at $0$ ms then every $1000$ ms; `schedule(task, delay)` would fire once. And `timer.cancel()` is mandatory or the JVM keeps ticking — here it is what lets the programme's own sleeping `main` finish cleanly.

## Capstone project: the alarm clock
<!-- bite: 531bbf15-a8aa-4243-a50a-7dd274306c25 -->

**Fragment — not run in this lesson.** The final beginner project ties several of these APIs together — `LocalTime`, threading, and audio. An `AlarmClock` **implements `Runnable`** so it can run on its own thread; its `run()` polls `LocalTime.now()` once a second until the alarm time, then plays a WAV `Clip`:

```java
class AlarmClock implements Runnable {
    private final LocalTime alarmTime;
    private final String filePath;
    AlarmClock(LocalTime alarmTime, String filePath) {
        this.alarmTime = alarmTime;
        this.filePath = filePath;
    }
    @Override public void run() {
        while (LocalTime.now().isBefore(alarmTime)) {
            LocalTime now = LocalTime.now();
            System.out.printf("\r%02d:%02d:%02d", now.getHour(), now.getMinute(), now.getSecond());
            try { Thread.sleep(1000); }                       // wait a second, then re-check
            catch (InterruptedException e) { System.out.println("Interrupted"); }
        }
        System.out.println("\nAlarm!");
        playSound(filePath);                                  // the Clip code from the audio section
    }
    private void playSound(String path) { /* AudioSystem/Clip try-with-resources */ }
}

// In main:
Thread alarmThread = new Thread(new AlarmClock(LocalTime.parse("08:00"), "alarm.wav"));
alarmThread.start();                                          // runs run() off the main thread
```

## Capstone project: the alarm clock: two details worth lifting out
<!-- bite: 3e7e57cf-f67d-449f-b9d8-212acb55ff44 -->

Two details worth lifting out: `printf("\r...")` uses a **carriage return** to redraw the clock in place instead of scrolling, and running the alarm on a separate `Thread` keeps the main thread free to read a "press enter to stop" line — the same `start()`-not-`run()` rule from [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]]. The poll loop's pieces (`LocalTime.now()`, `isBefore`, `getHour()`/`getMinute()`/`getSecond()`, the `%02d` formatting) all ran in Worked example 1; what did not run is the assembly — `playSound` is a stub in the original and the audio line needs hardware this environment does not have — so the capstone stays a labelled fragment, honestly.

## The Java in this lesson
<!-- bite: f93fdc96-27ff-4946-ab77-a8a2c9a70b58 -->

1. **Time**: immutable `java.time` values — `LocalDate.parse("2026-07-30")`, `plusDays(7)` leaving the original at `2026-07-30`, formatting `07:26:41`, `Duration` (`PT2H`) against `Period` (`P7D`), and the JDBC bridge `Timestamp.valueOf(dt).toLocalDateTime()` round-tripping equal.
2. **Regex**: compile once (`DUP_ID`), extract with `group(1)` (`SUB42`); `split(",")` measured torn quoted fields (count $4$ from $3$ logical fields); backtracking growth behind a $3000$ ms timeout guard — and the textbook `(a+)+$` shape fast-failing at $0$ ms in this JDK, measured, not assumed.
3. **Files**: classic `FileWriter`/`BufferedReader` read `Hello`/`World` back; NIO `readAllLines` gave `[ada, bola]`, `Files.lines` counted $2$ as a lazy stream, `Files.walk` listed $4$ files sorted, `ATOMIC_MOVE` within the directory left source gone and target present, `deleteIfExists=true`.

## The Java in this lesson: continued
<!-- bite: 3645d8a9-6ff5-415f-aa85-09741ef814ad -->

4. **Networking (loopback only)**: `ServerSocket(0, 1, 127.0.0.1)` bound an ephemeral port (`port>0=true`); a `Socket` pair exchanged `ping`/`pong` under $5000$ ms timeouts; `HttpClient` with $5$-second connect/request timeouts returned `200` with body `hello` from a loopback responder. No external network was touched.
5. **Annotations**: `@Retention(RUNTIME)` + `@Target(METHOD)` defined `RateLimited`; reflection read `perSecond=25` back at runtime — the mechanism frameworks use to wire behaviour.
6. **Cryptography (run where stdlib suffices)**: `MessageDigest` SHA-256 produced the fixed vector `fef79418…e222` for `"idempotency-key-demo"` (idempotency fingerprint); `SecureRandom` drew $16$ bytes (`secure token bytes=16`). `Cipher`/`KeyGenerator` beyond defaults: labelled pointer only.
## The Java in this lesson: modules, scheduling and fragments
<!-- bite: 8602540c-e19d-4cc7-8279-eda4116f3ae9 -->

7. **Modules**: `requires`/`exports` taught as a labelled `[reference]` fragment — not compiled or run here; both projects run on the unnamed classpath.
8. **Scheduling and fragments**: `Timer` + anonymous `TimerTask` ran a shortened countdown (`2`, `1`, `0`, `Happy New Year!`) with the array-boxed counter and mandatory `cancel()`; audio playback and the alarm-clock assembly remain labelled fragments (headless environment, stubbed `playSound`), nothing claimed beyond the poll-loop pieces that ran in Worked example 1.

## Common pitfalls and traps
<!-- bite: 1001f164-1e2a-4696-a90f-ea09cd1028b4 -->

1. **Zoneless values for zoned instants.** `LocalDateTime` carries no zone; storing an absolute instant in one loses where it sat on the timeline. Cross-zone instants want `Instant`/`ZonedDateTime`, and the JDBC bridge (`Timestamp.valueOf`) is only sound when app and DB share a timezone.
2. **`split(",")` on quoted CSV.** It tears quoted fields at their inner commas — measured count $4$ against $3$ logical fields. Quote-aware parsing, not a cleverer delimiter.
3. **Unbounded regex on untrusted text.** Ambiguous patterns can backtrack for a very long time on failing input. Bound experiments (and services) with a timeout guard, as Worked example 2 does — and test the shape on *this* JDK, since `(a+)+$` fast-failed here at $0$ ms while a repeated-choice chain grew.
4. **Loading the whole file to read lines.** `readAllLines` materialises everything; the streaming forms (`Files.lines`, `BufferedReader.lines()`) keep memory flat — the $1.5$ GB CSV shape depends on it.

## Common pitfalls and traps: continued
<!-- bite: c7eae556-4c21-44f2-8e08-65d481d56bd5 -->

5. **Networking without bounds.** A socket or HTTP call with no timeout can hang a programme forever on a stuck peer. This lesson binds loopback only, ephemeral ports, and $5$-second timeouts on every blocking call; production code needs the same discipline plus real addressing care.
6. **Expecting `ATOMIC_MOVE` to be universal.** It held within one temp directory on one file system in the run. Across file systems it is not supported (`AtomicMoveNotSupportedException`) — handle that path, and do not promise atomicity you have not scoped.
7. **Plain `Random` for security-adjacent values.** IDs and tokens that must be unpredictable come from `SecureRandom`; `Random` is for simulations and games.
8. **Starting a `Clip` and letting `main` exit.** `clip.start()` is non-blocking; the programme must stay alive while it plays. (Fragment territory — stated, not run, in this lesson.)
9. **Forgetting `timer.cancel()`.** An uncancelled `Timer` keeps its thread ticking and the JVM alive; cancel it, as the countdown run does.

## Check your understanding
<!-- bite: 80907ecd-174c-4ad7-8a31-f896d6dcb445 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d0ae7178" -->
   A value must keep denoting the same moment when read in another timezone. Which type carries that, where `LocalDateTime` does not?

   - [ ] `LocalDate`
   - [x] `Instant` (or `ZonedDateTime`)
   - [ ] `Period`

   <details><summary>Answer</summary>

   `Instant` — a point on the UTC timeline — or its zoned rendering `ZonedDateTime`. `LocalDateTime` is date plus time with **no** zone: the same wall-clock reading in two zones is two different moments, and nothing in the value records which. Worked example 1 printed the same moment as `zoned=2026-07-30T07:26:41Z[Africa/Accra]` and `instant=2026-07-30T07:26:41Z`.

   </details>

2. <!-- q: exact id="7e7879b9" answer="4" -->
   `"a,\"b,c\",d".split(",")` — three logical CSV fields, one quoted. Type the naive split count measured in Worked example 2.

   <details><summary>Answer</summary>

   $4$. One step at a time: the flat split cuts at every comma — after `a`, after `"b`, after `c"` — giving parts `[a]`, `["b]`, `[c"]`, `[d]`; that is $\mathbf{4}$ pieces from $3$ logical fields. The run printed `naive split count=4`.

   </details>

3. <!-- q: gap id="cb286c5a" answers="lines" -->
   For a huge CSV, the NIO read that keeps memory flat is the lazy stream `Files.___`, not `readAllLines`.

   <details><summary>Answer</summary>

   Lines. `Files.lines(path)` returns a lazy `Stream<String>` consumed line by line (and closed with try-with-resources); `readAllLines` materialises the whole file as a list. Worked example 3 counted $2$ through the stream and streamed both names through `newBufferedReader` the same way — the pipeline's $1.5$ GB read relies on exactly this flat-memory shape.

   </details>

4. <!-- q: mcq id="02566c5b" -->
   In Worked example 4 the `ServerSocket` is constructed with port $0$. What does that buy?

   - [x] The OS assigns a free ephemeral port
   - [ ] Port $0$ on the network, reachable by anyone
   - [ ] No port at all — loopback needs none

   <details><summary>Answer</summary>

   An OS-assigned ephemeral port. The run verified `port>0=true` via `getLocalPort()` without claiming any fixed number — the learner's port will differ, which is the point: no collisions, no privileged-port issues, and no published listening address beyond `127.0.0.1`.

   </details>

5. <!-- q: open id="3b76b390" -->
   Why did the lesson run the catastrophic-backtracking experiment behind an executor timeout instead of just timing bigger inputs directly?

   <details><summary>Answer</summary>

   Model answer: because the experiment's whole point is that some inputs may not finish — an unguarded `matches()` call on a runaway pattern hangs the programme (and possibly the machine's patience) with no way to stop it from the same thread. Submitting to an executor and waiting at most $3000$ ms converts "hangs forever" into a measured verdict — finished in $X$ ms, or stopped waiting — while the daemon thread lets the JVM exit after a timeout. The guard is also the production moral: patterns over untrusted text need a bound, not optimism.

   </details>

6. <!-- q: exact id="fc95a6ee" answer="16" -->
   `SecureRandom.nextBytes` fills a `new byte[16]` in Worked example 5. Type the byte count the run printed.

   <details><summary>Answer</summary>

   $16$. One step at a time: the array is allocated with length $16$; `nextBytes` fills all $16$ slots with secure random bytes; the programme prints `token.length`, which is $\mathbf{16}$ — every run, with different bytes each time. Only the length is assertable; the values must never be predictable.

   </details>

## Check your understanding: worked problems
<!-- bite: a3e312e9-2b7d-40f8-ae39-3f5c522f3437 -->

1. <!-- q: exact id="22ea344a" answer="7" -->
   From `2026-07-30`, `plusDays(7)` lands on `2026-08-06` (Worked example 1). Type the day-of-month of the result.

   <details><summary>Answer</summary>

   $6$. One step at a time: July has $31$ days; $30 + 7 = 37$; $37 - 31 = 6$, rolling into August — `2026-08-06`, day-of-month $\mathbf{6}$. (The original prints on its own line as `start=2026-07-30`, unchanged: immutability returned a new value.)

   </details>

2. <!-- q: mcq id="16c54263" -->
   The timeout-guarded chain pattern in Worked example 2 is run at $n = 26$ and $n = 30$ (`"a"` repeated, no `b`). What did the run show?

   - [ ] Both finished instantly — backtracking never grows in Java
   - [x] Both finished `matched=false`, slower at $30$ ($208$ ms) than at $26$ ($80$ ms) on that machine
   - [ ] Both timed out at $3000$ ms

   <details><summary>Answer</summary>

   Growth, finished. The authoring run printed `n=26 … in 80 ms` and `n=30 … in 208 ms`, both `matched=false` because the trailing `b` never arrives — each extra `a` multiplies the split combinations the engine retries. Milliseconds are machine-specific; the growth shape and the need for the guard are the transferable claims.

   </details>

3. <!-- q: exact id="d9bfed27" answer="2" -->
   `Files.lines` over the two-name file in Worked example 3 is terminated with `count()`. Type the count.

   <details><summary>Answer</summary>

   $2$. One step at a time: the stream yields `ada`, then `bola`, then ends; the terminal `count()` tallies both pulls — $\mathbf{2}$, `lines count=2` as printed, with the stream closed by its try-with-resources afterwards.

   </details>

4. <!-- q: open id="56cd90c2" -->
   A reviewer says the loopback HTTP half proves `HttpClient` works against "the API at `url`". What exactly did Worked example 4 prove, and what did it deliberately not touch?

   <details><summary>Answer</summary>

   Model answer: it proved the `HttpClient` send shape — builder, request, `BodyHandlers.ofString()`, status and body handling — against a responder the programme itself controls on `127.0.0.1` at an ephemeral port, with $5$-second connect and request timeouts. It deliberately did not touch any external network, any real API, or any credential: the fragment's arbitrary `url` against `newHttpClient()` stays a fragment, and real HTTP work against services belongs to the web/API material, run there against systems built for it.

   </details>

## Practice — independent task
<!-- bite: 2ec04334-059c-4f90-b5b5-20bafbe4d164 -->

In your own scratch folder:

1. Write `TimeUseCheck.java`: pick a zoned instant, print its `Instant`, a formatted `HH:mm:ss`, `plusDays` immutability (original unchanged), and a `Timestamp.valueOf(...).toLocalDateTime()` round-trip verdict — your own literals throughout.
2. Write `CsvTrapCheck.java`: a quoted-CSV-shaped line of your own, naive `split(",")` printed piece by piece, then your own minimal quote-aware field reader for the same line (state-tracking loop) — show the counts differ and say why.
## Practice — independent task: continued
<!-- bite: dddb658d-639f-47b3-8958-82b839fba4fc -->

3. Write `LoopbackPingCheck.java`: independent variant of Worked example 4's socket half — your own two loopback messages, ephemeral port, $5000$ ms timeouts, both lines printed in order; never a typed hostname.
4. Write `HashCheck.java`: SHA-256 of a string of your choosing printed as hex, run twice to show it is identical, plus a `SecureRandom` draw whose length you print — say in a comment which line must never be predictable and why.

**Done when** each programme compiles under `-Xlint:all` and runs to your predicted lines (or your corrected comment records the difference), the temp files clean up after themselves, your socket programme never leaves `127.0.0.1`, and the two hashes match while the two random draws differ in everything except length.

## Tradeoffs, limits and extensions
<!-- bite: ee8eb82a-0641-4e59-8f4b-ba2d435d4bce -->

`java.time` trades the legacy API's mutability for immutable values that return new instances — allocation instead of aliasing surprises. Regex trades a declarative pattern for an engine whose worst case depends on pattern shape, input, and JDK; this lesson measured one shape growing and the textbook nested shape fast-failing, and the transferable defence is timeout guards plus run-don't-assume on the JDK you ship. NIO trades `java.io`'s familiarity for `Path` ergonomics and lazy streams, with atomicity scoped to a single file system as run. The socket and HTTP halves trade the fragment's convenience (`newHttpClient()`, typed URLs) for loopback bounds and timeouts — the production shapes differ in addressing, not in the send mechanism. Modules remain **[reference]**-only here: strongest for libraries and `jlink` runtimes, absent from both projects' classpath runs. Audio and the alarm assembly are hardware fragments; scheduling beyond `Timer` (executors, `@Scheduled`) belongs to section 02 and the Spring material. Crypto beyond `MessageDigest`/`SecureRandom` defaults — `Cipher` modes, key management, vetted libraries — is a named pointer to the cryptography material, deliberately not hand-assembled here.

## Before moving on
<!-- bite: cc601455-139e-4b2e-8ae2-cfc8fb455f6b -->

The toolbox is now surveyed and the runnable drawers are run: times that cannot mutate under you, patterns compiled once and guarded when they backtrack, files streamed instead of loaded, loopback sockets and HTTP under timeouts, annotations read by reflection, hashes reproducible and randomness secure. **Section 01 is now complete in converted form** — [[languages/01-java/01-language/02-fundamentals|lesson 02]]–[[languages/01-java/01-language/09-core-apis|lesson 09]] all meet the course standard, with every complete programme compiled and run and the project-grounded versus `[reference]` labelling preserved per lesson. Two honest framings remain. First, section 01 has no threaded project by design: the real project spine for Java is still section 06 (Applied Systems), where the JDBC, messaging and batch code behind this section's fragments runs as built systems — nothing here substitutes for it. Second, the mastery layer already partly exists and is named rather than duplicated: [[languages/01-java/interview/index|Java interview prep]] holds the interview bank for this subject (language and collections first), and section 01's quizzes and practice are the on-ramp to it, not a replacement.

**Next:** [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|01 — JVM Internals]] (section 02 — JVM & Concurrency). How this code actually runs — class loading, bytecode, the JIT, memory areas and garbage collection — the layer beneath every API in this section.

## Related
<!-- bite: 3e8ea84c-1135-43f2-bc0f-c73ea215106f -->
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — streaming IO and the CSV/regex parsing in anger
- [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]] — `MessageDigest` and `SecureRandom` applied
- [[cybersecurity/05-cryptography/index|Cryptography (cybersecurity)]] — the crypto primitives in depth

## About this lesson
<!-- bite: 0eed3f36-a797-4f48-952a-73b78567aefa -->

- **Source:** the date/time↔JDBC bridging and the quoted-CSV regex/parsing are real project code; the rest (NIO, networking, modules, annotations, cryptography beyond SHA-256) is **[reference]** — roadmap.sh Java nodes the projects didn't exercise, covered here as an orientation map rather than deep dives, with pointers to where the applied versions live. The beginner hangman word-list, audio-player menu, countdown timer and alarm-clock project shapes are preserved at the originals' depth. No threaded project is claimed for section 01; the subject's project spine remains section 06, and the mastery layer already partly exists as [[languages/01-java/interview/index|Java interview prep]] — named here, not duplicated.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each compiled warning-free with `javac -Xlint:all -d out <file>.java` and run as `java -cp out <Class>` — `TimeCheck` (validation printed; `start` unchanged after `plusDays(7)`; `formatted=07:26:41`; `PT2H`/`P7D`; JDBC round-trip equal; zoned/instant pair), `RegexCheck` (extracted `SUB42`; naive split count $4$ with torn quoted parts; timeout-guarded chain timings $29/31/80/208$ ms at $n = 18/22/26/30$, all `matched=false`), `IoNioCheck` (classic `Hello`/`World`; `readAllLines=[ada, bola]`; `lines count=2`; walk of $4$ sorted relative paths; atomic move source-gone/target-present within the temp directory; `deleteIfExists=true`; temp tree cleaned), `LoopbackCheck` (`127.0.0.1` loopback true; ephemeral port `port>0=true`; socket exchange `ping`/`pong`; HTTP `200` body `hello` — loopback only, $5$-second bounds throughout, no external network), `CryptoAnnotationCheck` (SHA-256 vector `fef79418…e222` for the fixed input; secure token length $16$; reflection `perSecond=25`), and `TimerCheck` (shortened countdown `2`, `1`, `0`, `Happy New Year!`). Separate bounded scratch benches measured the textbook `(a+)+$` shape at $0$ ms for $n = 10$–$28$ under this JDK — quoted in Regex backtracking as the correction it is: that shape did not explode here, while the repeated-choice chain measurably grew. Fragments, labelled in place and **not** run: the JDBC `stmt`/`resultSet` lines (conversion run without a database), the module declaration (classpath projects, no module path), the audio `Clip` programme and the alarm-clock assembly (`playSound` stub as in the original; headless environment, no audio line), and the original-notes' unbounded `HttpClient.newHttpClient()` against a typed URL — replaced in the run by the stated loopback adaptation. The countdown's starting count was shortened from $10$ to $2$ for the run, stated in place; nothing else in the shape changed. Section 01 conversion is complete with this lesson ([[languages/01-java/01-language/02-fundamentals|lesson 02]]–[[languages/01-java/01-language/09-core-apis|lesson 09]]); the conversion status counts in the subject view are updated by the coordinator at merge, and sections 02–06 follow in later work.
- **Level:** Intermediate–Advanced (orientation breadth). **Covers:** `java.time` types, formatting, durations and the JDBC bridge; regex compile-once extraction, the quoted-CSV split trap, and timeout-guarded backtracking with the fast-failing textbook shape corrected by measurement; classic IO and NIO.2 files including walk and scoped atomic move; loopback sockets and `HttpClient` under timeouts; runtime annotations by reflection; JPMS as labelled reference; `MessageDigest`/`SecureRandom` run with deeper crypto as a named pointer; audio and alarm-clock fragments at original depth; and `Timer`/`TimerTask` scheduling run in shortened form.
