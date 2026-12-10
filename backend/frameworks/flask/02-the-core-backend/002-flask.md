---
id: 84ffd977-f147-41db-8f66-2f8063efa7e5
---

# Flask

Flask is the **minimalist** end. It gives you routing, request/response objects, templating (Jinja2) and a development server. **No ORM, no validation, no auth, no admin, no project structure.**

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

Note what's manual compared to [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]]: parsing, validation, the error shape, the status code, serialisation, and the API documentation, which doesn't exist. **That's the trade** — total control, and five things to maintain that a declaration would have given you.

| Course concept | Flask |
|---|---|
| **Controller** | a view function with `@app.route` |
| **Router** | `Blueprint`, registered with a prefix |
| **Middleware** | `@app.before_request` / `@app.after_request`, or WSGI middleware |
| **DI** | **none** — `g`, extensions, or your own |
| **Validation** | your choice (marshmallow, pydantic, manual) |
| **Errors → status** | `@app.errorhandler` |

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

**Use the factory from the start.** A module-level `app = Flask(__name__)` is created at import, so tests can't configure it differently and you end up monkey-patching. This is the most common structural mistake in Flask codebases.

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
gunicorn -w 4 "app:create_app()"                 # 4 worker processes
gunicorn -w 4 -k gevent "app:create_app()"       # greenlets, for I/O-heavy loads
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

## Related
<!-- bite: 9a7c273a-8c94-4b5a-97c0-a52bb39bcefc -->
- [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]] — where new APIs should start
- [[backend/frameworks/django/02-the-core-backend/002-django|Django]] — when you want the batteries
- [[backend/frameworks/express/index|Express]] — **the closest analogue in another language**
- [[backend/frameworks/index|Choosing a Python framework]] — the comparison

## About this lesson
<!-- bite: 7aa89ff1-4ead-4829-aa4e-1faf2260755b -->

**Level:** Intermediate. **Covers:** The microframework — routing and templating, and everything else is your decision. Plus the context locals that make it feel like magic until they don't.

*Source: [reference] — from the Flask documentation.*
