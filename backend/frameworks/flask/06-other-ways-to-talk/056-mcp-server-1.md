---
id: 1de05e47-6daf-4e2b-8f07-d10a6e8ed550
---

# Building an MCP Server 1: Tools an AI Can Use

**MCP (Model Context Protocol) is the open protocol by which an AI host app connects tools, resources and prompts from a server into a model's conversation.**

## Before you start
<!-- bite: f43c1f09-443a-4d5a-87f9-fd7ba11f5e1a -->

You should have gRPC from [[backend/frameworks/flask/06-other-ways-to-talk/055-grpc-2|gRPC 2: Errors, Deadlines, Streams and Safe Changes]], and the menu service every door shares.

After this lesson you will be able to:

1. Explain who everyone is in MCP — host, client, server, model — and why tools are shaped for a reader who decides at runtime.
2. Build FastMCP tools as plain sync functions over the same services, with descriptions written as instructions.
3. Return errors the model can recover from (`ToolError` with a next-step hint), never stack traces.

## What MCP is
<!-- bite: d2613204-ac35-4fba-9d46-f48c421658c0 -->

Bayo asks his assistant "what rice dishes does Mama Put have, and what's cheapest?" — and the assistant should answer from our menu, in the conversation, without Bayo opening our app. So how do we offer our services to a language model, as tools it chooses itself? The *host* (the assistant app) runs the model; its *client* speaks JSON-RPC to our *server*; the server offers named tools the model may call. We build the server. The model decides — from our names and descriptions alone — when to call what.

This is part 1 of 2. Here we design tools for that reader and make the first two. Part 2 adds a resource and a prompt, serves it all statelessly over Streamable HTTP, and tries it with real clients.

## Where we stopped
<!-- bite: 6d1e4dcd-135c-485a-bf8c-7e3cc0028ba0 -->

Mama Put now speaks REST (world), GraphQL (phone), gRPC (own services), SSE and WebSockets (screens). Every one of those readers is a program somebody wrote deliberately. The next reader reads *descriptions* and improvises: an assistant Bayo already talks to, which should be able to answer menu questions inside that conversation.

## Think of it like this
<!-- bite: dd7e7056-ce42-4762-80af-9f0a0b640d9d -->

An MCP server is a market stall with labelled crates. The shopper (the model) reads your signs, picks what it needs, and carries it back to its conversation. You don't choose for her — but you wrote the signs, and two stalls with the same crates but clearer signs sell better. Our tool descriptions are the signs; the crates are the same services everything else uses.

**Where the picture stops working.** A shopper who misreads a sign can be corrected by the stallholder. A model that misreads gets only our error messages to recover from — which is why Step 3 treats errors as instructions, not failures.

## Terms used in MCP
<!-- bite: 53cee56a-7b40-4c31-8f61-fd831737083b -->

1. **Host**: This is the AI application the person talks to (their assistant app). It runs the model and the MCP client.
2. **Client**: This is the host's MCP-speaking component: it connects to servers, lists their tools, and executes the model's chosen calls.
3. **Tool**: This is a function the model may call, with a name, a description, and a typed input schema. The schema and docstring *are* the documentation the model reads.
4. **Resource / prompt**: These are the other two server offerings: resources are attachable data (`mamaput://menu/today`), prompts are canned requests the person picks. Part 2 builds both.
5. **ToolError**: This is FastMCP's recoverable error channel: a tool result the model reads and can react to, as opposed to a protocol failure that ends the conversation.

## Step 1: MCP is not "another REST API"
<!-- bite: 03b5b403-6d26-4795-9156-949b719e5d2b -->

It's tempting to make one MCP tool per REST endpoint: `get_v2_menu`, `get_v2_menu_by_id`, `post_v2_orders`... Don't. The reader is different.

A REST API is read by **programmers**, once, who then write code. An MCP server is read by a **language model**, on every conversation, which decides there and then what to call, from your names and descriptions alone. So:

1. **Few tools, shaped around what people want to do**, not around your routes. "Search the menu" is one tool, even if it uses three queries inside.
2. **The description is the instructions.** Say what the tool does, when to use it, what the inputs mean, what comes back, in plain sentences. Models read it closely.
3. **Small, meaningful results.** Every result is read into the model's limited context. Don't return 50 fields of every dish; return what helps answer the question, with money already in naira for humans *and* kobo for exactness.
4. **Errors that say what to do next.** "Dish 99 doesn't exist. Use search_menu to find dish ids." The model reads errors and tries again; a helpful error is a correct second try.
5. **Typed, limited inputs.** The schema becomes part of what the model sees, and our validation at the door. Input Validation 2 never stops applying.

## Seeing who's who
<!-- bite: d203ef35-d3e4-4a58-938b-444d95fbee27 -->

The roles from the terms list, with Bayo's question going through them.

![Who is who in MCP, Flask shape: Bayo asks the host, an AI app whose model chooses tools; its MCP client sends JSON-RPC (tools/list, tools/call) over streamable HTTP to mcp_server.py, a SEPARATE uvicorn process (ASGI cannot mount into WSGI Flask), which offers the tools search_menu and get_dish and shares the same menu service by import from the one uv project](../../../images/fl-mcp-roles.svg)

## Step 2: a first tool, FastMCP style
<!-- bite: 0f368fb5-7a81-4509-a3bd-e74690198601 -->

```bash
uv add "mcp>=1.12,<2"
```

The pin deserves its sentence: `mcp` 2.x renamed the high-level API (`FastMCP` became `MCPSserver` and the surrounding names moved), so this subject pins the 1.x line whose `FastMCP` API the lesson teaches — a deliberate, stated pin, revisited when the rename settles. The official SDK's high-level API in 1.x is **FastMCP**: a tool is a function with a decorator. In this threaded subject the functions are plain **sync** `def`s — FastMCP runs them on its threadpool beside its event loop, and they call our sync services directly with no bridge. (Verified: sync tools answer through the in-memory client exactly like async ones; the sync/async choice is about *our* stack, and ours blocks.)

The function signature *is* the input schema (typed parameters, validated by the SDK before your code runs), and the docstring *is* the description the model reads. `app/mcp/server.py`:

```python
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field


def dish_summary(dish: dict) -> dict:
    return {
        "id": dish["id"],
        "name": dish["name"],
        "priceNaira": naira(dish["price_naira"] * 100),
        "priceKobo": dish["price_naira"] * 100,
        "available": bool(dish["available"]) and (dish.get("portions_left") or 0) > 0,
    }


def create_mcp_server(menu_service, public_url: str) -> FastMCP:
    mcp = FastMCP("mama-put", stateless_http=True)

    @mcp.tool()
    def search_menu(
        search: Annotated[str | None, Field(description="Part of a dish name, like 'jollof' or 'rice'")] = None,
        only_available: Annotated[bool, Field(description="If true, leave out dishes that have finished for today")] = True,
    ) -> dict:
        """Lists dishes on Mama Put's menu today, with prices.

        Use this first whenever someone asks what's available, what something costs,
        or wants a dish by name. 'search' matches part of a dish name (for example
        'rice'). Leave it out to see the whole menu. Returns at most 20 dishes.
        """
        from app.menu.schemas import ListMenuQuery
        query = ListMenuQuery(limit=20, q=search, available=True if only_available else None)

        def work():
            items, _total = menu_service.list(query)
            return {"dishes": [dish_summary(d) for d in items]}

        return safely(work, tool="search_menu")

    return mcp
```

Piece by piece:

1. **`@mcp.tool()` on a sync `def`**. The function name is what the model calls: short, `snake_case`, a verb. The docstring is what the model reads. The typed parameters become the JSON Schema it sees, and the SDK **validates every call against it** before your handler runs. A model that sends `search: 42` gets an error and never reaches our code. Each `Field(description=...)` is a hint the model sees for that field.
2. **Returning a `dict`** gives the model structured content it can rely on — in this SDK version it arrives as JSON text content to the host (verified through the in-memory client; hosts render it either way). Send one result shape, small and meaningful: name, price in naira for the person (`"₦1,500"`), exact price in kobo, and one `available` boolean that already combines our `available` flag and `portions_left > 0` — the model doesn't need our two columns; it needs to know whether Bayo can have it.
3. **Annotations** (tool hints like "this changes nothing") are available through the decorator's `annotations=` argument in the SDK. They are hints, not security: a host may ignore them, and our server must be safe whatever the host does. Read-only order tools in part 2's neighbours carry `readOnlyHint=True`; the ordering tools in MCP in Production 2 carry the opposite.
4. **The handler calls the same menu service**, with Caching with Redis 1's cache in front of it. This is another door into the same kitchen.

**And the placement, stated plainly because it decides the file's shape:** this server object is *not* mounted into Flask. Streamable HTTP is ASGI; our app is WSGI with sync psycopg throughout, and an ASGI app cannot mount into it — there is no mount, no shared event loop to borrow. So `mcp_server.py` is a **separate entry point** (its own uvicorn process, built in part 2), sharing service code **by import** from the one uv project: same `app.menu.service`, same repositories, no copy-paste. One kitchen, a second building.

This server object isn't served anywhere yet — part 2 runs it over Streamable HTTP. Nothing here adds HTTP routes to the Flask app, so the OpenAPI contract pin stays at **56**.

## Step 3: errors the model can use
<!-- bite: d5571980-f2bf-469f-b90b-65a224ad3dac -->

Our services throw `AppError`s. For a tool, an error is part of the conversation: the model should *see* it and recover. FastMCP's spelling is to raise `ToolError` — the SDK turns it into a tool result the model reads (`isError: true`), instead of a protocol failure it can't act on:

`app/mcp/results.py`:

```python
import time

from mcp.server.fastmcp.exceptions import ToolError

from app.shared.errors import AppError


def safely(work, hint: str = "", actor=None, tool: str = ""):
    """Run a sync tool body: our errors become readable ToolErrors; log the call."""
    started = time.monotonic()
    try:
        result = work()
    except AppError as err:
        _log(actor, tool, started, err.code)
        raise ToolError(f"{err.message} {hint}".strip())
    except ToolError:
        _log(actor, tool, started, "tool-error")
        raise
    except Exception as err:
        print(f"mcp tool failed: {err!r}")
        _log(actor, tool, started, "internal-error")
        raise ToolError("Something went wrong on Mama Put's side. Try again in a moment.")
    _log(actor, tool, started, "ok")
    return result
```

(`safely` is sync because our tools are sync; elicitation's async tool in MCP in Production 2 runs its sync body through `anyio.to_thread` and the same wrapper inside. The audit `_log` line — who, which client, which tool, how long, outcome — is part 3's record-keeping, built in now so no tool forgets it.)

The same split as Errors 1: our own errors in plain words; anything unexpected hidden, and logged in full on our side. A model must never see a stack trace or a SQL error: everything it sees may be repeated to the person, or worse, acted on.

The second tool, using it:

```python
@mcp.tool()
def get_dish(
    dish_id: Annotated[str, Field(pattern=r"^\d{1,18}$", description="The dish id from search_menu, like '1'")],
) -> dict:
    """Gets one dish by its id, including whether it's available now.

    Use search_menu first to find the id.
    """
    def work():
        dish = menu_service.get(int(dish_id))
        return {"dish": {**dish_summary(dish), "photoUrl": f"{public_url}/photos/{dish['photo']}" if dish.get("photo") else None}}

    return safely(work, hint="Use search_menu to find dish ids.", tool="get_dish")
```

Ask for dish 99 and the model reads: "Dish 99 was not found. Use search_menu to find dish ids." It calls `search_menu` next, which is exactly what we want.

## The Python in this lesson
<!-- bite: 321ad264-41f3-420a-bc6b-a554d8d0c852 -->

1. **`FastMCP("mama-put", stateless_http=True)` + `@mcp.tool()`**: The SDK's server object and decorator. The decorated function's name, docstring and annotations become the tool definition the model reads in `tools/list`. `stateless_http=True` is part 2's serving decision, stated here because the constructor is where it lives.
2. **`Annotated[str | None, Field(description=...)]`**: Pydantic field metadata on a parameter becomes that input's JSON Schema description — the hint the model steers by, validated before the handler runs.
3. **Sync tool functions**: FastMCP runs sync callables on its threadpool, calling our blocking services directly. The async spelling exists for async stacks; ours is threaded, and mixing models inside one handler is how deadlocks are born.
4. **`raise ToolError("...")`**: FastMCP's recoverable-error channel. The model receives the message as a tool result (`isError`) and can retry differently; a protocol error would end the conversation instead.
5. **Returning `dict`**: Serialised as JSON content for the host. One small shape, money already formatted for a person *and* exact in kobo — the model should never have to do arithmetic it can get wrong.

## Your project so far
<!-- bite: 79fd69ee-9295-4e28-a90c-7d8d3b7f5bb7 -->

```text
mama-put/
├── mcp_server.py                 ← NEW: second entry point (pool + services by import; uvicorn, part 2)
└── app/
    └── mcp/
        ├── server.py             ← NEW: FastMCP server; search_menu, get_dish over the menu service
        └── results.py            ← NEW: safely() -> ToolError with recovery hint + audit log line
```

Only the new and changed files are shown. Nothing serves this yet — the entry point comes with the transport in part 2, and the Flask app is untouched (pin stays 56).

## Common mistakes
<!-- bite: e3a3f8b4-c68c-4268-ac0c-a10a6acdc5fe -->

1. **One tool per REST endpoint.** The model thinks in jobs ("search the menu"), not routes (`get_v2_menu_by_id`). Few, verb-named, intent-shaped tools.
2. **Descriptions written for developers.** "Calls GET /menu" tells the model nothing. Say when to use it, what inputs mean, what comes back — in sentences addressed to the decision, not the implementation.
3. **Returning the kitchen sink.** Fifty fields per dish fills context with noise. Small summaries: name, price both ways, one honest `available`.
4. **Raw exceptions to the model.** A stack trace in a tool result may be repeated to the person or acted on. `ToolError` with a hint for ours; generic words for the rest.
5. **Trying to mount MCP into Flask.** Streamable HTTP is ASGI; WSGI cannot host it. Separate entry point, shared code by import — stated, not worked around.
6. **Async tools by reflex.** In a threaded subject, `async def` tools would block the SDK's loop on sync calls. Match the execution model of the services: sync here, and the eliciting tool later bridges explicitly with `to_thread`.

## Check your understanding
<!-- bite: ed270603-3d56-4ceb-b642-ad7896516410 -->

Try each one before you open the answer.

1. <!-- q: open id="39cac2d3" -->
   Bayo asks "what's cheapest?" and the model calls `get_dish` with `"abc"` as the id. What happens, and which layer stops it?

   <details><summary>Answer</summary>

   The SDK's schema validation: `dish_id` is annotated `Field(pattern=r"^\d{1,18}$")`, so the call is refused with a tool error before our handler runs — the model reads it and retries with a real id from `search_menu`. Validation at the door applies to models exactly as to programmers.

   </details>

2. <!-- q: mcq id="3a51e4b0" -->
   Why is `mcp_server.py` a separate process instead of a route on the Flask app?

   - [x] Streamable HTTP is ASGI and this app is WSGI (sync psycopg, threaded) — an ASGI app cannot mount into it; the MCP server runs under uvicorn as a second entry point sharing services by import
   - [ ] MCP requires its own database
   - [ ] Flask cannot serve JSON-RPC
   - [ ] Separate processes are always better

   <details><summary>Answer</summary>

   The transport's execution model decides the placement, not preference: ASGI in, WSGI out. Sharing by import from the one uv project keeps a single kitchen (same services, same rules) behind a second door in a second process.

   </details>

3. <!-- q: exact id="bae9a071" answer="20" -->
   `search_menu` returns at most how many dishes per call?

   <details><summary>Answer</summary>

   20 — `ListMenuQuery(limit=20)`, stated in the description so the model knows to narrow with `search` instead of paging blindly. Small results are a tool-design budget, not a suggestion.

   </details>

4. <!-- q: open id="897cd41a" -->
   Dish 99 doesn't exist. Write the exact sentence the model should read, and name the two mechanisms that put the hint there.

   <details><summary>Answer</summary>

   "Dish 99 was not found. Use search_menu to find dish ids." Mechanism one: the service's `AppError` message ("Dish 99 was not found.") converted by `safely` into a `ToolError`. Mechanism two: the `hint=` argument appended by `safely`, so the recovery instruction is part of the error channel — the model reads it and calls `search_menu` next.

   </details>

5. <!-- q: mcq id="cce474c3" -->
   A tool body raises an unexpected `RuntimeError` (a bug, with SQL text in its message). What reaches the model?

   - [x] A generic "Something went wrong on Mama Put's side. Try again in a moment." tool error; the full exception is printed to our log only
   - [ ] The RuntimeError text, so the model can report it precisely
   - [ ] A protocol-level crash that ends the conversation
   - [ ] An empty result with `isError` false

   <details><summary>Answer</summary>

   `safely` catches everything that isn't ours, logs it in full server-side, and raises a generic `ToolError`. Anything a model sees may be repeated to the person — internal detail never qualifies as tool output.

   </details>

## Practice
<!-- bite: 18aa44e0-dcb2-416c-a400-f671ef17e98e -->

1. Connect the in-memory SDK client (or the Inspector in part 2's walkthrough) and read your own `tools/list` output as the model sees it: are the descriptions instructions, or documentation for developers? Rewrite one until it's the former.
2. Ask for dish 99, then for a search with a nonsense type (`search: 42`); confirm both recoveries — hint from the error channel, schema refusal from the SDK — without your handler running for the second.

**Done when** `tools/list` shows `search_menu` and `get_dish` with descriptions a model could act on unaided, a missing dish answers with its hint inline, a type-wrong call never reaches the handler, and the same menu service answers REST and MCP identically.

## Before moving on
<!-- bite: a206adb9-2817-49ef-9809-de9a767b2d45 -->

The model has two read tools with honest descriptions and recoverable errors, served by the same services as everything else — from a second process we haven't started yet.

Part 2 gives those tools a wire: a resource, a prompt, and stateless Streamable HTTP you can try with curl, the Inspector, and a real assistant.

**Next:** [[backend/frameworks/flask/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]. A menu resource and a lunch prompt, the stateless `/mcp` endpoint in its own uvicorn process, and testing without a network.

## Related
<!-- bite: 3df920cb-460a-48a6-8cdf-22dbc9bc0cee -->

- [[backend/frameworks/flask/06-other-ways-to-talk/055-grpc-2|Previous: gRPC 2]]
- [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Input Validation 1]] — validation at the door, now also for models

## About this lesson
<!-- bite: 448e07c4-8973-4f9c-8bde-013e4561cefe -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/056-mcp-server-1|Building an MCP Server 1]] in Flask idiom (FastMCP pinned to the 1.x line — `mcp>=1.12,<2` — because 2.x renamed the API, stated aloud; sync tool functions over sync services as FastMCP's threadpool shape, verified through the SDK's in-memory client including schema refusals before handlers and `ToolError` recovery hints; the server as a separate `mcp_server.py` entry point because Streamable HTTP is ASGI and cannot mount into WSGI Flask, sharing services by import from the one uv project), and not run as a whole. Scratch ran on locally-present `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). No Flask routes added; contract pin stays 56.
- **Level:** Intermediate → Advanced. Lesson 56, part 1 of 2 on building an MCP server, in [[backend/frameworks/flask/index|Flask]]. Covers who-is-who in MCP, designing few intent-shaped tools with descriptions as instructions, sync FastMCP tools over the shared menu service from a separate entry point, small meaningful results, and recoverable `ToolError`s with next-step hints instead of stack traces.
