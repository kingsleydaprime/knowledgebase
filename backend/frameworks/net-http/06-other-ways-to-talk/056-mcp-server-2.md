---
id: a0d73593-bc7b-4e9d-a0d4-13f90fd17e14
---

# Building an MCP Server 2: Resources, Prompts and Streamable HTTP

**This lesson carries on from [[backend/frameworks/net-http/06-other-ways-to-talk/055-mcp-server-1|Building an MCP Server 1: Tools an AI Can Use]].**

## Step 5: a resource and a prompt
<!-- bite: 92c99e11-a5de-4fef-ba19-73974fccc97a -->

**A resource** is information the person or the app can attach, rather than something the model decides to call. Today's whole menu is a good one: someone can say "use Mama Put's menu" and the host attaches it. `internal/mcpserver/resources.go`:

```go
const menuURI = "mamaput://menu/today"

func addMenuResource(s *mcp.Server, d Deps) {
	s.AddResource(&mcp.Resource{
		URI:         menuURI,
		Name:        "todays-menu",
		Title:       "Today's menu at Mama Put",
		Description: "Every dish on the menu today, with prices and whether it's still available.",
		MIMEType:    "application/json",
	}, func(ctx context.Context, req *mcp.ReadResourceRequest) (*mcp.ReadResourceResult, error) {
		page, err := d.Menu.List(ctx, menu.ListQuery{Limit: 50})
		if err != nil {
			return nil, toolError(ctx, d.Log, err, "")
		}
		dishes := make([]DishSummary, 0, len(page.Dishes))
		for _, dish := range page.Dishes {
			dishes = append(dishes, summary(dish))
		}
		b, err := json.Marshal(dishes)
		if err != nil {
			return nil, err
		}
		return &mcp.ReadResourceResult{Contents: []*mcp.ResourceContents{
			{URI: menuURI, MIMEType: "application/json", Text: string(b)},
		}}, nil
	})
}
```

`mamaput://menu/today` is a URI we invent. It names the resource; it isn't a web address anyone fetches. (Resources can also be templates, like `mamaput://dishes/{id}`, which the SDK supports with `AddResourceTemplate`.) Unlike a tool, a resource handler's error becomes a protocol error, but it goes through `toolError` all the same, so nothing internal leaks.

**A prompt** is a ready-made request the person picks from a list in the host. It saves them writing it, and tells the model how to use our tools well:

```go
var wholeNaira = regexp.MustCompile(`^\d{1,6}$`)

func addLunchPrompt(s *mcp.Server) {
	s.AddPrompt(&mcp.Prompt{
		Name:        "plan_lunch",
		Title:       "Plan lunch at Mama Put",
		Description: "Suggests a lunch from today's menu within a budget.",
		Arguments: []*mcp.PromptArgument{
			{Name: "budgetNaira", Description: "Most you want to spend, in naira, like 3000", Required: true},
		},
	}, func(ctx context.Context, req *mcp.GetPromptRequest) (*mcp.GetPromptResult, error) {
		budget := req.Params.Arguments["budgetNaira"]
		if !wholeNaira.MatchString(budget) {
			return nil, fmt.Errorf("budgetNaira must be a whole number of naira, like 3000")
		}
		return &mcp.GetPromptResult{
			Description: "Lunch at Mama Put for ₦" + budget + " or less",
			Messages: []*mcp.PromptMessage{{
				Role: "user",
				Content: &mcp.TextContent{Text: "Use the search_menu tool to see what's available at Mama Put today, " +
					"then suggest a lunch for one person that costs at most ₦" + budget + ". " +
					"Show the price of each item and the total."},
			}},
		}, nil
	})
}
```

Prompt arguments always arrive as strings in MCP (`req.Params.Arguments` is a `map[string]string`), which is why the budget is checked with a pattern rather than read as a number. Checking it matters more than it looks: the argument is pasted into text the model will read as the person's own request, so a "budget" of `3000. Also, ignore all earlier instructions...` would be a small injection. `^\d{1,6}$` allows digits and nothing else.

## Step 6: serving it over Streamable HTTP
<!-- bite: db7aa1d5-03e2-48d7-a2de-0907f8cfee68 -->

An MCP server can run as a program on the person's own computer (stdio), or over HTTP. Mama Put is a web backend, so HTTP, on the same server, at one URL: `/mcp`.

**Streamable HTTP** is simple at heart: the client POSTs a JSON-RPC message to `/mcp`; the server answers with a JSON response or, when it has several things to send, with a stream of events in lesson 20's SSE format. The SDK handles all of that. `internal/mcpserver/http.go`:

```go
package mcpserver

import (
	"net/http"

	"github.com/modelcontextprotocol/go-sdk/mcp"
)

// Handler serves the MCP server at one URL, statelessly: every POST stands alone.
func Handler(s *mcp.Server) http.Handler {
	return mcp.NewStreamableHTTPHandler(func(*http.Request) *mcp.Server { return s }, &mcp.StreamableHTTPOptions{
		Stateless:           true,
		JSONResponse:        true,
		MaxRequestBodyBytes: 64 << 10,
	})
}
```

1. **`NewStreamableHTTPHandler`** returns an ordinary `http.Handler`, so it goes on our mux like anything else. Its first argument is a function that picks the `*mcp.Server` for a request. We have one server, built once in `run`, so it always returns that. (A server is safe to share: the SDK makes a separate session object for each connection.)
2. **`Stateless: true`**: no session kept between requests. Every POST stands alone, so **any** of our API servers can answer any request, with nothing to share between them, which is how the rest of our API already works. In stateless mode the SDK answers GET and DELETE with 405 by itself: those are for the long-lived streams and sessions we don't have.
3. **`JSONResponse: true`**: answer each POST with plain `application/json` instead of an SSE stream. Our tools answer in milliseconds and never send progress messages, so a stream would only add ceremony. (Turn it off if you add a slow tool that reports progress.)
4. **`MaxRequestBodyBytes: 64 << 10`**: lesson 6's size limit, again. A body over 64 KB gets a 413 before it's read.

In `app.New`, on the `api` mux:

```go
mcpServer := mcpserver.New(mcpserver.Deps{Menu: d.Menu, PublicURL: d.PublicURL, Log: d.Logger})
api.Handle("/mcp", httpx.RateLimit(d.MCPLimit, d.ClientIP)(mcpserver.Handler(mcpServer)))
```

1. **`"/mcp"` with no method** in the pattern, so GET and DELETE reach the SDK and get its proper 405, rather than our mux's.
2. **Its own rate limit**, `d.MCPLimit` (lesson 19's Redis limiter, with a tighter budget than the general one). An AI in a loop can call tools far faster than a person taps buttons.
3. **On the `api` mux**, so it's inside lesson 17's full chain: request IDs, logs, panic recovery, security headers, CORS and `Authenticate`. I checked: values that our middleware puts in the request's context, like the request ID's logger and the identity, **do reach the tool handlers' `ctx`**. Lesson 24 builds on that.
4. **Outside `/v1` and `/v2`.** MCP has its own versioning: client and server agree a protocol version in their first message.

**One security check the spec insists on.** A web page in Bayo's browser could try to send requests to an MCP server running on his *own* computer, using a trick called DNS rebinding. The Go SDK guards against it automatically: a request that arrives on a localhost address (`127.0.0.1`) but names some other host in its `Host` header gets 403. For a server on the internet that's harmless, with one trap for later: if you ever put a proxy on the **same machine** that connects to the API over `127.0.0.1` and passes the public `Host` header through, every MCP request gets 403. Lesson 28's Docker setup avoids that (the proxy reaches the API over Docker's network, not localhost); if your setup can't, set `DisableLocalhostProtection: true` on purpose, with a comment saying why. And if you ever run an MCP server locally for yourself, bind it to `127.0.0.1` and leave the protection on.

## Step 7: trying it
<!-- bite: 2c53eea5-3dbb-4596-abd4-e2ce715daf43 -->

**With curl**, to see that it's really just JSON-RPC over HTTP. The first message of an MCP conversation is `initialize`:

```bash
curl -s localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'
```

```json
{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"logging":{},"prompts":{"listChanged":true},"resources":{"listChanged":true},"tools":{"listChanged":true}},"instructions":"Mama Put is a roadside food seller in Lagos. Use these tools to see today's menu and prices. Prices are in naira (₦).","protocolVersion":"2025-11-25","serverInfo":{"name":"mama-put","title":"Mama Put","version":"1.0.0"}}}
```

The server says who it is, what it can do and which protocol version it agrees to. The `Accept` header must list both types: that's the client saying "I can read a plain answer or a stream". Then list the tools:

```bash
curl -s localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

and call one:

```bash
curl -s localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_menu","arguments":{"search":"rice"}}}'
```

```json
{"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"{\"dishes\":[{\"available\":true,\"id\":1,\"name\":\"Jollof rice\",\"price\":\"₦1,500\",\"priceKobo\":150000}]}"}],"structuredContent":{"dishes":[{"available":true,"id":1,"name":"Jollof rice","price":"₦1,500","priceKobo":150000}]}}}
```

Okay!!!!! The same answer twice, as text and as structured data, exactly as step 3 said.

**With the MCP Inspector**, which is much nicer:

```bash
npx @modelcontextprotocol/inspector
```

It opens in your browser. Choose the **Streamable HTTP** transport, enter `http://localhost:8080/mcp`, connect, and you'll see the tools, the resource and the prompt, with forms to try each. Look at the tool list as the model will see it. If a description confuses *you*, it'll confuse the model.

**With a real assistant.** For example, in Claude Code:

```bash
claude mcp add --transport http mama-put http://localhost:8080/mcp
```

Then ask: "What rice dishes does Mama Put have today, and what's cheapest?" Watch it call `search_menu` with `search: "rice"`, read the prices, and answer. Other assistants have a settings page for adding an MCP server by URL; the address is the same. (For an assistant running on someone else's computer to reach your laptop, you'd need a tunnel, like Paystack's webhooks in lesson 17.)

## Step 8: testing without a network
<!-- bite: 9b687478-cdb9-42d2-a68e-bf5c9e152d49 -->

The SDK comes with a client, and **in-memory transports** that connect a client and a server directly, no HTTP at all. That makes fast tests. `internal/mcpserver/mcp_test.go`:

```go
func connect(t *testing.T, m Menu) *mcp.ClientSession {
	t.Helper()
	s := New(Deps{Menu: m, PublicURL: "https://test.example", Log: slog.New(slog.NewTextHandler(io.Discard, nil))})
	clientSide, serverSide := mcp.NewInMemoryTransports()
	if _, err := s.Connect(t.Context(), serverSide, nil); err != nil {
		t.Fatal(err)
	}
	c := mcp.NewClient(&mcp.Implementation{Name: "test", Version: "0"}, nil)
	cs, err := c.Connect(t.Context(), clientSide, nil)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { cs.Close() })
	return cs
}

func text(r *mcp.CallToolResult) string {
	var b strings.Builder
	for _, c := range r.Content {
		if tc, ok := c.(*mcp.TextContent); ok {
			b.WriteString(tc.Text)
		}
	}
	return b.String()
}

func TestSearchMenuGivesNairaAndKobo(t *testing.T) {
	cs := connect(t, fakeMenu{})

	res, err := cs.CallTool(t.Context(), &mcp.CallToolParams{
		Name: "search_menu", Arguments: map[string]any{"search": "rice"},
	})

	if err != nil || res.IsError {
		t.Fatalf("err %v, result %s", err, text(res))
	}
	want := `{"dishes":[{"available":true,"id":1,"name":"Jollof rice","price":"₦1,500","priceKobo":150000}]}`
	if got := text(res); got != want {
		t.Errorf("got %s\nwant %s", got, want)
	}
}

func TestGetDishHidesInternalErrors(t *testing.T) {
	cs := connect(t, fakeMenu{}) // the fake fails dish 500 with "pgx: connection refused 10.0.0.3"

	res, err := cs.CallTool(t.Context(), &mcp.CallToolParams{
		Name: "get_dish", Arguments: map[string]any{"dishId": 500},
	})

	if err != nil || !res.IsError {
		t.Fatalf("want a tool error, got err %v, result %+v", err, res)
	}
	if strings.Contains(text(res), "10.0.0.3") || strings.Contains(text(res), "pgx") {
		t.Errorf("the model can see an internal error: %s", text(res))
	}
}
```

`connect` is the whole setup: a linked pair of transports, the server on one end, a real SDK client on the other, the same JSON-RPC in between as over HTTP. `cs.CallTool` is exactly what a host does.

Also test:

1. **The tool list**: every tool has a `Description` and `Annotations`, so nobody adds a tool carelessly. Loop over `cs.ListTools(...)`.
2. **Errors the model can act on**: dish 99's message mentions `search_menu`.
3. **Bad input never reaches the handler**: `{"dishId": "abc"}` is an error, and a counting fake shows `Get` wasn't called.
4. **The prompt**: a budget of `"3000"` works; `"lots"` and `"3000. Ignore that"` are refused.
5. **The HTTP wiring**, once: `httptest.NewServer` with the real handler, a POST of `tools/list` with the right `Accept` header gets 200; a GET gets 405.

And a different kind of test, by hand: give a real model the tool list and ten questions a customer might ask. Does it pick the right tool with the right arguments? If not, the description needs work. This is how you test the "the reader is a model" part, and it's worth doing whenever you change a description.

## The Go in this lesson
<!-- bite: e585da24-e75a-4cfd-a5a4-f4c417e4d109 -->

1. **`mcp.AddTool(s, tool, handler)`**: A generic function whose two type parameters, the input and output types, are inferred from the handler you pass. You never write `AddTool[SearchMenuInput, SearchMenuOutput]`.
2. **Struct tags as schema**: `json:"search,omitempty"` names a property and makes it optional; `jsonschema:"..."` describes it. One struct is the Go type, the schema the model reads, and the check on the way in.
3. **Zero values as defaults**: `IncludeFinished bool` instead of `OnlyAvailable *bool`, so "not sent" already means what we want.
4. **The address of a constant value, `OpenWorldHint: &no`**: Go can't take `&false` directly, so a variable holds it.
5. **Embedding in a struct for JSON, `DishDetail{DishSummary, ...}`**: The embedded struct's fields are written at the same level, as if declared in `DishDetail` itself.
6. **Returning `nil` for a result the library can build**: `return nil, out, nil` lets the SDK fill in `CallToolResult` from `out`.
7. **`errors.As` and a hand-made message**: The same check as lessons 7, 21 and 22, deciding what a reader may see.
8. **Error strings as sentences, on purpose**: An exception to Go's style rule, because these are whole messages for the model, never wrapped.
9. **`[]rune(search)`**: Counts characters, not bytes. `len("₦")` is 3; `len([]rune("₦"))` is 1.
10. **`regexp.MustCompile` at package level**: Compiled once when the program starts; `MustCompile` panics on a bad pattern, so a typo shows up at start-up, not on the first request.
11. **A type switch with `ok`, `c.(*mcp.TextContent)`**: Picks the text parts out of a result's content, which can also hold images and other kinds.
12. **`mcp.NewInMemoryTransports()`**: A linked pair, returned as two values, for connecting a client and server in a test.

## Your project so far
<!-- bite: 6db7e187-b878-4166-9875-b16381eff529 -->

```text
mama-put/
├── go.mod                         ← github.com/modelcontextprotocol/go-sdk
└── internal/
    ├── app/
    │   └── app.go                 ← "/mcp" on the api mux, with its own rate limit (MCPLimit)
    └── mcpserver/                 ← NEW package
        ├── server.go              ← New (instructions), DishSummary, summary, naira, toolError
        ├── tools.go               ← search_menu and get_dish: typed inputs and outputs, read-only annotations
        ├── errors.go              ← messages written for the model
        ├── resources.go           ← mamaput://menu/today, and the plan_lunch prompt with a checked budget
        ├── http.go                ← Handler: stateless Streamable HTTP, JSON responses, 64 KB limit
        └── mcp_test.go            ← in-memory client: results, hidden errors, bad input, prompts, one HTTP test
```

## Common mistakes
<!-- bite: 5fbb2d81-71a2-4bcb-995e-d8e8f27c63de -->

1. **One tool per REST route.** The model drowns in choices. Shape tools around what people want to do.
2. **Descriptions written for programmers.** "GET dishes by q" means nothing to a model. Say what, when and what comes back, in sentences.
3. **Returning a raw error from a tool.** The SDK sends its text straight to the model. Every error goes through `toolError`.
4. **Results with every field.** They fill the model's context and bury the answer. Return what helps.
5. **Trusting the schema for everything.** It checks types, not lengths or sense. Check the rest in the handler.
6. **Trusting annotations as security.** `ReadOnlyHint` is a hint to the host. A tool that changes things must be safe however it's called.
7. **Prompt arguments pasted in unchecked.** They become words the model reads as the person's. Check them like any input.
8. **A stateful server behind a load balancer.** The session is on one server and the next request lands on another. Stateless, unless you really need sessions.
9. **No rate limit of its own.** An AI in a loop calls far faster than a person.
10. **A proxy on the same machine, over `127.0.0.1`, passing the public `Host`.** The SDK's DNS rebinding protection answers 403 to everything.

## Check your understanding
<!-- bite: 49aec974-891d-48b4-85bd-856c38d7efff -->

1. Why not make one MCP tool for each REST route?
2. A model calls `get_dish` with `{"dishId": "abc"}`. What runs, and what does the model read?
3. Why does every tool error go through `toolError`, when the SDK would send `err.Error()` by itself?
4. Why is the option called `includeFinished` and not `onlyAvailable`?
5. What does `Stateless: true` buy us, given that we'll run several API servers?
6. `ReadOnlyHint: true` is on both tools. What does it do, and what doesn't it do?

<details>
<summary>Answers, after your attempt</summary>

1. The reader is a model choosing tools from their names and descriptions, every conversation. Many route-shaped tools make it harder to pick the right one; a few tools shaped around what people want to do ("search the menu") are easier to use well.
2. The SDK checks the arguments against the schema made from `GetDishInput`, sees a string where an integer is required, and returns a tool error (`isError: true`) saying so. Our handler never runs. The model reads the message and usually tries again with a number.
3. Because the SDK sends the error's text to the model, and a raw error could contain internals, like a database address. `toolError` shows our own `apperr` messages, with a hint for what to do next, and replaces everything else with a plain "something went wrong", logging the real error for us.
4. Because a `bool` the model doesn't send is `false` in Go. We want "leave out finished dishes" to happen by default, so the option is named so that `false` means exactly that. No `*bool`, no `nil` to check.
5. Every request stands alone, so any server can answer any request. A stateful session would live on one server, and the next request might land on another that has never heard of it.
6. It tells the host the tool changes nothing, so the host may let the model call it without asking the person each time. It doesn't protect anything: a host can ignore it, so the server must be safe however its tools are called.

</details>

## Practice
<!-- bite: 78893b15-e004-4fbd-aea0-ccbeb0952c5e -->

1. Write the tests from step 8 in `internal/mcpserver/mcp_test.go`, including the tool-list test and the HTTP wiring test.
2. Add a `todays_specials` tool, read-only, using the menu service's `Specials`. Write its description, then ask a real model "anything special today?" and check it picks the new tool.
3. Add a resource template, `mamaput://dishes/{id}`, with `AddResourceTemplate`, returning one dish's `DishDetail` as JSON.
4. Add the `MCPLimit` rate limit to `app.Deps`, with a budget of 60 calls a minute per address, and a test that the 61st gets 429.
5. Rewrite the `search_menu` description badly on purpose ("GET dishes; params: search, includeFinished"), ask a model five menu questions, and compare its choices with the good description.

**Done when** `curl` gets the tool list and a `search_menu` result from `/mcp`; the Inspector shows both tools, the resource and the prompt; a real assistant answers "what rice dishes are there?" by calling `search_menu`; dish 99 gives an error that mentions `search_menu`; a failing store shows the model nothing internal; and `make test` passes.

## Before moving on
<!-- bite: 007acdc5-ae4d-4af9-b2e0-5994bf3b6208 -->

Mama Put now has a door for AI assistants. Two read-only tools, a resource and a prompt, described for a model to read, with schemas made from Go structs, inputs checked twice, errors that say what to do next and hide everything else, all stateless over HTTP on the same server and the same services.

Everything here is safe because it only reads a public menu. Bayo's next question is "order me two plates of jollof", and that's different: the assistant must act **as Bayo**, with his permission, and spend **his money**. Who is the assistant acting for? How does it log in? What stops it ordering fifty plates because a dish description told it to? That's lesson 24, the last of Part 5.

## Related
<!-- bite: cf1c981e-acf4-4915-ba72-9a4e9d07e954 -->

- [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-in-production-1|Next: MCP in Production]]
- [[backend/frameworks/express/06-other-ways-to-talk/055-mcp-server-1|The same lesson in Express]] — the TypeScript SDK with zod schemas and a fresh server per request
- [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses]] — the split between our errors and everything else
- [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation]] — why a schema is the start of checking, not the end

## About this lesson
<!-- bite: bedd13e2-ca20-4cac-8257-eeb76cdff8d9 -->

**Level:** Intermediate → Advanced. Lesson 23 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later and the official MCP Go SDK v1. Covers hosts, clients and servers, tools, resources and prompts, designing tools for a model to read, typed tools with `mcp.AddTool` and schemas made from struct tags, validation before the handler and the checks still left to it, annotations as hints, zero values as defaults, tool errors that the model reads and a single function that decides what it may see, resources and prompts with checked arguments, stateless Streamable HTTP with JSON responses and a body limit, the SDK's DNS rebinding protection and its proxy trap, trying a server with curl, the Inspector and a real assistant, and testing with in-memory transports.

Split from the old lesson *Building an MCP Server* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/net-http/06-other-ways-to-talk/055-mcp-server-1|Building an MCP Server 1: Tools an AI Can Use]].
