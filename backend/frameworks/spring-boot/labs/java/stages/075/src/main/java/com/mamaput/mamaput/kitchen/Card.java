package com.mamaput.mamaput.kitchen;

import java.time.OffsetDateTime;

/** One card on the board. Everybody in the shop can read it, so there's no name and no price. A higher number is newer. */
public record Card(long id, String dish, int quantity, String status, OffsetDateTime paidAt,
                   Place place, boolean delivery, long number) {
}
