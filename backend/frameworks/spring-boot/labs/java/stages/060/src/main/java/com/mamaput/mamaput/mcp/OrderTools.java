package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.stereotype.Component;

/** Orders for AI assistants. Each tool here acts for the person who connected the assistant. */
@Component
public class OrderTools {

    private static final int MOST = 10;

    private final OrdersService orders;
    private final MenuService menu;
    private final ToolAnswers answers;

    public OrderTools(OrdersService orders, MenuService menu, ToolAnswers answers) {
        this.orders = orders;
        this.menu = menu;
        this.answers = answers;
    }

    @McpTool(name = "my_orders", title = "Look at my orders",
            description = """
                    Shows the person's own last 10 orders at Mama Put, the newest first: what it was, \
                    what it costs, how far the kitchen is, and whether it's paid.""",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, openWorldHint = false))
    public CallToolResult myOrders() {
        return answers.answer("Ask the person to connect Mama Put again.", () -> {
            AuthUser person = Assistant.personFor("my_orders");
            List<Order> newest = orders.newestOf(person, MOST);
            Map<Long, Dish> dishes = menu.showAll(newest.stream().map(Order::dishId).collect(Collectors.toSet()));
            return Map.of("orders", newest.stream()
                    .map(order -> OrderForAi.of(order, dishes.get(order.dishId()).name())).toList());
        });
    }
}
