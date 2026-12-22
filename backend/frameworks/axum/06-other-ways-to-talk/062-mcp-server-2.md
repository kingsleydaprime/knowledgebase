---
id: 0a5d0637-3789-4aa2-9525-91caeac834f8
---

# Building an MCP Server 2: Resources, Prompts and Streamable HTTP

**A resource is something to read, not to call: a piece of information the host or the person can choose to read, named by a URI.**

## Before you start
<!-- bite: 4b169672-c037-4050-a772-feb6cf28d764 -->

You should have finished [[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-server-1|Building an MCP Server 1]]: `search_menu` and `get_dish` exist, shaped for a model, with errors that hint at the next try.

After this lesson you will be able to:

1. Offer today's menu as a resource named by a URI, and a ready-made prompt with a blank to fill in.
2. Serve MCP over Streamable HTTP inside the Axum app, stateless, with a body limit and allowed hosts.
3. Try it with curl and with an AI app, and test it with rmcp's own client over HTTP.

## What a resource is
<!-- bite: 7e85e81c-87cb-4ee8-a27e-85fbe4ced48c -->

The tools search the menu and speak to the model in sentences it can use. But sometimes Bayo just wants today's menu attached as context, or a ready-made "plan my lunch" question picked from a list. What are a resource and a prompt, and how does this server travel over HTTP inside Axum? A prompt is its partner: a ready-made request the person picks from a list, with blanks. Tools are for the model to call; resources and prompts are usually picked by the app or the person.

This is part 2 of 2 on building an MCP server. Here: the menu resource, the `plan_lunch` prompt, Streamable HTTP without sessions, trying it, and the tests.

## Where we stopped
<!-- bite: a0b1896d-f6ab-4baf-a8f5-a4a4d78a1e1d -->

[[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-server-1|Building an MCP Server 1]] made the read-only tools and said what the server is for in its instructions. Nothing serves it over HTTP yet, so no assistant can reach it, and the tree below is only this part's files.

## Terms used in this part
<!-- bite: bb05bc87-b1b6-4945-ba7c-02610e5541c3 -->

1. **Resource**: This is a piece of information the host or the person can choose to read, named by a URI, like `mamaput://menu/today`. Tools are for the *model* to call; resources are usually picked by the *app* or the person, to add as context.
2. **Prompt**: This is a ready-made request the person can pick from a list, like "Plan my lunch on a budget".

## Step 5: a resource and a prompt
<!-- bite: 9151b65b-7fa3-42a4-8f8b-1c6b39a42c76 -->

**A resource** is something to read, not to call. Hosts show resources to the person, who can attach one to the conversation: "use Mama Put's menu as context". Ours is today's menu as a short Markdown list. Back in `mod.rs`, two more `ServerHandler` methods:

```rust
    async fn list_resources(
        &self,
        _request: Option<PaginatedRequestParams>,
        _context: RequestContext<RoleServer>,
    ) -> Result<ListResourcesResult, ErrorData> {
        let today = Resource::new(MENU_TODAY, "menu-today")
            .with_title("Today's menu")
            .with_description("Every dish Mama Put has today, with prices.")
            .with_mime_type("text/markdown");
        Ok(ListResourcesResult::with_all_items(vec![today]))
    }

    async fn read_resource(
        &self,
        request: ReadResourceRequestParams,
        _context: RequestContext<RoleServer>,
    ) -> Result<ReadResourceResponse, ErrorData> {
        if request.uri != MENU_TODAY {
            return Err(ErrorData::resource_not_found(format!("there's no resource {}", request.uri), None));
        }
        let filter = DishFilter {
            available: Some(true),
            special: None,
            min_price: None,
            max_price: None,
            name_contains: None,
            sort: Vec::new(),
            limit: 100,
            offset: 0,
        };
        let (dishes, _) = self.menu.list(&filter).await.map_err(|e| ErrorData::internal_error(tools::tool_error(e, ""), None))?;
        let mut text = String::from("# Mama Put: today's menu\n\n");
        for dish in dishes.iter().filter(|d| d.portions_left > 0) {
            text.push_str(&format!("- {} (dish {}): ₦{}\n", dish.name, dish.id, dish.price.naira_text()));
        }
        Ok(ReadResourceResult::new(vec![ResourceContents::text(text, MENU_TODAY).with_mime_type("text/markdown")]).into())
    }
}
```

`list_resources` says what exists; `read_resource` reads one by its URI. `mamaput://` is our own URI scheme, a name rather than an address. An unknown URI is an `ErrorData`, because asking for it was a mistake in the request.

**A prompt** is a ready-made request the person can choose, often from a menu in the host, with blanks to fill in:

```rust
#[prompt_router(vis = "pub(super)")]
impl MamaPut {
    /// Plan a lunch from today's menu within a budget.
    #[prompt(name = "plan_lunch")]
    async fn plan_lunch(&self, Parameters(input): Parameters<PlanLunch>) -> Vec<PromptMessage> {
        let text = format!(
            "I have ₦{} for lunch from Mama Put. Use search_menu to see what's available today, \
             and suggest a meal that fits the budget. Show each dish's price and the total.",
            input.budget_naira
        );
        vec![PromptMessage::new_text(Role::User, text)]
    }
}
```

The person picks "plan_lunch", types 3000, and the host puts "I have ₦3000 for lunch from Mama Put. Use search_menu..." into the conversation as if they'd typed it. The prompt tells the model which tool to use, so the answer is built from the real menu.

## Step 6: serving it over Streamable HTTP
<!-- bite: e5509bdf-27b1-4644-9c01-260b30d6bbcf -->

The end of `mod.rs`:

```rust
pub type McpService = StreamableHttpService<MamaPut, LocalSessionManager>;

/// The MCP server as a Tower service, for `nest_service("/mcp", ...)`.
/// `allowed_hosts`: the names this server answers to. Anything else is refused, which stops a web page
/// from using DNS tricks to reach a server on someone's own computer.
pub fn service(menu: MenuService, allowed_hosts: Vec<String>) -> McpService {
    let server = MamaPut::new(menu);
    let config = StreamableHttpServerConfig::default()
        .with_legacy_session_mode(false) // every request stands alone: any copy of the app can answer it
        .with_json_response(true) // a plain JSON answer when the tool has nothing to stream
        .with_max_request_body_bytes(64 * 1024)
        .with_allowed_hosts(allowed_hosts);
    StreamableHttpService::new(move || Ok(server.clone()), Arc::new(LocalSessionManager::default()), config)
}
```

1. **`StreamableHttpService` is a Tower service**, so Axum mounts it like any other: `nest_service("/mcp", state.mcp.clone())` in `src/lib.rs`, outside `/v1` and `/v2` like GraphQL, with our request IDs, logging, security headers and timeout around it.
2. **No sessions** (`with_legacy_session_mode(false)`): every request stands alone, so any copy of the app can answer any request, and nothing has to remember a conversation between requests. The newest MCP version has removed sessions altogether.
3. **`with_json_response(true)`**: when a tool just returns an answer, it comes back as plain JSON, not as a stream of events. Easier to read, and to test with `curl`.
4. **64 KB at most per request.** No tool call needs more. rmcp checks this itself, since it reads the body without Axum's extractors.
5. **`with_allowed_hosts`**: the server refuses a request whose `Host` header isn't one of ours. This protects a server running on someone's own computer from a trick called **DNS rebinding**, where a web page makes the browser think `evil.example` is `127.0.0.1`, and then talks to the local server as if it were the page's own. rmcp allows only `localhost` names by default, which would also refuse our real domain, so `main` adds the host from `PUBLIC_URL`:

```rust
    // The names the MCP server answers to: this machine, and wherever the public finds us.
    let public_url: reqwest::Url = env("PUBLIC_URL")?.parse()?;
    let mut mcp_hosts = vec!["localhost".to_string(), "127.0.0.1".to_string()];
    mcp_hosts.extend(public_url.host_str().map(str::to_owned));
    let mcp = mcp::service(menu.clone(), mcp_hosts);
```

and `AppState` gains `mcp: mcp::McpService`. With the wrong host:

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/mcp -H 'Host: evil.example' \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":4,"method":"tools/list"}'
```

```text
403
```

## Seeing a stateless endpoint
<!-- bite: 8c1817aa-b04a-4259-81f6-34d407808126 -->

With legacy session mode off, every request stands alone, so any copy of the app can answer it, and a foreign `Host` is refused before rmcp sees the request.

![Every POST to /mcp standing alone with no session kept so any copy of the app can answer it, a 64 KB body limit, and a request with Host evil.example refused with 403 against DNS rebinding](../../../images/ax-mcp-stateless.svg)

## Step 7: trying it
<!-- bite: 6e47607c-3df7-4170-83d3-431eaa7386ee -->

**With curl**, to see the protocol itself. Each request is one JSON-RPC message; the `Accept` header says we can take plain JSON or a stream:

```bash
curl -s localhost:8080/mcp -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-06-18' \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_menu","arguments":{"search":"beans"}}}'
```

```json
{"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"{\"dishes\":[{\"id\":2,\"name\":\"Beans and plantain\",\"price\":\"₦1,200.00\",\"priceKobo\":120000,\"available\":true,\"special\":false}],\"more\":false}"}],"structuredContent":{"dishes":[{"id":2,"name":"Beans and plantain","price":"₦1,200.00","priceKobo":120000,"available":true,"special":false}],"more":false},"isError":false}}
```

The same answer twice: as text in `content`, and as typed JSON in `structuredContent`.

**With an AI app**: add an MCP server with the URL `http://localhost:8080/mcp` in its settings (each app has its own place for this), and ask "what rice dishes does Mama Put have today?". Watch it call `search_menu` with `{"search": "rice"}`, and answer from the result. Then ask about a dish that doesn't exist, and watch it read the error and call `search_menu` next, as the hint said.

## Step 8: testing
<!-- bite: 81c30c6b-56ac-4cb9-aff7-bef29bab5147 -->

`tests/mcp.rs` tests the server exactly as an assistant uses it: rmcp's own **client**, over HTTP, to the whole app on a free port.

```rust
/// Runs the whole app on a free port, and connects an MCP client to its `/mcp`.
async fn assistant(app: &TestApp) -> RunningService<RoleClient, ()> {
    let listener = tokio::net::TcpListener::bind("127.0.0.1:0").await.unwrap();
    let url = format!("http://{}/mcp", listener.local_addr().unwrap());
    let router = app.router.clone();
    tokio::spawn(async move { axum::serve(listener, router).await.unwrap() });
    ().serve(StreamableHttpClientTransport::from_uri(url)).await.unwrap()
}

/// Calls a tool. Returns its structured answer, or the error text the model would read.
async fn call(client: &RunningService<RoleClient, ()>, tool: &str, arguments: Value) -> Result<Value, String> {
    let arguments = arguments.as_object().unwrap().clone();
    let result = client.call_tool(CallToolRequestParams::new(tool.to_owned()).with_arguments(arguments)).await.unwrap();
    if result.is_error == Some(true) {
        let ContentBlock::Text(text) = &result.content[0] else { panic!("an error is text") };
        return Err(text.text.clone());
    }
    Ok(result.structured_content.unwrap())
}
```

`().serve(transport)` starts a client. `()` is the "do nothing special" client handler: rmcp implements its `ClientHandler` trait for the empty tuple, so a test needs no client code of its own. `call` returns the structured answer, or the exact error text the model would read. Four tests:

1. `an_assistant_finds_the_tools_and_their_descriptions`: exactly two tools; `search_menu`'s description and annotation, and its `search` field's description in the schema.
2. `searching_and_reading_a_dish`: "rice" finds jollof but not the fried rice that's finished, unless `includeFinished`; `get_dish` gives the plates left.
3. `errors_tell_the_model_what_to_do_next`, below.
4. `a_resource_and_a_prompt`: today's menu as Markdown, and `plan_lunch` with a budget.

```rust
#[sqlx::test]
async fn errors_tell_the_model_what_to_do_next(pool: PgPool) {
    let app = TestApp::new(pool).await;
    let client = assistant(&app).await;

    let missing = call(&client, "get_dish", json!({"dishId": 999})).await.unwrap_err();
    assert_eq!(missing, "There's no dish 999. Use search_menu to find dish ids.");
    let long = call(&client, "search_menu", json!({"search": "x".repeat(51)})).await.unwrap_err();
    assert!(long.starts_with("The search is too long"), "{long}");

    // A wrong type never reaches our code: the arguments can't be read into `GetDish`, and the model
    // is told why, in serde's words.
    let wrong = call(&client, "get_dish", json!({"dishId": "jollof"})).await.unwrap_err();
    assert!(wrong.contains("invalid type: string \"jollof\", expected i64"), "{wrong}");
    client.cancel().await.unwrap();
}
```

The error test pins the *words*, because for this reader the words are the interface.

```bash
cargo test
```

83 tests, all passing.

## The Rust in this lesson
<!-- bite: c2bf2e69-6f66-4bb8-8219-4a750ad000fb -->

1. **Attribute macros on `impl` blocks**, `#[prompt_router]`, and on trait impls, `#[tool_handler]`: Macros that read your methods and write more code from them: a router, and the trait methods that use it.
2. **`pub(super)`**: Visible to the parent module, and no further.
3. **`impl Trait for ()`**: A trait implemented for the empty tuple, as a ready-made "nothing special" value, like rmcp's client handler.

(Macro arguments, `JsonSchema` from doc comments, `flatten`, parameter patterns and the capitalising iterators are [[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-server-1|Building an MCP Server 1]]' list.)

## Your project so far
<!-- bite: 866fc444-9a55-47c8-bbf7-10b73cef1e16 -->

```text
mama-put/
├── Cargo.toml                    ← [dev-dependencies] rmcp (client, Streamable HTTP client)
├── src/
│   ├── main.rs                   ← the MCP service, with the hosts it answers to
│   ├── lib.rs                    ← /mcp, outside the versions; AppState.mcp
│   └── mcp/
│       ├── mod.rs                ← the menu resource; service(): stateless, JSON responses, 64 KB, allowed hosts
│       └── tools.rs              ← plan_lunch prompt
└── tests/
    └── mcp.rs                    ← NEW: 4 tests with rmcp's client, over HTTP
```

## Common mistakes
<!-- bite: 860fa7c4-5534-45d3-abb6-53fd28bd2bf6 -->

1. **Leaving the allowed hosts at their defaults in production**, or turning the check off. Add your real host names.

(One tool per route, programmer descriptions, big results and raw errors are [[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-server-1|Building an MCP Server 1]]' mistakes.)

## Check your understanding
<!-- bite: d1c119c5-865d-482b-8c1b-691558f5abbf -->

Try each one before you open the answer. (One tool per route, descriptions, tool errors and the removed `total` are [[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-server-1|Building an MCP Server 1]]' quiz now.)

1. <!-- q: open id="53e3dc3f" -->
   What's the difference between a tool, a resource and a prompt, and who usually picks each?

   <details><summary>Answer</summary>

   A tool is a function the model calls; a resource is information the person or app attaches, by URI; a prompt is a ready-made request the person picks. Model, app or person, and person.

   </details>

2. <!-- q: mcq id="3f5ad272" -->
   What does `with_allowed_hosts` protect against, and why does `main` add the host from `PUBLIC_URL`?

   - [x] DNS rebinding, where a web page reaches a server on your own computer under a foreign name; the host matters because rmcp's default allows only local names, which would refuse our real domain
   - [ ] Cross-site scripting in the host app, because the MCP page runs our scripts
   - [ ] A slow authorization server, because foreign hosts are rate-limited

   <details><summary>Answer</summary>

   DNS rebinding: a web page making the browser treat another name as `127.0.0.1` and talking to a local server. Requests whose `Host` isn't ours are refused. The default allows only local names, which would refuse our real domain, so `main` adds it.

   </details>

3. <!-- q: mcq id="aadd242b" -->
   A client asks `read_resource` for a URI Mama Put does not offer. What comes back, and why is it not a tool-style error?

   - [x] An `ErrorData` resource-not-found protocol error, because asking for a resource that does not exist is a mistake in the request itself
   - [ ] An `isError: true` result with a hint to use `search_menu`
   - [ ] Today's menu anyway, as the nearest resource

   <details><summary>Answer</summary>

   `ErrorData::resource_not_found`. A tool that ran and failed answers `Err(String)` for the model to read as advice; asking for an unknown resource is a protocol mistake, so it comes back as a protocol error.

   </details>

4. <!-- q: open id="da72d4fb" -->
   The server runs with legacy session mode off. What does a client get instead of a session, and why can any copy of the app answer any request?

   <details><summary>Answer</summary>

   Every request stands alone: no session is kept between requests, so nothing has to remember a conversation. Any copy can build a fresh server for the one request, answer it, and throw it away.

   </details>

5. <!-- q: exact id="8e39c0d3" answer="65536" -->
   The MCP service is built with `.with_max_request_body_bytes(64 * 1024)`. What is the largest request body, in bytes, that it accepts?

   <details><summary>Answer</summary>

   65,536 bytes: 64 × 1,024. No tool call needs more, and rmcp checks this itself since it reads the body without Axum's extractors.

   </details>

## Practice
<!-- bite: bf847577-f31e-4240-9c4f-29c3479da992 -->

1. Make `plan_lunch` refuse a budget under ₦500 with a helpful message.
2. Ask an AI app three questions about the menu, and read which tools it called and with what arguments. Rewrite one description that it misunderstood, and ask again.
3. Write a test that a request with `Host: evil.example` gets 403.

**Done when** the menu resource and the `plan_lunch` prompt work through a real client; a foreign `Host` gets 403; the error words a model reads are pinned by the tests; and `cargo test` runs 83 tests and passes.

## Before moving on
<!-- bite: 9ad567c4-60d3-431b-b9b3-e90e14c76954 -->

Mama Put now has a fourth door, for AI assistants: a few clear tools, results shaped for a model, errors that teach it what to do next, all on the same `MenuService` as the other three.

But everything here is public and read-only. Bayo wants to say "order me the jollof" and have it done, as him, with his money. That needs the assistant to act as Bayo, with his permission and only what he's allowed, and it needs care that a model reading text from anywhere can't be talked into spending his money. That's MCP in production, the next topic.

**Next:** [[backend/frameworks/axum/06-other-ways-to-talk/063-mcp-in-production-1|MCP in Production 1: Logging In]]. The assistant logs in as Bayo with OAuth, and we check its token to the last claim.

## Related
<!-- bite: 13b20785-27de-44bf-a93c-738bba1a39e7 -->

- [[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-server-1|Previous: Building an MCP Server 1]]
- [[backend/frameworks/axum/06-other-ways-to-talk/063-mcp-in-production-1|Next: MCP in Production 1: Logging In]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-server-1|The same lesson in net/http]] — the official Go SDK, and its schema checks
- [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL]] — the same lesson about doc comments being public
- [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors]] — the one place errors become words for a reader

## About this lesson
<!-- bite: 8ea00b2f-c363-41d2-a4d5-06f65b6bada9 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What a resource is" bite, picture, tagged quiz split from part 1, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 62, part 2 of 2 on building an MCP server, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.88 or later (built and checked with 1.96), rmcp 3.11 and schemars 1.2. Covers a resource and a prompt, Streamable HTTP without sessions inside the Axum app with a body limit and allowed hosts against DNS rebinding, trying it with curl and an AI app, and testing with rmcp's own client over HTTP.
- **Written:** split from the old lesson *Building an MCP Server* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12.
