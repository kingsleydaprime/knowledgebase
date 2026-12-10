---
id: 9b98edb7-9730-4a59-b1f4-cb24f6e177af
---

# Versioning 1: Breaking Changes and Presenters

**Versioning an API means letting it change in ways that would break existing clients, without breaking them: old clients keep the old version, new clients get the new one, and the old one is retired on a date everyone was told about.** In Axum, the versions are just routers nested under `/v1` and `/v2`. The interesting part is Rust's: one set of handlers, written once, made generic over a **version trait** whose associated types are each version's shapes.

## Before you start
<!-- bite: 35614707-cff7-4e54-bdf6-acc18e7620f6 -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|lesson 9]], so the menu and orders have filtered, sorted, paged lists, and `cargo test` passes.
2. Met traits with associated types, like `Iterator`'s `type Item`. If not, skim [[languages/03-rust/09-traits|Traits]].

After this lesson you will be able to:

1. Say which changes break clients and which don't, and prefer adding to changing.
2. Choose between versioning in the path, a header, the media type or the query.
3. Keep the app's own types separate from what each version sends, and store money in kobo.
4. Write handlers once, generic over a `MenuVersion` trait with associated types, and serve v1 and v2 from them.
5. Validate nested JSON and report its fields as `price.amount`.
6. Deprecate v1 with `Deprecation`, `Sunset` and `Link` headers, and answer 410 Gone after the date.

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

One thing to admit: `deny_unknown_fields` from lesson 6 makes one "safe" change unsafe for *us*. A client that sends a new optional field to an old server gets a 400. That's the trade we chose: typos are caught, and servers must be updated before clients start sending new fields.

## Step 2: the four ways to say which version
<!-- bite: f434a029-7b29-449c-aa2f-ad9bfa2c89d3 -->

| Way | Looks like | Good | Costs |
|---|---|---|---|
| **In the path** | `GET /v2/menu` | obvious in every log line, browser and `curl`; easy to route and cache | the URL changes |
| **In a header** | `Api-Version: 2` | URLs stay clean | invisible in a browser, easy to forget; caches must be told (`Vary`) |
| **By media type** | `Accept: application/vnd.mamaput.v2+json` | the most correct by HTTP's rules | awkward to type and test |
| **By query parameter** | `GET /menu?api-version=2` | easy to add | mixes versions with filters |

There's a fifth style worth knowing: **dated versions**, like Stripe's `Stripe-Version: 2026-11-01`. Every breaking change gets a date, and each client is pinned to the date it signed up. Powerful, and a lot of work.

For Mama Put we choose **the path**, like the Go and Express versions. It's what most public APIs do, and anyone can see the version in a log line. Practice 4 does it with a header instead; the handlers wouldn't change at all.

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

`migrations/0004_prices_in_kobo.sql`:

```sql
-- Paystack works in kobo, and so do we from now on. ₦1 is 100 kobo.
ALTER TABLE dishes RENAME COLUMN price_naira TO price_kobo;
UPDATE dishes SET price_kobo = price_kobo * 100;

ALTER TABLE orders RENAME COLUMN total_naira TO total_kobo;
UPDATE orders SET total_kobo = total_kobo * 100;
```

sqlx runs each migration in a transaction, so it's either fully done or not at all. Run `sqlx migrate run`, then build: **the compiler now lists every query that mentions `price_naira`**, because lesson 8's checked queries ask the database, and that column is gone. That's the payoff of checked SQL, on the day you need it most. In each one, `price_naira` becomes `price_kobo AS "price: Kobo"` (and `total_naira` becomes `total_kobo AS "total: Kobo"`), and values sent in use the number inside: `new.price.0`.

One honest warning. This migration is safe here because Mama Put isn't live yet: we stop the app, migrate, start the new code. On a live system, the old code would still be reading `price_naira` for a few seconds after the rename, and fail. Live systems change columns in steps ("add the new column, write both, switch reads, drop the old"), which lesson 39 shows.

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

`#[sqlx(rename = "price_kobo")]` is for lesson 9's `QueryBuilder` list, which builds a `Dish` from columns by name; the checked queries rename it themselves, with `AS "price: Kobo"`. In `orders/model.rs`, `Order` loses `Serialize` the same way, and its `total_naira: i64` becomes `total: Kobo`. `NewOrder` and `StatusChange` stay as they are: they have no money in them, so they're the same in both versions.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2: Running Two Versions and Retiring One]].

## About this lesson
<!-- bite: d8e14588-a7bb-4959-a535-8b57dce04c65 -->

Part 1 of 2 of the old lesson *Versioning*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|Versioning 2: Running Two Versions and Retiring One]] until it is brought to the standard.
