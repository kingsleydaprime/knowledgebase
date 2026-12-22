---
id: d7f46c6d-b2c9-4f06-babb-eebd774e6fb6
---

# GraphQL 1: A Schema on the Same Services

**GraphQL is a way of building an API where the server publishes one typed description of all its data, and each client sends a query saying exactly which pieces it wants, in the shape it wants them.**

## Before you start
<!-- bite: 2405777e-c76c-44bf-ad7b-523772cf79d1 -->

You should have the whole of this subject up to [[backend/frameworks/spring-boot/05-what-real-products-need/053-websockets-2|WebSockets 2]]. GraphQL here sits *beside* REST, on top of the same services, so everything you built is reused.

After this lesson you will be able to:

1. Read and write a GraphQL schema: types, queries, mutations, inputs, enums, nullability.
2. Serve it from Boot with the GraphQL starter: schema file, endpoint, per-request context.
3. Write resolvers that call the same services, rules and permissions as REST, including field-level permissions.

## What GraphQL is
<!-- bite: 8ff9b195-ffda-4fe4-802e-c76d3631c537 -->

The phone app's order screen needs six or seven REST calls on a slow network. So what if the client could ask for everything it needs, in exactly the shape it wants, in one request? One request, one endpoint, and the answer has exactly the fields asked for, no more and no fewer. REST says "here are the resources, take what each URL gives you". GraphQL says "here's everything I have; ask for what you need".

This is part 1 of 2. Here we write the schema, serve it, and write the resolvers. Part 2 fixes the N+1 problem, hardens the errors, and puts limits on what one query may ask.

## Where we stopped
<!-- bite: eb1bcaa3-fdaf-4f0a-aa66-f82081cc0ba2 -->

The new phone app's order screen shows: the order, its dish (name, photo, price), and the customer's last three orders underneath. With REST, that's:

1. `GET /orders/42`
2. `GET /menu/1` (for the dish)
3. `GET /me`
4. `GET /orders?limit=3`, then a menu read for each of those orders' dishes.

Six or seven round trips on a 3G connection in a market, each waiting for the last. And each response carries fields the screen doesn't show. Listing 1's `fields=` helps with the extra fields; it can't help with the round trips.

## Think of it like this
<!-- bite: aa99ca01-edc0-42e5-a8f6-b151b600e656 -->

At a REST restaurant, the menu has set plates. Plate 1: rice, stew, chicken. Plate 2: beans, plantain. If you want rice *and* plantain, you order two plates and leave half of each.

At a GraphQL restaurant, you write your own order on a slip: "rice, plantain, one piece of chicken, and the drinks list". The kitchen knows everything it can make, and sends exactly that, on one tray.

**Where the picture stops working.** A greedy customer could write "every dish, and for each dish, every customer who ordered it, and for each customer, every dish *they* ordered..." on one slip. A real kitchen would laugh. Our server has to be taught to refuse slips like that — Part 2 is that lesson.

## Terms used in GraphQL
<!-- bite: 00d7ce78-b893-4913-a951-76e4e70ec545 -->

1. **Schema**: This is the typed description of everything the API offers, written in GraphQL's own definition language, in a file the starter auto-detects (`schema.graphqls` — the trailing *s*, pinned below).
2. **Type**: This is a shape, like `Dish` with fields `id`, `name`, `price`.
3. **Query**: This is a read. Clients send a query document listing the fields they want.
4. **Mutation**: This is a write, like `placeOrder`.
5. **Resolver**: This is the method that works out the value of one field. The engine calls resolvers to build the answer; fields with no resolver read the same-named component of the returned record.
6. **Context**: This is an object made for every request and passed to every resolver: here, the logged-in user the authentication filter already resolved.

## Step 1: the schema
<!-- bite: c169cd42-a152-4d9c-9da2-ac3a8c5f54c4 -->

`src/main/resources/graphql/schema.graphqls`:

```graphql
type Query {
  menu(first: Int = 20, after: String, search: String): DishConnection!
  dish(id: ID!): Dish
  me: User
  order(id: ID!): Order
}

type Mutation {
  placeOrder(input: PlaceOrderInput!): PlaceOrderPayload!
}

type Money {
  amount: Int!        # in kobo
  currency: String!
}

type Dish {
  id: ID!
  name: String!
  price: Money!
  available: Boolean!
  portionsLeft: Int   # staff only; null for everyone else
}

enum OrderStatus {
  PENDING
  READY
  COLLECTED
}

type Order {
  id: ID!
  dish: Dish!
  quantity: Int!
  total: Money!
  status: OrderStatus!
  paidAt: String
  createdAt: String!
}

type User {
  id: ID!
  name: String!
  orders(first: Int = 20, after: String): OrderConnection!
}

type DishConnection { edges: [DishEdge!]!  pageInfo: PageInfo! }
type DishEdge       { cursor: String!      node: Dish! }
type OrderConnection { edges: [OrderEdge!]! pageInfo: PageInfo! }
type OrderEdge       { cursor: String!      node: Order! }
type PageInfo       { hasNextPage: Boolean! endCursor: String }

input PlaceOrderInput {
  dishId: ID!
  quantity: Int!
  idempotencyKey: String!
}

type PlaceOrderPayload {
  order: Order!
}
```

How to read it:

1. **`!` means "never null".** `name: String!` always has a value. `photoUrl`-style nullable fields (`paidAt`, `portionsLeft`) may be `null`. Be careful with `!`: if a resolver fails for a non-null field, GraphQL can't put `null` there, so it nulls the *parent* object instead, and that can wipe out a large part of the answer. Mark fields `!` when they truly can't be missing.
2. **Arguments can have defaults**: `first: Int = 20`.
3. **`input` types** are for arguments. Mutations take one `input` object; that keeps them easy to extend later without breaking anyone.
4. **Mutations return a payload type**, not the order directly, for the same reason: next year `PlaceOrderPayload` can gain a `checkoutUrl` field without changing anything existing.
5. **`enum`** is a fixed set of words. Our stored statuses are lowercase (`"pending"`); the GraphQL enum is written in capitals by convention, and the resolver in Step 3 translates.

Now the phone team's screen is **one** request:

```graphql
query OrderScreen($id: ID!) {
  order(id: $id) {
    id
    status
    total { amount currency }
    dish { name }
  }
  me {
    name
    orders(first: 3) {
      edges { node { id status dish { name } } }
    }
  }
}
```

And the answer has exactly that shape. Nothing more.

## Worked example 1: seven calls become one
<!-- bite: 38930392-6894-4266-ab6a-2b7d71b756ae -->

| Piece of the screen | REST calls | GraphQL |
|---|---|---|
| The order | 1 (`GET /orders/42`) | in the one query |
| Its dish (name, price) | 1 | in the one query |
| The customer (`me`) | 1 | in the one query |
| Last three orders | 1 list call | in the one query |
| Each recent order's dish (3 distinct dishes) | 3 | in the one query |
| **Total round trips** | **7** | **1** |

On a 600 ms network that is 4,200 ms of waiting spread over seven sequential dependencies against 600 ms for the one query — before counting seven response bodies against one shaped answer. The `fields=` tool shaved bytes; this removes trips.

## Seeing one request
<!-- bite: d49c5a36-d0c2-43da-b121-a2bcf62b9375 -->

The order screen, counted both ways.

![One GraphQL request instead of seven REST calls: the order, its dish, the customer and three recent orders with their dishes arrive in a single query whose answer has exactly the asked shape, 1 round trip instead of 7.](../../../images/sb9-one-request.svg)

## Step 2: serving it from Boot — starter, schema file, context, errors
<!-- bite: 831f06cb-93f3-4048-9a03-b43e5b3bf6d7 -->

The installation is one managed dependency, argued aloud against the sibling shape: Express needed three npm packages (`graphql` the engine, `graphql-yoga` the server, `dataloader` beside them) and hand-assembled a schema object in code. Boot's starter brings the engine (graphql-java), the MVC endpoint wiring and the annotation resolvers in one managed line — versions following the Boot BOM this subject already trusts instead of a second dependency rhythm:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-graphql</artifactId>
</dependency>
```

Two divergences pinned in that sentence. First, **the schema is a resource file, not code**: the starter auto-detects `src/main/resources/graphql/schema.graphqls` at boot (note the extension — `.graphqls` is the Spring convention for schema files, where Express read a `.graphql` text file by hand; a file named otherwise is silently ignored, which is why the name is printed in full above). Second, **there is no `createYoga` call to mount**: Boot auto-configures `POST /graphql` from component-scanned `@Controller` resolver beans. The composition-root work that remains is ours: the context and the errors.

**Context.** Yoga built a context object per request in a function. Here the per-request truth already exists — `AuthenticateFilter` stashed the `AuthUser` (or nothing, or an auth failure) under `currentUser` before MVC dispatch — so a GraphQL interceptor copies it into the execution context the resolvers' `@ContextValue` reads. One interceptor, three behaviours: logged-in requests carry the user, anonymous requests carry nothing (public fields like `menu` must still run), and resolvers for private fields refuse themselves:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.AuthenticateFilter;
import java.util.Map;
import org.springframework.graphql.server.WebGraphQlResponse;
import org.springframework.graphql.server.WebMvcGraphQlInterceptor;
import org.springframework.graphql.server.WebMvcGraphQlRequest;
import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;

@Component
public class AuthContextInterceptor implements WebMvcGraphQlInterceptor {

    @Override
    public Mono<WebGraphQlResponse> intercept(WebMvcGraphQlRequest request, Chain chain) {
        Object user = request.getHttpRequest().getAttribute(AuthenticateFilter.CURRENT_USER);
        if (user != null) {
            request.configureExecutionInput(builder -> builder.context(Map.of("currentUser", user)));
        }
        return chain.next(request);
    }
}
```

Note what runs around it, unchanged: the security-headers and rate-limit *filters* see the `POST /graphql` like any POST (the general bucket counts it as one request — Part 2 explains why one request is not bounded work in GraphQL, and adds the missing bound). The gate interceptor *does* run (the GraphQL controller is an MVC handler), finds no `@RequiresLogin`/`@RequiresPermission` on the framework's methods, and passes — but its bad-token stash still throws before execution, so a garbage Bearer token refuses the whole GraphQL request even for public fields. Per-field permission is therefore the resolvers' job (Step 3), because one GraphQL document deliberately mixes public (`menu`) and private (`me`) fields in a single request; a gate that refused the whole document for either half would break the mixing that makes the second door worth having.

**Errors.** Services throw our `ApiException`s; the engine's default would mask or leak them unpredictably. One exception resolver translates ours — keeping REST's `code` and `kind` as extensions, so the phone team handles `too-many-plates` identically on both doors — and masks everything else while logging it server-side. This is printed now, in Part 1, because Yoga's `maskedErrors` lived in Part 1's wiring too; Part 2 deepens the testing around it:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.shared.ApiException;
import graphql.GraphQLError;
import graphql.execution.DataFetcherExceptionResolver;
import graphql.schema.DataFetchingEnvironment;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.util.Optional;
import org.springframework.stereotype.Component;

@Component
public class ApiGraphQlErrors implements DataFetcherExceptionResolver {

    private static final Logger LOGGER = System.getLogger(ApiGraphQlErrors.class.getName());

    @Override
    public Optional<GraphQLError> resolveException(Throwable exception,
                                                   DataFetchingEnvironment environment) {
        if (exception instanceof ApiException api) {
            return Optional.of(GraphQLError.newError()
                    .message(api.getMessage())
                    .extension("code", api.code())
                    .extension("kind", api.kind().name())
                    .extension("status", api.kind().status())
                    .build());
        }
        LOGGER.log(Level.WARNING, "GraphQL error masked ({0}): {1}",
                exception.getClass().getSimpleName(), exception.getMessage());
        return Optional.empty();                 // the engine answers a generic internal error
    }
}
```

GraphQL reports such errors beside `data` at HTTP 200 — a mixed query can return `me` successfully and `order: null` with an `order-not-found` error, which clients must check; Part 2 works the shape. Masking is the same promise as Errors and Structured Responses 1: business errors in plain words with a stable code; unexpected errors hidden from the client and logged in full on our side.

**Exploration UI.** GraphiQL is served at `/graphiql` when enabled — the sibling's playground-at-the-endpoint is *not* inherited, because Boot puts the UI on its own path. It defaults off here by environment, on purpose: a playground for the whole world isn't needed, and introspection (downloading the whole schema) in production is a speed bump, not security — the rules live in the services either way:

```properties
spring.graphql.graphiql.enabled=${GRAPHQL_UI_ENABLED:false}
spring.graphql.introspection.enabled=${GRAPHQL_INTROSPECTION_ENABLED:true}
```

**The audit consequence, derived now.** The endpoint is one framework-held handler, `POST /graphql`, inside `RequestMappingHandlerMapping`'s inventory — the route audit (Authentication 3) would flag it unclassified unless it grows a fourth, explicit bucket: `EXPECTED_FRAMEWORK = {"POST /graphql"}`, commented as framework-held with per-field checks in resolvers. The operations pin, which counts springdoc-documented API operations, does **not** move: the GraphQL controller carries no `@Operation` contract for springdoc to emit (its body is engine-produced JSON), so **58 + 0 = 58** API operations, while the *handler inventory* grows 58 → **59** mappings. Both numbers are stated because they measure different things, and conflating them is how audits rot.

## Step 3: resolvers call the same services
<!-- bite: a0de76ed-541f-41c5-bddf-8ff550d55f11 -->

Two tiny support types first — money in kobo (the stored records speak whole naira; conversion happens in exactly one place per field) and the id/user helpers every resolver shares:

```java
package com.mamaput.mamaput.graphql;

public record Money(int amount, String currency) {
}
```

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.LoginRequiredException;
import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public final class GraphQlSupport {

    private GraphQlSupport() {
    }

    static long parseId(String id) {
        try {
            return Long.parseLong(id);
        } catch (NumberFormatException ex) {
            throw new BadGraphQlIdException(id);
        }
    }

    static AuthUser needUser(AuthUser currentUser) {
        if (currentUser == null) {
            throw new LoginRequiredException();
        }
        return currentUser;
    }
}
```

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadGraphQlIdException extends ApiException {

    public BadGraphQlIdException(String id) {
        super(ErrorKind.INVALID, "bad-id", "Id \"" + id + "\" is not a valid id.");
    }
}
```

Connections translate the two paging shapes this subject already has — offset `Page` for the menu, cursor `CursorPage` for orders — into GraphQL's `edges`/`pageInfo`. The menu cursor is ours (an opaque base64 offset, decoded strictly; anything else is the existing `400 bad-cursor` vocabulary), while the orders cursor is Listing 2's `OrderCursor` reused byte for byte:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.orders.BadCursorException;
import com.mamaput.mamaput.orders.CursorPage;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderCursor;
import com.mamaput.mamaput.shared.Page;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Base64;
import java.util.List;

public final class Connections {

    private Connections() {
    }

    public record DishEdge(String cursor, Dish node) {
    }

    public record DishConnection(List<DishEdge> edges, PageInfo pageInfo) {
    }

    public record OrderEdge(String cursor, Order node) {
    }

    public record OrderConnection(List<OrderEdge> edges, PageInfo pageInfo) {
    }

    public record PageInfo(boolean hasNextPage, String endCursor) {
    }

    public static DishConnection dishConnection(Page<Dish> page, int offset) {
        List<DishEdge> edges = new ArrayList<>();
        for (int i = 0; i < page.items().size(); i++) {
            edges.add(new DishEdge(encodeOffset(offset + i), page.items().get(i)));
        }
        boolean hasNext = offset + page.items().size() < page.total();
        String endCursor = edges.isEmpty() ? null : edges.get(edges.size() - 1).cursor();
        return new DishConnection(edges, new PageInfo(hasNext, endCursor));
    }

    public static OrderConnection orderConnection(CursorPage page) {
        List<OrderEdge> edges = new ArrayList<>();
        for (Order order : page.items()) {
            edges.add(new OrderEdge(
                    new OrderCursor(order.createdAt(), order.id()).encode(), order));
        }
        String endCursor = page.next() == null ? null : page.next().encode();
        return new OrderConnection(edges, new PageInfo(page.next() != null, endCursor));
    }

    public static int decodeOffset(String cursor) {
        if (cursor == null) {
            return 0;
        }
        try {
            String text = new String(Base64.getUrlDecoder().decode(cursor), StandardCharsets.UTF_8);
            if (!text.startsWith("o:")) {
                throw new BadCursorException();
            }
            int offset = Integer.parseInt(text.substring(2));
            if (offset < 0) {
                throw new BadCursorException();
            }
            return offset;
        } catch (BadCursorException ex) {
            throw ex;
        } catch (RuntimeException ex) {
            throw new BadCursorException();
        }
    }

    private static String encodeOffset(int offset) {
        return Base64.getUrlEncoder().withoutPadding()
                .encodeToString(("o:" + offset).getBytes(StandardCharsets.UTF_8));
    }
}
```

The menu resolvers. `@Controller` (not `@RestController`): method return values are GraphQL field values, not HTTP bodies — which is why springdoc emits no operation above:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.shared.Page;
import org.springframework.graphql.data.method.annotation.Argument;
import org.springframework.graphql.data.method.annotation.ContextValue;
import org.springframework.graphql.data.method.annotation.QueryMapping;
import org.springframework.graphql.data.method.annotation.SchemaMapping;
import org.springframework.stereotype.Controller;

@Controller
public class MenuGraphQl {

    private static final int MAX_FIRST = 50;

    private final MenuService menuService;
    private final Policy policy;

    public MenuGraphQl(MenuService menuService, Policy policy) {
        this.menuService = menuService;
        this.policy = policy;
    }

    @QueryMapping
    public Connections.DishConnection menu(@Argument(required = false) Integer first,
                                           @Argument(required = false) String after,
                                           @Argument(required = false) String search) {
        int wanted = first == null ? 20 : Math.max(1, Math.min(first, MAX_FIRST));
        int offset = Connections.decodeOffset(after);
        int pageNumber = offset / wanted + 1;
        int pageOffset = (pageNumber - 1) * wanted;
        Page<Dish> page = menuService.list(
                ListMenuQuery.of(pageNumber, wanted, null, null, null, search, null, null));
        return Connections.dishConnection(page, pageOffset);
    }

    @QueryMapping
    public Dish dish(@Argument String id) {
        return menuService.getOrThrow(GraphQlSupport.parseId(id));
    }

    @SchemaMapping(typeName = "Dish")
    public Money price(Dish dish) {
        return new Money(dish.priceNaira() * 100, "NGN");
    }

    @SchemaMapping(typeName = "Dish")
    public Integer portionsLeft(Dish dish,
                                 @ContextValue(name = "currentUser", required = false) AuthUser currentUser) {
        return currentUser != null && policy.can(currentUser, Action.MENU_WRITE)
                ? dish.portionsLeft() : null;
    }
}
```

Two decisions to notice. **Field-level permission**: `portionsLeft` exists in the type, but its resolver returns `null` unless the user may write the menu — in REST, Authorization 2 did this in the presenter; here the field's resolver *is* the presenter. (It is why the field isn't `Int!`.) **Lists are capped**: `Math.min(first, 50)`. A client asking for `menu(first: 1000000)` gets 50. Every list argument in a GraphQL API needs a cap, because the client, not the URL, chooses the size.

The order side carries the lesson's payload:

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.Locale;
import org.springframework.graphql.data.method.annotation.Argument;
import org.springframework.graphql.data.method.annotation.ContextValue;
import org.springframework.graphql.data.method.annotation.MutationMapping;
import org.springframework.graphql.data.method.annotation.QueryMapping;
import org.springframework.graphql.data.method.annotation.SchemaMapping;
import org.springframework.stereotype.Controller;

@Controller
public class OrderGraphQl {

    private final OrdersService orders;
    private final MenuService menuService;

    public OrderGraphQl(OrdersService orders, MenuService menuService) {
        this.orders = orders;
        this.menuService = menuService;
    }

    @QueryMapping
    public Order order(@ContextValue(name = "currentUser", required = false) AuthUser currentUser,
                       @Argument String id) {
        return orders.get(GraphQlSupport.needUser(currentUser), GraphQlSupport.parseId(id));
    }

    @MutationMapping
    public PlaceOrderPayload placeOrder(
            @ContextValue(name = "currentUser", required = false) AuthUser currentUser,
            @Argument PlaceOrderInput input) {
        Order order = orders.place(GraphQlSupport.needUser(currentUser),
                new PlaceOrder(GraphQlSupport.parseId(input.dishId()), input.quantity()),
                input.idempotencyKey());
        return new PlaceOrderPayload(order);
    }

    @SchemaMapping(typeName = "Order")
    public Dish dish(Order order) {
        return menuService.getOrThrow(order.dishId());
    }

    @SchemaMapping(typeName = "Order")
    public Money total(Order order) {
        return new Money(order.totalNaira() * 100, "NGN");
    }

    @SchemaMapping(typeName = "Order")
    public OrderStatus status(Order order) {
        return OrderStatus.valueOf(order.status().toUpperCase(Locale.ROOT));
    }
}
```

with the two small records it binds and returns (`graphql/PlaceOrderInput.java`, `graphql/PlaceOrderPayload.java`, `graphql/OrderStatus.java` — the enum's constants are the schema's words):

```java
public record PlaceOrderInput(String dishId, int quantity, String idempotencyKey) {
}
```

```java
public record PlaceOrderPayload(com.mamaput.mamaput.orders.Order order) {
}
```

```java
public enum OrderStatus {
    PENDING, READY, COLLECTED
}
```

And `me`, the one place this subject has no user *service* — Authentication 3 read the profile through `UsersRepository` in the controller, so the resolver does the same read-only profile lookup (pinned divergence: the siblings had a `users.profile` service method to call; inventing one here for one field would widen the layering for a single read):

```java
package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.InvalidTokenException;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.orders.CursorPage;
import com.mamaput.mamaput.orders.ListOrdersQuery;
import com.mamaput.mamaput.orders.OrdersService;
import org.springframework.graphql.data.method.annotation.Argument;
import org.springframework.graphql.data.method.annotation.ContextValue;
import org.springframework.graphql.data.method.annotation.QueryMapping;
import org.springframework.graphql.data.method.annotation.SchemaMapping;
import org.springframework.stereotype.Controller;

@Controller
public class MeGraphQl {

    private final UsersRepository users;
    private final OrdersService orders;

    public MeGraphQl(UsersRepository users, OrdersService orders) {
        this.users = users;
        this.orders = orders;
    }

    public record UserView(long id, String name) {
    }

    @QueryMapping
    public UserView me(@ContextValue(name = "currentUser", required = false) AuthUser currentUser) {
        if (currentUser == null) {
            return null;
        }
        return users.findById(currentUser.id())
                .map(user -> new UserView(user.id(), user.name()))
                .orElseThrow(InvalidTokenException::new);
    }

    @SchemaMapping(typeName = "User")
    public Connections.OrderConnection orders(
            UserView user,
            @ContextValue(name = "currentUser", required = false) AuthUser currentUser,
            @Argument(required = false) Integer first,
            @Argument(required = false) String after) {
        int wanted = first == null ? 20 : Math.max(1, Math.min(first, 50));
        CursorPage page = orders.listOldestFirst(GraphQlSupport.needUser(currentUser),
                ListOrdersQuery.of(null, wanted, after));
        return Connections.orderConnection(page);
    }
}
```

(`User` is the record the repository returns; `InvalidTokenException` is Authentication 2's refusal, reused for the deleted-between-token-and-query race.)

The thing to notice is what *isn't* here. No SQL. No permission rules beyond the field-level one. No "20 plates maximum". `placeOrder` calls `orders.place(actor, input, key)` — the same method the REST route calls with the actor Authorization 2 put first — so it gets the same rules, the same ownership checks, the same last-plate transaction, and the same idempotency constraint in the database. **A second API on top of the same services is a few hundred lines. A second API with its own copy of the rules is a second set of bugs.**

Two GraphQL-shaped notes on that idempotency: the key arrives as an *input field* instead of a header (GraphQL clients can't reliably set per-mutation headers, and the schema makes the requirement visible), and the HTTP idempotency *filter* does not scope `/graphql` — its replay cache is HTTP-shaped. The database unique `(customer_id, idempotency_key)` constraint from Idempotency 2 is caller-agnostic and does the real work on both doors: a retry through GraphQL returns the original order through the service, which is exactly the guarantee the mutation needs.

## Worked example 2: the same rules, through the second door
<!-- bite: 20eb8d0f-c802-4517-b9ef-987025636389 -->

Ada (a customer) sends `mutation { placeOrder(input: {dishId: "1", quantity: 21, idempotencyKey: "gql-1"}) { order { id total { amount } } } }`.

| Step | What happens | Where the rule lives |
|---|---|---|
| Context | Interceptor copies Ada's `AuthUser`; `needUser` passes | `AuthContextInterceptor` |
| Mutation runs | `orders.place(ada, PlaceOrder(1, 21), "gql-1")` | the same service method as REST |
| Refusal | 21 > Mama's 20-plate maximum → `too-many-plates` | `OrdersService` (Input Validation 2) — no GraphQL code mentions 20 |
| Error shape | HTTP 200, `data.placeOrder: null`, `errors[0].extensions.code = "too-many-plates"` | `ApiGraphQlErrors` |
| Same screen, other field | `portionsLeft` asks: customer → `null`; staff token → the number | field resolver + `Policy` |

And the money conversion, traced once: jollof at ₦1,500 stored as `priceNaira = 1500` becomes `Money(amount = 150000, currency = "NGN")` — multiply by 100 in the resolver, the one kobo door.

## Seeing two doors
<!-- bite: 5b72c326-0e30-4e74-bce8-aba238e0cd04 -->

GraphQL is a second door into the same kitchen.

![Two doors one kitchen: REST controllers and GraphQL resolvers both call the same menu, orders and payments services where every rule lives, and those call the same repositories and Postgres — a second door with its own copy of the rules would be a second set of bugs.](../../../images/sb9-doors.svg)

## Step 4: testing
<!-- bite: a92e8d0a-8363-416e-ad40-0b7be5bf6aed -->

GraphQL is HTTP, so the subject's HTTP tests carry it: POST a document to `/graphql` with a Bearer token, assert on `data` and `errors[0].extensions.code`. The cases that must exist before Part 2 touches anything:

1. **Same rules**: `placeOrder` with 21 plates answers `too-many-plates` (Worked example 2, over HTTP).
2. **Field permission**: `portionsLeft` is `null` for a customer token, a number for staff.
3. **Ownership collapse**: `order(id:)` for someone else's order answers `order-not-found` at 200, indistinguishable from missing.
4. **Anonymous mixing**: one document with public `menu` and private `me` and no token returns menu data and `me: null` — no `login-required`, because `me` is nullable and its resolver declines rather than throws.

## The Java in this lesson
<!-- bite: 4e8c7d47-e525-4ee3-b4a1-035b97ea1b68 -->

1. **`@QueryMapping` / `@MutationMapping` / `@SchemaMapping(typeName = ...)`**: Three annotations replace Yoga's resolver map. The mapping is by *method name* for root fields and by *type name + method name* for field resolvers, so the schema is the index — grep the schema, find the method.
2. **`@Argument` and `@ContextValue(name = ..., required = false)`**: Arguments bind from the document; context values bind from the execution-input context the interceptor built. `required = false` is what lets anonymous requests execute public fields at all.
3. **`WebMvcGraphQlInterceptor.intercept(...)` returning `Mono<...>`**: Even in the servlet flavour, the interceptor chain is reactive-shaped (`chain.next(request)` returns a `Mono`). The servlet adapter runs it to completion per request; our interceptor is synchronous work inside that one call.
4. **`DataFetcherExceptionResolver` as a bean**: The engine collects these from the context; ours translates `ApiException` and leaves everything else to the default masking, logging what it declined to translate.
5. **Records as GraphQL types**: `Dish`, `Order`, `Money`, `UserView` are returned as records and read by component name — no getters, no DTO-per-field ceremony beyond the shapes the schema asks for.
6. **`spring.graphql.graphiql.enabled` / `introspection.enabled` as env-overridable properties**: The subject's configuration spelling (environment over file) applied to the starter's own switches.

## Your project so far
<!-- bite: d2b5d2d6-ca59-419f-92a5-5b9a9675adc2 -->

```text
mama-put/
├── pom.xml                                  ← + spring-boot-starter-graphql (Boot-managed)
├── src/main/resources/
│   ├── application.properties               ← + graphiql/introspection switches (env-overridable)
│   └── graphql/
│       └── schema.graphqls                ← NEW: Query, Mutation, Dish, Order, User, connections
└── src/main/java/com/mamaput/mamaput/
    └── graphql/
        ├── Money.java                       ← NEW: {amount kobo, currency}
        ├── OrderStatus.java               ← NEW: PENDING / READY / COLLECTED
        ├── PlaceOrderInput.java           ← NEW: mutation input (idempotency key inside)
        ├── PlaceOrderPayload.java         ← NEW: mutation payload wrapper
        ├── BadGraphQlIdException.java     ← NEW: 400 bad-id
        ├── GraphQlSupport.java            ← NEW: parseId + needUser shared by resolvers
        ├── Connections.java               ← NEW: offset/cursor paging → edges+pageInfo
        ├── MenuGraphQl.java               ← NEW: menu/dish queries, Dish.price/portionsLeft
        ├── OrderGraphQl.java              ← NEW: order query, placeOrder, Order.total/status/dish
        ├── MeGraphQl.java                 ← NEW: me query, User.orders (repository profile read)
        ├── AuthContextInterceptor.java    ← NEW: currentUser attribute → execution context
        └── ApiGraphQlErrors.java          ← NEW: ApiException → extensions code/kind/status
```

Only the new and changed files are shown. No migration: the schema is code, and every table it reads already exists (the migration derivation is "none needed" — V018 remains the last).

## Common pitfalls
<!-- bite: 8f099a14-5d65-4b6c-b73a-2c717bc641c6 -->

1. **Business rules in resolvers.** Then REST and GraphQL disagree. Resolvers call services; services hold the rules.
2. **`!` everywhere.** One failing non-null field nulls its parent, and a whole screen goes blank. Nullable is a deliberate choice per field, not a default.
3. **Gates on the framework endpoint.** One document mixes public and private fields; per-field checks in resolvers replace per-route annotations here, and the audit lists the endpoint as framework-held so the exception is explicit.
4. **Uncapped list arguments.** The client chooses `first`. Cap at the resolver (50) on every connection, or one query asks for the whole table.
5. **Replacing REST with GraphQL for everything.** Webhooks, uploads and streams are better as plain HTTP — they stay exactly where they are.
6. **Checking only the HTTP status on the client.** GraphQL errors ride at 200 beside partial `data`; a client that ignores `errors` will render nulls as content.

## Check your understanding
<!-- bite: 5b3be18d-de12-465f-a8c1-3d56887ad8db -->

Try each one before you open the answer.

1. <!-- q: open id="40ba345c" -->
   Why does `placeOrder` through GraphQL refuse 21 plates, even though no GraphQL code mentions 20?

   <details><summary>Answer</summary>

   The resolver calls `orders.place(actor, input, key)` — the same service method as REST — and the 20-plate rule lives there. Any door built on the service inherits every rule.

   </details>

2. <!-- q: open id="f87bc2c2" -->
   A customer asks for `portionsLeft`. What do they get, and why isn't the field `Int!`?

   <details><summary>Answer</summary>

   `null`. The resolver returns the number only for users with `MENU_WRITE`. The field must be nullable (`Int`, not `Int!`) so `null` is a legal value; with `Int!`, GraphQL would treat it as an error and blank the parent dish.

   </details>

3. <!-- q: mcq id="3b83d1ee" -->
   Why does a GraphQL API usually not need `/v1` and `/v2`?

   - [x] Clients name every field they ask for, so adding fields breaks nobody
   - [ ] GraphQL can't be versioned
   - [ ] The starter handles versions automatically
   - [ ] Every client always uses the newest schema

   <details><summary>Answer</summary>

   Clients name every field they use, so adding fields never breaks anyone, and old fields can be marked `@deprecated` and removed once nobody asks for them.

   </details>

4. <!-- q: gap id="40b2c942" answers="mutation" -->
   In GraphQL, a read is a query and a write is a ___.

   <details><summary>Answer</summary>

   A mutation, like `placeOrder`.

   </details>

5. <!-- q: open id="3f358339" -->
   Why is `me` nullable while `menu` in the same document needs no login — and what makes that mixing possible here?

   <details><summary>Answer</summary>

   `me` returns `null` for anonymous callers because its resolver declines without a context user, while `menu` is a public read. The context carries "user or nothing" per request (built by the interceptor from the filter's stash), so each field decides for itself — the gate cannot, because the document mixes both kinds in one request.

   </details>

6. <!-- q: open id="945f3804" -->
   Give one reason Mama Put keeps REST as its main public API.

   <details><summary>Answer</summary>

   Any of: HTTP caching and ETags work naturally with REST GETs; each URL has a known cost, easier to rate-limit and audit; it is simpler for outside developers; webhooks, uploads and streams are plain HTTP anyway and never moved.

   </details>

## Check your understanding: worked problems
<!-- bite: 3c35f5cf-0202-475a-9ff9-398dda622e0d -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="7ee577f9" answer="6" -->
   A screen needs: one order, its dish, `me`, the last-three-orders list, and dishes for those orders — but two of the three recent orders share one dish. How many REST calls, counting a call per distinct dish?

   <details><summary>Answer</summary>

   Order 1 + its dish 1 + me 1 + list 1 + distinct recent dishes 2 = **6** calls. GraphQL still answers it in 1.

   </details>

2. <!-- q: exact id="8b4b7a73" answer="50" -->
   A client sends `menu(first: 500)`. The resolver caps `first` at 50 (and floors at 1). What `first` value reaches `ListMenuQuery`?

   <details><summary>Answer</summary>

   min(500, 50) = **50**. The cap lives in the resolver; the query builder never sees the client's number.

   </details>

3. <!-- q: exact id="e5c6cad0" answer="250000" -->
   A dish's stored `priceNaira` is 2500. What `amount` (kobo) does the GraphQL `Money` field carry?

   <details><summary>Answer</summary>

   2500 × 100 = **250000** kobo, currency `NGN`. The ×100 conversion exists in exactly one resolver method per type.

   </details>

4. <!-- q: mcq id="ddfb6270" -->
   The same `dish(id: "1")` query asks for `portionsLeft`, once with a customer token, once with a staff token. What does each see?

   - [x] Customer: `null`. Staff: the number.
   - [ ] Customer: `403` error. Staff: the number.
   - [ ] Both: the number.
   - [ ] Both: `null`, the field is staff-only in the schema.

   <details><summary>Answer</summary>

   The field resolver checks `MENU_WRITE` against the context user: customers get a legal `null` (the field is `Int`, nullable), staff get the count. No error is raised for the customer — field-level permission is a value decision, not a refusal.

   </details>

## Practice
<!-- bite: 24712f74-c347-4200-9fcf-f1c45e2af9ee -->

1. Add the starter dependency, `schema.graphqls`, the three resolver controllers, `Connections`, the interceptor and the error resolver.
2. Run with `GRAPHQL_UI_ENABLED=true` locally and execute the `OrderScreen` query from Step 1 in GraphiQL at `/graphiql`.
3. Turn the UI and introspection off again and confirm the properties came from the environment.

**Done when** `OrderScreen` returns the order, its dish and the last three orders in one request, `portionsLeft` is `null` for a customer and a number for staff, placing 21 plates through `placeOrder` gives `too-many-plates` in the error extensions, and `menu(first: 500)` returns at most 50 edges.

## Tradeoffs and limits
<!-- bite: f12f35ec-7da1-461f-956c-c3c330313ab0 -->

- **Two doors, one set of rules — maintained by construction, not hope.** Every rule added to a service reaches both APIs free; every rule accidentally added to a resolver reaches one. The audit is a code-review rule: resolvers contain no `if` that looks like a business rule except field visibility.
- **The endpoint is one opaque POST.** Rate limiting counts it as one request and springdoc cannot describe its operations — both limits are real, and Part 2 trades them for depth/cost bounds measured inside the document instead.
- **The dish resolver is naive on purpose.** `Order.dish` calls `getOrThrow` per order — correct, and (as Part 2 opens by counting) an N+1 waiting for its first list. Fixing it in Part 1 would have hidden the mechanism Part 2 exists to teach.
- **Cursor translation for the menu is offset-based.** A client that changes `first` mid-walk re-derives page alignment from the offset; walks are expected to keep `first` constant, the usual connection contract, stated rather than enforced.

## Before moving on
<!-- bite: c9d67204-b94b-4d96-bf70-47b3b889eea9 -->

The same menu and orders are now a GraphQL schema, served from the same app, with every rule coming from the same services.

But one innocent query — 20 orders with their dishes — is about to run 21 SQL queries. And a hostile client can write a query that makes the server do enormous work inside a single, innocent-looking POST.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/055-graphql-2|GraphQL 2]]. Batch mapping against the N+1, errors with REST's codes under test, depth and cost limits, and when GraphQL wins.

## Related
<!-- bite: 383b08ab-05eb-4adf-8c9f-4777ab9e1565 -->

- [[backend/03-api-engineering/index|API Design]]: REST, GraphQL and gRPC side by side
- [[backend/frameworks/spring-boot/05-what-real-products-need/053-websockets-2|Previous: WebSockets 2]]

## About this lesson
<!-- bite: dca6c1de-4dcb-41b3-86fb-c5aee51f89ae -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|GraphQL 1: A Schema on the Same Services]]. Written from that lesson in Spring idiom (Boot's starter auto-configuring `POST /graphql` from a `schema.graphqls` resource and `@Controller` mapping beans, where Express hand-built a Yoga schema and mounted it — argued aloud against the three-package shape; the per-request context copied by a `WebMvcGraphQlInterceptor` from `AuthenticateFilter`'s existing request attribute instead of a Yoga context function, with the gate's bad-token behaviour and the filters' continued coverage stated; `ApiException` translation in a `DataFetcherExceptionResolver` bean keeping REST's codes as extensions; offset-to-connection translation wrapping this subject's existing `Page` and its `OrderCursor`, where the sibling had cursor keys already; no user service invented for `me`, reusing the repository read Authentication 3 established), against the post-WebSockets-2 state (pin stays 58 = 15 public + 10 login + 33 permission — `/graphql` counted as one framework-held handler in the audit inventory, 58 → 59 mappings, zero springdoc operations, both numbers derived in-lesson; no migration — the schema is code over existing tables), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring/graphql-java stubs with the local Java 21, and the call count (7 REST → 1 GraphQL), the first-cap (500 → 50) and the kobo conversion (1500 naira → 150000) were modelled in the batch diagram script (`scripts/diagrams/spring_batch9.py`, asserted before drawing) — but no Maven resolution, no GraphQL execution, no HTTP answer and no GraphiQL page was observed, there being no Spring jars locally and no network installs; the schema-file auto-detection name, `@ContextValue` map-context lookup, `configureExecutionInput` and `getHttpRequest()` shapes on the interceptor, `DataFetcherExceptionResolver` extension rendering, GraphiQL/introspection property names, and springdoc's non-emission of a `/graphql` operation head this batch's live-check list (LIVE 166). Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 54, part 1 of 2 on GraphQL, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers schemas, queries, mutations, inputs, enums and nullability, the GraphQL starter in Boot, context per request, resolvers over the same services, and field-level permissions.
