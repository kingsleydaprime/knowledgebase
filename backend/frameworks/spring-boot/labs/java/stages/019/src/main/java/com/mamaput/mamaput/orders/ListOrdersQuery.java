package com.mamaput.mamaput.orders;

public record ListOrdersQuery(String status, int limit, OrderCursor after) {

    public static ListOrdersQuery of(String status, int limit, String cursorText) {
        OrderCursor after = cursorText == null ? null : OrderCursor.decode(cursorText);
        return new ListOrdersQuery(status, limit, after);
    }
}
