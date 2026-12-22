---
id: b879be6b-6a3b-499b-83fa-e37196c1a7b5
---

# Capstone 1: Ingest and Name Every Record

**The capstone starts with intake: a CSV file streamed line by line, parsed cleanly, and every record given a generated id and a source hash.**

## Before you start
<!-- bite: c4e59e77-3431-4222-b4f3-0c9f94456d07 -->

You need [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|03 — Batch Processing & Performance]] for streaming and the quote-tracking parser, [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|02 — ID Generation & Idempotency]] for the Snowflake shape and the business-key hash, and [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for `BigDecimal` amounts. Everything here is plain `javac`/`java` standard library, compiled and run as printed.

After this lesson you will be able to:

1. Stream a six-data-row order file and name its schema — seven fields, one quoted buyer, one duplicate delivery and one bad amount row, all decided before any code runs.
2. Parse the file with quote tracking, so `"Smith, John"` stays one field and a malformed amount is refused and counted at the boundary.
3. Mint a Snowflake-shaped generated id and a SHA-256 source hash for every parsed row, and predict the summary counts before running: $5$ parsed, $4$ distinct hashes, $5$ distinct ids, $1$ bad.

Study route: the contract first, then the fixture, then the programme, then the counts it prints. The store that consumes these names is the next lesson; here, naming is the whole job.

## What ingesting and naming are
<!-- bite: 447eb5fd-13c5-4ec3-b448-62668b4982f9 -->

The Docker lesson packaged a jar that printed a greeting. A capstone needs a jar with a job, and the job starts before any database or broker exists: bytes arrive as a file, and the first question is not how fast they move but what each record is called. Ingesting is reading the file one line at a time and turning each line into a record object. Naming is stamping that object with two identities — a surrogate id minted fresh for this delivery, and a source hash recomputed deterministically from the fields that identify the source record. The next two lessons store those named records and measure the whole assembly; this one proves the names are right.

## Think of it like this
<!-- bite: 61c6b0af-a2fd-4c2f-afb8-aa2b3305165d -->

Think of the intake desk at a post room. Parcels arrive in a sack; the clerk takes them one at a time, never tipping the whole sack onto the counter. Each parcel gets a fresh intake sticker with the next number on it. The parcel also carries the sender's own reference, printed on its label — the same sender sending the same parcel twice produces the same sender reference both times, even though the intake stickers differ.

**Where the analogy stops working.** A sticker number proves nothing about the parcel; it only proves the clerk saw it. The sender reference is the identity that matters for duplicates, and here it is not printed by anyone — the programme computes it as a hash of the identifying fields, so two deliveries of one source record collide on purpose, by design, in exactly the column built to catch them.

## Where we stopped
<!-- bite: 501e0d70-2c5a-4208-aa47-f5cdadc74629 -->

**Source:** the assembled spine is the SIWES `record-id-generator-java` pipeline — streaming CSV ingestion, generated ids and the business-key design — with the direct-debit-sandbox's insistence that a duplicate must never look like a new charge. This is the capstone: an independent assembly on a given contract, not a tour of the projects' files. The files this lesson genuinely builds are `orders.csv` and `RecordIngest.java`, both printed in full below and run from a folder named `record-id-capstone`. Run status, itemised: the fixture was created as printed; `RecordIngest` compiled with `javac -Xlint:all` with no warnings and ran against the fixture; the summary counts and the bad-row refusal below are from that run. The generated ids are deterministic in this teaching run because the clock is injected and fixed — the production wiring (the system clock) is a labelled one-line fragment in Step 2.

## Terms used in ingest and naming
<!-- bite: 9f456e1a-af06-4301-bd8d-5a0a0892689a -->

1. **Source record**: One row of the order file, identified by its three source fields (`source_tx_id`, `source_id`, `source_date`). Everything else on the row — merchant, amount, currency, buyer — describes it.
2. **Generated id (surrogate id)**: A fresh Snowflake-shaped $64$-bit number minted per delivery. It is the store's internal name for the row and deliberately changes on every attempt.
3. **Source hash**: The SHA-256 hex digest ($64$ characters) of `sourceTxId|sourceId|sourceDate`. Same source record, same hash, on every delivery — the business key.
4. **Duplicate delivery**: The same source record arriving a second time — a redelivery, a re-run, a reopened file. It must mint a fresh generated id and recompute the identical source hash.

## Terms used in ingest and naming: continued
<!-- bite: cacc6585-fd7a-4fc5-8ad1-b6afc962ff72 -->

5. **Injected clock**: A `LongSupplier` handed to the generator instead of the generator reading the wall clock itself. Fixed, the run is reproducible to the digit; wound backwards in a test, it proves the refusal guard.
6. **Bad row**: A line that cannot become a record — wrong field count, or an amount that is not a number. The pipeline counts and names it at the boundary instead of letting it shift columns downstream.

**Done when** each term can be pointed at in the run — the duplicate delivery is the row where terms 2, 3 and 4 meet.

## The capstone contract for this stage
<!-- bite: 45f976c8-ee4b-493b-8eed-0e522d9672ad -->

The specification for the whole capstone, stated once. Input: a CSV file with header `source_tx_id,source_id,source_date,merchant_id,amount,currency,buyer`. Output of this stage: one printed line per parsed row carrying its generated id and source hash, one line per bad row, and a summary line with five counts — `rowsRead`, `parsed`, `distinctHashes`, `generatedIdsDistinct`, `bad`. The contract for the store (next lesson) consumes exactly these names; nothing here talks to a database, a broker or a network socket.

## Step 1: create the order file
<!-- bite: faaa8f05-e37c-4b73-b8af-9c62897f254d -->

**Done when** your folder holds `orders.csv` with a header and six data rows: four distinct source records, the first one delivered twice, and one row whose amount is the word `NOTANUMBER`.

Save as `orders.csv` in your `record-id-capstone` folder:

```csv
source_tx_id,source_id,source_date,merchant_id,amount,currency,buyer
tx-101,src-42,2026-01-15T10:00:00,merch-1,1200.00,GHS,"Smith, John"
tx-102,src-42,2026-01-15T10:00:01,merch-1,800.00,GHS,Adaeze Obi
tx-103,src-77,2026-01-15T10:00:02,merch-2,1500.00,USD,Bola Ade
tx-101,src-42,2026-01-15T10:00:00,merch-1,1200.00,GHS,"Smith, John"
tx-104,src-78,2026-01-15T10:00:03,merch-2,250.00,USD,Chidi Eze
tx-bad,src-99,2026-01-15T10:00:04,merch-9,NOTANUMBER,USD,Bad Row
```

Predict before Step 2: the second `tx-101` line is a duplicate delivery of the first. Its generated id will differ; its source hash will not. The `tx-bad` row parses as seven fields and fails only at the amount.

## Step 2: stream, parse and name every row
<!-- bite: 5c963759-2bb0-496a-ac4e-c5db53c8ed10 -->

**Step 2** — save as `RecordIngest.java`, compile with `javac -Xlint:all -d out RecordIngest.java`, and run with `java -cp out RecordIngest orders.csv`. Predict the summary line first: rowsRead $6$, and the bad row makes parsed $5$.

```java
import java.io.BufferedReader;
import java.io.IOException;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.List;
import java.util.Set;
import java.util.function.LongSupplier;

public class RecordIngest {
    static class SnowflakeGenerator {
        private static final long EPOCH = 1577836800000L;
        private long lastTimestamp = -1;
        private long sequence = 0;
        private final long workerId;
        private final LongSupplier clock;

        SnowflakeGenerator(long workerId, LongSupplier clock) {
            this.workerId = workerId;
            this.clock = clock;
        }

        synchronized long nextId() {
            long now = clock.getAsLong();
            if (now < lastTimestamp) {
                throw new IllegalStateException("clock moved backwards by " + (lastTimestamp - now) + " ms; refusing to generate");
            }
            if (now == lastTimestamp) {
                sequence = (sequence + 1) & 0xFFFL;
                if (sequence == 0) {
                    now = waitNextMillis(lastTimestamp);
                }
            } else {
                sequence = 0;
            }
            lastTimestamp = now;
            return ((now - EPOCH) << 22) | (workerId << 12) | sequence;
        }

        private long waitNextMillis(long last) {
            long now = clock.getAsLong();
            while (now <= last) now = clock.getAsLong();
            return now;
        }
    }

    static String[] splitCsv(String line) {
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

    static String computeHash(String sourceTxId, String sourceId, String sourceDate) {
        String input = sourceTxId + "|" + sourceId + "|" + sourceDate;
        try {
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(input.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(hash);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    public static void main(String[] args) throws IOException {
        Path file = Path.of(args.length > 0 ? args[0] : "orders.csv");
        long fixedNow = 1767225600000L;
        SnowflakeGenerator generator = new SnowflakeGenerator(7, () -> fixedNow);
        Set<String> seenHashes = new HashSet<>();
        Set<Long> generatedIds = new HashSet<>();
        int rowsRead = 0;
        int parsed = 0;
        int bad = 0;
        try (BufferedReader reader = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
            String header = reader.readLine();
            System.out.println("header: " + header);
            String line;
            while ((line = reader.readLine()) != null) {
                rowsRead++;
                String[] f = splitCsv(line);
                if (f.length != 7) {
                    bad++;
                    System.out.println("bad row fields=" + f.length + " line=" + line);
                    continue;
                }
                BigDecimal amount;
                try {
                    amount = new BigDecimal(f[4]);
                } catch (NumberFormatException e) {
                    bad++;
                    System.out.println("bad row amount=" + f[4] + " -> " + e.getClass().getSimpleName());
                    continue;
                }
                String hash = computeHash(f[0], f[1], f[2]);
                long id = generator.nextId();
                generatedIds.add(id);
                seenHashes.add(hash);
                parsed++;
                System.out.println("parsed " + f[0] + " buyer=" + f[6] + " merchant=" + f[3]
                        + " amount=" + amount + " currency=" + f[5]
                        + " hash=" + hash + " generatedId=" + id);
            }
        }
        System.out.println("summary rowsRead=" + rowsRead + " parsed=" + parsed
                + " distinctHashes=" + seenHashes.size() + " generatedIdsDistinct=" + generatedIds.size() + " bad=" + bad);
    }
}
```

The production wiring differs in one line — `new SnowflakeGenerator(7, System::currentTimeMillis)` — and that line is a labelled fragment here: it was not run, because the fixed injected clock is what makes the ids below reproducible digit for digit.

## Step 2: what it printed
<!-- bite: a93ef085-0509-4378-89f7-be283e588e46 -->

The run printed the header, then five parsed lines. The first was `parsed tx-101 buyer=Smith, John merchant=merch-1 amount=1200.00 currency=GHS hash=b6595bf1a50695844123faf74817147c56983a53084cc19b5afe50e3cbd649bf generatedId=794354201395228672` — the quoted buyer intact as one field, the hash $64$ hex characters, the id ending sequence $0$ under the fixed clock. The duplicate `tx-101` line later printed the **same** hash with generated id `794354201395228675`. The bad row printed `bad row amount=NOTANUMBER -> NumberFormatException`.

The summary line was: `summary rowsRead=6 parsed=5 distinctHashes=4 generatedIdsDistinct=5 bad=1`.

**Done when** your run shows the quoted buyer intact, the duplicate delivery carrying the identical hash under a different generated id, the bad row refused by name, and the summary counts $6, 5, 4, 5, 1$ in that order.

## Seeing the pipeline so far
<!-- bite: 4f4b2814-988b-45b4-b797-d5795e9b9539 -->

Ingest and naming in one picture, with the run's counts. The counts are measured from the run above and asserted in the diagram script; nothing here is a timing.

![Capstone ingest pipeline from the run: six data rows are read line by line from the CSV file, five parse with the quoted buyer Smith comma John intact while one bad amount row is refused and counted, every parsed row is named with a Snowflake shaped generated id and a SHA-256 source hash, and the summary counts are parsed 5, distinct hashes 4, distinct ids 5, bad 1](images/java-capstone-pipeline.svg)

## Step 3: predict the two name counts
<!-- bite: b27e0d8a-2cee-4a55-afe4-5f0592375dc4 -->

Why are there $5$ generated ids but only $4$ hashes, when both counters saw the same five parsed rows? One step at a time: parsed rows $= 5$. One of those rows is a redelivery of `tx-101`, so distinct source records $= 5 - 1 = 4$. The hash is a pure function of the source fields, so the redelivery recomputes hash number $4$ — distinct hashes $= \mathbf{4}$. The generated id is minted fresh per delivery and the sequence guarantees a new value inside the millisecond, so distinct generated ids $= \mathbf{5}$. Two counters, two different questions: *how many deliveries?* and *how many distinct records?* The store in the next lesson is built on exactly that gap.

## Your project so far
<!-- bite: ae38870c-af01-4177-84ce-076f96c90cd2 -->

```text
record-id-capstone/
├── orders.csv ← the order fixture: header plus six data rows, printed in Step 1
└── RecordIngest.java ← streams the file, parses with quote tracking, mints ids and hashes, run in Step 2
```

## The Java in this lesson
<!-- bite: 958157fa-49a4-49ca-b3e8-db15745abf84 -->

1. **Fixture, created**: `orders.csv` as printed — $7$ columns, the quoted buyer, the duplicate delivery and the bad amount all placed on purpose.
2. **Ingest and naming, run**: `RecordIngest` compiled warning-free under `javac -Xlint:all` and printed $5$ parsed rows with intact quoted field, $5$ distinct generated ids, $4$ distinct hashes, $1$ bad row refused with `NumberFormatException` named.
3. **Deterministic ids, by injection**: the fixed clock made the printed ids reproducible; the system-clock wiring is the labelled fragment named in Step 2, and the backwards-clock refusal itself is proven in the harness in Capstone 3.

## Common pitfalls and traps
<!-- bite: e383e6c3-590d-427e-aa61-6bbb92acfa02 -->

1. **Splitting on every comma.** The quoted buyer shifts every later field by one and the failure surfaces as an amount error far from its cause; track quote state.
2. **Asking the generated id to recognise duplicates.** It changes per delivery by design; the source hash is the duplicate detector, the id is not.
3. **Reading the whole file into memory.** Streaming keeps one line resident; a list spends a record object per row, forever, for no parsing benefit.
4. **Coercing a bad amount.** `NOTANUMBER` must be refused and counted at the boundary — a silent zero or a shifted column is worse than a loud bad-row line.

## Common pitfalls and traps: continued
<!-- bite: 57a32b5e-5c72-49cd-8f53-ced7c6e572fe -->

5. **Trusting a hardcoded timestamp field count.** The parser checks $7$ fields per row and counts violations; a header change upstream becomes a counted refusal, not a silent misread.
6. **Losing the duplicate in the summary.** If your summary prints only parsed rows, the redelivery hides in plain sight; distinct hashes beside distinct ids is what makes it visible.

## Check your understanding
<!-- bite: 17098aa6-bd07-4db4-91d8-94896feb3961 -->

Try each one before you open the answer.

1. <!-- q: exact id="a3901817" answer="5" -->
   `orders.csv` holds six data rows and one has the amount `NOTANUMBER`. Type how many rows parse.

   <details><summary>Answer</summary>

   $5$. One step at a time: data rows $= 6$; bad rows refused $= 1$; parsed $= 6 - 1 = \mathbf{5}$ — the run's summary line.

   </details>

2. <!-- q: mcq id="62f8ff99" -->
   The line `"Smith, John",merch-1,1200.00` is split naively after removing quotes. What happens?

   - [ ] Three fields, first field `Smith, John`
   - [x] Four fields — the comma inside the quotes splits, shifting every later field by one
   - [ ] The row is rejected as malformed before parsing

   <details><summary>Answer</summary>

   Four fields. Removing quotes first guarantees the in-name comma splits; quote tracking instead keeps `Smith, John` as one field — the parser in Step 2.

   </details>

3. <!-- q: gap id="446c5b22" answers="64" -->
   A SHA-256 digest printed as hex has ___ characters.

   <details><summary>Answer</summary>

   $64$. One step at a time: SHA-256 produces $32$ bytes; two hex characters per byte; $32 \times 2 = \mathbf{64}$ — the length printed for every hash in the run.

   </details>

4. <!-- q: open id="57f053de" -->
   A re-run inserts its records again with freshly generated ids and duplicates slip through. In this stage's terms, why can the generated id not catch this, and what does?

   <details><summary>Answer</summary>

   Model answer: the generated id is minted fresh per delivery, so the re-run's rows match nothing — a surrogate carries no source identity. The source hash does: it is a deterministic function of the identifying fields, so the same source record recomputes the same $64$-character value on every delivery, and a store keyed on that hash recognises the duplicate. That store is the next lesson.

   </details>

5. <!-- q: mcq id="9db1a968" -->
   Why does the teaching run inject a fixed clock instead of reading the system clock?

   - [ ] The system clock is too slow for five rows
   - [x] So the generated ids are reproducible digit for digit, and the backwards-clock guard can be tested by winding a fake clock
   - [ ] Snowflake ids are illegal under a real clock

   <details><summary>Answer</summary>

   Reproducibility and testability. With a fixed clock the ids are the same on every run (`794354201395228672` and its successors), and an injected clock can be wound backwards on purpose to prove the generator refuses — the harness in Capstone 3 does exactly that.

   </details>

6. <!-- q: exact id="772c152e" answer="5" -->
   Five rows parse, one of them a redelivery of another. Type the number of distinct generated ids from a Snowflake-shaped generator under a fixed clock.

   <details><summary>Answer</summary>

   $5$. One step at a time: the sequence mints a fresh value per delivery inside the millisecond; five deliveries give five sequence values; distinct generated ids $= \mathbf{5}$ — while distinct hashes are $4$, the gap Step 3 explains.

   </details>

## Check your understanding: worked problems
<!-- bite: 292a9c50-51e3-4a43-a711-5bc852979b02 -->

1. <!-- q: exact id="3bd18476" answer="7" -->
   A file holds eight data rows; one has five fields instead of seven and one amount is not numeric. Type how many rows parse.

   <details><summary>Answer</summary>

   $7$. One step at a time: rows $= 8$; refused $= 2$ (one field-count, one amount); parsed $= 8 - 2 = \mathbf{7}$ — both refusal paths in Step 2's programme apply.

   </details>

2. <!-- q: exact id="19a00278" answer="4" -->
   Six deliveries parse: record A twice, record B twice, record C once, record D once. Type the number of distinct source hashes.

   <details><summary>Answer</summary>

   $4$. One step at a time: deliveries $= 6$; the hash is a pure function of the source fields, so A contributes one distinct value and B one; distinct hashes $= 2 + 1 + 1 = \mathbf{4}$ — against six distinct generated ids.

   </details>

3. <!-- q: mcq id="6f9c5647" -->
   Under a fixed clock, a Snowflake generator has minted $4096$ ids in one millisecond on one worker. What does the next call do?

   - [ ] Wraps the sequence to $0$ and mints anyway
   - [x] Waits for the next millisecond, because ids `0`–`4095` are taken — $2^{12} = 4096$ values exist
   - [ ] Throws a backwards-clock refusal

   <details><summary>Answer</summary>

   Waits. The $12$-bit sequence holds $2^{12} = 4096$ values; exhausting them in one millisecond forces `waitNextMillis`, while a *backwards* clock is the separate refusal path.

   </details>

4. <!-- q: open id="2abd895f" -->
   A parsed row's amount field reads `GHS` instead of a number, because an upstream file added a comma inside an unquoted name. State the boundary behaviour this stage gives that row, and why it beats storing it.

   <details><summary>Answer</summary>

   Model answer: the row is refused at the amount parse, counted in `bad`, and printed by name — nothing is stored under a shifted column layout. Storing it would put a currency code where a `BigDecimal` belongs (or a name fragment where a currency belongs), corrupting every downstream sum silently; the quote-tracking parser prevents the shift itself, and the bad-row counter catches what prevention misses.

   </details>

## Practice, not just theory
<!-- bite: 474b644e-3bb5-495c-b1b3-29d32c7ec0d4 -->

1. Add a second bad row to your copy of the fixture — a line with six fields — and predict the new summary counts in a comment before running.
2. Change the worker id from $7$ to $9$ and print how the generated ids change; state which bits moved and which stayed.
3. Feed the programme a file whose quoted buyer contains two commas (`"Smith, John, Jr."`) and print the field count and buyer value.

**Done when** your predicted counts match your run, the worker change is explained in bits, and the two-comma buyer still arrives as one intact field.

## Tradeoffs, limits and extensions
<!-- bite: 428759f2-8a65-4cde-882f-3c4b43412d8d -->

Run here: the fixture, the parser, the generator with its injected clock, the hash, and the five summary counts. Labelled fragment: the system-clock wiring line. Deliberately out of scope here: storing anything (next lesson), the broker shapes from section 06's first lessons, and escaped quotes inside quoted fields, where the simple quote tracker differs from a full RFC-style parser — named in Practice and in the pitfalls rather than smoothed over. The tradeoff at the centre is the originals': a fresh surrogate id buys coordination-free uniqueness per delivery at the price of carrying no source identity, which is why the deterministic hash exists beside it.

## Before moving on
<!-- bite: db11a8ce-b99c-4407-bf75-0207855d86a7 -->

Five deliveries now carry five generated ids and four hashes, and the bad row is counted instead of stored. The names are right; the remaining question is what happens when the same named records arrive again at a store — which is the whole point of computing the hash in the first place.

**Next:** [[languages/01-java/06-applied-systems/06-capstone-2-store-idempotently-and-package|06 — Capstone 2: Store Idempotently and Package It]] (section 06 — Applied Systems).

## Related
<!-- bite: afde1ffa-1d97-4158-9154-6741d414c264 -->

- [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]] — the generator shapes and birthday arithmetic behind Step 2
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — streaming, chunking and the quoted-comma failure this stage inherits
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]] — at-least-once delivery is why duplicate deliveries must be expected, not feared

## About this lesson
<!-- bite: 411cbd55-282e-461a-89f9-25be3252ad2a -->

- **Source:** the SIWES `record-id-generator-java` spine (streaming ingestion, generated ids, business-key hash), assembled here as the capstone's first stage on a stated contract. No project files are printed; the lesson builds its own fixture and programme.
- **Run-verified:** `orders.csv` created as printed; `RecordIngest` compiled with `javac -Xlint:all -d out` (no warnings) and run as `java -cp out RecordIngest orders.csv` — header echoed, $5$ parsed rows with the quoted buyer `Smith, John` intact, first hash `b6595bf1…649bf` at length $64$, generated ids `794354201395228672` upwards under the injected fixed clock, duplicate delivery recomputing the identical hash under a fresh id, bad row refused (`NumberFormatException` on `NOTANUMBER`), summary `rowsRead=6 parsed=5 distinctHashes=4 generatedIdsDistinct=5 bad=1`. The picture's counts are asserted by `scripts/diagrams/java_course.py` from that run.
- **Fragments and not run:** the one-line production clock wiring (`System::currentTimeMillis`) — labelled in Step 2, not executed; escaped-quote CSV handling beyond the simple tracker — named as a limit, exercised only as a Practice prediction.
- **Level:** Intermediate (assembly stage on taught shapes). **Covers:** the capstone contract, streaming and quote-tracking parse, Snowflake-shaped naming with an injected clock, deterministic SHA-256 source hashing, duplicate-delivery semantics, and bad-row refusal with counts.
