---
id: fe8da32d-85ad-4885-b1a1-583ba1ba1552
---

# Your First FastAPI Server

**A first FastAPI server is a Python program that listens for HTTP requests and hands each one to the function you wrote for its route.**

## Before you start
<!-- bite: 32cdb53b-8a3b-4745-8bca-bbfe1d248eb5 -->

You should be able to:

1. Have the `mama-put` project from [[backend/frameworks/fastapi/01-getting-set-up/001-installing-and-setting-up-fastapi|Installing and Setting Up FastAPI]], with `uv run` working inside it.
2. Read `async def` and `await`, and say what an event loop is for. If you can't yet, read [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]] first; the first half is enough for now.
3. Explain what a request and a response are, in a sentence. If you can't yet, read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]] first.

After this lesson you will be able to:

1. Add FastAPI and uvicorn to the project, and start a server.
2. Name the layers under every FastAPI app (your handlers, FastAPI, Starlette, uvicorn) and what each one does.
3. Send back JSON and a status code from a handler, and say what 404 and 405 look like.
4. Explain the one bug everybody ships with `async def`, and why a plain `def` handler is sometimes the right answer.

## What a first FastAPI server is
<!-- bite: 487d69c9-d09a-4158-aa49-98830426c03b -->

In Installing and Setting Up FastAPI we installed uv and made an empty project. So what does it take to make that project answer a request, and what does FastAPI actually do when one arrives? **FastAPI is a Python framework for building JSON APIs, where your type hints become the rules.** You write a function with typed parameters, and FastAPI uses those types to read the request, check it, and write the API documentation. Because one set of types does all three jobs, they can't drift apart.

A first FastAPI server is the smallest version of that: an `app` object with two routes, started by a separate server program, uvicorn. In this lesson we write it, run it, follow one request through the layers under it, meet `Depends()` and Pydantic, and see the documentation FastAPI builds for free at `/docs`.

## The app we will build in this subject
<!-- bite: aade1479-0e44-4415-9ac1-53e57febd12b -->

Every lesson in this subject adds to one app, so you never start from zero again.

Imagine a **Mama Put**: the woman by the roadside with the big pots, selling jollof, beans, plantain and stew. Her customers are now ordering on their phones, so she needs a backend. That backend is what we will build, and we will call it **Mama Put API**.

By the last lesson it will:

1. Show the menu, and let the kitchen add, change and remove dishes.
2. Let customers sign up, log in, place orders and pay for them with Paystack.
3. Let only kitchen staff mark an order as "ready", and show new orders live on a kitchen screen.
4. Store everything in PostgreSQL, kept fast with Redis. The main track writes its own SQL; an optional detour later swaps an ORM in behind the same interfaces.
5. Offer the same data over GraphQL, and as an MCP server so AI assistants can order for a customer.
6. Send receipts and "your food is ready" messages from a **second, separate service**, so you learn how microservices talk to each other.
7. Check every request, handle every error, have tests, logs and metrics, and run on a real server, deployed automatically when you push.

It's the same app the [[backend/frameworks/net-http/index|net/http]], [[backend/frameworks/axum/index|Axum]] and [[backend/frameworks/express/index|Express]] subjects build, so you can put any lesson next to its twin and see what Python changes. Today we just get the pot on the fire: a server that starts and answers its first request.

## Think of it like this
<!-- bite: a9412778-0327-47a1-b8ff-949f90a9e689 -->

Think of Mama Put's stand. A customer walks up and says "one plate of jollof". Mama listens, picks the right pot, dishes the food and hands it over.

A FastAPI server is Mama for the internet. A request comes in ("give me the menu"). FastAPI looks at what was asked for, picks the function you wrote for that request, and hands back whatever the function returns, as JSON.

**Where the picture stops working.** Mama serves one customer at a time. Our server serves many at once, on one event loop, switching to another request whenever one is waiting for the database or the network. That switch is where the first FastAPI trap lives ("The bug everybody ships", below): a function that blocks the loop blocks everybody. For a lifetime you will mostly write here, in your handlers.

## Terms used in this lesson
<!-- bite: ed75150d-a771-404a-9ea6-6f202c3daa1a -->

1. **FastAPI**: This is the framework you write your routes in. It reads your type hints, matches requests to your functions, checks the input, and builds the API documentation.
2. **Starlette**: This is the smaller web framework underneath FastAPI. It handles the ASGI interface — requests in, responses out — and the middleware stack. FastAPI adds routing conveniences, validation and documentation on top of it.
3. **uvicorn**: This is the server program that actually listens on the port and runs your app. FastAPI makes the app; uvicorn starts it. You run it with `uv run uvicorn app.main:app`.
4. **Path operation**: This is also called a **path operation function**. It is a handler decorated with something like `@app.get("/menu")`: "when a request like this arrives, run this function."
5. **HTTPException**: This is FastAPI's way for a handler or dependency to stop with an error status and a message, which FastAPI sends back as JSON. You will use it from Routing on.
6. **OpenAPI**: This is the standard document describing an API's paths, inputs and responses. FastAPI builds it from your functions and serves interactive documentation at `/docs`.

## Step 1: add FastAPI and uvicorn
<!-- bite: d3fe025c-286b-4909-a699-aa63587858f4 -->

In Installing and Setting Up FastAPI we made the empty `mama-put` project. Now add the two packages this server needs:

```bash
uv add fastapi uvicorn
```

1. **`uv add fastapi`** adds FastAPI to `pyproject.toml`'s `dependencies`, at the newest version, and downloads everything FastAPI itself needs (including Pydantic, the validation library below).
2. **`uv add uvicorn`** adds the server program that will listen and run the app.

`uv` also updated `uv.lock`, with the exact version of every package and every package *they* use. Commit it: it's what makes your build the same on every machine.

## Step 2: four layers, one server
<!-- bite: 7e0e49a5-4c44-429f-a980-bee0d03934cc -->

Before the code, the picture, because FastAPI is unusual: it isn't one big framework, it's the top of a stack, each layer made for one job.

![The stack under every FastAPI app, top to bottom: your handlers, then FastAPI (routing and validation), Starlette (ASGI and middleware) and uvicorn on the asyncio event loop (the server, sockets and timers)](../../../images/fa-four-layers.svg)

1. **Your handlers** are your functions: the menu, orders and payments logic. This is where you will spend the subject.
2. **FastAPI** adds routing from your decorated functions, validation from your type hints, `Depends()` for handing in what a handler needs, and the OpenAPI document. Your return value becomes the response.
3. **Starlette** does the ASGI work underneath: it gives every request a scope, runs the middleware stack ([[backend/frameworks/fastapi/02-the-core-backend/004-middleware|Middleware]]), and matches the path to a route.
4. **uvicorn** is the server. It accepts connections and runs your app on Python's asyncio event loop, switching between requests whenever one waits on something slow. A plain `def` handler runs in a thread pool instead (see "The bug everybody ships").

## Step 3: your first server
<!-- bite: f653c5de-61e7-48d6-9fbe-df7112050139 -->

Create the app package and its entry file. `mkdir app`, make an empty file `app/__init__.py` (it marks the folder as a package uvicorn can import), and replace the starter `main.py` from Installing and Setting Up FastAPI with `app/main.py`:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def open_shop():
    return {"message": "Mama Put is open!"}

@app.get("/menu")
async def list_menu():
    return [
        {"id": 1, "name": "Jollof rice", "price_naira": 1500},
        {"id": 2, "name": "Beans and plantain", "price_naira": 1200},
    ]
```

That is the whole server: an `app` object, and two decorated functions. Run it:

```bash
uv run uvicorn app.main:app --reload
```

`--reload` restarts the server when you save a file; it's for development only. When it prints `Uvicorn running on http://127.0.0.1:8000`, open another terminal:

```bash
curl http://127.0.0.1:8000/
# {"message":"Mama Put is open!"}

curl http://127.0.0.1:8000/menu
# [{"id":1,"name":"Jollof rice","price_naira":1500},{"id":2,"name":"Beans and plantain","price_naira":1200}]

curl -i http://127.0.0.1:8000/suya
# HTTP/1.1 404 Not Found
# ...
# {"detail":"Not Found"}
```

Before you run that last one, predict: what will FastAPI send back for a path you never wrote? Then run it. The `-i` flag shows the status line and headers too.

Okay!!!!! The pot is on the fire.

## Seeing one request's trip
<!-- bite: 8d7fdeb0-623c-479a-9036-c267ba1965d2 -->

Here's that trip as one picture, before we read the code line by line:

![One request, GET /menu: curl reaches uvicorn, Starlette matches it to the menu handler, FastAPI turns the returned list into JSON; an unknown path is 404 and a known path with the wrong method is 405](../../../images/fa-request-path.svg)

1. **curl sends a request** to port 8000: method GET, path `/menu`.
2. **uvicorn's event loop receives it** and hands the request, as an ASGI scope, to your app.
3. **Starlette walks the routes in the order you wrote them.** `GET /` doesn't match. `GET /menu` does.
4. **FastAPI runs your handler** and takes its return value: a list of dictionaries here.
5. **FastAPI serialises it to JSON** — status 200, header `content-type: application/json` — and the response goes back out through uvicorn to curl.

Try what you didn't write, to see the two free answers:

```bash
curl -i -X POST http://127.0.0.1:8000/
# HTTP/1.1 405 Method Not Allowed
# {"detail":"Method Not Allowed"}
```

You get **405** for a path that exists with the wrong method, and **404** `{"detail":"Not Found"}` for a path that doesn't exist. Both for free, both Starlette's.

## Step 4: what just happened, line by line
<!-- bite: 847e9827-2536-4aa1-ac73-47a1b7facb96 -->

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def open_shop():
    return {"message": "Mama Put is open!"}
```

1. **`app = FastAPI()`** builds the app object: a Starlette application with FastAPI's routing and validation behaviour. uvicorn loads this object (that's the `app.main:app` in the run command: the `app` package, its `main` module, the `app` variable inside it).
2. **`@app.get("/")`** is a decorator: it registers the function below it as the handler for `GET /` and hands the function back unchanged. Writing the handler first and decorating it, or decorating first and writing the handler, is the same registration.
3. **`async def open_shop()`** is the handler. It takes nothing, because this route needs nothing from the request. `async` matters when the function waits on something slow; that is "The bug everybody ships", below.
4. **`return {"message": ...}`** is the whole response. FastAPI serialises the dictionary to JSON and sets the status to 200 and the JSON content type for you. There is no response object to fill in, and no "send" step to forget: returning *is* sending, exactly once, by construction.

## Sending things back
<!-- bite: a7bb4ea3-8b4c-455d-a9f0-9b644c728c2f -->

A handler can return a dictionary, a list, a Pydantic model (next sections), or a ready-made response when you need a status or a header:

```python
from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse

app = FastAPI()

@app.get("/menu", status_code=200)
async def list_menu():
    return [{"id": 1, "name": "Jollof rice", "price_naira": 1500}]

@app.post("/menu", status_code=201)
async def add_dish(response: Response):
    response.headers["Location"] = "/menu/3"
    return JSONResponse(status_code=201, content={"id": 3, "name": "Ofada rice", "price_naira": 2000})
```

Two habits to keep: the **status** belongs in the decorator (`status_code=201` for "created") or in a `JSONResponse`, and a `Response` parameter is how a handler sets a header on the way out. [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Routing]] uses both for real.

And the rule you must never break, from every framework subject: **every request gets exactly one response.** In FastAPI the return value is that response, so the way to break it is to return nothing useful (a handler that falls off the end returns `null` with 200) or to raise and also try to return. [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] gives every answer one shape; Routing keeps the statuses honest first.

## The concepts, translated
<!-- bite: b84155a4-631a-454d-87e0-a331f947e6d6 -->

| Course concept | FastAPI |
|---|---|
| **Controller** | a path operation function (`@app.get`) |
| **Router** | `APIRouter`, included with a prefix |
| **DI** | `Depends()` |
| **Validation** | Pydantic models |
| **Middleware** | `@app.middleware("http")`, or ASGI middleware |
| **Errors → status** | `HTTPException`, `@app.exception_handler` |
| **Service / repository** | **your own** — the framework has no opinion |

That last row matters: FastAPI gives you a router, validation and DI, and **nothing about how to structure an application**. Layering is yours to impose → [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]]. [[backend/frameworks/fastapi/02-the-core-backend/005-structuring-a-fastapi-app|Structuring a FastAPI App]] does it the FastAPI way.

## `Depends()`
<!-- bite: 6547cdf5-4779-40c7-bdc6-bb23cdac0a98 -->

Dependency injection with no container and no registration — a dependency is any callable:

```python
from fastapi import Depends, HTTPException

async def get_db():
    async with SessionLocal() as session:
        yield session                 # teardown after the response

async def current_user(token: str = Depends(oauth2_scheme),
                       db=Depends(get_db)) -> User:
    user = await db.get_user_by_token(token)
    if not user:
        raise HTTPException(401, "invalid credentials")
    return user

@app.get("/me")
async def me(user: User = Depends(current_user)):
    return user
```

Dependencies nest, and results are **cached per request** — ten dependencies each needing `get_db` share one session. `yield` makes them context managers, so cleanup is guaranteed → [[languages/06-python/07-decorators-and-context-managers|Decorators and Context Managers]].

**It's the framework's best idea.** Auth, database sessions, pagination, feature flags and tenant resolution all become composable, individually testable functions — and `app.dependency_overrides[get_db] = fake_db` replaces any of them in tests without patching. In this subject the dependencies you meet first are small and per-request (loading a dish, checking a staff key) in [[backend/frameworks/fastapi/02-the-core-backend/004-middleware|Middleware]]; the long-lived services are built once in [[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]], where the two halves meet.

## The bug everybody ships
<!-- bite: 02e2880c-41f2-4aa3-9188-f392ad5d3233 -->

```python
@app.get("/users")
async def list_users():
    return requests.get(URL).json()      # ✗ BLOCKING inside async
```

FastAPI runs on ASGI with a single-threaded event loop. **A blocking call inside `async def` freezes every concurrent request in the process** — not just this one. Under load the symptom is throughput collapsing to serial, with no error.

**The rule, and it is genuinely the most important thing on this page:**

- **`async def`** — only if everything inside is awaited (`httpx`, `asyncpg`, async SQLAlchemy)
- **`def`** — if anything blocks. **FastAPI runs plain `def` handlers in a threadpool automatically**, which is correct and safe

**A synchronous `def` handler is not a compromise — it's the right answer when your libraries are synchronous.** The mistake is writing `async def` because it looks modern and then calling `requests` inside it.

If you must block inside `async`:

```python
await asyncio.to_thread(blocking_call, arg)
```

→ [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]] and [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models]].

## Pydantic
<!-- bite: 59c325a4-2dd6-4e93-92cd-92855bfcbd36 -->

The validation library FastAPI is built on, and useful independently. **v2's core is written in Rust** and is roughly 5–20× faster than v1 — a real consideration when validating large payloads.

```python
from pydantic import BaseModel, Field, field_validator

class Order(BaseModel):
    quantity: int = Field(gt=0, le=100)
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalise(cls, v: str) -> str:
        return v.lower().strip()
```

**Pydantic parses rather than merely validating** — it coerces `"5"` to `5` where sensible and gives you a typed object afterwards, so downstream code doesn't re-check. This is the *parse, don't validate* idea, and it's why the annotation gap in [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]] (hints are unenforced at runtime) closes exactly at the API boundary: inside your handlers, a typed parameter really is that type. [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Routing]] declares its first body model; [[backend/frameworks/fastapi/02-the-core-backend/007-validation-1|Input Validation 1]] does the rest properly.

`pydantic-settings` does the same for environment variables, which is the cleanest config story in Python → [[devops/06-secret-management/index|Secrets]].

## Running it
<!-- bite: f572dc27-d81a-4b7e-af0b-8cfe8292ad89 -->

```bash
uv run uvicorn app.main:app --reload                          # dev
uv run uvicorn app.main:app --workers 4                       # more processes, one event loop each
```

**uvicorn** is the ASGI server; **Gunicorn** supervises N worker processes in production, each running uvicorn. Workers give you multiple event loops and sidestep the GIL for CPU work → one per core is the usual starting point. `--reload` is dev-only. Production configuration is [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]]'s job, later.

## What it does badly, honestly
<!-- bite: c8f5d9ce-3ce7-44f4-865f-f5b74a74576c -->

**No ORM, no admin, no auth, no migrations.** You assemble SQLAlchemy + Alembic + a security library yourself. That's freedom if you want it and weeks of work if you wanted Django. (In this subject the ORM is an optional detour after the raw-SQL track, never before it.)

**Async correctness is on you.** Nothing warns you about the blocking bug above.

**The DI system is request-scoped only** — no singletons or app-scoped lifecycle beyond `lifespan`, so wiring long-lived resources is manual.

**Background tasks are in-process.** `BackgroundTasks` dies with the worker; anything that must survive needs Celery, Dramatiq or a queue → [[architecture/02-building-blocks/index|Building Blocks]].

## The Python in this lesson
<!-- bite: 0b381fb2-f870-4051-9ba6-c44069c8e217 -->

1. **`from fastapi import FastAPI`**: This brings the name `FastAPI` from the package into this file. `from ... import ...` is Python's way of picking named things out of a module.
2. **`app = FastAPI()`**: This calls the class to make an object. A **class** is a template for objects; calling it builds one. `app` is that object, and uvicorn imports it by name.
3. **`@app.get("/")`**: This is a **decorator**. The line above a function runs first: `app.get("/")` takes the path, returns a registerer, and the registerer takes your function, records it as the handler for `GET /`, and hands it back unchanged.
4. **`async def open_shop()`**: This defines an **async function**, a function that can pause (`await` something slow) and let the event loop run other requests meanwhile. A plain `def` handler runs in a thread pool instead; see "The bug everybody ships".
5. **`return {"message": "Mama Put is open!"}`**: This is a **dictionary**, a bundle of named values, like an object in other languages. FastAPI turns it into JSON for you; you never write the JSON text by hand.
6. **`[{"id": 1, ...}, {"id": 2, ...}]`**: This is a **list** of dictionaries. Lists are Python's ordered collections, and the menu handler returns one whole.

## Common mistakes
<!-- bite: 44dad183-6c42-4f71-a8a1-d07135d285c1 -->

1. **Blocking inside `async def`.** A `requests.get(...)` or `time.sleep(...)` inside an async handler freezes the one event loop for everybody. Use `def`, an async library, or `await asyncio.to_thread(...)`.
2. **Running the app with `python app/main.py`.** Nothing listens: the file only builds the `app` object. uvicorn is the server: `uv run uvicorn app.main:app`.
3. **Skipping `uv add`.** Importing FastAPI in a file the project never added fails with `ModuleNotFoundError`. uv projects only see packages listed in `pyproject.toml`; `uv add fastapi uvicorn` is step 1 for a reason.
4. **Expecting numbers back from the wrong place.** This lesson returns plain dictionaries, so the JSON keys are whatever you typed. Routing switches to Pydantic models, where the keys are the field names you declared.
5. **Hand-writing JSON text.** Returning a string built by hand loses the content type, the escaping and the status handling FastAPI does for a returned value. Return the value; let the framework serialise it.
6. **Leaving `--reload` on in production.** It watches files and restarts on change; production runs plain uvicorn (later, under Gunicorn), never the reloader.

## Check your understanding
<!-- bite: d1b8065c-b479-4e15-81a6-10404db80c9e -->

Try each one before you open the answer.

1. <!-- q: mcq id="df67e2e1" -->
   What does each of FastAPI, Starlette and uvicorn do for your server?

   - [x] FastAPI adds routing, validation and `Depends()`; Starlette does the ASGI request work and middleware underneath; uvicorn is the server program that listens and runs the app on the event loop
   - [ ] FastAPI is the server program; Starlette writes the handlers; uvicorn validates the input
   - [ ] All three are names for the same library, so any one of them alone runs an app
   - [ ] uvicorn builds the OpenAPI document; FastAPI only accepts the connections

   <details><summary>Answer</summary>

   uvicorn listens and runs the app on the asyncio event loop. Starlette handles each request as an ASGI scope and runs the middleware stack. FastAPI sits on Starlette and adds routing from your decorated functions, validation from your type hints, `Depends()`, and the OpenAPI document. Your handlers are the top layer.

   </details>

2. <!-- q: mcq id="752779bd" -->
   A handler is `async def list_users(): return requests.get(URL).json()`. Why is this the bug everybody ships?

   - [x] `requests` blocks, so it freezes the single event loop and every concurrent request in the process waits behind it
   - [ ] `requests` is not allowed in FastAPI at all, and the import fails
   - [ ] The handler should be `def`, because FastAPI cannot run `async def` handlers
   - [ ] It only slows this one request down, which is a fair trade for simple code

   <details><summary>Answer</summary>

   An `async def` handler runs on the one event loop. A blocking call inside it never yields, so no other request in the process runs while it waits. Plain `def` handlers run in a thread pool instead, which is the correct answer when your libraries are synchronous.

   </details>

3. <!-- q: open id="ebffa0c6" -->
   In Installing and Setting Up FastAPI, `dish: str = 42` still ran. Why does a typed handler parameter not have the same problem?

   <details><summary>Answer</summary>

   Because FastAPI reads the annotation at the boundary and enforces it: it parses and validates the incoming value against the hint before your handler runs, and answers 422 when it does not fit. Inside the handler, the typed parameter really is that type. The hint stops being advice exactly where requests enter.

   </details>

4. <!-- q: mcq id="89d06949" -->
   An app has only `GET /` and `GET /menu`. A request for `POST /menu` arrives. What does the client get?

   - [x] 405 Method Not Allowed, with `{"detail":"Method Not Allowed"}`
   - [ ] 200 with the menu
   - [ ] 404 Not Found, because there is no POST route
   - [ ] Nothing; the request hangs until the handler returns

   <details><summary>Answer</summary>

   The path exists but not for POST, so Starlette answers 405. A path that matches nothing at all (`GET /suya`) gets 404 `{"detail":"Not Found"}` instead. Both come from Starlette, free.

   </details>

5. <!-- q: exact id="0d078432" answer="2" -->
   An app adds `GET /`, then `GET /menu`, then `GET /hours`. A request for `GET /menu` arrives. Counting from 1, which route runs?

   <details><summary>Answer</summary>

   Route 2. Starlette walks the routes in the order they were added and runs the first that matches; `GET /` doesn't match `/menu`, the second does.

   </details>

6. <!-- q: gap id="d62cdd7a" answers="uvicorn" -->
   `uv run ___ app.main:app` starts the server program that listens on the port and runs the app object.

   <details><summary>Answer</summary>

   `uv run uvicorn app.main:app`. The file only builds the `app` object; uvicorn is what accepts connections and runs it.

   </details>

## Practice
<!-- bite: c1c91284-4ea4-4a1b-bbaa-241817e943db -->

Add two routes to Mama Put API:

1. `GET /hours` returns `{ "opens": "07:00", "closes": "21:00" }`.
2. `GET /health` returns `{ "status": "ok" }`. Real servers have a route like this so other programs can check the app is alive. We'll make it proper in the production lesson.

**Done when** `curl` against both shows JSON with status 200, and `curl -i http://127.0.0.1:8000/hourz` still shows a 404 with `{"detail":"Not Found"}`.

## Your project so far
<!-- bite: fa5f4deb-bdad-40b8-8ce9-94d8698cf0a7 -->

```text
mama-put/
├── pyproject.toml        ← name mama-put, dependencies fastapi and uvicorn
├── uv.lock               ← exact versions of every package; commit it
├── .venv/                ← the project's environment, made by uv (never commit)
└── app/
    ├── __init__.py       ← marks the folder as the app package
    └── main.py           ← the whole server: the app object and its routes
```

## Before moving on
<!-- bite: 93407a1b-b9e0-4d04-97c2-945e6931b2a7 -->

You have a FastAPI server: an `app` object, handlers as decorated functions returning values, and a uvicorn server running them on a stack of four layers. You also know the blocking-call trap, and that plain `def` is a fix, not a compromise.

Right now our menu is two dictionaries written straight into a handler, and a client can only read it. A real menu needs one dish by its ID, new dishes, changes and removals — and FastAPI reads each of those from a different place in the request.

**Next:** [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Routing]]. Real routes for the menu — list, get one, add, change, remove — with the path, the query and the body each landing in a typed parameter.

## Related
<!-- bite: 772e2cf4-e72e-43b2-88d2-e98c3b68a360 -->

- [[backend/frameworks/fastapi/01-getting-set-up/001-installing-and-setting-up-fastapi|Previous: Installing and Setting Up FastAPI]]
- [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Next: Routing]]
- [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|The same lesson in Express]] — the same first server, in the framework FastAPI's shape is compared against
- [[backend/frameworks/django/02-the-core-backend/002-django|Django]] — the opposite trade in Python
- [[backend/frameworks/index|Choosing a Python Framework]] — the comparison
- [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]] — why the blocking rule exists
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — what you're building

## About this lesson
<!-- bite: 6d86b809-1b6d-40ca-bd75-b8d2912b0980 -->

- **Not run yet:** brought to the standard on 2026-12-13 (question line, "What a first FastAPI server is" bite, pictures, tagged quiz, named lesson links; the overview sections kept and trimmed) without running the code again. The `uv add` and uvicorn commands here are on the live-check list for this batch.
- **Level:** Beginner → Intermediate. Lesson 02 of the [[backend/frameworks/fastapi/index|FastAPI]] subject. Covers adding FastAPI and uvicorn with uv, the FastAPI/Starlette/uvicorn layers, returning values and statuses from handlers, the concepts table, `Depends()`, the blocking-call bug, Pydantic, running with uvicorn, and what FastAPI leaves out. The setup moved to Installing and Setting Up FastAPI on 2026-12-13, so step 1 here is now adding the packages.
- **Written:** 2026-12-13, from the overview note that sat in this slot. *Source: [reference] — from the FastAPI, Pydantic and Starlette documentation.*
