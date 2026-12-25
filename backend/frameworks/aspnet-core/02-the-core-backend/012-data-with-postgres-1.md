---
id: 15bb3271-50a2-4f4d-b19f-19d89ac9fc2a
---

# Data with PostgreSQL 1: Tables and Migrations

**A database is a program that stores the app's data on disk so it survives restarts, and a migration is a numbered file that builds its tables the same way on every machine.**

## Before you start
<!-- bite: d46b8b1a-7a3b-4888-9662-03d7eee4da3d -->

You should have the uniform API from [[backend/frameworks/aspnet-core/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2: One Error Handler]]: enveloped successes, three handler doors, pin at $8$ — and every dish still living in the in-memory store's list. You should have Docker running and the PostgreSQL image check from [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]] done, with the exact image you pulled recorded in your notes. You should be able to read a simple SQL statement like `SELECT * FROM dishes WHERE id = 1`; if SQL is new, read the first lessons of [[databases/index|Databases]] alongside.

After this lesson you will be able to:

1. Start Postgres in a container and keep its password out of the code and out of git.
2. Write the menu's and orders' tables as numbered migrations whose constraints the database itself enforces.
3. Apply each migration exactly once per database with a small runner, and prove it by running the runner twice.

## What a database is
<!-- bite: 72a51738-2b0f-4c58-80e1-18838ffd4e87 -->

**A database is the app's data living in a program built to keep it safely on disk, shared correctly between every copy of the app.** The in-memory list answers three complaints at once: it vanishes on restart, each running copy disagrees with the others, and two customers can be promised the last plate. PostgreSQL — Postgres, in the short form — stores tables of rows, enforces rules on them itself, and lets many requests read and write at once. This first data lesson builds the tables; the next connects the app to them; the third settles the last plate. Migrations — numbered files, applied once each, in order — are how tables get built identically on your laptop, a test database and production.

## Think of it like this
<!-- bite: 2464a279-d137-4334-92ec-ea1b7bb9c2e3 -->

Up to now Mama has kept the menu in her head. It works until she sleeps (a restart), or her sister opens a second stand (a second app copy) and neither knows what the other sold. So the menu moves into the big order book that lives at the shop: the database. Everyone reads the same book, everyone writes in it, and the book's own printed rules — prices above zero, orders only for dishes that exist — hold even when a tired hand writes carelessly. Migrations are the numbered pages that built the book's tables, written once and copied so every stand's book is built the same way.

**Where the analogy stops working.** A book serves one writer at a time. Postgres serves thousands of readers and writers together and makes them wait only on the same row at the same moment — the property the last-plate lesson will spend.

## Where we stopped
<!-- bite: 09005568-0f61-45bd-8b90-a310bba8ca07 -->

Errors 2 ended with a uniform API over ephemeral data. Three problems wait in the store: the seed list and every created dish vanish on restart; a second copy of the app would hold a second, disagreeing menu; and nothing stops two customers being sold the last plate of jollof, because the check and the promise are two separate reads. A database answers all three, and because Structuring put the menu behind `IMenuStore` and Wiring put the service behind a registration, the swap ahead touches the store's chair, not the API's shape.

## Terms used in this lesson
<!-- bite: 437308d9-8cad-4b0d-846c-d967a8a07046 -->

1. **Table**: Rows sharing the same columns, like a spreadsheet tab. The menu gets `dishes`; orders get `orders` — created now, ahead of their feature, because tables are built by migrations and the last-plate arc will need this one standing.
2. **Constraint**: A rule the database enforces on every write — a price above $0$, a name of $1$ to $80$ characters. The last line of defence when a bug passes the app's own checks.
3. **Foreign key**: A column whose value must match a row elsewhere. `orders.dish_id` referencing `dishes.id` means an order cannot point at a dish that does not exist.
4. **Migration**: A numbered SQL file changing the structure — create a table, add a column. Numbered, ordered, applied exactly once per database, never edited afterwards.
5. **Connection string**: The text naming where the database is and how to log in — host, port, database, user, password. It carries a secret and therefore never lives in committed code.
6. **Migration runner**: The small program that applies pending migration files in order, each in its own transaction, recording each name in a `schema_migrations` table so nothing runs twice.

## Choosing how the app talks to Postgres, out loud
<!-- bite: 60a398ac-0954-4b12-9fec-23115e201127 -->

.NET offers three roads to the same tables, and the data arc's order is a decision, stated against its siblings. The main track here is **hand-written SQL**: the runner below speaks Npgsql commands directly, and the next lesson's repository writes its queries by hand too. Against EF Core first: EF's migrations are generated from a model diff and its LINQ queries hide the SQL — precisely the two things this arc exists to reveal before they are automated, the same underneath-first rule the standard states for batteries-included subjects, with EF Core's own lesson waiting later in this subject (016, Data Access). Against raw driver-level code for everything: the runner's handful of commands is fine at that scale, but the repository's row-by-row reader boilerplate is exactly the pain a micro-mapper earns its keep removing, so the repository lesson adopts Dapper for mapping while the SQL stays hand-written. Against a Flyway-style external migration tool, the Spring sibling's answer: Boot hands its subjects that tool pre-wired, while this subject adds no migration-tool dependency to own a forty-line runner whose exactly-once semantics are the lesson. Numbering is this subject's own sequence, derived here: [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]]–[[backend/frameworks/aspnet-core/02-the-core-backend/011-errors-2|lesson 011]] started no migration numbering — there was no database to number against — so the sequence begins with the first two files below, and later lessons continue it.

## Step 1: start Postgres
<!-- bite: d2ee06af-6c01-4536-89d9-a7d21c739cd0 -->

This subject pins no PostgreSQL image tag. [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|Lesson 001]]'s record-the-tag check is where the exact image is chosen — pull once, read back what arrived, and write that tag beside the command:

```bash
docker images | grep postgres    # find the tag your lesson-001 check recorded
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put \
  -p 5432:5432 postgres:<your-recorded-tag>
docker exec mama-put-db psql --version    # record this output beside the tag
```

The `<your-recorded-tag>` placeholder is deliberate check-and-record discipline: an untagged `postgres` floats to whatever `latest` means today and silently changes under you tomorrow, which is a fine way to discover nothing and a poor way to run a database. Once recorded, the tag is yours to pin everywhere — the command above, your notes, and the live-check entry that verifies this shape. (With Podman, write `podman` for `docker` throughout; everything else is the same.) The container starts a database called `mama_put`, listening on port $5432$. The Npgsql driver package joins the project now, named without a version — the resolved version lands in the project file and is recorded on the live run, never printed as a promise here:

```bash
dotnet add package Npgsql
```

**Done when** `psql --version` inside the container prints a version you have written down next to the exact tag, and the driver package is in the project.

## Step 2: keep the password out of the code
<!-- bite: 1c9690c7-f673-491c-aef5-0c0c866a70de -->

The stub's `.env` promise needs its ASP.NET translation, stated plainly: ASP.NET Core's native configuration does not read `.env` files, and the subject adds no loader package to make it pretend otherwise. The credential lives instead in the framework's own override channel — an environment variable whose double-underscore name maps onto the configuration key the app reads:

```bash
export ConnectionStrings__MamaPut='Host=localhost;Port=5432;Database=mama_put;Username=postgres;Password=mamaput'
```

`builder.Configuration.GetConnectionString("MamaPut")` reads exactly that variable (the `__` stands for the configuration path's colon). Nothing is added to `appsettings.json`, no password is committed, and the export lives in your terminal session only — a second terminal needs its own export, which is the visible price of never writing the secret down. The local password `mamaput` is a teaching value any sibling subject would recognise; production's secret arrives through the host's own store in the deployment arc, never through a file like this one. On Windows the same variable is set from the system environment dialog or `setx` — the key name is the contract, the spelling of the shell is yours.

**Done when** the variable is exported, `appsettings.json` is untouched, and a grep of the project for `mamaput` as a password finds it only in your shell history, never in a file.

## Step 3: the tables, as migrations
<!-- bite: ac5692bf-406f-46f0-a022-bc435e95af21 -->

Two numbered files in a `migrations/` folder at the project root. `001_create_dishes.sql`:

```sql
CREATE TABLE dishes (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          text    NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
    price_naira   integer NOT NULL CHECK (price_naira > 0),
    available     boolean NOT NULL DEFAULT true,
    created_at    timestamptz NOT NULL DEFAULT now()
);
```

`002_create_orders.sql`:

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
```

Read the constraints as the records' rules restated in the database's own hand — name $1$ to $80$, price above $0$ — plus the two the app cannot state alone: an order's dish must exist (the foreign key), and a quantity is $1$ to $20$ plates with a status the kitchen uses (`pending`, `ready`). `GENERATED ALWAYS AS IDENTITY` makes the database assign ids: inserts omit `id` and the column counts $1, 2, 3 \dots$ for you, the successor of the store's hand-incremented next id. Statuses beyond the pair are added later by a new migration, never by editing this file.

**Done when** both files stand numbered $001$, $002$ in `migrations/`, and each constraint can be recited as a sentence.

## Step 4: a small migration runner
<!-- bite: ebf08c86-db67-4d97-bb5d-cf2d7ccd1b10 -->

`Data/MigrationRunner.cs` applies pending files in filename order, each inside its own transaction together with its `schema_migrations` record — so a database is never left half-migrated, and a recorded file never runs again:

```csharp
using Npgsql;

namespace MamaPutApi.Data;

public static class MigrationRunner
{
    public static async Task RunAsync(string connectionString, string folder)
    {
        await using var connection = new NpgsqlConnection(connectionString);
        await connection.OpenAsync();

        await using (var create = new NpgsqlCommand(
            "CREATE TABLE IF NOT EXISTS schema_migrations (" +
            "name text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now())", connection))
        {
            await create.ExecuteNonQueryAsync();
        }

        var applied = new HashSet<string>();
        await using (var read = new NpgsqlCommand("SELECT name FROM schema_migrations", connection))
        await using (var reader = await read.ExecuteReaderAsync())
        {
            while (await reader.ReadAsync())
            {
                applied.Add(reader.GetString(0));
            }
        }

        foreach (var file in Directory.GetFiles(folder, "*.sql").OrderBy(f => f))
        {
            var name = Path.GetFileName(file);
            if (applied.Contains(name))
            {
                continue;
            }

            var sql = await File.ReadAllTextAsync(file);
            await using var tx = await connection.BeginTransactionAsync();
            await using (var apply = new NpgsqlCommand(sql, connection, tx))
            {
                await apply.ExecuteNonQueryAsync();
            }
            await using (var record = new NpgsqlCommand(
                "INSERT INTO schema_migrations (name) VALUES (@name)", connection, tx))
            {
                record.Parameters.AddWithValue("name", name);
                await record.ExecuteNonQueryAsync();
            }
            await tx.CommitAsync();
            Console.WriteLine($"applied {name}");
        }
    }
}
```

Application is deliberate, never automatic at startup — the subject's own later reference lesson warns why startup migration races between instances, and this runner follows that warning from its first day. `Program.cs` gains a migrate mode before anything is built, run from the project folder with the shell variable from step 2 exported:

```csharp
var builder = WebApplication.CreateBuilder(args);

if (args.Contains("--migrate"))
{
    var connectionString = builder.Configuration.GetConnectionString("MamaPut")
        ?? throw new InvalidOperationException("ConnectionStrings__MamaPut is not set.");
    await MamaPutApi.Data.MigrationRunner.RunAsync(
        connectionString, Path.Combine(builder.Environment.ContentRootPath, "migrations"));
    return;
}
```

`dotnet run -- --migrate` is the whole ceremony. The paths, the multi-statement file execution and the transaction wrapping are written-not-run shapes on LIVE 170 — the runner's logic is what is taught, and its first live application is queued there.

**Done when** the runner and the `--migrate` mode stand as printed, and startup without the flag builds the app exactly as before.

## Step 5: run it, prove it, seed it
<!-- bite: 25300b18-376d-433c-a136-d108c79f39bf -->

```bash
dotnet run -- --migrate
dotnet run -- --migrate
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

Three rows answer with ids $1$, $2$, $3$ — the database's identity counting where the store's hand counter used to. Then prove the constraints bite, one refusal each (counts of dishes stay $3$ throughout):

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put -c \
  "INSERT INTO dishes (name, price_naira) VALUES ('Bad', 0);"
docker exec -i mama-put-db psql -U postgres -d mama_put -c \
  "INSERT INTO orders (dish_id, quantity, total_naira) VALUES (99, 1, 1500);"
```

The first is refused by the price check, the second by the foreign key — the database enforcing, unprompted, two of the rules the app also states. (These exact statements were run verbatim on a scratch PostgreSQL while writing; the identity values a failed insert consumes are the database's own bookkeeping and no lesson counts on them.)

**Done when** the second migrate run applies $0$ files, the seed select shows $3$ dishes with ids $1$–$3$, and both refusal probes fail with the database's constraint named.

## Seeing the migration runner
<!-- bite: c0145467-de03-4123-ab48-3ebef5f4ae89 -->

The runner's whole contract in one picture: files in order, each applied once inside its transaction, the second run a no-op — then the seed.

![The migration runner on a fresh database: 001_create_dishes.sql and 002_create_orders.sql stand in the migrations folder, the first migrate run applies 2 files recording 2 rows in schema migrations, the second run applies 0 new files, and seed inserts follow storing 3 dishes with ids 1, 2, 3 for a next identity of 4](../../../images/aspnet2-migrations-run.svg)

## Worked example 1: counting files and migrations
<!-- bite: b8df8437-c223-4b53-9ee6-304d926fd642 -->

Main-track files, counted the lesson-006 way (root, feature, shared; the test project excluded):

$$\begin{aligned}
\text{files before} &= 10 &&\text{after the handler lesson: } 3 + 4 + 3
\\ \text{files after} &= 10 + 1 + 2 &&\text{add the runner and } 2 \text{ SQL files}
\\ \text{files} &= \mathbf{13} &&\text{thirteen files on the main track}
\\ \text{migrations applied, run 1} &= \mathbf{2} &&\text{001 and 002}
\\ \text{migrations applied, run 2} &= \mathbf{0} &&\text{both already recorded}
\end{aligned}$$

Operations, as ever, are untouched by files: $2 + 6 = 8$, still $5$ reads and $3$ writes. The two counts answer different questions — where code lives ($13$ files) against what the app answers ($8$ operations) — [[backend/frameworks/aspnet-core/02-the-core-backend/006-structuring-an-aspnet-core-app|lesson 006]]'s standing warning, now with SQL in the file column.

## Worked example 2: four refusals and one acceptance
<!-- bite: b055fe14-1ec7-4fd9-80bc-4f60761fa6eb -->

Judge each write against the constraints as the database judges them:

1. Dish at price $0$ — `price_naira > 0` fails. Refused; dishes stay $3$.
2. Order for dish $99$ — no such `dishes.id`. The foreign key refuses; orders stay $0$.
3. Order of $21$ plates for dish $2$ — quantity $21 > 20$ fails the check. Refused.
4. Order with status `'served'` — not in (`pending`, `ready`). Refused by the status check.
5. Order of $2$ plates of dish $2$ at $2400$ naira, status omitted — every constraint passes, the default fills `pending`. Accepted: orders $0 \to 1$.

Four refusals by four different constraints, one acceptance by defaults — the database reading the same rule sentences the app states, in its own voice.

## Seeing the constraints
<!-- bite: 96f84769-c130-4307-8108-28dc67201efc -->

The two tables and their enforced sentences, with the seed that satisfies them.

![Tables with constraints the database enforces itself: dishes carry name length 1 to 80 and price above 0 with available defaulting true, orders carry a dish that must exist with quantity 1 to 20 and status pending or ready, the four refusal probes price 0, dish 99, quantity 21 and status served are all refused by the database, and the seed stores dishes 1, 2, 3 for a next identity of 4](../../../images/aspnet2-constraints-seed.svg)

## Worked example 3: what the second run proves
<!-- bite: 5b71f19a-5354-4ffc-9dcf-10c2fe4fcdf4 -->

After step 5, `schema_migrations` holds exactly $2$ rows: `001_create_dishes.sql` and `002_create_orders.sql`. The runner's skip set is those $2$ names; the folder offers the same $2$ files; $2 - 2 = 0$ pending. Seed counts alongside: dishes $3$ rows, orders $0$ rows, next dish identity $4$. When a third file appears in a later lesson, the arithmetic is the same shape: pending $=$ files $-$ recorded $= 3 - 2 = 1$, exactly the new one applied. Exactly-once is not a hope about the runner; it is this subtraction, run every time.

## The SQL in this lesson
<!-- bite: 47617b58-8c38-424a-83fa-ae8b268b605d -->

1. **`GENERATED ALWAYS AS IDENTITY`**: The database assigns the id from its own sequence; inserts never supply it. The store's `_nextId` counter retires into this clause.
2. **`CHECK` constraints**: `price_naira > 0` and `length(name) BETWEEN 1 AND 80` are sentences the database evaluates on every write. A failed check refuses the whole statement, naming the constraint.
3. **`REFERENCES dishes (id)`**: The foreign key inline — `dish_id` may only hold a `dishes.id` that exists. Deleting a referenced dish is refused by the same mechanism.
4. **`DEFAULT now()` and column defaults**: `created_at` fills itself, `available` defaults `true`, `status` defaults `'pending'`. Defaults are where the schema states the common case so inserts stay short.
5. **Parameters in the runner's record insert**: `VALUES (@name)` with `AddWithValue("name", ...)` sends the filename as a value, not as SQL text — the placeholder discipline the repository lesson spends fully, appearing here first.

## Common pitfalls and traps
<!-- bite: 6b48a908-64f2-4247-bb5d-cf2d7ccd1b10 -->

1. **Editing an applied migration.** Changing `001` after any database ran it makes that database's history a lie: the recorded hash of reality diverges from the file, and fresh databases build different tables from the same folder. Migrations are append-only; fixes are new numbered files.
2. **Committing the password.** The connection string in `appsettings.json`, a `.env` committed by habit, a screenshot of the export line — each writes the secret into history where removal is archaeology. The env-var channel and a clean grep are the discipline; rotate the password if it ever lands in a file.
3. **Running `postgres` untagged forever.** Floating `latest` changes beneath a working setup: a pull months later is a different Postgres with no announcement. Record the tag from [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]]'s check, pin it in your commands, and upgrade on purpose.
4. **Letting the app migrate itself at startup.** Two copies starting together would race the same files; the deliberate `--migrate` mode and the subject's later reference lesson say the same thing — apply migrations as a decision, not a side effect.
5. **Seeding twice.** The seed insert has no uniqueness to lean on: run it again and the menu doubles to $6$ dishes with duplicated names. Seed once per fresh database (drop and recreate the container to reset), and count the select before believing it.
6. **Expecting the app to notice the tables.** Nothing reads `dishes` yet — the store still serves the menu from memory, and the app answers exactly as before. A database the app ignores is scaffolding with a purpose, not a broken wire.

## Check your understanding
<!-- bite: c40d2f8c-7805-4a1f-9c19-5c26fc7c597c -->

Try each one before you open the answer.

1. <!-- q: mcq id="5a00cd3b" -->
   The recipe's editing rule for `001_create_dishes.sql`, after a database has applied it?

   - [ ] Fix the typo in place; the runner re-reads files
   - [x] Leave it untouched forever; changes arrive as new numbered files
   - [ ] Delete it from `schema_migrations` and re-run

   <details><summary>Answer</summary>

   Untouched. Applied migrations are history other databases share; editing forks reality between databases that ran the old file and databases that run the new one.

   </details>

2. <!-- q: exact id="0a3f1771" answer="2" -->
   A fresh database meets `001` and `002` for the first time. How many files does the first migrate run apply?

   <details><summary>Answer</summary>

   $2$ — `001_create_dishes.sql` then `002_create_orders.sql`, each recorded as it commits.

   </details>

3. <!-- q: gap id="91d01bc7" answers="ConnectionStrings__MamaPut" -->
   The app reads its connection string from the environment variable named `___`.

   <details><summary>Answer</summary>

   `ConnectionStrings__MamaPut` — the double underscore maps onto the `ConnectionStrings:MamaPut` configuration path the app asks for.

   </details>

4. <!-- q: mcq id="5012759d" -->
   An order insert names dish $99$ with quantity $1$. Which constraint refuses it?

   - [ ] The quantity check
   - [ ] The status check
   - [x] The foreign key: $99$ is not a `dishes.id`

   <details><summary>Answer</summary>

   The foreign key. Quantity and status are innocent; the referenced dish simply does not exist — worked example 2's second refusal.

   </details>

5. <!-- q: open id="d4bc83f3" -->
   Why does the runner record each migration inside the same transaction that applies it?

   <details><summary>Answer</summary>

   Atomicity: the table change and its history row commit together or not at all. A crash between them would otherwise leave either a built table the runner thinks is unbuilt (re-run fails on the existing table) or a recorded migration that never built (schema silently missing). One transaction makes both drafts impossible.

   </details>

6. <!-- q: exact id="9303e2c9" answer="13" -->
   The main track held $10$ files before the data arc. The runner and $2$ SQL files join it. How many files now?

   <details><summary>Answer</summary>

   $10 + 1 + 2 = 13$ files — worked example 1's count. (Operations stay $8$; files and operations answer different questions.)

   </details>

## Check your understanding: worked problems
<!-- bite: 1653dbaf-926d-4d30-a479-7bd4fdd22d4d -->

1. <!-- q: exact id="579bb0df" answer="0" -->
   The runner has just applied `001` and `002`. Without adding files, how many migrations does an immediate second run apply?

   <details><summary>Answer</summary>

   $0$ — pending $=$ files $-$ recorded $= 2 - 2 = 0$. Exactly-once is subtraction.

   </details>

2. <!-- q: exact id="5d590518" answer="1" -->
   Next lesson adds one folder file. Before it runs, $3$ files stand against $2$ recorded. How many does it apply?

   <details><summary>Answer</summary>

   $1$: the new file only. The recorded $2$ are skipped by name, whatever their age.

   </details>

3. <!-- q: exact id="bb29a7bb" answer="4" -->
   The seed inserts $3$ dishes into a fresh table. What is the next identity the database will assign?

   <details><summary>Answer</summary>

   $4$ — ids $1$, $2$, $3$ spent by the seed, the counter's next value $4$ where the in-memory store's `_nextId` once stood.

   </details>

4. <!-- q: open id="47952cef" -->
   A teammate pastes the connection string, password included, into `appsettings.json` "so it works on my machine". Name the two repairs and the standing rule.

   <details><summary>Answer</summary>

   Remove the string (and treat the password in it as compromised history — rotate it, since committed values survive edits), and export `ConnectionStrings__MamaPut` in the shell instead. The rule: secrets arrive through the environment or the host's store, never through a committed file — the `.env` promise kept in this framework's native dress.

   </details>

## Practice — independent task
<!-- bite: 1dc8589d-5389-454a-9df3-80779b933eae -->

1. Prove the append-only rule on a scratch copy: copy `001_create_dishes.sql` to a scratch file with a deliberate typo fixed in the copy only, then explain from the recorded names in `schema_migrations` why the real applied file must stay untouched — and what a `003` file would carry instead if the table truly needed changing.
2. Seed, then count: run the seed select and the orders count, and write both numbers ($3$ dishes, $0$ orders) beside the refuse-probes' outcomes in your notes.

**Done when** two tables stand built by $2$ migrations, the second migrate run applies $0$, the seed shows ids $1$–$3$, the price and foreign-key probes refuse by constraint, and the pin re-derives to $8$ with files at $13$.

## Your project so far
<!-- bite: 3294ceba-d249-49d5-a095-0e8fb77c4360 -->

```text
mama-put-api/
├── <project>.csproj          ← template project file, now holding the Npgsql package
├── Program.cs                ← 4 registrations; --migrate mode before Build();
│                                 UseExceptionHandler() outermost, logger, guard; Run()
├── appsettings.json          ← still untouched: no connection string, no password
├── migrations/
│   ├── 001_create_dishes.sql ← dishes: identity id, name/price checks, availability default
│   └── 002_create_orders.sql ← orders: dish foreign key, quantity and status checks
├── Data/
│   └── MigrationRunner.cs    ← applies pending files once each, in their own transactions
├── Features/
│   └── Menu/
│       ├── Dish.cs           ← records with their 5 described rules
│       ├── MenuStore.cs      ← still serving from memory until the repository lesson
│       ├── MenuService.cs    ← throws AppError kinds, no HTTP anywhere
│       └── MenuEndpoints.cs  ← enveloped successes over the in-memory store
├── Shared/
│   ├── Errors.cs             ← AppErrorKind (6), AppError, and its factories
│   ├── Validation.cs         ← InputProblem, InputValidator
│   └── AppExceptionHandler.cs← the one handler service: three doors
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore plus the specials test, no server
```

Thirteen files on the main track, two tables standing in Postgres, the app still answering from memory — the database exists, is built reproducibly, and is one repository away from being read.

## Tradeoffs, limits and extensions
<!-- bite: edc2f770-e25e-4ddf-8485-3efa304bcb5c -->

Hand-written SQL migrations with a forty-line runner were chosen over EF Core's generated migrations and over an external migration tool, because the arc's lessons — constraints, transactions around files, exactly-once bookkeeping — are visible in the runner's own lines, at the cost of owning ordering and recording by hand. The untagged-image hole is closed by discipline (record, then pin in your own commands) rather than by a number printed here, because the subject's stub and index name no tag and a printed guess would be worse than an honest placeholder. The `--migrate` mode costs one deliberate command per database and buys freedom from startup races between copies.

## Before moving on
<!-- bite: 54cbd631-2e65-4cc2-b34e-beb288df003e -->

Postgres stands with two constrained tables, built by two migrations applied exactly once each, seeded with the menu the store used to hold in memory — $13$ files, pin still $8$. But the app cannot see any of it: every curl still answers from the list, and a dish created through the API still dies with the process. A pooled connection and a real menu repository behind the same service seam are next.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|013 — Data with PostgreSQL 2: The Pool and a Real Repository]]. A connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection.

## Related
<!-- bite: 7c210876-6c31-45b8-9eb8-eb424cbccf78 -->

- [[backend/frameworks/aspnet-core/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2: One Error Handler]] — the uniform API now getting durable data
- [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1 in Spring Boot]] — the same tables born through Flyway instead of a home runner
- [[databases/index|Databases]] — the SQL and constraint foundations under both files

## About this lesson
<!-- bite: 3089b54b-a425-42ab-bcf5-e1c09c997b1c -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the Npgsql package add, the runner's transaction and reader handling, the `--migrate` mode and the configuration variable's spelling are what they should do, modelled in `scripts/diagrams/aspnet_batch2.py` (migrations run 1: $2$ applied, run 2: $0$; files $10 + 1 + 2 = 13$; seed ids $1$–$3$, next $4$; pin $8$) — asserted there before drawing, not observed framework behaviour. LIVE entry 170 queues the SDK, feed and package checks first, then the runner's first live application.
- **Scratch-verified (SQL):** migrations `001` and `002` exactly as printed were applied verbatim on a scratch PostgreSQL (labelled verification image `postgres:16-alpine`, present locally; the lesson pins no tag — see step 1) with the seed inserts: the price-$0$, dish-$99$, quantity-$21$ and status-`served` probes each refused by their named constraint, and a conforming order accepted with the `pending` default.
- **Level:** Intermediate. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: Postgres in a container, credentials out of code, constrained tables as migrations.
- **Sources:** this stub's topic list (Postgres in a container, `.env`, tables with constraints, and a migration runner), the index line for 012, and the Spring Boot and Express data lessons read for this batch — with ASP.NET divergences pinned in the open: no built-in `.env` reading (the configuration env-var channel instead), a home-grown runner over an explicit `--migrate` mode instead of Flyway-at-startup, EF Core deferred to this subject's later Data Access lesson, and no image tag pinned where the stub and index state none.