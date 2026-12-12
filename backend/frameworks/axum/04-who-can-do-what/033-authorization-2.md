---
id: afdb0141-ac2e-4832-a685-9fc3bc4a6893
---

# Authorization 2: Whose Order Is It?

[[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]] checked the caller's role at the door. But Ada is logged in, so she can still read Bayo's order by counting to 7 — the door never asked whose order it is. How does "is this Ada's?" get checked, where does it live, and what should Bayo be told when he asks?

## Before you start
<!-- bite: 5945eb71-6e34-4c0f-8ddf-66cddfaaca01 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]], so the policy is one tested function, v2's kitchen routes take `Can<...>`, and `cargo test` passes.

After this lesson you will be able to:

1. Check ownership in the service that demands the actor, and answer 404, not 403, for someone else's order.
2. Scope a customer's list in SQL, not by filtering in Rust after loading.
3. Say when an API should answer 401, 403 or 404.
4. Change roles safely: admin only, never your own, and logged.

## What an object-level check is
<!-- bite: 5203e29c-c3f3-4b3c-b38a-e75be11d2fa4 -->

**An object-level check decides whether this caller may touch this thing — Ada's order being the thing — so it can only run after the thing is loaded, in the service that loads it.** Route-level checks ([[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]'s `Can`) need only the caller; these need the caller *and* the object, so they ask the same one policy function a second question.

This is part 2 of 2 on authorization. Here ownership moves into the service, the order list scopes per customer in SQL, the 401/403/404 line is drawn, and roles change safely.

## Where we stopped
<!-- bite: 44133ad7-c2af-42fb-8244-e00276e9252b -->

Roles are enforced at the door: Ada cannot change the menu, and the kitchen no longer shares one key in v2. But she is still logged in, so `GET /v2/orders/7` happily returns Bayo's order, `GET /v2/orders` lists everyone's, and nobody can make the cook staff except by hand in the database.

## Terms used in this lesson
<!-- bite: fb227b0f-5f46-48ce-9643-9489c393482f -->

1. **`Lister`**: This is the per-version type that says who may list orders and which ones they see: v1's kitchen sees all of them; in v2, anyone logged in, with customers seeing only their own.
2. **Own-role rule**: This is the rule that nobody changes their own role (`409 own-role`), so the last admin can't lock everyone out by accident.

## Step 4: object-level checks, in the service
<!-- bite: 2b307e1e-c4ec-463e-abe6-a5c6c1fa3e1b -->

"Is this Ada's order?" can't be checked before the order is loaded. So it goes in the service, in `src/orders/service.rs`:

```rust
    /// One order, if `who` may see it. Someone else's order is "not found", not "forbidden":
    /// a customer shouldn't even learn that order 7 exists.
    pub async fn get(&self, id: i64, who: Identity) -> Result<Order, OrderError> {
        match self.store.find(id).await? {
            Some(order) if allows(who, Action::OrderRead, order.customer_id) => Ok(order),
            _ => Err(OrderError::NotFound(id)),
        }
    }
```

1. **The same `allows`**, with the order's owner. The policy stays in one place; the service only asks it.
2. **`Some(order) if ... =>`**: a match guard. A missing order and someone else's order both fall to `_`, and both are `NotFound`.
3. **`get` takes the `Identity`**, so there's no way to call it without saying who's asking. A background job that needs any order would get its own method, named for what it does.

The handler asks for the user, in both versions:

```rust
async fn get_one<V: OrderVersion>(
    AuthUser(who): AuthUser,
    State(orders): State<OrderService>,
    Path(id): Path<i64>,
) -> Result<Data<V::Order>, ApiError> {
    Ok(Data(orders.get(id, who).await?.into()))
}
```

**This is a breaking change for v1, made on purpose.** `GET /v1/orders/{id}` was the hole itself: anyone, logged in or not, could read any order by counting. A v1 customer, who orders without logging in, can no longer look their order up later; their app shows the order from the `POST` response, and they collect at the counter as before. That's a real loss for v1 clients, and the right trade: a hole that leaks every customer's orders doesn't stay open because closing it is inconvenient. Tell v1's users through the deprecation `Link` from [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]], and point them to v2.

### Lists, scoped in the database

`GET /orders` now serves two people: the kitchen gets every order; Ada's phone gets Ada's. v1's list stays the kitchen's, behind the staff key. So the list has a per-version type too, in `src/orders/versions.rs`:

```rust
pub trait OrderVersion: ApiVersion {
    type Order: Serialize + From<Order> + Send;
    /// Who may list orders, and which they see: v1's kitchen sees all; in v2, anyone logged in,
    /// with customers seeing only their own.
    type Lister: Lister + Send;
}

impl OrderVersion for V1 {
    type Order = OrderV1;
    type Lister = StaffKeyHeader;
}

impl OrderVersion for V2 {
    type Order = OrderV2;
    type Lister = AuthUser;
}

/// Someone asking for the list of orders.
pub trait Lister {
    /// `None`: every order. `Some(id)`: only that customer's.
    fn only_customer(&self) -> Option<i64>;
}

impl Lister for StaffKeyHeader {
    fn only_customer(&self) -> Option<i64> {
        None
    }
}

impl Lister for AuthUser {
    fn only_customer(&self) -> Option<i64> {
        if allows(self.0, crate::auth::Action::OrderListAll, None) { None } else { Some(self.0.user_id) }
    }
}
```

`OrderFilter` gains `customer_id: Option<i64>`, the handler fills it with `lister.only_customer()`, and the store adds one optional condition to [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s checked query:

```rust
               WHERE ($1::text IS NULL OR status = $1) AND ($4::bigint IS NULL OR customer_id = $4) AND id > $2
```

The scoping is in the SQL, not a filter in Rust after loading. A customer's request never reads anyone else's rows, and the cursor and page size work exactly as before. `set_status` takes `_kitchen: V::Kitchen<OrderUpdateStatus>`. And the orders router lists what its handlers need:

```rust
pub fn router<S, V>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    OrderService: FromRef<S>,
    Keys: FromRef<S>,
    V: OrderVersion,
    V::Customer: FromRequestParts<S>,
    V::Lister: FromRequestParts<S>,
    V::Kitchen<OrderUpdateStatus>: FromRequestParts<S>,
{
    Router::new()
        .route("/orders", post(place::<V>).get(list::<V>))
        .route("/orders/{id}", get(get_one::<V>))
        .route("/orders/{id}/status", patch(set_status::<V>))
}
```

Read the `where` lines as the orders feature's security summary: who may place, who may list, who may move orders on.

A database test for ownership, in the service's tests:

```rust
        let adas = orders.place(NewOrder { dish_id: 1, quantity: 1 }, Some(ada.user_id)).await.unwrap();

        assert!(orders.get(adas.id, ada).await.is_ok());
        assert!(matches!(orders.get(adas.id, bayo).await, Err(OrderError::NotFound(_))), "not 403: Bayo mustn't learn it exists");
        assert!(orders.get(adas.id, cook).await.is_ok());
```

## Step 5: 401, 403 or 404?
<!-- bite: 48afbe47-a5fe-4fcb-bbbe-042418f8b37c -->

Three answers that are easy to mix up:

1. **401 Unauthorized** means "I don't know who you are". No token, a bad one, an expired one. The fix is to log in. (The name is old and wrong; it really means unauthenticated.)
2. **403 Forbidden** means "I know who you are, and you may not". Ada changing the menu. The fix is a different account.
3. **404 Not Found** means "there's nothing here *for you*". Use it instead of 403 when even admitting the thing exists would leak something. Bayo asking for Ada's order gets 404, because "403" would tell him order 6 exists and belongs to someone.

So: a route that's forbidden for your role (the kitchen's routes) is 403, because everyone knows the menu can be changed. A *thing* you may not see (someone's order) is 404.

## Step 6: changing roles, safely
<!-- bite: 8a5178ed-0eec-4c4d-8e2e-327b43cdac8b -->

Someone has to make the cook staff. A new route, admins only, in `src/auth/handlers.rs`:

```rust
async fn change_role(
    admin: Can<UserChangeRole>,
    State(auth): State<AuthService>,
    Path(id): Path<i64>,
    ValidatedJson(body): ValidatedJson<RoleChange>,
) -> Result<Data<UserV2>, ApiError> {
    Ok(Data(auth.change_role(admin.0, id, body.role).await?.into()))
}
```

at `PATCH /v2/admin/users/{id}/role`, with a `RoleChange { role: Role }` body. (`admin.0` and not a pattern, because `Can`'s second field is private.) The service:

```rust
    /// Gives a user a new role. The caller has already been checked: only admins get here.
    /// Nobody changes their own, so the last admin can't lock everyone out by accident.
    pub async fn change_role(&self, admin: Identity, user_id: i64, role: Role) -> Result<User, AuthError> {
        if admin.user_id == user_id {
            return Err(AuthError::OwnRole);
        }
        let user = self.store.set_role(user_id, role).await?.ok_or(AuthError::NoSuchUser(user_id))?;
        // Their refresh tokens still work; the next refresh reads the new role (within 15 minutes).
        tracing::info!(admin = admin.user_id, user_id, ?role, "role changed");
        Ok(user)
    }
```

1. **Nobody changes their own role.** An admin who demotes themselves by mistake, when they're the only admin, leaves nobody able to fix it. And a role change is a decision two people should agree on.
2. **It's logged**, with who did it. Role changes are exactly the events someone will ask about later.
3. **The new role reaches the user within 15 minutes**, at their next refresh, because [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s `refresh` reads the role from the database. To take power away *now* (a cook who's just been fired), also revoke their refresh tokens: practice 2.

The very first admin can't be made through the API (nobody's an admin yet to do it). That's done once, by hand, by whoever runs the database:

```sql
UPDATE users SET role = 'admin' WHERE email = 'mama@example.com';
```

### The docs

In `docs.rs`, v2's kitchen routes change from `staff_key` to `bearer` security, with a 403 response each; `get_order` and `list_orders` say they need a login, and `list_orders` says customers see only their own; `change_role` is described; and the `staff_key` scheme goes, because only undocumented v1 uses it. The docs test now checks 15 operations.

## Trying it
<!-- bite: 0defb1c0-0600-40e5-ba8b-8b9dd67b71c7 -->

From a run of this lesson's code, with Ada and Bayo as customers and Mama made admin by hand:

```text
Ada adds a dish                    → 403 forbidden
Mama adds a dish                   → 201
v1 kitchen with the staff key      → 200
v1 kitchen, no key                 → 401 staff-only
Bayo reads Ada's order 6           → 404 order-not-found     ← not 403
Ada reads her order 6              → 200
Ada's list                         → {"data":[{"id":6,...}],"meta":{"limit":20}}
Mama's list                        → orders 1, 2, 3, 4, 5, 6, 7
Ada moves an order on              → 403 forbidden
Mama makes Bayo staff              → 200 {"data":{"id":2,"email":"bayo@example.com","name":"bayo","role":"staff"}}
Mama changes her own role          → 409 own-role
Ada tries admin                    → 403 forbidden
```

`cargo test` runs 22.

## Seeing whose order it is
<!-- bite: c483cee4-f846-426e-a3e2-49aa6da2fbc2 -->

Ada reads order 6 and gets it. Bayo asks for the same order and is told, in effect, that there is no order 6. His list holds only his; Mama's holds everyone's.

![Object-level checks run in the service after the order loads: Ada reads order 6, Bayo gets 404 for it (not 403), the list scopes by customer_id in SQL, and an admin changing a role still cannot change their own (409 own-role))](../../../images/ax-order-ownership.svg)

## The Rust in this lesson
<!-- bite: 4bb54383-7569-4094-a190-7acd063f0ae8 -->

1. **Match guards with an `Option` pattern**, `Some(order) if allows(...) =>`.
2. **A trait whose method decides a query scope**, `Lister::only_customer`, returning `None` for "every order" or `Some(id)` for "only that customer's".
3. **`admin.0` and not a pattern**: `Can`'s second field is private, so the handler that needs the caller's identity reads the tuple field instead of destructuring.
4. **`?role` in `tracing::info!`**: record a field with its `Debug` text.

(The policy `match`, marker types, `Can<P>`, generic associated types and `_kitchen` are [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]'s list.)

## Your project so far
<!-- bite: 4c692db9-eaed-46ea-8e42-e1c6888ba27f -->

```text
mama-put/
└── src/
    ├── docs.rs            ← bearer on v2's kitchen routes, 403s, change_role; checks 15
    ├── auth/
    │   ├── store.rs       ← + set_role
    │   ├── service.rs     ← + change_role, OwnRole
    │   └── handlers.rs    ← + PATCH /admin/users/{id}/role
    └── orders/
        ├── versions.rs    ← + type Lister; Lister for StaffKeyHeader and AuthUser
        ├── model.rs       ← OrderFilter.customer_id
        ├── store.rs       ← list scoped by customer_id in SQL
        ├── service.rs     ← get(id, who) with the ownership check; 1 more test
        └── handlers.rs    ← get_one takes AuthUser; list takes V::Lister; set_status takes V::Kitchen
```

Only the new or changed files are shown. The policy, `Can` and the per-version kitchen guard are [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]'s tree.

## Common mistakes
<!-- bite: 018824dd-aade-4960-adb6-11cf53f57080 -->

1. **Checking the role but not the owner.** "Any logged-in user may read orders" reads every order.
2. **403 for things that shouldn't be known to exist.** Say 404.
3. **Scoping a list in Rust after loading it.** It reads everyone's rows, and paging breaks. Scope in the SQL.
4. **Letting users change their own role.** The last admin locks everyone out, or a staff member makes themselves admin.
5. **Keeping a hole open for compatibility.** A frozen version still gets security fixes, even breaking ones.

(Scattered checks, client-sent roles and forgettable checks are [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]'s mistakes.)

## Check your understanding
<!-- bite: b64e7e19-94c3-4690-a8b3-af4b913db356 -->

Try each one before you open the answer. (The policy, `Can` and `Kitchen<P>` questions are [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]'s quiz now.)

1. <!-- q: open id="16d196c7" -->
   Why is "is this Ada's order?" checked in the service and not in an extractor?

   <details><summary>Answer</summary>

   Because it needs the order itself: who owns it is only known after loading it. Route-level checks need only the caller; object-level checks need the object.

   </details>

2. <!-- q: mcq id="f6728c40" -->
   Mama makes Bayo staff. When does Bayo's existing phone actually gain staff powers?

   - [ ] At once — the token is re-read on every request
   - [x] At his next refresh, within 15 minutes, when `refresh` reads the role from the database
   - [ ] Never — he must log in from scratch with a new account

   <details><summary>Answer</summary>

   At his next refresh. The access token carries the role it was issued with, and it is checked without a database trip; `refresh` is the moment the role is read fresh. To take power away *now* instead, revoke the refresh tokens too.

   </details>

3. <!-- q: open id="de836e8e" -->
   Bayo asks for Ada's order. Why 404 and not 403?

   <details><summary>Answer</summary>

   Because 403 says "this exists and you may not see it", which tells Bayo there's an order 6 and that it belongs to someone. 404 says nothing at all.

   </details>

4. <!-- q: open id="d9d652f2" -->
   Why does a customer's `GET /v2/orders` filter by `customer_id` in SQL rather than in Rust?

   <details><summary>Answer</summary>

   So the query only ever reads that customer's rows, and the cursor and page size work on the right set. Filtering in Rust would load everyone's orders, and a page could come back nearly empty.

   </details>

5. <!-- q: open id="f2033af9" -->
   Why may nobody change their own role?

   <details><summary>Answer</summary>

   An admin who demotes themselves by mistake could leave nobody able to fix it, and a role change should be a decision by someone other than the person it benefits.

   </details>

6. <!-- q: open id="0ccaa9db" -->
   How does the very first admin come to exist — and why can't the API do it?

   <details><summary>Answer</summary>

   By hand, once, in the database: `UPDATE users SET role = 'admin' WHERE email = 'mama@example.com'`. The route is admin-only, so before any admin exists nobody may call it — the bootstrap has to happen outside the API, by whoever runs the database.

   </details>

## Practice
<!-- bite: 5616b92d-0aef-445c-b047-b87dabc581ce -->

1. Add `GET /v2/admin/users` for admins: a cursor-paginated list of users (id, email, name, role), using [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-4|Listing 4]]'s cursor. Never select `password_hash`.
2. When a role changes, also revoke that user's refresh tokens, so a demotion takes effect at once instead of within 15 minutes. What does the user see?
3. Give anonymous v1 orders a way back: return a random `trackingCode` from `POST /v1/orders` ([[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|Authentication 2]]'s `new_refresh_token` style, stored as a hash), and let `GET /v1/orders/{id}?code=...` show the order if it matches. Is this a breaking change for v1?

(The cashier role and the 401/403/200 `oneshot` test are [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]'s practice.)
4. Add a `Role::Cashier` who may move orders to "collected" but not change the menu. What does the compiler make you decide?
5. Write a `oneshot` test that `PATCH /v2/menu/1` answers 401 with no token, 403 for a customer's token and 200 for staff.

**Done when** the policy is one tested function, v2's kitchen routes take `Can<...>` and v1's take the staff key through the same handlers, customers read only their own orders (404 for others') and list only their own, staff see everything, admins can change roles but not their own, and `cargo test` passes.

## Before moving on
<!-- bite: 2748319c-2e6c-40a6-8d32-9c121097e0f5 -->

Mama Put knows who may do what. The policy is one function Mama could read, permissions are types the compiler holds every handler to, each version has its own kitchen guard, and a customer can't even learn that someone else's order exists.

But everything so far has trusted the network. Any website can make a visitor's browser call our API. Nothing stops someone trying a million passwords. Every response leaves out the headers browsers use to protect people. And soon the kitchen wants to upload a photo of each dish, which means accepting files from strangers. Next lesson: security, with security headers, CORS, rate limiting, knowing the client's real address, and uploads done safely.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]. Headers, CORS and rate limits — and what each of them does and does not protect.

## Related
<!-- bite: 42758f59-2e9f-4140-b07f-6339739c97ec -->

- [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Previous: Authorization 1]]
- [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Next: Security]]
- [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|The same lesson in net/http]] — a policy map, middleware for routes, and checks in the service
- [[backend/07-auth/index|Authentication and Authorization]] — roles, ownership and the 401/403/404 question
- [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning]] — the version traits this lesson extends

## About this lesson
<!-- bite: 5622c0e1-6814-4e09-b082-59c6277e6593 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What an object-level check is" bite, Before/Where/Terms front matter it lacked, picture, tagged quiz split from part 1, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 33, part 2 of 2 on authorization, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96) and Axum 0.8. Covers object-level ownership in the service (`get` taking the `Identity`, match guards folding missing and someone else's into one 404), the justified v1 breaking change, a per-version `Lister` scoping the order list by `customer_id` in SQL, the orders router's `where` lines as a security summary, 401 versus 403 versus 404, and changing roles safely (`Can<UserChangeRole>`, the own-role 409, a log line, the new role reaching the token at the next refresh, and the first admin made by hand).
- **Written:** split from the old lesson *Authorization* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12. Earlier part: [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1: One Policy, Checked at the Door]].
