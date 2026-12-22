---
id: 78bc1fb0-edec-4c4f-966b-ab2d25590267
---

# Routing

**Routing is how your app decides which function should answer a request, by looking at its method (like GET or POST) and its path (like `/menu/7`).**

## Before you start
<!-- bite: 280e47ac-a38a-44f3-931a-88ccdf07132a -->

You should have the Mama Put API from [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|Your First FastAPI Server]] running with `uv run uvicorn app.main:app --reload`.

After this lesson you will be able to:

1. Write routes for all the common methods: GET, POST, PATCH and DELETE.
2. Read an ID from the path, filters from the query string, and data from the body — each as a typed parameter.
3. Choose the right status code for each answer.
4. Group related routes with `APIRouter`.

## What routing is
<!-- bite: 89299d5e-2978-479a-80d7-d8bfc54d85b2 -->

Our first app answered two fixed addresses. But a real menu needs one dish by its ID, new dishes, changes and removals. So how does FastAPI decide which function answers which request, and where does each piece of the request land? That's routing. You meet routing every time you use a website: `/menu` shows the whole menu, `/menu/7` shows one dish, and the same address can mean "show it" or "delete it" depending on the method.

In this lesson the menu gets all five jobs a resource needs, reads data from the three places a request carries it (path, query string and body) into typed parameters, answers with the right status, and moves into a router of its own.

## Where we stopped
<!-- bite: 5aa27db2-f724-448a-9dce-fe7d195ff41e -->

Remember our menu from Your First FastAPI Server? It was two dictionaries written straight into a handler, and the only thing a client could do was ask for all of it. Mama's kitchen needs more than that:

1. See the whole menu, or only what's available today.
2. See one dish.
3. Add a new dish (she's started selling ofada rice).
4. Change a dish (the price of beans went up again).
5. Remove a dish.

Five jobs. Each one is a route, and in FastAPI each piece of the request — the ID, the filter, the body — arrives already named by a parameter in the handler's signature.

## Terms used in routing
<!-- bite: 30c3dac4-f211-4aa5-97da-4da562d8106e -->

1. **Method**: This is also called the **HTTP verb**. It is the word at the front of a request that says what kind of action the client wants. GET means "give me", POST means "create this", PATCH means "change part of this", PUT means "replace this", and DELETE means "remove this".
2. **Path**: This is the part of the address after the domain, like `/menu/7`.
3. **Path parameter**: This is also called a **route parameter**. It is a named slot in a path, written in braces like `/menu/{dish_id}`. When a request for `/menu/7` arrives, FastAPI puts `7` into the handler's `dish_id` parameter — as an `int`, because the annotation says `int`.
4. **Query parameter**: This is the part after a `?` in an address, like `?available=true`. It carries optional extras such as filters and page numbers. In FastAPI it is just a handler parameter with a default, like `available: bool | None = None`, and FastAPI converts the text for you.
5. **Body**: This is the data a client sends inside the request, usually as JSON, when it creates or changes something. In FastAPI a body is a **Pydantic model** parameter: declare a model with the fields you expect, and FastAPI parses the JSON into it before your handler runs.
6. **Resource**: This is one kind of thing your API is about. The menu is a resource. Each dish is one item of it, with its own path.

## The menu as a resource
<!-- bite: 3543d13b-dc7f-45ae-b8a7-e66bc696976e -->

The usual way to design these routes is around the resource, not the action. One path for the whole collection, one path for a single item, and the method says what to do:

| Method | Path | What it does | Status on success |
|---|---|---|---|
| GET | `/menu` | list dishes | 200 OK |
| GET | `/menu/{dish_id}` | get one dish | 200 OK |
| POST | `/menu` | add a dish | 201 Created |
| PATCH | `/menu/{dish_id}` | change some fields of a dish | 200 OK |
| DELETE | `/menu/{dish_id}` | remove a dish | 204 No Content |

## Seeing the menu as a resource
<!-- bite: fdd3865f-bb78-4e14-b796-f0551d89a4ad -->

The same five routes as a picture: two paths, and the method decides what happens to each.

![The menu as a resource: /menu/{dish_id} is one dish, where GET returns it (200), PATCH changes some fields (200) and DELETE removes it (204); /menu is the collection, where GET lists dishes (200) and POST adds one (201 Created with a Location header)](../../../images/fa-menu-resource.svg)

Notice there's no `/addDish` or `/deleteDish`. The method already says "add" or "delete", so the path only needs to say *what*. This is the style called REST, and [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] explains it properly. Here we just use it.

## A place to keep the dishes
<!-- bite: 6836f2c0-feec-470a-805c-4c6485f5a119 -->

We don't have a database yet; that comes in [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]. For now, a list in memory will do. It resets every time the app restarts, which is fine while we're learning.

Replace `app/main.py` with this start:

```python
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI()

class Dish(BaseModel):
    id: int
    name: str
    price_naira: int
    available: bool = True

class NewDish(BaseModel):
    name: str
    price_naira: int

class DishPatch(BaseModel):
    name: str | None = None
    price_naira: int | None = None
    available: bool | None = None

dishes: list[Dish] = [
    Dish(id=1, name="Jollof rice", price_naira=1500),
    Dish(id=2, name="Beans and plantain", price_naira=1200),
    Dish(id=3, name="Pounded yam and egusi", price_naira=2500, available=False),
]
next_id = 4
```

Three models, each with one job. `Dish` is a stored dish. `NewDish` is what a client sends to add one — no `id`, because the server makes it. `DishPatch` is a change, where every field is optional, so "send only the price" is sayable. Notice what FastAPI gives you for free here: there is no body-parser step to switch on (compare Express's `express.json()`), because a body parameter *is* the instruction to read and parse the JSON body.

One more helper, the find-or-404 every one-dish route needs:

```python
def find_dish(dish_id: int) -> Dish:
    for dish in dishes:
        if dish.id == dish_id:
            return dish
    raise HTTPException(status_code=404, detail="Dish not found")
```

`raise HTTPException(...)` stops the handler and FastAPI answers 404 with `{"detail":"Dish not found"}`. This is a different 404 from Your First FastAPI Server's: there, *no route* matched. Here the route matched fine, but the dish doesn't exist. Both mean "not found", and the client doesn't need to know which.

## Reading the query string: listing dishes
<!-- bite: 9f7c680f-58c9-403c-923a-7ea429cc833a -->

```python
@app.get("/menu")
async def list_menu(available: bool | None = None):
    if available is None:
        return dishes
    return [dish for dish in dishes if dish.available is available]
```

```bash
curl http://127.0.0.1:8000/menu
curl "http://127.0.0.1:8000/menu?available=true"
```

Two things to notice. First, the annotation does the converting: the query value arrives as the text `"true"`, and because the parameter says `bool`, FastAPI hands you the boolean `True`. Ask for `?available=maybe` and FastAPI answers `422` before your handler runs — the door doing its job. Second, the query string is optional: the same route answers both requests, because the parameter has a default. That's what query strings are for, extras that change *how* you get the resource, not *which* resource.

## Reading a path parameter: one dish
<!-- bite: aec111a9-ce27-4ca2-a59a-4edc2d7d40d3 -->

```python
@app.get("/menu/{dish_id}")
async def get_dish(dish_id: int):
    return find_dish(dish_id)
```

```bash
curl http://127.0.0.1:8000/menu/2
curl -i http://127.0.0.1:8000/menu/99
curl -i http://127.0.0.1:8000/menu/specials
```

`{dish_id}` is a slot, and the `int` annotation turns it into a converter: for `/menu/2`, FastAPI passes `dish_id=2` as a number. For `/menu/99` nothing matches in our list, so `find_dish` raises the 404. For `/menu/specials` — hold that thought until "The order of routes matters" below.

## Reading the body: adding a dish
<!-- bite: 4910bb91-d800-49bf-886f-e4c1a5e25047 -->

```python
@app.post("/menu", status_code=201)
async def add_dish(new_dish: NewDish, response: Response):
    global next_id
    dish = Dish(id=next_id, name=new_dish.name, price_naira=new_dish.price_naira)
    next_id += 1
    dishes.append(dish)
    response.headers["Location"] = f"/menu/{dish.id}"
    return dish
```

```bash
curl -i -X POST http://127.0.0.1:8000/menu \
  -H "Content-Type: application/json" \
  -d '{"name":"Ofada rice","price_naira":2000}'
```

`-X POST` sets the method, `-H` says "this body is JSON", and `-d` is the body itself. The answer is `201 Created`, not 200, because something new now exists — the status is in the decorator, where it belongs. The `Location` header tells the client where to find it. Good APIs do both, and clients rely on them.

There's still a hole here, sha, but it's smaller than in other frameworks: the body is parsed into `NewDish`, so a missing `name` or a text price is refused with a 422 at the door before your code runs. What the model above does *not* check is the sense of the values — a price of `-5` parses fine. Checking every value properly is [[backend/frameworks/fastapi/02-the-core-backend/007-validation-1|Input Validation 1]]. Keep the hole in mind; we'll close it.

## Changing and removing a dish
<!-- bite: 772a595d-cc69-40b0-b23c-ce04620dc217 -->

```python
@app.patch("/menu/{dish_id}")
async def change_dish(dish_id: int, patch: DishPatch):
    dish = find_dish(dish_id)
    for field, value in patch.model_dump(exclude_unset=True).items():
        setattr(dish, field, value)
    return dish

@app.delete("/menu/{dish_id}", status_code=204)
async def remove_dish(dish_id: int):
    dishes.remove(find_dish(dish_id))
    return Response(status_code=204)
```

PATCH only changes the fields the client sent: `model_dump(exclude_unset=True)` gives just those fields, so sending `{"price_naira": 1400}` leaves the name alone. (PUT would replace the whole dish, so the client would have to send every field.) DELETE answers `204 No Content`: it worked, and there's nothing more to say.

```bash
curl -X PATCH http://127.0.0.1:8000/menu/2 \
  -H "Content-Type: application/json" -d '{"price_naira":1400}'
curl -i -X DELETE http://127.0.0.1:8000/menu/3
```

## Path parameters or query parameters?
<!-- bite: f59ae9e8-2dc3-480d-ac8b-405fa79bfce9 -->

You've now used both, so here's the rule for choosing.

1. **A path parameter says *which thing*.** `/menu/2` is dish 2. Take the `2` away and you're asking for something else. If it identifies the resource, it goes in the path.
2. **A query parameter says *how you want it*.** `/menu?available=true` is still the menu, just filtered. Take the query away and you still get the menu. Filters, searches, sorting, page numbers and "which fields to include" all go in the query.

So `GET /orders?customer=ada&status=pending` is the orders list, filtered. And `GET /customers/ada/orders` is "Ada's orders" as its own resource. Both are fine REST. Pick one and use it everywhere.

Query parameters get a whole lesson later, [[backend/frameworks/fastapi/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]], because once the menu has 500 dishes, "give me everything" stops working.

One more thing you may have noticed: success answers are a bare list, a dish, or a 204, and failures are `{"detail": ...}`. A client has to guess what it'll get. In [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] every response, good or bad, gets one predictable shape.

## The order of routes matters
<!-- bite: 9ca09db9-10ab-4a0e-ae1e-ee55cd5e4b00 -->

Mama wants a "today's specials" page. You add it at the bottom, below the one-dish route:

```python
@app.get("/menu/specials")
async def specials():
    return [dish for dish in dishes if dish.price_naira < 1500]
```

Before you try it, predict: what does `GET /menu/specials` return?

It returns the specials, even down here — and this is where FastAPI differs from Express. Remember from Your First FastAPI Server that Starlette walks down the routes **in the order you wrote them**. `/menu/{dish_id}` comes first, but its `int` slot is a converter: it only matches digits, so `"specials"` doesn't fit the slot, Starlette moves on, and your specials route gets its turn. `GET /menu/2` still reaches the one-dish handler, with `dish_id=2`.

## Seeing the route order
<!-- bite: 963c4330-bffa-40cf-be8d-cb78061a56c5 -->

Here are both cases side by side. On the left, our `int` slot rejects "specials" and the fixed path answers. On the right, the trap: a `str` slot accepts any text, swallows "specials", and the dish lookup answers 404.

![Route order in FastAPI: with an int dish_id the converter rejects specials so the fixed route still answers; with a str dish_id the slot swallows specials and the dish lookup answers 404 Dish not found](../../../images/fa-route-order.svg)

The habit is still: put fixed paths **before** paths with parameters. It costs nothing, and it keeps working when an ID shape changes (a string slug, a UUID) and the converter stops protecting you. This "first match wins" rule comes back again and again. Keep it close.

## Grouping routes with a Router
<!-- bite: a3b67dce-53ee-44a6-8330-20ed6211a61d -->

Look at our file. Every menu route starts with `/menu`, and soon we'll have `/orders` and `/auth` too. One long file full of `@app.get(...)` gets hard to read fast.

`APIRouter` is a mini app that holds a group of routes. Give it the shared prefix once, write the paths relative to it, then plug it in:

```python
menu_router = APIRouter(prefix="/menu", tags=["menu"])

@menu_router.get("")
async def list_menu(available: bool | None = None):
    ...

@menu_router.get("/specials")
async def specials():
    ...

@menu_router.get("/{dish_id}")
async def get_dish(dish_id: int):
    ...

@menu_router.post("", status_code=201)
async def add_dish(new_dish: NewDish, response: Response):
    ...

app.include_router(menu_router)
```

`app.include_router(menu_router)` says "handle everything under `/menu` with this router". Inside, `""` means `/menu` and `"/{dish_id}"` means `/menu/{dish_id}`. Same routes, now in one group — and grouped under the `menu` tag in the `/docs` page FastAPI builds. In [[backend/frameworks/fastapi/02-the-core-backend/005-structuring-a-fastapi-app|Structuring a FastAPI App]] each group gets its own file.

## The Python in this lesson
<!-- bite: b03693f7-8f36-40a7-bbac-67ffd548f400 -->

1. **`class Dish(BaseModel)`**: This defines a **class** that inherits from `BaseModel`. Each annotated line (`id: int`) becomes a field with a type, and Pydantic builds the checking and JSON conversion from those lines.
2. **`available: bool = True`**: The `= True` is a **default value**: a Dish built without `available` gets `True`. `NewDish` has no defaults, so both fields are required from the client.
3. **`name: str | None = None`**: `str | None` means "text, or `None`". In `DishPatch` every field allows `None` and defaults to it, which is how "not sent" is represented.
4. **`dishes: list[Dish] = [...]`**: `list[Dish]` is a **parameterised generic**: a list whose items are Dishes. The annotation tells readers (and tools) what the variable holds; the list itself is plain Python.
5. **`global next_id`**: Inside a function, assigning to a name makes it local unless you declare `global`. The POST handler increments the module-level counter, so it declares it. You'll replace this pattern with a repository in Structuring a FastAPI App.
6. **`[dish for dish in dishes if dish.available is available]`**: This is a **list comprehension**: build a new list from the old one, keeping only items where the condition holds. `is available` compares booleans (or `None`), which is safe for these singletons.

## The Python in this lesson, continued
<!-- bite: 2df66dc2-0cd2-4806-b8a3-291097ec31f6 -->

The rest of the Python this lesson used.

7. **`raise HTTPException(status_code=404, detail="Dish not found")`**: `raise` stops the function on the spot and hands an exception to FastAPI, which turns this one into a 404 JSON response. Nothing after the `raise` in this call path runs.
8. **`patch.model_dump(exclude_unset=True)`**: Pydantic turns the model back into a plain dictionary; `exclude_unset` drops fields the client never sent, which is exactly what PATCH needs.
9. **`setattr(dish, field, value)`**: This sets a named attribute by text name. The loop copies each sent field onto the stored dish without naming them one by one.
10. **`f"/menu/{dish.id}"`**: An **f-string**: text with `{ }` expressions worked out and dropped in. This one builds the `Location` header value.

## Common mistakes
<!-- bite: fefd2ae6-83e5-4f7c-8ea5-11e857ffa33c -->

1. **Verbs in paths.** `/getDish/2` instead of `GET /menu/2`. The method is already the verb.
2. **Always answering 200.** Created things are 201, empty answers are 204, missing things are 404. Clients make decisions from the status — and in FastAPI the status for POST and DELETE belongs in the decorator's `status_code`, not in a prayer at the end of the handler.
3. **Treating the query as text.** `available` arrives as the boolean its annotation says, not the text `"true"`. (And `?available=maybe` never reaches your handler: the door answers 422.)
4. **A parameter route above a fixed one, with a `str` slot.** `/{dish_id}` as text swallows `/specials`. With `int` you get away with the wrong order once; the habit is fixed-first ever after.
5. **PATCH that overwrites with `None`.** Copying every patch field, sent or not, erases the fields the client didn't mention. `exclude_unset=True` is the whole fix.
6. **Forgetting the response settles the shape.** A handler that returns `None` by falling off the end answers 200 with `null`. Every handler here returns its dish, its list, or an explicit `Response`.

## Check your understanding
<!-- bite: d6e3ac23-2cbe-46cf-bb4b-6ddb8293ca3d -->

Try each one before you open the answer.

1. <!-- q: mcq id="e91dfc8d" -->
   A client wants all the dishes that are available today. Which request fits a REST design?

   - [x] `GET /menu?available=true`
   - [ ] `GET /menu/available`
   - [ ] `POST /menu/filter` with `{ "available": true }`
   - [ ] `GET /getAvailableDishes`

   <details><summary>Answer</summary>

   It's still the menu, just filtered, so the filter goes in the query string. FastAPI's `available: bool | None` parameter converts the text `"true"` to the boolean `True` before your handler runs.

   </details>

2. <!-- q: mcq id="fd76bc01" -->
   Where does each piece of this request land in the handler? `GET /menu/5?available=true`, against `async def get_dish(dish_id: int, available: bool | None = None)`.

   - [x] `dish_id` is the integer `5` from the path, `available` is the boolean `True` from the query
   - [ ] `dish_id` is the text `"5"` from the query, `available` is the boolean `True` from the path
   - [ ] Both arrive as text, and converting them is the handler's job
   - [ ] The path part stays in the URL and only the query reaches the handler

   <details><summary>Answer</summary>

   The annotations decide: `int` makes the path slot a converter that hands you a number, and `bool` converts the query text. What you write in the signature is where FastAPI puts each piece.

   </details>

3. <!-- q: exact id="c6ccaada" answer="201" -->
   A `POST /orders` succeeds and a new order now exists. What status code should the API answer with?

   <details><summary>Answer</summary>

   201 Created, with a `Location` header saying where the new order lives. In FastAPI that status goes in the decorator: `@app.post("/orders", status_code=201)`. 200 only means "it went fine".

   </details>

4. <!-- q: exact id="d2b47a7f" answer="204" -->
   A `DELETE /menu/3` succeeds and there's nothing more to say. What status code fits?

   <details><summary>Answer</summary>

   204 No Content: it worked, and the response has no body. The decorator carries it (`status_code=204`) and the handler returns an explicit empty `Response`.

   </details>

5. <!-- q: open id="128beacc" -->
   A router has `GET /menu/{dish_id}` with `dish_id: int`, and below it `GET /menu/specials`. A request for `GET /menu/specials` arrives. What runs, and what would change if `dish_id` were annotated `str` instead?

   <details><summary>Answer</summary>

   The specials handler runs. Starlette tries the first route, but the `int` converter only matches digits, so `"specials"` doesn't fit the slot and matching moves on. With `str`, the slot matches any text: the one-dish handler runs with `dish_id="specials"`, finds no such dish, and answers 404. The habit either way: fixed paths before parameter paths.

   </details>

6. <!-- q: mcq id="c802dcb7" -->
   A request to `GET /menu?available=true` arrives, against `async def list_menu(available: bool | None = None)`. What is `available` inside the handler?

   - [x] The boolean `True`
   - [ ] The text `"true"`
   - [ ] `None`, until you parse the query string yourself
   - [ ] The number 1

   <details><summary>Answer</summary>

   The `bool` annotation converts the query text before your handler runs. An unconvertible value like `?available=maybe` never reaches the handler at all: FastAPI answers 422 at the door.

   </details>

## Practice
<!-- bite: bbb1ea82-a698-4ef2-a76e-9fcbd6111e2c -->

Mama Put API needs orders. Using a second list, two more models, and a second router mounted at `/orders`, add:

1. `POST /orders` with a body like `{ "dish_id": 1, "quantity": 2 }`. Answer 201 with the new order, which has an `id`, the `dish_id`, the `quantity`, and `status: "pending"`, plus a `Location` header.
2. `GET /orders/{order_id}` returns one order, or 404.
3. `PATCH /orders/{order_id}/status` with `{ "status": "ready" }` changes the status.

Edge cases: ordering a dish that doesn't exist should answer 404, not create an order.

**Done when** you can create an order with `curl`, fetch it, mark it ready, and fetch it again to see the new status.

## Your project so far
<!-- bite: 6ee46fde-b1e0-4b25-a10f-feda3e863461 -->

```text
mama-put/
├── pyproject.toml
├── uv.lock
└── app/
    ├── __init__.py
    └── main.py        ← the Dish, NewDish and DishPatch models, the in-memory
                          dishes list, and the menu routes on a menu router
                          (the orders practice adds a second router here)
```

## Before moving on
<!-- bite: 9fa241c8-b8ea-4438-becc-1de9e907b023 -->

You can now design a resource's routes, read the three places a request carries data (path, query, body) as typed parameters, answer with the right status, and keep related routes together with a router.

But look at what we keep repeating. Every route that takes an ID does the same "find it or 404" through `find_dish`. Every route will soon need "is this user logged in?". And the request passes through work that isn't any route's business — logging it, timing it. In FastAPI that around-the-route work has two homes: **middleware** for the whole app, and **dependencies** for one route. [[backend/frameworks/fastapi/02-the-core-backend/004-middleware|Middleware]] is about both.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/004-middleware|Middleware]]. How one piece of work (logging every request, finding the dish, checking a staff key) runs around many routes without being copied into each, and why the order of that work is the behaviour.

## Related
<!-- bite: 92226967-9d6c-4530-84ce-451f8a731211 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — the design ideas behind these routes
- [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|Previous: Your First FastAPI Server]]

## About this lesson
<!-- bite: 45311ede-7c09-41be-b562-8eece45e2b1e -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/003-routing|Routing]] in FastAPI idiom, against the in-memory state Routing itself created, and not run. The route-order claim here (an `int` converter rejects `"specials"`; a `str` slot swallows it) is asserted in `scripts/diagrams/backend_fastapi.py` and is on the live-check list for this batch.
- **Level:** Beginner. Lesson 03 of [[backend/frameworks/fastapi/index|FastAPI]]. Covers routes for every common method, path parameters and converters, query parameters, JSON bodies as Pydantic models, status codes, route order, and `APIRouter`.
