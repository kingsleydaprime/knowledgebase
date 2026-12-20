---
id: 2fb34509-5c98-44aa-8275-eb6b17ecd680
---

# ORM: JPA & Hibernate

**An ORM is a framework that maps Java objects to database rows and back, so application code works with objects and the framework writes the SQL.**

## Before you start
<!-- bite: 66797f1e-34fd-4d1d-9821-cbcc9dfbec07 -->

You need [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|01 — JDBC & Data Modeling]] for the hand-written SQL, keys and bound parameters underneath everything here — this lesson is about what a framework does *on top of* that layer, so reading it in any other order teaches nothing. Plain `javac` runs one fake-session programme; every Hibernate and Spring Data spelling is a labelled fragment, because the bounded cache search found no hibernate-core or spring-data jar on this machine (verdict in About).

After this lesson you will be able to:

1. Separate the three layers that get conflated — JPA the specification, Hibernate the implementation, Spring Data JPA the repository generator.
2. State entity lifecycle, dirty checking, lazy vs eager loading and the N+1 problem as modelled shapes with counts: $101$ lazy queries against $1$ for a join fetch, $11$ for batch fetching ten at a time, over $100$ transactions.
3. Say when raw JDBC beats an ORM — the bulk-pipeline case these projects actually ran — and when the ORM earns its keep instead.

Study route: the three layers, then the concepts that bite with their counts, the lifecycle run over fakes (Worked example 1) and its picture, then the when-to-choose table.

## What an ORM does
<!-- bite: a11140b0-4fec-4ef6-a613-5562e10e6a3a -->

The last lesson mapped rows to objects by hand and bound every value itself. That works, but multiply it by fifty entity types and the mapping code becomes the application. What if the framework wrote the SQL and did the mapping without you? Object-Relational Mapping maps Java objects to database rows so you work with objects instead of writing SQL by hand. The layers, which get conflated constantly:

- **JPA** (Jakarta Persistence API) — the *specification*. Annotations (`@Entity`, `@Id`) and the `EntityManager` API. JPA is an interface, not an implementation.
- **Hibernate** — the dominant *implementation* of JPA (the reference-quality one). This is what actually runs.
- **Spring Data JPA** — a layer *on top* that generates repository implementations from interface method names, so you write almost no query code.

## Think of it like this
<!-- bite: 15a7e611-1010-4dd7-8516-56a0715a205c -->

Think of the ORM as a translator standing between the office (your Java objects) and the registry (the tables). You hand the translator an object — "this transaction, amount changed" — and it writes the correct registry line for you. You ask in object language — "all transactions for this merchant" — and it asks the registry in SQL. Spring Data goes one step further: you describe the question by naming a method, and the translator's office writes the whole form.

**Where the analogy stops working.** A human translator used by one clerk at a time would be fine; an ORM translator serves every thread and *caches* what it has already translated (the persistence context), and it may fetch related objects lazily, on demand, long after the conversation that asked for them ended. That caching and laziness are exactly where the counts below come from — and where the surprises live.

## Where we stopped
<!-- bite: 2df2765b-2756-4336-aa97-36f76ac4271f -->

**Source:** **[reference — the projects deliberately used raw JDBC, not an ORM]**. That choice is itself the most useful lens here: knowing what an ORM does lets you say *why* raw JDBC was right for a high-throughput bulk pipeline, rather than reaching for Hibernate reflexively. Covered from [roadmap.sh Java](https://roadmap.sh/java). Two honesty notes for this conversion. First, the cross-language sibling treatment is [[backend/frameworks/aspnet-core/02-the-core-backend/015-data-access|ASP.NET Core's data-access lesson]], where EF Core gets the same counting treatment (the N+1 counted and fixed with `Include`, untracked reads with `AsNoTracking`) behind the same repository seam — this lesson models the shapes once, in Java terms, and links there rather than duplicating it. The storage underneath both is [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]]. Second, no project tree: this lesson prints ORM fragments and runs one fake-session programme, so there are no project files to map — the project-grounded spine is section 06. Run status: the lifecycle programme (`EntityLifecycleCheck`) was compiled and run over fakes with plain `javac`; every Hibernate, JPA and Spring Data spelling is a labelled fragment, and every query count is a labelled model, because no ORM jar exists on this machine to count real queries with.

## Terms used in ORM
<!-- bite: d002f374-6436-492a-a597-09ead8a6053c -->

1. **Entity**: A Java object mapped to a table row. Its class carries `@Entity`, its primary-key field carries `@Id`, and relationships to other entities are object references, not foreign-key columns written by hand.
2. **Persistence context**: The session-scoped first-level cache an `EntityManager` keeps for *managed* entities. Changes to a managed entity are flushed to the database automatically at transaction commit — **dirty checking** — so you often don't call `save()` at all.
3. **Lazy loading**: Deferring a relationship's load until it is first accessed (`FetchType.LAZY`). **Eager loading** (`FetchType.EAGER`) loads it with the parent immediately.

## Terms used in ORM: continued
<!-- bite: 152e6adc-0145-4ee3-8630-46caaca002ec -->

4. **N+1 problem**: Loading a list of $N$ parents in one query, then firing one more query per parent when a lazy relationship is touched — $N+1$ queries where a single join would do.
5. **Detached entity**: An object that *was* managed but no longer is — the session closed or it was explicitly detached. Edits to it are no longer flushed; that silent difference is a classic production confusion.

**Done when** each term can be pointed at in the lifecycle run below — `MANAGED`, `DETACHED`, `REMOVED` are printed there over fakes.

## What an ORM does: the entity and the generated repository
<!-- bite: bb214bf1-b5a8-4d80-b109-118d4ca4f32f -->

Source shapes, labelled fragments (no ORM jar on this machine):

```java
@Entity
@Table(name = "transactions")
public class Transaction {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false)
    private BigDecimal amount;
    @ManyToOne(fetch = FetchType.LAZY)
    private Merchant merchant;
}
```

## What an ORM does: the generated repository
<!-- bite: 0852d4c2-2e39-4a8a-9108-2cb273496318 -->

With Spring Data JPA, a repository is just an interface — the implementation is generated:

```java
public interface TransactionRepository extends JpaRepository<Transaction, Long> {
    List<Transaction> findByMerchantIdAndAmountGreaterThan(String merchantId, BigDecimal amount);
    // no body — Spring derives the SQL from the method name
}
```

And the N+1 fix, in the same fragment register: fetch the relationship in the same query (`join fetch` in JPQL, or `@EntityGraph` on the repository method) so touching `merchant` afterwards costs no extra query. The counts are the next bite's job.

## The concepts that bite
<!-- bite: 93640848-bdb3-471c-938b-8312db1ec486 -->

- **Entity lifecycle & the persistence context** — an `EntityManager` tracks *managed* entities in a first-level cache; changes to a managed entity are flushed to the DB automatically at transaction commit (**dirty checking**) — you often don't call `save()` at all. Entities move through transient → managed → detached → removed states, and misunderstanding which state an object is in is a top source of "why didn't my change persist / why did it persist twice" confusion.
- **Lazy vs eager loading** — `FetchType.LAZY` defers loading a relationship until it's accessed; `EAGER` loads it immediately. Lazy is the sane default, but accessing a lazy relationship *after* the transaction/session closed throws `LazyInitializationException` — a rite-of-passage Hibernate error.
- **The N+1 problem** — the ORM's most infamous performance trap. Loading 100 transactions and then touching each one's `merchant` fires 1 query for the list + 100 more for the merchants = 101 queries where a single join would do. The fix is a `join fetch` / `@EntityGraph` / batch fetching — but you only spot it if you're watching the generated SQL, which is exactly the danger of an ORM: it hides the SQL until the SQL is the problem.

## The concepts that bite: the counts, as models
<!-- bite: 2f466508-1130-4213-b5df-84997d04526e -->

No ORM ran on this machine, so these are **modelled** counts — arithmetic over the stated shapes, asserted in the diagram script, never observed from a Hibernate session. Loading $100$ transactions costs $1$ query; then touching each one's lazy `merchant` costs one more query per transaction, $100$ more, for $1 + 100 = 101$ queries total. One `join fetch` carries merchants in the first query: $1$ total. Batch fetching with a batch size of $10$ fetches the hundred merchants in $100 / 10 = 10$ extra queries: $1 + 10 = 11$ total. Eager loading folds the relationship into the parent query (one joined query, or a second query for the whole collection — implementation-shaped, hence "modelled" either way). The EF Core sibling lesson counts the same trap in C# and fixes it with `Include`, watching query counts instead of wall-clock — [[backend/frameworks/aspnet-core/02-the-core-backend/015-data-access|ASP.NET Core data access]].

## Worked example 1: the lifecycle, over fakes
<!-- bite: ae70f2c8-26ca-4a91-a60d-085b60891dbf -->

**Step 1** — save as `EntityLifecycleCheck.java` and run it. This is a fake session in plain Java, not Hibernate: it models the four states and dirty checking so the *shapes* are run for real while every ORM spelling stays a fragment. Three transactions: persist all three, edit the first in place (no save call), detach the second, remove the third, commit. Predict the flushed list's length and the lazy-load attempt's fate.

```java
import java.util.ArrayList;
import java.util.List;

public class EntityLifecycleCheck {
    enum State { TRANSIENT, MANAGED, DETACHED, REMOVED }

    static class Transaction {
        String id;
        long amountCents;
        State state = State.TRANSIENT;

        Transaction(String id, long amountCents) {
            this.id = id;
            this.amountCents = amountCents;
        }

        String describe() { return id + " amount=" + amountCents + " state=" + state; }
    }

    static class FakeSession {
        private final List<Transaction> managed = new ArrayList<>();
        private final List<String> flushed = new ArrayList<>();
        private boolean open = true;

        void persist(Transaction t) {
            t.state = State.MANAGED;
            managed.add(t);
        }

        void detach(Transaction t) {
            t.state = State.DETACHED;
            managed.remove(t);
        }

        void remove(Transaction t) {
            t.state = State.REMOVED;
            managed.remove(t);
        }

        void commit() {
            for (Transaction t : managed) {
                flushed.add("UPDATE transactions SET amount=" + t.amountCents + " WHERE id=" + t.id);
            }
            managed.clear();
            open = false;
        }

        String loadMerchantNameLazy(Transaction t) {
            if (!open) throw new IllegalStateException("LazyInitializationException: could not initialize proxy - no Session");
            return "merchant-of-" + t.id;
        }
    }

    public static void main(String[] args) {
        FakeSession session = new FakeSession();
        Transaction t1 = new Transaction("tx-1", 5000);
        Transaction t2 = new Transaction("tx-2", 7500);
        Transaction t3 = new Transaction("tx-3", 9900);
        System.out.println("new      " + t1.describe());

        session.persist(t1);
        session.persist(t2);
        session.persist(t3);
        System.out.println("persist  " + t1.describe() + " | " + t2.describe() + " | " + t3.describe());

        t1.amountCents = 5500;
        session.detach(t2);
        session.remove(t3);
        System.out.println("edited t1 in place, detached t2, removed t3");
        System.out.println("         " + t1.describe() + " | " + t2.describe() + " | " + t3.describe());

        session.commit();
        System.out.println("commit flushed (dirty checking, no save call) = " + session.flushed);
        System.out.println("detached t2 edits are NOT flushed: amount still " + t2.amountCents + " in the flushed list above");

        try {
            session.loadMerchantNameLazy(t1);
            System.out.println("lazy load after close: unexpectedly succeeded");
        } catch (IllegalStateException e) {
            System.out.println("lazy load after close -> " + e.getMessage());
        }
    }
}
```

## Worked example 1: what it printed
<!-- bite: 783f2243-f327-4116-9484-df630ee849f3 -->

It printed `new tx-1 amount=5000 state=TRANSIENT`, then all three `MANAGED` after persist, then the edited/detached/removed trio (`tx-1 amount=5500 state=MANAGED`, `tx-2 ... DETACHED`, `tx-3 ... REMOVED`). Commit flushed exactly one line — `[UPDATE transactions SET amount=5500 WHERE id=tx-1]` — with no save call anywhere in the programme: the dirty-checking shape, run over fakes. The detached `tx-2` and removed `tx-3` contributed nothing, which is the state system's whole point and its whole danger (edit a detached entity and nothing persists, silently, until someone asks where the change went). Finally: `lazy load after close -> LazyInitializationException: could not initialize proxy - no Session` — the rite-of-passage error's shape, modelled.

**Done when** your run shows the same four states, the one-line flushed list, and the refused lazy load.

## Seeing the query shapes
<!-- bite: 5f22ae3b-1a50-42e5-9cce-147f01af4399 -->

The modelled query counts and the fake-run lifecycle in one picture. Every count here is labelled modelled — no Hibernate session ran on this machine.

![ORM query shapes modelled from the lesson arithmetic: lazy touching of 100 merchants costs 101 queries where one join fetch costs 1 and batch fetching ten at a time costs 11, the lifecycle over fakes ran transient to managed with one dirty-checked flush at commit and detached edits not flushed, and a lazy load after the session closed is refused with could not initialize proxy](images/java-orm-query-shapes.svg)

## When an ORM helps — and when raw JDBC wins
<!-- bite: 768f808a-4198-4383-8f19-b2c3a38b58b3 -->

An ORM earns its keep on a **rich domain model with lots of entity types and relationships** and mostly transactional, per-record CRUD — the typical business/CRUD backend. It removes enormous boilerplate and gives you caching, dirty checking, and portability.

It gets in the way for exactly the profile the record-generator pipeline had:

| | ORM (Hibernate/JPA) | Raw JDBC (what the pipeline used) |
|---|---|---|
| Bulk insert of millions of rows | Fights you — per-entity tracking, flush/clear tuning, still slower | Direct control: `addBatch`/`executeBatch`, `rewriteBatchedStatements`, `LOAD DATA` |
| Control over exact SQL | Abstracted away | Total — you write the statement |
| Boilerplate for simple CRUD | Minimal | More (manual mapping) |
| Hidden performance cliffs | N+1, lazy-load surprises, dirty-check overhead | None hidden — the SQL is the code |

## When an ORM helps: the pipeline's verdict
<!-- bite: a6362eb1-96d5-4643-acaa-adab12663d29 -->

The pipeline needed batch inserts at 30k+ rows/sec with `rewriteBatchedStatements=true` and load-then-index tuning ([[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing]]). An ORM's per-entity persistence context is the *wrong tool* for that — the entity tracking overhead is pure cost when you're firehosing rows. **Choosing JDBC there was a correct engineering decision, and being able to articulate why (against the ORM default) is the point of knowing both.** The $30$k-rows-per-second figure is the original project's reported rate, kept as its claim; no bulk rate was remeasured here.

## The landscape
<!-- bite: 2963777b-bd47-41cd-98ee-feee9d3b309d -->

**Hibernate** dominates. **EclipseLink** is the other major JPA implementation. **Spring Data JPA** sits on Hibernate for most Spring apps. **jOOQ** is the interesting middle ground — type-safe SQL as Java (not object-mapping), giving ORM-like safety with JDBC-like control. **Ebean** (a roadmap.sh node) is a lighter-weight ORM with a simpler session model than JPA. **MyBatis** maps hand-written SQL to objects — SQL-first, mapping-second, closer to the JDBC end.

## The Java in this lesson
<!-- bite: bfd66ccb-fcf4-4f9e-a2a9-6706a94ba1c9 -->

1. **Lifecycle over fakes, run**: `EntityLifecycleCheck` compiled warning-free and printed `TRANSIENT → MANAGED → DETACHED/REMOVED`, a one-line dirty-checked flush at commit with no save call, and the refused lazy load after close. The states and flush rule are specification shapes modelled over fakes — no Hibernate code ran.
2. **Query counts, modelled**: $101$ (lazy, $100$ transactions), $1$ (join fetch), $11$ (batch fetch $10$) — arithmetic asserted in `scripts/diagrams/java_course.py`, labelled modelled in text and picture.
3. **Fragments, labelled**: the `@Entity` class, the generated `JpaRepository` interface, and the `join fetch`/`@EntityGraph` fix shape. Doctrine-level crossover: EF Core's counted treatment lives in [[backend/frameworks/aspnet-core/02-the-core-backend/015-data-access|ASP.NET Core data access]]; the B-tree storage underneath is [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]].

## Common pitfalls and traps
<!-- bite: 9862e6ff-1de3-413d-a093-da5e020b368b -->

1. **Touching lazy relationships in a loop.** $100$ parents become $101$ queries before anyone profiles anything; the SQL is hidden until the SQL is the problem. Count queries; fix with join fetch, entity graph or batch fetching.
2. **Accessing lazy state after close.** `LazyInitializationException` at best, a silently stale detached object at worst — choose the fetch boundary inside the session on purpose.
3. **Editing a detached entity and expecting a flush.** Dirty checking only watches managed entities; the fake run's detached `tx-2` proved shape-silence, not an error.
4. **Reaching for the ORM default on a bulk pipeline.** Per-entity tracking is pure cost when firehosing rows; the projects' JDBC choice was the engineering decision, not a shortcut.

## Check your understanding
<!-- bite: 3ac523ad-c5a0-4a52-ba4e-c5499fc2c7f6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f419dc4" -->
   Which pairing is correct?

   - [x] JPA is the specification; Hibernate is an implementation of it
   - [ ] JPA is the implementation; Hibernate is the specification
   - [ ] Spring Data JPA replaces both of them

   <details><summary>Answer</summary>

   JPA the specification, Hibernate the implementation that actually runs. Spring Data JPA sits on top of Hibernate generating repository implementations — three layers, constantly conflated, separated in the opening bite.

   </details>

2. <!-- q: exact id="17aff7cb" answer="101" -->
   A query loads $100$ transactions, then code touches each one's lazy `merchant`. Type the total number of SQL queries fired.

   <details><summary>Answer</summary>

   $101$. One step at a time: the list query costs $1$; each lazy touch costs $1$ more, $100$ touches cost $100$; $1 + 100 = \mathbf{101}$ — the modelled N+1 count.

   </details>

3. <!-- q: gap id="c4af804f" answers="dirty checking" -->
   A managed entity's changes are flushed at commit without any `save()` call. This automatic flushing is called ___.

   <details><summary>Answer</summary>

   Dirty checking. The persistence context tracks managed entities and writes their changes at commit — Worked example 1's fake session flushed `tx-1`'s in-place edit with no save call, exactly one `UPDATE` line.

   </details>

4. <!-- q: open id="b9c73b28" -->
   A lazy relationship is accessed after the session has closed. State what happens, why, and the modelled fix the lesson pairs with it.

   <details><summary>Answer</summary>

   Model answer: it throws `LazyInitializationException` — the proxy backing the lazy field cannot initialize with no session to load through (modelled in Worked example 1's refusal line). The fix is choosing the fetch boundary deliberately: join-fetch/entity-graph the relationship inside the session, or batch-fetch it, so nothing needs loading after close. Lazy stays the sane default; the boundary is the decision.

   </details>

5. <!-- q: mcq id="03f2ce79" -->
   Why was raw JDBC the correct tool for the record-generator's bulk pipeline, in this lesson's terms?

   - [ ] ORMs cannot insert rows at all
   - [x] Per-entity persistence-context tracking is pure overhead when firehosing rows, while JDBC batch control writes the exact statement
   - [ ] Hibernate only works with one table at a time

   <details><summary>Answer</summary>

   The tracking overhead is the cost. Bulk insert wants `addBatch`/`executeBatch` control and load-then-index tuning, not a managed-entity cache dirty-checking a million rows; choosing JDBC there was the correct engineering decision, articulable against the ORM default.

   </details>

6. <!-- q: exact id="f312b3f8" answer="11" -->
   $100$ transactions are loaded and their merchants batch-fetched $10$ at a time. Type the modelled total query count.

   <details><summary>Answer</summary>

   $11$. One step at a time: the list query costs $1$; merchants in batches of $10$ cost $100 / 10 = 10$ queries; $1 + 10 = \mathbf{11}$ — between the $101$ lazy count and the $1$ join-fetch count.

   </details>

## Check your understanding: worked problems
<!-- bite: 9811fb6b-e2e7-448b-a38e-16cdf728c857 -->

1. <!-- q: exact id="7f1c1e79" answer="51" -->
   A query loads $50$ orders, then code touches each one's lazy customer. Type the total modelled query count.

   <details><summary>Answer</summary>

   $51$. One step at a time: list query $1$; lazy touches $50$; $1 + 50 = \mathbf{51}$.

   </details>

2. <!-- q: exact id="ab296beb" answer="5" -->
   $100$ transactions' merchants are batch-fetched at batch size $25$. Type the modelled total query count.

   <details><summary>Answer</summary>

   $5$. One step at a time: list query $1$; batches cost $100 / 25 = 4$ queries; $1 + 4 = \mathbf{5}$.

   </details>

3. <!-- q: mcq id="896fb72c" -->
   A repository method must return orders with their customers in one round trip for a hot list endpoint. Which modelled shape fits?

   - [ ] Lazy loading, touched in the rendering loop
   - [x] Join fetch / entity graph, fetching customers with the orders
   - [ ] Eager loading on every entity in the system, just in case

   <details><summary>Answer</summary>

   Join fetch: one query carries parents and relationships — modelled count $1$ against the lazy $N+1$. Eager-everywhere pays the joined cost on paths that never touch the relationship; lazy in a loop is the $101$-query trap with extra steps.

   </details>

4. <!-- q: open id="61f59343" -->
   A detached entity's fields are edited and committed, but the database never changes and no error fires. Explain the mechanism in this lesson's terms and name the state transition that caused it.

   <details><summary>Answer</summary>

   Model answer: dirty checking only flushes *managed* entities tracked in the persistence context. Detaching (or closing the session) moved the object to `DETACHED`; edits after that are invisible to the flush, silently — the fake run's `tx-2` shape. The fix is re-attaching/merging inside a session, or not detaching in the first place; the diagnosis is naming the state, not hunting for a missing `save()`.

   </details>

## Practice, not just theory
<!-- bite: 9924a6eb-ce36-4cf9-aa57-582cc52e4c04 -->

1. Extend `EntityLifecycleCheck` into `EntityLifecycleV2Check`: add a `merge` path that re-attaches the detached transaction before commit, and print the flushed list — it should now contain both updates.
2. Write the query-count model for your own numbers ($N$ parents, batch size $b$, join fetch) as three printed lines, then check them against the $100/10$ case ($1$, $11$, $101$) before trusting your formula on new numbers.
3. Take the Spring Data repository fragment and hand-write the JDBC equivalent (statement, binds, row mapping) beside it; list in a comment which lines the ORM would have generated for you and which it would have hidden.

**Done when** your merge prints a two-line flush, your three counts match the modelled case, and your JDBC twin compiles with the generated-vs-hidden lines named.

## Tradeoffs, limits and extensions
<!-- bite: 67dfac87-5b7d-4f8b-8638-f66616dd78a9 -->

Run over fakes: the four lifecycle states, dirty-checked flushing with no save call, detached-edit silence, and the refused lazy load after close. Modelled, never observed from an ORM: every query count ($101$/$11$/$1$), eager-loading query shapes, and the batch-fetch arithmetic. Labelled fragments: `@Entity` mapping, generated repositories, `join fetch` and `@EntityGraph` spellings, and the whole landscape paragraph (Hibernate, EclipseLink, jOOQ, Ebean, MyBatis) as reference geography. The pipeline's $30$k-rows-per-second JDBC rate is the original project's claim, not a remeasurement. The tradeoffs are the originals': ORM boilerplate removal and caching against hidden SQL and state surprises; raw JDBC control against manual mapping. EF Core's counted version of the same decision is [[backend/frameworks/aspnet-core/02-the-core-backend/015-data-access|ASP.NET Core data access]]; the B-tree mechanics under the indexes are [[databases/12-b-trees-and-indexes-1/index|B-Trees and Indexes]]; the bulk pipeline itself is [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]].

## Before moving on
<!-- bite: 20ae778c-732b-45f1-918f-710e3ebc0735 -->

The ORM's shapes are named, counted as models, and the lifecycle run over fakes; the projects' refusal of it for bulk work is stated as the engineering decision it was. Section 05 between here and section 06 is a signpost — the web and API material moved to the Spring Boot subject, and this lesson's chain continues past it. Section 06 is where the subject's own projects take over: queues, consumers and the pipeline these persistence choices were made for.

**Next:** [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|01 — Messaging with RabbitMQ]] (section 06 — Applied Systems, the project-grounded spine).

## Related
<!-- bite: 61befb56-f0e5-4f60-8a5e-7c8d3d14e046 -->
- [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|JDBC & Data Modeling]] — the layer under the ORM, and what the projects actually used
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — why the bulk pipeline stayed on JDBC
- [[languages/01-java/03-tooling/02-dependency-injection|Dependency Injection]] — how Spring Data repositories get injected

## About this lesson
<!-- bite: ad02ef1c-3784-44df-b3eb-6ea4b2b7d850 -->

- **Source:** **[reference — the projects deliberately used raw JDBC, not an ORM]**. That choice is itself the most useful lens here: knowing what an ORM does lets you say *why* raw JDBC was right for a high-throughput bulk pipeline, rather than reaching for Hibernate reflexively. Covered from [roadmap.sh Java](https://roadmap.sh/java).
- **Run-verified:** `EntityLifecycleCheck` compiled with `javac -Xlint:all -d out` and run (states `TRANSIENT`/`MANAGED`/`DETACHED`/`REMOVED` printed, one dirty-checked `UPDATE` flushed at commit with no save call, detached edits not flushed, lazy-after-close refused) — over fakes, labelled as such in place. The picture's counts are asserted by `scripts/diagrams/java_course.py` as models.
- **Modelled, not observed:** N+1 counts ($1 + 100 = 101$ lazy; $1$ join fetch; $1 + 10 = 11$ batch-fetched) — arithmetic over stated shapes. Toolchain verdict: bounded search of the local Gradle cache found no `hibernate-core` jar and no Spring Data jar (only `spring-data-bom`/`spring-amqp-bom` POMs, plus `spring-core`/`spring-context`/`spring-beans` jars that no lesson here runs against), so no Hibernate session was run and no generated SQL was observed.
- **Fragments, not run:** `@Entity`/`@Table`/`@ManyToOne` mapping, the generated `JpaRepository` interface, `join fetch`/`@EntityGraph` spellings, and the landscape paragraph. The $30$k-rows/sec pipeline rate is the original project's reported claim.
- **Level:** Intermediate (reference lesson, deliberately so — the projects' JDBC choice is the point). **Covers:** JPA/Hibernate/Spring Data layering, entity lifecycle and dirty checking, lazy vs eager loading with `LazyInitializationException`, the N+1 problem counted as a model with its join-fetch and batch-fetch fixes, the ORM-vs-JDBC decision table, and the implementation landscape.
