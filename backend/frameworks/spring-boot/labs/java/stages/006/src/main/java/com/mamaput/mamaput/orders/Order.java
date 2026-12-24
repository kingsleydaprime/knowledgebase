package com.mamaput.mamaput.orders;

public record Order(long id, long dishId, int quantity, int totalNaira, String status) {
}
