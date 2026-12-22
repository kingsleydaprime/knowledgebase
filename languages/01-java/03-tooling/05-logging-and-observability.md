---
id: c9b6b4f5-a611-44dd-b944-840e642a4250
---

# Logging & Observability

**Logging is a programme writing a searchable, severity-tagged record of what it did — through a facade API whose backend is chosen at deploy time — so a failure months later can be reconstructed from evidence instead of guesswork.**

## Before you start
<!-- bite: 335b58d8-7cd9-4d12-a91c-1338e25dd549 -->

You need [[languages/01-java/03-tooling/03-lombok-and-builders|03 — Lombok & Builders]] for the `@Slf4j` field that was generated and verified there, [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for exceptions and stack traces, and these jar facts stated once: `java.util.logging` needs nothing, and `slf4j-api-2.0.17` plus Logback `1.5.32` jars were found in the local Gradle cache, so both logging stacks below run for real; Log4j2 and Micrometer have no core jars here and stay labelled fragments.

After this lesson you will be able to:

1. Log through `java.util.logging` with handlers, formatters and per-logger levels, and predict which lines a level filter suppresses.
2. Log through the SLF4J facade on Logback — braced placeholders, whole throwables, guarded calls — and read an MDC correlation id in and out of the output pattern.
3. Explain why the facade/implementation split makes a backend a dependency swap, and where Log4j2 fits.
4. Compute batch and lifetime throughput, recognise the lifetime-rate averaging artifact, and say what the log-table `payload` column buys.

Study route: the facade idea, Worked example 1 (`java.util.logging`, run), Worked example 2 (SLF4J/Logback with MDC, run), the log-table pattern, then metrics with Worked example 3 (rates, run) and Micrometer as a fragment.

## What logging is
<!-- bite: 191dfef8-b5c8-4d68-975f-db2fba608227 -->

The last lesson ended with checks that print `PASS` lines to a console a human is watching. Production has no human watching: a pipeline runs for months, fails at 3 a.m. on one bad row, and the only witness is whatever it wrote down. Logging is that witness made systematic — severity-tagged, timestamped, filterable records, written through an API that lets the deployment choose where they go. The console prints above were rehearsals; this lesson is the real instrument.

## Think of it like this
<!-- bite: e5786fec-9f51-46b3-b518-ac096369e091 -->

Think of a pilot's logbook. Every flight gets entries — departure, altitude, weather, anything untoward — written in a standard form, tagged with the flight number, because months later an investigator who was never in the cockpit must reconstruct exactly what happened from the book alone. Two habits make the book trustworthy: routine entries are cheap to write (fields left blank when nothing unusual), and an incident entry records the whole story, not just "problem occurred". A log line is a logbook entry; the correlation id is the flight number tying one operation's entries together across systems.

**Where the analogy stops working.** The pilot writes after landing, at leisure; a programme logs mid-flight, millions of times, under load — so logging must be lazy when the level is off (the `{}` placeholder buys this) and must never cost more than the work it describes. And the book is one book: output goes to files, consoles and aggregators by configuration, which is the entire point of the facade below.

## Where we stopped
<!-- bite: 379c7a3b-12a3-46f0-b8a1-37a42d92c59c -->

This file is condensed from `record-id-generator-java/learning/09-logging-and-observability.md` — the original also includes a full log-reading walkthrough of a real pipeline run, worth reading directly for how to diagnose HikariCP pool stats and RabbitMQ management UI numbers in practice. Project-grounded on the SIWES side: the SLF4J usage, the log-table pattern and the throughput metrics are the record-id pipeline's own shapes, preserved exactly. Run status, stated once: Worked examples 1–3 ran on this machine — `java.util.logging` in plain `javac`, SLF4J/Logback against the cached jars named in About, and the metrics arithmetic in plain `javac`. Log4j2 and Micrometer spellings are labelled fragments (no core jars in the local caches). There is no project tree here; the programmes are scratch shapes under the pipeline's patterns.

## Terms used in logging
<!-- bite: 62212f10-7096-43fb-88a3-115d1af3d9ee -->

1. **Facade**: The API surface code logs against — SLF4J here. One interface, many implementations; your code compiles against the facade only.
2. **Implementation (backend)**: The library that actually writes lines — Logback in Worked example 2, Log4j2 in the landscape table. Chosen by a dependency, swapped without touching call sites.
3. **Level**: A severity threshold — `TRACE → DEBUG → INFO → WARN → ERROR` in SLF4J (`FINEST`…`SEVERE` in `java.util.logging`) — where logging at or above the configured level is emitted and below it is skipped.

## Terms used in logging: continued
<!-- bite: 7ef8821a-24a3-4f79-9c2d-25ff2d0c59ff -->

4. **Handler / appender**: Where lines go — console in both worked examples. JUL calls it a handler, Logback an appender: same job, two vocabularies.
5. **Formatter / pattern**: How a record becomes a line. A formatter in JUL, a `%level %logger [%X{…}] - %msg` pattern in Logback — the brackets in Worked example 2's output are the pattern at work.
6. **MDC (Mapped Diagnostic Context)**: A per-thread map of diagnostic values — here the `correlationId` — that the pattern emits on every line from that thread, so one logical operation can be traced across services.
7. **Log table**: Processing errors stored in the database alongside the data they belong to, `payload` column included — its own bite below, distinct from application logs to files or stdout.

**Done when** each term can be pointed at in the runs: facade is the `LoggerFactory` line, level is the suppressed DEBUG, MDC is `[req-42]` becoming `[]`.

## SLF4J + Logback
<!-- bite: b26616a6-a44f-4efc-a2dd-a12f514ea2f2 -->

Never use `System.out.println` for anything beyond throwaway debugging. SLF4J is the logging **interface**; Logback is the default **implementation**, configured via `logback.xml`:

```java
private static final Logger log = LoggerFactory.getLogger(FileProducer.class);
// or, via Lombok — see 03-lombok-and-builders.md
@Slf4j

log.info("Producer started: {}", filePath);   // {} placeholders — avoids string concat when the level is disabled
log.error("Save failed", exception);           // pass the Throwable directly — preserves the full stack trace
```

Levels, low to high severity: `TRACE → DEBUG → INFO → WARN → ERROR`.

## SLF4J + Logback: facade versus implementation
<!-- bite: f54e2748-57ad-4f72-bf10-08a6e0b6c808 -->

The single most important idea in Java logging: **SLF4J is a facade, not a logger.** Your code (and every library you depend on) compiles against the SLF4J API only; the actual logging backend is chosen at deploy time by which implementation is on the classpath. That decoupling is why a library can log without forcing its logging framework on you, and why you can swap backends without touching code.

## SLF4J + Logback: facade versus implementation: the backends
<!-- bite: b4b2f993-ec12-47e6-8010-680e9da3b54c -->

| | Role | Notes |
|---|---|---|
| **SLF4J** | facade / API | what you write `log.info(...)` against |
| **Logback** | implementation | SLF4J's native backend, the common default; `logback.xml` config |
| **Log4j2** | implementation | high-throughput async logging (a lock-free ring buffer via the LMAX Disruptor); often chosen for performance-sensitive apps. Its predecessor Log4j 1.x is EOL — and Log4j2's *Log4Shell* (CVE-2021-44228) is the reason every Java shop now tracks logging-dependency versions closely |
| **tinylog** | implementation | a lightweight, minimal-dependency logger for small apps where Logback/Log4j2 are overkill |

Because everything targets the SLF4J facade, moving from Logback to Log4j2 (say, for async throughput) is a dependency swap, not a code change — the `log.info(...)` calls are identical.

The Log4j2 row is a labelled fragment here: only `log4j-api-2.25.4` (and its SLF4J bridge) exists in the local caches, with no `log4j-core` jar, so no Log4j2 line was run. Logback below is the measured implementation, and `tinylog` remains landscape only.

## Worked example 1: `java.util.logging`, run for real
<!-- bite: d809d65e-88e6-45d3-aa84-9a1c219abde7 -->

**Step 1** — save as `JulCheck.java` and run it under plain `javac`. The built-in stack: a named logger hierarchy (`pipeline`, `pipeline.db`), a console handler with a level-plus-message formatter, and a child logger raised to `WARNING`. Predict which of the child's two lines reaches the console before running.

```java
import java.util.logging.ConsoleHandler;
import java.util.logging.Formatter;
import java.util.logging.Level;
import java.util.logging.LogRecord;
import java.util.logging.Logger;

public class JulCheck {
    public static void main(String[] args) {
        Logger pipeline = Logger.getLogger("pipeline");
        pipeline.setUseParentHandlers(false);
        ConsoleHandler handler = new ConsoleHandler();
        handler.setLevel(Level.ALL);
        handler.setFormatter(new Formatter() {
            public String format(LogRecord record) {
                return record.getLevel().getName() + " " + record.getLoggerName()
                        + ": " + formatMessage(record) + "\n";
            }
        });
        pipeline.addHandler(handler);
        pipeline.setLevel(Level.ALL);

        pipeline.info("Producer started: records.csv");
        pipeline.warning("batch retry 1 of 3");
        pipeline.severe("Save failed");

        Logger database = Logger.getLogger("pipeline.db");
        database.setLevel(Level.WARNING);
        database.info("this info line is below the child logger level");
        database.warning("this warning line reaches the inherited handler");
        System.out.println("pipeline level=" + pipeline.getLevel()
                + " child level=" + database.getLevel()
                + " child info loggable=" + database.isLoggable(Level.INFO));
    }
}
```

## Worked example 1: what it printed
<!-- bite: a5281fc5-70ed-4b51-b83f-941657875a93 -->

It printed five lines — the parent logger's three, the child's surviving WARNING, and the summary:

```text
INFO pipeline: Producer started: records.csv
WARNING pipeline: batch retry 1 of 3
SEVERE pipeline: Save failed
WARNING pipeline.db: this warning line reaches the inherited handler
pipeline level=ALL child level=WARNING child info loggable=false
```

Read the absence as carefully as the presence: the child's `INFO` line never reached the handler, because the child logger's own `WARNING` level filtered it before inheritance mattered — while its `WARNING` line rode the parent's handler to the console. `child info loggable=false` is that filter asked directly. The formatter's shape is deliberate: level, logger name, message, nothing else — a pattern you chose, at the cost of writing it; Worked example 2 gets the same control from a configuration file instead of code.

**Done when** your run shows the same five lines with the child's INFO line absent, and you can say which level — handler's, parent's or child's — did the filtering.

## Worked example 2: SLF4J on Logback, with MDC, run for real
<!-- bite: 58ee3b43-77df-4f1e-a93c-1dcb04b24aa9 -->

**Step 2** — two files. Save the configuration as `logback.xml` (a labelled fragment: configuration text, shown exactly as used) and the programme as `Slf4jCheck.java`, compile against `slf4j-api-2.0.17.jar`, put `logback.xml` on the run classpath, and run with the Logback `1.5.32` jars named in About. The pattern carries `%X{correlationId}` — watch what `[req-42]` becomes after the MDC clear, and which of the five log calls prints nothing.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <appender name="CONSOLE" class="ch.qos.logback.core.ConsoleAppender">
        <encoder>
            <pattern>%level %logger{36} [%X{correlationId}] - %msg%n</pattern>
        </encoder>
    </appender>
    <root level="INFO">
        <appender-ref ref="CONSOLE"/>
    </root>
</configuration>
```

```java
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;

public class Slf4jCheck {
    private static final Logger log = LoggerFactory.getLogger(Slf4jCheck.class);

    public static void main(String[] args) {
        MDC.put("correlationId", "req-42");
        log.info("Producer started: {}", "records.csv");
        log.debug("debug detail below the configured INFO level");
        log.error("Save failed", new IllegalStateException("disk full"));
        if (log.isInfoEnabled()) {
            log.info("guarded line runs because INFO is enabled");
        }
        MDC.remove("correlationId");
        log.info("after MDC clear");
    }
}
```

```bash
javac -Xlint:all -cp slf4j-api-2.0.17.jar -d out Slf4jCheck.java
cp logback.xml out/
java -cp out:slf4j-api-2.0.17.jar:logback-classic-1.5.32.jar:logback-core-1.5.32.jar Slf4jCheck
```

## Worked example 2: what it printed
<!-- bite: 16a5feaf-89a0-4ac7-addb-7422674b1dda -->

It printed:

```text
INFO Slf4jCheck [req-42] - Producer started: records.csv
ERROR Slf4jCheck [req-42] - Save failed
java.lang.IllegalStateException: disk full
	at Slf4jCheck.main(Slf4jCheck.java:12)
INFO Slf4jCheck [req-42] - guarded line runs because INFO is enabled
INFO Slf4jCheck [] - after MDC clear
```

## Worked example 2: what it printed: four claims measured
<!-- bite: c9e300f6-756e-4ff1-b10c-2e2aaf2b48c8 -->

Four claims measured. The `{}` placeholder was filled (`records.csv`) by the framework, with no string built by the caller — and when a level is below threshold the message is never formatted at all, which is the cheap-disabled-call the fragment bite promises. The `DEBUG` call printed nothing: root level `INFO` in `logback.xml` filtered it, the facade-level twin of Worked example 1's child filter. The throwable was passed whole, so the full stack trace followed the ERROR line — `log.error("Save failed", exception)`, never a flattened message. And MDC did its one job visibly: `[req-42]` on every line between `put` and `remove`, `[]` after — one logical operation (this run, standing in for `req-42`) traceable across every line it touched, and cleanly unstamped once cleared.

**Done when** your run shows `[req-42]` on the INFO, ERROR and guarded lines, no DEBUG line, the stack trace under the ERROR, and `[]` on the final line.

## Seeing the pipeline pictured
<!-- bite: b52c72d1-af06-4e44-86d5-45d3c7aa2dc5 -->

Facade, backend, MDC flow and the second API in one picture. The SLF4J/Logback/MDC boxes and the `java.util.logging` box are **measured** from Worked examples 1–2; the metrics box is measured from Worked example 3 next; Log4j2 appears only as the swap the facade allows, a labelled fragment.

![Logging pipeline and MDC flow traced from the lesson runs: application code logs against the SLF4J facade with braced placeholders and whole throwables, Logback as the chosen backend applies the configured INFO threshold and a pattern carrying the MDC correlation id, the id req-42 rides the info and error lines and the brackets go empty after the clear while DEBUG is suppressed, java util logging ran the same levels through its own handler and formatter with a child WARNING suppressing its INFO, and the metrics run kept batch rate flat at 1000 while lifetime rate fell toward it](images/java-logging-pipeline.svg)

## The log-table pattern
<!-- bite: c14f9dbe-a095-4720-95c9-b8873420aa7e -->

A **log table** stores processing errors in the database, alongside the data they belong to — distinct from application logs going to files/stdout, and worth applying to essentially any project that processes data (ETL pipelines, API servers, background jobs, file imports):

## The log-table pattern: the schema
<!-- bite: 9a12d6ca-29c4-447c-ba77-073b156a689b -->

```sql
CREATE TABLE logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    level VARCHAR(10),
    source VARCHAR(100),         -- which class/service
    message TEXT,
    stack_trace TEXT,
    payload TEXT,                -- the raw input that failed — what makes replay possible
    correlation_id VARCHAR(100), -- trace one logical operation across services
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

The `payload` column is the part that's easy to skip and expensive to have skipped — without the exact input that failed, debugging a production data-quality issue means trying to reconstruct what the bad row looked like from a stack trace alone.

The DDL above is a labelled fragment — no database ran in this lesson — kept at the original's depth because the pattern is schema, not syntax: `correlation_id` is Worked example 2's MDC value persisted, and `payload` is the column whose absence the original warns is expensive, the failed row itself so the failure can be replayed instead of reconstructed.

## Metrics worth tracking on any data pipeline
<!-- bite: 1ccd6098-fd7f-4e48-9300-4d381894b106 -->

**Throughput** — messages/rows per second, both per-batch and lifetime:

```java
double batchRate    = (batchSize - skipped) / (batchMs / 1000.0);
double lifetimeRate = totalProcessed / (elapsedMs / 1000.0);
```

**Gotcha — the lifetime rate is a measurement artifact, not a real slowdown indicator on its own.** `totalProcessed / elapsed` is a cumulative average from process start; early on it looks artificially fast because `elapsed` is still small, and it mathematically drags toward the long-run average over time even if every individual batch runs at an identical rate. Always log **both** numbers — if `batchRate` is flat but `lifetimeRate` looks like it's declining, that's the averaging math, not an actual regression. If both are declining together, that's real.

**Batch latency**, **duplicate rate** (rows skipped by an idempotency check — see [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency]]), and **queue depth** (via the broker's management API — a continuously growing depth means the consumer is falling behind the producer) round out the standard four signals for a queue-backed pipeline.

## Worked example 3: both rates, run — the artifact measured
<!-- bite: af86e05c-0433-44b9-ad64-03c354fbbb17 -->

**Step 3** — save as `MetricsCheck.java` and run it under plain `javac`. No sleeping, no clock: five batches of $1000$ rows with fixed durations — one fast batch ($100$ ms) then four identical $1000$ ms batches. Predict the `lifetimeRate` column's direction from batch $2$ onward before running: falling, flat, or rising?

```java
public class MetricsCheck {
    static double round2(double value) {
        return Math.round(value * 100) / 100.0;
    }

    public static void main(String[] args) {
        int[] batchSizes = {1000, 1000, 1000, 1000, 1000};
        long[] batchMs = {100, 1000, 1000, 1000, 1000};
        long totalProcessed = 0;
        long elapsedMs = 0;
        for (int i = 0; i < batchSizes.length; i++) {
            totalProcessed += batchSizes[i];
            elapsedMs += batchMs[i];
            double batchRate = batchSizes[i] / (batchMs[i] / 1000.0);
            double lifetimeRate = totalProcessed / (elapsedMs / 1000.0);
            System.out.println("batch=" + (i + 1)
                    + " batchRate=" + round2(batchRate)
                    + " lifetimeRate=" + round2(lifetimeRate));
        }
        int skippedDuplicates = 25;
        double duplicatePercent = skippedDuplicates * 100.0 / totalProcessed;
        System.out.println("totalProcessed=" + totalProcessed
                + " skippedDuplicates=" + skippedDuplicates
                + " duplicatePercent=" + round2(duplicatePercent));
    }
}
```

## Worked example 3: what it printed
<!-- bite: 2d14347d-58f7-45ce-b69a-1201bbfe3faa -->

It printed:

```text
batch=1 batchRate=10000.0 lifetimeRate=10000.0
batch=2 batchRate=1000.0 lifetimeRate=1818.18
batch=3 batchRate=1000.0 lifetimeRate=1428.57
batch=4 batchRate=1000.0 lifetimeRate=1290.32
batch=5 batchRate=1000.0 lifetimeRate=1219.51
totalProcessed=5000 skippedDuplicates=25 duplicatePercent=0.5
```

## Worked example 3: what it printed: reading the two columns
<!-- bite: 6f9df285-ae74-459a-9d9b-e88daeeb6448 -->

One step at a time for batch $2$: total processed $1000 + 1000 = 2000$; elapsed $100 + 1000 = 1100$ ms $= 1.1$ s; lifetime rate $2000 / 1.1 = \mathbf{1818.18}$. Then watch the two columns diverge in meaning: `batchRate` sits flat at $1000.0$ from batch $2$ onward — every batch after the first ran identically — while `lifetimeRate` keeps falling, $1818.18 \to 1428.57 \to 1290.32 \to 1219.51$, dragged toward $1000$ by its own averaging denominator. That falling lifetime line, alone, would read as a slowdown; beside the flat batch line it is exposed as the artifact the metrics bite warns about. The duplicate line prices the fourth signal: $25$ skipped of $5000$ total is $25 \times 100.0 / 5000 = \mathbf{0.5}\%$ — small enough here to be noise, the number that would not be if the idempotency check started biting.

**Done when** your run shows `batchRate=1000.0` flat from batch $2$ and `lifetimeRate` falling toward it, and you can say which column you would trend for a regression (both, together) and why either alone misleads.

## From manual counters to production metrics
<!-- bite: a1a59429-f824-41a3-a0f7-b72a251120f5 -->

Manual `System.currentTimeMillis()` deltas and log lines work for development. In production, **Micrometer** is the SLF4J-equivalent facade for metrics — instrument once, ship to Prometheus/Datadog/CloudWatch/whatever backend without changing the instrumentation code:

```java
Counter processed = registry.counter("pipeline.messages.processed");
Timer batchLatency = registry.timer("pipeline.batch.latency");
processed.increment(batch.size());
batchLatency.record(() -> repository.saveBatch(batch));
```

This is what turns ad-hoc log-grepping into actual dashboards with latency percentiles (p50/p95/p99) and alerting.

Labelled fragment: only `micrometer-commons` and `micrometer-observation` jars exist in the local caches, with no `micrometer-core`, so no registry ran here. The facade shape is the point — instrument once against the registry API, choose Prometheus or Datadog by dependency, exactly as SLF4J/Logback above — and Worked example 3's hand-counted rates are what the counters would replace.

## Seen in the wild
<!-- bite: f5d37df5-60f9-4cda-a207-943f3984730a -->

- record-id-generator — the pipeline whose log-reading walkthrough (HikariCP pool stats, RabbitMQ management numbers) the source note above points to; the throughput pair logged there is Worked example 3's shape
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]] — queue depth as the observability signal behind the fourth metric

## The Java in this lesson
<!-- bite: 1d8ec8a3-67cc-49ee-9200-98daec719680 -->

1. **`java.util.logging`, run**: parent `INFO`/`WARNING`/`SEVERE` lines reached the console handler through a level-plus-message formatter; the child logger at `WARNING` suppressed its `INFO` (`child info loggable=false`) while its `WARNING` rode the inherited handler.
2. **SLF4J/Logback/MDC, run**: `INFO … [req-42] - Producer started: records.csv` (placeholder filled), `DEBUG` suppressed at the configured root `INFO`, `ERROR` with the whole stack trace, guarded `isInfoEnabled` line printed, and `[]` after `MDC.remove` — facade, backend, pattern and correlation id all measured.
3. **Metrics arithmetic, run**: `batchRate` flat at $1000.0$ from batch $2$ while `lifetimeRate` fell $1818.18 \to 1219.51$ toward it; duplicate rate $25/5000 = 0.5\%$.
4. **Log-table and Micrometer (fragments)**: the `logs` DDL with `payload` and `correlation_id`, and Micrometer's registry facade (`counter`, `timer`) toward Prometheus/Datadog-style backends with p50/p95/p99 percentiles — labelled fragments; Log4j2 likewise, its absence of a core jar stated in the facade bite.

## Common pitfalls and traps
<!-- bite: 0cfb6e69-9ca5-405b-a844-742f41c7dc7f -->

1. **`System.out.println` in production** — no level, no filter, no searchability; beyond throwaway debugging it is the absent witness the opening bite describes.
2. **String-building disabled calls** — concatenating log arguments evaluates them even when the level is off; `{}` placeholders and `isInfoEnabled()` guards (both run in Worked example 2) keep disabled logging free.

## Common pitfalls and traps: continued
<!-- bite: 686cfc7e-b5a9-40cd-bc9a-ca27bc1e7437 -->

3. **Flattening the throwable** — logging the exception's message instead of passing the `Throwable` throws the stack trace away; pass it whole, as `log.error("Save failed", exception)` does.
4. **Skipping the `payload` column** — without the exact failed input in the log table, a production data-quality failure must be reconstructed from a stack trace alone; replay needs the row.
5. **Trending `lifetimeRate` alone** — it is a cumulative average that drags toward the long-run rate even at constant speed (measured falling beside a flat batch rate); log both numbers, alarm when both decline together.
6. **Forgetting `MDC.remove`** — a pooled thread keeps its diagnostic context into the next task, stamping unrelated work with a stale correlation id; Worked example 2's `[]` line is the discipline made visible.

## Check your understanding
<!-- bite: 9619d55e-1a40-49dc-b76d-00aa6b0f26cc -->

Try each one before you open the answer.

1. <!-- q: mcq id="7c30b6c3" -->
   How does moving an application from Logback to Log4j2 change its logging call sites?

   - [ ] Every `log.info(...)` call must be rewritten for the new API
   - [x] Not at all — the calls target the SLF4J facade, so the backend is a dependency swap
   - [ ] Call sites switch from SLF4J to `java.util.logging` permanently

   <details><summary>Answer</summary>

   Not at all. SLF4J is a facade: code compiles against its API only, and the implementation is chosen at deploy time by which jar is on the classpath. Logback here was measured; Log4j2 would be swapped in by dependency alone, the lesson's central facade point.

   </details>

2. <!-- q: exact id="52aceea7" answer="5" -->
   SLF4J's levels run `TRACE → DEBUG → INFO → WARN → ERROR`. Type how many distinct levels that list carries.

   <details><summary>Answer</summary>

   $5$. One step at a time: TRACE ($1$), DEBUG ($2$), INFO ($3$), WARN ($4$), ERROR ($5$) — $\mathbf{5}$ severity levels from lowest to highest, the ladder both worked examples filter against.

   </details>

3. <!-- q: gap id="dd897c4f" answers="correlationId|correlation id" -->
   The MDC value Worked example 2 puts under the key `correlationId` stamps every line of one logical operation, so the per-operation identifier is the ___ id.

   <details><summary>Answer</summary>

   Correlation id. `MDC.put("correlationId", "req-42")` made the pattern emit `[req-42]` on every line until `remove` — the flight number tying one operation's entries together, persisted as the log table's `correlation_id` column in the DDL fragment.

   </details>

4. <!-- q: mcq id="b088540b" -->
   Worked example 1's child logger is set to `WARNING`, then logs INFO and WARNING lines through an inherited `ALL` handler. What reaches the console?

   - [ ] Both lines — the handler's `ALL` overrides the logger's level
   - [x] Only the WARNING line — the logger's own level filters first
   - [ ] Neither — setting a level on the child disables inheritance

   <details><summary>Answer</summary>

   Only the WARNING line. The logger's level is the first filter: `child info loggable=false` was printed for exactly this pair, and the child's `INFO` never reached the inherited handler, while its `WARNING` did and printed as `WARNING pipeline.db: …`.

   </details>

5. <!-- q: open id="3fa4cff4" -->
   Why does the log-table DDL carry a `payload TEXT` column, and what specifically goes wrong in production without it?

   <details><summary>Answer</summary>

   Model answer: `payload` stores the raw input that failed — the exact row or message — which is what makes replay possible. Without it, debugging a production data-quality issue means reconstructing what the bad row looked like from a stack trace (message and level) alone: the trace says which code path rejected the input, never what the input was. It is the part of the schema that is easy to skip and expensive to have skipped.

   </details>

6. <!-- q: exact id="5ce89861" answer="1219.51" -->
   Worked example 3 runs five $1000$-row batches in $100 + 1000 + 1000 + 1000 + 1000$ ms. Type the final `lifetimeRate` printed.

   <details><summary>Answer</summary>

   $1219.51$. One step at a time: total processed $5 \times 1000 = 5000$; total elapsed $4100$ ms $= 4.1$ s; $5000 / 4.1 = \mathbf{1219.51}$ — the last fall in the measured sequence, still dragging toward the flat batch rate of $1000.0$.

   </details>

## Check your understanding: worked problems
<!-- bite: fc966abc-4733-46e0-88b8-8fd8829b8851 -->

1. <!-- q: exact id="0485fceb" answer="2000" -->
   A batch processes $500$ rows in $250$ ms. Type its `batchRate` in rows per second.

   <details><summary>Answer</summary>

   $2000$. One step at a time: $250$ ms is $0.25$ s; $500 / 0.25 = \mathbf{2000}$ rows per second — the Worked example 3 formula with fresh numbers, `batchSize / (batchMs / 1000.0)`.

   </details>

2. <!-- q: exact id="9f536082" answer="2" -->
   A run processes $2000$ rows and skips $40$ as duplicates. Type the duplicate percentage.

   <details><summary>Answer</summary>

   $2$. One step at a time: $40 \times 100.0 = 4000$; $4000 / 2000 = \mathbf{2}$ percent — the same `skipped × 100.0 / total` shape that printed $0.5$ for $25$ of $5000$.

   </details>

3. <!-- q: mcq id="6af29c3b" -->
   Six consecutive batches show `batchRate` flat while `lifetimeRate` declines steadily. What is the correct reading?

   - [ ] The pipeline is slowing down; investigate immediately
   - [x] The averaging artifact: the cumulative rate is dragging toward the constant batch rate — no regression shown
   - [ ] The batch rate must be mis-measured and should be ignored

   <details><summary>Answer</summary>

   The artifact. `lifetimeRate` is a cumulative average from process start that mathematically drags toward the long-run average even when every batch runs identically — Worked example 3 measured exactly this ($1000.0$ flat beside $1818.18 \to 1219.51$ falling). A real regression shows both numbers declining together.

   </details>

4. <!-- q: open id="ae4ff2a7" -->
   A request handler puts `correlationId` into MDC at entry but never removes it, and the server reuses pooled threads. What goes wrong, and what does Worked example 2's final line demonstrate?

   <details><summary>Answer</summary>

   Model answer: the pooled thread keeps the stale context into the next task it serves, so unrelated work is stamped with the previous request's id — correlation across services becomes actively misleading, tracing lines to the wrong operation. The fix is the discipline Worked example 2 ran: `MDC.remove("correlationId")` when the operation ends, after which the pattern emitted `[]` — the empty brackets proving the stamp is gone rather than merely changed.

   </details>

## Practice, not just theory
<!-- bite: 6191867f-f1e8-43b1-a6dc-9433d06baed5 -->

In your own scratch folder:

## Practice, not just theory: continued
<!-- bite: 30bbbb8b-3caa-4fc5-ac3d-6a7405236317 -->

1. Re-run Worked example 1 with the child logger at `INFO` instead of `WARNING`: predict both child lines now print, then confirm `child info loggable=true` in the summary line.
2. Re-run Worked example 2 with the root level changed to `DEBUG` in your copy of `logback.xml`: predict the debug line now prints (with `[req-42]`, since the level change is configuration, not code) and confirm.
3. Extend Worked example 3: make batch $2$ slow instead of batch $1$ (durations $1000, 100, 1000, 1000, 1000$) and predict both rate columns before running — where does the artifact fall now?

**Done when** both logging reruns match your predictions line-for-line (suppressed line present or absent as foretold), and your third metrics run shows the lifetime column's fall starting one batch later than Worked example 3's, with `batchRate` flat except on the fast batch.

## Tradeoffs, limits and extensions
<!-- bite: 815bd587-6306-48a2-8532-b2524e47eb37 -->

Measured here: `java.util.logging`'s handler/formatter/level filtering (child `INFO` suppressed, parent handler inherited), SLF4J-on-Logback end to end (placeholders filled lazily, `DEBUG` filtered at root `INFO`, throwable printed whole, MDC `req-42` in and `[]` out), and the throughput pair's artifact in pure arithmetic. Labelled fragments, never run: the `logs` DDL itself (no database here — the pattern is schema at the original's depth), Log4j2 (no `log4j-core` jar in the local caches; only its API and SLF4J bridge exist), tinylog, and Micrometer's registry, counters, timers and p50/p95/p99 pipeline (only `micrometer-commons`/`micrometer-observation` jars exist) — each stated with its jar verdict in place rather than presented as output. The tradeoffs are the originals': the facade buys backend freedom (Logback's default simplicity against Log4j2's async throughput) at the price of one more configured layer; logging laziness (`{}`, guards) buys free disabled calls at the price of discipline at every call site; and the log table buys replayable failures at storage cost. Extensions live where the originals put them: the full log-reading walkthrough in the record-id learning note, queue depth through the broker's management API, and dashboards once Micrometer's facade fronts a real backend.

## Before moving on
<!-- bite: de3c29e5-92e7-45a0-8b3b-5f33112e0992 -->

Section 03 closes with the witness in place: builds automate the manual steps, collaborators are injected and counted, boilerplate is generated and verified, claims execute against assertions, and everything the programme does is recorded through a facade whose backend can be swapped — with a database table that keeps the failed row itself. What the programme still does not do is remember: every run so far evaporated at process exit, stores and all held in memory.

**Next:** [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|01 — JDBC & Data Modeling]] (section 04 — Persistence). Keeping the data — and the log table's promise of queryable history — in a real database is the next section's opening problem.

## Related
<!-- bite: d4f8df08-c351-48a9-ba3b-5e45d0bf5ce5 -->
- [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]] — what "duplicate rate" is measuring
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — the throughput numbers these metrics are diagnosing
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]] — queue depth and consumer capacity as observability signals

## About this lesson
<!-- bite: 76842acb-4922-40ed-805a-5d283f8e51a4 -->

- **Source:** condensed from `record-id-generator-java/learning/09-logging-and-observability.md` — the original also includes a full log-reading walkthrough of a real pipeline run, worth reading directly for how to diagnose HikariCP pool stats and RabbitMQ management UI numbers in practice. Project-grounded (SIWES): the SLF4J usage shapes, the facade table, the log-table pattern with its `payload` warning, and the throughput pair with its lifetime-rate gotcha are the pipeline's own notes, preserved at their original depth. Where we stopped in this lesson keeps the honest section-03 shape: scratch programmes, no project tree.
- **Run status — ran:** `JulCheck.java` compiled warning-free with `javac -Xlint:all -d out JulCheck.java` and run as `java -cp out JulCheck` (plain `javac`, Temurin 21.0.13) — `INFO`/`WARNING`/`SEVERE` pipeline lines, child `WARNING` only, `child info loggable=false`; `Slf4jCheck.java` compiled against `slf4j-api-2.0.17.jar` from the local Gradle cache (`~/.gradle/caches/modules-2/files-2.1/org.slf4j/slf4j-api/2.0.17/…`; no `~/.m2/repository` exists) and run with `logback-classic-1.5.32.jar` + `logback-core-1.5.32.jar` from the same cache with the printed `logback.xml` on the classpath — `[req-42]` on INFO/ERROR/guarded lines, `DEBUG` suppressed, stack trace printed whole, `[]` after `MDC.remove`; `MetricsCheck.java` under plain `javac -Xlint:all` — `batchRate` flat $1000.0$, `lifetimeRate` $1818.18 \to 1219.51$, duplicate $0.5\%$. **Fragments, never run:** the `CREATE TABLE logs` DDL (schema fragment, no database here), the Log4j2 and tinylog rows (only `log4j-api-2.25.4` + bridge jars exist in the caches, no `log4j-core`), and the Micrometer fragment (only `micrometer-commons`/`micrometer-observation` `1.16.5` jars exist, no `micrometer-core`). The logging picture's runs are asserted by `scripts/diagrams/java_course.py` from these outputs, its Log4j2/Micrometer content labelled fragment in place.
- **Level:** Intermediate (tooling foundations, project pipeline shapes). **Covers:** SLF4J as facade against Logback, Log4j2 and tinylog implementations, level filtering, handlers/formatters and patterns, `java.util.logging` run for real, SLF4J/Logback with MDC run for real, the log-table pattern with `payload` and `correlation_id`, the four pipeline signals (throughput pair with its averaging artifact measured, batch latency, duplicate rate, queue depth), and Micrometer as the metrics facade — with per-topic run-versus-fragment verdicts stated rather than implied.
