package com.mamaput.mamaput.orders;

import java.util.Optional;

public interface OrdersRepository {

    /** Empty means the guarded take refused: dish gone, finished, or too few portions. */
    Optional<Order> placeTakingPortions(long dishId, int quantity);

    Optional<Order> findById(long orderId);

    Optional<Order> updateStatus(long orderId, String status);
}
