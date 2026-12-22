---
id: 2fa36739-0c54-4025-8ef3-278f8c0ab448
---

# Building an MCP Server 2: Resources, Prompts and Streamable HTTP

**Streamable HTTP is MCP's transport for servers on the web: the client POSTs each JSON-RPC message to one URL, and the server answers in the response, optionally as a stream.**

## Before you start
<!-- bite: 9703b262-7ad2-4c06-8dd3-9cc347ccf479 -->

You should have `createMcpServer` with `search_menu` and `get_dish` from [[backend/frameworks/express/06-other-ways-to-talk/056-mcp-server-1|Building an MCP Server 1]].

After this lesson you will be able to:

1. Add a resource and a prompt, and say who chooses to use each.
2. Serve the MCP server from Express over **Streamable HTTP**, without sessions.
3. Try it with the MCP Inspector and a real assistant, and test it without any network.

## What Streamable HTTP is
<!-- bite: ea1bc1e9-a98c-45a5-8069-cedf2a2bea15 -->

Our MCP server has two tools, but no assistant can reach it. So how is an MCP server served from the same Express app, and how do we know assistants actually pick the right tools? A server that keeps no sessions can answer each POST on its own.

This is part 2 of 2. We add a resource and a prompt, serve `/mcp`, try it, and test it.

## Where we stopped
<!-- bite: 02bca655-059e-4076-b51e-6e81bd69cc24 -->

Part 1 built the tools as a server object. It isn't mounted anywhere, it has no resource or prompt, and we've never watched a real assistant use it.

## Terms used in this lesson
<!-- bite: 82e4c96e-cb59-4ab6-8d66-edba66a25b7e -->

1. **Resource**: This is a piece of information the host or the person can choose to read, identified by a URI, like `mamaput://menu`. Tools are for the *model* to call; resources are usually picked by the *application* or person to add as context.
2. **Prompt**: This is a ready-made request template the person can pick, like "Plan my lunch under a budget".
3. **Transport**: This is how those messages travel. **stdio** runs the server as a program on the same computer. **Streamable HTTP** serves it over HTTP, which is what a web backend like ours does.

## Step 1: a resource and a prompt
<!-- bite: 43afd05c-fd0c-4f61-91ad-8a0be832906f -->

**A resource** is information the person or the app can attach, rather than something the model decides to call. Today's whole menu is a good one: someone can say "use Mama Put's menu" and the host attaches it.

```ts
server.registerResource(
  "todays-menu",
  "mamaput://menu/today",
  {
    title: "Today's menu at Mama Put",
    description: "Every dish on the menu today, with prices and whether it's still available.",
    mimeType: "application/json",
  },
  async (uri) => {
    const page = await deps.menu.list({ limit: 50 });
    return {
      contents: [{ uri: uri.href, mimeType: "application/json", text: JSON.stringify(page.items.map(summary)) }],
    };
  },
);
```

`mamaput://menu/today` is a URI we invent. It names the resource; it isn't a web address anyone fetches. (Resources can also be templates, like `mamaput://dishes/{id}`, which the SDK supports with a `ResourceTemplate`.)

**A prompt** is a ready-made request the person picks from a menu in the host. It saves them writing it, and tells the model how to use our tools well:

```ts
server.registerPrompt(
  "plan_lunch",
  {
    title: "Plan lunch at Mama Put",
    description: "Suggests a lunch from today's menu within a budget.",
    argsSchema: { budgetNaira: z.string().regex(/^\d{1,6}$/).describe("Most you want to spend, in naira, like '3000'") },
  },
  ({ budgetNaira }) => ({
    messages: [
      {
        role: "user",
        content: {
          type: "text",
          text:
            `Use the search_menu tool to see what's available at Mama Put today, then suggest a lunch ` +
            `for one person that costs at most ₦${budgetNaira}. Show the price of each item and the total.`,
        },
      },
    ],
  }),
);
```

Prompt arguments always arrive as strings in MCP, which is why the budget is a `z.string()` with a pattern rather than a number.

## Step 2: serving it over Streamable HTTP
<!-- bite: 4abae9d7-e340-48df-9ac0-a18cded607d5 -->

An MCP server can run as a program on the person's own computer (stdio), or over HTTP. Mama Put is a web backend, so HTTP, on the same Express app, at one URL: `/mcp`.

**Streamable HTTP** is simple at heart: the client POSTs a JSON-RPC message to `/mcp`; the server answers either with a plain JSON response or, when it has several things to send, with a stream of events (the SSE format from Real-time Updates 1). The SDK handles all of that.

We'll run it **stateless**: no session kept between requests. Every POST gets a fresh server object and transport, used once and thrown away. Stateless means any of our servers can answer any request, with nothing to share between them, which is exactly how the rest of our API already works.

`src/mcp/mcp.routes.ts`:

```ts
import express from "express";
import { StreamableHTTPServerTransport } from "@modelcontextprotocol/sdk/server/streamableHttp.js";
import { createMcpServer } from "./server.ts";
import type { AppDeps } from "../app.ts";

export function createMcpRouter(deps: AppDeps) {
  const router = express.Router();

  router.post("/", async (req, res) => {
    const server = createMcpServer({ menu: deps.services.menu, publicUrl: deps.publicUrl });
    const transport = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined });

    res.on("close", () => {
      transport.close();
      server.close();
    });

    await server.connect(transport);
    await transport.handleRequest(req, res, req.body);
  });

  // Stateless: no server-initiated streams, no sessions to end.
  const notAllowed = (_req: express.Request, res: express.Response) => {
    res.set("Allow", "POST").status(405).json({
      jsonrpc: "2.0",
      error: { code: -32000, message: "Method not allowed." },
      id: null,
    });
  };
  router.get("/", notAllowed);
  router.delete("/", notAllowed);

  return router;
}
```

and in `app.ts`, after `express.json()`:

```ts
app.use("/mcp", mcpLimit, createMcpRouter(deps));
```

1. **`sessionIdGenerator: undefined`** turns sessions off. That's the stateless mode.
2. **`res.on("close")`** cleans up when the response ends. Every open needs a close, as in Real-time Updates 1.
3. **`req.body`** is passed in because `express.json()` has already read the body. The transport would otherwise try to read it again.
4. **GET and DELETE answer 405.** In stateful mode, GET opens a stream for the server to send messages at any time, and DELETE ends a session. We have neither.
5. **`mcpLimit`** is a rate limit of its own (Caching with Redis 2's Redis store). An AI in a loop can call tools far faster than a person taps buttons.

It's outside `/v1` and `/v2`. MCP has its own versioning: client and server agree a protocol version in their first message.

**One security check the spec insists on.** A web page in Bayo's browser could try to send requests to an MCP server running on his own computer, using a trick called DNS rebinding. Servers must check the `Origin` header on incoming requests and refuse origins they don't expect. Our server lives on the internet, not on Bayo's laptop, and Security 1's CORS settings already refuse unknown browser origins. But if you ever run an MCP server locally on HTTP, bind it to `127.0.0.1`, and turn on the transport's DNS-rebinding protection (the SDK has options for allowed hosts and origins; see its README).

## Seeing a stateless endpoint
<!-- bite: c4a68ca1-fd5d-446d-a5d3-853c14305e44 -->

Two POSTs from the same assistant, answered by different copies of the API.

![A stateless MCP endpoint: every POST /mcp, whether initialize or tools/call search_menu, builds a brand-new McpServer and transport on whichever server copy gets it, answers the one message and discards both; GET and DELETE on /mcp answer 405 because there are no sessions to resume](../../../images/ex-mcp-stateless.svg)

## Step 3: trying it
<!-- bite: 622574bb-ec20-4361-8373-a48d43f76fd9 -->

**With curl**, to see that it's really just JSON-RPC over HTTP. First message of any MCP conversation is `initialize`:

```bash
curl -s http://localhost:3000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'
```

The answer (possibly in SSE format, `event: message` then `data: {...}`) names the server and what it supports. Then list the tools:

```bash
curl -s http://localhost:3000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

and call one:

```bash
curl -s http://localhost:3000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_menu","arguments":{"search":"rice"}}}'
```

The `Accept` header must list both types: that's the client saying "I can read a plain answer or a stream".

**With the MCP Inspector**, which is much nicer:

```bash
npx @modelcontextprotocol/inspector
```

It opens in your browser. Choose the **Streamable HTTP** transport, enter `http://localhost:3000/mcp`, connect, and you'll see the tools, resources and prompt, with forms to try each. Look at the tool list as the model will see it. If a description confuses *you*, it'll confuse the model.

**With a real assistant.** For example, in Claude Code:

```bash
claude mcp add --transport http mama-put http://localhost:3000/mcp
```

Then ask: "What rice dishes does Mama Put have today, and what's cheapest?" Watch it call `search_menu` with `search: "rice"`, read the prices, and answer. Other assistants have a settings page for adding an MCP server by URL; the address is the same.

(For an assistant running on someone else's computer to reach your laptop, you'd need a tunnel, like Paystack's webhooks in Payments and Webhooks 2.)

## Step 4: testing without a network
<!-- bite: 6494f700-f686-434c-949d-532321cea3de -->

The SDK comes with a client, and an **in-memory transport** that connects a client and a server directly, no HTTP at all. That makes fast tests:

```ts
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";

async function connect(menu: MenuService) {
  const server = createMcpServer({ menu, publicUrl: "https://test.example" });
  const client = new Client({ name: "test", version: "0" });
  const [clientSide, serverSide] = InMemoryTransport.createLinkedPair();
  await Promise.all([server.connect(serverSide), client.connect(clientSide)]);
  return client;
}

it("search_menu finds rice dishes and gives prices in naira and kobo", async () => {
  const client = await connect(fakeMenuWith([{ id: "1", name: "Jollof rice", priceKobo: 150000 }]));
  const result = await client.callTool({ name: "search_menu", arguments: { search: "rice" } });
  assert.deepEqual(result.structuredContent, {
    dishes: [{ id: "1", name: "Jollof rice", price: "₦1,500", priceKobo: 150000, available: true }],
  });
});

it("get_dish for a missing dish is an error the model can act on", async () => {
  const client = await connect(fakeMenuWith([]));
  const result = await client.callTool({ name: "get_dish", arguments: { dishId: "99" } });
  assert.equal(result.isError, true);
  assert.match(JSON.stringify(result.content), /search_menu/);
});
```

Also test: the tool list (names, and that every tool has a description and annotations, so nobody adds a tool carelessly); a bad input (`dishId: "abc"`) is refused before the handler; and one HTTP test with supertest that POSTs `tools/list` to `/mcp` with the right `Accept` header, to check the Express wiring.

And a different kind of test, by hand: give a real model the tool list and ten questions a customer might ask. Does it pick the right tool with the right arguments? If not, the description needs work. This is how you test the "reader is a model" part, and it's worth doing whenever you change a description.

## The TypeScript in this lesson
<!-- bite: 1fb5c49a-bd50-475c-b5c0-dab5c075eb7d -->

1. **`const [clientSide, serverSide] = InMemoryTransport.createLinkedPair()`**: The function returns two transports in an array; array destructuring names both in one line.
2. **`Promise.all([server.connect(...), client.connect(...)])`**: Both sides must connect at the same time, since each waits for the other. Starting both and waiting for both is how you do that.

## Your project so far
<!-- bite: db49beaf-f936-4667-9db0-d112f5b9b5ec -->

```text
mama-put-api/
├── package.json                  ← NEW: @modelcontextprotocol/sdk
└── src/
    ├── app.ts                    ← /mcp mounted after express.json, with its own rate limit
    ├── mcp/
    │   ├── server.ts             ← NEW: createMcpServer: search_menu, get_dish, todays-menu, plan_lunch
    │   ├── results.ts            ← NEW: toolError, safely (AppError → isError, everything else hidden)
    │   ├── mcp.routes.ts         ← NEW: stateless Streamable HTTP on POST /mcp; GET/DELETE → 405
    │   └── mcp.test.ts           ← NEW: in-memory client tests, tool list checks, one HTTP test
    ├── shared/
    │   └── rate-limits.ts        ← NEW: mcpLimit
    └── grpc/ · graphql/ · kitchen/ · jobs/ · payments/ · orders/ · menu/ · auth/ · webhooks/ · admin/ · docs/ · db/
```

## Common mistakes
<!-- bite: 30fee60b-ae39-4d58-9320-36e0da8cf3f1 -->

1. **No rate limit.** An AI in a loop calls tools very fast.
2. **Stateful sessions you don't need.** They tie a client to one server. Stateless is simpler and scales like the rest of the API.
3. **Testing only the code, never the descriptions.** Ask a real model real questions and see which tools it picks.

## Check your understanding
<!-- bite: 0903c1a3-afd6-4ddc-978c-580669256911 -->

Try each one before you open the answer.

1. <!-- q: open id="cd6ce33f" -->
   What's the difference between a tool and a resource, and who decides to use each?

   <details><summary>Answer</summary>

   A tool is a function the *model* decides to call during a conversation. A resource is information, named by a URI, that the *person or the application* chooses to attach as context.

   </details>

2. <!-- q: open id="22bf335b" -->
   What does "stateless" mean for our MCP endpoint, and why choose it?

   <details><summary>Answer</summary>

   Every POST to `/mcp` gets a brand-new server and transport, used once and thrown away; nothing is remembered between requests. So any of our servers can answer any request with nothing shared, just like the REST API.

   </details>

3. <!-- q: mcq id="621762b3" -->
   Why does `/mcp` have its own rate limit?

   - [x] An AI in a loop can call tools far faster than a person
   - [ ] MCP requests are bigger
   - [ ] The general limit doesn't count POSTs
   - [ ] Hosts require it

   <details><summary>Answer</summary>

   An AI in a loop calls tools very fast, far faster than a person tapping buttons.

   </details>

4. <!-- q: mcq id="bfee978a" -->
   What does `InMemoryTransport.createLinkedPair()` give the tests?

   - [x] A client and a server joined directly, with no network
   - [ ] A fake Redis
   - [ ] A recording of real assistant calls
   - [ ] Two HTTP servers on random ports

   <details><summary>Answer</summary>

   A client side and a server side connected directly, with no HTTP, so tests call tools exactly as a host would, fast.

   </details>

5. <!-- q: open id="d86ba12f" -->
   Your tests all pass, but a real assistant keeps calling `get_dish` with dish names instead of ids. What does that tell you, and what do you change?

   <details><summary>Answer</summary>

   The code works; the description doesn't. The model misread what `get_dish` wants. Rewrite its description (and the input's `.describe`) to say it needs an id from `search_menu`, then ask the assistant again.

   </details>

## Practice
<!-- bite: 892ece7b-0551-4de9-9a66-dc31facb2025 -->

1. Add a `ResourceTemplate` resource, `mamaput://dishes/{id}`, returning one dish.
2. Connect the MCP Inspector and a real assistant. Ask five different menu questions; write down which tools it called. Improve one description based on what you saw.
3. Write the tests from step 4, plus the supertest one for `/mcp`.

**Done when** the Inspector lists two tools, one resource and one prompt; an assistant answers "what's the cheapest rice dish at Mama Put?" correctly from real data; a bad dish id comes back as a tool error that leads the model to `search_menu`; the in-memory tests pass with no server running; and `GET /mcp` answers 405.

## Before moving on
<!-- bite: b0fae365-cdac-4646-a27f-1e9c0efe9165 -->

Mama Put is now readable by any AI assistant that speaks MCP. Bayo can ask "what's cheap today?" and get a true answer from our menu, through the same services as every other door.

But Bayo doesn't just want to *read*. He wants "order me two plates of jollof". That means the assistant must act **as Bayo**: logged in as him, with only his permissions. And it means an AI is about to spend someone's money. What if it misunderstood? What if a dish description it read contained hidden instructions? What if it calls `place_order` fifty times in a loop? Each of those has a real answer.

**Next:** [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]]. Logging in as the person: OAuth for MCP, checking the token, and scopes on top of the same permissions.

## Related
<!-- bite: 3e77ecb7-c553-4c6a-a9cc-5ae549aa508d -->

- [[backend/frameworks/express/06-other-ways-to-talk/056-mcp-server-1|Previous: Building an MCP Server 1]]
- [[backend/frameworks/express/02-the-core-backend/007-validation-1|Input Validation]] — input schemas are validation at the door, again
- [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses]] — the same split between our errors and hidden ones
- [[ai-engineering/index|AI Engineering]] — how the assistants on the other side use tools

## About this lesson
<!-- bite: 5c040b8a-56a4-4b8f-a9a3-8cda82746eb7 -->

**Level:** Advanced. Lesson 57, part 2 of 2 on MCP, in [[backend/frameworks/express/index|Express]]. Covers resources and prompts, a stateless Streamable HTTP endpoint in Express with its own rate limit, trying it with curl, the MCP Inspector and a real assistant, and in-memory client tests. Split from the single "Building an MCP Server" lesson on 2026-12-09.
