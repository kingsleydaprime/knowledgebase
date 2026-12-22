---
id: 28e34f34-e680-4a07-95e0-fe8157be056b
---

# Authorization 1: One Policy, Checked at the Door

**Authorization is deciding what a known caller may do: the rules live in one policy, and each route names the permission it needs, so the framework refuses a caller without it before the handler runs.**

## Before you start
<!-- bite: 4b16c120-54ae-40a4-9e98-96ce2c800e05 -->

You should have the bearer handler, the typed `AuthUser` and the auth routes from [[backend/frameworks/aspnet-core/04-who-can-do-what/029-authentication-3|029 — Authentication 3]], with $52$ files, migrations $001$–$008$ and the pin at $37$.

After this lesson you will be able to:

1. Write Mama Put's rules as one table, then as one C# switch the compiler refuses to leave half-written.
2. Turn every permission into a named ASP.NET policy, and gate routes with `.RequirePermission(...)`.
3. Delete the staff key, and prove with a route audit test that every route is gated or open on purpose.

## What authorization is
<!-- bite: 869739e4-4d78-458a-98fa-ff42a45c6912 -->

We know who is calling now. But knowing it is Ada does not say what Ada may do. So where do the rules about who may do what live, and how does a route check them? Authentication asked "who are you?". Authorization asks "are *you* allowed to do *this*?". In a shared document it is the difference between "you are logged in to Google" and "you can view this doc but not edit it".

This is part $1$ of $2$. Here we write the policy and check it at the door of each route. Part $2$ checks the particular order inside the service, and picks the right refusal.

## Where we stopped
<!-- bite: 62601473-c0c6-4efe-93e2-cf583c437ffe -->

Authentication 3 left three holes:

1. **The staff key still guards the kitchen.** Anyone who learns `jollof123` can delete the whole menu, and nobody knows who did it.
2. **Order reads were never guarded.** The key only ever checked writes, so since lesson $014$ anyone could call `GET /orders/7`, logged in or not.
3. **Every staff member can do everything.** The cook who started yesterday could, once we add it, make himself an admin.

Reading other people's things by changing the id in the address has a name: **broken object level authorization**. It is the number one risk on OWASP's (Open Web Application Security Project's) list of API security risks. This lesson closes the door. Part $2$ opens it again, carefully, for each customer's own orders.

## Think of it like this
<!-- bite: dc346c8d-ce6b-4084-8194-34a57e0871be -->

Everyone who comes into Mama Put wears a wristband now. But wristbands have colours:

1. **Green** for customers. Order food, and ask about **your own** order.
2. **Blue** for kitchen staff. See every order, mark them ready, change the menu.
3. **Gold** for Mama herself. Everything, including giving out blue wristbands.

The helper at the kitchen door does not just check that you have *a* wristband. She checks its colour against a list on the wall. One list, written once, read by every helper.

**Where the picture stops working.** A busy helper might forget to look at the list once. In code we make forgetting hard: the list cannot have a missing line (step 1), and a test fails if any door has no helper (step 4).

## Terms used in this lesson
<!-- bite: 644e73d9-8395-41dc-8037-168a527c3483 -->

1. **Role**: This is a named group of permissions, like `customer`, `staff` or `admin`. Each user has one, from Authentication 1.
2. **Permission**: This is one thing someone may do, written like `menu:write` or `order:read`.
3. **Policy**: In general, this is the written-down set of rules. In ASP.NET it is also a named object the authorization middleware checks, like `"menu:write"`.
4. **Default deny**: This is the rule that anything not allowed on purpose is refused.
5. **403 Forbidden**: This is the answer for "I know who you are, and you may not do this". `401` was "I don't know who you are".

## Step 1: write the policy down, in one place
<!-- bite: 661dc444-21de-4eae-b455-7c3664d9ac55 -->

Before code, write the table. This is the talk to have with Mama, not with the compiler:

| Permission | customer | staff | admin |
|---|---|---|---|
| `menu:write` (add, change, restock, remove dishes) | no | yes | yes |
| `order:place` | yes | yes | yes |
| `order:read` one order | **own only** | yes | yes |
| `order:change` quantity | **own only** | yes | yes |
| `order:list-all` (every order, the summary) | no | yes | yes |
| `order:update-status` | no | yes | yes |
| `user:change-role` | no | no | yes |

Reading the menu is not in the table: it stays open to everyone, logged in or not. `Features/Auth/Permission.cs` turns the rows into a type:

```csharp
namespace MamaPutApi.Features.Auth;

public enum Permission
{
    MenuWrite, OrderPlace, OrderRead, OrderChange,
    OrderListAll, OrderUpdateStatus, UserChangeRole,
}

public static class Permissions
{
    public static string Wire(this Permission permission) => permission switch
    {
        Permission.MenuWrite => "menu:write",
        Permission.OrderPlace => "order:place",
        Permission.OrderRead => "order:read",
        Permission.OrderChange => "order:change",
        Permission.OrderListAll => "order:list-all",
        Permission.OrderUpdateStatus => "order:update-status",
        Permission.UserChangeRole => "user:change-role",
    };
}
```

We call it `Permission`, not `Action`, because .NET already has a famous `System.Action`. Two types with one name in one file is a bug waiting for a tired day.

## Step 1, continued: the rules as one switch
<!-- bite: 88e1c316-1dfd-408e-bd26-b09637e31283 -->

`Features/Auth/Policy.cs` is the table's columns, line for line:

```csharp
namespace MamaPutApi.Features.Auth;

public static class Policy
{
    public static bool Can(AuthUser actor, Permission permission, long? ownerId = null) =>
        permission switch
        {
            Permission.MenuWrite or Permission.OrderListAll or Permission.OrderUpdateStatus
                => IsStaff(actor),
            Permission.OrderPlace => true,
            Permission.OrderRead or Permission.OrderChange
                => IsStaff(actor) || Owns(actor, ownerId),
            Permission.UserChangeRole => actor.Role == Role.Admin,
        };

    private static bool IsStaff(AuthUser actor) => actor.Role is Role.Staff or Role.Admin;

    private static bool Owns(AuthUser actor, long? ownerId) => ownerId is long id && id == actor.Id;
}
```

Three things make it good:

1. **It is the table.** Mama could read it and check it against what she said. When she changes her mind, one line changes.
2. **`Owns` is careful about empty owners.** Orders older than Authentication 3 have no `CustomerId`. If the owner is empty, `Owns` says no, out loud. A rule about money should never rest on "that can't happen".
3. **With no owner, the owner rules mean "staff only".** `Can(ada, Permission.OrderRead)` with no order is `false`. That is exactly what a door can ask before any order is loaded.

## Step 1, continued: no gaps, by the compiler
<!-- bite: e2647a7f-e42e-49ea-b0ad-11c794144e65 -->

What stops someone adding `Permission.Refund` and forgetting its rule? C# checks a switch expression for missing enum names, but only with a **warning**, `CS8509`. A warning scrolls past. So make that one warning an error, in `MamaPutApi.csproj`:

```xml
<PropertyGroup>
  <WarningsAsErrors>$(WarningsAsErrors);CS8509</WarningsAsErrors>
  <NoWarn>$(NoWarn);CS8524</NoWarn>
</PropertyGroup>
```

Now a missing name stops the build, in `Policy` *and* in `Wire`. The second line silences a different warning, `CS8524`. C# enums are numbers underneath, so `(Permission)99` is a legal value no switch names. For that, the switch throws at run time and the request fails. Failing is a refusal, so the policy stays default deny.

Express got this from TypeScript's `Record<Action, Rule>`. Spring Boot got it from Java's switch rules. ASP.NET gets it from one compiler setting, chosen on purpose.

## Step 2: one named policy per permission
<!-- bite: ec8174b7-c79b-486b-b6f8-b4bf9f5b3b81 -->

The switch decides. ASP.NET's authorization middleware enforces. Connect them in `Shared/AuthSetup.cs`, replacing the bare `services.AddAuthorization();` line:

```csharp
services.AddAuthorization(options =>
{
    foreach (var permission in Enum.GetValues<Permission>())
    {
        options.AddPolicy(permission.Wire(), policy => policy
            .RequireAuthenticatedUser()
            .RequireAssertion(ctx =>
                AuthUser.From(ctx.User) is { } user && Policy.Can(user, permission)));
    }
});
services.AddSingleton<IAuthorizationMiddlewareResultHandler, ProblemAuthorizationResultHandler>();
```

The loop makes a policy for **every** permission there is, so no policy can be missing either. `AuthUser.From` is `BindAsync`'s claim-reading body, lifted out so both can use it:

```csharp
public static AuthUser? From(ClaimsPrincipal principal) =>
    long.TryParse(principal.FindFirstValue("sub"), out var id)
        && principal.FindFirstValue("role") is { } role
        ? new AuthUser(id, Roles.Parse(role))
        : null;

public static ValueTask<AuthUser?> BindAsync(HttpContext context) =>
    ValueTask.FromResult(From(context.User));
```

And a typed way to name a permission on a route, in the same file:

```csharp
public static TBuilder RequirePermission<TBuilder>(this TBuilder builder, Permission permission)
    where TBuilder : IEndpointConventionBuilder =>
    builder.RequireAuthorization(permission.Wire());
```

A route now says `.RequirePermission(Permission.MenuWrite)`. There is no policy name as a string for anyone to mistype.

## Step 2, continued: 403 in our shape
<!-- bite: e2415bbc-14d2-4164-8bd8-7c0b4c99e9d8 -->

No login fails `RequireAuthenticatedUser`, so the middleware **challenges**, and 029's `OnChallenge` already writes `401 login-required`. A logged-in customer fails the assertion, so the middleware **forbids**. Left alone, that is an empty `403`. ASP.NET lets us replace the step that turns a failed check into an answer. `Shared/ProblemAuthorizationResultHandler.cs`:

```csharp
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Authorization.Policy;

namespace MamaPutApi.Shared;

public sealed class ProblemAuthorizationResultHandler : IAuthorizationMiddlewareResultHandler
{
    private readonly AuthorizationMiddlewareResultHandler _default = new();

    public async Task HandleAsync(RequestDelegate next, HttpContext context,
        AuthorizationPolicy policy, PolicyAuthorizationResult result)
    {
        if (result.Forbidden)
        {
            await AppExceptionHandler.WriteAsync(context, new AppError(
                AppErrorKind.Forbidden, "not-allowed", "You don't have permission to do this."));
            return;
        }
        await _default.HandleAsync(next, context, policy, result);
    }
}
```

`AppErrorKind.Forbidden` was declared in Errors 1 beside `Unauthenticated`. This is its first use. Success and the challenge go to the framework's own handler, so the `401` path from 029 is unchanged.

## Seeing the policy
<!-- bite: dcf30a78-74e7-44a0-bd25-2d5080792ee7 -->

One table becomes one switch. The loop turns it into one named policy per permission. Each route names the one it needs.

![One policy, checked at the door: the table agreed with Mama becomes the Permission enum and the Policy.Can switch, which CS8509 as an error keeps complete; a loop registers one named ASP.NET policy per permission; a route with RequirePermission is checked by the authorization middleware, which answers 401 login-required with no user, 403 not-allowed when Can says no, and runs the handler when it says yes.](../../../images/aspnet7-policy.svg)

## Step 3: gate the routes, and retire the key
<!-- bite: 32529c9c-dbce-4062-90bb-9ffb8937ebab -->

In `MapMenuV1` and `MapMenuV2`, each of the five writes gains one line. One shown:

```csharp
menu.MapDelete("/{dishId:int}", async Task<NoContent> (int dishId, MenuService svc) =>
{
    // ... as before
}).RequirePermission(Permission.MenuWrite);   // NEW
```

Five writes on three mounts is $15$ gated routes, and the two methods hold all of them. The orders routes, in `OrdersEndpoints`:

| Route | Gate this lesson |
|---|---|
| `POST /orders` | `OrderPlace` (any logged-in user) |
| `GET /orders`, `GET /orders/summary` | `OrderListAll` |
| `GET /orders/{orderId}` | `OrderRead` |
| `PATCH /orders/{orderId}/status` | `OrderUpdateStatus` |
| `PATCH /orders/{orderId}` | `OrderChange` |

The door has no order loaded, so `OrderRead` and `OrderChange` mean staff only today. For one lesson, customers cannot read even their own orders. That is default deny: shut first, then open carefully. Part $2$ opens it inside the service.

Then **delete the staff guard** from `Program.cs`: the whole `app.Use(...)` block with `X-Staff-Key`, its prefix list and 029's `POST /orders` exception. This is a breaking change for clients, so say it out loud. The code `kitchen-only` no longer exists. A cook with no token gets `401 login-required`. A customer with a token gets `403 not-allowed`. The kitchen screen logs in as a staff user from today.

## Step 4: the route audit
<!-- bite: 7499f9a1-b3f1-49de-a857-f2265213c9be -->

A forgotten `.RequirePermission` is silent: the route just works for everyone. So a test lists every route and demands each one is gated or open **on purpose**. The test project gains the `Microsoft.AspNetCore.Mvc.Testing` package, and `Program.cs` ends with `public partial class Program;` so the test can start the app. `MamaPutApi.Tests/RouteAuditTests.cs`:

```csharp
public class RouteAuditTests(WebApplicationFactory<Program> factory)
    : IClassFixture<WebApplicationFactory<Program>>
{
    private static readonly HashSet<string> Open =
    [
        "GET /", "GET /health", "POST /auth/signup", "POST /auth/login",
        "POST /auth/refresh", "POST /auth/logout",
        .. Reads("/menu"), .. Reads("/v1/menu"), .. Reads("/v2/menu"),
    ];
    private static string[] Reads(string m) => [$"GET {m}", $"GET {m}/specials", $"GET {m}/{{dishId:int}}"];

    private static string Name(RouteEndpoint e) =>
        e.Metadata.GetMetadata<HttpMethodMetadata>()!.HttpMethods.Single()
        + " /" + e.RoutePattern.RawText!.Trim('/');

    [Fact]
    public void Every_route_is_gated_or_open_on_purpose()
    {
        var app = factory.WithWebHostBuilder(b => b.UseSetting("Jwt:Secret", new string('x', 32)));
        var routes = app.Services.GetRequiredService<EndpointDataSource>().Endpoints
            .OfType<RouteEndpoint>()
            .Where(e => !e.RoutePattern.RawText!.StartsWith("/openapi"))   // machinery, not the pin
            .Select(e => (Name: Name(e), Gated: e.Metadata.GetOrderedMetadata<IAuthorizeData>().Any()))
            .ToList();
        foreach (var r in routes) Assert.True(r.Gated != Open.Contains(r.Name), $"{r.Name}: gated={r.Gated}");
        Assert.Equal((37, 22), (routes.Count, routes.Count(r => r.Gated)));
    }
}
```

`Name` trims slashes, so a group's `/menu` plus `/` reads `GET /menu`, and the root reads `GET /`. Remove one `.RequirePermission` and the test names the route. Add a route and forget to classify it, and the counts fail until someone decides.

## Worked example 1: gated and open
<!-- bite: 38c2475b-027c-4ac1-ba48-5bfa4f56f9cc -->

**Formula.** Every operation is gated or open, never both: $\text{pin} = \text{gated} + \text{open}$.

**Knowns.** Menu writes $5$ per mount on $3$ mounts. Orders routes $6$. `GET /auth/me` $1$. Open: menu reads $3$ per mount, the root's $2$, and $4$ auth posts. **Unknowns:** gated $= ?$, open $= ?$

$$\begin{aligned}
\text{gated} &= 5 \times 3 + 6 + 1 = 15 + 7 = \mathbf{22} \\
\text{open} &= 3 \times 3 + 2 + 4 = 9 + 6 = \mathbf{15} \\
\text{pin} &= 22 + 15 = \mathbf{37}
\end{aligned}$$

The pin does not move this lesson. No route is added or removed, only labelled.

## Worked example 2: the table's cells
<!-- bite: 1fa21dab-0929-4cd6-b073-765287a3d9fd -->

**Formula.** $\text{cells} = \text{permissions} \times \text{roles}$, and every cell is yes, own-only or no.

**Knowns.** $7$ permissions, $3$ roles. Own-only cells: customer on `order:read` and `order:change`, so $2$. Yes cells: staff and admin on five permissions, everyone on `order:place`, admin on `user:change-role`. **Unknown:** no cells $= ?$

$$\begin{aligned}
\text{cells} &= 7 \times 3 = 21 \\
\text{yes} &= 2 \times 5 + 3 + 1 = 14 \\
\text{no} &= 21 - 14 - 2 = \mathbf{5}
\end{aligned}$$

Check by listing the no cells: customer on `menu:write`, `order:list-all`, `order:update-status`, `user:change-role`, and staff on `user:change-role`. That is $5$.

![The pin held at 37 through Authorization 1: 22 gated routes, 15 menu writes across three mounts plus 6 orders routes plus auth me, and 15 open routes, 9 menu reads plus the root's 2 plus 4 auth posts; the staff key is gone, and the route audit checks all 37.](../../../images/aspnet7-gated-open.svg)

## Trying it
<!-- bite: fd9fa3c7-13db-408b-9f59-336873d4aa22 -->

Make a staff user by hand once: sign up as `cook@example.com`, then `UPDATE users SET role = 'staff' WHERE email = 'cook@example.com';` in `psql`. Log in as Ada and as the cook, and keep both tokens:

```bash
curl -si -X DELETE http://localhost:5000/v2/menu/3 | head -1
# 401, login-required

curl -si -X DELETE http://localhost:5000/v2/menu/3 -H "Authorization: Bearer $ADA" | head -1
# 403, not-allowed

curl -si -X DELETE http://localhost:5000/v2/menu/3 -H "Authorization: Bearer $COOK" | head -1
# 204

curl -si -X DELETE http://localhost:5000/v2/menu/4 -H "X-Staff-Key: jollof123" | head -1
# 401, login-required: the key means nothing now
```

Use the port your app prints. Then `GET /orders/1` as Ada: `403`, even if order $1$ is hers, until part $2$.

## The C# in this lesson
<!-- bite: 2ceba3fd-d26f-4d7f-bbfb-753a0bab432b -->

1. **`permission switch { A or B => ..., }`**: A switch expression. `or` joins several values into one arm.
2. **`<WarningsAsErrors>CS8509</WarningsAsErrors>`**: Turns one named warning into a build error, here "this switch misses an enum name".
3. **`Enum.GetValues<Permission>()`**: Every name an enum has, so a loop can cover them all.
4. **`policy.RequireAssertion(ctx => ...)`**: A policy rule written as a function of the caller's claims.
5. **`IAuthorizationMiddlewareResultHandler`**: The step that turns a failed authorization into an answer. We replace it to write our `403`.
6. **`where TBuilder : IEndpointConventionBuilder`**: Lets one extension method work on a single route or a whole group.

## Your project so far
<!-- bite: 8bb906b1-703f-4a7f-af86-4ea3660104cc -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── MamaPutApi.csproj         ← CS8509 is an error, CS8524 silenced
    ├── Program.cs                ← staff guard deleted; ends with `public partial class Program;`
    ├── Features/
    │   ├── Auth/
    │   │   ├── Permission.cs     ← NEW: the seven permissions and their wire names
    │   │   ├── Policy.cs         ← NEW: Can(actor, permission, ownerId)
    │   │   └── AuthUser.cs       ← From(ClaimsPrincipal) lifted out of BindAsync
    │   ├── Menu/                 ← the 5 writes on each mount: RequirePermission(MenuWrite)
    │   └── Orders/               ← all 6 routes gated, as the table in step 3
    ├── Shared/
    │   ├── AuthSetup.cs          ← one named policy per permission; RequirePermission
    │   └── ProblemAuthorizationResultHandler.cs ← NEW: 403 not-allowed in our shape
    └── MamaPutApi.Tests/
        └── RouteAuditTests.cs    ← NEW (test project, not counted): 37 routes, 22 gated
```

Files $52 + 3 = 55$, migrations still $8$, pin still $37$.

## Common pitfalls
<!-- bite: acac0eb9-eb9e-472a-9ddc-5dc5fb7b245a -->

1. **Leaving `CS8509` a warning.** The new permission compiles with no rule and throws on its first request.
2. **A `_ => false` arm "to be safe".** It silences the gap check for good. Every new permission is quietly refused, and nobody is told why.
3. **Typing policy names as strings on routes.** `"menu:wrtie"` is a policy that does not exist, and ASP.NET throws on that request. Use `RequirePermission`.
4. **Gating only the writes.** The staff key did that, and order reads sat open for fourteen lessons.
5. **Forgetting the result handler.** A forbidden call answers an empty `403`, the only refusal not in our problem shape.
6. **Keeping the staff key "for the kitchen screen".** Two ways in means two things to secure, and one of them knows nobody's name.

## Check your understanding
<!-- bite: f701f3c8-7872-4490-9e73-06c954567d5e -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a21c4e0" -->
   Ada, a logged-in customer, sends `DELETE /v2/menu/3`. What answers?

   - [x] The authorization middleware forbids, and our result handler writes `403 not-allowed`
   - [ ] The challenge writes `401 login-required`
   - [ ] The handler runs and the service refuses
   - [ ] The staff guard answers `401 kitchen-only`

   <details><summary>Answer</summary>

   She is authenticated, so `RequireAuthenticatedUser` passes. The assertion asks `Policy.Can(ada, MenuWrite)`, which is false, so the middleware forbids before the handler. The staff guard is gone.

   </details>

2. <!-- q: open id="8b32d5f1" -->
   Why does `Policy.Can(ada, Permission.OrderRead)` with no owner answer `false`, even for Ada's own order?

   <details><summary>Answer</summary>

   With no owner passed, `Owns` sees an empty `ownerId` and says no, so only staff pass. At the door no order is loaded yet, so "staff only" is the safe answer. Part $2$ asks again inside the service, with the loaded order's owner.

   </details>

3. <!-- q: open id="9c43e602" -->
   What does turning `CS8509` into an error buy that a `_ => false` arm would take away?

   <details><summary>Answer</summary>

   A new permission with no rule stops the build, so someone must decide its rule. A `_ => false` arm would compile happily and refuse the new permission everywhere, hiding the missing decision.

   </details>

4. <!-- q: gap id="ad54f713" answers="IAuthorizationMiddlewareResultHandler" -->
   The ASP.NET service we replace so a forbidden call answers our `403` problem body is ___.

   <details><summary>Answer</summary>

   `IAuthorizationMiddlewareResultHandler`. Ours writes `not-allowed` when the result is forbidden, and hands everything else to the framework's default handler.

   </details>

5. <!-- q: mcq id="be65f824" -->
   Which request still works with no `Authorization` header after this lesson?

   - [x] `GET /v2/menu/specials`
   - [ ] `GET /orders/7`
   - [ ] `GET /orders/summary`
   - [ ] `GET /auth/me`

   <details><summary>Answer</summary>

   Menu reads are open by the table. Every orders route is gated now, and `/auth/me` was gated in 029.

   </details>

## Check your understanding: worked problems
<!-- bite: 41a99faa-9529-409e-afc2-f64d136c9d07 -->

1. <!-- q: exact id="cf76a935" answer="22" -->
   An API has $4$ menu write operations on each of $3$ mounts, $9$ gated orders and admin routes, and $1$ gated profile route. How many gated operations does it have?

   <details><summary>Answer</summary>

   $4 \times 3 + 9 + 1 = 12 + 10 = 22$.

   </details>

2. <!-- q: exact id="d087fa46" answer="6" -->
   A policy table has $5$ permissions and $4$ roles. $12$ cells are yes and $2$ are own-only. How many cells are no?

   <details><summary>Answer</summary>

   $5 \times 4 = 20$ cells, and $20 - 12 - 2 = 6$.

   </details>

3. <!-- q: exact id="e198ab57" answer="13" -->
   An app has $40$ operations. A route audit finds $27$ gated. How many must be listed as open on purpose?

   <details><summary>Answer</summary>

   Every operation is gated or open, so $40 - 27 = 13$.

   </details>

## Practice
<!-- bite: 4b40356d-dfb3-4ec2-bec7-d4ce1909b032 -->

Add the policy's own test, `MamaPutApi.Tests/PolicyTests.cs`:

1. Write the table from step 1 as data: one row per permission, one expected answer per role, with own-only checked twice, once with the actor's id as owner and once with someone else's.
2. Loop over `Enum.GetValues<Permission>()` and `Enum.GetValues<Role>()`, and assert `Policy.Can` matches the data for every cell.
3. Assert the data has exactly $21$ cells, so a new permission or role cannot slip in without a row.

**Done when** the test passes, and changing `UserChangeRole` to allow staff fails it with the cell named.

## Before moving on
<!-- bite: 5ecd909e-842f-4eae-9b57-fca18e6f2c15 -->

Mama Put has one policy now: seven permissions, three roles, written once and kept complete by the compiler. Every route is gated or open on purpose, a test proves it, and the staff key is gone. The pin is still $37$.

But the door cannot see whose order it is. So today customers cannot read their own orders at all, and the kitchen cannot hand out a blue wristband without `psql`.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/031-authorization-2|031 — Authorization 2: Whose Order Is It?]]. Ownership checks in the service, scoped lists, and safe role changes.

## Related
<!-- bite: ad91172e-8ef1-462b-a50e-8d595e2e09f6 -->

- [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization 1 in Express]]: `Record<Action, Rule>` and a `can()` middleware
- [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1 in Spring Boot]]: an exhaustive Java switch and a `@RequiresPermission` annotation
- [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|005 — Middleware]]: the staff guard this lesson deletes

## About this lesson
<!-- bite: 774538af-f528-4f1d-8e6e-d85e08b50fb4 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so `CS8509` as an error with `CS8524` silenced, the policy loop, `RequireAssertion`, `RequirePermission` on a group or route, the result handler's `Forbidden` branch, the route audit test and every `curl` answer are what they should do, modelled in `scripts/diagrams/aspnet_batch7.py` (gated $5 \times 3 + 6 + 1 = 22$, open $3 \times 3 + 2 + 4 = 15$, pin $37$; cells $21 = 14 + 2 + 5$; files $52 + 3 = 55$), asserted there before drawing, not observed. LIVE entry $175$ queues them.
- **Level:** Intermediate. Lesson $030$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $1$ of $2$ on authorization — the policy table, one switch, named policies, the staff key retired, and the route audit.
- **Sources:** this stub's topic list (roles and permissions, a typed policy with no gaps, permission checks on routes), the Express and Spring Boot Authorization 1 lessons read for this batch, and lessons $005$, $010$ and $029$ here for the guard, the error kinds and the bearer wiring. Divergences stated in the open: a compiler setting for the gap check where Express used a mapped type, ASP.NET's named policies where Spring Boot wrote its own interceptor, and order reads gated staff-only for one lesson because they had never been guarded.
