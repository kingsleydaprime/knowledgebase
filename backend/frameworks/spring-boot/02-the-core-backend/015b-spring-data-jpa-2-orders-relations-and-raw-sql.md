---
id: aebf4252-9de4-47c5-895d-1b03222c41e8
---

# Optional 015b: Spring Data JPA 2: Orders, Relations and Raw SQL

**The JPA orders repository is the orders repository rewritten on Spring Data JPA, so it takes the last plate safely the way the hand-written transaction did.**

## Before you start
<!-- bite: af6b46f9-97b6-4fa4-b95b-e74f8adb83f0 -->

You should have finished [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|Optional 015a: Spring Data JPA 1]]: the menu runs on JPA under the `jpa` profile, and orders still run on JDBC.

After this lesson you will be able to:

1. Show why JPA's usual "read, check, change" code sells the last plate twice.
2. Fix it with one SQL statement, run through JPA.
3. Load orders with their dishes in three ways, and count the statements each one sends: 51, 2 or 1.
4. Say who owns the tables when both Hibernate and Flyway are in the project.

## What the JPA orders repository is
<!-- bite: 076ecf02-e47f-4f35-8e31-1a61b7ada54d -->

Mama has one plate of jollof left, and Ada and Bayo order at the same moment. In [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]] we solved that with one `UPDATE` that checks and takes in a single step.

Can JPA do the same job? First we write it the way most tutorials do, and watch it go wrong. Then we fix it. After that we look at the other famous ORM problem: one innocent line of Java that sends 51 queries.

## Where we stopped
<!-- bite: 55731b94-2275-423a-bb6c-16a515682091 -->

Under the `jpa` profile, `JpaMenuRepository` serves the menu and `PgOrdersRepository` serves orders. This lesson replaces the second one, so put its profile back to `@Profile("postgres")`.

## Step 1: the order entity and its dish
<!-- bite: 15a048b8-ad14-4c3f-ac8d-a5fdc31b5888 -->

An order belongs to a dish. In the table that's a `dish_id` column. In JPA the entity holds the dish itself. `orders/OrderEntity.java`:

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
import org.hibernate.annotations.Generated;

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

    @Generated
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

    public Long getId() {
        return id;
    }

    public DishEntity getDish() {
        return dish;
    }

    public void setStatus(String status) {
        this.status = status;
    }
}
```

Two parts are new:

1. **`@ManyToOne(fetch = FetchType.LAZY)`**: Many orders belong to one dish. **Lazy** means "don't load the dish until someone asks for it". Until then `dish` is a **proxy**: a stand-in object that knows only the id. That's why `toOrder()` can call `dish.getId()` without a query.
2. **`@Generated` on `createdAt`**: The database fills in `created_at`. `insertable = false, updatable = false` stops Hibernate from writing it. `@Generated` makes Hibernate read it back after the insert. Without `@Generated`, our new orders came back with `"createdAt": null`.

`DishEntity` gets the other direction, a list of its orders:

```java
    @OneToMany(mappedBy = "dish", fetch = FetchType.LAZY)
    private List<OrderEntity> orders = new ArrayList<>();
```

Import `OrderEntity`, `FetchType`, `OneToMany`, `ArrayList` and `List`. Don't add `cascade = CascadeType.REMOVE` here: it tells Hibernate to delete a dish's orders along with the dish, and we want the 409 instead.

Last, `orders/JpaOrderRepository.java`, with one query for Step 4:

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

Here is the usual JPA way to place an order. Read the dish, check it in Java, change it, save the order:

```java
    @Override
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
        dish.setPortionsLeft(dish.getPortionsLeft() - quantity);
        OrderEntity order = new OrderEntity(dish, quantity, dish.getPriceNaira() * quantity);
        return Optional.of(orders.save(order).toOrder());
    }
```

It reads well, and it's inside a transaction. We ran it. Two orders raced for one plate, five times, and **both got a 201 every time**. Twenty orders raced for five plates, and all twenty got in.

Why? Ada's transaction and Bayo's both read `portionsLeft = 1`. Both pass the check. Both work out 1 − 1 = 0, and both write `0`. The rule `portions_left >= 0` in the table can't help, because 0 is allowed. A transaction doesn't stop this either: at Postgres's normal level, two transactions may read the same row at the same time.

There's a second bug. When Hibernate saves a changed dish, it writes *every* mapped column, including the price it read earlier. If Mama changes the price in between, the order puts the old price back. We changed the price 60 times while orders were coming in, and 7 of the changes were wiped out.

## Step 3: restore the guarantee with one native statement
<!-- bite: 2f87402a-4b6c-462d-944b-5389feb194c3 -->

The fix is the statement from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]]: check and take in one step, and get the price back from it. JPA lets you send your own SQL. That's called a **native query**, and you send it through the `EntityManager`, the object at the centre of JPA. Here is the whole `orders/JpaOrdersRepository.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.JpaDishRepository;
import jakarta.persistence.EntityManager;
import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

@Repository
@Profile("jpa")
public class JpaOrdersRepository implements OrdersRepository {

    private final JpaOrderRepository orders;
    private final JpaDishRepository dishes;
    private final EntityManager entityManager;

    public JpaOrdersRepository(JpaOrderRepository orders, JpaDishRepository dishes,
                               EntityManager entityManager) {
        this.orders = orders;
        this.dishes = dishes;
        this.entityManager = entityManager;
    }

    @Override
    @Transactional
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        List<Integer> prices = entityManager.createNativeQuery(
                        "UPDATE dishes SET portions_left = portions_left - :quantity "
                                + "WHERE id = :dishId AND available AND portions_left >= :quantity "
                                + "RETURNING price_naira", Integer.class)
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

    @Override
    public Optional<Order> findById(long orderId) {
        return orders.findById(orderId).map(OrderEntity::toOrder);
    }

    @Override
    @Transactional
    public Optional<Order> updateStatus(long orderId, String status) {
        return orders.findById(orderId).map(order -> {
            order.setStatus(status);
            return order.toOrder();
        });
    }
}
```

Four things to see in `placeTakingPortions`:

1. **`:quantity` and `:dishId` are bound**, never pasted into the text. So it's as safe from SQL injection as the JDBC version.
2. **`@Transactional` keeps the two statements together.** We made the insert fail on purpose, and the portions went back. Without the annotation, they stayed lost.
3. **`getReferenceById`** gives a stand-in dish with only the id. The order needs nothing more, so no `SELECT` is sent.
4. **Only this one method uses SQL.** `findById` and `updateStatus` stay ordinary JPA.

We ran the races again: one 201 and one 422, all five times. Twenty orders for five plates gave five 201s and fifteen 422s, all three times. And no price change was wiped out.

`updateStatus` has no `save`, and that's correct here. `@Transactional` covers the whole method, so the order is still managed when `setStatus` runs, and Hibernate writes the change at the end. Compare that with `replace` in 015a.

JPA has another fix: lock the dish while you read it, with `@Lock(LockModeType.PESSIMISTIC_WRITE)` on the finder. Then Bayo's read waits until Ada is done. We haven't run that version here. [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Lesson 016]] uses the same idea in plain SQL.

## Step 4: relations, and counting what you send
<!-- bite: 1d3b53a6-2e66-4dba-ab40-1b86db2664ac -->

The kitchen screen shows each order with its dish's name. Take 50 orders, each for a different dish. There are three ways to load them:

![Counting statements for 50 orders with their dish names: lazy loading sends 51 statements, a two-step batch sends 2, and a join fetch sends 1; if all 50 orders pointed at one dish, lazy loading would send 2 because the persistence context already holds that dish.](../../../images/sb3-counted-queries.svg)

1. **Lazy, in a loop: 51 statements.** One for the orders, then one for each dish when you call `getDish().getName()`. This is the **N+1 problem**. The code looks harmless, and that's what makes it dangerous.
2. **Two steps: 2 statements.** Load the orders, collect the dish ids, and load all those dishes with one `IN` query.
3. **Join fetch: 1 statement.** `join fetch o.dish` in Step 1's query brings each dish along with its order.

If all 50 orders were for the *same* dish, lazy loading would send only 2, because Hibernate already remembers that dish after the first time. So always say what data you counted with.

Don't trust these numbers: count them. Hibernate can keep statistics, and this test checks all of them. Save it as `KitchenListCountTest.java` in the `orders` test folder:

<details><summary>KitchenListCountTest.java</summary>

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.menu.DishEntity;
import com.mamaput.mamaput.menu.JpaDishRepository;
import jakarta.persistence.EntityManager;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.hibernate.LazyInitializationException;
import org.hibernate.SessionFactory;
import org.hibernate.stat.Statistics;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.data.domain.Sort;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest(properties = "spring.jpa.properties.hibernate.generate_statistics=true")
@ActiveProfiles("jpa")
@Transactional
class KitchenListCountTest {

    @Autowired
    private JpaOrderRepository orders;
    @Autowired
    private JpaDishRepository dishes;
    @Autowired
    private EntityManager entityManager;

    private Statistics statistics;

    @BeforeEach
    void fiftyOrdersForFiftyDishes() {
        orders.deleteAllInBatch();
        for (int i = 1; i <= 50; i++) {
            DishEntity dish = dishes.save(new DishEntity("Dish " + i, 1000, true, 10));
            orders.save(new OrderEntity(dish, 1, 1000));
        }
        startCounting();
    }

    private void startCounting() {
        entityManager.flush();
        entityManager.clear();
        statistics = entityManager.getEntityManagerFactory()
                .unwrap(SessionFactory.class).getStatistics();
        statistics.clear();
    }

    @Test
    void lazyInALoop() {
        lazyLoop();
        assertEquals(51, statistics.getPrepareStatementCount());
    }

    @Test
    void lazyInALoopWithOneDish() {
        DishEntity jollof = dishes.save(new DishEntity("Jollof", 1000, true, 10));
        orders.deleteAllInBatch();
        for (int i = 1; i <= 50; i++) {
            orders.save(new OrderEntity(jollof, 1, 1000));
        }
        startCounting();
        lazyLoop();
        assertEquals(2, statistics.getPrepareStatementCount());
    }

    private void lazyLoop() {
        for (OrderEntity order : orders.findAll(Sort.by("id"))) {
            order.getDish().getName();
        }
    }

    @Test
    void twoSteps() {
        List<OrderEntity> page = orders.findAll(Sort.by("id"));
        Map<Long, String> names = dishes.findAllById(
                        page.stream().map(order -> order.getDish().getId()).distinct().toList())
                .stream().collect(Collectors.toMap(DishEntity::getId, DishEntity::getName));
        assertEquals(50, names.size());
        assertEquals(2, statistics.getPrepareStatementCount());
    }

    @Test
    void joinFetch() {
        for (OrderEntity order : orders.findAllWithDish()) {
            order.getDish().getName();
        }
        assertEquals(1, statistics.getPrepareStatementCount());
    }

    @Test
    void lazyOutsideTheTransaction() {
        OrderEntity order = orders.findAll().getFirst();
        entityManager.clear();
        assertThrows(LazyInitializationException.class, () -> order.getDish().getName());
    }
}
```

</details>

Run it with `./mvnw test -Dtest=KitchenListCountTest`. The class is `@Transactional`, so Spring undoes all its changes after each test, and your own orders are safe.

Read the right counter. `getPrepareStatementCount()` counts every statement. `getQueryExecutionCount()` counts only queries like the one in Step 1, and leaves out the 50 lazy loads.

The last test shows the other danger. If you touch a lazy dish after Hibernate has let go of it, you get a `LazyInitializationException`. So turn entities into records inside the repository.

## Step 5: the rest of the repository, and who owns migrations
<!-- bite: a833d133-8731-4c94-b8fd-d8a5bdc828f1 -->

Two tools in this project now know about the tables: Flyway and Hibernate. Only one may change them, and it stays **Flyway**. A new column is a new migration file, exactly as before. Then you update the entity, and `validate` checks that the two agree.

Never use `ddl-auto=update` on a database you care about. It changes the tables to fit your classes, with no file to review and no record of what it did.

If you only came to look around, delete the branch. Nothing above the repositories changed, so nothing else needs undoing.

## The Java in this lesson
<!-- bite: 098e2f3f-0ea2-447f-8302-efbe785e5628 -->

1. **`createNativeQuery(sql, Integer.class)`**: This sends your own SQL and turns each row into an `Integer`. `getResultList()` works for an `UPDATE` here because `RETURNING` makes it answer with rows.
2. **The warning about unchecked types**: `getResultList()` returns a plain `List`, so the compiler warns that it can't check the `List<Integer>`. We know it's right, because we asked for `Integer.class`.
3. **`"select o from OrderEntity o join fetch o.dish"`**: This isn't SQL. It's JPA's own query language, which names classes and fields instead of tables and columns.
4. **`order -> { order.setStatus(status); return order.toOrder(); }`**: A lambda with more than one statement needs braces and a `return`.

## Your project so far
<!-- bite: 5ace3850-2df2-4f71-8e93-94bc62c4dfe0 -->

```text
mama-put/
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── menu/
    │   │   └── DishEntity.java               ← + the lazy list of orders
    │   └── orders/
    │       ├── OrderEntity.java              ← NEW: the orders table as a class
    │       ├── JpaOrderRepository.java       ← NEW: Spring Data, plus the join fetch
    │       ├── JpaOrdersRepository.java      ← NEW: our OrdersRepository, on JPA
    │       └── PgOrdersRepository.java       ← back to @Profile("postgres")
    └── test/java/com/mamaput/mamaput/orders/
        └── KitchenListCountTest.java         ← NEW: counts the statements
```

The two new repositories have almost the same name. `JpaOrderRepository` is Spring Data's; `JpaOrdersRepository` is ours.

## Common pitfalls
<!-- bite: 6877391e-c2cb-4306-ba8d-3717615ff65f -->

1. **Read, check in Java, write back.** It sells the same plate twice, and no error tells you. Put the check inside the `UPDATE`.
2. **Thinking `@Transactional` prevents that.** It makes your statements succeed or fail together. It doesn't stop someone else reading the same row.
3. **Touching a lazy field after the transaction.** You get `LazyInitializationException`. Turn entities into records inside the repository.
4. **A lazy field inside a loop.** That's the N+1 problem. Use `join fetch`, or load in two steps.
5. **Mixing native updates with loaded entities.** If you load a dish and *then* change its row with your own SQL, the loaded entity still holds the old number.
6. **Adding `cascade = REMOVE` to tidy up.** Deleting a dish would then delete its orders, and Mama's records with them.

## Check your understanding
<!-- bite: c259fd07-0d7c-47ec-8902-c62e8ca54e4e -->

Try each one before you open the answer.

1. <!-- q: exact id="b595f9a6" answer="51" -->
   Fifty orders, fifty different dishes, lazy loading inside one transaction, with nothing loaded before. How many statements does the kitchen list send?

   <details><summary>Answer</summary>

   `51`: one for the orders, and one for each dish the first time it's touched. Two steps would send 2, and a join fetch 1.

   </details>

2. <!-- q: mcq id="e4bcf676" -->
   In the fixed `placeTakingPortions`, where does the price come from, and why does it matter?

   - [ ] From a dish entity read before the update, because that's fastest
   - [x] From `RETURNING price_naira` on the update itself, so it's the price at the moment the plate was taken
   - [ ] From the client's request body, checked against the menu
   - [ ] From a second `SELECT` after the insert

   <details><summary>Answer</summary>

   One statement takes the plate and gives back the price. If the price were read earlier, it could change in between.

   </details>

3. <!-- q: open id="f82844ae" -->
   Someone calls `orders.findAll()` in a method without `@Transactional`, then loops over the orders calling `getDish().getName()`. What happens on each line? Which setting could hide the problem during a web request?

   <details><summary>Answer</summary>

   `findAll` works, because it runs in its own small transaction. That transaction then ends, so the first `getDish().getName()` throws `LazyInitializationException`. Setting `spring.jpa.open-in-view=true` would hide it in a web request, by keeping Hibernate's memory and a database connection open for longer than you need.

   </details>

4. <!-- q: gap id="8eb231f6" answers="native" -->
   The safe take is sent as a ___ query: our own SQL, run through the `EntityManager`.

   <details><summary>Answer</summary>

   A native query. The values are still bound with `setParameter`, so it's safe from SQL injection.

   </details>

5. <!-- q: mcq id="cdb570bd" -->
   Who owns the tables in this project once JPA is added?

   - [x] Flyway. Hibernate only checks that the entities match, and refuses to start if they don't
   - [ ] Hibernate, through `ddl-auto=update` at startup
   - [ ] Both, one in development and one in production
   - [ ] Nobody; the check at startup replaces migrations

   <details><summary>Answer</summary>

   Flyway. `validate` can say "these don't match", but it can't rebuild the tables or tell you how they got that way. The migration files can.

   </details>

## Practice
<!-- bite: cd11b70b-ddfe-449f-8524-5f2dd9820e11 -->

1. Put Step 2's version of `placeTakingPortions` into your project. Set jollof to one plate, and race two orders with the `curl` commands from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|lesson 014]]. How many 201s do you get? Put the fixed version back and race again.
2. Run `KitchenListCountTest`. Then change 51 to 50 and run it again. What does the failure message tell you?
3. Remove `@Generated` from `createdAt`, place an order, and look at the answer. Put it back.

**Done when** you've seen two 201s for one plate with your own eyes, the fixed version gives one 201 and one 422, and you can explain what each of the 51 statements loads.

## Before moving on
<!-- bite: 1303c2d9-1e53-4279-b086-da0de285384b -->

Both repositories now run on JPA. Most methods got shorter. The one that mattered most needed SQL you already knew how to write, and that's normal: teams use an ORM for the plain work, and SQL where it counts.

The next pair of lessons takes the opposite road. You write all the SQL yourself again, but this time the Java compiler checks it.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/015c-jooq-1-the-menu-repository|Optional 015c: jOOQ 1]]. **Back to the main track, any time:** [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

## Related
<!-- bite: bdbf8310-ed04-46dc-9ff9-6e4097f0012f -->

- [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|Optional 015a]]: the menu repository and entity this builds on
- [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]: the JDBC version of the last plate
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]: join or batch, and counting the queries

## About this lesson
<!-- bite: 2203952f-0a60-42fa-95d0-93b7248eb246 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 (Hibernate 7.4), Java 21.0.13 and PostgreSQL 18.6. The counts 51, 2, 2 and 1 come from `KitchenListCountTest`, and the race results in Steps 2 and 3 from real requests. Taking out `@Generated`, and then the `@Transactional` on `placeTakingPortions`, broke the checks as it should. Not run: the `PESSIMISTIC_WRITE` lock, `cascade = REMOVE` and `open-in-view=true`.
- **Level:** Intermediate, optional. Part 2 of 2 on Spring Data JPA, in [[backend/frameworks/spring-boot/index|Spring Boot]].
