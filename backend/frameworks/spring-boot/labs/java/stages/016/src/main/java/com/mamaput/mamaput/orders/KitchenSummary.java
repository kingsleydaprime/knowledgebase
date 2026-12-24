package com.mamaput.mamaput.orders;

import java.util.List;

public record KitchenSummary(long pendingOrders, long pendingPlates, long takingsNaira,
                             List<DishStock> dishes) {
}
