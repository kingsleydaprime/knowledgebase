package com.mamaput.mamaput.events;

import java.time.Duration;

/** Here we say what happened. It gets out of the house later, but it can't get lost. */
public interface Outbox {

    /** Only inside a transaction: the change and its event are saved together, or neither of them. */
    void say(EventData data);

    /** Deletes events that were passed on longer ago than this. */
    int forgetPassedOn(Duration age);
}
