package com.mamaput.notifications.events;

/** The part of order.ready and order.collected that we need. */
public record OrderNews(long orderId, Long customerId) { }
