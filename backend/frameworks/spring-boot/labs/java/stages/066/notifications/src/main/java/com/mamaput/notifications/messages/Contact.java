package com.mamaput.notifications.messages;

/** How to reach a customer, as the app knows it at this moment. We don't keep it. phone may be empty. */
public record Contact(String name, String email, String phone) { }
