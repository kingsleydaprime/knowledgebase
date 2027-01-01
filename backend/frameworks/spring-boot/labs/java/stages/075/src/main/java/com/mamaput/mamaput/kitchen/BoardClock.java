package com.mamaput.mamaput.kitchen;

import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** An app can stop between the commit and the board. Then the worker finds the line that nobody has put up. */
@Component
@Profile("worker")
public class BoardClock {

    private final Projector projector;

    public BoardClock(Projector projector) {
        this.projector = projector;
    }

    @Scheduled(fixedDelay = 1000)
    public void look() {
        projector.catchUp();
    }
}
