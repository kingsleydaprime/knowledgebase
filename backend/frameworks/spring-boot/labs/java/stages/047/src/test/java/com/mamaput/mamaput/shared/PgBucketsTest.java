package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** The same rules as in TokenBucketTest, but the database keeps the time. */
@SpringBootTest
@ActiveProfiles("postgres")
class PgBucketsTest {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    @Autowired
    Buckets buckets;

    @Autowired
    JdbcTemplate jdbc;

    @BeforeEach
    void allFull() {
        jdbc.update("DELETE FROM buckets");
    }

    private TokenBucket.Take take() {
        return buckets.take("guess:ada@example.com", 5, WINDOW);
    }

    /** We can't move the database's clock. So we move the moment that it wrote down. */
    private void forward(int seconds) {
        jdbc.update("UPDATE buckets SET full_at = full_at - make_interval(secs => ?)", seconds);
    }

    @Test
    void theSixthMustWaitThreeMinutes() {
        for (int left = 4; left >= 0; left--) {
            assertEquals(new TokenBucket.Take(true, left, 0), take());
        }
        TokenBucket.Take sixth = take();
        assertFalse(sixth.allowed());
        assertTrue(sixth.retryAfterSeconds() > 170 && sixth.retryAfterSeconds() <= 180, sixth.toString());
        forward(170);
        assertFalse(take().allowed());
        forward(10);
        assertTrue(take().allowed());
        assertFalse(take().allowed());
        assertTrue(buckets.take("guess:bola@example.com", 5, WINDOW).allowed());
    }

    @Test
    void fortyAtOnceGetFiveTokens() throws Exception {
        List<Future<TokenBucket.Take>> takes = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 40; i++) {
                takes.add(threads.submit(this::take));
            }
        }
        int allowed = 0;
        for (Future<TokenBucket.Take> take : takes) {
            allowed += take.get().allowed() ? 1 : 0;
        }
        assertEquals(5, allowed);
    }

    @Test
    void neverHoldsMoreThanFive() {
        take();
        buckets.giveBack("guess:ada@example.com", 5, WINDOW);
        buckets.giveBack("guess:ada@example.com", 5, WINDOW);
        forward(100_000);
        for (int i = 0; i < 5; i++) {
            assertTrue(take().allowed());
        }
        assertFalse(take().allowed());
        buckets.giveBack("guess:ada@example.com", 5, WINDOW);
        assertTrue(take().allowed());
    }

    @Test
    void onlyFullBucketsAreForgotten() {
        take();
        buckets.take("address:1.2.3.4", 60, WINDOW);   // full again in 15 seconds
        forward(20);
        assertEquals(1, buckets.forgetFull());
        assertEquals(3, take().remaining());
    }
}
