---
id: 9dcef995-52ae-4984-9794-ac0bd99bbf69
---

# Persistence & Data Modeling

**JDBC is Java's standard way to talk to a relational database with SQL, and data modeling is deciding what the tables, keys and indexes should look like before that code ever runs.**

## Before you start
<!-- bite: 26bca04f-67b2-4164-96ac-fbd081cd1ece -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for `BigDecimal` money amounts and the JDBC type bridging it names, and [[languages/01-java/02-jvm-and-concurrency/02-concurrency|02 — Concurrency]] for `ConcurrentHashMap`, the store this lesson builds by hand before the database version. Plain `javac`/`java` runs the in-memory store; the SQL runs against a labelled scratch Postgres container; the HikariCP, Flyway and JDBC spellings are labelled fragments where stated, because no PostgreSQL driver jar exists on the authoring machine (searched in the local Gradle cache, verdict in About).

After this lesson you will be able to:

1. Borrow a connection from a pool, bind values with a `PreparedStatement`, and say why string-concatenated SQL matched $4$ rows to an attack string where the prepared form matched $0$ in the run below.
2. Choose between a surrogate key and a natural key, and split the two jobs across two columns — an identity primary key that appends, a random business identifier on its own unique index.
3. Build a `ConcurrentHashMap` store with a composite key and a secondary index, and keep create and update apart so the index never desyncs.
4. Spot a $3$NF violation (a merchant's callback URL living on every subscription row), fix it with a provision record, and denormalize deliberately only where the audit trail wants point-in-time copies.

Study route: the pool, migrations and prepared statements first, then the SQL run (Worked example 1) with its picture, the key-design argument, the in-memory store (Worked example 2), and normalization last.

## What JDBC and data modeling are
<!-- bite: 15849795-5183-4775-89b9-ef5d302e3733 -->

Last lesson's threads shared heap objects inside one JVM. But a payment record has to outlive the JVM — it has to be on disk, queryable, after the process dies. What makes a row a row, and the Java code that talks to the place rows live? That is this lesson: **JDBC**, the standard `java.sql` API every driver implements, plus the modeling decisions (keys, indexes, normalization) that decide whether the table stays fast at a million rows or melts down on the way there. The two SIWES projects this material is distilled from both lived here: one kept subscriptions in memory and in MySQL, the other bulk-loaded transactions, and both had to answer the same key question.

## Think of it like this
<!-- bite: 68f3db68-b9f8-4c08-beaf-8fa8546c71ec -->

Think of a database table as a registry office with numbered drawers. The primary key is the drawer number every clerk files by: if the numbers are handed out in order, each new folder goes in at the end and the cabinet never has to be rebuilt. A business reference number is a name on the folder — people look things up by the name, but the office files by the number. A pool of connections is a set of phones already installed at the desks: you borrow one for the call and hang it back, instead of wiring a new line for every conversation.

**Where the analogy stops working.** A real index is not a flat drawer order: it is a balanced tree (a B-tree), so handing out random drawer numbers does not just waste space at the end, it forces repeated splits in the middle of the tree — the page-split problem below. And the database does not file by your Java objects: it stores rows, and something has to turn a row back into an object, which is where the type table and the mapping code come in.

## Where we stopped
<!-- bite: 0dc944fa-2ffb-452a-9d1e-f6218d0bef20 -->

This lesson is distilled from two built things, and the split is preserved exactly: **Source:** merged from `record-id-generator-java/learning/04-database-mysql-flyway.md` and `direct-debit-sandbox-java/learning/04-data-storage-patterns.md`. No project tree appears: the lesson prints and runs scratch programmes (`SubscriptionStoreCheck`) and SQL statements, not project files, so there is no file map to draw — the project spine itself is section 06, Applied Systems. Run status, stated plainly because this lesson has three different kinds of evidence: the in-memory store was compiled and run with plain `javac`; the SQL was run with `psql` against a labelled scratch `postgres:16-alpine` container (`docker run -d --rm --name javab5-pg -e POSTGRES_PASSWORD=demo -e POSTGRES_DB=javab5 -p 127.0.0.1:55432:5432 postgres:16-alpine`, removed after) and is SQL-verified, not JDBC-verified; HikariCP, Flyway and every `java.sql` spelling are labelled fragments, because the bounded cache search found no PostgreSQL JDBC driver jar, no HikariCP and no Flyway jar. The projects ran MySQL; where a MySQL statement cannot run on Postgres it is labelled as the projects' MySQL shape and the Postgres equivalent that was run is shown beside it.

## Terms used in persistence and data modeling
<!-- bite: 378398c7-04a7-4741-8298-2ce72b10653c -->

1. **Connection pool**: A set of reusable database connections kept open by the application. Borrowing one is cheap; opening a fresh connection per operation pays the TCP handshake, authentication and session setup every time.
2. **Migration**: A versioned SQL script that changes the schema one step at a time (`V1__create_tables.sql`), tracked by a tool so the schema is reproducible from source control instead of manual `CREATE TABLE` runs.
3. **Prepared statement**: A statement sent to the database with `?` placeholders, whose values are bound separately by position. The database parses the shape once and treats bound values as data, never as SQL — which is what stops injection.
4. **Surrogate key**: A primary key that carries no business meaning, such as a generated number. It is stable and compact, but on its own it cannot tell you a source record was inserted twice.

## Terms used in persistence and data modeling: continued
<!-- bite: 2d9dfff5-e680-4ba0-b1ae-4f07706ce3a8 -->

5. **Natural key (business key)**: A real business field used for identity, such as a source transaction identifier or a hash of it. It deduplicates for free, but business data can change or arrive dirty.
6. **Clustered index**: In InnoDB, the primary key index physically is the table — rows live in a B-tree ordered by primary-key value. Where the key lands decides where the row is stored.
7. **Secondary index**: A separate index on a non-primary column, storing the column value plus a pointer to the row. In memory, the same idea is a second map from the searched field to the primary key.
8. **Normalization**: Storing every fact in exactly one place, so a value needs updating in one row. **Denormalization** is the deliberate opposite: copying a value onto more rows because reads or point-in-time correctness justify it.

**Done when** each term can be pointed at in the SQL run and the store programme below — the key terms first, because Worked example 1's table is built from them.

## HikariCP — connection pooling
<!-- bite: d25c4e46-f117-4216-a220-54d432177a54 -->

Opening a new DB connection per operation is expensive, so a pool (here HikariCP, the projects' choice) keeps a set of reusable connections open. The JDBC URL below is the projects' MySQL one, kept as the source shape; it is a labelled fragment, not run here:

```java
HikariConfig config = new HikariConfig();
config.setJdbcUrl("jdbc:mysql://localhost:3306/itc_db");
config.setMaximumPoolSize(10);
HikariDataSource dataSource = new HikariDataSource(config);
Connection conn = dataSource.getConnection();   // borrowed from the pool, not opened fresh
```

Pool sizing rule: `maximumPoolSize` should comfortably exceed the number of concurrent consumers/threads doing DB work, with headroom for Flyway and startup overhead — otherwise threads block waiting for a connection (`waiting > 0` in HikariCP's pool stats is the signal).

## Flyway — versioned migrations
<!-- bite: a0f1033e-15c1-4bda-8db8-fa390b7de622 -->

Flyway runs SQL scripts in order and tracks which have applied, so schema state is reproducible from source control instead of manual `CREATE TABLE` runs:

```sql
-- V1__create_tables.sql
CREATE TABLE transactions (
    id VARCHAR(12) NOT NULL PRIMARY KEY,
    amount DECIMAL(18,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Naming convention: `V{version}__{description}.sql`. `flyway.migrate()` runs pending migrations automatically at startup. This shape is a labelled fragment (no Flyway jar on this machine); the `CREATE TABLE` statement itself is the same SQL Worked example 1 runs, in the evolved key shape explained there.

## Prepared statements — always
<!-- bite: d635caec-17ab-4777-8878-cbd43fcad662 -->

Never concatenate SQL strings — it's the canonical SQL injection vector. `PreparedStatement` parameterizes values instead. Labelled fragment (the `java.sql` spelling; no driver to run it against here, the SQL behaviour underneath it is verified in Worked example 1):

```java
PreparedStatement stmt = conn.prepareStatement("INSERT INTO transactions (id, amount) VALUES (?, ?)");
stmt.setString(1, id);
stmt.setBigDecimal(2, amount);
```

## SQL quick reference
<!-- bite: b702a9ff-51b1-4c1b-a2db-4798fada643d -->

| Category | Purpose | Commands |
|---|---|---|
| DML | Read/change rows | `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| DDL | Change structure | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| TCL | Group operations | `COMMIT`, `ROLLBACK`, `BEGIN` |
| DCL | Permissions | `GRANT`, `REVOKE` |

```sql
SELECT currency, COUNT(*), SUM(amount) FROM transactions GROUP BY currency HAVING COUNT(*) > 1000;
SELECT * FROM transactions ORDER BY created_at DESC LIMIT 50 OFFSET 100;  -- pagination
```

## SQL quick reference: DELETE vs TRUNCATE and the type table
<!-- bite: 704fd2a7-c17a-4e7e-986a-70536ee7f3cf -->

**`DELETE` vs `TRUNCATE`**: `DELETE FROM t` (no `WHERE`) removes rows one at a time, logging each — slow, but rollback-able inside a transaction. `TRUNCATE TABLE t` deallocates all data pages at once — near-instant, resets `AUTO_INCREMENT`, but not rollback-able in MySQL (auto-committed) and skips row-level triggers. Use `TRUNCATE` for a full development wipe; `DELETE` when you need specific rows or transactional safety. One dialect correction the run forced: in Postgres `TRUNCATE` *is* transactional, so "not rollback-able" is a MySQL fact, not a SQL fact — Worked example 1's `DELETE` rollback (rows back $= 3$) is the Postgres behaviour, measured.

| SQL type | Java type | Notes |
|---|---|---|
| `VARCHAR(n)` | `String` | Bounded text |
| `DECIMAL(18,2)` | `BigDecimal` | Exact decimal — always for money, see [[languages/01-java/01-language/02-fundamentals]] |
| `BIGINT` | `long` | Auto-increment IDs |
| `DATETIME`/`TIMESTAMP` | `LocalDateTime` | See the JDBC bridging note in [[languages/01-java/01-language/02-fundamentals]] |

## Primary key design — surrogate vs natural keys
<!-- bite: 4e40c3b2-6e17-47c2-8cf2-5545eaeb4488 -->

A **surrogate key** carries no business meaning (a random generated ID) — stable and compact, but inserting the same source record twice under a new random ID isn't caught by the DB. A **natural key** uses a real business field — automatic deduplication, but business data can change or arrive dirty.

The resolution used in practice: keep a compact surrogate key as the primary key for internal identity, and add a separate business-key column (e.g. a content hash) with its own `UNIQUE` index purely for deduplication. Two different concerns, two different columns — see [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency]] for the full idempotency design this enables.

## Primary key design: the clustered index page-split problem
<!-- bite: 981204fa-c512-4d46-a374-4d7e24b79037 -->

In InnoDB, **the primary key IS the table** — rows are physically stored in a B-tree ordered by PK value (a *clustered* index). A **random** PK (a `VARCHAR` filled with random digits, or a UUID v4) means every insert lands at a random tree position. When the target leaf page is full, InnoDB **splits** it into two half-full pages and updates the parent. At scale:

- Page splits happen on nearly every insert (random position ⇒ full pages constantly)
- The tree grows taller, so each insert traverses more levels
- The working set eventually exceeds the buffer pool → disk reads

Observed effect: batch throughput starts fast and degrades continuously as the table grows — not a code bug, a structural cost of random-key clustered indexes.

## Primary key design: the clustered index page-split problem: the fix
<!-- bite: 3b1bc47b-ff9e-4cf2-9fc5-8b2a32e16079 -->

**Fix**: use a sequential `BIGINT AUTO_INCREMENT` as the clustered key (every insert appends to the right end of the tree — no splits), and move the random business ID to a secondary `UNIQUE` index. Secondary-index splits are far cheaper because a secondary index stores only the key plus a pointer, not the full row.

```sql
ALTER TABLE transactions
    MODIFY COLUMN id BIGINT NOT NULL AUTO_INCREMENT,          -- clustered key: sequential
    ADD COLUMN generated_id VARCHAR(12) NOT NULL,
    ADD UNIQUE INDEX ux_generated_id (generated_id);          -- business ID: secondary index
```

That `ALTER` is the projects' MySQL spelling, labelled as such: Postgres has no `MODIFY COLUMN ... AUTO_INCREMENT`, so Worked example 1 creates the same shape directly with `BIGINT GENERATED ALWAYS AS IDENTITY` as the primary key and `generated_id` on its own `UNIQUE`. This is the same reasoning behind why **UUID v7** (time-ordered) is preferred over UUID v4 as a primary/indexed key at scale — see [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency]].

## Worked example 1: the SQL, run against scratch Postgres
<!-- bite: 90db125e-76fd-4365-ac8b-e8fd3f058bc0 -->

**Step 1** — start the labelled scratch container and feed this SQL to `psql` inside it. Container: `docker run -d --rm --name javab5-pg -e POSTGRES_PASSWORD=demo -e POSTGRES_DB=javab5 -p 127.0.0.1:55432:5432 postgres:16-alpine`, then `docker exec -i javab5-pg psql -U postgres -d javab5 < sql0401.sql`, container removed afterwards with `docker rm -f javab5-pg`. These statements are SQL-verified, not JDBC-verified: no driver jar was available, so the Java spellings stay fragments while the SQL underneath them runs for real. Predict before running: how many rows the concatenated attack matches, and how many the prepared `EXECUTE` matches.

```sql
CREATE TABLE transactions (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    generated_id VARCHAR(12) NOT NULL UNIQUE,
    source_hash CHAR(64) NOT NULL UNIQUE,
    amount DECIMAL(18,2) NOT NULL,
    currency VARCHAR(3) NOT NULL,
    merchant_id VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO transactions (generated_id, source_hash, amount, currency, merchant_id) VALUES
 ('gen-000001', 'aaaa', 1200.00, 'GHS', 'merch-1'),
 ('gen-000002', 'bbbb',  800.00, 'GHS', 'merch-1'),
 ('gen-000003', 'cccc', 1500.00, 'USD', 'merch-2'),
 ('gen-000004', 'dddd',  250.00, 'USD', 'merch-2');
SELECT id, generated_id, amount, currency FROM transactions ORDER BY id;
SELECT currency, COUNT(*), SUM(amount) FROM transactions GROUP BY currency HAVING COUNT(*) >= 2 ORDER BY currency;
SELECT id, generated_id FROM transactions ORDER BY id DESC LIMIT 2 OFFSET 1;
SELECT 'concat attack rows=' || COUNT(*) FROM transactions WHERE merchant_id = 'x' OR '1'='1';
PREPARE lookup(text) AS SELECT id, generated_id FROM transactions WHERE merchant_id = $1;
EXECUTE lookup('x'' OR ''1''=''1');
EXECUTE lookup('merch-1');
```

## Worked example 1: what psql printed, and the normalization half
<!-- bite: 00a05785-3f5c-4ca8-ac62-2a170515ed0a -->

It printed the four rows with identity ids $1$ to $4$ in insert order, then the grouped sums `GHS | 2 | 2000.00` and `USD | 2 | 1750.00` — the quick-reference shape with `HAVING COUNT(*) >= 2`, adapted because four rows can never satisfy `> 1000`. Pagination `ORDER BY id DESC LIMIT 2 OFFSET 1` gave ids $3$ then $2$ (`gen-000003`, `gen-000002`): the newest row ($4$) is skipped, the next page of two is $3, 2$. Then the lesson in one pair of numbers: the concatenated attack matched **$4$ rows** (`concat attack rows=4` — the `'1'='1'` made the `WHERE` true for every row), while the prepared `EXECUTE` with the same attack string as a bound value matched **$0$ rows**, and `EXECUTE lookup('merch-1')` matched the $2$ real rows. Same database, same table: the only difference is whether the value travelled as SQL text or as a bound parameter.

**Done when** your run shows the $4$-vs-$0$ attack pair, the two grouped sums, and page ids $3, 2$.

## Worked example 1: the normalization half, and the delete rollback
<!-- bite: e1e9b6ec-d1ca-4786-bce1-8bf5909c0b23 -->

The same run's second half verified the normalization fix directly: a `merchants` table holding `callback_url` once, three `subscriptions` referencing it, and `UPDATE merchants SET callback_url=... WHERE merchant_id='merch-1'` reported `UPDATE 1` — one row changed, and the join then resolved the new URL for both of merch-1's subscriptions while merch-2's stayed untouched. A `DELETE` inside `BEGIN`...`ROLLBACK` restored all $3$ scratch rows (`rows back=3`), the Postgres transactional behaviour noted above.

**Done when** your run also shows `UPDATE 1` for the single merchant row and the $3$ rows restored after rollback.

## Seeing the borrowing flow
<!-- bite: 017c7331-b9cb-480e-a604-fd9363512116 -->

The pool borrow-bind-return flow, the key split, and the run's numbers in one picture. The borrow and bind boxes are labelled fragments (no driver jar); the attack pair, sums and page are SQL-verified from Worked example 1.

![JDBC borrowing flow from the lesson run: the application borrows a connection from the pool and binds values through a PreparedStatement, the SQL-verified attack matched 4 rows concatenated and 0 rows prepared, the keys that append use an identity bigint primary key with the random business id on its own unique index, and the grouped sums printed GHS 2000.00 and USD 1750.00 with page ids 3 then 2](images/java-jdbc-pool-flow.svg)

## In-memory storage: ConcurrentHashMap as a lightweight store
<!-- bite: 3c65254b-e0a7-49a6-b7a3-8635e51fe0dc -->

A plain `HashMap` is not safe under concurrent reads/writes — data corruption or crashes that only reproduce under production load. `ConcurrentHashMap` handles concurrent access internally:

```java
private final Map<String, SubscriptionRecord> subscriptions = new ConcurrentHashMap<>();
```

See [[languages/01-java/02-jvm-and-concurrency/02-concurrency]] for why this matters and what "thread-safe" actually guarantees.

## In-memory storage: composite keys
<!-- bite: 441acb6b-4ae8-4963-aa4e-c359b991e111 -->

`ConcurrentHashMap` only takes one key type. To look up by two fields, glue them into one string key with a separator that can't appear in either field:

```java
provisions.put(merchantId + ":" + productId, record);
```

This simulates a multi-column primary key the way a real database would use one — a database uses a genuine composite key; a map needs a manufactured single key.

## In-memory storage: secondary indexes
<!-- bite: 2e6a6ebb-78dd-42e7-9927-dd3df5a0a9b9 -->

Looking up by the map's key is O(1). Looking up by any *other* field means scanning every value — O(n), catastrophic at scale:

```java
// O(n) — reads every record until it finds a match
subscriptions.values().stream().filter(s -> s.getReferenceNo().equals(ref)).findFirst();
```

A **secondary index** is a second map: key = the field you want to search by, value = the primary key. A lookup becomes a two-hop O(1):

```java
Map<String, String> referenceIndex = new ConcurrentHashMap<>();   // referenceNo → subscriptionId
String id = referenceIndex.get(referenceNo);   // hop 1
return subscriptions.get(id);                   // hop 2
```

## In-memory storage: secondary indexes: the sync bill
<!-- bite: 18619cbe-018c-446e-a043-4142dcd3211b -->

This is exactly what a database index does internally (usually a B-tree mapping column value → row ID) — here it's done manually with a second map. Cost: one extra map in memory, and **every write must keep it in sync** — create adds to both maps, delete removes from both, or lookups silently return stale/null results. For a `Map<String, Set<String>>` one-to-many index, `computeIfAbsent(key, k -> ConcurrentHashMap.newKeySet())` atomically creates-then-inserts in one call.

## In-memory storage: separate create from update
<!-- bite: 3eeb250f-a875-47d4-9f2d-ded51816fc7d -->

A single `save(id, record)` method used for both create and update becomes a bug magnet once secondary indexes exist — create must populate the indexes, update must not touch them. Splitting into two explicitly named methods (`createSubscription` vs `updateSubscription`) makes the side effects self-documenting: **method names should reflect intent, not implementation.**

## Worked example 2: the store, run with javac
<!-- bite: 70775dbe-ffb1-47dd-84ed-b71558025489 -->

**Step 2** — save as `SubscriptionStoreCheck.java` and run it. It builds the store exactly as taught above: three subscriptions created through the index-populating path, a two-hop lookup by reference, a status update through the index-free path, a composite-key provision, and a one-to-many index by `computeIfAbsent`. Predict the lookup and post-update lines before running.

```java
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

public class SubscriptionStoreCheck {
    static class SubscriptionRecord {
        private final String subscriptionId;
        private final String referenceNo;
        private String status;

        SubscriptionRecord(String subscriptionId, String referenceNo, String status) {
            this.subscriptionId = subscriptionId;
            this.referenceNo = referenceNo;
            this.status = status;
        }

        String getSubscriptionId() { return subscriptionId; }
        String getReferenceNo() { return referenceNo; }
        String getStatus() { return status; }
        void setStatus(String status) { this.status = status; }
    }

    static class Store {
        private final Map<String, SubscriptionRecord> subscriptions = new ConcurrentHashMap<>();
        private final Map<String, String> referenceIndex = new ConcurrentHashMap<>();
        private final Map<String, SubscriptionRecord> provisions = new ConcurrentHashMap<>();

        void createSubscription(SubscriptionRecord record) {
            subscriptions.put(record.getSubscriptionId(), record);
            referenceIndex.put(record.getReferenceNo(), record.getSubscriptionId());
        }

        void updateSubscription(SubscriptionRecord record) {
            subscriptions.put(record.getSubscriptionId(), record);
        }

        SubscriptionRecord byReference(String referenceNo) {
            String id = referenceIndex.get(referenceNo);
            return id == null ? null : subscriptions.get(id);
        }

        void putProvision(String merchantId, String productId, SubscriptionRecord record) {
            provisions.put(merchantId + ":" + productId, record);
        }

        SubscriptionRecord provision(String merchantId, String productId) {
            return provisions.get(merchantId + ":" + productId);
        }

        int scanCount(String referenceNo) {
            int scans = 0;
            for (SubscriptionRecord s : subscriptions.values()) {
                scans++;
                if (s.getReferenceNo().equals(referenceNo)) break;
            }
            return scans;
        }

        Set<String> subscriptionIds() { return subscriptions.keySet(); }
    }

    public static void main(String[] args) {
        Store store = new Store();
        store.createSubscription(new SubscriptionRecord("sub-1", "ref-100", "ACTIVE"));
        store.createSubscription(new SubscriptionRecord("sub-2", "ref-200", "ACTIVE"));
        store.createSubscription(new SubscriptionRecord("sub-3", "ref-300", "PAUSED"));

        SubscriptionRecord found = store.byReference("ref-300");
        System.out.println("byReference ref-300 -> " + found.getSubscriptionId() + " status=" + found.getStatus());
        System.out.println("scan to ref-300 took " + store.scanCount("ref-300") + " of " + store.subscriptionIds().size() + " records");

        SubscriptionRecord first = store.byReference("ref-100");
        first.setStatus("CANCELLED");
        store.updateSubscription(first);
        System.out.println("after update, byReference ref-100 -> status=" + store.byReference("ref-100").getStatus());

        store.putProvision("merch-9", "prod-7", new SubscriptionRecord("prov-1", "n/a", "REGISTERED"));
        System.out.println("composite key merch-9:prod-7 -> " + store.provision("merch-9", "prod-7").getSubscriptionId());

        Map<String, Set<String>> byMerchant = new ConcurrentHashMap<>();
        byMerchant.computeIfAbsent("merch-9", k -> ConcurrentHashMap.newKeySet()).add("sub-1");
        byMerchant.computeIfAbsent("merch-9", k -> ConcurrentHashMap.newKeySet()).add("sub-3");
        System.out.println("one-to-many index merch-9 -> " + byMerchant.get("merch-9").size() + " subscriptions");
    }
}
```

## Worked example 2: what it printed
<!-- bite: 1b915c48-3f0e-4b2f-a4ca-4fc86af24fc0 -->

It printed `byReference ref-300 -> sub-3 status=PAUSED` — the two-hop secondary-index lookup found the third subscription by a field that is not its key. The scan line printed `scan to ref-300 took 1 of 3 records` on the authoring run: that exact count is *not* promised, because `ConcurrentHashMap` iteration order is not part of its contract — the transferable claim is the shape, a scan may examine up to all $3$ records while the index path is two hops by construction. After the update path: `after update, byReference ref-100 -> status=CANCELLED`, still reachable through the untouched index. Then `composite key merch-9:prod-7 -> prov-1` and `one-to-many index merch-9 -> 2 subscriptions`.

**Done when** your run shows the same lookup, update, composite-key and one-to-many lines (the scan count may differ — say so in your comment rather than forcing it).

## Data normalization
<!-- bite: b4602b10-16c5-4e90-b916-518ce68c4729 -->

Normalization means storing every fact in exactly one place, so a value only ever needs updating in one row when it changes.

- **1NF** — every field holds a single, indivisible value (no comma-packed lists in one column)
- **2NF** — every non-key field depends on the *entire* primary key, not part of it (only relevant for composite keys)
- **3NF** — every non-key field depends *directly* on the primary key, not transitively through another non-key field

**3NF violation example**: a `callbackUrl` stored on every individual subscription record, when the URL actually belongs to the merchant+product combination. The dependency chain is `subscriptionId → merchantId → callbackUrl` — `callbackUrl` reaches the key only *through* `merchantId`, so changing a merchant's URL means updating every one of their subscription rows.

## Data normalization: the provision fix
<!-- bite: 0a5715a2-f677-436a-bfd5-62309f96f9fa -->

**The fix — a provision pattern**: move `callbackUrl` (and other merchant-level config) to its own record keyed by `merchantId + productId`, registered once. Every subscription just references `merchantId`/`productId`; resolving the callback URL is one lookup at fire-time, and changing it touches one row, not every historical subscription. Worked example 1's second half measured exactly this: `UPDATE 1`.

## Data normalization: deliberate denormalization
<!-- bite: 22ebb28e-dfec-4b08-ba1b-21ede86f8714 -->

Normalization is a default, not a law. A `TransactionRecord` that duplicates `debitAccount`, `merchantId`, and `channel` from its parent `SubscriptionRecord` is a conscious 3NF violation, justified because:

- Transaction records are read far more often than subscriptions are written — duplicating avoids a join/second-lookup on every read
- For a financial audit trail, you *want* the transaction to freeze what the account details were **at the time**, not reflect a later edit to the subscription — denormalization here is actually the more correct behavior, not just a performance shortcut

| Approach | Write complexity | Read complexity | Risk |
|---|---|---|---|
| Normalized | Simple | Requires joins/lookups | None — one source of truth |
| Denormalized | Must update every copy on change | Single lookup, fast | Copies can drift out of sync |

Default to normalized; denormalize deliberately, where read performance or point-in-time correctness justifies it, and document why.

## The Java in this lesson
<!-- bite: 4a3b9d89-cd23-43ed-9ad3-28235e0f4e27 -->

1. **In-memory store, run**: `SubscriptionStoreCheck` compiled warning-free under `javac -Xlint:all` and printed the two-hop lookup (`sub-3`, `PAUSED`), the post-update status (`CANCELLED` through the untouched index), the composite key (`prov-1`) and the one-to-many index size ($2$). The scan count printed $1$ of $3$ on this run and is order-dependent by contract.
2. **SQL, verified not JDBC**: against scratch Postgres $16$, identity ids $1$–$4$, grouped sums `2000.00` (GHS) and `1750.00` (USD), page ids $3, 2$, concatenated attack $4$ rows vs prepared $0$, single-row merchant `UPDATE 1`, transactional `DELETE` rollback restoring $3$ rows.
3. **Fragments, labelled**: HikariCP pool configuration, Flyway migration naming and `flyway.migrate()`, and the `PreparedStatement` bind spelling — no driver, pool or migration jar was on this machine, so none of those spellings is claimed run.

## Common pitfalls and traps
<!-- bite: df88e92d-fd32-4252-a498-f28d1cade7a9 -->

1. **Concatenating SQL.** Measured in Worked example 1: the attack string turned a one-merchant lookup into a whole-table match ($4$ rows). Bind with `?`; the value travels as data.
2. **A random primary key on a clustered index.** Page splits on nearly every insert, a growing tree, disk reads once the working set outgrows the buffer pool — throughput degrading as the table grows is the symptom, structure is the cause.
3. **An undersized pool.** Threads block on `getConnection()` with `waiting > 0`; size the pool above concurrent DB workers, with headroom for migrations at startup.
4. **One `save` for create and update.** Once secondary indexes exist, create must populate them and update must not; conflating the two desyncs the index silently.
5. **Trusting a scan count from one run.** `ConcurrentHashMap` promises no iteration order; the scan line's exact number varies, the two-hop index path does not.

## Common pitfalls and traps: continued
<!-- bite: c2afdb1b-7362-4557-b53b-8fae2f5846be -->

6. **Carrying a MySQL fact into Postgres (or vice versa).** `TRUNCATE` not being rollback-able is MySQL-only; Postgres rolls it back. Name the dialect before relying on either behaviour.
7. **Denormalizing by accident.** A copied `callbackUrl` on every subscription row is the $3$NF violation in this lesson; update-all-copies is the bill that arrives later. Copy only where point-in-time freeze or read volume justifies it, and say why in writing.

## Check your understanding
<!-- bite: efe37466-4b70-49cf-8cab-2882055b270c -->

Try each one before you open the answer.

1. <!-- q: mcq id="d50e2888" -->
   A lookup builds SQL by concatenating the merchant id into the string. In the lesson run, an attack value in that position matched how many rows, and why?

   - [ ] $0$ rows, because the database rejects unknown merchants
   - [x] All $4$ rows, because the concatenated `'1'='1'` made the `WHERE` true for every row
   - [ ] $2$ rows, because only one merchant's rows can match at a time

   <details><summary>Answer</summary>

   All $4$ rows. The concatenated form is parsed as SQL, so `OR '1'='1'` is a true condition on every row — Worked example 1 printed `concat attack rows=4`. The prepared `EXECUTE` with the same string bound as a value matched $0$ rows, because a bound value is data, never syntax.

   </details>

2. <!-- q: gap id="d9d10e73" answers="prepared|PreparedStatement" -->
   Values bound by position into a ___ statement travel as data, not SQL text, which is what stops injection.

   <details><summary>Answer</summary>

   Prepared. `PreparedStatement` sends the shape with `?` placeholders and binds values separately with `setString`, `setBigDecimal` and friends — the fragment in the Prepared statements bite, verified at the SQL level by the $0$-row `EXECUTE` in Worked example 1.

   </details>

3. <!-- q: mcq id="94da2d6c" -->
   Why does a random `VARCHAR` primary key degrade over time in InnoDB specifically?

   - [x] The clustered B-tree splits leaf pages at random positions on nearly every insert, so the tree grows taller and the working set spills to disk
   - [ ] Random keys cannot be indexed, so every lookup scans the table
   - [ ] InnoDB stores rows in insertion order regardless of the key

   <details><summary>Answer</summary>

   The clustered-index problem. In InnoDB the primary key *is* the table, ordered by key value, so random keys force page splits mid-tree on nearly every insert; sequential identity keys append at the right end instead, and the random business id belongs on a secondary unique index.

   </details>

4. <!-- q: exact id="10bcc069" answer="2000.00" accept="2000" -->
   Two GHS rows hold amounts $1200.00$ and $800.00$. Type their grouped `SUM(amount)` in the shape of Worked example 1's `GROUP BY currency` query.

   <details><summary>Answer</summary>

   $2000.00$. One step at a time: the GHS group collects $1200.00$ and $800.00$; $1200.00 + 800.00 = \mathbf{2000.00}$ — the printed GHS sum of the run.

   </details>

5. <!-- q: open id="084cb8af" -->
   A subscription row stores `merchantId` and `callbackUrl`, and changing a merchant's URL means updating every one of that merchant's subscription rows. Name the violation, the dependency chain, and the fix from this lesson.

   <details><summary>Answer</summary>

   Model answer: a $3$NF violation. `callbackUrl` depends on the key only transitively — `subscriptionId → merchantId → callbackUrl` — so it is not stored where its owner lives. The fix is the provision pattern: callback URL (and other merchant-level config) moves to its own record keyed by `merchantId + productId`, registered once; subscriptions reference the pair, resolving the URL is one lookup at fire-time, and changing it touches one row — Worked example 1 measured `UPDATE 1`.

   </details>

6. <!-- q: mcq id="9d857587" -->
   Your store's `updateSubscription` path also rewrites the reference index on every status change, "to be safe". What does this lesson say against it?

   - [ ] Nothing — rewriting both maps is always safer
   - [x] Create must populate secondary indexes and update must not touch them; separate methods make the side effects self-documenting
   - [ ] Indexes should only be maintained by the database, never in code

   <details><summary>Answer</summary>

   Method names should reflect intent, not implementation. `createSubscription` adds to both maps so the two-hop lookup works; `updateSubscription` touches only the primary map, so an update can never desync or accidentally rebuild an index — the split Worked example 2 ran (`CANCELLED` still found by reference after the update path).

   </details>

## Check your understanding: worked problems
<!-- bite: 19ea705c-d4d7-4da0-b311-278bc2288db4 -->

1. <!-- q: exact id="c2691f20" answer="1750.00" accept="1750" -->
   A table holds USD rows of $1500.00$ and $250.00$ and nothing else in USD. Type the USD grouped sum.

   <details><summary>Answer</summary>

   $1750.00$. One step at a time: the USD group collects $1500.00$ and $250.00$; $1500.00 + 250.00 = \mathbf{1750.00}$ — the second printed sum of Worked example 1, with fresh reading of the same numbers.

   </details>

2. <!-- q: exact id="92f0a091" answer="3" -->
   Rows have ids $1, 2, 3, 4, 5$. Type the second id in the result of `ORDER BY id DESC LIMIT 2 OFFSET 1`.

   <details><summary>Answer</summary>

   $3$. One step at a time: descending order is $5, 4, 3, 2, 1$; `OFFSET 1` skips the $5$; `LIMIT 2` then takes $4$ and $3$; the second id in that page is $\mathbf{3}$ — the same shape that printed $3, 2$ for ids $1$–$4$ in Worked example 1.

   </details>

3. <!-- q: open id="7a7360db" -->
   A colleague copies Worked example 1's `DELETE`-rollback result into a MySQL runbook and writes "deletes inside a transaction can always be rolled back". Correct them with the dialect distinction from this lesson.

   <details><summary>Answer</summary>

   Model answer: in Postgres the run restored $3$ rows after `ROLLBACK`, because Postgres deletes (and truncates) are transactional. In MySQL, `TRUNCATE` auto-commits and is *not* rollback-able, and it skips row-level triggers; plain `DELETE` is the rollback-able one there. "Always" fails in exactly the dialect the projects ran, so the runbook must name the dialect: use `DELETE` where transactional safety matters, `TRUNCATE` only for a full development wipe whose rows nobody needs back.

   </details>

4. <!-- q: mcq id="daa9267b" -->
   A `TransactionRecord` copies `debitAccount`, `merchantId` and `channel` from its parent `SubscriptionRecord`. When is this denormalization the *correct* behaviour rather than a violation to fix?

   - [ ] Never — copied facts always drift, so the join is mandatory
   - [x] When transactions are read far more than subscriptions are written, and the audit trail must freeze the account details as they were at the time
   - [ ] When the database has no room for a second table

   <details><summary>Answer</summary>

   Deliberate denormalization. The copy buys a single-lookup read on the hot path, and for an audit trail the frozen point-in-time values are arguably *more* correct than a live join that reflects later edits. The bill — update every copy on change — is accepted knowingly and documented, per the denormalization bite.

   </details>

## Practice, not just theory
<!-- bite: 2d21b53f-e680-4ba0-b1ae-4f07706ce3a8 -->

1. Extend `SubscriptionStoreCheck` into `SubscriptionStoreV2Check`: add a delete path that removes from *both* maps, then prove a lookup by the deleted reference returns `null` while the surviving subscriptions still resolve — print all three verdicts.
2. Re-run Worked example 1's SQL shape (your own scratch container, your own rows) with a `GENERATE`d attack of your invention through concatenation, then through a prepared `EXECUTE`; print both row counts.
3. Write the provision pattern end-to-end in the in-memory store: register one provision keyed by `merchantId + ":" + productId`, create five subscriptions referencing it, change the provision's callback URL once, and print the resolved URL for all five.

**Done when** your delete path prints its three verdicts, your attack pair prints a non-zero concatenated count and $0$ prepared, and all five subscriptions resolve the same single updated URL.

## Tradeoffs, limits and extensions
<!-- bite: ab04e1c7-fd7f-4cf6-821e-450d5a483a49 -->

Run here, on this machine: the in-memory store (lookup, update-through-index, composite key, one-to-many index) under plain `javac -Xlint:all`, and the SQL shapes against scratch Postgres $16$ — key append order, grouped sums, pagination, the $4$-vs-$0$ injection pair, the one-row normalization update, and the transactional delete rollback. Labelled fragments: HikariCP configuration and pool stats, Flyway migration running, and the `java.sql` bind spelling, none of which had a jar to run against. The page-split degradation curve, HikariCP's internal sizing, and in-memory map memory costs at millions of entries are stated shapes from the projects and the APIs, not measured here. The tradeoffs are the originals': identity keys buy append-only inserts at the price of a separate unique index and a join to the human-readable id; normalization buys one-update-per-fact at the price of lookups on read; denormalization reverses both where audit-time correctness matters. Bulk-load behaviour under these indexes is [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|06 — Batch Processing & Performance]]; the idempotency design the business key enables is [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|06 — ID Generation & Idempotency]].

## Before moving on
<!-- bite: 8e417f0e-413a-4248-828b-43b2e06af9a4 -->

Connections are borrowed, values are bound, keys append, and facts live in one row. Everything above still writes SQL by hand and maps rows to objects by hand — reading a result set means hand-writing the mapping code row by row. The next lesson asks what happens when a framework writes that mapping for you, and why the projects in this subject deliberately refused it for their hottest path.

**Next:** [[languages/01-java/04-persistence/02-orm-jpa-hibernate|02 — ORM: JPA & Hibernate]] (section 04 — Persistence).

## Related
<!-- bite: 6cb17896-d641-47c3-bdd1-55f980e890d2 -->
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — `ConcurrentHashMap`'s actual thread-safety guarantees
- [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]] — the business-key/surrogate-key split in full
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — what happens to these indexes under bulk load

## About this lesson
<!-- bite: 1a8b1d16-4369-4c60-8499-88c6667a1d19 -->

- **Source:** merged from `record-id-generator-java/learning/04-database-mysql-flyway.md` and `direct-debit-sandbox-java/learning/04-data-storage-patterns.md`. The projects ran MySQL (HikariCP URLs, `AUTO_INCREMENT`, InnoDB clustered indexes are their shapes, labelled in place); the runs here are Postgres, with the dialect differences named where they bite.
- **Run-verified:** `SubscriptionStoreCheck` compiled with `javac -Xlint:all -d out` and run as `java -cp out SubscriptionStoreCheck` (two-hop lookup `sub-3`, update visible through the untouched index, composite key `prov-1`, one-to-many size $2$; the scan count is iteration-order-dependent and stated as such). SQL run via `psql` inside a labelled scratch `postgres:16-alpine` container (`docker run -d --rm --name javab5-pg -e POSTGRES_PASSWORD=demo -e POSTGRES_DB=javab5 -p 127.0.0.1:55432:5432 postgres:16-alpine`, removed after; statements as printed): identity ids $1$–$4$, sums `2000.00`/`1750.00`, page ids $3, 2$, attack $4$ vs prepared $0$, `UPDATE 1`, delete rollback $3$ rows back. The SQL picture's numbers are asserted by `scripts/diagrams/java_course.py` from that run.
- **Fragments, not run:** HikariCP pool configuration and stats, Flyway migration execution, and every `java.sql` spelling. Toolchain verdict: bounded search of `~/.gradle/caches/modules-2/files-2.1/` found no `org.postgresql` driver jar, no HikariCP jar and no Flyway jar (only BOM POMs for neighbouring Spring artefacts), and no Maven or Gradle is on PATH — so JDBC is presented as fragments over SQL-verified statements, exactly the split labelled in the text.
- **Level:** Intermediate (project shapes with the modelling underneath). **Covers:** connection pooling, versioned migrations, prepared statements and injection measured at the SQL level, the SQL command families with `DELETE` vs `TRUNCATE` per dialect, surrogate vs natural keys with the clustered-index page-split problem and its identity-key fix, `ConcurrentHashMap` stores with composite keys, secondary indexes and the create/update split, and normalization with its deliberate denormalization exception.
