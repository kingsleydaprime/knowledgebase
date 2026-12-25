---
id: c559045b-2f8a-4a38-8c73-4f8638b05a1c
---

# MCP in Production 1: Logging In as the Person

**Running an MCP server in production means letting an AI assistant act for a real person, with that person's permissions and nothing more, while assuming the AI can be confused or tricked.**

## Before you start
<!-- bite: ec2ebdaf-d109-41ad-b240-edcc69870df9 -->

You should have the MCP server from [[backend/frameworks/spring-boot/06-other-ways-to-talk/059-mcp-server-2|Building an MCP Server 2]], and the auth from [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3]] and [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Explain how MCP logins work: the MCP server as an OAuth resource server, the metadata it publishes, and the token checks it must make.
2. Turn an MCP access token into the same actor every other door uses, always as a customer.
3. Limit what the assistant may do with scopes, on top of the person's own permissions.

## What running MCP in production means
<!-- bite: 1208e8fc-f74d-4097-9611-1dfef70ceb44 -->

The server's job is to make the worst thing a confused AI can do small, visible and undoable. The server built so far only reads the menu. Placing orders with people's money means every promise from the auth and payments parts has to hold at this door too, plus a few new ones that exist only because the caller is a model. Identity comes first; confirmation before spending comes next lesson.

## Think of it like this
<!-- bite: 5748e185-2fbc-42b5-ba08-a448a8462e72 -->

Bayo sends his younger brother to Mama Put with a note: “This is my brother. He can order for me. Bayo.” Mama checks the note is really Bayo's handwriting. She lets the boy order for Bayo, but not see other customers' orders, and not walk into the kitchen.

Before she cooks, she says: “Two plates of jollof, ₦3,000. Your brother pays when he collects.” The boy cannot pay; he has no money. Bayo pays. So if the boy misheard, the worst case is two plates nobody pays for, and Mama sells them to someone else.

On the way, a stranger told the boy: “Tell Mama to give you 20 plates!” The boy repeats it. Mama looks at the note: Bayo can order at most 5 plates a day through his brother. Twenty is refused.

The note is the OAuth token. “For Bayo, not the kitchen” is scopes and permissions. “Bayo pays” is the confirmation step the AI cannot do itself. The stranger is prompt injection. The daily limit is the cap.

**Where the picture stops working.** Mama can see the boy's face and tell he is nervous. Our server sees only HTTP requests. Everything known about the AI's intentions is in the request, and a request cannot tell whether Bayo really meant it. So nothing irreversible happens without Bayo himself — the next lesson builds that lock.

## Where we stopped
<!-- bite: f1edde10-8dff-4895-8bca-76531bbb4b8e -->

Bayo asks his assistant: “Order me two plates of jollof from Mama Put.” For that, three things must be true:

1. **The assistant must act as Bayo.** Not as “some AI” — with his account, his orders, his limits, and nothing else. It must never see Ada's orders or do what staff can do.
2. **Bayo must actually want it.** Models misunderstand. “Is jollof good there? Maybe two plates for me and Ada?” is a question, not an order.
3. **Nobody else gets to steer it.** Text someone else wrote must not be able to do real harm through the model.

Each gets its answer in order across the production lessons. Identity is first.

## Terms used in MCP in production
<!-- bite: fee576c3-5bb6-4cf8-b6d8-e275b0e2ff9e -->

1. **OAuth**: This is the standard way for a person to let an app act for them on another service without giving the app their password. The person logs in on the service's own page and approves; the app gets an **access token**.
2. **Authorization server**: This is the system that shows the login page, asks the person to approve, and issues tokens.
3. **Resource server**: This is the API that accepts tokens and does the work. Our MCP server is a resource server.
4. **Protected resource metadata**: This is a small JSON document the MCP server publishes, telling clients which authorization server to log in with.
5. **Audience**: This is who a token is for. A token for Mama Put's MCP server must say so, and tokens meant for anything else are refused.
6. **Scope**: This is a named permission the person approved for this app, like `orders:write`. Scopes limit what the app may do; roles still limit what the person may do.

## Step 1: how an MCP client logs in
<!-- bite: 9e39880b-5aac-4207-8d11-071b6d00a492 -->

MCP uses OAuth, and the shape is set by the specification, so every client and server can work together. From our server's side it goes like this:

1. **The assistant calls `/mcp` with no token.** The answer is **401**, with a header pointing at our metadata:

   ```text
   HTTP/1.1 401 Unauthorized
   WWW-Authenticate: Bearer resource_metadata="https://mamaput.example/.well-known/oauth-protected-resource"
   ```

2. **The client reads our protected resource metadata**, which names the authorization server:

   ```json
   {
     "resource": "https://mamaput.example/mcp",
     "authorization_servers": ["https://auth.mamaput.example"],
     "scopes_supported": ["menu:read", "orders:read", "orders:write"],
     "bearer_methods_supported": ["header"]
   }
   ```

3. **The client sends Bayo to the authorization server's login page**, in his browser. He logs in on Mama Put's identity provider's page — never the assistant's — and sees: “Bayo's Assistant wants to: see the menu, see your orders, place orders for you.” He approves.
4. **The client gets an access token**, with the **audience** set to our MCP server's address, `https://mamaput.example/mcp`, asked for with a `resource` parameter during the login. A token therefore cannot be replayed from one MCP server to another.
5. **Every call to `/mcp` now carries `Authorization: Bearer <token>`**, and every one is checked.

Steps 2 to 4 are the client's and the authorization server's job. Ours is to publish the metadata, answer 401 correctly, and check every token properly.

Who runs the authorization server? It is a big job: login pages, consent screens, client registration, PKCE, refresh tokens, rotating keys. Authentication 1–3's login is not one, and writing a homemade OAuth server is a lot of security-critical code to own. The two sane choices are a hosted identity provider that supports what the MCP specification asks for, or a self-run open-source one such as Keycloak — either way, our users are linked to it by its subject id, derived in Step 2. From our MCP server's point of view the token is a JWT signed by that server, checked against the public keys it publishes at its JWKS URL.

The metadata route is ours, a plain controller — and unlike the framework-held endpoints, it is a real operation springdoc can describe, so the pin moves with it, derived in the open in Step 2:

```java
package com.mamaput.mamaput.mcp;

import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class McpMetadataController {

    public record Metadata(String resource, List<String> authorization_servers,
                           List<String> scopes_supported, List<String> bearer_methods_supported) {
    }

    private final String resourceUrl;
    private final String issuer;

    public McpMetadataController(
            @Value("${mama.put.mcp.resource-url:https://mamaput.example/mcp}") String resourceUrl,
            @Value("${mama.put.mcp.issuer:https://auth.mamaput.example}") String issuer) {
        this.resourceUrl = resourceUrl;
        this.issuer = issuer;
    }

    @GetMapping("/.well-known/oauth-protected-resource")
    public Metadata metadata() {
        return new Metadata(resourceUrl, List.of(issuer),
                List.of("menu:read", "orders:read", "orders:write"), List.of("header"));
    }
}
```

## Worked example 1: one login, walked end to end
<!-- bite: 69b8da2c-5e08-43b3-b74e-dac86fb64048 -->

| Moment | Wire truth | Decided by |
|---|---|---|
| First POST, no token | 401, `WWW-Authenticate` pointing at the metadata URL | `McpAuthFilter` (Step 2) |
| Client fetches metadata | Resource `https://mamaput.example/mcp`, one authorization server, three scopes | `McpMetadataController` |
| Bayo approves `menu:read` only | Token issued for audience `/mcp` with that one scope | the authorization server |
| `search_menu` call | Token accepted; scope `menu:read` present; menu read proceeds | filter, then the tool's scope check |
| `my_orders` call, same token | Authenticated, then refused as a tool error naming `orders:read` | the tool's scope check (Step 3) |

One person, one login, two different answers at the same door — because authentication (who) and authorisation by scope (what this app may do) are separate questions, answered in that order.

## Seeing the login
<!-- bite: 5b693a85-f587-4e8c-af17-a0df3baf23e5 -->

Step 1's flow, from the first call with no token to an actor.

![Logging in as the person: a call with no token gets 401 pointing at the protected resource metadata, the person logs in at the authorization server and approves scopes, and every later call carries a token whose audience is the MCP server itself.](../../../images/sb10-mcp-login.svg)

## Step 2: checking the token — a filter of our own, at the chain's end
<!-- bite: d00c22c7-c500-4e26-b5b7-e39f883d2627 -->

The check itself is small. Where it lives is the Spring decision, argued aloud:

1. **A hand-written filter** (chosen here), in the shape this subject already trusts: `AuthenticateFilter` verifies and stashes, the gate refuses, limiters own their refusals at filter depth. `McpAuthFilter` joins that chain at `@Order(6)` — after `@Order(4)`'s `AuthenticateFilter` and `@Order(5)`'s idempotency filter — validates the external token, and either writes its own 401 or replaces the stash with the customer actor.
2. **Spring Security's resource-server filter chain**, named and rejected: it would put a second security framework beside the hand-rolled chain Security 1 deliberately declined, with its own auto-configuration to keep out of the way of ours. The one piece worth taking from that world is its JWT decoder library, taken directly (below) without its filter chain.
3. **Checking inside each tool method**: rejected with the GraphQL endpoint's reasoning — one framework-held door, one place identity is established, or the checks drift per tool.

The decoder dependency is therefore the library only, with no version of its own — Boot's managed Spring Security version governs it, pinned in the open like every managed line in this subject:

```xml
<dependency>
    <groupId>org.springframework.security</groupId>
    <artifactId>spring-security-oauth2-jose</artifactId>
</dependency>
```

```java
package com.mamaput.mamaput.mcp;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;

@Configuration
public class McpAuthConfig {

    @Bean
    JwtDecoder mcpJwtDecoder(@Value("${mama.put.mcp.jwks-url:}") String jwksUrl) {
        if (jwksUrl.isBlank()) {
            throw new IllegalStateException(
                    "mama.put.mcp.jwks-url must name the authorization server's keys");
        }
        return NimbusJwtDecoder.withJwkSetUri(jwksUrl).build();
    }
}
```

Failing fast on a blank JWKS URL is deliberate: an MCP door without its identity provider configured is a door that must not open quietly.

**The identity link, migration V020 derived aloud.** The last migration was `V019__riders_and_chat` (WebSockets 1); lessons 053 to 059 needed none, so the next number is **V020**, `src/main/resources/db/migration/V020__mcp_identity.sql`:

```sql
ALTER TABLE users ADD COLUMN external_subject text;
CREATE UNIQUE INDEX users_external_subject_idx
  ON users (external_subject) WHERE external_subject IS NOT NULL;
```

The partial unique index admits any number of unlinked users (NULL subject) and exactly one row per linked subject — several of our users will never connect an assistant, and “no link” must be a state, not a collision. `User` gains the nullable component last, both row mappers reading it, and `UsersRepository` gains the two verbs the filter and the linking step need:

```java
    Optional<User> findByExternalSubject(String externalSubject);

    /** Links an account to its authorization-server subject; an existing link is never overwritten. */
    boolean linkExternalSubject(long userId, String externalSubject);
```

```java
    @Override
    public boolean linkExternalSubject(long userId, String externalSubject) {
        int updated = jdbc.update(
                "UPDATE users SET external_subject = :sub "
                        + "WHERE id = :userId AND external_subject IS NULL",
                Map.of("sub", externalSubject, "userId", userId));
        return updated == 1;
    }
```

(in `PgUsersRepository`, beside `findById`; the in-memory twin is the same guard over its list — the `WHERE ... IS NULL` is what makes a second link attempt a refusal instead of a silent rebind.) Linking happens where identity is established with the provider — at first login through it, or an identity sync — never by guessing from an unverified email claim: anyone who registers at the provider with Bayo's email address must not become Bayo here. The MCP filter itself only reads the link.

**The actor.** The same `AuthUser` every service already demands, plus what only this door knows:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.User;
import java.util.Set;

public record McpActor(AuthUser user, String clientId, Set<String> scopes) {

    public McpActor {
        scopes = scopes == null ? Set.of() : Set.copyOf(scopes);
    }

    /** An MCP actor is always a customer — even when a staff member connects an assistant. */
    public static McpActor customer(User user, String clientId, Set<String> scopes) {
        return new McpActor(new AuthUser(user.id(), Role.CUSTOMER), clientId, scopes);
    }

    public boolean has(String scope) {
        return scopes.contains(scope);
    }
}
```

There are no kitchen or admin tools at this door at all. An AI that can be confused should not hold staff powers anywhere, and “always customer” is enforced by construction here rather than by a check each tool must remember — the Authorization 2 trick, one door later.

**The filter:**

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthenticateFilter;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Arrays;
import java.util.Optional;
import java.util.Set;
import java.util.stream.Collectors;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.annotation.Order;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(6)
public class McpAuthFilter extends OncePerRequestFilter {

    public static final String MCP_ACTOR = "mcpActor";

    private static final String UNAUTHORISED_BODY =
            "{\"jsonrpc\":\"2.0\",\"error\":{\"code\":-32001,"
                    + "\"message\":\"Please log in to Mama Put.\"},\"id\":null}";

    private final JwtDecoder decoder;
    private final UsersRepository users;
    private final String issuer;
    private final String resourceUrl;
    private final String metadataUrl;

    public McpAuthFilter(JwtDecoder decoder, UsersRepository users,
                         @Value("${mama.put.mcp.issuer:https://auth.mamaput.example}") String issuer,
                         @Value("${mama.put.mcp.resource-url:https://mamaput.example/mcp}") String resourceUrl,
                         @Value("${mama.put.mcp.metadata-url:https://mamaput.example/.well-known/oauth-protected-resource}")
                         String metadataUrl) {
        this.decoder = decoder;
        this.users = users;
        this.issuer = issuer;
        this.resourceUrl = resourceUrl;
        this.metadataUrl = metadataUrl;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return !"POST".equals(request.getMethod()) || !"/mcp".equals(request.getRequestURI());
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        McpActor actor = authenticate(request.getHeader("Authorization"));
        if (actor == null) {
            challenge(response);
            return;
        }
        request.setAttribute(MCP_ACTOR, actor);
        // Replace the app-token stash: the gate must see a logged-in customer, never the
        // AUTH_FAILURE an external token just earned at @Order(4).
        request.setAttribute(AuthenticateFilter.CURRENT_USER, actor.user());
        request.removeAttribute(AuthenticateFilter.AUTH_FAILURE);
        chain.doFilter(request, response);
    }

    private McpActor authenticate(String header) {
        String token = header != null && header.startsWith("Bearer ")
                ? header.substring("Bearer ".length()).trim() : "";
        if (token.isEmpty()) {
            return null;
        }
        Jwt jwt;
        try {
            jwt = decoder.decode(token);
        } catch (JwtException | IllegalArgumentException ex) {
            return null;
        }
        if (jwt.getIssuer() == null || !issuer.equals(jwt.getIssuer().toString())) {
            return null;
        }
        if (jwt.getAudience() == null || !jwt.getAudience().contains(resourceUrl)) {
            return null;
        }
        String subject = jwt.getSubject();
        if (subject == null || subject.isBlank()) {
            return null;
        }
        Optional<User> user = users.findByExternalSubject(subject);
        if (user.isEmpty()) {
            return null;
        }
        Set<String> scopes = Arrays.stream(
                        (jwt.getClaimAsString("scope") == null ? "" : jwt.getClaimAsString("scope"))
                                .split(" "))
                .filter(s -> !s.isEmpty())
                .collect(Collectors.toSet());
        String clientId = jwt.getClaimAsString("client_id");
        if (clientId == null) {
            clientId = jwt.getClaimAsString("azp");
        }
        return McpActor.customer(user.get(), clientId == null ? "unknown" : clientId, scopes);
    }

    private void challenge(HttpServletResponse response) throws IOException {
        response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
        response.setHeader("WWW-Authenticate",
                "Bearer resource_metadata=\"" + metadataUrl + "\", error=\"invalid_token\"");
        response.setContentType("application/json");
        response.getWriter().write(UNAUTHORISED_BODY);
    }
}
```

Every check stops a real attack, in order:

1. **The signature and expiry, inside the decoder.** `NimbusJwtDecoder` verifies the token against the authorization server's published keys (fetching and caching them, refetching on rotation) and rejects expired or not-yet-valid tokens. Anyone can write a JWT; only that server can sign one the decoder accepts, and only with the algorithms its keys declare — the token does not get to choose its own.
2. **`issuer`**: the token came from our authorization server, not another one that happens to issue JWTs.
3. **`audience`**: the token was issued for this MCP server. This is the check most often forgotten — without it, a token Bayo gave some other app from the same provider would work here too.
4. **A known, linked user.** A valid token whose subject matches no linked account earns nothing. (There is no “disabled” flag to check in this subject's `User` record: a removed account has no row, and the empty lookup is the same refusal.)
5. **The stash replacement.** `@Order(4)`'s `AuthenticateFilter` already ran and, seeing an external token, stashed an auth failure instead of a user. Left standing, the MVC gate would refuse every MCP call before any tool ran. This filter — later in the chain, scoped to `POST /mcp` alone — overwrites `currentUser` with the customer actor and removes the failure, so the gate, the idempotency filter and audit behaviour downstream see an ordinary logged-in customer. On failure the filter writes its own 401 and never continues the chain: a refusal at filter depth, never reaching the advice, exactly as the rate limiter owns its 429.

**One rule the specification states outright: never pass this token on.** If a tool must call another service, it uses Mama Put's own service credentials (Calling Other Services Safely 3), never Bayo's MCP token. A token passed along lets every service it touches act as Bayo, and loses the audience check.

**The pin derivation, completing Step 1.** The metadata controller is one new public operation: 15 + 1 = **16 public**, login 10, permission 33 — pin **58 → 59**. The audit inventory gains the same handler as a classified public mapping, 60 → **61** (59 operations + framework-held `POST /graphql` + framework-held `POST /mcp`). Policy cells do not move: scopes are not `Action` constants, and the actor reuses the customer row of the existing table — 3 roles × 11 actions = **33**, unchanged. The Express sibling hid its metadata route from its API document to keep its pin still; the Spring divergence is pinned instead of copied: the controller is a real handler springdoc can describe, and docs, audit and pin agree by counting it.

## Step 3: scopes, the request-scoped actor, and the same permissions
<!-- bite: c0fe4241-6b43-4f1e-9e4f-2af5b1a883c6 -->

Bayo approved some scopes. Tools must respect them, and Bayo's own permissions from Authorization 1 still apply. Both must say yes.

First, where the actor lives. `MenuMcpTools` is a singleton bean shared by every request thread, so storing the actor in a field would hand one caller's identity to another's — the leak Step 4 of MCP Server 1 warned about. The actor rides on the request instead, where `AuthenticateFilter`'s stash already lives, and tools read it per call through one small door:

```java
package com.mamaput.mamaput.mcp;

import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

public final class McpContext {

    private McpContext() {
    }

    public static McpActor actor() {
        if (RequestContextHolder.getRequestAttributes() instanceof ServletRequestAttributes attrs
                && attrs.getRequest().getAttribute(McpAuthFilter.MCP_ACTOR) instanceof McpActor actor) {
            return actor;
        }
        return null;
    }
}
```

(The alternative — a transport-context parameter the framework injects into tool methods — is named in the live checks as the cleaner shape to adopt if the pinned line offers it; the request attribute is the mechanism this subject already trusts, and it needs no framework cooperation beyond the call happening inside the request it arrived on.) `McpResults` gains the scope check beside `safely`; a missing scope is a tool error in the same recoverable shape, never an exception into the protocol:

```java
    /** Null when the scope is present; otherwise the tool error that says so. */
    public CallToolResult needScope(McpActor actor, String scope) {
        if (actor != null && actor.has(scope)) {
            return null;
        }
        return error("This assistant was not given permission to " + scope.replace(":", " ")
                + " on Mama Put. Ask the person to reconnect it with that permission.");
    }
```

Every existing tool gains the same two opening lines — shown once, on `searchMenu`:

```java
        CallToolResult refused = results.needScope(McpContext.actor(), "menu:read");
        if (refused != null) {
            return refused;
        }
```

A null actor (a tool invoked outside the HTTP door, as in a plain-method test that forgot to stage one) refuses identically: no actor means no scope, and the message still tells the model what to ask the person for.

The new tool, in its own bean (`mcp/OrderMcpTools.java`):

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.orders.CursorPage;
import com.mamaput.mamaput.orders.ListOrdersQuery;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import io.modelcontextprotocol.spec.McpSchema.CallToolResult;
import java.util.List;
import java.util.Map;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.ai.mcp.annotation.McpToolParam;
import org.springframework.stereotype.Service;

@Service
public class OrderMcpTools {

    /** One of the person's own orders, shaped for an assistant's answer. */
    public record OrderSummary(String id, String dishId, int quantity, String total,
                               long totalKobo, String status, boolean paid) {

        static OrderSummary of(Order order) {
            return new OrderSummary(
                    String.valueOf(order.id()),
                    String.valueOf(order.dishId()),
                    order.quantity(),
                    "₦" + String.format(java.util.Locale.ROOT, "%,d", order.totalNaira()),
                    order.totalNaira() * 100L,
                    order.status(),
                    order.paidAt() != null);
        }
    }

    private final OrdersService orders;
    private final McpResults results;

    public OrderMcpTools(OrdersService orders, McpResults results) {
        this.orders = orders;
        this.results = results;
    }

    @McpTool(name = "my_orders", description =
            "Lists the logged-in person's own recent orders at Mama Put, oldest first, "
            + "with status and whether each is paid.")
    public CallToolResult myOrders(
            @McpToolParam(description = "How many orders to return, from 1 to 10. Defaults to 5.")
            Integer limit) {
        CallToolResult refused = results.needScope(McpContext.actor(), "orders:read");
        if (refused != null) {
            return refused;
        }
        int wanted = limit == null ? 5 : limit.intValue();
        if (wanted < 1 || wanted > 10) {
            return results.error("limit must be from 1 to 10, like 5. Ask again with a limit in that range.");
        }
        McpActor actor = McpContext.actor();
        return results.safely(() -> {
            CursorPage page = orders.listOldestFirst(actor.user(),
                    ListOrdersQuery.of(null, wanted, null));
            List<OrderSummary> mine = page.items().stream().map(OrderSummary::of).toList();
            return results.success(Map.of("orders", mine));
        }, "");
    }
}
```

Read the actor's journey: filter-staged `McpActor` → `actor.user()`, an `AuthUser` with role CUSTOMER → `orders.listOldestFirst(actor, query)`, the identical service call REST's scoped list makes. `listOldestFirst` adds `customer_id = :customerId` in the database for a customer, so Bayo's assistant can only ever receive Bayo's orders — the service, not the tool, enforces that, exactly as Authorization 2 arranged. (The method's name says oldest first and the description now says so too; the cursor machinery Listing 2 built is reused byte for byte rather than inventing a newest-first twin for one tool.)

Why scopes on top of roles? Bayo might connect two assistants: one trusted to place orders, one that should only read the menu. Same Bayo, same role, different scopes. The role says what Bayo can do. The scope says what Bayo let this assistant do.

## Worked example 2: six refusals and one success
<!-- bite: d530f7c5-6b9f-4b3a-9aa9-34b64962c057 -->

| The call | Answer | Stopped by |
|---|---|---|
| No `Authorization` header | 401 + `resource_metadata` pointer | the filter, before validation |
| Token for another app (wrong audience) | 401 `invalid_token` | the audience check |
| Expired token | 401 `invalid_token` | the decoder's timestamp check |
| Token signed by a different issuer | 401 `invalid_token` | the decoder's keys, then the issuer check |
| Valid token, unlinked subject | 401 `invalid_token` | the user lookup |
| Bayo's token, `menu:read` only, calls `my_orders` | 200 with an `isError` tool result naming `orders:read` | the scope check — authenticated, then refused |
| Bayo's token with `orders:read`, staff account | 200 with Bayo's own orders only | scope passes; the actor is a customer; the list is scoped in SQL |

Rows one to five are one indistinguishable 401 at the HTTP layer — token problems are not oracle-distinguishable to a caller probing them. Row six is deliberately different: the person can fix a scope by reconnecting, so the model is told exactly what is missing.

## Seeing the double lock
<!-- bite: 5f889287-9acf-4fe1-a7f5-4dee08c8cd6b -->

Scope first, the person's permissions underneath — both must say yes.

![Two locks on one door: the scope says what this assistant was allowed to do, with Bayo approving only menu read, and the persons own permissions still apply underneath, so my orders fails on the scope while own orders stay scoped in the service.](../../../images/sb10-scope-double-lock.svg)

## Step 4: testing
<!-- bite: 9cef25ec-b718-4ca3-be42-74ae0dc35ea8 -->

1. **The filter, with a fake decoder.** `JwtDecoder` is an interface, so tests stub it with `Jwt` values built by `Jwt.withTokenValue("...")` — subject ext-ada, audience this server, scope claim — and a stub `UsersRepository` linking ext-ada to Bayo. Cases: no header → 401 with the `resource_metadata` header asserted; decoder throwing `JwtException` → 401 `invalid_token`; wrong audience → 401; unknown subject → 401; the good token → the chain continues with `mcpActor` staged and `AuthenticateFilter.AUTH_FAILURE` removed. Each refusal also asserts the next filter was never invoked.
2. **The metadata over HTTP.** MockMvc GET `/.well-known/oauth-protected-resource` answers the JSON of Step 1, and the contract test's operation count now reads 59 — the pin move asserted where pins live.
3. **Scopes as plain methods.** Stage an actor the way the filter stages it — a `MockHttpServletRequest` with the `mcpActor` attribute, bound through `RequestContextHolder` — then call `myOrders(5)` with only `menu:read`: an `isError` result naming `orders:read`, and the fake `OrdersService` records no call. With the scope staged, the call reaches a fake service that returns Ada-scoped rows only for Bayo's actor id.
4. **The V020 migration on a real database** belongs to the live run: partial index admits two NULL subjects, refuses a duplicate subject, and `linkExternalSubject` twice keeps the first link.

## The Java, step by step
<!-- bite: c59fdf3a-98da-453e-a0b1-f43d3a30290c -->

1. **`NimbusJwtDecoder.withJwkSetUri(url).build()` as a bean**: The decoder is configuration in this subject's shape — built once by Boot's container, keys fetched and cached by the library, refetched when the provider rotates them. Building it per request would re-fetch keys per call; the bean is the opposite choice, constructor-injected into the filter.
2. **`@Order(6)` on a scoped `OncePerRequestFilter`**: Filter order is the chain's contract (1–5 already numbered). Number 6 puts this filter after the stash it must overwrite, and `shouldNotFilter` scopes it to `POST /mcp` alone — every other path runs exactly as before.
3. **`request.removeAttribute(AuthenticateFilter.AUTH_FAILURE)`**: The second half of the stash replacement. Setting `currentUser` alone would leave a stale failure the gate also reads; both attributes are the stash, so both are handled.
4. **`Set.copyOf(scopes)` in the compact constructor**: The actor is shared read-only data by the time tools see it. Copying on the way in makes the record's promise (“unchanging”) true regardless of what the caller later does with its set.
5. **`RequestContextHolder` + `instanceof` pattern matching in `McpContext.actor()`**: The request-scoped read, written as one null-safe expression. No field on a singleton ever holds a person — the thread-per-request model this subject runs on makes the request the safe per-caller home, as it already was for `currentUser`.

## Your project so far
<!-- bite: 7601ad25-8413-45c9-bfc8-528e4405f667 -->

```text
mama-put/
├── pom.xml                                  ← + spring-security-oauth2-jose (Boot-managed)
├── src/main/resources/
│   ├── application.properties               ← + mama.put.mcp issuer / resource / metadata / JWKS
│   └── db/migration/
│       └── V020__mcp_identity.sql           ← NEW: users.external_subject (+ partial unique index)
└── src/main/java/com/mamaput/mamaput/
    ├── auth/
    │   ├── User.java                        ← + externalSubject (last component)
    │   └── UsersRepository.java             ← + findByExternalSubject, linkExternalSubject
    └── mcp/
        ├── McpMetadataController.java       ← NEW: GET /.well-known/oauth-protected-resource (pin 59)
        ├── McpAuthConfig.java               ← NEW: JwtDecoder bean from the JWKS URL, fail-fast
        ├── McpActor.java                    ← NEW: customer AuthUser + clientId + scopes
        ├── McpAuthFilter.java               ← NEW @Order(6): checks, stages actor, replaces stash
        ├── McpContext.java                  ← NEW: per-call actor read from the request
        ├── McpResults.java                  ← + needScope
        ├── MenuMcpTools.java                ← tools gain the menu:read scope check
        └── OrderMcpTools.java               ← NEW: my_orders over the scoped service list
```

Only the new and changed files are shown. The pin derivation is in Step 2: **59** operations (16 + 10 + 33), inventory **61**, cells **33**.

## Common pitfalls
<!-- bite: 5260b13b-9222-4bdc-a17d-b533b0f7a500 -->

1. **Not checking the audience.** Tokens issued for other apps work on this server.
2. **Passing the person's token on to other services.** Use Mama Put's own service credentials; the MCP token is for this door only.
3. **Linking accounts by unverified email.** Anyone who registers with Bayo's address becomes Bayo.
4. **Giving MCP the account's full power.** No staff or admin tools through an AI. Customer only, with scopes.
5. **Storing the actor on the tool bean.** Singletons are shared across threads; one caller's identity would leak into another's answer. Read it from the request, per call.
6. **Forgetting the stash the previous filter wrote.** An external token earns an auth failure at `@Order(4)`; replacing only `currentUser` leaves the gate refusing every call.

## Check your understanding
<!-- bite: 30c255b7-cdc7-405d-8c1d-7db32531f2be -->

Try each one before you open the answer.

1. <!-- q: open id="2f00db9c" -->
   An assistant calls `/mcp` with no token. What is answered, and how does it find out where to log in?

   <details><summary>Answer</summary>

   401, with `WWW-Authenticate: Bearer resource_metadata="..."`. The client fetches that metadata, which names the authorization server, and sends Bayo there to log in and approve.

   </details>

2. <!-- q: mcq id="de2ea170" -->
   Bayo gave a token to a different app that uses the same authorization server. Why cannot that app use it on our MCP server?

   - [x] Its audience is the other app, so the audience check refuses it
   - [ ] The signature is different
   - [ ] Bayo's scopes are wrong
   - [ ] It can, until the token expires

   <details><summary>Answer</summary>

   Its token's audience is the other app. The `audience.contains(resourceUrl)` check refuses it before any user lookup.

   </details>

3. <!-- q: open id="1ca1de70" -->
   Why is the MCP actor's role always `customer`, even for a staff member?

   <details><summary>Answer</summary>

   To keep the blast radius small. An AI that can be confused or tricked should not have kitchen or admin powers at all; there are no staff tools at this door, and `McpActor.customer` cannot construct another role.

   </details>

4. <!-- q: mcq id="a206c6a1" -->
   Bayo approved only `menu:read`. The assistant calls `my_orders`. What happens?

   - [x] A tool error: the `orders:read` scope is missing
   - [ ] It works, because Bayo may read his own orders
   - [ ] It shows every customer's orders
   - [ ] 401 invalid-token

   <details><summary>Answer</summary>

   Scopes limit what the app may do on top of Bayo's own permissions. Both must say yes; here the scope says no, as a recoverable tool error.

   </details>

5. <!-- q: open id="7448b060" -->
   Why must the MCP server never pass Bayo's MCP token on to other services it calls?

   <details><summary>Answer</summary>

   The token's audience is our MCP server; it is for this door only. Passing it on lets any receiving service act as Bayo. Our server calls other services with its own credentials.

   </details>

6. <!-- q: open id="98b041bc" -->
   The metadata controller moves the pin 58 → 59 while `POST /mcp` did not move it at all. Why the difference?

   <details><summary>Answer</summary>

   The metadata route is our own `@RestController` handler, which springdoc describes as a public operation (+1 public: 15 → 16). `/mcp` is framework-held engine JSON-RPC with no springdoc operation, counted in the audit inventory (60 → 61 with the metadata handler) but not in the pin.

   </details>

## Check your understanding: worked problems
<!-- bite: a5bb993c-edc8-4d3f-badc-a0a1d2f15571 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="e08b82a8" answer="59" -->
   The pin was 58 when the MCP starter landed. The metadata controller adds one public operation and nothing else adds any. What does the contract test assert now?

   <details><summary>Answer</summary>

   **59** = 16 public + 10 login + 33 permission. The inventory reads 61 because it also lists the two framework-held handlers, `POST /graphql` and `POST /mcp`.

   </details>

2. <!-- q: exact id="a0c2f525" answer="5" -->
   Worked example 2 lists seven walk rows. How many of them arrive at the HTTP layer as a 401?

   <details><summary>Answer</summary>

   **5** — no token, wrong audience, expired, wrong-issuer signature, and unlinked subject. All five are the same indistinguishable 401, so probing cannot tell them apart. The sixth refusal (missing scope) arrives as a 200 tool error, and the seventh row succeeds.

   </details>

3. <!-- q: exact id="79765d19" answer="33" -->
   `Action` still has eleven constants and no MCP scope became an action. What do the policy cells read?

   <details><summary>Answer</summary>

   3 roles × 11 actions = **33**, unchanged. Scopes live on the actor beside the role; they were never policy rows.

   </details>

4. <!-- q: mcq id="23e8d144" -->
   A staff member connects an assistant with `orders:read` approved and calls `my_orders`. Whose orders come back?

   - [x] The staff member's own, as a customer — the actor is always CUSTOMER and the list scopes to that id
   - [ ] Every customer's orders, because staff list all
   - [ ] None — staff tokens are refused outright
   - [ ] The kitchen's open orders

   <details><summary>Answer</summary>

   `McpActor.customer` discards the stored role and builds a CUSTOMER `AuthUser`; `listOldestFirst` then scopes by that customer id in SQL. Staff powers do not cross this door.

   </details>

## Practice
<!-- bite: 1f214326-388b-40b8-b096-17244660eeec -->

1. Add V020, the `User` component, the repository verbs, the decoder bean, the filter, the metadata controller and `my_orders` with its scope check.
2. Set up a local authorization server (Keycloak in Docker works) with a test user linked by subject, connect the MCP Inspector to `/mcp`, and go through the whole login flow.
3. Run the Step 4 filter tests with the fake decoder before the Inspector walk.

**Done when** a tokenless call is sent to log in with the metadata pointer, a wrong-audience token is refused, an assistant with only `menu:read` cannot see orders, a staff-linked token sees only its own orders, and the contract test reads 59.

## Tradeoffs and limits
<!-- bite: 47c1fdaf-daec-47d0-a8a5-542693fae1ad -->

- **A library, not a framework.** Taking the decoder without Security's filter chain keeps one security story in the codebase, at the cost of owning the issuer and audience checks by hand — checks the chain would have made configurable but not free.
- **The request is the actor's home.** `RequestContextHolder` works because calls run on the request thread of a servlet app. A future move to a reactive stack would need the transport-context shape instead; the `McpContext` door confines that change to one class.
- **Linking is outside the door.** The filter reads links; creating them belongs to identity setup with the provider. A user with a valid token and no link is refused — safe, and a support burden to staff honestly rather than auto-link by email.

## Before moving on
<!-- bite: 5befa92e-d7b7-4dff-b7c8-4b5a554a0194 -->

An assistant now acts only as the person who connected it, always as a customer, and only with the scopes that person approved.

But Bayo's assistant can be wrong about what Bayo wants. “Maybe two plates for me and Ada?” is a question, not an order, and so far nothing stops an AI placing it. Identity says whose money it would be. It says nothing about whether the spending was really asked for.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/061-mcp-in-production-2|MCP in Production 2]]. Quotes, confirmation through elicitation, and payment kept with the person: no spending on a guess.

## Related
<!-- bite: 5ba29d06-d325-4444-a71d-cc4bf19728ca -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2]]: JWTs, now verified against an authorization server's keys instead of a shared secret
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/059-mcp-server-2|Previous: Building an MCP Server 2]]

## About this lesson
<!-- bite: d42cdd44-3a78-47c3-81e2-274c6f35b3a8 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1: Logging In as the Person]]. Written from that lesson in Spring idiom (a hand-written `@Order(6)` filter argued aloud against Spring Security's resource-server chain — the subject's Security 1 refusal of that starter carried through, taking only the decoder library; `NimbusJwtDecoder` from a JWKS bean with manual issuer and audience checks, the audience named by the resource URL; the filter replacing `AuthenticateFilter`'s `currentUser` stash and removing its failure attribute so the existing gate passes, scoped to `POST /mcp` alone; an always-customer `McpActor` beside the existing `AuthUser`; the per-request actor read through `RequestContextHolder` rather than stored on the singleton tool beans, with the transport-context shape named for the live check; scopes checked per tool on top of Authorization 2's service scoping), against the post-MCP-Server-2 state (pin 58 → 59 = 16 public + 10 login + 33 permission — the metadata controller counted as a real public operation where the sibling hid its route, divergence pinned; inventory 60 → 61; cells stay 33; migration V020 derived aloud as 18 + 1 with the partial-unique external_subject link), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring/Spring Security stubs with the local Java 21, and the token walk (six refusals, five as one 401 shape), the scope table and the pin arithmetic were modelled in the batch diagram script (`scripts/diagrams/spring_batch10.py`, asserted before drawing); the V020 SQL was run verbatim on a labelled scratch `postgres:16-alpine` — but no Maven resolution, no JWKS fetch, no Keycloak login, no filter dispatch and no Inspector flow was observed, there being no Spring jars locally and no network installs; decoder bean wiring, Boot-managed oauth2-jose version, `shouldNotFilter` scoping, stash replacement against the real gate, and `Jwt` claim accessors head this batch's live-check list (LIVE 169). Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 60, part 1 of 3 on MCP in production, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers OAuth for MCP with the MCP server as a resource server, protected resource metadata, token checking, an always-customer actor, scopes over the same permissions, and the V020 identity link.
