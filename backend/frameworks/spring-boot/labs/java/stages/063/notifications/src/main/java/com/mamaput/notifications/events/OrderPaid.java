package com.mamaput.notifications.events;

/** The part of order.paid that a receipt needs. The event says more, and we don't look at that. */
public record OrderPaid(long orderId, Long customerId, int totalNaira) { }
