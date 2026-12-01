---
id: 16da42cc-71da-4669-a0ed-9628b81353b3
---

# Organising by Layer vs by Feature 2: Express and React

**Express and React have no opinion about folders: you choose the layout, you write the composition root yourself, and you add an ESLint rule so one feature can't reach into another.**

## What this part is
<!-- bite: 780c767b-8e77-40e0-9b92-e91f303d0061 -->

[[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Part 1]] built the argument for feature folders and a small boundary checker by hand. This part does it in two real JavaScript stacks, a backend and a frontend, and swaps the hand-made checker for ESLint.

The verified code here uses a small shop's three features, **users**, **products** and **orders**, with a cart on the frontend. Read them as Mama Put's customers, menu and orders.

## Before you start
<!-- bite: 2737dd5d-02eb-470e-9910-4a3f14c4ba68 -->

You should have finished [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature 1]], and have written a route in Express or a component in React at least once.

After this lesson you will be able to:

1. Lay out an Express backend both ways, with one `app.use` per feature in `app.ts`.
2. Lay out a React app by feature, and connect two features with the slot pattern instead of an import.
3. Configure ESLint's `import/no-restricted-paths` so a forbidden import fails `npx eslint src`.

## The kid version first
<!-- bite: 4504674f-51a0-4eec-b4a8-12d0d85a6d51 -->

Picture a market with no stalls marked out. Anyone can set up anywhere and reach into anyone's basket. In Express and React, that's where you start: the framework draws no lines.

So you do two things yourself. You **mark out the stalls**: one folder per feature, each with one counter (its `index.ts`) where others may buy. And you **hire a guard**: ESLint, who stops anyone reaching behind another stall's counter.

**Where the analogy stops working.** A guard can be bribed or can look away. ESLint can't: in CI, a forbidden import fails the build every time, for everyone.

## Terms used in this lesson
<!-- bite: 719c5f48-70b1-4776-b810-d6456a0b47b4 -->

1. **Router**: This is a group of routes that can be mounted under one path, such as `/api/orders`. In Express it's made with `Router()`.
2. **Barrel file**: This is a file, usually `index.ts`, that re-exports a folder's public pieces so others import from the folder, not from the files inside it.
3. **Path alias**: This is a short name for a folder in imports, such as `@/` for `src/`, so you write `@/features/cart` instead of `../../features/cart`.
4. **ESLint**: This is a tool that reads your code and reports rule-breaking without running it. `import/no-restricted-paths` is one of its rules, from `eslint-plugin-import`.
5. **Zone**: This is one entry in that rule: files in a `target` folder may not import from a `from` folder, `except` the files listed.
6. **Slot**: This is a component prop that takes something to render, such as `renderAction`, so the component can show another feature's piece without importing it.

## Express by layer
<!-- bite: 93a18e73-9737-4cab-a4ad-fa18912b831d -->

Express has no opinion at all, so you choose the layout and you write the composition root yourself.

```text
src/
├── app.ts                  creates the app, mounts routes/index.ts
├── server.ts               app.listen(...)
├── routes/
│   ├── index.ts            mounts every router — the composition root
│   ├── orders.routes.ts
│   └── users.routes.ts
├── controllers/
│   ├── orders.controller.ts
│   └── users.controller.ts
├── services/
├── repositories/
└── validators/
```

## Express by layer: the wiring
<!-- bite: e4849fe4-7bc5-4f05-a489-0ec31d4c612d -->

```ts
// src/routes/orders.routes.ts — fragment
import { Router } from "express";
import * as ordersController from "../controllers/orders.controller";

export const ordersRouter = Router();
ordersRouter.get("/", ordersController.list);
ordersRouter.post("/", ordersController.create);
```

```ts
// src/routes/index.ts — fragment
import { Router } from "express";
import { ordersRouter } from "./orders.routes";
import { usersRouter } from "./users.routes";

export const api = Router();
api.use("/orders", ordersRouter);
api.use("/users", usersRouter);
```

```ts
// src/app.ts — fragment
import express from "express";
import { api } from "./routes";

export const app = express();
app.use(express.json());
app.use("/api", api);
```

## Express by feature
<!-- bite: 82760155-2517-4f73-b9b4-cb1bb9d5fe2e -->

```text
src/
├── app.ts                       composition root: one app.use per feature
├── server.ts
├── features/
│   ├── orders/
│   │   ├── index.ts             public API: the router factory + public types
│   │   ├── orders.controller.ts
│   │   ├── orders.service.ts
│   │   ├── orders.repository.ts
│   │   ├── orders.schema.ts     request validation
│   │   └── orders.test.ts
│   └── users/
│       ├── index.ts
│       └── ...
└── shared/
    ├── db.ts
    ├── errors.ts
    └── middleware/auth.ts
```

## Express by feature: the wiring
<!-- bite: dd3f90b1-756e-4829-80a9-57a1925757d4 -->

Each feature exports **one function that builds its router**. The feature wires its own service and repository inside, so `app.ts` never learns about them:

```ts
// src/features/orders/index.ts — fragment
import { Router } from "express";
import { db } from "../../shared/db";
import { requireAuth } from "../../shared/middleware/auth";
import { makeOrdersController } from "./orders.controller";
import { OrdersRepository } from "./orders.repository";
import { OrdersService } from "./orders.service";

export function ordersRouter(): Router {
  const service = new OrdersService(new OrdersRepository(db));
  const controller = makeOrdersController(service);

  const router = Router();
  router.use(requireAuth);
  router.get("/", controller.list);
  router.post("/", controller.create);
  return router;
}

export type { Order } from "./orders.types";
```

```ts
// src/app.ts — fragment
import express from "express";
import { ordersRouter } from "./features/orders";
import { usersRouter } from "./features/users";
import { errorHandler } from "./shared/errors";

export const app = express();
app.use(express.json());
app.use("/api/users", usersRouter());
app.use("/api/orders", ordersRouter());
app.use(errorHandler); // error handlers go last
```

Deleting orders is now `rm -rf src/features/orders` plus two lines in `app.ts`, and the type checker lists anything else that still referenced it.

**Done when** you can point to the one file that knows which features exist (`src/app.ts`) and say what deleting orders takes.

## Express: enforcing the boundary
<!-- bite: c64aa84f-cb36-4b54-822f-b69b8e2a6f7a -->

`eslint-plugin-import`'s `no-restricted-paths` rule works on **resolved file paths**, so it catches `../users/users.repository` and `@/features/users/users.repository` alike. The zones are generated from the folder listing, so adding a feature folder protects it automatically:

```bash
npm i -D eslint eslint-plugin-import typescript-eslint eslint-import-resolver-typescript
```

## Express: the ESLint config
<!-- bite: d2b3a728-a902-4e08-b840-157bec14bef4 -->

```js
// eslint.config.js — verified with ESLint 9.39, eslint-plugin-import 2.32
import { readdirSync } from "node:fs";
import importPlugin from "eslint-plugin-import";
import tseslint from "typescript-eslint";

// One zone per (feature, other feature) pair: a feature may import another
// feature's index.ts, and nothing else from it.
const features = readdirSync("./src/features");
const featureZones = features.flatMap((feature) =>
  features
    .filter((other) => other !== feature)
    .map((other) => ({
      target: `./src/features/${feature}`,
      from: `./src/features/${other}`,
      except: ["./index.ts"],
      message: `Import ${other} through features/${other}/index.ts, not its internals.`,
    })),
);

export default tseslint.config({
  files: ["src/**/*.{ts,tsx}"],
  languageOptions: { parser: tseslint.parser },
  plugins: { import: importPlugin },
  settings: { "import/resolver": { typescript: true } },
  rules: {
    "import/no-restricted-paths": [
      "error",
      {
        zones: [
          ...featureZones,
          { target: "./src/shared", from: "./src/features", message: "shared/ must not depend on a feature." },
        ],
      },
    ],
  },
});
```

## Express: what ESLint reports
<!-- bite: 618ee8e8-d09a-4f1a-917b-f7504caa0e74 -->

Run from the project root (the `readdirSync` path is relative to it): `npx eslint src`. Against a test tree, `import { findUser } from "../users"` passed, and these three failed:

```text
src/features/orders/bad-alias.ts
  1:26  error  Unexpected path "@/features/users/users.repository" imported in restricted zone. Import users through features/users/index.ts, not its internals  import/no-restricted-paths
src/features/orders/bad.ts
  1:26  error  Unexpected path "../users/users.repository" imported in restricted zone. ...
src/shared/bad-shared.ts
  1:26  error  Unexpected path "../features/users" imported in restricted zone. shared/ must not depend on a feature  import/no-restricted-paths
```

![Four test files and what ESLint says. features/orders/good.ts importing features/users/index.ts passes. features/orders/bad.ts importing ../users/users.repository fails. features/orders/bad-alias.ts importing @/features/users/users.repository fails. shared/bad-shared.ts importing features/users fails, because shared must not depend on a feature](../../images/bl-express-zones.svg)

## React by type
<!-- bite: 04c235ff-e34d-4b8a-891d-2139e66d672c -->

**This is the one frontend developers most need.** Most React projects start with type folders — `components/`, `hooks/`, `services/` — because that's what the first tutorial did, and by the time the app has twenty screens `components/` holds eighty files from every part of the product.

```text
src/
├── components/   Button.tsx  CartItem.tsx  CartSummary.tsx  ProductCard.tsx  LoginForm.tsx  ...
├── hooks/        useCart.ts  useProducts.ts  useAuth.ts
├── services/     cartApi.ts  productsApi.ts  authApi.ts
├── store/        cartSlice.ts  authSlice.ts
├── types/        cart.ts  product.ts  user.ts
├── pages/        CartPage.tsx  ProductsPage.tsx  LoginPage.tsx
└── utils/
```

Changing how the cart total works touches `components/`, `hooks/`, `services/`, `store/` and `types/`. Deleting the cart means finding every cart file in five folders, and `Button.tsx` (used everywhere) sits beside `CartItem.tsx` (used in one place) with nothing to tell them apart.

## React by feature
<!-- bite: 45af40af-a259-4e42-a5cc-8ae617547577 -->

```text
src/
├── main.tsx
├── app/                         composition root
│   ├── App.tsx
│   ├── providers.tsx            query client, theme, auth context
│   ├── router.tsx               maps each URL to a route component
│   └── routes/
│       ├── ProductsRoute.tsx    composes products + cart
│       └── CartRoute.tsx
├── features/
│   ├── cart/
│   │   ├── api/                 getCart.ts  addToCart.ts   (fetching + query hooks)
│   │   ├── components/          CartItem.tsx  CartSummary.tsx  AddToCartButton.tsx
│   │   ├── hooks/               useCartTotal.ts
│   │   ├── types.ts
│   │   └── index.ts             the only file outsiders may import
│   ├── products/
│   └── auth/
└── shared/
    ├── ui/                      Button.tsx  Modal.tsx  Input.tsx  (no business knowledge)
    ├── lib/                     apiClient.ts  formatMoney.ts
    └── hooks/                   useDebounce.ts
```

```ts
// src/features/cart/index.ts — verified
export { AddToCartButton } from "./components/AddToCartButton";
```

A real one also exports `CartSummary`, `useCart`, and `export type { Cart } from "./types"` — whatever the rest of the app genuinely needs, and no more.

## React: one feature needs another
<!-- bite: e0000f31-91d3-4b33-b53c-aa8bfa3be577 -->

The product list needs an "Add to cart" button. The tempting fix is for `products/` to import from `cart/`. Do that a few times and every feature depends on every other.

The cleaner answer uses something React is built for: **composition**. The product list doesn't know about carts — it accepts a slot. The route, which lives in `app/`, is allowed to know about both features and connects them:

```tsx
// src/features/products/components/ProductList.tsx — verified (lints clean)
type Product = { id: string; name: string };

export function ProductList({ renderAction }: { renderAction: (p: Product) => React.ReactNode }) {
  const products: Product[] = [{ id: "1", name: "Mug" }];
  return (
    <ul>
      {products.map((p) => (
        <li key={p.id}>
          {p.name} {renderAction(p)}
        </li>
      ))}
    </ul>
  );
}
```

## React: the route connects them
<!-- bite: 1dc41acb-1bde-456e-88b2-7b22128e2fa3 -->

```tsx
// src/app/routes/ProductsRoute.tsx — verified (lints clean)
import { AddToCartButton } from "@/features/cart";
import { ProductList } from "@/features/products";

export function ProductsRoute() {
  return <ProductList renderAction={(p) => <AddToCartButton productId={p.id} />} />;
}
```

Now `products` can be reused on a wishlist page with a different button, and deleting `cart` breaks only the route that composed it.

![ProductsRoute in app/routes knows both features: it renders ProductList from features/products and passes AddToCartButton from features/cart in as renderAction. ProductList never imports anything from cart](../../images/bl-react-slot.svg)

## React: the @/ alias
<!-- bite: 9de906b1-028b-400e-b105-42c25f6bad32 -->

```json
// tsconfig.app.json (Vite's template) — add under compilerOptions
"paths": { "@/*": ["./src/*"] }
```

```ts
// vite.config.ts — fragment
import { fileURLToPath, URL } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
});
```

TypeScript needs `paths` to type-check the import; Vite needs `alias` to actually bundle it. Forgetting one gives "works in the editor, fails in the browser" or the reverse.

## React: enforcing the boundary
<!-- bite: a3d9251b-7453-4bd4-ad03-d9bf147ecb44 -->

The frontend version is **stricter** than the Express one: features may not import each other at all, and dependencies flow one way — `shared → features → app`.

```js
// eslint.config.js — verified with ESLint 9.39, eslint-plugin-import 2.32
import { readdirSync } from "node:fs";
import importPlugin from "eslint-plugin-import";
import tseslint from "typescript-eslint";

const features = readdirSync("./src/features");

export default tseslint.config({
  files: ["src/**/*.{ts,tsx}"],
  languageOptions: { parser: tseslint.parser },
  plugins: { import: importPlugin },
  settings: { "import/resolver": { typescript: true } },
  rules: {
    "import/no-restricted-paths": [
      "error",
      {
        zones: [
          // 1. Features never import each other. Compose them in app/ instead.
          ...features.map((feature) => ({
            target: `./src/features/${feature}`,
            from: "./src/features",
            except: [`./${feature}`],
          })),
          // 2. One direction only: shared → features → app.
          { target: "./src/features", from: "./src/app" },
          { target: "./src/shared", from: ["./src/features", "./src/app"] },
        ],
      },
    ],
  },
});
```

## React: what ESLint reports
<!-- bite: 4d2a3338-df6f-4926-ba8f-9dc1261707cb -->

With the files above, `ProductsRoute.tsx` passes. Adding `import { AddToCartButton } from "@/features/cart"` inside `features/products/` fails with `Unexpected path "@/features/cart" imported in restricted zone`.

This is the structure [Bulletproof React](https://github.com/alan2207/bulletproof-react) documents, and it's worth reading its `docs/project-structure.md` once.

![Imports flow one way. app may import features/products and features/cart; both features may import shared; features/products importing features/cart is forbidden](../../images/bl-react-direction.svg)

## Next.js App Router
<!-- bite: c69eeb52-c46e-4821-bb3f-5a5d1b5c7da7 -->

In Next.js the `app/` folder **is** the router — each folder is a URL segment — so it's organised by route, which is close to by-feature for pages but not for logic. Keep it thin:

```text
src/
├── app/
│   ├── products/page.tsx        imports from @/features/products and @/features/cart
│   └── cart/page.tsx
├── features/                    same shape as above
└── shared/
```

`create-next-app` already configures the `@/*` alias. Folders prefixed with an underscore (`app/cart/_components/`) are ignored by the router, so small route-only pieces can sit beside their page; anything reused or containing logic goes in `features/`.

## Run the lab
<!-- bite: 593aec8f-495a-45c7-8246-ca33b7069278 -->

**Lab:** the Express and React files above are in `labs/eslint/` beside this lesson, with a bad import planted in each tree. From the vault root, `python3 labs/run.py organising-by-layer-vs-by-feature-2/eslint` installs ESLint (`npm ci`, so it needs the network the first time), lints both trees, checks the good files pass and the bad ones fail with the messages above, and checks this page still shows the same code.

**Done when** the lab passes: the good imports lint clean, and every bad one is reported.

## Check your understanding
<!-- bite: 8b4d1c6e-25f7-4a90-b3e8-0d9c7f1a6e52 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0a6f3d92" -->
   In a by-feature Express app, `src/features/payments/payments.service.ts` writes `import { findCustomer } from "@/features/customers/customers.repository"`. What does the ESLint config above do?

   - [ ] nothing: the rule only checks relative paths like `../`
   - [x] reports it, because the rule works on resolved file paths, so the alias is caught too
   - [ ] reports it only if `customers/index.ts` doesn't exist
   - [ ] rewrites it to import from `index.ts`

   <details><summary>Answer</summary>

   `no-restricted-paths` resolves the import to a real file first, so `@/features/customers/customers.repository` and `../customers/customers.repository` are the same file, in a restricted zone.

   </details>

2. <!-- q: exact id="5c1e94b7" answer="2" accept="two" -->
   A by-feature Express app has `features/menu`, `features/orders` and `features/customers`, and `app.ts` mounts each with one `app.use` line. You delete `features/menu`. How many lines in `app.ts` must go (its import and its `app.use`)?

   <details><summary>Answer</summary>

   2: the `import { menuRouter } from "./features/menu"` line and the `app.use("/api/menu", menuRouter())` line. The type checker then lists anything else that still referred to menu.

   </details>

3. <!-- q: mcq id="e8b2c450" -->
   Mama Put's React app shows a "Reorder" button from `features/orders` on each dish in `features/menu`'s list. Where should the two be connected?

   - [ ] `features/menu` imports the button from `@/features/orders`
   - [ ] the button moves to `shared/ui`
   - [x] a route in `app/` renders the menu list and passes the button in through a slot prop
   - [ ] `features/orders` imports the menu list and wraps it

   <details><summary>Answer</summary>

   Features never import each other. The route in `app/` may know both, so it passes `ReorderButton` into the list's `renderAction`-style prop. Deleting orders then breaks only that route.

   </details>

4. <!-- q: gap id="73d0f1ae" answers="paths|tsconfig;alias|vite.config|vite" -->
   For the `@/` alias, TypeScript needs `___` in tsconfig to type-check the import, and Vite needs `___` in its config to bundle it.

   <details><summary>Answer</summary>

   `paths` in tsconfig, and `resolve.alias` in `vite.config.ts`. Forget one and it works in the editor but fails in the browser, or the reverse.

   </details>

5. <!-- q: open id="b49e2c06" -->
   A `CartItem` row is shown on the cart page and in the checkout summary. Where should it live? Does your answer change if it's a plain row with a picture, a name and a price that knows nothing about carts?

   <details><summary>Answer</summary>

   If only the cart feature uses it (with checkout part of cart), it lives in `features/cart/components/`, exported from `index.ts` only if something outside needs it. If it's a pure display row with no cart knowledge and two features already use it, it's a `shared/ui` component that takes props. The deciding question is "does it know about the cart?", not "is it a component?".

   </details>

## Your turn
<!-- bite: 9b8267f1-3e1a-493d-af6f-e848e1fe2794 -->

On your own, without the lab: build Mama Put's backend in Express with three features, menu, customers and orders, each with a list and a create route and an in-memory store. Placing an order must check the customer exists, through `features/customers/index.ts`. Build it by layer first and commit; then convert it to by feature with one `app.use` per feature, and add the ESLint config above.

<details><summary>What you should see</summary>

After the move, `app.ts` has three imports and three `app.use` lines, and nothing else knows which features exist. Planting `import { customers } from "../customers/customers.repository"` in the orders service makes `npx eslint src` fail with "Import customers through features/customers/index.ts, not its internals." Deleting `features/menu` and its two lines leaves an app that starts, with the customers and orders tests still passing.

</details>

**Done when** the deep import fails the lint, and deleting menu takes one folder and two lines.

## Before moving on
<!-- bite: 97d1def1-abd8-47a6-8bdf-0d1b6b041d2b -->

You can lay out Express and React by feature, write the composition root, connect two React features without an import, and make ESLint enforce it.

In Express and React you drew every line yourself. Some frameworks draw them for you: NestJS's modules and Django's apps are feature folders already. [[backend/04-structuring-a-backend/05-organising-by-layer-vs-by-feature-3/index|Part 3]] shows what they give you free, and the one thing each still leaves to you.

## Related
<!-- bite: 7bc9ff1e-46b6-4ebe-8813-bd8394b9b48e -->

- [[backend/frameworks/express/index|Express]]: the framework subject, which builds Mama Put's whole backend this way.
- [[frontend/02-structuring-a-frontend/01-components-and-composition|Components and composition]]: the React side of the slot pattern.
- [Bulletproof React](https://github.com/alan2207/bulletproof-react): the frontend structure this follows; read its `docs/project-structure.md` once.

## About this lesson
<!-- bite: 12fa9a91-398c-48ed-8388-cbb98b141140 -->

- **Level:** beginner to intermediate. Backend section 04, part 2 of 4 on organising by layer or by feature.
- **Checked:** the ESLint configs and the React files marked verified were run with ESLint 9.39 and eslint-plugin-import 2.32; the lab lints a good and a bad tree for both and asserts which imports fail. The Express routers and `app.ts` are fragments (the wiring only), not a runnable project.
- **History:** split on 2026-12-01 from sections 6 and 8 of the August 2026 lesson "Organising by Layer vs by Feature". The verified code keeps that lesson's shop names (users, products, orders, cart) so the lab still matches it.
