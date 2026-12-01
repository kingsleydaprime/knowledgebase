---
id: 38cfe629-669f-4d83-b209-db43bb0107eb
---

# Organising by Layer vs by Feature 1: One Change, Counted

**Organising a backend is choosing how to arrange its folders: by layer, with all the controllers together and all the services together, or by feature, with everything for orders together and everything for customers together.**

## What this choice is
<!-- bite: 027e8566-0363-4b13-abcb-c82a679c1e0f -->

[[backend/04-structuring-a-backend/02-layers-2/index|Layers]] said what each file *does*. This lesson is about where the files *live*. Both layouts work, and both hold the same files. The difference is how many folders you open for one change, and how easily you can delete something.

This is part 1 of 4. It sets out the argument and builds two small tools in code: one counts the folders a change touches, the other catches a feature reaching into another's insides. Parts 2 to 4 show the same choice in eleven real stacks.

## Before you start
<!-- bite: 69f44c3e-a14f-4c04-8e05-cafe2d49b5b6 -->

You should have finished [[backend/04-structuring-a-backend/02-layers-2/index|Layers 2]], and know what a controller, a service and a repository are each for.

After this lesson you will be able to:

1. Count how many folders one change opens in each layout.
2. Name the composition root, the one place that plugs features in.
3. Write a check that fails when one feature imports another's insides.
4. Say when `shared/` is the right place for code, and when it's a junk drawer.

## The kid version first
<!-- bite: 25facd11-6196-41ad-b2cc-42f0efca3608 -->

You're sorting a toolbox.

- **By type:** all the screwdrivers in one drawer, all the spanners in another, all the screws in a third. Tidy. But to fix the bike you open four drawers.
- **By job:** a "bike box" and a "plumbing box", each holding everything for that job. To fix the bike you grab one box. But now you own two screwdrivers.

Neither is wrong. **The right one depends on whether you more often do "one job" or "one type of thing".** In software you almost always work on one *feature* at a time. That's a strong hint.

**Where the analogy stops working.** A spare screwdriver costs money; a copied ten-line helper costs nothing to own, but costs you later when the two copies drift apart. And a box on a shelf does nothing until you use it: in software, every feature box must be **plugged into the app** somewhere.

## Why this exists: one change, counted
<!-- bite: 8d6efdf2-3a30-44ac-807a-96564bde70c9 -->

Mama Put's backend has three features: the **menu**, **customers** and **orders**. The ticket: *"Let customers use a discount code on an order."* That needs a new field on the order, validation for the code, a rule in the service, a database column and a test: five files.

Before you look, predict how many folders you'd open in each layout.

![Two folder trees. By layer: controllers, services, repositories, dtos and tests each hold a file for menu, customers and orders, and the discount change edits one file in each of the five folders. By feature: features/menu, features/customers and features/orders each hold their own controller, service, repository and test, plus shared; the discount change edits five files, all in features/orders](../../images/bl-two-layouts.svg)

Five files either way. By layer, they're spread over **five folders**, each full of the other features' files to skip past. By feature, they're in **one**. Nothing else changed, so nothing else should have been opened.

## Terms used in this lesson
<!-- bite: 4ee22aa6-ac3f-487c-ba18-e7e535a75724 -->

1. **Layer folder**: This is a folder that holds every file doing one kind of job, whatever feature it serves: `controllers/`, `services/`, `repositories/`.
2. **Feature folder**: This is a folder that holds every file for one area of the product a customer would recognise, whatever job each file does: `features/orders/`. Django calls it an **app**; other names are **module** and **slice**.
3. **Change locality**: This is how close together the files are that one change touches. High change locality means one ticket edits one folder.
4. **Public API of a feature**: This is the small set of things a feature lets other code use, usually exported from one file such as `index.ts`. Everything else in the folder is private.
5. **Composition root**: This is the one place in the app that knows which features exist and plugs them in. It's also called the **wiring point**.
6. **Shared folder**: This is a folder (`shared/`, `common/`, `lib/`) for code that several features really use and that knows nothing about any of them, such as the database client.
7. **Boundary enforcement**: This is a tool that makes a forbidden import fail the build, so the rule doesn't depend on anyone remembering it.

## The case for by feature
<!-- bite: 959efd65-2233-4ee9-94f5-7753a40316be -->

1. **Change locality.** Most work arrives as a feature change, and by feature it lands in one folder, as the discount ticket just showed.
2. **It makes coupling visible.** If `orders/` imports from `customers/`' insides, that's obvious in a review. By layer, `orders.service` importing `customers.service` looks like every other import.
3. **It's where a service would split off.** If a feature ever becomes its own service, its folder is already the boundary. → [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services 1]]
4. **It matches the team.** Teams own features, not layers, so who owns which folder is easy to write down.

## The case for by feature: deleting one
<!-- bite: ad1a7764-5cfb-4f21-af62-fc56ffc5c654 -->

The fifth argument deserves its own picture. Mama Put stops taking card payments, and the payments feature goes:

![By layer: hunt through controllers, services, repositories, dtos and tests for the payments files, and whoever imported payments.service. By feature: rm -rf features/payments, delete its line in app.ts, let the type checker list anything left; nothing orphaned](../../images/bl-delete-feature.svg)

By layer, you search five folders and will leave something behind. By feature, it's one folder and one line. **How easily you can delete something is an underrated measure of how well it's built.**

## The case for by layer
<!-- bite: 0ecaf81c-66d3-49c7-9660-353fd286166f -->

It isn't nothing, so here it is fairly:

1. **Small projects.** Under about 15 files, feature folders holding two files each are more ceremony than a flat layout.
2. **No debate about where things go.** Every file has exactly one layer; deciding which feature it belongs to can take a minute.
3. **Framework convention.** Rails puts layers at the top (`app/controllers`, `app/models`), and fighting your framework costs tooling and onboarding. Django is the opposite: its apps *are* feature folders (part 3).

**The verdict: start by feature, or move to it once you have more than a handful of features.** By layer looks tidy at the start and gets worse every month. The sign you needed to switch a while ago: a `services/` folder with twenty-five files that you scroll through to find things.

## The three questions
<!-- bite: d51be0a5-cf52-4475-8255-d4c73e9393cb -->

Every framework in parts 2 to 4 answers the same three questions. Once you see them, eleven stacks stop looking like eleven topics:

![A table of the three questions. 1, where do the files live: the folder tree, for example src/features/orders. 2, where is a feature plugged in: the composition root, one line each, for example app.use("/api/orders", ordersRouter()). 3, what stops a reach inside: a lint rule, the framework or the compiler, for example ESLint's no-restricted-paths](../../images/bl-three-questions.svg)

## The composition root
<!-- bite: 198a3b67-bf0b-4252-a8ee-33474fe5c95c -->

Each feature exports one thing from its `index.ts`: a function that builds it. The feature wires its own controller, service and repository inside. The composition root, `app.ts`, calls each of those functions, one line per feature, and never learns what's inside:

![app.ts calls menuRouter(), ordersRouter() and customersRouter(), one line per feature. Inside each feature folder, index.ts wires that feature's controller, service and repository, which use shared/ for the database, errors and auth. Orders uses customers only through customers' index.ts](../../images/bl-composition-root.svg)

Orders needs to check a customer exists, so it imports `features/customers/index.ts`, the public API, and nothing else of customers'. That one rule is what Step 2 checks.

## Step 1: count the folders
<!-- bite: acd893e1-cc21-43d2-b79a-ec1c488b7616 -->

Create `api/layout.ts`. Its first function takes the files a change edits and returns the distinct folders among them:

```ts
// Two questions about a folder layout, answered by code: how many folders does one change open,
// and which imports reach into another feature's insides?

// The folders a change touches: every distinct folder among the files it edits.
export function foldersTouched(files: string[]): string[] {
  return [...new Set(files.map((f) => f.slice(0, f.lastIndexOf("/"))))].sort();
}

// The feature a file belongs to, or null if it's outside features/.
function featureOf(path: string): string | null {
  const m = path.match(/^features\/([^/]+)\//);
  return m ? m[1] : null;
}

// imports: each file, and the files it imports (already resolved to paths).
// The rules: a feature may use another feature only through that feature's index.ts,
// and shared/ may not import a feature at all.
export function violations(imports: Record<string, string[]>): string[] {
  const found: string[] = [];
  for (const [file, targets] of Object.entries(imports)) {
    const mine = featureOf(file);
    for (const target of targets) {
      const theirs = featureOf(target);
      if (theirs === null) continue; // shared/ or app code: anyone may import it
      if (file.startsWith("shared/")) {
        found.push(`${file} → ${target}: shared/ must not depend on a feature`);
      } else if (mine !== null && theirs !== mine && target !== `features/${theirs}/index.ts`) {
        found.push(`${file} → ${target}: use features/${theirs}/index.ts, not its insides`);
      }
    }
  }
  return found;
}
```

`foldersTouched` cuts each path at its last `/` and keeps each folder once. The first test feeds it the discount ticket's five files in both layouts.

**Done when** you can predict what `foldersTouched` returns for the two lists in the picture above: 5 folders, and `["features/orders"]`.

## Step 2: catch a reach inside
<!-- bite: d2a48811-9358-434c-a045-3f23385fe050 -->

`violations` is the bottom half of the same file. It's handed every file and the files it imports, and applies two rules:

1. A feature may import its own files freely, and another feature only through that feature's `index.ts`.
2. `shared/` may never import a feature, not even through `index.ts`.

The tests try four cases: orders importing customers' `index.ts`, its own repository and `shared/db.ts` (no violations); orders importing `customers.repository.ts` (one); and `shared/receipt.ts` importing `features/orders/index.ts` (one).

<details><summary>What you should see</summary>

```text
  # by layer: controllers, dtos, repositories, services, tests
  # by feature: features/orders
  # features/orders/orders.service.ts → features/customers/customers.repository.ts: use features/customers/index.ts, not its insides
ℹ tests 4
ℹ pass 4
ℹ fail 0
```

</details>

Real projects don't write this checker by hand: ESLint, NestJS, import-linter or the compiler does it, as parts 2 to 4 show. But that's all those tools are doing underneath.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py organising-by-layer-vs-by-feature-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four tests pass.

## Where by feature rots: shared/
<!-- bite: 095e2789-bbde-4473-b756-0d26be8ab0b8 -->

Every by-feature codebase grows a `shared/`, and it can become a junk drawer that quietly brings back the coupling you removed:

![Menu, customers, payments and orders all import shared. Then shared imports formatReceipt() from orders, so every feature now depends on orders, through shared](../../images/bl-shared-rot.svg)

Two rules keep it honest:

1. Code belongs in `shared/` when **two or more features already use it**, not when you guess they might.
2. `shared/` never imports a feature. If it needs to, it isn't shared. (Step 2's second rule.)

**Inside a feature, keep the layers.** By feature doesn't mean giving up controller, service and repository. Feature folders on the outside, layer files on the inside.

## Copying is sometimes right
<!-- bite: f27cd892-09c7-42bb-bd5f-41eab450072b -->

Two features with similar-looking code is fine. Pulling it into `shared/` too early ties them together, and then they need to change in different directions. **Wait until the third copy** before you extract it. The wrong shared function costs more than the copies.

And **enforce the boundary with a tool, not with discipline.** Nobody remembers an architecture rule on a deadline. Each of parts 2 to 4 ends with the setting that makes a forbidden import fail the build.

## Check your understanding
<!-- bite: 8f59e9a2-2746-4005-a40f-fb0d28ef4b1f -->

Try each one before you open the answer.

1. <!-- q: exact id="2c8e5a17" answer="4" accept="four" -->
   A by-layer backend has `controllers/`, `services/`, `repositories/`, `schemas/` and `tests/`. A change edits `services/menu.service.ts`, `repositories/menu.repository.ts`, `schemas/menu.schema.ts` and `tests/menu.test.ts`. How many folders does it open?

   <details><summary>Answer</summary>

   4: services, repositories, schemas and tests. The controller wasn't touched. By feature, all four files would be in `features/menu/`, one folder.

   </details>

2. <!-- q: mcq id="b5d07f3e" -->
   Using Step 2's rules, which import is a violation?

   - [ ] `features/payments/payments.service.ts` → `features/orders/index.ts`
   - [ ] `features/payments/payments.service.ts` → `shared/money.ts`
   - [x] `features/payments/payments.service.ts` → `features/orders/orders.repository.ts`
   - [ ] `features/payments/payments.service.ts` → `features/payments/payments.repository.ts`

   <details><summary>Answer</summary>

   Payments reaches into orders' insides. The other three use orders' public API, shared code, and payments' own file.

   </details>

3. <!-- q: gap id="91fa4c26" answers="composition root|wiring point" -->
   The one file that knows which features exist and plugs them in is called the ___.

   <details><summary>Answer</summary>

   The composition root (also called the wiring point), such as `app.ts` in Express.

   </details>

4. <!-- q: mcq id="e3a68d01" -->
   A helper that formats naira amounts is used by orders today. Payments might want it next month. Where should it live now?

   - [ ] `shared/`, because payments will probably need it
   - [x] in `features/orders/`, until a second feature really uses it
   - [ ] copied into every feature now
   - [ ] in the composition root

   <details><summary>Answer</summary>

   Only one feature uses it, so it stays in that feature. It moves to `shared/` when a second feature actually needs it, not when you guess one might.

   </details>

5. <!-- q: open id="7d4c1b98" -->
   A teammate says, "`shared/receipt.ts` only imports one small function from orders. That's harmless." Explain why it isn't.

   <details><summary>Answer</summary>

   Every feature imports `shared/`, so now every feature depends on orders through it. You can't delete or split off orders without breaking the others, and orders, which itself uses `shared/`, now sits in a circle with it. The function either belongs in `shared/` with no knowledge of orders, or stays in orders and is reached through orders' `index.ts`.

   </details>

## Your turn
<!-- bite: 8d65e51b-9846-424e-94c3-7ee4c4de883f -->

On your own, without the lab: extend `violations` with a third rule. App code in `app.ts` may import a feature's `index.ts` but nothing else of it. Write a test where `app.ts` imports `features/menu/menu.repository.ts`, and one where it imports `features/menu/index.ts`.

<details><summary>What you should see</summary>

`featureOf("app.ts")` is `null`, so today's code skips the check (`mine !== null` is false). Add a branch: if `file === "app.ts"` and the target isn't `features/${theirs}/index.ts`, push a violation such as "app.ts → features/menu/menu.repository.ts: plug features in through their index.ts". The first test finds one violation; the second finds none.

</details>

**Done when** both new tests pass and the four old ones still do.

## Before moving on
<!-- bite: 33664ee6-7a67-43a7-b310-9403c1cfe6bd -->

You can count the folders a change opens, point to the composition root, write the rule that keeps features out of each other's insides, and keep `shared/` honest.

**Folder structure is a bet about what changes together.** By layer bets you'll change all the controllers at once; by feature bets you'll change one feature from end to end. The second bet is almost always right, because that's how work arrives. [[backend/04-structuring-a-backend/04-organising-by-layer-vs-by-feature-2/index|Part 2]] does it for real in Express and React, with ESLint as the enforcer.

## Related
<!-- bite: 752884a2-00ab-4630-bbe3-0faebcf09600 -->

- [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection 1]]: how each feature's `index.ts` builds its own pieces.
- [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services 1]]: where good feature boundaries pay off.
- [[concepts/01-best-practices/01-clean-code/index|Clean Code]]: the argument between copying and abstracting.

## About this lesson
<!-- bite: 79a769cd-2c40-4049-9562-c044026d52f2 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". It's new; the framework labs in parts 2 to 4 were run.
- **Level:** beginner to intermediate. Backend section 04, part 1 of 4 on organising by layer or by feature.
- **Checked (once run):** the lab asserts the discount change opens 5 folders by layer and only `features/orders` by feature; a feature importing another's `index.ts`, its own repository and `shared/db.ts` gives no violations; a reach into `customers.repository.ts` gives one; and `shared/` importing a feature's `index.ts` gives one. The picture script asserts the same 5-against-1 count.
- **History:** split on 2026-12-01 from the August 2026 lesson "Organising by Layer vs by Feature" (about 6,700 words), which kept its id here; its sections 1 to 5 and 13 became this part, switched to Mama Put's features, and its framework sections became parts 2 to 4.
