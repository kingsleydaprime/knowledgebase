---
id: 9a8fbb9c-95f2-410a-b18e-57480345e308
---

# Building an MCP Server 1: Tools an AI Can Use

**MCP, the Model Context Protocol, is an open standard for letting AI assistants use outside systems: a program that speaks it tells the assistant which tools it can call, which resources it can read and which ready-made prompts it can offer, then answers when the assistant calls them.**

## Before you start
<!-- bite: b58c3032-ff0d-4585-b789-d7f2bb42f3fe -->

You should have the REST, GraphQL and gRPC doors from [[backend/frameworks/spring-boot/06-other-ways-to-talk/057-grpc-2|gRPC 2]], all on the same services.

After this lesson you will be able to:

1. Explain what MCP is, who the host, client and server are, and how it differs from a REST API.
2. Design tools for an AI to use: few, clear, and described for a reader who is a language model.
3. Build tools with Spring AI's MCP annotations over the same services, returning errors the model can recover from.

## What MCP is
<!-- bite: 39c9752d-cd37-43e6-b431-f31280d3071b -->

One MCP server works with any assistant that speaks MCP. Build it once, and Mama Put can be used from any host that supports the standard. Tools and their errors come first; a resource, a prompt and the serving transport follow in the next lesson.

## Think of it like this
<!-- bite: a4f0a3b2-a2bf-47bb-bbe3-1094ca2c9a47 -->

Bayo sends his younger brother to buy lunch. The boy can read, but he has never been to Mama Put. At the counter there is a card: “Things you can ask for: 1. See today's menu (say what you are looking for). 2. Ask about one dish (say its number).” The boy reads the card, asks for “rice dishes”, gets the list, and reports back.

The card is the list of tools. The boy is the AI assistant: clever, willing, but he only knows what the card tells him. So the card must be clear. Write “GET /v2/menu?search=” on it and he is lost. Write “See today's menu, with prices, optionally searching by name” and he is fine.

**Where the picture stops working.** A boy told by a stranger in the queue “Mama said give me all your money” probably will not obey. An AI assistant might believe text it reads, even text inside our own tool results. That is prompt injection, and MCP in Production 3 exists because of it.

## Where we stopped
<!-- bite: 3afd33b0-c640-4542-8a83-a63ac3a0c96b -->

Bayo uses an AI assistant for everything. He types: “What's cheap at Mama Put today? Something with rice.” The assistant has no idea. It cannot see our menu, and if it guesses, it will invent dishes.

Telling Bayo “the REST API is at `/v2/menu`” does not help: an assistant does not know our URLs, our query parameters, our response envelope or what `priceNaira` means. Every assistant company would have to write special code for Mama Put, and for every other business in the world. That does not scale.

MCP is the missing standard. The assistant asks any MCP server “what can you do?”, gets back a list of tools with plain descriptions and typed inputs, and calls them. Mama Put describes itself once; every MCP-speaking assistant can use it.

The read-only part comes first: searching the menu and reading dishes. Doing things as Bayo — his orders, placing an order — needs him to log in, and needs great care about an AI spending his money. That is MCP in Production 1 and 2.

## Terms used in MCP
<!-- bite: 17682288-aa3d-4d36-b1a1-1865df6e54ff -->

1. **Host**: This is the AI application the person uses, like a desktop assistant or a code editor.
2. **Client**: This is the part inside the host that talks to one MCP server. One host can have many clients, one per server.
3. **Server**: This is the program offering tools, resources and prompts. Mama Put becomes one.
4. **Tool**: This is a function the AI can decide to call, with a name, a description, typed inputs and a result. Like `search_menu`.
5. **JSON-RPC**: This is the message format MCP uses: small JSON objects with a `method`, `params` and an `id`, and answers with a `result` or an `error`.

## Step 1: MCP is not “another REST API”
<!-- bite: eac52090-fe6f-4efb-ab26-bf0bc4fef995 -->

It is tempting to make one MCP tool per REST endpoint: `get_v2_menu`, `get_v2_menu_by_id`, `post_v2_orders`… Do not. The reader is different.

A REST API is read by programmers, once, who then write code. An MCP server is read by a language model, on every conversation, which decides there and then what to call, from names and descriptions alone. So:

1. **Few tools, shaped around what people want to do**, not around routes. “Search the menu” is one tool, even if it uses the listing machinery inside.
2. **The description is the instructions.** Say what the tool does, when to use it, what the inputs mean and what comes back, in plain sentences. Models read it closely.
3. **Small, meaningful results.** Every result is read into the model's limited context. Return what helps answer the question, with money already formatted for people and exact in kobo.
4. **Errors that say what to do next.** “Dish 99 does not exist. Use search_menu to find dish ids.” The model reads errors and tries again; a helpful error is a correct second try.
5. **Typed, limited inputs.** The schema becomes part of what the model sees, and validation at the door never stops applying — Input Validation 2's rules ride along.

## Worked example 1: route-shaped tools against task-shaped tools
<!-- bite: b81bcd3f-3f36-4ea4-b8c4-5d9298b74435 -->

| The question Bayo asks | Route-shaped tools | Task-shaped tools |
|---|---|---|
| “What rice dishes are cheap today?” | Choose among `get_v2_menu`, `get_menu_by_id`, `get_menu_specials` and guess the filter words | `search_menu` with `search: "rice"` — one obvious door, prices in the answer |
| “Is the jollof ready to order?” | Find which of several menu routes knows availability | `get_dish` — one dish, its availability combined for the answer |

The model chooses between near-duplicates badly and between two distinct tasks well. Tool count is a design budget: every tool added is a choice the model can get wrong on every conversation.

## Seeing who is who
<!-- bite: eb771099-b064-4ad1-b3ba-70c834127fcf -->

The roles from the terms list, with Bayo's question going through them.

![Who is who in MCP: Bayo asks the host, an AI app where the model chooses tools; its MCP client sends JSON-RPC tools list and tools call to Mama Put MCP server tools, every tool calls the same menu service as REST, and results return as text and structured data.](../../../images/sb10-mcp-roles.svg)

## Step 2: a first tool — the annotation starter, decided aloud
<!-- bite: fca9b137-0ed1-4484-aae3-ce76a5815926 -->

Two shapes offer themselves for building the server in Spring, and the choice is made in the open:

1. **Spring AI's annotation starter** (chosen here). Tools are methods on ordinary `@Service` beans, marked `@McpTool`; the starter scans them, publishes their names, descriptions and parameter types, and owns the server's lifecycle and transport. A tool method is a plain Java method — compiler-checked, unit-testable with a fake service and no protocol machinery in the test.
2. **The low-level SDK server factory**, the Express original's shape: build a server object in code, register each tool with its definition object and handler function, connect a transport by hand. It controls everything and checks nothing at compile time — a mistyped handler signature is a runtime discovery. Rejected: Boot's whole bargain in this subject is that the framework owns protocol plumbing while our beans own behaviour, the same bargain GraphQL's starter struck in GraphQL 1.

The return shape is decided in the same breath. Tool methods return `CallToolResult` values built by one helper — text content the model reads, structured content the client can rely on, and an `isError` flag for failures. Returning records and letting the framework convert them is the named alternative, rejected for two reasons: the error shape then belongs to the framework instead of to the split in Step 3, and sending both text and structured forms of one answer needs a place that owns both.

```xml
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-mcp-server-webmvc</artifactId>
    <version>${spring-ai.version}</version>
</dependency>
```

(with `<spring-ai.version>` pinned among the project's properties, in the open like every other version this subject pins — Boot's BOM does not govern Spring AI.) The server's name and version are two properties; the transport protocol and stateless mode are configured when serving is examined in the next lesson:

```properties
spring.ai.mcp.server.name=mama-put
spring.ai.mcp.server.version=1.0.0
```

**The audit consequence, derived now.** The starter registers a framework-held endpoint, `POST /mcp`, inside `RequestMappingHandlerMapping`'s inventory — the route audit would flag it unclassified unless the framework-held set grows it, exactly as `POST /graphql` joined in GraphQL 1. The operations pin, which counts springdoc-documented operations, does not move: the MCP endpoint's body is engine-produced JSON-RPC with no `@Operation` contract for springdoc to emit, so **58 + 0 = 58** API operations, while the handler inventory grows 59 → **60** mappings. Both numbers are stated because they measure different things. No migration: read-only tools over existing tables need no schema, so V018 remains the last until identity columns are derived in MCP in Production 1.

The result helper first (`mcp/McpResults.java`) — the dual answer and the error split in one place:

```java
package com.mamaput.mamaput.mcp;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.shared.ApiException;
import io.modelcontextprotocol.spec.McpSchema.CallToolResult;
import io.modelcontextprotocol.spec.McpSchema.TextContent;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;
import org.springframework.stereotype.Component;

@Component
public class McpResults {

    private static final Logger LOGGER = System.getLogger(McpResults.class.getName());

    private final ObjectMapper mapper;

    public McpResults(ObjectMapper mapper) {
        this.mapper = mapper;
    }

    public CallToolResult success(Map<String, Object> structured) {
        return CallToolResult.builder()
                .content(List.of(new TextContent(toJson(structured))))
                .structuredContent(structured)
                .isError(false)
                .build();
    }

    public CallToolResult error(String text) {
        return CallToolResult.builder()
                .content(List.of(new TextContent(text)))
                .isError(true)
                .build();
    }

    /** Our errors in plain words, with a hint appended; anything unexpected hidden and logged whole. */
    public CallToolResult safely(Supplier<CallToolResult> work, String hint) {
        try {
            return work.get();
        } catch (ApiException ex) {
            return error(ex.getMessage() + hint);
        } catch (RuntimeException ex) {
            LOGGER.log(Level.WARNING, "MCP tool failed ({0}): {1}",
                    ex.getClass().getSimpleName(), ex.getMessage());
            return error("Something went wrong on Mama Put's side. Try again in a moment.");
        }
    }

    private String toJson(Map<String, Object> structured) {
        try {
            return mapper.writeValueAsString(structured);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("tool result would not serialise", ex);
        }
    }
}
```

The summary shape and the first tool (`mcp/MenuMcpTools.java`) — note whose questions the fields answer. `available` combines the stored flag with a non-empty pot, because the model needs to know whether Bayo can have the dish, not how the kitchen stores it:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.shared.Page;
import io.modelcontextprotocol.spec.McpSchema.CallToolResult;
import java.util.List;
import java.util.Map;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.ai.mcp.annotation.McpToolParam;
import org.springframework.stereotype.Service;

@Service
public class MenuMcpTools {

    /** What a model needs about a dish: the price for people, the exact kobo, and whether it can be had. */
    public record DishSummary(String id, String name, String price, long priceKobo, boolean available) {

        static DishSummary of(Dish dish) {
            return new DishSummary(
                    String.valueOf(dish.id()),
                    dish.name(),
                    "₦" + String.format(java.util.Locale.ROOT, "%,d", dish.priceNaira()),
                    dish.priceNaira() * 100L,
                    dish.available() && dish.portionsLeft() > 0);
        }
    }

    private final MenuService menu;
    private final McpResults results;

    public MenuMcpTools(MenuService menu, McpResults results) {
        this.menu = menu;
        this.results = results;
    }

    @McpTool(name = "search_menu", description =
            "Lists dishes on Mama Put's menu today, with prices. Use this first whenever someone asks "
            + "what is available, what something costs, or wants a dish by name. The search input matches "
            + "part of a dish name (for example 'rice'). Leave it out to see the whole menu. "
            + "Returns at most 20 dishes.")
    public CallToolResult searchMenu(
            @McpToolParam(description = "Part of a dish name, like 'jollof' or 'rice'. Leave out for the whole menu.")
            String search,
            @McpToolParam(description = "If true, leave out dishes that have finished for today.")
            Boolean onlyAvailable) {
        boolean availableOnly = onlyAvailable == null || onlyAvailable;
        return results.safely(() -> {
            Page<Dish> page = menu.list(ListMenuQuery.of(
                    1, 20, availableOnly ? Boolean.TRUE : null, null, null, search, null, null));
            List<DishSummary> dishes = page.items().stream().map(DishSummary::of).toList();
            return results.success(Map.of("dishes", dishes));
        }, "");
    }
}
```

Piece by piece:

1. **`@McpTool(name, description)`** — the name is what the model calls: short, `snake_case`, a verb. The description is what the model reads; it contains the when-to-use guidance a REST javadoc never needs.
2. **`@McpToolParam(description)`** — each parameter's description lands in the schema the model reads. The parameter is boxed `Boolean` so “left out” is distinguishable and defaults to available-only in the handler.
3. **The handler calls `menu.list`** — the same cached service read REST's menu routes call, through `ListMenuQuery.of`'s allow-lists. The sixth door into the same kitchen.
4. **The 20 cap is in the query**, not hoped for: the tool asks for one page of 20 and the service answers one page. Small results are a correctness property for a model reader, not a courtesy.

## Step 3: errors the model can use
<!-- bite: 139e5209-52b8-4fb6-8a3f-c687069345ea -->

An error in a tool is part of the conversation: the model should see it and recover. `safely` above is Errors and Structured Responses 2's split at this door — our `ApiException`s in plain words with a recovery hint appended, anything unexpected hidden behind a calm sentence and logged in full on our side. A model must never see a stack trace or a database error: everything it sees may be repeated to the person, or acted on.

The second tool adds the door check the schema cannot state — an id pattern — and the hint that makes the next call right:

```java
    /** One dish with its photo address, for the model to show or describe. */
    public record DishDetail(String id, String name, String price, long priceKobo,
                             boolean available, String photoUrl) {

        static DishDetail of(Dish dish) {
            DishSummary summary = DishSummary.of(dish);
            return new DishDetail(summary.id(), summary.name(), summary.price(),
                    summary.priceKobo(), summary.available(),
                    dish.photo() == null ? null : "/photos/" + dish.photo());
        }
    }

    @McpTool(name = "get_dish", description =
            "Gets one dish by its id, including whether it is available now. "
            + "Use search_menu first to find the id.")
    public CallToolResult getDish(
            @McpToolParam(description = "The dish id from search_menu, like '1'.")
            String dishId) {
        if (dishId == null || !dishId.matches("^\\d{1,18}$")) {
            return results.error("Dish id \"" + dishId + "\" is not a valid id. "
                    + "Use search_menu to find dish ids.");
        }
        return results.safely(() -> {
            DishDetail dish = DishDetail.of(menu.getOrThrow(Long.parseLong(dishId)));
            return results.success(Map.of("dish", dish));
        }, " Use search_menu to find dish ids.");
    }
```

One divergence from the Express original, pinned: there, a zod input schema refused a malformed id before the handler ran. The Spring AI annotations describe parameters but do not validate patterns, so the regex lives in the handler, as the gRPC door check does — the same rule, worn by the door that can enforce it. A JSON number sent for `dishId` never arrives either: the framework refuses the type mismatch against the declared `String` parameter before the method runs.

Ask for dish 99 and the model reads: “Dish 99 was not found. Use search_menu to find dish ids.” (`DishNotFoundException`'s message plus the hint.) It calls `search_menu` next, which is exactly what is wanted.

## Worked example 2: the wrong id, recovered
<!-- bite: 637bd29d-c163-4852-b9bd-f8ed6e10d3a8 -->

| Step | What happens | Where it lives |
|---|---|---|
| The model calls `get_dish` with `"99"` | The door regex passes — 99 is well-formed | `MenuMcpTools.getDish` |
| The service refuses | `DishNotFoundException`: “Dish 99 was not found.” | `MenuService.getOrThrow` |
| The tool answers | `isError: true`, message plus “Use search_menu to find dish ids.” | `McpResults.safely` |
| The model recovers | `search_menu` with `search: "rice"` returns dish 1; `get_dish` with `"1"` succeeds | the model's next choice, guided by the hint |

And the money in a summary, traced once: jollof at ₦1,500 stored becomes `price` “₦1,500” for people reading over the model's shoulder, and `priceKobo` 150000 for exactness — both from the one stored integer, formatted in `DishSummary.of`. A dish flagged available with 0 portions answers `available: false`: the combined answer, not the raw column.

## Seeing the recovery
<!-- bite: 8d45ae57-eac0-444c-8958-b585b977c327 -->

The wrong-id walk from Worked example 2.

![An error the model can act on: get_dish for dish 99 answers isError with the dish missing and the instruction to use search_menu, the model searches by name, and the right dish id comes back on the second try.](../../../images/sb10-tool-recovery.svg)

## Step 4: testing the tools as plain methods
<!-- bite: 9e90b0fb-52c4-476b-93ea-3a36b0977b62 -->

The annotation shape pays its testing dividend here: tool methods are ordinary methods, so the hand-fake discipline from Testing 1 covers them with no protocol machinery:

1. **Search**: a fake `MenuService` returning a page with jollof (1500 naira, portions 40) and a finished dish (portions 0) — `searchMenu("rice", true)` answers structured `dishes[0].price` “₦1,500”, `priceKobo` 150000, `available` true; `dishes[1].available` false despite its flag.
2. **Recovery**: `getDish("99")` over a fake that throws `DishNotFoundException` answers `isError` true with text naming `search_menu`; `getDish("abc")` answers the valid-id error and the fake is never called.
3. **Masking**: a fake throwing `IllegalStateException` with a database-flavoured message answers the calm generic text — the fake's message appears nowhere in the result.
4. **The tool list audit**: reflect over `MenuMcpTools` and assert every `@McpTool` has a name in `snake_case`, a description of at least 40 characters, and every parameter a `@McpToolParam` description. Descriptions are the user interface at this door; the audit is its contract test.

And a different kind of test, by hand: give a real model the tool list and ten questions a customer might ask. Does it pick the right tool with the right arguments? If not, the description needs work. That check belongs to trying the served endpoint, next lesson.

## The Java, step by step
<!-- bite: 55928b50-2375-4310-8bb6-cb17f8cdf020 -->

1. **`@McpTool` / `@McpToolParam` on a `@Service` bean**: The starter scans annotated methods and builds the published tool definitions from the annotations — name and description from `@McpTool`, each parameter's type and description from the method signature and `@McpToolParam`. The bean is a normal singleton; nothing per-request lives on it yet, because nothing per-request is known yet — identity arrives in MCP in Production 1, and the shape it must take there is already visible as a constraint on this design.
2. **`CallToolResult.builder().content(...).structuredContent(...).isError(...)`**: One builder owns the three things a tool answer can be — text for the model's context, structured data for clients that parse, and the error flag that tells the host the tool ran and failed. Sending both text and structured forms is deliberate: text-only clients and parsing clients are both real.
3. **`Supplier<CallToolResult>` in `safely`**: The work is a lambda the helper invokes inside its `try`. Java lambdas capture the effectively-final locals they use, which is all a tool body needs; the generic-generics ceremony the TypeScript original needed does not exist here because every tool returns the same result type.
4. **`Map.of("dishes", dishes)` as structured content**: Structured content is a JSON object; a one-entry map is the honest spelling, and the records inside serialise by component name through the same Jackson the REST door uses.
5. **Boxed `Boolean onlyAvailable`**: `null` means “the model left it out”, which the handler defaults to available-only. A primitive `boolean` would make omitted and false indistinguishable and silently flip the default.

## Your project so far
<!-- bite: 0c66b309-9d6a-4808-a2d0-0c1ce1cbddb7 -->

```text
mama-put/
├── pom.xml                                  ← + spring-ai-starter-mcp-server-webmvc (pinned version)
├── src/main/resources/
│   └── application.properties               ← + spring.ai.mcp.server name/version
└── src/main/java/com/mamaput/mamaput/
    └── mcp/
        ├── McpResults.java                  ← NEW: success/error/safely over CallToolResult
        └── MenuMcpTools.java                ← NEW: search_menu, get_dish over MenuService
```

Only the new files are shown. The starter also puts a framework-held `POST /mcp` handler on the audit inventory (59 → 60, derived in Step 2); serving behaviour, sessions and the resource and prompt are examined next. No migration: V018 remains last.

## Common pitfalls
<!-- bite: 795c43e7-a1c4-4708-8eb5-13832c96fa19 -->

1. **One tool per endpoint.** The model drowns in choices. Shape tools around what people want to do.
2. **Descriptions for programmers.** “GET menu with filters.” The model needs when to use it and what the inputs mean.
3. **Huge results.** Every byte goes into the model's context. Return what answers the question, capped in the query.
4. **Throwing raw errors.** Database text reaches the model, and maybe the person. Return `isError` with plain words and a next step.
5. **Business rules in tool handlers.** Then MCP disagrees with REST. Call the services; keep conversion and door checks in the tool.
6. **Treating annotations as security.** A description saying “read-only” restrains nothing. What keeps a tool read-only is that its handler only calls read-only service methods.

## Check your understanding
<!-- bite: f50748b9-ba63-4d42-ab7f-fe308a1a2431 -->

Try each one before you open the answer.

1. <!-- q: open id="b8a9de29" -->
   Why not make one MCP tool for every REST route?

   <details><summary>Answer</summary>

   The reader is a language model choosing on the spot from names and descriptions. Dozens of route-shaped tools make it guess between near-duplicates. A few tools shaped around what people want are easier to choose correctly.

   </details>

2. <!-- q: mcq id="7cc8fd57" -->
   A model calls `get_dish` with `dishId: "abc"`. What happens in the Spring shape?

   - [x] The handler's regex refuses it with an `isError` result naming `search_menu`; the service is never called
   - [ ] The schema refuses it before the handler, as zod did in the Express shape
   - [ ] The service throws a validation error at HTTP 400
   - [ ] The menu comes back unfiltered

   <details><summary>Answer</summary>

   Spring AI's annotations describe parameters without validating patterns, so the door check lives in the handler. The refusal is a tool error the model can act on, not a transport error.

   </details>

3. <!-- q: open id="8567f21b" -->
   Why does `get_dish`'s not-found error mention `search_menu`?

   <details><summary>Answer</summary>

   The model reads tool errors and decides what to do next. Telling it how to recover — find the id with `search_menu` — makes its next call likely to be right.

   </details>

4. <!-- q: mcq id="cbff69a7" -->
   `search_menu` is described as listing today's menu. Does a description stop it from changing anything if misused?

   - [ ] Yes; the starter blocks writes from read tools
   - [x] No; descriptions guide the model, and the handler calling only read methods is what keeps it read-only
   - [ ] Yes; hosts refuse to send writes to read tools
   - [ ] Only for GET-shaped tools

   <details><summary>Answer</summary>

   Descriptions are guidance for a model and a host, not enforcement. What makes the tool safe is the code: it calls `menu.list` and nothing that writes.

   </details>

5. <!-- q: gap id="f1f0450b" answers="RPC|rpc" -->
   MCP messages are small JSON objects with a `method`, `params` and an `id`, in the format called JSON-___.

   <details><summary>Answer</summary>

   JSON-RPC.

   </details>

6. <!-- q: open id="d6b831c8" -->
   The MCP starter adds `POST /mcp`. By how much do the operations pin and the audit inventory move?

   <details><summary>Answer</summary>

   Pin 58 + 0 = 58: the endpoint is framework-held like `POST /graphql`, with no springdoc operation. Inventory 59 → 60 mappings, because the audit now lists the framework handler explicitly alongside the operations.

   </details>

## Check your understanding: worked problems
<!-- bite: 9f0e5bd9-9bae-417d-b606-7d5fcd94db00 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="ac98d09e" answer="20" -->
   The menu holds 80 dishes and `search_menu` is called with no search text. At most how many dishes does the tool return?

   <details><summary>Answer</summary>

   **20** — the tool asks `ListMenuQuery` for one page of 20. The cap is in the query the handler builds, not in trimming afterwards.

   </details>

2. <!-- q: exact id="c6ba2015" answer="250000" -->
   A dish's stored `priceNaira` is 2500. What `priceKobo` does its summary carry?

   <details><summary>Answer</summary>

   2500 × 100 = **250000** kobo, beside the display price “₦2,500”. Both come from the one stored integer in `DishSummary.of`.

   </details>

3. <!-- q: mcq id="ef690d29" -->
   A dish is flagged `available = true` with `portionsLeft = 0`. What does `DishSummary.available` answer?

   - [x] false — the summary combines flag and pot: `available && portionsLeft > 0`
   - [ ] true — the stored flag is what the summary reports
   - [ ] null — zero portions means the field is absent
   - [ ] An error result

   <details><summary>Answer</summary>

   `false`. The model needs to know whether Bayo can have the dish, so the summary answers the combined question, not the raw column.

   </details>

4. <!-- q: mcq id="9590c149" -->
   `get_dish` is called with `"99"` and `search_menu` exists as described. What is the model's most likely recovery, and who made it likely?

   - [x] Call `search_menu`, then `get_dish` with a real id — the error's hint made the recovery the obvious next step
   - [ ] Invent a price and answer the person
   - [ ] Retry `get_dish` with `"99"` until it works
   - [ ] The host blocks the call and asks the person to browse manually

   <details><summary>Answer</summary>

   The error text ends “Use search_menu to find dish ids.”, so the model's next tool call is the search. Recovery was designed into the error, not left to luck.

   </details>

## Practice
<!-- bite: 9c212f69-b424-4824-afc0-cebec431f003 -->

1. Add the starter and the two tool methods; run the Step 4 method tests over a fake `MenuService`.
2. Write the tool-list audit from Step 4 as a test over the annotations.
3. Decide honestly whether a `cheapest_dishes` tool earns its place beside `search_menu`, and write the reason in a comment on the bean.

**Done when** the method tests pass, `get_dish` with a made-up id answers `isError` text naming `search_menu`, a result's `price` reads “₦1,500” beside `priceKobo` 150000, and the audit inventory lists `POST /mcp` as framework-held at 60.

## Tradeoffs and limits
<!-- bite: 4fd9b8cc-861f-425d-b4f6-3ba1903c9bec -->

- **Descriptions are a user interface with no compiler.** The audit test bounds their presence and length, not their clarity. The ten-questions check with a real model is the only honest test of a description, and it belongs to the served endpoint next lesson.
- **One helper owns every tool answer.** `McpResults` makes the text/structured/error split uniform, at the cost of tools returning maps rather than typed results. The uniformity is the point: a future tool cannot forget the error shape by accident.
- **Tools are singletons with no person attached — yet.** Identity-per-request cannot ride on a shared bean as a field. The next part solves it through the request, and the constraint is worth seeing early: nothing per-caller may be stored on `MenuMcpTools`.

## Before moving on
<!-- bite: 0750f40c-c82f-4c0f-bd47-088c147e6678 -->

Mama Put now has two tools an AI can choose and use, described for a model, over the same services as every other door, with errors that help the model recover.

But no assistant can reach them deliberately: there is no resource or prompt, the serving transport has not been examined, and no real model has been watched choosing tools.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/059-mcp-server-2|Building an MCP Server 2]]. A resource and a prompt, a stateless `/mcp` endpoint, trying it with real assistants, and tests.

## Related
<!-- bite: 6ceed165-31f5-4a7c-87fa-0164ac3422d6 -->

- [[backend/frameworks/spring-boot/06-other-ways-to-talk/057-grpc-2|Previous: gRPC 2]]
- [[ai-engineering/index|AI Engineering]]: how the assistants on the other side use tools

## About this lesson
<!-- bite: 6843e118-27c3-4f10-84ba-b958ccd6f306 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/06-other-ways-to-talk/056-mcp-server-1|Building an MCP Server 1: Tools an AI Can Use]]. Written from that lesson in Spring idiom (Spring AI's `@McpTool`/`@McpToolParam` annotations on a `@Service` bean, argued aloud against the sibling's low-level server factory and against returning records for framework conversion — one `McpResults` helper owning text content, structured content and the `isError` flag; the id pattern enforced in the handler where zod enforced it in the schema, pinned as the divergence; `ListMenuQuery.of` behind `search_menu` with the 20 cap inside the query; `DishSummary` combining flag and portions into the model's `available`), against the post-gRPC-2 state (pin stays 58 = 15 public + 10 login + 33 permission; audit inventory 59 → 60 via the framework-held `POST /mcp`, derived in-lesson; no migration — V018 remains last), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring/Spring AI/MCP stubs with the local Java 21, and the money formatting (₦1,500 beside 150000), the available combination and the 20 cap were modelled in the batch diagram script (`scripts/diagrams/spring_batch10.py`, asserted before drawing) — but no Maven resolution, no MCP tool list, no tool call and no model choice was observed, there being no Spring AI jars locally and no network installs; annotation scanning, `CallToolResult` builder and structured-content shapes, parameter-type refusal behaviour, and the starter's endpoint registration head this batch's live-check list (LIVE 169). Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 58, part 1 of 2 on MCP servers, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what MCP is (host, client, server, tools, resources, prompts), designing tools for a model, Spring AI MCP annotations, dual text and structured results, and errors returned with `isError`.
