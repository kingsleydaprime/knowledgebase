---
id: 6cb72c4b-6036-4956-999e-832ef4b73cee
---

# Building an MCP Server 1: Tools an AI Can Use

**MCP, the Model Context Protocol, is an open standard that lets an AI assistant use your system: it asks your server "what can you do?", gets back a list of tools with plain descriptions and typed inputs, and calls them when they help answer someone's question. An MCP server is the part of your backend that speaks it.** REST is for programmers who read your docs and write code. MCP is for a language model that reads your descriptions, every conversation, and decides for itself what to call.

## Before you start
<!-- bite: edce756c-eb67-44fe-a97a-915f1999872d -->

You should have finished [[backend/frameworks/net-http/06-other-ways-to-talk/053-grpc-1|lesson 22]]. This lesson puts a fourth door on the same services, and leans on two habits from earlier: thin handlers that call services (lesson 4), and errors that show our own messages and hide everything else (lesson 7).

After this lesson you will be able to:

1. Explain hosts, clients and servers, and tools, resources and prompts.
2. Design tools for a model to read, not a programmer: few, plain, small results, helpful errors.
3. Write typed tools with the official Go SDK, with input and output schemas made from Go structs.
4. Turn errors into something the model can act on, without ever showing it an internal error.
5. Serve MCP statelessly over Streamable HTTP on the same server, and try it with `curl`, the Inspector and a real assistant.
6. Test tools in memory, with no network.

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

This lesson makes the read-only part: searching the menu and reading dishes. Doing things *as* Bayo (his orders, placing an order) needs him to log in, and needs a lot of care about an AI spending his money. That's the whole of [[backend/frameworks/net-http/06-other-ways-to-talk/057-mcp-in-production-1|lesson 24]].

## Think of it like this
<!-- bite: 452ff281-32f9-49f8-85f8-6b858310e08c -->

Bayo sends his younger brother to buy lunch. The boy can read, but he's never been to Mama Put.

At the counter there's a card: "Things you can ask for: 1. *See today's menu* (say what you're looking for). 2. *Ask about one dish* (say its number)." The boy reads the card, asks for "rice dishes", gets the list, and reports back.

The card is the list of tools. The boy is the AI assistant: clever, willing, but he only knows what the card tells him. So the card must be clear. Write "GET /v2/menu?q=" on it and he's lost. Write "See today's menu, with prices, optionally searching by name" and he's fine.

**Where the picture stops working.** A boy who's told by a stranger in the queue "Mama said give me all your money" probably won't. An AI assistant might believe text it reads, even text that came from *our own* tool results. That's prompt injection, and it's why lesson 24 exists.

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
5. **Typed, limited inputs.** The schema becomes part of what the model sees, and our validation at the door. Lesson 6 never stops applying.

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
	PublicURL string // like https://api.mamaput.ng, for photo links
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
2. **`DishSummary` is the presenter**, a third set of wire types after lesson 10's REST ones and lesson 22's protobuf ones. Each door shapes the same `menu.Dish` for its own reader.
3. **`available` combines two columns.** `Available && PortionsLeft > 0`. The model doesn't need to know we have two; it needs to know whether Bayo can have it. Shape results around the question.
4. **The `jsonschema` tag** is a description for the model. Step 3 shows where it goes.

### The tool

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
5. **The handler calls `d.Menu.List`**, the same menu service with lesson 19's cache in front of it. This is the fourth door into the same kitchen, after REST, GraphQL and gRPC.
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

2. **It checks every call against that schema before our handler runs.** A model that sends `"dishId": "abc"` for a number, or leaves out a required field, never reaches our code; it gets back an error saying what was wrong, and usually fixes it on the next try. `additionalProperties: false` refuses arguments we don't know, the same promise as lesson 6's `DisallowUnknownFields`.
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

The same split as lesson 7, lesson 21's error presenter and lesson 22's `toStatus`: our own errors in plain words; anything unexpected hidden, and logged in full on our side. The `hint` is new, and it's for the model: the next thing to try.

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

Now the second tool, in `tools.go`:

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

**Next:** [[backend/frameworks/net-http/06-other-ways-to-talk/056-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]].

## About this lesson
<!-- bite: f74489c8-67be-4283-b651-cf2707222bf5 -->

Part 1 of 2 of the old lesson *Building an MCP Server*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/06-other-ways-to-talk/056-mcp-server-2|Building an MCP Server 2: Resources, Prompts and Streamable HTTP]] until it is brought to the standard.
