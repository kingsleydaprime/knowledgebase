package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.shared.Page;
import com.mamaput.mamaput.menu.RestockItem;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class OrdersServiceTest {

    // A fake menu store: dish 9 exists, but it is finished.
    static class FakeMenuRepository implements MenuRepository {

        @Override
        public List<Dish> list() {
            return List.of();
        }

        @Override
        public Page<Dish> list(ListMenuQuery query) {
            throw new UnsupportedOperationException();
        }

        @Override
        public Optional<Dish> findById(long dishId) {
            return dishId == 9
                    ? Optional.of(new Dish(9, "Ofada", 2000, false, 0, null))
                    : Optional.empty();
        }

        @Override
        public Dish create(String name, int priceNaira, int portionsLeft) {
            throw new UnsupportedOperationException();
        }

        @Override
        public boolean replace(Dish dish) {
            throw new UnsupportedOperationException();
        }

        @Override
        public boolean remove(long dishId) {
            throw new UnsupportedOperationException();
        }

        @Override
        public Optional<Dish> restock(long dishId, int add) {
            throw new UnsupportedOperationException();
        }

        @Override
        public Optional<Dish> setPhoto(long dishId, String photo) {
            throw new UnsupportedOperationException();
        }

        @Override
        public List<Dish> restockMany(List<RestockItem> items) {
            throw new UnsupportedOperationException();
        }
    }

    private static final AuthUser ADA = new AuthUser(1, Role.CUSTOMER);

    // null: these tests never start a transaction.
    private final OrdersService orders = new OrdersService(
            new InMemoryOrdersRepository(new FakeMenuRepository()),
            new MenuService(new FakeMenuRepository()), null, new Policy());

    @Test
    void cannotOrderAFinishedDish() {
        assertThrows(DishUnavailableException.class,
                () -> orders.place(ADA, new PlaceOrder(9, 1), "a-new-key"));
    }

    @Test
    void cannotOrderTwentyOnePlates() {
        assertThrows(BadQuantityException.class,
                () -> orders.place(ADA, new PlaceOrder(9, 21), "a-new-key"));
    }
}
