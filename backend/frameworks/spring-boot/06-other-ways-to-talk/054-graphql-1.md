---
id: d7f46c6d-b2c9-4f06-babb-eebd774e6fb6
---

# GraphQL 1: A Schema on the Same Services

**With GraphQL there's one address, and the client says which fields it wants. The answer has exactly that shape.**

## Before you start
<!-- bite: 2405777e-c76c-44bf-ad7b-523772cf79d1 -->

You should have the services with the rules from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]], the keys that stop double orders from [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency 1]], and the app from [[backend/frameworks/spring-boot/05-what-real-products-need/053-websockets-2|WebSockets 2]].

After this lesson you will be able to:

1. Write a schema, and answer its fields with small methods.
2. Use the services you have, so that no rule is written twice.
3. Tell a client what went wrong, with the same codes as in REST.

## What is still missing
<!-- bite: eb1bcaa3-fdaf-4f0a-aa66-f82081cc0ba2 -->

Mama's nephew writes a phone app. One screen shows an order with its dish, Ada's name, and her last three orders with their dishes. With our REST API that's seven requests:

1. the order
2. its dish
3. Ada
4. her orders
5. to 7. a dish for each of the three orders

On a slow network each one takes its time. And each answer has fields that the screen doesn't show. We could write a special address for this screen. Then he changes the screen, and needs another one.

GraphQL turns it around. He writes down what he needs, and sends that:

```graphql
query {
  order(id: 42) { status total { amount } dish { name } }
  me { name orders(limit: 3) { items { id dish { name } } } }
}
```

![The same screen twice. With REST the phone asks 7 times: for the order, its dish, me, my orders, and a dish for each of three orders. With GraphQL it asks once, and gets the fields that it named.](../../../images/sb9-one-request.svg)

## Think of it like this
<!-- bite: aa99ca01-edc0-42e5-a8f6-b151b600e656 -->

REST is a menu with fixed plates. If you want rice from one plate and plantain from another, you order both, and leave the rest.

GraphQL is Mama's counter. You point: "Rice, two pieces of plantain, no meat." You get one plate with just that. But it's still the same kitchen, and the same Mama who says: "Twenty plates at most."

**Where the picture stops working.** At the counter you can point at anything you see. Here you can only ask for what's in the schema.

## Terms used in this lesson
<!-- bite: 00d7ce78-b893-4913-a951-76e4e70ec545 -->

1. **Schema**: The list of everything one can ask for, with its types. It's a file.
2. **Query** and **mutation**: A query reads. A mutation changes something.
3. **Resolver**: A method that fetches one field. In Spring it has `@QueryMapping`, `@MutationMapping` or `@SchemaMapping` on it.
4. **`!`** after a type means: never `null`. `[Dish!]!` is a list that's always there, and no dish in it is `null`.

## Step 1: the schema
<!-- bite: c169cd42-a152-4d9c-9da2-ac3a8c5f54c4 -->

In `pom.xml`:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-graphql</artifactId>
</dependency>
```

Spring looks for files that end with `.graphqls` in `src/main/resources/graphql/`. Ours is `schema.graphqls`:

```graphql
type Query {
    "What Mama cooks. At most 50 dishes."
    menu(search: String, limit: Int! = 20): [Dish!]!
    dish(id: ID!): Dish
    "The person who is logged in, or null."
    me: User
    order(id: ID!): Order
}

type Mutation {
    placeOrder(input: PlaceOrderInput!): Order
}

type Dish {
    id: ID!
    name: String!
    price: Money!
    available: Boolean!
    photo: String
    "Only the kitchen sees this. For everybody else it's null."
    portionsLeft: Int
}

type Money {
    "In kobo. 150000 is ₦1,500."
    amount: Int!
    currency: String!
}

type Order {
    id: ID!
    dish: Dish!
    quantity: Int!
    total: Money!
    status: OrderStatus!
    createdAt: String!
    paidAt: String
}

enum OrderStatus {
    pending
    ready
    collected
}

type User {
    id: ID!
    name: String!
    "Oldest first, at most 50."
    orders(status: OrderStatus, limit: Int! = 20, after: String): OrderPage
}

type OrderPage {
    items: [Order!]!
    "Send this as `after` to get the next page. Null on the last page."
    nextCursor: String
}

input PlaceOrderInput {
    dishId: ID!
    quantity: Int!
    "A new random value for each order. Send the same one again when you retry."
    idempotencyKey: String!
}
```

1. **Money is in kobo**, like in `v2` of our menu. We use the same class for it.
2. **`portionsLeft` may be `null`**, because only the kitchen sees it. With `Int!` we'd have to answer something to Ada.
3. **There's no `customerId` and no `riderId`.** What isn't in the schema can't be asked for.
4. **`ID`** is sent as a text, even if ours are numbers.

Text in quotes above a field explains it. Tools show it to whoever writes a query.

## Step 2: who is asking?
<!-- bite: 831f06cb-93f3-4048-9a03-b43e5b3bf6d7 -->

Our login filter runs before GraphQL, and puts the user into the request. But our methods don't see the request. This class passes the user on. `graphql/CurrentUserInterceptor.java`:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.AuthenticateFilter;
import java.util.Map;
import org.springframework.graphql.server.WebGraphQlInterceptor;
import org.springframework.graphql.server.WebGraphQlRequest;
import org.springframework.graphql.server.WebGraphQlResponse;
import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;

/** Our login filter knows who is asking. This passes it on to the methods that answer a query. */
@Component
public class CurrentUserInterceptor implements WebGraphQlInterceptor {

    @Override
    public Mono<WebGraphQlResponse> intercept(WebGraphQlRequest request, Chain chain) {
        Object user = request.getAttributes().get(AuthenticateFilter.CURRENT_USER);
        if (user != null) {
            request.configureExecutionInput((input, builder) ->
                    builder.graphQLContext(Map.of("currentUser", user)).build());
        }
        return chain.next(request);
    }
}
```

A method can then ask for `@ContextValue Optional<AuthUser> currentUser`. The name must be the same as in the `Map`. If nobody is logged in, it's empty.

And a token that's wrong or too old? For REST our gate says `401`. But look at `auth/GateInterceptor.java`: its first lines let everything pass that isn't a method of a controller, and GraphQL isn't one. Then a wrong token would count as "not logged in". Ada would see `"me": null` and not know why. So those three lines move down, below the check of the token:

```java
    @Override
    public boolean preHandle(HttpServletRequest request,
```

## Step 3: the menu
<!-- bite: a0de76ed-541f-41c5-bddf-8ff550d55f11 -->

`graphql/MenuGraphQl.java`:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.menu.DishV2View;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import java.util.Optional;
import org.springframework.graphql.data.method.annotation.Argument;
import org.springframework.graphql.data.method.annotation.ContextValue;
import org.springframework.graphql.data.method.annotation.QueryMapping;
import org.springframework.stereotype.Controller;

@Controller
public class MenuGraphQl {

    static final int MOST = 50;

    private final MenuService menu;
    private final Policy policy;

    public MenuGraphQl(MenuService menu, Policy policy) {
        this.menu = menu;
        this.policy = policy;
    }

    @QueryMapping
    public List<DishV2View> menu(@Argument String search, @Argument int limit,
                                 @ContextValue Optional<AuthUser> currentUser) {
        ListMenuQuery query = ListMenuQuery.of(1, atMost50(limit), null, null, null, search, null, null);
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        return menu.list(query).items().stream().map(dish -> DishV2View.of(dish, forKitchen)).toList();
    }

    @QueryMapping
    public DishV2View dish(@Argument long id, @ContextValue Optional<AuthUser> currentUser) {
        return DishV2View.of(menu.show(id), policy.can(currentUser, Action.MENU_WRITE));
    }

    static int atMost50(int limit) {
        return Math.clamp(limit, 1, MOST);
    }
}
```

`@QueryMapping` on a method called `menu` answers the field `menu` in `Query`. The names have to match. The method returns a `DishV2View`, and GraphQL takes the fields that were asked for out of it. For `name` it calls `name()`.

**Why `atMost50`?** Because somebody will ask for a million.

## Step 4: orders
<!-- bite: 38930392-6894-4266-ab6a-2b7d71b756ae -->

`graphql/PlaceOrderInput.java`:

```java
package com.mamaput.mamaput.graphql;

import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Positive;

public record PlaceOrderInput(
        long dishId,
        @Positive int quantity,
        @Pattern(regexp = "[A-Za-z0-9_-]{8,128}", message = "must be 8 to 128 letters, digits, - or _")
        String idempotencyKey) {
}
```

`graphql/OrdersGraphQl.java`:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.LoginRequiredException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.menu.DishV2View;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.menu.Money;
import com.mamaput.mamaput.orders.CursorPage;
import com.mamaput.mamaput.orders.ListOrdersQuery;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import jakarta.validation.Valid;
import java.util.Optional;
import org.springframework.graphql.data.method.annotation.Argument;
import org.springframework.graphql.data.method.annotation.ContextValue;
import org.springframework.graphql.data.method.annotation.MutationMapping;
import org.springframework.graphql.data.method.annotation.QueryMapping;
import org.springframework.graphql.data.method.annotation.SchemaMapping;
import org.springframework.stereotype.Controller;

@Controller
public class OrdersGraphQl {

    private final OrdersService orders;
    private final MenuService menu;
    private final UsersRepository users;
    private final Policy policy;

    public OrdersGraphQl(OrdersService orders, MenuService menu, UsersRepository users, Policy policy) {
        this.orders = orders;
        this.menu = menu;
        this.users = users;
        this.policy = policy;
    }

    @QueryMapping
    public Order order(@Argument long id, @ContextValue Optional<AuthUser> currentUser) {
        return orders.get(loggedIn(currentUser), id);
    }

    @MutationMapping
    public Order placeOrder(@Argument @Valid PlaceOrderInput input, @ContextValue Optional<AuthUser> currentUser) {
        return orders.place(loggedIn(currentUser), new PlaceOrder(input.dishId(), input.quantity()),
                input.idempotencyKey());
    }

    @QueryMapping
    public User me(@ContextValue Optional<AuthUser> currentUser) {
        return currentUser.flatMap(user -> users.findById(user.id())).orElse(null);
    }

    @SchemaMapping(typeName = "User")
    public CursorPage orders(@Argument String status, @Argument int limit, @Argument String after,
                             @ContextValue Optional<AuthUser> currentUser) {
        return orders.listOldestFirst(loggedIn(currentUser),
                ListOrdersQuery.of(status, MenuGraphQl.atMost50(limit), after));
    }

    @SchemaMapping(typeName = "OrderPage")
    public String nextCursor(CursorPage page) {
        return page.next() == null ? null : page.next().encode();
    }

    @SchemaMapping
    public DishV2View dish(Order order, @ContextValue Optional<AuthUser> currentUser) {
        return DishV2View.of(menu.show(order.dishId()), policy.can(currentUser, Action.MENU_WRITE));
    }

    @SchemaMapping
    public Money total(Order order) {
        return new Money(order.totalNaira() * 100, "NGN");
    }

    private static AuthUser loggedIn(Optional<AuthUser> currentUser) {
        return currentUser.orElseThrow(LoginRequiredException::new);
    }
}
```

1. **`@SchemaMapping` answers a field of another type.** The method `dish(Order order, …)` answers `dish` in the type `Order`. It only runs if somebody asks for it.
2. **`status`, `quantity` and `createdAt`** need no method. They come out of the `Order` record.
3. **`placeOrder` calls the same service as REST.** Nothing in here knows about 20 plates, or about who may see which order.
4. **The key against double orders** is part of the input. In REST it's in a header. A query can hold two orders, and they need two keys.
5. **`me` with nobody logged in is `null`**, and no error. "Who am I?" "Nobody" is a fair answer. With `order` it's an error.

![REST and GraphQL both call the same services. The rules are in there, for example at most 20 plates, and who may see an order. Behind the services is the same database.](../../../images/sb9-doors.svg)

## Step 5: errors
<!-- bite: 20eb8d0f-c802-4517-b9ef-987025636389 -->

In REST, an error has a status like `404`. A GraphQL answer has the status `200` even if something went wrong, because the rest of it may be fine. The errors are in a list next to the data. `graphql/GraphQlErrors.java`:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.shared.ApiException;
import graphql.GraphQLError;
import graphql.GraphqlErrorBuilder;
import graphql.schema.DataFetchingEnvironment;
import jakarta.validation.ConstraintViolationException;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.graphql.data.method.annotation.GraphQlExceptionHandler;
import org.springframework.validation.BindException;
import org.springframework.web.bind.annotation.ControllerAdvice;

/** The same codes as in our REST answers. Every other mistake says nothing but INTERNAL_ERROR and a number. */
@ControllerAdvice
public class GraphQlErrors {

    @GraphQlExceptionHandler
    public GraphQLError ours(ApiException ex, DataFetchingEnvironment field) {
        return error(field, ex.code(), ex.getMessage());
    }

    @GraphQlExceptionHandler
    public GraphQLError invalid(ConstraintViolationException ex, DataFetchingEnvironment field) {
        return error(field, "invalid-request", ex.getConstraintViolations().stream()
                .map(wrong -> wrong.getPropertyPath().toString().replaceAll(".*\\.", "") + ": " + wrong.getMessage())
                .sorted().collect(Collectors.joining(", ")));
    }

    /** An id that isn't a number, for example. */
    @GraphQlExceptionHandler
    public GraphQLError wrongType(BindException ex, DataFetchingEnvironment field) {
        return error(field, "invalid-request", "An argument of " + field.getField().getName() + " has the wrong type.");
    }

    private static GraphQLError error(DataFetchingEnvironment field, String code, String message) {
        return GraphqlErrorBuilder.newError(field).message("%s", message).extensions(Map.of("code", code)).build();
    }
}
```

So Bayo, who asks for Ada's order and for the menu, gets this:

```json
{
  "data": { "order": null, "menu": [ { "name": "Beans and plantain" } ] },
  "errors": [ {
    "message": "Order 42 was not found.",
    "path": [ "order" ],
    "extensions": { "code": "order-not-found", "classification": "DataFetchingException" }
  } ]
}
```

For every other mistake, Spring says only `INTERNAL_ERROR` and a number. The same number is in our log. So nobody outside reads the text of our exceptions.

**Why isn't it `orders(…): OrderPage!` in the schema?** We had that first. If a field with `!` fails, GraphQL can't put `null` there. So it takes the whole thing around it away. One bad cursor, and Ada's name was gone, too. Without the `!`, only `orders` is `null`.

## Step 6: the tests
<!-- bite: a92e8d0a-8363-416e-ad40-0b7be5bf6aed -->

`graphql/Asker.java` sends a query like a phone does:

```java
package com.mamaput.mamaput.graphql;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Map;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/** Sends queries to the app, like a phone does. */
class Asker {

    private static final JsonMapper JSON = new JsonMapper();

    private final HttpClient client = HttpClient.newHttpClient();
    private final int port;

    Asker(int port) {
        this.port = port;
    }

    /** The whole answer: "data" and maybe "errors". */
    JsonNode ask(String query, String authorization) throws Exception {
        return json(send(query, authorization).body());
    }

    HttpResponse<String> send(String query, String authorization) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://localhost:" + port + "/graphql"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(JSON.writeValueAsString(Map.of("query", query))));
        if (authorization != null) {
            request.header("Authorization", authorization);
        }
        return client.send(request.build(), HttpResponse.BodyHandlers.ofString());
    }

    static JsonNode json(String text) {
        return JSON.readTree(text);
    }

    static String code(JsonNode answer) {
        return answer.at("/errors/0/extensions/code").asString();
    }
}
```

`graphql/GraphQlTest.java`:

```java
package com.mamaput.mamaput.graphql;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.doThrow;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import tools.jackson.databind.JsonNode;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class GraphQlTest {

    @LocalServerPort
    int port;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @MockitoSpyBean
    MenuService menu;

    Asker asker;
    AuthUser ada;
    String adas;
    String cooks;
    Order order;

    @BeforeEach
    void adaOrders() {
        asker = new Asker(port);
        ada = testUsers.add(Role.CUSTOMER);
        adas = testUsers.bearer(ada);
        cooks = testUsers.bearer(testUsers.add(Role.STAFF));
        order = orders.place(ada, new PlaceOrder(1, 1), UUID.randomUUID().toString());
    }

    @Test
    void oneQueryForTheWholeScreen() throws Exception {
        JsonNode answer = asker.ask("""
                query {
                  order(id: %d) { status total { amount } dish { name price { amount currency } } }
                  me { name orders(status: pending) { items { id dish { name } } nextCursor } }
                }""".formatted(order.id()), adas);
        assertEquals(Asker.json("""
                {"data": {
                  "order": {"status": "pending", "total": {"amount": 150000},
                            "dish": {"name": "Jollof rice", "price": {"amount": 150000, "currency": "NGN"}}},
                  "me": {"name": "Test", "orders": {"nextCursor": null,
                         "items": [{"id": "%d", "dish": {"name": "Jollof rice"}}]}}
                }}""".formatted(order.id())), answer);
    }

    @Test
    void theRulesAreTheSame() throws Exception {
        String place = "mutation { placeOrder(input: {dishId: 1, quantity: %d, idempotencyKey: \"%s\"}) { id quantity } }";
        assertEquals("bad-quantity", Asker.code(asker.ask(place.formatted(21, "a-long-key"), adas)));
        assertEquals("login-required", Asker.code(asker.ask(place.formatted(1, "a-long-key"), null)));
        JsonNode bad = asker.ask(place.formatted(0, "short"), adas);
        assertEquals("invalid-request", Asker.code(bad));
        assertEquals("idempotencyKey: must be 8 to 128 letters, digits, - or _, quantity: must be greater than 0",
                bad.at("/errors/0/message").asString());

        String key = UUID.randomUUID().toString();
        JsonNode first = asker.ask(place.formatted(2, key), adas);
        assertEquals(2, first.at("/data/placeOrder/quantity").asInt());
        assertEquals(first, asker.ask(place.formatted(2, key), adas));   // sent twice, ordered once
    }

    @Test
    void whatFailsIsNullAndTheRestStays() throws Exception {
        JsonNode answer = asker.ask("{ me { name orders(after: \"zz\") { nextCursor } } dish(id: \"abc\") { name } }", adas);
        assertEquals("{\"dish\":null,\"me\":{\"name\":\"Test\",\"orders\":null}}", answer.path("data").toString());
        assertEquals(Set.of("bad-cursor The cursor is not valid. Start again from the first page.",
                        "invalid-request An argument of dish has the wrong type."),
                answer.path("errors").valueStream().map(error -> error.at("/extensions/code").asString() + " "
                        + error.path("message").asString()).collect(Collectors.toSet()));
    }

    @Test
    void somebodyElsesOrderIsNotFound() throws Exception {
        String bayos = testUsers.bearer(testUsers.add(Role.CUSTOMER));
        String query = "{ order(id: %d) { id } menu(limit: 1) { name } }".formatted(order.id());
        JsonNode answer = asker.ask(query, bayos);
        assertEquals("order-not-found", Asker.code(answer));
        assertEquals("[\"order\"]", answer.at("/errors/0/path").toString());
        assertTrue(answer.at("/data/order").isNull());
        assertEquals(1, answer.at("/data/menu").size());   // the rest of the screen still works
        assertEquals("login-required", Asker.code(asker.ask(query, null)));
    }

    @Test
    void onlyTheKitchenSeesWhatIsLeft() throws Exception {
        String query = "{ dish(id: 1) { portionsLeft } menu { portionsLeft } order(id: %d) { dish { portionsLeft } } }"
                .formatted(order.id());
        for (String user : new String[] {adas, cooks}) {
            JsonNode data = asker.ask(query, user).path("data");
            boolean seen = user.equals(cooks);
            assertEquals(seen, data.at("/dish/portionsLeft").isNumber());
            assertEquals(seen, data.at("/menu/0/portionsLeft").isNumber());
            assertEquals(seen, data.at("/order/dish/portionsLeft").isNumber());
        }
    }

    @Test
    void strangersSeeTheMenuAndABadTokenSeesNothing() throws Exception {
        JsonNode answer = asker.ask("{ me { name } menu(search: \"jollof\") { name photo } }", null);
        assertEquals("{\"data\":{\"me\":null,\"menu\":[{\"name\":\"Jollof rice\",\"photo\":null}]}}", answer.toString());
        assertEquals(401, asker.send("{ menu { name } }", "Bearer wrong").statusCode());
    }

    @Test
    void ourOwnMistakesStayOurs() throws Exception {
        doThrow(new IllegalStateException("password of the database: jollof")).when(menu).show(anyLong());
        String answer = asker.send("{ dish(id: 1) { name } }", null).body();
        assertTrue(answer.contains("INTERNAL_ERROR"), answer);
        assertFalse(answer.contains("password"), answer);
    }
}
```

No old test changes. `RouteAuditTest` still counts 56 routes, because `/graphql` isn't a method of ours. That also means: this test can't warn you if you forget a login in GraphQL. `GraphQlTest` has to do it.

## Trying it
<!-- bite: d49c5a36-d0c2-43da-b121-a2bcf62b9375 -->

```bash
curl -s localhost:8080/graphql -H "Authorization: Bearer $ADA" -H 'Content-Type: application/json' \
  -d '{"query": "{ me { name orders(limit: 3) { items { id status dish { name } } } } }"}'
```

Here's what else we sent, and what came back:

| What we sent | Answer |
|---|---|
| A field that isn't there, `menu { colour }` | `200`, and `Field 'colour' in type 'Dish' is undefined`. Nothing ran |
| A query without its last `}` | `200`, `InvalidSyntax` |
| An id that isn't a number | `200`, code `invalid-request`, "An argument of dish has the wrong type." |
| A wrong token | `401`, as in REST |
| Text that isn't JSON | `400`, as in REST |
| `GET /graphql` | `405` |

A client can ask the schema about itself: `{ __schema { types { name } } }`. That's called introspection, and tools use it to help you write. It's on in Spring Boot, unless you set `spring.graphql.schema.introspection.enabled=false`. Hiding it isn't a protection. The rules in the services are.

There's also a page for trying out queries, called GraphiQL. It's off, and `spring.graphql.graphiql.enabled=true` turns it on. Do that only on your own computer.

## Your project so far
<!-- bite: d2b5d2d6-ca59-419f-92a5-5b9a9675adc2 -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── graphql/                                      ← NEW
│   │   ├── CurrentUserInterceptor · GraphQlErrors
│   │   ├── MenuGraphQl
│   │   └── OrdersGraphQl · PlaceOrderInput
│   └── auth/GateInterceptor.java                     ← a wrong token gets 401 here, too
├── main/resources/graphql/schema.graphqls            ← NEW
└── test/java/com/mamaput/mamaput/
    └── graphql/GraphQlTest · Asker                   ← NEW
```

## Common pitfalls
<!-- bite: 8f099a14-5d65-4b6c-b73a-2c717bc641c6 -->

1. **Writing the rules again in the resolvers.** After a month, the two doors have different rules. Call the services.
2. **A `!` everywhere.** One field that fails takes everything around it with it. Use it for what's really always there.
3. **Looking only at the status.** It's `200`, and the order still wasn't placed. The client has to look for `errors`.
4. **Forgetting a login.** Our gate doesn't look at single fields. Each method has to ask who it is.
5. **A list without a limit.**

## Check your understanding
<!-- bite: 5b3be18d-de12-465f-a8c1-3d56887ad8db -->

Try each one before you open the answer.

1. <!-- q: open id="40ba345c" -->
   Ada orders 21 plates through GraphQL and gets `bad-quantity`. No class in `graphql/` knows the number 20. Where does it come from?

   <details><summary>Answer</summary>

   From `OrdersService`. REST and GraphQL both call it, so the rule is true for both.

   </details>

2. <!-- q: open id="f87bc2c2" -->
   Ada asks for `portionsLeft`. What does she get? And why isn't it `Int!` in the schema?

   <details><summary>Answer</summary>

   She gets `null`, because only the kitchen may see it. With `Int!`, `null` isn't allowed, and she'd lose the whole dish.

   </details>

3. <!-- q: mcq id="3b83d1ee" -->
   Why does a GraphQL API usually need no `/v1` and `/v2`?

   - [x] Clients name each field, so a new field disturbs nobody
   - [ ] GraphQL changes the clients by itself
   - [ ] A schema can never change
   - [ ] There's only one address, so it isn't possible

   <details><summary>Answer</summary>

   An old app never asks for the new field, so it never sees it. An old field gets the mark `@deprecated`, and you take it out when nobody asks for it any more.

   </details>

4. <!-- q: gap id="40b2c942" answers="mutation" -->
   In GraphQL, reading is a query, and changing something is a ___.

   <details><summary>Answer</summary>

   **mutation**

   </details>

5. <!-- q: open id="3f358339" -->
   Somebody without a login sends `{ me { name } menu { name } order(id: 42) { status } }`. What are the three answers?

   <details><summary>Answer</summary>

   `me` is `null`, without an error. `menu` is the menu, because everybody may see it. `order` is `null`, and there's an error with the code `login-required`. Each field decides for itself.

   </details>

6. <!-- q: open id="945f3804" -->
   Name one reason why Mama keeps her REST API, too.

   <details><summary>Answer</summary>

   For example: REST answers can be kept by browsers, because each thing has its own address. Paystack's webhooks, photos and streams need it. And for a simple client, one simple address is easier.

   </details>

7. <!-- q: exact id="7ee577f9" answer="6" -->
   A screen shows an order, its dish, Ada, her last three orders and their dishes. Two of those three orders have the same dish, and the phone asks for each dish only once. How many REST requests is that?

   <details><summary>Answer</summary>

   Order, dish, Ada, her orders: 4. And two different dishes: **6**.

   </details>

8. <!-- q: exact id="8b4b7a73" answer="50" -->
   A client sends `menu(limit: 500)`. How many dishes does it get at most?

   <details><summary>Answer</summary>

   **50**, because of `atMost50`.

   </details>

9. <!-- q: exact id="e5c6cad0" answer="250000" -->
   Pounded yam costs ₦2,500. Which number is in `price { amount }`?

   <details><summary>Answer</summary>

   It's in kobo: 2,500 × 100 = **250000**.

   </details>

## Practice
<!-- bite: 24712f74-c347-4200-9fcf-f1c45e2af9ee -->

1. Add `ordersOpen: Boolean!` to `Query`, so the app knows if Mama takes orders now. Which service would you ask?
2. Write a mutation `cancelOrder` or `changeQuantity`. Use the method that REST uses. Don't write a new rule.
3. Give `orders` its `!` back in the schema, and run `GraphQlTest`. Which test fails, and what's gone from the answer? Put it back.

**Done when** the query from the beginning gives you the whole screen in one answer, Bayo gets `order-not-found` for Ada's order, and Ada gets `null` for `portionsLeft`.

## Before moving on
<!-- bite: c9d67204-b94b-4d96-bf70-47b3b889eea9 -->

One query, one answer, and the rules are where they were.

But look at what happens behind it. Fifty orders need their dishes, and our method runs fifty times. And there's a bigger question: a client can now ask for anything. What if it asks for too much?

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/055-graphql-2|GraphQL 2]]. Less work for the database, and a limit for each query.

## Related
<!-- bite: 383b08ab-05eb-4adf-8c9f-4777ab9e1565 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/053-websockets-2|Previous: WebSockets 2]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]]: the rules that both doors share
- [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency 1]]: why an order has a key

## About this lesson
<!-- bite: dca6c1de-4dcb-41b3-86fb-c5aee51f89ae -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1 with Spring for GraphQL 2.1.1 and graphql-java 26.2, Java 21.0.13 and PostgreSQL 18.6. All tests pass, and we sent all the queries in the table to the running app. We broke it on purpose six times (nobody has to log in, everybody sees `portionsLeft`, a wrong token counts as a stranger, the input isn't checked, the user isn't passed on, our own mistakes are told to everybody), and the tests noticed each one. Not tried: a real phone app, GraphiQL, and subscriptions, which are GraphQL's way of doing streams.
- **Level:** Advanced. Lesson 54, part 1 of 2 on GraphQL, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the schema, queries and mutations on the same services, the login, `null` and `!`, and errors with codes.
