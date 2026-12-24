package com.mamaput.mamaput.payments;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Map;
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
}
