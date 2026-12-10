---
id: 34c87e01-8202-4cb5-b607-4d7d86d34f31
---

# Organising by Layer vs by Feature 4: Flask, the Compiled Languages, and Eleven Stacks Side by Side

**In Flask a blueprint is the feature folder and the application factory is the composition root; in Go, Java, Rust, C, C++ and C#, the compiler itself enforces the boundary, as long as you lay the code out by feature.**

## What this part is
<!-- bite: 056a8b8a-c8c1-467b-88a7-256a24e747fc -->

This part finishes the tour that [[backend/04-structuring-a-backend/04-organising-by-layer-vs-by-feature-2/index|part 2]] and [[backend/04-structuring-a-backend/05-organising-by-layer-vs-by-feature-3/index|part 3]] began. Flask first, because it has no default and its tutorials disagree. Then the compiled languages, where a by-feature layout gets you a guard for free, and a by-layer one quietly sends the guard home. Then all eleven stacks in one table, and the mistakes people make most.

The verified Flask code uses a small shop's **users** and **orders**, with prices in pence: read them as Mama Put's customers and orders, in kobo.

## Before you start
<!-- bite: 76365c46-e690-4bad-b4ce-b304b054785c -->

You should have finished [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|part 1]]. Part 3's Django section helps with Flask's models, but isn't needed.

After this lesson you will be able to:

1. Lay out a Flask app by feature with blueprints, and say why `extensions.py` exists.
2. Explain why a by-layer layout in Go, Java, Rust or C# switches off the compiler's boundary.
3. Read the side-by-side table and name each stack's composition root and its guard.
4. Avoid the seven mistakes that break a by-feature layout.

## Think of it like this
<!-- bite: 19b59dc2-8149-4fa6-8dc7-d2f068d3aabf -->

Flask hands you an empty plot and a box of fences, called blueprints. Put one fence round each feature and you have feature folders; leave them in the box and you don't.

The compiled languages are different: the fences come built into the ground. Go, Java, Rust and C# can make a piece of code private to its own folder. But if you lay the code out by layer, every fence has to have a gate cut in it, because the controllers in one folder must reach the services in another.

**Where the analogy stops working.** A real fence with a gate still keeps some people out. A Go function that's been made public for the next layer can be called by every package in the program.

## Terms used in this lesson
<!-- bite: 6f3648cc-8d85-43a3-9220-38d9a4d72ab5 -->

1. **Blueprint**: This is Flask's way to group a feature's routes, templates and static files, then register them on the app under a URL prefix.
2. **Application factory**: This is a function, usually `create_app()`, that builds and returns the Flask app. It's Flask's composition root.
3. **Circular import**: This is two Python modules each importing the other, directly or through a chain, so one of them is used before it has finished loading.
4. **Visibility**: This is a language's rule for which code may use a name: Go's lower-case names and `internal/` folders, Java's package-private classes, Rust's private modules, C#'s `internal`.
5. **Opaque type**: This is a C type whose fields are hidden from other files; they can only hold a pointer to it and call the functions its header lists.

## Flask has no default
<!-- bite: d23c09d3-d25c-401d-8291-c9b4062a1bda -->

Flask enforces no layout. The **official tutorial** (`flaskr`) is actually feature-ish — one blueprint module per feature, `auth.py` and `blog.py`. The by-layer layout you see most (`app/routes.py`, `app/models.py`, later `app/routes/`, `app/models/`) comes from popular tutorials that start from a single file and split it by type. **Blueprints are Flask's feature-folder tool**, and the application factory is the composition root.

### By layer

```text
app/
├── __init__.py          create_app() registers every blueprint
├── extensions.py        db = SQLAlchemy()
├── models/
│   ├── __init__.py      imports every model (same reason as Django)
│   ├── order.py
│   └── user.py
├── routes/
│   ├── orders.py        bp = Blueprint("orders", __name__)
│   └── users.py
├── services/
└── templates/
    ├── orders/
    └── users/
```

## Flask by feature: the files
<!-- bite: 2d90fab1-b831-4240-88bc-de00705c9eb5 -->

```text
app/
├── __init__.py          create_app() — composition root
├── extensions.py        db, migrate, login manager — imports no feature
├── users/
│   ├── __init__.py      defines the blueprint
│   ├── models.py
│   ├── services.py      public API
│   └── routes.py
└── orders/
    ├── __init__.py
    ├── models.py
    ├── services.py
    ├── routes.py
    └── templates/orders/list.html
```

## Flask: why extensions.py exists
<!-- bite: 13839289-7a30-4c3b-aed5-8d97b62cf610 -->

**Why `extensions.py` exists.** Models need `db`. If `db` lived in `app/__init__.py`, then `__init__` imports the blueprints, the blueprints import models, and the models import `__init__` — a circular import. Putting `db` in a file that imports nothing from the app breaks the circle.

```python
# app/extensions.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
```

```python
# app/orders/__init__.py
from flask import Blueprint

bp = Blueprint("orders", __name__, template_folder="templates")

from . import routes  # noqa: E402,F401  (attaches the routes to bp)
```

The import sits at the bottom on purpose: `routes.py` does `from . import bp`, so `bp` must exist before `routes` is imported.

![With db defined in app/__init__.py, __init__ registers orders/routes.py, which imports orders/models.py, which needs db from __init__: a circle. With db in extensions.py, which imports no feature, models import db from there and the circle is gone](../../images/bl-flask-circle.svg)

## Flask by feature: routes, services and the factory
<!-- bite: ce92987f-694a-4611-8768-a4a5dce63a4f -->

```python
# app/orders/routes.py
from flask import render_template, request

from . import bp, services


@bp.post("/")
def place_order():
    body = request.get_json()
    order = services.place_order(body["customer_id"], body["total_pence"])
    return {"id": order.id, "total_pence": order.total_pence}, 201


@bp.get("/")
def list_orders():
    return render_template("orders/list.html", orders=services.list_orders())
```

## Flask: the service
<!-- bite: 95a61eb4-cd79-4f0c-a31e-3ee748b1da80 -->

```python
# app/orders/services.py
from app.extensions import db
from app.users.services import get_customer

from .models import Order


def place_order(customer_id: int, total_pence: int) -> Order:
    customer = get_customer(customer_id)  # 404s if the customer doesn't exist
    order = Order(customer_id=customer.id, total_pence=total_pence)
    db.session.add(order)
    db.session.commit()
    return order


def list_orders() -> list[Order]:
    return db.session.scalars(db.select(Order)).all()
```

## Flask: the factory, the composition root
<!-- bite: fb3a13e3-da59-453d-8fcb-481e68ef3142 -->

```python
# app/__init__.py
from flask import Flask

from .extensions import db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///shop.db"
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    # The composition root: the only place that knows which features exist.
    from .orders import bp as orders_bp
    from .users import bp as users_bp

    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(orders_bp, url_prefix="/api/orders")

    with app.app_context():
        db.create_all()
    return app
```

Set the URL prefix in **one** place. Here it's `register_blueprint`; if you also pass `url_prefix` to `Blueprint(...)`, the registration one wins and the other just misleads.

**Template namespacing.** All blueprints share one template namespace, and the app's own `templates/` folder wins any clash. That is why the file is `orders/templates/orders/list.html` and rendered as `"orders/list.html"` — the extra `orders/` stops two features' `list.html` from colliding.

## Flask: run it, and enforce the boundary
<!-- bite: af3ca42d-081e-4d7d-a57c-b30406dc9d88 -->

**Run it.** From the folder containing `app/`:

```python
from app import create_app

app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
c = app.test_client()
print(c.post("/api/users/", json={"email": "a@b.c"}).get_json())
print(c.post("/api/orders/", json={"customer_id": 1, "total_pence": 1500}).get_json())
print(c.get("/api/orders/").get_data(as_text=True))
print(c.post("/api/orders/", json={"customer_id": 99, "total_pence": 1}).status_code)
```

```text
{'email': 'a@b.c', 'id': 1}
{'id': 1, 'total_pence': 1500}
<li>#1: 1500p</li>
404
```

(The `users/routes.py` and `users/services.py` it relies on are the same shape as orders: a `create_customer` route and service, and `get_customer` using `db.get_or_404`.)

## Flask: enforcing the boundary
<!-- bite: 13a0269f-f695-4561-a25f-76dc59306841 -->

```toml
# pyproject.toml
[tool.importlinter]
root_package = "app"

[[tool.importlinter.contracts]]
name = "Shared code never imports a feature"
type = "forbidden"
source_modules = ["app.extensions"]
forbidden_modules = ["app.orders", "app.users"]

[[tool.importlinter.contracts]]
name = "Features use each other only through services"
type = "forbidden"
source_modules = ["app.orders"]
forbidden_modules = ["app.users.models", "app.users.routes"]
allow_indirect_imports = true
```

`lint-imports` prints `Contracts: 2 kept, 0 broken.`

**Lab:** these files are in `labs/flask/` beside this lesson. From the vault root, `python3 labs/run.py organising-by-layer-vs-by-feature-4/flask` runs its tests and both contracts with `uv` (it needs `uv` and, the first time, the network), and checks this page still shows the same code.

**Done when** the lab passes: the four requests answer as shown, and both contracts are kept.

## Go, Java, Rust, C, C++ and C#
<!-- bite: a7b6ba1b-bce1-4daf-a54c-b0502aea9b1a -->

These have their own lesson: [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/in-compiled-languages|organising by feature in compiled languages]]. The short version is worth knowing even if you never write them: **in these languages the compiler or build system enforces feature boundaries** — Go's `internal/` packages, Java's package-private classes, Rust's private modules, C's opaque types and `static` functions, C++'s `PRIVATE` include directories, and C#'s `internal` with one project per feature. And a by-layer layout switches each of those off, because each layer lives in a different package and everything has to be public for the next layer to reach it.

![By layer in Go: controllers imports services, services imports repositories, so every repository function is exported and any package can call any repository. By feature: orders holds its handler, service and store, the store lives in orders/internal, only orders may import it, and the compiler refuses anyone else](../../images/bl-compiled-public.svg)

Each language's version, with a lab that runs the compiler against a forbidden import, is in [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/in-compiled-languages|organising by feature in compiled languages]].

## Eleven stacks side by side
<!-- bite: e6c2c95b-7bb0-4992-b1ec-0c015a0890bb -->

![A table of eleven stacks. Express: no lean, app.use in app.ts, ESLint. NestJS: by feature, imports in AppModule, module exports plus ESLint. React: none, tutorials by type, router and providers in app, ESLint. Django: by feature with apps, INSTALLED_APPS plus include, import-linter. Flask: none, register_blueprint in create_app, import-linter. Go: by feature, main.go, the compiler with internal. Java and Spring: by layer in tutorials, main or component scan, package-private. Rust: by feature, main.rs, private modules. C: by feature, main.c, opaque types and static. C++: by feature, main.cpp, CMake PRIVATE include directories. C# and ASP.NET Core: by layer in templates, Program.cs, internal with a project per feature](../../images/bl-side-by-side.svg)

Read down the last column. The first five stacks need a tool you add; the last six have the guard built in, and only lose it if you lay the code out by layer.

## Common mistakes 1
<!-- bite: b4d9eb25-1f1d-496d-a8d9-d4e06d058823 -->

1. **Feature folders with layer thinking.** `features/orders/` exists, but the business logic still lives in a top-level `services/` folder. You get the ceremony of both and the benefit of neither.
2. **Barrel files that import themselves.** Inside a feature, import siblings by relative path (`./components/CartItem`), never through your own `index.ts` — that creates circular imports. Keep feature barrels short; a barrel re-exporting a hundred files slows the Vite dev server and can defeat tree-shaking.
3. **Models nobody imports.** Django (`makemigrations` → "No changes detected") and Flask-Migrate (empty autogenerated migration) only see models that were imported. In by-feature Flask, a feature whose blueprint isn't registered has invisible models.
4. **Django `apps.py` name left as generated** → `ImproperlyConfigured: Cannot import 'users'`.

## Common mistakes 2
<!-- bite: c2b71c5e-c33d-43c1-8c63-69e80f5901d6 -->

5. **Exporting internals to silence an error.** When Nest says it can't resolve a dependency, adding the repository to `exports` makes the error go away and removes the boundary. Depend on the other feature's service instead.
6. **import-linter `forbidden` without `allow_indirect_imports`** fails even the correct route through `services.py`.
7. **Configuring the `@/` alias in only one tool.** TypeScript and the bundler (Vite, Jest/Vitest) each need it.

## Check your understanding
<!-- bite: 3f8c1a5d-e927-4b06-a1d4-6c0e9b2f7d81 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9e3b7a10" -->
   A Flask app defines `db = SQLAlchemy()` in `app/__init__.py`, which also registers the orders blueprint. `orders/models.py` does `from app import db`. What goes wrong?

   - [ ] nothing: Python caches imports
   - [x] a circular import: `__init__` loads the blueprint, which loads the models, which need `db` from an `__init__` that hasn't finished
   - [ ] the blueprint's URL prefix is ignored
   - [ ] the models are created twice

   <details><summary>Answer</summary>

   `__init__.py` → blueprint → routes → models → `__init__.py`, which is still half-loaded. Moving `db` to `extensions.py`, which imports no feature, breaks the circle.

   </details>

2. <!-- q: mcq id="1c5f8d2b" -->
   A Flask blueprint is created with `Blueprint("menu", __name__, url_prefix="/menu")` and registered with `app.register_blueprint(menu_bp, url_prefix="/api/menu")`. Where do its routes live?

   - [ ] under `/menu`
   - [x] under `/api/menu`
   - [ ] under `/api/menu/menu`
   - [ ] both `/menu` and `/api/menu`

   <details><summary>Answer</summary>

   The prefix given to `register_blueprint` wins, and the one on `Blueprint(...)` only misleads. Set it in one place.

   </details>

3. <!-- q: exact id="f6a29c47" answer="1" accept="one" -->
   Two Flask blueprints, `menu` and `orders`, each have a template file called `list.html` directly in their `templates/` folder, rendered as `"list.html"`. How many different pages can the app show for `render_template("list.html")`?

   <details><summary>Answer</summary>

   1. All blueprints share one template namespace, so the first `list.html` found wins for both. That's why the files go in `menu/templates/menu/list.html` and are rendered as `"menu/list.html"`.

   </details>

4. <!-- q: mcq id="0b7e4d63" -->
   A Go backend has packages `handlers/`, `services/` and `stores/`. Why must every function in `stores/` that a service calls start with a capital letter?

   - [ ] Go style requires it
   - [x] a name is only visible outside its package if it's capitalised, and the services are in another package
   - [ ] `go test` can't find lower-case functions
   - [ ] the database driver needs it

   <details><summary>Answer</summary>

   In Go, capitalised means exported. Because each layer is a different package, the next layer can only reach what's exported, so everything is, and any package can call any store. By feature, the store sits in `orders/internal/` and only `orders` can reach it.

   </details>

5. <!-- q: open id="58d1e0fa" -->
   Your by-feature Flask app produces an empty migration after you added `payments/models.py`. Name two likely causes.

   <details><summary>Answer</summary>

   The `payments` blueprint isn't registered in `create_app`, so nothing imports `payments/models.py`; or the blueprint is registered, but no module it loads (routes, then services, then models) actually imports the models file. Flask-Migrate only sees models that were imported.

   </details>

## Your turn
<!-- bite: 8c3438bd-8d8f-4c0a-818a-a5fdb5abf9a9 -->

On your own, without the lab: build Mama Put's menu and orders as a Flask app by feature, with one blueprint each, `extensions.py` for `db`, and `create_app` registering both under `/api/menu` and `/api/orders`. Placing an order must read the dish through `app/menu/services.py`. Add the two import-linter contracts from above, renamed for menu and orders.

<details><summary>What you should see</summary>

`lint-imports` prints `Contracts: 2 kept, 0 broken.` Then plant `from app.menu.models import Dish` in `app/orders/routes.py` and it reports one contract broken. An order for a dish id that doesn't exist answers `404` through `db.get_or_404` in the menu's service, not a crash.

</details>

**Done when** both contracts are kept, the planted import breaks one, and a missing dish gives a `404`.

## Before moving on
<!-- bite: 430c03f0-69c6-4344-bb9d-549ab25664f7 -->

You can lay out a Flask app by feature, say why a by-layer layout disarms the compiler in six languages, and name every stack's composition root and guard.

**Organise around the shape of the work, not the shape of the code.** A well-kept feature layout with its boundaries enforced is already a modular monolith, which is where [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services]] starts. But first: inside each feature, who creates the service and hands it its repository? That's [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection 1]].

## Beyond this lesson
<!-- bite: e5bac1ce-6c62-4748-8d59-2f2b303afa7e -->

- **Features aren't always obvious.** "Notifications" might be its own feature or a part of orders. Pick, write it down, and move it when the code tells you you were wrong — moving a folder is cheap when boundaries are enforced.
- **Feature-Sliced Design** is a stricter frontend methodology that adds more layers (`entities`, `widgets`, `pages`) on top of the idea here. Worth knowing it exists; this lesson's three-level version covers most apps.
- **Monorepos** take the same idea one level up: each feature becomes a package, and the package manager enforces the boundary.

## Related
<!-- bite: e81e7f61-91b6-4136-91bc-257470fd61da -->

- [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/in-compiled-languages|Organising by feature in compiled languages]]: Go, Java, Rust, C, C++ and C#, each with a lab.
- [[backend/frameworks/flask/02-the-core-backend/002-flask|Flask]] · [[backend/frameworks/net-http/index|Go]] · [[backend/frameworks/spring-boot/index|Java]] · [[backend/frameworks/axum/index|Rust]] · [[backend/frameworks/c-sockets/index|C]] · [[backend/frameworks/drogon/index|C++]] · [[backend/frameworks/aspnet-core/index|C#]]: the framework subjects.

## About this lesson
<!-- bite: 7e4dfaa1-cf37-433d-8aff-8e005c82dd03 -->

- **Level:** beginner to intermediate. Backend section 04, part 4 of 4 on organising by layer or by feature.
- **Checked:** the Flask code was run with Flask 3.1 and Flask-SQLAlchemy, and the contracts with import-linter 2.x; the lab runs both. The compiled-language claims are checked by the companion lesson's labs, each of which compiles a forbidden import and expects it to fail.
- **History:** split on 2026-12-01 from sections 10 to 12 and "Common pitfalls" of the August 2026 lesson "Organising by Layer vs by Feature". The verified code keeps that lesson's shop names (users, orders, pence) so the lab still matches it.
