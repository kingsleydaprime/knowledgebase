---
id: 512b487b-272e-487b-854b-de41860431e1
---

# Routing

**Routing is how your app decides which view should answer a request, by looking at its method and its path.**

## Before you start
<!-- bite: 2d97755b-1754-43b4-bcd0-3b187a55a8d4 -->

You should have the two-view server from [[backend/frameworks/django/02-the-core-backend/002-django|002 — Django]] running: `GET /` and `GET /menu`, pin at 2. You should be able to say why `POST /menu` currently answers 200, and why `GET /suya` answers 404 before any view runs.

After this lesson you will be able to:

1. Write `path()` patterns with the `int` converter, and say what the resolver does with `specials`, `2`, `abc` and `-1` in that slot.
2. Read an id from the path, a filter from the query string, and data from the JSON body — in Django's way, asking the request object yourself.
3. Branch on `request.method` inside a view, and answer 200, 201, 204, 404 and 405 yourself, because Django will not do the method part for you.
4. Re-derive the pin after adding five operations: 7 public, 0 login, 0 permission.

## What routing is
<!-- bite: 147d86a2-46bb-4242-888e-deaf6666fee8 -->

In the Flask subject, routing hides inside a URL map that ranks rules by specificity. In Spring it ranks mappings the same way. Django is plainer and more literal: the resolver walks your `urlpatterns` **in the order you wrote them**, and the first pattern that *fully* matches the path wins. A converter mismatch is not an error and not a refusal — the pattern simply does not match, and the resolver moves on to the next one. That one sentence explains almost everything surprising in this lesson, including why `/menu/specials` works whichever order the two patterns are written in, when the slot is typed `int`.

That list of patterns is called the **URLconf**. Converters inside a pattern also turn path text into typed values before your view runs.

In this lesson the menu gets all five jobs a resource needs (list, get one, add, change, remove) plus today's specials, so its operations go from 2 to 7.

## Where we stopped
<!-- bite: 22b9cf12-95bb-4ef9-a2c1-f05dcf4c913f -->

Our menu is three dictionaries rebuilt inside `list_menu`, and a client can only read all of it. Mama's kitchen needs more:

1. See only what's available today.
2. See one dish.
3. Add a new dish — she's started selling ofada rice.
4. Change a dish — the price of beans went up again.
5. Remove a dish.

Five jobs, each a (method, path) pair, each reading its data from a different place in the request. Today the dishes move into one named list the views share, and every job gets its route.

## Think of it like this
<!-- bite: 2961f1ca-8094-46fa-9610-702743c7297e -->

Think of the counter at Mama Put's stand. `/menu` is the whole tray: "what have you got?" one-dish requests point at a pot: "that one". The specials board is a fixed sign beside the pots, not a pot at all, and it works because the sign does not look like a point-at-the-pot gesture.

**Where the picture stops working.** A customer pointing vaguely still gets fed; a pattern either fully matches or it does not. There is no "close enough" in the resolver, and the method is part of the order the customer places, which Django hands to your view to interpret rather than checking at the counter.

## Terms used in routing
<!-- bite: 3c36cbcb-9971-4eff-a4f2-b997b5eb7e92 -->

1. **Path converter**: A converter is the typed slot inside a pattern, written `<int:dish_id>`. It decides which path text the slot accepts — digits for `int` — and converts it before the view runs, so the view receives a real integer, not text.
2. **Query string**: The part of the address after `?`, like `?available=false`. Django parses it into `request.GET`, a dictionary-like object whose values are always text; converting them is your job until the validation lessons.
3. **Body**: The part of the request after the headers, where a POST or PATCH carries its JSON text. Django gives it to you as `request.body`, bytes you parse yourself.
4. **Resource**: A resource is a thing with jobs of its own — the menu of dishes. Its collection path (`menu`) holds GET-list and POST-create; its item path (`menu/<int:dish_id>`) holds GET-one, PATCH-change and DELETE-remove.
5. **Status code**: The number in the status line that says what kind of answer this is: 200 for a read or a change, 201 for a creation, 204 for a deletion with no body, 404 for not found, 405 for a method the path does not offer.

## The menu as a resource
<!-- bite: c51b2fab-cedb-4687-a128-e78b6ffb97f4 -->

![The menu as a resource: menu is the collection, where GET lists dishes with the available filter and POST adds one answering 201, and menu with a dish id is one dish, where GET answers 200 or 404, PATCH changes some fields, and DELETE answers 204 with no body; specials is a literal path the int converter can never swallow](../../../images/django1-menu-resource.svg)

The collection and the item are the same resource at two addresses. `menu` answers GET (list, 200) and POST (add, 201 with a `Location` header pointing at the new dish). `menu/<int:dish_id>` answers GET (200, or 404 for a missing dish), PATCH (200 or 404) and DELETE (204 with no body, or 404). `menu/specials` is a literal path of its own, answering GET with today's available dishes. Every other method on those paths gets a hand-answered 405 from the view, because — [[backend/frameworks/django/02-the-core-backend/002-django|lesson 002]]'s hole, now deliberate — Django calls the view and lets it decide.

## Step 1: a place to keep the dishes, and reading the query string
<!-- bite: bd0b150e-6c3b-43ec-836b-1c11e90315a4 -->

Replace `mama_put_api/urls.py` again — views still live beside the URLconf for two more lessons. The dishes now sit in one module-level list every view reads and writes, like the siblings' seed store before the database lessons:

```python
import json

from django.http import HttpResponse, JsonResponse
from django.urls import path

DISHES = [
    {"id": 1, "name": "Jollof rice", "price_naira": 1500, "available": True},
    {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": True},
    {"id": 3, "name": "Suya", "price_naira": 1800, "available": False},
]


def find_dish(dish_id):
    for dish in DISHES:
        if dish["id"] == dish_id:
            return dish
    return None
```

Now the collection view. It branches on the method itself, reads the filter as text, and refuses other methods in its own words:

```python
def list_menu(request):
    if request.method == "GET":
        available = request.GET.get("available")
        dishes = DISHES
        if available == "true":
            dishes = [dish for dish in DISHES if dish["available"]]
        elif available == "false":
            dishes = [dish for dish in DISHES if not dish["available"]]
        return JsonResponse(dishes, safe=False)
    if request.method == "POST":
        data = json.loads(request.body) if request.body else {}
        dish = {
            "id": max((d["id"] for d in DISHES), default=0) + 1,
            "name": data.get("name"),
            "price_naira": data.get("price_naira"),
            "available": data.get("available", True),
        }
        DISHES.append(dish)
        response = JsonResponse(dish, status=201)
        response["Location"] = f"/menu/{dish['id']}"
        return response
    return JsonResponse({"detail": "Method not allowed"}, status=405)
```

Read the holes now, because naming them beats being surprised by them in production. `?available=maybe` applies no filter and lists everything: the text is compared, not converted, and unmatched text falls through. A POST with no `name` stores `None` as the name; a price of `-5` is happily saved. Both holes are real, both are the Validation lessons' to close, and the Practice makes you open the second one yourself so you have seen it with your eyes.

## Step 2: reading a path parameter — one dish, and specials
<!-- bite: b85a16af-49a5-453a-a3c4-cb58e9838063 -->

The item view receives `dish_id` already converted to an integer by the `<int:dish_id>` converter. It answers GET, PATCH and DELETE, or 404, or its own 405:

```python
def dish_detail(request, dish_id):
    dish = find_dish(dish_id)
    if dish is None:
        return JsonResponse({"detail": "Dish not found"}, status=404)
    if request.method == "GET":
        return JsonResponse(dish)
    if request.method == "PATCH":
        data = json.loads(request.body) if request.body else {}
        for field in ("name", "price_naira", "available"):
            if field in data:
                dish[field] = data[field]
        return JsonResponse(dish)
    if request.method == "DELETE":
        DISHES.remove(dish)
        return HttpResponse(status=204)
    return JsonResponse({"detail": "Method not allowed"}, status=405)


def specials(request):
    if request.method != "GET":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    return JsonResponse([dish for dish in DISHES if dish["available"]], safe=False)
```

Note the DELETE answer: `HttpResponse(status=204)` with no body at all. A `JsonResponse` would have to invent a document to serialise; a 204 says there is nothing to say, so the body is empty on purpose.

## Step 3: the URLconf, in written order
<!-- bite: 697f7c7b-6a43-41ca-bed3-0d49ffeeffd3 -->

```python
def open_shop(request):
    return JsonResponse({"message": "Mama Put is open!"})


urlpatterns = [
    path("", open_shop),
    path("menu/specials", specials),
    path("menu/<int:dish_id>", dish_detail),
    path("menu", list_menu),
]
```

`specials` is written before the item pattern, as a habit worth keeping: fixed paths first, variables after, in every framework. But Django does not need the habit to survive this case. The `int` converter accepts digits only, so the word `specials` fails that pattern's match and the resolver falls through to the literal either way — worked example 2 traces both orders. What the converter does *not* protect is a `str` slot: `menu/<str:dish_id>` would swallow `specials` whole, and then written order would decide, exactly as in Express. This subject writes `int` for ids, and the habit is the belt over the converter's braces.

Run it and check the family:

```bash
curl http://127.0.0.1:8000/menu/2
# {"id": 2, "name": "Beans and plantain", "price_naira": 1200, "available": true}

curl http://127.0.0.1:8000/menu?available=false
# [{"id": 3, "name": "Suya", "price_naira": 1800, "available": false}]

curl -i -X POST http://127.0.0.1:8000/menu -H "Content-Type: application/json" -d '{"name":"Ofada rice","price_naira":2000}'
# HTTP ... 201 Created ... Location: /menu/4 ...
```

**Done when** `GET /menu/2` shows dish 2, `?available=false` shows only Suya, and the POST answered 201 with a `Location` header naming `/menu/4`.

## Counting again: the pin moves 2 → 7
<!-- bite: b1363014-d415-4c52-b2dc-be08b749ad1f -->

**What we know.** [[backend/frameworks/django/02-the-core-backend/002-django|Lesson 002]]'s pin: 2 public + 0 login + 0 permission = 2. Today's new pairs are five: `GET /menu/<int:dish_id>`, `POST /menu`, `PATCH /menu/<int:dish_id>`, `DELETE /menu/<int:dish_id>`, and `GET /menu/specials`. (`GET /menu` already counted; branching inside its view adds no pair.) **What we want:** the new pin.

One line at a time: $\text{public} = 2 + 5$ (put the values in), so $\text{public} = 7$ (add). $\text{login} = 0$ (still no accounts). $\text{permission} = 0$ (still no permissions). $\text{pin} = 7 + 0 + 0$ (put the values in), so $\text{pin} = 7$ (add).

**Answer: the pin is now 7 — 7 public + 0 login + 0 permission.** The classifications deserve one honest sentence each. Public, because nothing gates any of these routes yet: the kitchen-key guard in the next lesson is a placeholder the Authentication lessons replace, and when they do, this lesson's writes move classes and the pin is re-derived there. And the specials route counts like any other: it is our pattern, answering our method, in our URLconf.

## Worked example 1: reading the query string, text and all
<!-- bite: f9aa3508-e673-4c79-9405-a9b8cfbb9af9 -->

**What we know.** `DISHES` holds ids 1 (available), 2 (available), 3 (not available). The request is `GET /menu?available=false`. **What we want.** Which dishes come back, and why the code that produces them cannot tell `false` from `maybe`.

1. The resolver matches pattern `"menu"` and calls `list_menu(request)`.
2. `request.method` is `"GET"`, so the first branch runs.
3. `request.GET.get("available")` returns the *text* `"false"` — the query string has no types, and Django hands it over as text.
4. The comparison `available == "false"` is true, so the else-branch list keeps dishes where `available` is false: id 3 only.
5. `JsonResponse` serialises that one-dish list with status 200.

**Answer: only Suya, id 3, at 200.** Now change just the query text to `available=maybe` and redo step 4: neither comparison matches, no filter is applied, and all three dishes come back at 200 as if no filter had been asked for. The trace is the hole: text compared by hand can fall through silently, which is why Input Validation 1 gives the query string a door that converts and refuses instead.

## Worked example 2: specials, a dish id, and a word — in both written orders
<!-- bite: da3a9ce8-8f4e-4669-a76b-0ef60949898a -->

**What we know.** Patterns, in the order Step 3 wrote them: `menu/specials`, then `menu/<int:dish_id>`. **What we want.** The view for `GET /menu/specials`, `GET /menu/2`, `GET /menu/abc` and `GET /menu/-1` — and then the same four with the two patterns swapped.

![Route order in Django: patterns are tried in written order and the first full match wins, but the int converter accepts digits only, so the word specials falls through the dish pattern to the literal specials pattern in either written order, while a word like abc matches nothing and is answered 404](../../../images/django1-route-order.svg)

1. `menu/specials` against the first pattern: literal segments equal, full match. **`specials` answers.** Swapped order: against `<int:dish_id>` first, the slot must convert `specials` to digits and cannot, so that pattern does not match; the resolver moves on and the literal matches. **`specials` answers either way.**
2. `menu/2`: the literal fails at the second segment; the int pattern converts `2` to the integer 2 and fully matches. **`dish_detail` answers with `dish_id=2`**, in both orders.
3. `menu/abc`: literal fails, int conversion fails, no pattern remains. **404 from the resolver**, no view called.
4. `menu/-1`: the minus sign is not a digit, conversion fails the same way. **404**, where Flask's string slot would have handed `-1` to the lookup. Ids here are digits only, negatives included in the refusal.

**Answer: specials and dish 2 are order-proof thanks to the converter; words and negatives are 404s.** Contrast the siblings honestly: Flask's string converter would swallow `specials` into a lookup 404 without this literal-first habit, and Spring's typed variable refuses it as a 400 type mismatch. Django's answer is a quiet fall-through to 404 — neither ranking nor refusal, just no match. That fall-through is live-checked (LIVE 168), because resolver behaviour across releases is exactly the kind of thing to re-confirm, not assume.

## Worked example 3: adding a dish, one operation at a time
<!-- bite: 4792b616-c21a-4856-834f-9d5926f83df9 -->

**What we know.** `DISHES` holds ids 1, 2, 3. The request is `POST /menu` with body `{"name": "Ofada rice", "price_naira": 2000}`. **What we want.** The stored dish, the status, and the `Location` header.

1. The resolver matches `"menu"`; `list_menu` sees method `"POST"` and takes the second branch.
2. `json.loads(request.body)` parses the bytes into `{"name": "Ofada rice", "price_naira": 2000}`.
3. The new id: the existing ids are 1, 2, 3, so the largest is 3; one more than that is **4**.
4. `available` is absent from the body, so the default `True` is stored. The dish is `{"id": 4, "name": "Ofada rice", "price_naira": 2000, "available": true}`.
5. The dish is appended to `DISHES`, serialised with status **201**, and the response gains `Location: /menu/4` — the address where example 2's item view will now find it.

**Answer: 201, the new dish as JSON, `Location: /menu/4`, and the tray has four dishes.** One more trace is yours to predict before curling: repeat the POST with an empty body and watch a dish with `None` fields take id 5 at 201. The door that should have refused it is Validation 1's, not Routing's, and seeing the hole once, on purpose, is worth more than reading about it.

## The Python in this lesson
<!-- bite: 3c1d3006-dd3a-40c3-8e68-5b0eb566854c -->

1. **`request.GET.get("available")`**: `request.GET` is the parsed query string. `.get(key)` returns the text value or `None` if the key is absent — the same "absent is not empty" distinction the siblings teach, arrived at from Django's side.
2. **`json.loads(request.body)`**: `request.body` is bytes; `json.loads` accepts bytes and returns the parsed value. The `if request.body else {}` guard keeps an empty body from raising on an empty string.
3. **`max((d["id"] for d in DISHES), default=0) + 1`**: A generator expression feeds `max` every id; `default=0` keeps an empty tray from raising. Five operations hide in that one line, which is worked example 3's step 3 done slowly.
4. **`response["Location"] = ...`**: A Django response is a mapping of headers as well as a body. Setting the item after construction is how a view adds the `Location` a 201 owes the client.
5. **`HttpResponse(status=204)`**: The bare response class, for answers with a status and deliberately no body. DELETE's 204 is the case it exists for.

## Common pitfalls
<!-- bite: eb5bee60-44da-4c06-8309-6e59434df539 -->

1. **Expecting the framework to 405 for you.** Django calls the view for any method; a view that ignores `request.method` answers POST with the GET body at 200, as [[backend/frameworks/django/02-the-core-backend/002-django|lesson 002]] showed. Branch on the method, and answer 405 yourself for the rest.
2. **Writing a `str` slot for an id.** `<str:dish_id>` swallows `specials`, `abc` and `-1` into your lookup. Ids are `<int:dish_id>` in this subject: digits only, converted before the view runs, refusals become fall-through 404s.
3. **Trusting query text as a boolean.** `request.GET.get("available")` is always text or `None`; comparing it by hand lets `maybe` fall through to "no filter". It is this lesson's named hole, closed by Input Validation 1's door.
4. **Reading query values with `.get` and forgetting absent.** Absent and present-but-empty are different states (`None` versus `""`). Code that treats them alike will filter on a key nobody sent.
5. **Forgetting the `Location` header on a creation.** A 201 without it makes the client guess the new address. The response is a header mapping; set `Location` before returning.
6. **Giving DELETE a `JsonResponse`.** `JsonResponse` needs a document to serialise; a 204 must have no body. Use `HttpResponse(status=204)` and let the answer be empty on purpose.

## Check your understanding
<!-- bite: e15d2b15-ff33-49ff-92b9-f06744056b8f -->

Try each one before you open the answer.

1. <!-- q: mcq id="1b061a73" -->
   With `<int:dish_id>` in the item pattern, what does `GET /menu/specials` reach, in either written order of the two patterns?

   - [x] The literal `specials` view: the word is not digits, so the int pattern does not match and the resolver falls through
   - [ ] `dish_detail` with `dish_id` as the text `"specials"`
   - [ ] A 400 type-mismatch refusal from the resolver
   - [ ] Whichever pattern is written first, with no fall-through

   <details><summary>Answer</summary>

   The converter accepts digits only, so `specials` fails the int pattern's match and the resolver moves on to the literal, in either order. A failed conversion is a non-match in Django, not an error — that fall-through is worked example 2.

   </details>

2. <!-- q: mcq id="be30b0d8" -->
   `GET /menu?available=maybe` against Step 1's `list_menu` returns what?

   - [x] All dishes, unfiltered, at 200: neither text comparison matches, so no filter applies
   - [ ] Only unavailable dishes, because `maybe` is treated as false
   - [ ] A 400 refusing the unconvertible text
   - [ ] An empty list

   <details><summary>Answer</summary>

   `maybe` equals neither `"true"` nor `"false"`, so the code applies no filter. That silent fall-through is the hole Input Validation 1 closes with a converting door.

   </details>

3. <!-- q: exact id="37ff5d1a" answer="201" -->
   `POST /menu` with a valid JSON body adds a dish. Which status answers it, with a `Location` header?

   <details><summary>Answer</summary>

   201 Created. The collection's POST creates a resource, so it answers 201 and names the new dish's address in `Location` — worked example 3.

   </details>

4. <!-- q: exact id="ddfbfdeb" answer="7" -->
   [[backend/frameworks/django/02-the-core-backend/002-django|Lesson 002]]'s pin was 2. This lesson adds five operations, all public. What is the pin now?

   <details><summary>Answer</summary>

   7. Public becomes 2 + 5 = 7, and the pin is 7 + 0 + 0 = 7. The derivation is in Step "Counting again", with each addition on its own line.

   </details>

5. <!-- q: gap id="5745d7d4" answers="204" -->
   A successful `DELETE /menu/2` answers `___` with no body, built from `HttpResponse`, not `JsonResponse`.

   <details><summary>Answer</summary>

   204. No Content: the deletion succeeded and there is deliberately nothing to serialise, so the body is empty.

   </details>

6. <!-- q: open id="437df01f" -->
   Why does a Django view have to answer 405 itself, when Flask and Spring answered it for you?

   <details><summary>Answer</summary>

   Django's resolver matches paths, not methods: it calls your view for any method on a matched path and hands you `request.method` to interpret. Flask's URL map and Spring's mappings include the method in the match, so they can refuse with 405 before the view runs. In Django the refusal is view code, which this lesson writes as the final branch of each view.

   </details>

## Check your understanding: worked problems
<!-- bite: 1c7b00d2-d1b3-4d6e-894e-708a2345a267 -->

Work each one before you open the answer. Every value you need is in the question.

1. <!-- q: exact id="821cec5f" answer="2" -->
   The tray holds: id 1 available true, id 2 available true, id 3 available false, id 4 available false. How many dishes does `GET /menu?available=false` return?

   <details><summary>Answer</summary>

   2. The false branch keeps dishes where `available` is false, which are ids 3 and 4: two dishes returned.

   </details>

2. <!-- q: exact id="99bd93c2" answer="7" -->
   The converter receives the path segment `007`. What integer does `dish_detail` receive as `dish_id`?

   <details><summary>Answer</summary>

   7. The int converter accepts the digit text and converts it with `int()`, so leading zeros disappear: `007` arrives as the integer 7, and the lookup is for dish 7.

   </details>

3. <!-- q: exact id="b7c9f8b5" answer="404" -->
   `PATCH /menu/99` arrives, and dish 99 does not exist. What status answers, and who writes it?

   <details><summary>Answer</summary>

   404, written by `dish_detail` itself: `find_dish` returned `None`, and the view's own branch answers `JsonResponse({"detail": "Dish not found"}, status=404)` before any method handling.

   </details>

4. <!-- q: exact id="8f9be3f5" answer="9" -->
   From this lesson's pin of 7 public, a later lesson adds 2 more public operations and gates nothing. What is the new pin, public + login + permission with the last two still 0?

   <details><summary>Answer</summary>

   9. Public becomes 7 + 2 = 9, and the pin is 9 + 0 + 0 = 9 — the same one-operation-per-line move as this lesson's derivation, on fresh numbers.

   </details>

## Practice — independent task
<!-- bite: 922b406c-70c3-472a-9d53-19453508cdd8 -->

Add one filter of your own to the collection, and open one hole on purpose:

1. Extend `list_menu`'s GET branch with a `max_price` query parameter: when present and numeric, keep only dishes with `price_naira` at or below it. Invalid text may fall through unfiltered for now — say so in a comment, because Validation 1 inherits the debt.
2. POST an empty body to `/menu`, then GET the dish it created. Record its id, its `None` fields, and its 201.
3. PATCH that dish with a real name and price, then DELETE it, then GET it again.

**Done when** `GET /menu?max_price=1500` shows only dishes at or under 1500 naira, your notes record the sequence 201 (empty-posted dish) → 200 (patched) → 204 (deleted) → 404 (gone), and the pin is still 7 — you changed behaviour inside existing operations, not the count.

## Tradeoffs, limits and extensions
<!-- bite: c11c470e-1cb6-4862-9dc5-d4239c00a543 -->

Django's hand-rolled method handling is the mirror of its resolver's simplicity. The gain: one list, read top to bottom, decides everything, and a view's whole behaviour — methods, statuses, bodies — sits in one function you can read in a minute. The cost: every view re-implements the method branch and the 405, the query string arrives unconverted, and bodies arrive unparsed; three siblings' framework doors become your code, collected deliberately in the Validation and Errors lessons.

Two limits to keep visible. The store is one list in one process: restart the server and the tray resets, and a second server process would keep a second tray. The repository lesson (005) picks exactly that seam to cut. And every answer's shape is still view-local (`{"detail": ...}` here, a bare list there); one envelope for all of them is the Errors lessons' work, not Routing's.

## Your project so far
<!-- bite: 2bee42fe-b772-4cdf-932c-b4b5327066f6 -->

```text
mama-put-api/
├── .venv/                 ← the project's Python environment (never commit)
├── manage.py              ← python manage.py runserver (server still running)
└── mama_put_api/
    ├── settings.py        ← untouched so far; the middleware list lives here
    ├── urls.py            ← DISHES, find_dish, 4 views, 7 operations (pin 7 = 7+0+0)
    └── wsgi.py            ← untouched
```

## Before moving on
<!-- bite: 962806a3-b095-4b1c-b508-5f68e3599cbf -->

**Done when** all five menu jobs answer with the statuses above, `specials` works in either pattern order and you can say why, and you can re-derive 7 = 7 + 0 + 0.

**Next:** [[backend/frameworks/django/02-the-core-backend/004-middleware|004 — Middleware]]. Logging and guarding work that wraps every route, the onion order that decides behaviour, and the app's own 404 — in Django's list, where the order you write is the journey every request takes.

## Related
<!-- bite: 607bc7ff-4a7b-414d-919b-526bafb2f6c1 -->

- [[backend/frameworks/django/02-the-core-backend/002-django|Previous: Django]]
- [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing in Flask]] — ranking and string slots, the contrasts this lesson draws
- [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Routing in Spring Boot]] — typed variables refusing with 400
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — the design ideas behind these routes

## About this lesson
<!-- bite: ce0de0b4-5cfb-451f-a3a5-bc6d5a264d14 -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so `runserver`, resolver fall-through (including the `-1` and `abc` 404s) and header behaviour are written-not-run and queued on LIVE 168. The routing, converter, filter and status logic printed here was compiled and exercised against hand-written fake `django.http` / `django.urls` stubs plus a pure-logic resolver model in scratch while writing, and the pin move 2 → 7 with its five named operations is asserted by `scripts/diagrams/django_batch1.py`. The empty-body `None` hole and the `available=maybe` fall-through are deliberate, named in-lesson, and closed by the Validation lessons the index promises.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]]. Covers REST resources and methods, the `int` path converter, query parameters as text, JSON bodies via `request.body`, hand-answered status codes including 405, written-order resolution with fall-through, and the pin derivation 2 + 5 = 7.
