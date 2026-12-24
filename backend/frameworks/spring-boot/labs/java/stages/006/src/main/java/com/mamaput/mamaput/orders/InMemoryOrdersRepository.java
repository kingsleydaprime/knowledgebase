package com.mamaput.mamaput.orders;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Repository;

@Repository
public class InMemoryOrdersRepository implements OrdersRepository {

    private final List<Order> orders = new ArrayList<>();
    private long nextId = 1;

    public synchronized Order create(long dishId, int quantity, int totalNaira) {
        Order order = new Order(nextId++, dishId, quantity, totalNaira, "pending");
        orders.add(order);
        return order;
    }

    public synchronized Optional<Order> findById(long orderId) {
        return orders.stream().filter(order -> order.id() == orderId).findFirst();
    }

    public synchronized List<Order> listAll() {
        return List.copyOf(orders);
    }

    public synchronized boolean replace(Order order) {
        for (int i = 0; i < orders.size(); i++) {
            if (orders.get(i).id() == order.id()) {
                orders.set(i, order);
                return true;
            }
        }
        return false;
    }
}
