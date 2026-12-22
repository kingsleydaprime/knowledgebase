---
id: ad0499f7-f0c5-4fcc-aab9-abf03e0fa7f3
---

# Building an MCP Server 2: Resources, Prompts and Streamable HTTP

**Streamable HTTP is MCP over ordinary HTTP POSTs: each JSON-RPC message is a POST to one URL, answered either as plain JSON or as an SSE stream when the server has several things to send.**

## Before you start
<!-- bite: 33c8084e-60d7-41c6-a582-64442ff979d8 -->

You should have FastMCP tools from [[backend/frameworks/flask/06-other-ways-to-talk/056-mcp-server-1|Building an MCP Server 1: Tools an AI Can Use]], in `app/mcp/server.py`, not yet served.

After this lesson you will be able to:

1. Offer a resource (attachable data) and a prompt (a canned request) beside the tools.
2. Serve the whole server statelessly over Streamable HTTP from its own uvicorn entry point — and say plainly why it cannot live inside the WSGI Flask app.
3. Try it with curl, the MCP Inspector, and a real assistant; test it network-free through the SDK's in-memory transport.

## What Streamable HTTP is
<!-- bite: f106e890-10ed-46f1-8db2-7864ab7e264a -->

Part 1's tools exist but serve nobody. So how does the server actually run — statelessly, over HTTP, in a process Flask never hosts — and how do you try it with curl, the Inspector, and a real assistant? No upgrade, no long-lived socket — which is also why it fits a stateless deployment: every POST stands alone.

This is part 2 of 2. Resource, prompt, the stateless endpoint in its own process, and trying it three ways.

## Where we stopped
<!-- bite: 0fd81aef-5caf-491a-9c15-f9691aab5d20 -->

Part 1 left a `FastMCP` object with two read tools and a deliberate pin (`mcp>=1.12,<2`). It answers nothing: no transport, no process. This lesson gives it a wire and a front door.

## Terms used in this lesson
<!-- bite: b4f19fea-e258-49f8-948a-d74a5a93e2fb -->

1. **Resource**: This is data the person or app *attaches* to a conversation (`mamaput://menu/today`), as opposed to a tool the model chooses to call. Resources can be templates (`mamaput://dishes/{id}`).
2. **Prompt**: This is a named, parameterised canned request the person picks from the host's menu. Its text is written by us, once, well.
3. **Stateless HTTP**: This is the transport mode where no session is kept between requests: no session manager state to store or resume, any copy can answer any POST.
4. **JSON-RPC**: This is the request/response envelope (`{"jsonrpc":"2.0","method":"tools/call",...}`) every MCP message uses. `initialize` is always the first.

## Step 1: a resource and a prompt
<!-- bite: 62b2299f-9245-4498-aecf-77f4a2ec0d01 -->

**A resource** is information the person or the app can attach, rather than something the model decides to call. Today's whole menu is a good one: someone can say "use Mama Put's menu" and the host attaches it.

```python
@mcp.resource("mamaput://menu/today", mime_type="application/json")
def todays_menu() -> str:
    """Every dish on the menu today, with prices and whether it's still available."""
    from app.menu.schemas import ListMenuQuery
    items, _total = menu_service.list(ListMenuQuery(limit=50))
    return json.dumps([dish_summary(d) for d in items])
```

`mamaput://menu/today` is a URI we invent. It names the resource; it isn't a web address anyone fetches. (Resources can also be templates, like `mamaput://dishes/{id}`, which the SDK supports.) Sync function, same threadpool reasoning as part 1's tools.

**A prompt** is a ready-made request the person picks from a menu in the host. It saves them writing it, and tells the model how to use our tools well:

```python
@mcp.prompt()
def plan_lunch(budget_naira: str) -> str:
    """Suggests a lunch from today's menu within a budget.

    The budget arrives as a string of digits, in naira, like '3000'.
    """
    if not budget_naira.isdigit() or len(budget_naira) > 6:
        raise ToolError("budget_naira must be 1-6 digits, in naira, like '3000'.")
    return (
        "Use the search_menu tool to see what's available at Mama Put today, then suggest a lunch "
        f"for one person that costs at most {naira(int(budget_naira) * 100)}. "
        "Show the price of each item and the total."
    )
```

Prompt arguments always arrive as strings in MCP, which is why the budget is a `str` checked to be digits rather than an `int`.

## Step 2: serving it over Streamable HTTP, stateless, from its own process
<!-- bite: 22b607cc-b709-4ac0-b96e-c57365addd9e -->

An MCP server can run as a program on the person's own computer (stdio), or over HTTP. Mama Put is a web backend, so HTTP — in its **own entry point**, for the reason stated in part 1 and worth restating as the load-bearing fact of this lesson: **Streamable HTTP is ASGI; our Flask app is WSGI.** There is no mount, no `app.wsgi_app` trick, no shared loop to borrow. `mcp_server.py` at the project root is a second program beside `worker.py`, sharing service code by import from the one uv project.

We'll run it **stateless** (`stateless_http=True`): no session kept between requests, so there's no session manager state to store or resume, and any copy of the server can answer any request — exactly how the rest of our API already works. The entry point builds the same services `worker.py` builds (its composition root, copied shape, different program), makes the FastMCP server, and runs its ASGI app under uvicorn directly:

```python
# mcp_server.py (sketch; the file carries the full wiring)
mcp = create_mcp_server(menu_service, orders_service, payments_service,
                        quotes, limits, public_url)
mcp_app = mcp.streamable_http_app()          # stateless_http=True inside create_mcp_server

if __name__ == "__main__":
    uvicorn.run(mcp_app, host=os.environ.get("MCP_HOST", "127.0.0.1"),
                port=int(os.environ.get("MCP_PORT", "8001")))
```

(The `stateless_http=True` flag is the decision worth stating: stateless means every POST is independent, nothing to resume, nothing shared between copies. The stateful mode's session manager would need its own lifecycle and storage story; we don't need server-initiated streams for read-only tools, so we refuse that complexity deliberately. In stateless mode, `GET` and `DELETE` on `/mcp` are not supported — there are no sessions to resume or end — and the SDK answers them accordingly.)

Two honesty notes. First, **no Flask machinery runs inside this process**: no `g.current_user`, no decorators, no idempotency WSGI layer — the tools call services directly, which is safe today (read-only public tools) and becomes the subject of MCP in Production 1, where authentication is built as ASGI middleware in front of this app precisely because there is no `Depends` to lean on. Second, this surface never enters `openapi.json` (different process, different protocol), so the contract pin stays at **56** — the MCP surface is described by the MCP protocol itself (`tools/list`), not by flasgger.

**One security check the spec insists on.** A web page in Bayo's browser could try to send requests to an MCP server running on his own computer, using a trick called DNS rebinding. Servers must check the `Origin` header on incoming requests and refuse origins they don't expect. Our server lives on the internet, not on Bayo's laptop, and Security 2's CORS settings already refuse unknown browser origins on the REST side. But if you ever run an MCP server locally on HTTP, bind it to `127.0.0.1` (the default above), and turn on the transport's DNS-rebinding protection (the SDK has options for allowed hosts and origins; see its README).

## Seeing a stateless endpoint
<!-- bite: a6639c33-f3ee-4bc6-b8d4-377688d08511 -->

Two POSTs from the same assistant, answered by different copies of the server.

![A stateless MCP endpoint in its own process: FastMCP streamable-HTTP app under uvicorn (stateless_http=True, mcp_server.py beside worker.py — ASGI cannot mount into WSGI Flask), so every POST, whether initialize or tools/call search_menu, is answered without a session to resume, and any copy can answer any request; GET and DELETE on /mcp are not supported because there are no sessions](../../../images/fl-mcp-stateless.svg)

## Step 3: trying it
<!-- bite: 7b2502cb-289d-48f8-94a1-255908975ef3 -->

**With curl**, to see that it's really just JSON-RPC over HTTP. First message of any MCP conversation is `initialize`:

```bash
curl -s http://localhost:8001/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'
```

The answer (possibly in SSE format, `event: message` then `data: {...}`) names the server and what it supports. Then list the tools:

```bash
curl -s http://localhost:8001/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

and call one:

```bash
curl -s http://localhost:8001/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_menu","arguments":{"search":"rice"}}}'
```

The `Accept` header must list both types: that's the client saying "I can read a plain answer or a stream".

**With the MCP Inspector**, which is much nicer:

```bash
npx @modelcontextprotocol/inspector
```

It opens in your browser. Choose the **Streamable HTTP** transport, enter `http://localhost:8001/mcp`, connect, and you'll see the tools, resources and prompt, with forms to try each. Look at the tool list as the model will see it. If a description confuses *you*, it'll confuse the model.

**With a real assistant.** For example, in Claude Code:

```bash
claude mcp add --transport http mama-put http://localhost:8001/mcp
```

Then ask: "What rice dishes does Mama Put have today, and what's cheapest?" Watch it call `search_menu` with `search: "rice"`, read the prices, and answer. Other assistants have a settings page for adding an MCP server by URL; the address is the same.

(For an assistant running on someone else's computer to reach your laptop, you'd need a tunnel, like Paystack's webhooks in Payments and Webhooks 2.)

## Step 4: testing without a network
<!-- bite: cdb245f1-fdb6-4de2-a38a-e20e1f64851b -->

One responsibility, one test style — the SDK's in-memory transport connects a real SDK client to the server object in-process:

```python
from mcp.shared.memory import create_connected_server_and_client_session


async def test_search_menu_over_in_memory_transport():
    mcp = create_mcp_server(fake_menu_service(counting=True), "http://test")
    async with create_connected_server_and_client_session(mcp._mcp_server) as client:
        await client.initialize()
        listed = await client.list_tools()
        assert {t.name for t in listed.tools} == {"search_menu", "get_dish"}

        result = await client.call_tool("search_menu", {"search": "rice"})
        assert json.loads(result.content[0].text)["dishes"][0]["name"] == "Jollof rice"

        missing = await client.call_tool("get_dish", {"dish_id": "99"})
        assert missing.isError
        assert "Use search_menu" in missing.content[0].text
```

(One installed-version honesty note, verified in scratch: on `mcp` 1.30 the in-memory client's tool result carries the JSON in `content[0].text` with `structuredContent` unset for dict returns — parse the text, don't assert on a `structuredContent` shape a different SDK version might grow. The HTTP-level guarantee is the same bytes.)

And one HTTP-level test: `POST /mcp` with the `initialize` body above against the running entry point answers 200 and names the server, proving the process, its lifespan, and its uvicorn wiring actually run. The public read-only tools are also exercised through REST's menu tests already; this layer's job is the MCP shape, not the menu rules (again: one kitchen).

## The Python in this lesson
<!-- bite: a3660bee-056c-4403-b45e-86a396b8ccd2 -->

1. **`FastMCP(..., stateless_http=True)` + `mcp.streamable_http_app()`**: The SDK's ASGI app factory for Streamable HTTP. Stateless means no session manager state between POSTs — any copy answers any request, the same property the REST API already has.
2. **`uvicorn.run(mcp_app, ...)` in `mcp_server.py`**: The separate entry point. Because the transport is ASGI and Flask is WSGI, the server cannot mount into the app; it runs beside `worker.py` as its own process, importing the same services. (Contrast the sibling subject, whose ASGI host *can* mount it.)
3. **`@mcp.resource("mamaput://menu/today", mime_type="application/json")`**: Resources are named by invented URIs, not URLs. The host attaches one when the person asks; the model doesn't choose resources, it receives them.
4. **`create_connected_server_and_client_session(mcp._mcp_server)`**: The SDK's in-memory transport: a real client session against the real server object, no sockets. `tools/list` and `tools/call` exercise the same code paths as HTTP.
5. **`Accept: application/json, text/event-stream`**: The client announcing both answer shapes. Forget the second and streamable answers fail in ways that look like server bugs.

## Your project so far
<!-- bite: fc85ceec-dad6-4002-9e74-d81e4a4f44c4 -->

```text
mama-put/
├── mcp_server.py                 ← NEW: second entry point — services by import, uvicorn, stateless
└── app/
    └── mcp/
        └── server.py             ← gains todays_menu resource + plan_lunch prompt
```

Only the new and changed files are shown. The Flask app is untouched; the pin stays at **56**.

## Common mistakes
<!-- bite: 01e00bc9-1058-409f-b5f1-f10f65e1ef85 -->

1. **Trying to mount MCP into Flask.** ASGI does not go into WSGI, at any mount point. Separate process, shared code, stated plainly.
2. **Stateful sessions by default habit.** `stateless_http=True` is a decision: no resume state, any copy answers. Leave it off only when a feature truly needs server-initiated streams.
3. **Missing the dual `Accept` header.** Clients must offer both JSON and event-stream; a curl missing either gets refusal-shaped confusion.
4. **Asserting `structuredContent` across SDK versions.** On the pinned SDK the dict result arrives as JSON text content (verified). Parse what the installed client actually returns.
5. **Forgetting the entry point's own composition root.** `mcp_server.py` builds its services like `worker.py` does; importing `app.main` would drag the whole web app (and its module-level `create_app()`) into the MCP process.
6. **Binding locally without Origin thought.** DNS rebinding targets local servers; loopback bind plus the transport's host/origin protections are the local-dev baseline.

## Check your understanding
<!-- bite: 6095abb5-30b9-4d0b-9820-627151bf3ae3 -->

Try each one before you open the answer.

1. <!-- q: open id="e56cb953" -->
   Why can't `mcp_server.py` simply mount its app on the Flask app at `/mcp`, the way the FastAPI sibling mounts it?

   <details><summary>Answer</summary>

   Mounting is an ASGI concept: the sibling's host *is* an ASGI app, so a sub-application slots in. This subject's host is WSGI (sync psycopg, threaded, `app.wsgi_app` all the way down) — there is no ASGI mount point for a Streamable HTTP app to occupy. Hence a second entry point beside `worker.py`, sharing services by import.

   </details>

2. <!-- q: mcq id="3929724e" -->
   In stateless mode, what happens to `GET /mcp` and `DELETE /mcp`?

   - [x] They are not supported — there are no sessions to resume or end, and the SDK answers accordingly
   - [ ] GET resumes the last session by id
   - [ ] Both behave exactly as in stateful mode
   - [ ] DELETE logs the client out of Mama Put

   <details><summary>Answer</summary>

   Stateless means every POST is independent: no session ids, nothing to resume, nothing to delete. The upside is the deployment shape — any copy answers any request, like the REST API — paid for by giving up server-initiated streams tied to a session.

   </details>

3. <!-- q: exact id="349fe404" answer="8001" -->
   The MCP entry point binds `127.0.0.1` by default. On which port does `mcp_server.py` listen unless `MCP_PORT` says otherwise?

   <details><summary>Answer</summary>

   8001 — deliberately distinct from Flask's 5000 and gRPC's 50051, so one laptop runs web, worker, gRPC and MCP side by side with no port collisions and no ambiguity about which door answered.

   </details>

4. <!-- q: open id="809a1ec6" -->
   `plan_lunch` receives its budget as a string. Why, and what does the handler do about it?

   <details><summary>Answer</summary>

   Prompt arguments always arrive as strings in MCP — there is no typed wire type to lean on. The handler therefore checks `budget_naira.isdigit()` and a length bound itself, raising a `ToolError` that teaches the caller the format ("1-6 digits, in naira, like '3000'") instead of trusting a conversion that may throw something unreadable.

   </details>

5. <!-- q: mcq id="6cf52b66" -->
   A tool returns a dict. Through the pinned SDK's in-memory client, where does the model-sized JSON actually arrive?

   - [x] As JSON text in `content[0].text` (with `structuredContent` unset on this version) — parse the text, don't assert a structured shape the version doesn't promise
   - [ ] Always in `structuredContent`, guaranteed by the protocol
   - [ ] Only over HTTP, never in-memory
   - [ ] In the tool's docstring

   <details><summary>Answer</summary>

   Verified on `mcp` 1.30: dict returns serialise to JSON text content in-memory, `structuredContent` stays `None`. Tests should parse `content[0].text` (as Step 4 does) so the assertion survives SDK shape changes instead of pinning to one.

   </details>

## Practice
<!-- bite: 9fa8f7fd-e600-4ab1-9a42-2dccecf544da -->

1. Run `mcp_server.py`, then the three curls from Step 3, and the Inspector against it. Read your own `tools/list` output as a model would: could you pick the right tool from these descriptions alone?
2. Kill and restart the MCP process mid-conversation (new client session) and confirm a fresh `initialize` + `tools/call` works with no state carried over — the stateless claim, demonstrated.

**Done when** curl, the Inspector and (if you have one) a real assistant all list and call the tools from the separate process, a restarted server answers immediately with no session recovery, in-memory tests pass on content text, and nothing in the Flask app changed to achieve it.

## Before moving on
<!-- bite: 5f45f1aa-3ca0-4fd3-821e-391d814ee802 -->

The assistant can now read Mama Put's menu inside a conversation, from a stateless second process sharing the one kitchen. What it cannot yet do is act *as Bayo* — every tool so far is public and read-only.

**Next:** [[backend/frameworks/flask/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1: Logging In as the Person]]. OAuth discovery, PyJWT verification against a JWKS in the MCP process, an always-customer actor, and scopes on top of the same permissions.

## Related
<!-- bite: d0ade5f2-d4d1-49fb-8a1c-20ceecf4d121 -->

- [[backend/frameworks/flask/06-other-ways-to-talk/056-mcp-server-1|Previous: Building an MCP Server 1]]
- [[backend/frameworks/flask/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] — SSE, the wire format inside Streamable HTTP's streaming answers

## About this lesson
<!-- bite: 0a1613c8-9c7d-496b-afb9-e4c80b1e66f2 -->

- **Not run yet:** written from [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2]] in Flask idiom (the stateless Streamable HTTP app served by uvicorn from its own `mcp_server.py` entry point — ASGI cannot mount into WSGI Flask, stated as the load-bearing placement fact; services shared by import from the one uv project; resource and prompt added; `mcp>=1.12,<2` pin from part 1), and not run as a whole. Verified in scratch while writing: the entry point boots under uvicorn and serves `initialize`/`tools/list`/`search_menu` over real HTTP to the SDK client, restarts statelessly, and the in-memory transport exercises the same paths (with dict results arriving as JSON text content on this SDK version, taught as the parsing rule). Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). No Flask routes added; contract pin stays 56.
- **Level:** Intermediate → Advanced. Lesson 57, part 2 of 2 on building an MCP server, in [[backend/frameworks/flask/index|Flask]]. Covers resources and prompts beside tools, stateless Streamable HTTP as the serving decision, the separate uvicorn entry point forced by ASGI-vs-WSGI, trying the server with curl/Inspector/assistant, and network-free testing through the in-memory transport.
