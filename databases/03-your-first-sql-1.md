---
id: 79b2b80b-fe02-4b4a-bdc7-6b6f12c50612
---

# Your First SQL 1: Setting Up and Making a Table

**SQL is the language you use to ask a database questions and to change what is stored in it.**

## Before you start
<!-- bite: f49330f2-0942-4c68-9edd-cef10aba98eb -->

You need:
- to be able to open a terminal and run a command;
- one way to run SQL. Either install the `sqlite3` program (one command, shown in section 2), or use Python 3.12 or newer, which has one built in.

You don't need to know any programming.

**After this lesson you will be able to:**
1. create a table and fill it with rows;
2. ask questions that pick, filter and sort rows;
3. count and add up values, for everything or for each group;
4. combine two tables to answer one question;
5. change and delete rows without destroying the wrong ones.

**How to study it:** type every query yourself rather than copying and pasting. Before each result, guess what it will show, then check.

## What SQL is
<!-- bite: e93f976d-ee51-4bd1-bc8b-ed47562455e5 -->

You own a little shop with one notebook per customer and one per sale — so how do you ask it a question and get a table back? You write short commands like "show me every student older than 18" and the database answers with a table. In this lesson you will set up a small database, make a table, fill it and write your first queries.

![The shop database from this lesson: five customers named Ada Okafor, Tunde Bakare, Chioma Eze, Musa Bello and Ngozi Obi, with the two Lagos customers highlighted.](images/db2-01-shop-tables.svg)

## Think of it like this
<!-- bite: 6e7bc0ec-6799-4b8e-be9e-03962422424a -->

Imagine a shop owner who keeps two exercise books. One lists every customer: their name and city. The other lists every sale: who bought what, how much it cost and when. Each book is a **table**: every line is one customer or one sale, and every column is one piece of information about it.

Now imagine a very fast assistant who has read both books. You ask questions like "Who are my customers in Lagos?" or "How much did Ada spend in total?", and the assistant answers instantly, even if the books have a million lines. **SQL is the language you ask the assistant questions in.** You say *what* you want; the assistant works out *how* to find it.

**Where the picture stops working:** a real assistant would understand a sloppy question. A database won't. SQL has strict grammar, and a question that's even slightly wrong either fails with an error or, worse, quietly answers a different question from the one you meant.

## 1. Why this exists
<!-- bite: 4ae8e355-c108-4f4f-9456-bcd1a472be00 -->

A shop owner with a spreadsheet can scroll to find a customer. With 200,000 sales that stops working. "How much did customers in Lagos spend last month?" means filtering, matching each sale to its customer, and adding up, all by hand. Worse, the spreadsheet can't stop two staff from saving over each other's changes.

A database stores the same information safely, and SQL lets you ask that whole question in one sentence. The same SQL works, with small differences, in SQLite, PostgreSQL, MySQL and most other databases. Learn it once and you can use it almost everywhere.

## Terms used in this lesson
<!-- bite: 73c1d648-a110-4564-93f3-a2c6fded54b9 -->

1. **Database**: This is a program that stores information and lets you add, find, change and delete it safely. In this lesson the whole database is one file, `shop.db`.
2. **Table**: This is a set of information about one kind of thing, laid out in rows and columns like a spreadsheet. Our database has two tables: `customers` and `orders`.
3. **Row**: This is also known as a **record**. This is one entry in a table: one customer, or one order.
4. **Column**: This is one piece of information that every row has, such as `name` or `city`. Each column has a type, such as text (`TEXT`) or whole number (`INTEGER`).
5. **Primary key**: This is a column whose value is different for every row, so it picks out exactly one row. Our tables use a column called `id` for this. Two customers can share a name, but never an `id`.

## More terms used in this lesson
<!-- bite: 38a82559-e779-4549-b8bb-1d00f3c74715 -->

6. **Foreign key**: This is a column in one table that holds the primary key of a row in another table. In `orders`, the column `customer_id` holds the `id` of the customer who placed the order. That's how an order "points at" its customer.
7. **SQL**: The letters stand for structured query language. It is the language used to create tables, add information and ask questions of a database. People say it as "S-Q-L" or "sequel".
8. **Query**: This is one question or instruction written in SQL, such as "give me every customer in Lagos". It ends with a semicolon (`;`).
9. **Clause**: This is one part of a query, starting with a keyword. In `SELECT name FROM customers WHERE city = 'Lagos'`, there are three clauses: `SELECT name`, `FROM customers` and `WHERE city = 'Lagos'`.
10. **Result**: This is the table of rows a query gives back. It isn't stored anywhere; it's just the answer.

## 2. Getting set up
<!-- bite: 4e9ee58e-05a3-48d9-acc1-c11069c3b196 -->

**Install `sqlite3`.** SQLite is a small database that keeps everything in one file and needs no server.

```sh
sudo dnf install sqlite        # Fedora
sudo apt install sqlite3       # Ubuntu or Debian
brew install sqlite            # macOS
```

On Windows, download the "command-line tools" bundle from [sqlite.org/download.html](https://sqlite.org/download.html).

**No install?** If you have Python 3.12 or newer, use `python3 -m sqlite3` wherever this lesson says `sqlite3`. Everything works the same, except results print as plain rows like `('Ada Okafor', 'Lagos')` instead of neat tables.

**Create the shop.** Make a folder for this lesson, and save the following as `shop.sql` inside it. It creates the two tables and fills them in. You'll understand every line by the end of section 3.

## Creating the shop database
<!-- bite: 3162f5d3-6d87-4684-a70d-ebe5bbb8ca20 -->

```sql
CREATE TABLE customers (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  city TEXT
);
INSERT INTO customers (id, name, city) VALUES
  (1, 'Ada Okafor',   'Lagos'),
  (2, 'Tunde Bakare', 'Ibadan'),
  (3, 'Chioma Eze',   'Lagos'),
  (4, 'Musa Bello',   'Kano'),
  (5, 'Ngozi Obi',    'Enugu');
```

## Adding the orders table
<!-- bite: fc508146-d705-4af9-a88e-fd06eda27b43 -->

Add this to the same `shop.sql` file, after the customers statements:

```sql
CREATE TABLE orders (
  id          INTEGER PRIMARY KEY,
  customer_id INTEGER REFERENCES customers(id),
  item        TEXT NOT NULL,
  amount      INTEGER NOT NULL,
  ordered_on  TEXT NOT NULL
);
INSERT INTO orders (id, customer_id, item, amount, ordered_on) VALUES
  (1, 1, 'Rice (50kg)',      85000, '2026-10-02'),
  (2, 1, 'Groundnut oil',    12000, '2026-10-15'),
  (3, 2, 'Rice (50kg)',      85000, '2026-10-03'),
  (4, 3, 'Indomie (carton)',  9500, '2026-10-04'),
  (5, 3, 'Rice (50kg)',      85000, '2026-10-20'),
  (6, 3, 'Sugar',             4500, '2026-11-01'),
  (7, 4, 'Groundnut oil',    12000, '2026-11-02'),
  (8, 1, 'Sugar',             4500, '2026-11-05');
```

## Opening the shop database
<!-- bite: 4de7f5c8-fb17-4737-a043-ca4b7e5b4743 -->

Then, in a terminal in that folder:

```sh
sqlite3 shop.db < shop.sql     # build the database from the file (once)
sqlite3 shop.db                # open it and start asking questions
```

Inside `sqlite3`, run these two lines once so results print as neat tables with column names:

```text
.mode table
.headers on
```

Type `.quit` to leave. If you ever make a mess, delete `shop.db` and run the first command again to start fresh.

## 3. Making a table and filling it
<!-- bite: dfd1c0c3-3e3e-4697-8af4-3d8269f07115 -->

Look back at `shop.sql`. It uses two kinds of statement.

**`CREATE TABLE` makes an empty table** and says what columns it has:

```sql
CREATE TABLE customers (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  city TEXT
);
```

Read it as: "make a table called `customers`. Every row has an `id`, a whole number that's different for every row; a `name`, which is text and must always be filled in (`NOT NULL`); and a `city`, which is text and may be left empty."

## Filling a table with INSERT
<!-- bite: aa959ebb-ee6d-4b74-8e26-c4f745103e1d -->

**`INSERT INTO` adds rows.** You list the columns, then the values in the same order:

```sql
INSERT INTO customers (id, name, city) VALUES
  (1, 'Ada Okafor', 'Lagos');
```

Text goes in **single quotes** (`'Lagos'`). Numbers don't.

## Two choices in the orders table
<!-- bite: 1e0b2e77-2b2c-4bc7-b274-5e9bf980032d -->

Notice two choices in the `orders` table:
- **`amount` is a whole number of naira** (`85000`), never a decimal. Computers store decimals slightly inaccurately, which is fine for measurements and wrong for money.
- **`customer_id REFERENCES customers(id)`** makes `customer_id` a foreign key. Each order stores *which* customer placed it, instead of copying their name and city into every order. If Ada moves, you change her city in one place.

## Check your understanding
<!-- bite: 12a6b68e-a150-4a29-8840-a7f430861a0a -->

Each question carries its own small table, so you can answer on paper or rebuild it in `sqlite3`. Try each one before opening the answer.

1. <!-- q: open id="7f6c3e14" -->
   Why does an `orders` table store `customer_id` instead of copying the customer's name and city into every order?

   <details><summary>Answer</summary>

   So each fact is stored once. If a customer moves, you update one row in `customers`, and every order still points at the right person. Copying the city into every order means updating every one of them, and missing one leaves the data contradicting itself. Names also aren't unique, but an `id` is.

   </details>

## Before moving on
<!-- bite: e1947505-f160-4cb9-a944-5b951499cb0b -->

You can create a database, make a table and fill it with `INSERT`. **Next:** [[databases/04-your-first-sql-2|04 — Your First SQL 2: Asking Questions, Counting and Grouping]], which asks that table questions: picking rows, sorting them, and counting and grouping them.

## Related
<!-- bite: ffd88634-e857-4f14-b536-4673d7f99dc1 -->

- Previous: [[databases/02-what-a-database-is-3|02 — What a Database Is 3: The Kinds of Database]] — why files are not enough, and the promises a database makes.
- [[databases/sql-reference|SQL reference]]: every part of SQL, for looking things up.
- [[databases/database-design-reference|Database design reference]]: deciding what tables and columns to make.
- [[backend/05-database-internals/index|Backend: data and persistence]]: using a database from an app's code.

## About this lesson
<!-- bite: 9c40796d-f98f-4fe0-a821-8dceb00cc1cc -->

**Level:** Beginner. **Covers:** Setting up a database, making the shop's tables and filling them with `INSERT`.
