---
id: 9b98edb7-9730-4a59-b1f4-cb24f6e177af
---

# Versioning 1: Breaking Changes and Presenters

Paystack works in kobo, and the phone team wants prices as `{amount, currency}` — but last month's app, on thousands of phones, reads `priceNaira`. Change the shape, and their app breaks. Don't change it, and the new app can't move forward. So how does an API change without breaking anyone?

## Before you start
<!-- bite: 35614707-cff7-4e54-bdf6-acc18e7620f6 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-2|Indexes and Query Plans 2]], so the orders table has its `(created_at, id)` index, migrations run through `sqlx migrate run`, and `cargo test` passes.
2. Met traits with associated types, like `Iterator`'s `type Item`. If not, skim [[languages/03-rust/09-traits|Traits]] — part 2 needs them.

After this lesson you will be able to:

1. Say which changes break clients and which don't, and prefer adding to changing.
2. Choose between versioning in the path, a header, the media type or the query.
3. Keep the app's own types separate from what each version sends, with `From` between them.
4. Store money in kobo as a type of its own, in a migration the checked queries flag the moment a column changes.

## What API versioning is
<!-- bite: 20e566e1-1a6f-413d-a6d8-1a12b3544956 -->

**Versioning an API means letting it change in ways that would break existing clients, without breaking them: old clients keep the old version, new clients get the new one, and the old one is retired on a date everyone was told about.** In Axum, the versions are just routers nested under `/v1` and `/v2`, sharing one service and one database.

This is part 1 of 2. Here we say what counts as breaking, choose how to name a version, and separate the app's own types from what each version sends — including storing money in kobo. Part 2 writes the handlers once, generic over a **version trait**, serves v1 and v2 side by side, and retires v1.

## Where we stopped
<!-- bite: 73283865-1be9-46ec-8fdb-149ca0aaf8c9 -->

Paystack works in **kobo**, not naira (₦1 is 100 kobo), and the phone team wants prices as `{"amount": 150000, "currency": "NGN"}`, so they can show "₦1,500.00" properly and one day sell in another currency. That changes the shape of every dish and every order in every response. But last month's app, on thousands of customers' phones, reads `priceNaira`. Change it, and their app shows nothing, or worse, the wrong price. Don't change it, and the new app can't move forward.

## Think of it like this
<!-- bite: 744320f7-8508-43cf-aca7-8d319bbd49f4 -->

Mama prints a new menu card, with prices in a new style. But some regulars still carry last year's card, folded in their pockets, and order from it. So for a while, Mama keeps both cards at the stall. Same pots, same food, same kitchen. Just two cards.

She writes on the old card: "This card stops being accepted on 1 June." When June comes, someone who hands her the old card gets a polite "this card has expired, here's the new one", not a confused look.

**Where the picture stops working.** Mama can see who's holding the old card. Our server can't see the customers, only their requests. So it counts the requests still using v1, and that count, not the date alone, tells us when it's safe to switch v1 off.

## Terms used in this lesson
<!-- bite: 4fe5d8f1-af6b-43d8-a6a4-1c5772e8feb9 -->

1. **Breaking change**: This is a change that makes a working client stop working, like renaming a field it reads.
2. **API version**: This is a named, stable set of shapes and behaviours, like v1 and v2. Within a version, only safe changes are made.
3. **Domain type**: This is a type shaped for the code, like `Dish` with its price in kobo. It's never sent to clients as it is.
4. **Wire type**: This is a type shaped for one version's clients, like `DishV1` with `priceNaira`. It's what goes over the network.
5. **Associated type**: This is a type that each implementation of a trait chooses, written `type Dish: ...;` in the trait. It lets `V1` and `V2` each name their own shapes.
6. **Deprecation**: This is announcing that a version will stop working, while it still works.
7. **Sunset**: This is the date it stops working.

## Step 1: what counts as breaking
<!-- bite: 8dfebb9b-233d-49f6-813c-4a483d3359cf -->

Before choosing *how* to version, know *when* you need to. Most changes don't need a new version at all.

**Safe, in the same version:**

1. Adding a new route.
2. Adding a new **optional** field to a response, like `description`. Clients that don't know it ignore it.
3. Adding a new **optional** query parameter or body field.
4. Making a validation rule looser, like allowing names up to 120 characters.

**Breaking, needs a new version:**

1. Removing or renaming a field (`priceNaira` → `price`).
2. Changing a field's type or meaning. `price` in naira becoming `price` in kobo, with the same name, is the most dangerous of all, because nothing *looks* broken: the old app just shows ₦150,000 jollof.
3. Making an optional input field required.
4. Making validation stricter.
5. Changing status codes, error codes, or the response envelope.
6. Changing what a filter or a sort means.

A good habit: **add, don't change.** If clients can have the new thing next to the old thing, you don't need a new version. We could add `price` beside `priceNaira` in v1, and often that's the right call. We'll build a real v2 anyway, because one day you'll need to, and because v2 also lets new clients *send* prices in kobo.

One thing to admit: `deny_unknown_fields` from [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]] makes one "safe" change unsafe for *us*. A client that sends a new optional field to an old server gets a 400. That's the trade we chose: typos are caught, and servers must be updated before clients start sending new fields.

## Step 2: the four ways to say which version
<!-- bite: f434a029-7b29-449c-aa2f-ad9bfa2c89d3 -->

| Way | Looks like | Good | Costs |
|---|---|---|---|
| **In the path** | `GET /v2/menu` | obvious in every log line, browser and `curl`; easy to route and cache | the URL changes |
| **In a header** | `Api-Version: 2` | URLs stay clean | invisible in a browser, easy to forget; caches must be told (`Vary`) |
| **By media type** | `Accept: application/vnd.mamaput.v2+json` | the most correct by HTTP's rules | awkward to type and test |
| **By query parameter** | `GET /menu?api-version=2` | easy to add | mixes versions with filters |

There's a fifth style worth knowing: **dated versions**, like Stripe's `Stripe-Version: 2026-11-01`. Every breaking change gets a date, and each client is pinned to the date it signed up. Powerful, and a lot of work.

For Mama Put we choose **the path**, like the Go and Express versions. It's what most public APIs do, and anyone can see the version in a log line. Part 2's practice does it with a header instead; the handlers wouldn't change at all.

## Step 3: separate what the app knows from what it sends
<!-- bite: e23b3e3d-a838-4f17-a349-b35426acde03 -->

Up to now, `Dish` has done two jobs: it's what the store returns and the service works with, *and*, through `#[derive(Serialize)]`, it's exactly what clients receive. With two versions, one struct can't be both `priceNaira` and `price`. So the jobs split:

1. **`Dish` is the domain type.** It's shaped for the code, holds the price in kobo as a type of its own, and doesn't derive `Serialize` at all. It's never sent as it is.
2. **Each version has its own wire types**: `DishV1`, `DishV2`.
3. **`From` converts** one into the other.

That's more typing, and it's what stops a renamed field in your Rust from silently renaming a field in your public API. Once the shapes are separate, the API only changes when you change a wire type, on purpose.

### Money, in kobo

First, a type for money, so nobody mixes up naira and kobo again. `src/money.rs`, and `pub mod money;` in `lib.rs`:

```rust
//! Money, kept in kobo, so amounts are always whole numbers.

use serde::{Deserialize, Serialize};
use validator::Validate;

/// An amount of money in kobo. ₦1 is 100 kobo.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, sqlx::Type)]
#[sqlx(transparent)]
pub struct Kobo(pub i64);

impl Kobo {
    pub fn from_naira(naira: i64) -> Kobo {
        Kobo(naira * 100)
    }

    /// Whole naira, rounding down: all that v1 can show.
    pub fn naira(self) -> i64 {
        self.0 / 100
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub enum Currency {
    #[serde(rename = "NGN")]
    Ngn,
}

/// How v2 sends and receives money: `{"amount": 150000, "currency": "NGN"}`.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize, Validate)]
#[serde(deny_unknown_fields)]
pub struct Amount {
    #[validate(range(min = 1, max = 100_000_000, message = "must be from 1 kobo to ₦1,000,000"))]
    pub amount: i64,
    pub currency: Currency,
}

impl From<Kobo> for Amount {
    fn from(kobo: Kobo) -> Amount {
        Amount { amount: kobo.0, currency: Currency::Ngn }
    }
}

impl From<Amount> for Kobo {
    fn from(amount: Amount) -> Kobo {
        Kobo(amount.amount)
    }
}
```

1. **`Kobo` is a newtype** around `i64`. A function that takes a `Kobo` won't accept a naira amount by accident: `Kobo(1500)` and `1500` are different types, and the compiler keeps them apart. Money is the classic place where that saves you.
2. **`#[sqlx(transparent)]`** says "store it as whatever's inside": a `Kobo` is a `bigint` in Postgres.
3. **`Currency` has one variant.** Today Mama only takes naira, so `"currency": "USD"` is refused by serde. When she takes cedis, it's one more variant, and every `match` on it will ask what to do.
4. **`From` both ways** means `.into()` converts wherever the types are known.

### Store kobo, without the API noticing

`migrations/0006_prices_in_kobo.sql`:

```sql
-- Paystack works in kobo, and so do we from now on. ₦1 is 100 kobo.
ALTER TABLE dishes RENAME COLUMN price_naira TO price_kobo;
UPDATE dishes SET price_kobo = price_kobo * 100;

ALTER TABLE orders RENAME COLUMN total_naira TO total_kobo;
UPDATE orders SET total_kobo = total_kobo * 100;
```

sqlx runs each migration in a transaction, so it's either fully done or not at all. Run `sqlx migrate run`, then build: **the compiler now lists every query that mentions `price_naira`**, because [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s checked queries ask the database, and that column is gone. That's the payoff of checked SQL, on the day you need it most. In each one, `price_naira` becomes `price_kobo AS "price: Kobo"` (and `total_naira` becomes `total_kobo AS "total: Kobo"`), and values sent in use the number inside: `new.price.0`.

One honest warning. This migration is safe here because Mama Put isn't live yet: we stop the app, migrate, start the new code. On a live system, the old code would still be reading `price_naira` for a few seconds after the rename, and fail. Live systems change columns in steps ("add the new column, write both, switch reads, drop the old"), which CI and Deployment 3 shows.

### The domain types

`src/menu/model.rs` loses every serde attribute. What's left is shaped for the code:

```rust
//! The menu's own types, shaped for the code. None of them is sent to clients as it is:
//! each API version has its own shapes, in `versions.rs`.

use crate::money::Kobo;

#[derive(Clone, Debug, PartialEq, sqlx::FromRow)]
pub struct Dish {
    pub id: i64,
    pub name: String,
    #[sqlx(rename = "price_kobo")]
    pub price: Kobo,
    pub available: bool,
    pub special: bool,
    pub portions_left: i32,
}

#[derive(Debug)]
pub struct NewDish {
    pub name: String,
    pub price: Kobo,
    pub available: bool,
    pub special: bool,
    pub portions_left: i32,
}

#[derive(Debug, Default)]
pub struct DishChanges {
    pub name: Option<String>,
    pub price: Option<Kobo>,
    pub available: Option<bool>,
    pub special: Option<bool>,
    pub portions_left: Option<i32>,
}
```

`DishFilter`'s `min_price` and `max_price` become `Option<Kobo>`, and `DishField::PriceNaira` becomes `DishField::Price`, whose `column()` is `"price_kobo"`. `DishField` no longer has an `api_name`, because that depends on the version. The service's rules compare kobo: `if new.price <= Kobo(0)`.

`#[sqlx(rename = "price_kobo")]` is for [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]]'s `QueryBuilder` list, which builds a `Dish` from columns by name; the checked queries rename it themselves, with `AS "price: Kobo"`. In `orders/model.rs`, `Order` loses `Serialize` the same way, and its `total_naira: i64` becomes `total: Kobo`. `NewOrder` and `StatusChange` stay as they are: they have no money in them, so they're the same in both versions.

## Seeing one dish, two ways
<!-- bite: 1413a11d-35c8-4688-b0cf-f4641e4eb8bf -->

The same domain dish, priced in kobo, sent two ways — the shapes part 2 will build.

![One domain Dish with price Kobo(150000), shown two ways: v1 sends priceNaira 1500 in whole naira (kobo divided by 100), v2 sends price as amount 150000 with currency NGN; the domain type carries neither shape, and 20050 kobo can only show in v1 as 200](../../../images/ax-presenters.svg)

## The Rust in this lesson
<!-- bite: b2e86d56-986b-4893-834b-083483b2ee3f -->

1. **Domain types and wire types**, kept apart and connected with `From` both ways, so renaming a field in Rust can't silently rename it in the API.
2. **A newtype for money, `struct Kobo(pub i64)`**, with **`#[sqlx(transparent)]`** to store it as whatever is inside (`bigint`), and `Currency`, an enum with one variant today.
3. **`#[sqlx(rename = "price_kobo")]`** on a domain field, for code that builds the type from column names.
4. **Checked queries as a rename alarm**: change a column in a migration, and the compiler lists every query that still names the old one.

## Your project so far
<!-- bite: c4766f76-71ba-4eb6-84ad-fd44ffdc0b1f -->

```text
mama-put/
├── migrations/
│   └── 0006_prices_in_kobo.sql   ← NEW: price_naira → price_kobo (×100), total_naira → total_kobo
└── src/
    ├── lib.rs                    ← + pub mod money;
    ├── money.rs                  ← NEW: Kobo, Currency, Amount
    ├── menu/model.rs             ← domain only: Dish (price: Kobo), no serde; DishField::Price
    └── orders/model.rs           ← Order { total: Kobo }; no serde
```

Only the new and changed files are shown. (The migrations from Indexes and Query Plans 2, `0004` and `0005`, are already in the folder.)

## Common mistakes
<!-- bite: d1c0cc70-6b2c-4c3c-b17b-a66b955594cb -->

1. **Changing a field's meaning without changing its name.** `price` in kobo where it used to be naira: nothing errors, and every old client shows prices 100 times too big.
2. **One struct for the database, the code and the wire.** A rename in Rust renames your public API. Keep domain and wire types apart, and convert with `From`.
3. **Money as a bare `i64`.** Is this number naira or kobo? Nothing in the type says. A `Kobo` newtype makes the units part of the type, so mixing them stops compiling.
4. **Editing a migration that has already run.** sqlx stores a checksum and refuses. Write the next migration instead.

## Check your understanding
<!-- bite: 7d8e6633-d44d-429d-a1e0-37cbc1f6e7c3 -->

Try each one before you open the answer.

1. <!-- q: open id="85b844c8" -->
   Which is more dangerous: renaming `priceNaira` to `price`, or keeping the name `priceNaira` and storing kobo in it? Why?

   <details><summary>Answer</summary>

   Keeping the name. A renamed field breaks old clients loudly: the field they read is missing. The same name with a new meaning breaks them silently: they show ₦150,000 jollof and nothing errors.

   </details>

2. <!-- q: open id="6b75ce19" -->
   Why does `Dish` no longer derive `Serialize`?

   <details><summary>Answer</summary>

   Because it's the domain type, shaped for the code, and it's never sent as it is. Each version has its own wire type to send. If `Dish` were still `Serialize`, a handler could send it straight out and leak the code's shape into the API.

   </details>

3. <!-- q: mcq id="9d188fa7" -->
   Which of these is safe to do in the same version, with no new version needed?

   - [x] Adding a new optional field to a response
   - [ ] Removing a field clients read
   - [ ] Making an optional request field required
   - [ ] Making a validation rule stricter

   <details><summary>Answer</summary>

   Adding an optional field: clients that don't know it ignore it. The other three break a client that was working — a missing field, a body now refused, a body now refused.

   </details>

4. <!-- q: open id="4fdf8a1d" -->
   Why is money a `Kobo` newtype instead of a plain `i64`?

   <details><summary>Answer</summary>

   So the compiler keeps the units apart: a function expecting `Kobo` won't accept a naira amount by accident, and the only ways in are `Kobo(n)` (already kobo) and `Kobo::from_naira(n)` (which multiplies by 100). `Kobo(1500)` and `1500` are different types.

   </details>

5. <!-- q: mcq id="d3ae6fba" -->
   Which way of naming a version puts it in every URL, log line and browser address?

   - [x] In the path: `GET /v2/menu`
   - [ ] In a header: `Api-Version: 2`
   - [ ] By media type: `Accept: application/vnd.mamaput.v2+json`
   - [ ] By query parameter: `GET /menu?api-version=2`

   <details><summary>Answer</summary>

   In the path. The other three hide the version where a browser bar and a plain log line can't show it — which is why Mama Put chooses the path.

   </details>

## Practice
<!-- bite: 475c97b6-c39a-406c-8ae7-fdcf1fd5c6d1 -->

1. Sort these into safe-in-this-version and needs-a-new-version: adding an optional `description` to a dish response; allowing dish names up to 120 characters instead of 80; renaming `priceNaira` to `price`; removing the `special` filter; adding a new optional query parameter.
2. Run migration `0006`, then change one checked query back to `price_naira` on purpose and read the compiler's error. Put it back. (This is the alarm working; on a live system you'd do the column change in steps instead.)
3. Add a unit test beside `Kobo` pinning: `Kobo::from_naira(1500) == Kobo(150000)`, `Kobo(150000).naira() == 1500`, and `Kobo(20050).naira() == 200`.

**Done when** prices are stored in kobo, `Dish` and `Order` are domain types with no serde derives, every checked query compiles against `price_kobo`/`total_kobo`, and `cargo test` passes.

## Before moving on
<!-- bite: 4800c3a4-8529-4530-b153-306cbed815bf -->

Mama Put can now change its money without changing its API: kobo is stored as a type, the domain types speak for the code alone, and the compiler stands guard over every column rename.

But nothing sends the new shape yet. v1 and v2 need wire types, one set of handlers to serve both, and a way to retire v1 without stranding the phones still on it.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|Versioning 2: One Set of Handlers, Two Shapes]]. One set of handlers, generic over a version trait — the compiler makes one checked copy per version.

## Related
<!-- bite: 219e8719-daca-447c-b94a-85dcf3a244c5 -->

- [[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-2|Previous: Indexes and Query Plans 2]]
- [[backend/frameworks/express/03-designing-the-api-properly/020-versioning-1|The same lesson in Express]] — presenters turning one dish into two shapes
- [[languages/03-rust/09-traits|Traits]] — associated types, which part 2 builds the version trait from

## About this lesson
<!-- bite: 7ed44244-31ff-4c06-9d66-86f968bcef47 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What API versioning is" bite, outcomes trimmed to part 1, stale "lesson N" mentions now named links, its own Rust list, project tree, mistakes, tagged quiz and practice split from part 2, picture) without running the code again.
- **Level:** Advanced. Lesson 20, part 1 of 2 on versioning, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later, Axum 0.8 and sqlx 0.9. Covers safe and breaking changes, the four ways to name a version (and dated versions), domain types separated from per-version wire types, a `Kobo` newtype with `#[sqlx(transparent)]`, a migration to kobo that the checked queries flag, and `deny_unknown_fields` making one safe change unsafe for us.
- **Written:** split from the old lesson *Versioning* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12.
