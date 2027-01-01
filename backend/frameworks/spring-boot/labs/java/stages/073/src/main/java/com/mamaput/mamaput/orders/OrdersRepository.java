package com.mamaput.mamaput.orders;

import java.util.List;
import java.util.OptionalInt;
import java.time.Instant;
import java.time.LocalDate;
import java.util.Optional;

public interface OrdersRepository {

    /** The most plates that may wait at once. */
    int KITCHEN_LIMIT = 30;

    /** The order this customer already placed with this key, if there is one. */
    Optional<Order> findByKey(long customerId, String key);

    /** Empty means the guarded take refused: dish gone, finished, too few portions, or not the agreed total. */
    Optional<Order> placeTakingPortions(long dishId, int quantity, long customerId, String key, Integer agreedNaira);

    Optional<Order> findById(long orderId);

    Optional<Order> updateStatus(long orderId, String status);

    /** The order, locked until the transaction ends. Only useful inside a transaction. */
    Optional<Order> findByIdForUpdate(long orderId);

    /** Takes delta portions (gives them back when negative). The price today, or empty if refused. */
    OptionalInt adjustPortions(long dishId, int delta);

    /** False if it was paid already or cancelled, or if this isn't its price. */
    boolean markPaid(long orderId, int paidNaira);

    Optional<Order> assignRider(long orderId, long riderId);

    boolean setQuantity(long orderId, int quantity, int totalNaira);

    /** Paid and not ready yet. Who paid first comes first. */
    List<Order> toCook();

    KitchenSummary summary();

    /** Orders paid on this day in Lagos. */
    DayTotal totalOn(LocalDate day);

    /** Still pending, not paid, and placed before this moment. At most 100, the oldest first. */
    List<Order> unpaidSince(Instant moment);

    /** How many plates are waiting, over all pending orders and those that wait for a rider. */
    long pendingPlates();

    /** Only this customer's orders, or everybody's when customerId is null. */
    CursorPage listOldestFirst(ListOrdersQuery query, Long customerId);

    /** This customer's last orders, the newest first. */
    List<Order> newestOf(long customerId, int most);
}
