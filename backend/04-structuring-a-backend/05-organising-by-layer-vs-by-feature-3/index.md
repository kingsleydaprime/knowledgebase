---
id: cb02bd22-8f25-4095-8881-81133cf70823
---

# Organising by Layer vs by Feature 3: NestJS and Django

**NestJS and Django are both by feature out of the box: a Nest module and a Django app are each a feature folder, plugged in at one place, with part of the boundary enforced for you.**

## What this part is
<!-- bite: 14254d91-f747-4ffc-acc0-ee83a59e0ae9 -->

In [[backend/04-structuring-a-backend/04-organising-by-layer-vs-by-feature-2/index|part 2]], Express and React drew no lines, so you drew them all. NestJS and Django draw them for you. This part shows what each gives you free, the one gap each still leaves, and why choosing the by-layer layout in Django is the one choice in this lesson that's expensive to undo.

The verified code uses a small shop's **users** and **orders**: read them as Mama Put's customers and orders.

## Before you start
<!-- bite: 45de0431-33d2-4c84-9775-2199e79dc114 -->

You should have finished [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|part 1]]. Part 2 helps but isn't needed. You don't need to know NestJS or Django well; each section says what it uses.

After this lesson you will be able to:

1. Say what a Nest module's `exports` hides, and read "Nest can't resolve dependencies" as the boundary working.
2. Lay out Django apps inside an `apps/` folder, fix the generated `apps.py`, and reference another app by its label.
3. Explain why a by-layer Django project is expensive to split later.
4. Enforce "apps meet only through `services.py`" with import-linter.

## Think of it like this
<!-- bite: 9f02e345-d229-474f-b393-76168b2accf7 -->

Part 2's market had no stalls. These two frameworks are a shopping mall: every shop already has walls, a door and a sign. You just rent a unit.

In NestJS the door is the module's `exports`: only what's listed can be handed to another shop. In Django each shop (an **app**) even keeps its own records (its migrations).

**Where the analogy stops working.** The mall's walls only stop one kind of visitor. Nest's walls stop dependency injection, but a plain `import` walks straight through. Django's apps stop nothing at all unless you add a rule. You still hire the guard.

## Terms used in this lesson
<!-- bite: e0318d4a-c8a9-4d0e-b5b8-ff34d80704c7 -->

1. **Module (NestJS)**: This is a class marked `@Module` that groups a feature's controllers and providers, and says what other modules may use.
2. **Provider**: This is anything Nest can create and hand to a constructor, usually a service or a repository.
3. **Dependency injection**: This is the framework creating a class's dependencies and passing them in, instead of the class creating them itself. → [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection 1]]
4. **App (Django)**: This is a Python package with its own models, views, URLs, admin and migrations: Django's feature folder.
5. **App label**: This is an app's short name, by default the last part of its import path: `users` for `apps.users`. Foreign keys, migrations and table names use it.
6. **Migration**: This is a file that changes the database's tables, and Django keeps one history of them per app.
7. **import-linter**: This is a Python tool that reads your imports and fails if one breaks a written rule, called a **contract**.

## NestJS: by feature, the default
<!-- bite: 98521c13-1a08-4a66-b89c-c9a9365450e0 -->

Nest is the one framework here that is **by-feature out of the box**, and it enforces part of the boundary at runtime for you.

```bash
nest new shop
nest g resource users      # asks: REST API? generate CRUD entry points?
nest g resource orders
```

```text
src/
├── main.ts
├── app.module.ts            composition root — the CLI adds each module to imports
├── users/
│   ├── dto/
│   ├── entities/
│   ├── users.controller.ts
│   ├── users.module.ts
│   └── users.service.ts
└── orders/
    ├── dto/
    │   ├── create-order.dto.ts
    │   └── update-order.dto.ts
    ├── entities/order.entity.ts
    ├── orders.controller.ts
    ├── orders.controller.spec.ts
    ├── orders.module.ts
    ├── orders.service.ts
    └── orders.service.spec.ts
```

## NestJS: the module is the public API
<!-- bite: 81e8dcab-8354-4207-a592-01d3f1eb742a -->

The **module file is the feature's public API**. `providers` are private; only what is listed in `exports` can be injected by another module:

```ts
// src/users/users.module.ts — fragment
import { Module } from "@nestjs/common";
import { UsersController } from "./users.controller";
import { UsersRepository } from "./users.repository";
import { UsersService } from "./users.service";

@Module({
  controllers: [UsersController],
  providers: [UsersService, UsersRepository],
  exports: [UsersService], // UsersRepository stays private to this module
})
export class UsersModule {}
```

## NestJS: one module importing another
<!-- bite: 05dcd043-1e3e-4a65-bf3a-ee5e4cd29bed -->

```ts
// src/orders/orders.module.ts — fragment
import { Module } from "@nestjs/common";
import { UsersModule } from "../users/users.module";
import { OrdersController } from "./orders.controller";
import { OrdersService } from "./orders.service";

@Module({
  imports: [UsersModule], // makes UsersService injectable here
  controllers: [OrdersController],
  providers: [OrdersService],
})
export class OrdersModule {}
```

```ts
// src/app.module.ts — fragment
import { Module } from "@nestjs/common";
import { OrdersModule } from "./orders/orders.module";
import { UsersModule } from "./users/users.module";

@Module({
  imports: [UsersModule, OrdersModule],
})
export class AppModule {}
```

## NestJS: the boundary working
<!-- bite: 3a3acc41-8cfc-429a-8c31-437cd21d5ad1 -->

If `OrdersService` asks for `UsersRepository` in its constructor, the app refuses to start with *"Nest can't resolve dependencies of the OrdersService…"*. **That error is the boundary working.** Fix it by asking for `UsersService` instead, not by exporting the repository.

**What Nest does not enforce.** Its check is on dependency injection only. A plain TypeScript `import { hashPassword } from "../users/users.utils"` compiles and runs fine. Add the ESLint rule from part 2, with `except: ["./users.module.ts", "./dto"]` style exceptions, if you want imports policed too.

To group features under one folder, generate with a path — `nest g resource modules/orders` — and the files land in `src/modules/orders/`.

![UsersModule holds UsersService, exported, and UsersRepository, private. OrdersModule imports UsersModule. OrdersService injecting UsersService works; injecting UsersRepository fails because Nest can't resolve the dependency, and the app won't start](../../images/bl-nest-modules.svg)

## NestJS by layer: fighting the framework
<!-- bite: 609b20c6-546d-48a2-9cf3-335572085b74 -->

```text
src/
├── app.module.ts            registers everything below
├── controllers/   orders.controller.ts   users.controller.ts
├── services/      orders.service.ts      users.service.ts
├── repositories/  orders.repository.ts   users.repository.ts
└── dto/
```

```ts
// src/app.module.ts — fragment
@Module({
  controllers: [OrdersController, UsersController],
  providers: [OrdersService, UsersService, OrdersRepository, UsersRepository],
})
export class AppModule {}
```

It runs. But with a single module there are no `exports`, so **every provider can inject every other one** and the boundary you got for free is gone. `AppModule` also grows by several lines for every feature, forever. In Nest, keep layers *inside* a module folder (`orders/dto/`, `orders/entities/`, and later `orders/controllers/` if a module gets large), not at the top.

## Django is already by feature
<!-- bite: 8eef4f1f-6fe0-429a-8438-91d5c75f11c0 -->

A Django **project** is made of **apps**, and an app is a feature folder: it has its own models, views, URLs, admin, migrations and tests. The layers are *files inside* each app. So the Django-shaped answer to this whole lesson is "one app per feature" — and the by-layer layout is the one you'd have to configure on purpose.

![config holds settings.py with INSTALLED_APPS and urls.py with an include() per app. apps/users and apps/orders each hold models, views, urls, services.py, admin and their own migrations. orders reaches users through services.py, and its foreign key names users.Customer](../../images/bl-django-apps.svg)

## Django: apps inside an apps/ folder
<!-- bite: 273fbe0b-63b0-40e8-96e1-0d4270308b0b -->

```bash
django-admin startproject config .        # the "." keeps manage.py at the top
mkdir -p apps/users apps/orders
touch apps/__init__.py
python manage.py startapp users apps/users
python manage.py startapp orders apps/orders
```

```text
shop/
├── manage.py
├── pyproject.toml           import-linter contract lives here
├── config/                  project package: settings + root URLs
│   ├── settings.py          composition root, part 1: INSTALLED_APPS
│   └── urls.py              composition root, part 2: include() per app
└── apps/
    ├── __init__.py
    ├── users/
    │   ├── apps.py
    │   ├── models.py
    │   ├── services.py      not generated — the app's public API, by convention
    │   ├── views.py
    │   ├── urls.py          not generated — create it
    │   ├── admin.py
    │   ├── migrations/
    │   └── tests.py
    └── orders/
        └── ...same shape
```

## Django: fix apps.py, then install and route
<!-- bite: 9033adff-fce6-4bca-8ae6-d44a9130e687 -->

**Step 1: fix the generated `apps.py`.** `startapp` writes `name = 'orders'` even when the app is in a subfolder. Leave it and `manage.py check` fails with:

```text
django.core.exceptions.ImproperlyConfigured: Cannot import 'users'. Check that 'apps.users.apps.UsersConfig.name' is correct.
```

`name` must be the full Python import path:

```python
# apps/orders/apps.py
from django.apps import AppConfig


class OrdersConfig(AppConfig):
    name = "apps.orders"
```

## Django: install and route
<!-- bite: b584fd2f-c2b8-43b2-a09c-872a99a0b5d7 -->

**Step 2: install and route.**

```python
# config/settings.py
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.users",
    "apps.orders",
]
```

```python
# config/urls.py
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/orders/", include("apps.orders.urls")),
]
```

```python
# apps/orders/urls.py
from django.urls import path

from . import views

app_name = "orders"
urlpatterns = [
    path("", views.order_list, name="list"),
]
```

## Django: one app using another
<!-- bite: cd536005-51c2-407e-9d13-4c3d273f17fe -->

**Step 3: references between apps.** A foreign key names the other app by its **label**, which is the last part of the name: `"users"`, not `"apps.users"`. The same is true for `AUTH_USER_MODEL = "users.User"` if you write a custom user model.

```python
# apps/orders/models.py
from django.db import models


class Order(models.Model):
    customer = models.ForeignKey("users.Customer", on_delete=models.PROTECT)
    total_pence = models.PositiveIntegerField()
```

## Django: crossing apps through services.py
<!-- bite: ec60080d-c4e7-4531-b443-5d934d52b55a -->

Behaviour crosses apps through `services.py`, never by reaching into another app's views:

```python
# apps/users/services.py
from .models import Customer


def get_customer(customer_id: int) -> Customer:
    return Customer.objects.get(pk=customer_id)
```

```python
# apps/orders/services.py
from apps.users.services import get_customer

from .models import Order


def place_order(customer_id: int, total_pence: int) -> Order:
    customer = get_customer(customer_id)
    return Order.objects.create(customer=customer, total_pence=total_pence)
```

`makemigrations` then creates `apps/users/migrations/0001_initial.py` and `apps/orders/migrations/0001_initial.py` — **each app owns its own migrations**, which is what makes an app deletable.

**Done when** `python manage.py check` passes and `makemigrations` creates one `0001_initial.py` in each app.

## Django by layer, and what it costs
<!-- bite: 82ff3357-34e0-4cc2-954c-550d68086207 -->

```bash
django-admin startproject config .
python manage.py startapp core
rm core/models.py core/views.py
mkdir core/models core/views core/services
```

```text
shop/
├── manage.py
├── config/
└── core/
    ├── apps.py
    ├── models/
    │   ├── __init__.py      MUST import every model
    │   ├── order.py
    │   └── user.py
    ├── views/
    │   ├── __init__.py
    │   ├── orders.py
    │   └── users.py
    ├── services/
    ├── urls.py
    ├── admin.py
    └── migrations/          one folder for every table in the project
```

```python
# config/settings.py — add to INSTALLED_APPS
"core",
```

## Django by layer: the models package
<!-- bite: 0a7e5919-27be-42cc-8606-3dd265c969ef -->

```python
# core/models/__init__.py
from .order import Order
from .user import Customer

__all__ = ["Customer", "Order"]
```

**Why the `__init__.py` imports matter.** Django finds models by importing `core.models` and seeing which classes got defined. With an empty `__init__.py`, nothing imports `order.py`, and `makemigrations` prints **`No changes detected`** — tested. With the two imports, it creates both models.

```python
# core/urls.py
from django.urls import path

from .views import orders, users

urlpatterns = [
    path("orders/", orders.order_list),
    path("users/", users.user_list),
]
```

```python
# config/urls.py
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.urls")),
]
```

## Django by layer: what it costs later
<!-- bite: 2263cec5-76e6-40d0-8711-910bc88f17a8 -->

**What this costs you later.** Every table is named `core_*` (`core_order`), there is one migration history for the whole product, and one `admin.py`. Splitting `core` into apps later means moving models between apps, which needs `SeparateDatabaseAndState` migrations and table renames. **This is the one framework in this lesson where the layout is expensive to change — decide on day one.** By-layer packages *inside* an app (`orders/models/`, `orders/views/`) are fine when one app's `models.py` gets long.

![One app called core with packages per layer: every table named core_, one migration history for everything, models/__init__.py must import every model, and splitting later means moving models between apps. One app per feature: tables orders_order and users_customer, each app owns its migrations, models are found because the app is installed, and an app can be deleted](../../images/bl-django-by-layer-cost.svg)

## Django: enforcing the boundary
<!-- bite: 9af1ddf2-6cb7-4899-8ec4-7fa9d471a457 -->

```bash
pip install import-linter
```

```toml
# pyproject.toml
[tool.importlinter]
root_package = "apps"

[[tool.importlinter.contracts]]
name = "Apps use each other only through services.py"
type = "forbidden"
source_modules = ["apps.orders"]
forbidden_modules = ["apps.users.models", "apps.users.views"]
allow_indirect_imports = true
```

Run `lint-imports` from the folder containing `manage.py`. A direct `from apps.users.models import Customer` in `apps/orders/views.py` is reported as broken.

**`allow_indirect_imports = true` is not optional here.** Without it, import-linter also follows *chains*: `orders.services → users.services → users.models` counts as orders importing `users.models`, so the correct route through the public API fails the contract. That was the first result when this was tested.

## Run the labs
<!-- bite: ff40d603-7380-40b9-a585-178145fffd00 -->

**Labs:** the Django code above is in `labs/django-by-feature/` and `labs/django-by-layer/` beside this lesson. From the vault root, `python3 labs/run.py organising-by-layer-vs-by-feature-3` runs both: each starts Django 6.1 with `uv` (so it needs `uv` and, the first time, the network), runs its tests, and the by-feature one also runs `lint-imports`. Both check this page still shows the same code.

The NestJS code is fragments (the wiring only); there's no Nest lab.

**Done when** both labs pass.

## Check your understanding
<!-- bite: 2a7e0f93-c4b1-4d58-9e06-f83d5b1c7a24 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f0c8e21" -->
   In NestJS, `OrdersService` asks for `CustomersRepository` in its constructor, and the app won't start. Which fix keeps the boundary?

   - [ ] add `CustomersRepository` to `CustomersModule`'s `exports`
   - [x] inject `CustomersService` instead, with `CustomersModule` in `OrdersModule`'s `imports`
   - [ ] move `CustomersRepository` into `OrdersModule`'s `providers`
   - [ ] mark `CustomersRepository` `@Global()`

   <details><summary>Answer</summary>

   Depend on what the customers module chose to export, its service. Exporting the repository, copying it into orders' providers, or making it global all make the error go away by removing the boundary.

   </details>

2. <!-- q: exact id="d17a5b83" answer="apps.payments" -->
   You move a Django app into `apps/payments/` and `manage.py check` fails with `Cannot import 'payments'`. What must `name` be in `apps/payments/apps.py`?

   <details><summary>Answer</summary>

   `"apps.payments"`, the full import path. `startapp` wrote the bare `"payments"`, which isn't importable from the project root.

   </details>

3. <!-- q: mcq id="a63e9f04" -->
   An order in `apps/orders/models.py` points at the menu's `Dish` model in `apps/menu/`. How is the foreign key written?

   - [ ] `models.ForeignKey("apps.menu.Dish", ...)`
   - [x] `models.ForeignKey("menu.Dish", ...)`
   - [ ] `models.ForeignKey("apps/menu/Dish", ...)`
   - [ ] `models.ForeignKey("Dish", ...)`

   <details><summary>Answer</summary>

   Model references use the app label, the last part of the name: `menu`. The full path `apps.menu` is for `INSTALLED_APPS` and imports.

   </details>

4. <!-- q: exact id="6b8d2f15" answer="No changes detected" accept="no changes detected|no changes" -->
   A by-layer Django project keeps models in `core/models/order.py` and `core/models/dish.py`, with an empty `core/models/__init__.py`. What does `makemigrations` print?

   <details><summary>Answer</summary>

   "No changes detected". Django finds models by importing `core.models`, and an empty `__init__.py` imports neither file, so neither model is ever defined.

   </details>

5. <!-- q: open id="c805e7d9" -->
   An import-linter contract forbids `apps.orders` from importing `apps.customers.models`. Without `allow_indirect_imports = true`, the correct route, `orders.services → customers.services → customers.models`, fails too. Explain why, and what the setting changes.

   <details><summary>Answer</summary>

   By default a `forbidden` contract follows chains of imports: orders imports customers' services, which imports customers' models, so orders counts as importing the models indirectly. `allow_indirect_imports = true` checks only orders' own, direct imports, so going through `services.py` is allowed and reaching straight into `models` still fails.

   </details>

## Your turn
<!-- bite: 8f5f57bb-73a7-4fb8-a926-fdc2128d3bf7 -->

On your own, without the labs: start a Django project with two apps in `apps/`, `menu` (a `Dish` with a name and a price in kobo) and `orders` (an `Order` pointing at a dish). Placing an order must read the dish through `apps/menu/services.py`. Then add the import-linter contract.

<details><summary>What you should see</summary>

Both `apps.py` files need `name = "apps.menu"` and `name = "apps.orders"`. The foreign key is `models.ForeignKey("menu.Dish", on_delete=models.PROTECT)`. `makemigrations` makes `apps/menu/migrations/0001_initial.py` and `apps/orders/migrations/0001_initial.py`, and the tables are `menu_dish` and `orders_order`. Writing `from apps.menu.models import Dish` in `apps/orders/views.py` makes `lint-imports` report the contract broken.

</details>

**Done when** `manage.py check` passes, each app has its own migration, and the planted import fails `lint-imports`.

## Before moving on
<!-- bite: f1c915a6-7034-4c9a-ae15-eb959a56795e -->

You can say what a Nest module hides and what it doesn't, set up Django apps by feature and avoid the by-layer trap, and enforce the boundary with import-linter.

[[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/index|Part 4]] finishes the tour: Flask, where the blueprint is the feature folder, then the six compiled languages, where the compiler itself is the guard, and all eleven stacks side by side.

## Related
<!-- bite: 21b421c1-4d5c-441e-9fbe-e24ac4396c1d -->

- [[backend/frameworks/nestjs/index|NestJS]] · [[backend/frameworks/django/02-the-core-backend/002-django|Django]]: the framework subjects.
- [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection 1]]: what Nest's container is doing when it "resolves dependencies".

## About this lesson
<!-- bite: 48081260-5a0b-400e-ada7-430ffd3585b0 -->

- **Level:** beginner to intermediate. Backend section 04, part 3 of 4 on organising by layer or by feature.
- **Checked:** the Django code was run with Django 6.1 and import-linter 2.x; the labs run its tests and the contract. "No changes detected" with an empty `models/__init__.py`, and the contract failing without `allow_indirect_imports`, were both seen when it was tested. The NestJS code is fragments.
- **History:** split on 2026-12-01 from sections 7 and 9 of the August 2026 lesson "Organising by Layer vs by Feature". The verified code keeps that lesson's shop names (users, orders) so the labs still match it.
