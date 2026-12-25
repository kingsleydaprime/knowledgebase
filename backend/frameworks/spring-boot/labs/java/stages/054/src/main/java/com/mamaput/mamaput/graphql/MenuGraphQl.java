package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.menu.DishV2View;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import java.util.Optional;
import org.springframework.graphql.data.method.annotation.Argument;
import org.springframework.graphql.data.method.annotation.ContextValue;
import org.springframework.graphql.data.method.annotation.QueryMapping;
import org.springframework.stereotype.Controller;

@Controller
public class MenuGraphQl {

    static final int MOST = 50;

    private final MenuService menu;
    private final Policy policy;

    public MenuGraphQl(MenuService menu, Policy policy) {
        this.menu = menu;
        this.policy = policy;
    }

    @QueryMapping
    public List<DishV2View> menu(@Argument String search, @Argument int limit,
                                 @ContextValue Optional<AuthUser> currentUser) {
        ListMenuQuery query = ListMenuQuery.of(1, atMost50(limit), null, null, null, search, null, null);
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        return menu.list(query).items().stream().map(dish -> DishV2View.of(dish, forKitchen)).toList();
    }

    @QueryMapping
    public DishV2View dish(@Argument long id, @ContextValue Optional<AuthUser> currentUser) {
        return DishV2View.of(menu.show(id), policy.can(currentUser, Action.MENU_WRITE));
    }

    static int atMost50(int limit) {
        return Math.clamp(limit, 1, MOST);
    }
}
