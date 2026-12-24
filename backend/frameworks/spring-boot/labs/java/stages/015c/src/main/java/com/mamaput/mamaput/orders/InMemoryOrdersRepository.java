package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuRepository;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres & !jooq")
public class InMemoryOrdersRepository implements OrdersRepository {

    private final List<Order> orders = new ArrayList<>();
    private final MenuRepository menuRepository;
    private long nextId = 1;

    public InMemoryOrdersRepository(MenuRepository menuRepository) {
        this.menuRepository = menuRepository;
    }

    @Override
    public synchronized Optional<Order> placeTakingPortions(long dishId, int quantity) {
        Optional<Dish> found = menuRepository.findById(dishId);
        if (found.isEmpty()) {
            return Optional.empty();
        }
        Dish dish = found.get();
        if (!dish.available() || dish.portionsLeft() < quantity) {
            return Optional.empty();
        }
        menuRepository.replace(new Dish(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft() - quantity));
        Order order = new Order(nextId++, dishId, quantity,
                dish.priceNaira() * quantity, "pending", OffsetDateTime.now());
        orders.add(order);
        return Optional.of(order);
    }

    @Override
    public synchronized Optional<Order> findById(long orderId) {
        return orders.stream().filter(order -> order.id() == orderId).findFirst();
    }

    @Override
    public synchronized Optional<Order> updateStatus(long orderId, String status) {
        for (int i = 0; i < orders.size(); i++) {
            Order current = orders.get(i);
            if (current.id() == orderId) {
                Order updated = new Order(current.id(), current.dishId(), current.quantity(),
                        current.totalNaira(), status, current.createdAt());
                orders.set(i, updated);
                return Optional.of(updated);
            }
        }
        return Optional.empty();
    }
}
