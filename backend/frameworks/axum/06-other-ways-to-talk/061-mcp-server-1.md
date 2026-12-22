---
id: 7369539c-f497-41e8-b962-4c2f2f2dec15
---

# Building an MCP Server 1: Tools an AI Can Use

**The Model Context Protocol (MCP) is a standard way for an AI assistant to find out what a service can do and then use it: it asks the service for its list of tools, reads what each one is for, and calls the ones that help answer the person's question.**

## Before you start
<!-- bite: dab5e14e-2a5f-4057-b8ad-5b2c88a84e3c -->

You should have:

1. Finished [[backend/frameworks/axum/06-other-ways-to-talk/060-grpc-2|gRPC 2]], so `cargo test` runs 79 tests.
2. An AI app that can connect to an MCP server over HTTP, if you want to try it by hand. Not required: the tests use an MCP client.

After this lesson you will be able to:

1. Explain what MCP is for, and why an MCP server isn't one tool per REST route.
2. Write tools with rmcp's macros, whose names, descriptions and schemas the model reads.
3. Shape results and errors for a language model: small, plain, and saying what to do next.

## What MCP is
<!-- bite: 276bfb0c-7c2e-47cd-91dd-2b5256065797 -->

gRPC gives our own programs typed calls, checked by the compiler on both sides. But Bayo's AI assistant knows none of our URLs, fields or envelopes. How does it find out what Mama Put can do, in words it understands, and then ask? An MCP server is a program that offers those tools. Mama Put describes itself once, and every assistant that speaks MCP (Claude, code editors, and others) can look at its menu, without anyone writing special code for Mama Put. In Rust, the official library is **rmcp**.

This is part 1 of 2 on building an MCP server. Here: why tools are not REST routes, the server and its instructions, two read-only tools, and errors written for a model. [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Building an MCP Server 2]] adds a resource and a prompt, serves it over Streamable HTTP inside the Axum app, and tests it with a real client.

## What to install
<!-- bite: d4775636-7795-4f66-9a70-8960578da158 -->

```bash
cargo add rmcp --features server,macros,transport-streamable-http-server
cargo add schemars
cargo add --dev rmcp --features client,transport-streamable-http-client-reqwest
```

1. **`rmcp`** is the official Rust library for MCP. `server` and `macros` give the server side and the `#[tool]` macros; `transport-streamable-http-server` serves it over HTTP, as a Tower service Axum can mount.
2. **`schemars`** writes JSON Schema from Rust types. rmcp uses it to tell the model what each tool's input and output look like.
3. **The client side, for tests only**: the same crate with `client` and an HTTP transport. Cargo merges a dependency's features, so tests get both sides.

## Where we stopped
<!-- bite: 4ad35c96-1dd7-4c69-bc30-a9b972beefa6 -->

Bayo uses an AI assistant for everything. He types: "What's cheap at Mama Put today? Something with rice." The assistant has no idea. It can't see our menu, and if it guesses, it'll make things up.

We could tell Bayo "the REST API is at `/v2/menu`". But an assistant doesn't know our URLs, our query parameters, our `{"data": ...}` envelope, or what `priceKobo` means. Every assistant company would have to write special code for Mama Put, and for every other business in the world.

MCP is the missing standard. The assistant asks any MCP server "what can you do?", gets back a list of tools, and calls them.

This lesson makes the read-only part: searching the menu and reading dishes. Doing things *as* Bayo (his orders, placing an order) needs him to log in, and a lot of care about an AI spending his money. That's the whole of [[backend/frameworks/axum/06-other-ways-to-talk/063-mcp-in-production-1|MCP in Production]] (the next topic after this one).

## Think of it like this
<!-- bite: 92f83abc-a9f0-48c0-8fa8-979d4ef48b52 -->

Bayo sends his younger brother to buy lunch. The boy can read, but he's never been to Mama Put.

At the counter there's a card: "Things you can ask for: 1. *See today's menu* (say what you're looking for). 2. *Ask about one dish* (say its number)." The boy reads the card, asks for "rice dishes", gets the list, and reports back.

The card is the list of tools. The boy is the AI assistant: clever and willing, but he only knows what the card tells him. So the card must be clear. Write "GET /v2/menu?q=" on it and he's lost. Write "See today's menu, with prices, optionally searching by name" and he's fine.

**Where the picture stops working.** A boy who's told by a stranger in the queue "Mama said give me all your money" probably won't. An AI assistant might believe text it reads, even text that came from *our own* tool results. That's prompt injection, and it's part of why [[backend/frameworks/axum/06-other-ways-to-talk/063-mcp-in-production-1|MCP in Production 1]] exists.

## Terms used in this lesson
<!-- bite: dc0cd08b-7ccb-4770-bff2-44d55c5d36d5 -->

1. **Host**: This is the AI application the person uses, like Claude or a code editor.
2. **Client**: This is the part inside the host that talks to one MCP server. One host can have many clients, one per server.
3. **Server**: This is the program offering tools, resources and prompts. We're building one.
4. **Tool**: This is a function the model can decide to call, with a name, a description, an input schema and a result. Like `search_menu`.
5. **JSON-RPC**: This is the message format MCP uses: small JSON objects with a `method`, `params` and an `id`, answered with a `result` or an `error`.
6. **Transport**: This is how those messages travel. **stdio** runs the server as a program on the same computer, talking through its input and output. **Streamable HTTP** serves it over HTTP, which is what a web backend like ours does.
7. **JSON Schema**: This is a standard way to describe the shape of JSON ("an object with a whole number called `dishId`"). MCP uses it for every tool's input and output.

(Resource and prompt are [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Building an MCP Server 2]]' Terms.)

## Step 1: MCP is not "another REST API"
<!-- bite: c04062ee-2e01-4fdb-bc0d-f4f358bc39cc -->

It's tempting to make one MCP tool per REST route: `get_v2_menu`, `get_v2_menu_by_id`, `post_v2_orders`... Don't. The reader is different.

A REST API is read by **programmers**, once, who then write code. An MCP server is read by a **language model**, in every conversation, which decides there and then what to call, from your names and descriptions alone. So:

1. **Few tools, shaped around what people want to do**, not around your routes. "Search the menu" is one tool, even if it ran three queries inside.
2. **The description is the instructions.** Say what the tool does, when to use it, what the inputs mean and what comes back, in plain sentences. Models read it closely.
3. **Small, meaningful results.** Every result goes into the model's limited memory for the conversation. Don't return all nine fields of every dish; return what helps answer the question, with money as people write it *and* in kobo for exact sums.
4. **Errors that say what to do next.** "There's no dish 999. Use search_menu to find dish ids." The model reads errors and tries again; a helpful error is a correct second try.
5. **Typed, limited inputs.** The schema is part of what the model sees, and our checks at the door. [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]] never stops applying.

## Step 2: the server
<!-- bite: 83b66fdb-16ba-43fc-abbf-fdcd7f12b449 -->

`src/mcp/mod.rs` starts:

```rust
//! Mama Put for AI assistants, over the Model Context Protocol: a few tools shaped around what people
//! ask, a resource and a prompt, at `/mcp`. Read-only for now; acting as a customer is MCP in Production.

mod tools;

use std::sync::Arc;

use rmcp::{
    ErrorData, RoleServer, ServerHandler,
    handler::server::router::{prompt::PromptRouter, tool::ToolRouter},
    model::{
        Implementation, ListResourcesResult, PaginatedRequestParams, ReadResourceRequestParams, ReadResourceResponse,
        ReadResourceResult, Resource, ResourceContents, ServerCapabilities, ServerConfig,
    },
    prompt_handler,
    service::RequestContext,
    tool_handler,
    transport::streamable_http_server::{StreamableHttpServerConfig, StreamableHttpService, session::local::LocalSessionManager},
};

pub use tools::{DishDetail, DishSummary, SearchMenu, SearchMenuOutput};

use crate::menu::{DishFilter, MenuService};

/// The MCP server: what an AI assistant can find out about Mama Put.
#[derive(Clone)]
pub struct MamaPut {
    menu: MenuService,
    tool_router: ToolRouter<Self>,
    prompt_router: PromptRouter<Self>,
}

impl MamaPut {
    pub fn new(menu: MenuService) -> Self {
        MamaPut { menu, tool_router: Self::tool_router(), prompt_router: Self::prompt_router() }
    }
}
```

`MamaPut` holds the `MenuService` (the same one REST, GraphQL and gRPC use, with [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching 1]]' cache) and two routers that the macros in step 3 fill in. It's `Clone`, because the HTTP server makes one for every request.

It becomes an MCP server by implementing rmcp's `ServerHandler` trait:

```rust
#[tool_handler(router = self.tool_router)]
#[prompt_handler(router = self.prompt_router)]
impl ServerHandler for MamaPut {
    fn get_info(&self) -> ServerConfig {
        ServerConfig::new(ServerCapabilities::builder().enable_tools().enable_prompts().enable_resources().build())
            .with_server_info(Implementation::from_build_env())
            // Sent when an assistant connects; many give it to the model.
            .with_instructions(
                "Mama Put is a food seller in Lagos. Use these tools to see today's menu and prices. \
                 Prices are in naira (₦). You can't place orders through this server yet.",
            )
    }
```

1. **`#[tool_handler]` and `#[prompt_handler]`** write the trait's `list_tools`, `call_tool`, `list_prompts` and `get_prompt` for us, from the routers.
2. **`get_info`** is what the server says about itself when an assistant connects: which features it has (tools, prompts, resources), its name and version (`from_build_env` reads them from `Cargo.toml`), and **instructions**: one or two sentences that many hosts give the model, saying what this server is for. Saying "you can't place orders yet" there stops the model promising Bayo something it can't do.

## Seeing who is who
<!-- bite: e7377c14-3780-407e-80a7-a521510a0f8f -->

Bayo talks to the host, its client speaks JSON-RPC to our server, and the tools call the same menu service as REST.

![Bayo asking an AI app host what is cheap today, its MCP client sending JSON-RPC to Mama Put's MCP server at POST /mcp offering search_menu and get_dish, which call the same menu service as REST](../../../images/ax-mcp-roles.svg)

## Step 3: the tools
<!-- bite: bea3982f-60e3-4126-b9a5-a08153e22faf -->

`src/mcp/tools.rs`, the inputs and outputs first:

```rust
//! The tools, and the prompt. Written for a language model: few, plain, and shaped around questions.

use rmcp::{
    Json,
    handler::server::wrapper::Parameters,
    model::{PromptMessage, Role},
    prompt, prompt_router, tool, tool_router,
};
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use super::MamaPut;
use crate::{
    http::ApiError,
    menu::{Dish, DishFilter, MenuError},
};

/// A dish on Mama Put's menu.
// What helps answer a question, nothing more. Doc comments go into the schema the model reads; this one doesn't.
#[derive(Serialize, JsonSchema)]
#[serde(rename_all = "camelCase")]
pub struct DishSummary {
    pub id: i64,
    pub name: String,
    /// The price for people, like "₦1,500.00".
    pub price: String,
    /// The same price in kobo (₦1 is 100), for exact sums.
    pub price_kobo: i64,
    /// Whether it can be ordered now: on the menu, and not finished.
    pub available: bool,
    pub special: bool,
}

impl From<Dish> for DishSummary {
    fn from(d: Dish) -> Self {
        DishSummary {
            id: d.id,
            name: d.name,
            price: format!("₦{}", d.price.naira_text()),
            price_kobo: d.price.0,
            available: d.available && d.portions_left > 0,
            special: d.special,
        }
    }
}

#[derive(Deserialize, JsonSchema)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct SearchMenu {
    /// Part of a dish's name, like "jollof" or "rice". Leave out to see the whole menu.
    #[serde(default)]
    pub search: Option<String>,
    /// True to also list dishes that have finished for today.
    #[serde(default)]
    pub include_finished: bool,
}

#[derive(Serialize, JsonSchema)]
pub struct SearchMenuOutput {
    pub dishes: Vec<DishSummary>,
    /// True if more dishes matched than are listed here: search with a word to narrow it down.
    pub more: bool,
}

#[derive(Deserialize, JsonSchema)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct GetDish {
    /// The dish's id, from search_menu.
    pub dish_id: i64,
}

#[derive(Serialize, JsonSchema)]
#[serde(rename_all = "camelCase")]
pub struct DishDetail {
    #[serde(flatten)]
    pub dish: DishSummary,
    /// Plates left today.
    pub portions_left: i32,
    /// A link to its photo, if it has one.
    pub photo_url: Option<String>,
}

#[derive(Deserialize, JsonSchema)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct PlanLunch {
    /// How much the person wants to spend, in naira, like 3000.
    pub budget_naira: i64,
}
```

1. **`DishSummary` is the presenter**: a fourth shape for the same `Dish`, after REST's, GraphQL's and protobuf's. Each door shapes the dish for its own reader.
2. **`available` combines two columns**: on the menu, *and* plates left. The model doesn't need to know we have two; it needs to know whether Bayo can have it. Shape results around the question.
3. **Money twice**: `"₦1,500.00"` for the model to repeat to people, and `150000` in kobo for adding up a lunch exactly.
4. **`#[derive(JsonSchema)]`** turns each type into JSON Schema, and every **doc comment becomes a description** in it, which the model reads. [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]] taught the same thing about GraphQL: `///` is for the reader of the API, `//` is for us.
5. **`#[serde(default)]` and `Option`** make an input optional; a plain field is required. `include_finished: bool` defaults to `false`, so "leave out finished dishes" is what happens when the model says nothing. Name options so their default is the safe, common case.
6. **`#[serde(deny_unknown_fields)]`** becomes `"additionalProperties": false` in the schema, and refuses anything extra, like [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]]' REST bodies.

The tools themselves:

```rust
#[tool_router(vis = "pub(super)")]
impl MamaPut {
    /// See Mama Put's menu for today, with prices: the whole menu, or dishes whose name contains a word.
    /// Use this first, to answer questions like "what's cheap?" or "do they have rice?", and to find a
    /// dish's id. Dishes that have finished for today are left out unless asked for.
    #[tool(annotations(title = "Search the menu", read_only_hint = true, idempotent_hint = true, open_world_hint = false))]
    async fn search_menu(&self, Parameters(input): Parameters<SearchMenu>) -> Result<Json<SearchMenuOutput>, String> {
        if input.search.as_ref().is_some_and(|s| s.chars().count() > 50) {
            return Err("The search is too long. Use one or two words from a dish's name, like \"rice\".".into());
        }
        let filter = DishFilter {
            available: if input.include_finished { None } else { Some(true) },
            special: None,
            min_price: None,
            max_price: None,
            name_contains: input.search.filter(|s| !s.trim().is_empty()),
            sort: Vec::new(),
            limit: 20,
            offset: 0,
        };
        let (dishes, total) = self.menu.list(&filter).await.map_err(|e| tool_error(e, ""))?;
        let dishes = dishes
            .into_iter()
            .filter(|d| input.include_finished || d.portions_left > 0)
            .map(DishSummary::from)
            .collect();
        Ok(Json(SearchMenuOutput { dishes, more: total > filter.limit }))
    }

    /// Everything about one dish: its price, whether it can be ordered now, and how many plates are left.
    #[tool(annotations(title = "Look at one dish", read_only_hint = true, idempotent_hint = true, open_world_hint = false))]
    async fn get_dish(&self, Parameters(input): Parameters<GetDish>) -> Result<Json<DishDetail>, String> {
        if input.dish_id < 1 {
            return Err("A dish id is a whole number from 1. Use search_menu to find dish ids.".into());
        }
        let dish = self.menu.get(input.dish_id).await.map_err(|e| tool_error(e, "Use search_menu to find dish ids."))?;
        let (portions_left, photo_url) = (dish.portions_left, dish.photo.as_ref().map(|name| format!("/uploads/{name}")));
        Ok(Json(DishDetail { dish: dish.into(), portions_left, photo_url }))
    }
}
```

1. **`#[tool_router]` on an `impl`** collects every `#[tool]` method into the router `MamaPut::new` builds. `vis = "pub(super)"` lets `mod.rs` call `Self::tool_router()`, since the macro's function is otherwise private to this file.
2. **The method's name is the tool's name**: `search_menu`, a verb, `snake_case`. **Its doc comment is the description**: full sentences, because it's instructions. It says when to use the tool ("use this first"), not just what it does.
3. **Annotations** are hints for the host. `read_only_hint` says "this changes nothing", so a host may let the model call it without asking Bayo each time. `idempotent_hint` says calling it twice is the same as once. `open_world_hint = false` says it only touches our own system, not the wider internet. `title` is for people, in the host's list of tools.
4. **`Parameters(input): Parameters<SearchMenu>`** is like Axum's `Json`: rmcp reads the call's arguments into our type. The pattern takes the value straight out of the wrapper.
5. **`Json<SearchMenuOutput>`** sends the answer twice, as the MCP spec asks: as typed JSON (`structuredContent`), which clients can rely on, and as text, for hosts that only show text. Returning `Json<T>` also gives the tool an **output schema**, so the client knows the shape before it asks.
6. **The checks the schema can't make are ours.** The schema says `search` is text, but not "at most 50 characters", and it says `dishId` is a number, but not "at least 1". So the handler still checks.
7. **`more`, not a total.** My first version returned `total`, and a live call showed `"dishes": [], "total": 1`: the total counted a dish that had finished for today, which the list left out. A model would have reported a dish that isn't there. `more` only says whether there are more than the 20 listed.

Here is what the model sees for `search_menu`, from the server's `tools/list` (trimmed):

```json
{
  "name": "search_menu",
  "description": "See Mama Put's menu for today, with prices: the whole menu, or dishes whose name contains a word.\nUse this first, to answer questions like \"what's cheap?\" or \"do they have rice?\", and to find a\ndish's id. Dishes that have finished for today are left out unless asked for.",
  "inputSchema": {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "additionalProperties": false,
    "type": "object",
    "properties": {
      "search": {
        "description": "Part of a dish's name, like \"jollof\" or \"rice\". Leave out to see the whole menu.",
        "type": ["string", "null"],
        "default": null
      },
      "includeFinished": {
        "description": "True to also list dishes that have finished for today.",
        "type": "boolean",
        "default": false
      }
    }
  }
}
```

Every word there came from our Rust: the method name, its doc comment, the struct's fields and theirs. (The line breaks in the description are where the doc comment wrapped. Models don't mind them.)

## Step 4: errors the model can use
<!-- bite: ccba6a53-8937-41af-a076-531c1475166e -->

A tool that returns `Err(String)` doesn't fail the call. rmcp sends a normal result with **`isError: true`**, and the string as its text. That's right by the MCP spec: the tool ran, it failed, and the model should read why and try again.

It also means **the model reads every word of every error.** Return a database error as it is, and the model reads something like `pool timed out while waiting for an open connection`, may repeat it to Bayo, and has learned something about our system. Everything a model sees can end up in front of a person, or be used by someone trying to break in.

So every error goes through one function, in `tools.rs`:

```rust
/// What the model may read about an error, and what to try next. The model reads every word, and may
/// repeat it to the person, so our own errors are in plain words and anything unexpected says nothing.
pub(super) fn tool_error(err: MenuError, hint: &str) -> String {
    let err: ApiError = err.into();
    if err.code == "internal" {
        return "Something went wrong on Mama Put's side. Try again in a moment.".into();
    }
    // Our details are written to be joined into other text ("there's no dish 9"); here they're a
    // whole message, so they start with a capital and end with a full stop.
    let mut sentence: String = err.detail.chars().take(1).flat_map(char::to_uppercase).chain(err.detail.chars().skip(1)).collect();
    if !sentence.ends_with(['.', '!', '?']) {
        sentence.push('.');
    }
    format!("{sentence} {hint}").trim_end().to_owned()
}
```

The same split as [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]' problem details, [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]]' `gql` and [[backend/frameworks/axum/06-other-ways-to-talk/060-grpc-2|gRPC 2]]' `status`: our own errors in plain words; anything unexpected hidden, and logged in full on our side by `ApiError::internal`. Two things are new:

1. **A hint**, for the model: the next thing to try. "Use search_menu to find dish ids."
2. **A whole sentence.** Our errors' details are written to be joined into longer text ("there's no dish 999"). Here, they're a whole message for a reader, so the first letter becomes a capital and a full stop is added. The test caught this: my first version gave the model "there's no dish 999 Use search_menu to find dish ids."

Over the wire, a call for dish 999:

```json
{"jsonrpc":"2.0","id":2,"result":{"content":[{"type":"text","text":"There's no dish 999. Use search_menu to find dish ids."}],"isError":true}}
```

And arguments of the wrong type never reach our code. rmcp reads them into `GetDish` first, and if that fails, the model gets serde's explanation:

```json
{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"failed to deserialize parameters: invalid type: string \"jollof\", expected i64"}],"isError":true}}
```

That's clear enough for a model to fix on its next try. (Go's MCP library checks arguments against the JSON Schema before the handler; rmcp relies on the Rust type, which comes to the same thing, with serde's wording.)

`ErrorData`, rmcp's other error type, is a *protocol* error: "you asked for something that doesn't exist", like an unknown resource. Use it for mistakes in how the client talks to us, and `Err(String)` for a tool that ran and failed.

## The Rust in this lesson
<!-- bite: ff11ec5e-d7cc-4923-bfdf-726ef0221ec5 -->

1. **Macro arguments**, `#[tool(annotations(read_only_hint = true))]`, `#[tool_router(vis = "pub(super)")]`: Settings passed to a macro, read when compiling.
2. **`#[derive(JsonSchema)]`** and doc comments: schemars writes a JSON Schema from a type, with every `///` as a description.
3. **`#[serde(flatten)]`**: A struct's fields written as if they belonged to the outer struct: `DishDetail` is a `DishSummary`'s fields plus two more, in one flat object.
4. **Patterns in parameters**, `Parameters(input): Parameters<SearchMenu>`: Takes the value out of its wrapper as the function is called.
5. **`Result<Json<T>, String>` as a tool's return type**: rmcp turns `Ok` into a result with structured content, and `Err` into a result with `isError: true`.
6. **Iterator adapters on characters**: `chars().take(1).flat_map(char::to_uppercase).chain(...)` capitalises the first letter correctly even when uppercasing it makes more than one character.
7. **`ends_with(['.', '!', '?'])`**: `ends_with` takes a list of characters, and is true if the text ends with any of them.

(Attribute macros on `impl` blocks as a new router, `pub(super)` on the prompt router, and `impl Trait for ()` in tests are [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Building an MCP Server 2]]' list.)

## Your project so far
<!-- bite: dcce75a7-23ea-43cc-b77e-698f7e240dcc -->

```text
mama-put/
├── Cargo.toml                    ← rmcp (server, macros, Streamable HTTP server), schemars
└── src/
    └── mcp/
        ├── mod.rs                ← MamaPut: ServerHandler, get_info and instructions (resource and service() in part 2)
        └── tools.rs              ← search_menu, get_dish; DishSummary; tool_error
```

Only the new or changed files are shown. The prompt, serving over Streamable HTTP, `main`'s hosts and the MCP tests are [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Building an MCP Server 2]]' tree.

## Common mistakes
<!-- bite: 8684bfb4-70cd-4c7f-8ef6-94f7ecd05989 -->

1. **One tool per REST route.** The model drowns in choices. A few tools, shaped around what people ask.
2. **Descriptions written for programmers**, or not written at all. The model decides from the description. Say what it's for and when to use it.
3. **Notes for yourself in doc comments.** They go into the schema the model reads. Use `//`.
4. **Big results.** Every field costs the model's attention. Send what answers the question.
5. **Raw errors.** The model reads them and may repeat them. Go through one function, with a hint.
6. **Numbers that disagree with the list**, like a total that counts what the list leaves out. The model will report it.
7. **`ErrorData` for a tool that ran and failed.** The model can't read a protocol error as advice. Use `Err(String)`.
8. **Saying nothing about what the server can't do.** The model will promise it anyway. Put it in the instructions.

(Leaving the allowed hosts at their defaults is [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Building an MCP Server 2]]' mistake.)

## Check your understanding
<!-- bite: 115cfd35-6b3d-424f-bd77-3b59c051f3fd -->

Try each one before you open the answer. (Tools, resources and prompts, and allowed hosts are [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Building an MCP Server 2]]' quiz now.)

1. <!-- q: open id="44f0e871" -->
   Why shouldn't an MCP server have one tool per REST route?

   <details><summary>Answer</summary>

   Because the reader is a language model choosing tools from names and descriptions in every conversation. Many route-shaped tools confuse it; a few tools shaped around what people want to do are easier to choose correctly.

   </details>

2. <!-- q: open id="f6ad9970" -->
   Where does the model's description of `search_menu` come from, in our code?

   <details><summary>Answer</summary>

   From the method's doc comment. The tool's name is the method's name, and the input schema's descriptions are the doc comments on `SearchMenu`'s fields.

   </details>

3. <!-- q: open id="cac11df9" -->
   A tool fails because there's no such dish. What does the model receive, and why is a hint worth adding?

   <details><summary>Answer</summary>

   A normal result with `isError: true` and the text "There's no dish 999. Use search_menu to find dish ids." The model reads errors and tries again, and the hint tells it the right next step.

   </details>

4. <!-- q: open id="75a3a099" -->
   Why does `tool_error` capitalise the first letter and add a full stop?

   <details><summary>Answer</summary>

   Our errors' details are written to be joined into longer text. Here the model reads them as a whole message, so they should be a proper sentence; without the full stop, the hint ran straight on: "there's no dish 999 Use search_menu".

   </details>

5. <!-- q: mcq id="779f968e" -->
   What happens when the model sends `"dishId": "jollof"` to `get_dish`?

   - [ ] Our handler runs and answers that dish ids are numbers
   - [x] rmcp cannot read the arguments into `GetDish`, so our code never runs, and the model gets `isError: true` with serde's explanation
   - [ ] The call is refused at the protocol level with an `ErrorData`, because arguments are malformed

   <details><summary>Answer</summary>

   rmcp can't read the arguments into `GetDish`, so our code never runs. The model gets `isError: true` with serde's explanation: "invalid type: string "jollof", expected i64".

   </details>

6. <!-- q: open id="b3e22d82" -->
   Why did `search_menu` stop returning a `total`?

   <details><summary>Answer</summary>

   Because it counted dishes the list left out (finished for today), and showed `"dishes": []` with `"total": 1`. A model would report a dish that isn't there. `more` only says whether there are more matches than listed.

   </details>

## Practice
<!-- bite: c24f56ce-1768-46c3-b4a7-6a116596c41b -->

1. Add a `specials` tool: today's specials, with a description saying when to use it rather than `search_menu`. Is it worth a separate tool? Write down why or why not.
2. Add `maxPriceNaira` to `search_menu`, with a description and a check that it's positive.

**Done when** you can point at `search_menu`'s name, description and input schema and name the exact Rust each word came from, and a missing dish's error text ends with a hint the model can act on.

## Before moving on
<!-- bite: 042e5f8d-b5e2-434c-ba29-2255b711af92 -->

Two read-only tools exist, written for a model: names, descriptions and schemas from our Rust, results shaped small, and errors that teach the next try. But the server is not served anywhere yet, and Bayo cannot attach the menu or pick a ready-made question.

**Next:** [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]. A resource, a prompt, serving stateless inside Axum with allowed hosts, trying it by hand, and testing with rmcp's own client.

## Related
<!-- bite: 4f5f3ad9-2d59-45d7-83b5-f82940e49bed -->

- [[backend/frameworks/axum/06-other-ways-to-talk/060-grpc-2|Previous: gRPC 2]]
- [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-server-2|Next: Building an MCP Server 2]]
- [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-1|GraphQL 1]] — the same lesson about doc comments being public

## About this lesson
<!-- bite: 15cb9f36-970d-4629-b5dd-0d6f0c553dc0 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What MCP is" bite, picture, tagged quiz split from part 2, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 61, part 1 of 2 on building an MCP server, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.88 or later (built and checked with 1.96), rmcp 3.11 and schemars 1.2. Covers what MCP is for and why tools aren't REST routes, a `ServerHandler` with instructions, tools written with `#[tool_router]` and `#[tool]` whose names, doc comments and `JsonSchema` types are what the model reads, annotations, results shaped for a model, errors as `isError` results with hints and whole sentences, and what happens to arguments of the wrong type.
- **Written:** split from the old lesson *Building an MCP Server* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12.

