package com.mamaput.mamaput.orders;

public class OrderNotFoundException extends RuntimeException {

    public OrderNotFoundException(long orderId) {
        super("Order not found");
    }
}
