package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;

class BreakerTest {

    private Instant now = Instant.parse("2026-12-25T11:00:00Z");
    private int asked;

    private final Breaker breaker = new Breaker("the app", Duration.ofSeconds(15), new Clock() {
        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }, ex -> ex instanceof IllegalStateException);

    private String good() {
        return breaker.ask(() -> {
            asked++;
            return "yes";
        });
    }

    private void bad(RuntimeException ex) {
        assertThrows(ex.getClass(), () -> breaker.ask(() -> {
            asked++;
            throw ex;
        }));
    }

    private void ill(int times) {
        for (int i = 0; i < times; i++) {
            bad(new IllegalStateException());
        }
    }

    private void closedDoor() {
        int before = asked;
        assertThrows(Breaker.OpenException.class, this::good);
        assertEquals(before, asked);
    }

    @Test
    void fiveInARowAndThenARestOf15Seconds() {
        ill(4);
        assertEquals("yes", good());
        ill(4);
        assertEquals("yes", good());   // four, and four, but never five in a row
        ill(5);
        closedDoor();
        now = now.plusMillis(14_999);
        closedDoor();
        now = now.plusMillis(1);
        assertEquals("yes", good());
        ill(4);
        assertEquals("yes", good());   // it counts from zero again
    }

    @Test
    void oneFailedTryAndItRestsAgain() {
        ill(5);
        now = now.plusSeconds(15);
        ill(1);
        closedDoor();
        now = now.plusSeconds(15);
        assertEquals("yes", good());
        assertEquals("yes", good());
    }

    @Test
    void aNoIsAGoodAnswer() {
        ill(4);
        bad(new IllegalArgumentException("no such customer"));
        ill(4);
        assertEquals("yes", good());
        ill(5);
        now = now.plusSeconds(15);
        bad(new IllegalArgumentException("no such customer"));   // they're back
        assertEquals("yes", good());
    }

    /** Runs a question that waits, and in the meantime something else. */
    private void whileOneIsAsking(Runnable meanwhile, boolean itEndsWell) throws Exception {
        CountDownLatch asking = new CountDownLatch(1);
        CountDownLatch goOn = new CountDownLatch(1);
        try (ExecutorService pool = Executors.newFixedThreadPool(1)) {
            Future<String> slow = pool.submit(() -> breaker.ask(() -> {
                asking.countDown();
                try {
                    goOn.await(10, TimeUnit.SECONDS);
                } catch (InterruptedException ex) {
                    throw new AssertionError(ex);
                }
                if (!itEndsWell) {
                    throw new IllegalStateException();
                }
                return "yes";
            }));
            asking.await(10, TimeUnit.SECONDS);
            try {
                meanwhile.run();
            } finally {
                goOn.countDown();
            }
            if (itEndsWell) {
                slow.get(10, TimeUnit.SECONDS);
            } else {
                assertThrows(Exception.class, () -> slow.get(10, TimeUnit.SECONDS));
            }
        }
    }

    @Test
    void onlyOneTries() throws Exception {
        ill(5);
        now = now.plusSeconds(15);
        whileOneIsAsking(this::closedDoor, true);
        assertEquals("yes", good());
    }

    @Test
    void anOldCallThatEndsNowDecidesNothing() throws Exception {
        whileOneIsAsking(() -> ill(5), true);   // it began before the trouble
        closedDoor();
        now = now.plusSeconds(15);
        assertEquals("yes", good());
        whileOneIsAsking(() -> {
            ill(5);
            now = now.plusSeconds(14);
        }, false);
        now = now.plusSeconds(1);   // the rest didn't start again
        assertEquals("yes", good());
    }

    @Test
    void evenAnErrorGivesTheTryBack() {
        ill(5);
        now = now.plusSeconds(15);
        assertThrows(StackOverflowError.class, () -> breaker.ask(() -> {
            throw new StackOverflowError();
        }));
        closedDoor();
        now = now.plusSeconds(15);
        assertEquals("yes", good());
    }
}
