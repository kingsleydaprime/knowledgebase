package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.shared.Page;
import org.springframework.ai.mcp.annotation.McpResource;
import org.springframework.stereotype.Component;
import tools.jackson.databind.json.JsonMapper;

/** Today's menu as something a person can attach to a chat, like a file. */
@Component
public class MenuResource {

    private static final int MOST = 50;

    private final MenuService menu;
    private final JsonMapper json;

    public MenuResource(MenuService menu, JsonMapper json) {
        this.menu = menu;
        this.json = json;
    }

    @McpResource(uri = "mamaput://menu/today", name = "todays_menu", title = "Today's menu",
            description = "The dishes on Mama Put's menu today, with their prices. 50 dishes at most.",
            mimeType = "application/json")
    public String todaysMenu() {
        Page<Dish> page = menu.list(ListMenuQuery.of(1, MOST, null, null, null, null, null, null));
        return json.writeValueAsString(
                new FoundDishes(page.total(), page.items().stream().map(DishForAi::of).toList()));
    }
}
