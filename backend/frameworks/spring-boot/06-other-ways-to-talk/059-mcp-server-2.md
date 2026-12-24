---
id: 7e7ac0e0-02be-46ae-85bb-1ce0ab4dd0ac
---

# Building an MCP Server 2: Resources, Prompts and Streamable HTTP

**Streamable HTTP is MCP's transport for servers on the web: the client POSTs each JSON-RPC message to one URL, and the server answers in the response, optionally as a stream of events.**

## Before you start
<!-- bite: 4ae0979a-64f9-4f1c-a317-8416f34aa7a9 -->

You should have `MenuMcpTools` with `search_menu` and `get_dish` from [[backend/frameworks/spring-boot/06-other-ways-to-talk/058-mcp-server-1|Building an MCP Server 1]].

After this lesson you will be able to:

1. Add a resource and a prompt, and say who chooses to use each.
2. Serve the MCP server over Streamable HTTP without sessions, by configuration.
3. Try it with curl, the MCP Inspector and a real assistant, and test it without a network round trip through a model.

## What Streamable HTTP is
<!-- bite: d74fcc92-a7d8-4be0-840a-6fccfeb2bc45 -->

A server that keeps no sessions can answer each POST on its own, so any copy of the app can answer any request. Tools are joined by a resource the person attaches and a prompt the person picks, and the endpoint is then tried the way real assistants use it.

## Think of it like this
<!-- bite: f58e9962-1a5b-4dab-8a3f-c687069345ea -->

Every message to Mama Put's counter arrives as its own slip of paper, complete in itself: who is asking, what they want, how to reach them. The clerk answers that slip, stamps it, and bins it. The next slip starts from nothing — nothing is remembered between slips, so any clerk at any counter can answer any slip.

A stateful server is the opposite counter: the clerk remembers your face, your usual order and where the conversation left off, and the next slip only makes sense to the clerk who took the first.

**Where the picture stops working.** A slip cannot ask a follow-up question half an hour later, and a stateless server cannot push a notification to a slip that has already been answered. MCP conversations are many slips, each complete; server-initiated messages are the price of keeping nothing, stated in Step 2 rather than discovered later.

## Where we stopped
<!-- bite: 010cba7c-990e-49b4-8379-c1a7128d69e0 -->

The tools exist as annotated methods on a bean. The starter has registered its endpoint, but the transport has not been examined, there is no resource or prompt, and no real assistant has been watched choosing a tool.

## Terms used in this lesson
<!-- bite: 8c5f3751-f815-45e0-a450-e8f74f358479 -->

1. **Resource**: This is a piece of information the host or the person can choose to read, identified by a URI, like `mamaput://menu/today`. Tools are for the model to call; resources are usually picked by the application or person to attach as context.
2. **Prompt**: This is a ready-made request template the person can pick, like “Plan my lunch under a budget”.
3. **Transport**: This is how those messages travel. **stdio** runs the server as a program on the same computer. **Streamable HTTP** serves it over HTTP, which is what a web backend does.
4. **Stateless**: This describes a server that keeps no session between requests. Every POST stands alone and can be answered by any copy.

## Step 1: a resource and a prompt
<!-- bite: 95acfc8e-47fb-4ff4-9a3b-6094caf19170 -->

**A resource** is information the person or the app attaches, rather than something the model decides to call. Today's whole menu is a good one: someone can say “use Mama Put's menu” and the host attaches it. `MenuMcpTools` gains the method, and `McpResults` gains the plain JSON spelling the resource returns (`toJsonText`, with `success` delegating to it):

```java
    @McpResource(uri = "mamaput://menu/today", name = "todays-menu",
            description = "Every dish on the menu today, with prices and whether it is still available.",
            mimeType = "application/json")
    public String todaysMenu() {
        Page<Dish> page = menu.list(ListMenuQuery.of(1, 50, null, null, null, null, null, null));
        return results.toJsonText(page.items().stream().map(DishSummary::of).toList());
    }
```

```java
    public String toJsonText(Object value) {
        try {
            return mapper.writeValueAsString(value);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("value would not serialise", ex);
        }
    }
```

(`McpResults` gains that one method; its private `toJson` becomes a delegating call, so tool answers and resource contents share the single serialiser settings.) `mamaput://menu/today` is a URI invented for the purpose. It names the resource; it is not a web address anyone fetches. The 50 cap is the same discipline as the tool's 20, at resource size: a host attaching the menu attaches at most one page of it.

**A prompt** is a ready-made request the person picks from a menu in the host. It saves them writing it, and tells the model how to use the tools well:

```java
    @McpPrompt(name = "plan_lunch",
            description = "Suggests a lunch from today's menu within a budget.")
    public List<PromptMessage> planLunch(
            @McpPromptParam(description = "Most you want to spend, in whole naira, like '3000'")
            String budgetNaira) {
        if (budgetNaira == null || !budgetNaira.matches("^\\d{1,6}$")) {
            throw new IllegalArgumentException(
                    "budgetNaira must be whole naira from 0 to 999999, like '3000'");
        }
        long budget = Long.parseLong(budgetNaira);
        String text = "Use the search_menu tool to see what is available at Mama Put today, then suggest "
                + "a lunch for one person that costs at most ₦"
                + String.format(java.util.Locale.ROOT, "%,d", budget)
                + ". Show the price of each item and the total.";
        return List.of(new PromptMessage(Role.USER, new TextContent(text)));
    }
```

(`io.modelcontextprotocol.spec.McpSchema.PromptMessage`, `...Role` and `...TextContent` join `MenuMcpTools`' imports, with the three new annotation imports.) Prompt arguments arrive as text in MCP, which is why the budget is a `String` with a digit pattern rather than a number type: the pattern is checked in the handler, the Spring shape's door check, and a refusal surfaces to the host as a prompt error the person can correct by re-picking with a sane budget.

## Worked example 1: the prompt, filled in
<!-- bite: 574f9222-a22b-4a3d-a904-4f1eabac644c -->

Bayo picks “Plan lunch at Mama Put” and enters `3000`.

| Piece | Value |
|---|---|
| Argument as picked | `budgetNaira = "3000"` — text, 4 digits, pattern passes |
| Parsed budget | 3000 whole naira |
| Message the model receives | “Use the search_menu tool… costs at most **₦3,000**. Show the price of each item and the total.” |
| A budget of `3000.50` or `-5` | Refused before any message is built — decimals and signs are not whole naira |

Meanwhile the resource answers independently of any conversation: `mamaput://menu/today` returns the JSON array of at most 50 summaries — the same `DishSummary` records the tool returns, serialised by the same Jackson. One shape, two doors, no second formatter to drift.

## Seeing a resource and a prompt
<!-- bite: 066f4a59-d101-4a1e-b2f6-c298b4e89759 -->

Who chooses what, in one picture.

![A resource and a prompt: the person or app attaches todays menu as context under its URI, and picks plan lunch with a budget of 3000 whole naira, while only tools are the models own choice during a conversation.](../../../images/sb10-resource-and-prompt.svg)

## Step 2: serving it stateless — configured, not hand-built
<!-- bite: fac1263f-0cca-4ab4-bcf5-dd565fe4ea22 -->

Mama Put is a web backend, so the transport is HTTP, at one URL: `/mcp`. The Express original hand-built a transport per POST, turned sessions off in its constructor, and answered GET and DELETE by hand. The Spring shape is the starter's bargain from the previous lesson: the transport is configured, not assembled. Two properties carry the whole decision:

```properties
spring.ai.mcp.server.protocol=STREAMABLE
spring.ai.mcp.server.stateless=true
```

**Stateless is chosen aloud against stateful sessions.** Stateful mode keeps a session per client: the server can push messages between requests, and in return every session pins its client to the copy that holds it — the exact coupling Scaling Out 1's three-copies-behind-a-gateway deployment cannot afford, and one the rest of this API never accepted (a Bearer token, not a server session, says who is calling on every REST request). Stateless costs the push channel: no server-initiated streams, no resume point. Nothing at Mama Put pushes through MCP; the kitchen feed has its own doors. So sessions are off, every POST builds its exchange fresh and discards it, and GET and DELETE have no session to open or close — the framework's transport answers them in stateless mode rather than hand-written 405s, a behaviour the live check verifies on the pinned line.

Three surroundings come free and are worth naming:

1. **The general rate limit already counts `/mcp`.** `RateLimitFilter` (@Order 3, Security 1) sees every POST and spends from the per-address bucket — an AI in a loop is counted like any other flood. The Express original mounted a separate MCP limiter at this point; the Spring divergence is pinned: the general bucket covers the unauthenticated loop today, and the per-person bucket that an authenticated loop needs arrives in MCP in Production 3, when an actor exists to key it on.
2. **`/mcp` sits outside `/v1` and `/v2`.** MCP carries its own versioning: client and server agree a protocol version in their first message.
3. **Origin checks are already the web tier's job.** Security 1's CORS settings refuse unexpected browser origins, and MCP clients are not browsers. The rebinding attack the spec warns about targets servers on the owner's own laptop; Mama Put's endpoint is a deployed service, and a locally-run copy binds as the dev server always has. The check that matters here — who is calling — is identity, and it arrives next lesson.

**The audit consequence, derived now.** Configuration changes no handlers: pin stays **58** (15 + 10 + 33) and the inventory stays **60** (58 operations plus framework-held `POST /graphql` and `POST /mcp`). No migration: a resource is a read, a prompt is text, and a transport setting is three lines of properties.

## Worked example 2: three POSTs, three servers, no sessions
<!-- bite: 4a31f18f-1d7a-4714-b585-70d581cfe633 -->

One assistant session, carried by three independent POSTs:

| POST | What the framework builds | What survives the answer |
|---|---|---|
| `initialize` | A fresh exchange answering protocol version and capabilities | Nothing |
| `tools/list` | A fresh exchange listing the two tools | Nothing |
| `tools/call search_menu` | A fresh exchange running the tool on this process's bean | The answer text |

**3 POSTs, 3 exchanges built and discarded, 0 sessions kept.** Any of three app copies behind a gateway could have answered any of the three, in any order, with nothing shared between them — REST's deployment property, inherited by configuration.

## Seeing a stateless endpoint
<!-- bite: 9d6609c9-43e4-458f-aa35-1c2601bf40f2 -->

Two POSTs from the same assistant, answered by different copies of the API.

![A stateless MCP endpoint: every POST to slash mcp builds a fresh server and transport, answers the one message, and throws both away, so three posts cost three servers and no session is ever kept between requests.](../../../images/sb10-mcp-stateless.svg)

## Step 3: trying it
<!-- bite: e0736e50-9872-4ba6-832e-53a2335b67b6 -->

**With curl**, to see that it really is JSON-RPC over HTTP. The first message of any MCP conversation is `initialize`:

```bash
curl -s http://localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'
```

The answer (possibly in SSE format, `event: message` then `data: {...}`) names the server and what it supports. Then list the tools and call one:

```bash
curl -s http://localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'

curl -s http://localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_menu","arguments":{"search":"rice"}}}'
```

The `Accept` header must list both types: the client saying “I can read a plain answer or a stream”.

**With the MCP Inspector**, which is much nicer:

```bash
npx @modelcontextprotocol/inspector
```

Choose the **Streamable HTTP** transport, enter `http://localhost:8080/mcp`, connect, and see the tools, the resource and the prompt, with forms to try each. Look at the tool list as the model will see it. If a description confuses a person reading it, it will confuse the model.

**With a real assistant.** For example, in Claude Code:

```bash
claude mcp add --transport http mama-put http://localhost:8080/mcp
```

Then ask: “What rice dishes does Mama Put have today, and what's cheapest?” Watch it call `search_menu` with `search: "rice"`, read the prices, and answer. Other assistants have a settings page for adding an MCP server by URL; the address is the same. (For an assistant running on someone else's computer to reach a laptop, a tunnel is needed, as for Paystack's webhooks.)

## Step 4: testing
<!-- bite: 13ae8916-9a4c-4360-a3d3-aaffca0a3740 -->

1. **Resource and prompt as plain methods.** Over the fake `MenuService`: `todaysMenu()` returns JSON naming jollof at “₦1,500”; `planLunch("3000")` returns one user message containing “₦3,000” and the instruction to show each price; `planLunch("3000.50")` throws the budget refusal and builds no message.
2. **The endpoint over HTTP.** One MockMvc test: POST `tools/list` to `/mcp` with the dual `Accept` header and assert the body names `search_menu`, `get_dish`, the `todays-menu` resource and `plan_lunch` — the starter wiring, proven without a model.
3. **The descriptions, with a real model.** Ten questions a customer might ask, handed to a real assistant connected to the endpoint. Record which tool each took. A question answered by the wrong tool is a description bug, fixed by rewriting words — the only test that grades the model's reader.

## The Java, step by step
<!-- bite: f8cb8846-2845-4fb5-bd24-0fd3ba63c323 -->

1. **`@McpResource(uri, name, description, mimeType)` on a `String`-returning method**: The URI is the resource's published name, the mime type its contract, and the returned text its contents. Returning the serialised summaries keeps one JSON spelling for tool results and resource contents alike.
2. **`@McpPrompt` returning `List<PromptMessage>`**: A prompt is a template that becomes messages. Building `PromptMessage(Role.USER, TextContent)` in the handler keeps the wording in our code, next to the tools it instructs — a wording change is a code change, reviewed like one.
3. **`@McpPromptParam` on a `String`**: Prompt arguments are text by the protocol's design, so the handler owns the parse. The digit pattern is the same door-check shape as the dish id: typed on the wire is not the same as sensible.
4. **Properties over a transport bean**: `protocol` and `stateless` are the starter's configuration surface. Where the Express original wrote a constructor argument and a per-request lifecycle, Boot reads two lines — and the audit consequence is that no handler of ours exists to classify.

## Your project so far
<!-- bite: 4a9c5bd2-b56f-41fe-84f3-29985d5102c0 -->

```text
mama-put/
├── src/main/resources/
│   └── application.properties               ← + protocol=STREAMABLE, stateless=true
└── src/main/java/com/mamaput/mamaput/
    └── mcp/
        ├── McpResults.java                  ← + toJsonText for resource contents
        └── MenuMcpTools.java                ← + todaysMenu resource, plan_lunch prompt
```

Only the new and changed files are shown. Pin **58**, inventory **60**, no migration — V019 remains last, for the reasons derived in Step 2.

## Common pitfalls
<!-- bite: df2caf92-2c00-40f7-990b-2e7d907fb70f -->

1. **Stateful sessions “just in case”.** They pin clients to one app copy and buy a push channel Mama Put does not use. Stateless until a real need is named.
2. **Confusing who chooses.** Tools are the model's choice; resources and prompts are the person's. A resource the model must discover mid-conversation is a tool wearing the wrong clothes.
3. **Uncapped resources.** Attaching “the menu” must mean one capped page, as every listing in this subject means.
4. **Testing only the code, never the descriptions.** Ask a real model real questions and watch which tools it picks; fix words, not handlers.
5. **Forgetting the loop can be fast.** The general rate-limit bucket counts `/mcp` POSTs today; the per-person bound arrives with identity in Production 3.
6. **Treating prompt text as trusted instructions to the server.** A prompt is words for the model. The server enforces its rules in services whatever the words say.

## Check your understanding
<!-- bite: 08064902-da2b-426d-a11d-018f7dfbf20c -->

Try each one before you open the answer.

1. <!-- q: open id="4df723c9" -->
   What's the difference between a tool and a resource, and who decides to use each?

   <details><summary>Answer</summary>

   A tool is a function the model decides to call during a conversation. A resource is information, named by a URI, that the person or the application chooses to attach as context — here, `mamaput://menu/today`.

   </details>


2. <!-- q: open id="db620cc5" -->
   What does “stateless” mean for the MCP endpoint, and why choose it?

   <details><summary>Answer</summary>

   Every POST gets a fresh exchange, used once and discarded; nothing is remembered between requests. Any app copy can answer any request with nothing shared — the same deployment property as the REST API with Bearer tokens — instead of sessions pinning clients to one copy.

   </details>

3. <!-- q: mcq id="b1077131" -->
   Why is no separate MCP rate limiter mounted at `/mcp` in the Spring shape?

   - [x] The general per-address bucket already counts every POST to `/mcp`; the per-person bucket needs an actor, which arrives later
   - [ ] MCP requests are too small to limit
   - [ ] The starter disables rate limiting
   - [ ] Hosts require unbounded tool calls

   <details><summary>Answer</summary>

   `RateLimitFilter` spends a token for each POST whatever the path. What it cannot do yet is key the bucket on a person, because no identity is established at this door — that is MCP in Production 3's work.

   </details>

4. <!-- q: mcq id="35a02e09" -->
   What does quoting `Accept: application/json, text/event-stream` tell the server?

   - [x] The client can read a plain JSON answer or a streamed one
   - [ ] The client accepts only streaming
   - [ ] The client wants a session kept open
   - [ ] The client is a browser

   <details><summary>Answer</summary>

   Both types are named so the server may answer either way — one JSON response or an event stream — per message.

   </details>

5. <!-- q: open id="b8a21f85" -->
   Tests pass, but a real assistant keeps calling `get_dish` with dish names instead of ids. What does that tell you, and what do you change?

   <details><summary>Answer</summary>

   The code works; the description does not. The model misread what `get_dish` wants. Rewrite its description (and the parameter's) to say it needs an id from `search_menu`, then ask the assistant again.

   </details>

6. <!-- q: open id="4cd89bd7" -->
   Why were stateful sessions rejected even though they would allow server-initiated messages?

   <details><summary>Answer</summary>

   A session pins a client to the app copy holding it, which the scaled-out deployment cannot honour, and Mama Put pushes nothing through MCP — the kitchen feed has its own doors. The cost bought nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: 29004e92-1371-47f1-8dc4-90ee2fb75bc9 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="440f7417" answer="3" -->
   One assistant makes three POSTs — `initialize`, `tools/list`, `tools/call` — against a stateless endpoint. How many exchanges are built in all, and how many sessions survive?

   <details><summary>Answer</summary>

   **3** exchanges are built and discarded, one per POST, and **0** sessions survive. Any app copy could have answered any of the three.

   </details>

2. <!-- q: exact id="f4eac19f" answer="50" -->
   The menu resource asks for one page. A page of 80 dishes exists. At most how many summaries ride in the resource contents?

   <details><summary>Answer</summary>

   **50** — the resource's page size. “The whole menu” means one capped page, as every listing here means.

   </details>

3. <!-- q: exact id="b830e396" answer="3000" -->
   A person picks `plan_lunch` with budgetNaira `"3000"`. What whole-naira budget does the built message name?

   <details><summary>Answer</summary>

   **3000** naira, formatted “₦3,000” in the message. A decimal or signed entry never reaches the parse.

   </details>

4. <!-- q: mcq id="b4bdad5a" -->
   The same assistant later asks a question with no tools involved — pure chat. On a stateless endpoint, what does the server push to it?

   - [x] Nothing; there is no session and no server-initiated stream to push on
   - [ ] A notification on the open GET stream
   - [ ] A queued message held for its next POST
   - [ ] Whatever the kitchen feed published

   <details><summary>Answer</summary>

   Stateless means no channel exists between POSTs. Server-initiated messages need the stateful mode that was rejected, and the kitchen feed keeps its own SSE and WebSocket doors.

   </details>

## Practice
<!-- bite: 37d061a6-8e14-4598-bed7-1d8496dfc349 -->

1. Add the resource, the prompt and the two transport properties; run the curl walks from Step 3.
2. Connect the MCP Inspector and a real assistant. Ask five different menu questions; write down which tools were called. Improve one description based on what was seen.
3. Write the Step 4 tests, including the MockMvc `tools/list` walk.

**Done when** the Inspector lists two tools, one resource and one prompt; an assistant answers “what's the cheapest rice dish at Mama Put?” from real data; `plan_lunch` with budget `3000` builds the ₦3,000 message; and the pin still reads 58 with the inventory at 60.

## Tradeoffs and limits
<!-- bite: b5419908-8cd4-44ce-be39-f41d1562fe33 -->

- **Configuration over assembly.** Two properties replace a hand-built transport and manual 405s, at the cost of trusting the starter's stateless answers for GET and DELETE — verified on the pinned line in the live checks, named rather than assumed.
- **No push channel.** Statelessness is a deliberate amputation: anything Mama Put needs to say unprompted travels on the SSE and WebSocket doors built earlier, plus whatever a later lesson justifies.
- **Descriptions remain the soft spot.** The MockMvc test proves the endpoint lists tools; only a real model grades whether the words choose well. That manual check is part of the practice, not an optional extra.

## Before moving on
<!-- bite: 52a4345c-2e6f-471b-9971-95ee1d870d6e -->

Mama Put is now readable by any AI assistant that speaks MCP. Bayo can ask “what's cheap today?” and get a true answer from the menu, through the same services as every other door.

But Bayo does not just want to read. He wants “order me two plates of jollof”. That means the assistant must act as Bayo: logged in as him, with only his permissions. And it means an AI is about to spend someone's money. What if it misunderstood? What if a dish description it read contained hidden instructions? What if it calls a placing tool fifty times in a loop? Each of those has a real answer, in order.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/060-mcp-in-production-1|MCP in Production 1]]. Logging in as the person: OAuth for MCP, checking the token, and scopes on top of the same permissions.

## Related
<!-- bite: ddba813f-95ee-4cd4-bf2f-79ed99e4d036 -->

- [[backend/frameworks/spring-boot/06-other-ways-to-talk/058-mcp-server-1|Previous: Building an MCP Server 1]]
- [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1]] — input schemas are validation at the door, again

## About this lesson
<!-- bite: f5a726c9-bede-4b72-8dea-25e2e9c3f091 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]. Written from that lesson in Spring idiom (the resource and prompt as further annotated methods on the same bean rather than registrations on a hand-built server object, with the budget parsed at the door as text; the transport configured by the starter's `protocol=STREAMABLE` and `stateless=true` properties, argued aloud against stateful sessions and against the sibling's hand-assembled per-POST transport with manual 405s; the general rate-limit bucket already counting `/mcp` where the sibling mounted a dedicated limiter, the per-person bucket deferred to identity), against the post-MCP-Server-1 state (pin stays 58, inventory stays 60, no migration), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring AI/MCP stubs with the local Java 21, and the exchange count (3 POSTs, 0 sessions), the resource cap (50) and the budget parse were modelled in the batch diagram script (`scripts/diagrams/spring_batch10.py`, asserted before drawing) — but no curl walk, Inspector session, assistant choice or MockMvc answer was observed, there being no Spring AI jars locally and no network installs; the stateless property spelling, GET/DELETE answers in stateless mode, resource/prompt annotation shapes and SSE-formatted answers head this batch's live-check list (LIVE 169). Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 59, part 2 of 2 on MCP servers, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers resources and prompts, a stateless Streamable HTTP endpoint by configuration, trying it with curl, the Inspector and a real assistant, and testing without a network round trip through a model.
