---
id: 0a5d0637-3789-4aa2-9525-91caeac834f8
---

# Building an MCP Server 2: Resources, Prompts and Streamable HTTP

**This lesson carries on from [[backend/frameworks/axum/06-other-ways-to-talk/060-mcp-server-1|Building an MCP Server 1: Tools an AI Can Use]].**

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

1. **Attribute macros on `impl` blocks**, `#[tool_router]`, `#[prompt_router]`, and on trait impls, `#[tool_handler]`: Macros that read your methods and write more code from them: a router, and the trait methods that use it.
2. **Macro arguments**, `#[tool(annotations(read_only_hint = true))]`, `#[tool_router(vis = "pub(super)")]`: Settings passed to a macro, read when compiling.
3. **`pub(super)`**: Visible to the parent module, and no further.
4. **`#[derive(JsonSchema)]`** and doc comments: schemars writes a JSON Schema from a type, with every `///` as a description.
5. **`#[serde(flatten)]`**: A struct's fields written as if they belonged to the outer struct: `DishDetail` is a `DishSummary`'s fields plus two more, in one flat object.
6. **Patterns in parameters**, `Parameters(input): Parameters<SearchMenu>`: Takes the value out of its wrapper as the function is called.
7. **`Result<Json<T>, String>` as a tool's return type**: rmcp turns `Ok` into a result with structured content, and `Err` into a result with `isError: true`.
8. **`impl Trait for ()`**: A trait implemented for the empty tuple, as a ready-made "nothing special" value, like rmcp's client handler.
9. **Iterator adapters on characters**: `chars().take(1).flat_map(char::to_uppercase).chain(...)` capitalises the first letter correctly even when uppercasing it makes more than one character.
10. **`ends_with(['.', '!', '?'])`**: `ends_with` takes a list of characters, and is true if the text ends with any of them.

## Your project so far
<!-- bite: 866fc444-9a55-47c8-bbf7-10b73cef1e16 -->

```text
mama-put/
├── Cargo.toml                    ← rmcp (server, macros, Streamable HTTP server), schemars;
│                                   [dev-dependencies] rmcp (client, Streamable HTTP client)
├── src/
│   ├── main.rs                   ← the MCP service, with the hosts it answers to
│   ├── lib.rs                    ← /mcp, outside the versions; AppState.mcp
│   └── mcp/                      ← NEW
│       ├── mod.rs                ← MamaPut: ServerHandler (info, instructions, the menu resource); service()
│       └── tools.rs              ← search_menu, get_dish, plan_lunch; DishSummary; tool_error
└── tests/
    └── mcp.rs                    ← NEW: 4 tests with rmcp's client, over HTTP
```

## Common mistakes
<!-- bite: 860fa7c4-5534-45d3-abb6-53fd28bd2bf6 -->

1. **One tool per REST route.** The model drowns in choices. A few tools, shaped around what people ask.
2. **Descriptions written for programmers**, or not written at all. The model decides from the description. Say what it's for and when to use it.
3. **Notes for yourself in doc comments.** They go into the schema the model reads. Use `//`.
4. **Big results.** Every field costs the model's attention. Send what answers the question.
5. **Raw errors.** The model reads them and may repeat them. Go through one function, with a hint.
6. **Numbers that disagree with the list**, like a total that counts what the list leaves out. The model will report it.
7. **`ErrorData` for a tool that ran and failed.** The model can't read a protocol error as advice. Use `Err(String)`.
8. **Leaving the allowed hosts at their defaults in production**, or turning the check off. Add your real host names.
9. **Saying nothing about what the server can't do.** The model will promise it anyway. Put it in the instructions.

## Check your understanding
<!-- bite: d1c119c5-865d-482b-8c1b-691558f5abbf -->

1. Why shouldn't an MCP server have one tool per REST route?
2. Where does the model's description of `search_menu` come from, in our code?
3. A tool fails because there's no such dish. What does the model receive, and why is a hint worth adding?
4. Why does `tool_error` capitalise the first letter and add a full stop?
5. What happens when the model sends `"dishId": "jollof"`?
6. What's the difference between a tool, a resource and a prompt, and who usually picks each?
7. What does `with_allowed_hosts` protect against, and why does `main` add the host from `PUBLIC_URL`?
8. Why did `search_menu` stop returning a `total`?

<details>
<summary>Answers, after your attempt</summary>

1. Because the reader is a language model choosing tools from names and descriptions in every conversation. Many route-shaped tools confuse it; a few tools shaped around what people want to do are easier to choose correctly.
2. From the method's doc comment. The tool's name is the method's name, and the input schema's descriptions are the doc comments on `SearchMenu`'s fields.
3. A normal result with `isError: true` and the text "There's no dish 999. Use search_menu to find dish ids." The model reads errors and tries again, and the hint tells it the right next step.
4. Our errors' details are written to be joined into longer text. Here the model reads them as a whole message, so they should be a proper sentence; without the full stop, the hint ran straight on: "there's no dish 999 Use search_menu".
5. rmcp can't read the arguments into `GetDish`, so our code never runs. The model gets `isError: true` with serde's explanation: "invalid type: string "jollof", expected i64".
6. A tool is a function the model calls; a resource is information the person or app attaches, by URI; a prompt is a ready-made request the person picks. Model, app or person, and person.
7. DNS rebinding: a web page making the browser treat another name as `127.0.0.1` and talking to a local server. Requests whose `Host` isn't ours are refused. The default allows only local names, which would refuse our real domain, so `main` adds it.
8. Because it counted dishes the list left out (finished for today), and showed `"dishes": []` with `"total": 1`. A model would report a dish that isn't there. `more` only says whether there are more matches than listed.

</details>

## Practice
<!-- bite: bf847577-f31e-4240-9c4f-29c3479da992 -->

1. Add a `specials` tool: today's specials, with a description saying when to use it rather than `search_menu`. Is it worth a separate tool? Write down why or why not.
2. Add `maxPriceNaira` to `search_menu`, with a description and a check that it's positive.
3. Make `plan_lunch` refuse a budget under ₦500 with a helpful message.
4. Ask an AI app three questions about the menu, and read which tools it called and with what arguments. Rewrite one description that it misunderstood, and ask again.
5. Write a test that a request with `Host: evil.example` gets 403.

**Done when** `tools/list` shows two tools with descriptions written for a model; `search_menu` finds dishes by a word and leaves out finished ones; a missing dish tells the model what to do next; the menu resource and `plan_lunch` prompt work; a foreign `Host` gets 403; and `cargo test` runs 83 tests and passes.

## Before moving on
<!-- bite: 9ad567c4-60d3-431b-b9b3-e90e14c76954 -->

Mama Put now has a fourth door, for AI assistants: a few clear tools, results shaped for a model, errors that teach it what to do next, all on the same `MenuService` as the other three.

But everything here is public and read-only. Bayo wants to say "order me the jollof" and have it done, as him, with his money. That needs the assistant to act as Bayo, with his permission and only what he's allowed, and it needs care that a model reading text from anywhere can't be talked into spending his money. That's MCP in production, the next lesson.

## Related
<!-- bite: 13b20785-27de-44bf-a93c-738bba1a39e7 -->

- [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-in-production-1|Next: MCP in Production 1: Logging In]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/056-mcp-server-1|The same lesson in net/http]] — the official Go SDK, and its schema checks
- [[backend/frameworks/axum/06-other-ways-to-talk/056-graphql-1|GraphQL]] — the same lesson about doc comments being public
- [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors]] — the one place errors become words for a reader

## About this lesson
<!-- bite: 8ea00b2f-c363-41d2-a4d5-06f65b6bada9 -->

**Level:** Advanced. Lesson 23 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.88 or later (built and checked with 1.96), rmcp 3.11 and schemars 1.2. Covers what MCP is for and why tools aren't REST routes, a `ServerHandler` with instructions, tools written with `#[tool_router]` and `#[tool]` whose names, doc comments and `JsonSchema` types are what the model reads, annotations, results shaped for a model, errors as `isError` results with hints and whole sentences, what happens to arguments of the wrong type, a resource and a prompt, Streamable HTTP without sessions inside the Axum app with a body limit and allowed hosts against DNS rebinding, trying it with curl and an AI app, and testing with rmcp's own client over HTTP.

Split from the old lesson *Building an MCP Server* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/axum/06-other-ways-to-talk/060-mcp-server-1|Building an MCP Server 1: Tools an AI Can Use]].
