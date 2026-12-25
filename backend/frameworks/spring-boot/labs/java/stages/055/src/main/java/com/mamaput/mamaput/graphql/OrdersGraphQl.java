package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.LoginRequiredException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.DishV2View;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.menu.Money;
import com.mamaput.mamaput.orders.CursorPage;
import com.mamaput.mamaput.orders.ListOrdersQuery;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import jakarta.validation.Valid;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;
import org.springframework.graphql.data.method.annotation.Argument;
import org.springframework.graphql.data.method.annotation.BatchMapping;
import org.springframework.graphql.data.method.annotation.ContextValue;
import org.springframework.graphql.data.method.annotation.MutationMapping;
import org.springframework.graphql.data.method.annotation.QueryMapping;
import org.springframework.graphql.data.method.annotation.SchemaMapping;
import org.springframework.stereotype.Controller;

@Controller
public class OrdersGraphQl {

    private final OrdersService orders;
    private final MenuService menu;
    private final UsersRepository users;
    private final Policy policy;

    public OrdersGraphQl(OrdersService orders, MenuService menu, UsersRepository users, Policy policy) {
        this.orders = orders;
        this.menu = menu;
        this.users = users;
        this.policy = policy;
    }

    @QueryMapping
    public Order order(@Argument long id, @ContextValue Optional<AuthUser> currentUser) {
        return orders.get(loggedIn(currentUser), id);
    }

    @MutationMapping
    public Order placeOrder(@Argument @Valid PlaceOrderInput input, @ContextValue Optional<AuthUser> currentUser) {
        return orders.place(loggedIn(currentUser), new PlaceOrder(input.dishId(), input.quantity()),
                input.idempotencyKey());
    }

    @QueryMapping
    public User me(@ContextValue Optional<AuthUser> currentUser) {
        return currentUser.flatMap(user -> users.findById(user.id())).orElse(null);
    }

    @SchemaMapping(typeName = "User")
    public CursorPage orders(@Argument String status, @Argument int limit, @Argument String after,
                             @ContextValue Optional<AuthUser> currentUser) {
        return orders.listOldestFirst(loggedIn(currentUser),
                ListOrdersQuery.of(status, MenuGraphQl.atMost50(limit), after));
    }

    @SchemaMapping(typeName = "OrderPage")
    public String nextCursor(CursorPage page) {
        return page.next() == null ? null : page.next().encode();
    }

    /** GraphQL collects all orders that need their dish, and asks us once. The answer has the same order. */
    @BatchMapping
    public List<DishV2View> dish(List<Order> orders, @ContextValue Optional<AuthUser> currentUser) {
        Map<Long, Dish> dishes = menu.showAll(orders.stream().map(Order::dishId).collect(Collectors.toSet()));
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        return orders.stream().map(order -> DishV2View.of(dishes.get(order.dishId()), forKitchen)).toList();
    }

    @SchemaMapping
    public Money total(Order order) {
        return new Money(order.totalNaira() * 100, "NGN");
    }

    private static AuthUser loggedIn(Optional<AuthUser> currentUser) {
        return currentUser.orElseThrow(LoginRequiredException::new);
    }
}
