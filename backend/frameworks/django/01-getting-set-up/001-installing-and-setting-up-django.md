---
id: 8bcce746-d977-4372-aeb6-d1a978fef060
---

# Installing and Setting Up Django

**Django is a Python framework for building full web applications, and it comes with nearly everything. This lesson gets that framework working on your machine and makes the empty Mama Put project every later lesson builds in: a Python toolchain, a virtual environment, the project folder, and Docker checked and ready.**

## Before you start
<!-- bite: 25fb6607-f538-42aa-a9a3-22d04c9c55ec -->

You should be able to open a terminal, type a command, and read a short Python file (variables, a function, an `if`). [[backend/frameworks/django/01-getting-set-up/000-introduction|000 — Introduction to Django]] is the orientation for this subject; if you have not read it, its one paragraph is the whole prerequisite here: Django provides a lot, and in return you build things the Django way. For Python itself, [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] goes deeper.

After this lesson you will be able to:

1. Say which Python you are using, without this subject pinning a version for you.
2. Make the `mama-put-api` folder with a virtual environment inside it, and install Django into that environment only.
3. Make the Django project with `django-admin`, and prove the project runs one machine check.
4. Check Docker works, ready for the PostgreSQL in Data with PostgreSQL 1.

## What Django is
<!-- bite: c8987954-8dde-43d3-b968-c395c96cf000 -->

What do you get out of the box? It writes no route and starts no server; that starts in [[backend/frameworks/django/02-the-core-backend/002-django|002 — Django]].

An admin site, a database layer, user accounts and forms all come with it.

## Think of it like this
<!-- bite: 9588a9e7-7147-4ec8-a576-06e2216ca4b4 -->

Think of taking over Mama Put's cooking spot before the first pot goes on. You do not build the stall or grow the rice. You check the gas cooker lights, you put your own pots on a clean part of the counter so they do not mix with the next person's, and you make sure the storeroom door opens. Cooking starts after all of that.

**Where the picture stops working.** A real kitchen's layout is just furniture. Django's provided parts — its project layout, its settings module, its `manage.py` command — shape where your code lives from the first file, and working with that grain is the trade this whole subject teaches. The picture only carries the setup order: cooker first (Python and Django run), your own counter space second (the virtual environment), the storeroom last (Docker, needed later).

## What we install, and in what order
<!-- bite: 880f88d2-0bbb-4c34-bdf0-7a9c7c442c41 -->

Every lesson in this subject adds to one project, the Mama Put API, built the Django way: a furnished framework, but with this subject teaching the API subset honestly — views answering JSON through the URLconf, middleware, services and repositories of our own, and the ORM, migrations and admin arriving in their Data lessons, not pulled forward. Before any of that, the machine needs five things, each with a check that it works: a current Python, an editor with curl, the project folder with its virtual environment and Django inside it, a check that the made project passes Django's own checks, and Docker.

One honest word about versions, because this lesson will not print the numbers you may expect. This subject pins no Python version and no Django version: it teaches you to check what current releases give you, and to write down what you actually got. Anything below whose output wording can change between releases is labelled written-not-run, and re-checking it on a current release is the first item on this batch's live-check list.

## Seeing the set-up
<!-- bite: 08a8adbd-b2bf-4919-a32d-1ba155c88f15 -->

Here is the whole setup as one picture, in the order the steps below carry it out:

![Setting up for Django: a current Python with a version check and no version pinned by this subject, VS Code with the Python extension and curl, the mama-put-api folder holding a mama_put_api project made with django-admin, checks that Django and the project run, then Docker checked on its own](../../../images/django1-setup.svg)

## Terms used in this lesson
<!-- bite: 3dcedd4f-ce86-4083-8180-6b0ca09933e0 -->

1. **Python**: Python is the programming language Django is written in, and Django is a package you add to a project, not part of Python itself. This lesson checks which Python your terminal runs and pins no number.
2. **Virtual environment**: This is also called a **venv**. It is a folder holding one project's Python interpreter and its packages, so two projects can use different versions of the same package. Ours is called `.venv` and lives inside the project folder.
3. **pip**: pip is Python's package installer, the program that downloads Django into the virtual environment. It runs as `pip` or as `python -m pip`; this subject writes `python -m pip` so the Python doing the installing is never in doubt.
4. **Package**: A package is Python's word for a library of code you install, like Django itself. A Django **project** is the folder `django-admin` makes for one application; a Django **app** is a feature folder inside a project, which arrives in [[backend/frameworks/django/02-the-core-backend/005-structuring-a-django-app|005 — Structuring a Django App]].
5. **Docker**: Docker runs programs in **containers**, small sealed boxes with everything the program needs. We use it in this subject for PostgreSQL, from Data with PostgreSQL 1 on; this lesson only checks Docker itself runs.
6. **Image**: An image is the packed-up program a container starts from. This lesson pulls no database image, because Data with PostgreSQL 1 names the image it pins; pulling an unpinned one now would only have to be redone then.

## Step 1: check your Python
<!-- bite: 5bcb7778-ab7f-4f38-8db1-38bd39bc9aeb -->

Open a terminal and ask for the Python on your path:

```bash
python3 --version
```

On Windows the command is usually `python --version`, and in PowerShell `python3` may not exist at all; use whichever spelling your machine answers to, and keep using that one spelling for the rest of the subject. Whatever version prints, write it down in your project notes: that written-down version, not a number in this lesson, is your pin until a later lesson says otherwise. If nothing answers, install a current Python from python.org (on Linux, your distribution's Python package usually suffices) and open a new terminal so the changed path is picked up.

**Done when** one of those commands prints a version, and you have written the version down.

## Step 2: an editor and curl
<!-- bite: f5eb1ed3-ea76-43cb-86fe-1a725d90c1a0 -->

Use **VS Code** (code.visualstudio.com) with the **Python** extension (search "Python" in the Extensions panel; it is the one by Microsoft). It understands Python once the extension is there: it runs the project's files, underlines mistakes, and shows you the type of the thing under your cursor. Django does not read your type hints the way an explicitly typed framework would, so the editor's view of a hint is advice for you, not a rule Django enforces. Worked example 1 below makes that gap something you can predict and then watch happen.

To send requests to your app in later lessons you will use **curl**, a command-line program that sends one request and prints the answer.

- **macOS and Linux:** it is usually already there. Check with `curl --version`.
- **Windows 10 and 11:** it is there too, as `curl.exe`. In PowerShell, type `curl.exe`, not `curl`, because in older PowerShell `curl` is a different command with different options.

**Done when** VS Code has the Python extension installed, and `curl --version` (or `curl.exe --version`) prints a version.

## Step 3: make the project folder, its environment, and the Django project
<!-- bite: 0a22e7ee-8de6-404b-a24c-bb477133090a -->

Now the folder every lesson works inside. Its name is `mama-put-api`, the project's name:

```bash
mkdir mama-put-api
cd mama-put-api
python3 -m venv .venv
```

`python3 -m venv .venv` creates the virtual environment folder. Nothing is installed into it yet, and your system Python is untouched: that isolation is the whole point, because the Django this project gets must not leak into, or be overwritten by, the next project. On Windows write `python -m venv .venv` if that is the spelling step 1 settled on.

Activate the environment (on macOS and Linux `source .venv/bin/activate`; in Windows PowerShell `.venv\Scripts\Activate.ps1`). Your prompt should then show `.venv`, which is your sign that `python` and `pip` now mean this project's. Label on this step: the activation spelling is the well-established form for each shell, but it is written here, not run on your machine — if your shell answers differently, its own venv documentation wins.

Install Django into the activated environment, at whatever current release pip gives you:

```bash
python -m pip install django
django-admin --version
```

The second command prints the Django version you actually got. Write that number down next to the Python version from step 1; together they are this project's real pin today, and the live check for this batch re-verifies every command in this lesson against a current release. If `django-admin` is not found, the environment is not activated in this terminal: go back two paragraphs, because installing into the system Python by accident is exactly the mistake the folder exists to prevent.

Then make the project itself, inside the folder you are standing in:

```bash
django-admin startproject mama_put_api .
```

Read that command slowly, because worked example 2 is built on it: `startproject` makes a Django project, `mama_put_api` is the project's Python package name, and `.` says make it here, in `mama-put-api`, rather than in a new subfolder. The folder keeps the index's hyphenated name; the package inside it cannot, for a reason example 2 derives.

**Done when** `mama-put-api/.venv/` exists, `django-admin --version` printed a version inside the activated environment, and `mama-put-api/manage.py` exists beside a `mama_put_api/` package folder.

## Step 4: check that it all runs
<!-- bite: 6cf0f8e9-8d8d-48ff-813e-843d3c770ff8 -->

Django projects carry their own first check. From inside `mama-put-api`, with the environment activated, run:

```bash
python manage.py check
```

`manage.py` is the file `startproject` puts beside the package, and it is how almost every command in this subject runs: `python manage.py` plus a command name. The `check` command loads the project — settings, URLconf, installed apps — and reports problems without serving anything. Its exact success wording can change between releases, so this lesson claims only the behaviour that must hold on any current release: the command runs the project's code and exits without error on a freshly made project. Written-not-run here; the live check confirms the wording on the release you downloaded.

One more check, in plain Python, because it teaches a habit every later lesson relies on. Create a throwaway file `check.py` in the project folder:

```python
dish: str = "Jollof rice"
print(f"Python runs, and the hint says {dish!r} is text.")
```

```bash
python check.py
# Python runs, and the hint says 'Jollof rice' is text.
```

Before you run it a second time, change the first line to `dish: str = 42` and predict, out loud or on paper, what happens. That prediction is worked example 1. Then run it and compare. When you are done, put the text back if you like, then delete `check.py`: it was a check, not part of the project.

**Done when** `python manage.py check` ran without error, and you saw what a wrong type hint actually does instead of guessing.

## Step 5: Docker, checked and otherwise left alone
<!-- bite: 214e65be-8153-4e12-b627-b94a2d65a6c3 -->

Mama Put stores its menu and orders in PostgreSQL from [[backend/frameworks/django/02-the-core-backend/011-data-with-postgres-1|011 — Data with PostgreSQL 1]], and that lesson names and pulls the database image it pins. This lesson installs Docker now so the large download is not waiting for you then, and checks that Docker runs; it deliberately pulls no database image and prints no image tag, because neither the stub for this lesson nor the index states one, and an invented tag here would be a guess dressed as a pin.

- **Windows and macOS:** install **Docker Desktop** from docker.com and start it. On Windows it asks to turn on WSL 2; say yes.
- **Linux:** install **Docker Engine** from your distribution's instructions on docs.docker.com, then add yourself to the `docker` group (`sudo usermod -aG docker $USER`) and log out and in again.

Then the check:

```bash
docker run --rm hello-world
# Hello from Docker! ...
```

`--rm` deletes the container as soon as it stops, so nothing is left running.

**Done when** `hello-world` prints its greeting.

## Worked example 1: predicting what a wrong hint does
<!-- bite: 8418d154-0fc6-4680-b1d7-9d1d7de9e987 -->

**What we know.** The file says `dish: str = 42`, and then prints an f-string containing `{dish!r}`. **What we want.** The exact line that appears, and whether any error appears.

Trace it one operation at a time:

1. The assignment runs. In Python, `: str` is an annotation — a note attached to the name saying what type the programmer intends. Nothing at runtime compares the value against the note.
2. So `42`, a number, is stored in `dish` exactly as written. The annotation changes nothing.
3. The `print` formats `{dish!r}`, which means "show me this value as its repr is written". For the number 42 that is the three characters `4`, `2`, and nothing else: no quotes, because quotes are how text values are shown.
4. The line printed is therefore `Python runs, and the hint says 42 is text.` — a sentence that is now false, printed without any complaint.

**Answer: it runs, prints that line, and errors nowhere.** The lesson inside the arithmetic: a hint nobody checks is documentation, not a guard. Django will not check your hints for you either; in this subject, guarding the door is code you write, from Input Validation 1 on. The set-up picture at the top of this lesson shows this check as the fourth of the five checks this lesson runs.

## Worked example 2: one project, two spellings of its name
<!-- bite: 2942f202-6938-417b-b6d2-496ad7313c69 -->

**What we know.** The folder is `mama-put-api`. The package `startproject` was asked for is `mama_put_api`. **What we want.** Why both spellings exist, and how many characters differ between them.

Put the two names one above the other and compare character by character:

| Position | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Folder | m | a | m | a | - | p | u | t | - | a | p | i |
| Package | m | a | m | a | _ | p | u | t | _ | a | p | i |

Positions 5 and 8 differ — the hyphen becomes an underscore — and the other ten characters are identical, so two characters differ in total. The reason is a rule, not a taste: a Python package name is used inside Python code as an identifier, and identifiers cannot contain a hyphen, because `mama-put-api` in code would be read as subtraction: `mama` minus `put` minus `api`. Folder names on disk face no such rule, so the folder keeps the hyphenated name the index gives the project, and every Python import in this subject writes `mama_put_api`.

![One name written two ways: the folder is mama-put-api with hyphens, the project's name, and the Python package inside it is mama_put_api with an underscore because a package name must be a Python name, and manage.py sits beside the package and is how every later command runs](../../../images/django1-startproject.svg)

**Answer: 2 characters differ, and both spellings are correct where they are used.** `cd mama-put-api` on the command line; `import mama_put_api` in code. Mixing them up is pitfall 2 below, and it will find you if you let it.

## Your project so far
<!-- bite: 9326fa34-fea4-40ce-a0f2-b6deaa52b95c -->

```text
mama-put-api/
├── .venv/                 ← the project's Python environment (never edit, never commit)
├── manage.py              ← runs project commands: python manage.py check, and later runserver
└── mama_put_api/          ← the project package (underscore: it is a Python name)
    ├── settings.py        ← the project's settings module
    ├── urls.py            ← the root URLconf: which view answers which path
    └── wsgi.py            ← the application object a production server loads
```

Plus, on your computer: a current Python (version written in your notes), VS Code with the Python extension, curl, and Docker checked working. No database image yet: Data with PostgreSQL 1 pulls the one it pins.

## Common pitfalls
<!-- bite: abae6d9d-71ff-40e9-9876-7f4b37de22fd -->

1. **Installing into the system Python by accident.** `django-admin: command not found` after a successful-looking `pip install` almost always means this terminal never activated `.venv`, so Django went somewhere else. Activate, confirm the prompt shows `.venv`, reinstall there.
2. **Typing the folder name where the package name belongs.** `django-admin startproject mama-put-api` creates a package Python cannot import as written in code; `cd mama_put_api` goes nowhere, because the folder has hyphens. Folder `mama-put-api`, package `mama_put_api`, every time.
3. **Running commands outside the folder.** `python manage.py check` must run from `mama-put-api`, beside `manage.py`. From its parent it reports no such file, and the fix is `cd`, not a different command.
4. **Committing `.venv/`.** It is thousands of generated files tied to your machine. Add `.venv/` to a `.gitignore` in the project folder now, while the environment is small.
5. **`curl` in Windows PowerShell.** It may run a different command with different options. Type `curl.exe`.
6. **Docker installed but not running.** "Cannot connect to the Docker daemon" (or Docker Desktop's equivalent) means the program is installed but its engine is stopped. Start Docker Desktop, or on Linux start the service, then rerun the check.

## Check your understanding
<!-- bite: 6b733ef3-e9e6-4df6-b2bd-f54639ad4bf5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ba9ee2b7" -->
   This subject pins no Python or Django version. What does this lesson do about versions?

   - [x] It checks what a current release gives you, and you write down the versions you actually got
   - [ ] It pins the newest numbered release by name in step 1
   - [ ] It refuses to install Django until a version is chosen for you
   - [ ] It assumes the versions already on your machine are always right

   <details><summary>Answer</summary>

   No version is stated in the sources this lesson is planned from, so none is invented here. You run the check commands, record the printed versions in your notes, and those recorded versions are your project's pins until a later lesson changes them.

   </details>

2. <!-- q: mcq id="f93e838e" -->
   `check.py` says `dish: str = 42`. What happens when you run `python check.py`?

   - [x] It runs and prints `42`: the hint is advice, and nothing checks it at runtime
   - [ ] It refuses to run: Python reports the type mistake and exits
   - [ ] It runs, and turns `42` into the text `"42"` for you
   - [ ] It crashes when it reaches the `print`

   <details><summary>Answer</summary>

   Annotations are not enforced while the program runs. `42` goes into `dish` as a number, the `print` works, and Django will not enforce the hint either; in this subject the checking at the door is code you write yourself.

   </details>

3. <!-- q: gap id="15569d5c" answers="django-admin startproject mama_put_api ." -->
   Fill in the command that makes the project inside the folder you are standing in: `___`

   <details><summary>Answer</summary>

   `django-admin startproject mama_put_api .` — the package name with underscores, and `.` as the target directory so the project is made here, in `mama-put-api`, beside `manage.py`.

   </details>

4. <!-- q: exact id="f8f80cc6" answer="2" -->
   The folder `mama-put-api` and the package `mama_put_api` are both 12 characters long. In how many character positions do they differ?

   <details><summary>Answer</summary>

   2. Positions 5 and 8: each hyphen in the folder name is an underscore in the package name, and the other ten characters match. That is worked example 2, with the table to check it against.

   </details>

5. <!-- q: exact id="4e96c064" answer="5" -->
   This lesson runs five named checks: Python version, Django version, `manage.py check`, `check.py`, and Docker. How many checks is that in total?

   <details><summary>Answer</summary>

   5. Count them in the steps above: step 1, step 3, step 4 twice, step 5. Each one has its own "Done when", and the lesson is finished only when all five have printed what they should.

   </details>

6. <!-- q: open id="ff3ff2de" -->
   Why does this lesson check Docker but pull no PostgreSQL image?

   <details><summary>Answer</summary>

   Because the lesson this one is planned from says Docker with the PostgreSQL image, each with a check, while Data with PostgreSQL 1 is the lesson that will pin and pull its database image. Pulling an unpinned image now would invent a version the sources do not state and would likely have to be redone; checking that Docker itself runs now means the download is the only thing waiting later.

   </details>

## Check your understanding: worked problems
<!-- bite: 9413f607-b65c-4eee-a616-fb529a99c583 -->

Work each one before you open the answer. The method is worked example 1's trace, and example 2's character count, on fresh values.

1. <!-- q: exact id="4acbe90b" answer="1200" -->
   `check.py` now says `dish: str = 1200` and prints `f"Python runs, and the hint says {dish!r} is text."`. What number appears between "says" and "is"?

   <details><summary>Answer</summary>

   1200. The annotation is not checked, the number is stored as written, and its repr is its digits with no quotes.

   </details>

2. <!-- q: exact id="9aad51f7" answer="3" -->
   Imagine a second project folder named `mama-put-api-2` and its package `mama_put_api_2`. Counting only positions where the two names differ, how many positions differ now?

   <details><summary>Answer</summary>

   3 now: the two hyphens that became underscores, plus the final hyphen before the `2`, which also becomes an underscore. The `-2` suffix adds one more differing position than `mama-put-api` had.

   </details>

3. <!-- q: exact id="c0ef7a73" answer="1" -->
   You have passed 4 of this lesson's 5 checks (`hello-world` for Docker has not printed yet). How many checks remain before the lesson's "Done when" is met?

   <details><summary>Answer</summary>

   1. Count directly: 5 checks in total, 4 passed, so 5 − 4 = 1 remains — the Docker greeting.

   </details>

## Practice — independent task
<!-- bite: 41544f47-6e37-44a1-8f9a-50cb3cf4a156 -->

Rerun the whole lesson's checks from a fresh terminal, without looking at the steps, and write down the two versions you get printed:

1. Close your terminal and open a new one. From `mama-put-api` (activate `.venv` first), run `django-admin --version` and `python manage.py check`.
2. Recreate `check.py` with the dish of your choice as text, predict its line in your notes, run it, then delete the file again.

**Done when** a fresh terminal reproduces both version lines and the clean `manage.py check` exit, your notes hold the Python and Django versions your machine actually has, and `check.py` no longer exists in the project folder.

## Tradeoffs, limits and extensions
<!-- bite: a40fdebf-c552-4a82-a334-daa6cfe44059 -->

Not pinning versions in the lesson text is a deliberate trade, stated here so it does not read as an oversight. The gain: nothing printed here can be stale the week after it is written, and the versions you record are the ones your code actually ran against. The cost: two readers following this lesson a year apart may get different releases and different success wording from `manage.py check`, and a later lesson's behaviour can differ in details nobody here promised. The mitigation is the habit this lesson teaches — record what you got, and treat exact output wording as written-not-run until the batch's live check confirms it on a current release.

Two limits to know. `pip install django` with no version argument is a starting move, not a deployment strategy; production lessons later freeze the project's dependencies properly. And the virtual environment created here is per-project by design: every new project gets its own `.venv`, recreated by the same three commands, never shared.

## Before moving on
<!-- bite: a84fbaf7-af12-46ee-a28d-8a8d8bf2cf80 -->

**Done when** a fresh terminal shows your recorded Python and Django versions, `python manage.py check` exits without error inside `mama-put-api`, and `docker run --rm hello-world` has printed its greeting.

**Next:** [[backend/frameworks/django/02-the-core-backend/002-django|002 — Django]]. The project exists but answers nothing yet; that lesson starts the server, writes its first two views, and derives this subject's initial operation pin with the arithmetic shown.

## Related
<!-- bite: 2fae7cbe-b761-4f3a-9266-6771b3bb7c85 -->

- [[backend/frameworks/django/01-getting-set-up/000-introduction|000 — Introduction to Django]] — what Django is and the planned route
- [[backend/frameworks/flask/01-getting-set-up/001-installing-and-setting-up-flask|Installing and Setting Up Flask]] — the same setup lesson in the minimalist Python framework, with uv where this subject uses venv and pip
- [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] — the Python course's own start, on environments and packages

## About this lesson
<!-- bite: 0a2984db-067a-44e8-97a5-07dac67f3c55 -->

- **Not run yet:** written from the stub planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, with no Django installed on the authoring machine (`python3 -c "import django"` fails there), so every Django command spelling and output here is written-not-run and queued on the batch's live-check entry (LIVE 168), checks-first: the version pin you record, `manage.py check`, and Docker. The plain-Python `check.py` trace in worked example 1 was run against the authoring machine's Python while writing.
- **Level:** Beginner. Part of [[backend/frameworks/django/index|Django]]: installing and setting up only, per the course standard — the first server is [[backend/frameworks/django/02-the-core-backend/002-django|lesson 02]].
- **Covers:** the language toolchain check, an editor and curl, the `mama-put-api` project folder with its `.venv` and Django installed by pip, the `mama_put_api` package made with `django-admin startproject`, and Docker checked with `hello-world`. No version numbers are pinned because the stub and the index state none; the PostgreSQL image tag likewise waits for Data with PostgreSQL 1, which is the lesson that pins it.
