---
id: 9a8fbb9c-95f2-410a-b18e-57480345e308
---

# Building an MCP Server 1: Tools an AI Can Use

**With MCP, an AI assistant can use your app: it asks which tools you have, reads what they're for, and calls the one it needs.**

## Before you start
<!-- bite: b58c3032-ff0d-4585-b789-d7f2bb42f3fe -->

You should have the REST, GraphQL and gRPC doors from [[backend/frameworks/spring-boot/06-other-ways-to-talk/057-grpc-2|gRPC 2]]. For trying it out, you need Node.js.

After this lesson you will be able to:

1. Say what MCP is, and why an AI needs something else than your REST API.
2. Write tools for an AI, and describe them so that it picks the right one.
3. Answer with errors that help the AI, and give away nothing.

## What MCP is
<!-- bite: 39c9752d-cd37-43e6-b431-f31280d3071b -->

Bayo asks his AI assistant: "What's cheap at Mama Put today? Something with rice."

The assistant has no idea. It can't see our menu. And if it guesses, it invents a dish.

Couldn't it use our REST API? It doesn't know our addresses. Somebody would have to write a piece of code for Mama Put, then one for the next restaurant, and that in every assistant there is.

So there's one way for all of them: the **Model Context Protocol (MCP)**. You build one MCP server, and every assistant that speaks MCP can use it.

## Think of it like this
<!-- bite: a4f0a3b2-a2bf-47bb-bbe3-1094ca2c9a47 -->

Bayo sends his little brother to Mama Put. The boy can read, but he's never been there. On the counter there's a card:

> You can ask for: 1. Today's menu. Say what you're looking for. 2. One dish. Say its number.

The boy reads the card, asks for "rice", and comes home with the answer.

The boy is the AI, and the card is our list of tools. If the card says `GET /v2/menu?q=`, he's lost. If it says "today's menu, with prices", he's fine.

**Where the picture stops working.** The boy gets to know the place. The AI doesn't: in the next chat, it reads the card again as if for the first time.

## Terms used in MCP
<!-- bite: 17682288-aa3d-4d36-b1a1-1865df6e54ff -->

1. **Host**: The program that Bayo uses, with the AI in it. We also say "assistant".
2. **MCP client**: The part of the host that talks to one MCP server.
3. **MCP server**: The program with the tools. That's us.
4. **Tool**: Something the AI may call, with a name, a description and inputs. Like `search_menu`.
5. **JSON-RPC**: How the messages look: JSON with a `method`, `params` and an `id`.

![Bayo asks his assistant for something with rice. The AI chooses the tool search_menu. The assistant sends the call to our app, and MenuTools asks the same MenuService as REST does. The answer goes back the same way.](../../../images/sb10-mcp-roles.svg)

## Step 1: not one tool for each route
<!-- bite: eac52090-fe6f-4efb-ab26-bf0bc4fef995 -->

We have 56 routes. Do we make 56 tools? No.

A programmer reads your API once, and then writes code. The AI reads your list in every chat, and decides on the spot. With 56 tools that look alike, it picks the wrong one. So:

1. **Few tools**, made for what people want. "Search the menu" is one tool.
2. **The description is for the AI.** Say what the tool does, and when to use it.
3. **Short answers.** The AI has to read all of it, and somebody pays for each word.
4. **Errors that say what to do next.**

| Bayo asks | With a tool for each route | With tools for people's wishes |
|---|---|---|
| "Something with rice?" | `get_v1_menu`, `get_v2_menu` or `get_menu_specials`? | `search_menu` with "rice" |
| "Can I have the jollof now?" | which one tells me that? | `get_dish` with 1 |

## Step 2: the starter
<!-- bite: fca9b137-0ed1-4484-aae3-ce76a5815926 -->

In `pom.xml`:

```xml
<dependency>
    <groupId>org.springframework.ai</groupId>
    <artifactId>spring-ai-starter-mcp-server-webmvc</artifactId>
    <version>2.1.1</version>
</dependency>
```

It comes from Spring AI. That's a project of its own, so Spring Boot doesn't know the version, and we write it down.

At the end of `application.properties`:

```properties
spring.ai.mcp.server.name=mama-put
spring.ai.mcp.server.version=1.0.0
spring.ai.mcp.server.protocol=MODERN
```

`MODERN` is the version of MCP from 28 July 2026. The next lesson says what's different there.

And the worker answers no calls, so in `application-worker.properties`:

```properties
spring.ai.mcp.server.enabled=false
```

That gives us one new address, `/mcp`. All messages go there.

## Step 3: what does the AI need to know?
<!-- bite: 8a3ce480-04f7-49f9-aba4-569d8a2e732b -->

Our `Dish` says `priceNaira: 1500`, `available: true` and `portionsLeft: 0`. A person in our kitchen understands that. An AI may tell Bayo "yes, there's jollof", because it says `available`.

So it gets its own kind of dish, `mcp/DishForAi.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.menu.Dish;
import java.util.Locale;

/** What an AI needs to know about a dish. The price is written the way people read it. */
public record DishForAi(long id, String name, String price, boolean available) {

    static DishForAi of(Dish dish) {
        return new DishForAi(dish.id(), dish.name(),
                String.format(Locale.ROOT, "₦%,d", dish.priceNaira()),
                dish.available() && dish.portionsLeft() > 0);
    }
}
```

1. **The price is a text**, `₦1,500`. So nobody has to guess if it's naira or kobo.
2. **`available` is the real answer.** Mama sells it, and there's still some in the pot.
3. **How many plates are left** isn't in there. That's only for the kitchen, as always.

And `mcp/FoundDishes.java`:

```java
package com.mamaput.mamaput.mcp;

import java.util.List;

/** The dishes, and how many fit the search in all. So the AI can tell that there are more. */
public record FoundDishes(long found, List<DishForAi> dishes) { }
```

If 80 dishes fit and we send 20, the AI should know that. Otherwise it says "that's all they have".

## Step 4: two tools
<!-- bite: 146a6c0b-4420-4869-9ea7-a37a02e4634a -->

`mcp/MenuTools.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.menu.BadListQueryException;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.shared.Page;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.ai.mcp.annotation.McpToolParam;
import org.springframework.stereotype.Component;

/** The menu for AI assistants. The descriptions are for the AI: it chooses a tool by reading them. */
@Component
public class MenuTools {

    private static final int MOST = 20;
    private static final int LONGEST_SEARCH = 50;

    private final MenuService menu;
    private final ToolAnswers answers;

    public MenuTools(MenuService menu, ToolAnswers answers) {
        this.menu = menu;
        this.answers = answers;
    }

    @McpTool(name = "search_menu", title = "Search the menu",
            description = """
                    Shows the dishes on Mama Put's menu today, with their prices. Use it when somebody asks \
                    what there is, what something costs, or for a dish by its name. \
                    It returns 20 dishes at most; "found" says how many there are in all.""",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, openWorldHint = false))
    public CallToolResult searchMenu(
            @McpToolParam(required = false, description = """
                    A part of the dish's name, like "rice". Leave it out to see the whole menu.""")
            String search) {
        return answers.answer("Try a shorter one.", () -> {
            if (search != null && search.length() > LONGEST_SEARCH) {
                throw new BadListQueryException("The search can have 50 letters at most.");
            }
            Page<Dish> page = menu.list(ListMenuQuery.of(1, MOST, null, null, null, search, null, null));
            return new FoundDishes(page.total(), page.items().stream().map(DishForAi::of).toList());
        });
    }

    @McpTool(name = "get_dish", title = "Look at one dish",
            description = "Shows one dish: its price, and whether you can have it now. It needs the id from search_menu.",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, openWorldHint = false))
    public CallToolResult getDish(@McpToolParam(description = "The dish's id, like 1.") long id) {
        return answers.answer("Use search_menu to find the right id.", () -> DishForAi.of(menu.show(id)));
    }
}
```

1. **`@McpTool`** makes a method a tool. The name is short, and it says what it does.
2. **`description`** is all that the AI knows. Look at the second one: "It needs the id from search_menu." Now it knows the order.
3. **`@McpToolParam`** describes an input. `required = false` means that it can be left out. If you don't write it, it's required.
4. **`readOnlyHint = true`** tells the assistant that this tool changes nothing. Some assistants ask the person before each call, but not for these. If you don't write it, it's `false`. And it's only a hint: it doesn't stop your code from changing something.
5. **20 dishes at most, and 50 letters at most.** REST has the same limit for the letters. Nothing checks it here if you don't.
6. **`menu.list` and `menu.show`** are the old methods. There are no new rules here.

You also see that nothing checks if `id` is a number. The starter does that, before our method is called.

## Step 5: errors the AI can use
<!-- bite: 139e5209-52b8-4fb6-8a3f-c687069345ea -->

Now comes the dangerous part. What happens if our code throws an exception? We tried it, without `ToolAnswers`, with a mistake that had a password in its message:

```json
{"content": [{"type": "text", "text": "password=hunter2 for table dishes\npassword=hunter2 for table dishes"}], "isError": true}
```

The whole message goes to the AI. And the AI may well read it out to Bayo.

That's why every tool answers through one class, `mcp/ToolAnswers.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import io.modelcontextprotocol.modern.McpSchema.TextContent;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import tools.jackson.databind.json.JsonMapper;

/** Every tool answers through here, so that no exception of ours ever reaches the AI by itself. */
@Component
public class ToolAnswers {

    private static final Logger LOG = LoggerFactory.getLogger(ToolAnswers.class);

    private final JsonMapper json;

    public ToolAnswers(JsonMapper json) {
        this.json = json;
    }

    /** The result as JSON. If the work fails: what's wrong, and the hint, which says what to do next. */
    public CallToolResult answer(String hint, Supplier<?> work) {
        try {
            return text(json.writeValueAsString(work.get()), false);
        } catch (ApiException ex) {
            return text(ex.getMessage() + " " + hint, true);
        } catch (RuntimeException ex) {
            LOG.error("a tool failed", ex);
            return text("Something went wrong at Mama Put. Tell the person, and don't try again now.", true);
        }
    }

    private static CallToolResult text(String text, boolean error) {
        return CallToolResult.builder().addContent(TextContent.builder(text).build()).isError(error).build();
    }
}
```

1. **Our own exceptions** were written for people. The AI gets them, and a hint about what to do next.
2. **Everything else** is our mistake. We read it in the log, and the AI only hears that something went wrong. "Don't try again now" is there because an AI likes to try again. And again.
3. **`isError(true)`** tells the assistant that it didn't work. An error is still an answer, so HTTP says 200.

## Worked example: the wrong dish
<!-- bite: 637bd29d-c163-4852-b9bd-f8ed6e10d3a8 -->

The AI made up the number 99:

1. It calls `get_dish` with 99.
2. It gets: "Dish 99 was not found. Use search_menu to find the right id."
3. So it calls `search_menu` with "rice", and gets Jollof rice with the id 1.
4. It calls `get_dish` with 1, and tells Bayo: ₦1,500, and you can have it.

Without the hint, it only knows that 99 is wrong. Then maybe it tries 98.

![The AI asks for dish 99. The answer is an error that says to use search_menu. The AI searches for rice, finds dish 1, and asks again with the right id.](../../../images/sb10-tool-recovery.svg)

## Step 6: the tests
<!-- bite: 9e90b0fb-52c4-476b-93ea-3a36b0977b62 -->

The starter brings an MCP client. So the test does what an assistant does. `mcp/McpTest.java`:

```java
package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doReturn;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import io.modelcontextprotocol.modern.McpSchema.TextContent;
import io.modelcontextprotocol.modern.McpSchema.Tool;
import io.modelcontextprotocol.modern.client.McpClient;
import io.modelcontextprotocol.modern.client.McpSyncClient;
import io.modelcontextprotocol.modern.client.transport.HttpClientMcpTransport;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

/** Uses the tools like an assistant does: with a real MCP client, over a real connection. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@DirtiesContext(classMode = DirtiesContext.ClassMode.BEFORE_CLASS)   // a new app: after a pause, /mcp stays closed
class McpTest {

    @LocalServerPort
    int port;

    @MockitoSpyBean
    MenuService menu;

    McpSyncClient assistant;

    @BeforeEach
    void connect() {
        assistant = McpClient.sync(HttpClientMcpTransport.builder("http://localhost:" + port + "/mcp").build()).build();
    }

    /** RouteAuditTest can't see tools. If you add one, this test wants to hear about it. */
    @Test
    void theToolsEverybodyMayUse() {
        List<Tool> tools = assistant.listTools().list().tools();
        assertEquals(List.of("get_dish", "search_menu"), tools.stream().map(Tool::name).sorted().toList());
        assertTrue(tools.stream().allMatch(tool -> tool.annotations().readOnlyHint()));
    }

    @Test
    void searching() {
        assertEquals("""
                {"found":1,"dishes":[{"id":1,"name":"Jollof rice","price":"₦1,500","available":true}]}""",
                good(call("search_menu", Map.of("search", "rice"))));
        assertTrue(good(call("search_menu", Map.of())).contains("Beans and plantain"));
    }

    @Test
    void anEmptyPotIsNotAvailable() {
        doReturn(new Dish(7, "Egusi soup", 2_000, true, 0, null)).when(menu).show(7);
        assertEquals("""
                {"id":7,"name":"Egusi soup","price":"₦2,000","available":false}""",
                good(call("get_dish", Map.of("id", 7))));
    }

    @Test
    void aMistakeSaysWhatToDoNext() {
        assertEquals("Dish 999 was not found. Use search_menu to find the right id.",
                bad(call("get_dish", Map.of("id", 999))));
        assertEquals("The search can have 50 letters at most. Try a shorter one.",
                bad(call("search_menu", Map.of("search", "a".repeat(51)))));
        assertTrue(bad(call("get_dish", Map.of("id", "jollof"))).contains("integer expected"));
        verify(menu, never()).list(any());
    }

    @Test
    void ourOwnMistakeStaysWithUs() {
        doThrow(new IllegalStateException("password=jollof123")).when(menu).show(1);
        assertEquals("Something went wrong at Mama Put. Tell the person, and don't try again now.",
                bad(call("get_dish", Map.of("id", 1))));
    }

    private CallToolResult call(String tool, Map<String, Object> arguments) {
        return assistant.tool(tool).arguments(arguments).call();
    }

    private static String good(CallToolResult result) {
        assertFalse(result.isError(), () -> "an error: " + result);
        return ((TextContent) result.content().getFirst()).text();
    }

    private static String bad(CallToolResult result) {
        assertTrue(result.isError(), () -> "no error: " + result);
        return ((TextContent) result.content().getFirst()).text();
    }
}
```

**What's `@DirtiesContext`?** Spring starts our app once and uses it for several test classes. In between, it pauses the app. After such a pause, `/mcp` only says "Server is shutting down", for ever. So this test asks for a new app. Outside of tests, nobody pauses the app like that.

Look at the first test. `RouteAuditTest` still counts 56 routes, because `/mcp` isn't a method of ours. If somebody adds a tool that shows all orders, it says nothing. This test does.

## Trying it
<!-- bite: d96cdf4d-8efc-4fc6-936d-b1f7b12a65aa -->

Start the app. There's a tool for looking at MCP servers, the MCP Inspector. Write a file `inspector.json` next to `pom.xml`:

```json
{
  "mcpServers": {
    "mama-put": { "type": "http", "url": "http://localhost:8080/mcp", "protocolEra": "modern" }
  }
}
```

And then:

```bash
npx @modelcontextprotocol/inspector --cli --config inspector.json --server mama-put \
  --method tools/list
npx @modelcontextprotocol/inspector --cli --config inspector.json --server mama-put \
  --method tools/call --tool-name search_menu --tool-arg search=rice
```

The first one shows the card on the counter, just as the AI sees it. The second one answers:

```text
{"found":1,"dishes":[{"id":1,"name":"Jollof rice","price":"₦1,500","available":true}]}
```

It's packed as a text in more JSON. Without `protocolEra`, the Inspector speaks an older MCP, and our app says no.

When the app starts, it warns you that it found no resources and no prompts. That's right. They come in the next lesson.

## Your project so far
<!-- bite: 0c66b309-9d6a-4808-a2d0-0c1ce1cbddb7 -->

```text
mama-put/
├── pom.xml                                           ← Spring AI's MCP starter
├── inspector.json                                    ← NEW: only for trying it
└── src/
    ├── main/java/com/mamaput/mamaput/mcp/
    │   ├── DishForAi.java                            ← NEW: a dish, for an AI
    │   ├── FoundDishes.java                          ← NEW
    │   ├── MenuTools.java                            ← NEW: search_menu and get_dish
    │   └── ToolAnswers.java                          ← NEW: answers and errors
    ├── main/resources/
    │   ├── application.properties                    ← name, version, protocol
    │   └── application-worker.properties             ← no MCP here
    └── test/java/com/mamaput/mamaput/mcp/McpTest.java ← NEW
```

There's no new migration, and there are no new routes: still 56.

## Common pitfalls
<!-- bite: 795c43e7-a1c4-4708-8eb5-13832c96fa19 -->

1. **A tool for each route.** The AI picks the wrong one.
2. **Letting exceptions out.** Their message goes to the AI, word for word.
3. **An error without a next step.** Then the AI guesses.
4. **Rules inside a tool.** They belong into the service. Otherwise MCP and REST soon say different things.
5. **Believing the hint.** `readOnlyHint` is a promise. What the tool really does is up to its code.

## Check your understanding
<!-- bite: f50748b9-ba63-4d42-ab7f-fe308a1a2431 -->

Try each one before you open the answer.

1. <!-- q: open id="b8a9de29" -->
   Why don't we make one tool for each route?

   <details><summary>Answer</summary>

   The AI chooses by reading names and descriptions, in every chat. With many tools that look alike, it often chooses the wrong one. A few tools for what people want are easier.

   </details>

2. <!-- q: mcq id="7cc8fd57" -->
   The AI calls `get_dish` with the id "jollof". What happens?

   - [x] The starter refuses it, because the id must be a whole number. Our method isn't called.
   - [ ] `getDish` throws an exception
   - [ ] It searches for jollof
   - [ ] The app answers with HTTP 500

   <details><summary>Answer</summary>

   The list of tools says that the id is an integer. The starter checks each call against that. The AI gets an error that says "integer expected".

   </details>

3. <!-- q: open id="8567f21b" -->
   Why does the error for a wrong id name `search_menu`?

   <details><summary>Answer</summary>

   The AI reads the error and decides what to do next. Now it knows how to find the right id, and doesn't guess.

   </details>

4. <!-- q: mcq id="cbff69a7" -->
   Somebody writes a tool that deletes a dish, and sets `readOnlyHint = true`. What happens when it's called?

   - [x] The dish is deleted, and some assistants don't even ask the person first
   - [ ] Spring stops it, because the tool may only read
   - [ ] The database refuses
   - [ ] The tool isn't in the list

   <details><summary>Answer</summary>

   It's only a hint for the assistant. Nobody checks if it's true.

   </details>

5. <!-- q: gap id="f1f0450b" answers="RPC|rpc" -->
   The messages in MCP are JSON with a `method`, `params` and an `id`. This is called JSON-___.

   <details><summary>Answer</summary>

   **RPC**

   </details>

6. <!-- q: open id="d6b831c8" -->
   A colleague adds a tool that shows all orders of all customers. `RouteAuditTest` is green. Why, and which test is red?

   <details><summary>Answer</summary>

   `RouteAuditTest` looks at the methods of our controllers, and a tool isn't one of them. `McpTest` is red, because it knows the names of all the tools.

   </details>

7. <!-- q: exact id="ac98d09e" answer="20" -->
   80 dishes have an "a" in their name. The AI searches for "a". How many dishes are in the answer?

   <details><summary>Answer</summary>

   **20**. And `found` says 80, so the AI knows that there are more.

   </details>

8. <!-- q: mcq id="ef690d29" -->
   Mama sells egusi today, but the pot is empty: `available` is true and `portionsLeft` is 0. What does the AI see?

   - [x] `"available": false`
   - [ ] `"available": true`
   - [ ] `"portionsLeft": 0`
   - [ ] An error

   <details><summary>Answer</summary>

   Bayo wants to know if he can have it. He can't.

   </details>

## Practice
<!-- bite: 9c212f69-b424-4824-afc0-cebec431f003 -->

1. Change the description of `get_dish` to "Gets a dish." Ask the Inspector for the list again. Would you know where the id comes from?
2. Take `ToolAnswers` out of `getDish`: let it return `DishForAi.of(menu.show(id))`, and throw an `IllegalStateException` in it. What does the Inspector show you? Put it back.
3. Write a tool `todays_specials` with `menu.specials()`. Which test is red first?

**Done when** the Inspector shows you two tools, "rice" finds the jollof, dish 999 says what to do next, and the tests pass.

## Before moving on
<!-- bite: 0750f40c-c82f-4c0f-bd47-088c147e6678 -->

An AI can read our menu now, and it calls the same `MenuService` as everybody else.

But we haven't seen a real assistant do it. And there are two more things on the card: something you can attach to a chat, and ready-made questions.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/059-mcp-server-2|Building an MCP Server 2]]. Resources, prompts, what goes over the line, and a real assistant.

## Related
<!-- bite: 6ceed165-31f5-4a7c-87fa-0164ac3422d6 -->

- [[backend/frameworks/spring-boot/06-other-ways-to-talk/057-grpc-2|Previous: gRPC 2]]
- [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors 1]]: which errors people may see

## About this lesson
<!-- bite: 6843e118-27c3-4f10-84ba-b958ccd6f306 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1 with Spring AI 2.1.1 and the MCP SDK 2.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass, and we called the running app by hand and with the MCP Inspector 2.20.0 on the command line. We broke it on purpose six times (an exception let out, no hint, an error sent as a success, an empty pot shown as available, no limit for the search, one more tool), and the tests noticed all six. Not tried: the Inspector's page in the browser.
- **Level:** Advanced. Lesson 58, part 1 of 2 on MCP servers, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what MCP is, tools and their descriptions, answers for an AI, and errors that give nothing away.
