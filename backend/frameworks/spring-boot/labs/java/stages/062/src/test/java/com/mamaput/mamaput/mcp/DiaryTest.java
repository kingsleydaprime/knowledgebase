package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class DiaryTest {

    @Autowired
    Diary diary;

    @Autowired
    Transactions transactions;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    Assistant bayos;
    Assistant adas;
    long dishId;

    @BeforeEach
    void twoAssistants() {
        bayos = new Assistant(testUsers.add(Role.CUSTOMER).id(), Set.of(), "bayos-assistant");
        adas = new Assistant(testUsers.add(Role.CUSTOMER).id(), Set.of(), "adas-assistant");
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Diary test rice', 1000, 100) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private Quote quote(int naira) {
        return new Quote(UUID.randomUUID().toString(), dishId, "Diary test rice", 1, naira);
    }

    /** What place_order does: keep the room, then order. */
    private Quote ordered(int naira, String status) {
        Quote quote = quote(naira);
        assertTrue(diary.keepRoom(bayos, quote));
        jdbc.update("INSERT INTO orders (dish_id, quantity, total_naira, customer_id, idempotency_key, status) "
                + "VALUES (?, 1, ?, ?, ?, ?)", dishId, naira, bayos.userId(), "quote-" + quote.id(), status);
        return quote;
    }

    private void moveBack(String time) {
        jdbc.update("UPDATE assistant_orders SET at = at - ?::interval WHERE user_id = ?", time, bayos.userId());
    }

    @Test
    void fiveOrdersADay() {
        for (int i = 0; i < 5; i++) {
            ordered(1_000, i == 0 ? "cancelled" : "pending");   // it held plates, so it counts
        }
        moveBack("61 seconds");   // now a row counts only because of its order
        assertFalse(diary.hasRoom(bayos.userId(), 1));
        assertFalse(diary.keepRoom(bayos, quote(1)));
        assertTrue(diary.keepRoom(adas, quote(1)));
        moveBack("1 day");
        assertTrue(diary.keepRoom(bayos, quote(1)));
    }

    @Test
    void twentyThousandNairaADay() {
        ordered(18_000, "pending");
        assertFalse(diary.keepRoom(bayos, quote(2_001)));
        assertFalse(diary.hasRoom(bayos.userId(), 2_001));
        assertTrue(diary.keepRoom(bayos, quote(2_000)));
    }

    @Test
    void aTryThatOrderedNothingIsForgottenAfterAMinute() {
        Quote soldOut = quote(20_000);
        assertTrue(diary.keepRoom(bayos, soldOut));
        assertTrue(diary.keepRoom(bayos, soldOut));   // the same quote again needs no second place
        assertFalse(diary.keepRoom(bayos, quote(1)));
        moveBack("61 seconds");
        assertTrue(diary.keepRoom(bayos, quote(1)));
        assertFalse(diary.keepRoom(bayos, soldOut));   // it's too late for this one now
    }

    /** The first quote is counted, but its transaction isn't over. The second one must wait for that. */
    @Test
    void twoQuotesAndOnePlace() throws Exception {
        for (int i = 0; i < 4; i++) {
            ordered(1_000, "pending");
        }
        try (ExecutorService pool = Executors.newSingleThreadExecutor()) {
            Future<Boolean> second = transactions.inTransaction(() -> {
                assertTrue(diary.keepRoom(bayos, quote(1_000)));
                Future<Boolean> other = pool.submit(() -> diary.keepRoom(bayos, quote(1_000)));
                assertThrows(TimeoutException.class, () -> other.get(500, TimeUnit.MILLISECONDS));
                return other;
            });
            assertFalse(second.get(5, TimeUnit.SECONDS));
        }
    }

    @Test
    void everybodyReadsOnlyTheirOwnCalls() {
        diary.write(bayos, "prepare_order", "ok", null);
        diary.write(bayos, "place_order", "ok", 7L);
        diary.write(adas, "my_orders", "ok", null);
        List<DiaryEntry> calls = diary.newest(bayos.userId(), 50);
        assertEquals(List.of("place_order", "prepare_order"), calls.stream().map(DiaryEntry::tool).toList());
        assertEquals(7L, calls.getFirst().orderId());
        assertEquals("bayos-assistant", calls.getFirst().app());
        assertEquals(1, diary.newest(bayos.userId(), 1).size());

        jdbc.update("UPDATE assistant_calls SET at = at - interval '91 days' WHERE tool = 'prepare_order' AND user_id = ?",
                bayos.userId());
        assertTrue(diary.forgetCalls(Duration.ofDays(90)) >= 1);
        assertEquals(1, diary.newest(bayos.userId(), 50).size());
    }
}
