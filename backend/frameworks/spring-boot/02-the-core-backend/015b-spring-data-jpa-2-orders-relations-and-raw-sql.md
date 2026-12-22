---
id: aebf4252-9de4-47c5-895d-1b03222c41e8
---

# Optional 015b: Spring Data JPA 2: Orders, Relations and Raw SQL

**The JPA orders repository is the orders repository rewritten on Spring Data JPA, so it takes the last plate safely the way the hand-written transaction did.**

## Before you start
<!-- bite: af6b46f9-97b6-4fa4-b95b-e74f8adb83f0 -->

You should have [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|Optional 015a: Spring Data JPA 1]] done: `DishEntity` validated against `V001`, `JpaMenuRepository` answering under the `jpa` profile, orders still on Spring JDBC.

After this lesson you will be able to:

1. Place an order in JPA with a guarded update, where a count of zero means "too late".
2. Spot the guarantee the idiomatic version loses — the price read — and restore it with one native statement, keeping Data with PostgreSQL 3's promise word for word.
3. Load orders with their dishes three ways, and count the statements each shape sends: 51 lazy, 2 batched, 1 joined fetch — labelled modelled until your statistics log confirms them.
4. Say who owns migrations when Hibernate is on the classpath, and why the answer here stays Flyway.

## What the JPA orders repository is
<!-- bite: 076ecf02-e47f-4f35-8e31-1a61b7ada54d -->

The menu runs on JPA; orders still run on Data with PostgreSQL 3's transaction. Can JPA carry the last plate? The hand-written JDBC transaction holds the guarded `UPDATE ... RETURNING price_naira`, the price read inside the transaction, the whole careful dance. This lesson swaps that second repository in too, and does it honestly: first the idiomatic JPA way, then the version that keeps the price guarantee word for word. Along the way: relations counted three ways, and who owns migrations from now on.

## Where we stopped
<!-- bite: 55731b94-2275-423a-bb6c-16a515682091 -->

The app's mixed state, detour branch: `JpaMenuRepository` for the menu under `jpa`, `PgOrdersRepository` for orders under `postgres` — never both profiles at once (015a's pitfall 1), so the branch runs one profile per swap. The pool is shared; the tables are Flyway's; `ddl-auto=validate` watches the entity descriptions.

## Step 1: the order entity and its dish
<!-- bite: 15a048b8-ad14-4c3f-ac8d-a5fdc31b5888 -->

Two mappings carry this lesson. `orders/OrderEntity.java`, against `V002`: the many-to-one side is `@ManyToOne` pointing at the dish, deliberately **lazy** — the default for `@ManyToOne` is eager, and eager here would join-fetch every dish on every order read, hiding the counting lesson Step 4 exists to teach. Choosing lazy on purpose, and then counting what lazy costs, is the honest order. And `created_at`, which the record needs but the entity must never write (the database stamps it), appears with `insertable = false, updatable = false` — 015a's forward reference, kept:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.DishEntity;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.OffsetDateTime;

@Entity
@Table(name = "orders")
public class OrderEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "dish_id")
    private DishEntity dish;

    private int quantity;

    @Column(name = "total_naira")
    private int totalNaira;

    private String status;

    @Column(name = "created_at", insertable = false, updatable = false)
    private OffsetDateTime createdAt;

    public OrderEntity() {
    }

    public OrderEntity(DishEntity dish, int quantity, int totalNaira) {
        this.dish = dish;
        this.quantity = quantity;
        this.totalNaira = totalNaira;
        this.status = "pending";
    }

    public Order toOrder() {
        return new Order(id, dish.getId(), quantity, totalNaira, status, createdAt);
    }
    // getters and setters for the remaining fields, in 015a's pattern
}
```

And `DishEntity` gains the other direction — the lazy collection lesson 015 promised would throw outside a transaction:

```java
    @OneToMany(mappedBy = "dish", fetch = FetchType.LAZY)
    private List<OrderEntity> orders = new ArrayList<>();
```

No cascade, deliberately: with no `cascade = CascadeType.REMOVE`, deleting a dish flushes a plain `DELETE` that the foreign key refuses (015a's trap, still shut). Add cascade removal here and Hibernate would delete the orders first — possibly what some other shop wants, never what Mama Put's 409 promises. The default is the policy; the annotation's absence is the decision, stated so a reviewer does not "fix" it.

`orders/JpaOrderRepository.java` is the menu pattern again, plus the one custom query Step 4 needs:

```java
package com.mamaput.mamaput.orders;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface JpaOrderRepository extends JpaRepository<OrderEntity, Long> {

    @Query("select o from OrderEntity o join fetch o.dish order by o.id")
    List<OrderEntity> findAllWithDish();
}
```

## Step 2: the idiomatic version, losing its guarantee
<!-- bite: 13dc85f9-63ad-41d3-a5b9-dab956ed0bf0 -->

`orders/JpaOrdersRepository.java`, first attempt — the way the tutorials teach it. Read the dish, check in Java, decrement the field, save both, all inside the transaction the repository call runs in:

```java
    @Transactional
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        Optional<DishEntity> found = dishes.findById(dishId);
        if (found.isEmpty()) {
            return Optional.empty();
        }
        DishEntity dish = found.get();
        if (!dish.isAvailable() || dish.getPortionsLeft() < quantity) {
            return Optional.empty();
        }
        int priceNaira = dish.getPriceNaira();
        dish.setPortionsLeft(dish.getPortionsLeft() - quantity);
        dishes.save(dish);
        OrderEntity order = new OrderEntity(dish, quantity, priceNaira * quantity);
        return Optional.of(orders.save(order).toOrder());
    }
```

Swap the orders line (the `jpa` profile now also selects this adapter over the JDBC one; the in-memory orders class carries the amended `!postgres & !jpa` expression from 015a) and race two orders for one plate. It *mostly* works on a quiet day, which is what makes it dangerous. Two failures hide in it:

1. **Check-then-act, in Java.** Two transactions read `portionsLeft = 1` into two managed entities, both pass, both decrement their own copy to 0, both flush. The `CHECK (portions_left >= 0)` refuses the second flush — with a `DataIntegrityViolationException` at commit, not a clean "too late". The customer who lost the race gets a 500 where Data with PostgreSQL 3 answered 422, and the winner's price arithmetic happens on a stale entity. Hibernate offers pessimistic locking (`@Lock(LockModeType.PESSIMISTIC_WRITE)`) to close this — and it is still read-check-write wearing a lock, closing the race by making the second transaction wait to learn the same stale answer.
2. **The price window.** `priceNaira` was read in an earlier statement than the decrement. A price `PATCH` committing in between charges this order yesterday's price — the exact guarantee the JDBC version's `RETURNING` exists to keep ("charged at the price the plate was taken at").

Read it once more and you can see the shape of the fix: the condition and the change must return to **one statement**, and the price must come back **from that statement**. JPA has a door for exactly that. It is not entity-shaped, and that is the point.

## Step 3: restore the guarantee with one native statement
<!-- bite: 2f87402a-4b6c-462d-944b-5389feb194c3 -->

Replace `placeTakingPortions` with the exact statement from Data with PostgreSQL 3, run through JPA's `EntityManager` as a native query — the escape hatch from lesson 015, doing its one job:

```java
    @Transactional
    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        List<Integer> prices = entityManager.createNativeQuery(
                        "UPDATE dishes SET portions_left = portions_left - :quantity "
                                + "WHERE id = :dishId AND available AND portions_left >= :quantity "
                                + "RETURNING price_naira")
                .setParameter("dishId", dishId)
                .setParameter("quantity", quantity)
                .getResultList();
        if (prices.isEmpty()) {
            return Optional.empty();
        }
        OrderEntity order = new OrderEntity(
                dishes.getReferenceById(dishId), quantity, prices.get(0) * quantity);
        return Optional.of(orders.save(order).toOrder());
    }
```

(`entityManager` is an injected `@PersistenceContext EntityManager` field; `dishes.getReferenceById(dishId)` hands the new order its dish association without a `SELECT` — the dish row's existence is already proven by the guarded update that just matched it, and a reference that turns out wrong would fail at flush on the foreign key, rolling the decrement back with the insert.)

Three things make this the production shape rather than a relapse into hand-writing everything:

- **It is parameterised.** `:quantity` and `:dishId` are bound parameters, the Data with PostgreSQL 2 rule in native dress. Pasting values into the string would rebuild SQL injection inside the ORM.
- **It sits inside the same transaction** the adapter already runs in, on the same connection persistence context work uses below. Plain work (`findById`, `updateStatus`, the create) stays entity-shaped; the one statement where the guarantee lives goes native. That is the hybrid pattern, in one method.
- **It is honest about what the Java Persistence Query Language cannot say.** A bulk update in that language — `@Modifying @Query("update DishEntity d set d.portionsLeft = d.portionsLeft - :q where ...")` — returns an affected-row *count*, never the price, and bulk updates bypass the persistence context (a dish entity loaded earlier in this transaction would still show the old portions). Returning the count closes the race but not the price window: you would read the price in a second statement and charge from that. Only `RETURNING` in the taking statement keeps the promise word for word. When Hibernate's query language grows a returning clause worth trusting, revisit; until then, native is the honest door.

Run the race again — two orders, one plate; twenty for five. One gets 201, the rest 422 `not-enough-portions`, every time, and every order's total is the price from its taking statement. Look at *why* once more: the condition and the change are still one statement on one row, so Postgres still locks the row and re-checks for the loser. The ORM changed who writes the other 95% of the SQL. It did not change where the guarantee lives, because guarantees live in the database or nowhere.

## Step 4: relations, and counting what you send
<!-- bite: 1d3b53a6-2e66-4dba-ab40-1b86db2664ac -->

The kitchen screen wants orders with dish names. Three shapes, three statement counts — **modelled** arithmetic below (1 + 50, 2, 1), labelled as a model because nobody ran Hibernate while writing this lesson; Step 4's statistics snippet is how you confirm or correct them on your machine, and LIVE 151 queues the confirmation. The arithmetic itself is exact; which counts your pinned Hibernate version *actually* sends is the live part.

![Counting statements for 50 orders with their dish names: lazy loading sends 51 statements, a two-step batch sends 2, and a join fetch sends 1; if all 50 orders pointed at one dish, lazy loading would send 2 because the persistence context already holds that dish.](../../../images/sb3-counted-queries.svg)

**Lazy, in a loop (51).** Load 50 orders, then touch each dish inside one transaction:

```java
// scratch counting demo — not app code; run inside a @Transactional test or shell
List<OrderEntity> page = orders.findAll(Sort.by("id"));
for (OrderEntity order : page) {
    System.out.println(order.getId() + " " + order.getDish().getName());
}
```

`findAll` is 1 statement. Each first `getDish()` touch per distinct dish is 1 more — **51** for 50 orders over 50 different dishes. Two honest caveats, both from lesson 015: all 50 orders pointing at *one* dish costs 2 in total (the identity map already holds that dish after the first touch), and the same loop *outside* a transaction throws `LazyInitializationException` on the first touch — the boundary announcing itself. In app code the adapter never lets this loop exist: it maps to `Order` records inside the transaction (and `toOrder()` reads only the lazy dish's *id*, which the foreign key already carries — `dish.getId()` on a lazy proxy does not initialise it).

**Two-step batch (2).** Load the orders, collect the dish ids, load the dishes in one `IN` query, stitch in a map:

```java
List<OrderEntity> page = orders.findAll(Sort.by("id"));
Map<Long, String> names = dishes.findAllById(
                page.stream().map(o -> o.getDish().getId()).distinct().toList())
        .stream().collect(java.util.stream.Collectors.toMap(
                DishEntity::getId, DishEntity::getName));
```

2 statements, whatever the page size, and no join repetition. This is also the shape to reach for when the "many" side is the collection (`DishEntity.orders`): a join would repeat each dish per order row.

**Join fetch (1).** The query declared in Step 1 — one joined statement, dish names already populated, safe to map after the loop because nothing lazy remains. For a `@OneToMany` collection the same trick multiplies parent rows (50 dishes with their orders join to 50+ rows of repeated dishes) and needs deduplication; for this many-to-one it is exact and simplest.

And the counting instrument, for the practice below — Hibernate statistics, on in the detour branch only:

```properties
spring.jpa.properties.hibernate.generate_statistics=true
```

```java
// scratch: read the counters around a shape
entityManagerFactory.unwrap(SessionFactory.class).getStatistics().clear();
// ... run one shape ...
long statements = entityManagerFactory.unwrap(SessionFactory.class)
        .getStatistics().getQueryExecutionCount();
```

Print the count per shape and compare with the modelled 51 / 2 / 1. If your version batches something the model did not (Hibernate's batch fetching settings can collapse lazy loads — a feature, discovered by counting, not by reading docs hopefully), the lesson's table is what gets corrected, in print, with your number. That is the habit lesson 015 asked for: the log is the truth, the model is the prediction.

## Step 5: the rest of the repository, and who owns migrations
<!-- bite: a833d133-8731-4c94-b8fd-d8a5bdc828f1 -->

`findById` and `updateStatus` are one-liners over `JpaOrderRepository` (`findById(...).map(OrderEntity::toOrder)`; load, `setStatus`, `save`). The adapter is complete: plain work entity-shaped, the guarded take native, entities mapped to records before any return crosses the boundary.

Who owns migrations now? You have two tools with opinions about one database: Flyway (`V001`, `V002`, the history table) and Hibernate. Two owners is not a plan, and here the decision is easier than in the sibling subjects (their ORMs bring migration tools that compete; Hibernate's schema generation is a development convenience, not a history keeper). **Flyway stays the owner.** Hibernate runs with `ddl-auto=validate` permanently in this branch: it compares the entities to the migrated tables at startup and refuses to boot on drift — the checked-against-migrations habit, enforced by the framework instead of by a comparison ritual. Schema changes are written as the next Flyway file, exactly as on the main track, and `validate` failing at startup is the entities telling you they have not caught up yet. Never `ddl-auto=update` against a database whose history you care about: it rewrites the schema to match the entities with no file, no review, and no record — the second-history problem wearing no uniform at all.

(If you were only visiting JPA for this detour, the honest move is the reverse of adopting: delete the branch — starter, entities, properties — and keep the JDBC repositories as they were. The interfaces made that a deletion rather than a rewrite, which was the point of building them in Structuring.)

## The Java in this lesson
<!-- bite: 098e2f3f-0ea2-447f-8302-efbe785e5628 -->

1. **`@ManyToOne(fetch = FetchType.LAZY)` stated aloud**: The fetch type is a counting decision before it is a mapping one. Inserted here on purpose so Step 4's lazy shape exists to be measured; in a real schema you would write the fetch the queries need and count to confirm.
2. **`insertable = false, updatable = false` on `createdAt`**: The entity reads the database-stamped column and promises never to write it. Without the pair, Hibernate would try to insert `null`/now from Java and fight the column default.
3. **`createNativeQuery(...).getResultList()` for `UPDATE ... RETURNING`**: JDBC reports returned rows for such a statement, and the native query API surfaces them. Bound parameters via `setParameter` — the named-bind rule, unchanged by the ORM around it.
4. **`getReferenceById`**: A lazy handle: no `SELECT` now, real row operations fail at flush if the id was wrong. Safe here because the guarded update just proved the row exists and matched.
5. **`join fetch`**: It instructs Hibernate to populate the association in the same joined statement. One query, fully initialised associations — the count Step 4 predicts, and the log verifies.

## Your project so far
<!-- bite: 5ace3850-2df2-4f71-8e93-94bc62c4dfe0 -->

```text
mama-put/
├── src/main/resources/application.properties  ← + generate_statistics (detour branch, counting only)
└── src/main/java/com/mamaput/mamaput/
    └── orders/
        ├── OrderEntity.java              ← NEW: @ManyToOne LAZY dish; read-only created_at
        ├── JpaOrderRepository.java       ← NEW: JpaRepository + findAllWithDish (join fetch)
        ├── JpaOrdersRepository.java      ← NEW: entity CRUD + native guarded take, @Profile("jpa")
        ├── InMemoryOrdersRepository.java ← @Profile("!postgres & !jpa") (detour branch only)
        └── (DishEntity gains the lazy @OneToMany orders collection, no cascade)
```

## Common pitfalls
<!-- bite: 6877391e-c2cb-4306-ba8d-3717615ff65f -->

1. **Read-check-write in Java, however idiomatic it looks.** Both transactions pass, the loser's flush eats a `CHECK` refusal, and the client gets a 500 for losing a race fairly. The condition belongs in the statement.
2. **Touching lazy associations outside the boundary.** Controllers, serializers and tests-without-transactions all meet `LazyInitializationException` (open-session-in-view off) or silently hold connections (on). Map inside; return records.
3. **Quoting the 51 without the shape.** One dish repeated 50 times lazy-loads in 2 statements. Count the shape you run; the identity map is part of the arithmetic.
4. **Bulk updates beside a loaded persistence context.** They bypass managed entities: the dish you read earlier still shows old portions. One statement, one truth — or flush first and know you did.
5. **`ddl-auto=update` "just for development".** It rewrites Flyway's tables to match the entities with no migration file. The first time it runs against a database anyone cares about is the incident.
6. **Adding cascade remove while tidying.** `@OneToMany(cascade = REMOVE)` on `DishEntity.orders` turns the 409 delete refusal into silent order deletion. Absence of cascade is the policy (Step 1).

## Check your understanding
<!-- bite: c259fd07-0d7c-47ec-8902-c62e8ca54e4e -->

Try each one before you open the answer.

1. <!-- q: exact id="b595f9a6" answer="51" -->
   Fifty orders, fifty different dishes, lazy loading inside one transaction, counted from a cold context. How many statements does the kitchen list send?

   <details><summary>Answer</summary>

   `51`: one for the orders (`findAll`), one per dish on first touch. The two-step batch sends 2 and the join fetch 1 — for this shape. All 50 orders on one dish, lazy sends 2 (identity map), which is why the count is always quoted with its shape.

   </details>

2. <!-- q: mcq id="e4bcf676" -->
   In the restored `placeTakingPortions`, where does the charged price come from, and why does it matter?

   - [ ] From a dish entity read before the decrement — fastest available
   - [x] From `RETURNING price_naira` on the guarded native update itself — the same statement that took the portions
   - [ ] From the client's request body, checked against the menu
   - [ ] From a second `SELECT` after the insert

   <details><summary>Answer</summary>

   The guarded statement hands the price back as it takes the portions, inside the transaction — Data with PostgreSQL 3's guarantee in native dress. The idiomatic version's earlier read reopened the stale-price window by one statement.

   </details>

3. <!-- q: open id="f82844ae" -->
   The counting loop from Step 4 runs but the `@Transactional` annotation is deleted from the scratch test. Walk what happens on each line, and name the setting that would mask it.

   <details><summary>Answer</summary>

   `findAll` still works (its own repository transaction). The first `getDish().getName()` touch, on a detached proxy with no open context, throws `LazyInitializationException`. Turning `spring.jpa.open-in-view` back on would extend the context across the test/request and hide it — at the price of a held connection, which is why the detour runs it off.

   </details>

4. <!-- q: gap id="8eb231f6" answers="native" -->
   The guarded take runs as a ___ SQL query through the `EntityManager`, because bulk updates in the Java Persistence Query Language return only a row count — never the price.

   <details><summary>Answer</summary>

   A native query. `UPDATE ... RETURNING price_naira` is SQL the Java Persistence Query Language cannot express faithfully; the escape hatch is parameterised, so it costs no injection safety.

   </details>

5. <!-- q: mcq id="cdb570bd" -->
   Who owns this database's migration history in the JPA detour?

   - [x] Flyway, permanently — Hibernate runs `validate` only, and refuses to boot when entities and tables drift
   - [ ] Hibernate, via `ddl-auto=update` at startup
   - [ ] Both, alternating by environment
   - [ ] Nobody; the entities' startup check replaces migrations

   <details><summary>Answer</summary>

   Flyway. `validate` is a comparison, not a history: it can refuse a drifted schema, but it cannot tell you how the tables got that way, or rebuild last month's database. One owner, reviewed files, exactly as on the main track.

   </details>

## Practice
<!-- bite: cd11b70b-ddfe-449f-8524-5f2dd9820e11 -->

1. Turn `generate_statistics` on for one run. Count all three kitchen-list shapes (lazy in a transaction, two-step, join fetch) over a seeded 50-orders-over-50-dishes set and write the three numbers beside the modelled 51 / 2 / 1. Where they differ, the statistics log wins — write down what your version actually sent. Then re-run lazy with all 50 orders on one dish and explain the number you get.
2. Race the JPA orders repository: two orders for one portion, then twenty for five, through the HTTP routes under the `jpa` profile. Confirm one 201 and the rest 422, and that no `DataIntegrityViolationException` reaches a client log line as a 500.

**Done when** your three counted numbers are written down with the shape each belongs to, the same-dish lazy count is explained by the identity map, and the race through JPA gives exactly the Data with PostgreSQL 3 finish line.

## Before moving on
<!-- bite: 1303c2d9-1e53-4279-b086-da0de285384b -->

The orders run on JPA behind the same interfaces: relation counted, guarantee restored with a native statement inside the transaction, migrations still Flyway's. The menu needed one translation (flush-time `DataIntegrityViolationException`); orders needed the escape hatch — the hybrid pattern, proven on the hardest query in the project.

The second pair starts from the same JDBC state and takes the opposite road: not entities at all, but SQL you write, checked by the compiler against classes generated from this very schema.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/015c-jooq-1-the-menu-repository|Optional 015c: jOOQ 1]]. **Next (main track, anytime):** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: bdbf8310-ed04-46dc-9ff9-6e4097f0012f -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|Optional 015a]]: the menu repository and entity this builds on
- [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: the JDBC original whose guarantee this version keeps
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: join versus batch, and counting the queries

## About this lesson
<!-- bite: 2203952f-0a60-42fa-95d0-93b7248eb246 -->

- **Not run yet:** written without running against a real Spring Boot application (no Maven and no Spring jars locally, and no network installs were made). Every class printed here was compiled while writing against hand-written stubs for the Spring Data JPA and Hibernate statistics APIs, and the guarded native statement's SQL shape was exercised on the labelled scratch `postgres:16-alpine` — stubs and scratch SQL prove syntax and statement semantics, NOT Hibernate's flushing, lazy loading, statistics counts or native-query row handling. The 51 / 2 / 1 counts in Step 4 are modelled arithmetic for the stated shape, labelled as such in the lesson, with confirmation queued in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`, entry 151: follow the lesson in your Mama Put project, fix whatever the run shows in the lesson, then delete this line and those rows.

**Level:** Intermediate, optional. Optional lesson 015b in [[backend/frameworks/spring-boot/index|Spring Boot]], part 2 of 2 on Spring Data JPA, completing the first detour pair (015a–015b) after Data with PostgreSQL 3. Written against the Boot 3.5.x line's managed Spring Data JPA and Hibernate versions, PostgreSQL 17, Flyway remaining the migration owner under `ddl-auto=validate`.
