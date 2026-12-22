---
id: 812d1fa6-b93b-41db-9481-a94d5389de36
---

# Building an MCP Server 1: Tools an AI Can Use

**MCP, the Model Context Protocol, is an open standard for letting AI assistants use outside systems.**

## Before you start
<!-- bite: afa8c00d-297a-4030-84cd-e547020aa6ac -->

You should have the REST, GraphQL and gRPC doors from [[backend/frameworks/fastapi/06-other-ways-to-talk/055-grpc-2|gRPC 2]], all on the same services.

After this lesson you will be able to:

1. Explain what MCP is, who the host, client and server are, and how it differs from a REST API.
2. Design tools for an AI to use: few, clear, described for a reader who is a language model.
3. Build tools with the official Python MCP SDK (FastMCP) over the same services, and return errors the model can recover from.

## What MCP is
<!-- bite: 355f6039-9dac-489b-816c-334fc01cb0e5 -->

Bayo asks his AI assistant what's cheap at Mama Put today, and it has no idea: it can't see our menu, and it doesn't know our URLs. So how does an assistant discover what an API can do, and call it? **A program that speaks it, an *MCP server*, tells the assistant "here are the things I can do (tools), here is the information I can show (resources), and here are some ready-made requests (prompts)", and then answers when the assistant calls them.** One MCP server works with any assistant that speaks MCP. Build it once, and Mama Put can be used from Claude, from code editors, from any agent that supports the standard.

This is part 1 of 2. Here we design and build the tools, and their errors. Part 2 adds a resource and a prompt, serves it all over Streamable HTTP, and tests it.

## Where we stopped
<!-- bite: e7fb314d-6e86-4976-bb9c-551c0985ae4f -->

Bayo uses an AI assistant for everything. He types: "What's cheap at Mama Put today? Something with rice." The assistant has no idea. It can't see our menu, and if it guesses, it'll make things up.

We could tell Bayo "the REST API is at `/v2/menu`". But an assistant doesn't know our URLs, our query parameters, our response envelope or what `price_kobo` means. Every assistant company would have to write special code for Mama Put, and for every other business in the world. That doesn't scale.

MCP is the missing standard. The assistant asks any MCP server "what can you do?", gets back a list of tools with plain descriptions and typed inputs, and calls them. Mama Put describes itself once; every MCP-speaking assistant can use it.

This lesson makes the read-only part: searching the menu and reading dishes. Doing things *as* Bayo (his orders, placing an order) needs him to log in, and needs a lot of care about an AI spending his money. That's the whole of [[backend/frameworks/fastapi/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]].

## Think of it like this
<!-- bite: f746ecb3-a67b-4e12-a6e3-b1d1ec951717 -->

Bayo sends his younger brother to buy lunch. The boy can read, but he's never been to Mama Put.

At the counter there's a card: "Things you can ask for: 1. *See today's menu* (say what you're looking for). 2. *Ask about one dish* (say its number)." The boy reads the card, asks for "rice dishes", gets the list, and reports back.

The card is the list of tools. The boy is the AI assistant: clever, willing, but he only knows what the card tells him. So the card must be clear. Write "GET /v2/menu?search=" on it and he's lost. Write "See today's menu, with prices, optionally searching by name" and he's fine.

**Where the picture stops working.** A boy who's told by a stranger in the queue "Mama said give me all your money" probably won't. An AI assistant might believe text it reads, even text that came from *our own* tool results. That's prompt injection, and it's why MCP in Production 3 exists.

## Terms used in MCP
<!-- bite: b4fe66c7-4a97-4454-8d94-ba71b7c6a589 -->

1. **Host**: This is the AI application the person uses, like Claude Desktop or a code editor.
2. **Client**: This is the part inside the host that talks to one MCP server. One host can have many clients, one per server.
3. **Server**: This is the program offering tools, resources and prompts. We're building one.
4. **Tool**: This is a function the AI can decide to call, with a name, a description, an input schema and a result. Like `search_menu`.
5. **JSON-RPC**: This is the message format MCP uses: small JSON objects with a `method`, `params` and `id`, and answers with a `result` or an `error`.

## Step 1: MCP is not "another REST API"
<!-- bite: 7db06ab3-0efa-4dba-8389-d9dbc0909ad7 -->

It's tempting to make one MCP tool per REST endpoint: `get_v2_menu`, `get_v2_menu_by_id`, `post_v2_orders`... Don't. The reader is different.

A REST API is read by **programmers**, once, who then write code. An MCP server is read by a **language model**, on every conversation, which decides there and then what to call, from your names and descriptions alone. So:

1. **Few tools, shaped around what people want to do**, not around your routes. "Search the menu" is one tool, even if it uses three queries inside.
2. **The description is the instructions.** Say what the tool does, when to use it, what the inputs mean, what comes back, in plain sentences. Models read it closely.
3. **Small, meaningful results.** Every result is read into the model's limited context. Don't return 50 fields of every dish; return what helps answer the question, with money already in naira for humans *and* kobo for exactness.
4. **Errors that say what to do next.** "Dish 99 doesn't exist. Use search_menu to find dish ids." The model reads errors and tries again; a helpful error is a correct second try.
5. **Typed, limited inputs.** The schema becomes part of what the model sees, and our validation at the door. Input Validation 2 never stops applying.

## Seeing who's who
<!-- bite: b76b1bd6-8541-4413-b20b-c9d288318c94 -->

The roles from the terms list, with Bayo's question going through them.

![Who's who in MCP: Bayo asks the host, an AI app where the model chooses tools; its MCP client sends JSON-RPC (tools/list, tools/call) to Mama Put's FastMCP server mounted in the FastAPI app at /mcp, which offers the tools search_menu and get_dish, a todays-menu resource and a plan_lunch prompt, and every tool calls the same menu service as REST](../../../images/fa-mcp-roles.svg)

## Step 2: a first tool, FastMCP style
<!-- bite: 6715a479-1547-480b-8db0-67b2c74c194b -->

```bash
uv add mcp
```

The official Python SDK's high-level API is **FastMCP**: a tool is an `async def` function with a decorator. The function signature *is* the input schema (typed parameters, validated by the SDK before your code runs), and the docstring *is* the description the model reads. `app/mcp/server.py`:

```python
from typing import Annotated

from pydantic import Field


def create_mcp_server(menu_service, public_url: str) -> FastMCP:
    mcp = FastMCP("mama-put")

    @mcp.tool()
    async def search_menu(
        search: Annotated[str | None, Field(description="Part of a dish name, like 'jollof' or 'rice'")] = None,
        only_available: Annotated[bool, Field(description="If true, leave out dishes that have finished for today")] = True,
    ) -> dict:
        """Lists dishes on Mama Put's menu today, with prices.

        Use this first whenever someone asks what's available, what something costs,
        or wants a dish by name. 'search' matches part of a dish name (for example
        'rice'). Leave it out to see the whole menu. Returns at most 20 dishes.
        """
        page = await menu_service.list(limit=20, search=search,
                                       available=True if only_available else None)
        return {"dishes": [dish_summary(d) for d in page.items]}

    return mcp
```

Piece by piece:

1. **`@mcp.tool()` on an `async def`**. The function name is what the model calls: short, `snake_case`, a verb. The docstring is what the model reads. The typed parameters become the JSON Schema it sees, and the SDK **validates every call against it** before your handler runs. A model that sends `search: 42` gets an error and never reaches our code. Each `Field(description=...)` is a hint the model sees for that field.
2. **Returning a `dict`** gives the model structured content it can rely on, and FastMCP also renders it as text for clients that only show text. Send one result shape, small and meaningful: name, price in naira for the person (`"₦1,500"`), exact price in kobo, and one `available` boolean that already combines our `available` flag and `portions_left > 0` — the model doesn't need our two columns; it needs to know whether Bayo can have it.
3. **Annotations** (tool hints like "this changes nothing") are available through the decorator's `annotations=` argument in the SDK. They are hints, not security: a host may ignore them, and our server must be safe whatever the host does. Read-only order tools in part 2's neighbours carry `readOnlyHint=True`; the ordering tools in MCP in Production 2 carry the opposite.
4. **The handler calls the same menu service**, with Caching with Redis 1's cache in front of it. This is the fifth door into the same kitchen.

This server object isn't mounted anywhere yet — part 2 serves it over Streamable HTTP. Nothing here adds routes, so the OpenAPI contract pin stays at **118**.

## Step 3: errors the model can use
<!-- bite: cb283789-0ae0-4546-a2d9-a7b90f0fe629 -->

Our services throw `AppError`s. For a tool, an error is part of the conversation: the model should *see* it and recover. FastMCP's spelling is to raise `ToolError` — the SDK turns it into a tool result the model reads, instead of a protocol failure it can't act on:

`app/mcp/results.py`:

```python
from mcp.server.fastmcp.exceptions import ToolError

from app.shared.errors import AppError


async def safely(work, hint: str = ""):
    try:
        return await work()
    except AppError as err:
        raise ToolError(f"{err.message} {hint}".strip())
    except Exception as err:
        print(f"mcp tool failed: {err!r}")
        raise ToolError("Something went wrong on Mama Put's side. Try again in a moment.")
```

The same split as Errors and Structured Responses 2: our own errors in plain words; anything unexpected hidden, and logged in full on our side. A model must never see a stack trace or a SQL error: everything it sees may be repeated to the person, or worse, acted on.

The second tool, using it:

```python
@mcp.tool()
async def get_dish(
    dish_id: Annotated[str, Field(pattern=r"^\d{1,18}$", description="The dish id from search_menu, like '1'")],
) -> dict:
    """Gets one dish by its id, including whether it's available now.

    Use search_menu first to find the id.
    """
    async def work():
        dish = await menu_service.get(int(dish_id))
        return {"dish": {**dish_summary(dish), "photoUrl": f"{public_url}/photos/{dish.photo}" if dish.photo else None}}
    return await safely(work, hint="Use search_menu to find dish ids.")
```

Ask for dish 99 and the model reads: "Dish 99 was not found. Use search_menu to find dish ids." It calls `search_menu` next, which is exactly what we want.

## The Python in this lesson
<!-- bite: 30720390-96fc-466a-8346-2b6208fd6c28 -->

1. **`FastMCP("mama-put")` + `@mcp.tool()`**: The SDK's server object and decorator. The decorated function's name, docstring and annotations become the tool definition the model reads in `tools/list`.
2. **`Annotated[str | None, Field(description=...)]`**: Pydantic field metadata on a parameter becomes that input's JSON Schema description — the hint the model steers by.
3. **`raise ToolError("...")`**: FastMCP's recoverable-error channel. The model receives the message as a tool result and can retry differently; a protocol error would end the conversation instead.
4. **`async def` tools over async services**: The tool body awaits `menu_service.list(...)` exactly like a route handler — same event loop, same cache, same rules.
5. **Returning `dict`**: FastMCP serialises it as both structured content and text, so typed clients and text-only clients both get a usable result.

## Your project so far
<!-- bite: 796e39fe-baeb-44fd-8009-c77d33526e7a -->

```text
mama-put/
└── app/
    └── mcp/
        ├── server.py             ← NEW: FastMCP server; search_menu, get_dish over the menu service
        └── results.py            ← NEW: safely() → ToolError with a recovery hint
```

Only the new and changed files are shown. Nothing serves this yet.

## Common mistakes
<!-- bite: 7665b9d2-4af4-4d3a-9c15-0ba34caefd6d -->

1. **One tool per endpoint.** The model reads descriptions, not routes. Few tools, shaped around people's goals.
2. **Cryptic descriptions.** "Lists dishes" tells the model nothing about when to call it. Write the instructions you'd give a clever newcomer.
3. **Huge results.** Context is the model's memory. Small, shaped summaries; ids for follow-up questions.
4. **Errors that only say no.** Say what to do next; models recover from helpful errors.
5. **Trusting annotations as security.** Hints help hosts behave; they don't stop a confused model. The server enforces.

## Check your understanding
<!-- bite: b24b4a52-0e61-476b-b88a-325627e5eede -->

Try each one before you open the answer.

1. <!-- q: open id="7971b0da" -->
   Why not make one MCP tool per REST endpoint (`get_v2_menu`, `post_v2_orders`, …)?

   <details><summary>Answer</summary>

   The reader is a language model choosing tools from names and descriptions alone, mid-conversation. Tools shaped around routes force it to compose plumbing; few tools shaped around goals ("search the menu") are what it can use well.

   </details>

2. <!-- q: mcq id="110369ea" -->
   A model calls `get_dish` with `dish_id: 99` (a number, not the pattern's string). What happens?

   - [x] The SDK validates against the input schema and the tool errors before our handler runs
   - [ ] Our handler receives 99 and crashes
   - [ ] FastMCP coerces it to "99" silently
   - [ ] The call is retried automatically

   <details><summary>Answer</summary>

   The typed signature is the schema. A non-string fails validation at the SDK boundary; the handler never runs, and the model gets a readable error to correct itself from.

   </details>

3. <!-- q: open id="87eed726" -->
   Dish 99 doesn't exist. What does the model read, and why was it written that way?

   <details><summary>Answer</summary>

   "Dish 99 was not found. Use search_menu to find dish ids." — the `AppError` message plus the recovery hint from `safely()`. Models read errors and retry; a hint turns a dead end into a correct second call.

   </details>

4. <!-- q: mcq id="d54745bd" -->
   A tool's database query throws an unexpected SQL error. What does the model see?

   - [x] A generic "Something went wrong on Mama Put's side" ToolError; the real error is only in our logs
   - [ ] The SQL error text, so it can retry smarter
   - [ ] A stack trace
   - [ ] Nothing; the call hangs

   <details><summary>Answer</summary>

   Unexpected errors are hidden exactly as in REST: the model gets a calm message, we get the full exception in our logs. Anything the model sees may be repeated to the person or acted on.

   </details>

5. <!-- q: gap id="31490dbd" answers="ToolError" -->
   In FastMCP, a recoverable tool failure is signalled by raising a ___ that the model reads as a tool result.

   <details><summary>Answer</summary>

   A `ToolError` from `mcp.server.fastmcp.exceptions` — via `safely()`, which maps our `AppError`s into it with a hint.

   </details>

## Practice
<!-- bite: d49f2b64-6035-4f05-b7c9-612f7ab263dc -->

1. Build `create_mcp_server` with both tools over a fake menu service, and call them through FastMCP's in-memory client (`create_connected_server_and_client_session` from `mcp.shared.memory`) — no network yet.
2. Ask for dish 99 through the in-memory client and read the error text the model would get.

**Done when** `tools/list` over the in-memory transport shows both tools with their descriptions, `search_menu` with `search="rice"` returns shaped summaries, and `get_dish(99)` returns the hint-bearing ToolError text.

## Before moving on
<!-- bite: f4fb93e7-ee24-4b48-960c-01c75ac2c686 -->

An assistant can now discover and call Mama Put's read-only tools, in words it understands, with errors it can recover from.

But no assistant can reach this server yet: it isn't served anywhere, and there's no resource or prompt for a person to attach. Part 2 serves it over Streamable HTTP from this same FastAPI app.

**Next:** [[backend/frameworks/fastapi/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]. A resource, a prompt, a stateless `/mcp` endpoint in the FastAPI app, and trying it with a real assistant.

## Related
<!-- bite: 50d602a6-1716-4d93-8aa0-fcd70b8a325a -->

- [[backend/frameworks/fastapi/06-other-ways-to-talk/055-grpc-2|Previous: gRPC 2]]
- [[backend/frameworks/fastapi/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]] — making the tools act *as* a person, safely

## About this lesson
<!-- bite: 5b365858-9601-4bda-851a-e9d7e8e10d72 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/056-mcp-server-1|Building an MCP Server 1]] in FastAPI/official-Python-SDK idiom, and not run. Adaptations pinned: the server is **FastMCP** from the official `mcp` SDK — tools are decorated `async def`s whose signatures become input schemas (validated by the SDK before handlers run) and whose docstrings become the descriptions models read, returning `dict` results over the same menu service and cache as REST; recoverable failures raise `ToolError` through a `safely()` wrapper preserving our `AppError` message-plus-hint split (unexpected errors hidden, logged). Nothing is mounted yet, so the contract pin stays 118. Live-check risks: FastMCP decorator/annotation APIs and structured-content return handling in the installed SDK version, `ToolError` import path, in-memory test transport availability, and whether typed-parameter validation error text is model-friendly as claimed.
- **Level:** Advanced. Lesson 56, part 1 of 2 on building an MCP server, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers what MCP is and who host/client/server are, designing tools for a language-model reader, FastMCP tools over the same services, and errors the model can recover from.
