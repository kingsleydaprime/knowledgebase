---
id: 9ef2bb3e-4ddd-4c1c-97b8-7cca5dc60445
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

In part 1 the schemas learnt to describe themselves. So how do we put them together into one OpenAPI document per version, show it as a page, and make sure it never drifts from the code?

## Before you start
<!-- bite: 362b44cd-e4ed-402f-8c9c-d4047ba2c428 -->

You should have `.meta()` on the menu schemas and `DishV1Schema` and `DishV2Schema` from [[backend/frameworks/express/03-designing-the-api-properly/022-api-docs-1|API Docs with OpenAPI 1]].

After this lesson you will be able to:

1. Describe your API in an OpenAPI document: paths, parameters, bodies, responses and errors.
2. Serve interactive docs for both versions, and mark v1's routes as deprecated.
3. Save the document as a file that other tools (linters, client generators, tests) can use, and review it in diffs.

## What an OpenAPI document holds
<!-- bite: 0e2394b9-96ba-433d-ab00-b88fe4ef83f5 -->

An OpenAPI document is one JSON object: some information about the API, a list of **paths** (each with its operations, parameters, bodies and responses), and **components** that are written once and referred to everywhere.

This is part 2 of 2. We build the document from the schemas plus a few lines written by hand, serve it with Swagger UI, and add the habits that keep it true.

## Where we stopped
<!-- bite: 948131de-17ab-4c27-a9ca-cfd8b4fd8a71 -->

Part 1 gave us schemas that carry descriptions and turn into JSON Schema. Nothing collects them into a document yet, and there's no `/docs` page.

## Terms used in this lesson
<!-- bite: ba0ff82c-5107-44bd-a157-3fa1f31cf9c8 -->

1. **Path**: In OpenAPI, this is one route pattern, like `/menu/{id}`. Under it go its **operations**: `get`, `post`, `patch`, `delete`.
2. **Operation**: This is one method on one path, with its summary, parameters, request body and responses.
3. **Component**: This is a reusable piece of the document, like the `Problem` schema, written once and referred to by `$ref` wherever it's needed.
4. **Security scheme**: This is how the document describes authentication, like "send a key in the `X-Staff-Key` header".
5. **Swagger UI**: This is a web page that reads an OpenAPI document and shows interactive docs, with a "Try it out" button for every operation.

## Step 1: build the document
<!-- bite: ffbe8342-f457-40de-aaf1-8d9e6400c2a0 -->

`src/docs/openapi.ts`:

```ts
import { z } from "zod";
import type { MenuVersion } from "../menu/menu.versions.ts";
import { ListMenuQuerySchema, DishIdSchema, DishChangesSchema } from "../menu/menu.schemas.ts";

type JsonSchema = Record<string, any>;

const json = (schema: z.ZodType, io: "input" | "output" = "output"): JsonSchema => {
  const { $schema, ...rest } = z.toJSONSchema(schema, { io }) as JsonSchema;
  return rest;
};

function queryParameters(schema: z.ZodType) {
  const s = json(schema, "input");
  return Object.entries(s.properties ?? {}).map(([name, prop]) => ({
    name,
    in: "query",
    required: (s.required ?? []).includes(name),
    description: (prop as JsonSchema).description,
    schema: prop,
  }));
}

const ref = (name: string) => ({ $ref: `#/components/schemas/${name}` });
const problem = (description: string) => ({
  description,
  content: { "application/problem+json": { schema: ref("Problem") } },
});
const wrapped = (description: string, data: JsonSchema, meta?: JsonSchema) => ({
  description,
  content: {
    "application/json": {
      schema: {
        type: "object",
        required: meta ? ["data", "meta"] : ["data"],
        properties: meta ? { data, meta } : { data },
      },
    },
  },
});

export function buildOpenApi(name: "v1" | "v2", menu: MenuVersion, opts: { deprecated: boolean }) {
  const dish = ref("Dish");
  const staffOnly = [{ staffKey: [] }];
  const deprecated = opts.deprecated;

  return {
    openapi: "3.1.0",
    info: {
      title: "Mama Put API",
      version: name,
      description: deprecated
        ? "**v1 is deprecated** and stops working on 1 June 2027. Please move to v2."
        : "Menu and orders for Mama Put. Every success is `{ data }`; every error is a problem.",
    },
    servers: [{ url: `/${name}` }],
    tags: [{ name: "Menu" }, { name: "Orders" }],
    components: {
      securitySchemes: {
        staffKey: { type: "apiKey", in: "header", name: "X-Staff-Key", description: "Kitchen staff only." },
      },
      schemas: {
        Dish: json(menu.DishSchema),
        NewDish: json(menu.NewDishBody, "input"),
        DishChanges: json(DishChangesSchema, "input"),
        PageMeta: {
          type: "object",
          properties: {
            page: { type: "integer" }, limit: { type: "integer" },
            total: { type: "integer" }, totalPages: { type: "integer" },
          },
        },
        Problem: {
          type: "object",
          required: ["type", "title", "status", "code"],
          properties: {
            type: { type: "string", format: "uri" },
            title: { type: "string" },
            status: { type: "integer" },
            detail: { type: "string" },
            code: { type: "string", description: "Check this in code, e.g. `dish-unavailable`." },
            requestId: { type: "string" },
            errors: {
              type: "array",
              description: "Only for `invalid-request`: everything that was wrong.",
              items: {
                type: "object",
                properties: { in: { type: "string" }, path: { type: "string" }, message: { type: "string" } },
              },
            },
          },
        },
      },
    },
    paths: {
      "/menu": {
        get: {
          tags: ["Menu"], operationId: "listDishes", deprecated,
          summary: "List dishes, a page at a time",
          parameters: queryParameters(ListMenuQuerySchema),
          responses: {
            200: wrapped("A page of dishes", { type: "array", items: dish }, ref("PageMeta")),
            400: problem("A query parameter is not valid"),
          },
        },
        post: {
          tags: ["Menu"], operationId: "addDish", deprecated, security: staffOnly,
          summary: "Add a dish to the menu",
          requestBody: { required: true, content: { "application/json": { schema: ref("NewDish") } } },
          responses: {
            201: wrapped("The new dish", dish),
            400: problem("The body is not valid"),
            401: problem("Missing or wrong staff key"),
          },
        },
      },
      "/menu/{id}": {
        parameters: [{ name: "id", in: "path", required: true, schema: json(DishIdSchema).properties.id }],
        get: {
          tags: ["Menu"], operationId: "getDish", deprecated, summary: "Get one dish",
          responses: { 200: wrapped("The dish", dish), 404: problem("No dish with that id") },
        },
        patch: {
          tags: ["Menu"], operationId: "changeDish", deprecated, security: staffOnly,
          summary: "Change some fields of a dish",
          requestBody: { required: true, content: { "application/json": { schema: ref("DishChanges") } } },
          responses: {
            200: wrapped("The changed dish", dish),
            400: problem("The body is not valid"), 401: problem("Missing or wrong staff key"),
            404: problem("No dish with that id"),
          },
        },
        delete: {
          tags: ["Menu"], operationId: "removeDish", deprecated, security: staffOnly,
          summary: "Remove a dish",
          responses: {
            204: { description: "Removed" },
            401: problem("Missing or wrong staff key"), 404: problem("No dish with that id"),
            409: problem("The dish has orders (`dish-has-orders`); mark it unavailable instead"),
          },
        },
      },
      // "/orders" and "/orders/{id}" follow the same pattern: see the practice.
    },
  };
}
```

Yes, it's long. But read what's written by hand and what isn't:

1. **By hand:** each route's summary, which errors it can give and what they mean, and which routes need the staff key. These are *decisions*, and only a person knows them.
2. **Generated:** every shape. The dish, the bodies, all eight query parameters with their limits and defaults, the id pattern. Change a schema and the docs change with it.

The `Problem` schema and `PageMeta` are **components**: written once, used everywhere with `ref(...)`. And `deprecated` comes from the same flag that decides the `Deprecation` header, so the docs and the headers always agree about v1.

## Step 2: serve it
<!-- bite: 2ecbf12d-e110-4654-8635-b9dac392f15e -->

```bash
npm install swagger-ui-express
npm install --save-dev @types/swagger-ui-express
```

In `app.ts`, **before** the API routers and the v1 alias:

```ts
import swaggerUi from "swagger-ui-express";
import { buildOpenApi } from "./docs/openapi.ts";
import { menuV1, menuV2 } from "./menu/menu.versions.ts";

const docs = {
  v1: buildOpenApi("v1", menuV1, { deprecated: true }),
  v2: buildOpenApi("v2", menuV2, { deprecated: false }),
};

app.get("/v1/openapi.json", (req, res) => res.json(docs.v1));
app.get("/v2/openapi.json", (req, res) => res.json(docs.v2));
app.use(
  "/docs",
  swaggerUi.serve,
  swaggerUi.setup(undefined, {
    explorer: true,
    swaggerOptions: {
      urls: [
        { url: "/v2/openapi.json", name: "v2" },
        { url: "/v1/openapi.json", name: "v1 (deprecated)" },
      ],
    },
  }),
);
```

Open `http://localhost:3000/docs` in a browser. You'll see every menu route, grouped under "Menu", with a version picker at the top. Click `GET /menu`, then "Try it out": every query parameter has its own box, its default filled in, and its limits shown. Click "Execute" and the page sends a real request to your app. Switch to v1, and every operation is greyed out and marked deprecated.

The documents are built **once**, when the app starts, not on every request. They only change when the code changes.

(Why not mount the docs only in development? Because the phone team, Paystack's reviewers and future you all need them. For a private API you might put `/docs` behind the staff key. For a public one, open docs are a feature.)

## Step 3: keep the document honest
<!-- bite: 7e51b65a-bc8d-43cc-91e2-0c66f35fae09 -->

Generating from schemas stops most drift. Three more habits stop the rest.

**1. Save it as a file, and commit it.** Add a script that writes the documents to disk:

```ts
// src/docs/write.ts
import { writeFile, mkdir } from "node:fs/promises";
import { buildOpenApi } from "./openapi.ts";
import { menuV1, menuV2 } from "../menu/menu.versions.ts";

await mkdir("openapi", { recursive: true });
await writeFile("openapi/v1.json", JSON.stringify(buildOpenApi("v1", menuV1, { deprecated: true }), null, 2) + "\n");
await writeFile("openapi/v2.json", JSON.stringify(buildOpenApi("v2", menuV2, { deprecated: false }), null, 2) + "\n");
console.log("wrote openapi/v1.json and openapi/v2.json");
```

```json
"openapi": "node src/docs/write.ts"
```

Now every change to the API shows up as a change to `openapi/v2.json` in your git diff. A reviewer can see "this pull request removes `portionsLeft` from v2", which is a breaking change, before it ships. In [[backend/frameworks/express/08-production/091-ci-and-deployment-1|CI and Deployment 1]], CI fails if the committed file doesn't match the code.

**2. Lint it.** A linter checks the document follows the OpenAPI rules and common good practice:

```bash
npx @redocly/cli lint openapi/v2.json
```

**3. Test the real responses against it.** In [[backend/frameworks/express/04-who-can-do-what/034-testing-2|Testing 2]], our tests check that what the API actually sends matches the document. That's the final lock: the docs, the schemas and the running code all have to agree.

## Seeing the document kept honest
<!-- bite: 842aebb8-a2c4-4b64-8387-d161a986ab14 -->

The document goes three places: served to people, written to files, and checked.

![Keeping the document honest: buildOpenApi runs for v1 and v2, the documents are served at /v1/openapi.json, /v2/openapi.json and /docs, and npm run openapi writes committed files that show every change in git diff, are linted with Redocly and are checked against real responses in the tests](../../../images/ex-docs-honest.svg)

## What the phone team gets for free
<!-- bite: 865df3b8-ccfb-43eb-a140-4051b9a2ec5c -->

Because the document is a standard, other tools can use it. The phone team can generate TypeScript types for every request and response:

```bash
npx openapi-typescript http://localhost:3000/v2/openapi.json -o mama-put-api.d.ts
```

Now their code knows `price.amount` is a number and `priceNaira` doesn't exist in v2, without anyone sending a WhatsApp message. Tools exist for Kotlin, Swift and Dart too. Your API's shape has become something other people's compilers can check.

## The TypeScript in this lesson
<!-- bite: cdbc9ef8-c2e9-43e2-a69a-425c2ddafc1d -->

1. **`const { $schema, ...rest } = ...`**: Take the `$schema` field out (OpenAPI doesn't want it inside each schema) and keep everything else in `rest`.
2. **`Record<string, any>`**: An object with any keys and values we won't check. We use it here because the OpenAPI document is a big free-form structure, and typing every corner of it would be more code than the document itself. It's a deliberate, local choice.
3. **`s.properties ?? {}`**: If there are no properties, use an empty object, so `Object.entries` still works.
4. **`(prop as JsonSchema).description`**: `Object.entries` gives each value as `any` here, and the assertion just makes our intention clear.

## The TypeScript in this lesson, continued
<!-- bite: ba600af6-7e03-4e1e-8276-32c07bd29be2 -->

The rest of the TypeScript this lesson used.

5. **Object keys like `200:` and `"/menu/{id}":`**: Object keys can be numbers or any text in quotes. OpenAPI uses status codes and paths as keys.
6. **`import swaggerUi from "swagger-ui-express"`**: A default import from a package written in older JavaScript. Node and TypeScript let you import it like a modern one.
7. **`mkdir("openapi", { recursive: true })`**: Create the folder, and don't fail if it already exists.

## Your project so far
<!-- bite: 8a78b2ea-4895-49ab-ba9a-88d057c41164 -->

```text
mama-put-api/
├── .env  ·  .env.example  ·  .gitignore  ·  tsconfig.json
├── package.json                  ← swagger-ui-express added; new "openapi" script
├── migrations/   001 … 007
├── openapi/
│   ├── v1.json                   ← NEW: generated, committed, reviewed in diffs
│   └── v2.json                   ← NEW
└── src/
    ├── server.ts
    ├── app.ts                    ← /v1/openapi.json, /v2/openapi.json and /docs, before the API routers
    ├── api.ts
    ├── docs/
    │   ├── openapi.ts            ← NEW: buildOpenApi(name, menu, { deprecated })
    │   └── write.ts              ← NEW: npm run openapi writes the files
    ├── db/        pool.ts · transaction.ts · migrate.ts · seed.ts
    ├── menu/
    │   ├── menu.schemas.ts       ← fields now carry .meta() descriptions and examples
    │   ├── menu.versions.ts      ← DishV1Schema, DishV2Schema; presenters typed from them
    │   └── menu.routes.ts · menu.types.ts · menu.repository.ts · menu.pg-repository.ts · menu.service.ts
    ├── orders/    (unchanged)
    └── shared/    deprecated.ts · choose-version.ts · cursor.ts · pick.ts · errors.ts · request-id.ts
                   validate.ts · log-requests.ts · kitchen-only.ts · not-found.ts · error-handler.ts
```

## Common mistakes
<!-- bite: b6325b3c-6a45-4ffd-94c1-583916035bd5 -->

1. **Documenting only the happy path.** The errors are what client developers struggle with most. List every error each route can give, with its `code`.
2. **Mounting `/docs` after the v1 alias or the 404 handler.** Something else answers first. Docs go before the routers.
3. **Building the document on every request.** It only changes when the code does. Build it once.
4. **One document for two versions.** Each version has its own shapes; each gets its own document.
5. **Never looking at the diff.** The committed `openapi/*.json` is your early warning for breaking changes. Read it in reviews.

## Check your understanding
<!-- bite: 88261f15-c431-4c65-9539-378896fab603 -->

Try each one before you open the answer.

1. <!-- q: open id="cf3fd7c8" -->
   Which parts of Mama Put's OpenAPI document are written by hand, and which are generated? Why the split?

   <details><summary>Answer</summary>

   Summaries, which errors each route returns and what they mean, and security requirements are written by hand, because they're decisions only a person knows. Every data shape (bodies, responses, parameters) is generated from the zod schemas, because those already exist and must stay in step with the code.

   </details>

2. <!-- q: mcq id="7b5b0e4d" -->
   The query schema turns `sort=priceNaira,-name` into a list of objects. Which form should the docs describe for that parameter?

   - [x] The input form: the text the client sends
   - [ ] The output form: the parsed list
   - [ ] Both, as two parameters
   - [ ] Neither; query parameters aren't documented

   <details><summary>Answer</summary>

   The client sends the *input* form, text like `"priceNaira,-name"`; the parsed list is only what our code sees. That's why `queryParameters` uses `{ io: "input" }`.

   </details>

3. <!-- q: open id="ee9c4894" -->
   How does committing `openapi/v2.json` help catch a breaking change?

   <details><summary>Answer</summary>

   Any change to the API changes the file, so it shows up in the pull request's diff. A reviewer sees a field removed or renamed and can stop it, or insist on a new version, before it reaches customers.

   </details>

4. <!-- q: mcq id="d2673d51" -->
   `/docs` is mounted after the v1 alias router and the catch-all 404. What happens when you open `/docs`?

   - [x] Another router or the 404 answers first, and the docs never show
   - [ ] The docs show, because Express tries every route
   - [ ] Express throws at startup
   - [ ] The docs show only for v1

   <details><summary>Answer</summary>

   Something mounted earlier answers first, so the docs page is never reached. Docs go before the routers.

   </details>

5. <!-- q: gap id="146ac2ed" answers="ref" -->
   The reusable `Problem` schema is written once under components and pointed at everywhere else with `$___`.

   <details><summary>Answer</summary>

   `$ref`.

   </details>

## Practice
<!-- bite: 128b5682-7442-41bf-a101-89401e342aee -->

1. Document `/orders` and `/orders/{id}`, including `GET /orders` with its cursor (`meta.nextCursor`), and every error code `POST /orders` can give (`invalid-request`, `dish-not-found`, `dish-unavailable`, `too-many-plates`, `not-enough-portions`).
2. Add the `Deprecation` and `Sunset` response headers to every v1 operation's 200 response in the v1 document.
3. Run `npm run openapi`, then `npx @redocly/cli lint openapi/v2.json`, and fix every error it reports.

**Done when** `/docs` shows menu and orders for both versions, the "Try it out" button works for placing an order, the linter reports no errors, and `git diff openapi/` after adding a field to `DishV2Schema` shows exactly that field.

## Before moving on
<!-- bite: 0b3c9245-8fc3-4dc4-b0e4-cd7907e03e54 -->

Mama Put API now describes itself. The docs come from the same schemas that guard the door, they're served for both versions, and every change shows up in review.

Look at the `security` lines you just wrote, though: `X-Staff-Key`. One shared secret, the same for every cook, that never expires, written into the docs for anyone to see is in the header. And customers have no accounts at all: anyone can see any order by guessing its id. Real backends know *who* is calling. That's authentication.

**Next:** [[backend/frameworks/express/04-who-can-do-what/024-authentication-1|Authentication 1]]. Storing passwords so a stolen database gives nothing away, and choosing between sessions and tokens.

## Related
<!-- bite: efe75c32-000e-4ed0-ac2b-af4a7000377d -->

- [[backend/frameworks/express/03-designing-the-api-properly/022-api-docs-1|Previous: API Docs with OpenAPI 1]]
- [[backend/frameworks/fastapi/index|FastAPI]] — generates OpenAPI from type hints automatically, for comparison

## About this lesson
<!-- bite: ef89df85-da3b-4323-ae41-e0672851c750 -->

**Level:** Intermediate. Lesson 23, part 2 of 2 on API docs, in [[backend/frameworks/express/index|Express]]. Covers a hand-written document skeleton with generated shapes, input and output forms, components and `$ref`, security schemes, deprecated operations, Swagger UI for several versions, committed spec files, linting with Redocly, and client type generation with openapi-typescript. Split from the single "API Docs with OpenAPI" lesson on 2026-12-09.
