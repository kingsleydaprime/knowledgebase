package com.mamaput.mamaput.orders;

import java.util.HashMap;
import java.util.ArrayList;
import java.util.OptionalInt;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import com.mamaput.mamaput.shared.Transactions;

@Repository
@Profile("postgres")
public class PgOrdersRepository implements OrdersRepository {

    private static final String COLUMNS =
            "id, dish_id, quantity, total_naira, status, created_at, customer_id, paid_at, rider_id";

    private final NamedParameterJdbcTemplate jdbc;
    private final Transactions transactions;

    public PgOrdersRepository(NamedParameterJdbcTemplate jdbc, Transactions transactions) {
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
                rs.getObject("created_at", OffsetDateTime.class),
                rs.getObject("customer_id", Long.class),
                rs.getObject("paid_at", OffsetDateTime.class),
                rs.getObject("rider_id", Long.class));
    }

    @Override
    public Optional<Order> findByKey(long customerId, String key) {
        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE customer_id = :customerId AND idempotency_key = :key",
                Map.of("customerId", customerId, "key", key),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }

    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity, long customerId, String key,
                                               Integer agreedNaira) {
        try {
            return transactions.inSerializable(() -> {
                Optional<Order> already = findByKey(customerId, key);
                if (already.isPresent()) {
                    return already;
                }
                if (pendingPlates() + quantity > KITCHEN_LIMIT) {
                    throw new KitchenFullException();
                }
                List<Integer> taken = jdbc.query(
                        "UPDATE dishes SET portions_left = portions_left - :quantity "
                                + "WHERE id = :dishId AND available AND portions_left >= :quantity "
                                + (agreedNaira == null ? "" : "AND price_naira * :quantity = :agreedNaira ")
                                + "RETURNING price_naira",
                        new MapSqlParameterSource("dishId", dishId).addValue("quantity", quantity)
                                .addValue("agreedNaira", agreedNaira),
                        (rs, rowNum) -> rs.getInt("price_naira"));
                if (taken.isEmpty()) {
                    return Optional.<Order>empty();
                }
                int priceNaira = taken.get(0);
                return Optional.of(jdbc.queryForObject(
                        "INSERT INTO orders (dish_id, quantity, total_naira, customer_id, idempotency_key) "
                                + "VALUES (:dishId, :quantity, :totalNaira, :customerId, :key) RETURNING " + COLUMNS,
                        Map.of("dishId", dishId, "quantity", quantity,
                                "totalNaira", priceNaira * quantity, "customerId", customerId,
                                "key", key),
                        (rs, rowNum) -> toOrder(rs)));
            });
        } catch (RuntimeException ex) {
            if ("40001".equals(Transactions.sqlStateOf(ex))) {
                throw new BusyTryAgainException();
            }
            throw ex;
        }
    }

    @Override
    public long pendingPlates() {
        return jdbc.queryForObject(
                "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status IN ('pending', 'awaiting_rider')",
                Map.of(), Long.class);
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

    @Override
    public Optional<Order> assignRider(long orderId, long riderId) {
        List<Order> rows = jdbc.query(
                "UPDATE orders SET rider_id = :riderId WHERE id = :id RETURNING " + COLUMNS,
                Map.of("id", orderId, "riderId", riderId),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }

    @Override
    public Optional<Order> findByIdForUpdate(long orderId) {
        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE id = :id FOR UPDATE",
                Map.of("id", orderId),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }

    @Override
    public OptionalInt adjustPortions(long dishId, int delta) {
        List<Integer> prices = jdbc.query(
                "UPDATE dishes SET portions_left = portions_left - :delta WHERE id = :dishId "
                        + "AND portions_left >= :delta AND (available OR :delta <= 0) "
                        + "RETURNING price_naira",
                Map.of("dishId", dishId, "delta", delta),
                (rs, rowNum) -> rs.getInt("price_naira"));
        return prices.isEmpty() ? OptionalInt.empty() : OptionalInt.of(prices.get(0));
    }

    @Override
    public boolean setQuantity(long orderId, int quantity, int totalNaira) {
        int changed = jdbc.update(
                "UPDATE orders SET quantity = :quantity, total_naira = :totalNaira WHERE id = :id",
                Map.of("id", orderId, "quantity", quantity, "totalNaira", totalNaira));
        return changed == 1;
    }

    @Override
    public boolean markPaid(long orderId, int paidNaira) {
        return jdbc.update("UPDATE orders SET paid_at = now() "
                        + "WHERE id = :id AND paid_at IS NULL AND status <> 'cancelled' AND total_naira = :paidNaira",
                Map.of("id", orderId, "paidNaira", paidNaira)) == 1;
    }

    @Override
    public List<Order> unpaidSince(Instant moment) {
        return jdbc.query("SELECT " + COLUMNS + " FROM orders WHERE status = 'pending' AND paid_at IS NULL "
                        + "AND created_at < :moment ORDER BY created_at, id LIMIT 100",
                Map.of("moment", moment.atOffset(ZoneOffset.UTC)), (rs, rowNum) -> toOrder(rs));
    }

    @Override
    public List<Order> toCook() {
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE status = 'pending' AND paid_at IS NOT NULL "
                        + "ORDER BY paid_at, id",
                Map.of(),
                (rs, rowNum) -> toOrder(rs));
    }

    @Override
    public KitchenSummary summary() {
        long[] pending = jdbc.queryForObject(
                "SELECT count(*) AS orders, coalesce(sum(quantity), 0) AS plates "
                        + "FROM orders WHERE status = 'pending'",
                Map.of(),
                (rs, rowNum) -> new long[]{rs.getLong("orders"), rs.getLong("plates")});
        long takings = jdbc.queryForObject(
                "SELECT coalesce(sum(total_naira), 0) FROM orders "
                        + "WHERE paid_at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') "
                        + "AT TIME ZONE 'Africa/Lagos'",
                Map.of(),
                Long.class);
        List<DishStock> dishes = jdbc.query(
                "SELECT name, portions_left FROM dishes WHERE available ORDER BY name",
                Map.of(),
                (rs, rowNum) -> new DishStock(rs.getString("name"), rs.getInt("portions_left")));
        return new KitchenSummary(pending[0], pending[1], takings, dishes);
    }

    @Override
    public DayTotal totalOn(LocalDate day) {
        return jdbc.queryForObject("""
                SELECT count(*) AS orders, coalesce(sum(total_naira), 0) AS total FROM orders
                WHERE paid_at >= CAST(:day AS timestamp) AT TIME ZONE 'Africa/Lagos'
                  AND paid_at < CAST(:next AS timestamp) AT TIME ZONE 'Africa/Lagos'""",
                Map.of("day", day, "next", day.plusDays(1)),
                (rs, rowNum) -> new DayTotal(rs.getInt("orders"), rs.getLong("total")));
    }

    @Override
    public CursorPage listOldestFirst(ListOrdersQuery query, Long customerId) {
        Map<String, Object> params = new HashMap<>();
        List<String> where = new ArrayList<>();
        if (customerId != null) {
            where.add("customer_id = :customerId");
            params.put("customerId", customerId);
        }
        if (query.status() != null) {
            where.add("status = :status");
            params.put("status", query.status());
        }
        if (query.after() != null) {
            where.add("(created_at, id) > (:afterT, :afterId)");
            params.put("afterT", query.after().t());
            params.put("afterId", query.after().id());
        }
        String whereSql = where.isEmpty() ? "" : "WHERE " + String.join(" AND ", where);
        params.put("limitPlusOne", query.limit() + 1);

        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders " + whereSql
                        + " ORDER BY created_at ASC, id ASC LIMIT :limitPlusOne",
                params,
                (rs, rowNum) -> toOrder(rs));

        boolean hasMore = rows.size() > query.limit();
        List<Order> items = hasMore ? rows.subList(0, query.limit()) : rows;
        OrderCursor next = null;
        if (hasMore) {
            Order last = items.get(items.size() - 1);
            next = new OrderCursor(last.createdAt(), last.id());
        }
        return new CursorPage(items, next);
    }

    @Override
    public List<Order> newestOf(long customerId, int most) {
        return jdbc.query("SELECT " + COLUMNS + " FROM orders WHERE customer_id = :customerId "
                        + "ORDER BY created_at DESC, id DESC LIMIT :most",
                Map.of("customerId", customerId, "most", most), (rs, rowNum) -> toOrder(rs));
    }
}
