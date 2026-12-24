package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgLedger implements Ledger {

    private final NamedParameterJdbcTemplate jdbc;

    public PgLedger(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public boolean post(Movement movement) {
        List<Long> ids = jdbc.queryForList("INSERT INTO ledger_movements (reference) VALUES (:reference) "
                + "ON CONFLICT (reference) DO NOTHING RETURNING id", Map.of("reference", movement.reference()), Long.class);
        if (ids.isEmpty()) {
            return false;
        }
        movement.entries().forEach((account, amountKobo) -> jdbc.update(
                "INSERT INTO ledger_entries (movement_id, account, amount_kobo) VALUES (:id, :account, :amountKobo)",
                Map.of("id", ids.get(0), "account", account.wire(), "amountKobo", amountKobo)));
        return true;
    }
}
