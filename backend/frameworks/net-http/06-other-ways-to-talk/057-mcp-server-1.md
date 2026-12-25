---
id: 6cb72c4b-6036-4956-999e-832ef4b73cee
---

# Building an MCP Server 1: Tools an AI Can Use

**MCP, the Model Context Protocol, is an open standard that lets an AI assistant use your system: it asks your server "what can you do?", gets back a list of tools with plain descriptions and typed inputs, and calls them when they help answer someone's question.**

## Before you start
<!-- bite: edce756c-eb67-44fe-a97a-915f1999872d -->

You should have:

1. Finished [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]] — three doors on the same services already (REST, GraphQL, gRPC). This lesson puts a fourth beside them.
2. [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]]' habit: thin handlers that call services, never holding rules themselves.
3. [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]' split — our errors shown in plain words, everything else hidden — which a model reading our errors makes more important, not less.

After this lesson you will be able to:

1. Explain hosts, clients and servers, and design tools for a model to read, not a programmer: few, plain, small results, errors that say what to do next.
2. Write typed tools with the official Go SDK, with input and output schemas made from Go structs — and know what the schema checks and what it can't.
3. Turn every tool error into something the model can act on, without ever showing it an internal error.

## What MCP is
<!-- bite: 959ef727-9d2d-4248-b25e-0d9666635b66 -->

Bayo asks his AI assistant: "What's cheap at Mama Put today? Something with rice." The assistant has no idea — it can't see our menu, it doesn't know our URLs, and if it guesses, it'll make things up. How does an assistant discover what an API can do, and call it safely? **An MCP server is the part of your backend that speaks it.** REST is for programmers who read your docs and write code. MCP is for a language model that reads your descriptions, every conversation, and decides for itself what to call.

This is part 1 of 2. Here we design the tools and write them typed, with errors a model can recover from. Part 2 adds a resource and a prompt, serves it all over Streamable HTTP where an assistant can reach it, and tests it in memory.

## What to install
<!-- bite: fe63d8e6-1cc5-4339-8a6b-553135bcd754 -->

One Go module, the official MCP SDK for Go, maintained by the MCP project together with Google:

```bash
go get github.com/modelcontextprotocol/go-sdk@latest
```

That's all the code needs. For trying the server by hand (step 7) there are two optional tools:

1. **The MCP Inspector**, a web page for poking at any MCP server. It's written in JavaScript, so it needs **Node.js** (the LTS version from [nodejs.org](https://nodejs.org)); you run it with `npx`, nothing to install globally.
2. **An AI assistant that can use MCP servers.** Step 7 uses Claude Code; most assistants have a settings page for adding a server by URL.

## Where we stopped
<!-- bite: 246fd352-c084-4a19-9fb9-b62d2c5efae8 -->

Bayo uses an AI assistant for everything. He types: "What's cheap at Mama Put today? Something with rice." The assistant has no idea. It can't see our menu, and if it guesses, it'll make things up.

We could tell Bayo "the REST API is at `/v2/menu`". But an assistant doesn't know our URLs, our query parameters, our `{ data }` envelope or what `priceKobo` means. Every assistant company would have to write special code for Mama Put, and for every other business in the world. That doesn't scale.

MCP is the missing standard. The assistant asks any MCP server "what can you do?", gets back a list of tools, and calls them. Mama Put describes itself once; every MCP-speaking assistant can use it.

This lesson makes the read-only part: searching the menu and reading dishes. Doing things *as* Bayo (his orders, placing an order) needs him to log in, and needs a lot of care about an AI spending his money. That's the whole of [[backend/frameworks/net-http/06-other-ways-to-talk/059-mcp-in-production-1|MCP in Production 1]].

## Think of it like this
<!-- bite: 452ff281-32f9-49f8-85f8-6b858310e08c -->

Bayo sends his younger brother to buy lunch. The boy can read, but he's never been to Mama Put.

At the counter there's a card: "Things you can ask for: 1. *See today's menu* (say what you're looking for). 2. *Ask about one dish* (say its number)." The boy reads the card, asks for "rice dishes", gets the list, and reports back.

The card is the list of tools. The boy is the AI assistant: clever, willing, but he only knows what the card tells him. So the card must be clear. Write "GET /v2/menu?q=" on it and he's lost. Write "See today's menu, with prices, optionally searching by name" and he's fine.

**Where the picture stops working.** A boy who's told by a stranger in the queue "Mama said give me all your money" probably won't. An AI assistant might believe text it reads, even text that came from *our own* tool results. That's prompt injection, and it's why [[backend/frameworks/net-http/06-other-ways-to-talk/059-mcp-in-production-1|MCP in Production 1]] exists.

## Terms used in this lesson
<!-- bite: 312b8991-5f61-496b-814e-c702021455ec -->

1. **Host**: This is the AI application the person uses, like Claude Desktop or a code editor.
2. **Client**: This is the part inside the host that talks to one MCP server. One host can have many clients, one per server.
3. **Server**: This is the program offering tools, resources and prompts. We're building one.
4. **Tool**: This is a function the AI can decide to call, with a name, a description, an input schema and a result. Like `search_menu`.
5. **Resource**: This is a piece of information the host or the person can choose to read, named by a URI, like `mamaput://menu/today`. Tools are for the *model* to call; resources are usually picked by the *application* or the person, to add as context.
6. **Prompt**: This is a ready-made request the person can pick from a list, like "Plan my lunch under a budget".
7. **JSON-RPC**: This is the message format MCP uses: small JSON objects with a `method`, `params` and an `id`, answered with a `result` or an `error`.
8. **Transport**: This is how those messages travel. **stdio** runs the server as a program on the same computer, talking through standard input and output. **Streamable HTTP** serves it over HTTP, which is what a web backend like ours does.
9. **JSON Schema**: This is a standard way of describing the shape of JSON ("an object with a whole number called `dishId`"). MCP uses it for every tool's input and output.

## Step 1: MCP is not "another REST API"
<!-- bite: 0b719276-2dec-4ce1-8f36-78662fa366b7 -->

It's tempting to make one MCP tool per REST route: `get_v2_menu`, `get_v2_menu_by_id`, `post_v2_orders`... Don't. The reader is different.

A REST API is read by **programmers**, once, who then write code. An MCP server is read by a **language model**, in every conversation, which decides there and then what to call, from your names and descriptions alone. So:

1. **Few tools, shaped around what people want to do**, not around your routes. "Search the menu" is one tool, even if it runs three queries inside.
2. **The description is the instructions.** Say what the tool does, when to use it, what the inputs mean and what comes back, in plain sentences. Models read it closely.
3. **Small, meaningful results.** Every result is read into the model's limited context. Don't return all fifteen fields of every dish; return what helps answer the question, with money in naira for people *and* kobo for exactness.
4. **Errors that say what to do next.** "There's no such dish. Use search_menu to find dish IDs." The model reads errors and tries again; a helpful error is a correct second try.
5. **Typed, limited inputs.** The schema becomes part of what the model sees, and our validation at the door. [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]] never stops applying.

## Seeing who's who
<!-- bite: a3d58e5c-bb59-4d47-9a6a-3803106e8734 -->

![Bayo asks the host, an AI app; its MCP client sends JSON-RPC to Mama Put's MCP server at POST /mcp; the server offers search_menu and get_dish (plus, in Part 2, a resource and a prompt) and every tool calls the same menu service as REST](../../../images/nh-mcp-roles.svg)

## Step 2: the server and a first tool
<!-- bite: b3fda261-3802-4cb0-a6c3-dc2ee2e04b8b -->

`internal/mcpserver/server.go`. (The package is `mcpserver`, not `mcp`, because the SDK's package is already called `mcp` and we import it.)

```go
// Package mcpserver offers Mama Put to AI assistants over the Model Context Protocol.
package mcpserver

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"strings"

	"github.com/modelcontextprotocol/go-sdk/mcp"

	"mamaput/internal/apperr"
	"mamaput/internal/menu"
	"mamaput/internal/money"
)

// Menu is what the MCP tools need from the menu package.
type Menu interface {
	List(ctx context.Context, q menu.ListQuery) (menu.Page, error)
	Get(ctx context.Context, id int64) (menu.Dish, error)
}

type Deps struct {
	Menu      Menu
	PublicURL string // like https://api.mamaput.example, for photo links
	Log       *slog.Logger
}

// New builds the MCP server: its tools, resource and prompt.
func New(d Deps) *mcp.Server {
	s := mcp.NewServer(&mcp.Implementation{Name: "mama-put", Title: "Mama Put", Version: "1.0.0"}, &mcp.ServerOptions{
		Instructions: "Mama Put is a roadside food seller in Lagos. Use these tools to see today's menu and prices. " +
			"Prices are in naira (₦).",
	})
	addMenuTools(s, d)
	addMenuResource(s, d)
	addLunchPrompt(s)
	return s
}

// DishSummary is a dish as the model sees it: what helps answer a question, nothing more.
type DishSummary struct {
	ID        int64  `json:"id"`
	Name      string `json:"name"`
	Price     string `json:"price" jsonschema:"price for people to read, like ₦1,500"`
	PriceKobo int64  `json:"priceKobo" jsonschema:"exact price in kobo (₦1 = 100 kobo)"`
	Available bool   `json:"available" jsonschema:"true if it can be ordered right now"`
}

func summary(d menu.Dish) DishSummary {
	return DishSummary{
		ID:        d.ID,
		Name:      d.Name,
		Price:     naira(d.Price),
		PriceKobo: int64(d.Price),
		Available: d.Available && d.PortionsLeft > 0,
	}
}

// naira writes kobo for people: 150000 → "₦1,500", 250050 → "₦2,500.50".
func naira(k money.Kobo) string {
	whole, kobo := int64(k)/100, int64(k)%100
	s := fmt.Sprint(whole)
	for i := len(s) - 3; i > 0; i -= 3 {
		s = s[:i] + "," + s[i:]
	}
	if kobo != 0 {
		return fmt.Sprintf("₦%s.%02d", s, kobo)
	}
	return "₦" + s
}
```

1. **`mcp.NewServer`** takes who we are (`Implementation`: a name, a title for people, a version) and options. **`Instructions`** is sent to the client when it connects, and many hosts give it to the model: one or two sentences of "what is this server for".
2. **`DishSummary` is the presenter**, a third set of wire types after [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]]' REST ones and [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' protobuf ones. Each door shapes the same `menu.Dish` for its own reader.
3. **`available` combines two columns.** `Available && PortionsLeft > 0`. The model doesn't need to know we have two; it needs to know whether Bayo can have it. Shape results around the question.
4. **The `jsonschema` tag** is a description for the model. Step 3 shows where it goes.

## Step 2: the first tool
<!-- bite: 72a756fd-f409-44b2-a502-5fc4c7b6dbbd -->

`internal/mcpserver/tools.go`:

```go
package mcpserver

import (
	"context"
	"strings"

	"github.com/modelcontextprotocol/go-sdk/mcp"

	"mamaput/internal/menu"
)

type SearchMenuInput struct {
	Search          string `json:"search,omitempty" jsonschema:"part of a dish name, like jollof or rice; leave out to see the whole menu"`
	IncludeFinished bool   `json:"includeFinished,omitempty" jsonschema:"true to also list dishes that have finished for today"`
}

type SearchMenuOutput struct {
	Dishes []DishSummary `json:"dishes"`
}

var (
	no       = false
	readOnly = &mcp.ToolAnnotations{ReadOnlyHint: true, IdempotentHint: true, OpenWorldHint: &no}
)

func addMenuTools(s *mcp.Server, d Deps) {
	mcp.AddTool(s, &mcp.Tool{
		Name:  "search_menu",
		Title: "Search Mama Put's menu",
		Description: "Lists dishes on Mama Put's menu today, with prices. Use this first whenever someone asks " +
			"what's available, what something costs, or wants a dish by name. 'search' matches part of a dish " +
			"name (for example 'rice'). Leave it out to see the whole menu. Returns at most 20 dishes.",
		Annotations: readOnly,
	}, func(ctx context.Context, _ *mcp.CallToolRequest, in SearchMenuInput) (*mcp.CallToolResult, SearchMenuOutput, error) {
		search := strings.TrimSpace(in.Search)
		if len([]rune(search)) > 50 {
			return nil, SearchMenuOutput{}, errSearchTooLong
		}
		q := menu.ListQuery{Search: search, OnlyAvailable: !in.IncludeFinished, Limit: 20}
		page, err := d.Menu.List(ctx, q)
		if err != nil {
			return nil, SearchMenuOutput{}, toolError(ctx, d.Log, err, "")
		}
		out := SearchMenuOutput{Dishes: make([]DishSummary, 0, len(page.Dishes))}
		for _, dish := range page.Dishes {
			out.Dishes = append(out.Dishes, summary(dish))
		}
		return nil, out, nil
	})

	// get_dish comes in step 4
}
```

Piece by piece:

1. **`mcp.AddTool(s, tool, handler)`** is a **generic function**. Look at the handler's type: `func(ctx, *mcp.CallToolRequest, SearchMenuInput) (*mcp.CallToolResult, SearchMenuOutput, error)`. From `SearchMenuInput` and `SearchMenuOutput`, Go works out `AddTool`'s two type parameters by itself, and the SDK uses them to do a lot of work for us (step 3).
2. **The name** is what the model calls: short, `snake_case`, a verb. **`Title`** is for people, in the host's list of tools. **`Description`** is what the model reads to decide whether to call it.
3. **Annotations** are hints for the host. `ReadOnlyHint: true` says "this changes nothing", so a host may let the model call it without asking the person each time. `IdempotentHint: true` says calling it twice is the same as once. `OpenWorldHint: false` says it only touches our own system, not the open internet. They're **hints, not security**: a host may ignore them, and our server must be safe whatever the host does. (`OpenWorldHint` is a `*bool` because "not said" and "false" mean different things in the spec, so we need the address of a `false`: that's what `no` is for.)
4. **`IncludeFinished`, not `OnlyAvailable`.** We want "leave out finished dishes" to be the default. In Go, a `bool` the model didn't send is `false`, so the option is named so that `false` is the default we want. That's simpler than a `*bool` that might be `nil`, and it's a good Go habit everywhere: **choose names whose zero value is the right default.**
5. **The handler calls `d.Menu.List`**, the same menu service with [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]]' cache in front of it. This is the fourth door into the same kitchen, after REST, GraphQL and gRPC.
6. **`return nil, out, nil`.** The first result, `*mcp.CallToolResult`, is for when you want to control the result by hand. Returning `nil` lets the SDK build it from `out`.

## Step 3: what the SDK does with the types
<!-- bite: 557a04b6-2611-49c8-8a33-a1cad47badc3 -->

Because the handler is typed, the SDK does four jobs we'd otherwise write by hand:

1. **It writes the input schema from the struct.** `SearchMenuInput` becomes this JSON Schema, which is exactly what the model sees:

```json
{
  "type": "object",
  "properties": {
    "search": { "type": "string", "description": "part of a dish name, like jollof or rice; leave out to see the whole menu" },
    "includeFinished": { "type": "boolean", "description": "true to also list dishes that have finished for today" }
  },
  "additionalProperties": false
}
```

The `json` tag gives the property's name; `omitempty` makes it optional (no `omitempty`, and it goes in `required`); the `jsonschema` tag becomes its description.

2. **It checks every call against that schema before our handler runs.** A model that sends `"dishId": "abc"` for a number, or leaves out a required field, never reaches our code; it gets back an error saying what was wrong, and usually fixes it on the next try. `additionalProperties: false` refuses arguments we don't know, the same promise as [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]]' `DisallowUnknownFields`.
3. **It writes the output schema** from `SearchMenuOutput`, so the client knows the shape of the answer before it asks.
4. **It sends the result twice**: as `structuredContent` (typed JSON clients can rely on) and as text in `content` (for clients that only show text). The MCP spec asks for both.

The schema checks types, not sense. It can't say "at most 50 characters" from a struct tag, and it can't know a dish ID must be at least 1. So those checks are still ours, in the handler. The schema is the bouncer at the door; the handler still checks the ticket.

(The descriptions in `jsonschema` tags start with a small letter and have no full stop because they're read as labels, like a form's field hints. The tool's `Description` is full sentences, because it's instructions.)

## Step 4: errors the model can use
<!-- bite: 00ca16ec-dc2b-4d9c-98ed-ad13d45870cf -->

This is where Go's MCP SDK needs the most care. When a typed handler returns an error, the SDK doesn't send a protocol error. It sends a normal result with **`isError: true`**, and the error's text as the content. That's right by the spec: the tool ran, it failed, and the model should read why and recover.

It also means **the model reads every word of every error you return.** Return `err` from a failed database query as it is, and the model reads `pgx: connection refused 10.0.0.3:5432`, may repeat it to Bayo, and has learned something about our network. Everything a model sees can end up in front of the person, or be acted on.

So no handler returns a raw error. They go through one function, at the bottom of `server.go`:

```go
// toolError decides what the model may read about an error. The model sees every word.
func toolError(ctx context.Context, log *slog.Logger, err error, hint string) error {
	var appErr *apperr.Error
	if errors.As(err, &appErr) && appErr.Kind != apperr.Internal {
		return errors.New(strings.TrimSpace(appErr.Message + " " + hint))
	}
	log.ErrorContext(ctx, "mcp tool failed", "error", err)
	return errors.New("Something went wrong on Mama Put's side. Try again in a moment.")
}
```

The same split as [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]], [[backend/frameworks/net-http/06-other-ways-to-talk/054-graphql-2|GraphQL 2]]' error presenter and [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]]' `toStatus`: our own errors in plain words; anything unexpected hidden, and logged in full on our side. The `hint` is new, and it's for the model: the next thing to try.

And the errors the handlers make themselves, `internal/mcpserver/errors.go`:

```go
package mcpserver

import "errors"

var (
	errSearchTooLong = errors.New("search must be at most 50 characters. Try one word, like 'rice'.")
	errBadDishID     = errors.New("dishId must be a dish ID from search_menu, like 1.")
)
```

Go's style guide says error strings start with a small letter and have no full stop, because they usually get wrapped into longer messages (`"place order: dish not found"`). These are an exception on purpose: they're never wrapped; they're a whole message for a reader, the model, so they're written as sentences.

## Step 4: the second tool
<!-- bite: e15e3f05-138f-4395-b7ba-771603ea2bcf -->

In `tools.go`:

```go
type GetDishInput struct {
	DishID int64 `json:"dishId" jsonschema:"the dish ID from search_menu, like 1"`
}

type DishDetail struct {
	DishSummary
	Description string `json:"description,omitempty"`
	PhotoURL    string `json:"photoUrl,omitempty" jsonschema:"a link to a photo of the dish, if there is one"`
}

type GetDishOutput struct {
	Dish DishDetail `json:"dish"`
}

// inside addMenuTools:
mcp.AddTool(s, &mcp.Tool{
	Name:  "get_dish",
	Title: "Get one dish",
	Description: "Gets one dish by its ID: its price, description, photo, and whether it's available now. " +
		"Use search_menu first to find the ID.",
	Annotations: readOnly,
}, func(ctx context.Context, _ *mcp.CallToolRequest, in GetDishInput) (*mcp.CallToolResult, GetDishOutput, error) {
	if in.DishID < 1 {
		return nil, GetDishOutput{}, errBadDishID
	}
	dish, err := d.Menu.Get(ctx, in.DishID)
	if err != nil {
		return nil, GetDishOutput{}, toolError(ctx, d.Log, err, "Use search_menu to find dish IDs.")
	}
	out := GetDishOutput{Dish: DishDetail{DishSummary: summary(dish), Description: dish.Description}}
	if dish.PhotoLarge != "" {
		out.Dish.PhotoURL = d.PublicURL + "/photos/" + dish.PhotoLarge
	}
	return nil, out, nil
})
```

`DishDetail` **embeds** `DishSummary`, so it has all of its fields plus two more, and `encoding/json` writes them all at the same level: `{"id":1,"name":"Jollof rice",...,"photoUrl":"..."}`, not a nested `"DishSummary": {...}`. The SDK's schema follows the same rule.

What the model reads, for each kind of mistake (real output from the test in step 8):

```text
{"dishId": 99}     → There's no such dish. Use search_menu to find dish IDs.
{"dishId": 0}      → dishId must be a dish ID from search_menu, like 1.
{"dishId": "abc"}  → validating "arguments": validating root: validating /properties/dishId: type: abc has type "string", want "integer"
{}                 → validating "arguments": validating root: required: missing properties: ["dishId"]
{"dishId": 500}    → Something went wrong on Mama Put's side. Try again in a moment.
```

All five come back with `isError: true`. Ask for dish 99 and the model calls `search_menu` next, which is exactly what we want. The two schema errors are the SDK's own wording; they're about the model's input, not our insides, so they're safe to show. And dish 500, where the fake database failed with an address in its message, shows nothing of it.

## Seeing what the model reads
<!-- bite: 0123663d-1da6-4f0e-b5f5-ba532dc63afb -->

![A call with dishId "abc" is stopped by the schema before the handler runs; our own errors reach the model with a hint (use search_menu); a database failure with an address in its message becomes a plain something-went-wrong for the model and the full error in our log](../../../images/nh-mcp-errors.svg)

## The Go in this lesson
<!-- bite: d7fd526f-b342-4227-b166-bc2ec6d9cda5 -->

1. **`mcp.AddTool(s, tool, handler)`**: a generic function whose two type parameters, the input and output types, are inferred from the handler you pass. You never write `AddTool[SearchMenuInput, SearchMenuOutput]`.
2. **Struct tags as schema**: `json:"search,omitempty"` names a property and makes it optional; `jsonschema:"..."` describes it. One struct is the Go type, the schema the model reads, and the check on the way in.
3. **Zero values as defaults**: `IncludeFinished bool` instead of `OnlyAvailable *bool`, so "not sent" already means what we want.
4. **The address of a constant value, `OpenWorldHint: &no`**: Go can't take `&false` directly, so a variable holds it.
5. **Embedding in a struct for JSON, `DishDetail{DishSummary, ...}`**: the embedded struct's fields are written at the same level, as if declared in `DishDetail` itself.
6. **Returning `nil` for a result the library can build**: `return nil, Out{}, nil` lets the SDK fill in `CallToolResult` from the typed output.
7. **`errors.As` and a hand-made message**: the same check as the error lessons, deciding what a reader may see; here the reader is a model, so our messages are written as whole sentences with a hint for what to try next.
8. **`[]rune(search)`**: counts characters, not bytes. `len("₦")` is 3; `len([]rune("₦"))` is 1 — which is how a 50-character limit counts what a person typed.

## Your project so far
<!-- bite: bf85b367-6000-4240-a01e-c9b44dc52388 -->

```text
mama-put/
├── go.mod                         ← github.com/modelcontextprotocol/go-sdk
└── internal/
    └── mcpserver/                 ← NEW package (the server itself, and HTTP wiring, come in Part 2)
        ├── server.go              ← New (instructions), DishSummary, summary, naira, toolError
        ├── tools.go               ← search_menu and get_dish: typed inputs and outputs, read-only annotations
        └── errors.go              ← messages written for the model
```

Only the new files are shown. Nothing serves them yet — no assistant can reach the tools until Part 2 puts the handler on the mux.

## Common mistakes
<!-- bite: 7c2f4b90-6cd9-48ec-9f48-8f6df463ae3a -->

1. **One tool per REST route.** The model drowns in choices. Shape tools around what people want to do.
2. **Descriptions written for programmers.** "GET dishes by q" means nothing to a model. Say what, when to use it, and what comes back, in sentences.
3. **Returning a raw error from a tool.** The SDK sends its text straight to the model, addresses and all. Every error goes through `toolError`.
4. **Results with every field.** They fill the model's limited context and bury the answer. Return what helps answer the question.
5. **Trusting the schema for everything.** It checks types, not lengths or sense: at most 50 characters, ID at least 1 — those checks are still the handler's.
6. **Trusting annotations as security.** `ReadOnlyHint` is a hint to the host, which may ignore it. A tool must be safe however it's called.

## Check your understanding
<!-- bite: fa54bdf4-43a5-48dd-b472-5a00613510ff -->

Try each one before you open the answer.

1. <!-- q: open id="646ad0f4-7e79-4f5e-b396-8e38b8bdabda" -->
   Why not make one MCP tool for each REST route (`get_v2_menu`, `post_v2_orders`, ...)?

   <details><summary>Answer</summary>

   The reader is a model choosing tools from their names and descriptions, every conversation. Many route-shaped tools make it harder to pick the right one; a few tools shaped around what people want to do ("search the menu") are easier to use well — even if one runs three queries inside.

   </details>

2. <!-- q: open id="dde692bb-8a32-4f2f-b8c6-17a6a223f98f" -->
   A model calls `get_dish` with `{"dishId": "abc"}`. What runs, and what does the model read?

   <details><summary>Answer</summary>

   The SDK checks the arguments against the schema made from `GetDishInput`, sees a string where an integer is required, and returns a tool error (`isError: true`) saying so. Our handler never runs. The model reads the message — about its own input, not our insides — and usually tries again with a number.

   </details>

3. <!-- q: mcq id="483e06ff-5840-4c91-836d-35685a8395ea" -->
   Why does every tool error go through `toolError`, when the SDK would send `err.Error()` by itself?

   - [x] Because the model reads every word and may repeat it to the person; a raw error could contain internals like a database address
   - [ ] Because the SDK refuses to send an error that isn't an `*apperr.Error`
   - [ ] Because Go's `errors` package cannot cross the JSON-RPC boundary
   - [ ] Because tool errors must be `isError: true`, which only `toolError` sets

   <details><summary>Answer</summary>

   The first. `toolError` shows our own `apperr` messages with a hint for what to do next, and replaces everything else with a plain "something went wrong", logging the real error for us. (The SDK sets `isError` itself for any error a handler returns.)

   </details>

4. <!-- q: mcq id="15fd935a-ed13-4ef3-827a-4619a33e0e39" -->
   A model calls `search_menu` and doesn't send `includeFinished` at all. What does the handler see, and why is the option named that way?

   - [x] `false`, so finished dishes are left out — the zero value is the default we want
   - [ ] `nil`, which the handler must check before calling the menu service
   - [ ] A schema error, because the field is required
   - [ ] `true`, because optional booleans default to true in JSON Schema

   <details><summary>Answer</summary>

   `false`: a `bool` the model doesn't send is false in Go. Naming the option `includeFinished` makes "not sent" mean "leave finished dishes out", with no `*bool` and no nil-check. Choose names whose zero value is the right default.

   </details>

5. <!-- q: mcq id="11b8bc5c-101f-4eaa-b1c2-978c51f49019" -->
   Both tools carry `ReadOnlyHint: true`. What does that do — and not do?

   - [x] It tells the host the tool changes nothing, so the host may let the model call it without asking each time; it protects nothing, and a host may ignore it
   - [ ] It makes the tool read-only: the server refuses any state-changing call to it
   - [ ] It hides the tool from hosts that don't support annotations
   - [ ] It stops the model from calling the tool more than once

   <details><summary>Answer</summary>

   It is a hint to the host — "this changes nothing, and calling twice is the same as once" — nothing more. The server must be safe however its tools are called, because a host can ignore every annotation.

   </details>

## Practice
<!-- bite: f620a73c-62c7-4c9c-829e-135b573ba6a9 -->

1. Table-test `naira`: 150000 kobo is "₦1,500", 250050 is "₦2,500.50", 100 is "₦1", 99 is "₦0.99".
2. Test `summary`'s availability rule: a dish `Available` with 0 portions reads unavailable; available with 3 portions reads available; not available with 3 portions reads unavailable.
3. Marshal a `DishDetail` with JSON and check `id`, `description` and `photoUrl` sit at the same level (no nested `"DishSummary"` key), the way the schema will present it.
4. Unit-test `toolError` directly: a `dish-not-found` apperr with the hint comes back as message plus hint; a fake error containing "10.0.0.3" comes back as the plain message, with nothing of the address in it.
5. Test the search length check the way a person would type it: a search of 51 five-naira signs ("₦" is one rune, three bytes) is refused; 50 of them pass the length check.

**Done when** `make test` passes with all five; dish 99's message shape from Step 4 is reproduced by your `toolError` test; and no test shows the model an internal address.

## Before moving on
<!-- bite: 6ef9fd9b-8de1-4d70-90fe-187fcb0b1b2e -->

Two read-only tools exist, described for a model to read, with schemas made from Go structs, inputs checked twice, and errors that say what to do next while hiding everything else. Nothing can reach them yet: there is no HTTP endpoint, no resource, no prompt, and no test through a real client. Part 2 serves the server where an assistant can call it — statelessly, so any copy of the API can answer.

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]. A resource, a prompt with a checked budget, and `/mcp` on our own mux.

## Related
<!-- bite: 9ec65afd-51e1-4deb-a7d7-c87bf7586a42 -->

- [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|Previous: gRPC 2: Errors, Deadlines, Streams and Safe Changes]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-server-2|Next: Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]
- [[backend/frameworks/express/06-other-ways-to-talk/056-mcp-server-1|The same lesson in Express]] — the TypeScript SDK with zod schemas
- [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] — the split between our errors and everything else
- [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]] — why a schema is the start of checking, not the end

## About this lesson
<!-- bite: f74489c8-67be-4283-b651-cf2707222bf5 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Intermediate → Advanced. Lesson 57, part 1 of 2 on building an MCP server, in [[backend/frameworks/net-http/index|net/http]]. Covers hosts, clients and servers, designing tools for a model to read, typed tools with `mcp.AddTool` and schemas made from struct tags, validation before the handler and the checks still left to it, annotations as hints, zero values as defaults, and tool errors that the model reads, decided by one function. Written for Go 1.24 or later and the official MCP Go SDK v1.
- **History:** split from the old lesson *Building an MCP Server* on 2026-12-10 without re-checking; brought to the standard on 2026-12-12. Its resource, prompt, serving and testing questions live in [[backend/frameworks/net-http/06-other-ways-to-talk/058-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]] now.
