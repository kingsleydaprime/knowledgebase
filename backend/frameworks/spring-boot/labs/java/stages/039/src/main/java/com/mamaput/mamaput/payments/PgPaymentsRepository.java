package com.mamaput.mamaput.payments;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgPaymentsRepository implements PaymentsRepository {

    private static final String COLUMNS = "id, order_id, reference, amount_kobo, status";

    private final NamedParameterJdbcTemplate jdbc;

    public PgPaymentsRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static Payment toPayment(ResultSet rs) throws SQLException {
        return new Payment(rs.getLong("id"), rs.getLong("order_id"), rs.getString("reference"),
                rs.getInt("amount_kobo"), rs.getString("status"));
    }

    @Override
    public Payment create(long orderId, String reference, int amountKobo) {
        return jdbc.queryForObject(
                "INSERT INTO payments (order_id, reference, amount_kobo) "
                        + "VALUES (:orderId, :reference, :amountKobo) RETURNING " + COLUMNS,
                Map.of("orderId", orderId, "reference", reference, "amountKobo", amountKobo),
                (rs, rowNum) -> toPayment(rs));
    }

    @Override
    public Optional<Payment> findByReference(String reference) {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE reference = :reference",
                Map.of("reference", reference), (rs, rowNum) -> toPayment(rs)).stream().findFirst();
    }

    @Override
    public boolean markSucceeded(String reference) {
        return jdbc.update("UPDATE payments SET status = 'succeeded', settled_at = now() "
                + "WHERE reference = :reference AND status <> 'succeeded'", Map.of("reference", reference)) == 1;
    }

    @Override
    public void markFailed(String reference) {
        jdbc.update("UPDATE payments SET status = 'failed' "
                + "WHERE reference = :reference AND status = 'started'", Map.of("reference", reference));
    }
}
