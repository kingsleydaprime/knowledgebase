---
id: 44ea9e19-e886-4efa-a03f-ebb092bfeee7
---

# Authorization 1: One Policy, Checked at the Door

Ada is logged in, so she can read Bayo's order by counting to 7 — and the whole kitchen still shares one staff key. Who may do what in Mama Put, where is that written down, and how does a handler end up unable to run for the wrong person, exactly as `AuthUser` stops it running logged-out?

## Before you start
<!-- bite: bb9d4026-ea9a-4b49-8b8c-801c8c0c4060 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]], so customers can sign up and log in, and v2 orders need an `AuthUser`.
2. Met generics with trait bounds, and [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|Versioning 2]]'s associated types.

After this lesson you will be able to:

1. Write a policy as one function over roles, actions and owners, and test every cell.
2. Turn permissions into types, with a `Can<P>` extractor.
3. Give each API version its own kitchen guard, with a **generic associated type**.

## What authorization is
<!-- bite: 716b3008-487d-4a51-91d0-9f8fc39cb71f -->

**Authorization means deciding what someone may do, once you know who they are: Ada may read her own order but not Bayo's, the cook may change the menu, only Mama may make someone staff.** The rules are a **policy**, and the best place for a policy is one place, written down, tested cell by cell. In Rust, each permission can also be a **type**. A handler that takes `Can<MenuWrite>` can't run for anyone without that permission, exactly as [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]]'s `AuthUser` can't run for anyone logged out.

This is part 1 of 2. Here the policy is written down and tested, permissions become types, and each version gets its own kitchen guard. [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]] checks ownership in the service, scopes the list, and changes roles safely.

## Where we stopped
<!-- bite: a6c290ed-98c0-486b-ac2e-b5a545822077 -->

Three holes:

1. **Ada can read Bayo's order.** She's logged in, so `GET /v2/orders/7` works for her, even though order 7 is Bayo's. Orders are numbered, so she can read every order by counting.
2. **The kitchen shares one key.** The cook who started yesterday has the same power as Mama, and when one person leaves, the key has to change for everyone.
3. **There's no "my orders".** `GET /v2/orders` is the kitchen's list or nothing.

## Think of it like this
<!-- bite: f5e42671-22ce-42ce-aae8-97d71b60b764 -->

Mama's stall has three kinds of people. Customers order and collect their own food. Staff cook, and can change the menu board. Mama, the owner, can also decide who's staff.

A customer can ask "is my jollof ready?", but not "what did the man before me order?". If he asks, the answer is "I don't know what you mean", not "that's private", because "that's private" tells him there *was* a man before him, with an order.

**Where the picture stops working.** At the stall, Mama recognises faces. Our server only sees tokens, so the role must be in the token, and a promotion only reaches the token at the next refresh, within 15 minutes.

## Terms used in this lesson
<!-- bite: 6aab4b2c-cd9b-45b2-81a7-ce4bc629cc96 -->

1. **Policy**: This is the full set of rules for who may do what.
2. **Role**: This is a label on a user that the policy reads: customer, staff or admin. It's a coarse grouping; real systems often add finer permissions later.
3. **Action**: This is one thing that might be allowed, like "change the menu" or "read an order".
4. **Route-level check**: This is a check that only needs to know *who* is asking: "is this staff?". It can happen before the handler runs.
5. **Object-level check**: This is a check that needs the thing itself: "is this Ada's order?". It can only happen after it's loaded.
6. **Generic associated type**: This is an associated type that takes its own type parameter, like `type Kitchen<P>`. Each implementation says what it is for every `P`.

## Step 1: write the policy down, in one place
<!-- bite: 3ce08fbe-157c-4a1d-82b6-f59b6069dcc9 -->

Before code, the table. This is the conversation to have with Mama, not with the compiler:

| Action | customer | staff | admin |
|---|---|---|---|
| read the menu | yes (even logged out) | yes | yes |
| `MenuWrite` (add, change, remove dishes) | no | yes | yes |
| `OrderRead` one order | **only their own** | yes | yes |
| `OrderListAll` (everyone's orders) | no | yes | yes |
| `OrderUpdateStatus` | no | yes | yes |
| `UserChangeRole` | no | no | yes |

Reading the menu isn't in the policy, because it isn't protected. Placing an order isn't either: who may order is the version's `Customer` ([[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]]).

Now the table as code, exactly. `src/auth/policy.rs`:

```rust
/// Everything someone might be allowed to do. Reading the menu and placing an order aren't here:
/// anyone may read the menu, and who may order is the version's `Customer`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Action {
    MenuWrite,
    OrderRead,
    OrderListAll,
    OrderUpdateStatus,
    UserChangeRole,
}

/// May `who` do `action` to something owned by `owner` (`None`: owned by nobody, like the menu)?
pub fn allows(who: Identity, action: Action, owner: Option<i64>) -> bool {
    let staff = matches!(who.role, Role::Staff | Role::Admin);
    let owns = owner == Some(who.user_id);
    match action {
        Action::MenuWrite | Action::OrderListAll | Action::OrderUpdateStatus => staff,
        Action::OrderRead => staff || owns,
        Action::UserChangeRole => who.role == Role::Admin,
    }
}
```

1. **One function, one `match`.** The whole policy is eight lines anyone can read, and Mama could check it against the table.
2. **The `match` must cover every action.** Add `Action::RefundOrder` next month, and this function won't compile until you've decided who may.
3. **`owner == Some(who.user_id)`**: an order with no customer (`None`, from v1) is owned by nobody, so only staff may read it.

And the test that holds it to the table, every cell:

```rust
    /// The policy table from the lesson, every cell of it.
    #[test]
    fn the_policy_is_the_table() {
        let ada = Identity { user_id: 1, role: Role::Customer };
        let cook = Identity { user_id: 2, role: Role::Staff };
        let mama = Identity { user_id: 3, role: Role::Admin };
        let adas_order = Some(1);

        for action in Action::ALL {
            let (customer, staff, admin) = match action {
                Action::MenuWrite | Action::OrderListAll | Action::OrderUpdateStatus => (false, true, true),
                Action::OrderRead => (false, true, true), // someone else's order
                Action::UserChangeRole => (false, false, true),
            };
            assert_eq!(allows(ada, action, Some(99)), customer, "customer, {action:?}");
            assert_eq!(allows(cook, action, Some(99)), staff, "staff, {action:?}");
            assert_eq!(allows(mama, action, Some(99)), admin, "admin, {action:?}");
        }
        assert!(allows(ada, Action::OrderRead, adas_order), "a customer may read their own order");
        assert!(!allows(ada, Action::OrderListAll, adas_order), "owning an order doesn't make you the kitchen");
    }
```

The test's `match` is the table, written a second time, independently of `allows`. If someone "simplifies" `allows` and changes a cell, this fails and says which one. (`Action::ALL` is a constant array of every action, like [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]'s `Status::ALL`.)

## Step 2: permissions as types
<!-- bite: 0a07ec93-0e6a-4fd1-8a6c-343439d2a535 -->

Route-level checks need only the caller, so they can be extractors, like `AuthUser`. But there are several permissions, and writing an extractor for each would be four copies of the same code. Instead, each permission becomes a small type, and one extractor takes it as a parameter:

```rust
/// A permission as a type, so a route can ask for it in its arguments.
pub trait Permission: Send + Sync + 'static {
    const ACTION: Action;
}

pub struct MenuWrite;
pub struct OrderListAll;
pub struct OrderUpdateStatus;
pub struct UserChangeRole;

impl Permission for MenuWrite {
    const ACTION: Action = Action::MenuWrite;
}
```

(and the same three-line `impl` for the other three.) Then:

```rust
/// A logged-in user who may do `P`. A handler that takes `Can<MenuWrite>` can't run for anyone else:
/// no token is a 401, a token without the permission is a 403.
pub struct Can<P: Permission>(pub Identity, PhantomData<P>);

impl<S, P> FromRequestParts<S> for Can<P>
where
    S: Send + Sync,
    Keys: FromRef<S>,
    P: Permission,
{
    type Rejection = ApiError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        let AuthUser(who) = AuthUser::from_request_parts(parts, state).await?;
        if allows(who, P::ACTION, None) {
            Ok(Can(who, PhantomData))
        } else {
            Err(ApiError::new(StatusCode::FORBIDDEN, "forbidden", "Not allowed", "Your account can't do that."))
        }
    }
}
```

1. **It runs `AuthUser` first.** No token, or a bad one, is [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Authentication 3]]'s 401.
2. **Then the policy, with `P::ACTION`.** `Can<MenuWrite>` checks `Action::MenuWrite`; `Can<UserChangeRole>` checks `Action::UserChangeRole`. One extractor, any permission.
3. **`PhantomData<P>`**, as in [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|Versioning 2]]: `Can` is *about* `P` but stores nothing of it. Because that field is private, code outside `policy.rs` can't build a `Can` by hand (`Can(fake_admin, PhantomData)` doesn't compile there), so the only way to get one is through the extractor, which checked.
4. **The permission is in the type.** The `MenuWrite` in a handler's arguments is the documentation, the check and the guarantee, all at once.

## Step 3: a kitchen guard per version
<!-- bite: 70f1d20c-23d0-47f8-a5d3-3ddf3da253dd -->

v2's kitchen should use roles. v1 is frozen: its kitchen screen sends the shared staff key, and taking that away is a breaking change. So the kitchen guard differs per version, and it's [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|Versioning 2]]'s tool again: an associated type in `ApiVersion`. With one new twist, because each kitchen route needs a *different* permission. In `src/version.rs`:

```rust
    /// Who may do kitchen work `P` (change the menu, move orders on): v1's shared staff key,
    /// or, in v2, a logged-in user whose role allows `P`.
    type Kitchen<P: Permission>: Send;
```

```rust
impl ApiVersion for V1 {
    const PREFIX: &'static str = "/v1";
    type Customer = Anyone;
    type Kitchen<P: Permission> = StaffKeyHeader;
}

impl ApiVersion for V2 {
    const PREFIX: &'static str = "/v2";
    type Customer = AuthUser;
    type Kitchen<P: Permission> = Can<P>;
}
```

**`type Kitchen<P: Permission>`** is a **generic associated type**: an associated type with a parameter of its own. For v2, `Kitchen<MenuWrite>` is `Can<MenuWrite>` and `Kitchen<OrderUpdateStatus>` is `Can<OrderUpdateStatus>`. For v1, every `Kitchen<P>` is `StaffKeyHeader`, ignoring `P`: the staff key could always do everything.

`StaffKeyHeader` is [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]'s `kitchen_only` middleware, turned into an extractor, in `src/http/mod.rs`:

```rust
/// v1's kitchen: whoever sends the shared staff key. v2 uses roles instead (Authorization 2).
pub struct StaffKeyHeader;

impl<S> FromRequestParts<S> for StaffKeyHeader
where
    S: Send + Sync,
    StaffKey: FromRef<S>,
{
    type Rejection = ApiError;

    async fn from_request_parts(parts: &mut Parts, state: &S) -> Result<Self, Self::Rejection> {
        let key = StaffKey::from_ref(state);
        let given = parts.headers.get("x-staff-key").map(|v| v.as_bytes()).unwrap_or_default();
        if given.ct_eq(key.0.as_bytes()).into() {
            Ok(StaffKeyHeader)
        } else {
            Err(ApiError::new(StatusCode::UNAUTHORIZED, "staff-only", "Kitchen staff only", "Send the staff key in X-Staff-Key."))
        }
    }
}
```

Same constant-time comparison, same answer. It finds the key in `AppState` with `FromRef`, so the routers no longer need the key passed in.

### The menu router, simpler than before

```rust
/// The menu's routes for one API version: reads for everyone, writes for the version's kitchen.
/// The same handlers serve every version; `V` decides the shapes at the door.
pub fn router<S, V>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    MenuService: FromRef<S>,
    V: MenuVersion,
    V::Kitchen<MenuWrite>: FromRequestParts<S>,
{
    Router::new()
        .route("/menu", get(list::<V>).post(add::<V>))
        .route("/menu/specials", get(specials::<V>))
        .route("/menu/{id}", get(get_one::<V>).patch(change::<V>).delete(remove::<V>))
}
```

The public and kitchen routers from [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]], merged and with a `route_layer` on one, are gone. There's one router, because the guard isn't a layer any more: it's in each handler's arguments.

```rust
async fn add<V: MenuVersion>(
    _kitchen: V::Kitchen<MenuWrite>,
    State(menu): State<MenuService>,
    ValidatedJson(new): ValidatedJson<V::NewDish>,
) -> Result<impl IntoResponse, ApiError> {
```

**`_kitchen: V::Kitchen<MenuWrite>`**: the underscore says "we don't use the value, only the fact that it exists". `add::<V2>` can't run without a user allowed `MenuWrite`; `add::<V1>` can't run without the staff key. `change` and `remove` take the same argument. A new kitchen route without it would be open to everyone, so that's the one line to look for in a review; but at least it's visible in the function's signature, not hidden in a layer somewhere else.

The `where` line `V::Kitchen<MenuWrite>: FromRequestParts<S>` promises Axum the guard can be extracted, whatever the version. [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]'s `kitchen_only` and `route_layer` are deleted.

## Seeing the policy checked at the door
<!-- bite: fdae3c66-87e3-4459-9cd2-4dedf19d1e6a -->

One function holds every cell of Mama's table, and its test restates that table independently. A kitchen handler then asks for `Can<MenuWrite>`: no token is a 401, a customer gets a 403, and only a permitted caller reaches the handler — through the same code on v1, with the staff key standing where `Can` stands.

![The policy is one match over roles, actions and owner, tested cell by cell; the Can extractor runs AuthUser first (401), then the policy (403), so the handler runs only for a permitted caller, and each version fills Kitchen differently: v1 the staff key, v2 Can)](../../../images/ax-policy-table.svg)

## The Rust in this lesson
<!-- bite: 1c4addaf-6bc5-4dbd-91ae-5922adc080c4 -->

1. **A policy as one `match`** over an enum, and **a test that restates it** independently.
2. **Marker types and a trait with an associated constant**, `struct MenuWrite;` and `const ACTION: Action`, so a permission can be a type parameter.
3. **A generic extractor, `Can<P: Permission>`**, using `P::ACTION`.
4. **A private `PhantomData` field**, so a value can only be built where it's checked.
5. **Generic associated types, `type Kitchen<P: Permission>: Send;`**, and the bound `V::Kitchen<MenuWrite>: FromRequestParts<S>`.
6. **An extractor that calls another**, `AuthUser::from_request_parts(parts, state).await?` inside `Can`'s.
7. **`_kitchen: ...`**: an argument kept only for what extracting it proves.

## Your project so far
<!-- bite: 7dfe5908-8848-466f-a5a7-66551aedf66c -->

```text
mama-put/
└── src/
    ├── lib.rs             ← routers no longer take the staff key
    ├── version.rs         ← + type Kitchen<P: Permission>: StaffKeyHeader in v1, Can<P> in v2
    ├── http/mod.rs        ← StaffKeyHeader extractor; kitchen_only gone
    ├── auth/
    │   └── policy.rs      ← Action, allows, Permission, the four permissions, Can<P>; the table test
    └── menu/handlers.rs   ← one router; add, change, remove take V::Kitchen<MenuWrite>
```

Only the new or changed files are shown. Ownership checks, the scoped list and role changes are [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]'s tree.

## Common mistakes
<!-- bite: 70661973-f044-4975-a5be-1113684b4fe3 -->

1. **Checks scattered through handlers.** `if user.role == "staff"` in twelve places, slightly different in two. One policy function.
2. **A permission check that can be forgotten.** Put it in the handler's arguments, as a type.
3. **An extractor copied per permission.** Four copies of the same code drift apart. One `Can<P>`, parameterised by a marker type.
4. **Trusting a role sent by the client.** The role comes from our token, which came from our database.

(Ownership, listing and role-change mistakes are [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]'s.)

## Check your understanding
<!-- bite: 8b6103da-2e27-4e9a-9095-5328b6003ec5 -->

Try each one before you open the answer.

1. <!-- q: open id="ab79aee4" -->
   Why write the policy as one function with one `match`, and why does its test restate the table instead of calling a helper?

   <details><summary>Answer</summary>

   So the whole policy is in one place, readable against the table, and the compiler forces a decision for every new action. The test restates the table independently so that a change to `allows` that alters a cell fails the test; a test that called the same logic would agree with any mistake.

   </details>

2. <!-- q: open id="404dc41b" -->
   What does `Can<MenuWrite>` check, in what order, and what does each failure answer?

   <details><summary>Answer</summary>

   First `AuthUser`: no token or a bad one is a 401. Then `allows(who, Action::MenuWrite, None)`: a role without the permission is a 403. Only then does the handler run.

   </details>

3. <!-- q: open id="d37f9da2" -->
   Why can't code outside `policy.rs` make a `Can<UserChangeRole>` without going through the extractor?

   <details><summary>Answer</summary>

   Because `Can`'s second field, the `PhantomData`, is private to `policy.rs`, so `Can(identity, PhantomData)` can't be written elsewhere. The only way to get one is the extractor, which checks.

   </details>

4. <!-- q: open id="89e85544" -->
   What is `type Kitchen<P: Permission>`, and why does v1's ignore `P`?

   <details><summary>Answer</summary>

   A generic associated type: an associated type that takes its own parameter. For v2 it's `Can<P>`, a different permission check per route. v1's is `StaffKeyHeader` for every `P`, because the shared staff key always could do every kitchen job.

   </details>

5. <!-- q: mcq id="66d17541" -->
   Next month you add `Action::RefundOrder` to the enum, and touch nothing else. What happens?

   - [ ] It quietly defaults to admin-only
   - [x] The build fails until `allows` (and its table test) decide who may
   - [ ] It quietly defaults to staff-and-admin, like the kitchen actions

   <details><summary>Answer</summary>

   The build fails. The `match` in `allows` must cover every action, so adding one is a compile error until somebody has decided — in the one place — who may refund an order. No default is decided for you.

   </details>

6. <!-- q: open id="9cdcc9cd" -->
   `add` takes `_kitchen: V::Kitchen<MenuWrite>` and never uses the value. Why is it there?

   <details><summary>Answer</summary>

   For what extracting it proves. The underscore says "we don't use the value, only the fact that it exists": `add::<V2>` can't run without a user allowed `MenuWrite`, and `add::<V1>` can't run without the staff key. The guard is visible in the signature, where a reviewer looks for it.

   </details>

## Practice
<!-- bite: 4cde67a8-0442-4d8a-91b7-04e0382c4305 -->

1. Give a new role, `Role::Cashier`, who may move orders to "collected" but not change the menu. What does the compiler make you decide, and where? (Orders are [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]'s guard; the policy change is this lesson's.)
2. Write a `oneshot` test that `PATCH /v2/menu/1` answers 401 with no token, 403 for a customer's token and 200 for staff.
3. Add a sixth action, `OrderRefund` (admin only), to the table first, then to `allows`, then to the test that restates it. Notice where the compiler refuses to let you leave it undecided.

**Done when** the policy is one tested function whose test restates Mama's table cell by cell, v2's kitchen routes take `Can<...>` and v1's take the staff key through the same handlers, a `Can` cannot be built outside `policy.rs` without the check, and `cargo test` passes.

## Before moving on
<!-- bite: 9ef6382b-a8b7-4eac-9bd4-1061b427930c -->

The door now checks who is asking, by role, in one place Mama could read. But two holes from the start of the topic are still open: Ada can still read Bayo's order, because "is this hers?" needs the order itself, and `GET /v2/orders` still lists everybody's. Next, those object-level checks go in the service, the list scopes in SQL, and roles learn to change safely.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2]]. Whose order is it? Ownership in the service, 401/403/404, and safe role changes.

## Related
<!-- bite: 2a388fda-a637-4607-9dfe-12f6b5f17b6f -->

- [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|Previous: Authentication 3]]
- [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Next: Authorization 2]]
- [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning]] — the version traits this lesson extends, with a guard per version
- [[backend/07-auth/index|Authentication and Authorization]] — roles, ownership and the 401/403/404 question

## About this lesson
<!-- bite: 9925da2b-2712-4278-80dd-48ff2cb21559 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What authorization is" bite, picture, tagged quiz split from part 2, stale "lesson N" mentions now named links, `**Next:**` in Before moving on, About corrected) without running the code again.
- **Level:** Advanced. Lesson 32, part 1 of 2 on authorization, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96) and Axum 0.8. Covers a policy as one exhaustive `match` with a table test restating it, permissions as marker types with associated constants, a generic `Can<P>` extractor built on `AuthUser` with a private `PhantomData` so it can't be forged, per-version kitchen guards with a generic associated type (`StaffKeyHeader` in v1, `Can<P>` in v2) replacing [[backend/frameworks/axum/02-the-core-backend/004-middleware|Middleware]]'s route layer, `_kitchen` arguments kept only for what extracting them proves, and one menu router for both versions.
- **Written:** split from the old lesson *Authorization* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12. Later part: [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|Authorization 2: Whose Order Is It?]].
