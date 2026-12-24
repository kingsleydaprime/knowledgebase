package com.mamaput.mamaput.payments;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgPaymentsRepository implements PaymentsRepository {

    private static final String COLUMNS = "id, order_id, reference, amount_kobo, status, "
            + "receipt_sent_at IS NOT NULL AS receipt_sent";

    private final NamedParameterJdbcTemplate jdbc;

    public PgPaymentsRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static Payment toPayment(ResultSet rs) throws SQLException {
        return new Payment(rs.getLong("id"), rs.getLong("order_id"), rs.getString("reference"),
                rs.getInt("amount_kobo"), rs.getString("status"), rs.getBoolean("receipt_sent"));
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
    public Optional<Payment> findById(long id) {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE id = :id",
                Map.of("id", id), (rs, rowNum) -> toPayment(rs)).stream().findFirst();
    }

    @Override
    public List<Payment> unfinished() {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE status <> 'succeeded' "
                + "AND created_at BETWEEN now() - interval '1 day' AND now() - interval '15 minutes' "
                + "ORDER BY id LIMIT 100", (rs, rowNum) -> toPayment(rs));
    }

    @Override
    public void markReceiptSent(long id) {
        jdbc.update("UPDATE payments SET receipt_sent_at = now() WHERE id = :id", Map.of("id", id));
    }

    @Override
    public Optional<Payment> findByReference(String reference) {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE reference = :reference",
                Map.of("reference", reference), (rs, rowNum) -> toPayment(rs)).stream().findFirst();
    }

    @Override
    public Optional<Payment> findByReferenceForUpdate(String reference) {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE reference = :reference FOR UPDATE",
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
