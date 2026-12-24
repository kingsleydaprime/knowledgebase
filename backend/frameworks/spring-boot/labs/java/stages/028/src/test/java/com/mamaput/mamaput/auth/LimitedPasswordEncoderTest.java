package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Duration;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;

class LimitedPasswordEncoderTest {

    /** Hashes nothing. It takes 50 ms, and remembers the most hashes it ever had at once. */
    static class CountingEncoder implements PasswordEncoder {

        final AtomicInteger running = new AtomicInteger();
        final AtomicInteger most = new AtomicInteger();
        final AtomicInteger finished = new AtomicInteger();

        @Override
        public String encode(CharSequence password) {
            most.accumulateAndGet(running.incrementAndGet(), Math::max);
            try {
                Thread.sleep(50);
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
            running.decrementAndGet();
            finished.incrementAndGet();
            return "hash";
        }

        @Override
        public boolean matches(CharSequence password, String stored) {
            return encode(password).equals(stored);
        }
    }

    @Test
    void neverRunsMoreThanTwoAtOnce() {
        CountingEncoder counting = new CountingEncoder();
        PasswordEncoder limited = new LimitedPasswordEncoder(counting, 2, Duration.ofSeconds(30));

        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 10; i++) {
                threads.submit(() -> limited.encode("jollof-is-life"));
                threads.submit(() -> limited.matches("jollof-is-life", "hash"));
            }
        }   // the closing bracket waits for all twenty

        assertEquals(20, counting.finished.get());
        assertEquals(2, counting.most.get());
    }

    @Test
    void refusesWhenTheWaitIsTooLong() throws Exception {
        CountDownLatch started = new CountDownLatch(1);
        CountDownLatch letGo = new CountDownLatch(1);
        PasswordEncoder stuck = new CountingEncoder() {
            @Override
            public String encode(CharSequence password) {
                started.countDown();
                try {
                    letGo.await();
                } catch (InterruptedException ex) {
                    throw new IllegalStateException(ex);
                }
                return "hash";
            }
        };
        PasswordEncoder limited = new LimitedPasswordEncoder(stuck, 1, Duration.ofMillis(20));

        try (var threads = Executors.newFixedThreadPool(1)) {
            var first = threads.submit(() -> limited.encode("jollof-is-life"));
            started.await();
            assertThrows(LoginBusyException.class, () -> limited.encode("jollof-is-life"));
            letGo.countDown();
            assertEquals("hash", first.get());
        }
        assertEquals("hash", limited.encode("jollof-is-life"));   // the turn was given back
    }
}
