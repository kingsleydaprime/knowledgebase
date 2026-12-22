---
id: 62831431-7d61-49b2-9e77-fb25193fa13a
---

# Building an MCP Server 2: Resources, Prompts and Streamable HTTP

**Streamable HTTP is MCP's transport for servers on the web: the client POSTs each JSON-RPC message to one URL, and the server answers in the response, optionally as a stream.**

## Before you start
<!-- bite: 4f0c3ab1-f68c-4434-a01e-c92b30e1fa89 -->

You should have `create_mcp_server` with `search_menu` and `get_dish` from [[backend/frameworks/fastapi/06-other-ways-to-talk/056-mcp-server-1|Building an MCP Server 1]].

After this lesson you will be able to:

1. Add a resource and a prompt, and say who chooses to use each.
2. Serve the FastMCP server from FastAPI over **Streamable HTTP**, stateless, mounted at `/mcp`.
3. Try it with the MCP Inspector and a real assistant, and test it without any network.

## What Streamable HTTP is
<!-- bite: 05bf32f2-8080-4c85-8d7a-4c6328b05284 -->

Our MCP server has two tools, but no assistant can reach it. So how is an MCP server served from the same FastAPI app, and how do we know assistants actually pick the right tools? **A server that keeps no sessions can answer each POST on its own.**

This is part 2 of 2. We add a resource and a prompt, serve `/mcp`, try it, and test it.

## Where we stopped
<!-- bite: 236d0782-0f17-4e95-9075-bb8bedeefac1 -->

Part 1 built the tools as a server object. It isn't mounted anywhere, it has no resource or prompt, and we've never watched a real assistant use it.

## Terms used in this lesson
<!-- bite: b75028d7-d850-48fb-83a7-e506243aa9f8 -->

1. **Resource**: This is a piece of information the host or the person can choose to read, identified by a URI, like `mamaput://menu`. Tools are for the *model* to call; resources are usually picked by the *application* or person to add as context.
2. **Prompt**: This is a ready-made request template the person can pick, like "Plan my lunch under a budget".
3. **Transport**: This is how those messages travel. **stdio** runs the server as a program on the same computer. **Streamable HTTP** serves it over HTTP, which is what a web backend like ours does.

## Step 1: a resource and a prompt
<!-- bite: 0fa79338-1487-4fd2-a237-40293cf74be4 -->

**A resource** is information the person or the app can attach, rather than something the model decides to call. Today's whole menu is a good one: someone can say "use Mama Put's menu" and the host attaches it.

```python
@mcp.resource("mamaput://menu/today", mime_type="application/json")
async def todays_menu() -> str:
    """Every dish on the menu today, with prices and whether it's still available."""
    page = await menu_service.list(limit=50)
    return json.dumps([dish_summary(d) for d in page.items])
```

`mamaput://menu/today` is a URI we invent. It names the resource; it isn't a web address anyone fetches. (Resources can also be templates, like `mamaput://dishes/{id}`, which the SDK supports.)

**A prompt** is a ready-made request the person picks from a menu in the host. It saves them writing it, and tells the model how to use our tools well:

```python
@mcp.prompt()
async def plan_lunch(budget_naira: str) -> str:
    """Suggests a lunch from today's menu within a budget.

    The budget arrives as a string of digits, in naira, like '3000'.
    """
    if not budget_naira.isdigit() or len(budget_naira) > 6:
        raise ToolError("budget_naira must be 1-6 digits, in naira, like '3000'.")
    return (
        "Use the search_menu tool to see what's available at Mama Put today, then suggest a lunch "
        f"for one person that costs at most ₦{budget_naira}. Show the price of each item and the total."
    )
```

Prompt arguments always arrive as strings in MCP, which is why the budget is a `str` checked to be digits rather than an `int`.

## Step 2: serving it over Streamable HTTP, stateless, from FastAPI
<!-- bite: 93db6f6e-c6e6-4287-a74d-8b12a4694eca -->

An MCP server can run as a program on the person's own computer (stdio), or over HTTP. Mama Put is a web backend, so HTTP, on the same FastAPI app, at one URL: `/mcp`.

**Streamable HTTP** is simple at heart: the client POSTs a JSON-RPC message to `/mcp`; the server answers either with a plain JSON response or, when it has several things to send, with a stream of events (the SSE format from Real-time Updates 1). The SDK handles all of that.

We'll run it **stateless** (`stateless_http=True`): no session kept between requests, so there's no session manager state to store or resume, and any of our servers can answer any request — exactly how the rest of our API already works. FastMCP hands us a ready Starlette app for this transport; we mount it and run its lifespan inside ours:

```python
mcp = FastMCP("mama-put", stateless_http=True)
# ...tools, resource, prompt (part 1 + step 1)...

mcp_app = mcp.streamable_http_app()

app = create_app(...)                      # the existing factory
app.mount("/mcp", mcp_app)
```

and in the lifespan, the mounted app's session machinery must actually run — nested, beside the pool:

```python
async with mcp_app.router.lifespan_context(mcp_app):
    yield
```

(The `stateless_http=True` flag is the decision worth stating: stateless means every POST is independent, nothing to resume, nothing shared between copies. The stateful mode's session manager would need its own lifecycle and storage story; we don't need server-initiated streams for read-only tools, so we refuse that complexity deliberately. In stateless mode, `GET` and `DELETE` on `/mcp` are not supported — there are no sessions to resume or end — and the SDK answers them accordingly.)

Two honesty notes. First, the mount goes through our middleware stack's *outer* layers only as far as Starlette mounts do: the mounted app is its own ASGI app, so per-route `Depends` from the REST stack do not run inside it. That's fine today (read-only public tools); MCP in Production 1 puts authentication in front of this mount as middleware-shaped checks, precisely because mount boundaries don't inherit route dependencies. Second, mounts don't appear in the OpenAPI document, so the contract pin stays at **118** — the MCP surface is described by the MCP protocol itself (`tools/list`), not by `openapi.json`.

**One security check the spec insists on.** A web page in Bayo's browser could try to send requests to an MCP server running on his own computer, using a trick called DNS rebinding. Servers must check the `Origin` header on incoming requests and refuse origins they don't expect. Our server lives on the internet, not on Bayo's laptop, and Security 2's CORS settings already refuse unknown browser origins. But if you ever run an MCP server locally on HTTP, bind it to `127.0.0.1`, and turn on the transport's DNS-rebinding protection (the SDK has options for allowed hosts and origins; see its README).

## Seeing a stateless endpoint
<!-- bite: d63207c5-3c11-44e3-9a95-d4a0f412a2cc -->

Two POSTs from the same assistant, answered by different copies of the API.

![A stateless MCP endpoint in FastAPI: FastMCP's streamable-HTTP app is mounted at /mcp with stateless_http=True, so every POST, whether initialize or tools/call search_menu, is answered without a session to resume, and any copy of the API can answer any request; GET and DELETE on /mcp are not supported because there are no sessions](../../../images/fa-mcp-stateless.svg)

## Step 3: trying it
<!-- bite: 57685c0c-2bc7-48ee-97d5-fdb244237963 -->

**With curl**, to see that it's really just JSON-RPC over HTTP. First message of any MCP conversation is `initialize`:

```bash
curl -s http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'
```

The answer (possibly in SSE format, `event: message` then `data: {...}`) names the server and what it supports. Then list the tools:

```bash
curl -s http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

and call one:

```bash
curl -s http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_menu","arguments":{"search":"rice"}}}'
```

The `Accept` header must list both types: that's the client saying "I can read a plain answer or a stream".

**With the MCP Inspector**, which is much nicer:

```bash
npx @modelcontextprotocol/inspector
```

It opens in your browser. Choose the **Streamable HTTP** transport, enter `http://localhost:8000/mcp`, connect, and you'll see the tools, resources and prompt, with forms to try each. Look at the tool list as the model will see it. If a description confuses *you*, it'll confuse the model.

**With a real assistant.** For example, in Claude Code:

```bash
claude mcp add --transport http mama-put http://localhost:8000/mcp
```

Then ask: "What rice dishes does Mama Put have today, and what's cheapest?" Watch it call `search_menu` with `search: "rice"`, read the prices, and answer. Other assistants have a settings page for adding an MCP server by URL; the address is the same.

(For an assistant running on someone else's computer to reach your laptop, you'd need a tunnel, like Paystack's webhooks in Payments and Webhooks 2.)

## Step 4: testing without a network
<!-- bite: 4a11340f-fa68-4526-b324-229666835a8a -->

One responsibility, one test style — FastMCP's in-memory transport connects a real SDK client to the server object in-process:

```python
from mcp.shared.memory import create_connected_server_and_client_session


async def test_search_menu_over_in_memory_transport():
    mcp = create_mcp_server(fake_menu_service(counting=True), "http://test")
    async with create_connected_server_and_client_session(mcp._mcp_server) as client:
        await client.initialize()
        listed = await client.list_tools()
        assert {t.name for t in listed.tools} == {"search_menu", "get_dish"}

        result = await client.call_tool("search_menu", {"search": "rice"})
        assert result.structuredContent["dishes"][0]["name"] == "Jollof rice"

        missing = await client.call_tool("get_dish", {"dish_id": "99"})
        assert missing.isError
        assert "Use search_menu" in missing.content[0].text
```

And one HTTP-level test through Testing 1's transport: `POST /mcp` with the `initialize` body above answers 200 and names the server, proving the mount and its lifespan actually run. The public read-only tools are also exercised through REST's menu tests already; this layer's job is the MCP shape, not the menu rules (again: one kitchen).

## The Python in this lesson
<!-- bite: c4bc0cae-4c43-4141-b548-92bd69e6224a -->

1. **`FastMCP(name, stateless_http=True)`**: The constructor flag that refuses sessions. Every request is independent, so any copy can answer any POST — the same statelessness the REST API already assumes.
2. **`mcp.streamable_http_app()`**: Builds the Starlette app for Streamable HTTP. Mounting it is one `app.mount` line; its lifespan still has to *run* (next point).
3. **`mcp_app.router.lifespan_context(mcp_app)`**: Entering the mounted app's lifespan inside ours. A mounted app whose lifespan never runs serves nothing correctly — session managers and transports start there.
4. **`@mcp.resource("mamaput://menu/today")`**: A URI-named readable. The handler's return becomes the resource contents; the URI is ours to invent.
5. **`create_connected_server_and_client_session`**: The SDK's in-memory client↔server pair for tests. Real protocol, no sockets.

## Your project so far
<!-- bite: 57120a4e-b671-4c01-9726-d82b98d02eb8 -->

```text
mama-put/
└── app/
    ├── factory.py                ← mounts the MCP app at /mcp; lifespan nests its lifespan_context
    └── mcp/
        ├── server.py             ← tools (part 1) + todays-menu resource + plan_lunch prompt
        └── results.py            ← safely() → ToolError
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: f01f31fa-cb1d-4fe8-b317-569cfeef7744 -->

1. **Stateful by accident.** Sessions tie requests to one server copy. For a stateless API, say `stateless_http=True` and mean it.
2. **Mounting without running the mounted lifespan.** The endpoint exists but misbehaves. Nest `lifespan_context`.
3. **Expecting REST dependencies inside the mount.** Mounted apps are their own ASGI world; auth for MCP is middleware-shaped (next lesson), not `Depends`.
4. **Descriptions written for programmers.** The model is the reader. If the Inspector's tool list reads like plumbing, rewrite it.
5. **Skipping the real-assistant try.** In-memory tests prove shape; only a real model proves the descriptions work.

## Check your understanding
<!-- bite: 84d74e43-9bec-44a9-a4b1-a3cfd429918d -->

Try each one before you open the answer.

1. <!-- q: open id="40e65a6c" -->
   Who chooses to use a resource, a tool, and a prompt — the model, the person/app, or the server?

   <details><summary>Answer</summary>

   Tools: the model chooses, mid-conversation. Resources: the person or app attaches them as context. Prompts: the person picks one from the host's menu. The server offers all three but chooses none.

   </details>

2. <!-- q: mcq id="a483670c" -->
   Why run `/mcp` stateless (`stateless_http=True`)?

   - [x] No session state to store or resume, so any server copy can answer any request
   - [ ] Stateless is faster per call
   - [ ] MCP requires stateless over HTTP
   - [ ] Sessions can't survive FastAPI mounts

   <details><summary>Answer</summary>

   With no sessions, there's nothing pinned to one copy and nothing to share or resume. It matches how the rest of our API already works, and read-only tools need no server-initiated stream.

   </details>

3. <!-- q: exact id="89689130" answer="405" -->
   A client sends `GET /mcp` hoping to open a server-to-client stream. In stateless mode, what does it get?

   <details><summary>Answer</summary>

   Not supported (405-class refusal from the transport): stateless mode has no sessions and no server-initiated stream to open. POST is the only verb that carries messages.

   </details>

4. <!-- q: open id="8ffa1379" -->
   You mount the MCP app and `POST /mcp` returns errors or hangs, though the in-memory client worked. What did you most likely forget?

   <details><summary>Answer</summary>

   The mounted app's lifespan. `streamable_http_app()` needs its `lifespan_context` entered inside our lifespan; a mount without it serves a half-started transport. Nest it, as the lesson shows.

   </details>

5. <!-- q: mcq id="4eda800c" -->
   Do REST route dependencies (`Depends(require_user)`) run inside the mounted MCP app?

   - [ ] Yes, mounts inherit the host app's dependencies
   - [x] No; a mounted ASGI app is its own world, which is why MCP auth is middleware-shaped in the next lesson
   - [ ] Only for POST requests
   - [ ] Only in production

   <details><summary>Answer</summary>

   No. `app.mount` hands requests to a separate ASGI app; FastAPI dependencies of the host don't apply inside it. Authentication for `/mcp` must wrap the mount itself.

   </details>

## Practice
<!-- bite: c1caada1-3a75-435f-980c-2ee55c3aa656 -->

1. Add the resource and prompt, mount the app statelessly, and run the Inspector against it.
2. Connect a real assistant and ask the rice question from Step 3.
3. Write the in-memory and HTTP tests from Step 4.

**Done when** the Inspector lists both tools, the resource and the prompt; a real assistant answers the rice question by calling `search_menu`; `POST /mcp` with `initialize` answers 200 through the mounted app; and the in-memory tests pass with no network.

## Before moving on
<!-- bite: 40e0a43c-9625-497f-8413-9a55fe21b804 -->

Assistants can now discover and use Mama Put's public tools from any MCP host, served statelessly from the same FastAPI app.

But Bayo's assistant still acts as nobody in particular. The moment it orders *for Bayo*, it needs his login, his scopes, and a hard ceiling on what a confused model can do with them.

**Next:** [[backend/frameworks/fastapi/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1: Logging In as the Person]]. OAuth for MCP, token checks in PyJWT idiom, a customer-only actor, and scopes on top of permissions.

## Related
<!-- bite: fbbff306-91bc-4f90-84fc-79ac108488bd -->

- [[backend/frameworks/fastapi/06-other-ways-to-talk/056-mcp-server-1|Previous: Building an MCP Server 1]]
- [[backend/frameworks/fastapi/05-what-real-products-need/049-real-time-2|Real-time Updates 2]] — tickets, when a browser couldn't send our header either

## About this lesson
<!-- bite: fb46ea3e-732e-4e64-8bf8-7c587fa66107 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2]] in FastAPI/FastMCP idiom, and not run. Adaptations pinned: FastMCP's `streamable_http_app()` is **mounted** into the FastAPI app with `stateless_http=True` (the stateless decision stated in-lesson: no sessions to resume, any copy answers any POST, `GET`/`DELETE` unsupported), and the mounted app's lifespan is nested inside the factory lifespan — the FastAPI-shaped version of Express's per-request server construction, with the same "every open needs a close" discipline. Mounts don't inherit REST `Depends` (stated: MCP auth will wrap the mount), and mounts add no OpenAPI operations, so the pin stays 118. Live-check risks: `streamable_http_app()` name/signature and `stateless_http` behaviour in the installed SDK, lifespan nesting mechanics for mounted apps, in-memory test transport API (`create_connected_server_and_client_session`), and status codes `GET`/`DELETE /mcp` actually return stateless.
- **Level:** Advanced. Lesson 57, part 2 of 2 on building an MCP server, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers resources and prompts (who chooses each), serving FastMCP statelessly over Streamable HTTP by mounting into FastAPI, trying it with the Inspector and a real assistant, and testing without a network.
