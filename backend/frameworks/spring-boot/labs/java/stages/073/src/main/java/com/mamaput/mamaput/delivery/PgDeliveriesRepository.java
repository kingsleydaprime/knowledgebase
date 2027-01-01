package com.mamaput.mamaput.delivery;

import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgDeliveriesRepository implements DeliveriesRepository {

    private final JdbcTemplate jdbc;

    public PgDeliveriesRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public void want(long orderId, String address) {
        jdbc.update("INSERT INTO deliveries (order_id, address) VALUES (?, ?) "
                + "ON CONFLICT (order_id) DO UPDATE SET address = excluded.address", orderId, address);
    }

    @Override
    public Optional<Delivery> find(long orderId) {
        return jdbc.query("SELECT address, state, attempt, booking_id FROM deliveries WHERE order_id = ?",
                (rs, rowNum) -> new Delivery(orderId, rs.getString("address"), State.valueOf(rs.getString("state")),
                        rs.getInt("attempt"), rs.getString("booking_id")), orderId).stream().findFirst();
    }

    @Override
    public void save(long orderId, Decision decision) {
        jdbc.update("UPDATE deliveries SET state = ?, attempt = ?, booking_id = ?, changed_at = now() WHERE order_id = ?",
                decision.state().name(), decision.attempt(), decision.bookingId(), orderId);
    }

    @Override
    public void writeDown(long orderId, News news, State from, State to) {
        jdbc.update("INSERT INTO delivery_diary (order_id, news, from_state, to_state) VALUES (?, ?, ?, ?)",
                orderId, news.toString(), from.name(), to.name());
    }

    @Override
    public List<String> diary(long orderId) {
        return jdbc.queryForList("SELECT news || ': ' || from_state || ' -> ' || to_state FROM delivery_diary "
                + "WHERE order_id = ? ORDER BY id", String.class, orderId);
    }
}
