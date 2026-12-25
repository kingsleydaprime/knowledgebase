package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.orders.Order;
import java.util.Locale;

/** What an AI needs to know about an order. */
public record OrderForAi(long id, String dish, int plates, String total, String status, boolean paid) {

    static OrderForAi of(Order order, String dish) {
        return new OrderForAi(order.id(), PlainText.of(dish), order.quantity(),
                String.format(Locale.ROOT, "₦%,d", order.totalNaira()), order.status(), order.paidAt() != null);
    }
}
