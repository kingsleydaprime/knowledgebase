package com.mamaput.mamaput.orders;

import java.util.List;

public record CursorPage(List<Order> items, OrderCursor next) {
}
