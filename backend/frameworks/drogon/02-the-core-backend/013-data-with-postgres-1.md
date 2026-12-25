---
id: e148bcdc-ff13-45af-b57d-c85a0789452a
---

# Data with PostgreSQL 1: Tables and Migrations

**A database is a program that stores the app's data on disk so it survives restarts, and a migration is a numbered file that builds its tables the same way on every machine.**

## Before you start
<!-- bite: 3f6327ef-b81a-4714-8b4f-14bc700149d4 -->

You should already have the uniform API from [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]: enveloped successes, problem-shaped failures through the one handler, the pin at $8$ — and every dish still living in the in-memory store's list. You should have Docker running and [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s PostgreSQL image check done, with the exact image reference you pulled recorded in your notes. You should be able to read a simple SQL statement like `SELECT * FROM dishes WHERE id = 1`; if SQL is new, read the first lessons of [[databases/index|Databases]] alongside.

After this lesson you will be able to:

1. Start Postgres in a container and keep its password out of the code and out of git.
2. Write the menu's and orders' tables as numbered migrations whose constraints the database itself enforces.
3. Apply each migration exactly once per database with a small runner, and prove it by running the runner twice.
4. Recount files and migrations, and say which connection the app itself will use from the next lesson — decided out loud, not switched silently.

## What a database is
<!-- bite: 36ff828c-3a53-428c-ae6c-7a411e2c8122 -->

**A database is the app's data living in a program built to keep it safely on disk, shared correctly between every copy of the app.** The in-memory list answers three complaints at once: it vanishes on restart, each running copy disagrees with the others, and two customers can be promised the last plate. PostgreSQL — Postgres, in the short form — stores tables of rows, enforces rules on them itself, and lets many requests read and write at once. This first data lesson builds the tables; the next connects the app to them through the connection approach [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]] already named; the third settles the last plate. Migrations — numbered files, applied once each, in order — are how tables get built identically on your laptop, a test database and production.

## Think of it like this
<!-- bite: a89871ef-1100-4863-8279-0d8211eb82e4 -->

Up to now Mama has kept the menu in her head. It works until she sleeps (a restart), or her sister opens a second stand (a second app copy) and neither knows what the other sold. So the menu moves into the big order book that lives at the shop: the database. Everyone reads the same book, everyone writes in it, and the book's own printed rules — prices above zero, orders only for dishes that exist — hold even when a tired hand writes carelessly. Migrations are the numbered pages that built the book's tables, written once and copied so every stand's book is built the same way.

**Where the analogy stops working.** A book serves one writer at a time. Postgres serves thousands of readers and writers together and makes them wait only on the same row at the same moment — the property the last-plate lesson will spend.

## Where we stopped
<!-- bite: 017f5c17-eb34-4be6-bf16-c8f533fa6d47 -->

Errors 2 ended with a uniform API over ephemeral data. Three problems wait in the store: the seed list and every created dish vanish on restart; a second copy of the app would hold a second, disagreeing menu; and nothing stops two customers being sold the last plate of jollof, because the check and the promise are two separate reads. A database answers all three, and because Structuring put the menu behind a store and Wiring put the service behind the holder's interface, the swap ahead touches the store's chair, not the API's shape.

## Terms used in this lesson
<!-- bite: 904553d0-fa6c-468a-a323-1999da4a1735 -->

1. **Table**: Rows sharing the same columns, like a spreadsheet tab. The menu gets `dishes`; orders get `orders` — created now, ahead of their repository, because tables are built by migrations and the last-plate arc will need this one standing.
2. **Constraint**: A rule the database enforces on every write — a price above $0$, a name of $1$ to $80$ characters. The last line of defence when a bug passes the app's own checks.
3. **Foreign key**: A column whose value must match a row elsewhere. `orders.dish_id` referencing `dishes.id` means an order cannot point at a dish that does not exist.
4. **Migration**: A numbered SQL file changing the structure — create a table, add a column. Numbered, ordered, applied exactly once per database, never edited afterwards.
5. **Connection details**: The facts naming where the database is and how to log in — host, port, database, user, password. They carry a secret and therefore never live in committed code.
6. **Migration runner**: The small program that applies pending migration files in order, each in its own transaction, recording each name in a `schema_migrations` table so nothing runs twice.

## Choosing connections and migrations, out loud
<!-- bite: 6692bff5-9945-46d9-90cc-97af343dca27 -->

Two decisions are stated before any SQL, against the alternatives. **First, how the app will talk to Postgres:** [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s reading fragments already named the approach this subject keeps — Drogon's built-in database client (`app().getDbClient()` in the fragments, coroutine calls with `$1`-style placeholders) — so the data arc continues on it, and no second data library is introduced silently. ## Choosing connections: against raw libpq and the ORM first

The decision stands stated; its two named alternatives finish the first half.

Against raw libpq by hand: it is the layer underneath Drogon's client, and writing this arc's repository twice — once raw, once through Drogon — would spend the lessons on plumbing the framework already owns. Against Drogon's ORM objects first: the ORM continues this subject later, after the underneath arc, exactly as the batteries-included rule states — nobody meets the ORM before seeing the SQL it stands on. ## Choosing migrations: a runner, out loud

The connection decision stands made; the migration runner's choice finishes the pair.

**Second, how migrations run:** hand-written numbered SQL files with a small shell runner (step 4), against an external migration tool adopted now. The runner's whole contract — order, exactly-once recording, one transaction per file — is the lesson; a tool would hide precisely those lines. Dropping to shell here is not a library switch: the runner speaks SQL files to `psql`, the app keeps speaking through Drogon's client from [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]], and step 4's About line says which parts were run and which were modelled.

Numbering is this subject's own sequence, derived here: [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]–[[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|lesson 012]] started no migration numbering — there was no database to number against — so the sequence begins with the first two files below, and later lessons continue it.

## Step 1: start Postgres
<!-- bite: 7852370f-2590-47ec-8999-2f5ff7bd8bac -->

This subject pins no PostgreSQL image tag. [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|Lesson 001]]'s record-the-tag check is where the exact image is chosen — pull once, read back what arrived, and write that tag beside the command. First create the two environment files of step 2, so the container's password comes from the file only you keep:

```bash
docker images | grep postgres    # find the tag your lesson-001 check recorded
docker run --name mama-put-db -d \
  --env-file .env \
  -p 5432:5432 postgres:<your-recorded-tag>
docker exec mama-put-db psql --version    # record this output beside the tag
```

## Step 1: why your recorded tag, in your command
<!-- bite: a6ce6b30-906b-46d1-a3b0-ae8f42003720 -->

The container command stands written; the untagged placeholder in it is explained here.

The `<your-recorded-tag>` placeholder is deliberate check-and-record discipline: an untagged `postgres` floats to whatever `latest` means today and silently changes under you tomorrow. Once recorded, the tag is yours to pin everywhere — the command above and your notes. The verification in this lesson's About was run on a labelled scratch image (`postgres:16-alpine`, present on the authoring machine); the lesson itself pins no tag, and the tag you record is the project's starting point. (With Podman, write `podman` for `docker` throughout.) The container starts a database called `mama_put`, listening on port $5432$. No new C++ dependency joins the project in this lesson — Drogon's client arrives with the framework package [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]] recorded, and [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]] connects through it.

**Done when** `psql --version` inside the container prints a version you have written down next to the exact tag.

## Step 2: keep the password out of the code
<!-- bite: fb903d0a-8ab8-4b79-928e-441faa657583 -->

Create `.env` in the project root — your local values, never committed — and `.env.example` beside it, which *is* committed, with fake values so teammates know what to fill in:

```text
# .env (local only — add to .gitignore in this step)
POSTGRES_PASSWORD=change-me
POSTGRES_DB=mama_put
POSTGRES_USER=postgres
```

```text
# .env.example (committed, placeholders only)
POSTGRES_PASSWORD=change-me
POSTGRES_DB=mama_put
POSTGRES_USER=postgres
```

Add `.env` to a new `.gitignore` at the project root (with `build/` beside it — the compiled output was never source). The value `change-me` is a made-up teaching placeholder in both files' examples; your real local `.env` holds your own choice, and production secrets arrive through the deployment arc's own channel, never through a committed file.

## Step 2: who reads .env, stated plainly
<!-- bite: 7f1555b7-dd45-401f-8fbc-a3ea12804e85 -->

Both files stand written and the ignore rule set; the reader of `.env` in this lesson is named here.

Stated plainly: the C++ app does not read `.env` by itself in the chosen shape — no loader is added for that pretence. This lesson's consumer of `.env` is the runner (step 4 sources it in the shell) and Docker's `--env-file` above. [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|Lesson 014]] connects the app through environment variables exported from this same file's values, and says so in the open when it gets there.

**Done when** both files stand with the placeholder password only in `.env.example`'s committed copy, `.gitignore` names `.env`, and a grep of the project source for the password finds it in no `.cpp`, `.h`, `.sql` or build file.

## Step 3: the tables, as migrations
<!-- bite: 894ad87b-a47d-421e-a61c-fbe934585182 -->

Two numbered files in a `db/migrations/` folder at the project root. `db/migrations/001_create_dishes.sql`:

```sql
CREATE TABLE dishes (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          text    NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
    price_naira   integer NOT NULL CHECK (price_naira > 0),
    available     boolean NOT NULL DEFAULT true,
    created_at    timestamptz NOT NULL DEFAULT now()
);
```

`db/migrations/002_create_orders.sql`:

## Step 3: the orders table
<!-- bite: 3c8c59f7-ebe4-4381-b768-baa37528730e -->

The dishes table stands written; the orders table and its foreign key follow.

```sql
CREATE TABLE orders (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dish_id     bigint  NOT NULL REFERENCES dishes (id),
    quantity    integer NOT NULL CHECK (quantity BETWEEN 1 AND 20),
    total_naira integer NOT NULL CHECK (total_naira > 0),
    status      text    NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'ready')),
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX orders_dish_id_idx ON orders (dish_id);
```

Read the constraints as the records' rules restated in the database's own hand — name $1$ to $80$, price above $0$ — plus the two the app cannot state alone: an order's dish must exist (the foreign key), and a quantity is $1$ to $20$ plates with a status the kitchen uses (`pending`, `ready`). `GENERATED ALWAYS AS IDENTITY` makes the database assign ids: inserts omit `id` and the column counts $1, 2, 3 \dots$ for you, the successor of the store's hand-incremented next id. Column names are `snake_case` in the database (`price_naira`) and `camelCase` in the C++ shapes (`priceNaira`) — [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]]'s row mapping translates, stated here so the two spellings never surprise. Statuses beyond the pair are added later by a new migration, never by editing this file. The database's price check says only "above $0$" where [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s parse also caps at $100000$: the parse gives the client the precise message at the door; the check is the last guard if a bug ever skips it — the same layering the sibling subjects keep.

**Done when** both files stand numbered $001$, $002$ in `db/migrations/`, and each constraint can be recited as a sentence.

## Step 4: a small migration runner
<!-- bite: 482413ec-c77f-4a07-bdd2-c708fd2155d0 -->

`db/migrate.sh` applies pending files in filename order, each inside its own transaction together with its `schema_migrations` record — so a database is never left half-migrated, and a recorded file never runs again. It talks to the container's own `psql` (the client [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s image check already proved), sources `.env` for nothing the container does not already hold, and is run deliberately by hand — never automatically at app startup, where two copies starting together would race the same files:

```bash
#!/usr/bin/env bash
# db/migrate.sh — run from the project root:  bash db/migrate.sh
set -euo pipefail

DB=mama_put
PSQL=(docker exec -i mama-put-db psql -U postgres -d "$DB" -v ON_ERROR_STOP=1)

"${PSQL[@]}" -c "CREATE TABLE IF NOT EXISTS schema_migrations (
    name text PRIMARY KEY,
    applied_at timestamptz NOT NULL DEFAULT now())"

applied=$("${PSQL[@]}" -t -A -c "SELECT name FROM schema_migrations")

for file in db/migrations/*.sql; do
    name=$(basename "$file")
    case $'\n'"$applied"$'\n' in
        *$'\n'"$name"$'\n'*) continue ;;
    esac
    {
        cat "$file"
        printf "INSERT INTO schema_migrations (name) VALUES ('%s');\n" "$name"
    } | "${PSQL[@]}" --single-transaction
    echo "applied $name"
done
```

## Step 4: reading the runner's contract
<!-- bite: 86b91745-17e6-466f-8473-5d5464e2a009 -->

The runner stands written; its exactly-once contract is read line by line here.

Read the contract line by line: the bookkeeping table first; the applied names read back into one list the `case` test skips against; each pending file streamed to `psql` with its recording `INSERT` appended, under `--single-transaction` so table change and history row commit together or not at all. The filename interpolation is safe here precisely because the names are this project's own numbered files — [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]]'s placeholder discipline ($1 parameters, never text-built SQL) governs *data* values, and step 5's probes show the SQL text itself is ours alone. Application is deliberate: `bash db/migrate.sh` from the project root is the whole ceremony. The paths and the shell list handling are written-not-run shapes on LIVE entry 172; the SQL files they carry were run verbatim (see About).

**Done when** the runner stands as printed, `bash -n db/migrate.sh` parses it, and startup of the app is untouched — it still answers from memory, exactly as [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]] left it.

## Step 5: run it, prove it, seed it
<!-- bite: e62a8177-5d11-4c07-bb3b-eb37249ada0a -->

```bash
bash db/migrate.sh
bash db/migrate.sh
```

The first run prints `applied 001_create_dishes.sql` and `applied 002_create_orders.sql`; the second prints neither — $2$ applied, then $0$ new, the exactly-once promise in counts. Seed the development menu by hand through the container's own client:

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put <<'SQL'
INSERT INTO dishes (name, price_naira, available) VALUES
  ('Jollof rice', 1500, true),
  ('Beans and plantain', 1200, true),
  ('Pounded yam and egusi', 2500, false);
SELECT id, name, price_naira, available FROM dishes ORDER BY id;
SQL
```

Three rows answer with ids $1$, $2$, $3$ — the database's identity counting where the store's hand counter used to. Then prove the constraints bite, one refusal each (dishes stay $3$ throughout):

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put -c \
  "INSERT INTO dishes (name, price_naira) VALUES ('Bad', 0);"
docker exec -i mama-put-db psql -U postgres -d mama_put -c \
  "INSERT INTO orders (dish_id, quantity, total_naira) VALUES (99, 1, 1500);"
```

## Step 5: the probes refuse
<!-- bite: 393c5174-d262-4d71-a0a1-adf314da8f1e -->

The runner and the seed stand proven; the two refusal probes finish the step.

The first is refused by the price check (`dishes_price_naira_check`), the second by the foreign key (`orders_dish_id_fkey`) — the database enforcing, unprompted, two of the rules the app also states. (These exact statements, with the $81$-character name and $21$-plate probes of worked example 2, were run verbatim on the labelled scratch PostgreSQL while writing; see About. The identity values a failed insert consumes are the database's own bookkeeping and no lesson counts on them.)

**Done when** the second migrate run applies $0$ files, the seed select shows $3$ dishes with ids $1$–$3$, and both refusal probes fail with the database's constraint named.

## Seeing the migration runner
<!-- bite: 2a2fe58a-678a-411a-a05c-495f53046bc7 -->

The runner's whole contract in one picture: files in order, each applied once inside its transaction, the second run a no-op — then the seed.

![The migration runner on a fresh database: 001_create_dishes.sql and 002_create_orders.sql stand in the migrations folder, the first migrate run applies 2 files recording 2 rows in schema migrations, the second run applies 0 new files, and seed inserts follow storing 3 dishes with ids 1, 2, 3 for a next identity of 4, while the app still answers from memory](../../../images/drogon2-migrations-run.svg)

## Worked example 1: counting files and migrations
<!-- bite: b2e71e03-2050-42d9-a1fa-0a3d07e2677b -->

Main-track files, counted the [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]] way (every committed path in the tree; the local `.env` excluded, the test file included as [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|lesson 007]] counted it):

$$\begin{aligned}
\text{files before} &= 18 &&\text{after the errors arc, lessons 007--012 counted aloud} \\
\text{files after} &= 18 + 5 &&\text{runner, 2 SQL files, .env.example, .gitignore} \\
\text{files} &= \mathbf{23} &&\text{twenty-three committed files on the main track} \\
\text{migrations applied, run 1} &= \mathbf{2} &&\text{001 and 002} \\
\text{migrations applied, run 2} &= \mathbf{0} &&\text{both already recorded}
\end{aligned}$$

Operations, as ever, are untouched by files: $1 + 1 + 2 + 1 + 3 = 8$, still $5$ reads and $3$ writes. The two counts answer different questions — where files live ($23$) against what the app answers ($8$) — [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]]'s standing warning, now with SQL in the file column.

## Worked example 2: four refusals and one acceptance
<!-- bite: c7b8d466-ac4f-41f0-ab6f-c5a4c573c91b -->

Judge each write against the constraints as the database judges them:

1. Dish at price $0$ — `price_naira > 0` fails (`dishes_price_naira_check`). Refused; dishes stay $3$.
2. Dish with an $81$-character name — `length(name) BETWEEN 1 AND 80` fails (`dishes_name_check`). Refused.
3. Order for dish $99$ — no such `dishes.id`. The foreign key (`orders_dish_id_fkey`) refuses; orders stay $0$.
4. Order of $21$ plates for dish $2$ — quantity $21 > 20$ fails (`orders_quantity_check`). Refused.
5. Order of $2$ plates of dish $2$ at $2400$ naira, status omitted — every constraint passes, the default fills `pending`. Accepted: orders $0 \to 1$.

Four refusals by four different constraints, one acceptance by defaults — the database reading the same rule sentences the app states, in its own voice. All five were executed verbatim against the scratch database while writing (About); the accepted order's identity value is not counted anywhere, because failed inserts consume sequence values the database does not give back.

## Seeing the constraints
<!-- bite: de90a897-6583-484e-a2e8-a1d20f6823b3 -->

The two tables and their enforced sentences, with the seed that satisfies them.

![Tables with constraints the database enforces itself: dishes with 5 columns carrying name length 1 to 80 and price above 0 with available defaulting true, orders with 6 columns carrying a dish that must exist with quantity 1 to 20 and status pending or ready, 4 refusal probes (price 0, long name, dish 99, 21 plates) each refused by its named constraint, and the seed storing dishes 1, 2, 3 while dishes stay 3 after the refusals](../../../images/drogon2-constraints-seed.svg)

## Worked example 3: what the second run proves, and the pin
<!-- bite: ef3faf92-63d6-4f1d-9086-362966855ff4 -->

After step 5, `schema_migrations` holds exactly $2$ rows: `001_create_dishes.sql` and `002_create_orders.sql`. The runner's skip set is those $2$ names; the folder offers the same $2$ files; $2 - 2 = 0$ pending. Seed counts alongside: dishes $3$ rows, orders $0$ rows (before worked example 2's acceptance probe), next dish identity $4$. When a third file appears in a later lesson, the arithmetic is the same shape: pending $=$ files $-$ recorded $= 3 - 2 = 1$, exactly the new one applied. Exactly-once is not a hope about the runner; it is this subtraction, run every time.

The pin, re-derived beside it, since this arc changes storage and must prove it changed no answer:

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$; two SQL files and a shell runner declare $0$ pairs. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations, plus } 0 \text{ from the database}
\end{aligned}$$

Classification carried whole: $5$ reads $+$ $3$ writes $= 8$; $6 \times 200$, $1 \times 201$, $1 \times 204$ by success status.

## The SQL in this lesson
<!-- bite: b4d77a3b-264c-4b45-b1ef-672bb3ca2d3a -->

1. **`GENERATED ALWAYS AS IDENTITY`**: The database assigns the id from its own sequence; inserts never supply it. The store's `nextId_` counter retires into this clause — [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]]'s repository will read ids back, never invent them.
2. **`CHECK` constraints**: `price_naira > 0` and `length(name) BETWEEN 1 AND 80` are sentences the database evaluates on every write. A failed check refuses the whole statement, naming the constraint (`dishes_price_naira_check` in the scratch run's errors).
3. **`REFERENCES dishes (id)`**: The foreign key inline — `dish_id` may only hold a `dishes.id` that exists. Deleting a referenced dish is refused by the same mechanism.
4. **`DEFAULT now()` and column defaults**: `created_at` fills itself, `available` defaults `true`, `status` defaults `'pending'`. Defaults are where the schema states the common case so inserts stay short.
5. **`--single-transaction` in the runner**: Each file's statements and its recording insert commit together. A crash mid-file leaves neither half a table nor a history row claiming a migration that never built — the exactly-once promise is this flag plus the `schema_migrations` insert, nothing more mystical.

## Common pitfalls and traps
<!-- bite: 85690bb4-e007-4743-9cb4-db3dd8893137 -->

1. **Editing an applied migration.** Changing `001` after any database ran it makes that database's history a lie: fresh databases build different tables from the same folder. Migrations are append-only; fixes are new numbered files.
2. **Committing the password.** The real `.env` in git, a screenshot of its contents, the container command with the secret inline in a committed script — each writes the secret into history where removal is archaeology. `change-me` placeholders in `.env.example`, your own values in the ignored `.env`, rotate on any leak.
3. **Running `postgres` untagged forever.** Floating `latest` changes beneath a working setup. Record the tag from [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s check, pin it in your commands, and upgrade on purpose.
## Common pitfalls and traps: continued
<!-- bite: 4438bce5-c4a4-4113-946d-995eb30e3388 -->

The remaining pitfalls, numbering on from the first half.

4. **Letting the app migrate itself at startup.** Two copies starting together would race the same files. Apply migrations as a deliberate command, never as a side effect of `run()`.
5. **Seeding twice.** The seed insert has no uniqueness to lean on: run it again and the menu doubles to $6$ dishes with duplicated names. Seed once per fresh database (drop and recreate the container to reset), and count the select before believing it.
6. **Expecting the app to notice the tables.** Nothing reads `dishes` yet — the store still serves the menu from memory, and the app answers exactly as before. A database the app ignores is scaffolding with a purpose, not a broken wire.

## Check your understanding
<!-- bite: 5a67b11f-388a-497f-90ca-77d5bdadaecd -->

Try each one before you open the answer.

1. <!-- q: mcq id="df7f80dc" -->
   The editing rule for `001_create_dishes.sql`, after a database has applied it?

   - [ ] Fix the typo in place; the runner re-reads files
   - [x] Leave it untouched forever; changes arrive as new numbered files
   - [ ] Delete its row from `schema_migrations` and re-run

   <details><summary>Answer</summary>

   Untouched. Applied migrations are history other databases share; editing forks reality between databases that ran the old file and databases that run the new one.

   </details>

2. <!-- q: exact id="b867df46" answer="2" -->
   A fresh database meets `001` and `002` for the first time. How many files does the first migrate run apply?

   <details><summary>Answer</summary>

   $2$ — `001_create_dishes.sql` then `002_create_orders.sql`, each recorded as its transaction commits.

   </details>

3. <!-- q: gap id="fcb1c199" answers=".env.example" -->
   The committed file holding placeholder values, so teammates know what to fill in, is called `___`.

   <details><summary>Answer</summary>

   `.env.example`. Its password is the fake `change-me`; the real values live only in the gitignored `.env`.

   </details>

4. <!-- q: mcq id="0535c820" -->
   An order insert names dish $99$ with quantity $1$. Which constraint refuses it?

   - [ ] The quantity check
   - [ ] The status check
   - [x] The foreign key: $99$ is not a `dishes.id`

   <details><summary>Answer</summary>

   The foreign key. Quantity and status are innocent; the referenced dish simply does not exist — worked example 2's third refusal.

   </details>

5. <!-- q: open id="e6d287ed" -->
   Why does the runner record each migration inside the same transaction that applies it?

   <details><summary>Answer</summary>

   Atomicity: the table change and its history row commit together or not at all. A crash between them would otherwise leave either a built table the runner thinks is unbuilt (re-run fails on the existing table) or a recorded migration that never built (schema silently missing). One transaction makes both drafts impossible.

   </details>

6. <!-- q: exact id="991630ba" answer="23" -->
   The main track held $18$ files before the data arc. The runner, $2$ SQL files, `.env.example` and `.gitignore` join it. How many files now?

   <details><summary>Answer</summary>

   $18 + 5 = 23$ files — worked example 1's count. (Operations stay $8$; files and operations answer different questions.)

   </details>

## Check your understanding: worked problems
<!-- bite: a30dfb59-a0bf-44ac-91d6-69b6f703bbb8 -->

1. <!-- q: exact id="82e1b09e" answer="0" -->
   The runner has just applied `001` and `002`. Without adding files, how many migrations does an immediate second run apply?

   <details><summary>Answer</summary>

   $0$ — pending $=$ files $-$ recorded $= 2 - 2 = 0$. Exactly-once is subtraction.

   </details>

2. <!-- q: exact id="3c378b96" answer="1" -->
   A later lesson adds one migration file. Before it runs, $3$ files stand against $2$ recorded. How many does the runner apply?

   <details><summary>Answer</summary>

   $1$: the new file only. The recorded $2$ are skipped by name, whatever their age.

   </details>

3. <!-- q: exact id="e743b932" answer="4" -->
   The seed inserts $3$ dishes into a fresh table. What is the next identity the database will assign?

   <details><summary>Answer</summary>

   $4$ — ids $1$, $2$, $3$ spent by the seed, exactly where the in-memory store's `nextId_` once stood at [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|lesson 006]].

   </details>

4. <!-- q: open id="356d2075" -->
   A dish insert names price $0$ and an order insert names dish $99$ in the same minute. Name each refusing constraint, and say what the dish count and order count are afterwards.

   <details><summary>Answer</summary>

   The price check (`dishes_price_naira_check`) refuses the dish; the foreign key (`orders_dish_id_fkey`) refuses the order. Dishes stay $3$, orders stay $0$ — both statements failed whole, nothing partially written.

   </details>

## Practice — independent task
<!-- bite: e649b67f-71f3-497a-bf8d-55ff914fae85 -->

1. Prove the append-only rule on a scratch copy: write `003` as a new migration adding an optional `description` column (at most $300$ characters by check), run the runner twice, and record $1$ applied then $0$ — then delete `003` and its record from your *scratch* database only, explaining in one sentence why the real `001` can never receive the same treatment.
2. Seed, then count: run the seed select and the orders count, and write both numbers ($3$ dishes, $0$ orders before any probe acceptance) beside the refusal probes' outcomes in your notes.

**Done when** two tables stand built by $2$ migrations (plus your scratch-proven $003$ pattern), the second migrate run applies $0$, the seed shows ids $1$–$3$, the price and foreign-key probes refuse by constraint, files recount to $23$ and the pin re-derives to $8$.

## Your project so far
<!-- bite: 973b7cd7-30bd-4c12-adf6-8e90edb333f9 -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds the app and the test target; no new dependency this lesson
├── DECISION-cpp.md             ← lesson 003's decision paragraph, unchanged
├── .gitignore                  ← NEW: .env and build/ never committed
├── .env.example                ← NEW: placeholder settings (committed); .env stays local
└── src/
    ├── main.cpp                ← root: holder, four filters, handlers, listener, run()
    ├── filters/
    │   └── RequestFilters.h    ← RequestId, Logger, ErrorCatch, StaffGuard filters
    ├── shared/
    │   ├── Responses.h         ← every mapping spelled here: dishes, lists, problems
    │   ├── Errors.h            ← ErrorKind (6), AppError, ValidationError, factories
    │   ├── AppServices.h       ← the holder: 1 store, 1 service, install-once
    │   └── Validation.h        ← Issue, Parsed<T>
    └── menu/
        ├── Dish.h              ← Dish (4 fields), NewDish, DishChanges
        ├── MenuStore.h         ← IMenuStore plus MenuStore behind it (still in-memory)
        ├── MenuStore.cpp
        ├── MenuService.h       ← the rules; throws AppError kinds
        ├── MenuService.cpp
        ├── MenuSchemas.h       ← the three descriptions of good input
        ├── MenuSchemas.cpp     ← hand parses, unchanged
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← parse, call, answer through the shared mappings
├── db/
│   ├── migrations/
│   │   ├── 001_create_dishes.sql   ← NEW: dishes, identity id, name/price checks
│   │   └── 002_create_orders.sql   ← NEW: orders, dish foreign key, quantity/status checks
│   └── migrate.sh                  ← NEW: applies pending files once each, in transactions
└── tests/
    └── MenuServiceTest.cpp         ← fake checks, parse checks, throw check, mapping check
```

Twenty-three committed files, two tables standing in Postgres, the app still answering from memory — the database exists, is built reproducibly, and is one repository away from being read.

## Tradeoffs, limits and extensions
<!-- bite: 7294dec2-baf1-49b2-ab3e-b8129263e312 -->

Hand-written numbered SQL with a shell runner was chosen over an external migration tool, because the arc's lessons — constraints, transactions around files, exactly-once bookkeeping — are visible in the runner's own lines, at the cost of owning ordering and recording by hand. The connection decision keeps the app on Drogon's built-in client ([[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s fragments) rather than raw libpq or the ORM, spending the arc's attention on SQL and transactions first; the ORM continues this subject later, after the underneath is seen, and [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]] states what the client swap costs and buys. The untagged-image hole is closed by discipline (record, then pin in your own commands) rather than by a number printed here, because the subject's [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]] pins no tag and a printed guess would be worse than an honest placeholder. The deliberate runner costs one command per database and buys freedom from startup races between copies.

## Before moving on
<!-- bite: 89091285-baad-45ee-b2b6-b2881a5bcae1 -->

Postgres stands with two constrained tables, built by two migrations applied exactly once each, seeded with the menu the store used to hold in memory — $23$ files, pin still $8$. But the app cannot see any of it: every curl still answers from the list, and a dish created through the API still dies with the process. A pooled connection and a real menu repository behind the same service seam are next.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|014 — Data with PostgreSQL 2: The Pool and a Real Repository]]. A connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection.

## Related
<!-- bite: ef42f868-939d-48b8-bb06-4a54412359af -->

- [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2: One Error Handler]] — the uniform API now getting durable data
- [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1 in Express]] — the same tables born through a Node runner
- [[databases/index|Databases]] — the SQL and constraint foundations under both files

## About this lesson
<!-- bite: 1def08de-ccb6-430b-8afe-cf1705735add -->

- **Not run yet (app code):** no real Drogon package exists on the authoring machine, so the container command's `--env-file` handling against your recorded tag, the runner's shell list handling and paths, and the app's continued in-memory answers are what they should do, modelled in `scripts/diagrams/drogon_batch2.py` (migrations run 1: $2$ applied, run 2: $0$; files $18 + 5 = 23$; seed ids $1$–$3$, next $4$; pin $8$), asserted there before drawing, not observed framework behaviour. LIVE entry 172 queues the runner's first live application, its `.env` sourcing spelling, and the tag your lesson-001 record carries.
- **Scratch-verified (SQL):** migrations `001` and `002` exactly as printed, the seed inserts, the price-$0$, $81$-character-name, dish-$99$ and $21$-plate probes, and the conforming acceptance (status defaulting to `pending`, orders $0 \to 1$) were run verbatim on a scratch PostgreSQL while writing (labelled verification image `postgres:16-alpine`, present locally; the lesson pins no tag — see step 1): each refusal named its constraint (`dishes_price_naira_check`, `dishes_name_check`, `orders_dish_id_fkey`, `orders_quantity_check`), dishes stayed $3$ throughout, and `schema_migrations` recorded both files. The scratch container was removed afterwards; no lesson counts on identity values failed inserts consume.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]: Postgres in a container, credentials out of code, constrained tables as migrations.
- **Sources:** this stub's topic list (Postgres in a container, `.env`, tables with constraints, a migration runner), [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]–[[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s recorded-tag discipline and client fragments, and the Express and ASP.NET Core data-1 lessons read for this batch — with Drogon divergences pinned in the open: the app's connection continues on Drogon's built-in client ([[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s approach, no silent library switch; ORM deferred after the SQL arc), migrations run by a deliberate shell runner over `psql` instead of startup migration or an external tool, `.env` read by the runner and Docker rather than by the C++ app, and no image tag pinned where [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]] records none.
