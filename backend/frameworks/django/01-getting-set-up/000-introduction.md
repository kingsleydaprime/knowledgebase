---
id: da78153b-be1b-40e9-8b65-fb3cc7f7d354
---

# Introduction to Django

**Django is a Python framework for building full web applications, and it comes with nearly everything.**

## Before you start
<!-- bite: 1cd097c4-7454-417f-a727-60c99d529da7 -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/06-python/index|the Python course]] to follow Python code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what Django is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/django/01-getting-set-up/001-installing-and-setting-up-django|lesson 001]], which sets up the Python toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What Django is
<!-- bite: a3395fc2-c6a8-4df1-b2ec-30d388b0197b -->

The furnished parts: its own ORM for the database — ORM means object-relational mapping, code that connects database tables to program objects — plus migrations, which are recorded steps for changing the database shape, user accounts, and an admin site generated from your models. You get a lot without writing it, and in return you build things the Django way.

Its concurrency model is WSGI, blocking, with async support arriving piece by piece. WSGI is Python's standard interface between web server and app; blocking means handling one job while waiting, rather than moving on. Its fat-model convention can tie logic to the database: productive when small, painful when large.

## Think of it like this
<!-- bite: 381da09c-09de-48dc-8cc0-43b69e32909e -->

Think of moving into a furnished flat. Beds, kitchen equipment and storage are already there, arranged sensibly, so you can live there almost immediately. Your freedom is choosing what to bring and how to arrange your own things within rooms that already exist.

The analogy stops at the walls. Django's provided parts shape how code is organised, and working with that grain is a real trade, not just moving furniture. It only shows this: much is provided, and you build in its way.

## The key ideas, before you start
<!-- bite: 8f1f0913-ae51-4ef2-bdb0-cdfb088f6208 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Django comes with nearly everything.** Database access, an admin site, logins and forms are built in, so you configure more than you build ([[backend/frameworks/django/02-the-core-backend/002-django|lesson 002]]).
2. **A project is made of apps.** Each app is one part, such as the menu or orders, with its own models and views ([[backend/frameworks/django/02-the-core-backend/005-structuring-a-django-app|lesson 005]]).
3. **Models are Python classes that become tables.** You describe a dish as a class, and Django's ORM creates the table and writes the SQL ([[backend/frameworks/django/02-the-core-backend/011-data-with-postgres-1|lesson 011]] to [[backend/frameworks/django/02-the-core-backend/013-data-with-postgres-3|lesson 013]]).
4. **Middleware wraps every request.** Logging, timing and checking who is calling are written once and run around all the handlers ([[backend/frameworks/django/02-the-core-backend/004-middleware|lesson 004]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/django/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/django/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: 838e5e7e-b2dc-45cb-a50d-f50f5f44d03c -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: 1e7eb020-d7cf-499d-b320-ef717599a1d1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ccc900cc" -->
   Which list matches the parts Django provides?

   - [x] Its own ORM, migrations, user accounts and a generated admin site
   - [ ] Only a router, nothing else
   - [ ] Only the Python language itself

   <details><summary>Answer</summary>

   Its own ORM, migrations, user accounts and a generated admin site.

   </details>

2. <!-- q: gap id="c775c329" answers="Django" -->
   You get a lot without writing it, and in return you build things the ___ way.

   <details><summary>Answer</summary>

   Django. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="fd109839" -->
   In your own words, what is the trade Django asks of you?

   <details><summary>Answer</summary>

   Much of a full web application is provided, so you write less of it yourself. In return your code follows Django's conventions, including tying logic closely to its models — helpful at small scale, harder as the app grows.

   </details>

## Before moving on
<!-- bite: 0b0eb057-4bee-402f-881c-019c5d5c963c -->

**Done when** you can describe Django in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/django/01-getting-set-up/001-installing-and-setting-up-django|001 — Installing and Setting Up Django]]. It is still coming soon.

## Related
<!-- bite: d7849dc0-bb18-47c2-8ce2-c68553f1cdcb -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/django/01-getting-set-up/001-installing-and-setting-up-django|001 — Installing and Setting Up Django]]

## About this lesson
<!-- bite: 8247b8e1-e13b-4998-8f8a-06ea24eaef4d -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what Django is and the planned route. **Sources:** the [[backend/frameworks/django/index|subject index]] and its 001 stub.
