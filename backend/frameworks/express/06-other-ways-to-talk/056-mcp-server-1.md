---
id: 9a11a529-5893-45dc-b3d7-83ff4cf001e8
---

# Building an MCP Server 1: Tools an AI Can Use

**MCP, the Model Context Protocol, is an open standard for letting AI assistants use outside systems.**

## Before you start
<!-- bite: 89bc68e3-b5b7-46c9-9dfc-58db906d396a -->

You should have the REST, GraphQL and gRPC doors from [[backend/frameworks/express/06-other-ways-to-talk/055-grpc-2|gRPC 2]], all on the same services.

After this lesson you will be able to:

1. Explain what MCP is, who the host, client and server are, and how it differs from a REST API.
2. Design tools for an AI to use: few, clear, described for a reader who is a language model.
3. Build tools with the TypeScript SDK over the same services, and return errors the model can recover from.

## What MCP is
<!-- bite: b9d68466-a2cf-4df7-989b-2a60576daaa4 -->

Bayo asks his AI assistant what's cheap at Mama Put today, and it has no idea: it can't see our menu, and it doesn't know our URLs. So how does an assistant discover what an API can do, and call it? **A program that speaks it, an *MCP server*, tells the assistant "here are the things I can do (tools), here is the information I can show (resources), and here are some ready-made requests (prompts)", and then answers when the assistant calls them.** One MCP server works with any assistant that speaks MCP. Build it once, and Mama Put can be used from Claude, from code editors, from any agent that supports the standard.

This is part 1 of 2. Here we design and build the tools, and their errors. Part 2 adds a resource and a prompt, serves it all over Streamable HTTP, and tests it.

## Where we stopped
<!-- bite: edf1f5d3-086f-4736-be1a-0677341e7ad5 -->

Bayo uses an AI assistant for everything. He types: "What's cheap at Mama Put today? Something with rice." The assistant has no idea. It can't see our menu, and if it guesses, it'll make things up.

We could tell Bayo "the REST API is at `/v2/menu`". But an assistant doesn't know our URLs, our query parameters, our response envelope or what `priceKobo` means. Every assistant company would have to write special code for Mama Put, and for every other business in the world. That doesn't scale.

MCP is the missing standard. The assistant asks any MCP server "what can you do?", gets back a list of tools with plain descriptions and typed inputs, and calls them. Mama Put describes itself once; every MCP-speaking assistant can use it.

This lesson makes the read-only part: searching the menu and reading dishes. Doing things *as* Bayo (his orders, placing an order) needs him to log in, and needs a lot of care about an AI spending his money. That's the whole of [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]].

## Think of it like this
<!-- bite: efe87ce2-1a95-4e1b-942e-2d8af7674608 -->

Bayo sends his younger brother to buy lunch. The boy can read, but he's never been to Mama Put.

At the counter there's a card: "Things you can ask for: 1. *See today's menu* (say what you're looking for). 2. *Ask about one dish* (say its number)." The boy reads the card, asks for "rice dishes", gets the list, and reports back.

The card is the list of tools. The boy is the AI assistant: clever, willing, but he only knows what the card tells him. So the card must be clear. Write "GET /v2/menu?search=" on it and he's lost. Write "See today's menu, with prices, optionally searching by name" and he's fine.

**Where the picture stops working.** A boy who's told by a stranger in the queue "Mama said give me all your money" probably won't. An AI assistant might believe text it reads, even text that came from *our own* tool results. That's prompt injection, and it's why MCP in Production 3 exists.

## Terms used in MCP
<!-- bite: 6023be75-efbb-458f-b2a2-95f3998e16e9 -->

1. **Host**: This is the AI application the person uses, like Claude Desktop or a code editor.
2. **Client**: This is the part inside the host that talks to one MCP server. One host can have many clients, one per server.
3. **Server**: This is the program offering tools, resources and prompts. We're building one.
4. **Tool**: This is a function the AI can decide to call, with a name, a description, an input schema and a result. Like `search_menu`.
5. **JSON-RPC**: This is the message format MCP uses: small JSON objects with a `method`, `params` and an `id`, and answers with a `result` or an `error`.

## Step 1: MCP is not "another REST API"
<!-- bite: d85e6c27-3b57-4e6a-9480-2362c5ade8a9 -->

It's tempting to make one MCP tool per REST endpoint: `get_v2_menu`, `get_v2_menu_by_id`, `post_v2_orders`... Don't. The reader is different.

A REST API is read by **programmers**, once, who then write code. An MCP server is read by a **language model**, on every conversation, which decides there and then what to call, from your names and descriptions alone. So:

1. **Few tools, shaped around what people want to do**, not around your routes. "Search the menu" is one tool, even if it uses three queries inside.
2. **The description is the instructions.** Say what the tool does, when to use it, what the inputs mean, what comes back, in plain sentences. Models read it closely.
3. **Small, meaningful results.** Every result is read into the model's limited context. Don't return 50 fields of every dish; return what helps answer the question, with money already in naira for humans *and* kobo for exactness.
4. **Errors that say what to do next.** "Dish 99 doesn't exist. Use search_menu to find dish ids." The model reads errors and tries again; a helpful error is a correct second try.
5. **Typed, limited inputs.** The schema becomes part of what the model sees, and our validation at the door. Input Validation 2 never stops applying.

## Seeing who's who
<!-- bite: 96b1bcc3-2c57-484a-bf08-f1f60f2bc574 -->

The roles from the terms list, with Bayo's question going through them.

![Who's who in MCP: Bayo asks the host, an AI app where the model chooses tools; its MCP client sends JSON-RPC (tools/list, tools/call) to Mama Put's MCP server at POST /mcp, which offers the tools search_menu and get_dish, a todays-menu resource and a plan_lunch prompt, and every tool calls the same menuService as REST](../../../images/ex-mcp-roles.svg)

## Step 2: a first tool
<!-- bite: ac03f4b5-f51d-48aa-816d-8382ab20a2d1 -->

```bash
npm install @modelcontextprotocol/sdk
```

The SDK uses zod schemas for inputs, which we already have. (Recent versions of the SDK accept zod 4. If yours complains about zod, check the README for the version it expects.)

`src/mcp/server.ts`:

```ts
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
import type { MenuService } from "../menu/menu.service.ts";
import type { Dish } from "../menu/menu.types.ts";

const naira = (kobo: number) => `₦${(kobo / 100).toLocaleString("en-NG")}`;

const DishSummary = z.object({
  id: z.string(),
  name: z.string(),
  price: z.string().describe("Price for people to read, like ₦1,500"),
  priceKobo: z.number().describe("Exact price in kobo (₦1 = 100 kobo)"),
  available: z.boolean(),
});

const summary = (dish: Dish) => ({
  id: dish.id,
  name: dish.name,
  price: naira(dish.priceKobo),
  priceKobo: dish.priceKobo,
  available: dish.available && dish.portionsLeft > 0,
});

export function createMcpServer(deps: { menu: MenuService }) {
  const server = new McpServer({ name: "mama-put", version: "1.0.0" });

  server.registerTool(
    "search_menu",
    {
      title: "Search Mama Put's menu",
      description:
        "Lists dishes on Mama Put's menu today, with prices. Use this first whenever someone asks what's " +
        "available, what something costs, or wants a dish by name. 'search' matches part of a dish name " +
        "(for example 'rice'). Leave it out to see the whole menu. Returns at most 20 dishes.",
      inputSchema: {
        search: z.string().trim().min(1).max(50).optional().describe("Part of a dish name, like 'jollof' or 'rice'"),
        onlyAvailable: z.boolean().default(true).describe("If true, leave out dishes that have finished for today"),
      },
      outputSchema: { dishes: z.array(DishSummary) },
      annotations: { readOnlyHint: true, openWorldHint: false },
    },
    async ({ search, onlyAvailable }) => {
      const page = await deps.menu.list({ limit: 20, search, available: onlyAvailable ? true : undefined });
      const dishes = page.items.map(summary);
      return {
        structuredContent: { dishes },
        content: [{ type: "text", text: JSON.stringify({ dishes }) }],
      };
    },
  );

  return server;
}
```

Piece by piece:

1. **`registerTool(name, definition, handler)`**. The name is what the model calls: short, `snake_case`, a verb. The definition is what the model reads. The handler is our code.
2. **`inputSchema`** is a set of zod fields. The SDK turns it into JSON Schema for the model to read, and **validates every call against it** before our handler runs. A model that sends `search: 42` gets an error and never reaches our code. Each `.describe()` is a hint the model sees for that field.
3. **`outputSchema` and `structuredContent`**: the result as typed data, which clients and models can rely on. `content` carries the same thing as text, for clients that only show text. Send both.
4. **`annotations`**: hints for the host. `readOnlyHint: true` says "this changes nothing", so a host may let the model call it without asking the person each time. `openWorldHint: false` says it only touches our own system. They are hints, not security: a host may ignore them, and our server must be safe whatever the host does.
5. **The handler calls `deps.menu.list`**, the same menu service with Caching with Redis 1's cache in front of it. This is the fifth door into the same kitchen.

`available` in the summary combines `available` and `portionsLeft > 0`. The model doesn't need to know our two columns; it needs to know whether Bayo can have it. Shape results around the question.

## Step 3: errors the model can use
<!-- bite: 0adc3a20-7c37-4503-8ec5-5e8dbad31708 -->

Our services throw `AppError`s. For a tool, an error is part of the conversation: the model should *see* it and recover. MCP has a way to say "the tool ran, and this is a failure": `isError: true` in the result.

`src/mcp/results.ts`:

```ts
import { AppError } from "../shared/errors.ts";

export function toolError(text: string) {
  return { isError: true, content: [{ type: "text" as const, text }] };
}

export async function safely<T extends object>(work: () => Promise<T>, hint = "") {
  try {
    return await work();
  } catch (err) {
    if (err instanceof AppError) return toolError(`${err.message}${hint ? ` ${hint}` : ""}`);
    console.error("mcp tool failed", err);
    return toolError("Something went wrong on Mama Put's side. Try again in a moment.");
  }
}
```

The same split as Errors and Structured Responses 2: our own errors in plain words; anything unexpected hidden, and logged in full on our side. A model must never see a stack trace or a SQL error: everything it sees may be repeated to the person, or worse, acted on.

The second tool, using it:

```ts
server.registerTool(
  "get_dish",
  {
    title: "Get one dish",
    description:
      "Gets one dish by its id, including whether it's available now. Use search_menu first to find the id.",
    inputSchema: { dishId: z.string().regex(/^\d{1,18}$/).describe("The dish id from search_menu, like '1'") },
    outputSchema: { dish: DishSummary.extend({ photoUrl: z.string().nullable() }) },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
  async ({ dishId }) =>
    safely(async () => {
      const dish = await deps.menu.get(dishId);
      const result = { dish: { ...summary(dish), photoUrl: dish.photo ? `${deps.publicUrl}/photos/${dish.photo}` : null } };
      return { structuredContent: result, content: [{ type: "text" as const, text: JSON.stringify(result) }] };
    }, "Use search_menu to find dish ids."),
);
```

Ask for dish 99 and the model reads: "Dish 99 was not found. Use search_menu to find dish ids." It calls `search_menu` next, which is exactly what we want.

## The TypeScript in this lesson
<!-- bite: 352da552-900b-462f-b3b9-7be9733fca51 -->

1. **`import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js"`**: The SDK is split into many entry points, so you import from a path inside the package. The `.js` ending is part of the package's own path, even though we're writing TypeScript.
2. **`inputSchema: { search: z.string()..., onlyAvailable: z.boolean()... }`**: A plain object of zod schemas (sometimes called a "raw shape"), not a `z.object(...)`. The SDK builds the object schema itself, and gives the handler its argument already typed: `{ search?: string; onlyAvailable: boolean }`.
3. **`.describe("...")`**: Attaches a description to a schema. It ends up in the JSON Schema the model reads.
4. **`.default(true)`**: If the model leaves the field out, it becomes `true`, so the handler's type says `boolean`, not `boolean | undefined`.

## The TypeScript in this lesson, continued
<!-- bite: a49bfcdb-90f2-4a5b-bec9-5be2dd5f6e14 -->

The rest of the TypeScript this lesson used.

5. **`DishSummary.extend({ photoUrl: ... })`**: Makes a new zod object with all of `DishSummary`'s fields plus more. No copying.
6. **`type: "text" as const`**: The SDK's result type wants exactly the word `"text"`, not any string. `as const` keeps it exact. (Inside `registerTool`'s handler the SDK works this out itself; in a helper function like `toolError`, it needs the hint.)
7. **`safely<T extends object>(work: () => Promise<T>, hint = "")`**: A generic helper: `T` is whatever the work returns, and `extends object` says it must be an object. `hint = ""` is a default parameter.
8. **`(kobo / 100).toLocaleString("en-NG")`**: Formats a number the Nigerian way, with commas: `1500` becomes `"1,500"`.

## Your project so far
<!-- bite: 251d7f2a-5807-4f92-b1ae-f6e666417ae1 -->

```text
mama-put-api/
├── package.json                  ← NEW: @modelcontextprotocol/sdk
└── src/
    └── mcp/
        ├── server.ts             ← NEW: createMcpServer with search_menu and get_dish
        └── results.ts            ← NEW: toolError, safely (AppError → isError, everything else hidden)
```

Only the new files are shown. Nothing serves the MCP server over HTTP yet; part 2 does.

## Common mistakes
<!-- bite: 2f13afcd-1dfc-4405-9a88-c1820a5aa5fd -->

1. **One tool per endpoint.** The model drowns in choices. Shape tools around what people want to do.
2. **Descriptions for programmers.** "GET menu with filters." The model needs to know *when* to use it and what the inputs mean.
3. **Huge results.** Every byte goes into the model's context. Return what answers the question.
4. **Throwing raw errors.** Stack traces and SQL text reach the model, and maybe the person. Return `isError` with plain words and a next step.
5. **Business rules in tool handlers.** Then MCP disagrees with REST. Call the services.
6. **Trusting annotations as security.** `readOnlyHint` is a hint to the host. The server must be safe whatever the host does.

## Check your understanding
<!-- bite: 19178b3b-1145-4d53-981a-b05c7634abd8 -->

Try each one before you open the answer.

1. <!-- q: open id="bc693853" -->
   Why not make one MCP tool for every REST route?

   <details><summary>Answer</summary>

   The reader is a language model choosing on the spot from names and descriptions. Dozens of route-shaped tools make it guess between near-duplicates. A few tools shaped around what people want are easier to choose correctly.

   </details>

2. <!-- q: mcq id="25742c71" -->
   A model calls `search_menu` with `{ "search": 42 }`. What happens?

   - [x] The SDK rejects it against the input schema before our handler runs
   - [ ] Our handler turns 42 into "42"
   - [ ] The service throws a ValidationError
   - [ ] The menu comes back unfiltered

   <details><summary>Answer</summary>

   The SDK validates the arguments against the tool's input schema before our handler runs, and returns an error to the client. Our code never sees it.

   </details>

3. <!-- q: open id="85630f81" -->
   Why does `get_dish`'s "not found" error mention `search_menu`?

   <details><summary>Answer</summary>

   The model reads tool errors and decides what to do next. Telling it how to recover (find the id with `search_menu`) makes its next call likely to be right.

   </details>

4. <!-- q: mcq id="3bb1cddb" -->
   `search_menu` has `readOnlyHint: true`. Does that stop it from changing anything?

   - [x] No; it's a hint to the host, and our code is what keeps it read-only
   - [ ] Yes; the SDK blocks writes
   - [ ] Yes; the host refuses to send writes
   - [ ] Only for GET requests

   <details><summary>Answer</summary>

   It's a hint telling the host it may let the model call the tool without asking each time. What makes the tool safe is our code: it only calls read-only service methods.

   </details>

5. <!-- q: gap id="a9a1bf06" answers="RPC|rpc" -->
   MCP messages are small JSON objects with a `method`, `params` and an `id`, in the format called JSON-___.

   <details><summary>Answer</summary>

   JSON-RPC.

   </details>

## Practice
<!-- bite: b0d3a3f4-1d93-4259-9398-95fcee2dd35e -->

1. Add a `cheapest_dishes` tool, then decide honestly whether it's worth being a separate tool or belongs as an option on `search_menu`. Write your reason in a comment.
2. Write a check that every registered tool has a title, a description of at least 40 characters, an `outputSchema`, and annotations.

**Done when** your check passes, and calling `get_dish` with a made-up id through the SDK's in-memory client returns `isError: true` with a message that names `search_menu`.

## Before moving on
<!-- bite: 1d3a6969-2bc1-4e3b-9cc3-3ce35cd37de8 -->

Mama Put now has two tools an AI can choose and use, described for a model, over the same services as every other door, with errors that help the model recover.

But no assistant can reach them: there's no URL, no resource or prompt, and no tests.

**Next:** [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]. A resource and a prompt, a stateless `/mcp` endpoint in Express, trying it with real assistants, and tests with no network.

## Related
<!-- bite: ea0ba5a5-5a47-43d6-9d96-e04de72a22a1 -->

- [[ai-engineering/index|AI Engineering]]: how the assistants on the other side use tools
- [[backend/frameworks/express/06-other-ways-to-talk/055-grpc-2|Previous: gRPC 2]]

## About this lesson
<!-- bite: c7aeb82a-b9bf-42de-873f-a6b334a8f98c -->

**Level:** Advanced. Lesson 56, part 1 of 2 on MCP, in [[backend/frameworks/express/index|Express]]. Covers what MCP is (host, client, server, tools, resources, prompts), designing tools for a model, the TypeScript SDK, input and output schemas, annotations, and errors returned with `isError`. Split from the single "Building an MCP Server" lesson on 2026-12-09.

