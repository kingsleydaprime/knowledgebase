---
id: 44ea9e19-e886-4efa-a03f-ebb092bfeee7
---

# Authorization 1: One Policy, Checked at the Door

**Authorization means deciding what someone may do, once you know who they are: Ada may read her own order but not Bayo's, the cook may change the menu, only Mama may make someone staff.** The rules are a **policy**, and the best place for a policy is one place, written down, tested cell by cell. In Rust, each permission can also be a **type**. A handler that takes `Can<MenuWrite>` can't run for anyone without that permission, exactly as lesson 12's `AuthUser` can't run for anyone logged out.

## Before you start
<!-- bite: bb9d4026-ea9a-4b49-8b8c-801c8c0c4060 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/024-authentication-1|lesson 12]], so customers can sign up and log in, and v2 orders need an `AuthUser`.
2. Met generics with trait bounds, and lesson 10's associated types.

After this lesson you will be able to:

1. Write a policy as one function over roles, actions and owners, and test every cell.
2. Turn permissions into types, with a `Can<P>` extractor.
3. Give each API version its own kitchen guard, with a **generic associated type**.
4. Check ownership in the service, and answer 404, not 403, for someone else's order.
5. Say when an API should answer 401, 403 or 404.
6. Change roles safely.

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

Reading the menu isn't in the policy, because it isn't protected. Placing an order isn't either: who may order is the version's `Customer` (lesson 12).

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

The test's `match` is the table, written a second time, independently of `allows`. If someone "simplifies" `allows` and changes a cell, this fails and says which one. (`Action::ALL` is a constant array of every action, like lesson 8's `Status::ALL`.)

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

1. **It runs `AuthUser` first.** No token, or a bad one, is lesson 12's 401.
2. **Then the policy, with `P::ACTION`.** `Can<MenuWrite>` checks `Action::MenuWrite`; `Can<UserChangeRole>` checks `Action::UserChangeRole`. One extractor, any permission.
3. **`PhantomData<P>`**, as in lesson 10: `Can` is *about* `P` but stores nothing of it. Because that field is private, code outside `policy.rs` can't build a `Can` by hand (`Can(fake_admin, PhantomData)` doesn't compile there), so the only way to get one is through the extractor, which checked.
4. **The permission is in the type.** The `MenuWrite` in a handler's arguments is the documentation, the check and the guarantee, all at once.

## Step 3: a kitchen guard per version
<!-- bite: 70f1d20c-23d0-47f8-a5d3-3ddf3da253dd -->

v2's kitchen should use roles. v1 is frozen: its kitchen screen sends the shared staff key, and taking that away is a breaking change. So the kitchen guard differs per version, and it's lesson 10's tool again: an associated type in `ApiVersion`. With one new twist, because each kitchen route needs a *different* permission. In `src/version.rs`:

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

`StaffKeyHeader` is lesson 3's `kitchen_only` middleware, turned into an extractor, in `src/http/mod.rs`:

```rust
/// v1's kitchen: whoever sends the shared staff key. v2 uses roles instead (lesson 13).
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

The public and kitchen routers from lesson 3, merged and with a `route_layer` on one, are gone. There's one router, because the guard isn't a layer any more: it's in each handler's arguments.

```rust
async fn add<V: MenuVersion>(
    _kitchen: V::Kitchen<MenuWrite>,
    State(menu): State<MenuService>,
    ValidatedJson(new): ValidatedJson<V::NewDish>,
) -> Result<impl IntoResponse, ApiError> {
```

**`_kitchen: V::Kitchen<MenuWrite>`**: the underscore says "we don't use the value, only the fact that it exists". `add::<V2>` can't run without a user allowed `MenuWrite`; `add::<V1>` can't run without the staff key. `change` and `remove` take the same argument. A new kitchen route without it would be open to everyone, so that's the one line to look for in a review; but at least it's visible in the function's signature, not hidden in a layer somewhere else.

The `where` line `V::Kitchen<MenuWrite>: FromRequestParts<S>` promises Axum the guard can be extracted, whatever the version. Lesson 3's `kitchen_only` and `route_layer` are deleted.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/028-authorization-2|Authorization 2: Whose Order Is It?]].

## About this lesson
<!-- bite: 9925da2b-2712-4278-80dd-48ff2cb21559 -->

Part 1 of 2 of the old lesson *Authorization*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/04-who-can-do-what/028-authorization-2|Authorization 2: Whose Order Is It?]] until it is brought to the standard.
