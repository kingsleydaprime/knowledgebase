---
id: e098501c-fa45-4fd1-8bbd-ee7a3e456942
---

# ID Generation & Idempotency

**Generating IDs is choosing, for every record, a name that will not collide, will not leak order you do not want, and — for idempotency — will recognise the same source record when it arrives a second time.**

## Before you start
<!-- bite: 9b7980f2-7434-4507-9092-706f4191b4bc -->

You need [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|01 — JDBC & Data Modeling]] for the surrogate/business-key split and the clustered-index cost of a random primary key, and [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|01 — Messaging with RabbitMQ]] for at-least-once delivery, the reason a consumer must survive seeing the same record twice. Everything below is plain `javac`/`java` standard library — `SecureRandom`, `MessageDigest`, sets — no external jar anywhere in this lesson.

After this lesson you will be able to:

1. Compute expected collisions $E = \frac{n^2}{2k}$ by hand for a stated space $k$ and workload $n$, and locate the $\sqrt{k}$ wall before it locates you.
2. Generate 12-digit random ids with a retry-and-dedup discipline, a Snowflake-shaped id (timestamp, worker, sequence) with a backwards-clock guard, and a UUIDv7-shaped sortable id — all run below.
3. Make a pipeline idempotent with a deterministic business-key hash on a unique constraint, so a re-run is a handled no-op, not a double insert.

Study route: the generator first, then the birthday numbers worked step by step, both generator programmes, the comparison table, and idempotency last.

## What ID generation is
<!-- bite: 7cc6ceca-1375-41a0-a911-147b533422b2 -->

What should a record be called? A name that never collides with another record's, doesn't give away the order records were made in, and stays the same when the same source record arrives twice. That last part is what makes a retry safe.

## Generating unique IDs
<!-- bite: 14a6725e-3d3b-4182-a8ea-fa09d678b4ee -->

The last lesson ended with a broker that happily delivers the same message twice. Twice-delivered work needs names that tell the truth: is this the same record again, or a new one? The pipeline's own generator, `SecureRandom`-driven over ten digits, twelve at a time.

## Generating unique IDs: the generator
<!-- bite: 3ce4e71d-b70b-4a7e-b571-145f52f84f89 -->

```java
public class IdGeneratorService {
    private static final String DIGITS = "0123456789";
    private final SecureRandom random = new SecureRandom();   // cryptographically strong — unpredictable, unlike Random

    public String generate() {
        StringBuilder sb = new StringBuilder(12);
        for (int i = 0; i < 12; i++) sb.append(DIGITS.charAt(random.nextInt(DIGITS.length())));
        return sb.toString();
    }
}
```

Random looks simple. The question this lesson answers with arithmetic is: simple *until how many rows*?

## Think of it like this
<!-- bite: 21660a65-e1b4-4bee-9eed-72c3b787e46f -->

Think of generating an ID as pulling a numbered ticket from a huge roll. There are $k$ tickets on the roll and you pull $n$ of them. Almost everybody's intuition says trouble starts when $n$ gets near $k$ — when the roll is nearly used up. The truth is stranger: trouble starts around $\sqrt{k}$, far earlier, because every pair of tickets is another chance to match. With a million tickets on the roll, the danger zone is not a million pulls. It is a thousand.

**Where the analogy stops working.** Tickets on a roll are pulled without replacement; generated ids are pulled *with* replacement, from a space that never shrinks. And a collision is not the end of the world — it is a rejected insert you can retry — *provided* something catches it: a unique constraint, or a dedup set, or a business-key hash. The maths tells you how often the catch must fire; the design must make sure it can.

## Where we stopped
<!-- bite: 2185b0cb-01a7-4016-989e-3bb046d0f49c -->

**Source:** `record-id-generator-java/learning/07-id-generation-and-idempotency.md`. This is project-grounded material: the 12-digit `SecureRandom` generator, the retry loop, the in-memory dedup sets and the `source_hash` business key below are the record-id-generator design, with the direct-debit-sandbox's double-charge stakes named in Seen in the wild. No project tree appears: the lesson prints and runs scratch programmes (`IdGeneratorCheck`, `SnowflakeCheck`) that implement the lesson's own shapes, including the table's Snowflake and UUIDv7 rows, rather than project files. Run status: collision numbers are computed and asserted in the diagram script; both programmes were compiled and run with plain `javac -Xlint:all`; the MySQL `INSERT IGNORE` and index statements are labelled fragments (the projects' dialect), with the dedup *logic* run over fakes.

## Terms used in ID generation
<!-- bite: 91a2cc35-c691-4eb0-8a7e-66bf96db214e -->

1. **Collision space ($k$)**: The number of distinct values a generator can produce. Twelve decimal digits give $k = 10^{12}$; a $128$-bit id gives $k = 2^{128}$.
2. **Birthday bound**: The counterintuitive threshold where collisions become likely: not near $k$ ids, but near $\sqrt{k}$. Expected collisions across a whole set of $n$ ids are approximately $E = \frac{n^2}{2k}$.
3. **Surrogate key / business key**: The split from [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]]: a compact generated primary key for internal identity, plus a separate business identifier (here a content hash) with its own unique constraint purely for deduplication. Two concerns, two columns.

## Terms used in ID generation: continued
<!-- bite: 335d816a-300a-4369-b76d-6de578add41e -->

4. **Snowflake id**: Twitter's $64$-bit shape: $41$ bits of millisecond timestamp, $10$ bits of worker id, $12$ bits of per-millisecond sequence — sortable, numeric, coordination-free across machines via the worker bits, $4096$ ids per millisecond per worker.
5. **Idempotent**: A pipeline is idempotent if running it once or a hundred times against the same input produces the same end state. Deliberately re-running after a crash is then boring instead of catastrophic.
6. **Bloom filter**: A compact probabilistic set that can false-positive ("seen" when it hasn't — a harmless extra regeneration) but never false-negative. For dedup, that is the safe direction of wrong, at roughly $50\times$ less memory than exact tracking (the projects' figure, labelled as theirs).

**Done when** each term can be pointed at below — the bound in the worked numbers, the Snowflake bits unpacked by the run, idempotency counted over fakes.

## The birthday paradox — when collisions actually become likely
<!-- bite: 7a2aa19c-e8f2-4705-ab18-871042f67e34 -->

With $k$ possible values and $n$ generated IDs, the expected number of collisions across the whole set is approximately $E = \frac{n^2}{2k}$. The counterintuitive part: collisions become non-negligible once $n$ approaches $\sqrt{k}$, not $k$ itself.

For 12 random decimal digits ($k = 10^{12}$), the 50%-per-insert collision threshold is reached around $\sqrt{10^{12}} \approx 1{,}000{,}000$ rows — comfortably past a typical single load of a few million rows, where the expected collision count stays in the low tens, cheaply absorbed by a retry loop:

```java
int attempts = 0;
while (attempts < 3) {
    try {
        entity.setId(idGenerator.generate());
        repository.save(entity);
        return;
    } catch (SQLIntegrityConstraintViolationException e) {
        attempts++;   // retry with a freshly generated ID
    }
}
```

## The birthday paradox: dedup without a database round-trip
<!-- bite: d57ec6f3-ba8b-4002-a57f-463b03159891 -->

**In-memory dedup for bulk loads with no DB round-trip** (used when the unique index is dropped for load speed — see [[languages/01-java/06-applied-systems/03-batch-processing-and-performance]]): track generated IDs in a set before they ever reach the DB.

```java
// Single-threaded
Set<Long> usedIds = new HashSet<>(8_000_000);
String id = idGenerator.generate();
while (!usedIds.add(Long.parseLong(id))) id = idGenerator.generate();   // add() returns false if already present

// Shared across multiple consumer threads
Set<Long> usedIds = ConcurrentHashMap.newKeySet(8_000_000);   // thread-safe add() — see 04-concurrency-and-the-jvm
```

At scale, a `HashSet<Long>` of several million boxed longs costs hundreds of MB. A **Bloom filter** (e.g. Guava) trades exactness for ~50x less memory — it can false-positive (says "seen" when it hasn't, triggering a harmless extra regeneration) but never false-negatives, which is exactly the failure mode you want for ID dedup.

## The birthday bound: the numbers, worked
<!-- bite: 32c2078e-1f63-49fb-8630-1cfc7a49d068 -->

The formula states it in words first: *the expected number of collisions is the square of how many ids you generate, divided by twice the size of the space.* Now the cases, one operation per line. These are computed here and asserted in the diagram script — not measured from any generator run.

**Case 1 — the project's 12 digits at a million ids.** Formula: $E = \frac{n^2}{2k}$. We know: $n = 1{,}000{,}000$, $k = 10^{12}$. We want: $E = ?$

$$\begin{aligned}
E &= \frac{n^2}{2k} &&\text{the formula} \\
E &= \frac{(10^6)^2}{2 \times 10^{12}} &&\text{put the values in} \\
E &= \frac{10^{12}}{2 \times 10^{12}} &&\text{square the count} \\
E &= \frac{1}{2} &&\text{divide top and bottom by } 10^{12} \\
E &= \mathbf{0.5} &&\text{half an expected collision}
\end{aligned}$$

**Case 2 — the same space at three million ids** ($n = 3 \times 10^6$): $n^2 = 9 \times 10^{12}$; $2k = 2 \times 10^{12}$; $E = \frac{9 \times 10^{12}}{2 \times 10^{12}} = \mathbf{4.5}$ expected collisions — "low tens" territory even flattered generously, and each one is a cheap retry or a dedup-set regeneration. The wall $\sqrt{k} = \sqrt{10^{12}} = 10^6$ is exactly Case 1's $n$: at the square-root bound, $E \approx 0.5$ by construction.

## Seeing the birthday numbers
<!-- bite: bc5e54c4-ea45-4a67-a922-c54b63291df5 -->

The computed cases in one picture, asserted in the diagram script before drawing. The generator runs below then measure distinctness directly, beside these expectations.

![ID collision expectations computed from the birthday formula: a 4 digit space reaches half an expected collision at 100 ids and 50 expected collisions at 1000 ids, a 12 digit space reaches half an expected collision at one million ids and 4.5 at three million, and a 128 bit space stays near zero even at a trillion ids](../images/java-id-collision-curves.svg)

## The birthday bound: the narrow suffix and the wide space
<!-- bite: 0f61132e-72ee-415e-830d-b7aae0493777 -->

**Case 3 — a narrow timestamp suffix, 4 digits** ($k = 10^4$, $\sqrt{k} = 100$): at $n = 100$, $E = \frac{100^2}{2 \times 10^4} = \frac{10^4}{2 \times 10^4} = \mathbf{0.5}$. At $n = 1000$: $E = \frac{10^6}{2 \times 10^4} = \mathbf{50}$ expected collisions. At $n = 200$: $E = \frac{4 \times 10^4}{2 \times 10^4} = \mathbf{2}$. A daily-volume suffix that looked "plenty" is colliding constantly within hundreds of rows.

**Case 4 — 128 bits, a trillion ids** ($n = 10^{12}$, $k = 2^{128} \approx 3.4 \times 10^{38}$): $E = \frac{10^{24}}{2 \times 3.4 \times 10^{38}} \approx \mathbf{1.47 \times 10^{-15}}$ — effectively never, which is the UUID rows' whole promise, bought with width instead of coordination.

## Worked example 1: the 12-digit generator, dedup and hash, run
<!-- bite: ff8cde07-cb9c-40e8-aed3-3f8614735f6b -->

**Step 1** — save as `IdGeneratorCheck.java` and run it. The project's generator verbatim in shape, plus the dedup set in both forms the lesson teaches, plus the `source_hash` computation from the idempotency bite below. The generated digit strings themselves are random — predict their *properties* (length $12$, all digits, fresh in the set, hash length $64$, same input same hash), not their values.

```java
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

public class IdGeneratorCheck {
    static class IdGeneratorService {
        private static final String DIGITS = "0123456789";
        private final SecureRandom random = new SecureRandom();

        public String generate() {
            StringBuilder sb = new StringBuilder(12);
            for (int i = 0; i < 12; i++) sb.append(DIGITS.charAt(random.nextInt(DIGITS.length())));
            return sb.toString();
        }
    }

    static String computeHash(String sourceTransId, String sourceId, String sourceDateCreated) {
        String input = sourceTransId + "|" + sourceId + "|" + sourceDateCreated;
        try {
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(input.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(hash);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    public static void main(String[] args) {
        IdGeneratorService generator = new IdGeneratorService();

        Set<String> usedIds = new HashSet<>(8_000_000);
        for (int i = 0; i < 5; i++) {
            String id = generator.generate();
            boolean fresh = usedIds.add(id);
            System.out.println("generated " + id + " length=" + id.length() + " allDigits=" + id.chars().allMatch(Character::isDigit) + " fresh=" + fresh);
        }

        Set<String> shared = ConcurrentHashMap.newKeySet();
        String sharedId = generator.generate();
        System.out.println("shared set add first=" + shared.add(sharedId) + " add same again=" + shared.add(sharedId) + " size=" + shared.size());

        String h1 = computeHash("src-tx-1", "src-42", "2026-01-15T10:00:00");
        String h2 = computeHash("src-tx-1", "src-42", "2026-01-15T10:00:00");
        String h3 = computeHash("src-tx-1", "src-42", "2026-01-15T10:00:01");
        System.out.println("hash same input again equal=" + h1.equals(h2) + " length=" + h1.length());
        System.out.println("hash one second later differs=" + !h1.equals(h3));

        Set<String> appliedHashes = new HashSet<>();
        String[] rerun = { h1, h2, h3 };
        int applied = 0;
        int skipped = 0;
        for (String h : rerun) {
            if (appliedHashes.add(h)) applied++;
            else skipped++;
        }
        System.out.println("idempotent rerun over 3 deliveries: applied=" + applied + " skippedDuplicates=" + skipped);
    }
}
```

Note the middle hash lines: `h2` re-hashes the original input (the same source record arriving again) and must equal `h1`; `h3` changes one input field by one second and must differ. That equality pair is the entire idempotency mechanism in miniature.

## Worked example 1: what it printed
<!-- bite: 03fb76a4-7fc7-4edc-a07e-699e9b23a120 -->

One run printed five lines of the shape `generated 973435820105 length=12 allDigits=true fresh=true` — your five values will differ (that is `SecureRandom` doing its job); the three properties per line are the contract: length $12$, every character a digit, and fresh in the dedup set. Then `shared set add first=true add same again=false size=1` — the concurrent set refusing the duplicate add, the bulk-load dedup shape from the birthday bite. Hash lines: `hash same input again equal=true length=64` (SHA-256 hex is $64$ characters, and the same source record re-hashed is bit-identical) and `hash one second later differs=true`. Finally `idempotent rerun over 3 deliveries: applied=2 skippedDuplicates=1` — three deliveries of two distinct records applied exactly twice, the duplicate recognised by its hash and skipped.

**Done when** your run shows length $12$ and all-digits on every generated line, the shared-set add refusing its duplicate, hash equality for the same input at length $64$, and the rerun counters at applied $2$, skipped $1$.

## Worked example 2: Snowflake and UUIDv7 shapes, run
<!-- bite: 084ac46c-3276-440d-854d-380c26ca6e5f -->

**Step 2** — save as `SnowflakeCheck.java` and run it. This implements the comparison table's Snowflake row (the originals *compare* strategies; the implementation here is this lesson's worked build of that row) with an injected clock, so the backwards-clock guard can be triggered on purpose. Then a UUIDv7-shaped constructor over `java.util.UUID` bits: $48$-bit millisecond prefix, version nibble $7$, variant bits set, random tail. Predict: distinct count, increasing order, and the guard's refusal message.

```java
import java.security.SecureRandom;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import java.util.function.LongSupplier;

public class SnowflakeCheck {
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

    static UUID uuidV7(long millis, SecureRandom random) {
        long msb = (millis & 0xFFFF_FFFF_FFFFL) << 16;
        msb |= 0x7L << 12;
        msb |= (long) (random.nextInt() & 0xFFF);
        long lsb = 0x8000_0000_0000_0000L | (random.nextLong() & 0x3FFF_FFFF_FFFF_FFFFL);
        return new UUID(msb, lsb);
    }

    public static void main(String[] args) {
        long[] fakeClock = { 1767225600000L };
        SnowflakeGenerator snowflake = new SnowflakeGenerator(7, () -> fakeClock[0]);

        Set<Long> ids = new HashSet<>();
        boolean increasing = true;
        long previous = -1;
        for (int i = 0; i < 10000; i++) {
            long id = snowflake.nextId();
            ids.add(id);
            if (id <= previous) increasing = false;
            previous = id;
            if (i % 1000 == 999) fakeClock[0] += 2;
        }
        System.out.println("snowflake generated 10000 ids, distinct=" + ids.size() + " strictlyIncreasing=" + increasing);

        long sample = ids.iterator().next();
        System.out.println("sample id bits: timestamp=" + (sample >>> 22) + " worker=" + ((sample >>> 12) & 0x3FF) + " sequence=" + (sample & 0xFFF));

        fakeClock[0] -= 5000;
        try {
            snowflake.nextId();
            System.out.println("clock backwards: unexpectedly generated");
        } catch (IllegalStateException e) {
            System.out.println("clock backwards guard -> " + e.getMessage());
        }

        SecureRandom random = new SecureRandom();
        Set<UUID> uuids = new HashSet<>();
        UUID previousUuid = null;
        boolean sortable = true;
        long base = 1767225600000L;
        for (int i = 0; i < 1000; i++) {
            UUID u = uuidV7(base + i, random);
            uuids.add(u);
            if (previousUuid != null && u.toString().compareTo(previousUuid.toString()) <= 0) sortable = false;
            previousUuid = u;
        }
        System.out.println("uuidv7 generated 1000, distinct=" + uuids.size() + " lexicographicallySortableByMs=" + sortable);
        System.out.println("uuidv7 sample=" + uuidV7(base, random) + " version=" + uuidV7(base, random).version());
    }
}
```

## Worked example 2: what it printed
<!-- bite: aef5861e-0801-445c-85d6-398cc25c3a86 -->

It printed `snowflake generated 10000 ids, distinct=10000 strictlyIncreasing=true` — ten thousand generated, ten thousand distinct, every id greater than its predecessor, worker bits wearing $7$ in the unpacked sample (`worker=7`). Then the guard fired on purpose: `clock backwards guard -> clock moved backwards by 4998 ms; refusing to generate` — the injected clock was wound back $5000$ ms from its advanced position, and the generator refused rather than minting duplicate or out-of-order ids. (The exact millisecond figure depends on where the fake clock had advanced to; the refusal is the contract.) UUIDv7 shape: `uuidv7 generated 1000, distinct=1000 lexicographicallySortableByMs=true`, and a sample ending `version=7` — the time-ordered prefix doing the sorting the random v4 cannot.

**Done when** your run shows $10000$ distinct increasing Snowflake ids, the backwards-clock refusal, and $1000$ distinct sortable UUIDv7 shapes reporting version $7$.

## Seeing the collision curves, with the runs beside them
<!-- bite: d239cbb9-fca2-4fc2-945a-53c0987d20e2 -->

Read the picture in "Seeing the birthday numbers" again now, with the runs in hand: the computed curves predicted *where* collisions should appear ($E = 0.5$ at the $\sqrt{k}$ wall for both digit spaces, $50$ for the narrow suffix at a thousand ids), and the two programmes just measured the generators that live on those curves — $10000$ distinct Snowflake ids where the sequence makes collisions impossible by construction, $1000$ distinct sortable UUIDv7 shapes where $128$ bits of width make $E \approx 1.47 \times 10^{-15}$ at a trillion ids. Expectation first, measurement second, construction third: that ordering is the lesson.

## Comparing ID strategies
<!-- bite: 7f3cd84b-364c-40f0-a8f3-c10e319addbb -->

| Strategy | Collision space | Sortable | Notes |
|---|---|---|---|
| Pure random digits | Large (10ⁿ) | No | Simple; fine below the √k threshold |
| Timestamp prefix + random suffix | Small — bounded by the suffix width | Yes | Sorts chronologically, but the random part must be wide enough for daily/monthly volume or collisions start almost immediately |
| UUID v4 | 2¹²⁸ — negligible | No | Universal, zero coordination — but fully random, so as an indexed/PK column it causes the clustered-index page-split problem in [[languages/01-java/04-persistence/01-jdbc-and-data-modeling]] |
| UUID v7 | 2¹²⁸ — negligible | Yes (ms timestamp prefix) | Same universality as v4, but new rows insert near the "right end" of a B-tree index instead of at random positions — the fix for v4's index-fragmentation cost |
| Snowflake (Twitter) | `[41-bit ms timestamp][10-bit worker id][12-bit sequence]` in a 64-bit long | Yes | Compact, numeric, coordination-free across machines via the worker-ID bits; 4096 IDs/ms/machine |
| ULID | 48-bit timestamp + 80-bit random, Base32 | Yes | URL-safe, same 128 bits as a UUID |
| Hash-based (deterministic) | Depends on truncation length | No | Same source data always produces the same ID — free deduplication with no retry logic, at the cost of truncation collision risk if hashed and cut short |

The general lesson in choosing between these: a timestamp-prefixed ID *looks* like a strict improvement (sortable, meaningful) but the math often runs backwards for high-volume ingestion — a narrow random suffix (say, 4 digits for daily precision) hits its own birthday-paradox threshold at a few hundred rows, while 12 fully random digits doesn't hit it until roughly a million. **Sortability and low collision risk are in tension**, and the right tradeoff depends entirely on expected volume per unit of time precision.

## Comparing ID strategies: the tension, in numbers
<!-- bite: afcd8c3c-c60f-4bf1-885e-457e4be5f863 -->

Worked through with Case 3's arithmetic: a timestamp prefix with a $4$-digit suffix has $k = 10^4$ *per timestamp unit* — the prefix buys sortability, the suffix carries all the collision risk. At $200$ ids in a unit, $E = \mathbf{2}$ expected collisions; at $1000$, $E = \mathbf{50}$. The fully random $12$-digit space at the same $1000$ ids: $E = \frac{1000^2}{2 \times 10^{12}} = \frac{10^6}{2 \times 10^{12}} = \mathbf{5 \times 10^{-7}}$ — seven orders of magnitude apart, for the price of sorting. Snowflake escapes the tension by construction rather than width: the timestamp is not a coarse prefix but $41$ millisecond bits, the worker bits partition the space across machines, and the $12$-bit sequence guarantees $2^{12} = 4096$ fresh ids inside one millisecond on one worker — collision-free by exhaustion rules, not probability, which is why Worked example 2 could promise distinctness over its $10000$ instead of expecting it.

## Idempotent pipelines
<!-- bite: 35c7a51f-cd17-451b-a86a-4c6e1a2cd066 -->

A pipeline is **idempotent** if running it once or a hundred times against the same input produces the same end state — critical because pipelines fail and get re-run.

**Making a random-PK design idempotent**: since the surrogate key changes on every attempt (it's random), it can't detect a re-run by itself. Add a **business key** — a deterministic fingerprint of the fields that identify a source record — as a secondary unique constraint:

```java
private String computeHash(Transaction t) {
    String input = t.getSourceTransId() + "|" + t.getSourceId() + "|" + t.getSourceDateCreated();
    byte[] hash = MessageDigest.getInstance("SHA-256").digest(input.getBytes(StandardCharsets.UTF_8));
    return HexFormat.of().formatHex(hash);
}
```

```sql
ALTER TABLE transactions ADD COLUMN source_hash VARCHAR(64) NOT NULL, ADD UNIQUE INDEX ux_source_hash (source_hash);
```

## Idempotent pipelines: the duplicate, handled as a no-op
<!-- bite: 44cc9de3-3d21-4e71-b3fd-ef2f044b7b09 -->

On re-run, the same source record produces the same hash, and the unique index rejects the duplicate insert — a violation that's expected and handled as a no-op, not an error:

```java
} catch (SQLIntegrityConstraintViolationException e) {
    if (e.getMessage().contains("ux_source_hash")) {
        log.info("Skipping duplicate: {}", t.getSourceTransId());   // already processed — not an error
    } else {
        attempts++;   // an actual PK collision — regenerate and retry
    }
}
```

MySQL can also absorb this at the SQL level instead of the application level: `INSERT IGNORE` silently skips a row that would violate a unique constraint (no exception thrown, batch continues), while `ON DUPLICATE KEY UPDATE` overwrites instead of skipping. `INSERT IGNORE` also silently swallows *other* kinds of errors (type mismatches, etc.), which can mask real bugs — a deliberate tradeoff, not a free lunch. The `ALTER` and `INSERT IGNORE` spellings are the projects' MySQL shapes, labelled fragments here; the hash computation and the dedup counting ran in Worked example 1.

## Idempotent pipelines: the rerun, counted
<!-- bite: 4257ad18-d31f-4a9b-a284-3aef2f6cd54c -->

Worked example 1's tail is this bite's whole design in miniature: three deliveries — record A, record A again (the redelivery, the re-run, the crash-retry), record B — produced `applied=2 skippedDuplicates=1`. The hash made the second A recognisable *before* any database round-trip, which is the same recognition the unique index on `source_hash` performs at insert time in the projects: same fingerprint, rejected insert, handled as a no-op log line instead of an error. Note what did *not* change between the two A deliveries: the surrogate id would have been freshly random both times — that is precisely why the business key, not the primary key, carries the deduplication job (the split from [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]], paid off).

## The Java in this lesson
<!-- bite: 1dcf012a-032b-46c9-824d-5c5fbc46a531 -->

1. **12-digit generator + dedup + hash, run**: `IdGeneratorCheck` printed length-$12$ all-digit fresh ids, a concurrent set refusing a duplicate add (`size=1`), a $64$-character SHA-256 hash equal for the same input and different one second later, and rerun counters applied $2$ / skipped $1$. Generated values are random by design; the properties are the contract.
2. **Snowflake + UUIDv7 shapes, run**: `SnowflakeCheck` printed $10000$ distinct strictly increasing ids (worker $7$ unpacked), the backwards-clock refusal (`clock moved backwards by 4998 ms` on that run), $1000$ distinct lexicographically sortable UUIDv7 shapes, and `version=7`.
3. **Collision maths, computed**: $E = 0.5$ at ($n = 10^6$, $k = 10^{12}$), $4.5$ at $3 \times 10^6$, $50$ at ($n = 1000$, $k = 10^4$), $\approx 1.47 \times 10^{-15}$ at ($n = 10^{12}$, $k = 2^{128}$) — asserted in `scripts/diagrams/java_course.py` before drawing.

## Common pitfalls and traps
<!-- bite: 51257453-8140-402f-894d-05258828b295 -->

1. **Sizing the suffix by intuition instead of by $\sqrt{k}$.** A $4$-digit daily suffix hits $E = 2$ expected collisions at $200$ ids in the unit; sortability bought with a narrow suffix is paid for in collisions within hundreds of rows.
2. **Asking the surrogate key to dedupe.** A random primary key changes every attempt, so it *cannot* recognise a re-run; dedup belongs to the business key/hash on its own unique constraint.
3. **Letting a Snowflake mint through a backwards clock.** Duplicate or out-of-order ids follow silently; the guard must refuse (Worked example 2 fired it on purpose).
4. **Treating `INSERT IGNORE` as free.** It also swallows type-mismatch and truncation errors, masking real bugs behind a clean batch log — deliberate tradeoff, named in the idempotency bite.

## Common pitfalls and traps: continued
<!-- bite: 1097539f-ac8f-46b4-8501-0ff1eaad8397 -->

5. **Exact dedup sets at unbounded scale.** A `HashSet` of millions of boxed longs costs hundreds of MB to save database round-trips; the Bloom filter trades exactness (never false-negative) for roughly $50\times$ less memory.
6. **Confusing "no collision observed yet" with "safe".** At $n = 100$ in a $10^{12}$ space, $E = 5 \times 10^{-9}$ — the absence of collisions in testing is arithmetic, not evidence about the million-row load.

## Check your understanding
<!-- bite: d2f87996-7f53-444b-ab62-41f043ded034 -->

Try each one before you open the answer.

1. <!-- q: exact id="a1958c32" answer="0.5" accept="1/2" -->
   $1{,}000{,}000$ ids are drawn from a $12$-digit space ($k = 10^{12}$). Type the expected number of collisions.

   <details><summary>Answer</summary>

   $0.5$. One step at a time: $E = \frac{n^2}{2k}$; $n^2 = 10^{12}$; $2k = 2 \times 10^{12}$; $E = \frac{10^{12}}{2 \times 10^{12}} = \mathbf{0.5}$ — Case 1 of the worked numbers, at the bound $\sqrt{k} = 10^6$.

   </details>

2. <!-- q: mcq id="2833847f" -->
   Why do collisions become likely near $\sqrt{k}$ ids rather than near $k$?

   - [ ] The generator repeats values because its cycle shortens
   - [x] Every pair of ids is a chance to match, and the pair count grows with $n^2$ — so the expected collisions $\frac{n^2}{2k}$ reach $\approx 0.5$ already at $n = \sqrt{k}$
   - [ ] The space shrinks as ids are handed out

   <details><summary>Answer</summary>

   Pairs, not exhaustion. $n$ ids form $\approx \frac{n^2}{2}$ pairs, each colliding with probability $\frac{1}{k}$; at $n = \sqrt{k}$ that expectation is $\frac{1}{2}$, long before the space is dented — Case 1's arithmetic.

   </details>

3. <!-- q: gap id="7060f215" answers="false-negative|never false-negative" -->
   A Bloom filter used for id dedup may say "seen" when it hasn't, but it can never commit a ___ — it never misses a value that was added.

   <details><summary>Answer</summary>

   False-negative. False positives cost one harmless regeneration; a false negative would let a duplicate through as fresh, breaking the dedup guarantee — exactly the failure mode the lesson chooses to make impossible.

   </details>

4. <!-- q: open id="447e5a83" -->
   A pipeline re-run inserts its records again with freshly generated random primary keys, and duplicates slip through. Explain, in this lesson's terms, why the primary key cannot catch this and what does.

   <details><summary>Answer</summary>

   Model answer: the surrogate key is random per attempt, so the re-run's rows carry brand-new ids that match nothing — a random key carries no identity of the source record. The catch is the business key: a deterministic hash (`source_hash`) of the identifying fields on its own unique constraint produces the *same* fingerprint for the same source record on every run, so the duplicate insert is rejected and handled as a no-op. Two concerns, two columns.

   </details>

5. <!-- q: exact id="08e31acd" answer="4096" -->
   A Snowflake worker mints ids inside one millisecond using a $12$-bit sequence. Type the maximum ids per millisecond per worker.

   <details><summary>Answer</summary>

   $4096$. One step at a time: a $12$-bit sequence takes $2^{12}$ values; $2^{12} = \mathbf{4096}$ — exhausting it within the millisecond is what forces the generator to wait for the next millisecond (or refuse, on a backwards clock).

   </details>

6. <!-- q: mcq id="ea5fe695" -->
   Which strategy escapes the sortability-vs-collision tension by construction rather than by width?

   - [ ] Timestamp prefix with a 4-digit random suffix
   - [x] Snowflake: millisecond timestamp bits plus worker bits plus a guaranteeing sequence
   - [ ] Pure random 12 digits

   <details><summary>Answer</summary>

   Snowflake. The $12$-bit sequence makes ids within a millisecond distinct by counting, the worker bits partition machines, and the timestamp keeps order — collision-free by exhaustion rules (Worked example 2: $10000$ generated, $10000$ distinct), not merely improbable.

   </details>

## Check your understanding: worked problems
<!-- bite: 284b62f8-c575-4fda-a535-4a8a7e7d439c -->

1. <!-- q: exact id="0d17c197" answer="2" -->
   $2{,}000{,}000$ ids are drawn from a $12$-digit space ($k = 10^{12}$). Type the expected number of collisions.

   <details><summary>Answer</summary>

   $2$. One step at a time: $E = \frac{n^2}{2k}$; $n^2 = (2 \times 10^6)^2 = 4 \times 10^{12}$; $2k = 2 \times 10^{12}$; $E = \frac{4 \times 10^{12}}{2 \times 10^{12}} = \mathbf{2}$.

   </details>

2. <!-- q: exact id="c9d29b7a" answer="12.5" -->
   A $4$-digit suffix space ($k = 10^4$) is used for $500$ ids in one timestamp unit. Type the expected number of collisions.

   <details><summary>Answer</summary>

   $12.5$. One step at a time: $E = \frac{n^2}{2k}$; $n^2 = 250000$; $2k = 20000$; $E = \frac{250000}{20000} = \mathbf{12.5}$ — already unusable as a primary scheme at five hundred ids, exactly the narrow-suffix trap.

   </details>

3. <!-- q: mcq id="099349f2" -->
   A table's primary key must be a $128$-bit UUID and inserts should append near the right end of the B-tree. Which version, and why?

   - [ ] v4, because random keys balance the tree best
   - [x] v7, because its millisecond timestamp prefix keeps new rows inserting near the right end instead of at random positions
   - [ ] Either — key version never affects index behaviour

   <details><summary>Answer</summary>

   v7. Both versions share the $2^{128}$ space (expected collisions $\approx 1.47 \times 10^{-15}$ even at $10^{12}$ ids), but v4's fully random keys force clustered-index page splits at random positions, while v7's time-ordered prefix appends — the fix from [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]].

   </details>

4. <!-- q: open id="a4234354" -->
   A consumer crashes after writing a batch but before acking, so the broker redelivers the whole batch. Using this lesson's idempotency design, state exactly what the second delivery does at the database and why the end state is still correct.

   <details><summary>Answer</summary>

   Model answer: each redelivered record recomputes the same `source_hash` (deterministic over its identifying fields), hits the unique index on that column, and is rejected as a duplicate — handled as a logged no-op ("Skipping duplicate"), distinct in the catch logic from a true primary-key collision, which regenerates and retries. End state: every source record applied exactly once, because identity for dedup lives in the business key, not in the freshly random surrogate ids the retry also regenerates.

   </details>

## Practice, not just theory
<!-- bite: 502528d1-a3be-438f-b563-c2671459d53b -->

1. Extend `IdGeneratorCheck` into `IdGeneratorV2Check`: generate $1000$ ids through the dedup loop and print the distinct count and the regenerations required (expect $1000$ distinct; regenerations will almost surely be $0$ — say why your space size makes that the expected outcome, with the $E$ arithmetic in a comment).
2. Compute, printed or in comments: expected collisions for your own candidate space and workload (state both numbers), and whether a retry loop, a dedup set, or a wider space is the honest fix if $E$ exceeds $1$.
3. Extend `SnowflakeCheck`'s clock guard: drive the fake clock backwards by $1$ ms, $100$ ms and $60{,}000$ ms on three fresh generators and print each refusal — then state, in a comment, whether your policy should refuse, wait, or borrow time, and what each choice risks.

**Done when** your v2 prints $1000$ distinct with the $E$ explanation, your own-space arithmetic is written out, and all three guard refusals print with your policy stated.

## Tradeoffs, limits and extensions
<!-- bite: d270f2c3-32cf-49b0-864f-2ddfab620ef1 -->

Computed here: every birthday expectation ($0.5$, $4.5$, $2$, $50$, $12.5$-shaped cases, $\approx 1.47 \times 10^{-15}$ for $128$ bits at $10^{12}$ ids), asserted before drawing. Run here: the $12$-digit generator's properties, both dedup-set forms, the SHA-256 business-key hash and its rerun counting, $10000$ Snowflake ids with the backwards-clock refusal on an injected clock, and $1000$ sortable UUIDv7 shapes — all plain Java, no external jar. Labelled fragments and project claims: the MySQL `ALTER ... ADD UNIQUE INDEX`, `INSERT IGNORE` / `ON DUPLICATE KEY UPDATE` semantics and their costs, the Bloom filter's $\sim 50\times$ memory figure, and the retry loop's `repository.save` (its catch shape is the projects'; the dedup logic it relies on ran over fakes). The tradeoffs are the originals': sortability against collision width, exact dedup memory against Bloom-filter approximation, application-level duplicate handling (`INSERT IGNORE`) against swallowed-error risk. What happens to those indexes under bulk load is [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]].

## Before moving on
<!-- bite: d601e998-192b-42e8-84c2-69ef7a0018a2 -->

Ids now collide on a schedule you can compute, sort when you choose to pay for it, and recognise their own source records on a re-run. The remaining performance question is no longer naming rows but moving them: millions of records, one at a time or in chunks, through a parser that must not silently misread its own columns.

**Next:** [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|03 — Batch Processing & Performance]] (section 06 — Applied Systems).

## Related
<!-- bite: 8e9941de-e113-4cb5-a96e-d91908c56f21 -->
- [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]] — the surrogate-key/business-key split this idempotency design depends on
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]] — at-least-once delivery is exactly why consumers need an idempotent write path
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — `INSERT IGNORE` performance cost under bulk load

## Seen in the wild
<!-- bite: 97cd4c2b-7557-44b3-9a6a-8dc7b7c984c2 -->
- record-id-generator — this exact design, built and tuned for throughput
- direct-debit-sandbox — idempotency where getting it wrong means double-charging someone
- [[languages/01-java/interview/03-spring-persistence-and-systems|Interview: Q6]]

## About this lesson
<!-- bite: 215869f4-6a6f-4de4-9b89-4d793ace34eb -->

- **Source:** `record-id-generator-java/learning/07-id-generation-and-idempotency.md`.
- **Run-verified:** `IdGeneratorCheck` and `SnowflakeCheck` compiled with `javac -Xlint:all -d out` and run as `java -cp out <Class>` — $12$-digit `SecureRandom` ids (length/all-digits/fresh properties; values random per run), concurrent-set duplicate refusal, SHA-256 business hash equal-for-same-input at length $64$ and different one second later, rerun applied $2$ / skipped $1$; Snowflake $10000$ generated / $10000$ distinct / strictly increasing with worker $7$ unpacked, injected-clock backwards refusal (`clock moved backwards by 4998 ms` on the authoring run — figure is clock-position-dependent, refusal is the contract), UUIDv7 shapes $1000$ distinct and sortable, `version=7`. Collision numbers computed from $E = \frac{n^2}{2k}$ and asserted in `scripts/diagrams/java_course.py`; the picture draws only asserted values.
- **Fragments and project claims, labelled:** MySQL `ALTER TABLE ... ADD UNIQUE INDEX ux_source_hash`, `INSERT IGNORE` / `ON DUPLICATE KEY UPDATE` behaviour and costs, the retry loop's repository call, and the Bloom filter's $\sim 50\times$ memory saving.
- **Level:** Advanced (project-grounded design with the maths done openly). **Covers:** the $12$-digit `SecureRandom` generator, the birthday bound worked for four spaces/workloads, retry and in-memory dedup (exact set, concurrent set, Bloom filter direction), the strategy comparison table with the sortability-vs-width tension computed, Snowflake and UUIDv7 shapes implemented and run, and idempotent pipelines via deterministic business-key hashing.
