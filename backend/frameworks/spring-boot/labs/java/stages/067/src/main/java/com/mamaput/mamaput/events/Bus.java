package com.mamaput.mamaput.events;

import java.util.List;

/** What carries our events to other programs. EVENT_BUS says which one we use. */
public interface Bus {

    /** Comes back only when all of them are safe over there. An exception means: maybe some are, maybe none. */
    void carry(List<String> events);
}
