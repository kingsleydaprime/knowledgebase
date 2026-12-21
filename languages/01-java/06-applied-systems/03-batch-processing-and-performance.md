---
id: de388c32-611b-4414-b4ec-8236f4eec7aa
---

# Batch Processing & Performance

**Batch processing moves a million rows by streaming them one at a time into memory and committing them in chunks, so heap stays flat while round-trips collapse from one per row to one per chunk.**

## Before you start
<!-- bite: c9c442de-0dd8-4e1c-961d-a8ea0297dc86 -->

You need [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|01 — JDBC & Data Modeling]] for keys, indexes and bound parameters, [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|02 — ID Generation & Idempotency]] for the business-key design the drop-index pattern interacts with, and [[languages/01-java/02-jvm-and-concurrency/02-concurrency|02 — Concurrency]] for the scheduler flush that keeps partial batches moving. Plain `javac` runs the CSV programme; the SQL shapes run against a labelled scratch Postgres container (SQL-verified, not JDBC-verified — no driver jar exists on this machine); every JDBC batch timing below is modelled arithmetic or a labelled claim from the original MySQL projects, never a measurement from this machine.

After this lesson you will be able to:

1. Stream a file line by line so memory stays flat at any file size, and say why that is a memory strategy, not a throughput strategy.
2. Reproduce the quoted-comma CSV failure (naive split: $4$ fields and a `NumberFormatException`) and fix it with a quote-tracking parser, run below.
3. Size a chunking strategy from round-trip arithmetic ($500{,}000$ trips collapsing to $1{,}000$), and choose between keep-index, drop-index-rebuild, and `LOAD DATA` for a given load.

Study route: streaming, the CSV bug and its parser (Worked example 1), chunking arithmetic and the driver gotcha, the SQL-shape run (Worked example 2) with its picture, then tuning and strategy tables.

## What batch processing is
<!-- bite: e91f642d-aaaf-4364-9593-3a6c09c8c569 -->

How do you load a million rows without running out of memory? You never hold them all. Read one row at a time, write them to the database in chunks, and memory stays flat while the round-trips fall from a million to a few hundred.

## Streaming — processing without loading
<!-- bite: 3730dc89-6b64-42a3-a1a7-e4e19e1618b3 -->

The last lesson made every record recognisable. Recognisable records still arrive by the million, and the first naive move — read the whole file into a list — dies on heap before it dies on speed. What if the file is never held at all? **Streaming** means processing one piece of data at a time, never holding the whole input in memory:

```java
BufferedReader reader = new BufferedReader(new FileReader(filePath));
String line;
while ((line = reader.readLine()) != null) {
    channel.basicPublish("", queueName, null, line.getBytes());
}
```

`BufferedReader` internally reads ~8KB chunks from disk into a buffer and hands lines out one at a time — JVM memory usage stays flat whether the file is 1MB or 100GB. This is a memory strategy, not a throughput strategy — it says nothing about how fast processing is, only that it won't run out of heap.

## Think of it like this
<!-- bite: 9d6a6a77-aa71-42fe-bb9d-dd167736adde -->

Think of streaming as drinking through a straw instead of draining a tank into a bucket first. The tank can be any size; the straw holds one mouthful at a time, and the mouthful is gone before the next arrives. Chunking, the next idea, is what you do with each mouthful: swallow several at once instead of one sip per trip to the well — every trip to the well is a network round-trip to the database.

**Where the analogy stops working.** A straw does not make drinking faster, it only bounds what you hold in your cheek. Throughput comes from the chunking half of the design, and the straw has its own edge: the moment a mouthful is malformed mid-stream (a quoted comma), everything downstream shifts — which is the bug Worked example 1 breaks and fixes on purpose.

## Where we stopped
<!-- bite: 1b2a3578-7f52-4f70-8755-b3d394bbbf6c -->

**Source:** `record-id-generator-java/learning/08-csv-parsing-and-data-quality.md` and the streaming/bulk-load sections of `10-docker-and-performance-tuning.md`. Project-grounded throughout: the quoted-comma failure, the `rewriteBatchedStatements` gotcha, the tuning flags and the load-then-index pattern are the record-id-generator pipeline's own production lessons, preserved below. No project tree appears: the lesson runs a scratch CSV programme and scratch SQL, not project files. Run status: `CsvCheck` compiled and run with plain `javac -Xlint:all`, including the naive-split failure quoted from its real output; the multi-values insert and drop/rebuild shapes ran via `psql` against the same labelled scratch `postgres:16-alpine` container as section 04 (removed after); JDBC batch timings are modelled arithmetic here, and the projects' MySQL factors ($50$–$100\times$, a further $10$–$50\times$, `LOAD DATA` $5$–$20\times$ again) stay labelled as their claims — no driver jar, no MySQL server, so none of those factors was remeasured.

## Terms used in batch processing
<!-- bite: 85cfd976-e171-44f8-9f1d-a422dec08831 -->

1. **Streaming**: Processing one piece of data at a time, never holding the whole input in memory. It bounds memory; it says nothing about speed.
2. **Chunking**: Deliberately collecting $N$ items before acting on them — here, staging $N$ rows and inserting them as one batch. It is a throughput strategy, distinct from streaming's memory strategy; the two combine.
3. **Round-trip**: One full request-and-response exchange with the database. One insert per row means one round-trip, one transaction and one disk flush per row — the collapse of that count is the whole batching win.
4. **Load-then-index**: Dropping a secondary unique index before a bulk load, loading with no per-row index maintenance, then rebuilding the index once at the end by sorting all keys bottom-up.

## Terms used in batch processing: continued
<!-- bite: 8d734d10-5938-44b7-b32e-400f0af712b9 -->

5. **Driver rewrite**: Some JDBC drivers optionally rewrite a staged batch into one combined multi-row `INSERT` statement. In the projects' MySQL driver that needs an explicit URL flag (`rewriteBatchedStatements=true`); without it, `addBatch` silently executes $N$ individual inserts.
6. **Poisoned tail**: The remainder when a row count is not a clean multiple of the batch size — the partial batch that size-triggered flushing never fires for, needing a timed flush instead (from [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]]).

**Done when** each term can be pointed at in the runs below — streaming and chunking arithmetic are both printed by `CsvCheck`.

## Streaming: what the buffer actually bounds
<!-- bite: 97e77190-6de0-4848-90ce-e91ad1bec39d -->

Labelled fragment (the pipeline's reader shape; Worked example 1 runs the parsing half of the stream in memory): `BufferedReader` reads $\approx 8$ KB chunks from disk into its buffer and hands out lines one at a time, so the resident set is the buffer plus one line whether the file is $1$ MB or $100$ GB. The claim to test by reasoning, not by heap measurement on this machine: replace `readLine`-in-a-loop with `readAllLines` and the flat profile becomes file-sized. Streaming answers "will it fit?", chunking answers "how fast?", and confusing the two questions is how pipelines end up memory-safe and $17$ minutes slow — the next bite's arithmetic.

## The quoted-comma CSV bug
<!-- bite: c753856b-ac8c-4fef-8055-1f43be0d0cbb -->

Naive CSV parsing (`line.replace("\"", "").split(",")`) silently breaks the moment any field legitimately contains a comma (a name like `"Smith, John"`, an address, a narration):

```text
"Smith, John"  →  after replace("\"","")  →  Smith, John  →  split(",") sees TWO fields, not one
```

Every field after the broken one shifts index by one — an amount field silently receives a currency code, and `new BigDecimal("GHS")` throws deep inside the pipeline, far from the actual cause. A real CSV parser tracks quote state instead of blindly splitting on every comma.

## The quoted-comma CSV bug: the quote-tracking parser
<!-- bite: a35d0f7e-dd5a-4c77-b4bd-da0f73c258ee -->

```java
private String[] splitCsv(String line) {
    List<String> fields = new ArrayList<>();
    StringBuilder current = new StringBuilder();
    boolean inQuotes = false;
    for (char c : line.toCharArray()) {
        if (c == '"') inQuotes = !inQuotes;
        else if (c == ',' && !inQuotes) { fields.add(current.toString().trim()); current.setLength(0); }
        else current.append(c);
    }
    fields.add(current.toString().trim());
    return fields.toArray(new String[0]);
}
```

Rule of thumb: any time `split(",")` appears on real-world CSV data, ask whether any field can contain a comma — if the answer is yes (names, addresses, free text almost always can), the naive split will break silently on exactly those rows.

## Worked example 1: the bug and the parser, run
<!-- bite: 587368e8-6c43-4c90-8bbc-dbdf5f4514c8 -->

**Step 1** — save as `CsvCheck.java` and run it. One line, `"Smith, John",GHS,12500.50`, through the naive split first (watch the amount parse fail), then through the quote-tracking parser, then a plain line, then the chunking arithmetic printed as numbers. Predict the naive field count and which field the amount parse receives.

```java
import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

public class CsvCheck {
    private static String[] splitCsv(String line) {
        List<String> fields = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean inQuotes = false;
        for (char c : line.toCharArray()) {
            if (c == '"') inQuotes = !inQuotes;
            else if (c == ',' && !inQuotes) { fields.add(current.toString().trim()); current.setLength(0); }
            else current.append(c);
        }
        fields.add(current.toString().trim());
        return fields.toArray(new String[0]);
    }

    public static void main(String[] args) {
        String line = "\"Smith, John\",GHS,12500.50";
        System.out.println("line: " + line);

        String[] naive = line.replace("\"", "").split(",");
        System.out.println("naive split fields=" + naive.length + " [0]=" + naive[0] + " [1]=" + naive[1] + " [2]=" + naive[2]);
        try {
            new BigDecimal(naive[1]);
            System.out.println("naive amount parsed (unexpected)");
        } catch (NumberFormatException e) {
            System.out.println("naive amount new BigDecimal(\"" + naive[1] + "\") -> " + e.getClass().getSimpleName() + ": " + e.getMessage());
        }

        String[] parsed = splitCsv(line);
        System.out.println("quote-aware fields=" + parsed.length + " [0]=" + parsed[0] + " [1]=" + parsed[1] + " [2]=" + parsed[2]);
        System.out.println("amount parsed=" + new BigDecimal(parsed[2]));

        String[] plain = splitCsv("tx-9,GHS,42.00");
        System.out.println("plain line fields=" + plain.length + " [0]=" + plain[0] + " amount=" + new BigDecimal(plain[2]));

        long rows = 500_000;
        long batchSize = 500;
        long batches = rows / batchSize;
        System.out.println("chunking arithmetic: rows=" + rows + " batchSize=" + batchSize + " batches=" + batches + " naiveRoundTrips=" + rows + " batchedRoundTrips=" + batches);
        System.out.println("naive time at 2ms/row = " + (rows * 2 / 1000) + "s arithmetic; streaming keeps one line in memory at a time");
    }
}
```

## Worked example 1: what it printed (the failure, quoted)
<!-- bite: e3753540-f882-45d6-9d80-dd7fd7aa227b -->

It printed `naive split fields=4 [0]=Smith [1]= John [2]=GHS` — four fields where the line has three, every field after the name shifted by one — then the deliberate failure, quoted from the real run:

```text
naive amount new BigDecimal(" John") -> NumberFormatException: Character   is neither a decimal digit number, decimal point, nor "e" notation exponential mark.
```

(The original note pictured the shifted amount receiving a currency code, `new BigDecimal("GHS")`; in this column order — name, currency, amount — the amount position receives ` John` instead. The mechanism is identical and the run's version is the measured one: a shifted field, parsed deep in the pipeline, far from the comma that caused it.)

## Worked example 1: what the parser printed, and the chunking lines
<!-- bite: 5e2124ee-fae7-4af9-bc4f-58d43805eede -->

The quote-aware parser then printed `quote-aware fields=3 [0]=Smith, John [1]=GHS [2]=12500.50` and `amount parsed=12500.50`; the plain line parsed as `fields=3 [0]=tx-9 amount=42.00`. Chunking lines: rows $500000$, batch size $500$, batches $1000$, naive round-trips $500000$ against batched $1000$, and `naive time at 2ms/row = 1000s arithmetic`.

The time arithmetic, one operation per line: $500000$ rows at $2$ ms each is $500000 \times 2 = 1000000$ ms; $1000000 / 1000 = 1000$ s; $1000 / 60 \approx 16.7$ minutes — the original note's "roughly 17 minutes", reconstructed as arithmetic and labelled modelled, since no per-row JDBC timing ran on this machine.

**Done when** your run shows the $4$-field naive split, the quoted `NumberFormatException`, the $3$-field quote-aware parse with amount $12500.50$, and the $1000$-batch arithmetic.

## Chunking and batch inserts
<!-- bite: 67d47c32-2435-4c24-91d3-0360ce2d81d1 -->

**Chunking** — deliberately collecting N items before acting on them — is a throughput strategy, distinct from streaming's memory strategy. The two combine: stream the file, chunk into batches, batch-insert each chunk.

One `INSERT` per row means one full network round-trip + transaction + disk flush per row — for 500,000 rows at ~2ms each, that's roughly 17 minutes, and it's the real bottleneck in most naive pipelines, not file I/O.

```java
conn.setAutoCommit(false);
for (Transaction t : batch) {
    stmt.setString(1, t.getId());
    stmt.addBatch();      // stage the row, don't execute yet
}
stmt.executeBatch();      // send every staged row in one round-trip
conn.commit();
```

## Chunking and batch inserts: the typical improvement, labelled
<!-- bite: f33b2b7e-3de2-45fa-9d33-6df8701e912d -->

Typical improvement: **50-100x**, because network round-trips, transaction overhead, and buffer flushing all collapse from N to 1. Labelled: the $50$–$100\times$ factor is the original projects' MySQL experience; the collapse arithmetic ($500000 \to 1000$ trips at batch size $500$) is modelled here and printed by `CsvCheck`, but no JDBC timing was measured on this machine (no driver jar).

## Chunking and batch inserts: the driver rewrite gotcha
<!-- bite: 2d0e5676-2e4d-46df-a25a-b2f0dae4496f -->

`addBatch()`/`executeBatch()` compiling and running without error does **not** mean the driver actually sent one combined SQL statement. Without an explicit URL flag, the MySQL JDBC driver silently rewrites a "batch" back into N individual INSERT statements — logs show batches completing, throughput is still terrible, and nothing in the Java code looks wrong:

```properties
db.url=jdbc:mysql://localhost:3306/db?rewriteBatchedStatements=true
```

With this flag, staged rows genuinely combine into one `INSERT ... VALUES (...), (...), (...)` statement — typically another **10-50x** on top of the batching change itself. This single connection-string parameter is one of the highest-leverage, easiest-to-miss performance fixes in JDBC bulk loading. All of it is the projects' MySQL-driver behaviour, labelled fragment here: the multi-row `VALUES` *shape* the flag produces is the statement Worked example 2 runs at the SQL level.

## Worked example 2: the SQL shapes, run against scratch Postgres
<!-- bite: 4257dbd6-ed9a-4d8c-8328-addfc6347d9c -->

**Step 2** — same labelled scratch container pattern as section 04 (`docker run -d --rm --name javab5-pg -e POSTGRES_PASSWORD=demo -e POSTGRES_DB=javab5 -p 127.0.0.1:55432:5432 postgres:16-alpine`, `psql` inside it, removed after). These statements are SQL-verified, not JDBC-verified, and the dialect note matters: the projects' driver-rewrite and `INSERT IGNORE` behaviour is MySQL-specific, while the *shapes* — one multi-row insert, drop-index then rebuild — are dialect SQL. Predict the rebuild's fate after a duplicate hash is loaded while the index is gone.

```sql
CREATE TABLE batch_load (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_hash CHAR(64) NOT NULL,
    amount DECIMAL(18,2) NOT NULL
);
INSERT INTO batch_load (source_hash, amount) VALUES
 ('h1', 10.00), ('h2', 20.00), ('h3', 30.00), ('h4', 40.00), ('h5', 50.00);
SELECT 'multi-values insert rows now=' || COUNT(*) || ' total=' || SUM(amount) FROM batch_load;
CREATE UNIQUE INDEX ux_batch_source_hash ON batch_load (source_hash);
DROP INDEX ux_batch_source_hash;
INSERT INTO batch_load (source_hash, amount) VALUES ('h1', 99.00);
SELECT 'after drop-index load rows=' || COUNT(*) FROM batch_load;
CREATE UNIQUE INDEX ux_batch_source_hash ON batch_load (source_hash);
```

## Worked example 2: what psql printed
<!-- bite: c523bb92-33d2-4314-ac8b-40b61bde0e2a -->

The multi-values insert reported `multi-values insert rows now=5 total=150.00` — one statement, five rows ($10 + 20 + 30 + 40 + 50 = 150.00$), the shape the rewrite flag produces. The index created, dropped, and the duplicate `h1` loaded without complaint (`after drop-index load rows=6`) — there was no index to reject it. Then the rebuild, quoted from the real run:

```text
ERROR:  could not create unique index "ux_batch_source_hash"
DETAIL:  Key (source_hash)=(h1) is duplicated.
```

That loud failure is the pattern working as designed: rebuilding either succeeds cleanly or names the genuine duplicate, instead of silently corrupting a supposedly-unique structure row by row.

**Done when** your run shows the $5$-row $150.00$ total, the duplicate loading while the index is gone, and the rebuild error naming `h1`.

## Seeing the batch sizing
<!-- bite: ff1087dd-88dd-4087-a0a3-1e4aa12a6421 -->

The modelled round-trip collapse beside the SQL-verified shapes. Timings in this picture are arithmetic; the insert and rebuild outcomes are from Worked example 2's run.

![Batch insert sizing from the lesson arithmetic beside the SQL shapes that were run: one insert per row sends 500000 round trips at about 2 milliseconds each for 1000 seconds of arithmetic, chunking 500 rows per trip collapses that to 1000 round trips, the multi-values insert shape inserted 5 rows totalling 150.00 via psql, and rebuilding a dropped unique index after loading a duplicate hash failed loudly naming the duplicated key](images/java-batch-insert-sizing.svg)

## MySQL server tuning for bulk loads
<!-- bite: 31b51231-d287-45a9-94e3-aaebf4b28955 -->

```yaml
# docker-compose.dev.yml
mysql:
  command: >
    --innodb-flush-log-at-trx-commit=2
    --innodb-buffer-pool-size=2G
    --innodb-redo-log-capacity=2G
    --max-allowed-packet=256M
```

| Setting | What it does |
|---|---|
| `innodb_flush_log_at_trx_commit=2` | Write to OS page cache on every commit, physically flush once/sec (default `1` flushes to disk every commit — much safer, much slower). Acceptable risk for a bulk load that can be replayed from source. |
| `innodb_buffer_pool_size` | In-memory cache for data + index pages. Undersized relative to the working index means constant disk reads on every lookup. |
| `innodb_redo_log_capacity` | The write-ahead log's fixed size. Too small under sustained heavy writes and MySQL's write path **blocks entirely** until the checkpoint thread frees space — a silent, unexplained multi-second-to-minute pause with no error, easily misdiagnosed as "the database is just slow." |
| `max_allowed_packet` | Ceiling on a single SQL statement's size — matters once batched INSERT statements grow large. |

Labelled fragment: no MySQL server ran here; these flags are the projects' compose tuning, preserved as the shapes to reach for, not measured effects.

## The load-then-index pattern
<!-- bite: 028126d7-6d1f-4ad9-86d4-9d352ba66f6f -->

A unique index on a near-random key (a content hash, a UUID) degrades write throughput progressively as the table grows: every insert triggers a B-tree lookup against that index, and once the index exceeds the buffer pool, lookups start hitting disk. Observed symptom: batch throughput starts fast and decelerates continuously, not because of a code bug but because of the structural cost of maintaining a random-key index under growing data (see the clustered-index page-split discussion in [[languages/01-java/04-persistence/01-jdbc-and-data-modeling]] for the same root cause on a primary key specifically).

**Fix**: drop the index before a bulk load, load with no per-row index maintenance at all, then rebuild it once at the end. MySQL rebuilds an index by sorting all keys and building the B-tree bottom-up in one pass — a fundamentally different, far cheaper algorithm than maintaining a live tree one random insertion at a time.

## The load-then-index pattern: drop, load, rebuild
<!-- bite: 35bf2e03-cf21-486e-9bcf-6d76d60c5f40 -->

```sql
ALTER TABLE transactions DROP INDEX ux_source_hash;
-- run the load — INSERT IGNORE with no index simply inserts everything
ALTER TABLE transactions ADD UNIQUE INDEX ux_source_hash (source_hash);   -- bulk rebuild, 10-50x faster than per-row maintenance
```

Not the same as `SET UNIQUE_CHECKS=0`, which skips validation but still writes to the index — if duplicates exist, they silently corrupt the index (two identical keys inside a supposedly-unique structure). Dropping the index entirely means there's nothing to corrupt; the rebuild step either succeeds cleanly or fails loudly on a genuine duplicate — Worked example 2 printed exactly that failure.

## The load-then-index pattern: factors, labelled
<!-- bite: 1002d8df-f8f1-46fa-8e74-d56776f4b1f9 -->

For one-time file loads where a message queue isn't otherwise required, MySQL's native `LOAD DATA LOCAL INFILE` bypasses the normal per-row insert engine entirely and is typically 5-20x faster again than JDBC batch inserts — the fastest available bulk-ingestion path, at the cost of needing both client and server to explicitly opt in (`allowLoadLocalInfile=true` client-side, `--local-infile=1` server-side, both disabled by default in MySQL 8).

The $10$–$50\times$ rebuild factor and the $5$–$20\times$ `LOAD DATA` factor above are the original projects' MySQL measurements, preserved and labelled as claims: this conversion ran the *shapes* on Postgres (multi-values insert; drop, load a duplicate, rebuild refused) but measured no MySQL rate, and Postgres `COPY`-family bulk loading is a different tool with its own flags, not covered by those numbers. What the run did verify is the safety property the pattern exists for — a dropped index cannot be silently corrupted by a duplicate, and the rebuild says so out loud.

## Choosing a strategy
<!-- bite: 2e0e5e29-b67e-4ce6-b3e4-010e5c1973fe -->

| Goal | Approach |
|---|---|
| Fastest possible one-time bulk load | Drop index → load → rebuild index |
| Idempotent re-runs / crash recovery in production | Keep the index, rely on `INSERT IGNORE` |
| Iterating locally on the same file repeatedly | `TRUNCATE` → drop index → load → rebuild |
| Steady-state production loads of genuinely new data | Keep the index — `INSERT IGNORE` cost is near-zero when there's nothing to conflict with |

## The Java in this lesson
<!-- bite: 07026854-0ca0-4718-9cb7-0eeec69bb13f -->

1. **CSV bug and parser, run**: `CsvCheck` compiled warning-free and printed the naive split at $4$ fields, the quoted `NumberFormatException` on the shifted ` John` field, the quote-aware parse at $3$ fields with amount $12500.50$, and the plain-line parse. The failure is quoted from real output, not constructed.
2. **Chunking arithmetic, modelled and printed**: rows $500000$, batch size $500$, batches $1000$, naive trips $500000$ at $2$ ms each $= 1000$ s $\approx 16.7$ min of arithmetic — asserted in the diagram script as arithmetic, with no JDBC timing claimed.
3. **SQL shapes, verified not JDBC**: multi-values insert of $5$ rows totalling $150.00$, duplicate accepted while the unique index was dropped, rebuild refused naming key `h1` — via `psql` on scratch Postgres $16$, container removed after. Driver rewrite, tuning flags and all $\times$-factors are labelled project claims.

## Common pitfalls and traps
<!-- bite: 0df16b20-9469-4cda-b5b0-016cd2586c8a -->

1. **`split(",")` on real-world CSV.** Any field that can contain a comma — names, addresses, narrations — shifts every later field by one, silently, until a parse throws far from the cause. Track quote state.
2. **Trusting `executeBatch` to mean one statement.** Without `rewriteBatchedStatements=true` the MySQL driver can execute $N$ inserts while the logs smile green; throughput staying terrible is the tell.
3. **One insert per row at scale.** $500000$ round-trips at $\approx 2$ ms is $1000$ s of arithmetic before any disk work — the bottleneck is trips, not file I/O.
4. **Confusing streaming with chunking.** Streaming bounds memory; chunking cuts trips. A streamed, unchunked pipeline is flat-heap and still slow.

## Common pitfalls and traps: continued
<!-- bite: 05a51632-41ed-455b-9412-f5a55a461cc0 -->

5. **`SET UNIQUE_CHECKS=0` as an index shortcut.** Validation is skipped but the index is still written — duplicates silently corrupt a supposedly-unique structure. Drop the index; let the rebuild judge.
6. **Undersized redo log under sustained writes.** MySQL's write path blocks until checkpoint frees space: a silent multi-second-to-minute pause easily misdiagnosed as "the database is just slow" — the tuning table's warning, preserved from the projects.

## Check your understanding
<!-- bite: 636aed11-961b-46aa-8331-d1dd68e92aed -->

Try each one before you open the answer.

1. <!-- q: mcq id="dc01d013" -->
   The line `"Smith, John",GHS,12500.50` goes through `line.replace("\"", "").split(",")`. How many fields result, and what does field $[1]$ hold?

   - [ ] $3$ fields, field $[1]$ is `GHS`
   - [x] $4$ fields, field $[1]$ is ` John` — every later field shifted by one
   - [ ] $2$ fields, field $[1]$ is `GHS,12500.50`

   <details><summary>Answer</summary>

   $4$ fields with $[1] = $ ` John`, measured in Worked example 1 (`naive split fields=4`). Removing the quotes first guarantees the comma inside the name splits, shifting currency and amount right — the amount parse then receives ` John` and throws `NumberFormatException`.

   </details>

2. <!-- q: exact id="5998b5d5" answer="1000" -->
   $500{,}000$ rows are inserted in chunks of $500$. Type the number of batched round-trips (modelled).

   <details><summary>Answer</summary>

   $1000$. One step at a time: trips collapse from one per row to one per chunk; $500000 / 500 = \mathbf{1000}$ — against $500000$ naive trips, the collapse `CsvCheck` printed.

   </details>

3. <!-- q: gap id="ade64f53" answers="rewriteBatchedStatements=true" -->
   A MySQL JDBC batch runs without error but throughput stays terrible. The URL flag that makes the driver genuinely combine staged rows into one multi-row statement is ___.

   <details><summary>Answer</summary>

   `rewriteBatchedStatements=true`. Without it the driver silently executes $N$ individual inserts behind a successful-looking batch API — nothing in the Java code looks wrong, which is what makes this flag the highest-leverage, easiest-to-miss fix in the lesson.

   </details>

4. <!-- q: open id="0e20361a" -->
   State the difference between streaming and chunking as strategies, and why a bulk pipeline needs both. Use the lesson's numbers.

   <details><summary>Answer</summary>

   Model answer: streaming bounds memory (one line at a time via `BufferedReader`, flat heap at any file size) and says nothing about speed; chunking bounds trips ($500000$ rows at batch $500$ = $1000$ round-trips instead of $500000$, the $\approx 2$ ms-per-trip arithmetic totalling $\approx 1000$ s naive). Stream without chunking: fits in memory, takes forever. Chunk without streaming: fast until the file itself eats the heap. The pipeline streams the file, chunks into batches, batch-inserts each chunk.

   </details>

5. <!-- q: exact id="758c77d0" answer="1000" accept="1000000" -->
   $500{,}000$ rows at $\approx 2$ ms per single-row insert. Type the naive total in seconds (modelled arithmetic).

   <details><summary>Answer</summary>

   $1000$. One step at a time: $500000 \times 2 = 1000000$ ms; $1000000 / 1000 = \mathbf{1000}$ s — the "roughly 17 minutes" of the original note, reconstructed as arithmetic.

   </details>

6. <!-- q: mcq id="8388731c" -->
   Why drop the index entirely for a bulk load instead of setting `UNIQUE_CHECKS=0`?

   - [ ] `UNIQUE_CHECKS=0` is slower than dropping
   - [x] It still writes the index, so duplicates silently corrupt a supposedly-unique structure; a dropped index cannot be corrupted, and the rebuild fails loudly on a genuine duplicate
   - [ ] MySQL ignores `UNIQUE_CHECKS` during bulk loads anyway

   <details><summary>Answer</summary>

   Corruption versus loud failure. `UNIQUE_CHECKS=0` skips validation but maintains the tree, admitting two identical keys into a unique structure; dropping admits the duplicate into a plain table, and Worked example 2's rebuild then refused, naming key `h1`.

   </details>

## Check your understanding: worked problems
<!-- bite: c72cbb05-2a3a-46ec-860d-ffdf3670d8f7 -->

1. <!-- q: exact id="a8a1b2d2" answer="2000" -->
   $1{,}000{,}000$ rows are chunked at batch size $500$. Type the number of batched round-trips (modelled).

   <details><summary>Answer</summary>

   $2000$. One step at a time: $1000000 / 500 = \mathbf{2000}$ trips, one per chunk — the same division that turned $500000$ rows into $1000$ trips in the lesson.

   </details>

2. <!-- q: exact id="446af7f2" answer="200" -->
   $100{,}000$ rows at $\approx 2$ ms per naive single-row insert. Type the total in seconds (modelled arithmetic).

   <details><summary>Answer</summary>

   $200$. One step at a time: $100000 \times 2 = 200000$ ms; $200000 / 1000 = \mathbf{200}$ s — a fifth of the $500000$-row load's $1000$ s, scaling linearly with rows.

   </details>

3. <!-- q: mcq id="5b2cc258" -->
   A one-time file load needs the fastest available MySQL ingestion path and no queue is otherwise required. Which mechanism, with what two opt-ins?

   - [ ] JDBC batching; no opt-ins needed
   - [x] `LOAD DATA LOCAL INFILE`; client `allowLoadLocalInfile=true` and server `--local-infile=1`, both off by default
   - [ ] `INSERT IGNORE` with the index kept

   <details><summary>Answer</summary>

   `LOAD DATA LOCAL INFILE` bypasses the per-row insert engine entirely — typically $5$–$20\times$ faster than JDBC batch again in the projects' placing — but both sides must explicitly opt in (`allowLoadLocalInfile=true`, `--local-infile=1`, both disabled by default in MySQL 8). Labelled project claim: no MySQL rate was remeasured here.

   </details>

4. <!-- q: open id="2a25bbf3" -->
   A production pipeline must survive re-runs and crash recovery, loading genuinely new data daily. Using the strategy table, state keep-or-drop for the unique index and the loading verb, with the lesson's reason.

   <details><summary>Answer</summary>

   Model answer: keep the index and rely on `INSERT IGNORE` (the table's "Idempotent re-runs / crash recovery in production" row). The index's per-row maintenance is near-zero cost when daily data is genuinely new with nothing to conflict, and it is also the crash-recovery mechanism: a re-run's duplicates are skipped by the unique constraint instead of double-inserted. Dropping the index is for one-time bulk loads where idempotent replay is not the requirement — the rebuild's loud duplicate failure (Worked example 2) is a load-time check, not a running guard.

   </details>

## Practice, not just theory
<!-- bite: 8b99f4cf-a0b5-4ac2-abde-3bba9a5c8ac2 -->

1. Extend `CsvCheck` into `CsvV2Check`: feed it three more hostile lines (a comma inside quotes in the last field, an empty quoted field `""`, a trailing comma) through both parsers and print field counts — state in comments where the lesson's parser still differs from a full RFC-style CSV parser (escaped quotes inside quoted fields).
2. Print the chunking arithmetic for three workloads of your choosing (rows $\times$ batch sizes) and verify one of them against the $500000/500 = 1000$ case by hand division in a comment.
3. Re-run Worked example 2's shapes on your own scratch database container: multi-values insert of $7$ rows, create the unique index, drop it, load a duplicate, rebuild — and quote your rebuild's outcome line.

**Done when** your hostile-line counts are printed with the parser limits named, your three arithmetics cross-check, and your rebuild either succeeds cleanly or names your duplicate.

## Tradeoffs, limits and extensions
<!-- bite: 2ea714f7-1a51-436e-845e-dc8b82fe06e7 -->

Run here: the CSV failure and quote-aware parser (quoted from real output), the chunking arithmetic printed by the programme, and the SQL shapes (multi-values insert; drop-index load of a duplicate; rebuild refused naming `h1`) against scratch Postgres $16$. Modelled, not measured: every round-trip time and trip count beyond the division itself. Labelled project claims, preserved from the originals and not remeasured (no MySQL server, no JDBC driver): the $50$–$100\times$ batching gain, the further $10$–$50\times$ from `rewriteBatchedStatements`, the $10$–$50\times$ rebuild factor, the $5$–$20\times$ `LOAD DATA` advantage, and the four tuning flags' effects (including the redo-log stall warning). The tradeoffs are the originals': drop-index buys load speed at the price of running without the duplicate guard; `INSERT IGNORE` buys idempotent replay at the price of swallowing unrelated errors; `flush_log_at_trx_commit=2` buys commit speed at the price of up to a second of acknowledged writes on OS crash — acceptable only where the source can be replayed. Observing a live pipeline's throughput is [[languages/01-java/03-tooling/05-logging-and-observability|Logging & Observability]].

## Before moving on
<!-- bite: b51e0e6e-8ef3-471f-8bd0-ec781b232964 -->

The file streams, the parser survives its own commas, chunks collapse the trips, and the index rebuild judges duplicates out loud. One thing remains between this pipeline and a machine that is not yours: everything so far ran on the author's laptop, with a database someone else happened to install. The last lesson packages the whole stack so it runs identically anywhere.

**Next:** [[languages/01-java/06-applied-systems/04-docker-for-java-apps|04 — Docker for Java Apps]] (section 06 — Applied Systems).

## Related
<!-- bite: 780f7c4f-5116-4704-b2e4-f7fc0572faac -->
- [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]] — why random keys degrade B-tree indexes in the first place
- [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]] — the business-key design this bulk-load pattern is built around
- [[languages/01-java/03-tooling/05-logging-and-observability|Logging & Observability]] — how to actually see a pipeline's throughput while it runs

## About this lesson
<!-- bite: 34552bcd-9209-45fc-8049-6e97cbe620e6 -->

- **Source:** `record-id-generator-java/learning/08-csv-parsing-and-data-quality.md` and the streaming/bulk-load sections of `10-docker-and-performance-tuning.md`.
- **Run-verified:** `CsvCheck` compiled with `javac -Xlint:all -d out` and run (naive split $4$ fields; `NumberFormatException` quoted in place; quote-aware $3$ fields, amount $12500.50$; chunking arithmetic printed). SQL shapes via `psql` in a labelled scratch `postgres:16-alpine` container (`docker run -d --rm --name javab5-pg -e POSTGRES_PASSWORD=demo -e POSTGRES_DB=javab5 -p 127.0.0.1:55432:5432 postgres:16-alpine`, removed after; statements as printed): multi-values insert $5$ rows totalling $150.00$, duplicate `h1` accepted with index dropped ($6$ rows), rebuild refused with `Key (source_hash)=(h1) is duplicated`. The picture's arithmetic is asserted in `scripts/diagrams/java_course.py` as modelled; the SQL outcomes as verified shapes.
- **Original claim corrected by the run:** the note pictured the shifted amount field receiving a currency code (`new BigDecimal("GHS")`); in the lesson's measured column order the amount position receives ` John`, and the exception quotes that. Mechanism identical; wording now matches observed output.
- **Fragments and project claims, labelled:** JDBC `addBatch`/`executeBatch` spellings, `rewriteBatchedStatements=true` and its $10$–$50\times$, the $50$–$100\times$ batching gain, all four MySQL tuning flags and their effects, the $10$–$50\times$ rebuild factor, `LOAD DATA LOCAL INFILE` with both opt-ins and its $5$–$20\times$. Toolchain verdict: no PostgreSQL/MySQL driver jar in the bounded cache search and no MySQL server available, so no JDBC batch timing is claimed from this machine.
- **Level:** Advanced (project-grounded production tuning). **Covers:** streaming as a memory strategy, the quoted-comma failure and quote-tracking parser, chunking arithmetic and the driver-rewrite gotcha, MySQL bulk-load tuning flags, the load-then-index pattern with its loud-rebuild safety property, `LOAD DATA` as the fastest one-time path, and the strategy-choice table.
