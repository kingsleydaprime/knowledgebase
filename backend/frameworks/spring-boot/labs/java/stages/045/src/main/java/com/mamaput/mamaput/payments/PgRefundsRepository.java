package com.mamaput.mamaput.payments;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgRefundsRepository implements RefundsRepository {

    private static final String COLUMNS = "id, payment_id, amount_kobo, reason, status, provider_id";

    private final NamedParameterJdbcTemplate jdbc;

    public PgRefundsRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static Refund toRefund(ResultSet rs) throws SQLException {
        return new Refund(rs.getLong("id"), rs.getLong("payment_id"), rs.getInt("amount_kobo"),
                rs.getString("reason"), rs.getString("status"), rs.getString("provider_id"));
    }

    @Override
    public Refund create(long paymentId, int amountKobo, String reason, Long requestedBy) {
        Map<String, Object> values = new HashMap<>();   // Map.of doesn't take null, and requestedBy may be null
        values.put("paymentId", paymentId);
        values.put("amountKobo", amountKobo);
        values.put("reason", reason);
        values.put("requestedBy", requestedBy);
        return jdbc.queryForObject("INSERT INTO refunds (payment_id, amount_kobo, reason, requested_by) "
                + "VALUES (:paymentId, :amountKobo, :reason, :requestedBy) RETURNING " + COLUMNS,
                values, (rs, rowNum) -> toRefund(rs));
    }

    @Override
    public Optional<Refund> findById(long id) {
        return jdbc.query("SELECT " + COLUMNS + " FROM refunds WHERE id = :id",
                Map.of("id", id), (rs, rowNum) -> toRefund(rs)).stream().findFirst();
    }

    @Override
    public List<Refund> ofPayment(long paymentId) {
        return jdbc.query("SELECT " + COLUMNS + " FROM refunds WHERE payment_id = :paymentId ORDER BY id",
                Map.of("paymentId", paymentId), (rs, rowNum) -> toRefund(rs));
    }

    @Override
    public boolean startSending(long id) {
        return jdbc.update("UPDATE refunds SET status = 'sending' WHERE id = :id AND status = 'requested'",
                Map.of("id", id)) == 1;
    }

    @Override
    public void markPending(long id, String providerId) {
        jdbc.update("UPDATE refunds SET status = 'pending', provider_id = :providerId "
                + "WHERE id = :id AND status = 'sending'", Map.of("id", id, "providerId", providerId));
    }

    @Override
    public boolean markProcessed(long id) {
        return jdbc.update("UPDATE refunds SET status = 'processed' WHERE id = :id AND status = 'pending'",
                Map.of("id", id)) == 1;
    }

    @Override
    public boolean markFailed(long id) {
        return jdbc.update("UPDATE refunds SET status = 'failed' WHERE id = :id AND status IN ('sending', 'pending')",
                Map.of("id", id)) == 1;
    }

    @Override
    public List<String> referencesOnTheWay() {
        return jdbc.queryForList("SELECT p.reference FROM refunds r JOIN payments p ON p.id = r.payment_id "
                + "WHERE r.status IN ('sending', 'pending') GROUP BY p.reference ORDER BY min(r.id) LIMIT 100",
                Map.of(), String.class);
    }

    @Override
    public List<Refund> stuck() {
        return jdbc.query("SELECT " + COLUMNS + " FROM refunds WHERE status = 'sending' "
                + "AND created_at < now() - interval '1 hour' ORDER BY id", (rs, rowNum) -> toRefund(rs));
    }
}
