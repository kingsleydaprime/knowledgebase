---
id: 3de2c1c7-c6a4-448c-8762-c994c3ea120a
---

# Versioning 2: One Set of Handlers, Two Shapes

[[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]] separated what the app knows from what it sends, and stored money in kobo. Now both shapes have to come from one set of handlers: write the handler code once, and let the compiler check one copy for v1 and one for v2. How does Rust do that?

## Before you start
<!-- bite: 9e96a9a1-67e1-4abe-bb8c-063e3f6479af -->

You should have:

1. Finished [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]], so `Dish` and `Order` are domain types with no serde, money is stored in kobo (migration `0006`), and `cargo test` passes.
2. Traits with associated types fresh — this lesson builds a `MenuVersion` trait out of them. [[languages/03-rust/09-traits|Traits]] is the refresher.

After this lesson you will be able to:

1. Fill in a version trait — associated types, constants and one default method — so each version brings its own wire types and field names.
2. Write handlers once, generic over the trait, and have the compiler make one checked copy per version.
3. Validate nested JSON and report its fields as `price.amount`.
4. Give orders the same treatment with a smaller trait, one type implementing two traits.

## What a version trait is
<!-- bite: 9e368826-5d53-4bbc-8590-5e88b84ccaaf -->

**A version trait is a trait whose associated types and constants are one version's shapes: each implementation — `V1`, `V2` — fills in its own wire types, prefix and field names, and generic code written over the trait gets one checked copy per version.**

This is part 2 of 3 on versioning. Here the handlers become generic and both versions' wire types exist. [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]] nests the two routers so both run side by side, and retires v1.

## Where we stopped
<!-- bite: 70634395-d805-4b54-99b9-d04d33b8fdf2 -->

[[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]] split the domain types from the wire, and `Dish` stopped deriving `Serialize`. But the wire types themselves don't exist yet, the handlers still send the domain `Dish` straight out, and every price still has exactly one shape. Step 4 fixes all three at once.

## Terms used in this lesson
<!-- bite: 1392046c-5a27-49c2-ba7c-d8dc414f564d -->

1. **Version trait**: This is a trait like `MenuVersion` whose associated types and constants are one version's shapes. `V1` and `V2` each implement it, choosing their own types.
2. **Associated constant**: This is a constant each implementation fixes, like `const PREFIX: &'static str = "/v1";`.
3. **Turbofish**: This is the `::<V>` spelling that names a generic function's type parameter explicitly, as in `get(get_one::<V>)`.
4. **`PhantomData<V>`**: This is a zero-size field that lets a struct mention a type it doesn't store, so `ListParams<V>` can use `V` in its validation rules.
5. **Nested validation**: This is `#[validate(nested)]`, which runs a field's own type's rules too — `Amount`'s range rules run inside `NewDishV2` — and reports their errors nested under the field's name.

## Step 4: one set of handlers, two versions
<!-- bite: 53aeb4e3-7e02-4493-bbff-2ab540ef3c45 -->

Here's the key idea: **versions differ at the edge, not inside.** v1 and v2 share the same `MenuService`, the same rules, the same store and the same database. Only the shapes at the door change.

In Go, you'd pass each handler a value saying which version it's serving, and `switch` on it. In Rust, there's a neater way: **a trait for a version, whose associated types are its shapes.** `src/menu/versions.rs`:

```rust
//! What each API version sends and receives for the menu. Versions differ here, at the door,
//! and nowhere else: v1 and v2 share one service, one store and one database.

use serde::{Deserialize, Serialize, de::DeserializeOwned};
use validator::Validate;

use super::model::{Dish, DishChanges, DishField, NewDish};
use crate::money::{Amount, Kobo};

/// One version of the menu API: its wire types, and how it names things.
pub trait MenuVersion: Send + Sync + 'static {
    /// Where this version's routes live: `/v1` or `/v2`.
    const PREFIX: &'static str;
    /// What the price field is called, in the JSON and in `sort` and `fields`.
    const PRICE: &'static str;

    type Dish: Serialize + From<Dish> + Send;
    type NewDish: DeserializeOwned + Validate + Into<NewDish> + Send;
    type DishChanges: DeserializeOwned + Validate + Into<DishChanges> + Send;

    /// `minPrice=` and `maxPrice=`, read in this version's unit.
    fn price_filter(value: i64) -> Kobo;

    /// The API name of a field, in this version.
    fn field_name(field: DishField) -> &'static str {
        match field {
            DishField::Id => "id",
            DishField::Name => "name",
            DishField::Price => Self::PRICE,
            DishField::Available => "available",
            DishField::Special => "special",
            DishField::PortionsLeft => "portionsLeft",
        }
    }

    fn field_named(name: &str) -> Option<DishField> {
        DishField::ALL.into_iter().find(|&f| Self::field_name(f) == name)
    }
}
```

Read the trait as a form each version fills in:

1. **`const PREFIX` and `const PRICE`**: **associated constants**. Each version says where it lives and what it calls the price.
2. **`type Dish: Serialize + From<Dish> + Send;`**: an **associated type**. "Each version has *some* type it sends for a dish. Whatever it is, it can be written as JSON, and made from a domain `Dish`." `NewDish` and `DishChanges` are the same idea the other way round: read from JSON, checked by validator, turned *into* the domain type.
3. **`fn price_filter(value: i64) -> Kobo;`**: `?maxPrice=2000` means ₦2,000 in v1 and 2,000 kobo in v2. Each version says how to read it.
4. **`fn field_name` has a body**: a **default method**. Every version gets it for free; only the price's name differs, through `Self::PRICE`.

The two versions are empty structs, there only to be named, and each fills in the form:

```rust
/// The first version: prices in whole naira.
pub struct V1;

/// Prices in kobo, as an amount and a currency.
pub struct V2;

impl MenuVersion for V1 {
    const PREFIX: &'static str = "/v1";
    const PRICE: &'static str = "priceNaira";
    type Dish = DishV1;
    type NewDish = NewDishV1;
    type DishChanges = DishChangesV1;

    fn price_filter(naira: i64) -> Kobo {
        Kobo::from_naira(naira)
    }
}

impl MenuVersion for V2 {
    const PREFIX: &'static str = "/v2";
    const PRICE: &'static str = "price";
    type Dish = DishV2;
    type NewDish = NewDishV2;
    type DishChanges = DishChangesV2;

    fn price_filter(kobo: i64) -> Kobo {
        Kobo(kobo)
    }
}
```

The wire types are in the same file. v1's are exactly what clients have always had, now converting from kobo:

```rust
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct DishV1 {
    id: i64,
    name: String,
    price_naira: i64,
    available: bool,
    special: bool,
    portions_left: i32,
}

impl From<Dish> for DishV1 {
    fn from(d: Dish) -> Self {
        DishV1 {
            id: d.id,
            name: d.name,
            price_naira: d.price.naira(),
            available: d.available,
            special: d.special,
            portions_left: d.portions_left,
        }
    }
}
```

and `NewDishV1` is [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]]'s `NewDish`, moved here, with a `From` that turns `price_naira` into `Kobo::from_naira(...)`. v2's carry an `Amount`:

```rust
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct DishV2 {
    id: i64,
    name: String,
    price: Amount,
    available: bool,
    special: bool,
    portions_left: i32,
}

#[derive(Debug, Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct NewDishV2 {
    #[validate(length(min = 1, max = 80, message = "must be 1 to 80 characters"))]
    name: String,
    #[validate(nested)]
    price: Amount,
    #[serde(default = "yes")]
    available: bool,
    #[serde(default)]
    special: bool,
    #[serde(default)]
    #[validate(range(min = 0, max = 1000, message = "must be from 0 to 1,000"))]
    portions_left: i32,
}
```

**`#[validate(nested)]`** says "run `Amount`'s own rules too". (The `DishChangesV1` and `DishChangesV2` types follow the same pattern.) The fields of wire types are private: nothing outside `versions.rs` builds or reads them, they only go in and out through `From`.

### The handlers, generic over the version

Now the payoff. In `src/menu/handlers.rs`, each handler takes a type parameter `V: MenuVersion` and uses `V`'s types:

```rust
async fn get_one<V: MenuVersion>(State(menu): State<MenuService>, Path(id): Path<i64>) -> Result<Data<V::Dish>, ApiError> {
    Ok(Data(menu.get(id).await?.into()))
}

async fn add<V: MenuVersion>(
    State(menu): State<MenuService>,
    ValidatedJson(new): ValidatedJson<V::NewDish>,
) -> Result<impl IntoResponse, ApiError> {
    let dish = menu.add(new.into()).await?;
    let location = [(header::LOCATION, format!("{}/menu/{}", V::PREFIX, dish.id))];
    Ok((StatusCode::CREATED, location, Data(V::Dish::from(dish))))
}
```

1. **`ValidatedJson<V::NewDish>`**: for v1 that's `ValidatedJson<NewDishV1>`, which reads `priceNaira`; for v2, `ValidatedJson<NewDishV2>`, which reads `price`. Same line, two meanings.
2. **`new.into()`** turns whichever it was into the domain `NewDish`. The service never knows which version asked.
3. **`V::Dish::from(dish)`** turns the domain `Dish` into this version's shape on the way out.
4. **`V::PREFIX`** puts the right version in the `Location` header.

And the router picks which version each route serves:

```rust
/// The menu's routes for one API version: reads for everyone, writes for the kitchen.
/// The same handlers serve every version; `V` decides the shapes at the door.
pub fn router<S, V>(staff_key: StaffKey) -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    MenuService: FromRef<S>,
    V: MenuVersion,
{
    let public = Router::new()
        .route("/menu", get(list::<V>))
        .route("/menu/specials", get(specials::<V>))
        .route("/menu/{id}", get(get_one::<V>));

    let kitchen = Router::new()
        .route("/menu", post(add::<V>))
        .route("/menu/{id}", patch(change::<V>).delete(remove))
        .route_layer(middleware::from_fn_with_state(staff_key, kitchen_only));

    public.merge(kitchen)
}
```

**`get_one::<V>`** is the turbofish from [[backend/frameworks/axum/02-the-core-backend/007-validation-1|Input Validation 1]]: "the `get_one` for this `V`". The compiler makes a separate copy of each handler for `V1` and for `V2`, each with its own types, checked separately. There's no `match version` anywhere, and no way to send a v2 dish from a v1 route: the types wouldn't line up. (`remove` has no `V`: it sends nothing back but a 204, so it's the same in every version.)

### The list, per version

[[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|Listing 1]]'s `ListParams` becomes generic too, so `sort` and `fields` accept each version's own names:

```rust
/// `GET /menu`'s query string, in this version's own words.
#[derive(Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
struct ListParams<V: MenuVersion> {
    #[serde(default = "twenty")]
    #[validate(range(min = 1, max = 100, message = "must be from 1 to 100"))]
    limit: i64,
    #[serde(default)]
    #[validate(range(min = 0, message = "can't be negative"))]
    offset: i64,
    available: Option<bool>,
    special: Option<bool>,
    #[validate(range(min = 1, message = "must be at least 1"))]
    min_price: Option<i64>,
    #[validate(range(min = 1, message = "must be at least 1"))]
    max_price: Option<i64>,
    #[validate(length(min = 1, max = 80, message = "must be 1 to 80 characters"))]
    q: Option<String>,
    #[validate(custom(function = "known_sort::<V>"))]
    sort: Option<String>,
    #[validate(custom(function = "known_fields::<V>"))]
    fields: Option<String>,
    #[serde(skip)]
    version: PhantomData<V>,
}
```

1. **`PhantomData<V>`** is a field of size zero that says "this struct is about `V`". A struct can't have a type parameter it never uses, and nothing else in `ListParams` mentions `V`. `#[serde(skip)]` means it's never read from the query.
2. **`custom(function = "known_sort::<V>")`** calls the rule for this version: `known_sort` uses `V::field_named`, so `sort=priceNaira` is valid on v1 and refused on v2, with a message listing v2's names.

`list` reads `min_price` and `max_price` with `V::price_filter`, and `only_fields` trims the `V::Dish`'s JSON, whichever shape it is.

### Orders

Orders get the same treatment, with a smaller trait, because only the total differs. `src/orders/versions.rs`:

```rust
pub trait OrderVersion: Send + Sync + 'static {
    const PREFIX: &'static str;
    type Order: Serialize + From<Order> + Send;
}

impl OrderVersion for crate::menu::V1 {
    const PREFIX: &'static str = "/v1";
    type Order = OrderV1;
}

impl OrderVersion for crate::menu::V2 {
    const PREFIX: &'static str = "/v2";
    type Order = OrderV2;
}
```

**One type can implement two traits.** `V1` is a `MenuVersion` *and* an `OrderVersion`, so "version 1" is one name across the whole API. `OrderV1` has `total_naira`, `OrderV2` has `total: Amount`, each with a `From<Order>`. The order handlers become generic in the same way: `place::<V>`, `get_one::<V>`, `list::<V>`, `set_status::<V>`.

## Step 5: a bug the new shape found
<!-- bite: 473b2167-7106-4b3f-9af2-bd3192b59577 -->

Send v2 a price of 0 kobo, and the answer is a 400 `invalid-fields`... with no `errors` list at all. The client is told something is wrong, and not what.

Here's why. [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s `From<ValidationErrors>` read `errors.field_errors()`, which gives the errors of *this* struct's own fields. But `price.amount` belongs to the nested `Amount`, and validator reports it as a whole struct of errors under `price`. `field_errors()` skips those. Nothing nested existed until now, so nobody noticed.

The fix walks the errors all the way down, in `src/http/extract.rs`:

```rust
/// Every bad field, including inside nested structs (`price.amount`) and lists (`items[0].quantity`).
fn collect_fields(errors: &ValidationErrors, prefix: &str, out: &mut Vec<FieldError>) {
    for (field, kind) in errors.errors() {
        let name = if prefix.is_empty() { camel_case(field) } else { format!("{prefix}.{}", camel_case(field)) };
        match kind {
            ValidationErrorsKind::Field(errors) => out.extend(errors.iter().map(|e| FieldError {
                field: name.clone(),
                message: e.message.as_deref().unwrap_or(&e.code).to_string(),
            })),
            ValidationErrorsKind::Struct(inner) => collect_fields(inner, &name, out),
            ValidationErrorsKind::List(items) => {
                for (i, inner) in items {
                    collect_fields(inner, &format!("{name}[{i}]"), out);
                }
            }
        }
    }
}
```

and `From<ValidationErrors>` starts with `let mut fields = Vec::new(); collect_fields(&errors, "", &mut fields);`, then sorts as before.

1. **`ValidationErrorsKind`** has three variants: errors on a plain field, a nested struct's errors, or a list's errors by position. The `match` must handle all three, so a list of nested things is covered before one exists.
2. **It calls itself** for nested structs and lists: a **recursive** function. Each level adds its name to the `prefix`, so `price` then `amount` becomes `price.amount`.

Now a v2 dish with no name and a price of 0:

```text
"errors":[{"field":"name","message":"must be 1 to 80 characters"},
          {"field":"price.amount","message":"must be from 1 kobo to ₦1,000,000"}]
```

## Seeing the trait filled in two ways
<!-- bite: cffd1831-d6ee-4c1b-a019-8d1caa615405 -->

The form, the two versions filling it in, and the copies the compiler checks.

![The MenuVersion trait as a form each version fills in: V1 chooses PREFIX /v1, PRICE priceNaira and Dish = DishV1; V2 chooses /v2, price and Dish = DishV2; each handler is generic over the trait (get_one::<V1>, get_one::<V2>, ...) so the compiler checks one copy per version, and every copy calls the one shared MenuService, which never knows which version asked](../../../images/ax-version-trait.svg)

## The Rust in this lesson
<!-- bite: 2d6949b6-c6a9-4eef-9da4-8e4f3458c697 -->

1. **Traits with associated types, `type Dish: Serialize + From<Dish> + Send;`**: each implementation chooses its own type, with bounds. (Domain and wire types, and the `Kobo` newtype, are [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]]'s list.)
2. **Associated constants, `const PREFIX: &'static str;`**.
3. **Default methods** in a trait, using `Self::PRICE`.
4. **Empty structs as type-level names, `pub struct V1;`**, and one type implementing two traits.
5. **Generic handlers, `async fn get_one<V: MenuVersion>(...)`**, chosen with the turbofish, `get(get_one::<V>)`.
6. **`PhantomData<V>`**: a zero-size field that lets a struct mention a type it doesn't store.
7. **`#[validate(nested)]`**, and **`ValidationErrorsKind`**'s three variants.
8. **A recursive function**, `collect_fields`, building names as it goes down.

## Your project so far
<!-- bite: fab1027a-5d67-4d10-8132-14579578b649 -->

```text
mama-put/
└── src/
    ├── http/
    │   └── extract.rs     ← collect_fields: nested and list errors as price.amount, items[0]
    ├── menu/
    │   ├── versions.rs    ← NEW: MenuVersion, V1, V2; DishV1/V2, NewDishV1/V2, DishChangesV1/V2
    │   └── handlers.rs    ← every handler generic over V; ListParams<V>
    └── orders/
        ├── versions.rs    ← NEW: OrderVersion for V1 and V2; OrderV1, OrderV2
        └── handlers.rs    ← every handler generic over V
```

Only the new and changed files are shown. (The routers in `lib.rs` don't nest the versions yet — that's [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]].)

## Common mistakes
<!-- bite: daab9ff4-0424-41a9-a67e-ae7133fb0759 -->

1. **A `match version` inside handlers.** It grows with every version and every handler. Let the trait's associated types carry the difference.
2. **One pasted handler per version.** Two copies of the same logic drift apart the first time one is fixed and the other isn't. Write it once, generic over the trait.
3. **Reading only `field_errors()` after touching nested types.** validator puts the nested struct's errors under its field name, so `price.amount` silently vanishes from the answer — the client is told something is wrong, and not what. Walk all three kinds.
4. **Accepting either version's names everywhere.** `sort=priceNaira` on v2 must be refused with v2's names listed. The custom rules go through `V::field_named`, per version.

(Breaking the unversioned paths, header versioning without `Vary`, and switching a version off by date alone are [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]]'s mistakes.)

## Check your understanding
<!-- bite: 59297a70-9509-482d-b4fb-f19529af5664 -->

Try each one before you open the answer. (The first two questions — which change is more dangerous, and why `Dish` no longer derives `Serialize` — are [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]]'s quiz now.)

1. <!-- q: open id="a8eef18f" -->
   In `MenuVersion`, what does `type NewDish: DeserializeOwned + Validate + Into<NewDish> + Send;` promise, and who chooses the type?

   <details><summary>Answer</summary>

   That whatever type a version picks can be read from JSON into owned data, has validator rules, can be turned into the domain `NewDish`, and can move between threads. Each version chooses its own type in its `impl MenuVersion`: `NewDishV1` for `V1`, `NewDishV2` for `V2`.

   </details>

2. <!-- q: open id="e28e2bb9" -->
   How does `ValidatedJson<V::NewDish>` read `priceNaira` on one route and `price` on another, from the same line of code?

   <details><summary>Answer</summary>

   The handler is generic: `add::<V1>` and `add::<V2>` are two separate copies made by the compiler. In the first, `V::NewDish` is `NewDishV1`, which reads `priceNaira`; in the second, it's `NewDishV2`, which reads `price`.

   </details>

3. <!-- q: open id="5603f12b" -->
   Why does `ListParams<V>` need a `PhantomData<V>` field?

   <details><summary>Answer</summary>

   Because a struct can't have a type parameter it doesn't use, and nothing else in `ListParams` mentions `V`. The parameter is there so the custom rules can be `known_sort::<V>`. `PhantomData<V>` uses `V` without storing anything, and `#[serde(skip)]` keeps it out of the query.

   </details>

4. <!-- q: open id="fd6ba456" -->
   A v2 dish with a price of 0 got a 400 with no `errors`. Why, and what fixed it?

   <details><summary>Answer</summary>

   validator reports a nested struct's errors as a struct of errors under `price`, and [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s code only read `field_errors()`, this struct's own fields, so `price.amount` was skipped. `collect_fields` walks nested structs and lists too, building names like `price.amount`.

   </details>

5. <!-- q: open id="15afbcf2" -->
   `field_name` is written once in the trait, yet answers `priceNaira` for V1 and `price` for V2. How?

   <details><summary>Answer</summary>

   The price arm reads `Self::PRICE` — an associated constant each implementation fixes (`"priceNaira"` in `impl MenuVersion for V1`, `"price"` in V2's). It's a default method: one body, and `Self` is whichever version the copy was made for.

   </details>

## Practice
<!-- bite: 80e20c5d-1ea1-4265-8fb2-6fa8c60b3778 -->

1. Write a `#[sqlx::test]` that adds a dish through v2's types at ₦200.50 and reads it back through v1's, checking the 200.
2. Test the per-version list rules: `sort=priceNaira` is refused on v2 with a message listing v2's names (`price`, not `priceNaira`), and accepted on v1; `fields=name,price` works on v2 and is refused on v1.
3. Validate a `NewDishV2` with an empty name and a price of 0 through the same path the handler uses, and assert both errors come back named `name` and `price.amount`. Then break `collect_fields` back to `field_errors()` only, watch the test fail, and put it back.

**Done when** every menu and order handler is generic over its version trait with per-version wire types, `sort`/`fields` speak each version's own names, nested validation errors are reported as `price.amount`, and `cargo test` passes. (Nothing serves the versions by URL yet — the router builder can make either version's routes, but `lib.rs` doesn't choose between them.)

## Before moving on
<!-- bite: a3228825-209e-40d3-96f0-acc2f903fdad -->

The handlers are written once now. Each version fills in the trait's form — its wire types, its prefix, its price's name — and the compiler checks a separate copy of every handler for each, calling the same service underneath. And the nested-validation hole the new shape found is closed: `price.amount` reaches the client by name.

But in the running app nothing has changed: there are still no versioned URLs, and clients from before versioning still call `/menu` with no prefix at all.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3: Running Two Versions and Retiring One]]. Both routers nested in one app — `/v1`, the old paths, and `/v2` — the header way, and v1 retired with a sunset date.

## Related
<!-- bite: 75fd805c-4977-48a2-af8d-370e15e2d4fb -->

- [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Previous: Versioning 1]]
- [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Next: Versioning 3]]
- [[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|The same lesson in net/http]] — a `Version` value passed to handlers, and a mux inside a mux
- [[backend/03-api-engineering/index|API Design]] — resources, and what makes a change breaking
- [[languages/03-rust/09-traits|Traits]] — associated types, constants and default methods

## About this lesson
<!-- bite: 01a9d87a-ce08-467a-89f0-637b6a8d9a05 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, front matter, picture, tagged quiz, stale "lesson N" mentions now named links), then split again the same day (his call) — steps 6–7 moved to [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]] and 022–098 renumbered +1 — without running the code again.
- **Level:** Advanced. Lesson 21, part 2 of 3 on versioning, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later, Axum 0.8, sqlx 0.9 and validator 0.21. Covers a `MenuVersion` trait with associated types, constants and default methods so handlers are written once and instantiated per version with the turbofish, `OrderVersion` with one type implementing two traits, `PhantomData` for a generic query struct whose `sort`/`fields` rules are per-version, and `#[validate(nested)]` with a recursive walk of `ValidationErrorsKind` reporting `price.amount`. Serving both versions and retiring v1 are in [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|Versioning 3]]; breaking changes, domain/wire split and the `Kobo` newtype are in [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]].
- **Written:** split from the old lesson *Versioning* on 2026-12-10 into 2 parts; this part (steps 4–5) split again on 2026-12-12 into parts 2 and 3 of 3.
