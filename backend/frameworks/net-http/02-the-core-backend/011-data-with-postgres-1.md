---
id: 8590a402-0e39-429f-a2c1-d9d0a256cbb3
---

# Data with PostgreSQL 1: Tables and Migrations

**A database keeps your app's data safe on disk, outside the program, so it survives restarts and crashes and can be shared by every copy of the app at once.** PostgreSQL ("Postgres") is the one we use. In Go you talk to it through a **driver**, here `pgx`, using a **pool** of open connections, plain SQL with placeholders, and transactions for anything that must happen all together or not at all.

## Before you start
<!-- bite: f897a4eb-fc0d-4af9-bf0e-68068c1563f4 -->

You should have:

1. Finished [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|lesson 7]], so every handler returns an error and every answer is `{ data }` or a problem.
2. Docker or Podman installed, so you can run Postgres without installing it on your computer.
3. Written a `SELECT`, an `INSERT` and an `UPDATE` before. If you haven't, [[databases/index|Databases]] starts from zero.

After this lesson you will be able to:

1. Run Postgres in a container and connect to it from Go with a properly sized pool.
2. Keep the connection string out of the code, and load it for local runs.
3. Write migrations as SQL files, embed them in the program, and run them once each.
4. Query with placeholders, and explain exactly why pasting values into SQL is dangerous.
5. Pass the request's context to every query, and say what that buys you.
6. Use a transaction and a guarded `UPDATE` so the last plate goes to one customer, however many order at once.

## Where we stopped
<!-- bite: 696f6b11-5ea7-45b0-9144-5d13131e1e25 -->

Everything lives in memory. Stop the server and Mama's moi moi is gone, and so is every order. Run two copies behind a load balancer and each has its own menu: the kitchen marks jollof finished on one, and customers on the other keep ordering it.

There's a quieter problem too. Mama doesn't have endless jollof. She cooks 40 plates in the morning, and when they're gone, they're gone. The menu needs a `portionsLeft` count, and when two customers order the very last plate at the same moment, only one of them can get it.

## Think of it like this
<!-- bite: 36e36d3f-c033-40db-8283-505e139c27aa -->

Up to now, Mama has kept the day's orders in her head. When she goes home, they're gone. If her sister helps at a second table, the sister has no idea what Mama promised.

A database is the big notebook on the counter. Everyone writes in the same book, it's still there tomorrow, and when two people reach for the last plate at the same time, the notebook decides who wrote first.

**Where the picture stops working.** A real notebook is in one place. Your database is on another computer (or in a container), and every trip to it takes time and can fail. So your code keeps a few lines to it always open (the pool), and has to be ready for the day the notebook doesn't answer.

## Terms used in this lesson
<!-- bite: 50b2a332-d231-4528-bfe6-0a166620c9c1 -->

1. **Driver**: This is the package that knows how to talk to one kind of database over the network. For Postgres in Go, the best one is `pgx`.
2. **Connection string**: This is one line saying where the database is and how to log in: `postgres://user:password@host:5432/dbname`. It holds a password, so it's a secret.
3. **Connection pool**: This is a set of open connections to the database that requests borrow and give back. Opening a connection is slow, so a pool opens a few and reuses them.
4. **Migration**: This is a numbered file of SQL that changes the database's structure, like creating a table. Migrations run in order, once each, and are never edited after they've run anywhere.
5. **Placeholder**: This is a marker in SQL, like `$1`, where a value goes. The value is sent separately from the SQL, so it can never be read as SQL.
6. **SQL injection**: This is an attack where someone sends text that becomes part of your SQL, so they can read or change data they shouldn't. Placeholders stop it completely.
7. **Transaction**: This is a group of SQL statements that either all happen or none do. It starts with `BEGIN` and ends with `COMMIT` (keep everything) or `ROLLBACK` (undo everything).
8. **Race condition**: This is a bug where the result depends on which of two things happens first, like two requests both seeing "1 plate left".

## What to install
<!-- bite: 4054a6c3-e340-4d03-8d26-db91048e79e9 -->

**Postgres**, in a container:

```bash
docker run --name mama-put-db -d \
  -e POSTGRES_PASSWORD=mamaput -e POSTGRES_DB=mama_put \
  -p 5432:5432 postgres:17
```

(With Podman, write `podman` instead of `docker`.) That starts Postgres in the background with a database called `mama_put` on port 5432. Lesson 28 starts the whole system with one Docker Compose command; for now one container is enough. Next time, start it again with `docker start mama-put-db`.

**The driver**, from the project folder:

```bash
go get github.com/jackc/pgx/v5
```

That one module includes the pool (`pgxpool`) and everything else we use. `go.mod` and `go.sum` update themselves.

**`make`**, to run the project's commands with the settings loaded. Fedora usually has it; if `make --version` fails, `sudo dnf install make`.

## Step 1: keep the password out of the code
<!-- bite: d7423841-0db5-485e-93f7-67b83f736fbd -->

The app needs to know where the database is, and that string has a password in it. It must never be written in the code or committed to git.

Create `.env` in the project root:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5432/mama_put
STAFF_KEY=mama-secret
```

Add `.env` to `.gitignore`. Then create `.env.example`, which **is** committed, so teammates know what to fill in:

```text
DATABASE_URL=postgres://user:password@localhost:5432/mama_put
STAFF_KEY=change-me
```

Go doesn't read `.env` files by itself, and the app shouldn't: in production, settings come from the real environment (lesson 28). For running on your laptop, a **Makefile** loads the file and runs the commands. Create `Makefile` in the project root:

```makefile
-include .env
export

run:
	go run -race ./cmd/api

migrate:
	go run ./cmd/migrate

seed:
	go run ./cmd/migrate -seed

test:
	go test -race ./...

.PHONY: run migrate seed test
```

The lines under each name **must start with a tab**, not spaces. `make` is strict about that, and the error (`missing separator`) doesn't say so clearly.

What it does: `-include .env` reads the settings from `.env` (the `-` means "don't fail if it's missing"), and `export` passes all of them to every command. `make run` now starts the API with `DATABASE_URL` and `STAFF_KEY` set. `.PHONY` tells `make` these are command names, not files to build.

## Step 2: the tables, as migrations
<!-- bite: 1fd0e739-d24a-4882-afbe-dd5818286c7f -->

You could create tables by typing SQL into Postgres by hand. Then your laptop, your teammate's laptop and production would each end up slightly different, and nobody would know how. Migrations fix that: every change to the database's structure is a numbered SQL file in git, and every database runs the same files in the same order.

Make a folder `migrations/` in the project root. `migrations/001_create_dishes.sql`:

```sql
CREATE TABLE dishes (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name          text    NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  price_naira   integer NOT NULL CHECK (price_naira > 0),
  available     boolean NOT NULL DEFAULT true,
  special       boolean NOT NULL DEFAULT false,
  portions_left integer NOT NULL DEFAULT 0 CHECK (portions_left >= 0),
  created_at    timestamptz NOT NULL DEFAULT now()
);
```

`migrations/002_create_orders.sql`:

```sql
CREATE TABLE orders (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  dish_id     bigint  NOT NULL REFERENCES dishes (id),
  quantity    integer NOT NULL CHECK (quantity BETWEEN 1 AND 20),
  total_naira integer NOT NULL CHECK (total_naira > 0),
  status      text    NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending', 'ready', 'collected')),
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX orders_dish_id_idx ON orders (dish_id);
```

A few choices worth seeing:

1. **`GENERATED ALWAYS AS IDENTITY`** makes Postgres choose each new `id`, counting up. No more `nextID` and mutex.
2. **`CHECK` constraints** repeat Mama's rules in the database itself: a price above 0, no negative portions, only three statuses. If a bug in our Go code ever tries to break them, Postgres refuses. The database is the last line of defence, and the only one that holds for every program that ever touches it.
3. **`REFERENCES dishes (id)`** is a **foreign key**: an order can't point at a dish that doesn't exist, and a dish with orders can't be deleted. (Lesson 9's practice deals with what "removing" a dish should then mean.)
4. **`timestamptz`** stores a moment in time, with the time zone handled properly. Always use it, not `timestamp`.
5. **The index on `dish_id`** makes "orders for this dish" fast. Postgres doesn't create indexes for foreign keys by itself.

Now the Go part. We want the migrations **inside** the program, so the program can never be run against the wrong files. Go can do that with `embed`. Create `migrations/migrations.go`, in the same folder as the SQL files:

```go
// Package migrations holds the database migrations, embedded in the program.
package migrations

import "embed"

//go:embed *.sql
var FS embed.FS
```

`//go:embed *.sql` is a **directive**: an instruction to the Go compiler, written as a comment with no space after `//`. It tells the compiler to copy every `.sql` file in this folder into the program, as the variable `FS`. When you build, the SQL is inside the binary; there's no folder to forget to copy onto the server.

## Step 3: a small migration runner
<!-- bite: 39d4d0be-dd54-4e2f-bffa-69584b1f18b0 -->

The runner's job: remember which files have run, and run the rest, in order, each in its own transaction. Make `internal/db/migrate.go`:

```go
package db

import (
	"context"
	"fmt"
	"io/fs"
	"strings"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

const migrateLockID = 7_212_026 // any fixed number; it names the lock

func Migrate(ctx context.Context, pool *pgxpool.Pool, files fs.FS) error {
	conn, err := pool.Acquire(ctx)
	if err != nil {
		return fmt.Errorf("get a connection: %w", err)
	}
	defer conn.Release()

	// Only one migrator at a time, even if two copies of the app start together.
	if _, err := conn.Exec(ctx, "SELECT pg_advisory_lock($1)", migrateLockID); err != nil {
		return fmt.Errorf("take the migration lock: %w", err)
	}
	defer conn.Exec(context.Background(), "SELECT pg_advisory_unlock($1)", migrateLockID)

	if _, err := conn.Exec(ctx, `
		CREATE TABLE IF NOT EXISTS schema_migrations (
			name       text PRIMARY KEY,
			applied_at timestamptz NOT NULL DEFAULT now()
		)`); err != nil {
		return fmt.Errorf("create schema_migrations: %w", err)
	}

	entries, err := fs.ReadDir(files, ".")
	if err != nil {
		return err
	}

	for _, entry := range entries {
		name := entry.Name()
		if !strings.HasSuffix(name, ".sql") {
			continue
		}

		var done bool
		err := conn.QueryRow(ctx,
			"SELECT EXISTS (SELECT 1 FROM schema_migrations WHERE name = $1)", name).Scan(&done)
		if err != nil {
			return err
		}
		if done {
			continue
		}

		sql, err := fs.ReadFile(files, name)
		if err != nil {
			return err
		}

		err = pgx.BeginFunc(ctx, conn, func(tx pgx.Tx) error {
			if _, err := tx.Exec(ctx, string(sql)); err != nil {
				return err
			}
			_, err := tx.Exec(ctx, "INSERT INTO schema_migrations (name) VALUES ($1)", name)
			return err
		})
		if err != nil {
			return fmt.Errorf("migration %s: %w", name, err)
		}
		fmt.Println("applied", name)
	}
	return nil
}
```

Read it top to bottom:

1. **It borrows one connection** from the pool and keeps it for the whole run, because the lock belongs to a connection.
2. **It takes an advisory lock.** That's a lock Postgres keeps for you, named by a number. If two copies of the app run migrations at the same moment (it happens during deploys), the second waits for the first to finish, instead of both trying to create the same table.
3. **It makes `schema_migrations`** if it isn't there: a table with one row per migration that has run.
4. **It lists the files.** `fs.ReadDir` returns them sorted by name, which is why the files start with `001_`, `002_`. Use three digits, so `010` sorts after `009`.
5. **For each file not yet run**, it runs the SQL and records the name, **in one transaction**. If the SQL fails halfway, nothing is recorded and nothing is changed. Fix the file, run again.

The function takes the files as an `fs.FS`, an interface, not the embedded `migrations.FS` directly. A test can pass in a folder of test migrations instead. Lesson 5's habit again.

Now a tiny program to run it, `cmd/migrate/main.go`:

```go
package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"os"

	"mamaput/internal/db"
	"mamaput/migrations"
)

func main() {
	seed := flag.Bool("seed", false, "also add Mama's starting menu, if the menu is empty")
	flag.Parse()

	if err := run(context.Background(), *seed); err != nil {
		fmt.Fprintln(os.Stderr, "migrate:", err)
		os.Exit(1)
	}
}

func run(ctx context.Context, seed bool) error {
	url := os.Getenv("DATABASE_URL")
	if url == "" {
		return errors.New("DATABASE_URL is not set")
	}
	pool, err := db.Open(ctx, url)
	if err != nil {
		return err
	}
	defer pool.Close()

	if err := db.Migrate(ctx, pool, migrations.FS); err != nil {
		return err
	}
	if seed {
		return db.Seed(ctx, pool)
	}
	return nil
}
```

`flag.Bool` declares a command-line option, `-seed`, and `flag.Parse()` reads the ones given. `make seed` runs `go run ./cmd/migrate -seed`.

The seed, at the bottom of `internal/db/migrate.go`:

```go
// Seed adds Mama's starting menu, but only to an empty menu.
func Seed(ctx context.Context, pool *pgxpool.Pool) error {
	_, err := pool.Exec(ctx, `
		INSERT INTO dishes (name, price_naira, available, special, portions_left)
		SELECT * FROM (VALUES
			('Jollof rice',           1500, true,  true,  40),
			('Beans and plantain',    1200, true,  false, 25),
			('Egusi and pounded yam', 2500, false, false, 0)
		) AS starting_menu
		WHERE NOT EXISTS (SELECT 1 FROM dishes)`)
	return err
}
```

The `WHERE NOT EXISTS` makes it safe to run twice: the second time, the menu isn't empty, so nothing is added. Something you can run again without harm is called **idempotent**, a word that gets a whole lesson in lesson 15.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2: The Pool and a Real Repository]].

## About this lesson
<!-- bite: d435f72a-6b90-4677-9efe-dea70dac6a51 -->

Part 1 of 3 of the old lesson *Data with PostgreSQL*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3: The Last Plate]] until it is brought to the standard.
