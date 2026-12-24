package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class LedgerTest {

    @Autowired
    Ledger ledger;

    @Autowired
    JdbcTemplate jdbc;

    @Test
    void aMovementThatLosesMoneyCannotBeMade() {
        assertThrows(IllegalArgumentException.class, () -> new Movement("lost",
                Map.of(Account.CUSTOMERS, -300_000L, Account.MAMA_PUT, 285_500L)));
    }

    @Test
    void theSameMovementIsWrittenDownOnce() {
        String reference = UUID.randomUUID().toString();
        assertTrue(ledger.post(Movement.capture(reference, 300_000, 14_500)));
        assertFalse(ledger.post(Movement.capture(reference, 300_000, 14_500)));
        assertEquals(3, jdbc.queryForObject("SELECT count(*) FROM ledger_entries JOIN ledger_movements m "
                + "ON m.id = movement_id WHERE m.reference = ?", Integer.class, "capture:" + reference));
    }

    @ParameterizedTest
    @ValueSource(strings = {"UPDATE ledger_entries SET amount_kobo = 0", "DELETE FROM ledger_entries",
            "UPDATE ledger_movements SET reference = 'x'", "TRUNCATE ledger_movements, ledger_entries"})
    void nobodyChangesTheBooks(String sql) {
        String answer = assertThrows(DataAccessException.class, () -> jdbc.update(sql)).getMessage();
        assertTrue(answer.contains("the ledger never changes"), answer);
    }
}
