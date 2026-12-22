---
id: 51c9baee-2d37-412b-bec9-acb3900c9529
---

# Authorization 2: Whose Order Is It?

**An ownership check decides by the thing itself, such as "a customer may read an order if it is theirs", so it runs inside the service, after the order is loaded, and every service method that touches orders demands to know who is asking.**

## Before you start
<!-- bite: b93d6838-efcb-427f-b3aa-c75c02c30104 -->

You should have the policy, the named policies and the route audit from [[backend/frameworks/aspnet-core/04-who-can-do-what/030-authorization-1|030 — Authorization 1]], with $55$ files, migrations $001$–$008$ and the pin at $37$.

After this lesson you will be able to:

1. Make every orders service method take the actor first, and check ownership on the loaded order.
2. Scope a customer's order list in SQL, and choose between `401`, `403` and `404` on purpose.
3. Add a safe admin route for changing roles, move the pin from $37$ to $38$, and hide the pot count from customers.

## What an ownership check is
<!-- bite: d6e3134e-47eb-448e-9b4e-16cc5935fc0f -->

The policy checks roles at the door. But Ada and Bayo are both customers, and the door cannot tell Ada's order $7$ from Bayo's. So where does "is this order *yours*?" get checked, and what should Ada hear when it isn't? It needs the loaded order, so it cannot happen before the order is fetched.

This is part $2$ of $2$. We move the check into the services, scope lists in the database, pick the right refusal, and handle role changes and what each role sees.

## Where we stopped
<!-- bite: 4e354853-6351-4700-bc17-045fc3ff1505 -->

Part $1$ shut the orders routes. Today `GET /orders/7` is staff only, because the door asks `OrderRead` with no owner. That is safe, and useless: Ada cannot see her own order. Mama also cannot make a new cook into staff without opening `psql`.

## Terms used in this lesson
<!-- bite: bece038c-e7fa-46ef-adc0-1aa222c4ed10 -->

1. **Ownership check**: This is deciding by the thing itself: "a customer may read an order *if it's theirs*". Rules that look at the thing, not only the role, are sometimes called **attribute-based**.
2. **Actor**: This is the person or program doing something. Orders service methods take the actor as their first argument.
3. **Scoped list**: This is a list the database filters to what the actor may see, before anything is sent.
4. **Probing**: This is trying ids one by one, `/orders/1`, `/orders/2`, to learn what exists.

## Step 1: the service demands the actor
<!-- bite: e56e4af7-4fa0-4a68-8442-91cb3810f6bd -->

The check goes where the order is loaded: `OrdersService`. And the trick that makes it hard to forget is this: **every method that touches orders takes the actor first.**

```csharp
public async Task<Order> GetAsync(AuthUser actor, int id)
{
    var order = await _orders.GetAsync(id);
    if (order is null || !Policy.Can(actor, Permission.OrderRead, order.CustomerId))
        throw AppError.NotFound("Order", id);
    return order;
}

public Task<CursorPage> ListOldestFirstAsync(AuthUser actor, ListOrdersQuery query) =>
    _orders.ListOldestFirstAsync(query, OnlyCustomer(actor, Permission.OrderListAll));

// Staff see everyone's orders: no scope. Anyone else sees only their own.
private static long? OnlyCustomer(AuthUser actor, Permission all) =>
    Policy.Can(actor, all) ? null : actor.Id;
```

`MarkReadyAsync(actor, id, input)` and `SummaryAsync(actor)` start with one line each, `if (!Policy.Can(actor, ...)) throw AppError.NotAllowed();`, asking `OrderUpdateStatus` and `OrderListAll`. `NotAllowed()` is part $1$'s `403`, now a static helper the result handler uses too. What this buys:

1. **You cannot call `GetAsync(id)` any more.** The compiler demands `GetAsync(actor, id)` everywhere: today's routes, the GraphQL API later, a background job. You can forget a gate on a route, and the audit test watches for that. You cannot forget an argument the compiler demands.
2. **Missing and not yours are the same answer.** Both throw the same `NotFound`, by construction.
3. **Gate and service agree.** The status route keeps its gate and the service asks again. Two checks of one rule is **defence in depth**.

## Step 1, continued: lists and changes, scoped in SQL
<!-- bite: 92e4b24a-86ad-4790-946c-2f40a5c96a5e -->

A customer's list is filtered by the **database query**, not in C# afterwards. `ListOldestFirstAsync` in the repository gains a parameter and one condition, in 020's null-or style:

```csharp
public async Task<CursorPage> ListOldestFirstAsync(ListOrdersQuery query, long? onlyCustomer)
{
    // ...
        "WHERE (@status IS NULL OR status = @status) " +
        "AND (@onlyCustomer IS NULL OR customer_id = @onlyCustomer) " +
        "AND (@afterId IS NULL OR id > @afterId) " +
    // ...
        new { status = query.Status, onlyCustomer, afterId = query.After?.Id,
              limitPlusOne = query.Limit + 1 });
```

We never load everyone's orders and throw some away. A list filtered in C# is one bug away from leaking. Orders with no owner, from before Authentication 3, are invisible to customers and visible to the kitchen.

Changing quantity is the same idea inside 017's lock. `ChangeQuantityAsync(actor, orderId, quantity)` passes `OnlyCustomer(actor, Permission.OrderChange)` down, and the locked read becomes:

```csharp
"SELECT " + OrderColumns + " FROM orders WHERE id = @orderId " +
"AND (@onlyCustomer IS NULL OR customer_id = @onlyCustomer) FOR UPDATE"
```

Someone else's order finds no row, so the result is `NotFound`, the same answer as an order that does not exist. The check sits inside the lock, where the status check already lives.

## Step 1, continued: open the routes again
<!-- bite: 622eccb5-b1e7-4fe6-b5d3-0de29c1b5c15 -->

The door now only needs a login. The service does the rest. In `OrdersEndpoints`, three gates change:

```csharp
orders.MapGet("/{orderId:int}", async (int orderId, OrdersService svc, AuthUser actor) =>
    TypedResults.Ok(new Envelope<Order>(await svc.GetAsync(actor, orderId))))
    .RequireAuthorization();   // was RequirePermission(OrderRead)
```

`GET /orders` and `PATCH /orders/{orderId}` swap their permission for `.RequireAuthorization()` the same way, and pass `actor` down. `GET /orders/summary` and the status route keep their permission gates. Every route is still gated, so the audit's gated count does not drop.

Now one route serves two people. The cook's screen logs in as staff and gets every pending order. Ada's phone gets Ada's.

## Step 2: 401, 403 or 404?
<!-- bite: 5ee52886-b094-473c-8665-fbb098ea24fb -->

Three different "no"s, and clients treat them differently:

1. **401 Unauthorized**: "I don't know who you are." No token, or a bad one. The app sends the user to log in.
2. **403 Forbidden**: "I know who you are, and you're not allowed." A customer trying to change the menu. The app says "you can't do that".
3. **404 Not Found**: "There's no such thing, as far as you're concerned."

For Ada and Bayo's order we use **404**, on purpose. A `403` would say "order $7$ exists, but it's not yours". That tells Ada order $7$ is real, and lets an attacker count Mama Put's orders by probing ids. A `404` tells her nothing she didn't know.

![Choosing the refusal for one request: no valid login answers 401 login-required; logged in but the thing is public and the role may not act answers 403 not-allowed, like a customer deleting a dish; someone else's private order answers 404 order-not-found, the same as an order that does not exist; the owner and staff read it with 200.](../../../images/aspnet7-which-refusal.svg)

The rule of thumb: **if the caller shouldn't know the thing exists, answer 404. If its existence isn't secret but the action is not allowed, answer 403.** The menu is public, so a customer deleting a dish gets `403`. Orders are private, so other people's orders are `404`.

Ids that count up make probing easy even with `404`s. Many APIs use random ids, like UUIDs, for private things. That is extra depth: the policy is what keeps Ada out, and random ids just give attackers less to work with.

## Step 3: changing roles, safely
<!-- bite: 597a3807-fba7-41a0-99df-f4da2a7eb38e -->

Mama needs to make new cooks into staff without `psql`. `Features/Admin/AdminEndpoints.cs`:

```csharp
public static class AdminEndpoints
{
    public static void MapAdmin(RouteGroupBuilder admin)
    {
        admin.MapPatch("/users/{userId:long}/role",
            async Task<Ok<Envelope<RoleChanged>>> (long userId, RoleChange input,
                AdminService svc, AuthUser actor) =>
            {
                InputValidator.Validate(input);
                if (!Roles.TryParse(input.Role, out var role))
                    throw new AppError(AppErrorKind.Invalid, "invalid-request",
                        "role must be customer, staff or admin.");
                return TypedResults.Ok(new Envelope<RoleChanged>(
                    await svc.ChangeRoleAsync(actor, userId, role)));
            })
            .WithName("ChangeRole").RequirePermission(Permission.UserChangeRole)
            .ProducesProblem(400).ProducesProblem(401).ProducesProblem(403)
            .ProducesProblem(404).ProducesProblem(422);
    }
}

public sealed record RoleChange([property: Required] string Role);
public sealed record RoleChanged(long Id, string Email, string Role);
```

`Roles.TryParse` sits beside `Roles.Parse` and returns `false` instead of throwing, so an unknown role is a `400` at the door, never a `500`. Mount it in `Program.cs` with no group name, so it appears in both documents like `/auth`:

```csharp
builder.Services.AddScoped<AdminService>();
// ...
AdminEndpoints.MapAdmin(app.MapGroup("/admin"));
```

## Step 3, continued: the admin service
<!-- bite: cbbf9037-3a6a-4d62-9cdd-5efe5a832baa -->

`Features/Admin/AdminService.cs`:

```csharp
public sealed class AdminService(
    UsersRepository users, RefreshTokensRepository refreshTokens, ILogger<AdminService> log)
{
    public async Task<RoleChanged> ChangeRoleAsync(AuthUser actor, long userId, Role role)
    {
        if (!Policy.Can(actor, Permission.UserChangeRole)) throw AppError.NotAllowed();
        if (userId == actor.Id && role != Role.Admin)
            throw new AppError(AppErrorKind.RuleBroken, "cannot-demote-self",
                "You can't remove your own admin role. Ask another admin.");

        var user = await users.UpdateRoleAsync(userId, role)
            ?? throw AppError.NotFound("User", userId);
        await refreshTokens.RevokeAllForUserAsync(userId);
        log.LogInformation("role-changed by={ActorId} user={UserId} role={Role}",
            actor.Id, userId, role.Wire());
        return new RoleChanged(user.Id, user.Email, user.Role.Wire());
    }
}
```

`UsersRepository.UpdateRoleAsync` is one `UPDATE users SET role = @role WHERE id = @id RETURNING ...`, writing `role.Wire()`. Migration $006$'s `CHECK` already limits the column to the three words.

Three details that matter:

1. **An admin can't demote themselves**, so Mama Put can never end up with zero admins by accident.
2. **Role changes are logged**, with who did it. After something goes wrong, who changed permissions and when is exactly what you need. Observability turns this line into a proper audit log.
3. **The first admin is made once, by hand**: `UPDATE users SET role = 'admin' WHERE email = 'mama@example.com';`. Never a route anyone can call "if there are no admins yet". That route will be found.

## Step 3, continued: how fast a demotion bites
<!-- bite: 1080e4a9-0f3b-4bb0-87fa-b7dfdf06d3f9 -->

The role is inside the access token, from Authentication 2, and `AuthUser.From` reads it from the claims. Nothing asks the database. So after Mama demotes a cook, his current access token still says `staff` until it expires. Revoking his refresh tokens stops him getting a *new* one.

How long is the window? The token lives $900$ seconds, and the rules accept $30$ seconds of clock skew, so up to $930$ seconds, about $15$ and a half minutes.

**Decided out loud: we accept that window, as Express does.** Spring Boot's sibling reads the user row on every request with a token, which closes the window at the cost of one `SELECT` per request. ASP.NET has a clean hook for the same thing, the bearer handler's `OnTokenValidated` event, which could load the row and refuse a stale role. We name it and leave it for Practice. The trigger to revisit: the first permission where $15$ minutes of a fired cook's access is too long, like refunds.

## Step 4: what each role sees
<!-- bite: 99fa4a47-5a4d-4db0-890e-8f045468ad65 -->

Authorization can also decide *which fields* someone sees. Customers don't need `portionsLeft`. Mama would rather they didn't know the pot is nearly empty: it makes people rush. The kitchen does need it. In v2, `DishV2.PortionsLeft` becomes `int?`, left out when empty:

```csharp
public record DishV2(int Id, string Name, Money Price, bool Available,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] int? PortionsLeft)
{
    public static DishV2 From(Dish dish, bool kitchen) =>
        new(dish.Id, dish.Name, new Money(dish.PriceNaira * 100L, "NGN"),
            dish.Available, kitchen ? dish.PortionsLeft : null);
}
```

The menu stays open to everyone, so its handlers take the plain `ClaimsPrincipal user` and ask the policy: `var kitchen = AuthUser.From(user) is { } u && Policy.Can(u, Permission.MenuWrite);`. Anonymous callers and customers get no pot count.

**v1 keeps showing it**, on purpose. Removing a field is a breaking change, and Versioning 1 promised v1 stays as it is until its sunset. A field that leaks something harmful would go from v1 anyway. A pot count is awkward, not harmful, so the promise wins. Regenerate the `openapi/` files: v2's schema now says `portionsLeft` is optional.

## Step 5: the pin, in the open
<!-- bite: 291c3b0f-d7ef-4a5f-a0ae-2bad0d73607a -->

One new operation: `PATCH /admin/users/{userId}/role`, a write answering $200$.

Before: $37$ operations, $15$ reads and $22$ writes, statuses $200 \times 28$, $201 \times 5$, $204 \times 4$. After: $38$, with $15$ reads and $23$ writes, statuses $200 \times 29$, $201 \times 5$, $204 \times 4$.

`/admin` has no group name, so it joins the shared operations: v1 from $(29, 16)$ to $(30, 16)$, v2 from $(21, 0)$ to $(22, 0)$, in `ContractTests` in the same commit. The route audit's counts move from $(37, 22)$ to $(38, 23)$. Every orders route is still gated, three of them by login now instead of by permission.

## Worked example 1: the new pin, two ways
<!-- bite: e8a4e5e1-447a-481c-8fcc-06e483b4fd10 -->

**Formula.** $\text{pin} = \text{reads} + \text{writes}$, and $\text{distinct} = |\text{v1}| + |\text{v2}| - |\text{shared}|$.

**Knowns.** Reads $15$, writes $22 + 1$. v1 $29 + 1$, v2 $21 + 1$, shared $13 + 1$. **Unknown:** pin $= ?$

$$\begin{aligned}
\text{pin} &= 15 + (22 + 1) = 15 + 23 = \mathbf{38} \\
\text{distinct} &= 30 + 22 - 14 = 52 - 14 = \mathbf{38}
\end{aligned}$$

Two counts, one number.

## Worked example 2: the demotion window
<!-- bite: 2e0ca354-7ac2-446c-ba8b-101c18329863 -->

**Formula.** $\text{window} = \text{lifetime} + \text{skew}$, the longest a token can still be accepted after it is made.

**Knowns.** Lifetime $15$ minutes, so $15 \times 60 = 900$ seconds. Skew $30$ seconds. **Unknown:** window $= ?$

$$\begin{aligned}
\text{window} &= 900 + 30 = \mathbf{930} \text{ seconds} \\
&= 15 \text{ minutes } 30 \text{ seconds}
\end{aligned}$$

With ASP.NET's default skew of $5$ minutes it would be $900 + 300 = 1{,}200$ seconds, $20$ minutes. Authentication 2's skew choice shortens this window too.

![How fast a demotion bites: Mama changes the cook's role at time zero and his refresh tokens are revoked at once, but his current access token still carries staff and is accepted for up to 900 seconds plus 30 seconds of skew, 930 seconds; with the default 5-minute skew it would be 1,200; the pin moves from 37 to 38 with the admin route.](../../../images/aspnet7-demotion-window.svg)

## Trying it
<!-- bite: 9526c9e9-02b6-4fab-981f-4592788f07e2 -->

With Ada's and Bayo's tokens, and an order Bayo placed:

```bash
curl -s http://localhost:5000/orders/7 -H "Authorization: Bearer $BAYO"
# 200, Bayo's order
curl -s http://localhost:5000/orders/7 -H "Authorization: Bearer $ADA"
# 404 order-not-found, the same as /orders/99999
curl -s "http://localhost:5000/orders" -H "Authorization: Bearer $ADA"
# only Ada's orders
curl -s -X PATCH http://localhost:5000/admin/users/2/role -H "Authorization: Bearer $MAMA" \
  -H "Content-Type: application/json" -d '{"role":"staff"}'
# {"data":{"id":2,"email":"cook@example.com","role":"staff"}}
```

Then try `{"role":"chef"}` for `400`, Mama demoting herself for `422 cannot-demote-self`, and `GET /v2/menu` with and without the cook's token to see `portionsLeft` appear and vanish.

## The C# in this lesson
<!-- bite: 8612bb9a-8d67-457c-b01c-974cde0a66ca -->

1. **`Task<CursorPage> F(...) => _orders.ListAsync(...)`**: An expression-bodied method can return the repository's task directly, with no `async` or `await`.
2. **`{userId:long}`**: A route constraint for a 64-bit number, matching `users.id`.
3. **`[property: Required]`** and **`[property: JsonIgnore(...)]`**: On a record's parameter, `property:` puts the attribute on the generated property, where the validator and the serialiser look.
4. **`JsonIgnoreCondition.WhenWritingNull`**: Leaves a property out of the JSON when it is `null`, instead of writing `null`.
5. **`ILogger<T>.LogInformation("... {Name}", value)`**: ASP.NET's built-in logger. The braces are named slots, so later tools can search by `ActorId`.

## Your project so far
<!-- bite: 6642a3b7-1b53-4de0-9e78-c4ee51b02782 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── Program.cs                ← AdminService registered, /admin mounted
    ├── openapi/                  ← regenerated: v1 30 (16 deprecated), v2 22, portionsLeft optional
    ├── Features/
    │   ├── Admin/
    │   │   ├── AdminEndpoints.cs ← NEW: PATCH /admin/users/{userId}/role; RoleChange, RoleChanged
    │   │   └── AdminService.cs   ← NEW: no self-demotion, revoke, log
    │   ├── Auth/                 ← Roles.TryParse; UsersRepository.UpdateRoleAsync
    │   ├── Menu/                 ← DishV2.From(dish, kitchen); v2 reads take ClaimsPrincipal
    │   └── Orders/               ← actor first in the service; list and quantity scoped in SQL
    ├── Shared/                   ← AppError.NotAllowed()
    └── MamaPutApi.Tests/         ← ContractTests (30,16)/(22,0); RouteAuditTests (38,23)
```

Files $55 + 2 = 57$, migrations still $8$, pin $37 \to 38$.

## Common pitfalls
<!-- bite: 7197047f-0e68-42b2-aa22-ec2aa2f31daf -->

1. **Filtering a list in C# after loading it.** One forgotten line and everyone's orders go out. Scope in the `WHERE`.
2. **`403` for someone else's order.** It confirms the order exists. Use `404`.
3. **An ownership check outside the lock.** In `ChangeQuantityAsync` the owner condition sits in the `FOR UPDATE` read, with the status check.
4. **`Roles.Parse` on user input.** It throws, which answers `500`. Use `TryParse` at the door.
5. **A "first admin" route.** Make the first admin by hand, once.
6. **Removing a field from v1 for tidiness.** It breaks v1's promise. Only a harmful leak justifies that.

## Check your understanding
<!-- bite: 88057a69-3f21-4258-a91f-e3a9a3310d81 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f2a9bc68" -->
   Ada, a customer, asks for `GET /orders/7`, which is Bayo's. What does she get, and from where?

   - [x] `404 order-not-found`, thrown by `OrdersService.GetAsync` after loading the order
   - [ ] `403 not-allowed` from the authorization middleware
   - [ ] `401 login-required` from the challenge
   - [ ] `200`, because she is logged in

   <details><summary>Answer</summary>

   The route only requires a login, which she has. The service loads order $7$, asks `Policy.Can(ada, OrderRead, bayoId)`, gets `false`, and throws the same `NotFound` a missing order gets.

   </details>

2. <!-- q: open id="03bacd79" -->
   Why does a customer's order list filter in the SQL `WHERE` instead of in C# after loading?

   <details><summary>Answer</summary>

   Loading every order and dropping some is one bug away from sending them all. With the scope in the query, other people's orders never leave the database. It also keeps the page size and cursor honest.

   </details>

3. <!-- q: open id="14cbde8a" -->
   Mama demotes a cook at 12:00. Name two things that stop his access, and say when each one bites.

   <details><summary>Answer</summary>

   His refresh tokens are revoked at 12:00, so he can never get a new access token. His current access token still says `staff` until it expires, at most $930$ seconds later, about 12:15:30.

   </details>

4. <!-- q: gap id="25dcef9b" answers="OnTokenValidated" -->
   The bearer handler event that could re-read the user's role from the database on every request is ___.

   <details><summary>Answer</summary>

   `OnTokenValidated`. It is named in step 3 and left for Practice.

   </details>

5. <!-- q: mcq id="36ed00ac" -->
   Why does v1 keep sending `portionsLeft` to customers?

   - [x] Removing a field breaks v1's promise, and a pot count is awkward, not harmful
   - [ ] v1 handlers cannot read the caller's claims
   - [ ] The OpenAPI document for v1 cannot change
   - [ ] v1 is deprecated, so it is no longer served

   <details><summary>Answer</summary>

   Versioning promised v1 stays as it is until its sunset. Only a leak that does real harm would justify breaking that.

   </details>

## Check your understanding: worked problems
<!-- bite: 43192a2c-7693-4aab-8bd8-9695842b39f3 -->

1. <!-- q: exact id="47fe11bd" answer="41" -->
   An API has $16$ reads and $24$ writes. One admin write route is added. How many operations does it have now?

   <details><summary>Answer</summary>

   $16 + (24 + 1) = 16 + 25 = 41$.

   </details>

2. <!-- q: exact id="580f22ce" answer="660" -->
   Access tokens live $10$ minutes and the rules allow $60$ seconds of clock skew. How many seconds can a demoted user's token still be accepted?

   <details><summary>Answer</summary>

   $10 \times 60 + 60 = 600 + 60 = 660$ seconds.

   </details>

3. <!-- q: exact id="691033df" answer="29" -->
   v1 lists $20$ operations and v2 lists $15$. $7$ appear in both. One new route with no group name is added. How many distinct operations are there now?

   <details><summary>Answer</summary>

   v1 becomes $21$, v2 becomes $16$, and shared becomes $8$, so $21 + 16 - 8 = 29$. Check it the other way: before, $20 + 15 - 7 = 28$, and $28 + 1 = 29$.

   </details>

## Practice
<!-- bite: b675fe1f-92af-4a87-ae39-c60dc56dc244 -->

Close the demotion window with `OnTokenValidated`:

1. In `AuthSetup`, add `OnTokenValidated` to the bearer events. Load the user by the `sub` claim through `UsersRepository`.
2. If the user is gone, or their role differs from the token's `role` claim, call `context.Fail("stale role")`, so the request is treated as having a bad token.
3. Measure the cost: count the extra `SELECT`s for $100$ requests with a token.

**Done when** a demoted cook's next request to `GET /orders/summary` answers `401 invalid-token` instead of `200`, and you can say how many queries it cost.

## Before moving on
<!-- bite: 89b6dc83-fd55-4b11-b397-d23746c1883b -->

Ownership now lives where the order is loaded. Every orders method demands the actor, lists and quantity changes are scoped in SQL, other people's orders are `404`, and Mama can change roles through a route that logs who did it and refuses to leave Mama Put with no admin. Customers no longer see the pot count in v2. The pin is $38$.

Knowing who is calling and what they may do still leaves the internet. Someone can guess passwords all day, and other websites can call our API from Ada's browser.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/032-security-1|032 — Security 1: Headers, CORS and Rate Limits]].

## Related
<!-- bite: 4d6a26bc-f9d6-470a-a45e-fec048436ea4 -->

- [[backend/frameworks/express/04-who-can-do-what/029-authorization-2|Authorization 2 in Express]]: services that demand the actor, and the same 401/403/404 rule
- [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2 in Spring Boot]]: the same shape, with the role re-read from the database per request
- [[backend/frameworks/aspnet-core/02-the-core-backend/017-transactions-and-isolation-1|017 — Transactions and Isolation 1]]: the locked read the owner check joins

## About this lesson
<!-- bite: f00d2a57-0c4e-43cb-be81-4eb672d8384b -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the actor-first service, the scoped SQL, the `404` for other people's orders, the admin route and its refusals, `JsonIgnore` on a record parameter, the regenerated documents and every `curl` answer are what they should do, modelled in `scripts/diagrams/aspnet_batch7.py` (pin $15 + 23 = 38$, $200 \times 29$, $201 \times 5$, $204 \times 4$; documents $30 + 22 - 14 = 38$; window $900 + 30 = 930$; files $55 + 2 = 57$), asserted there before drawing, not observed. LIVE entry $175$ queues them.
- **Level:** Intermediate. Lesson $031$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $2$ of $2$ on authorization — ownership in the service, scoped lists, choosing the refusal, role changes, and per-role fields.
- **Sources:** this stub's topic list (ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, safe role changes), the Express and Spring Boot Authorization 2 lessons read for this batch, and lessons $017$, $020$, $023$ and $028$ here for the lock, the cursor query, the presenters and the token lifetime. Divergences stated in the open: the role read from the token, accepting a $930$-second window where Spring Boot re-reads the row, and v1 keeping `portionsLeft` to honour its promise.
