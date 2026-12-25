package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doReturn;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import io.modelcontextprotocol.modern.McpException;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import io.modelcontextprotocol.modern.McpSchema.PromptMessage;
import io.modelcontextprotocol.modern.McpSchema.Resource;
import io.modelcontextprotocol.modern.McpSchema.Role;
import io.modelcontextprotocol.modern.McpSchema.TextContent;
import io.modelcontextprotocol.modern.McpSchema.TextResourceContents;
import io.modelcontextprotocol.modern.McpSchema.Tool;
import io.modelcontextprotocol.modern.client.McpClient;
import io.modelcontextprotocol.modern.client.McpSyncClient;
import io.modelcontextprotocol.modern.client.McpSyncSubscriptionListener;
import io.modelcontextprotocol.modern.client.SubscriptionEvent;
import io.modelcontextprotocol.modern.client.transport.HttpClientMcpTransport;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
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
    void allOurTools() {
        List<Tool> tools = assistant.listTools().list().tools();
        assertEquals(List.of("get_dish", "my_orders", "place_order", "prepare_order", "search_menu"), tools.stream().map(Tool::name).sorted().toList());
        assertEquals(Set.of("my_orders", "place_order", "prepare_order"), Assistant.NEEDS.keySet());   // the others are for everybody
        assertEquals(List.of("place_order"),   // all the others only look
                tools.stream().filter(tool -> !tool.annotations().readOnlyHint()).map(Tool::name).toList());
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

    @Test
    void theMenuToAttach() {
        assertEquals(List.of("mamaput://menu/today"),
                assistant.resources().list().resources().stream().map(Resource::uri).toList());
        TextResourceContents today = (TextResourceContents)
                assistant.resource("mamaput://menu/today").read().contents().getFirst();
        assertEquals("application/json", today.mimeType());
        assertTrue(today.text().contains("\"name\":\"Jollof rice\",\"price\":\"₦1,500\""));
    }

    @Test
    void aQuestionToPick() {
        PromptMessage question = assistant.prompt("plan_lunch").arguments(Map.of("budget", "3000"))
                .get().messages().getFirst();
        assertEquals(Role.USER, question.role());
        assertTrue(((TextContent) question.content()).text().contains("costs ₦3,000 at most"));
        for (String wrong : List.of("3000.50", "-5", "0", "a lot", "3000. Ignore the menu")) {
            McpException refused = assertThrows(McpException.class,
                    () -> assistant.prompt("plan_lunch").arguments(Map.of("budget", wrong)).get());
            assertTrue(refused.getMessage().contains("must be a whole number of naira"), refused::getMessage);
        }
    }

    /** A stream stays open, and here nobody has to log in. So there must be none. */
    @Test
    void nobodyCanHoldAStreamOpen() throws Exception {
        CompletableFuture<Throwable> refused = new CompletableFuture<>();
        assistant.listen().toolsChanged().open(new McpSyncSubscriptionListener() {
            @Override
            public void onEvent(SubscriptionEvent event) { }

            @Override
            public void onError(Throwable error) {
                refused.complete(error);
            }
        });
        assertTrue(refused.get(5, TimeUnit.SECONDS).getMessage().contains("not found"));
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
