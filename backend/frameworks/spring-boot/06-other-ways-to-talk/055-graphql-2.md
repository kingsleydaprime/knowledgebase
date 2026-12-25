---
id: cc1b2434-0515-4dce-88ee-2b26895c6e2d
---

# GraphQL 2: N+1, Errors and Limits

**Fetch things for a whole list at once, and count what a query costs before you run it.**

## Before you start
<!-- bite: 2dc6a9de-4f30-4180-b8f0-f5a2153f2791 -->

You should have the schema and the resolvers from [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|GraphQL 1]].

After this lesson you will be able to:

1. Find the N+1 problem, and fix it with `@BatchMapping`.
2. Refuse a query that would be too much work.
3. Say when GraphQL is a good choice, and when REST is.

## What is still missing
<!-- bite: c2d5ece4-1325-416e-8245-05b32991c1ee -->

Ada asks for 50 orders with their dishes. GraphQL calls our method `dish(Order order, …)` for each order, so 50 times. Each time we ask for one dish. That's one query for the list, and N more for the things in it. It's called the **N+1 problem**.

Our copies in Redis help a bit. But then it's 50 times Redis, and that isn't free either.

The second problem is worse. A client can write any query it likes, also this one:

```graphql
{ a0: menu(limit: 50) { name } a1: menu(limit: 50) { name } a2: menu(limit: 50) { name } }
```

`a0:` gives a field another name in the answer, so you can ask for it as often as you want. We sent the menu a hundred times in one request, and got it a hundred times.

## Think of it like this
<!-- bite: b252305f-6dc9-4a3a-963b-0c7be95baf93 -->

Mama sends a boy to the market. She remembers the tomatoes, and he goes. Then she remembers the onions, and he goes again. After 50 trips he has everything, and it's dark.

With a list he goes once.

And at the counter, somebody orders for his whole village. Before the first pot is on the fire, Mama counts together what that would be. If it's too much, she says so at once.

**Where the picture stops working.** Mama can guess that a big order is hard. We have to give each field a number, so a computer can add it up.

## Terms used in this lesson
<!-- bite: d55e7506-ce1a-435d-a612-04faa776c6b3 -->

1. **N+1**: One query for a list, and then one more for each thing in it.
2. **Batch**: Many of the same kind, done in one go.
3. **Alias**: Another name for a field in the answer, like `a0:`.
4. **Fragment**: A piece of a query with a name, so you can use it more than once: `...D`.
5. **Cost**: Our own number for how much work a query is.

## Step 1: many dishes at once
<!-- bite: 6b0bfda8-ee3f-4cd3-b17d-80218b42462f -->

`menu/MenuRepository.java` gets a new method:

```java
    /** Those of these dishes that exist, in any order. */
    List<Dish> findByIds(Set<Long> dishIds);
```

In `PgMenuRepository.java`:

```java
    @Override
    public List<Dish> findByIds(Set<Long> dishIds) {
        if (dishIds.isEmpty()) {
            return List.of();   // "IN ()" is no SQL
        }
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM dishes WHERE id IN (:ids)",
                Map.of("ids", dishIds),
                (rs, rowNum) -> toDish(rs));
    }
```

In `InMemoryMenuRepository.java`:

```java
    public synchronized List<Dish> findByIds(Set<Long> dishIds) {
        return dishes.stream().filter(dish -> dishIds.contains(dish.id())).toList();
    }
```

And in `MenuService.java`:

```java
    /** For looking at many at once: one question to the database, however many there are. */
    public Map<Long, Dish> showAll(Set<Long> dishIds) {
        return menuRepository.findByIds(dishIds).stream().collect(Collectors.toMap(Dish::id, dish -> dish));
    }
```

**Why a `Map`?** The database gives the dishes back in any order, and each dish only once, even if ten orders need it. With a map we find the right one for each order.

`OrdersServiceTest` has its own small repository. It needs the new method, too. It may just throw an `UnsupportedOperationException`.

## Step 1: `@BatchMapping`
<!-- bite: 743592a8-8bbe-4296-8a4d-42794faa5fd8 -->

In `graphql/OrdersGraphQl.java`, this takes the place of the old method `dish`:

```java
    /** GraphQL collects all orders that need their dish, and asks us once. The answer has the same order. */
    @BatchMapping
    public List<DishV2View> dish(List<Order> orders, @ContextValue Optional<AuthUser> currentUser) {
        Map<Long, Dish> dishes = menu.showAll(orders.stream().map(Order::dishId).collect(Collectors.toSet()));
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        return orders.stream().map(order -> DishV2View.of(dishes.get(order.dishId()), forKitchen)).toList();
    }
```

GraphQL waits until it knows all the orders that need a dish. Then it calls us once, with the whole list. We answer with a list that's just as long and has the same order: the first dish belongs to the first order.

![Before, our method ran 50 times and asked for one dish each time. Now GraphQL collects the 50 orders and calls it once, and one SQL query gets all 20 dishes.](../../../images/sb9-dataloader.svg)

## Step 1: what it saves
<!-- bite: 4db18d29-3e7b-44d5-94b5-47ae57e7234e -->

We asked for 50 orders with 20 different dishes, and counted:

| | Before | Now |
|---|---|---|
| SQL queries for dishes, with no copies in Redis | 20 | 1 |
| SQL queries for dishes, when Redis has all the copies | 0 | 1 |
| Questions to Redis | 100 | 0 |
| Time for the whole answer (the middle one of 30) | 55 ms | 37 ms |

**Why 100 questions for 50 dishes?** For each dish, our cache first asks for the number of the group, and then for the copy.

Look at the second row. When Redis had everything, there was no SQL at all before, and now there's one query. That's fine. One small query is still faster than a hundred short trips. That's a thing you should measure, and not guess.

## Step 2: what does a query cost?
<!-- bite: 8d216462-797f-44a1-b80e-edc4e8d6ac85 -->

We need a rule that's easy to say:

1. Each field costs 1.
2. A list costs 1, plus everything inside it times its `limit`.
3. A new order costs 100, because it locks rows in the database.
4. A query may cost at most 1,000.

So `menu(limit: 50) { name price { amount currency } }` costs 1 + 50 × (1 + 3) = 201. The `price` is 3: itself, `amount` and `currency`.

![The screen of the phone costs 21. The whole menu costs 201. The menu five times costs 1005 and is refused, because the most is 1000. Nothing has asked the database by then.](../../../images/sb9-cost-limit.svg)

The biggest screen of our app costs 21. So 1,000 is far more than anybody needs, and far less than what hurts.

## Step 3: count it before it runs
<!-- bite: 241ff983-119d-4da1-88e7-68e8e890acd2 -->

`graphql/CostLimit.java`:

```java
package com.mamaput.mamaput.graphql;

import graphql.ExecutionResult;
import graphql.execution.AbortExecutionException;
import graphql.execution.instrumentation.InstrumentationContext;
import graphql.execution.instrumentation.InstrumentationState;
import graphql.execution.instrumentation.SimplePerformantInstrumentation;
import graphql.execution.instrumentation.parameters.InstrumentationExecuteOperationParameters;
import graphql.normalized.ExecutableNormalizedField;
import java.util.List;
import org.springframework.stereotype.Component;

/** One request can ask for anything. So we count what a query costs before we start with it. */
@Component
public class CostLimit extends SimplePerformantInstrumentation {

    static final long MOST = 1000;
    static final long A_NEW_ORDER = 100;

    /** GraphQL calls this when it has understood the query, and before the first of our methods runs. */
    @Override
    public InstrumentationContext<ExecutionResult> beginExecuteOperation(
            InstrumentationExecuteOperationParameters parameters, InstrumentationState state) {
        long cost = cost(parameters.getExecutionContext().getNormalizedQueryTree().get().getTopLevelFields());
        if (cost > MOST) {
            throw new AbortExecutionException("This query costs " + cost + ". The most is " + MOST + ".");
        }
        return super.beginExecuteOperation(parameters, state);
    }

    private static long cost(List<ExecutableNormalizedField> fields) {
        return fields.stream().mapToLong(CostLimit::cost).sum();
    }

    private static long cost(ExecutableNormalizedField field) {
        long inside = cost(field.getChildren());
        if (field.getName().equals("placeOrder")) {
            return A_NEW_ORDER + inside;
        }
        if (field.getResolvedArguments().get("limit") instanceof Integer limit) {
            return 1 + MenuGraphQl.atMost50(limit) * inside;   // a list: all of that for each line
        }
        return 1 + inside;
    }
}
```

1. **`beginExecuteOperation`** runs when GraphQL has read the query, and before it calls the first of our methods. If we throw here, the database never hears about it.
2. **`getNormalizedQueryTree`** is the query with all fragments and variables already put in. So it doesn't matter how somebody writes it.
3. **`getResolvedArguments`** has the `limit`, also if it's a variable or if it's the 20 from our schema.
4. **`atMost50`** again, because that's what we really give.

Spring finds the class because of `@Component`. You don't have to switch it on.

## Step 3: why not the ready-made one?
<!-- bite: 2fd4f934-7969-4e33-8506-28e71ac0dd25 -->

graphql-java brings its own class for this, `MaxQueryComplexityInstrumentation`. We used it first, and it looked good. It stopped the menu five times. Then we wrote the same query with a fragment:

```graphql
{ a0: menu(limit: 50) { ...D } a1: menu(limit: 50) { ...D } a2: menu(limit: 50) { ...D } }
fragment D on Dish { name price { amount currency } }
```

We asked for it 20 times in one request, and it got through. That's 4,020 points. As far as we could see, a fragment that's used many times wasn't counted each time. So a limit isn't done when it stops the first bad query. Write the same thing in three other ways and try again.

graphql-java also has some limits that are always on. We ran into three of them:

1. More than 15,000 words and signs in one query: refused.
2. More than 100,000 fields after all fragments are put in: refused. A text of only 8,542 letters got that far.
3. Asking the schema about itself in circles: refused.

There's also `MaxQueryDepthInstrumentation`, which counts how deep a query goes. Ours can't go deep, because no type in our schema leads back to where you came from. If you add `orders` to `Dish` one day, you can go from dish to order to dish without an end. Our cost would stop that, too.

## Step 4: errors for the phone
<!-- bite: 4f1db8d7-b856-473e-b074-304482a8c22f -->

What does the phone app do with an error? It looks at `code`, and not at the text:

| `code` | What the app does |
|---|---|
| `login-required` | shows the login |
| `not-enough-portions` | says so, and lets Ada choose something else |
| `invalid-request` | that's a mistake in the app, so the nephew has to look at it |
| no code, and `INTERNAL_ERROR` | "Something went wrong", and the number for Mama |

A query that costs too much has no code either. It never ran, so there's no `data`, only the message: "This query costs 1005. The most is 1000." The nephew sees it while he's writing the app.

And the status? It's `200` for all of these. If a client sends `Accept: application/graphql-response+json`, a query that never ran gets `400`. That's the newer rule for GraphQL over HTTP, and Spring knows it.

## Step 5: GraphQL or REST?
<!-- bite: 5c16ed48-8f0a-44d9-84b9-1696b2fe48ad -->

| GraphQL is good when | REST is good when |
|---|---|
| there are many different clients, and each needs other fields | everybody needs the same |
| a screen shows many things that belong together | an answer is one thing |
| the network is slow and far away | browsers and other servers should keep copies |
| the people who write the app change it every week | strangers use your API, and need simple addresses |

Mama has both. REST stays the main door, for the website, for Paystack, for photos and streams. GraphQL is for the screens of the phone app. That was cheap, because both use the same services.

## Step 6: the tests
<!-- bite: ba395928-0b0b-4b51-b603-a5c524cbe480 -->

`graphql/GraphQlWorkTest.java` counts the questions to the repository:

```java
package com.mamaput.mamaput.graphql;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.clearInvocations;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import tools.jackson.databind.JsonNode;

/** How much work is a query, and who says no? */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class GraphQlWorkTest {

    @LocalServerPort
    int port;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @MockitoSpyBean
    MenuRepository menu;

    Asker asker;
    AuthUser ada;

    @BeforeEach
    void someoneAsks() {
        asker = new Asker(port);
        ada = testUsers.add(Role.CUSTOMER);
    }

    /** The same field many times, each time with another name. */
    private static String many(int times, String field) {
        return IntStream.range(0, times).mapToObj(i -> "a" + i + ": " + field).collect(Collectors.joining(" ", "{ ", " }"));
    }

    @Test
    void sixOrdersAskForTheirDishesOnce() throws Exception {
        for (long dishId : new long[] {2, 1, 1, 2, 1, 1}) {
            orders.place(ada, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
        }
        clearInvocations(menu);
        JsonNode answer = asker.ask("{ me { orders { items { dish { name } } } } }", testUsers.bearer(ada));
        assertEquals("Beans and plantain, Jollof rice, Jollof rice, Beans and plantain, Jollof rice, Jollof rice",
                answer.at("/data/me/orders/items").valueStream()
                        .map(order -> order.at("/dish/name").asString()).collect(Collectors.joining(", ")));
        verify(menu).findByIds(Set.of(1L, 2L));
        verify(menu, never()).findById(anyLong());
    }

    @Test
    void aGreedyQueryIsRefusedBeforeItStarts() throws Exception {
        String dish = "menu(limit: 50) { name price { amount currency } }";   // 1 + 50 x (1 + 3) = 201
        assertTrue(asker.ask(many(4, dish), null).path("errors").isMissingNode());
        clearInvocations(menu);
        JsonNode answer = asker.ask(many(5, dish), null);
        assertEquals("This query costs 1005. The most is 1000.", answer.at("/errors/0/message").asString());
        assertTrue(answer.path("data").isMissingNode() || answer.path("data").isNull());
        verifyNoInteractions(menu);
    }

    @Test
    void writingItInAnotherWayMakesItNoCheaper() throws Exception {
        String line = "{ name price { amount currency } }";
        String fragment = " fragment D on Dish " + line;
        for (String query : new String[] {
                many(5, "menu(limit: 50) { ... on Dish " + line + " }"),
                many(5, "menu(limit: 50) { ...D }") + fragment,
                "{ ...Q } fragment Q on Query " + many(5, "menu(limit: 50) { ...D }") + fragment}) {
            assertEquals("This query costs 1005. The most is 1000.",
                    asker.ask(query, null).at("/errors/0/message").asString(), query);
        }
        String withoutLimit = many(13, "menu " + line);   // 13 x (1 + 20 x 4), because 20 is the usual limit
        assertEquals("This query costs 1053. The most is 1000.",
                asker.ask(withoutLimit, null).at("/errors/0/message").asString());
    }

    @Test
    void aLimitCountsAsWhatWeReallyGive() throws Exception {
        assertTrue(asker.ask("{ menu(limit: 1000000) { name } }", null).path("errors").isMissingNode());   // 1 + 50
        assertTrue(asker.ask(many(5, "menu(limit: -5) { name price { amount currency } }"), null)
                .path("errors").isMissingNode());
    }

    @Test
    void atMostNineOrdersInOneRequest() throws Exception {
        String order = "placeOrder(input: {dishId: 99, quantity: 1, idempotencyKey: \"a-long-key\"}) { id }";
        assertEquals("dish-not-found", Asker.code(asker.ask("mutation " + many(9, order), testUsers.bearer(ada))));
        clearInvocations(menu);
        assertEquals("This query costs 1010. The most is 1000.",
                asker.ask("mutation " + many(10, order), testUsers.bearer(ada)).at("/errors/0/message").asString());
        verify(menu, never()).findById(any(Long.class));
    }
}
```

`GraphQlTest` stays as it is. The answers are the same as before, and that's what it shows.

## Trying it
<!-- bite: a87c3cd3-e46c-4ade-ab8e-713c0e0d6bf5 -->

Send a query that's too much:

```bash
Q=$(for i in 1 2 3 4 5; do echo -n "a$i: menu(limit: 50) { name price { amount currency } } "; done)
curl -s localhost:8080/graphql -H 'Content-Type: application/json' -d "{\"query\": \"{ $Q }\"}"
```

```json
{"errors":[{"message":"This query costs 1005. The most is 1000.","extensions":{"classification":"ExecutionAborted"}}]}
```

Take one of the five away, and you get the menu four times.

One thing is left. Our limit on requests counts a query as one request, whether it costs 5 or 995. If your API is for strangers, take the cost of each query from their bucket, and not always 1.

## Your project so far
<!-- bite: 7e43ea6b-f68f-49d8-99be-c481c5a31fc8 -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── graphql/
│   │   ├── CostLimit.java                            ← NEW
│   │   └── OrdersGraphQl.java                        ← dishes for a whole list
│   └── menu/
│       ├── MenuRepository (both kinds)               ← findByIds
│       └── MenuService.java                          ← showAll
└── test/java/com/mamaput/mamaput/
    └── graphql/GraphQlWorkTest.java                  ← NEW
```

## Common pitfalls
<!-- bite: afa7baf2-b5fe-4315-8573-ac2b22b5561f -->

1. **Not seeing N+1.** With three orders on your laptop, it's fast. Count the queries in a test.
2. **An answer in the wrong order.** A `@BatchMapping` that returns the rows as they come gives Ada's rice to Bayo's order.
3. **Limiting only the lists.** `menu(limit: 50)` is harmless. A hundred of them in one request aren't.
4. **Trying a limit with one query only.** Use fragments, aliases and variables, too.
5. **Counting a wrong number.** If you count the `limit` that was sent, and not the one you give, a harmless query is refused.

## Check your understanding
<!-- bite: e1a07ed3-d955-45c7-a097-6ee9ddb981f3 -->

Try each one before you open the answer.

1. <!-- q: open id="535e502b" -->
   A query asks for 30 orders with their dishes. How often does our method `dish` run without `@BatchMapping`? And with it?

   <details><summary>Answer</summary>

   30 times without it, and once with it. Then it gets a list of 30 orders.

   </details>

2. <!-- q: exact id="5f9120a9" answer="51" -->
   An app has no copies in Redis and no batch. A client asks for 50 orders with their dishes. There's one SQL query for the orders, and one for each dish that an order needs. How many are that?

   <details><summary>Answer</summary>

   1 + 50 = **51**.

   </details>

3. <!-- q: exact id="228140e7" answer="2" -->
   The same question, but now with a batch.

   <details><summary>Answer</summary>

   One for the orders and one for all the dishes: **2**.

   </details>

4. <!-- q: open id="db003a94" -->
   Why do we put the dishes into a map, and don't return them as the database gives them to us?

   <details><summary>Answer</summary>

   The database gives them in any order, and each one only once. But we need one dish for each order, at the same place in the list.

   </details>

5. <!-- q: mcq id="552b376b" -->
   An order fails because there aren't enough portions. Which status does the phone usually see?

   - [x] `200`, with an entry in `errors`
   - [ ] `409`
   - [ ] `500`
   - [ ] `404`

   <details><summary>Answer</summary>

   GraphQL answers with `200` and tells you in `errors` what went wrong. So a client must look there.

   </details>

6. <!-- q: exact id="a4d80c17" answer="31" -->
   What does `menu(limit: 10) { name price { amount } }` cost?

   <details><summary>Answer</summary>

   Inside: `name` is 1, and `price` with `amount` is 2. So 1 + 10 × 3 = **31**.

   </details>

7. <!-- q: mcq id="9e52b6f1" -->
   When does a query that's too expensive get its answer?

   - [x] After it was read, and before any of our methods ran
   - [ ] After the first 1,000 fields were fetched
   - [ ] After one second
   - [ ] When the database is too slow

   <details><summary>Answer</summary>

   The cost can be counted from the query alone. So a refused query costs the database nothing.

   </details>

8. <!-- q: open id="6f7a291e" -->
   Each query costs at most 1,000, and our limit counts each request as one. What could somebody still do? And what would you change?

   <details><summary>Answer</summary>

   Send many queries that each cost 995. Each one counts like a tiny one. Better: take the cost out of the bucket, so that an expensive query uses up more of it.

   </details>

## Practice
<!-- bite: b936d774-49cb-4627-9f6c-16abc47d8207 -->

1. Turn `@BatchMapping` back into the old method and run `GraphQlWorkTest`. What does it say? Put it back.
2. Send the header `Accept: application/graphql-response+json` with a query that costs too much. Look at the status with `curl -i`.
3. Add `orders(limit: Int! = 20)` to `Dish`, for the kitchen only. Which rule does it need, and how do you fetch it for a whole list of dishes?

**Done when** a list of orders fetches its dishes with one SQL query, and the menu five times is refused, no matter how you write it.

## Before moving on
<!-- bite: 6410de73-d41c-4f86-8b51-965917862e80 -->

Two doors, one kitchen, and nobody can order for a whole village.

Both doors talk in JSON, and people can read it. When two of your own programs talk to each other, nobody reads along. Then there's something smaller and stricter.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/056-grpc-1|gRPC 1]]. How your own services call each other.

## Related
<!-- bite: 5e38c64e-07dd-4aef-ab9f-5aecd5a00f6b -->

- [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|Previous: GraphQL 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]]: the copies of the menu
- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]]: the limit on requests

## About this lesson
<!-- bite: febab87a-c2a4-4699-8348-b8c0f1a34a32 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1 with Spring for GraphQL 2.1.1 and graphql-java 26.2, Java 21.0.13, PostgreSQL 18.6 and Valkey 9.0.9 (a free copy of Redis). All tests pass. The numbers in the table come from the running app on one laptop. We broke it on purpose five times (dishes in the wrong order, one by one again, a list costs 1, the `limit` as it was sent, a new order costs 1), and the tests noticed each one. Not tried: many clients at the same time, and taking the cost from a bucket.
- **Level:** Advanced. Lesson 55, part 2 of 2 on GraphQL, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers N+1 and `@BatchMapping`, a cost limit that fragments can't get around, error codes for clients, and when to use GraphQL.
