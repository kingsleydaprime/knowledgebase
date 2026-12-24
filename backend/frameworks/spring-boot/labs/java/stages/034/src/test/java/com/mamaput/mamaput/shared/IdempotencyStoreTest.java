package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.IdempotencyStore.Claim;
import com.mamaput.mamaput.shared.IdempotencyStore.Finished;
import com.mamaput.mamaput.shared.IdempotencyStore.OtherRequest;
import com.mamaput.mamaput.shared.IdempotencyStore.StillWorking;
import com.mamaput.mamaput.shared.IdempotencyStore.Yours;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** Runs against the real database, because the database decides who gets a key. */
@SpringBootTest
@ActiveProfiles("postgres")
class IdempotencyStoreTest {

    @Autowired
    IdempotencyStore store;

    @Autowired
    JdbcTemplate jdbc;

    long ada;
    long bayo;

    @BeforeEach
    void addTwoPeople() {
        ada = addUser("ada@store.test");
        bayo = addUser("bayo@store.test");
    }

    private long addUser(String email) {
        return jdbc.queryForObject("INSERT INTO users (email, name, password_hash) "
                + "VALUES (?, 'Test', 'x') RETURNING id", Long.class, email);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM users WHERE email LIKE '%@store.test'");   // their keys go with them
    }

    @Test
    void aKeyIsYoursOnce() {
        assertEquals(new Yours(), store.claim(ada, "slip-7", "two plates"));
        assertEquals(new StillWorking(), store.claim(ada, "slip-7", "two plates"));
        assertEquals(new OtherRequest(), store.claim(ada, "slip-7", "five plates"));
        assertEquals(new Yours(), store.claim(bayo, "slip-7", "two plates"));

        Finished answer = new Finished(201, "{\"data\": 1}", null);
        store.finish(ada, "slip-7", answer);
        assertEquals(answer, store.claim(ada, "slip-7", "two plates"));
        assertEquals(new OtherRequest(), store.claim(ada, "slip-7", "five plates"));

        store.release(bayo, "slip-7");
        assertEquals(new Yours(), store.claim(bayo, "slip-7", "five plates"));
    }

    @Test
    void aCrashedClaimCanBeTakenOver() {
        store.claim(ada, "slip-8", "two plates");
        jdbc.update("UPDATE idempotency_keys SET claimed_at = now() - interval '61 seconds'");
        assertEquals(new OtherRequest(), store.claim(ada, "slip-8", "five plates"));
        assertEquals(new Yours(), store.claim(ada, "slip-8", "two plates"));
        assertEquals(new StillWorking(), store.claim(ada, "slip-8", "two plates"));
    }

    @Test
    void twentyAtOnceGiveOneOwner() throws Exception {
        for (int round = 1; round <= 20; round++) {   // a race needs luck, so we give it twenty chances
            String key = "crowd-" + round;
            CyclicBarrier startLine = new CyclicBarrier(20);
            List<Future<Claim>> claims = new ArrayList<>();
            try (var threads = Executors.newFixedThreadPool(20)) {
                for (int i = 0; i < 20; i++) {
                    claims.add(threads.submit(() -> {
                        startLine.await();   // nobody runs before all twenty are here
                        return store.claim(ada, key, "two plates");
                    }));
                }
            }
            int owners = 0;
            for (Future<Claim> claim : claims) {
                if (claim.get().equals(new Yours())) {
                    owners++;
                }
            }
            assertEquals(1, owners);
        }
    }
}
