---
id: bfc1e914-9ac4-42ab-bb3d-8d800ab34761
---

# Data with PostgreSQL 1: Tables and Migrations

**A migration is a recorded, ordered change to the database's shape — tables first, constraints written down, and a history that remembers what ran.**

## Before you start
<!-- bite: f718e19a-6a40-48e9-8bc2-1ea0bc66a461 -->

You should have the shaped API from [[backend/frameworks/django/02-the-core-backend/010-errors-2|010 — Errors and Structured Responses 2: One Error Handler]]: one envelope, one problem shape, services raising kinds, pin at 7 — and a tray that still resets on every restart, because the in-memory repository holds the only copy of the menu. You should be able to name the one line in `mama_put_api/wiring.py` that would swap the store.

After this lesson you will be able to:

1. Start PostgreSQL in a container with the subject's recorded image tag, and keep its password in `.env`, never in settings or code.
2. Write the `Dish` and `Order` models proper — fields, checks, and a foreign key that protects dishes with orders.
3. Generate migrations with `makemigrations`, read them before `migrate` runs anything, and verify the tables with `psql`.
4. Re-derive the pin: still 7, because the app ignores the new tables until the next lesson.

## What a migration is
<!-- bite: c313d054-a497-4100-a313-32fe56d3e46f -->

A database is a program that stores data on disk, safely shared between many requests and many processes. PostgreSQL is the one this vault standardises on. A **table** is a named collection of rows with a fixed shape — columns, types, constraints. A **migration** is a file recording one ordered change to that shape, plus the database's own memory (`django_migrations`) of which changes already ran. Models in Python are the source; migrations are the derived, committed record; the database is built by applying the record in order. Nothing about the shape is ever edited in place once it has run anywhere.

## Think of it like this
<!-- bite: c34c1aef-b94e-4a27-a837-58e3ceb1f7ec -->

Think of Mama's recipe notebook with numbered pages. Page one says how the pot is set up. When the stand adds a new pot, that's page two — a new page, never a rewrite of page one, because her sister's notebook already has a page one and tearing it out would put the two notebooks out of step forever. Anyone starting a new stand copies the pages in order until their kitchen matches.

**Where the picture stops working.** A notebook page is advice; a constraint in the database is enforced by the database itself, at 3 a.m., against a buggy deploy, with no helper to ask. The door gives the client a nice 400; the table is the guard of last resort that still refuses a negative price when every layer above it has a bug.

## Where we stopped
<!-- bite: 179db74c-bad1-4372-bd31-bb301410cd80 -->

Restart the server and the menu is the seed again. POST a dish, restart, `GET /menu` — the dish is gone, because one list in one process was the whole store. Two server processes would keep two different trays and never know. The rows need a home that outlives the process and answers to a shape written down somewhere reviewable. That home is a table, and the written-down shape, in Django, starts as a model.

## Terms used in tables and migrations
<!-- bite: 9802ed0c-c657-4649-b598-55607d6aa1c0 -->

1. **Model**: A model is a Python class describing one table: fields with types, and rules the database enforces. Django's `menu/models.py` placeholder from Structuring finally gets its job.
2. **Field**: A field is one column-to-attribute mapping, like `price_naira = models.IntegerField()`. The field type decides the column type the migration creates.
3. **Constraint**: A constraint is a rule the database itself checks on every write — a price above 0, portions never negative. A violated constraint refuses the write however the write was attempted.
4. **Foreign key**: A foreign key is a column holding another table's key: an order's `dish` points at a dish row. With `on_delete=models.PROTECT`, a dish with orders cannot be deleted out from under them.
5. **Migration**: A migration is the generated, committed record of one shape change — `CreateModel` operations, dependencies, and nothing else. Generated, then read, then applied. In that order, every time.
6. **History table**: Django's `django_migrations` table records (app, migration name, applied_at) for everything already applied. It is how a second `migrate` run knows to do nothing.

## Choosing the migration runner, out loud
<!-- bite: 2d12a01e-ef8e-4e17-af41-922ea2327730 -->

Three runners could build these tables, and a Django subject picks the framework's own. Slow down here, because the next two lessons live on the choice:

1. **Django migrations — `makemigrations` then `migrate` (chosen).** The models are the source. The generator compares them against the recorded history, writes `0001_initial.py` per app, and `migrate` applies the files in dependency order, recording each in `django_migrations`. The discipline that replaces hand-derivation is stated in the subject index and kept verbatim: **read generated migrations before applying them** — a rename the generator misreads as drop-and-create loses the column's data, and reading is how that gets caught while it is still a file edit.
2. **A hand-written SQL runner (the Flask subject's choice, declined here).** Numbered `.sql` files and a thirty-line applier give total visibility into the SQL. Here they would fight the source of truth: every model change would need hand-written SQL to match, and the ORM lessons that follow generate queries from these same models. Two sources for one shape is how they drift apart.
3. **`migrate --run-syncdb` (rejected).** Creating tables directly from models with no migration files skips the record entirely. Fast for a throwaway, fatal for a subject whose later lessons (indexes, production config) assume a history to evolve. No file, no history, no rollback story.

The honest cost of the chosen runner: the generated files are the generator's Python, not SQL a reader audits line by line. The counterweight is the read step, plus `sqlmigrate`, which prints the SQL a migration *would* run without running it. Derivation by hand is replaced by reading before applying — a different discipline, stated rather than smuggled.

## Step 1: start Postgres, record the tag
<!-- bite: 305067e9-7fa8-4219-81b5-29b741484ba0 -->

[[backend/frameworks/django/01-getting-set-up/001-installing-and-setting-up-django|Lesson 001]] checked Docker with `hello-world` and deliberately pulled no database image. That debt comes due now, under 001's rule: this subject pins no PostgreSQL version, so the tag is recorded, not invented. The commands below print `postgres:16-alpine`, the tag recorded while this subject was written. Record the tag you actually pull (`docker images` shows it), use that one tag in every command from here on, and write it in your notes beside the Python and Django versions from 001.

```bash
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put -e POSTGRES_USER=postgres \
  -p 5432:5432 postgres:16-alpine

docker exec mama-put-db psql --version
docker exec mama-put-db pg_isready -U postgres -d mama_put
```

The container starts detached (`-d`) with a database named `mama_put`, listening on the host's port 5432. Names and passwords here are development values for a laptop container, stated in the open — production credentials are the production lessons' subject, and nothing secret ever sits in source (Middleware's placeholder-key honesty applies unchanged).

**Done when** `pg_isready` accepts connections and your notes carry the recorded tag. If port 5432 is already taken on the machine, stop the other thing or map a different host port (`-p 55432:5432`) and record the change — the settings step reads the port from `.env` for exactly this reason.

## Step 2: keep the password in `.env`, wire `DATABASES`
<!-- bite: a3ee2fa6-caf6-4380-8088-d48ef9672eea -->

Django's generated `settings.py` points at SQLite by default and takes its database as a dict, not a URL — there is no `DATABASE_URL` for Django to read unless an extra package translates one, and this subject declines that package. The settings read five separate values from the environment instead. Install the two small packages the step needs, versions unpinned and recorded like everything else:

```bash
python -m pip install "psycopg[binary]" python-dotenv
```

`psycopg` is the driver Django's PostgreSQL backend requires; `python-dotenv` loads the file below. Create `.env` at the project root (and add `.env` to `.gitignore` if the file exists without it — the values are never committed):

```text
# .env — never commit this file
POSTGRES_DB=mama_put
POSTGRES_USER=postgres
POSTGRES_PASSWORD=mamaput
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

And `.env.example` beside it, the same keys with fake values, committed so a teammate knows what to create. At the top of `mama_put_api/settings.py`, before the values are read:

```python
import os

from dotenv import load_dotenv

load_dotenv()
```

Then replace the generated `DATABASES` dict (the SQLite block) with:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": os.environ["POSTGRES_PORT"],
    }
}
```

`os.environ[...]` with brackets, not `.get(...)`: a missing setting should stop startup loudly at the first database touch, not fall back to a default database nobody chose. Production settings get checked properly, all at once, in Production Config and Docker 1; here the requirement is only that no credential lives in code.

**Done when** `.env` exists uncommitted, `settings.py` names no password, and `python manage.py check` still passes (it does not connect yet — the check that connects is `migrate`, next-but-one).

## Step 3: the models proper
<!-- bite: d55b0bc6-21a9-4148-819d-5e57035f21fc -->

Replace the placeholder `menu/models.py` (`startapp` comments only, deliberately empty since Structuring):

```python
from django.db import models


class Dish(models.Model):
    name = models.CharField(max_length=80)
    price_naira = models.IntegerField()
    available = models.BooleanField(default=True)
    portions_left = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price_naira__gt=0), name="dishes_price_positive"
            ),
            models.CheckConstraint(
                condition=models.Q(portions_left__gte=0),
                name="dishes_portions_nonnegative",
            ),
            models.CheckConstraint(
                condition=~models.Q(name=""), name="dishes_name_nonempty"
            ),
        ]

    def __str__(self):
        return self.name
```

Create `orders/models.py` — the app folder and its `INSTALLED_APPS` entry already exist from Errors 1:

```python
from django.db import models

from menu.models import Dish


class Order(models.Model):
    dish = models.ForeignKey(Dish, on_delete=models.PROTECT, related_name="orders")
    quantity = models.IntegerField()
    total_naira = models.IntegerField()
    status = models.CharField(
        max_length=20,
        default="pending",
        choices=[
            ("pending", "Pending"),
            ("ready", "Ready"),
            ("collected", "Collected"),
        ],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1) & models.Q(quantity__lte=20),
                name="orders_quantity_range",
            ),
            models.CheckConstraint(
                condition=models.Q(total_naira__gt=0), name="orders_total_positive"
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["pending", "ready", "collected"]),
                name="orders_status_known",
            ),
        ]

    def __str__(self):
        return f"Order {self.pk} ({self.quantity} x dish {self.dish_id})"
```

Read the choices as the table's contract. `portions_left` arrives on the model from the first migration — the in-memory dictionaries gain the field in the next lesson, when the Postgres repository lands, exactly as the siblings' tables led their in-memory shapes. The three `Dish` constraints repeat, at the database, rules the door and services already state: that repetition is deliberate, because the database refuses a negative price even from a future caller that skips every layer above it. `PROTECT` is the foreign key's refusal policy: deleting a dish that has orders fails instead of cascading the orders away — Data with PostgreSQL 2 translates that refusal into the API's conflict problem.

**Done when** both model files exist, `python manage.py check` reports no issues, and no table exists yet — models without migrations change nothing.

## Step 4: generate, read, migrate
<!-- bite: a89999c1-e478-49c0-b29c-247b28981e95 -->

```bash
python manage.py makemigrations menu orders
python manage.py makemigrations --check --dry-run
```

The first command writes `menu/migrations/0001_initial.py` and `orders/migrations/0001_initial.py`. The second is the audit habit: it exits non-zero if the models changed without a new migration, which is how "I edited the model and forgot" gets caught in review instead of production. Now the discipline that replaces hand-derivation — **open both generated files and read them before running anything**. The operations blocks should say, in the generator's Python (labelled shape: exact serialisation is generator output, and the live check verifies it verbatim on the recorded pin):

```python
# menu/migrations/0001_initial.py — operations, trimmed to what matters
operations = [
    migrations.CreateModel(
        name="Dish",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=80)),
            ("price_naira", models.IntegerField()),
            ("available", models.BooleanField(default=True)),
            ("portions_left", models.IntegerField(default=0)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
        ],
        options={
            "constraints": [
                models.CheckConstraint(condition=models.Q(price_naira__gt=0), name="dishes_price_positive"),
                # ...the other two Dish constraints, as written in the model...
            ],
        },
    ),
]
```

```python
# orders/migrations/0001_initial.py — note the dependency, and PROTECT
dependencies = [
    ("menu", "0001_initial"),
]

operations = [
    migrations.CreateModel(
        name="Order",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("dish", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="orders", to="menu.dish")),
            ("quantity", models.IntegerField()),
            ("total_naira", models.IntegerField()),
            ("status", models.CharField(choices=[...], default="pending", max_length=20)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
        ],
        options={"constraints": [...]},
    ),
]
```

Three things to confirm with your eyes before applying: the orders migration **depends on** `("menu", "0001_initial")`, because its foreign key points at a table that must exist first; the delete rule reads `PROTECT`, not the cascade default a rename-happy generator might otherwise produce; and no operation says `DeleteModel` or `RemoveField` — a first migration that drops anything is a generator misreading, stopped here, while it is still a deletable file. For the SQL itself, `python manage.py sqlmigrate menu 0001` prints the statements without running them.

Only then:

```bash
python manage.py migrate
```

`migrate` applies menu 0001, then orders 0001 — and the generated apps' own migrations (`auth`, `contenttypes`) that `INSTALLED_APPS` already carried, recorded in the same history table, harmless and expected. Verify with the database's own eyes:

```bash
docker exec mama-put-db psql -U postgres -d mama_put -c "\d dishes"
docker exec mama-put-db psql -U postgres -d mama_put -c "SELECT app, name FROM django_migrations ORDER BY id;"
```

Run `migrate` a second time and predict before looking: nothing is applied, because both 0001s are recorded. The golden rule from the siblings applies unchanged: **never edit a migration that has run anywhere else.** To change a shape, write the next migration (`makemigrations` again) — editing `0001` puts your database and a teammate's out of step with no record of why.

![Django migrations in this subject: the Dish and Order models are the source, makemigrations derives menu 0001 and orders 0001 from them, the generated files are read before anything runs, migrate applies them in dependency order and records both in django_migrations, and a second migrate run applies nothing](../../../images/django2-migrations.svg)

**Done when** both migration files were read before applying, `\d dishes` shows the five columns and the constraints, `django_migrations` lists both 0001s, and a second `migrate` applies nothing.

## Step 5: seed the menu through the ORM
<!-- bite: 575f7694-e2db-430c-bae6-210e99f6e361 -->

The tables exist and are empty; the app still ignores them. Seed three dishes through the model — a development ritual, not a migration (data that only some environments want never belongs in a migration file):

```bash
python manage.py shell
```

```python
from menu.models import Dish

Dish.objects.get_or_create(
    name="Jollof rice",
    defaults={"price_naira": 1500, "available": True, "portions_left": 40},
)
Dish.objects.get_or_create(
    name="Beans and plantain",
    defaults={"price_naira": 1200, "available": True, "portions_left": 25},
)
Dish.objects.get_or_create(
    name="Pounded yam and egusi",
    defaults={"price_naira": 2500, "available": False, "portions_left": 0},
)
Dish.objects.count()
# 3
```

`get_or_create` keyed on the name makes a second run insert nothing — predict the count stays 3 before re-running. The third seeded dish is Mama's pounded yam, unavailable today: a row the menu API will list at `available=false` once the repository swaps, and a finished dish for the orders rules later. Note the seed names differ from the in-memory tray's third dish (Suya): both trays are development data, and the Postgres one is now the one that will survive restarts.

**Done when** the shell count is 3, a second identical seeding leaves it at 3, and restarting the dev server changes nothing in the database — while `GET /menu` still answers the in-memory seed, because wiring is untouched until the next lesson.

## Counting again: tables are not pairs
<!-- bite: 92a18138-62f6-4103-93e0-11366d77ce18 -->

$\text{new pairs} = 0$ (tables, migrations and seeds answer no (method, path) pair). $\text{public} = 7 + 0$ (put the values in). $\text{pin} = 7 + 0 + 0$ (put the values in). $\text{pin} = 7$ (add).

**Answer: 7, unchanged — 7 public + 0 login + 0 permission.** The database now holds the menu and the API still serves the in-memory tray: the count counts answers, and no answer changed.

## Worked example 1: why menu migrates before orders
<!-- bite: 47739c84-3983-43fc-9ab8-a55639ec75f7 -->

**What we know.** Two fresh 0001 migrations, an empty `django_migrations` table, and `orders` depending on `("menu", "0001_initial")`. **What we want.** The application order, and what a second run does.

1. `migrate` reads the dependency graph across apps, not directory order. `orders.0001` declares that `menu.0001` must run first, because `CreateModel("Order")` creates a foreign key to `menu_dish`, which does not exist until menu's `CreateModel("Dish")` has run.
2. Menu 0001 applies; its row is inserted into `django_migrations`. Orders 0001 applies against the now-existing table; its row follows.
3. The generated apps' migrations interleave by their own recorded dependencies — expected, and visible in the same history listing.
4. A second `migrate` finds every migration recorded and applies nothing. The history table, not the files' timestamps, is the memory.

**Answer: menu before orders, by declared dependency; second run a no-op.** Reverse the two files by hand and the orders migration fails on a missing table — which is precisely the failure the dependency declaration exists to prevent.

## Worked example 2: the database refuses what the door would have caught
<!-- bite: 6abb5f9d-b494-4eeb-983c-17466234a97b -->

**What we know.** The migrated tables, and a shell session bypassing every layer above the database. **What we want.** The outcome of a direct write with `price_naira` of −100, and why the layering holds anyway.

1. `Dish.objects.create(name="Test", price_naira=-100)` skips the door, the view and the service — the shell talks to the model directly.
2. The ORM builds an `INSERT` with the value −100 as a bound parameter; the parameterisation is its own lesson's subject, but the value arriving is beside the point here.
3. The `dishes_price_positive` check constraint evaluates `price_naira > 0`, gets false, and PostgreSQL refuses the row. Django surfaces the refusal as an integrity error in the shell.

**Answer: refused, at the last layer, with no dish stored.** The door's 400 is the *kind* refusal a client understands; the constraint is the refusal that holds even when a bug, a shell session or a future job bypasses the door. Both state the same rule; only one of them can be talked around.

## The Python in this lesson
<!-- bite: 0b4e6323-464a-4e05-bd79-69d1e0cd494c -->

1. **`models.CheckConstraint(condition=models.Q(...), name=...)`**: A rule declared on the model that the migration turns into a database `CHECK`. `Q` objects compose with `&`, `|` and `~` — the quantity range and the non-empty name use all three shapes across the two models.
2. **`on_delete=models.PROTECT`**: The foreign key's refusal policy. Deleting a referenced dish fails named, instead of the default cascade silently deleting its orders.
3. **`auto_now_add=True`**: Django stamps `created_at` at insert time from the application side. The column is `NOT NULL` with no database default — one more reason the migration, not hand SQL, owns the shape.
4. **`load_dotenv()` at the top of settings**: Settings is code that runs at import; loading `.env` there, before any value is read, makes the five `POSTGRES_*` keys available without framework help. (Spelling as written; the live check confirms the import on the recorded pin.)
5. **`Dish.objects.get_or_create(name=..., defaults={...})`**: Look up by the natural key, create with the rest only if absent. Re-running the seed is a no-op by construction, not by a count check.

## Common pitfalls
<!-- bite: 1d701a50-9273-42b3-ad07-1a1f6fbad9db -->

1. **Editing an applied migration.** `0001` is history. A shape change is a new migration from `makemigrations`, however small — editing the file desynchronises every database that already ran it.
2. **Applying without reading.** The generator's misread (a rename seen as drop-and-create) is only catchable while the change is a file. Read the operations, confirm the dependency and `PROTECT`, then migrate.
3. **Expecting Django to read `DATABASE_URL`.** The generated settings take five separate keys. A single URL variable is ignored silently until the first connection fails — the brackets-read env keys make absence loud instead.
4. **Committing `.env`.** The file is in `.gitignore` or it is an incident. `.env.example` with fake values is what gets committed.
5. **Treating the recorded tag as a subject pin.** The tag in Step 1 is what was recorded while writing. Recording yours and using it consistently is the rule; copying `16-alpine` as doctrine is not.
6. **Seed data inside a migration.** A `RunPython` seed in `0001` ships development rows to every environment forever. Seeds are rituals run by hand; migrations are shape.

## Check your understanding
<!-- bite: 0d531ccd-4ee3-4de8-bf7e-4324f177676b -->

Try each one before you open the answer.

1. <!-- q: mcq id="126c96d9" -->
   Why does `orders.0001` declare a dependency on `("menu", "0001_initial")`?

   - [x] Its foreign key points at the dish table, which only exists after menu 0001 runs
   - [ ] Because migrations always run in alphabetical app order
   - [ ] Because the orders app was created second in Error 1
   - [ ] To make the second `migrate` run apply nothing

   <details><summary>Answer</summary>

   `CreateModel("Order")` creates a column referencing `menu_dish`; the dependency declaration is how the generator records that menu must apply first. Worked example 1 traces the order and the no-op second run.

   </details>

2. <!-- q: mcq id="1674cbdf" -->
   A model field is renamed and the generated migration would drop the old column and create a new one. What is the subject's rule at that moment?

   - [x] Stop and read before applying: apply nothing until the operations say what the rename intended
   - [ ] Run `migrate` quickly, because a rollback can always restore dropped data
   - [ ] Edit the generated file to force a rename operation without reading it
   - [ ] Delete the migration and regenerate from an empty database to be safe

   <details><summary>Answer</summary>

   Read generated migrations before applying them — the standing rule. A misread rename as drop-and-create loses the column's data; reading while it is still a file is the catch. Nothing is applied until the operations are understood.

   </details>

3. <!-- q: exact id="6a5a5f2b" answer="7" -->
   Tables were created, migrations applied and dishes seeded; the app still serves the in-memory tray. No pair changed. The pin was 7 public, 0 login, 0 permission. What is it now?

   <details><summary>Answer</summary>

   7. The database answers no (method, path) pair yet: 7 + 0 + 0 = 7.

   </details>

4. <!-- q: gap id="fb7eb756" answers="before" -->
   The migration discipline is: generate with `makemigrations`, read the files, and only then apply with `migrate` — reading comes ___ anything runs.

   <details><summary>Answer</summary>

   Before. Generated files are read before applying them, every time; that reading is the discipline that replaces deriving the SQL by hand.

   </details>

5. <!-- q: open id="b6a59eeb" -->
   Why does the database carry check constraints that repeat door and service rules?

   <details><summary>Answer</summary>

   The door gives clients a kind 400, but it only guards HTTP callers. A shell session, a future job or a buggy deploy that bypasses the door still meets the constraint, which refuses the write at the last layer. Same rule, two enforcers with different audiences.

   </details>

6. <!-- q: open id="12ef668b" -->
   What is wrong with treating the PostgreSQL tag printed in Step 1 as this subject's pinned version?

   <details><summary>Answer</summary>

   The subject pins no PostgreSQL version; 001's rule is check-current-and-record. `postgres:16-alpine` is the tag recorded while writing — usable as printed, replaceable by the recorded tag of whoever runs it, and never a number to copy as doctrine.

   </details>

## Check your understanding: worked problems
<!-- bite: 52cac3c1-af58-4b0e-a4cf-1a6d6c421974 -->

Work each one before you open the answer.

1. <!-- q: exact id="e62913e6" answer="2" -->
   `django_migrations` after the first `migrate`: counting only this project's two apps, how many 0001 rows were recorded?

   <details><summary>Answer</summary>

   2. One for `menu.0001_initial`, one for `orders.0001_initial`, applied in dependency order. The generated apps' own rows are separate and expected.

   </details>

2. <!-- q: exact id="0f63b3cb" answer="3" -->
   The seed shell runs twice with the same three `get_or_create` calls. How many dish rows exist after the second run?

   <details><summary>Answer</summary>

   3. `get_or_create` keyed on name finds each existing row the second time and creates nothing — the count is unchanged by construction.

   </details>

3. <!-- q: exact id="242b4239" answer="0" -->
   In the shell, `Dish.objects.create(name="Test", price_naira=-100)` is attempted. How many rows does the database store for it?

   <details><summary>Answer</summary>

   0. The `dishes_price_positive` constraint refuses the insert and Django raises an integrity error — worked example 2.

   </details>

4. <!-- q: exact id="fc0293d6" answer="7" -->
   From the pin 7 = 7 public + 0 login + 0 permission, two tables are migrated and seeded with no route added, removed or re-gated. What is the pin?

   <details><summary>Answer</summary>

   7. Tables answer no pair: 7 + 0 + 0 = 7, re-derived here and in the counting bite.

   </details>

## Practice — independent task
<!-- bite: 556751ae-3576-4455-9967-9c0a121e1f69 -->

Grow the shape the disciplined way:

1. Add a `description` field to `Dish`: `description = models.CharField(max_length=300, default="")`. Run `makemigrations menu`, read the generated `AddField` operation carefully (existing rows get the default — confirm no operation drops data), then `migrate`.
2. Verify in the shell that the three seeded dishes still exist with empty descriptions, and in `psql` that the column exists.
3. Try the misread on purpose in a scratch copy of the migration file: change the operation to `RemoveField` + `AddField` with a different name, and describe in your notes what data that version would lose. Do not apply it; restore the file.

**Done when** the second migration applied cleanly with all three rows intact, the column is visible in both shell and `psql`, and your notes name the data the scratch version would have destroyed.

## Tradeoffs, limits and extensions
<!-- bite: f3220660-7e77-4f1c-8e36-3f2691b60be2 -->

Django migrations trade hand-derived SQL for a generated record plus a reading habit. The gain is one source of truth — the models the ORM queries from are the models the migrations derive from — and a history table every environment can be rebuilt from. The cost is real: the files are generator dialect, the reading step is human discipline rather than tooling, and a rename misread is caught by eyes, not by a compiler.

Two limits. `migrate` is a development-server command here; production treats migrations as their own deploy step with their own credentials, in Production Config and Docker 2. And constraints declared on models only exist where migrations created them — a database built by any other route (a restored dump, a hand-made table) owes the same checks by its own means. The next lesson connects the app to these tables, where the reading habit meets its first rewrite.

## Your project so far
<!-- bite: fc2e782b-f7ac-40cb-b8e9-6a6186ccaaf2 -->

```text
mama-put-api/
├── .venv/                  ← the project's Python environment (never commit)
├── .env                    ← NEW: POSTGRES_* values (never commit)
├── .env.example            ← NEW: the same keys, fake values (commit this one)
├── manage.py               ← python manage.py runserver / startapp / makemigrations / migrate
├── check_door.py           ← throwaway scratch proof (delete it)
├── tests/
│   ├── test_menu_service.py← 006's fake test, unchanged
│   └── test_orders_service.py← orders kinds over shared menu service (009 practice)
└── mama_put_api/           ← the project package
    ├── settings.py         ← DATABASES now PostgreSQL from .env (load_dotenv at top)
    ├── middleware.py       ← RequestId + ErrorHandler + KitchenOnly
    ├── validation.py       ← the door; ValidationFailed is AppError kind invalid
    ├── errors.py           ← kinds + STATUS_FOR_KIND + problem_body
    ├── wiring.py           ← builders still construct the in-memory repositories
    ├── urls.py             ← open_shop envelope + handler404 problem
    └── wsgi.py             ← untouched
menu/                       ← the app, at the project root
    ├── migrations/         ← NEW: 0001_initial (Dish) — generated, read, applied
    ├── urls.py             ← specials, item, collection patterns
    ├── views.py            ← raises only; envelope successes
    ├── services.py         ← raises kinds, no Django imports
    ├── models.py           ← NEW: Dish proper — fields + three check constraints
    └── repositories.py     ← InMemoryMenuRepository (database unused until next lesson)
orders/                     ← app: service + in-memory repository, no route yet
    ├── migrations/         ← NEW: 0001_initial (Order, depends on menu 0001)
    ├── models.py           ← NEW: Order proper — foreign key PROTECT + three constraints
    ├── services.py         ← OrdersService raising kinds
    └── repositories.py     ← InMemoryOrdersRepository

mama-put-db (container)     ← postgres, recorded tag; tables dishes + orders, 3 seeded dishes
```

Pin unchanged: 7 operations, 7 public + 0 login + 0 permission. The database holds the menu; nothing serves from it yet.

## Before moving on
<!-- bite: 74e0afc1-f4e2-4894-9d86-c43e0c355ed8 -->

**Done when** both 0001 files were read before applying, `django_migrations` records them in dependency order, the seed counts 3 twice, the shell's negative-price insert was refused by the constraint, and your notes carry the recorded image tag.

**Next:** [[backend/frameworks/django/02-the-core-backend/012-data-with-postgres-2|012 — Data with PostgreSQL 2: The Pool and a Real Repository]]. One persistent connection per thread instead of a pool object, the menu repository on the ORM behind the same five methods, row mapping in one function, and placeholders that make injection impossible.

## Related
<!-- bite: c890df91-e927-48d9-a321-76de91fbfc44 -->

- [[backend/frameworks/django/02-the-core-backend/010-errors-2|Previous: Errors and Structured Responses 2]]
- [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1 in Flask]] — hand-written SQL migrations where Django generates
- [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1 in Spring Boot]] — Flyway's SQL files and the same never-edit rule
- [[databases/index|Databases]] — what the ORM generates, underneath

## About this lesson
<!-- bite: 170c6381-1cdc-41a3-86e3-9a40d43d82be -->

- **Not run yet:** written from the stub on 2026-12-15, with Django absent on the authoring machine, so `makemigrations` output wording, the generated files' exact serialisation, `sqlmigrate` output, `migrate` application order (including the generated apps), `\d` output, the shell seed and the `psycopg` import are written-not-run and queued on LIVE 171 — recorded pin first. The model and migration shapes printed here were compiled against hand fakes in scratch (field/constraint definitions, dependency order menu-before-orders asserted by `scripts/diagrams/django_batch2.py`), and the equivalent DDL derived from the same model fields — both tables with their checks and the `PROTECT`-equivalent foreign key — was applied verbatim on the locally present, labelled scratch image `postgres:16-alpine` while writing: both tables created, seed inserted, the conditional decrement updated 1 row then 0, the protected delete and both constraint refusals observed. No version is pinned by the subject: the image tag printed is recorded-while-writing, per the stub and index stating none.
- **Level:** Beginner → Intermediate. Part of [[backend/frameworks/django/index|Django]], part 1 of 3 on PostgreSQL. Covers Postgres in a container (tag recorded, not pinned), `.env` credentials and the `DATABASES` dict, the Dish and Order models proper with constraints and a protecting foreign key, `makemigrations`/`migrate` chosen aloud over a hand-SQL runner with read-before-apply discipline, and the pin re-derived unchanged at 7. Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order.
