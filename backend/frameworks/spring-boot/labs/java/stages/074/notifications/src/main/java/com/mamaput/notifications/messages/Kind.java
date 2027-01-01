package com.mamaput.notifications.messages;

import java.util.Arrays;
import java.util.Map;

/** All messages that we have. The words are in the database, but how a message behaves is decided here. */
public enum Kind {
    RECEIPT(Manner.AT_ONCE, Map.of("name", "Bayo", "order", "42", "total", "₦3,000")),
    READY(Manner.AT_ONCE, Map.of("name", "Bayo", "order", "42", "dish", "Jollof rice")),
    CANCELLED(Manner.AT_ONCE, Map.of("name", "Bayo", "order", "42", "why", "we found no rider")),
    REVIEW(Manner.POLITE, Map.of("name", "Bayo", "order", "42")),
    SPECIAL(Manner.ADVERT, Map.of("name", "Bayo", "dish", "Suya", "price", "₦2,000"));

    /** AT_ONCE: the customer waits for it. POLITE: not at night. ADVERT: not at night, not often, and only if they want it. */
    enum Manner { AT_ONCE, POLITE, ADVERT }

    final Manner manner;
    final Map<String, String> example;   // the blanks that a text of this kind may have

    Kind(Manner manner, Map<String, String> example) {
        this.manner = manner;
        this.example = example;
    }

    static String[] namesOf(Manner manner) {
        return Arrays.stream(values()).filter(kind -> kind.manner == manner).map(Kind::name).toArray(String[]::new);
    }
}
