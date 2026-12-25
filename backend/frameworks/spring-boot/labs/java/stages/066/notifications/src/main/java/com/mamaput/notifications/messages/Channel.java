package com.mamaput.notifications.messages;

/** A way to reach a person. */
public enum Channel {
    EMAIL, SMS, WHATSAPP;

    /** Empty if we can't reach this person here. */
    String addressOf(Contact contact) {
        return this == EMAIL ? contact.email() : contact.phone();
    }
}
