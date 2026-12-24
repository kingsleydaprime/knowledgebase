package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.DishEntity;
import com.mamaput.mamaput.menu.JpaDishRepository;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

@Repository
@Profile("jpa")
public class JpaOrdersRepository implements OrdersRepository {

    private final JpaOrderRepository orders;
    private final JpaDishRepository dishes;

    public JpaOrdersRepository(JpaOrderRepository orders, JpaDishRepository dishes) {
        this.orders = orders;
        this.dishes = dishes;
    }

    @Override
    @Transactional
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        Optional<DishEntity> found = dishes.findById(dishId);
        if (found.isEmpty()) {
            return Optional.empty();
        }
        DishEntity dish = found.get();
        if (!dish.isAvailable() || dish.getPortionsLeft() < quantity) {
            return Optional.empty();
        }
        dish.setPortionsLeft(dish.getPortionsLeft() - quantity);
        OrderEntity order = new OrderEntity(dish, quantity, dish.getPriceNaira() * quantity);
        return Optional.of(orders.save(order).toOrder());
    }

    @Override
    public Optional<Order> findById(long orderId) {
        return orders.findById(orderId).map(OrderEntity::toOrder);
    }

    @Override
    @Transactional
    public Optional<Order> updateStatus(long orderId, String status) {
        return orders.findById(orderId).map(order -> {
            order.setStatus(status);
            return order.toOrder();
        });
    }
}
