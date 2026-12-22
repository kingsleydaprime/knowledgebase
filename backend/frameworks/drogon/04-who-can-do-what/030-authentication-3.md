---
id: 7047f333-ca77-43db-9ed3-86b28a847f31
---

# Authentication 3: The Current User and the Routes

**The current user is the person a request comes from, found once from its token and then handed to every handler that needs it.**

## Before you start
<!-- bite: 2321cdba-1c65-4c8d-ac94-2f1c569345b4 -->

You should have `AccessTokens` and `AuthService` from [[backend/frameworks/drogon/04-who-can-do-what/029-authentication-2|029 — Authentication 2]], and the filter `KitchenOnly` from [[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1]].

After this lesson you will be able to:

1. Find the caller in a filter, and read them safely in a handler.
2. Open the five routes for accounts.
3. Give each new order an owner that nobody can fake.
4. Retire the shared staff key.
5. Attack your own login, and see it hold.

## What the current user is
<!-- bite: 61177fe5-4aa6-4809-99b7-2d7556df5fee -->

The phone now has a token. It sends it in a header with every request:

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Bearer** means "whoever carries this". Somebody has to read that header, check the token and work out who it is. If each handler did it, one of them would forget, and that one would be open to everybody.

So a **filter** does it, before the handler runs. If the token is bad, the handler never starts. If it's good, the filter leaves a note on the request: this is user 42, a customer. The handler reads the note.

## Think of it like this
<!-- bite: edbb319b-1e06-49fe-b4f0-226f13aa1352 -->

At a wedding, one person stands at the gate and checks the invitations. You get a name tag. Inside, the people serving food read your tag, and nobody asks for your invitation again.

They also don't ask *you* to say who you are. If they did, everybody would be the bride's brother.

**Where the picture stops working:** one gate guards the whole hall. In Drogon, each route has its own gate, and you must name it. A route with no filter has no gate at all.

## Terms used in this lesson
<!-- bite: da4801c7-2dfa-42c6-b68a-d64335208855 -->

1. **Current user**: This is the ID and role taken from the token of this request.
2. **Bearer token**: This is a token that works for whoever carries it.
3. **Attributes**: This is a small bag on each Drogon request, where a filter can leave something for the handler.
4. **`401 Unauthorized`**: This means "I don't know who you are". The name is confusing, but it's about logging in.
5. **`403 Forbidden`**: This means "I know who you are, and you may not do this".

## Step 1: read the header
<!-- bite: d2c54f27-549a-4e5f-91f7-898b8ffb5af7 -->

In a new file, `src/filters/AuthFilters.h`:

```cpp
inline auth::CurrentUser readUser(const drogon::HttpRequestPtr &req)
{
    const std::string &header = req->getHeader("Authorization");
    if (header.empty())
        throw shared::unauthenticated("login-required", "Please log in first.");
    if (!header.starts_with("Bearer "))
        throw shared::unauthenticated("bad-authorization-header",
                                      "Send: Authorization: Bearer <token>");
    try {
        return shared::appServices().accessTokens.verify(header.substr(7));
    }
    catch (const std::exception &) {
        throw shared::unauthenticated("invalid-token", "Your login has ended. Please refresh.");
    }
}
```

"Bearer " has $7$ characters, so `substr(7)` is the token.

There are three codes, because an app must do three different things: show the login page, fix a bug, or refresh. But `invalid-token` doesn't say whether the token was old or changed. That goes to nobody.

## Step 1: the filter
<!-- bite: be374565-2f10-440e-8344-8545b3b126e0 -->

```cpp
class LoginRequired : public drogon::HttpCoroFilter<LoginRequired>
{
public:
    drogon::Task<drogon::HttpResponsePtr> doFilter(const drogon::HttpRequestPtr &req) override
    {
        req->attributes()->insert("user", readUser(req));
        co_return nullptr;  // nothing to answer, so carry on
    }
};
```

This is a **coroutine** filter. It's shorter than the filters you've written, for two reasons:

1. You return an answer to stop the request, or `nullptr` to let it through.
2. If it throws, Drogon passes the error to the app's exception handler. That's the door you built in [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|014 — Data with PostgreSQL 2]], so the 401 gets the same shape as every other problem.

## Step 1: read the user in a handler
<!-- bite: a2deda95-05e7-4e8f-97b1-b008d70d32ce -->

```cpp
inline auth::CurrentUser currentUser(const drogon::HttpRequestPtr &req)
{
    if (!req->attributes()->find("user"))
        throw std::logic_error("this route doesn't name LoginRequired");
    return req->attributes()->get<auth::CurrentUser>("user");
}
```

Why not only the last line? Because `get` doesn't complain when there's nothing there. It gives you an empty `CurrentUser`, with whatever ID an empty one has. If you forgot the filter, orders would quietly go to a user who doesn't exist. This way you get a 500 and a clear line in the log, the first time you try the route.

One more thing for the 401. HTTP says it must tell the client how to log in. In `problemResponse`:

```cpp
if (status == 401) resp->addHeader("WWW-Authenticate", "Bearer");
```

## Seeing the current user
<!-- bite: 6ee7598b-4110-4e40-8495-8290448f7c9d -->

![With no token or a bad one the filter answers 401 and the handler never runs, and with a good token it puts the user on the request and the handler reads it](../../../images/drogon5-current-user.svg)

The database isn't in the picture. The filter only checks a signature.

## Step 2: the shapes
<!-- bite: e45dba7b-ea57-4984-89ad-aedff847c4b1 -->

The bodies get shapes, as in [[backend/frameworks/drogon/03-designing-the-api-properly/026-api-docs-1|026 — API Docs with OpenAPI 1]], so they're checked and described by one table. In `src/auth/AuthShapes.cpp`:

```cpp
const Shape kSignUp{
    {.name = "email", .type = "string", .min = 3, .max = 254},
    {.name = "name", .type = "string", .min = 1, .max = 80},
    {.name = "password", .type = "string", .about = "A long one is best", .min = 10, .max = 128}};

const Shape kLogIn{
    {.name = "email", .type = "string", .min = 3, .max = 254},
    {.name = "password", .type = "string", .min = 1, .max = 128}};

const Shape kRefresh{{.name = "refreshToken", .type = "string", .min = 43, .max = 43}};
```

1. **Length, and no other rules.** "One capital and one symbol" gives you `Password1!`. A long sentence is better, and easier to remember.
2. **There's no `role`.** If somebody sends one, nothing reads it.
3. **Login has no minimum of ten**, or your answer would teach a stranger the rule.

The email must also have an `@` with something on each side. You only really know it's right when a message to it arrives.

## Step 2: the five routes
<!-- bite: 26f44e9d-5224-4478-8c1e-b98b47451445 -->

```cpp
ADD_METHOD_TO(AuthController::signUp, "/auth/signup", drogon::Post);
ADD_METHOD_TO(AuthController::logIn, "/auth/login", drogon::Post);
ADD_METHOD_TO(AuthController::refresh, "/auth/refresh", drogon::Post);
ADD_METHOD_TO(AuthController::logOut, "/auth/logout", drogon::Post);
ADD_METHOD_TO(AuthController::me, "/auth/me", drogon::Get, "LoginRequired");
```

They all look like this one:

```cpp
drogon::Task<drogon::HttpResponsePtr> AuthController::logIn(drogon::HttpRequestPtr req)
{
    const Json::Value body = shared::checkedBody(req, kLogIn);  // or a 400
    const Tokens tokens = co_await authService().logIn(
        shared::trimmed(body["email"].asString()), body["password"].asString());
    co_return tokensResponse(tokens, 200);
}
```

- **`checkedBody`** is a small helper: get the JSON, run `check`, throw the issues.
- **`tokensResponse`** writes `accessToken`, `refreshToken` and `"expiresIn": 900`, with the header `Cache-Control: no-store`, so nothing on the way keeps a copy.
- Never trim the **password**. A space may be part of it.
- `signUp` answers 201, and `logOut` 204. `me` sends the ID, email, name and role from the database, never the hash.

## Step 3: an order gets its owner
<!-- bite: 98354481-bd70-4217-9201-1afd8e49ad13 -->

`NewOrder` gets an `int64_t customerId`, and the handler fills it in:

```cpp
NewOrder input = parseNewOrder(body);
input.customerId = currentUser(req).id;
```

It comes from the **token**, never from the body. If the body could say `"customerId": 7`, Ada could send Bayo the bill.

Pass it on through `place` and `placeTakingPortions`, and the `INSERT` gets one more column, `customer_id`. `Order` gets an `std::optional<int64_t> customerId`, because the old orders have none.

Now name the filter on the three routes customers use:

```cpp
ADD_METHOD_TO(OrdersController::placeOrder, "/orders", drogon::Post, "LoginRequired");
ADD_METHOD_TO(OrdersController::getOrder, "/orders/{orderId}", drogon::Get, "LoginRequired");
ADD_METHOD_TO(OrdersController::changeOrder, "/orders/{orderId}", drogon::Patch, "LoginRequired");
```

This breaks last year's app: it can't order without a login. An order needs an owner, so there's no way round it. Announce it with a date, like a version.

## Step 4: retire the staff key
<!-- bite: 0fe92489-e21b-47db-ae7b-c8aeeac91647 -->

`KitchenOnly` moves to `AuthFilters.h`, and looks at the role instead of a key:

```cpp
class KitchenOnly : public drogon::HttpCoroFilter<KitchenOnly>
{
public:
    drogon::Task<drogon::HttpResponsePtr> doFilter(const drogon::HttpRequestPtr &req) override
    {
        const auth::CurrentUser user = readUser(req);
        if (user.role != "staff" && user.role != "admin")
            throw shared::AppError(shared::ErrorKind::Forbidden, "kitchen-only",
                                   "Kitchen staff only.");
        req->attributes()->insert("user", user);
        co_return nullptr;
    }
};
```

The name is the same, so not one route has to change.

And now the kitchen can sign its work. In `removeDish`:

```cpp
LOG_INFO << "user " << currentUser(req).id << " removed dish " << id;
```

Who deleted the jollof? Now there's an answer.

## Step 4: the first member of staff
<!-- bite: c6820a1d-48e5-4241-be54-667a191b50ae -->

Signing up always makes a customer. So who makes the first cook? You do, once, in the database:

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put -c \
  "UPDATE users SET role = 'staff' WHERE lower(email) = 'tunde@example.com';"
```

Tunde tries to add a dish, and still gets a 403. Why? His token was signed before the change, and it says `customer`. He refreshes, the service reads his role again, and the new token says `staff`.

It works the same way when he leaves. Set his role back and revoke his refresh tokens. His last access token still works, for $15$ minutes at most. And Kemi doesn't notice anything, because she has her own.

## Step 5: attack your own login
<!-- bite: b468596e-9aa2-45c8-90d0-5fed1b04108b -->

```bash
API=localhost:8080
curl -s $API/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
TOKEN=<paste the accessToken>
curl -s $API/auth/me -H "Authorization: Bearer $TOKEN"
curl -si $API/orders -H "Content-Type: application/json" -d '{"dishId":1,"quantity":2}'
```

The last one has no token, so it's a 401. Now be the thief. Say what you expect before each one:

| Attack | What should happen |
|---|---|
| change one letter in the middle of the token | 401 `invalid-token` |
| a wrong password, then an unknown email | the same answer, in about the same time |
| refresh twice with the **same** refresh token | 200, then 401 `refresh-token-reused` |
| then use the **new** refresh token | 401, because everything was revoked |
| sign up with `"role":"admin"` | 201, and `/auth/me` says `customer` |
| Ada calls `DELETE /v2/menu/1` | 403 `kitchen-only` |

**Done when** all six match.

## Worked example 1: which lock is on which door?
<!-- bite: 92d20d87-9eeb-4880-af7d-b4ae11d28dd0 -->

**What we know.** The menu has $8$ routes at $3$ addresses: $3$ are open and $5$ are for the kitchen. Orders have $3$ for customers and $3$ for the kitchen. Accounts have $4$ open ones, and `/auth/me`. There are $2$ open root routes.

**Unknown.** The number of routes with each lock $= ?$

$$
\begin{aligned}
\text{open} &= 3 \times 3 + 4 + 2 = \mathbf{15} \\
\text{login} &= 3 + 1 = \mathbf{4} \\
\text{kitchen} &= 5 \times 3 + 3 = \mathbf{18} \\
\text{all} &= 15 + 4 + 18 = \mathbf{37}
\end{aligned}
$$

![37 operations: 15 are open, 4 need a login and 18 need kitchen staff](../../../images/drogon5-locks.svg)

**In words.** It was $32$, and we added $5$. Count the open ones by name now and then. That's where a forgotten filter hides.

## Worked example 2: the documents grow
<!-- bite: 8617fd17-c418-486c-bf83-c91a7edd6f95 -->

**What we know.** Each document had $8$ menu and $6$ order operations. The $5$ account operations go in both. $10$ operations are left out on purpose.

**Unknown.** The operations in each document, and how many are described $= ?$

$$
\begin{aligned}
\text{one document} &= 8 + 6 + 5 = \mathbf{19} \\
\text{described} &= 8 + 8 + 6 + 5 = \mathbf{27} \\
\text{check: } 27 + 10 &= 37
\end{aligned}
$$

![Each document has 19 operations, and 27 different ones are described, which with the 10 left out makes 37](../../../images/drogon5-docs.svg)

**In words.** The sum gives all $37$, so nothing is hiding.

## Worked example 3: Tunde's last minutes
<!-- bite: e4c7ff04-18b1-4fd4-a296-e03b4fa683b4 -->

**What we know.** Tunde's access token was made at $10{:}00$ and lasts $15$ minutes. At $10{:}04$ you take his staff role away and revoke his refresh tokens.

**Unknown.** How long can he still change the menu $= ?$

$$
\begin{aligned}
\text{token ends} &= 10{:}00 + 15 \text{ min} = 10{:}15 \\
\text{left} &= 10{:}15 - 10{:}04 = \mathbf{11} \text{ minutes}
\end{aligned}
$$

![Tunde's role goes at 10:04 but his token says staff until 10:15, 11 minutes more](../../../images/drogon5-tunde.svg)

**In words.** For a menu, that's all right. For moving money it wouldn't be, and you'd ask the database for the role on those few routes.

## Common mistakes
<!-- bite: bc47fe0c-6968-4839-9c42-f021588b9e28 -->

1. **Taking the user's ID from the body or the address.** The caller writes those. Only the token is checked.
2. **Forgetting the filter on a new route.** `currentUser` fails loudly, but a handler that never asks for the user stays open and silent.
3. **Answering 403 when nobody is logged in.** Say 401, so the app knows to log in.
4. **Logging the `Authorization` header.** For $15$ minutes, your log file is a list of open accounts.
5. **Hiding the kitchen's buttons in the app and calling it security.** Anyone can use `curl`. The server must check.

## Check your understanding
<!-- bite: 4d7712ee-a505-4539-8f92-21c27d772f21 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a54cb6b0" -->
   A member of a gym is logged in and tries to open the page for trainers. Which status is right?

   - [ ] 400
   - [ ] 401
   - [x] 403
   - [ ] 500

   <details><summary>Answer</summary>

   The server knows who it is, and this person may not do it. 401 would tell them to log in, and they already have.

   </details>

2. <!-- q: mcq id="eafe6f4f" -->
   In Drogon, a coroutine filter returns `nullptr`. What happens next?

   - [ ] The client gets an empty answer
   - [x] The request goes on to the next filter or the handler
   - [ ] The client gets a 500
   - [ ] The filter runs again

   <details><summary>Answer</summary>

   `nullptr` means "I have no answer to give". Returning a response stops the request there.

   </details>

3. <!-- q: mcq id="85e85ff0" -->
   A manager gives a cashier the role `supervisor` in the database. The cashier's app still gets a 403. What's the likely reason?

   - [ ] The database hasn't saved it yet
   - [ ] Roles can't be changed after sign-up
   - [x] The token was signed before the change, and still has the old role
   - [ ] The cashier's password is wrong

   <details><summary>Answer</summary>

   A signed token isn't looked up, so it keeps saying what was true when it was made. After a refresh or a new login, the new role is there.

   </details>

4. <!-- q: gap id="db5dc1df" answers="bearer" -->
   In the header `Authorization: ___ eyJhbGci...`, the missing word means "whoever carries this".

   <details><summary>Answer</summary>

   Bearer. Whoever has the token can use it, so it must stay secret.

   </details>

5. <!-- q: open id="2ed3fad1" -->
   A blog has `POST /comments` with the body `{"userId": 12, "text": "Nice!"}`. The route needs a login. What can a logged-in reader still do wrong, and how do you fix it?

   <details><summary>Answer</summary>

   They can put somebody else's `userId` in the body, and write a comment in that person's name. Being logged in doesn't stop it, because nobody compares the two. Remove `userId` from the body, and take the ID from the token.

   </details>

## Check your understanding: worked problems
<!-- bite: b3f01c24-7cbd-40a1-bcd4-4d9bc6203f1c -->

1. <!-- q: exact id="5460594c" answer="26" -->
   A library API has $6$ book routes at $2$ addresses. At each address, $2$ are open and $4$ are for librarians. There are also $9$ member routes that need a login, and $5$ open account routes. How many routes are there in all?

   <details><summary>Answer</summary>

   $6 \times 2 + 9 + 5 = \mathbf{26}$.

   </details>

2. <!-- q: exact id="b0e1ae16" answer="9" -->
   In that same kind of API, $2$ book routes are open at each of $2$ addresses, and $5$ account routes are open. How many routes can a stranger call?

   <details><summary>Answer</summary>

   $2 \times 2 + 5 = \mathbf{9}$. Those are the ones to check by name.

   </details>

3. <!-- q: exact id="f72d0c5d" answer="13" -->
   A driver's token is made at $18{:}30$ and lasts $20$ minutes. The company blocks the driver at $18{:}37$, and nothing looks at the database. For how many minutes does the token still work?

   <details><summary>Answer</summary>

   It ends at $18{:}50$, and $18{:}50 - 18{:}37 = \mathbf{13}$ minutes.

   </details>

4. <!-- q: exact id="3010bb30" answer="31" -->
   An API has $24$ operations, and a team adds $3$ for accounts and $4$ for reviews. How many does it have now?

   <details><summary>Answer</summary>

   $24 + 3 + 4 = \mathbf{31}$.

   </details>

## Practice
<!-- bite: 1c305751-157a-46b0-b32c-106a21cad638 -->

1. **Wire it in.** `AppServices` gets `hasher`, `accessTokens` (with `requiredEnv("JWT_SECRET")`), `users`, `refreshTokens` and `authService`, in that order, because each needs the ones before it. Delete the old `KitchenOnly` and every `X-Staff-Key`.
2. **Describe it.** Add a row for each of the five routes in `Operations.cpp`, and a `bool login` beside `kitchen`. Replace `staffKey` with a `bearerAuth` scheme (`type: http`, `scheme: bearer`). Then let the audit look at `/auth/` too.
3. **Forget a filter.** Take `"LoginRequired"` off `POST /orders`, and place an order. Read the log, and put it back.

**Done when** the six attacks fail as they should, `grep -r demo-staff-key src` finds nothing, each document has $19$ operations, and the "Authorize" button on `/docs` lets you place an order.

## Your project so far
<!-- bite: 0f089ed8-f4ef-45b2-8856-fdec03d11c71 -->

```text
mama-put-api/src/
├── main.cpp                     ← the audit covers /auth/
├── filters/
│   ├── RequestFilters.h         ← the old KitchenOnly is gone
│   └── AuthFilters.h            ← NEW: readUser, LoginRequired, KitchenOnly, currentUser
├── auth/
│   ├── AuthShapes.h, .cpp       ← NEW: three bodies
│   ├── AuthController.h, .cpp   ← NEW: five routes
│   └── PasswordHasher, AccessTokens, RefreshTokens, UsersStore, AuthService
├── orders/                      ← each order has a customerId
├── docs/                        ← five more rows, bearerAuth
└── shared/
    ├── AppServices.h            ← five new members
    └── Responses.h              ← WWW-Authenticate, checkedBody
```

Only the changed files are shown. The API has $37$ operations.

## Before moving on
<!-- bite: 88b715bf-0ca5-459e-9ae1-da2478b56159 -->

Every order has an owner, and every cook has a name. But look at `GET /orders/7`. Ada is logged in, so the filter lets her through, and order 7 is Bayo's. She can read it, and even change it. Knowing who she is was only the first half. Where do the rules about what she may do belong?

**Next:** [[backend/frameworks/drogon/04-who-can-do-what/031-authorization-1|031 — Authorization 1: One Policy, Checked at the Door]].

## Related
<!-- bite: ecb519b0-07bb-4b9d-90cd-8857bdb2e7c4 -->

- [[backend/07-auth/01-authentication-1/index|Authentication 1]] in the core — the idea in any framework
- [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|The same step in Express]]
- [[backend/frameworks/drogon/02-the-core-backend/005-middleware|005 — Middleware]] — what a filter is

## About this lesson
<!-- bite: 8e97239a-966d-4581-b927-b066b38c5385 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`HttpCoroFilter` in `HttpFilter.h`, which passes a thrown error to the exception handler, and `Attributes::get`, which returns an empty value for a missing key). Still to check: the six attacks, a 401 from a filter in the usual problem shape with its request ID, and an old-version menu route that names both `KitchenOnly` and `OldVersion`. The counts are asserted in `scripts/diagrams/drogon_batch5.py`.
- **Level:** Intermediate. Lesson 030 of [[backend/frameworks/drogon/index|Drogon]], part 3 of 3 on authentication. Covers the login filter, the account routes, owners for orders, and replacing the shared staff key with roles.
