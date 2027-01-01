package com.mamaput.mamaput.delivery;

import java.util.List;
import java.util.Optional;

public interface DeliveriesRepository {

    /** A new wish, or another address. */
    void want(long orderId, String address);

    Optional<Delivery> find(long orderId);

    void save(long orderId, Decision decision);

    void writeDown(long orderId, News news, State from, State to);

    /** What happened, the oldest first. */
    List<String> diary(long orderId);
}
