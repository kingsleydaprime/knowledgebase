package com.mamaput.mamaput.kitchen;

import java.time.OffsetDateTime;

/** What the screen on the wall shows. Everybody in the shop can read it, so there's no name and no price. */
public record KitchenOrder(long id, String dish, int quantity, String status, OffsetDateTime paidAt) {
}
