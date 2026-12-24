package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.JpaDishRepository;
import jakarta.persistence.EntityManager;
import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

@Repository
@Profile("jpa")
public class JpaOrdersRepository implements OrdersRepository {

    private final JpaOrderRepository orders;
    private final JpaDishRepository dishes;
    private final EntityManager entityManager;

    public JpaOrdersRepository(JpaOrderRepository orders, JpaDishRepository dishes,
                               EntityManager entityManager) {
        this.orders = orders;
        this.dishes = dishes;
        this.entityManager = entityManager;
    }

    @Override
    @Transactional
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        List<Integer> prices = entityManager.createNativeQuery(
                        "UPDATE dishes SET portions_left = portions_left - :quantity "
                                + "WHERE id = :dishId AND available AND portions_left >= :quantity "
                                + "RETURNING price_naira", Integer.class)
                .setParameter("dishId", dishId)
                .setParameter("quantity", quantity)
                .getResultList();
        if (prices.isEmpty()) {
            return Optional.empty();
        }
        OrderEntity order = new OrderEntity(
                dishes.getReferenceById(dishId), quantity, prices.get(0) * quantity);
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
