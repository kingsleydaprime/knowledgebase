---
id: cbdd95f0-c3f6-40dd-8dc2-17646de855bc
---

# Authentication 3: The Current User and the Routes

**The current user is the logged-in customer or staff member that the framework reads from the access token on each request, so every handler that needs a login can take them as a parameter and know who is calling.**

## Before you start
<!-- bite: 4f8ba81f-7895-4add-a961-c7a314dcd814 -->

You should have `AccessTokens`, the two repositories and `AuthService` from [[backend/frameworks/aspnet-core/04-who-can-do-what/028-authentication-2|028 — Authentication 2]], with $49$ files, migrations $001$–$008$ and the pin at $32$.

After this lesson you will be able to:

1. Wire ASP.NET's JWT bearer handler to `AccessTokens.Rules`, with refusals in our problem shape.
2. Take the current user as a typed handler parameter, and require a login on the routes that need one.
3. Add the auth routes, move the pin from $32$ to $37$ in the open, and attack your own login to check it holds.

## What the current user is
<!-- bite: ea5ea11c-644a-404c-af36-32e13996d256 -->

The service can make tokens, but which station reads the `Authorization` header, and how does a handler find out who is calling? ASP.NET splits the job in two. **Authentication** middleware reads the token on every request and fills `HttpContext.User`. **Authorization** middleware then asks, for each endpoint, "does this one need a login?", and refuses if there is none.

This is part $3$ of $3$. We wire both, give handlers a typed `AuthUser`, add the routes, and try every attack from parts $1$ and $2$ with `curl`.

## Where we stopped
<!-- bite: e4245628-e4d4-42e7-8824-ff723c04f0e1 -->

Part $2$ built sign-up, login, refresh with rotation, and logout. Nothing reads the `Authorization` header yet, no route calls the service, and placing an order still needs the staff key.

## Terms used in this lesson
<!-- bite: 226c5c13-444d-4ffc-ac73-07d5672cdd81 -->

1. **Bearer handler**: This is ASP.NET's piece that reads `Authorization: Bearer <token>`, checks the token against our rules, and fills `HttpContext.User`.
2. **Challenge**: This is ASP.NET's word for answering "you need to log in". By default it sends an empty `401`.
3. **`WWW-Authenticate`**: This is the header a `401` should carry, telling the client how to log in. Ours says `Bearer realm="mama-put"`.
4. **Claims principal**: This is ASP.NET's type for "who is calling": a bag of claims such as `sub` and `role`. An anonymous request has an empty one.

## Step 1: wire the bearer handler
<!-- bite: 8a02242c-28a7-4f48-9a12-61d128be8dba -->

`Shared/AuthSetup.cs`:

```csharp
using Microsoft.AspNetCore.Authentication.JwtBearer;
using MamaPutApi.Features.Auth;

namespace MamaPutApi.Shared;

public static class AuthSetup
{
    public static IServiceCollection AddMamaPutAuth(this IServiceCollection services)
    {
        services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
            .AddJwtBearer(o =>
            {
                o.MapInboundClaims = false;   // keep "sub" and "role" as they are
                o.Events = new JwtBearerEvents { OnChallenge = WriteChallengeAsync };
            });
        services.AddOptions<JwtBearerOptions>(JwtBearerDefaults.AuthenticationScheme)
            .Configure<AccessTokens>((o, tokens) => o.TokenValidationParameters = tokens.Rules);
        services.AddAuthorization();
        return services;
    }
}
```

Two lines need a word:

1. **`MapInboundClaims = false`.** By default the handler renames claims, so `sub` becomes a long URL-shaped type name. Our rules say the name is `sub` and the role is `role`, so we keep them as signed.
2. **`.Configure<AccessTokens>(...)`.** The rules live in `AccessTokens`, which is a service. This hands it to the handler's options, so the signer and the checker read the same rules. There is no second copy to drift.

## Step 1, continued: refusals in our shape
<!-- bite: b7b8aa32-507c-4aea-8f15-51f599dec14f -->

Left alone, the handler's challenge is an empty `401`. Every other refusal in this API is a problem body, so the challenge must be too. First lift the writing half of `AppExceptionHandler.TryHandleAsync` into a static method, so the challenge can share it:

```csharp
public static Task WriteAsync(HttpContext ctx, AppError error, CancellationToken ct = default)
```

It builds the same `ProblemDetails` as before, and gains one line: for a `401` it sets `WWW-Authenticate: Bearer realm="mama-put"`. Then `TryHandleAsync` calls it for app errors, and so does the challenge, back in `AuthSetup`:

```csharp
private static async Task WriteChallengeAsync(JwtBearerChallengeContext context)
{
    context.HandleResponse();   // we write the answer, not the handler
    var error = context.AuthenticateFailure is null
        ? new AppError(AppErrorKind.Unauthenticated, "login-required", "Please log in first.")
        : new AppError(AppErrorKind.Unauthenticated, "invalid-token",
            "Your login has expired or is not valid. Please refresh or log in again.");
    await AppExceptionHandler.WriteAsync(context.HttpContext, error);
}
```

No token gives `login-required`. A token that failed a rule gives `invalid-token`. A wrong login from the service already goes through the handler, so it gets the same header.

## Step 2: the current user as a parameter
<!-- bite: 255ee6aa-143b-4090-8572-165201807b2c -->

Handlers could take `ClaimsPrincipal user` and dig out claims by name. Better to dig once and hand handlers a typed record. `Features/Auth/AuthUser.cs`:

```csharp
using System.Security.Claims;

namespace MamaPutApi.Features.Auth;

public sealed record AuthUser(long Id, Role Role)
{
    public static ValueTask<AuthUser?> BindAsync(HttpContext context)
    {
        var sub = context.User.FindFirstValue("sub");
        var role = context.User.FindFirstValue("role");
        AuthUser? user = long.TryParse(sub, out var id) && role is not null
            ? new AuthUser(id, Roles.Parse(role))
            : null;
        return ValueTask.FromResult(user);
    }
}
```

A minimal API finds the static `BindAsync` by itself, so any handler can say `AuthUser user` and get it. Who is calling now shows in the handler's signature.

The pair always goes together. `.RequireAuthorization()` on an endpoint makes the authorization middleware refuse an anonymous call with our `401` before the handler runs. Then `BindAsync` always finds a user. Forget the gate and an anonymous call reaches binding, which answers `400` "required parameter not provided". That is the wrong answer, and the pitfalls list warns about it.

## Seeing the current user
<!-- bite: 660ae22f-ee52-4bbf-909c-6fabdcc002d1 -->

The path one request takes through the two middleware and the binding.

![The current user in ASP.NET: UseAuthentication runs the bearer handler on every request and fills HttpContext.User, or leaves it empty with no token or a bad one; UseAuthorization lets anonymous calls through to open routes but challenges them on routes with RequireAuthorization, answering 401 login-required or 401 invalid-token with WWW-Authenticate; on a gated route BindAsync turns the sub and role claims into AuthUser for the handler.](../../../images/aspnet6-current-user.svg)

## Step 3: the pipeline, and the guard
<!-- bite: 115d30e4-7623-46ba-9574-9aa241058bd7 -->

Both middleware go after routing, because authorization needs to know which endpoint was chosen. In `Program.cs`:

```csharp
builder.Services.AddMamaPutAuth();
// ...
app.UseExceptionHandler();   // outermost, as before
app.Use(/* the logger */);
app.UseApiVersionHeader();
app.UseRouting();
app.UseAuthentication();     // NEW: fill HttpContext.User
app.UseAuthorization();      // NEW: refuse where a login is required
app.Use(/* the staff guard */);
```

Placing an order is now a customer's act, not kitchen work, so the guard lets exactly that one write through:

```csharp
var placingOrder = HttpMethods.IsPost(context.Request.Method)
    && context.Request.Path.Equals("/orders");
var isWrite = context.Request.Method != "GET" && !placingOrder
    && guarded.Any(prefix => context.Request.Path.StartsWithSegments(prefix));
```

The kitchen's order writes, marking ready and changing quantity, still need the staff key. Authorization 1 replaces the key with roles.

**One difference from Express, stated.** Express's middleware refused a bad token on *any* route. ASP.NET only challenges where a login is required. A broken token on `GET /menu` is ignored, and the menu answers as it would for anyone. Nothing is exposed by that, because the menu is open anyway.

## Step 4: the auth routes
<!-- bite: 41a524fc-0297-461e-a0b8-fcb3f452d960 -->

`Features/Auth/AuthEndpoints.cs`:

```csharp
public static class AuthEndpoints
{
    public static void MapAuth(RouteGroupBuilder auth)
    {
        auth.MapPost("/signup", async Task<Created<Envelope<TokenPair>>> (AuthService svc, SignupInput input) =>
        {
            InputValidator.Validate(input);
            var pair = await svc.SignupAsync(input);
            return TypedResults.Created("/auth/me", new Envelope<TokenPair>(pair));
        }).WithName("Signup").ProducesProblem(400).ProducesProblem(409);

        auth.MapPost("/login", async Task<Ok<Envelope<TokenPair>>> (AuthService svc, LoginInput input) =>
        {
            InputValidator.Validate(input);
            return TypedResults.Ok(new Envelope<TokenPair>(await svc.LoginAsync(input)));
        }).WithName("Login").ProducesProblem(400).ProducesProblem(401);

        auth.MapPost("/refresh", async Task<Ok<Envelope<TokenPair>>> (AuthService svc, RefreshInput input) =>
        {
            InputValidator.Validate(input);
            return TypedResults.Ok(new Envelope<TokenPair>(await svc.RefreshAsync(input.RefreshToken)));
        }).WithName("Refresh").ProducesProblem(400).ProducesProblem(401);

        auth.MapPost("/logout", async Task<NoContent> (AuthService svc, RefreshInput input) =>
        {
            InputValidator.Validate(input);
            await svc.LogoutAsync(input.RefreshToken);
            return TypedResults.NoContent();
        }).WithName("Logout").ProducesProblem(400);
```

## Step 4, continued: /auth/me and orders with an owner
<!-- bite: 7f8eb35b-7fc7-4a97-9b96-35d7052242ee -->

The fifth route, and the end of the class:

```csharp
        auth.MapGet("/me", async Task<Ok<Envelope<MeView>>> (UsersRepository users, AuthUser me) =>
        {
            var user = await users.FindByIdAsync(me.Id) ?? throw AppError.NotFound("User", me.Id);
            return TypedResults.Ok(new Envelope<MeView>(
                new MeView(user.Id, user.Email, user.Name, user.Role.Wire())));
        }).WithName("Me").RequireAuthorization().ProducesProblem(401);
    }
}

public sealed record MeView(long Id, string Email, string Name, string Role);
```

`MeView` never carries `PasswordHash`. Mount the group in `Program.cs` with no group name, so it appears in both documents like `/orders`:

```csharp
AuthEndpoints.MapAuth(app.MapGroup("/auth"));
```

Orders now belong to whoever places them. The `POST /orders` handler gains the gate and the user:

```csharp
orders.MapPost("/", async (OrdersService svc, NewOrder input, AuthUser customer) =>
{
    // ... validation as before
    var order = await svc.PlaceAsync(customer.Id, input);
    // ... 201 with Location as before
}).RequireAuthorization();
```

`PlaceAsync` gains a `customerId` parameter, the repository's `INSERT` writes `customer_id`, and `Order` gains `long? CustomerId`, empty for orders older than this arc.

## Step 5: move the pin, in the open
<!-- bite: 0e38dd8c-8b09-4a5a-b8d3-6079cd5404d9 -->

Auth adds five operations. Count them and classify them the way lesson $003$ does:

| Operation | Method | Read or write | Status |
|---|---|---|---|
| `/auth/signup` | POST | write | $201$ |
| `/auth/login` | POST | write | $200$ |
| `/auth/refresh` | POST | write | $200$ |
| `/auth/logout` | POST | write | $204$ |
| `/auth/me` | GET | read | $200$ |

So $1$ read and $4$ writes. Before: $32$ operations, $14$ reads and $18$ writes, statuses $200 \times 25$, $201 \times 4$, $204 \times 3$. After: $37$ operations, $15$ reads and $22$ writes, statuses $200 \times 28$, $201 \times 5$, $204 \times 4$.

The documents move too. `/auth` has no group name, so its $5$ join the shared operations in both. `ContractTests.Documents_add_up_to_the_pin` changes in the same commit: v1 from $(24, 16)$ to $(29, 16)$, v2 from $(16, 0)$ to $(21, 0)$. Rebuild, and commit the regenerated `openapi/` files with the code, or the drift check from API Docs 2 fails.

## Worked example 1: the new pin
<!-- bite: 895fcec6-1b0b-4bb5-b92b-7b0d3178f5f6 -->

**Formula.** $\text{pin} = \text{reads} + \text{writes}$, and the status counts must add to the same number.

**Knowns.** Reads $14 + 1$, writes $18 + 4$, statuses $200$: $25 + 3$, $201$: $4 + 1$, $204$: $3 + 1$. **Unknown:** pin $= ?$

$$\begin{aligned}
\text{pin} &= (14 + 1) + (18 + 4) = 15 + 22 = \mathbf{37} \\
\text{check} &= 28 + 5 + 4 = \mathbf{37}
\end{aligned}$$

Two counts, one number. If they disagree, a route was miscounted.

## Worked example 2: the two documents again
<!-- bite: 4b6619ca-9410-49c1-80c7-8f0d62cef073 -->

**Formula.** As in API Docs 2, $\text{distinct} = |\text{v1}| + |\text{v2}| - |\text{shared}|$.

**Knowns.** Shared was $8$, and gains $5$: $13$. v1 was $24$: $29$. v2 was $16$: $21$. **Unknown:** distinct $= ?$

$$\begin{aligned}
\text{distinct} &= 29 + 21 - 13 \\
&= 50 - 13 = \mathbf{37}
\end{aligned}$$

The pin again, reached a second way. v1's deprecated count stays $16$: the auth routes carry no `v1` group.

![The pin across authentication: 027 and 028 hold it at 32 while tables and services arrive; 029 adds 5 auth operations, 1 read and 4 writes, making 37; the documents grow to v1 29 with 16 deprecated and v2 21, sharing 13, and 29 plus 21 minus 13 is 37.](../../../images/aspnet6-pin-counts.svg)

## Trying it
<!-- bite: 8c1702df-46ca-44b9-b7d9-a2df05eafc0c -->

```bash
dotnet run -- --migrate && dotnet run

curl -s -X POST http://localhost:5000/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
# {"data":{"accessToken":"eyJhbGciOi...","refreshToken":"q3Zt...","expiresIn":900}}

TOKEN=eyJhbGciOi...     # paste your access token
curl -s http://localhost:5000/auth/me -H "Authorization: Bearer $TOKEN"
# {"data":{"id":1,"email":"ada@example.com","name":"Ada","role":"customer"}}

curl -si -X POST http://localhost:5000/orders -H "Content-Type: application/json" \
  -d '{"dishId":1,"quantity":2}' | head -5
# 401, WWW-Authenticate: Bearer realm="mama-put", code login-required
```

Use the port your app prints. Then attack it, predicting each answer first:

1. Change one character in the middle of `$TOKEN` and call `/auth/me`. Expect `401 invalid-token`.
2. Log in with a wrong password, then with an email that does not exist. Expect the same `401 wrong-email-or-password` both times.
3. Refresh with your refresh token. It works and gives a new pair. Refresh again with the **old** one. Expect `401 refresh-token-reused`, and now the *new* refresh token is dead too.
4. Sign up again as `ADA@example.com`. Expect `409 email-taken`.

## The C# in this lesson
<!-- bite: 53a6702a-5c41-4673-9d7b-60637708b100 -->

1. **`AddJwtBearer(o => ...)`**: Registers the bearer handler under the default scheme name. `o.Events` lets us replace single steps, like the challenge.
2. **`AddOptions<JwtBearerOptions>(name).Configure<AccessTokens>(...)`**: Configures named options using another service, here our token rules.
3. **`context.HandleResponse()`**: Tells the handler "I have answered". Without it the handler also writes its empty `401`.
4. **`static ValueTask<AuthUser?> BindAsync(HttpContext)`**: A method minimal APIs look for by name. Any type that has one can be a handler parameter.
5. **`.RequireAuthorization()`**: Marks an endpoint as needing a logged-in user. Authorization middleware enforces it before the handler runs.
6. **`HttpMethods.IsPost(...)`**: A ready-made, case-safe method check.

## Your project so far
<!-- bite: aa5585d8-2a3b-42cb-ad84-6ad5e7122901 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── Program.cs                ← AddMamaPutAuth, UseAuthentication/UseAuthorization after UseRouting,
    │                                guard lets POST /orders through, /auth mounted
    ├── openapi/                  ← regenerated: v1 29 (16 deprecated), v2 21
    ├── Features/
    │   ├── Auth/
    │   │   ├── AuthUser.cs       ← NEW: AuthUser with BindAsync
    │   │   └── AuthEndpoints.cs  ← NEW: signup, login, refresh, logout, me; MeView
    │   └── Orders/               ← Order.CustomerId, PlaceAsync(customerId, ...), POST gated
    ├── Shared/
    │   ├── AuthSetup.cs          ← NEW: bearer handler, rules from AccessTokens, our challenge
    │   └── AppExceptionHandler.cs← WriteAsync lifted out; WWW-Authenticate on every 401
    └── MamaPutApi.Tests/
        └── ContractTests.cs      ← (29, 16) and (21, 0)
```

Files $49 + 3 = 52$, migrations still $8$, pin $32 \to 37$.

## Common pitfalls
<!-- bite: 50dc569f-f9a0-4043-a087-0b119d86cb49 -->

1. **`AuthUser` without `.RequireAuthorization()`.** An anonymous call gets `400` from binding instead of `401`.
2. **`UseAuthorization` before `UseRouting`.** Authorization cannot see which endpoint was chosen, so the gate never fires.
3. **Leaving `MapInboundClaims` on.** `FindFirstValue("sub")` finds nothing, because the claim was renamed.
4. **Forgetting `HandleResponse()`.** Our problem body and the handler's empty answer collide.
5. **Sending `PasswordHash` out.** Present users through `MeView`, never the `User` record.
6. **Moving routes without moving the pin.** The contract test and the drift check fail. That is them working.

## Check your understanding
<!-- bite: 25501934-0fa1-4894-b149-ff354fa3cffd -->

Try each one before you open the answer.

1. <!-- q: mcq id="c3d4a59a" -->
   A request to `POST /orders` has no `Authorization` header. Which station answers, and with what?

   - [x] Authorization middleware challenges, and our challenge writes `401 login-required` with `WWW-Authenticate`
   - [ ] The handler runs and `BindAsync` answers `400`
   - [ ] The staff guard answers `401` asking for the key
   - [ ] The bearer handler answers an empty `401` on every route

   <details><summary>Answer</summary>

   The endpoint has `.RequireAuthorization()`, so authorization refuses before the handler. The guard lets `POST /orders` through now, and our `OnChallenge` writes the problem body.

   </details>

2. <!-- q: open id="d4e5b6ab" -->
   Why does `AuthSetup` take the validation rules from `AccessTokens` instead of writing them again?

   <details><summary>Answer</summary>

   So the signer and the checker share one copy of the rules: issuer, audience, key, algorithm and skew. Two copies can drift, and then tokens we sign are refused, or tokens we should refuse are accepted.

   </details>

3. <!-- q: open id="e5f6c7bc" -->
   A broken token is sent to `GET /menu`. Express answered `401 invalid-token`. What does this ASP.NET app do, and is anything exposed?

   <details><summary>Answer</summary>

   It ignores the failed token and answers the menu as for anyone, because ASP.NET only challenges where a login is required. Nothing is exposed: the menu is open to anonymous callers anyway.

   </details>

4. <!-- q: gap id="f607d8cd" answers="MapInboundClaims" -->
   The bearer option that stops ASP.NET renaming `sub` and `role` into long claim type names is ___, set to `false`.

   <details><summary>Answer</summary>

   `MapInboundClaims`. With it off, `FindFirstValue("sub")` finds the user's id.

   </details>

## Check your understanding: worked problems
<!-- bite: f955ae21-eefa-4e06-89c4-503d35c2c605 -->

1. <!-- q: exact id="0718e9de" answer="37" -->
   An API has $14$ read and $18$ write operations. A lesson adds `GET /auth/me` and four `POST` auth routes. How many operations does it have now?

   <details><summary>Answer</summary>

   $(14 + 1) + (18 + 4) = 15 + 22 = 37$.

   </details>

2. <!-- q: exact id="1829faef" answer="39" -->
   An app has two documents. v1 lists $20$ operations and v2 lists $18$. Operations with no group name, $4$ of them, appear in both. Then $5$ new operations with no group name are added. How many distinct operations does the app have now?

   <details><summary>Answer</summary>

   v1 becomes $25$, v2 becomes $23$, and shared becomes $9$, so distinct $= 25 + 23 - 9 = 39$. Check it the other way: before, $20 + 18 - 4 = 34$, and $34 + 5 = 39$.

   </details>

3. <!-- q: exact id="293a0b10" answer="5" -->
   Statuses before: $200 \times 25$, $201 \times 4$, $204 \times 3$. After adding signup ($201$), login ($200$), refresh ($200$), logout ($204$) and me ($200$), how many operations answer $201$?

   <details><summary>Answer</summary>

   $4 + 1 = 5$. Only signup creates something.

   </details>

## Practice
<!-- bite: 40c3a84d-0bd4-48e3-ada1-592ba279f09b -->

Write a route audit test, in the spirit of the contract test:

1. Build the app in a test with `WebApplicationFactory<Program>`, read `EndpointDataSource` from its services, and list every route endpoint with its HTTP method.
2. Read each endpoint's metadata for `IAuthorizeData`. Assert exactly two operations require a login: `GET /auth/me` and `POST /orders`.
3. Assert every endpoint whose handler takes an `AuthUser` parameter also requires authorization.

**Done when** the test passes, and removing `.RequireAuthorization()` from `/auth/me` fails it with the route's name in the message.

## Before moving on
<!-- bite: 1c7301eb-4b6b-4ca5-879b-718a21dae628 -->

Mama Put now knows who is calling. Customers sign up and log in, tokens are checked by ASP.NET's own handler against one set of rules, refusals speak our problem shape, and every new order belongs to a customer. The pin is $37$, derived two ways.

But knowing who is calling is not the same as deciding what they may do. Any logged-in customer could still change the menu if they had the staff key, and nothing stops Ada reading Bola's order.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/030-authorization-1|030 — Authorization 1: One Policy, Checked at the Door]]. Roles and policies, and replacing the staff key for good.

## Related
<!-- bite: 5f5db658-53d3-4907-94b5-6ec05016a2c0 -->

- [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|Authentication 3 in Express]]: `req.user` with declaration merging and the same attacks
- [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3 in Spring Boot]]: a filter, a gate interceptor and a startup route audit
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/026-api-docs-2|026 — API Docs 2]]: the contract test and drift check this lesson moves

## About this lesson
<!-- bite: 903b7a32-8dfd-4a77-9b54-85c4f146fb12 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the bearer handler wiring, `MapInboundClaims`, the options hand-off from `AccessTokens`, the `OnChallenge` body and `AuthenticateFailure` split, `BindAsync` binding and its `400` when ungated, the middleware order, the guard exemption, and every `curl` answer are what they should do, modelled in `scripts/diagrams/aspnet_batch6.py` (pin $32 + 5 = 37$, $15$ reads $+ 22$ writes, $200 \times 28$, $201 \times 5$, $204 \times 4$; documents $29 + 21 - 13 = 37$; files $49 + 3 = 52$), asserted there before drawing, not observed. LIVE entry $174$ queues them.
- **Level:** Intermediate. Lesson $029$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $3$ of $3$ on authentication — the bearer handler, the typed current user, the auth routes, orders with an owner, the pin moving to $37$, and attacking your own login.
- **Sources:** this stub's topic list (the current user on every request, the routes that need one, attacking your own login), the Express and Spring Boot Authentication 3 lessons read for this batch, and lessons $003$, $005$, $011$ and $024$–$026$ here for the pin, the guard, the problem writer, the pipeline order and the contract test. Divergences stated in the open: the framework's handler and authorization middleware where Spring Boot wrote its own filter, `BindAsync` for the typed user, and bad tokens ignored on open routes where Express refused them.
