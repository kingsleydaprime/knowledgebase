package com.mamaput.mamaput.orders;

import java.time.OffsetDateTime;

public record Order(long id, long dishId, int quantity, int totalNaira, String status,
                    OffsetDateTime createdAt, Long customerId, OffsetDateTime paidAt, Long riderId) {
}
