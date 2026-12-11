---
id: bcd59356-0dbe-4736-9e15-3f42e9ea9626
---

# Authorization 2: Whose Order Is It?

Part 1 checked roles at the door, but Ada can still read Bayo's order by counting — because a route check runs before the order is loaded. So where does the ownership check live, and what should each kind of "no" say?

## Before you start
<!-- bite: e38b5c52-b6a0-4253-a93d-b703e64816bb -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Authorization 1: One Policy, Checked at the Door]], so the policy table, `Can` and `RequirePermission` exist, and the staff key is gone.
2. Read [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]]'s `add` closure, if building a `WHERE` from conditions is fuzzy.

After this lesson you will be able to:

1. Check ownership inside the service, by making the actor an argument every method demands.
2. Scope a customer's list in SQL instead of filtering after loading.
3. Choose 401, 403 or an identical 404 for each "no", without leaking what exists.
4. Change roles safely (never demote yourself, revoke tokens, log it), and show each role only its fields.

## What an ownership check is
<!-- bite: 13dcaa13-6e06-4609-b632-48fa7c371a7f -->

**An ownership check is deciding, where the thing itself is loaded, whether this actor may touch *this* object — not just whether their role may do this kind of thing.** Roles are checked at the route; ownership must wait for the object, so it lives in the service, and every caller — REST, GraphQL, a job — goes through it. This is part 2 of 2.

## Where we stopped
<!-- bite: 86d203cd-c00a-485c-b61e-6930353568ce -->

Authorization 1 ended with the policy written, tested and wired at the routes, and one hole named plainly: Ada, logged in, can call `GET /v2/orders/7` and read Bayo's order, because nothing yet asks whose order it is.

## Step 3: object-level checks, in the service
<!-- bite: 9347ee6f-46c4-43f3-b001-c8c99fef48d0 -->

Now the harder hole: Ada and order 7. A middleware can't check it, because it runs *before* the order is loaded. It knows the ID in the URL, not whose order that is.

So the check goes where the order is loaded: the service. And here's what makes it hard to forget: **every service method that touches protected data takes the actor as an argument.** In `internal/orders/service.go`:

```go
var ErrNotAllowed = apperr.New(apperr.Forbidden, "not-allowed", "Only kitchen staff can change an order's status.")

func (s *Service) Get(ctx context.Context, actor auth.Identity, id int64) (Order, error) {
	o, err := s.store.Find(ctx, id)
	if err != nil {
		return Order{}, err
	}
	if !auth.Can(actor, auth.OrderRead, auth.Resource{OwnerID: o.CustomerID}) {
		return Order{}, ErrOrderNotFound
	}
	return o, nil
}

func (s *Service) List(ctx context.Context, actor auth.Identity, q ListQuery) ([]Order, error) {
	if !auth.Can(actor, auth.OrderListAll, auth.Resource{}) {
		q.CustomerID = &actor.UserID // a customer's list is only ever their own
	}
	return s.store.List(ctx, q)
}

func (s *Service) SetStatus(ctx context.Context, actor auth.Identity, id int64, to Status) (Order, error) {
	if !auth.Can(actor, auth.OrderUpdateStatus, auth.Resource{}) {
		return Order{}, ErrNotAllowed
	}
	// ... the status rules from Structuring and Data with PostgreSQL, unchanged
}
```

`orders` now imports `auth`. That's fine, and it's one way: `auth` knows nothing about orders. The policy is small and stable, and a feature package asking "may this person do this?" is exactly the dependency you want to be visible.

Look at what this buys:

1. **You can't call `Get(ctx, id)` any more.** The compiler requires `Get(ctx, actor, id)`. Every caller (today's REST handler, the [[backend/frameworks/net-http/06-other-ways-to-talk/052-graphql-1|GraphQL API]], the [[backend/frameworks/net-http/06-other-ways-to-talk/056-mcp-server-1|MCP tools]], a background job) has to say *who* is asking, and the check runs every time. You can forget to wrap a route in `RequirePermission`; you can't forget an argument the compiler demands.
2. **Lists are scoped, not filtered afterwards.** A customer's list sets `CustomerID` on the **query**, and the Postgres `List` from [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]] adds one more condition with the same `add` closure:

```go
if q.CustomerID != nil {
	add(fmt.Sprintf("customer_id = $%d", len(args)+1), *q.CustomerID)
}
```

We never load everyone's orders and then throw some away in Go. A list that's filtered after loading is one bug away from leaking, and it breaks pagination too: a page of 20 orders filtered down to Ada's 2 is a strange page.

3. **`SetStatus` checks too, even though the route has `RequirePermission`.** The route is the visible lock; the service is the lock that still holds when the route is wired wrongly, or when the call comes from somewhere with no route at all. Checking twice is cheap. Missing once is a leak.

4. **Ada gets 404 for Bayo's order, not 403.** Step 4.

The handlers read the actor with [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-3|Authentication 3]]'s `auth.Current`, and pass it on:

```go
func (h *Handler) get(w http.ResponseWriter, r *http.Request) error {
	who, err := auth.Current(r.Context())
	if err != nil {
		return err
	}
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	order, err := h.svc.Get(r.Context(), who, id)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, h.version.Present(order))
}
```

And the orders `Register` changes to match:

```go
func (h *Handler) Register(mux *http.ServeMux, kitchen, customer func(http.Handler) http.Handler) {
	p := h.prefix
	mux.Handle("POST "+p+"/orders", customer(httpx.HandlerFunc(h.place)))
	mux.Handle("GET "+p+"/orders/{id}", auth.RequireUser(httpx.HandlerFunc(h.get)))
	mux.Handle("GET "+p+"/orders", auth.RequireUser(httpx.HandlerFunc(h.list)))
	mux.Handle("PATCH "+p+"/orders/{id}/status", kitchen(httpx.HandlerFunc(h.setStatus)))
}
```

`GET /orders` used to be the kitchen's alone. Now it serves two people: the kitchen screen gets every pending order; Ada's phone gets Ada's orders. One route, one policy, scoped in the database.

**The second v1 fix.** `GET /v1/orders/{id}` was the hole itself: anyone, logged in or not, could read any order by counting. So v1 gets the same `RequireUser` and ownership check. That means a v1 customer, who places orders without logging in, can no longer look their order up later; their app shows the order from the `POST` response, and they collect at the counter as before. That's a real loss for v1 clients, and the right trade: a hole that leaks every customer's orders doesn't get to stay open because closing it is inconvenient. Tell v1's users, through the deprecation `Link` from [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-2|Versioning 2]], and point them to v2.

## Step 4: 401, 403 or 404?
<!-- bite: c2ee715c-d6b1-45f0-b65d-2a90cab3b028 -->

Three different "no"s, and clients treat them differently:

1. **401 Unauthorized**: "I don't know who you are." No token, or a bad one. The app should send the user to log in. (The name is old and confusing; it really means *unauthenticated*.)
2. **403 Forbidden**: "I know who you are, and you're not allowed." A customer trying to change the menu. The app should say "you can't do that", not ask them to log in again, because logging in again won't help.
3. **404 Not Found**: "There's no such thing, as far as you're concerned."

For Ada and Bayo's order, we use **404**, on purpose. A 403 would say "order 7 exists, but it's not yours", which tells Ada that order 7 is real, and lets anyone count how many orders Mama Put gets a day by trying IDs. A 404 tells her nothing she didn't already know. So `Get` returns the very same `ErrOrderNotFound` for "no such order" and "not yours": same status, same code, same message. If they differed in any way at all, even in the wording, the difference would leak.

The rule of thumb: **if the person shouldn't even know the thing exists, answer 404. If its existence isn't secret, but the action isn't allowed, answer 403.** The menu is public, so a customer trying to delete a dish gets 403. Orders are private, so other people's orders are 404.

(IDs that count up, 1, 2, 3, make guessing easy even with 404s. Many APIs use random IDs, like UUIDs, for private things, so there's nothing to count. That's **defence in depth**: the policy is what keeps Ada out; random IDs just give attackers less to work with. Never the other way round: a random ID with no ownership check is still a hole, only a harder one to find.)

Try all three:

```bash
# Nobody: 401
curl -s localhost:8080/v2/orders/1 | grep -o '"code":"[^"]*"'
# "code":"login-required"

# Ada, Bayo's order: 404
curl -s localhost:8080/v2/orders/7 -H "Authorization: Bearer $ADA" | grep -o '"code":"[^"]*"'
# "code":"order-not-found"

# Ada, deleting a dish: 403
curl -s -X DELETE localhost:8080/v2/menu/3 -H "Authorization: Bearer $ADA" | grep -o '"code":"[^"]*"'
# "code":"not-allowed"
```

`grep -o` prints only the part of each line that matches the pattern, so you see just the code.

## Seeing the three kinds of no
<!-- bite: 762d82ae-c10b-4a91-8aa7-7fecbea91a25 -->

Which status each situation gets, and why two of the answers must be identical.

![401 login-required when nobody is logged in; 403 not-allowed when the caller is known but their role may not do a thing whose existence is public, like deleting a dish; and one identical 404 order-not-found for "not yours" and "does not exist", so Ada cannot tell Bayo's order 7 from a missing order 9999](../../../images/nh-three-nos.svg)

## Step 5: changing roles, safely
<!-- bite: 81b4ec99-e1d6-4cb9-8000-6cd1647eea77 -->

Mama needs to make new cooks into staff without opening `psql`. The users store gains `SetRole(ctx, id int64, role Role) (User, error)`, an `UPDATE ... RETURNING` like every other. Then, in `internal/auth/service.go`:

```go
var ErrCannotDemoteSelf = apperr.New(apperr.RuleBroken, "cannot-demote-self",
	"You can't remove your own admin role. Ask another admin.")

func (s *Service) ChangeRole(ctx context.Context, actor Identity, userID int64, role Role) (User, error) {
	if !Can(actor, UserChangeRole, Resource{}) {
		return User{}, ErrNotAllowed
	}
	if userID == actor.UserID && role != RoleAdmin {
		return User{}, ErrCannotDemoteSelf
	}
	u, err := s.users.SetRole(ctx, userID, role)
	if err != nil {
		return User{}, err
	}
	if err := s.refresh.RevokeAllForUser(ctx, userID); err != nil {
		return User{}, err
	}
	return u, nil
}
```

`Users` in the interface gains `SetRole`, and the route goes in `auth`'s `Register`:

```go
mux.Handle("PATCH /v2/admin/users/{id}/role", RequirePermission(UserChangeRole)(httpx.HandlerFunc(h.changeRole)))
```

```go
type roleChange struct {
	Role Role `json:"role" validate:"required,oneof=customer staff admin"`
}

func (h *Handler) changeRole(w http.ResponseWriter, r *http.Request) error {
	who, err := Current(r.Context())
	if err != nil {
		return err
	}
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	in, err := httpx.Decode[roleChange](w, r)
	if err != nil {
		return err
	}
	u, err := h.svc.ChangeRole(r.Context(), who, id, in.Role)
	if err != nil {
		return err
	}
	httpx.LoggerFrom(r.Context()).Info("role changed", "by", who.UserID, "user", u.ID, "role", u.Role)
	return httpx.WriteData(w, http.StatusOK, presentMe(u))
}
```

(`presentMe` is the `meV2` building from [[backend/frameworks/net-http/04-who-can-do-what/027-authentication-3|Authentication 3]]'s `me` handler, moved into a function so two handlers can share it.)

Three details that matter:

1. **The role is inside the access token**, from [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2]]. So after Mama demotes a cook, his *current* token still says `staff` for up to 15 minutes. Revoking his refresh tokens means that when it runs out, he can't quietly get a new one with the old role; he must log in again, and gets a token with his new role. If even 15 minutes is too long for some action, check the role from the database for that action. Short tokens are a trade between speed and how quickly changes take effect.
2. **An admin can't demote themselves**, so Mama Put can never end up with no admins by accident.
3. **Role changes are logged**, with who did it, through the request logger, so the line carries the request ID too. Who changed permissions, and when, is exactly what you need to know after something goes wrong. [[backend/frameworks/net-http/08-production/076-observability-2|Observability 2]] turns this into a proper audit log.

How does the first admin get made? Once, by hand:

```bash
docker exec -it mama-put-db psql -U postgres mama_put \
  -c "UPDATE users SET role = 'admin' WHERE email = 'mama@example.com';"
```

Never a route that anyone can call "if there are no admins yet". That route will be found.

## Step 6: what each role sees
<!-- bite: d9948a44-b612-4159-9a5a-4edff545ea91 -->

Authorization can also decide *which fields* someone sees. Customers don't need `portionsLeft` (Mama would rather they didn't know the pot is nearly empty; it makes people rush), but the kitchen does.

First, a check against [[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|Versioning 1]]: **removing a field from v2's responses is a breaking change**, and [[backend/frameworks/net-http/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]]'s spec lists `portionsLeft` as required. We can only make this change because v2 has one client, the phone team's app, which isn't released yet and never shows the number. Once v2 is public, this would have to wait for v3. So: in `openapi/v2.yaml`, take `portionsLeft` out of `Dish`'s `required` list, and regenerate. `apiv2.Dish.PortionsLeft` becomes a `*int`.

The menu package shouldn't need to know about roles to present a dish. It just needs to know which **view** to show. In `internal/menu/versions.go`:

```go
// View is how much of a dish the viewer may see.
type View struct {
	Kitchen bool // stock levels
}
```

`Version.Present` becomes `func(Dish, View) any`, and v2's presenter sets the field only for the kitchen:

```go
if view.Kitchen {
	out.PortionsLeft = &d.PortionsLeft
}
```

v1's presenter ignores the view and keeps sending `portionsLeft` to everyone, because v1 is frozen and its clients expect it. (It's not a security fix, just a preference, so v1 doesn't break for it.)

The menu handler is the one place that knows both: who's asking, and which view that means:

```go
func viewFor(r *http.Request) View {
	who, _ := auth.IdentityFrom(r.Context()) // the menu is public; nobody logged in is fine
	return View{Kitchen: auth.Can(who, auth.MenuWrite, auth.Resource{})}
}
```

Ignoring `ok` here is safe, and it's the one place in this lesson where it is: a zero `Identity` has no role, so `Can` says no, and an anonymous visitor gets the customer view. That's failing closed again, by design: the *less* privileged view is what you get when we don't know who you are.

## The Go in this lesson
<!-- bite: 5c04b203-736f-4c6f-beb0-d5de64388ad9 -->

1. **`q.CustomerID = &actor.UserID`**: `&` takes the address of a value, making a pointer to it. `q` is a copy (a struct passed by value), so setting a field here doesn't change the caller's `q`.
2. **`who, _ := auth.IdentityFrom(...)`**: Throwing away the `ok` on purpose. Only do it where the zero value is the safe answer, and say so in a comment.

## Your project so far
<!-- bite: 7d0e7ef8-4759-4629-91cd-15ba594d0569 -->

```text
mama-put/
├── .env                           ← STAFF_KEY is gone
├── .env.example                   ← STAFF_KEY is gone
├── openapi/
│   └── v2.yaml                    ← portionsLeft no longer required; admin route added
├── cmd/
│   └── api/main.go                ← no staff key to read or check
└── internal/
    ├── apiv2/
    │   └── models.gen.go          ← regenerated: Dish.PortionsLeft is *int
    ├── app/
    │   └── app.go                 ← RequirePermission guards instead of KitchenOnly, for v1 and v2
    ├── auth/
    │   ├── policy.go              ← NEW: Action, Resource, the rules table, Can (default deny)
    │   ├── policy_test.go         ← NEW: every action has a rule; the table, tested row by row
    │   ├── middleware.go          ← RequirePermission (401 if nobody, 403 if not allowed)
    │   ├── service.go             ← ChangeRole: admin only, never demote yourself, revoke tokens
    │   ├── postgres.go            ← Users.SetRole
    │   └── handlers.go            ← PATCH /v2/admin/users/{id}/role; presentMe
    ├── httpx/
    │   └── middleware.go          ← KitchenOnly deleted
    ├── menu/
    │   ├── versions.go            ← View; v2 shows portionsLeft to the kitchen only
    │   └── handlers.go            ← viewFor(r)
    └── orders/
        ├── service.go             ← Get, List and SetStatus take the actor; Get answers 404 for not-yours
        ├── postgres.go            ← ListQuery.CustomerID; List filters by customer_id when asked
        └── handlers.go            ← get and list need a login, and pass auth.Current along
```

## Common mistakes
<!-- bite: 992729b4-56df-4a62-b3b8-fa236b361298 -->

1. **Checking login but not ownership.** The number one API risk. Every object a person asks for by ID must be checked against who's asking.
2. **Ownership checks in the handler.** Then the next caller (GraphQL, a job, an MCP tool) skips them. Put them in the service, and make the actor an argument.
3. **Filtering lists after loading them.** Scope the query instead. It's safer, and pagination stays right.
4. **403 for things whose existence is secret.** It confirms they exist. Use 404, with exactly the same body as a real "not found".
5. **Permission checks scattered as `if role == "staff"`.** Then nobody can say what staff may do. One policy; ask it everywhere.
6. **A map of rules with no test that it's complete.** Go won't catch a missing rule. Default deny makes the gap safe; a test makes it visible.
7. **Trusting the role in a token for dangerous actions straight after a role change.** It can be up to 15 minutes old. Revoke refresh tokens, and check the database where minutes matter.
8. **A "make me admin if there's no admin" route.** Make the first admin by hand.
9. **Removing a field from a released version for a preference.** Breaking changes wait for the next version. Only security fixes jump the queue.

## Check your understanding
<!-- bite: 142f1a05-2185-47ef-80a2-b6bd6e1f4a42 -->

Try each one before you open the answer.

1. <!-- q: open id="38073cc6-8910-42f4-bd2a-f1769b4c2f24" -->
   Why can't `RequirePermission` stop Ada from reading Bayo's order?

   <details><summary>Answer</summary>

   Because it runs before the order is loaded. It knows Ada's role, and the ID in the URL, but not whose order 7 is. Only code that has the order can check ownership, which is why that check lives in the service.

   </details>

2. <!-- q: open id="cd569f86-e31c-41b2-a7f4-d5d3f66a6874" -->
   Ada asks for order 7 (Bayo's) and order 9999 (doesn't exist). What does she get for each, and why must they be identical?

   <details><summary>Answer</summary>

   Both get the same 404 `order-not-found`, same status, same code, same message. If "not yours" looked different from "doesn't exist" in any way, Ada could tell which orders exist, and count them.

   </details>

3. <!-- q: open id="68c7243d-75d5-4e10-b53a-08f2cd4da74f" -->
   A teammate adds a GraphQL resolver for orders. Why can't it accidentally show Ada someone else's order?

   <details><summary>Answer</summary>

   Because `orders.Service.Get` requires the actor, and checks ownership itself. The resolver has to pass an identity to call it at all, and the service refuses anything that isn't theirs, whatever called it.

   </details>

4. <!-- q: open id="68d504a8-4972-4453-a2c1-e588d3e67910" -->
   The policy map is missing its `OrderListAll` rule. What does a customer see on `GET /v2/orders`? What does the kitchen see? Which test fails?

   <details><summary>Answer</summary>

   Default deny: `Can` finds no rule and says no for everyone. A customer still sees only their own orders, as intended. The kitchen also sees only its *own* orders (none), so the kitchen screen goes empty: a bug, but a safe one, nothing leaks. `TestEveryActionHasARule` fails and names the action.

   </details>

5. <!-- q: open id="e2cfd5ab-214d-46d9-a1dc-d73fe24161d5" -->
   Mama demotes a cook at 2:00pm. Until when can he still change the menu, and why?

   <details><summary>Answer</summary>

   Until his access token expires, at most 15 minutes after it was made, so no later than about 2:15pm. The token carries `role: staff`, and checking it needs no database lookup. His refresh tokens are revoked, so he can't get a fresh `staff` token after that.

   </details>

6. <!-- q: open id="459a83c6-4241-40a8-8e40-c56fa587a5e0" -->
   `viewFor` ignores the `ok` from `IdentityFrom`. Why is that safe here, when Authentication 3 warned against it?

   <details><summary>Answer</summary>

   Because the zero `Identity` has no role, so `Can` says no, and nobody-logged-in gets the less privileged customer view. Ignoring `ok` is only wrong where a zero value would be treated as *more* access; here it's treated as less.

   </details>

## Practice
<!-- bite: caf04a94-7c76-45b0-b5c8-9d50a2e7d57c -->

1. Add `GET /v2/admin/users` for admins: a cursor-paginated list of users (ID, email, name, role, joined), using [[backend/frameworks/net-http/03-designing-the-api-properly/018-listing-3|Pagination, Filtering, Searching, Sorting and Field Selection 3]]'s cursor. Never include `password_hash` in the query's columns, let alone the response.
2. Give anonymous v1 orders a way back: when `POST /v1/orders` has no customer, return a random `trackingCode` ([[backend/frameworks/net-http/04-who-can-do-what/026-authentication-2|Authentication 2]]'s `newRefreshToken` style, stored as a hash). `GET /v1/orders/{id}?code=...` shows the order if the code's hash matches. Is this a breaking change for v1? (It isn't: it adds a field and an optional parameter.)
3. Add a `customer:cancel-own-order` action: a customer may cancel their own order while it's still `pending`. Write the rule, the test rows, the service method, and the route. Which "no" does a customer get for cancelling someone else's order? For cancelling their own order that's already `ready`?
4. Write a test for `orders.Service.Get` with a fake store: Ada gets her order; Ada gets `ErrOrderNotFound` for Bayo's; staff get Bayo's.
5. Update the spec: `security` on the orders and admin routes, `403` responses where `RequirePermission` can refuse, and a description on `GET /v2/orders` saying it's scoped for customers.

**Done when** `TestPolicy` and `TestEveryActionHasARule` pass, the three `curl` checks in step 4 give 401, 404 and 403, the staff key is gone from the whole project (`grep -rn -i "staff.key\|STAFF_KEY" .` finds nothing in the Go code), and a customer's menu has no `portionsLeft` while the kitchen's does.

## Before moving on
<!-- bite: 61d8e3d3-c41d-421c-9e26-d7378bbaf039 -->

Mama Put API now knows who may do what. The policy is one table in code, tested row by row; roles are checked at the route, ownership in the service; customers can't see each other's orders, or even learn they exist; only admins change roles; and each role sees what it should. The shared staff key is gone.

But all of this assumes requests come from honest apps at a sensible rate. What about a script trying ten thousand passwords a minute on `/login`? A web page on another site quietly calling our API with a customer's browser? A "photo" upload that's really a program? That's security, the next lesson.

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1: Headers, CORS and Rate Limits]]. Security headers on every response, what CORS is and isn't, and rate limits that slow down password guessing.

## Related
<!-- bite: 64c00605-12d0-437b-8a72-d8dea8e9a11b -->

- [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|Previous: Authorization 1: One Policy, Checked at the Door]]
- [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Next: Security 1: Headers, CORS and Rate Limits]]
- [[backend/07-auth/05-authorization-1/index|Authorization]] — RBAC, ownership and attribute-based rules in any framework
- [[backend/frameworks/express/04-who-can-do-what/027-authorization-1|The same lesson in Express]] — the policy as a `Record` the compiler checks
- [[cybersecurity/index|Cybersecurity]] — broken object level authorization and the OWASP API risks

## About this lesson
<!-- bite: 07cc1e14-1367-4c14-b245-8b5270f102be -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Intermediate to Advanced. Lesson 29, part 2 of 2 on authorization, in [[backend/frameworks/net-http/index|net/http]]. Covers ownership checks in services that take the actor, lists scoped in SQL, 401 versus 403 versus an identical 404, breaking frozen v1 only for security fixes, safe role changes with token revocation and logging, and role-based views that hide `portionsLeft` from customers. Written for Go 1.24 or later.
- **History:** split from the old lesson *Authorization* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's policy-focused items are taught in part 1 and live there now.
