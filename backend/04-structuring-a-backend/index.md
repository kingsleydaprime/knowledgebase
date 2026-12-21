# 04. Structuring a Backend

**This section is about the shape of a backend's code: which job each file does, which folder it lives in, how the pieces get connected, which way the imports point, and when one part should become a separate program.**

Every backend, in every language, faces the same questions about shape, and frameworks disagree about the syntax far more than about the answers. So this is the section that makes the subject a course rather than a framework tutorial. It starts inside one request (controller, service, repository), grows to the folders, then the wiring, then the direction of every import, and ends at the scale of a whole system: one program or many.

## Lessons

Each lesson adds a file to `api/` with only Node's built-in modules, and a TypeScript lab that checks it; the lessons on folders run real ESLint, Django and Flask projects as well. The lessons are written first and run later: each new lab says so at the end until it has been run. The labs those notes had already run (ESLint, Django, Flask, the scope bug, the checkout, the event bus) moved with their code and still match it word for word.

### Layers

1. [[backend/04-structuring-a-backend/01-layers-1/index|01 — Layers 1: Controllers, Services and Repositories]]: what each layer may and may not know, a service that throws `SoldOutError` instead of a 409, and Ada's 1 jollof and 5 egusi refused without touching the pot.
2. [[backend/04-structuring-a-backend/02-layers-2/index|02 — Layers 2: The Controller, a Second Way In, and Where Layers Go Wrong]]: one error becoming a 409 for the app and "retry" for the WhatsApp bot, a 10-plate rule written once, and the anaemic service, the swappable-database myth and the leaky ORM.

### Organising by layer or by feature

3. [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|03 — Organising by Layer vs by Feature 1: One Change, Counted]]: a discount change opening 5 folders by layer and 1 by feature, the composition root, a boundary checker by hand, and how `shared/` rots.
4. [[backend/04-structuring-a-backend/04-organising-by-layer-vs-by-feature-2/index|04 — Organising by Layer vs by Feature 2: Express and React]]: feature folders, one `app.use` per feature, the slot pattern, and ESLint making a forbidden import fail.
5. [[backend/04-structuring-a-backend/05-organising-by-layer-vs-by-feature-3/index|05 — Organising by Layer vs by Feature 3: NestJS and Django]]: modules that hide what they don't export, Django apps, and why a by-layer Django project is expensive to split.
6. [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/index|06 — Organising by Layer vs by Feature 4: Flask, the Compiled Languages, and Eleven Stacks]]: blueprints and `extensions.py`, why by layer switches off the compiler's boundary, and the seven common mistakes.

### Dependency injection

7. [[backend/04-structuring-a-backend/07-dependency-injection-1/index|07 — Dependency Injection 1: Be Handed Your Tools]]: a service handed its pots and its SMS sender, one composition root, and tests with fakes and no network.
8. [[backend/04-structuring-a-backend/08-dependency-injection-2/index|08 — Dependency Injection 2: The Scope Bug and Other Ways It Goes Wrong]]: Ada's audit entry written as Bola's, two fixes, cycles, the service locator and over-abstraction.

### Hexagonal and clean architecture

9. [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|09 — Hexagonal and Clean Architecture 1: Turning the Arrow Round]]: ports in the domain, adapters pointing in, and Mama Put's pricing rules as pure functions, where a ₦500 discount brings back a ₦500 delivery fee.
10. [[backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/index|10 — Hexagonal and Clean Architecture 2: A Checkout With Ports, and What It Costs]]: two ports, two in-memory adapters, a one-line check of the dependency rule, 7 files against 3, and the cheap middle ground.

### One program or many

11. [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|11 — Modular Monolith to Services 1: Find the Walls First]]: what microservices buy and cost, the four rules of a modular monolith, named reasons to extract, and moving payments out 10%, 25%, 50% at a time.
12. [[backend/04-structuring-a-backend/12-modular-monolith-to-services-2/index|12 — Modular Monolith to Services 2: What the Network Changes]]: 10 calls making 9.6% of requests slow, and a broker that credits a ₦5,000 payment twice until the consumer is idempotent.

## In other languages

Four lessons have a companion page with the same ideas, and a lab, in Python, Go, Java, Rust, C, C++ and C#: [[backend/04-structuring-a-backend/01-layers-1/in-other-languages|layers]], [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/in-compiled-languages|feature folders in compiled languages]], [[backend/04-structuring-a-backend/07-dependency-injection-1/in-other-languages|dependency injection]], [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/in-other-languages|hexagonal architecture]] and [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/in-other-languages|the modular monolith]].

## By the end you'll be able to

Put each rule, query and status code in the right layer; lay a backend out by feature in your framework and make a forbidden import fail the build; wire an app by hand in one composition root and test it with fakes; find and fix the scope bug; turn a dependency round with a port, and say when that's worth its cost; and argue, with reasons, whether a module should stay in the monolith or become a service. Your `api/` folder will have `orders.ts`, `http.ts`, `queue.ts`, `layout.ts`, `wiring.ts`, `scope.ts`, `domain/pricing.ts`, a small hexagonal checkout, `strangler.ts` and an event bus, each with its tests.

## The three rules

1. **Every arrow points inward, toward the business rules.** A service that knows about HTTP, or a domain that imports the database, has its arrow backwards.
2. **Organise around the shape of the work.** Work arrives one feature at a time, so the folders should too.
3. **Enforce boundaries with a tool, not with discipline.** Get them right in one program, where mistakes are cheap, before you put a network across them.

## Related

- [[backend/index|Backend subject]] · [[backend/01-foundations/index|01. Foundations]]: the request lifecycle these layers live inside.
- [[backend/frameworks/index|The framework subjects]]: how Express, NestJS, Django, Spring and others do all of this.
- [[architecture/index|Architecture]]: the same questions at the scale of a whole system.
- [[concepts/02-design-patterns/index|Design Patterns]]: repository, adapter, facade.

## About this section

- **Level:** beginner to intermediate.
- **Checked:** 7 of the 12 lessons' labs have not been run yet; each says so at the end.
