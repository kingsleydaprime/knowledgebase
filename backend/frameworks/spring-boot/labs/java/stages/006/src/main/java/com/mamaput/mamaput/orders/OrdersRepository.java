package com.mamaput.mamaput.orders;

import java.util.List;
import java.util.Optional;

public interface OrdersRepository {

    Order create(long dishId, int quantity, int totalNaira);

    Optional<Order> findById(long orderId);

    List<Order> listAll();

    boolean replace(Order order);
}
