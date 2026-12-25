package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.InMemoryMenuRepository;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.shared.NoCache;
import java.util.List;
import org.junit.jupiter.api.Test;

class OrderOwnershipTest {

    private static final AuthUser ADA = new AuthUser(1, Role.CUSTOMER);
    private static final AuthUser BAYO = new AuthUser(2, Role.CUSTOMER);
    private static final AuthUser COOK = new AuthUser(3, Role.STAFF);

    private final InMemoryMenuRepository menu = new InMemoryMenuRepository();
    private final OrdersService orders = new OrdersService(
            new InMemoryOrdersRepository(menu), new MenuService(menu, new NoCache()), null, new Policy(), null, null, null, null);
    private final Order adas = orders.place(ADA, new PlaceOrder(1, 2), "adas-order");
    private final Order bayos = orders.place(BAYO, new PlaceOrder(1, 1), "bayos-order");

    @Test
    void customersOpenOnlyTheirOwnOrders() {
        assertEquals(adas, orders.get(ADA, adas.id()));
        assertThrows(OrderNotFoundException.class, () -> orders.get(ADA, bayos.id()));
        assertEquals(bayos, orders.get(COOK, bayos.id()));
    }

    @Test
    void listsHoldOnlyWhatYouMaySee() {
        ListOrdersQuery everything = ListOrdersQuery.of(null, 20, null);
        assertEquals(List.of(adas), orders.listOldestFirst(ADA, everything).items());
        assertEquals(List.of(adas, bayos), orders.listOldestFirst(COOK, everything).items());
    }

    @Test
    void customersCannotRunTheKitchen() {
        assertThrows(NotAllowedException.class, () -> orders.changeStatus(ADA, adas.id(), "ready"));
        assertThrows(NotAllowedException.class, () -> orders.summary(ADA));
    }
}
