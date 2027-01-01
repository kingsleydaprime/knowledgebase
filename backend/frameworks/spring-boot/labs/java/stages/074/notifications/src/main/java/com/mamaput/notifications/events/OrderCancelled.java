package com.mamaput.notifications.events;

/** reason is one word for programs, not a text for people. */
public record OrderCancelled(long orderId, Long customerId, String reason) { }
