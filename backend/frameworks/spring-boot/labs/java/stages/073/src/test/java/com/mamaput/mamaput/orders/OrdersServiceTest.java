package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.shared.Page;
import com.mamaput.mamaput.shared.NoCache;
import com.mamaput.mamaput.menu.RestockItem;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class OrdersServiceTest {

    // A fake menu store: dish 8 has five portions, and dish 9 is finished.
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
            if (dishId == 8) {
                return Optional.of(new Dish(8, "Ofada", 1500, true, 5, null));
            }
            return dishId == 9 ? Optional.of(new Dish(9, "Asun", 2000, false, 0, null)) : Optional.empty();
        }

        @Override
        public List<Dish> findByIds(Set<Long> dishIds) {
            throw new UnsupportedOperationException();
        }

        @Override
        public Dish create(String name, int priceNaira, int portionsLeft) {
            throw new UnsupportedOperationException();
        }

        @Override
        public boolean replace(Dish dish) {
            return true;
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
        public void swapPhoto(String oldPhoto, String newPhoto) {
            throw new UnsupportedOperationException();
        }

        @Override
        public List<Dish> restockMany(List<RestockItem> items) {
            throw new UnsupportedOperationException();
        }
    }

    private static final AuthUser ADA = new AuthUser(1, Role.CUSTOMER);

    private OrdersService orders;

    @BeforeEach
    void buildTheService() {
        // null: these tests never start a transaction.
        orders = new OrdersService(new InMemoryOrdersRepository(new FakeMenuRepository()),
                new MenuService(new FakeMenuRepository(), new NoCache()), null, new Policy(), null, null, null, null);
    }

    @Test
    void theTotalIsPriceTimesQuantity() {
        Order order = orders.place(ADA, new PlaceOrder(8, 3), "a-new-key");
        assertEquals(4500, order.totalNaira());
    }

    @Test
    void cannotOrderAFinishedDish() {
        assertThrows(DishUnavailableException.class,
                () -> orders.place(ADA, new PlaceOrder(9, 1), "a-new-key"));
    }

    @Test
    void cannotOrderTwentyOnePlates() {
        assertThrows(BadQuantityException.class,
                () -> orders.place(ADA, new PlaceOrder(8, 21), "a-new-key"));
    }

    @Test
    void cannotOrderMoreThanThereIs() {
        assertThrows(NotEnoughPortionsException.class,
                () -> orders.place(ADA, new PlaceOrder(8, 6), "a-new-key"));
    }
}
