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
        return answers.answer("search_menu", "Try a shorter one.", () -> {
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
        return answers.answer("get_dish", "Use search_menu to find the right id.", () -> DishForAi.of(menu.show(id)));
    }
}
