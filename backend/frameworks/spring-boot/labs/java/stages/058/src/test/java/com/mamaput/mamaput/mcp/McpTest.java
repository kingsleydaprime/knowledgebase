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
