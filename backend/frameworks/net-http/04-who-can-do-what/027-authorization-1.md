---
id: 60a3c1a1-33ac-49fb-81b8-b3fa35cb9a88
---

# Authorization 1: One Policy, Checked at the Door

**Authorization is deciding what a person is *allowed* to do, once you know who they are.** Authentication (lesson 12) answers "who are you?". Authorization answers "may you do *this*, to *that*?". A customer may see her own order but not her neighbour's; a cook may mark orders ready but not make himself the boss. Every "no" your API ever gives a logged-in person is authorization.

## Before you start
<!-- bite: 889e4561-bd22-45a0-aa68-4b9d28ff0943 -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/024-authentication-1|lesson 12]], so every request's identity (user ID and role) is in its context, and orders record their customer.
2. Made yourself staff with `UPDATE users SET role = 'staff' ...`, from lesson 12's practice 2.

After this lesson you will be able to:

1. Write a permission policy once, as a table in code, with a test that proves no action was forgotten.
2. Check roles at the route with `RequirePermission`, and finally delete the shared staff key.
3. Check ownership in the service, where the object is loaded, so no caller can skip it.
4. Choose between 401, 403 and 404 for each "no", and explain why the wrong one leaks information.
5. Let an admin change roles safely, and show each role only the fields it should see.

## Where we stopped
<!-- bite: f289ddc0-c20b-4782-b683-7f5068593fdc -->

Lesson 12 ended with two holes:

1. **Ada can read Bayo's order.** She's logged in, so `GET /v2/orders/7` works for her, even though order 7 is Bayo's.
2. **Every staff member can do everything.** The cook who started yesterday can delete the whole menu, or (once we add it) make himself an admin.

The first hole has a famous name. When an API checks that you're logged in, but not that the *thing* you asked for is yours, attackers just change the ID in the URL and walk through everyone's data. It's called **broken object level authorization**, and it's number one on OWASP's list of API security risks. Real companies have leaked millions of records this way, by counting `/orders/1`, `/orders/2`, `/orders/3`.

## Think of it like this
<!-- bite: 7bc2a2dc-a5b7-4e30-a11e-5ea9d1151af4 -->

At Mama Put, everyone who comes in has a wristband now (lesson 12). But wristbands have colours:

1. **Green** for customers. You can order food and ask about **your own** order.
2. **Blue** for kitchen staff. You can see every order, mark them ready, and change the menu.
3. **Gold** for Mama herself. Everything, including giving people blue wristbands.

When Ada (green) asks "where's order 7?", the helper doesn't just check she has *a* wristband. She checks the colour, and then checks that order 7 is Ada's. If it's Bayo's, she says "I don't know any order 7", so Ada doesn't even learn it exists.

**Where the picture stops working.** A helper might forget to check once, on a busy day. In code we make forgetting hard, by building the check into the only way to reach the data.

## Terms used in this lesson
<!-- bite: d35b0c0c-fc86-4cf3-ab3c-5aaf0c8d1975 -->

1. **Role**: This is a named group of permissions, like `customer`, `staff` or `admin`. Each user has one.
2. **Permission**: This is also called an **action**. It's one thing someone may do, written like `order:read` or `menu:write`.
3. **Role-based access control**: This is also called **RBAC**. It means deciding permissions by role: "staff may write the menu".
4. **Ownership check**: This is deciding by the thing itself: "a customer may read an order *if it's theirs*". Rules that look at the thing, not just the role, are sometimes called **attribute-based**.
5. **Policy**: This is the written-down set of rules: who may do what, under which conditions. Ours is one file.
6. **Actor**: This is the person (or program) doing something. Service methods will take the actor as an argument.
7. **Default deny**: This is the rule that anything not explicitly allowed is refused.
8. **Fail closed**: This means that when a check breaks or is missing, the answer is "no". Lesson 12's `Current` fails closed.

## Step 1: write the policy down, in one place
<!-- bite: c4a91cfc-6996-4882-9aaf-be0acad91379 -->

Before code, write the table. This is the conversation to have with Mama, not with the compiler:

| Action | customer | staff | admin |
|---|---|---|---|
| read the menu | yes (even logged out) | yes | yes |
| `menu:write` (add, change, remove dishes) | no | yes | yes |
| `order:read` one order | **only their own** | yes | yes |
| `order:list-all` (everyone's orders) | no | yes | yes |
| `order:update-status` | no | yes | yes |
| `user:change-role` | no | no | admin only |

Reading the menu isn't in the policy, because it isn't protected: anyone may, logged in or not. Placing an order isn't either: any logged-in user may (v2), and lesson 12 decided v1 lets anyone.

Now turn the table into code, exactly. `internal/auth/policy.go`:

```go
package auth

// Action is one thing someone may be allowed to do.
type Action string

const (
	MenuWrite         Action = "menu:write"
	OrderRead         Action = "order:read"
	OrderListAll      Action = "order:list-all"
	OrderUpdateStatus Action = "order:update-status"
	UserChangeRole    Action = "user:change-role"
)

// AllActions lists every action. The policy test checks each has a rule.
var AllActions = []Action{MenuWrite, OrderRead, OrderListAll, OrderUpdateStatus, UserChangeRole}

// Resource is what the action is done to, when that matters.
type Resource struct {
	OwnerID *int64 // who it belongs to; nil when it belongs to nobody
}

type rule func(actor Identity, res Resource) bool

func isStaff(actor Identity) bool { return actor.Role == RoleStaff || actor.Role == RoleAdmin }

func owns(actor Identity, res Resource) bool {
	return actor.UserID > 0 && res.OwnerID != nil && *res.OwnerID == actor.UserID
}

var rules = map[Action]rule{
	MenuWrite:         func(a Identity, _ Resource) bool { return isStaff(a) },
	OrderRead:         func(a Identity, r Resource) bool { return isStaff(a) || owns(a, r) },
	OrderListAll:      func(a Identity, _ Resource) bool { return isStaff(a) },
	OrderUpdateStatus: func(a Identity, _ Resource) bool { return isStaff(a) },
	UserChangeRole:    func(a Identity, _ Resource) bool { return a.Role == RoleAdmin },
}

// Can says whether actor may do action to res. Anything without a rule is refused.
func Can(actor Identity, action Action, res Resource) bool {
	allow, ok := rules[action]
	return ok && allow(actor, res)
}
```

Four things make this good:

1. **It's the table.** Mama could read `rules` next to the table and check every line. When she changes her mind, one line changes.
2. **Default deny.** If someone asks `Can` about an action that has no rule, the map lookup finds nothing, `ok` is `false`, and the answer is no. A missing rule can never mean "yes".
3. **`owns` is careful.** Orders placed before lesson 12, and v1's orders, have no owner. A zero `Identity` (nobody logged in) has `UserID` 0. No real user has ID 0 today, so leaving out `actor.UserID > 0` would *probably* be fine. But a permission rule should never rest on "that can't happen". If either side is missing, `owns` says no.
4. **The actor is a plain value.** `Can` takes an `Identity`, the same one `Authenticate` put in the context. No database lookup, no network: it's fast enough to call anywhere, as often as needed.

**What Go can't check for us.** In a language like TypeScript, you can write the rules as "an object with exactly one entry for every action", and the compiler refuses a missing one. Go's maps can't promise that. Default deny keeps a gap *safe*; a test makes it *visible*. `internal/auth/policy_test.go`:

```go
package auth

import "testing"

func TestEveryActionHasARule(t *testing.T) {
	for _, a := range AllActions {
		if _, ok := rules[a]; !ok {
			t.Errorf("action %q has no rule", a)
		}
	}
}

func TestPolicy(t *testing.T) {
	ada := Identity{UserID: 1, Role: RoleCustomer}
	cook := Identity{UserID: 2, Role: RoleStaff}
	mama := Identity{UserID: 3, Role: RoleAdmin}
	nobody := Identity{}

	adas := Resource{OwnerID: ptr(int64(1))}
	bayos := Resource{OwnerID: ptr(int64(9))}
	unowned := Resource{}

	tests := []struct {
		name   string
		actor  Identity
		action Action
		res    Resource
		want   bool
	}{
		{"customer reads own order", ada, OrderRead, adas, true},
		{"customer reads someone else's order", ada, OrderRead, bayos, false},
		{"customer reads an order with no owner", ada, OrderRead, unowned, false},
		{"nobody reads an order with no owner", nobody, OrderRead, unowned, false},
		{"staff reads any order", cook, OrderRead, bayos, true},
		{"customer writes the menu", ada, MenuWrite, unowned, false},
		{"staff writes the menu", cook, MenuWrite, unowned, true},
		{"staff changes roles", cook, UserChangeRole, unowned, false},
		{"admin changes roles", mama, UserChangeRole, unowned, true},
		{"an action with no rule", mama, Action("menu:eat"), unowned, false},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := Can(tt.actor, tt.action, tt.res); got != tt.want {
				t.Errorf("Can = %v, want %v", got, tt.want)
			}
		})
	}
}

func ptr[T any](v T) *T { return &v }
```

Look at the test table. It's the policy table from the top of this step, written a second way. If the code and the table ever disagree, this fails. And notice the last row: even Mama, the admin, can't do an action nobody wrote a rule for.

```bash
go test ./internal/auth/
```

## Step 2: route-level checks, as middleware
<!-- bite: 76953f26-6693-48b5-8292-d6f710d16b88 -->

Some checks only need the role: "may this person write the menu **at all**?". The route knows the answer before any dish is loaded, so a middleware fits. Add to `internal/auth/middleware.go`:

```go
var ErrNotAllowed = apperr.New(apperr.Forbidden, "not-allowed", "You don't have permission to do this.")

// RequirePermission lets the request through only if the caller may do action.
// It's for checks that don't depend on which object is asked for.
func RequirePermission(action Action) func(http.Handler) http.Handler {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			who, ok := IdentityFrom(r.Context())
			if !ok {
				httpx.WriteError(w, r, ErrLoginRequired)
				return
			}
			if !Can(who, action, Resource{}) {
				httpx.WriteError(w, r, ErrNotAllowed)
				return
			}
			next.ServeHTTP(w, r)
		})
	}
}
```

Not logged in is 401 ("log in first"); logged in but not allowed is 403. Step 4 is about why those are different.

And now `KitchenOnly`, the shared staff key from lesson 3, is **deleted**: the function in `httpx/middleware.go`, the `StaffKey` field in `app.Deps`, `STAFF_KEY` in `.env` and `.env.example`, and the check in `run`. In `app.New`:

```go
menuWrite := auth.RequirePermission(auth.MenuWrite)
kitchen := auth.RequirePermission(auth.OrderUpdateStatus)

menu.NewHandler(d.Menu, menu.V2, "/v2").Register(mux, menuWrite)
orders.NewHandler(d.Orders, orders.V2, "/v2").Register(mux, kitchen, auth.RequireUser)
```

The menu's `Register` didn't change at all: it always took "the middleware that guards writes" as an argument, since lesson 4. It used to be given the staff-key check; now it's given a permission check. That's why lesson 4 passed the guard in instead of letting the menu package build its own.

**And v1?** v1's kitchen routes used the staff key too. Removing it is a breaking change, and lesson 10 said v1 is frozen. But the only v1 client that ever sent a staff key is Mama's own kitchen tablet, which we control and update the same day. And a shared key that never expires is a security hole. **A security fix is the one good reason to break a frozen version.** So v1 gets the same guards as v2. (Step 3 has one more such fix, and it's harder.)

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-2|Authorization 2: Whose Order Is It?]].

## About this lesson
<!-- bite: 1418bc9c-f4f8-41d1-9d64-2663fa7d5673 -->

Part 1 of 2 of the old lesson *Authorization*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-2|Authorization 2: Whose Order Is It?]] until it is brought to the standard.
