package com.mamaput.mamaput.payments;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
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

    @Override
    public Map<String, Long> fees(Set<String> paymentReferences) {
        Map<String, Long> fees = new HashMap<>();
        jdbc.query("""
                SELECT split_part(m.reference, ':', 2) AS payment, sum(e.amount_kobo) AS fee
                FROM ledger_movements m JOIN ledger_entries e ON e.movement_id = m.id
                WHERE e.account = 'paystack_fees' AND m.reference = ANY (:names)
                GROUP BY payment""",
                Map.of("names", paymentReferences.stream()
                        .flatMap(reference -> Stream.of("capture:" + reference, "correction:" + reference))
                        .toArray(String[]::new)),
                rs -> { fees.put(rs.getString("payment"), rs.getLong("fee")); });
        return fees;
    }

    @Override
    public List<String> unbalanced() {
        return jdbc.queryForList("SELECT m.reference FROM ledger_movements m JOIN ledger_entries e "
                + "ON e.movement_id = m.id GROUP BY m.id HAVING sum(e.amount_kobo) <> 0", Map.of(), String.class);
    }
}
