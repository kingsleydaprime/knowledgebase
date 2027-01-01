package com.mamaput.mamaput.kitchen;

import java.util.List;

/** What the kitchen sees. It only reads. Whoever wants to change an order goes to the order. */
public interface Board {

    /** Every card that isn't gone. Who paid first is first. */
    List<Card> open();

    Card card(long orderId);
}
