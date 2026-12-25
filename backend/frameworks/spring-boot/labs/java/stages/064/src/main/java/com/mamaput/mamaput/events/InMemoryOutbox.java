package com.mamaput.mamaput.events;

import java.time.Duration;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

/** Without a database there's no worker, and so nobody who would pass it on. */
@Repository
@Profile("!postgres")
public class InMemoryOutbox implements Outbox {

    @Override
    public void say(EventData data) { }

    @Override
    public int forgetPassedOn(Duration age) {
        return 0;
    }
}
