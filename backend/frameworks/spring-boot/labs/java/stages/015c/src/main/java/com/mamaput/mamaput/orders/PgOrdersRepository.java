package com.mamaput.mamaput.orders;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
@Profile("postgres | jooq")
public class PgOrdersRepository implements OrdersRepository {

    private static final String COLUMNS =
            "id, dish_id, quantity, total_naira, status, created_at";

    private final NamedParameterJdbcTemplate jdbc;
    private final TransactionTemplate transactions;

    public PgOrdersRepository(NamedParameterJdbcTemplate jdbc, TransactionTemplate transactions) {
        this.jdbc = jdbc;
        this.transactions = transactions;
    }

    static Order toOrder(ResultSet rs) throws SQLException {
        return new Order(
                rs.getLong("id"),
                rs.getLong("dish_id"),
                rs.getInt("quantity"),
                rs.getInt("total_naira"),
                rs.getString("status"),
                rs.getObject("created_at", OffsetDateTime.class));
    }

    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        return transactions.execute(status -> {
            List<Integer> taken = jdbc.query(
                    "UPDATE dishes SET portions_left = portions_left - :quantity "
                            + "WHERE id = :dishId AND available AND portions_left >= :quantity "
                            + "RETURNING price_naira",
                    Map.of("dishId", dishId, "quantity", quantity),
                    (rs, rowNum) -> rs.getInt("price_naira"));
            if (taken.isEmpty()) {
                return Optional.<Order>empty();
            }
            int priceNaira = taken.get(0);
            return Optional.of(jdbc.queryForObject(
                    "INSERT INTO orders (dish_id, quantity, total_naira) "
                            + "VALUES (:dishId, :quantity, :totalNaira) RETURNING " + COLUMNS,
                    Map.of("dishId", dishId, "quantity", quantity,
                            "totalNaira", priceNaira * quantity),
                    (rs, rowNum) -> toOrder(rs)));
        });
    }

    @Override
    public Optional<Order> findById(long orderId) {
        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE id = :id",
                Map.of("id", orderId),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }

    @Override
    public Optional<Order> updateStatus(long orderId, String status) {
        List<Order> rows = jdbc.query(
                "UPDATE orders SET status = :status WHERE id = :id RETURNING " + COLUMNS,
                Map.of("id", orderId, "status", status),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }
}
