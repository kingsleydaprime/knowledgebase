package com.mamaput.mamaput.auth;

import java.time.Duration;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.function.Supplier;
import org.springframework.security.crypto.password.PasswordEncoder;

/** Passes every hash on to another encoder, but only a few at a time. */
public class LimitedPasswordEncoder implements PasswordEncoder {

    private final PasswordEncoder encoder;
    private final Semaphore turns;
    private final Duration longestWait;

    public LimitedPasswordEncoder(PasswordEncoder encoder, int atOnce, Duration longestWait) {
        this.encoder = encoder;
        this.turns = new Semaphore(atOnce, true);   // true: first come, first served
        this.longestWait = longestWait;
    }

    @Override
    public String encode(CharSequence password) {
        return inTurn(() -> encoder.encode(password));
    }

    @Override
    public boolean matches(CharSequence password, String stored) {
        return inTurn(() -> encoder.matches(password, stored));
    }

    @Override
    public boolean upgradeEncoding(String stored) {
        return encoder.upgradeEncoding(stored);   // only reads the text, so it needs no turn
    }

    private <T> T inTurn(Supplier<T> work) {
        try {
            if (!turns.tryAcquire(longestWait.toMillis(), TimeUnit.MILLISECONDS)) {
                throw new LoginBusyException();
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new LoginBusyException();
        }
        try {
            return work.get();
        } finally {
            turns.release();
        }
    }
}
