package com.mamaput.notifications.messages;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.function.Predicate;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Stops asking somebody who doesn't answer, and tries again after a rest. Many threads may use it at once. */
public class Breaker {

    /** We didn't even ask. */
    public static class OpenException extends RuntimeException {

        OpenException(String name) {
            super(name + " doesn't answer, so we don't ask for a while");
        }
    }

    private static final Logger LOG = LoggerFactory.getLogger(Breaker.class);
    private static final int MOST = 5;

    private final String name;
    private final Duration rest;
    private final Clock clock;
    private final Predicate<RuntimeException> isIll;

    private int inARow;          // failures, one after the other
    private Instant openUntil;   // null: closed, everybody may ask
    private boolean trying;      // the rest is over, and one of us is asking

    /** isIll says which exceptions mean that they are in trouble. "There's no such customer" is a good answer. */
    public Breaker(String name, Duration rest, Clock clock, Predicate<RuntimeException> isIll) {
        this.name = name;
        this.rest = rest;
        this.clock = clock;
        this.isIll = isIll;
    }

    public <A> A ask(Supplier<A> question) {
        boolean itsTheTry = mayI();
        boolean well = false;
        try {
            A answer = question.get();   // outside of our lock, because this may take long
            well = true;
            return answer;
        } catch (RuntimeException ex) {
            well = !isIll.test(ex);
            throw ex;
        } finally {
            heard(well, itsTheTry);
        }
    }

    /** True if this call is the one that finds out whether they're back. */
    private synchronized boolean mayI() {
        if (openUntil == null) {
            return false;
        }
        if (trying || clock.instant().isBefore(openUntil)) {
            throw new OpenException(name);
        }
        trying = true;
        return true;
    }

    private synchronized void heard(boolean well, boolean itsTheTry) {
        if (itsTheTry) {
            trying = false;
        } else if (openUntil != null) {
            return;   // an old call that ends now. Only the try decides
        }
        if (well) {
            if (openUntil != null) {
                LOG.info("{} is back", name);
            }
            inARow = 0;
            openUntil = null;
        } else if (itsTheTry || ++inARow == MOST) {
            openUntil = clock.instant().plus(rest);
            LOG.warn("{} doesn't answer. We ask again in {} s", name, rest.toSeconds());
        }
    }
}
