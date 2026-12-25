---
id: 84ffd977-f147-41db-8f66-2f8063efa7e5
---

# Your First Flask Server

**Flask is the minimalist end of Python web frameworks: it gives you routing, request and response objects, templating (Jinja2) and a development server — and no ORM, no validation, no auth, no admin and no project structure.**

## Before you start
<!-- bite: 6ede9c70-3f78-4e90-826e-cc64b2b1f7c5 -->

You should be able to:

1. Have the `mama-put` project from [[backend/frameworks/flask/01-getting-set-up/001-installing-and-setting-up-flask|Installing and Setting Up Flask]], with `uv run` working inside it.
2. Read a Python function and a decorator, and say what returning a dictionary gives you. If decorators are new, [[languages/06-python/07-decorators-and-context-managers|Decorators and Context Managers]] first; the first half is enough for now.
3. Explain what a request and a response are, in a sentence. If you can't yet, read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]] first.

After this lesson you will be able to:

1. Add Flask to the project, and start a server with Flask's own command line.
2. Name the layers under every Flask app (your views, Flask, Werkzeug, a WSGI server) and what each one does.
3. Send back JSON and a status code from a view, and say what 404 and 405 look like before you customise them.
4. Explain why `request` looks like a shared global but is not, and why the application factory is Flask's answer to testable structure.

## What a first Flask server is
<!-- bite: af32f14e-0d22-4021-870f-c0bed9088f08 -->

In Installing and Setting Up Flask we installed uv and made an empty project. So what does it take to make that project answer a request, and what does Flask actually do when one arrives? Those are your decisions, usually made by adding extension packages. That's the trade — total control, and several things to maintain that a bigger framework would have declared for you.

A first Flask server is the smallest version of that: a `create_app()` function that builds an `app` object with two routes, started by Flask's command line (in development) or gunicorn (in production). In this lesson we write it, run it, follow one request through the layers under it, meet Blueprints and the request context, and see exactly what Flask leaves out.

## The app we will build in this subject
<!-- bite: c092920a-5214-44d9-a6e0-a229be99d6ee -->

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

It's the same app the [[backend/frameworks/net-http/index|net/http]], [[backend/frameworks/axum/index|Axum]], [[backend/frameworks/express/index|Express]] and [[backend/frameworks/fastapi/index|FastAPI]] subjects build, so you can put any lesson next to its twin and see what Python — and this framework — changes. Today we just get the pot on the fire: a server that starts and answers its first request.

## Think of it like this
<!-- bite: 84557c55-31c6-4d14-9358-9facc5e1a25a -->

Think of Mama Put's stand. A customer walks up and says "one plate of jollof". Mama listens, picks the right pot, dishes the food and hands it over.

A Flask server is Mama for the internet. A request comes in ("give me the menu"). Flask looks at what was asked for, picks the function you wrote for that request, and hands back whatever the function returns, as JSON.

**Where the picture stops working.** Mama serves one customer at a time; a Flask server serves many at once, but not by switching mid-request the way an event loop does. Flask is WSGI: one request occupies one worker thread or process from start to finish, so a slow database call ties that worker up for its whole duration. Concurrency comes from having more workers, not from pausing one request to serve another — see "WSGI, and what that means" below. For a lifetime you will mostly write here, in your views.

## Terms used in this lesson
<!-- bite: a2af369c-1ec4-4e2c-8086-a0d2c9b966fd -->

1. **Flask**: This is the framework you write your routes in. It is the small layer on top of Werkzeug that gives you the `app` object, decorators like `@app.get`, `jsonify`, error handlers and the application factory pattern.
2. **Werkzeug**: This is the library underneath Flask. It holds the URL map that decides which view answers a path, the request and response objects, and the development server behind `flask run`. When people say "Flask routing", Werkzeug is doing the matching.
3. **WSGI**: This stands for **web server gateway interface**, Python's standard interface between web servers and apps: requests come in as an environment dictionary, apps answer with a status, headers and a body. Flask apps are WSGI apps; gunicorn is a WSGI server.
4. **View function**: This is also called a **view**. It is a Python function decorated with something like `@app.get("/menu")`: "when a request like this arrives, run this function."
5. **`jsonify`**: This is Flask's helper that turns a dictionary or list into a JSON response, with the right content type. Since Flask 2.2 a view can also just return the dictionary and Flask jsonifies it for you.
6. **Blueprint**: This is Flask's way to group related views into a reusable mini-app — usually one feature, like the menu — which you register on the app with a URL prefix. "Blueprints", below, is the full bite.

## Step 1: add Flask
<!-- bite: c613e838-30cd-4702-98e4-8ca264272034 -->

In Installing and Setting Up Flask we made the empty `mama-put` project. Now add the one package this server needs:

```bash
uv add flask
```

`uv add flask` adds Flask to `pyproject.toml`'s `dependencies`, at the newest version, and downloads everything Flask itself needs (including Werkzeug, below). Flask ships its own development server and command line, so unlike the FastAPI subject there is no separate server package to add: `flask run` is part of Flask.

`uv` also updated `uv.lock`, with the exact version of every package and every package *they* use. Commit it: it's what makes your build the same on every machine.

## Step 2: four layers, one server
<!-- bite: cc25699d-95e6-49de-a9f5-e86067b06b77 -->

Before the code, the picture, because Flask is also a stack, each layer made for one job:

![The stack under every Flask app, top to bottom: your views, then Flask (routing, the request context, jsonify, error handlers), Werkzeug (the URL map and the request and response objects), and a WSGI server such as the flask run development server or gunicorn, one request per worker thread or process at a time](../../../images/fl-four-layers.svg)

1. **Your views** are your functions: the menu, orders and payments logic. This is where you will spend the subject.
2. **Flask** gives you the `app` object, routing from your decorated functions to views, `jsonify`, error handlers, and the request/app contexts that make `request`, `g` and `current_app` work. Your return value becomes the response.
3. **Werkzeug** does the URL matching underneath: it holds the map from URL rules to views, and the request and response objects Flask passes around.
4. **The WSGI server** accepts connections and runs your app. In development that's the server inside `flask run` (Werkzeug's, and it warns you on startup that it is not for production). In production it's usually gunicorn, with several worker threads or processes, one request each at a time.

## Step 3: your first server
<!-- bite: 538d7823-5116-4e9c-9d1f-f55557cf4bff -->

Create the app package and its entry file. Make a folder `app/` with an empty file `app/__init__.py` (it marks the folder as a package Flask's command line can import), and replace the starter `main.py` from Installing and Setting Up Flask with `app/main.py`:

```python
from flask import Flask


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def open_shop():
        return {"message": "Mama Put is open!"}

    @app.get("/menu")
    def list_menu():
        return [
            {"id": 1, "name": "Jollof rice", "price_naira": 1500},
            {"id": 2, "name": "Beans and plantain", "price_naira": 1200},
        ]

    return app


app = create_app()
```

That is the whole server: a factory function that builds an `app` object, two decorated functions, and one module-level `app` made by calling the factory. Run it with Flask's command line:

```bash
uv run flask --app app.main run
```

`--app app.main` tells the command which module to load; it finds the `app` object (or a `create_app()` factory) inside it. `uv run python -m flask --app app.main run` is the same program spelled the other way. When it prints `Running on http://127.0.0.1:5000` — plus a warning that this development server must not be used in production, which is true and worth reading once — open another terminal:

```bash
curl http://127.0.0.1:5000/
# {"message":"Mama Put is open!"}

curl http://127.0.0.1:5000/menu
# [{"id":1,"name":"Jollof rice","price_naira":1500},{"id":2,"name":"Beans and plantain","price_naira":1200}]

curl -i http://127.0.0.1:5000/suya
# HTTP/1.1 404 NOT FOUND
# ...
# (an HTML error page, not JSON — Flask's default)
```

Before you run that last one, predict: what will Flask send back for a path you never wrote? Then run it. The `-i` flag shows the status line and headers too.

Notice what running the file directly would do: `uv run python app/main.py` builds the `app` object and then exits, listening on nothing. Starting is the command line's job (or gunicorn's, later) — see "Blueprints" for why building the app in a factory, rather than at import time, is what makes that split clean.

Okay!!!!! The pot is on the fire.

## Seeing one request's trip
<!-- bite: 1789151c-69fa-4aa4-80f3-ab99dda23bc5 -->

Here's that trip as one picture, before we read the code line by line:

![One request, GET /menu: curl reaches a WSGI server worker, Werkzeug matches it to the menu view in the URL map, Flask turns the returned list into JSON; an unknown path is 404 and a known path with the wrong method is 405](../../../images/fl-request-path.svg)

1. **curl sends a request** to port 5000: method GET, path `/menu`.
2. **A worker thread or process in the WSGI server receives it** and hands it to your app as a WSGI request.
3. **Werkzeug walks the URL map** looking for a rule that matches the path and method. `GET /` doesn't match. `GET /menu` does.
4. **Flask runs your view** and takes its return value: a list of dictionaries here.
5. **Flask serialises it to JSON** — status 200, header `content-type: application/json` — and the response goes back out through the server to curl.

Try what you didn't write, to see the two free answers:

```bash
curl -i -X POST http://127.0.0.1:5000/
# HTTP/1.1 405 METHOD NOT ALLOWED
# Allow: OPTIONS, HEAD, GET
```

You get **405** for a path that exists with the wrong method, with an `Allow` header naming the methods it does accept, and **404** for a path that doesn't exist — an HTML page by default, because nobody has customised it yet. Both answers come from Werkzeug's URL map, free. [[backend/frameworks/flask/02-the-core-backend/004-middleware|Middleware]] gives the 404 your own shape.

## Step 4: what just happened, line by line
<!-- bite: 11efca93-0c12-4163-87f1-0ee7c1990b26 -->

```python
from flask import Flask


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def open_shop():
        return {"message": "Mama Put is open!"}
```

1. **`app = Flask(__name__)`** builds the app object: Flask's application, holding the URL map, config and contexts. `__name__` here is the module's name, `app.main`, which Flask uses to find templates and static files sitting beside the code.
2. **`@app.get("/")`** is a decorator: it registers the function below it as the view for `GET /` and hands the function back unchanged.
3. **`def open_shop()`** is the view. It takes nothing, because this route needs nothing from the request. Flask is synchronous: a plain `def` is the normal shape, and it runs in the worker thread that took the request.
4. **`return {"message": ...}`** is the whole response. Flask jsonifies the dictionary and sets the status to 200 and the JSON content type for you. There is no response object to fill in, and no "send" step to forget: returning *is* sending, exactly once, by construction.

## Sending things back
<!-- bite: 98ec974d-451b-4555-9479-ff195a031bf5 -->

A view can return a dictionary or list (Flask jsonifies it), a `jsonify(...)` response, or a tuple of response, status and headers when you need a status or a header:

```python
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/menu")
def list_menu():
    return [{"id": 1, "name": "Jollof rice", "price_naira": 1500}]


@app.post("/menu")
def add_dish():
    dish = {"id": 3, "name": "Ofada rice", "price_naira": 2000}
    return jsonify(dish), 201, {"Location": "/menu/3"}
```

Two habits to keep: the **status** belongs in what you return — a bare value means 200, a tuple's second item is the status you chose — and the tuple's third item is a headers dictionary, which is how a view sets `Location` on a 201. [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing]] uses both for real.

And the rule you must never break, from every framework subject: **every request gets exactly one response.** In Flask the return value is that response, so the way to break it is to fall off the end of the view and return `None` — Flask refuses with an error instead of answering, which is at least loud. [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] gives every answer one shape; Routing keeps the statuses honest first.

## The concepts, translated
<!-- bite: 82ec34fb-3bd1-4778-a0f8-55c39b5566c5 -->

| Course concept | Flask |
|---|---|
| **Controller** | a view function with `@app.route` (or `@app.get`, `@app.post`, …) |
| **Router** | `Blueprint`, registered with a prefix |
| **Middleware** | `@app.before_request` / `@app.after_request`, or WSGI middleware around the app |
| **DI** | **none built in** — `g`, `current_app.extensions`, blueprint factories, or your own wiring |
| **Validation** | your choice (marshmallow, pydantic, manual) |
| **Errors → status** | `abort(...)`, `@app.errorhandler` |

Note what's manual compared to [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]]: parsing, validation, the error shape, the status code, serialisation (beyond the dict shortcut), and the API documentation, which doesn't exist. **That's the trade** — total control, and five things to maintain that a declaration would have given you. That last row of the table matters too: Flask gives you a router and contexts, and **nothing about how to structure an application**. Layering is yours to impose → [[backend/04-structuring-a-backend/01-layers-1/index|Layers: Controllers, Services, Repositories]]. [[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|Structuring a Flask App]] does it the Flask way.

Here is what that manual style looks like before the subject builds it properly — a view reading JSON and answering in its own words:

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.post("/users")
def create_user():
    data = request.get_json()
    if not data.get("email"):
        return jsonify(error="email required"), 400
    user = service.create(data)
    return jsonify(user.to_dict()), 201
```

## Blueprints
<!-- bite: 73f0be86-bc4f-4467-816d-78c7ac5bcfc9 -->

The only structural feature, and the thing that keeps a Flask app from becoming one file:

```python
orders = Blueprint("orders", __name__, url_prefix="/orders")

@orders.get("/<int:order_id>")
def get_order(order_id): ...

app.register_blueprint(orders)
```

Group by feature, register on the app. The **application factory** is the companion pattern, and it's what makes the app testable:

```python
def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(config or "config.Default")
    db.init_app(app)
    app.register_blueprint(orders)
    return app
```

**Use the factory from the start.** A module-level `app = Flask(__name__)` is created at import, so tests can't configure it differently and you end up monkey-patching. This is the most common structural mistake in Flask codebases. (Our `app = create_app()` line at the bottom of `app/main.py` is not a violation of that rule: the *building* happens inside the factory, so a test can call `create_app()` again and get a separate, differently configured app. The module-level name is only the object the command line and gunicorn load.)

## Context locals — the magic, explained
<!-- bite: 7aa2eb73-7aca-4bea-b365-bad7959ebc5e -->

Flask's most distinctive design, and the source of its most confusing errors:

```python
from flask import request, g, current_app

@app.get("/whoami")
def whoami():
    return request.headers["User-Agent"]     # `request` is a global. Is it?
```

`request` looks like a module-level global shared across every concurrent request — which would be a catastrophic bug. It isn't. It's a **proxy** that resolves, on each access, to the request bound to *the current context* (thread or greenlet).

**So it's a global that isn't shared**, which is elegant and is also why you get:

```text
RuntimeError: Working outside of request context
```

whenever you touch `request`, `g` or `current_app` from a background thread, a CLI command, a Celery task, or at import time. The fix is to push a context explicitly (`with app.app_context():`) or, better, **pass what you need as an argument** rather than reaching for the ambient global.

`g` is per-request scratch space; `current_app` is the app; `session` is the signed cookie.

## The extension ecosystem
<!-- bite: 5f709790-3e79-41bb-808a-b2e14627ec27 -->

Flask's answer to batteries: install what you need.

| Need | Extension |
|---|---|
| ORM | Flask-SQLAlchemy |
| Migrations | Flask-Migrate (Alembic) |
| Auth sessions | Flask-Login |
| Validation | marshmallow / pydantic |
| API + OpenAPI | Flask-Smorest, or **switch to FastAPI** |
| Admin | Flask-Admin |
| CORS | Flask-CORS |

**Assembling these is real work**, and quality varies with maintenance. The upside is that every piece is replaceable; the downside is that no two Flask codebases look alike, so experience transfers less than it does in Django.

## WSGI, and what that means
<!-- bite: 2010a62c-bfcc-4a5d-b813-8ba6cd2d6067 -->

Flask is **WSGI**: synchronous, one request per worker thread or process at a time.

```bash
gunicorn -w 4 "app.main:create_app()"            # 4 worker processes (our module is app.main)
gunicorn -w 4 -k gevent "app.main:create_app()"  # greenlets, for I/O-heavy loads
```

**Concurrency comes from processes and threads, not an event loop.** Perfectly adequate for most applications — but a long external API call occupies a worker for its duration, so `workers × threads` is your hard ceiling on concurrent requests.

Flask 2.0 added `async def` views, but they run on an event loop *per request* inside a worker, so it doesn't give you asyncio's scaling. **If concurrency is the requirement, that's a reason to choose FastAPI**, not a thing to retrofit → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime models]].

## When Flask is still right
<!-- bite: 0c8116a0-19bb-4354-a6f7-24af2864f5e5 -->

Its reputation has suffered as FastAPI took the API use case, but there are cases where it remains the better pick:

- **Server-rendered HTML with Jinja templates.** FastAPI can, but this is Flask's home ground
- **Small services and internal tools** where a dependency list of one is a feature
- **Odd shapes** — webhook receivers, proxies, glue — where a framework's opinions would be in the way
- **An existing Flask codebase.** Rewriting a working service to chase a framework is rarely the highest-value work available

**For a new JSON API with no legacy, FastAPI is the better default**, and this vault would say so plainly.

## The Python in this lesson
<!-- bite: c39f0fa9-d023-4995-9536-c3b5441753c2 -->

1. **`from flask import Flask`**: This brings the name `Flask` from the package into this file. `from ... import ...` is Python's way of picking named things out of a module.
2. **`def create_app(): ... return app`**: This defines a **factory function**: calling it builds and returns a new app object each time. That is the whole application-factory pattern — building is a function call, so tests can build a second app without touching the first.
3. **`@app.get("/")`**: This is a **decorator**. The line above a function runs first: `app.get("/")` takes the path, returns a registerer, and the registerer takes your function, records it as the view for `GET /`, and hands it back unchanged.
4. **`return {"message": "Mama Put is open!"}`**: This is a **dictionary**, a bundle of named values, like an object in other languages. Flask turns it into JSON for you; you never write the JSON text by hand.
5. **`return jsonify(dish), 201, {"Location": "/menu/3"}`**: A **tuple** of three values: the response, the status code, and a headers dictionary. Flask unpacks it into the answer it sends.
6. **`app = create_app()`**: This calls the factory once, at import time, so the command line, gunicorn and tests all have an app object to load. The factory being callable is what lets a test build a different one.

## Common mistakes
<!-- bite: 02b390d2-33e8-41fe-8b9e-1947cfc911eb -->

1. **Running the file with `python app/main.py`.** Nothing listens: the file only builds the `app` object. Flask's command line (or gunicorn) is the server: `uv run flask --app app.main run`.
2. **Skipping `uv add`.** Importing Flask in a file the project never added fails with `ModuleNotFoundError`. uv projects only see packages listed in `pyproject.toml`; `uv add flask` is step 1 for a reason.
3. **Forgetting `--app`.** `flask run` looks for the app in `app.py` or `wsgi.py` in the folder you run it from. Our app lives in `app/main.py`, so the command names it: `uv run flask --app app.main run`.
4. **Leaving the development server in charge of production.** `flask run` prints a warning for a reason: it is a development server. Production runs gunicorn (see "WSGI, and what that means"), and this subject gets there in Production Config and Docker 1.
5. **Touching `request` outside a request.** At import time, in a background thread, in a CLI command: the proxy has nothing to resolve to and raises `RuntimeError: Working outside of request context`. Pass the value in, or push a context explicitly.
6. **Hand-writing JSON text.** Returning a string built by hand loses the content type, the escaping and the status handling Flask does for a returned value. Return the value, or `jsonify` it.

## Check your understanding
<!-- bite: 9cf2a547-507c-4e45-9cfb-4b904b9ad2e0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9d353534" -->
   What does each of your views, Flask, Werkzeug and the WSGI server do for your running app?

   - [x] Your views hold the logic; Flask adds the app object, routing decorators, contexts and `jsonify`; Werkzeug holds the URL map and request/response objects underneath; the WSGI server accepts connections and runs the app, one request per worker thread or process
   - [ ] Flask is the server program; Werkzeug writes the views; the WSGI server validates the input
   - [ ] All four are names for the same library, so any one of them alone runs an app
   - [ ] Werkzeug builds the JSON; Flask only accepts the connections

   <details><summary>Answer</summary>

   The WSGI server (`flask run` in development, gunicorn in production) listens and runs the app with worker threads or processes. Werkzeug does the URL matching and provides the request/response objects. Flask sits on Werkzeug and adds the app object, routing from your decorated functions, contexts and `jsonify`. Your views are the top layer.

   </details>

2. <!-- q: mcq id="7a912250" -->
   An app has only `GET /` and `GET /menu`. A request for `POST /menu` arrives. What does the client get?

   - [x] 405 Method Not Allowed, with an `Allow` header naming the methods that path does accept
   - [ ] 200 with the menu
   - [ ] 404 Not Found, because there is no POST route
   - [ ] Nothing; the request hangs until the view returns

   <details><summary>Answer</summary>

   The path exists but not for POST, so Werkzeug answers 405 and lists the allowed methods in `Allow`. A path that matches nothing at all (`GET /suya`) gets Flask's default 404 instead. Both come from the URL map, free.

   </details>

3. <!-- q: open id="20aeac08" -->
   A background thread touches `request.headers` and crashes with `RuntimeError: Working outside of request context`. Why, when `request` looks like an ordinary module-level global?

   <details><summary>Answer</summary>

   `request` is a proxy, not a shared global. Each access resolves it against the current context — the request bound to this thread right now. A background thread has no request context pushed, so there is nothing for the proxy to resolve to. The fix is to pass the values the thread needs as arguments, or push a context explicitly (`with app.app_context():`).

   </details>

4. <!-- q: mcq id="cc52ae65" -->
   A view ends with `return {"message": "Mama Put is open!"}` and nothing else. What does the client receive?

   - [x] 200 with that dictionary as JSON and an `application/json` content type
   - [ ] 200 with the Python dictionary printed as text
   - [ ] An error, because every view must return `jsonify(...)`
   - [ ] Nothing, because a view must return a status code too

   <details><summary>Answer</summary>

   Returning a dictionary (or list) is enough: Flask jsonifies it, sets status 200 and the JSON content type. Add a tuple — `return jsonify(dish), 201` — when you need a different status or a header.

   </details>

5. <!-- q: gap id="d9d0f9f6" answers="flask" -->
   `uv run ___ --app app.main run` starts Flask's own development server with the app object this lesson built.

   <details><summary>Answer</summary>

   `uv run flask --app app.main run`. The file only builds the `app` object; the command line is what accepts connections and runs it. `uv run python -m flask --app app.main run` runs the same program.

   </details>

6. <!-- q: open id="92d68f90" -->
   Why does this lesson wrap the app in `create_app()` instead of writing `app = Flask(__name__)` at module level and decorating functions on it?

   <details><summary>Answer</summary>

   A module-level `app` is built once, at import, so a test cannot configure a second app differently — different settings, different routes — without monkey-patching the shared one. Inside a factory, building is a function call: production loads `app = create_app()`, and a test calls `create_app()` again and gets its own app. The views and routes are identical either way; only who decides when the app is built changes.

   </details>

## Practice
<!-- bite: 3415ab9f-3564-4896-8857-6befd6baa972 -->

Add two routes to Mama Put API:

1. `GET /hours` returns `{ "opens": "07:00", "closes": "21:00" }`.
2. `GET /health` returns `{ "status": "ok" }`. Real servers have a route like this so other programs can check the app is alive. We'll make it proper in the production lesson.

**Done when** `curl` against both shows JSON with status 200, and `curl -i http://127.0.0.1:5000/hourz` still shows Flask's default 404.

## Your project so far
<!-- bite: 75690c5c-4baf-42b5-bc70-8c8fc68fa833 -->

```text
mama-put/
├── pyproject.toml        ← name mama-put, dependency: flask
├── uv.lock               ← exact versions of every package; commit it
├── .venv/                ← the project's environment, made by uv (never commit)
└── app/
    ├── __init__.py       ← marks the folder as the app package
    └── main.py           ← create_app() builds the app; app = create_app()
                            loads for flask run, and its two views
```

## Before moving on
<!-- bite: ec8e24bf-a36b-44d1-96df-f9bfc784c00e -->

You have a Flask server: a `create_app()` factory building an `app` object, views as decorated functions returning values, and Flask's command line running them on a stack of four layers. You also know why `request` is a proxy rather than a global, and why the factory matters more in Flask than a module-level `app` does.

Right now our menu is two dictionaries written straight into a view, and a client can only read it. A real menu needs one dish by its ID, new dishes, changes and removals — and Flask reads each of those from a different place in the request.

**Next:** [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing]]. Real routes for the menu — list, get one, add, change, remove — with the path, the query and the body each read in the Flask way.

## Related
<!-- bite: 9a7c273a-8c94-4b5a-97c0-a52bb39bcefc -->
- [[backend/frameworks/flask/01-getting-set-up/001-installing-and-setting-up-flask|Previous: Installing and Setting Up Flask]]
- [[backend/frameworks/flask/02-the-core-backend/003-routing|Next: Routing]]
- [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]] — where new APIs should start
- [[backend/frameworks/django/02-the-core-backend/002-django|Django]] — when you want the batteries
- [[backend/frameworks/express/index|Express]] — **the closest analogue in another language**
- [[backend/frameworks/index|Choosing a Python framework]] — the comparison

## About this lesson
<!-- bite: 7aa89ff1-4ead-4829-aa4e-1faf2260755b -->

- **Not run yet:** brought to the standard on 2026-12-13 (question line, "What a first Flask server is" bite, pictures, tagged quiz, named lesson links; the overview sections kept) without running the code again. The `uv add flask` and `flask run` commands here are on the live-check list for this batch; the routing and before/after claims in the pictures were checked against a real Flask 3.1 test client while writing.
- **Level:** Beginner → Intermediate. Part of the [[backend/frameworks/flask/index|Flask]] subject. Covers adding Flask with uv, the Flask/Werkzeug/WSGI-server layers, returning values and statuses from views, the concepts table, Blueprints and the application factory, context locals, the extension ecosystem, WSGI concurrency, and when Flask is still the right pick. The setup moved to Installing and Setting Up Flask on 2026-12-13, so step 1 here is now adding the package.
- **Written:** 2026-12-13, from the overview note that sat in this slot. *Source: [reference] — from the Flask documentation.*
